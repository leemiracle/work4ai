# Page: Overview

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

# Page: Project Structure and Features

# Project Structure and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- crates/bevy_animation/Cargo.toml
- crates/bevy_app/Cargo.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_asset/Cargo.toml
- crates/bevy_color/Cargo.toml
- crates/bevy_ecs/Cargo.toml
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- crates/bevy_math/Cargo.toml
- crates/bevy_reflect/Cargo.toml
- crates/bevy_scene/Cargo.toml
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/README.md
- examples/app/plugin_group.rs
- tests/how_to_test_apps.rs

</details>



## Purpose and Scope

This page documents Bevy's feature flag system and how it controls compile-time inclusion of functionality. Bevy uses Cargo's feature system to enable modular compilation, allowing applications to include only the subsystems they need. This significantly reduces compile times and binary sizes.

For information about the actual crate layout and dependencies, see Crate Organization. For details on how the application runtime is structured with plugins and schedules, see App and Plugin System.

Sources: [Cargo.toml:138-191](), [docs/cargo_features.md:10-53]()

---

## Feature Flag Architecture

Bevy organizes its Cargo features into a three-tier hierarchy designed to serve different levels of user intent:

| Tier | Purpose | Example |
|------|---------|---------|
| **PROFILE** | High-level user intentions | `2d`, `3d`, `ui` |
| **COLLECTION** | Mid-level functionality bundles | `default_app`, `2d_bevy_render` |
| **Individual Features** | Granular crate-level control | `bevy_render`, `bevy_pbr`, `bevy_sprite` |

This hierarchy allows users to easily configure Bevy at their desired level of granularity, from simple profile selection to fine-grained control over individual crates.

Sources: [Cargo.toml:138-191](), [docs/cargo_features.md:10-53]()

---

## Profile Features

**Profiles** represent complete use-case-specific Bevy configurations. They are the recommended starting point for most users.

### Profile Hierarchy

Profile hierarchy and intent:

Diagrammatic representation of profiles mapping to collections in `Cargo.toml`:

```mermaid
graph TB
    default[""default (Cargo.toml)""]
    profile_2d[""2d (Cargo.toml)""]
    profile_3d[""3d (Cargo.toml)""]
    profile_ui[""ui (Cargo.toml)""]
    
    default --> profile_2d
    default --> profile_3d
    default --> profile_ui
    
    profile_2d --> desc_2d[""Includes: default_app, default_platform, 2d_bevy_render, scene, picking""]
    profile_3d --> desc_3d[""Includes: default_app, default_platform, 3d_bevy_render, scene, picking""]
    profile_ui --> desc_ui[""Includes: default_app, default_platform, ui_api, ui_bevy_render, scene, picking, bevy_ui_widgets""]
```
Sources: [Cargo.toml:138-156](), [docs/cargo_features.md:22-28]()

### Profile Composition

| Profile | Description | Key Collections |
|---------|-------------|-----------------|
| `default` | Full Bevy experience | `2d`, `3d`, `ui`, `audio` |
| `2d` | The default 2D Bevy experience | `default_app`, `default_platform`, `2d_bevy_render`, `scene`, `picking` |
| `3d` | The default 3D Bevy experience | `default_app`, `default_platform`, `3d_bevy_render`, `scene`, `picking` |
| `ui` | The default Bevy UI experience | `default_app`, `default_platform`, `ui_api`, `ui_bevy_render`, `scene`, `picking`, `bevy_ui_widgets` |

**Usage Example:**

```toml
# Cargo.toml - Compile only 2D features
bevy = { version = "0.20", default-features = false, features = ["2d"] }
```

Sources: [Cargo.toml:138-156](), [docs/cargo_features.md:22-28]()

---

## Collection Features

**Collections** group related functionality into logical bundles. They enable custom "profile" creation without managing individual crate features.

### Core Collections

Logical grouping of foundational systems defined in `Cargo.toml`:

```mermaid
graph LR
    default_app[""default_app (Cargo.toml)""]
    default_platform[""default_platform (Cargo.toml)""]
    common_api[""common_api (Cargo.toml)""]
    
    default_app --> async_executor[""async_executor""]
    default_app --> bevy_asset[""bevy_asset""]
    default_app --> bevy_log[""bevy_log""]
    default_app --> bevy_state[""bevy_state""]
    
    default_platform --> std[""std""]
    default_platform --> bevy_winit[""bevy_winit""]
    default_platform --> bevy_gilrs[""bevy_gilrs""]
    default_platform --> multi_threaded[""multi_threaded""]
    
    common_api --> bevy_animation[""bevy_animation""]
    common_api --> bevy_camera[""bevy_camera""]
    common_api --> bevy_color[""bevy_color""]
    common_api --> bevy_mesh[""bevy_mesh""]
    common_api --> bevy_shader[""bevy_shader""]
```
Sources: [Cargo.toml:178-191](), [docs/cargo_features.md:37-52]()

### Rendering Collections

The rendering collections separate scene definition APIs from specific rendering backends:

| Collection | Purpose | Key Features |
|------------|---------|--------------|
| `2d_api` | 2D scene definition (no renderer) | `common_api`, `bevy_sprite` |
| `2d_bevy_render` | Bevy's built-in 2D renderer | `2d_api`, `bevy_render`, `bevy_core_pipeline`, `bevy_post_process`, `bevy_sprite_render`, `bevy_gizmos_render` |
| `3d_api` | 3D scene definition (no renderer) | `common_api`, `bevy_light`, `bevy_mikktspace`, `ktx2`, `morph_animation`, `morph`, `smaa_luts`, `tonemapping_luts`, `zstd_rust` |
| `3d_bevy_render` | Bevy's built-in 3D renderer | `3d_api`, `bevy_render`, `bevy_pbr`, `bevy_gltf`, `bevy_anti_alias`, `bevy_post_process`, `bevy_gizmos_render` |
| `ui_api` | UI scene definition (no renderer) | `default_app`, `common_api`, `bevy_input_focus`, `bevy_ui` |
| `ui_bevy_render` | Bevy's built-in UI renderer | `ui_api`, `bevy_render`, `bevy_core_pipeline`, `bevy_ui_render` |

Sources: [Cargo.toml:178-191](), [docs/cargo_features.md:37-52]()

---

## Feature Expansion Flow

This diagram illustrates how a high-level user request expands into low-level crate dependencies:

```mermaid
graph TD
    User[""User: features = ['3d']""]
    
    User --> Profile_3d[""Profile: 3d (Cargo.toml)""]
    
    Profile_3d --> default_app[""default_app""]
    Profile_3d --> default_platform[""default_platform""]
    Profile_3d --> renderer_3d[""3d_bevy_render""]
    Profile_3d --> scene[""scene""]
    Profile_3d --> picking[""picking""]
    
    default_app --> async_executor[""async_executor""]
    default_app --> bevy_asset_feat[""bevy_asset (Cargo.toml)""]
    default_app --> bevy_log_feat[""bevy_log (Cargo.toml)""]
    default_app --> bevy_state_feat[""bevy_state (Cargo.toml)""]
    
    renderer_3d --> api_3d[""3d_api (Cargo.toml)""]
    renderer_3d --> bevy_render_feat[""bevy_render (Cargo.toml)""]
    renderer_3d --> bevy_pbr_feat[""bevy_pbr (Cargo.toml)""]
    renderer_3d --> bevy_gltf_feat[""bevy_gltf (Cargo.toml)""]
    
    api_3d --> common_api[""common_api (Cargo.toml)""]
    api_3d --> bevy_light_feat[""bevy_light (Cargo.toml)""]
    
    common_api --> bevy_animation_feat[""bevy_animation (Cargo.toml)""]
    common_api --> bevy_camera_feat[""bevy_camera (Cargo.toml)""]
    common_api --> bevy_mesh_feat[""bevy_mesh (Cargo.toml)""]
    
    scene --> bevy_world_serialization_feat[""bevy_world_serialization (Cargo.toml)""]
    scene --> bevy_scene_feat[""bevy_scene (Cargo.toml)""]
```
Sources: [Cargo.toml:138-191](), [crates/bevy_internal/Cargo.toml:13-212]()

---

## Individual Features

**Individual features** provide granular control over specific crates or capabilities.

### Categories of Individual Features

#### Crate Features
These features enable specific Bevy crates and their associated logic:

```mermaid
graph TB
    subgraph RenderingCrates ["Rendering Crates (crates/bevy_internal)"]
        bevy_render[""bevy_render""]
        bevy_pbr[""bevy_pbr""]
        bevy_sprite[""bevy_sprite""]
        bevy_core_pipeline[""bevy_core_pipeline""]
        bevy_solari[""bevy_solari""]
    end
    
    subgraph AssetCrates ["Asset Crates (crates/bevy_internal)"]
        bevy_asset[""bevy_asset""]
        bevy_scene[""bevy_scene""]
        bevy_world_serialization[""bevy_world_serialization""]
        bevy_gltf[""bevy_gltf""]
    end
    
    subgraph PlatformCrates ["Platform Crates (crates/bevy_internal)"]
        bevy_winit[""bevy_winit""]
        bevy_window[""bevy_window""]
        bevy_gilrs[""bevy_gilrs""]
    end
    
    subgraph UICrates ["UI Crates (crates/bevy_internal)"]
        bevy_ui[""bevy_ui""]
        bevy_ui_widgets[""bevy_ui_widgets""]
        bevy_feathers[""bevy_feathers""]
        bevy_text[""bevy_text""]
    end
```
Sources: [Cargo.toml:138-191](), [crates/bevy_internal/Cargo.toml:13-212]()

#### Format Features
These enable support for specific asset formats:

| Category | Features |
|----------|----------|
| Image Formats | `png`, `jpeg`, `bmp`, `tga`, `hdr`, `exr`, `ktx2`, `dds`, `basis-universal`, `webp` |
| Audio Formats | `vorbis`, `flac`, `mp3`, `mp4`, `wav`, `aac`, `symphonia-vorbis`, `symphonia-flac` |
| Shader Formats | `shader_format_spirv` |

Sources: [crates/bevy_internal/Cargo.toml:43-122](), [docs/cargo_features.md:59-206]()

#### Platform and Backend Features
Hardware and OS specific capabilities:

| Feature | Purpose |
|---------|---------|
| `x11` | X11 display server support |
| `wayland` | Wayland display server support |
| `android-game-activity` | Modern Android GameActivity backend |
| `webgl` | WebGL2 rendering backend |
| `webgpu` | WebGPU rendering backend |
| `dlss` | NVIDIA Deep Learning Super Sampling |
| `multi_threaded` | Enables parallel system execution and asset loading |

Sources: [crates/bevy_internal/Cargo.toml:145-212](), [docs/cargo_features.md:59-206]()

---

## Runtime Plugin Composition

Features control not only what code is compiled, but also which plugins are automatically added to the `App` when using `DefaultPlugins`.

### Plugin Group Expansion

The `plugin_group!` macro in `bevy_internal` uses feature flags to determine the contents of the `DefaultPlugins` group [crates/bevy_internal/src/default_plugins.rs:3-106]():

```mermaid
graph TB
    App[""bevy_app::App::new().add_plugins(DefaultPlugins)""]
    
    App --> DefaultPlugins[""DefaultPlugins (plugin_group! macro in crates/bevy_internal/src/default_plugins.rs)""]
    
    DefaultPlugins --> Core[""Core Plugins (Always Included)""]
    DefaultPlugins --> Conditional[""Conditional Plugins (Feature-Gated)""]
    
    Core --> TaskPoolPlugin[""bevy_app::TaskPoolPlugin""]
    Core --> TimePlugin[""bevy_time::TimePlugin""]
    Core --> TransformPlugin[""bevy_transform::TransformPlugin""]
    Core --> DiagnosticsPlugin[""bevy_diagnostic::DiagnosticsPlugin""]
    
    Conditional --> cfg_bevy_render[""#[cfg(feature = 'bevy_render')] bevy_render::RenderPlugin""]
    Conditional --> cfg_bevy_pbr[""#[cfg(feature = 'bevy_pbr')] bevy_pbr::PbrPlugin""]
    Conditional --> cfg_bevy_ui[""#[cfg(feature = 'bevy_ui')] bevy_ui::UiPlugin""]
    Conditional --> cfg_bevy_scene[""#[cfg(feature = 'bevy_scene')] bevy_scene::ScenePlugin""]
    Conditional --> cfg_bevy_audio[""#[cfg(feature = 'bevy_audio')] bevy_audio::AudioPlugin""]
```
Sources: [crates/bevy_internal/src/default_plugins.rs:3-106]()

### Minimal vs Default Plugins

| Plugin Group | Purpose | Included Plugins |
|--------------|---------|------------------|
| `MinimalPlugins` | Bare minimum for headless apps | `TaskPoolPlugin`, `FrameCountPlugin`, `TimePlugin`, `ScheduleRunnerPlugin` |
| `DefaultPlugins` | Standard desktop/mobile apps | All available plugins based on enabled features (Render, Asset, UI, etc.) |

Sources: [crates/bevy_internal/src/default_plugins.rs:3-170]()

---

## Feature Propagation Mechanism

Features defined in the top-level `bevy` crate act as proxies for features in `bevy_internal`, which then manages the actual optional dependencies.

### Feature Pass-Through Implementation

**In `Cargo.toml` (top-level):**
```toml
[features]
bevy_render = ["bevy_internal/bevy_render"]
bevy_pbr = ["bevy_internal/bevy_pbr"]
```

**In `crates/bevy_internal/Cargo.toml`:**
```toml
[features]
bevy_render = ["dep:bevy_render", "bevy_camera", "bevy_shader", "bevy_color"]
bevy_pbr = ["dep:bevy_pbr", "bevy_render", "bevy_material"]

[dependencies]
bevy_render = { path = "../bevy_render", optional = true, version = "0.20.0-dev" }
bevy_pbr = { path = "../bevy_pbr", optional = true, version = "0.20.0-dev" }
```

### Module Re-exports

The `bevy_internal` crate re-exports sub-crates conditionally to provide a unified API surface in the `bevy` crate [crates/bevy_internal/src/lib.rs:17-122]():

```rust
// crates/bevy_internal/src/lib.rs
#[cfg(feature = "bevy_render")]
pub use bevy_render as render;

#[cfg(feature = "bevy_pbr")]
pub use bevy_pbr as pbr;
```

Sources: [crates/bevy_internal/src/lib.rs:17-122]()

---

## Summary of Major Collections

| Collection | Included Features |
|------------|-------------------|
| `dev` | `debug`, `bevy_dev_tools`, `render_dev_tools`, `file_watcher` |
| `audio` | `bevy_audio`, `vorbis` |
| `scene` | `bevy_world_serialization`, `bevy_scene` |
| `picking` | `bevy_picking`, `mesh_picking`, `sprite_picking`, `ui_picking` |
| `default_app` | `async_executor`, `bevy_asset`, `bevy_log`, `bevy_state`, `reflect_auto_register` |

Sources: [Cargo.toml:158-185](), [docs/cargo_features.md:37-46]()

---

# Page: Crate Organization

# Crate Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- crates/bevy_animation/Cargo.toml
- crates/bevy_app/Cargo.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_asset/Cargo.toml
- crates/bevy_audio/Cargo.toml
- crates/bevy_color/Cargo.toml
- crates/bevy_ecs/Cargo.toml
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- crates/bevy_log/Cargo.toml
- crates/bevy_log/src/lib.rs
- crates/bevy_math/Cargo.toml
- crates/bevy_ptr/src/lib.rs
- crates/bevy_reflect/Cargo.toml
- crates/bevy_scene/Cargo.toml
- crates/bevy_utils/Cargo.toml
- crates/bevy_utils/src/lib.rs
- deny.toml
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/README.md
- examples/app/log_layers.rs
- examples/app/log_layers_ecs.rs
- examples/app/plugin_group.rs
- examples/ecs/system_piping.rs
- tests/how_to_test_apps.rs

</details>



This page documents Bevy's workspace structure, crate organization patterns, and how the engine's modular architecture is expressed through Cargo features and crate dependencies. For information about specific features and profiles available, see Project Structure and Features. For details about how plugins are configured, see Plugin Architecture.

Sources: [Cargo.toml:15-45](), [crates/bevy_internal/Cargo.toml:1-10]()

## Workspace Structure

Bevy uses a Cargo workspace to organize its codebase into separate crates. The workspace is configured at the repository root via [Cargo.toml:15-45]() and includes the following member types:

| Member Type | Pattern | Purpose |
|------------|---------|---------|
| Core crates | `crates/*` | Primary Bevy functionality [Cargo.toml:19]() |
| Compile-fail tests | `crates/*/compile_fail` | Macro diagnostic validation [Cargo.toml:20-26]() |
| Mobile examples | `examples/mobile` | Android/iOS demonstrations [Cargo.toml:28]() |
| No-std examples | `examples/no_std/*` | Embedded target support [Cargo.toml:30]() |
| Benchmarks | `benches` | Performance testing [Cargo.toml:40]() |
| Internal tools | `tools/*` | CI/development utilities [Cargo.toml:42]() |
| Error codes | `errors` | Documentation and validation [Cargo.toml:44]() |

All member crates share workspace-level configuration including lint rules [Cargo.toml:54-89]() and are excluded from the `tests-integration` directory [Cargo.toml:47-50]().

Sources: [Cargo.toml:15-50]()

### Architectural Layers
The engine follows a strict dependency hierarchy from core data structures to high-level features, bridging natural language architecture concepts to concrete code symbols.

Title: Architectural Layering and Code Entities
```mermaid
graph TB
    Root["WorkspaceRoot<br/>Cargo.toml"]
    Bevy["bevy<br/>bevy"]
    BevyInternal["bevy_internal<br/>bevy_internal"]
    
    subgraph CoreECS["Core ECS & Math Layer"]
        ECS["bevy_ecs<br/>bevy_ecs::world::World"]
        Math["bevy_math<br/>bevy_math::Vec3"]
        Curve["bevy_curve<br/>bevy_curve::Curve"]
        Shape["bevy_shape<br/>bevy_shape"]
        App["bevy_app<br/>bevy_app::App"]
        Reflect["bevy_reflect<br/>bevy_reflect::Reflect"]
        Platform["bevy_platform<br/>bevy_platform"]
    end
    
    subgraph PlatformLayer["Platform & Windowing Layer"]
        Window["bevy_window<br/>bevy_window::Window"]
        Winit["bevy_winit<br/>bevy_winit::WinitPlugin"]
        Clipboard["bevy_clipboard<br/>bevy_clipboard::ClipboardPlugin"]
    end

    subgraph RenderingLayer["Rendering Stack Layer"]
        Render["bevy_render<br/>bevy_render::RenderPlugin"]
        Camera["bevy_camera<br/>bevy_camera::CameraPlugin"]
        Mesh["bevy_mesh<br/>bevy_mesh::MeshPlugin"]
        Light["bevy_light<br/>bevy_light::LightPlugin"]
        Material["bevy_material<br/>bevy_material::Material"]
        Shader["bevy_shader<br/>bevy_shader::Shader"]
        Image["bevy_image<br/>bevy_image::ImagePlugin"]
        Extract["bevy_extract<br/>bevy_extract::Extract"]
    end
    
    subgraph HighLevelLayer["High-Level Features Layer"]
        UI["bevy_ui<br/>bevy_ui::UiPlugin"]
        UIWidgets["bevy_ui_widgets<br/>bevy_ui_widgets::UiWidgetsPlugins"]
        Feathers["bevy_feathers<br/>bevy_feathers"]
        Serialization["bevy_world_serialization<br/>bevy_world_serialization::WorldSerializationPlugin"]
        AntiAlias["bevy_anti_alias<br/>bevy_anti_alias::AntiAliasPlugin"]
    end
    
    Root --> Bevy
    Bevy --> BevyInternal
    BevyInternal --> ECS
    BevyInternal --> App
    BevyInternal --> Render
    BevyInternal --> Window
    BevyInternal --> UI
```

Sources: [Cargo.toml:15-45](), [crates/bevy_internal/Cargo.toml:1-10](), [crates/bevy_internal/src/default_plugins.rs:3-106](), [crates/bevy_render/src/lib.rs:113-167]()

## The bevy/bevy_internal Pattern

Bevy uses a two-crate pattern to separate the user-facing API from the internal aggregation logic.

### The bevy Crate
The `bevy` crate at the repository root [Cargo.toml:1-13]() serves as the primary public interface. It defines the feature hierarchy:
1. **Profiles**: High-level groups (e.g., `2d`, `3d`, `ui`) [Cargo.toml:138-153](), [docs/cargo_features.md:10-28]().
2. **Collections**: Mid-level groups (e.g., `default_app`, `default_platform`, `common_api`) [Cargo.toml:175-211](), [docs/cargo_features.md:31-53]().
3. **Individual Features**: Direct crate mappings [docs/cargo_features.md:55-88]().

### The bevy_internal Crate
The `bevy_internal` crate [crates/bevy_internal/Cargo.toml:2-5]() performs the actual aggregation. It maps the user-facing features to the physical crates in the workspace [crates/bevy_internal/Cargo.toml:12-137](). It also exports these crates under structured feature-gated sets [crates/bevy_internal/src/lib.rs:1-117]().

Sources: [Cargo.toml:1-13](), [crates/bevy_internal/Cargo.toml:1-10](), [crates/bevy_internal/src/lib.rs:1-117](), [docs/cargo_features.md:5-53]()

## Layered Architecture

### 1. Core ECS & Math Layer
The foundation of the engine, designed to be `no_std` compatible where possible.

| Crate | Role | Key Dependencies |
|-------|------|------------------|
| `bevy_ecs` | Core data storage and system execution | `bevy_ptr`, `bevy_utils`, `bevy_platform` [crates/bevy_ecs/Cargo.toml:91-101]() |
| `bevy_reflect` | Runtime type reflection | `bevy_utils`, `bevy_platform` [crates/bevy_reflect/Cargo.toml:97-102]() |
| `bevy_app` | App lifecycle and plugin system | `bevy_ecs`, `bevy_reflect`, `bevy_platform` |
| `bevy_math` | Math primitives (`Vec`, `Mat`, `Quat`) | `glam` [crates/bevy_math/Cargo.toml:13-18]() |
| `bevy_curve` | Mathematical curve functionality | `bevy_math`, `bevy_reflect` [docs/cargo_features.md:80]() |
| `bevy_shape` | Procedural geometric shape primitives | `bevy_math` [docs/cargo_features.md:89]() |
| `bevy_platform` | Platform abstractions for `no_std` | `alloc`, `serialize` [crates/bevy_reflect/Cargo.toml:99-102]() |

Sources: [crates/bevy_ecs/Cargo.toml:91-101](), [crates/bevy_math/Cargo.toml:13-31](), [crates/bevy_reflect/Cargo.toml:97-102](), [docs/cargo_features.md:80-89]()

### 2. Platform & Asset Layer
Handles OS integration, windowing, data loading, and persistent storage.

| Crate | Role | Implementation |
|-------|------|----------------|
| `bevy_window` | Windowing abstractions | `Window` component, `CursorIcon` [crates/bevy_render/Cargo.toml:69]() |
| `bevy_winit` | Winit-based window backend | `WinitPlugin`, `WinitWindows` [crates/bevy_internal/src/default_plugins.rs:40]() |
| `bevy_clipboard` | Clipboard management and access | `ClipboardPlugin`, `Clipboard` resource [docs/cargo_features.md:78]() |
| `bevy_asset` | Asset loading and tracking | `AssetServer`, `Handle<T>` [crates/bevy_render/Cargo.toml:49]() |
| `bevy_image` | Texture data and formats | `Image`, `TextureFormat` [crates/bevy_render/Cargo.toml:72]() |

Sources: [crates/bevy_internal/src/default_plugins.rs:33-75](), [crates/bevy_render/Cargo.toml:48-73](), [docs/cargo_features.md:78]()

### 3. Rendering Layer
The modular rendering stack built on `wgpu`.

| Crate | Role | Dependencies |
|-------|------|--------------|
| `bevy_render` | Core rendering abstractions & RenderApp | `bevy_camera`, `bevy_mesh`, `bevy_shader`, `bevy_material` [crates/bevy_render/Cargo.toml:48-80]() |
| `bevy_extract` | Cross-world state extraction mechanism | `bevy_ecs`, `bevy_app` [docs/cargo_features.md:84]() |
| `bevy_camera` | View and visibility management | `bevy_ecs`, `bevy_transform` [crates/bevy_render/Cargo.toml:74]() |
| `bevy_mesh` | Mesh data structures & morph attributes | `bevy_asset` [crates/bevy_render/Cargo.toml:73]() |
| `bevy_shader` | Shader loading, compilation & integration | `bevy_asset` [crates/bevy_render/Cargo.toml:75]() |
| `bevy_light` | Light types (Point, Spot, Directional, Area) | `bevy_render` [crates/bevy_pbr/Cargo.toml:49-61]() |
| `bevy_material` | Material traits, bind groups & extensions | `bevy_render` [docs/cargo_features.md:92]() |

Sources: [crates/bevy_render/Cargo.toml:46-80](), [crates/bevy_pbr/Cargo.toml:38-70](), [docs/cargo_features.md:84-92]()

### 4. High-Level Feature Layer
User-facing systems built on top of the rendering and ECS layers.

Sources: [Cargo.toml:138-172](), [crates/bevy_internal/Cargo.toml:13-28](), [docs/cargo_features.md:39-52]()

## Detailed Crate Descriptions

### UI & Widgets
*   **`bevy_ui`**: Core custom ECS-driven UI framework built for Bevy [crates/bevy_ui/Cargo.toml:5](). It integrates with `taffy` for flexbox and grid layout computations.
*   **`bevy_ui_widgets`**: Provides unstyled primitive widgets like `Button`, `Checkbox`, `Slider`, and `EditableText` [Cargo.toml:153](). These are exported via the `UiWidgetsPlugins` group [crates/bevy_internal/src/default_plugins.rs:99-100]().
*   **`bevy_feathers`**: A styled, editor-focused widget library providing themes (`ThemeContext`), semantic tokens, and specialized controls [crates/bevy_internal/Cargo.toml:205](), [docs/cargo_features.md:82]().

### Scene, Serialization & Parsing
*   **`bevy_scene`**: The standard scene system for spawning entity hierarchies [crates/bevy_internal/src/default_plugins.rs:36-37]().
*   **`bevy_world_serialization`**: Provides world serialization support for ECS-level composition and dynamic world saving/loading [Cargo.toml:173](), [crates/bevy_internal/src/default_plugins.rs:34-35]().
*   **`bevy_bsn`**: Provides Bevy Scene Notation (BSN) AST parsing and expression evaluation functionality [docs/cargo_features.md:74]().

### Advanced Rendering & Mathematical Utilities
*   **`bevy_core_pipeline`**: Provides baseline render pipeline features and camera setups [crates/bevy_internal/src/default_plugins.rs:58-59]().
*   **`bevy_anti_alias`**: Dedicated crate for anti-aliasing solutions including FXAA, SMAA, TAA, and DLSS [crates/bevy_internal/src/default_plugins.rs:62-63]().
*   **`bevy_solari`**: Experimental raytracing crate providing ReSTIR algorithms and pathtracing capabilities [crates/bevy_internal/Cargo.toml:98-104]().
*   **`bevy_extract`**: Provides utilities and traits to extract data from the main ECS world to sub-worlds (such as the render world) [docs/cargo_features.md:84]().
*   **`bevy_material`**: Defines core material abstraction traits and shader binding group extensions [docs/cargo_features.md:92]().
*   **`bevy_shape`**: Supplies procedural shape generation utilities [docs/cargo_features.md:89]().
*   **`bevy_curve`**: Offers mathematical curves for interpolation and animation paths [docs/cargo_features.md:80]().
*   **`bevy_reflect2`**: Advanced or iterated runtime reflection infrastructure expanding upon standard reflection capabilities.
*   **`bevy_clipboard`**: Manages clipboard interactions and OS-level clipboard integration resources [docs/cargo_features.md:78]().

Sources: [Cargo.toml:136-172](), [crates/bevy_internal/Cargo.toml:12-144](), [crates/bevy_internal/src/default_plugins.rs:34-103](), [docs/cargo_features.md:74-92]()

## Crate Dependency Example: Rendering & Extraction Pipeline

This diagram bridges natural language rendering architectures with precise symbol names from `bevy_render` and related crates.

Title: Rendering Crate Extraction and Pipeline Flow
```mermaid
graph LR
    subgraph MainWorld["Main World"]
        CameraComp["bevy_camera::Camera"]
        MeshComp["bevy_mesh::Mesh"]
        LightComp["bevy_light::PointLight"]
        ImageComp["bevy_image::Image"]
    end

    subgraph RenderWorld["Render World (RenderApp)"]
        Extract["bevy_extract::Extract"]
        Prepare["bevy_render::RenderPlugin"]
        Queue["bevy_render::batching::gpu_preprocessing::BatchingPlugin"]
    end

    subgraph GPUResourceLayer["GPU Resource Layer"]
        ShaderAsset["bevy_shader::Shader"]
        MatBind["bevy_material::Material"]
        ShapePrim["bevy_shape"]
        WGPU["wgpu::Device"]
    end

    CameraComp --> Extract
    MeshComp --> Extract
    LightComp --> Extract
    ImageComp --> Extract
    
    Extract --> Prepare
    Prepare --> Queue
    
    ShaderAsset --> Prepare
    MatBind --> Queue
    ShapePrim --> Prepare
    Queue --> WGPU
```

Sources: [crates/bevy_render/Cargo.toml:46-104](), [crates/bevy_render/src/lib.rs:113-160](), [crates/bevy_internal/src/default_plugins.rs:43-87]()

---

# Page: Entity Component System (ECS)

# Entity Component System (ECS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_par_iter_many.md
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

</details>



**Purpose**: This page introduces Bevy's Entity Component System architecture, explaining the fundamental concepts of entities, components, systems, and the `World`. It provides a high-level overview of how these elements work together to enable data-driven game development.

**Scope**: This is a parent page. For detailed technical specifications, see the following child pages:
- [World and Entity Management](#2.1) — Document the `World` as the central data store, entity lifecycle (allocation, spawning, despawning), and the `EntityAllocator`'s generational index system. For details, see `[crates/bevy_ecs/src/world/mod.rs:98-127]()`.
- [Components and Bundles](#2.2) — Explain component registration, bundle composition, required components, and component hooks (`on_add`, `on_insert`, `on_remove`). For details, see `[crates/bevy_ecs/src/world/mod.rs:32-55]()`.
- [Systems and SystemParams](#2.3) — Document system functions, `SystemParam` trait, common parameters (`Query`, `Res`, `ResMut`, `Commands`, `Local`), and the `SystemParam` lifecycle (`init_state`, `validate_param`, `get_param`). For details, see `[crates/bevy_ecs/src/system/system_param.rs:42-87]()`.
- [Queries and Filters](#2.4) — Explain `Query<D, F>` system parameter, `QueryData` and `QueryFilter` traits, query iteration patterns, and query caching via `QueryState`. For details, see `[crates/bevy_ecs/src/system/query.rs:22-37]()`.
- [Commands and Deferred Operations](#2.5) — Document the `Commands` system for deferred structural changes, command queue mechanics, `ApplyDeferred` system, `EntityCommands` API, and error handling for fallible systems and commands. For details, see `[crates/bevy_ecs/src/world/mod.rs:17-18]()` and `[crates/bevy_ecs/src/lib.rs:77-78]()`.
- [Change Detection](#2.6) — Explain change detection via `Added<T>` and `Changed<T>` filters, Tick-based tracking, and `Ref<T>`/`Mut<T>` wrappers. For details, see `[crates/bevy_ecs/src/world/mod.rs:16-19]()`.
- [Archetypes and Storage](#2.7) — Document archetype-based storage, table vs sparse-set storage, archetype transitions, and how they enable efficient query iteration. For details, see `[crates/bevy_ecs/src/query/state.rs:34-54]()`.
- [Observers and Relationships](#2.8) — Document the observer pattern for reactive ECS logic, entity relationships, hierarchy, and entity disabling. For details, see `[crates/bevy_ecs/src/world/mod.rs:45-54]()`.

---

## Core ECS Concepts

Bevy's ECS is built on four fundamental concepts:

| Concept | Description | Primary Type |
|---------|-------------|--------------|
| **Entity** | Unique identifier for a "thing" in the game world | `Entity` `[crates/bevy_ecs/src/lib.rs:76]()` |
| **Component** | Data associated with an entity | `Component` `[crates/bevy_ecs/src/lib.rs:75]()` |
| **System** | Logic that operates on entities with specific components | `System` `[crates/bevy_ecs/src/system/system.rs:1-100]()` |
| **World** | Container storing all entities, components, and resources | `World` `[crates/bevy_ecs/src/world/mod.rs:96-125]()` |

### Entities

An `Entity` is a lightweight identifier consisting of a `u32` index and a `u32` generation. It identifies a "game object" but contains no data itself. Entities follow a specific lifecycle managed by the `EntityAllocator`, which handles concurrent allocation of IDs. Generations are incremented when an entity is freed, ensuring that stale references to the same index are invalidated.

For details, see [World and Entity Management](#2.1).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/lib.rs:76]()`, `[crates/bevy_ecs/src/entity/mod.rs:1-100]()`

### Components

Components are Rust types that implement the `Component` trait. They store data associated with entities `[crates/bevy_ecs/src/world/mod.rs:77-83]()`. Each entity can have zero or one instance of each component type. Components are stored in either **Table** (dense, optimized for iteration) or **SparseSet** (optimized for rapid insertion/removal) storage `[crates/bevy_ecs/src/query/fetch.rs:8-15]()`. Bevy also supports **Required Components**, which automatically spawn dependencies when a component is added `[crates/bevy_ecs/src/world/mod.rs:41-43]()`.

For details, see [Components and Bundles](#2.2).

Sources: `[crates/bevy_ecs/src/lib.rs:75-80]()`, `[crates/bevy_ecs/src/query/fetch.rs:8-15]()`, `[crates/bevy_ecs/src/world/mod.rs:41-43]()`

### Systems

Systems are logic functions that declare their data dependencies through `SystemParam` parameters `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`. Bevy automatically parallelizes systems that do not have conflicting mutable access to the same data. Systems can return `()` or a result type, allowing integration with error handling mechanisms `[crates/bevy_ecs/src/lib.rs:77-78]()`.

For details, see [Systems and SystemParams](#2.3).

Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`, `[crates/bevy_ecs/src/lib.rs:77-78]()`

### World

The `World` is the central data store. It maintains:
- **Entities**: Metadata and location of every entity via the `Entities` struct `[crates/bevy_ecs/src/world/mod.rs:98]()`
- **EntityAllocator**: Handles concurrent allocation of entity IDs `[crates/bevy_ecs/src/world/mod.rs:99]()`
- **Components**: Registry of component types and their metadata `[crates/bevy_ecs/src/world/mod.rs:100-101]()`
- **Archetypes**: Groups of entities with identical component sets `[crates/bevy_ecs/src/world/mod.rs:103]()`
- **Storages**: The actual raw data buffers for components `[crates/bevy_ecs/src/world/mod.rs:104]()`
- **Resources**: Singleton data types stored outside the entity/archetype structure `[crates/bevy_ecs/src/world/mod.rs:89-95]()`

For details, see [World and Entity Management](#2.1).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`

---

## ECS Architecture

Title: "Natural Language Space to Code Entity Space - ECS World & Storage Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WorldConcept["Central Data Store"]
        EntityManagement["Entity Allocation"]
        ComponentRegistry["Component Metadata"]
    end

    subgraph "CodeEntitySpace [crates/bevy_ecs/src/world/mod.rs]"
        WorldStruct["World"]
        EntitiesStruct["Entities"]
        EntityAllocatorStruct["EntityAllocator"]
        ComponentsStruct["Components"]
        ArchetypesStruct["Archetypes"]
        StoragesStruct["Storages"]
    end

    WorldConcept --> WorldStruct
    EntityManagement --> EntitiesStruct
    EntityManagement --> EntityAllocatorStruct
    ComponentRegistry --> ComponentsStruct

    WorldStruct --> EntitiesStruct
    WorldStruct --> EntityAllocatorStruct
    WorldStruct --> ComponentsStruct
    WorldStruct --> ArchetypesStruct
    WorldStruct --> StoragesStruct
```
Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`

---

Title: "Natural Language Space to Code Entity Space - System Parameter & Query Execution"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SystemLogic["Game Logic Systems"]
        DataQuery["Selective Queries"]
        DeferredActions["Command Queue"]
    end

    subgraph "CodeEntitySpace [crates/bevy_ecs/src/system/]"
        IntoSystemTrait["IntoSystem"]
        SystemParamTrait["SystemParam"]
        QueryStruct["Query<D, F>"]
        QueryStateStruct["QueryState<D, F>"]
        CommandsStruct["Commands"]
    end

    SystemLogic --> IntoSystemTrait
    SystemLogic --> SystemParamTrait
    DataQuery --> QueryStruct
    DeferredActions --> CommandsStruct

    SystemParamTrait -.-> QueryStruct
    SystemParamTrait -.-> CommandsStruct
    QueryStruct --> QueryStateStruct
```
Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-44]()`, `[crates/bevy_ecs/src/system/query.rs:22-37]()`, `[crates/bevy_ecs/src/query/state.rs:79-101]()`

---

## System Parameter Types

Systems use `SystemParam` to request data from the `World`. The `SystemParam` trait defines initialization and lifecycle hooks `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`.

| Parameter Type | Access | Description |
|----------------|--------|-------------|
| `Query<D, F>` | Read/Write | Iterates entities matching data `D` and filter `F` `[crates/bevy_ecs/src/system/query.rs:22-37]()` |
| `Res<T>` | Read | Shared access to a `Resource` `[crates/bevy_ecs/src/system/system_param.rs:6-17]()` |
| `ResMut<T>` | Write | Exclusive access to a `Resource` `[crates/bevy_ecs/src/system/system_param.rs:6-17]()` |
| `Commands` | Deferred | Queue structural changes to be applied later `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()` |
| `Local<T>` | Read/Write | Persistent state unique to the system `[crates/bevy_ecs/src/lib.rs:95]()` |
| `Single<D, F>` | Read/Write | Access exactly one matching query item `[crates/bevy_ecs/src/lib.rs:98]()` |

For details, see [Systems and SystemParams](#2.3).

Title: "SystemParam Trait and Common Implementations"
```mermaid
graph LR
    subgraph "SystemParamTrait [crates/bevy_ecs/src/system/system_param.rs]"
        SystemParam["SystemParam"]
        State["Associated State Type"]
        Item["Associated Item Type"]
    end
    
    subgraph "Implementations"
        QueryParam["Query<D, F>"]
        ResParam["Res<T>"]
        ResMutParam["ResMut<T>"]
        CommandsParam["Commands"]
        LocalParam["Local<T>"]
    end
    
    SystemParam --> State
    SystemParam --> Item
    
    QueryParam -.-> SystemParam
    ResParam -.-> SystemParam
    ResMutParam -.-> SystemParam
    CommandsParam -.-> SystemParam
    LocalParam -.-> SystemParam
```
Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-204]()`, `[crates/bevy_ecs/src/system/query.rs:22-57]()`, `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`

---

## Query System

Queries provide selective access to entity data. They consist of `QueryData` (what to fetch) and `QueryFilter` (what to exclude) `[crates/bevy_ecs/src/system/query.rs:22-37]()`.

- **QueryData**: Includes `&T`, `&mut T`, `Option<&T>`, `Entity`, `Ref<T>`, `Mut<T>`, and tuples thereof (up to 15 elements) `[crates/bevy_ecs/src/query/fetch.rs:27-62]()`.
- **QueryFilter**: Includes `With<T>`, `Without<T>`, `Added<T>`, `Changed<T>`, `Or<F>`, and `AnyOf` `[crates/bevy_ecs/src/query/filter.rs:15-32]()`, `[crates/bevy_ecs/src/lib.rs:86-87]()`.

For details, see [Queries and Filters](#2.4).

Sources: `[crates/bevy_ecs/src/system/query.rs:22-230]()`, `[crates/bevy_ecs/src/query/fetch.rs:27-176]()`

---

## Archetype-Based Storage

Bevy organizes entities into **Archetypes**. An archetype is a unique set of component types; all entities in the same archetype have exactly the same components `[crates/bevy_ecs/src/world/mod.rs:103]()`.

This architecture allows `QueryIter` to iterate over contiguous arrays of data (**Tables**) for entities in the same archetype, maximizing CPU cache efficiency `[crates/bevy_ecs/src/query/state.rs:56-68]()`, `[crates/bevy_ecs/src/query/iter.rs:178-196]()`. Archetypes enable "dense" iteration where the query skips entities that do not match the required component layout `[crates/bevy_ecs/src/query/state.rs:94-96]()`.

For details, see [Archetypes and Storage](#2.7).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/query/state.rs:56-101]()`

---

## Commands and Deferred Mutations

Structural changes like spawning entities or adding components require exclusive access to the `World`. To allow these operations from parallel systems, Bevy uses `Commands` to queue changes in a `CommandQueue` `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`.

Queued commands are applied during synchronization points, typically by the `ApplyDeferred` system `[crates/bevy_ecs/src/schedule/common_conditions.rs:1-50]()`. 

For details, see [Commands and Deferred Operations](#2.5).

Sources: `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`, `[crates/bevy_ecs/src/world/mod.rs:112-125]()`

---

## Entity Lifecycle

Title: "Entity Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> Unallocated
    Unallocated --> Allocated: "EntityAllocator::alloc()"
    Allocated --> Spawned: "World::spawn() / Commands::spawn()"
    Spawned --> Despawned: "World::despawn() / Commands::despawn()"
    Despawned --> Freed: "EntityAllocator::free()"
    Freed --> [*]
```
Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`, `[crates/bevy_ecs/src/entity/mod.rs:1-100]()`

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|------------|-------|
| **Query iteration** | O(n) | Contiguous memory access for Table-stored components `[crates/bevy_ecs/src/query/iter.rs:178-196]()`. |
| **Random access** | O(1) | Look up via `Entity` index and generation check `[crates/bevy_ecs/src/lib.rs:76]()`. |
| **Archetype transition** | O(m) | m = number of components; happens on component add/remove `[crates/bevy_ecs/src/query/state.rs:56-68]()`. |

Sources: `[crates/bevy_ecs/src/system/query.rs:22-57]()`, `[crates/bevy_ecs/src/query/state.rs:56-101]()`

---

# Page: World and Entity Management

# World and Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_ecs/src/archetype.rs
- crates/bevy_ecs/src/bundle/impls.rs
- crates/bevy_ecs/src/bundle/info.rs
- crates/bevy_ecs/src/bundle/insert.rs
- crates/bevy_ecs/src/bundle/mod.rs
- crates/bevy_ecs/src/bundle/remove.rs
- crates/bevy_ecs/src/bundle/spawner.rs
- crates/bevy_ecs/src/bundle/writer.rs
- crates/bevy_ecs/src/entity/map_entities.rs
- crates/bevy_ecs/src/entity/mod.rs
- crates/bevy_ecs/src/spawn.rs
- crates/bevy_ecs/src/storage/blob_array.rs
- crates/bevy_ecs/src/storage/mod.rs
- crates/bevy_ecs/src/storage/sparse_set.rs
- crates/bevy_ecs/src/storage/table/column.rs
- crates/bevy_ecs/src/storage/table/mod.rs
- crates/bevy_ecs/src/storage/thin_array_ptr.rs
- crates/bevy_ecs/src/world/entity_access/world_mut.rs
- crates/bevy_reflect/derive/src/type_path.rs
- crates/bevy_render/macros/src/specializer.rs
- crates/bevy_render/src/render_resource/specializer.rs

</details>



## Purpose and Scope

The `World` struct is the central data store and management container in Bevy's Entity Component System (ECS) architecture [crates/bevy_ecs/src/world/mod.rs:79-97](). It owns and coordinates all entities, components, resources, archetypes, and associated metadata [crates/bevy_ecs/src/world/mod.rs:98-127](). 

This page documents:
- The internal structure, fields, and initialization lifecycle of the `World`.
- The entity lifecycle stages, managed by the generational index system within `EntityAllocator`.
- Entity allocation, spawning mechanics, and batch operations.
- Entity access patterns using `EntityRef`, `EntityMut`, `EntityWorldMut`, and `UnsafeWorldCell`.

Sources: [crates/bevy_ecs/src/world/mod.rs:79-127]()

## World Structure and Initialization

The `World` struct maintains references to core ECS subsystems [crates/bevy_ecs/src/world/mod.rs:98-127](). When a `World` is instantiated via `Default::default()`, it sets up default configuration values and immediately executes `World::bootstrap` to register core system events and component identifiers [crates/bevy_ecs/src/world/mod.rs:129-180]().

Diagram: World Architecture Code Mapping
```mermaid
graph TB
    subgraph WorldArch["crates/bevy_ecs/src/world/mod.rs"]
        W["World"] --> ENT["Entities"]
        W --> ALLOC["EntityAllocator"]
        W --> COMP["Components"]
        W --> ARCH["Archetypes"]
        W --> STOR["Storages"]
        W --> BOOT["bootstrap"]
    end

    subgraph EntityMetadata["crates/bevy_ecs/src/entity/mod.rs"]
        ENT --> LOC["EntityLocation"]
        ALLOC --> FREE["FreeList"]
    end
```
Sources: [crates/bevy_ecs/src/world/mod.rs:98-180](), [crates/bevy_ecs/src/entity/mod.rs:1-17]()

## Entity Lifecycle and Generational Indices

Entities are represented by the `Entity` type, which combines a 32-bit integer index and a 32-bit generation version number to prevent "ABA" bugs when IDs are reused. Entities progress through distinct structural states [crates/bevy_ecs/src/entity/mod.rs:60-75]():

1. **Unallocated**: A valid potential index known only to the allocator.
2. **Allocated**: Handed out by the allocator, but not yet present in the world.
3. **Spawned**: Active in the `World`, visible to queries, and capable of holding components.
4. **Despawned**: Removed from the world along with all associated components.
5. **Freed**: Returned to the allocator with an incremented generation count.

Diagram: Entity Lifecycle State Machine Mapping
```mermaid
stateDiagram-v2
    [*] --> Unallocated
    Unallocated --> Allocated: "EntityAllocator::alloc()"
    Allocated --> Spawned: "World::spawn()"
    Spawned --> Despawned: "World::despawn()"
    Despawned --> Freed: "EntityRecycled"
    Freed --> Unallocated: "GenerationIncrement"
```
Sources: [crates/bevy_ecs/src/entity/mod.rs:60-75](), [crates/bevy_ecs/src/entity/mod.rs:136-150]()

## Entity Allocation and Spawning

Entity creation is split into two phases: **Allocation** (generating a unique identifier concurrently via `EntityAllocator`) and **Spawning** (instantiating data inside the exclusive `World`) [crates/bevy_ecs/src/entity/mod.rs:60-68]().

| Method / Struct | Description | File Reference |
| :--- | :--- | :--- |
| `Commands::spawn` | Queues the spawning of a new entity with an optional bundle | [crates/bevy_ecs/src/system/commands/mod.rs:44-48]() |
| `World::spawn_empty` | Spawns an empty entity immediately without components | [crates/bevy_ecs/src/entity/mod.rs:30]() |
| `SpawnBatch` | Efficiently batch-spawns multiple entities from an iterator | [crates/bevy_ecs/src/world/mod.rs:9]() |

Sources: [crates/bevy_ecs/src/entity/mod.rs:60-68](), [crates/bevy_ecs/src/world/mod.rs:9]()

## Entity Access and Mutability

Accessing entities within a `World` returns specific wrapper types depending on access level requirements [crates/bevy_ecs/src/world/mod.rs:22-27]():

- **`EntityRef`**: Read-only access to an entity's components.
- **`EntityMut`**: Mutable access to an entity's components without structural table changes.
- **`EntityWorldMut`**: Exclusive access allowing structural mutations like component insertion `EntityWorldMut::insert`, component removal `EntityWorldMut::remove`, and entity despawning `EntityWorldMut::despawn` [crates/bevy_ecs/src/world/entity_access/world_mut.rs:32-54]().
- **`UnsafeWorldCell`**: A low-level primitive providing disjoint mutable access across parallel contexts [crates/bevy_ecs/src/world/unsafe_world_cell.rs:29-53]().

Sources: [crates/bevy_ecs/src/world/mod.rs:22-27](), [crates/bevy_ecs/src/world/entity_access/world_mut.rs:32-54]()

## Entity Location Tracking

The `World` tracks physical storage locations for every entity using the `EntityLocation` structure [crates/bevy_ecs/src/entity/mod.rs:9-10]().

| Field | Purpose | File Reference |
| :--- | :--- | :--- |
| `archetype_id` | Identifies the specific archetype containing the entity's component combination | [crates/bevy_ecs/src/entity/mod.rs:119]() |
| `table_id` | Identifies the contiguous table storage backing the components | [crates/bevy_ecs/src/storage/table/mod.rs:22-37]() |
| `table_row` | The exact row index within the designated table | [crates/bevy_ecs/src/storage/table/mod.rs:86-104]() |

Sources: [crates/bevy_ecs/src/entity/mod.rs:118-122](), [crates/bevy_ecs/src/storage/table/mod.rs:22-104]()

---

# Page: Components and Bundles

# Components and Bundles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_filter_table.md
- benches/benches/bevy_ecs/iteration/iter_changed_frag.rs
- benches/benches/bevy_ecs/iteration/iter_changed_simple.rs
- benches/benches/bevy_ecs/iteration/mod.rs
- crates/bevy_ecs/src/bundle/impls.rs
- crates/bevy_ecs/src/bundle/info.rs
- crates/bevy_ecs/src/bundle/insert.rs
- crates/bevy_ecs/src/bundle/mod.rs
- crates/bevy_ecs/src/bundle/remove.rs
- crates/bevy_ecs/src/bundle/spawner.rs
- crates/bevy_ecs/src/bundle/writer.rs
- crates/bevy_ecs/src/change_detection/maybe_location.rs
- crates/bevy_ecs/src/change_detection/mod.rs
- crates/bevy_ecs/src/change_detection/params.rs
- crates/bevy_ecs/src/change_detection/traits.rs
- crates/bevy_ecs/src/component/info.rs
- crates/bevy_ecs/src/component/mod.rs
- crates/bevy_ecs/src/component/register.rs
- crates/bevy_ecs/src/component/required.rs
- crates/bevy_ecs/src/spawn.rs
- crates/bevy_ecs/src/world/entity_access/world_mut.rs
- crates/bevy_reflect/derive/src/type_path.rs
- crates/bevy_render/macros/src/specializer.rs
- crates/bevy_render/src/render_resource/specializer.rs

</details>



## Purpose and Scope
This page covers the technical implementation of Bevy's component system and bundle composition within `bevy_ecs`. It details how components are defined, registered, and stored in the ECS World, how bundles aggregate components for atomic insertion and spawning (`BundleInserter`, `BundleSpawner`, `BundleRemover`), how required component dependencies are automatically satisfied via `RequiredComponentConstructor`, and how reactive component lifecycle hooks execute within `DeferredWorld`.

Sources: [crates/bevy_ecs/src/component/info.rs:29-39](), [crates/bevy_ecs/src/bundle/info.rs:62-78]()

---

## Components

Components are Rust types implementing the `Component` trait that attach domain data to entities. Each entity can hold at most one instance of a given component type [crates/bevy_ecs/src/component/mod.rs:25-28]().

### The Component Trait and Storage Types

The `Component` trait specifies storage semantics and configuration. Components can select between dense table storage (`StorageType::Table`) for optimal query iteration or sparse set storage (`StorageType::SparseSet`) for frequent insertions and removals [crates/bevy_ecs/src/component/mod.rs:82-96]().

| Storage Type | Description | Use Case |
|--------------|-------------|----------|
| `StorageType::Table` | Dense array storage in `Table` structs [crates/bevy_ecs/src/component/info.rs:92-94]() | Default; optimal for query iteration performance. |
| `StorageType::SparseSet` | Sparse array mapping to dense storage [crates/bevy_ecs/src/component/info.rs:92-94]() | Optimal for components added or removed frequently. |

Sources: [crates/bevy_ecs/src/component/mod.rs:82-96](), [crates/bevy_ecs/src/component/info.rs:91-94]()

### Component Registration

When components are first used in a world, they are registered via `ComponentsRegistrator::register_component` to assign a unique `ComponentId` via `ComponentIds` and populate metadata inside `ComponentInfo` [crates/bevy_ecs/src/component/info.rs:29-39](), [crates/bevy_ecs/src/component/register.rs:160-167]().

Title: Component Registration Architecture Bridge
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["RegisterComponentType"]
        B["PrepareComponentStorage"]
    end
    
    subgraph "CodeEntitySpace"
        C["World::register_component"]
        D["ComponentsRegistrator::register_component"]
        E["ComponentIds::next"]
        F["Storages::prepare_component"]
    end
    
    A --> C
    C --> D
    D --> E
    D --> F
    B --> F
```
Sources: [crates/bevy_ecs/src/component/info.rs:29-39](), [crates/bevy_ecs/src/component/register.rs:28-34](), [crates/bevy_ecs/src/component/register.rs:160-167](), [crates/bevy_ecs/src/bundle/info.rs:130-132]()

### Component IDs and Metadata

A `ComponentId` uniquely identifies a component type within a specific `World` instance [crates/bevy_ecs/src/component/info.rs:152-160](). Separating `ComponentId` from `TypeId` permits both standard Rust types and custom runtime-defined components (such as those created dynamically via `ComponentDescriptor`) to coexist [crates/bevy_ecs/src/component/info.rs:162-166](). Metadata is held inside `ComponentInfo`, which tracks descriptors, hooks, and required components [crates/bevy_ecs/src/component/info.rs:29-37]().

Sources: [crates/bevy_ecs/src/component/info.rs:29-37](), [crates/bevy_ecs/src/component/info.rs:152-170]()

---

## Bundles

Bundles are collections of components implemented via the `Bundle` and `DynamicBundle` traits [crates/bevy_ecs/src/bundle/info.rs:11-13](). They enable ergonomic insertion, replacement, and spawning of multi-component units.

### The Bundle Trait and Composition

The `Bundle` trait defines how a type breaks down into its constituent component identifiers and data pointers, tracked via `BundleInfo` and `BundleId` [crates/bevy_ecs/src/bundle/info.rs:25-78](). Insertion modes (`InsertMode`) dictate whether overlapping components are overwritten (`InsertMode::Replace`) or kept (`InsertMode::Keep`) [crates/bevy_ecs/src/bundle/info.rs:50-57]().

Title: Bundle Insertion and Spawning Pipeline Bridge
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["SpawnEntityWithBundle"]
        B["InsertBundleIntoEntity"]
    end
    
    subgraph "CodeEntitySpace"
        C["BundleSpawner::spawn_at"]
        D["BundleInserter::new"]
        E["BundleInfo::write_components"]
        F["Table::allocate"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
```
Sources: [crates/bevy_ecs/src/bundle/info.rs:50-57](), [crates/bevy_ecs/src/bundle/insert.rs:37-46](), [crates/bevy_ecs/src/bundle/spawner.rs:29-34](), [crates/bevy_ecs/src/bundle/spawner.rs:108-148]()

---

## Required Components

Components can specify dependencies via `#[require(...)]`, ensuring that inserting a component automatically initializes and inserts its required prerequisites using default or custom constructors [crates/bevy_ecs/src/component/mod.rs:101-124]().

### Registration and Dependency Chains

Required components are stored in `RequiredComponents` and managed by `RequiredComponentConstructor` [crates/bevy_ecs/src/component/info.rs:33](), [crates/bevy_ecs/src/component/required.rs:23-28](). When a bundle or component is written, `BundleInfo::new` walks these dependencies recursively to ensure all required columns and sparse sets are allocated and initialized [crates/bevy_ecs/src/bundle/info.rs:120-146]().

Sources: [crates/bevy_ecs/src/component/info.rs:33](), [crates/bevy_ecs/src/component/required.rs:23-28](), [crates/bevy_ecs/src/bundle/info.rs:120-146]()

---

## Component Hooks

Component hooks are reactive callbacks triggered during entity-component lifecycle operations [crates/bevy_ecs/src/component/info.rs:116-132]().

### Lifecycle Events

Hooks are stored within `ComponentHooks` in `ComponentInfo` [crates/bevy_ecs/src/component/info.rs:31-37](). The supported lifecycle events include:

| Hook Field | Description |
|------------|-------------|
| `on_add` | Triggered when a component is newly attached to an entity [crates/bevy_ecs/src/component/info.rs:117-119](). |
| `on_insert` | Triggered whenever a component is inserted or overwritten [crates/bevy_ecs/src/component/info.rs:120-122](). |
| `on_discard` | Triggered when components are discarded during replacement [crates/bevy_ecs/src/component/info.rs:123-125](). |
| `on_remove` | Triggered when a component is explicitly removed [crates/bevy_ecs/src/component/info.rs:126-128](). |
| `on_despawn` | Triggered when an entity holding the component is despawned [crates/bevy_ecs/src/component/info.rs:129-131](). |

Sources: [crates/bevy_ecs/src/component/info.rs:31-37](), [crates/bevy_ecs/src/component/info.rs:116-132]()

### Hook Execution and DeferredWorld

Hooks execute inside a `DeferredWorld` context (accessed via `UnsafeWorldCell::into_deferred`) [crates/bevy_ecs/src/bundle/insert.rs:114-118](). This prevents structural changes from directly invalidating active table references while enabling command queuing or secondary component reads.

Title: Lifecycle Hook Execution via DeferredWorld
```mermaid
sequenceDiagram
    participant B as BundleInserter
    participant W as UnsafeWorldCell
    participant H as ComponentHooks
    participant D as DeferredWorld
    
    B->>W: "as_unsafe_world_cell"
    W->>D: "into_deferred"
    D->>H: "trigger_raw"
    H->>W: "QueueDeferredCommand"
```
Sources: [crates/bevy_ecs/src/bundle/insert.rs:114-128](), [crates/bevy_ecs/src/component/info.rs:116-132]()

---

# Page: Systems and SystemParams

# Systems and SystemParams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_par_iter_many.md
- crates/bevy_ecs/macros/src/lib.rs
- crates/bevy_ecs/src/lib.rs
- crates/bevy_ecs/src/query/fetch.rs
- crates/bevy_ecs/src/query/filter.rs
- crates/bevy_ecs/src/query/iter.rs
- crates/bevy_ecs/src/query/mod.rs
- crates/bevy_ecs/src/query/par_iter.rs
- crates/bevy_ecs/src/query/state.rs
- crates/bevy_ecs/src/schedule/executor/mod.rs
- crates/bevy_ecs/src/schedule/executor/multi_threaded.rs
- crates/bevy_ecs/src/schedule/executor/single_threaded.rs
- crates/bevy_ecs/src/system/adapter_system.rs
- crates/bevy_ecs/src/system/builder.rs
- crates/bevy_ecs/src/system/combinator.rs
- crates/bevy_ecs/src/system/function_system.rs
- crates/bevy_ecs/src/system/mod.rs
- crates/bevy_ecs/src/system/observer_system.rs
- crates/bevy_ecs/src/system/query.rs
- crates/bevy_ecs/src/system/schedule_system.rs
- crates/bevy_ecs/src/system/system.rs
- crates/bevy_ecs/src/system/system_param.rs
- crates/bevy_ecs/src/world/mod.rs
- crates/bevy_ecs/src/world/unsafe_world_cell.rs

</details>





**Purpose**: This page documents the system function architecture in Bevy ECS, including how systems are defined, how they access `World` data through `SystemParam`, and the lifecycle of system parameter initialization and execution.

For information about scheduling systems and execution order, see [App Lifecycle and Schedules](#3.1). For details on `Query` specifically, see [Queries and Filters](#2.4). For `Commands` and deferred operations, see [Commands and Deferred Operations](#2.5).

---

## Overview

Systems are the primary way to define behavior in Bevy ECS. A system is a regular Rust function that can request selective access to [`World`] data through its parameters. Any function whose parameters all implement [`SystemParam`] can be used as a system [crates/bevy_ecs/src/system/mod.rs:5-9]().

```rust
fn update_score_system(
    mut query: Query<(&Player, &mut Score)>,
    mut round: ResMut<Round>,
) {
    for (player, mut score) in &mut query {
        if player.alive {
            score.0 += round.0;
        }
    }
    round.0 += 1;
}
```

Sources: [crates/bevy_ecs/src/system/mod.rs:5-35]()

---

## System Function Conversion

Title: "SystemFunctionConversion"
```mermaid
graph TB
    UserFn["\"fn update_score_system()\""]
    IntoSystem["\"IntoSystem::into_system()\""]
    FunctionSystem["\"FunctionSystem\""]
    SystemMeta["\"SystemMeta\""]
    ParamState["\"SystemParam::State\""]
    World["\"World\""]

    UserFn -->|"IntoSystem::into_system"| IntoSystem
    IntoSystem -->|"crates/bevy_ecs/src/system/mod.rs"| FunctionSystem
    FunctionSystem -->|"crates/bevy_ecs/src/system/function_system.rs"| SystemMeta
    FunctionSystem -->|"stores"| ParamState
    FunctionSystem -->|"run()"| World
    World -->|"get_param()"| ParamState
    ParamState -->|"returns"| UserFn
```

The [`IntoSystem`] trait converts user functions into [`System`] implementations [crates/bevy_ecs/src/system/mod.rs:181-186](). The `FunctionSystem` struct wraps the function along with [`SystemMeta`] (metadata like name and access patterns) and cached parameter state [crates/bevy_ecs/src/system/function_system.rs:31-58]().

Sources: [crates/bevy_ecs/src/system/mod.rs:181-186](), [crates/bevy_ecs/src/system/function_system.rs:31-58]()

---

## SystemParam Trait

The [`SystemParam`] trait defines how a type can be used as a system parameter. It handles initialization, access registration, validation, and data retrieval [crates/bevy_ecs/src/system/system_param.rs:39-44]().

Title: "SystemParamLifecycleMethods"
```mermaid
graph LR
    subgraph "SystemParamTraitMethods"
        InitState["\"init_state(world)\""]
        InitAccess["\"init_access(state, meta)\""]
        ValidateParam["\"validate_param(state, world)\""]
        GetParam["\"get_param(state, world, tick)\""]
        Apply["\"apply(state, world)\""]
        Queue["\"queue(state, world)\""]
    end
    
    InitState -->|"once"| InitAccess
    InitAccess -->|"each run"| ValidateParam
    ValidateParam -->|"if valid"| GetParam
    GetParam -->|"after run"| Apply
    Apply -->|"or"| Queue
```

### Associated Types

| Type | Description |
|------|-------------|
| `State` | Persistent data stored between system runs (`Send + Sync + 'static`) [crates/bevy_ecs/src/system/system_param.rs:223]() |
| `Item<'w, 's>` | The actual parameter type with specific lifetimes (`'w` for world data, `'s` for state data) [crates/bevy_ecs/src/system/system_param.rs:226]() |

Sources: [crates/bevy_ecs/src/system/system_param.rs:39-230]()

---

## Common SystemParam Implementations

Title: "CommonSystemParamImplementations"
```mermaid
graph TB
    subgraph "ReadOnlyParameters"
        Query_RO["\"Query<&T, F>\""]
        Res["\"Res<T>\""]
        NonSend_RO["\"NonSend<T>\""]
    end
    
    subgraph "MutableParameters"
        Query_Mut["\"Query<&mut T, F>\""]
        ResMut["\"ResMut<T>\""]
        NonSend_Mut["\"NonSendMut<T>\""]
        Commands["\"Commands\""]
    end
    
    subgraph "SpecialParameters"
        Local["\"Local<T>\""]
        ParamSet["\"ParamSet<T>\""]
        Tuples["\"(P1, P2, ... P16)\""]
    end
    
    SystemParam["\"SystemParam Trait\""]
    
    Query_RO --> SystemParam
    Res --> SystemParam
    NonSend_RO --> SystemParam
    Query_Mut --> SystemParam
    ResMut --> SystemParam
    Commands --> SystemParam
    Local --> SystemParam
    ParamSet --> SystemParam
    Tuples --> SystemParam
```

### Parameter Categories

| Category | Examples | State Type |
|----------|----------|------------|
| Component Access | `Query<&T>`, `Query<&mut T>` | [`QueryState<D, F>`] [crates/bevy_ecs/src/system/system_param.rs:341]() |
| Resources | `Res<T>`, `ResMut<T>` | [`ComponentId`] [crates/bevy_ecs/src/system/system_param.rs:748]() |
| Deferred Operations | `Commands`, `Deferred<T>` | `FetchState` (wraps `CommandQueue`) [crates/bevy_ecs/src/system/commands/mod.rs:106]() |
| System-Local State | `Local<T>` | `SyncCell<T>` [crates/bevy_ecs/src/system/system_param.rs:1141]() |
| Conflict Resolution | `ParamSet<T>` | `T::State` [crates/bevy_ecs/src/system/system_param.rs:508]() |

Sources: [crates/bevy_ecs/src/system/system_param.rs:53-85](), [crates/bevy_ecs/src/system/mod.rs:89-120]()

---

## Query SystemParam

[`Query<D, F>`] is the most common system parameter, providing filtered access to components [crates/bevy_ecs/src/system/query.rs:22-36]().

Title: "QueryParameterStructureAndDataFlow"
```mermaid
graph TB
    Query["\"Query<D, F>\""]
    QueryState["\"QueryState<D, F>\""]
    
    subgraph "QueryStateContents"
        FetchState["\"D::State\""]
        FilterState["\"F::State\""]
        ComponentAccess["\"FilteredAccess\""]
        MatchedArchetypes["\"matched_archetypes\""]
    end
    
    Query -->|"contains"| QueryState
    QueryState --> FetchState
    QueryState --> FilterState
    QueryState --> ComponentAccess
    QueryState --> MatchedArchetypes
    
    UnsafeWorldCell["\"UnsafeWorldCell\""]
    QueryState -->|"iter with"| UnsafeWorldCell
    UnsafeWorldCell -->|"yields"| QueryItem["\"QueryItem<D>\""]
```

### Query Implementation

The `Query` [`SystemParam`] implementation:
1. **State**: [`QueryState<D, F>`] - stores metadata about matched archetypes/tables [crates/bevy_ecs/src/query/state.rs:79-107]().
2. **init_state**: Creates [`QueryState`] using `QueryState::new()` [crates/bevy_ecs/src/system/system_param.rs:343-345]().
3. **init_access**: Validates no conflicts with other parameters via `state.init_access()` [crates/bevy_ecs/src/system/system_param.rs:347-356]().
4. **get_param**: Returns `Query<'w, 's, D, F>` wrapper around state and world [crates/bevy_ecs/src/system/system_param.rs:364-373]().

Sources: [crates/bevy_ecs/src/system/query.rs:22-197](), [crates/bevy_ecs/src/query/state.rs:79-115](), [crates/bevy_ecs/src/system/system_param.rs:340-373]()

---

## Resource SystemParam

[`Res<T>`] and [`ResMut<T>`] provide access to singleton resources stored in the [`World`] [crates/bevy_ecs/src/system/system_param.rs:6]().

Title: "ResourceAccessThroughComponentId"
```mermaid
graph LR
    subgraph "ResourceSystemParam"
        ResParam["\"Res<T> or ResMut<T>\""]
        State["\"ComponentId\""]
    end
    
    World["\"World\""]
    ResourceEntities["\"resource_entities\""]
    Entity["\"Resource Entity\""]
    
    ResParam -->|"init_state"| State
    State -->|"get_param"| World
    World -->|"lookup"| ResourceEntities
    ResourceEntities -->|"finds"| Entity
    Entity -->|"read component"| ResParam
```

Resources are implemented as components on special entities [crates/bevy_ecs/src/world/mod.rs:96-105](). The [`ComponentId`] serves as the state, and resources are accessed by looking up the entity in `resource_entities` [crates/bevy_ecs/src/world/mod.rs:102]().

### Resource Implementation Details

| Method | Behavior |
|--------|----------|
| `init_state` | Calls `world.components().register_resource::<T>()` [crates/bevy_ecs/src/system/system_param.rs:748]() |
| `init_access` | Adds read access for [`ComponentId`] with `IS_RESOURCE` filter [crates/bevy_ecs/src/system/system_param.rs:751]() |
| `validate_param` | Checks if resource entity exists and contains component [crates/bevy_ecs/src/system/system_param.rs:766]() |
| `get_param` | Retrieves component pointer and ticks from resource entity [crates/bevy_ecs/src/system/system_param.rs:778]() |

Sources: [crates/bevy_ecs/src/system/system_param.rs:740-823](), [crates/bevy_ecs/src/world/mod.rs:96-110]()

---

## Commands SystemParam

[`Commands`] queues structural changes (spawn, insert, remove) for deferred execution [crates/bevy_ecs/src/system/commands/mod.rs:37-48]().

Title: "CommandsParameterStructureAndDeferredExecution"
```mermaid
graph TB
    Commands["\"Commands\""]
    
    subgraph "CommandsState"
        DeferredQueue["\"Deferred<CommandQueue>\""]
        EntityAllocator["\"EntityAllocator\""]
        Entities["\"Entities\""]
    end
    
    Commands --> DeferredQueue
    Commands --> EntityAllocator
    Commands --> Entities
    
    subgraph "CommandQueueExecution"
        CommandQueue["\"CommandQueue\""]
        ApplyDeferred["\"ApplyDeferred\""]
        World["\"World\""]
    end
    
    DeferredQueue -->|"stores"| CommandQueue
    CommandQueue -->|"executed by"| ApplyDeferred
    ApplyDeferred -->|"applies to"| World
```

### Commands Lifecycle

1. **System Execution**: Commands are queued to [`CommandQueue`] [crates/bevy_ecs/src/system/commands/mod.rs:37-48]().
2. **Apply Phase**: [`ApplyDeferred`] system runs (inserted automatically by scheduler) [crates/bevy_ecs/src/system/commands/mod.rs:41-42]().
3. **Command Execution**: Each command is applied to the [`World`] in order [crates/bevy_ecs/src/system/commands/mod.rs:70-75]().

Sources: [crates/bevy_ecs/src/system/commands/mod.rs:37-134](), [crates/bevy_ecs/src/world/mod.rs:114-126]()

---

## Local SystemParam

[`Local<T>`] provides per-system persistent state that survives across runs [crates/bevy_ecs/src/system/system_param.rs:1140-1145]().

Title: "LocalParameterInitializationAndAccess"
```mermaid
graph TB
    Local["\"Local<T>\""]
    State["\"SyncCell<T>\""]
    FromWorld["\"FromWorld::from_world\""]
    
    InitState["\"init_state()\""]
    GetParam["\"get_param()\""]
    
    InitState -->|"creates"| State
    FromWorld -->|"initializes"| State
    State -->|"returns &mut T"| GetParam
    Local -->|"provides access"| GetParam
```

[`Local<T>`] state persists between system runs but is not shared between systems [crates/bevy_ecs/src/system/system_param.rs:1140-1145](). The value is initialized once using [`FromWorld`] or `Default` [crates/bevy_ecs/src/system/system_param.rs:1158-1165]().

Sources: [crates/bevy_ecs/src/system/system_param.rs:1140-1200]()

---

## ParamSet

[`ParamSet`] allows mutually exclusive [`SystemParam`]s to coexist in a single system by ensuring only one is accessed at a time [crates/bevy_ecs/src/system/system_param.rs:507-515]().

Title: "ParamSetResolvesConflictingParameterAccess"
```mermaid
graph TB
    subgraph "ProblemConflictingQueries"
        Query1["\"Query<&mut Health>\""]
        Query2["\"Query<&mut Health>\""]
        Conflict["\"Panic: Simultaneous Access\""]
    end
    
    subgraph "SolutionParamSet"
        ParamSet["\"ParamSet<(Query1, Query2)>\""]
        P0["\"set.p0()\""]
        P1["\"set.p1()\""]
        Exclusive["\"Exclusive access per call\""]
    end
    
    Query1 --> Conflict
    Query2 --> Conflict
    
    ParamSet --> P0
    ParamSet --> P1
    P0 --> Exclusive
    P1 --> Exclusive
```

The implementation uses Rust's borrow checker: `p0()` takes `&mut self`, so you cannot call `p1()` while holding the result of `p0()` [crates/bevy_ecs/src/system/system_param.rs:507-550]().

Sources: [crates/bevy_ecs/src/system/system_param.rs:507-733]()

---

## SystemParam Lifecycle Phases

Title: "SystemParamLifecycleAcrossSystemInitializationAndExecution"
```mermaid
sequenceDiagram
    participant App
    participant System
    participant State as SystemParam::State
    participant World
    
    Note over App,World: Initialization Phase
    App->>System: add_systems(my_system)
    System->>State: init_state(world)
    State-->>System: Store State
    System->>State: init_access(system_meta)
    State->>System: Register accesses
    
    Note over App,World: Execution Phase (each run)
    App->>System: run()
    System->>State: validate_param(world)
    State-->>System: Ok or Err
    System->>State: get_param(world, tick)
    State->>World: Access data
    World-->>State: Data references
    State-->>System: Parameter value
    System->>System: Execute function
    
    Note over App,World: Cleanup Phase
    System->>State: apply(world)
    State->>World: Flush deferred changes
```

Sources: [crates/bevy_ecs/src/system/system_param.rs:39-230](), [crates/bevy_ecs/src/system/system.rs:1-100]()

---

## Key Code Entities

| Entity | Location | Description |
|--------|----------|-------------|
| [`SystemParam`] | [crates/bevy_ecs/src/system/system_param.rs:39]() | Core trait for system parameters |
| [`Query<D, F>`] | [crates/bevy_ecs/src/system/query.rs:22]() | Component query parameter |
| [`QueryState<D, F>`] | [crates/bevy_ecs/src/query/state.rs:79]() | Cached query state |
| [`Commands`] | [crates/bevy_ecs/src/system/commands/mod.rs:37]() | Deferred operation queue |
| `FunctionSystem` | [crates/bevy_ecs/src/system/function_system.rs:31]() | System implementation for functions |
| [`SystemMeta`] | [crates/bevy_ecs/src/system/function_system.rs:31]() | System metadata and access tracking |
| [`IntoSystem`] | [crates/bevy_ecs/src/system/mod.rs:181]() | Conversion trait for system functions |
| [`ParamSet`] | [crates/bevy_ecs/src/system/system_param.rs:507]() | Mutually exclusive parameters |
| [`Local<T>`] | [crates/bevy_ecs/src/system/system_param.rs:1140]() | Per-system state |
| [`Res<T>`] / [`ResMut<T>`] | [crates/bevy_ecs/src/system/system_param.rs:6]() | Resource access |

Sources: [crates/bevy_ecs/src/system/system_param.rs](), [crates/bevy_ecs/src/system/function_system.rs](), [crates/bevy_ecs/src/system/mod.rs]()

---

# Page: Queries and Filters

# Queries and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_par_iter_many.md
- crates/bevy_asset/src/asset_changed.rs
- crates/bevy_ecs/macros/src/lib.rs
- crates/bevy_ecs/macros/src/query_data.rs
- crates/bevy_ecs/macros/src/query_filter.rs
- crates/bevy_ecs/macros/src/world_query.rs
- crates/bevy_ecs/src/component/constants.rs
- crates/bevy_ecs/src/entity_disabling.rs
- crates/bevy_ecs/src/lib.rs
- crates/bevy_ecs/src/query/access.rs
- crates/bevy_ecs/src/query/builder.rs
- crates/bevy_ecs/src/query/fetch.rs
- crates/bevy_ecs/src/query/filter.rs
- crates/bevy_ecs/src/query/iter.rs
- crates/bevy_ecs/src/query/mod.rs
- crates/bevy_ecs/src/query/par_iter.rs
- crates/bevy_ecs/src/query/state.rs
- crates/bevy_ecs/src/query/world_query.rs
- crates/bevy_ecs/src/resource.rs
- crates/bevy_ecs/src/system/builder.rs
- crates/bevy_ecs/src/system/mod.rs
- crates/bevy_ecs/src/system/query.rs
- crates/bevy_ecs/src/system/system_param.rs
- crates/bevy_ecs/src/world/entity_access/component_fetch.rs
- crates/bevy_ecs/src/world/entity_access/entity_mut.rs
- crates/bevy_ecs/src/world/entity_access/entity_ref.rs
- crates/bevy_ecs/src/world/entity_access/except.rs
- crates/bevy_ecs/src/world/entity_access/filtered.rs
- crates/bevy_ecs/src/world/entity_access/mod.rs
- crates/bevy_ecs/src/world/mod.rs
- crates/bevy_ecs/src/world/unsafe_world_cell.rs
- examples/ecs/dynamic.rs

</details>



This page documents Bevy's query system, which provides selective access to component data stored in the `World`. Queries enable systems to iterate over entities and their components without requiring direct `World` access. For information about using queries as system parameters, see [Systems and SystemParams](#2.3). For entity-level component access patterns, see [World and Entity Management](#2.1).

## Overview and Core Concepts

The query system provides selective access to component data through the `Query<D, F>` system parameter:
- **`D` (QueryData)**: Type implementing the `QueryData` trait — specifies what data to fetch. Only entities matching this data generate an item [crates/bevy_ecs/src/system/query.rs:29-32]().
- **`F` (QueryFilter)**: Type implementing the `QueryFilter` trait — an optional set of conditions to determine whether query items should be kept or discarded (defaults to `()`) [crates/bevy_ecs/src/system/query.rs:33-36]().

### Query System Architecture

```mermaid
graph TB
    subgraph "SystemParameter"
        Query["Query&lt;D, F&gt;"]
    end
    
    subgraph "QueryStateCachedData"
        QueryState["QueryState&lt;D, F&gt;"]
        matched_tables["matched_tables: FixedBitSet"]
        matched_archetypes["matched_archetypes: FixedBitSet"]
        matched_storage_ids["matched_storage_ids: Vec&lt;StorageId&gt;"]
        fetch_state["fetch_state: D::State"]
        filter_state["filter_state: F::State"]
        component_access["component_access: FilteredAccess"]
        is_dense["is_dense: bool"]
    end
    
    subgraph "WorldQueryImplementations"
        QueryData_impls["RefT, MutT, Entity,<br/>Ref&lt;T&gt;, Mut&lt;T&gt;,<br/>Option&lt;D&gt;, TupleD1D2"]
        QueryFilter_impls["With&lt;T&gt;, Without&lt;T&gt;,<br/>Added&lt;T&gt;, Changed&lt;T&gt;,<br/>Or&lt;TupleF1F2&gt;"]
    end
    
    subgraph "WorldStorage"
        Archetypes["Archetypes"]
        Tables["Tables"]
        ComponentSparseSet["ComponentSparseSet"]
    end
    
    Query --> QueryState
    QueryState --> matched_tables
    QueryState --> matched_archetypes
    QueryState --> matched_storage_ids
    QueryState --> fetch_state
    QueryState --> filter_state
    QueryState --> component_access
    QueryState --> is_dense
    
    fetch_state -.-> QueryData_impls
    filter_state -.-> QueryFilter_impls
    
    matched_tables -.-> Tables
    matched_archetypes -.-> Archetypes
    matched_storage_ids -.-> Tables
    matched_storage_ids -.-> Archetypes
```

Sources: [crates/bevy_ecs/src/system/query.rs:22-42](), [crates/bevy_ecs/src/query/state.rs:75-101]()

## Query System Parameter

The `Query<D, F>` type is implemented as a `SystemParam` that provides access to the underlying `QueryState` [crates/bevy_ecs/src/system/query.rs:22-24](). When a system runs, the query parameter gives access to all entities that match both the data requirements (`D`) and filter conditions (`F`) [crates/bevy_ecs/src/system/query.rs:27-36]().

### Query Lifecycle

```mermaid
graph LR
    subgraph "SystemDeclaration"
        System["fn my_system(query: Query&lt;RefComponent, WithMarker&gt;)"]
    end
    
    subgraph "SystemParamImplementation"
        State["QueryState&lt;D, F&gt;"]
        InitState["init_state()<br/>Creates QueryState"]
        GetParam["get_param()<br/>Returns Query"]
    end
    
    subgraph "QueryExecution"
        QueryIter["query.iter()<br/>or query.iter_mut()"]
        QueryIterType["QueryIter&lt;D, F&gt;<br/>Iterator over matches"]
    end
    
    System --> InitState
    InitState --> State
    State --> GetParam
    GetParam --> QueryIter
    QueryIter --> QueryIterType
```

Sources: [crates/bevy_ecs/src/system/query.rs:21-60](), [crates/bevy_ecs/src/query/state.rs:116-120]()

### Query Access Checking

When a query is initialized as a system parameter, its component access is registered with the system's metadata. This allows the scheduler to detect conflicts and safely parallelize systems [crates/bevy_ecs/src/query/state.rs:86-91]().

| Access Type | Example | Conflict Behavior |
|------------|---------|-------------------|
| Immutable component | `Query<&ComponentA>` | Can run in parallel with other immutable accesses |
| Mutable component | `Query<&mut ComponentA>` | Conflicts with any other access to `ComponentA` |
| Filtered immutable | `Query<&ComponentA, With<ComponentB>>` | Can run in parallel with other immutable accesses |
| Entity-only | `Query<Entity>` | No component access, highly parallel |

Sources: [crates/bevy_ecs/src/query/state.rs:86-91](), [crates/bevy_ecs/src/query/mod.rs:19-29]()

## QueryData Trait

The `QueryData` trait defines types that can be fetched from entities [crates/bevy_ecs/src/query/fetch.rs:27-30](). It is implemented for component references, entity identifiers, and combinations thereof [crates/bevy_ecs/src/query/fetch.rs:31-61]().

### Trait Derivation
Query design can be structured by deriving `QueryData` for custom structs [crates/bevy_ecs/src/query/fetch.rs:65-68](). This creates additional internal structs like `XItem` and `XReadOnly` [crates/bevy_ecs/src/query/fetch.rs:107-117](). To support mutable access, the `#[query_data(mutable)]` attribute must be used [crates/bevy_ecs/src/query/fetch.rs:135-150]().

### QueryData Implementations

```mermaid
graph TB
    subgraph "QueryDataImplementations"
        ComponentRef["RefT<br/>Immutable component access"]
        ComponentMut["MutT<br/>Mutable component access"]
        EntityType["Entity<br/>Entity identifier"]
        EntityLocation["EntityLocation<br/>Archetype and row"]
        RefType["Ref&lt;T&gt;<br/>With change detection"]
        MutType["Mut&lt;T&gt;<br/>Mutable with change detection"]
        OptionType["Option&lt;D&gt;<br/>Optional data"]
        TupleType["TupleD1D2<br/>Multiple data items"]
        HasType["Has&lt;T&gt;<br/>Boolean presence check"]
    end
    
    subgraph "TraitRequirements"
        WorldQuery["WorldQuery trait<br/>Base query functionality"]
        State["type State<br/>Cached component IDs"]
        Item["type Item&lt;'w, 's&gt;<br/>Returned item type"]
        ReadOnly["type ReadOnly<br/>Read-only variant"]
    end
    
    ComponentRef --> WorldQuery
    ComponentMut --> WorldQuery
    EntityType --> WorldQuery
    RefType --> WorldQuery
    MutType --> WorldQuery
    OptionType --> WorldQuery
    TupleType --> WorldQuery
    HasType --> WorldQuery
    
    WorldQuery --> State
    WorldQuery --> Item
    WorldQuery --> ReadOnly
```

Sources: [crates/bevy_ecs/src/query/fetch.rs:25-176](), [crates/bevy_ecs/macros/src/query_data.rs:124-169]()

### Common QueryData Types

| Type | Description | Use Case |
|------|-------------|----------|
| `&T` | Immutable component reference | Read component data [crates/bevy_ecs/src/query/fetch.rs:31](). |
| `&mut T` | Mutable component reference | Modify component data [crates/bevy_ecs/src/query/fetch.rs:31](). |
| `Entity` | Entity identifier | Track which entity is being processed [crates/bevy_ecs/src/query/fetch.rs:38](). |
| `Ref<T>` | Component with change detection | Check if component changed [crates/bevy_ecs/src/query/fetch.rs:55](). |
| `Mut<T>` | Mutable with change detection | Modify and track changes [crates/bevy_ecs/src/query/fetch.rs:58](). |
| `Has<T>` | Presence boolean | Check if entity has component without fetching it [crates/bevy_ecs/src/query/fetch.rs:60](). |
| `Option<&T>` | Optional component | Handle entities that may not have component [crates/bevy_ecs/src/query/fetch.rs:50](). |
| `(D1, D2, ...)` | Tuple of query data | Access multiple components at once [crates/bevy_ecs/src/query/fetch.rs:33](). |

Sources: [crates/bevy_ecs/src/query/fetch.rs:25-100](), [crates/bevy_ecs/src/system/query.rs:62-230]()

## QueryFilter Trait

The `QueryFilter` trait restricts which entities are returned by a query [crates/bevy_ecs/src/query/filter.rs:15-18](). All filters implement `WorldQuery` with read-only access and provide a `filter_fetch` method [crates/bevy_ecs/src/query/filter.rs:84-113]().

### Filter Types and Characteristics

| Filter | Archetypal | Description |
|--------|-----------|-------------|
| `With<T>` | Yes | Has component `T` [crates/bevy_ecs/src/query/filter.rs:115](). |
| `Without<T>` | Yes | Lacks component `T` [crates/bevy_ecs/src/query/filter.rs:163](). |
| `Added<T>` | No | `T` was added since last run [crates/bevy_ecs/src/query/filter.rs:210](). |
| `Changed<T>` | No | `T` was modified since last run [crates/bevy_ecs/src/query/filter.rs:257](). |
| `Or<(F1, F2)>` | Depends | Any filter matches [crates/bevy_ecs/src/query/filter.rs:360](). |

Sources: [crates/bevy_ecs/src/query/filter.rs:15-113]()

## QueryState — Query Result Caching

`QueryState<D, F>` caches which archetypes and tables match the query [crates/bevy_ecs/src/query/state.rs:58-63](). It uses `FixedBitSet` for efficient matching [crates/bevy_ecs/src/query/state.rs:83-85]().

### QueryState Fields

| Field | Type | Purpose |
|-------|------|---------|
| `matched_tables` | `FixedBitSet` | Bit set of matching `TableId`s [crates/bevy_ecs/src/query/state.rs:83](). |
| `matched_archetypes` | `FixedBitSet` | Bit set of matching `ArchetypeId`s [crates/bevy_ecs/src/query/state.rs:85](). |
| `matched_storage_ids` | `Vec<StorageId>` | Ordered list for iteration [crates/bevy_ecs/src/query/state.rs:93](). |
| `is_dense` | `bool` | True if iterating tables, false if archetypes [crates/bevy_ecs/src/query/state.rs:96](). |

**Dense vs Sparse Iteration**
Dense iteration iterates over tables, which is cache-friendly. It is used when both `D::IS_DENSE` and `F::IS_DENSE` are true [crates/bevy_ecs/src/query/state.rs:36-41]().

Sources: [crates/bevy_ecs/src/query/state.rs:34-101]()

## Query Iteration

Queries provide several ways to iterate over results, including parallel iteration.

### Iteration Patterns

| Method | Type | Description |
|--------|------|-------------|
| `iter()` | `QueryIter` | Standard iterator [crates/bevy_ecs/src/query/iter.rs:31](). |
| `par_iter()` | `QueryParIter` | Parallel iterator using `ComputeTaskPool` [crates/bevy_ecs/src/query/par_iter.rs:17](). |
| `iter_many()` | `QueryManyIter` | Iterates over a specific list of entities [crates/bevy_ecs/src/query/iter.rs:362](). |
| `iter_combinations()` | `QueryCombinationIter` | Unique combinations of entities [crates/bevy_ecs/src/query/iter.rs:260](). |
| `fetch_next()` | `Option<D::Item>` | Manual iteration for non-`IterQueryData` [crates/bevy_ecs/src/query/iter.rs:158-168](). |

Sources: [crates/bevy_ecs/src/query/iter.rs:31-362](), [crates/bevy_ecs/src/query/par_iter.rs:13-33]()

## Implementation Details

### StorageId Union
The `StorageId` union minimizes memory usage by storing either a `TableId` or `ArchetypeId` without a discriminator, as a single `QueryState` only uses one type at a time [crates/bevy_ecs/src/query/state.rs:42-54]().

### StorageId Layout

```mermaid
graph LR
    subgraph "StorageIdUnion"
        Union["union StorageId"]
        TableVariant["table_id: TableId"]
        ArchetypeVariant["archetype_id: ArchetypeId"]
    end
    
    subgraph "UsageLogic"
        IsDense["QueryState.is_dense"]
        TableVariant -- "if true" --> IsDense
        ArchetypeVariant -- "if false" --> IsDense
    end
```

Sources: [crates/bevy_ecs/src/query/state.rs:34-54]()

### WorldQuery Safety
The `WorldQuery` trait is unsafe to implement. Implementors must ensure that component access is correctly reported to avoid data races [crates/bevy_ecs/src/query/world_query.rs:14-44](). Specifically, `update_component_access` must accurately reflect all components accessed by `fetch` or `filter_fetch` [crates/bevy_ecs/src/query/world_query.rs:20-22]().

Sources: [crates/bevy_ecs/src/query/world_query.rs:1-120]()

---

# Page: Commands and Deferred Operations

# Commands and Deferred Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_ecs/world/commands.rs
- crates/bevy_ecs/src/entity/clone_entities.rs
- crates/bevy_ecs/src/error/bevy_error.rs
- crates/bevy_ecs/src/error/command_handling.rs
- crates/bevy_ecs/src/error/handler.rs
- crates/bevy_ecs/src/error/mod.rs
- crates/bevy_ecs/src/observer/mod.rs
- crates/bevy_ecs/src/observer/runner.rs
- crates/bevy_ecs/src/relationship/mod.rs
- crates/bevy_ecs/src/system/commands/command.rs
- crates/bevy_ecs/src/system/commands/entity_command.rs
- crates/bevy_ecs/src/system/commands/mod.rs
- crates/bevy_ecs/src/system/system_registry.rs
- crates/bevy_ecs/src/world/command_queue.rs
- crates/bevy_ecs/src/world/deferred_world.rs
- examples/ecs/error_handling.rs

</details>



This page documents Bevy's `Commands` system for deferred structural modifications to the `World`. Commands provide a way to queue operations like entity spawning, component insertion, and resource manipulation that will be applied later in batch, avoiding the need for immediate exclusive `World` access during system execution.

For information about the broader system execution model, see [2.3. Systems and SystemParams](). For details on entity management outside of Commands, see [2.1. World and Entity Management]().

## Purpose and Overview

**Commands** enable systems to queue structural changes to the `World` without requiring exclusive `&mut World` access during system execution. This is essential for Bevy's parallel system execution model, where multiple systems run concurrently with read/write access to disjoint components (`[crates/bevy_ecs/src/system/commands/command.rs:23-52]()`).

Structural changes include:
- Spawning and despawning entities (`[crates/bevy_ecs/src/system/commands/command.rs:133-186]()`)
- Inserting and removing components (`[crates/bevy_ecs/src/system/commands/entity_command.rs:144-201]()`)
- Inserting and removing resources (`[crates/bevy_ecs/src/system/commands/command.rs:163-186]()`)
- Running arbitrary `World` mutations via custom types implementing [`Command`] (`[crates/bevy_ecs/src/system/commands/command.rs:23-62]()`)

These operations require exclusive `World` access because they modify the `World`'s archetype graph, entity metadata, or resource storage. By deferring these operations through `Commands`, systems can maintain high parallelism while ensuring that structural changes happen at deterministic synchronization points.

Sources: `[crates/bevy_ecs/src/system/commands/command.rs:23-62]`, `[crates/bevy_ecs/src/world/command_queue.rs:42-56]()`

## Core Architecture

### Commands SystemParam Mechanics

The `Commands` type provides the user-facing API while delegating storage to a `CommandQueue` (`[crates/bevy_ecs/src/world/command_queue.rs:42-56]()`). In systems, this is wrapped in a `Deferred<'s, CommandQueue>`, which provides a thread-local queue that is eventually flushed into the `World`.

Title: "Commands System Architecture"
```mermaid
graph TB
    subgraph "SystemParamLayer"
    SystemFn["fn my_system(commands: Commands)"] --> CommandsParam["Commands<'w, 's>"]
    end
    
    subgraph "CommandsStructure"
    CommandsParam --> QueueField["queue: Deferred<'s, CommandQueue>"]
    CommandsParam --> EntitiesField["entities: &'w Entities"]
    CommandsParam --> AllocatorField["allocator: &'w EntityAllocator"]
    end
    
    subgraph "QueueStorage"
    CommandQueueType["CommandQueue"] --> BytesField["bytes: Vec<MaybeUninit<u8>>"]
    CommandQueueType --> CallerField["caller: MaybeLocation"]
    end
    
    subgraph "ApplicationPhase"
    ApplyDeferredSystem["ApplyDeferred"] --> SystemApply["System::apply_deferred()"]
    SystemApply --> QueueApply["CommandQueue::apply()"]
    QueueApply --> WorldMutRef["&mut World"]
    end
```
Sources: `[crates/bevy_ecs/src/system/commands/mod.rs:104-114]`, `[crates/bevy_ecs/src/world/command_queue.rs:42-56]()`

### Key Types

| Type | Purpose | Location |
|------|---------|----------|
| `Commands<'w, 's>` | User-facing API for queueing commands. | `[crates/bevy_ecs/src/system/commands/mod.rs:104-114]()` |
| `CommandQueue` | Owned queue wrapper, used in system state. | `[crates/bevy_ecs/src/world/command_queue.rs:42-56]()` |
| `EntityCommands` | API for commands targeted at a specific entity. | `[crates/bevy_ecs/src/system/commands/entity_command.rs:29-34]()` |
| `Deferred<'s, T>` | `SystemParam` for wrapping deferred data like `CommandQueue`. | `[crates/bevy_ecs/src/system/commands/mod.rs:104-111]()` |

Sources: `[crates/bevy_ecs/src/system/commands/mod.rs:104-114]`, `[crates/bevy_ecs/src/world/command_queue.rs:42-56]`, `[crates/bevy_ecs/src/system/commands/entity_command.rs:29-34]()`

## CommandQueue Implementation

`CommandQueue` stores commands as type-erased bytes with associated function pointers (`[crates/bevy_ecs/src/world/command_queue.rs:25-56]()`). This enables storing heterogeneous command types in a contiguous buffer without heap allocation per individual command.

### Memory Layout

Title: "CommandQueue Memory Layout"
```mermaid
graph TB
    subgraph "ByteVector"
    MetaNode["[0] CommandMeta"] --> DataNode["[sizeof(CommandMeta)] Command data"]
    DataNode --> NextMeta["[...] CommandMeta"]
    NextMeta --> NextData["[...] Command data"]
    end
    
    subgraph "CommandMetaStruct"
    MetaFn["consume_command_and_get_size: unsafe fn(OwningPtr<Unaligned>, Option<&mut World>, &mut usize)"]
    end
```
Sources: `[crates/bevy_ecs/src/world/command_queue.rs:25-56]()`

## The Command and EntityCommand Traits

The `Command` trait defines types that can be queued and later applied to the `World` (`[crates/bevy_ecs/src/system/commands/command.rs:53-62]()`).

Title: "Command Trait and Implementations"
```mermaid
graph TB
    subgraph "CommandTraitDef"
    CommandTrait["pub trait Command: Send + 'static"] --> ApplyFn["fn apply(self, world: &mut World) -> Self::Out"]
    end
    
    subgraph "AutomaticImplementations"
    ClosureImpl["FnOnce(&mut World)"] -.->|implements| CommandTrait
    end
    
    subgraph "EntityCommandTraitDef"
    EntityCommandTrait["pub trait EntityCommand: Send + 'static"] --> EntityApplyFn["fn apply(self, entity: EntityWorldMut) -> Self::Out"]
    end
```
Sources: `[crates/bevy_ecs/src/system/commands/command.rs:53-127]`, `[crates/bevy_ecs/src/system/commands/entity_command.rs:88-107]()`

### Command Trait Definition

The `Command` trait requires `Send + 'static` bounds and an `apply` method that receives exclusive `World` access (`[crates/bevy_ecs/src/system/commands/command.rs:53-62]()`). Closures of type `FnOnce(&mut World)` automatically implement `Command` (`[crates/bevy_ecs/src/system/commands/command.rs:117-127]()`).

Sources: `[crates/bevy_ecs/src/system/commands/command.rs:53-127]()`

### EntityCommand Trait

`EntityCommand` is a specialized variant for commands that operate on a specific entity (`[crates/bevy_ecs/src/system/commands/entity_command.rs:29-34]()`). These are used via `EntityCommands::queue` (`[crates/bevy_ecs/src/system/commands/entity_command.rs:31]()`).

Sources: `[crates/bevy_ecs/src/system/commands/entity_command.rs:29-107]()`

## Entity Pre-allocation

Entity spawning via `Commands` uses two-phase allocation to provide immediate `Entity` IDs while deferring `World` modifications.

1. **Allocation**: `Commands::spawn` uses the `EntityAllocator` and `Entities` metadata to reserve a new ID immediately.
2. **Spawning**: A structural command is queued that will eventually insert the entity into the `World`'s storage during the flush phase (`[crates/bevy_ecs/src/world/command_queue.rs:122-135]()`).

This allows systems to use the returned `Entity` ID for other commands (like parent/child relationships) in the same frame before the entity technically "exists" in the `World`'s storage.

Sources: `[crates/bevy_ecs/src/world/command_queue.rs:122-135]()`

## Applying Commands: ApplyDeferred

Commands are applied through `ApplyDeferred`, a special system that flushes queued operations (`[crates/bevy_ecs/src/world/command_queue.rs:122-135]()`).

Title: "ApplyDeferred Execution Flow"
```mermaid
graph TB
    subgraph "ScheduleExecution"
    SystemA["system_a(mut commands: Commands)"] --> ApplyDeferredNode["ApplyDeferred"]
    ApplyDeferredNode --> SystemB["system_b(query: Query<Added<MyComponent>>)"]
    end
    
    subgraph "ApplyDeferredImpl"
    ApplyDeferredNode --> RunUnsafe["System::run_unsafe()"]
    RunUnsafe --> WorldFlush["World::flush()"]
    WorldFlush --> CommandQueueApply["CommandQueue::apply()"]
    end
```
Sources: `[crates/bevy_ecs/src/world/command_queue.rs:122-135]()`

## Error Handling System

Bevy provides a robust system for handling errors in both systems and commands, replacing immediate panics with configurable error handling (`[crates/bevy_ecs/src/error/bevy_error.rs:9-24]()`).

### BevyError and Severity

The `BevyError` type represents fallible operations. Each error carries a `Severity` value (`[crates/bevy_ecs/src/error/bevy_error.rs:12-24]()`).

| Severity | Description | Default Action |
|----------|-------------|----------------|
| `Ignore` | Silent error. | Do nothing. |
| `Trace` | Diagnostic trace. | Log at TRACE level. |
| `Debug` | Debugging info. | Log at DEBUG level. |
| `Info` | Informational. | Log at INFO level. |
| `Warning` | Non-critical issue. | Log at WARN level. |
| `Error` | Critical issue. | Log at ERROR level. |
| `Panic` | Unrecoverable state. | Panic. |

Sources: `[crates/bevy_ecs/src/error/bevy_error.rs:9-100]()`

### FallbackErrorHandler

The `FallbackErrorHandler` is a resource that manages unhandled errors. It converts caught panics and unhandled `Result::Err` values into `BevyError` instances. It can be configured to globally change how the engine reacts to different error severities (`[crates/bevy_ecs/src/error/bevy_error.rs:17-24]()`).

Sources: `[crates/bevy_ecs/src/error/bevy_error.rs:17-24]()`

### Panic-to-Error Conversion

Systems that panic are caught by the executor via `catch_unwind` (`[crates/bevy_ecs/src/world/command_queue.rs:139-144]()`). The panic is converted into a `BevyError` and handled accordingly (`[crates/bevy_ecs/src/world/command_queue.rs:139-144]()`). This prevents a single system panic from immediately crashing the entire application, allowing for graceful shutdown or recovery.

Sources: `[crates/bevy_ecs/src/world/command_queue.rs:139-144]()`

### Context Chaining

`BevyError` supports context chaining via context extension methods (`[crates/bevy_ecs/src/error/bevy_error.rs:43-51]()`). This allows developers to add high-level information to errors as they bubble up.

Sources: `[crates/bevy_ecs/src/error/bevy_error.rs:43-51]()`

### Fallible Commands

Commands can return a `Result`. If an error occurs during application, it is routed through the error handling system (`[crates/bevy_ecs/src/system/commands/command.rs:67-103]()`).

1. **Custom Handlers**: Allows providing a custom closure to handle errors for a specific command via `handle_error_with` (`[crates/bevy_ecs/src/system/commands/command.rs:67-84]()`).
2. **Default Handling**: If no handler is provided, the error is passed to the fallback error handler via `handle_error` (`[crates/bevy_ecs/src/system/commands/command.rs:86-103]()`).

Sources: `[crates/bevy_ecs/src/system/commands/command.rs:67-115]()`

---

# Page: Change Detection

# Change Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_filter_table.md
- benches/benches/bevy_ecs/iteration/iter_changed_frag.rs
- benches/benches/bevy_ecs/iteration/iter_changed_simple.rs
- benches/benches/bevy_ecs/iteration/mod.rs
- crates/bevy_ecs/src/change_detection/maybe_location.rs
- crates/bevy_ecs/src/change_detection/mod.rs
- crates/bevy_ecs/src/change_detection/params.rs
- crates/bevy_ecs/src/change_detection/traits.rs
- crates/bevy_ecs/src/component/info.rs
- crates/bevy_ecs/src/component/mod.rs
- crates/bevy_ecs/src/component/register.rs
- crates/bevy_ecs/src/component/required.rs

</details>



Change detection is Bevy's mechanism for efficiently tracking when components are added to entities or when their values are modified. Systems use this information to avoid redundant work by only processing entities whose relevant components have actually changed since the system last ran.

For information about querying entities based on their components, see Queries and Filters. For information about the `Commands` system which defers structural changes, see Commands and Deferred Operations.

Sources: [crates/bevy_ecs/src/world/mod.rs:16-19](), [crates/bevy_ecs/src/lib.rs:67-106]()

## Purpose and Core Mechanism

Change detection operates through a tick-based system where each component instance maintains metadata about when it was added and last modified. Each system tracks when it last executed, enabling queries to efficiently filter for only those entities where relevant changes have occurred since that execution.

The primary entry points for change detection are:
- **Query Filters**: `Added<T>` and `Changed<T>` used in `Query<D, F>` type parameters [crates/bevy_ecs/src/lib.rs:87-87]().
- **Change Detection Wrappers**: `Ref<T>` (immutable) and `Mut<T>` (mutable) query data types [crates/bevy_ecs/src/world/mod.rs:16-17]().
- **Manual Checking**: `DetectChanges` and `DetectChangesMut` traits for programmatic inspection [crates/bevy_ecs/src/change_detection/traits.rs:27-173]().

Sources: [crates/bevy_ecs/src/world/mod.rs:16-19](), [crates/bevy_ecs/src/lib.rs:67-106](), [crates/bevy_ecs/src/change_detection/traits.rs:27-173]()

## Tick System Architecture

The `World` maintains a global change tick system. When a system runs, it compares its `last_run` tick stored in metadata against the ticks stored in the component's storage via `ComponentTicks` and helper structs like `ComponentTicksRef` and `ContiguousComponentTicksRef` [crates/bevy_ecs/src/change_detection/params.rs:17-61]().

Title: "Tick System Architecture and Code Mapping"
```mermaid
graph TB
    World["World (crates/bevy_ecs/src/world/mod.rs)"]
    ComponentTicksRef["ComponentTicksRef (crates/bevy_ecs/src/change_detection/params.rs)"]
    ContiguousComponentTicksRef["ContiguousComponentTicksRef (crates/bevy_ecs/src/change_detection/params.rs)"]
    Tick["Tick (crates/bevy_ecs/src/change_detection/mod.rs)"]
    
    World -->|"tracks change_tick"| Tick
    ComponentTicksRef -->|"holds added/changed references to"| Tick
    ContiguousComponentTicksRef -->|"manages slices of"| Tick
    
    subgraph "Code Entity Space: Storage and Ticks"
        ComponentTicksRef
        ContiguousComponentTicksRef
        Tick
    end
    
    subgraph "Code Entity Space: World"
        World
    end
```

**Figure 1: Tick System Architecture and Code Mapping**

Each component instance stores the tick when it was added and when it was last modified, accessible via immutable and mutable wrappers [crates/bevy_ecs/src/change_detection/params.rs:17-61](). Components can also support summary ticks via `#[component(summary_tick)]` to accelerate iteration over fragmented changes [crates/bevy_ecs/src/component/info.rs:56-58](), [benches/benches/bevy_ecs/iteration/iter_changed_simple.rs:14-15]().

Sources: [crates/bevy_ecs/src/change_detection/params.rs:17-61](), [crates/bevy_ecs/src/component/info.rs:56-58](), [benches/benches/bevy_ecs/iteration/iter_changed_simple.rs:14-15]()

## Change Detection Query Filters

### Added\<T\> Filter

The `Added<T>` filter restricts query results to entities where component `T` was added since the system last ran [crates/bevy_ecs/src/lib.rs:87-87]().

Title: "Added Filter Logic"
```mermaid
graph LR
    Query["Query<D, Added<T>> (crates/bevy_ecs/src/system/query.rs)"]
    Filter["Added<T> (crates/bevy_ecs/src/query/filter.rs)"]
    ComponentTicks["ComponentTicks<added tick>"]
    
    Query --> Filter
    Filter -->|"filter evaluation checks"| ComponentTicks
    
    Check{{"added > last_run"}}
    Filter --> Check
    Check -->|"true"| Include["Include entity"]
    Check -->|"false"| Exclude["Exclude entity"]
```

**Figure 2: Added\<T\> Filter Evaluation**

Sources: [crates/bevy_ecs/src/lib.rs:87-87]()

### Changed\<T\> Filter

The `Changed<T>` filter matches entities where component `T` was either added or modified since the system's last execution [crates/bevy_ecs/src/lib.rs:87-87]().

Title: "Changed Filter Evaluation and Code Mappings"
```mermaid
graph TB
    Query["Query<D, Changed<T>> (crates/bevy_ecs/src/system/query.rs)"]
    QueryState["QueryState<D, F> (crates/bevy_ecs/src/query/state.rs)"]
    QueryIter["QueryIter (crates/bevy_ecs/src/query/iter.rs)"]
    ComponentTicks["ComponentTicks (added, changed)"]
    
    Query --> QueryState
    QueryState --> QueryIter
    QueryIter -->|"evaluates per entity"| ComponentTicks
    
    Check1{{"added > last_run?"}}
    Check2{{"changed > last_run?"}}
    
    ComponentTicks --> Check1
    ComponentTicks --> Check2
    
    Check1 -->|"true"| Include["Match"]
    Check2 -->|"true"| Include
    Check1 -->|"false"| Check2
    Check2 -->|"false"| Exclude["No Match"]
```

**Figure 3: Changed\<T\> Filter Evaluation Logic**

Sources: [crates/bevy_ecs/src/lib.rs:87-87]()

## Change Detection Wrappers and Traits

### Ref\<T\> and DetectChanges
`Ref<T>` provides immutable access to a component while implementing [`DetectChanges`] (defined in `crates/bevy_ecs/src/change_detection/traits.rs`), which exposes methods like `is_added()`, `is_changed()`, and `last_changed()` [crates/bevy_ecs/src/change_detection/traits.rs:27-93]().

| Method | Return Type | Description |
|--------|-------------|-------------|
| `is_added()` | `bool` | Returns `true` if component added since system's last run |
| `is_changed()` | `bool` | Returns `true` if component added or modified since last run |
| `last_changed()` | `Tick` | Returns the tick when component was last modified |

**Table 1: Ref\<T\> Change Detection Methods**

Sources: [crates/bevy_ecs/src/change_detection/traits.rs:27-93]()

### Mut\<T\> and DetectChangesMut
`Mut<T>` provides mutable access and implements [`DetectChangesMut`], allowing manual intervention via methods such as `set_changed()`, `set_if_neq()`, and `bypass_change_detection()` [crates/bevy_ecs/src/change_detection/traits.rs:127-173]().

| Method | Description |
|--------|-------------|
| `set_if_neq(value)` | Only marks changed if new value differs from current |
| `bypass_change_detection()` | Returns `&mut T` without marking as changed |
| `set_changed()` | Manually marks component as changed |

**Table 2: Mut\<T\> Change Control Methods**

Sources: [crates/bevy_ecs/src/change_detection/traits.rs:127-173]()

## System Execution and Tick Management

Title: "System Parameter Lifecycle and Code Entity Bridge"
```mermaid
graph TB
    subgraph "Code Entity Space: System Parameters"
        Init["SystemParam::init_state (crates/bevy_ecs/src/system/system_param.rs)"]
    end
    
    subgraph "Code Entity Space: Queries"
        Query["Query::iter / iter_mut (crates/bevy_ecs/src/system/query.rs)"]
        Fetch["WorldQuery::init_fetch (crates/bevy_ecs/src/query/world_query.rs)"]
    end
    
    subgraph "Code Entity Space: Change Tracking"
        Update["SystemChangeTick update (crates/bevy_ecs/src/system/mod.rs)"]
    end
    
    Init --> Query
    Query --> Fetch
    Fetch --> Update
    
    WorldTick["World change_tick (crates/bevy_ecs/src/world/mod.rs)"] -.->|"captures time"| Init
    WorldTick -.->|"advances"| Update
```

**Figure 4: System Tick Lifecycle Bridge**

Each system receives the relevant ticks when executed, managed by system parameters and query fetch initialization [crates/bevy_ecs/src/query/world_query.rs:73-78]().

Sources: [crates/bevy_ecs/src/query/world_query.rs:73-78](), [crates/bevy_ecs/src/system/system_param.rs:1-20]()

## Performance Considerations, Tick Wrapping, and Summary Ticks

Change detection filters (`Added<T>`, `Changed<T>`) require per-entity checks during iteration in `QueryIter` rather than archetype-level skipping, because modification states vary between entities within the same archetype. To prevent tick overflow and false positives over long run times, Bevy defines `CHECK_TICK_THRESHOLD` (518,400,000 ticks) and `MAX_CHANGE_AGE`, automatically scanning and clamping change ticks during world maintenance [crates/bevy_ecs/src/change_detection/mod.rs:13-26](). Additionally, components can opt into summary ticks using `#[component(summary_tick)]` to accelerate filtered iteration across fragmented sparse or table storage [crates/bevy_ecs/src/component/info.rs:52-58](), [benches/benches/bevy_ecs/iteration/iter_changed_simple.rs:14-15]().

Sources: [crates/bevy_ecs/src/change_detection/mod.rs:13-26](), [crates/bevy_ecs/src/component/info.rs:52-58](), [benches/benches/bevy_ecs/iteration/iter_changed_simple.rs:14-15]()

---

# Page: Archetypes and Storage

# Archetypes and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_ecs/src/archetype.rs
- crates/bevy_ecs/src/entity/map_entities.rs
- crates/bevy_ecs/src/entity/mod.rs
- crates/bevy_ecs/src/storage/blob_array.rs
- crates/bevy_ecs/src/storage/mod.rs
- crates/bevy_ecs/src/storage/sparse_set.rs
- crates/bevy_ecs/src/storage/table/column.rs
- crates/bevy_ecs/src/storage/table/mod.rs
- crates/bevy_ecs/src/storage/thin_array_ptr.rs

</details>



**Purpose**: This page documents archetype-based storage, the distinction between table and sparse-set storage, archetype transitions when components change, and how this architecture enables efficient query iteration and memory layout within Bevy's ECS.

## Overview

An **archetype** uniquely identifies a group of entities that share the exact same set of component types [crates/bevy_ecs/src/archetype.rs:4-7](). A world only has one archetype for each unique combination of components, and all entities with those components (and only those components) belong to that archetype [crates/bevy_ecs/src/archetype.rs:4-7](). Archetypes are never cleaned up; empty archetypes persist until the world is dropped [crates/bevy_ecs/src/archetype.rs:14-15]().

Archetypes differ from `Table`s [crates/bevy_ecs/src/storage/table/mod.rs:28-31](). Each archetype stores its table components in one table, and each archetype points to exactly one table, but multiple archetypes may share the same underlying table if they differ only by their `SparseSet` components [crates/bevy_ecs/src/archetype.rs:9-13]().

Title: "ArchetypeStorageMapping"
```mermaid
graph TB
    subgraph "Archetypes_Container"
        Archetypes["Archetypes"]
    end
    
    subgraph "Archetype_Instances"
        ArchA["ArchetypeId_EMPTY"]
        ArchB["ArchetypeId_Transform_Mesh"]
        ArchC["ArchetypeId_Transform_Mesh_Material"]
    end
    
    subgraph "Table_Storage"
        Table0["TableId_0"]
        Table1["TableId_1"]
    end
    
    Archetypes --> ArchA
    Archetypes --> ArchB
    Archetypes --> ArchC
    
    ArchA --> Table0
    ArchB --> Table1
    ArchC --> Table1
```
Sources: [crates/bevy_ecs/src/archetype.rs:4-15](), [crates/bevy_ecs/src/storage/table/mod.rs:23-35]()

## Archetype Structure

Each `Archetype` tracks metadata about its member entities, their locations, and edges to other archetypes when components are added or removed [crates/bevy_ecs/src/archetype.rs:133-143]().

- **`ArchetypeId`**: An opaque unique ID for a single archetype within a `World` [crates/bevy_ecs/src/archetype.rs:82-84](). `ArchetypeId::EMPTY` represents the archetype with no components [crates/bevy_ecs/src/archetype.rs:97-98]().
- **`ArchetypeRow`**: An opaque location within an archetype, representing the index of an entity in that archetype [crates/bevy_ecs/src/archetype.rs:49-60]().
- **`TableId`**: An opaque unique ID for a `Table` within a `World` [crates/bevy_ecs/src/storage/table/mod.rs:23-26]().
- **`TableRow`**: Specifies a single row in a specific table [crates/bevy_ecs/src/storage/table/mod.rs:87-91]().

Title: "ArchetypeInternalDataFlow"
```mermaid
graph TB
    subgraph "Archetype_Struct"
        AId["ArchetypeId"]
        TblId["TableId"]
        Ents["entities: Vec<Entity>"]
    end
    
    subgraph "Table_Backend"
        Tbl["Table"]
        Col["Column"]
        Blob["BlobArray"]
    end
    
    AId --> TblId
    Ents --> Row["ArchetypeRow"]
    TblId --> Tbl
    Tbl --> Col
    Col --> Blob
```
Sources: [crates/bevy_ecs/src/archetype.rs:59-94](), [crates/bevy_ecs/src/storage/table/mod.rs:23-37](), [crates/bevy_ecs/src/storage/table/column.rs:27-28](), [crates/bevy_ecs/src/storage/blob_array.rs:15-16]()

## Storage Types: Table vs SparseSet

Components are stored using one of two storage strategies, configured via `StorageType` on component metadata [crates/bevy_ecs/src/storage/mod.rs:55-64]().

| Storage Type | Iteration Performance | Insertion/Removal Performance | Underlying Structure |
|--------------|----------------------|-------------------------------|----------------------|
| **`StorageType::Table`** | Fast (contiguous, cache-friendly) | Slower (requires row movement via `swap_remove`) | `Table` containing `Column`s |
| **`StorageType::SparseSet`** | Slower (pointer chasing) | Fast (no data movement) | `ComponentSparseSet` |

Sources: [crates/bevy_ecs/src/storage/mod.rs:55-64](), [crates/bevy_ecs/src/storage/sparse_set.rs:153-155]()

### Table Storage and Columns

Table storage uses a structure-of-arrays layout where each component type resides in a separate `Column` within a `Table` [crates/bevy_ecs/src/storage/table/mod.rs:187-193]().

- **`Column`**: A type-erased contiguous container holding component data via `BlobArray`, along with contiguous buffers for `added_ticks`, `changed_ticks`, and optional change location tracking [crates/bevy_ecs/src/storage/table/column.rs:27-33]().
- **`BlobArray`**: A flat, type-erased buffer maintaining an item `Layout`, allocation pointer, and an optional drop function pointer [crates/bevy_ecs/src/storage/blob_array.rs:16-28]().
- **`ThinArrayPtr`**: A memory-efficient pointer wrapper similar to `Box<[T]>` without length or capacity fields, used inside columns [crates/bevy_ecs/src/storage/thin_array_ptr.rs:10-21]().

Sources: [crates/bevy_ecs/src/storage/table/column.rs:27-33](), [crates/bevy_ecs/src/storage/blob_array.rs:16-28](), [crates/bevy_ecs/src/storage/thin_array_ptr.rs:10-21]()

### SparseSet Storage

Components with `StorageType::SparseSet` use `ComponentSparseSet` [crates/bevy_ecs/src/storage/sparse_set.rs:153-168]().

- **`ComponentSparseSet`**: Manages a dense `Column` of components alongside a sparse array mapping entity indices to table rows or dense indices [crates/bevy_ecs/src/storage/sparse_set.rs:157-168]().
- **`SparseArray`**: Implemented as a `Vec<Option<V>>`, providing $O(1)$ lookups via direct array indexing using `SparseSetIndex` [crates/bevy_ecs/src/storage/sparse_set.rs:13-22]().

Sources: [crates/bevy_ecs/src/storage/sparse_set.rs:13-22](), [crates/bevy_ecs/src/storage/sparse_set.rs:153-168]()

## Archetype Transitions and Bundle Insertion

When components are added to or removed from an entity, the entity transitions from its source archetype to a target archetype [crates/bevy_ecs/src/archetype.rs:133-143]().

- **`ArchetypeAfterBundleInsert`**: Caches the outcome of inserting a bundle into a source archetype, containing the target `ArchetypeId`, bundle component statuses, required components, and inserted component lists [crates/bevy_ecs/src/archetype.rs:133-149]().
- **`ComponentStatus`**: Tracks whether an inserted component is newly `Added` or already `Existing` in the target archetype [crates/bevy_ecs/src/archetype.rs:126-130]().

Title: "ArchetypeTransitionCodeFlow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    Transition["EntityBundleInsertion"] --> CacheCheck["CheckEdgeCache"]
    end

    subgraph "CodeEntitySpace"
    CacheCheck --> InsertStruct["ArchetypeAfterBundleInsert"]
    InsertStruct --> Status["ComponentStatus_Added_or_Existing"]
    InsertStruct --> TargetArch["ArchetypeId"]
    end
```
Sources: [crates/bevy_ecs/src/archetype.rs:126-149]()

## Memory Management and Builders

Low-level storage construction and memory manipulation rely on dedicated builder and safety utilities.

- **`TableBuilder`**: Constructs `Table` instances by accepting component columns in sorted `ComponentId` order, validating invariants upon `build` [crates/bevy_ecs/src/storage/table/mod.rs:141-184]().
- **`Storages`**: The central container holding `Tables`, `SparseSets`, and `NonSends`, exposing `Storages::prepare_component` to ensure storage is initialized for any component info [crates/bevy_ecs/src/storage/mod.rs:41-64]().

Title: "StorageInitializationCodeSpace"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    InitRequest["PrepareComponentStorage"] --> CheckType["MatchStorageType"]
    end

    subgraph "CodeEntitySpace"
    CheckType --> StoragesStruct["Storages"]
    StoragesStruct --> PrepMethod["Storages::prepare_component"]
    PrepMethod --> TableOrSparse["SparseSets::get_or_insert"]
    end
```
Sources: [crates/bevy_ecs/src/storage/mod.rs:41-64](), [crates/bevy_ecs/src/storage/table/mod.rs:141-184]()

---

# Page: Observers and Relationships

# Observers and Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/fix_entityindexset_unsoundness.md
- _release-content/migration-guides/trigger_trait.md
- _release-content/migration-guides/unique_entity_vec_extend.md
- benches/benches/bevy_ecs/observers/mod.rs
- benches/benches/bevy_ecs/observers/propagation.rs
- crates/bevy_animation/macros/src/animation_event.rs
- crates/bevy_animation/src/animation_event.rs
- crates/bevy_ecs/macros/src/event.rs
- crates/bevy_ecs/src/entity/entity_set.rs
- crates/bevy_ecs/src/entity/hash.rs
- crates/bevy_ecs/src/entity/hash_map.rs
- crates/bevy_ecs/src/entity/hash_set.rs
- crates/bevy_ecs/src/entity/index_map.rs
- crates/bevy_ecs/src/entity/index_set.rs
- crates/bevy_ecs/src/entity/unique_array.rs
- crates/bevy_ecs/src/entity/unique_slice.rs
- crates/bevy_ecs/src/entity/unique_vec.rs
- crates/bevy_ecs/src/event/mod.rs
- crates/bevy_ecs/src/event/trigger.rs
- crates/bevy_ecs/src/hierarchy.rs
- crates/bevy_ecs/src/lifecycle.rs
- crates/bevy_ecs/src/observer/centralized_storage.rs
- crates/bevy_ecs/src/observer/distributed_storage.rs
- crates/bevy_ecs/src/observer/entity_cloning.rs
- crates/bevy_ecs/src/observer/system_param.rs
- crates/bevy_ecs/src/reflect/event.rs
- crates/bevy_ecs/src/relationship/related_methods.rs
- crates/bevy_ecs/src/relationship/relationship_source_collection.rs
- examples/2d/2d_viewport_to_world.rs
- examples/3d/3d_viewport_to_world.rs
- examples/ecs/observer_propagation.rs
- examples/ecs/observers.rs
- examples/math/cubic_splines.rs

</details>



This section documents Bevy's push-based reactive logic through the Observer pattern, the formal Entity Relationship system used for hierarchies and linked data structures, relationship source collections, entity cloning/mapping, and entity disabling mechanisms.

## Observers and Event Pattern

Observers provide a push-based mechanism for responding to [`Event`]s [crates/bevy_ecs/src/event/mod.rs:1-4](). An [`Observer`] component holds an [`ObserverSystem`] that executes immediately when a matching event is triggered [crates/bevy_ecs/src/observer/distributed_storage.rs:36-41]().

### Data Flow and Execution
Observers can be global, entity-centric, or component-centric. 
1. **Registration**: Observers are spawned via `World::add_observer`() or `Observer::new`, which creates an entity with an [`Observer`] component.
2. **Triggering**: Events are initiated via `World::trigger`() or `Commands::trigger`(), bypassing schedule execution. Bevy uses updated observer event syntax such as `On<Add<A>>` or `On<Remove<A>>` [crates/bevy_ecs/src/event/mod.rs:108-112]().
3. **Dispatch**: Event dispatch registers the event key and invokes trigger logic [crates/bevy_ecs/src/observer/distributed_storage.rs:38-42]().
4. **Runner Execution**: The observer system runner evaluates condition checks, unpacks the event pattern, constructs an parameter wrapper, and runs the underlying system safely [crates/bevy_ecs/src/observer/distributed_storage.rs:76-80]().

Title: "Observer Trigger Flow"
```mermaid
graph TD
    UserCode["World::trigger::<E>"] -- "calls" --> WorldTrigger["World::trigger"]
    WorldTrigger -- "registers event key" --> EventKey["EventKey"]
    WorldTrigger -- "invokes raw trigger" --> TriggerRaw["DeferredWorld::trigger_raw"]
    
    subgraph RegistryLookup
        TriggerRaw --> GlobalObs["CachedObservers::global_observers"]
        TriggerRaw --> EntityObs["entity_observers"]
    end
    
    GlobalObs --> Runner["observer_system_runner"]
    EntityObs --> Runner
    
    Runner -- "ObserverSystem::run_unsafe" --> Sys["ObserverSystem"]
    Runner -- "ObserverCondition::check" --> Cond["ObserverCondition::check"]
```
Sources: [crates/bevy_ecs/src/event/mod.rs:17-19](), [crates/bevy_ecs/src/observer/distributed_storage.rs:36-125]()

## Entity Relationships

Relationships link entities using specialized components. Every relationship consists of a relationship component (the source of truth) and a `RelationshipTarget`() component on the target entity that maintains the collection of related sources.

### The Relationship Trait
Referential integrity is automatically maintained by component hooks implemented on relationship types [crates/bevy_ecs/src/hierarchy.rs:40-48]().

| Concept | Implementation | Role |
| :--- | :--- | :--- |
| **Source** | Relationship component | The entity holding the reference pointing to a target (e.g., `ChildOf`()). |
| **Target** | `RelationshipTarget`() | The component on the target entity containing the collection of sources (e.g., `Children`()). |
| **Integrity** | Component hooks | Automatically updates target collections when relationships are added or modified [crates/bevy_ecs/src/hierarchy.rs:40-48](). |

Sources: [crates/bevy_ecs/src/hierarchy.rs:28-51](), [crates/bevy_ecs/src/relationship/mod.rs:28-40]()

### Hierarchy and Propagation
The canonical parent-child relationship is implemented via `ChildOf`() and `Children`() [crates/bevy_ecs/src/hierarchy.rs:1-4]().
* **Linked Spawn/Despawn**: `Children`() can be configured with the `linked_spawn` attribute, ensuring that despawning a parent recursively despawns all child entities [crates/bevy_ecs/src/hierarchy.rs:50-51]().
* **Related Spawning**: Methods like `EntityWorldMut::with_related`() construct relationship trees.

Title: "Hierarchy Component Mapping"
```mermaid
graph LR
    subgraph ChildEntity
        CO["ChildOf"]
    end
    
    subgraph ParentEntity
        CH["Children"]
    end
    
    CO -- "Hook updates target" --> CH
    CH -- "linked_spawn" --> Despawn["Recursive Despawn"]
```
Sources: [crates/bevy_ecs/src/hierarchy.rs:28-72](), [crates/bevy_ecs/src/relationship/related_methods.rs:16-36]()

## Relationship Source Collections

The `RelationshipSourceCollection`() trait defines the container backend used by `RelationshipTarget`() components [crates/bevy_ecs/src/relationship/relationship_source_collection.rs:13-14]().

* **Implementations**: Standard containers implementing this trait include `Vec<Entity>`, `SmallVec`, and `EntityIndexSet`() [crates/bevy_ecs/src/relationship/relationship_source_collection.rs:1-12]().
* **Ordered Collections**: The `OrderedRelationshipSourceCollection`() trait extends collection capabilities for ordered targets, supporting methods like `OrderedRelationshipSourceCollection::insert`(), `OrderedRelationshipSourceCollection::swap`(), and `OrderedRelationshipSourceCollection::place`().

Sources: [crates/bevy_ecs/src/relationship/relationship_source_collection.rs:15-135](), [crates/bevy_ecs/src/hierarchy.rs:154-159]()

## Entity Cloning, Mapping, and Disabling

When moving or duplicating entities across worlds, entity identifiers must be remapped.

* **Entity Mapping**: Components containing [`Entity`] references implement mapping traits to update references via an entity mapper [crates/bevy_ecs/src/entity/map_entities.rs:54-60]().
* **Component Cloning**: Context types provide structures for custom clone handlers, supporting linked cloning of hierarchical entities [crates/bevy_ecs/src/entity/clone_entities.rs:82-173]().
* **Entity Disabling**: Mechanisms suppress entities from query iteration via filter injection in query state caches.

Sources: [crates/bevy_ecs/src/entity/map_entities.rs:54-60](), [crates/bevy_ecs/src/entity/clone_entities.rs:82-173]()

### Deferred World Context
Operations within observers and component hooks take place inside a `DeferredWorld`() reference, which restricts structural world modifications (such as spawning entities or registering components) while permitting component mutations and command queuing [crates/bevy_ecs/src/lifecycle.rs:134-143]().

Title: "Structural Access via DeferredWorld"
```mermaid
graph TD
    DW["DeferredWorld"] -- "deref" --> W["World (Read-Only)"]
    DW -- "commands" --> C["Commands (Deferred Queue)"]
    DW -- "get_mut" --> M["Component Mutation"]
    DW -- "trigger_raw" --> TR["Trigger Observers"]
    
    subgraph ForbiddenOperations
        F1["World::spawn"]
        F2["World::init_resource"]
        F3["World::register_component"]
    end
    
    DW -. "X" .-> F1
    DW -. "X" .-> F2
    DW -. "X" .-> F3
```
Sources: [crates/bevy_ecs/src/lifecycle.rs:68-85](), [crates/bevy_ecs/src/lifecycle.rs:134-143]()

---

# Page: App and Plugin System

# App and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_app/src/app.rs
- crates/bevy_app/src/sub_app.rs
- crates/bevy_ecs/src/schedule/condition.rs
- crates/bevy_ecs/src/schedule/config.rs
- crates/bevy_ecs/src/schedule/mod.rs
- crates/bevy_ecs/src/schedule/schedule.rs
- crates/bevy_ecs/src/schedule/set.rs
- crates/bevy_ecs/src/schedule/stepping.rs

</details>



This page introduces the `App` structure as the main entry point for Bevy applications, the plugin system for modular functionality, and the schedule-based execution model. 

As a parent page, this section provides a high-level architectural overview. For deep technical details, refer to the child pages linked throughout.

## Overview and Core Structure (`App` and `SubApp`)

The `App` struct is the primary API for writing user applications [crates/bevy_app/src/app.rs:58-60](). It automates the setup of standard application lifecycles and manages one or more `SubApp` instances [crates/bevy_app/src/app.rs:58-63](). While a single `App` can contain multiple `SubApp` instances, most app-level methods affect the primary ("main") sub-app.

Title: App and SubApp Composition
```mermaid
graph TB
    App["App (crates/bevy_app/src/app.rs)"]
    SubApps["SubApps (crates/bevy_app/src/sub_app.rs)"]
    MainSubApp["SubApp (crates/bevy_app/src/sub_app.rs)"]
    OtherSubApps["HashMap<InternedAppLabel, SubApp>"]
    Runner["RunnerFn (run_once)"]
    World["World (bevy_ecs::world::World)"]
    Schedules["Schedules (bevy_ecs::schedule::schedule::Schedules)"]

    App -->|"sub_apps"| SubApps
    App -->|"runner"| Runner
    SubApps -->|"main"| MainSubApp
    SubApps -->|"sub_apps"| OtherSubApps
    MainSubApp -->|"world"| World
    World -->|"resources"| Schedules
```

**Diagram: App Composition and Ownership**

The `App` owns a `SubApps` container holding the main `SubApp` and secondary sub-apps, a `RunnerFn` managing execution, and an ECS `World` inside each `SubApp` containing the `Schedules` resource [crates/bevy_app/src/app.rs:85-96](), [crates/bevy_app/src/sub_app.rs:66-82](), [crates/bevy_ecs/src/schedule/schedule.rs:47-60]().

Applications are typically created via `App::new()` or `App::empty()` [crates/bevy_app/src/app.rs:139-146]().

Sources: [crates/bevy_app/src/app.rs:58-96](), [crates/bevy_app/src/sub_app.rs:66-82](), [crates/bevy_ecs/src/schedule/schedule.rs:47-60]()

## Plugin System and Architecture

Plugins encapsulate modular units of functionality, registering systems, resources, and event types into an `App`. Plugins implement the `Plugin` trait and navigate a lifecycle consisting of `build`, `ready`, `finish`, and `cleanup` stages [crates/bevy_app/src/app.rs:58-60](), [crates/bevy_app/src/sub_app.rs:66-72]().

Related configuration and groups can be composed using plugin groups and ordering mechanisms. For details, see [Plugin Architecture](#3.2) and [DefaultPlugins and MinimalPlugins](#3.3).

Sources: [crates/bevy_app/src/app.rs:58-60](), [crates/bevy_app/src/sub_app.rs:66-72]()

## Schedule-Based Execution and Schedules

Bevy organizes and executes systems using `Schedule` objects stored within the `Schedules` resource [crates/bevy_ecs/src/schedule/schedule.rs:47-50](). Systems run in parallel by default, governed by dependency rules (`.before()`, `.after()`, and `.in_set()`) [crates/bevy_ecs/src/schedule/config.rs:114-159](). Deferred operations and command buffers are automatically synchronized into the schedule graph [crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs:12-25]().

For details on main app schedules like `Update` and `FixedUpdate`, schedule executors, graph building, and stepping behavior, see [App Lifecycle and Schedules](#3.1).

Sources: [crates/bevy_ecs/src/schedule/schedule.rs:47-50](), [crates/bevy_ecs/src/schedule/config.rs:114-159](), [crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs:12-25]()

## SubApps and RenderApp

Secondary application worlds (`SubApp`) allow isolated workloads such as the `RenderApp` to run concurrently or pipeline rendering tasks [crates/bevy_app/src/sub_app.rs:21-25](). Data is synchronized between worlds using custom extract functions (`set_extract`) [crates/bevy_app/src/sub_app.rs:165-180]().

For complete details on sub-app architecture and pipelined rendering, see [SubApps and RenderApp](#3.4).

Sources: [crates/bevy_app/src/sub_app.rs:21-25](), [crates/bevy_app/src/sub_app.rs:165-180]()

## States and Run Conditions

Systems can be gated dynamically using **Run Conditions**, which are read-only systems returning a boolean [crates/bevy_ecs/src/schedule/condition.rs:10-15](), [crates/bevy_ecs/src/schedule/condition.rs:75-77]().

Title: Conditional System Execution
```mermaid
graph LR
    SystemNode["ScheduleSystem / System"]
    ConditionNode["SystemCondition (bevy_ecs::schedule::condition::SystemCondition)"]
    Combinator["CombinatorSystem / AndThen"]
    WorldNode["World (bevy_ecs::world::World)"]

    WorldNode --> ConditionNode
    ConditionNode --> Combinator
    Combinator -->|"true"| SystemNode
    Combinator -->|"false"| SkipNode["SkipExecution"]
```

**Diagram: Conditional System Execution**

Conditions evaluate against the ECS `World` via `SystemCondition` and can be chained or combined using combinators like `and_then` and `and_eager` [crates/bevy_ecs/src/schedule/condition.rs:75-143]().

For details on application states, state transitions, `StateScoped` entities, and computed sub-states, see [States and Run Conditions](#3.5).

Sources: [crates/bevy_ecs/src/schedule/condition.rs:10-15](), [crates/bevy_ecs/src/schedule/condition.rs:75-143]()

## Time, Tasks, and Concurrency

Bevy provides primitives for measuring time (such as real, virtual, and fixed time sources), multithreaded task pools for asynchronous compute operations via `bevy_tasks`, and logging utilities via `bevy_log`. 

For details, see [Time, Tasks, and Concurrency](#3.6).

Sources: [crates/bevy_app/src/app.rs:1-3]()

## Child Pages

- [App Lifecycle and Schedules](#3.1) — Document main app schedules, FixedUpdate, schedule ordering, executors, graph building
- [Plugin Architecture](#3.2) — Explain the Plugin trait, build/ready/finish lifecycle, plugin groups and ordering
- [DefaultPlugins and MinimalPlugins](#3.3) — Document DefaultPlugins/MinimalPlugins, conditional composition, PluginGroup::set
- [SubApps and RenderApp](#3.4) — Explain SubApp architecture, RenderApp world, extract schedule, bevy_extract, pipelined rendering
- [States and Run Conditions](#3.5) — Document bevy_state, State/NextState, transitions, StateScoped, computed/sub-states, run conditions
- [Time, Tasks, and Concurrency](#3.6) — Document bevy_time, bevy_tasks task pools, async compute, and bevy_log

---

# Page: App Lifecycle and Schedules

# App Lifecycle and Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/docs_improvement.md
- .github/ISSUE_TEMPLATE/feature_request.md
- crates/bevy_app/src/app.rs
- crates/bevy_app/src/main_schedule.rs
- crates/bevy_app/src/sub_app.rs
- crates/bevy_dev_tools/src/states.rs
- crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs
- crates/bevy_ecs/src/schedule/condition.rs
- crates/bevy_ecs/src/schedule/config.rs
- crates/bevy_ecs/src/schedule/error.rs
- crates/bevy_ecs/src/schedule/graph/dag.rs
- crates/bevy_ecs/src/schedule/graph/graph_map.rs
- crates/bevy_ecs/src/schedule/graph/mod.rs
- crates/bevy_ecs/src/schedule/graph/tarjan_scc.rs
- crates/bevy_ecs/src/schedule/mod.rs
- crates/bevy_ecs/src/schedule/node.rs
- crates/bevy_ecs/src/schedule/pass.rs
- crates/bevy_ecs/src/schedule/schedule.rs
- crates/bevy_ecs/src/schedule/set.rs
- crates/bevy_ecs/src/schedule/stepping.rs
- crates/bevy_state/src/commands.rs
- crates/bevy_state/src/condition.rs
- crates/bevy_state/src/reflect.rs
- crates/bevy_state/src/state/freely_mutable_state.rs
- crates/bevy_state/src/state/mod.rs
- crates/bevy_state/src/state/resources.rs
- crates/bevy_state/src/state/state_set.rs
- crates/bevy_state/src/state/sub_states.rs
- crates/bevy_state/src/state/transitions.rs
- examples/ecs/run_conditions.rs

</details>



## Purpose and Scope

This page documents the application lifecycle in Bevy and the built-in schedules that organize system execution. It covers the main schedules (`First`, `PreUpdate`, `Update`, `PostUpdate`, `Last`), the `FixedUpdate` schedule with fixed timestep behavior, and the execution order of these schedules within each frame. Additionally, it details how Bevy manages system ordering, schedule randomization via `ScheduleBuildSettings.shuffle_seed`, executors, and state-driven transitions.

For information about the Plugin system and how plugins configure schedules, see [Plugin Architecture (3.2)](). For details on SubApps including the `RenderApp` and its separate schedules, see [SubApps and RenderApp (3.4)]().

Sources: [crates/bevy_app/src/main_schedule.rs:13-39](), [crates/bevy_app/src/app.rs:108-134]()

---

## App Structure and Main Loop

The `App` struct is the primary entry point and API for writing user applications [crates/bevy_app/src/app.rs:57-58](). It automates the setup of a standard lifecycle and provides interface glue for plugins [crates/bevy_app/src/app.rs:58-59](). A single `App` can contain multiple `SubApp` instances, but `App` methods typically affect the main sub-app [crates/bevy_app/src/app.rs:60-63]().

### App Entity Space Mapping

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        AppDesc["Application Structure"]
        SubAppDesc["Sub-application Container"]
        RunnerDesc["Execution Runner"]
    end

    subgraph "Code_Entity_Space"
        App["App Struct crates/bevy_app/src/app.rs:85"]
        SubApps["SubApps Struct crates/bevy_app/src/app.rs:86"]
        Runner["RunnerFn crates/bevy_app/src/app.rs:94"]
        MainSubApp["SubApp crates/bevy_app/src/sub_app.rs:66"]
        MainScheduleLabel["Main Schedule Label crates/bevy_app/src/main_schedule.rs:57"]
    end

    AppDesc --> App
    SubAppDesc --> SubApps
    RunnerDesc --> Runner
    App --> SubApps
    App --> Runner
    SubApps --> MainSubApp
    MainSubApp --> MainScheduleLabel
```
Sources: [crates/bevy_app/src/app.rs:85-96](), [crates/bevy_app/src/sub_app.rs:66-82]()

### Execution Control
The `App` is driven by a `RunnerFn` [crates/bevy_app/src/app.rs:94](). By default, Bevy uses `run_once` or platform-specific event loop runners [crates/bevy_app/src/app.rs:152](). The `App::update()` method runs the default schedules of all sub-apps (starting with "main") once [crates/bevy_app/src/app.rs:158-164](). Sub-apps execute their `update_schedule` and then clear internal component and event trackers [crates/bevy_app/src/sub_app.rs:156-159]().

Sources: [crates/bevy_app/src/app.rs:146-195](), [crates/bevy_app/src/sub_app.rs:145-159]()

---

## Main Schedules

Bevy organizes system execution into distinct schedules identified by `ScheduleLabel` [crates/bevy_ecs/src/schedule/set.rs:19-57](). The `Main` schedule acts as the root executor for the standard frame loop [crates/bevy_app/src/app.rs:111]().

**Standard Schedule Hierarchy**

```mermaid
graph TD
    Main["Main Schedule"] --> First["First"]
    First --> PreUpdate["PreUpdate"]
    PreUpdate --> StateTransition["StateTransition (if bevy_state)"]
    StateTransition --> RunFixedMainLoop["RunFixedMainLoop"]
    RunFixedMainLoop --> Update["Update"]
    Update --> SpawnScene["SpawnScene"]
    SpawnScene --> PostUpdate["PostUpdate"]
    PostUpdate --> Last["Last"]

    subgraph "Fixed_Timestep_Loop"
        RunFixedMainLoop -.-> FixedMain["FixedMain"]
        FixedMain --> FixedFirst["FixedFirst"]
        FixedMain --> FixedPreUpdate["FixedPreUpdate"]
        FixedPreUpdate --> FixedUpdate["FixedUpdate"]
        FixedUpdate --> FixedPostUpdate["FixedPostUpdate"]
        FixedPostUpdate --> FixedLast["FixedLast"]
    end
```
Sources: [crates/bevy_app/src/main_schedule.rs:13-39](), [crates/bevy_app/src/app.rs:108-134]()

### Schedule Descriptions

| Schedule | Purpose |
| :--- | :--- |
| `First` | Systems that must run at the very beginning of a frame. Includes `message_update_system` [crates/bevy_app/src/sub_app.rs:96-101](). |
| `PreUpdate` | Preparation logic, ensuring APIs consumed in `Update` are ready [crates/bevy_app/src/main_schedule.rs:83-92](). |
| `StateTransition` | Runs state machine transitions (Enter/Exit/Transition schedules) [crates/bevy_state/src/state/transitions.rs:41-61](). |
| `Update` | The main "game logic" schedule where most user systems reside [crates/bevy_app/src/app.rs:76](). |
| `PostUpdate` | Systems that react to changes in `Update`, like transform propagation [crates/bevy_app/src/main_schedule.rs:37](). |
| `Last` | Final cleanup, such as despawning unused registered systems [crates/bevy_app/src/app.rs:126-129](). |
| `Startup` | Runs once when the app starts, preceded by `PreStartup` and followed by `PostStartup` [crates/bevy_app/src/main_schedule.rs:59-75](). |

Sources: [crates/bevy_app/src/main_schedule.rs:13-151](), [crates/bevy_app/src/app.rs:108-134]()

---

## FixedUpdate and Timestepping

The `FixedUpdate` schedule is designed for logic that requires a consistent timestep, such as physics simulation or deterministic networking [crates/bevy_app/src/main_schedule.rs:120-133]().

### Fixed Timestep Logic
Frequency of execution is configured by the `Time<Fixed>` resource. The `RunFixedMainLoop` schedule runs the `FixedMain` schedule zero to many times per frame based on how much virtual time has elapsed [crates/bevy_app/src/main_schedule.rs:33-34](). 

**FixedMain Schedule Components**

| Label | Description |
| :--- | :--- |
| `FixedFirst` | Early fixed-step initialization [crates/bevy_app/src/main_schedule.rs:111](). |
| `FixedPreUpdate` | Fixed-step preparation logic [crates/bevy_app/src/main_schedule.rs:118](). |
| `FixedUpdate` | Core simulation logic (Physics, AI, Game rules) [crates/bevy_app/src/main_schedule.rs:133](). |
| `FixedPostUpdate` | Reacting to changes made in fixed update logic [crates/bevy_app/src/main_schedule.rs:141](). |
| `FixedLast` | Final fixed-step cleanup [crates/bevy_app/src/main_schedule.rs:148](). |

Sources: [crates/bevy_app/src/main_schedule.rs:103-156]()

---

## System Execution, Ordering, and Executors

Schedules store systems in a dependency graph and use an executor to run them [crates/bevy_ecs/src/schedule/schedule.rs:46-52](). Systems are configured using configuration extension traits that store metadata like dependencies, before/after relationships, and run conditions [crates/bevy_ecs/src/schedule/config.rs:91-95]().

**System Ordering Logic**

```mermaid
graph LR
    SystemA["System A"]
    SystemB["System B"]
    ApplyDeferred["ApplyDeferred System"]
    
    subgraph "Ordering_API"
        ConfigA["SystemA.before(SystemB)"]
        ConfigB["SystemB.after(SystemA)"]
        Chain["(SystemA, SystemB).chain()"]
    end

    subgraph "Execution_Pass"
        NodeA["Run SystemA"] --> SyncPoint["ApplyDeferred"]
        SyncPoint --> NodeB["Run SystemB"]
    end
```
Sources: [crates/bevy_ecs/src/schedule/config.rs:128-158](), [crates/bevy_ecs/src/schedule/mod.rs:1-15]()

### Schedule Randomization and ScheduleBuildSettings
To catch hidden ordering dependencies and race conditions during testing, Bevy allows randomizing system execution order for systems that are not explicitly ordered relative to one another. This is managed via `ScheduleBuildSettings` [crates/bevy_ecs/src/schedule/schedule.rs:182-187](). The schedule builder builds flattened dependency passes and analyzes directed acyclic graphs [crates/bevy_ecs/src/schedule/mod.rs:9-16]().

Sources: [crates/bevy_ecs/src/schedule/schedule.rs:40-195](), [crates/bevy_ecs/src/schedule/config.rs:91-110]()

### Stepping and Debugging
The `Stepping` resource [crates/bevy_ecs/src/schedule/stepping.rs:103-105]() provides control over system execution for debugging purposes. It allows pausing, stepping through systems, continuing until a breakpoint, or running all systems. This is particularly useful for inspecting the state of the `World` at specific points in the schedule. `Stepping` maintains a `cursor` [crates/bevy_ecs/src/schedule/stepping.rs:62-68]() to track the current position within the schedule and `schedule_states` [crates/bevy_ecs/src/schedule/stepping.rs:106-107]() to manage stepping behavior for individual schedules.

Sources: [crates/bevy_ecs/src/schedule/stepping.rs:103-196]()

---

## Run Conditions

Systems and system sets can be guarded by `SystemCondition`, which evaluate to a `bool` before the system runs to determine execution eligibility [crates/bevy_ecs/src/schedule/condition.rs:10-16](). These are attached using combinators like `.and_then()` [crates/bevy_ecs/src/schedule/condition.rs:135-143]().

Sources: [crates/bevy_ecs/src/schedule/condition.rs:10-160](), [crates/bevy_ecs/src/schedule/config.rs:14-23]()

---

## State Transitions

The `bevy_state` crate provides advanced lifecycle management through finite-state machines. State transitions and enter/exit schedules are evaluated and applied during the `StateTransition` schedule [crates/bevy_state/src/state/transitions.rs:41-61]().

**State Transition Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StateQueue["Queue Next State"]
        TransitionEval["Evaluate State Transition"]
        LifecycleHook["Run Enter / Exit Hooks"]
    end

    subgraph "Code_Entity_Space"
        NextState["NextState enum crates/bevy_state/src/state/resources.rs:181"]
        StateTransitionSchedule["StateTransition Schedule crates/bevy_state/src/state/transitions.rs:61"]
        ApplyStateTrans["internal_apply_state_transition crates/bevy_state/src/state/transitions.rs:138"]
        StateRes["State resource crates/bevy_state/src/state/resources.rs:52"]
        OnEnterSchedule["OnEnter(S) crates/bevy_state/src/state/transitions.rs:19"]
        OnExitSchedule["OnExit(S) crates/bevy_state/src/state/transitions.rs:25"]
    end

    StateQueue --> NextState
    TransitionEval --> StateTransitionSchedule
    LifecycleHook --> OnEnterSchedule
    NextState -- "Pending(S)" --> StateTransitionSchedule
    StateTransitionSchedule -- "invokes" --> ApplyStateTrans
    ApplyStateTrans -- "mutates" --> StateRes
    ApplyStateTrans -- "triggers" --> OnEnterSchedule
    ApplyStateTrans -- "triggers" --> OnExitSchedule
```
Sources: [crates/bevy_state/src/state/transitions.rs:15-145](), [crates/bevy_state/src/state/resources.rs:52-191]()

**State Lifecycle Schedules**
- `OnExit(S)`: Executes when exiting state `S`. Ignores identity transitions [crates/bevy_state/src/state/transitions.rs:21-25]().
- `OnTransition { exited: S, entered: S }`: Executes between exit and enter schedules [crates/bevy_state/src/state/transitions.rs:33-39]().
- `OnEnter(S)`: Executes when entering state `S`. Ignores identity transitions [crates/bevy_state/src/state/transitions.rs:15-19]().

Sources: [crates/bevy_state/src/state/transitions.rs:15-91]()

---

## App Lifecycle Flow Summary

1. **Creation**: `App::new()` initializes the main world, core resources, and schedules [crates/bevy_app/src/app.rs:139-141]().
2. **Plugin Setup**: `add_plugins()` registers modular functionality. The app tracks build states to prevent concurrent modification [crates/bevy_app/src/app.rs:159-161]().
3. **Running**: `App::run()` replaces the default runner and starts the event/update loop [crates/bevy_app/src/app.rs:185-195]().
4. **Updating**: Each frame iteration calls `App::update()`, which dispatches execution to `SubApps::update()` [crates/bevy_app/src/app.rs:158-164]().
5. **SubApp Update**: Each sub-app runs its designated `update_schedule` (such as `Main`) and flushes internal deferred command queues [crates/bevy_app/src/sub_app.rs:145-159]().

Sources: [crates/bevy_app/src/app.rs:108-195](), [crates/bevy_app/src/sub_app.rs:145-159]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/README.md
- examples/app/plugin_group.rs
- tests/how_to_test_apps.rs

</details>



## Purpose and Scope

This page documents Bevy's plugin system, which provides modular composition of engine functionality through the `Plugin` trait. Plugins are the primary mechanism for organizing and extending Bevy applications, allowing features to be added, configured, and conditionally compiled. The architecture supports both high-level engine features and low-level platform integrations by decoupling application logic into reusable units.

Sources: [crates/bevy_app/src/plugin.rs:5-15]()

## The Plugin Trait

The `Plugin` trait is the fundamental abstraction for modular functionality in Bevy. Plugins encapsulate related systems, resources, and configuration, making the engine highly composable and extensible [crates/bevy_app/src/plugin.rs:5-15]().

### Core Plugin Interface

The following diagram illustrates the relationship between the `Plugin` trait methods and their respective code entities.

**Diagram: Plugin Trait Lifecycle Methods (Code Entity Mapping)**
```mermaid
graph TB
    PluginTrait["Plugin [crates/bevy_app/src/plugin.rs:57]"]
    AppInstance["App [crates/bevy_app/src/app.rs]"]
    
    PluginTrait --> |"fn build(&self, app: &mut App)"|BuildFn["Build Phase <br/>Register systems and resources"]
    PluginTrait --> |"fn ready(&self, app: &App) -> bool"|ReadyFn["Ready Phase <br/>Check async dependencies"]
    PluginTrait --> |"fn finish(&self, app: &mut App)"|FinishFn["Finish Phase <br/>Post-initialization setup"]
    PluginTrait --> |"fn cleanup(&self, app: &mut App)"|CleanupFn["Cleanup Phase <br/>Teardown temporary state"]
    PluginTrait --> |"fn name(&self) -> &str"|NameFn["Name <br/>type_name::<Self>()"]
    
    BuildFn --> AppInstance
    ReadyFn --> AppInstance
    FinishFn --> AppInstance
    CleanupFn --> AppInstance
```
Sources: [crates/bevy_app/src/plugin.rs:57-92]()

The `Plugin` trait provides methods that correspond to different phases of plugin initialization:

| Method | Phase | Purpose |
|--------|-------|---------|
| `build()` | Primary setup | Configures the `App` by adding systems, resources, and schedules [crates/bevy_app/src/plugin.rs:59-59](). |
| `ready()` | Dependency check | Returns `true` when asynchronous setup (like renderer initialization) is complete [crates/bevy_app/src/plugin.rs:64-66](). |
| `finish()` | Post-initialization | Setup that requires other plugins to be `ready` first [crates/bevy_app/src/plugin.rs:70-72](). |
| `cleanup()` | Teardown | Runs after all plugins are finished but before the app schedule is executed [crates/bevy_app/src/plugin.rs:77-79](). |
| `name()` | Metadata | Returns the type name for uniqueness checks and debugging [crates/bevy_app/src/plugin.rs:83-85](). |

Sources: [crates/bevy_app/src/plugin.rs:57-92]()

## Plugin Lifecycle

Plugins are initialized through a multi-phase lifecycle tracked by the `PluginsState` enum [crates/bevy_app/src/plugin.rs:103-113]().

### Plugin Initialization Flow

The `App` orchestrates the transition of plugins through various states. Calling `App::run()` or updating the application triggers these transitions.

**Diagram: App Lifecycle and PluginsState Transitions**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AppInstance as "App [crates/bevy_app/src/app.rs]"
    participant PluginInst as "Plugin [crates/bevy_app/src/plugin.rs]"
    
    User->>AppInstance: add_plugins(MyPlugin)
    AppInstance->>PluginInst: build(app)
    
    Note over AppInstance: PluginsState::Adding
    loop While PluginsState == Adding
        AppInstance->>PluginInst: ready(app)?
        alt All Plugins Ready
            AppInstance->>AppInstance: Set PluginsState::Ready
        end
    end
    
    Note over AppInstance: PluginsState::Ready
    AppInstance->>AppInstance: finish()
    AppInstance->>PluginInst: finish(app)
    AppInstance->>AppInstance: Set PluginsState::Finished
    
    Note over AppInstance: PluginsState::Finished
    AppInstance->>AppInstance: cleanup()
    AppInstance->>PluginInst: cleanup(app)
    AppInstance->>AppInstance: Set PluginsState::Cleaned
```
Sources: [crates/bevy_app/src/app.rs](), [crates/bevy_app/src/plugin.rs:16-23]()

### Build Phase
The `build()` method is called immediately when a plugin is added to the `App` via `add_plugins` [crates/bevy_app/src/plugin.rs:19-19](). This is where systems are registered into schedules using `App::add_systems` and resources are initialized.

### Ready, Finish, and Cleanup
The remaining lifecycle methods are typically driven by the application runner or schedule runner.
- **Ready**: The app waits for all plugins to return `true` from `ready()` [crates/bevy_app/src/plugin.rs:64-66](). This is critical for plugins that perform async initialization like a renderer.
- **Finish**: Once all plugins are ready, `app.finish()` iterates through all registered plugins and calls their `finish()` method [crates/bevy_app/src/plugin.rs:70-72]().
- **Cleanup**: Finally, `app.cleanup()` is called to allow plugins to drop temporary build-time state [crates/bevy_app/src/plugin.rs:77-79]().

Sources: [crates/bevy_app/src/plugin.rs:16-23](), [crates/bevy_app/src/plugin.rs:57-92]()

## Plugin Groups and Ordering

Plugin groups allow collections of related plugins to be added together. The `PluginGroup` trait and the `PluginGroupBuilder` facilitate this batch registration [crates/bevy_app/src/plugin_group.rs](). The `plugin_group!` macro is used to generate these collections efficiently [crates/bevy_app/src/plugin_group.rs:120-167]().

### Plugin Group Architecture

**Diagram: PluginGroup and PluginGroupBuilder Code Entities**
```mermaid
graph TD
    subgraph "Plugin Group Module [crates/bevy_app/src/plugin_group.rs]"
        PGT["PluginGroup Trait"]
        PGB["PluginGroupBuilder"]
    end
    
    subgraph "Example Code Space [examples/app/plugin_group.rs]"
        HWP["HelloWorldPlugins"]
        P1["PrintHelloPlugin"]
        P2["PrintWorldPlugin"]
    end
    
    HWP -- "implements" --> PGT
    PGT -- "build() returns" --> PGB
    PGB -- "add(PrintHelloPlugin)" --> P1
    PGB -- "add(PrintWorldPlugin)" --> P2
    PGB -- "finish(app)" --> AppInstance["App [crates/bevy_app/src/app.rs]"]
```
Sources: [crates/bevy_app/src/plugin.rs:126-162](), [crates/bevy_app/src/plugin_group.rs](), [examples/app/plugin_group.rs:27-35]()

### Plugin Group Customization
The `PluginGroupBuilder` allows users to disable or configure specific plugins within a group before they are added to the `App` [examples/app/plugin_group.rs:14-22]().
- **disable()**: Prevents a specific plugin type from being added to the registry.
- **set()**: Replaces a plugin in the group with a configured version of the same type.

Sources: [crates/bevy_app/src/plugin_group.rs](), [examples/app/plugin_group.rs:14-22]()

## Plugin Composition and Ordering

### Uniqueness
By default, plugins are unique based on their type name [crates/bevy_app/src/plugin.rs:12-14](). If a plugin is added multiple times, Bevy will panic with `AppError::DuplicatePlugin` unless `is_unique()` is overridden to return `false` [crates/bevy_app/src/plugin.rs:87-91]().

### Plugin Insertion and Execution Order
While Bevy does not enforce a complex dependency graph for the `build()` call, the order in which `add_plugins` is invoked determines the sequential execution order for `build()`, `finish()`, and `cleanup()` [crates/bevy_app/src/plugin.rs:164-182](). The internal registry uses a vector-backed structure to preserve insertion order.

### Dynamic and Tuple Plugins
- **Function Plugins**: Any function matching the signature `fn(&mut App)` automatically implements the `Plugin` trait [crates/bevy_app/src/plugin.rs:96-100]().
- **Tuple Plugins**: Tuples of plugins (up to 15 elements) can be passed to `add_plugins` for convenient grouping, implemented via variadic macros [crates/bevy_app/src/plugin.rs:126-194]().

Sources: [crates/bevy_app/src/plugin.rs:12-100](), [crates/bevy_app/src/plugin.rs:126-194]()

## Headless and Windowed Runners

The `App` lifecycle is ultimately driven by a runner function configured via `App::set_runner` [crates/bevy_app/src/app.rs]().
- **ScheduleRunnerPlugin**: Provides a headless runner that can execute once or in a continuous loop with a specified wait duration. It handles plugin state transitions (`Ready` -> `Finish` -> `Cleanup`) prior to executing update ticks [crates/bevy_app/src/plugin.rs:103-113]().
- **WinitPlugin**: Provides a windowed runner integrating with the OS event loop via the `winit` windowing backend.

Sources: [crates/bevy_app/src/app.rs](), [crates/bevy_app/src/plugin.rs]()

---

# Page: DefaultPlugins and MinimalPlugins

# DefaultPlugins and MinimalPlugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/README.md
- examples/app/plugin_group.rs
- tests/how_to_test_apps.rs

</details>



## Purpose and Scope

This document describes `DefaultPlugins` and `MinimalPlugins`, the two primary plugin groups provided by Bevy (`[crates/bevy_internal/src/default_plugins.rs]()`) that control which engine functionality is available in an application. `DefaultPlugins` configures the full-featured Bevy experience including rendering, windowing, input handling, and audio, while `MinimalPlugins` provides only the bare minimum functionality required for headless applications, command-line tools, automated tests, or custom engine setups.

**Sources:** [crates/bevy_internal/src/default_plugins.rs:1-114]()

## Plugin Group Structure

Both `DefaultPlugins` and `MinimalPlugins` are declared using the `plugin_group!` macro (`[crates/bevy_internal/src/default_plugins.rs:3](), [crates/bevy_internal/src/default_plugins.rs:161]()`), which generates code for managing collections of plugins with optional conditional compilation and customization via the `PluginGroup` trait (`[crates/bevy_app/src/plugin_group.rs]()`).

### Plugin Composition Architecture

```mermaid
graph TB
    subgraph "DefaultPlugins Group [crates/bevy_internal/src/default_plugins.rs]"
        DP["DefaultPlugins"]
        
        subgraph "CorePlugins [Always]"
            PPH["PanicHandlerPlugin"]
            TPP["TaskPoolPlugin"]
            FCP["FrameCountPlugin"]
            TP["TimePlugin"]
            TRP["TransformPlugin"]
            DP_Diag["DiagnosticsPlugin"]
            IP["InputPlugin"]
        end
        
        subgraph "PlatformPlugins [Conditional]"
            LP["LogPlugin"]
            WP["WindowPlugin"]
            A11Y["AccessibilityPlugin"]
            WinitP["WinitPlugin"]
            SRP_D["ScheduleRunnerPlugin"]
            IFP["InputFocusPlugin"]
            IDP["InputDispatchPlugin"]
            TCH["TerminalCtrlCHandlerPlugin"]
            WAP["WebAssetPlugin"]
        end
        
        subgraph "RenderPlugins [Conditional]"
            RP["RenderPlugin"]
            ImgP["ImagePlugin"]
            MeshP["MeshPlugin"]
            CamP["CameraPlugin"]
            LightP["LightPlugin"]
            CPP["CorePipelinePlugin"]
            PipeP["PipelinedRenderingPlugin"]
            PostP["PostProcessPlugin"]
            AntiAP["AntiAliasPlugin"]
            SpriteP["SpritePlugin"]
            SpriteRP["SpriteRenderPlugin"]
            GltfP["GltfPlugin"]
            PbrP["PbrPlugin"]
            DlssP["DlssInitPlugin"]
        end

        subgraph "OtherPlugins [Conditional]"
            AssetP["AssetPlugin"]
            WSP["WorldSerializationPlugin"]
            SceneP["ScenePlugin"]
            ClipP["ClipboardPlugin"]
            TextP["TextPlugin"]
            UiP["UiPlugin"]
            UiRP["UiRenderPlugin"]
            AudioP["AudioPlugin"]
            GilrsP["GilrsPlugin"]
            AnimP["AnimationPlugin"]
            GizmoP["GizmoPlugin"]
            GizmoRP["GizmoRenderPlugin"]
            StatesP["StatesPlugin"]
            CiTestP["CiTestingPlugin"]
            RenderDebugP["RenderDebugOverlayPlugin"]
            HotPatchP["HotPatchPlugin"]
            UiWidgetsPG["UiWidgetsPlugins"]
            PickingPG["DefaultPickingPlugins"]
            IgnoreAmbP["IgnoreAmbiguitiesPlugin"]
        end
        
        DP --> PPH & TPP & FCP & TP & TRP & DP_Diag & IP
        DP -.-> LP & WP & A11Y & WinitP & SRP_D & IFP & IDP & TCH & WAP
        DP -.-> RP & ImgP & MeshP & CamP & LightP & CPP & PipeP & PostP & AntiAP & SpriteP & SpriteRP & GltfP & PbrP & DlssP
        DP -.-> AssetP & WSP & SceneP & ClipP & TextP & UiP & UiRP & AudioP & GilrsP & AnimP & GizmoP & GizmoRP & StatesP & CiTestP & RenderDebugP & HotPatchP & UiWidgetsPG & PickingPG & IgnoreAmbP
    end
```

**Sources:** [crates/bevy_internal/src/default_plugins.rs:3-106](), [crates/bevy_internal/src/default_plugins.rs:161-171]()

## DefaultPlugins Composition

`DefaultPlugins` is the standard suite for interactive applications, bundling high-level rendering, asset management, audio, and platform integrations.

### Conditionally Compiled Plugins

Plugin inclusion within `DefaultPlugins` is governed by Cargo feature flags configured in the root `Cargo.toml` (`[Cargo.toml:138-191]()`).

| Plugin | Feature Flag | File Reference |
|--------|--------------|----------------|
| `LogPlugin` | `bevy_log` | [crates/bevy_internal/src/default_plugins.rs:7-8]() |
| `InputFocusPlugin` | `bevy_input_focus` | [crates/bevy_internal/src/default_plugins.rs:15-16]() |
| `InputDispatchPlugin` | `bevy_input_focus` | [crates/bevy_internal/src/default_plugins.rs:17-18]() |
| `ScheduleRunnerPlugin` | `not(feature = "bevy_window")` | [crates/bevy_internal/src/default_plugins.rs:19-20]() |
| `WindowPlugin` | `bevy_window` | [crates/bevy_internal/src/default_plugins.rs:21-22]() |
| `AccessibilityPlugin` | `bevy_window` | [crates/bevy_internal/src/default_plugins.rs:23-24]() |
| `TerminalCtrlCHandlerPlugin` | `std` AND (`unix` OR `windows`) | [crates/bevy_internal/src/default_plugins.rs:25-27]() |
| `WebAssetPlugin` | `bevy_asset` AND (`http` OR `https`) | [crates/bevy_internal/src/default_plugins.rs:29-31]() |
| `AssetPlugin` | `bevy_asset` | [crates/bevy_internal/src/default_plugins.rs:32-33]() |
| `WorldSerializationPlugin`| `bevy_world_serialization` | [crates/bevy_internal/src/default_plugins.rs:34-35]() |
| `ScenePlugin` | `bevy_scene` | [crates/bevy_internal/src/default_plugins.rs:36-37]() |
| `WinitPlugin` | `bevy_winit` | [crates/bevy_internal/src/default_plugins.rs:39-40]() |
| `DlssInitPlugin` | `dlss` AND `not(force_disable_dlss)` | [crates/bevy_internal/src/default_plugins.rs:41-42]() |
| `RenderPlugin` | `bevy_render` | [crates/bevy_internal/src/default_plugins.rs:43-44]() |
| `ImagePlugin` | `bevy_image` | [crates/bevy_internal/src/default_plugins.rs:47-48]() |
| `MeshPlugin` | `bevy_mesh` | [crates/bevy_internal/src/default_plugins.rs:49-50]() |
| `CameraPlugin` | `bevy_camera` | [crates/bevy_internal/src/default_plugins.rs:51-52]() |
| `LightPlugin` | `bevy_light` | [crates/bevy_internal/src/default_plugins.rs:53-54]() |
| `PipelinedRenderingPlugin` | `bevy_render` AND `not(target_arch = "wasm32")` AND `multi_threaded` | [crates/bevy_internal/src/default_plugins.rs:55-57]() |
| `CorePipelinePlugin` | `bevy_core_pipeline` | [crates/bevy_internal/src/default_plugins.rs:58-59]() |
| `PostProcessPlugin` | `bevy_post_process` | [crates/bevy_internal/src/default_plugins.rs:60-61]() |
| `AntiAliasPlugin` | `bevy_anti_alias` | [crates/bevy_internal/src/default_plugins.rs:62-63]() |
| `SpritePlugin` | `bevy_sprite` | [crates/bevy_internal/src/default_plugins.rs:64-65]() |
| `SpriteRenderPlugin` | `bevy_sprite_render` | [crates/bevy_internal/src/default_plugins.rs:66-67]() |
| `ClipboardPlugin` | `bevy_clipboard` | [crates/bevy_internal/src/default_plugins.rs:68-69]() |
| `TextPlugin` | `bevy_text` | [crates/bevy_internal/src/default_plugins.rs:70-71]() |
| `UiPlugin` | `bevy_ui` | [crates/bevy_internal/src/default_plugins.rs:72-73]() |
| `UiRenderPlugin` | `bevy_ui_render` | [crates/bevy_internal/src/default_plugins.rs:74-75]() |
| `GltfPlugin` | `bevy_gltf` | [crates/bevy_internal/src/default_plugins.rs:76-77]() |
| `PbrPlugin` | `bevy_pbr` | [crates/bevy_internal/src/default_plugins.rs:78-79]() |
| `AudioPlugin` | `bevy_audio` | [crates/bevy_internal/src/default_plugins.rs:80-81]() |
| `GilrsPlugin` | `bevy_gilrs` | [crates/bevy_internal/src/default_plugins.rs:82-83]() |
| `AnimationPlugin` | `bevy_animation` | [crates/bevy_internal/src/default_plugins.rs:84-85]() |
| `GizmoPlugin` | `bevy_gizmos` | [crates/bevy_internal/src/default_plugins.rs:86-87]() |
| `GizmoRenderPlugin` | `bevy_gizmos_render` | [crates/bevy_internal/src/default_plugins.rs:88-89]() |
| `StatesPlugin` | `bevy_state` | [crates/bevy_internal/src/default_plugins.rs:90-91]() |
| `CiTestingPlugin` | `bevy_ci_testing` | [crates/bevy_internal/src/default_plugins.rs:92-93]() |
| `RenderDebugOverlayPlugin` | `render_dev_tools` | [crates/bevy_internal/src/default_plugins.rs:94-95]() |
| `HotPatchPlugin` | `hotpatching` | [crates/bevy_internal/src/default_plugins.rs:96-97]() |
| `UiWidgetsPlugins` | `bevy_ui_widgets` | [crates/bevy_internal/src/default_plugins.rs:99-100]() |
| `DefaultPickingPlugins` | `bevy_picking` | [crates/bevy_internal/src/default_plugins.rs:102-103]() |

### Internal Ambiguity Resolution (`IgnoreAmbiguitiesPlugin`)

`DefaultPlugins` automatically inserts an internal `IgnoreAmbiguitiesPlugin` (`[crates/bevy_internal/src/default_plugins.rs:117-159]()`) to silence harmless system ordering ambiguities that arise when combined feature sets interact.

| System A | System B | Ambiguity Reason |
|----------|----------|------------------|
| `bevy_ui_widgets::ImeSystems::UpdatePosition` | `bevy_sprite::update_text2d_layout` | `update_ime_position` reads `Window` state to reposition the IME cursor, while `update_text2d_layout` writes bounds for text wrapping. [crates/bevy_internal/src/default_plugins.rs:133-140]() |
| `bevy_animation::advance_animations` | `bevy_ui::ui_layout_system` | Both systems can modify `Transform` components, but `bevy_ui` manages its own layout transformations. [crates/bevy_internal/src/default_plugins.rs:147-151]() |
| `bevy_animation::animate_targets` | `bevy_ui::ui_layout_system` | Conflicting writes to `Transform` targets managed by layout systems. [crates/bevy_internal/src/default_plugins.rs:152-156]() |

**Sources:** [crates/bevy_internal/src/default_plugins.rs:7-159](), [Cargo.toml:138-191]()

## MinimalPlugins Composition

`MinimalPlugins` provides a minimal core framework needed to execute a Bevy application without rendering, windowing, or input abstractions.

### ScheduleRunnerPlugin Execution Flow

The core scheduler runner is `ScheduleRunnerPlugin`, which drives the `App` update loop (`[crates/bevy_app/src/schedule_runner.rs]()`).

```mermaid
graph LR
    subgraph "ScheduleRunnerPlugin [crates/bevy_app/src/schedule_runner.rs]"
        RunMode["RunMode Enum"]
        Once["RunMode::Once"]
        Loop["RunMode::Loop"]
        
        RunMode --> Once
        RunMode --> Loop
    end
    
    AppUpdate["bevy_app::App::update()"]
    
    Once --> AppUpdate
    Loop --> AppUpdate
    AppUpdate --> Sleep["bevy_platform::thread::sleep"]
    Sleep --> AppUpdate
```

By default, `MinimalPlugins` uses `RunMode::Loop { wait: None }`, executing loop iterations at maximum CPU speed unless configured otherwise via `ScheduleRunnerPlugin::run_loop(duration)` (`[crates/bevy_app/src/schedule_runner.rs]()`).

**Sources:** [crates/bevy_internal/src/default_plugins.rs:161-171](), [crates/bevy_app/src/schedule_runner.rs:1-100]()

## Feature-Based Composition

Bevy uses hierarchical Cargo features (`[Cargo.toml:138-191]()`) to aggregate features into profiles and collections.

### Feature Hierarchy Diagram

```mermaid
graph TD
    subgraph "Profiles [Cargo.toml]"
        P_DEFAULT["default"]
        P_2D["2d"]
        P_3D["3d"]
        P_UI["ui"]
    end
    
    subgraph "Collections [Cargo.toml]"
        C_DEV["dev"]
        C_AUDIO["audio"]
        C_SCENE["scene"]
        C_PICKING["picking"]
        C_APP["default_app"]
        C_PLAT["default_platform"]
        C_COMMON_API["common_api"]
        C_2D_RENDER["2d_bevy_render"]
        C_3D_RENDER["3d_bevy_render"]
        C_UI_API["ui_api"]
        C_UI_RENDER["ui_render"]
    end

    P_DEFAULT --> P_2D & P_3D & P_UI & C_AUDIO
    P_2D --> C_APP & C_PLAT & C_2D_RENDER & C_SCENE & C_PICKING
    P_3D --> C_APP & C_PLAT & C_3D_RENDER & C_SCENE & C_PICKING
    P_UI --> C_APP & C_PLAT & C_UI_API & C_UI_RENDER & C_SCENE & C_PICKING

    C_DEV --> B_DEV_TOOLS["bevy_dev_tools"]
    C_AUDIO --> B_AUDIO["bevy_audio"]
    C_SCENE --> B_SCENE["bevy_scene"]
    C_PICKING --> B_PICKING["bevy_picking"]
    C_APP --> B_ASSET["bevy_asset"] & B_LOG["bevy_log"] & B_STATE["bevy_state"]
    C_PLAT --> B_WINIT["bevy_winit"] & B_GILRS["bevy_gilrs"]
```

**Sources:** [Cargo.toml:138-191](), [docs/cargo_features.md:5-54]()

## Customization via `PluginGroup::set`

The `PluginGroup` trait (`[crates/bevy_app/src/plugin_group.rs]()`) allows modifying or replacing plugins within a group prior to application initialization.

### Customization Operations

| Method | Description |
|--------|-------------|
| `.set(plugin)` | Replaces an existing plugin instance of the same type within the group. |
| `.disable::<T>()` | Removes plugin type `T` from the group registration list entirely. |

### Usage Example: Fixed Timestep Headless Loop

```rust
use bevy::prelude::*;
use std::time::Duration;

fn main() {
    App::new()
        .add_plugins(MinimalPlugins.set(ScheduleRunnerPlugin::run_loop(
            Duration::from_secs_f64(1.0 / 60.0),
        )))
        .run();
}
```

**Sources:** [crates/bevy_internal/src/default_plugins.rs:161-171](), [crates/bevy_app/src/plugin_group.rs:1-100](), [examples/app/plugin_group.rs:1-59]()

---

# Page: SubApps and RenderApp

# SubApps and RenderApp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_app/src/app.rs
- crates/bevy_app/src/sub_app.rs
- crates/bevy_ecs/src/schedule/condition.rs
- crates/bevy_ecs/src/schedule/config.rs
- crates/bevy_ecs/src/schedule/mod.rs
- crates/bevy_ecs/src/schedule/schedule.rs
- crates/bevy_ecs/src/schedule/set.rs
- crates/bevy_ecs/src/schedule/stepping.rs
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

</details>



This page details Bevy's `SubApp` architecture, which implements isolated secondary ECS worlds running alongside the main application. The primary application of this system is the `RenderApp`, which isolates rendering state and execution—supporting pipelined rendering where CPU frame logic runs concurrently with GPU command recording.

## SubApp Architecture

### Core Structures

Bevy's multi-world architecture centers on the `App` structure, which contains a `SubApps` instance holding a `main` `SubApp` and a map of secondary sub-apps (`HashMap<InternedAppLabel, SubApp>`). Each `SubApp` encapsulates its own independent `World`.

Title: SubApp Relationship Diagram
```mermaid
graph TB
    App["App crates/bevy_app/src/app.rs:85"]
    SubApps["SubApps crates/bevy_app/src/app.rs:148"]
    MainSubApp["main: SubApp crates/bevy_app/src/sub_app.rs:66"]
    SecondarySubApps["sub_apps: HashMap crates/bevy_app/src/app.rs:149"]
    MainWorld["World (Main Game State)"]
    RenderWorld["World (Render State)"]

    App -->|"sub_apps"| SubApps
    SubApps -->|"main"| MainSubApp
    SubApps -->|"sub_apps"| SecondarySubApps
    MainSubApp -->|"world"| MainWorld
    SecondarySubApps -->|"RenderApp"| RenderWorld
```
Sources: [crates/bevy_app/src/app.rs:85-86](), [crates/bevy_app/src/app.rs:147-151](), [crates/bevy_app/src/sub_app.rs:66-68]()

The `SubApp` struct (`crates/bevy_app/src/sub_app.rs`) contains several core fields managing its execution context:

| Field | Type | Purpose |
|-------|------|---------|
| `world` | `World` | The isolated ECS world for this SubApp [crates/bevy_app/src/sub_app.rs:68]() |
| `update_schedule` | `Option<InternedScheduleLabel>` | The schedule run during updates [crates/bevy_app/src/sub_app.rs:78]() |
| `extract` | `Option<ExtractFn>` | Function responsible for copying data from the main world [crates/bevy_app/src/sub_app.rs:81]() |
| `plugin_registry` | `Vec<Box<dyn Plugin>>` | Plugins specific to this SubApp [crates/bevy_app/src/sub_app.rs:70]() |

Sources: [crates/bevy_app/src/sub_app.rs:66-82]()

---

## Data Flow Between Worlds

### Extract Function Architecture

SubApps use a user-defined or plugin-defined extraction hook (`ExtractFn`) to pull data from the `main` app's `World` into the sub-app's isolated `World`. This is the sole execution point where both worlds are simultaneously and mutably accessible.

Title: Data Extraction Flow
```mermaid
graph LR
    MainWorld["Main World"]
    ExtractFn["ExtractFn crates/bevy_app/src/sub_app.rs:19"]
    SubAppWorld["SubApp World"]

    MainWorld -->|"&mut World (Source)"| ExtractFn
    SubAppWorld -->|"&mut World (Destination)"| ExtractFn
    ExtractFn -->|"Copies Data / Syncs Entities"| SubAppWorld
```
Sources: [crates/bevy_app/src/sub_app.rs:19](), [crates/bevy_app/src/sub_app.rs:165-169]()

The extraction function type `ExtractFn` is defined as a boxed closure taking mutable references to both worlds:
```rust
type ExtractFn = Box<dyn FnMut(&mut World, &mut World) + Send>;
```
[crates/bevy_app/src/sub_app.rs:19-19]()

Sources: [crates/bevy_app/src/sub_app.rs:19-19](), [crates/bevy_app/src/sub_app.rs:165-169]()

---

## Update Cycle and Execution Order

### SubApps Update Sequence

The `SubApps::update` method coordinates iteration over all active apps. The main world executes its update schedule first, followed by extraction and update phases for secondary sub-apps (such as the `RenderApp`).

Title: Frame Update Sequence
```mermaid
sequenceDiagram
    participant App as "App::update crates/bevy_app/src/app.rs:158"
    participant Main as "Main SubApp crates/bevy_app/src/sub_app.rs"
    participant SubApps as "SubApps::update crates/bevy_app/src/app.rs:164"
    participant Render as "Render SubApp crates/bevy_app/src/sub_app.rs"

    App->>SubApps: update()
    SubApps->>Main: run_default_schedule()
    Note over Main: Executes Main schedule & Systems
    
    loop For each Secondary SubApp
        SubApps->>Render: extract(&mut main.world)
        Note over Render: Executes ExtractFn
        SubApps->>Render: update()
        Note over Render: Runs update_schedule
    end
    
    SubApps->>Main: world.clear_trackers()
```
Sources: [crates/bevy_app/src/app.rs:158-164](), [crates/bevy_app/src/sub_app.rs:145-153](), [crates/bevy_app/src/sub_app.rs:165-169]()

Sources: [crates/bevy_app/src/app.rs:158-164](), [crates/bevy_app/src/sub_app.rs:145-159]()

---

## The Render SubApp and Pipelined Rendering

The `RenderPlugin` initializes a dedicated `SubApp` known as the `RenderApp`. This isolation allows rendering operations (resource preparation, phase sorting, render graph execution) to run independently or in parallel with game logic.

### Pipelined Rendering Architecture

When pipelined rendering is enabled, frame $N+1$ game logic can execute on the main thread while frame $N$ rendering commands are recorded and submitted to the GPU.

Title: Pipelined Rendering Flow
```mermaid
graph TD
    MainFrameNplus1["Main App (Frame N+1 Logic)"]
    Extract["Extraction (Main -> Render World)"]
    RenderFrameN["Render App (Frame N GPU Submission)"]

    MainFrameNplus1 --> Extract
    Extract --> RenderFrameN
```
Sources: [crates/bevy_render/src/lib.rs:152-158]()

### Render Schedule and System Sets

The `RenderApp` executes schedules containing systems that interact with `wgpu` via resources like `RenderDevice` [crates/bevy_render/src/renderer/render_device.rs]() and `RenderQueue` [crates/bevy_render/src/renderer/mod.rs:141-144](). The root render loop is driven by `render_system`, which invokes the `RenderGraph` schedule [crates/bevy_render/src/renderer/mod.rs:32-48]().

Title: Render System Code Entity Map
```mermaid
graph TD
    render_system["render_system crates/bevy_render/src/renderer/mod.rs:83"]
    RenderGraph["RenderGraph Schedule crates/bevy_render/src/renderer/mod.rs:48"]
    SubmitScreenshot["submit_screenshot_commands crates/bevy_render/src/renderer/mod.rs:103"]
    SubmitReadback["submit_readback_commands crates/bevy_render/src/renderer/mod.rs:104"]
    RenderQueueSubmit["RenderQueue::submit crates/bevy_render/src/renderer/mod.rs:106"]
    WindowPresent["ExtractedWindow::present crates/bevy_render/src/view/window/mod.rs:108"]

    render_system -->|"Runs schedule"| RenderGraph
    render_system -->|"Submits screenshot cmds"| SubmitScreenshot
    render_system -->|"Submits readback cmds"| SubmitReadback
    render_system -->|"Submits command encoder"| RenderQueueSubmit
    render_system -->|"Presents window swapchain"| WindowPresent
```
Sources: [crates/bevy_render/src/renderer/mod.rs:83-138](), [crates/bevy_render/src/renderer/mod.rs:48-64]()

---

## The ExtractSchedule and bevy_extract

Data transfer from the main world to the render world occurs during the `ExtractSchedule` phase in the `RenderApp`. The `bevy_extract` crate and re-exports in `bevy_render` provide helpers like `Extract<T>` and `ExtractComponentPlugin` to simplify copying components and resources.

Title: Extract Schedule Code Entity Map
```mermaid
graph TD
    RenderApp["RenderApp SubApp crates/bevy_render/src/lib.rs:47"]
    ExtractSchedule["ExtractSchedule crates/bevy_render/src/lib.rs:110"]
    ExtractParam["Extract<T> crates/bevy_render/src/lib.rs:109"]
    ExtractPlugin["ExtractPlugin crates/bevy_render/src/lib.rs:136"]

    RenderApp -->|"Executes"| ExtractSchedule
    ExtractSchedule -->|"Uses"| ExtractParam
    ExtractPlugin -->|"Configures"| ExtractSchedule
```
Sources: [crates/bevy_render/src/lib.rs:47-136]()

For instance, window extraction syncs window dimensions and handles into the render world during `ExtractSchedule`.

```rust
if let Some(render_app) = app.get_sub_app_mut(RenderApp) {
    render_app
        .add_systems(ExtractSchedule, extract_windows.before(extract_cameras))
        // ...
}
```

Sources: [crates/bevy_render/src/lib.rs:108-111]()

---

## Creating Custom SubApps

Users can implement custom sub-apps for isolated domains like physics simulation, audio mixing, or networking by defining an `AppLabel` and registering the `SubApp`:

```rust
#[derive(AppLabel, Debug, Clone, Copy, Hash, PartialEq, Eq)]
struct PhysicsSubApp;

let mut sub_app = SubApp::new();
sub_app.update_schedule = Some(Main.intern());
sub_app.set_extract(|main_world, physics_world| {
    // Extract state from main world
});
app.insert_sub_app(PhysicsSubApp, sub_app);
```
Sources: [crates/bevy_app/src/sub_app.rs:28-65](), [crates/bevy_app/src/sub_app.rs:174-180]()

---

## SubApp Lifecycle and Plugins

SubApps manage their own plugin registries (`plugin_registry`) and build states (`PluginsState`) [crates/bevy_app/src/sub_app.rs:70-76](). When adding plugins to a `SubApp`, Bevy temporarily swaps the sub-app into an `App` container via `run_as_app` to leverage standard plugin builders [crates/bevy_app/src/sub_app.rs:122-130]().

Sources: [crates/bevy_app/src/sub_app.rs:70-76](), [crates/bevy_app/src/sub_app.rs:122-130]()

---

# Page: States and Run Conditions

# States and Run Conditions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/docs_improvement.md
- .github/ISSUE_TEMPLATE/feature_request.md
- crates/bevy_app/src/main_schedule.rs
- crates/bevy_dev_tools/src/states.rs
- crates/bevy_state/macros/src/states.rs
- crates/bevy_state/src/app.rs
- crates/bevy_state/src/commands.rs
- crates/bevy_state/src/condition.rs
- crates/bevy_state/src/lib.rs
- crates/bevy_state/src/reflect.rs
- crates/bevy_state/src/state/computed_states.rs
- crates/bevy_state/src/state/freely_mutable_state.rs
- crates/bevy_state/src/state/mod.rs
- crates/bevy_state/src/state/resources.rs
- crates/bevy_state/src/state/state_set.rs
- crates/bevy_state/src/state/states.rs
- crates/bevy_state/src/state/sub_states.rs
- crates/bevy_state/src/state/transitions.rs
- crates/bevy_state/src/state_scoped.rs
- crates/bevy_state/src/state_scoped_events.rs
- crates/bevy_ui/src/widget/inline_image.rs
- examples/ecs/run_conditions.rs
- examples/ecs/state_scoped.rs
- examples/state/computed_states.rs
- examples/state/custom_transitions.rs
- examples/state/states.rs
- examples/state/sub_states.rs
- examples/testbed/2d.rs
- examples/testbed/3d.rs
- examples/testbed/ui.rs
- examples/ui/text/inline_image.rs

</details>



In Bevy, states are app-wide, interdependent finite state machines used to model large-scale program structure, such as switching between a `MainMenu` and `InGame`, or pausing the simulation [crates/bevy_state/src/lib.rs:3-10](). The `bevy_state` crate provides the infrastructure for defining these states, managing their transitions, and conditionally executing systems based on the current state.

## State Types

Bevy supports three primary categories of states, all of which implement the `States` trait [crates/bevy_state/src/lib.rs:5-6]().

| State Type | Description | Modification Mechanism |
| :--- | :--- | :--- |
| **Standard States** | Baseline states representing independent FSMs. | Manually via `NextState<S>` [crates/bevy_state/src/lib.rs:7-10]() |
| **Sub-States** | Children of other states; removed if parents are not in a specific state. | Manually via `NextState<S>` [crates/bevy_state/src/lib.rs:11-13]() |
| **Computed States** | Fully derived values calculated from one or more source states. | Automatic via `compute` method [crates/bevy_state/src/lib.rs:14-18]() |

### State Resources
When a state `S` is initialized via `app.init_state::<S>()` or `app.insert_state(state)`, several resources are injected into the `World` [crates/bevy_state/src/app.rs:96-101](), [crates/bevy_state/src/app.rs:122-127]():
*   `State<S>`: Wraps the current state value [crates/bevy_state/src/state/resources.rs:58]().
*   `NextState<S>`: A pending state transition. Setting this triggers a transition in the next `StateTransition` schedule run [crates/bevy_state/src/state/resources.rs:151-153](). `NextState` supports `set(state)` for unconditional transitions and `set_if_different(state)` to avoid re-triggering schedules if the state value is unchanged [crates/bevy_state/src/state/resources.rs:198-205]().
*   `PreviousState<S>`: Stores the state value prior to the last transition [crates/bevy_state/src/state/resources.rs:94-96]().

Sources: [crates/bevy_state/src/lib.rs:3-18](), [crates/bevy_state/src/app.rs:96-143](), [crates/bevy_state/src/state/resources.rs:58-205]()

## State Transitions and Schedules

Transitions are handled by the `StateTransition` schedule [crates/bevy_state/src/state/transitions.rs:61](). By default, this schedule is executed once before `PreStartup` and then each frame after `PreUpdate` [crates/bevy_app/src/main_schedule.rs:18-32]().

### Transition Lifecycle
The transition process is divided into sequential `StateTransitionSystems` [crates/bevy_state/src/state/transitions.rs:81]():

1.  **DependentTransitions**: `NextState<S>` values are applied to `State<S>`, and `ComputedStates` or `SubStates` are recalculated [crates/bevy_state/src/state/transitions.rs:82-84]().
2.  **ExitSchedules**: Runs `OnExit(State)` for the old state [crates/bevy_state/src/state/transitions.rs:85]().
3.  **TransitionSchedules**: Runs `OnTransition { exited, entered }` [crates/bevy_state/src/state/transitions.rs:86]().
4.  **EnterSchedules**: Runs `OnEnter(State)` for the new state [crates/bevy_state/src/state/transitions.rs:87]().

### State Transition Execution Flow
This diagram maps the transition logic from the `NextState` request to the execution of transition schedules, bridging natural language concepts to concrete code entities.

Title: "State Transition Execution Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        NextStateSet["NextState::set(S)"]
        ApplyStateTransitionSystem["ApplyStateTransition<S>"]
        InternalApplyStateTransition["internal_apply_state_transition"]
        StateTransitionEventMsg["StateTransitionEvent<S>"]
        OnExitSchedule["Schedule::run(OnExit<S>)"]
        OnTransitionSchedule["Schedule::run(OnTransition<S>)"]
        OnEnterSchedule["Schedule::run(OnEnter<S>)"]
    end

    subgraph "Natural Language Space"
        Trigger["System requests transition"]
        Cleanup["Old state cleanup"]
        Setup["New state initialization"]
    end

    Trigger --> NextStateSet
    NextStateSet --> ApplyStateTransitionSystem
    ApplyStateTransitionSystem --> InternalApplyStateTransition
    InternalApplyStateTransition --> StateTransitionEventMsg
    InternalApplyStateTransition --> OnExitSchedule
    OnExitSchedule --> OnTransitionSchedule
    OnTransitionSchedule --> OnEnterSchedule

    Cleanup --- OnExitSchedule
    Setup --- OnEnterSchedule
```

Sources: [crates/bevy_state/src/state/transitions.rs:61-87](), [crates/bevy_app/src/main_schedule.rs:13-38](), [crates/bevy_state/src/state/resources.rs:198-205]()

## State-Scoped Entities and Messages

Bevy provides utilities to manage resource and entity lifecycles tied to states using the `state_scoped` and `state_scoped_events` modules [crates/bevy_state/src/lib.rs:63-68]().

### Entity Lifecycle
Entities can be automatically manipulated when state transitions occur. The `States` derive macro supports scoped entity management [crates/bevy_state/macros/src/states.rs:100-100]().
*   `DespawnOnEnter<S>`: Despawns the entity when the state `S` is entered [crates/bevy_state/src/state_scoped.rs:188-190]().
*   `DespawnOnExit<S>`: Despawns the entity when the state `S` is exited [crates/bevy_state/src/state_scoped.rs:147-149]().
*   `DespawnWhen<S>`: Uses a custom predicate to determine despawning based on a `StateTransitionEvent` [crates/bevy_state/src/state_scoped.rs:65-71]().
*   **Visibility and Disabling**: Marker components like `EnableOnEnter`, `DisableOnExit`, and `DisableWhen` allow toggling the `Disabled` component on entities during transitions [crates/bevy_state/src/lib.rs:95-99]().

Sources: [crates/bevy_state/src/state_scoped.rs:65-190](), [crates/bevy_state/src/state_scoped_events.rs:28-148](), [crates/bevy_state/src/lib.rs:63-68](), [crates/bevy_state/macros/src/states.rs:100-100]()

## Run Conditions

Run conditions are systems that return a `bool`, determining whether other systems in a schedule should execute [crates/bevy_ecs/src/schedule/condition.rs:13-16](). They are implemented for functions and closures that convert into `System<Out=bool>` with read-only parameters [crates/bevy_ecs/src/schedule/condition.rs:13-16]().

### State Run Conditions
The `bevy_state` crate provides specific conditions:
*   `in_state<S>(state)`: Returns `true` if `State<S>` matches the argument [crates/bevy_state/src/condition.rs:12-16]().
*   `state_changed<S>`: Returns `true` if the state `S` was changed during the current transition [crates/bevy_state/src/condition.rs:27-31]().

### Combining Run Conditions
Run conditions can be combined using methods such as `and_then`, `and_eager`, `or_else`, `or_eager`, and `not` [crates/bevy_ecs/src/schedule/condition.rs:78-310](). These combinators are implemented using `CombinatorSystem` [crates/bevy_ecs::system::combinator.rs:115-132]().

### System Run Condition Execution
Run conditions are evaluated by the `SystemExecutor` before a system runs. For `SingleThreadedExecutor`, conditions are evaluated sequentially [crates/bevy_ecs/src/schedule/executor/single_threaded.rs:89-115](). For `MultiThreadedExecutor`, conditions are evaluated in parallel where possible [crates/bevy_ecs/src/schedule/executor/multi_threaded.rs:101-130]().

Title: "Run Condition Execution Logic"
```mermaid
graph LR
    subgraph "Code Entity Space"
        SYS["my_system"]
        RC["in_state"]
        CONFIG["IntoScheduleConfigs::run_if"]
        
        SYS -- "calls" --> CONFIG
        RC -- "passed to" --> CONFIG
    end

    subgraph "Execution Logic"
        Check["SystemCondition::run"]
        Execute["System::run"]
        Skip["Execution skipped"]
    end

    CONFIG --> Check
    Check -- "returns true" --> Execute
    Check -- "returns false" --> Skip
```

Sources: [crates/bevy_state/src/condition.rs:10-35](), [crates/bevy_ecs/src/schedule/condition.rs:13-16](), [crates/bevy_ecs/src/schedule/condition.rs:78-310](), [crates/bevy_ecs/src/system/combinator.rs:115-132](), [crates/bevy_ecs/src/schedule/executor/single_threaded.rs:89-115](), [crates/bevy_ecs/src/schedule/executor/multi_threaded.rs:101-130]()

## Advanced State Patterns

### Computed States
Computed states derive their value from one or more `SourceStates` [crates/bevy_state/src/state/computed_states.rs:51-56](). They are useful for creating simplified "marker" states from complex root states. Recalculation is handled automatically when source states change via the `DependentTransitions` system set [crates/bevy_state/src/state/transitions.rs:82-84]().

### Sub-States
Sub-states are manually controlled like standard states but are "owned" by a parent state. If the parent state transitions away from the required value, the sub-state is automatically removed from the world [crates/bevy_state/src/lib.rs:11-13](). Recalculation and removal logic is handled by `StateSet::register_sub_state_systems_in_schedule` [crates/bevy_state/src/state/state_set.rs:44-48]().

### Dependency Depth and Registration
To ensure correct ordering, states have a `DEPENDENCY_DEPTH` [crates/bevy_state/src/state/states.rs:31-36](). Standard states have a depth of 0, while computed states and sub-states have a depth equal to the maximum depth of their sources plus one. The `StateSet` trait handles the registration of transition systems into the `StateTransition` schedule, ensuring parents are processed before children using `after(ApplyStateTransition::<S::RawState>::default())` [crates/bevy_state/src/state/state_set.rs:128-129]().

Sources: [crates/bevy_state/src/state/computed_states.rs:51-56](), [crates/bevy_state/src/state/states.rs:31-36](), [crates/bevy_state/src/state/state_set.rs:44-48](), [crates/bevy_state/src/state/state_set.rs:128-129](), [crates/bevy_state/src/state/transitions.rs:82-84](), [crates/bevy_state/src/lib.rs:11-13](), [examples/state/computed_states.rs:31-77]()

---

# Page: Time, Tasks, and Concurrency

# 3.6. Time, Tasks, and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_audio/Cargo.toml
- crates/bevy_input/src/common_conditions.rs
- crates/bevy_log/Cargo.toml
- crates/bevy_log/src/lib.rs
- crates/bevy_ptr/src/lib.rs
- crates/bevy_tasks/Cargo.toml
- crates/bevy_tasks/README.md
- crates/bevy_tasks/src/executor.rs
- crates/bevy_tasks/src/futures.rs
- crates/bevy_tasks/src/iter/adapters.rs
- crates/bevy_tasks/src/iter/mod.rs
- crates/bevy_tasks/src/lib.rs
- crates/bevy_tasks/src/single_threaded_task_pool.rs
- crates/bevy_tasks/src/slice.rs
- crates/bevy_tasks/src/task_pool.rs
- crates/bevy_tasks/src/thread_executor.rs
- crates/bevy_tasks/src/usages.rs
- crates/bevy_time/Cargo.toml
- crates/bevy_time/README.md
- crates/bevy_time/src/common_conditions.rs
- crates/bevy_time/src/fixed.rs
- crates/bevy_time/src/lib.rs
- crates/bevy_time/src/moment.rs
- crates/bevy_time/src/real.rs
- crates/bevy_time/src/stopwatch.rs
- crates/bevy_time/src/time.rs
- crates/bevy_time/src/timer.rs
- crates/bevy_time/src/virt.rs
- crates/bevy_utils/Cargo.toml
- crates/bevy_utils/src/lib.rs
- deny.toml
- docs/profiling.md
- examples/3d/generate_custom_mesh.rs
- examples/app/log_layers.rs
- examples/app/log_layers_ecs.rs
- examples/app/plugin.rs
- examples/async_tasks/async_channel_pattern.rs
- examples/async_tasks/async_compute.rs
- examples/ecs/system_piping.rs
- examples/time/time.rs
- examples/time/timers.rs
- examples/time/virtual_time.rs
- examples/ui/ui_scaling.rs

</details>



This page details Bevy's mechanisms for managing time, executing asynchronous tasks, and handling concurrency. It covers the `bevy_time` crate for various time tracking utilities, the `bevy_tasks` crate for thread pooling and asynchronous computation patterns, and the `bevy_log` crate for structured logging and profiling.

## Time Management (`bevy_time`)

The `bevy_time` crate provides resources and utilities for tracking time within a Bevy application. It offers different types of time, timers, and stopwatches, along with common run conditions based on time.

### Time Resources

Bevy distinguishes between several types of time, each represented by a `Time<T>` resource, where `T` is a marker type [crates/bevy_time/src/lib.rs:71-73]().

*   **`Time<Real>`**: Represents real-world time, typically updated every frame based on the system clock or a provided `Instant` [crates/bevy_time/src/lib.rs:70](). This is the most common time source for game logic.
*   **`Time<Virtual>`**: Represents virtual time, which can be manually controlled or scaled. Useful for slow-motion, fast-forward, or paused game states [crates/bevy_time/src/lib.rs:72]().
*   **`Time<Fixed>`**: Represents time for fixed-timestep updates, used in the `FixedUpdate` schedule [crates/bevy_time/src/lib.rs:71](). This ensures consistent physics and game logic regardless of frame rate.
*   **`Time`**: The default `Time` resource, which is typically an alias for `Time<Real>` or `Time<Virtual>` depending on configuration.

The `TimePlugin` initializes these resources and sets up the `time_system` to update them [crates/bevy_time/src/lib.rs:68-72](), [crates/bevy_time/src/lib.rs:83-87]().

#### `TimeUpdateStrategy`

The `TimeUpdateStrategy` resource controls how the `Time` resources are updated [crates/bevy_time/src/lib.rs:114-131]().

*   **`Automatic`**: (Default) `Time<Real>` is automatically updated each frame using `Instant::now()` or an `Instant` received from the render world via `TimeReceiver` [crates/bevy_time/src/lib.rs:120-121](), [crates/bevy_time/src/lib.rs:179-185]().
*   **`ManualInstant(Instant)`**: `Time<Real>` is updated to a specific `Instant` value. This requires manual updates each frame for time to progress [crates/bevy_time/src/lib.rs:122-124](), [crates/bevy_time/src/lib.rs:187]().
*   **`ManualDuration(Duration)`**: `Time<Real>` is incremented by a specified `Duration` each frame [crates/bevy_time/src/lib.rs:125-127](), [crates/bevy_time/src/lib.rs:188]().
*   **`FixedTimesteps(u32)`**: `Time<Real>` is incremented by the fixed timestep, multiplied by the given factor. This runs the fixed update loop a specific number of times per `App::update` call [crates/bevy_time/src/lib.rs:128-130](), [crates/bevy_time/src/lib.rs:189]().

The `time_system` is responsible for applying the chosen update strategy [crates/bevy_time/src/lib.rs:154-189]().

```mermaid
graph TD
    AppRun["App::run()"] --> FirstSchedule["First Schedule"]
    FirstSchedule --> TimeSystem["time_system"]
    TimeSystem --> StrategyCheck{"TimeUpdateStrategy?"}
    StrategyCheck -- "Automatic" --> UpdateRealAuto["Update Time<Real> with Instant::now() or RenderWorld Instant"]
    StrategyCheck -- "ManualInstant" --> UpdateRealInstant["Update Time<Real> with specified Instant"]
    StrategyCheck -- "ManualDuration" --> UpdateRealDuration["Increment Time<Real> by specified Duration"]
    StrategyCheck -- "FixedTimesteps" --> UpdateRealFixed["Increment Time<Real> by Fixed Timestep * Factor"]
    UpdateRealAuto --> UpdateVirtual["Update Time<Virtual> based on Time<Real>"]
    UpdateRealInstant --> UpdateVirtual
    UpdateRealDuration --> UpdateVirtual
    UpdateRealFixed --> UpdateVirtual
    UpdateVirtual --> OtherSchedules["Other Schedules"]

    RenderApp["RenderApp"] --> SendInstant["Send Instant to Main World"]
    SendInstant --> TimeSystem
```
**Diagram: Time Update Flow**
Sources: [crates/bevy_time/src/lib.rs:68-189]()

### Timers and Stopwatches

`bevy_time` provides `Timer` and `Stopwatch` structs for tracking durations.

*   **`Stopwatch`**: A basic utility for measuring elapsed time. It can be started, stopped, reset, and queried for its elapsed duration [crates/bevy_time/src/stopwatch.rs]().
*   **`Timer`**: Builds upon `Stopwatch` to provide a duration-based timer with different modes [crates/bevy_time/src/timer.rs:34-43]().
    *   `new(duration: Duration, mode: TimerMode)`: Creates a new timer [crates/bevy_time/src/timer.rs:47-51]().
    *   `from_seconds(duration: f32, mode: TimerMode)`: Creates a timer from a float duration [crates/bevy_time/src/timer.rs:54-67]().
    *   `tick(delta: Duration)`: Advances the timer by `delta`. This must be called manually each frame [crates/bevy_time/src/timer.rs:207-210]().
    *   `is_finished()`: Returns `true` if the timer has reached its `duration` [crates/bevy_time/src/timer.rs:93-95]().
    *   `just_finished()`: Returns `true` only on the tick the timer *just* reached its duration [crates/bevy_time/src/timer.rs:110-112]().
    *   `elapsed()`: Returns the elapsed time, clamped to the timer's `duration` for non-repeating timers [crates/bevy_time/src/timer.rs:128-130]().
    *   `duration()`: Returns the target duration of the timer [crates/bevy_time/src/timer.rs:175-177]().
    *   `mode`: A `TimerMode` enum, either `Once` or `Repeating` [crates/bevy_time/src/timer.rs:10-16]().
        *   `TimerMode::Once`: The timer finishes once and stays finished until reset.
        *   `TimerMode::Repeating`: The timer resets its elapsed time each time it finishes, allowing it to finish multiple times.

### Common Conditions

The `bevy_time::common_conditions` module provides useful run conditions for systems based on timers [crates/bevy_time/src/common_conditions.rs]().

*   `on_timer(timer: Timer)`: Creates a run condition that returns `true` when the provided `Timer` `just_finished()` [crates/bevy_time/src/common_conditions.rs:10-12](). This is commonly used for periodic events.

```rust
use bevy::prelude::*;
use bevy::time::common_conditions::on_timer;
use std::time::Duration;

fn main() {
    App::new()
        .add_plugins(DefaultPlugins)
        .add_systems(Update, my_system.run_if(on_timer(Duration::from_secs(1))))
        .run();
}

fn my_system() {
    info!("This system runs every second!");
}
```

Sources: [crates/bevy_time/src/lib.rs:68-189](), [crates/bevy_time/src/stopwatch.rs](), [crates/bevy_time/src/timer.rs:10-210](), [crates/bevy_time/src/common_conditions.rs]()

## Tasks and Concurrency (`bevy_tasks`)

The `bevy_tasks` crate provides a thread pool for executing asynchronous tasks, enabling parallel computation without blocking the main thread. It offers different task pools for various use cases.

### `TaskPool`

The core of `bevy_tasks` is the `TaskPool`, which manages a set of worker threads to execute `Future`s [crates/bevy_tasks/src/task_pool.rs:135-142]().

*   **`TaskPoolBuilder`**: Used to configure and build a `TaskPool` [crates/bevy_tasks/src/task_pool.rs:31-44]().
    *   `num_threads(usize)`: Sets the number of worker threads. Defaults to the number of logical cores [crates/bevy_tasks/src/task_pool.rs:54-57]().
    *   `stack_size(usize)`: Sets the stack size for worker threads [crates/bevy_tasks/src/task_pool.rs:59-62]().
    *   `thread_name(String)`: Provides a base name for worker threads (e.g., "MyThreadPool (0)") [crates/bevy_tasks/src/task_pool.rs:64-70]().
    *   `on_thread_spawn(impl Fn() + Send + Sync + 'static)`: A callback executed when a new thread starts [crates/bevy_tasks/src/task_pool.rs:76-92]().
    *   `on_thread_destroy(impl Fn() + Send + Sync + 'static)`: A callback executed when a thread terminates [crates/bevy_tasks/src/task_pool.rs:99-115]().
    *   `build()`: Creates the `TaskPool` [crates/bevy_tasks/src/task_pool.rs:118-121]().

*   **Spawning Tasks**:
    *   `spawn(future: impl Future + Send + 'static)`: Spawns a `Future` onto the thread pool. Returns a `Task<T>` which can be polled for the result [crates/bevy_tasks/src/task_pool.rs:900-903](). Dropping the `Task` attempts to cancel it.
    *   `scope<'env, F, T>(f: F)`: Allows spawning non-`'static` futures. The provided closure `f` receives a `Scope` object, which can spawn tasks that borrow from the environment. All tasks spawned within a scope must complete before `scope` returns [crates/bevy_tasks/src/task_pool.rs:800-809](). This is similar to `rayon::scope`.

### Single-Threaded `TaskPool`

When the `multi_threaded` feature is disabled (e.g., for WASM targets), `bevy_tasks` uses a single-threaded implementation of `TaskPool` [crates/bevy_tasks/src/single_threaded_task_pool.rs:83-84](). In this mode, tasks are executed on the main thread using `wasm_bindgen_futures::spawn_local` [crates/bevy_tasks/src/single_threaded_task_pool.rs:30-34](). The `TaskPoolBuilder` methods like `num_threads` become no-ops [crates/bevy_tasks/src/single_threaded_task_pool.rs:51-53]().

### Async Compute Patterns

Bevy provides specialized `TaskPool` resources for common asynchronous computation patterns [crates/bevy_tasks/src/usages.rs]():

*   **`ComputeTaskPool`**: For general-purpose CPU-bound computations.
*   **`AsyncComputeTaskPool`**: For computations that might involve I/O or other asynchronous operations, often used for tasks that yield frequently.
*   **`IoTaskPool`**: Specifically for I/O-bound tasks.

These are `Resource` wrappers around `TaskPool` instances, allowing them to be accessed as `SystemParam`s.

#### Example: Offloading Computation

The `async_compute` example demonstrates using `AsyncComputeTaskPool` to offload heavy computations [examples/async_tasks/async_compute.rs]().

1.  **Spawn Tasks**: A system spawns entities with a `ComputeTransform` component, which holds a `Task<CommandQueue>` [examples/async_tasks/async_compute.rs:56-114](). The task simulates work with `futures_timer::Delay` and, upon completion, creates a `CommandQueue` to apply changes to the `World` [examples/async_tasks/async_compute.rs:75-110]().
2.  **Handle Tasks**: Another system queries for `ComputeTransform` components. It uses `check_ready(&mut task.0)` to non-blockingly check if a task is complete [examples/async_tasks/async_compute.rs:133-134](). If ready, it appends the `CommandQueue` from the task to the main `Commands` and removes the `ComputeTransform` component [examples/async_tasks/async_compute.rs:135-138]().

```mermaid
graph TD
    StartupSystem["spawn_tasks"] --> GetPool["AsyncComputeTaskPool::get()"]
    GetPool --> LoopCubes["Loop for each cube"]
    LoopCubes --> SpawnEmpty["commands.spawn_empty().id()"]
    SpawnEmpty --> SpawnTask["thread_pool.spawn(...)"]
    SpawnTask --> TaskReturn["Task<CommandQueue>"]
    TaskReturn --> InsertComp["commands.entity(entity).insert(ComputeTransform(task))"]
    InsertComp --> LoopCubes

    UpdateSystem["handle_tasks"] --> QueryTasks["Query<(Entity, &mut ComputeTransform)>"]
    QueryTasks --> LoopTasks["Loop for each (entity, task)"]
    LoopTasks --> CheckReady["check_ready(&mut task.0)"]
    CheckReady -- "Task Ready" --> AppendCommands["commands.append(&mut commands_queue)"]
    AppendCommands --> RemoveComp["commands.entity(entity).remove::<ComputeTransform>()"]
    RemoveComp --> LoopTasks
    CheckReady -- "Task Not Ready" --> LoopTasks

    SpawnTask -- "Spawns Future" --> AsyncWorker["Async Task: Simulate work with Delay"]
    AsyncWorker --> CreateTransform["Create Transform"]
    CreateTransform --> CreateQueue["Create CommandQueue with World modifications"]
    CreateQueue --> ReturnQueue["Return CommandQueue"]
    ReturnQueue --> CheckReady
```
**Diagram: Async Compute Task Flow**
Sources: [crates/bevy_tasks/src/task_pool.rs:31-142](), [crates/bevy_tasks/src/single_threaded_task_pool.rs:30-84](), [crates/bevy_tasks/src/usages.rs](), [examples/async_tasks/async_compute.rs]()

## Logging and Profiling (`bevy_log`)

The `bevy_log` crate integrates the `tracing` ecosystem into Bevy applications, providing structured logging and profiling capabilities [crates/bevy_log/src/lib.rs:7-12]().

### `LogPlugin`

The `LogPlugin` is included in `DefaultPlugins` and automatically configures a platform-appropriate log collector [crates/bevy_log/src/lib.rs:13-14](), [crates/bevy_log/src/lib.rs:73-80]():

*   **`tracing-subscriber`**: Default for most platforms, logging to `stdout` [crates/bevy_log/src/lib.rs:76]().
*   **`android_log-sys`**: For Android, logging to Android logs [crates/bevy_log/src/lib.rs:77-78]().
*   **`tracing-wasm`**: For WASM, logging to the browser console [crates/bevy_log/src/lib.rs:78-79]().

#### Configuration

The `LogPlugin` can be configured via `DefaultPlugins.set(LogPlugin { ... })` [crates/bevy_log/src/lib.rs:88-96]():

*   `level`: Sets the default log level (e.g., `Level::DEBUG`, `Level::INFO`) [crates/bevy_log/src/lib.rs:90]().
*   `filter`: A string filter for `EnvFilter`, allowing fine-grained control over which logs are displayed (e.g., `"wgpu=error,bevy_render=info,bevy_ecs=trace"`) [crates/bevy_log/src/lib.rs:91](). This can also be overridden by the `RUST_LOG` environment variable [crates/bevy_log/src/lib.rs:99-102]().
*   `custom_layer`: Allows adding a custom `tracing_subscriber::Layer` [crates/bevy_log/src/lib.rs:92]().
*   `fmt_layer`: Allows customizing the default formatting layer [crates/bevy_log/src/lib.rs:93]().

Terminal color output can be disabled by setting the `NO_COLOR` environment variable [crates/bevy_log/src/lib.rs:107-110]().

### Logging Macros

`bevy_log` re-exports `tracing` macros for logging [crates/bevy_log/src/lib.rs:35-37](), [crates/bevy_log/src/lib.rs:47-49]():

*   `trace!`: Very noisy, detailed information.
*   `debug!`: Helpful for debugging.
*   `info!`: General helpful information.
*   `warn!`: Potentially problematic situations.
*   `error!`: Critical errors.

Example usage:
```rust
use bevy::prelude::*;

fn my_system() {
    trace!("This is a trace message.");
    debug!("This is a debug message.");
    info!("This is an info message.");
    warn!("This is a warning message.");
    error!("This is an error message.");
}
```

### Tracing Spans

Bevy leverages `tracing` spans for profiling. Spans measure the duration of operations.

*   `info_span!("span_name")`: Creates an `info` level span.
*   `entered()`: Enters the span, starting its timer. The timer stops when the returned guard is dropped [docs/profiling.md:44-48]().

```rust
use bevy::log::*; // Import tracing macros

fn my_profiled_system() {
    let _span = info_span!("MyProfiledSystem").entered();
    // ... code to be profiled ...
}
```

For detailed profiling, Bevy supports integration with tools like Tracy via the `trace_tracy` feature [docs/profiling.md:66-84]().

Sources: [crates/bevy_log/src/lib.rs:7-110](), [docs/profiling.md:44-84]()

---

# Page: Asset System

# Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/load_source_asset_typed.md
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
- crates/bevy_render/src/texture/mod.rs
- examples/asset/asset_decompression.rs
- examples/asset/custom_asset_reader.rs
- examples/asset/processing/asset_processing.rs

</details>



The Asset System provides asynchronous loading and management of game assets (textures, models, audio, etc.) from various sources. Assets are loaded via [`AssetServer`], stored in [`Assets<T>`] collections, and referenced through handle-based pointers [crates/bevy_asset/src/lib.rs:1-17]().

**Key Components**:
- [`AssetServer`] [crates/bevy_asset/src/server/mod.rs:66-68](): Coordinates async loading, manages [`AssetLoaders`] [crates/bevy_asset/src/server/mod.rs:73](), and tracks load states [crates/bevy_asset/src/server/mod.rs:50-51]().
- [`Assets<T>`] [crates/bevy_asset/src/assets.rs:115-119](): Typed storage for loaded assets with generational indexing via [`AssetIndexAllocator`] [crates/bevy_asset/src/assets.rs:45-54]().
- [`Handle<T>`] [crates/bevy_asset/src/handle.rs:98-122](): Reference-counted smart pointer that keeps assets alive and provides ID-based lookup [crates/bevy_asset/src/lib.rs:13-16]().
- [`AssetLoader`] [crates/bevy_asset/src/loader.rs:32-52](): Trait for converting bytes from a [`Reader`] into typed assets.
- [`AssetPath`] [crates/bevy_asset/src/path.rs:54-61](): Virtual filesystem path with optional source and label [crates/bevy_asset/src/path.rs:17-25]().

**Core Capabilities**:
- **Asynchronous loading**: Uses task pools and `async` tasks for non-blocking I/O [crates/bevy_asset/src/lib.rs:12-15]().
- **Reference counting**: Prevents premature unloading while handles exist; assets are freed when counts hit zero [crates/bevy_asset/src/lib.rs:81-83]().
- **Dependency tracking**: Automatically tracks nested assets and recursive load states [crates/bevy_asset/src/server/info.rs:25-37]().
- **Asset hot reloading**: Updates assets when source files change via the file watcher backend [crates/bevy_asset/src/lib.rs:55-64]().
- **Asset processing pipeline**: Build-time optimization for artist-authored content [crates/bevy_asset/src/processor/mod.rs:1-38]().
- **Pluggable I/O**: Support for multiple storage backends including filesystem and memory [crates/bevy_asset/src/server/mod.rs:50-51]().

For loading mechanics, handle references, and event dispatch, see [Asset Loading and Handles](#4.1). For implementing custom loaders and handling formats, see [Asset Loaders and Formats](#4.2). For asset transformation and processing workflows, see [Asset Processing Pipeline](#4.3). For I/O layers and source backends, see [Asset I/O and Sources](#4.4).

Sources: [crates/bevy_asset/src/lib.rs:1-17](), [crates/bevy_asset/src/server/mod.rs:50-76](), [crates/bevy_asset/src/assets.rs:45-54](), [crates/bevy_asset/src/handle.rs:98-122](), [crates/bevy_asset/src/loader.rs:32-52](), [crates/bevy_asset/src/path.rs:17-61]()

## Core Architecture

The asset system consists of three primary code structures: [`AssetServer`] orchestrates loading, [`Assets<T>`] collections store loaded data, and [`Handle<T>`] references provide safe access [crates/bevy_asset/src/lib.rs:12-17]().

Diagram: Component Interaction Overview
```mermaid
graph TB
    subgraph User["User Code Space"]
    System["fn setup(asset_server: Res<AssetServer>)"]
    end
    
    subgraph Server["AssetServer Entity Space"]
    Load["AssetServer::load<A>(path)"]
    Loaders["AssetLoaders"]
    Sources["AssetSources"]
    end
    
    subgraph Storage["Assets<T> Storage Space"]
    Dense["DenseAssetStorage<A>"]
    Index["AssetIndexAllocator"]
    Provider["AssetHandleProvider"]
    end
    
    subgraph Handles["Handle System Space"]
    Strong["Handle::Strong(Arc<StrongHandle>)"]
    Uuid["Handle::Uuid(Uuid, PhantomData)"]
    end
    
    System -->|"1. load()"| Load
    Load -->|"2. spawn task"| Loaders
    Loaders -->|"3. run loader"| Sources
    Sources -->|"4. read bytes"| Loaders
    Load -->|"5. return Handle"| Strong
    Strong -->|"6. ref counted"| Provider
    Provider -->|"7. allocate index"| Index
    Dense -->|"8. store asset"| Index
    Strong -->|"9. on drop"| Provider
```

Sources: [crates/bevy_asset/src/server/mod.rs:62-76](), [crates/bevy_asset/src/assets.rs:46-119](), [crates/bevy_asset/src/handle.rs:22-115]()

### AssetServer

[`AssetServer`] is the central coordination point for asset loading. It is a cloneable resource backed by `Arc<AssetServerData>`, enabling parallel access from multiple systems [crates/bevy_asset/src/server/mod.rs:61-68]().

The server tracks all asset load states in [`AssetInfos`], which maps [`AssetPath`] to [`AssetIndex`] and maintains per-asset metadata including dependencies and load progress [crates/bevy_asset/src/server/info.rs:122-141]().

For deep dives into `AssetServer::load`, load states, and `AssetEvent` streams, see [Asset Loading and Handles](#4.1).

Sources: [crates/bevy_asset/src/server/mod.rs:62-155](), [crates/bevy_asset/src/server/info.rs:122-141]()

### Assets Collections

[`Assets<T>`] is a resource that stores loaded assets of type `T`, providing generational runtime indexing via [`AssetIndex`] [crates/bevy_asset/src/assets.rs:18-26](). [`DenseAssetStorage<A>`] uses a vector-based layout combined with [`AssetIndexAllocator`] to recycle identifiers and prevent use-after-free bugs [crates/bevy_asset/src/assets.rs:45-119]().

Procedural assets can be manually injected into collections using [`Assets::add`] [crates/bevy_asset/src/lib.rs:65-69]().

Sources: [crates/bevy_asset/src/assets.rs:18-119]()

### Handle System

[`Handle<A>`] is a smart pointer to assets with reference-counted (`Handle::Strong`) and static (`Handle::Uuid`) variants [crates/bevy_asset/src/handle.rs:115-122](). When a strong handle is cloned, its inner [`StrongHandle`] reference count increments; dropping the final handle triggers cleanup through [`AssetHandleProvider`] [crates/bevy_asset/src/handle.rs:22-96]().

Diagram: Handle Lifecycle
```mermaid
graph TB
    subgraph HandleEnum["Handle<A: Asset>"]
    Strong["Handle::Strong(Arc<StrongHandle>)"]
    Uuid["Handle::Uuid(Uuid, PhantomData)"]
    end
    
    subgraph StrongHandleData["StrongHandle"]
    Index["index: AssetIndex"]
    TypeId["type_id: TypeId"]
    DropSender["drop_sender: Sender<DropEvent>"]
    end
    
    subgraph Provider["AssetHandleProvider"]
    Allocator["AssetIndexAllocator"]
    DropReceiver["drop_receiver"]
    end
    
    Strong --> StrongHandleData
    StrongHandleData --> DropSender
    DropSender -.->|"on Arc::drop"| DropReceiver
    DropReceiver -.->|"track_assets"| Removal["recycle()"]
```

For complete reference counting mechanics, weak handles, and handle lifecycle details, see [Asset Loading and Handles](#4.1).

Sources: [crates/bevy_asset/src/handle.rs:22-122](), [crates/bevy_asset/src/assets.rs:46-89]()

---

## Sub-Topics and Child Pages

- **[Asset Loading and Handles](#4.1)**: Covers `AssetServer::load`, strong and weak reference semantics, reference counting drop events, load states, and `AssetEvent` emission.
- **[Asset Loaders and Formats](#4.2)**: Explains the [`AssetLoader`] trait, [`LoadContext`] usage, labeled sub-assets, image format support in `bevy_image`, and glTF loading via `bevy_gltf`.
- **[Asset Processing Pipeline](#4.3)**: Documents [`AssetProcessor`], the [`Process`] trait, [`LoadTransformAndSave`], transaction logging, and processed asset modes.
- **[Asset I/O and Sources](#4.4)**: Details `AssetReader` and `AssetWriter` traits, `AssetSource` backend configurations, hot-reloading watchers, and the structure of the `assets/` directory.

Sources: [crates/bevy_asset/src/lib.rs:1-97](), [crates/bevy_asset/src/loader.rs:32-52](), [crates/bevy_asset/src/processor/mod.rs:1-101](), [crates/bevy_asset/src/io/source.rs:117-149]()

---

# Page: Asset Loading and Handles

# Asset Loading and Handles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/load_source_asset_typed.md
- _release-content/migration-guides/transformed_asset_from_loaded.md
- crates/bevy_asset/src/asset_changed.rs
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
- crates/bevy_ecs/macros/src/query_data.rs
- crates/bevy_ecs/macros/src/query_filter.rs
- crates/bevy_ecs/macros/src/world_query.rs
- crates/bevy_ecs/src/query/world_query.rs
- crates/bevy_render/src/texture/mod.rs
- examples/asset/asset_decompression.rs
- examples/asset/custom_asset_reader.rs
- examples/asset/processing/asset_processing.rs

</details>



This page documents the primary mechanisms for loading assets and managing their lifecycle through the handle system in Bevy. It covers `AssetServer::load`, `Handle<T>` reference counting, reference counting via `StrongHandle` and `AssetHandleProvider`, asset events, and typed storage collections (`Assets<T>`).

Sources: [crates/bevy_asset/src/lib.rs:1-17](), [crates/bevy_asset/src/server/mod.rs:50-68]()

---

## Overview: The Asset Loading Model

Bevy's asset system decouples asset loading from usage via handle indirection. The `AssetServer` resource coordinates asynchronous loading via `IoTaskPool`, storing loaded assets in strongly typed `Assets<T>` collections. `Handle<T>` pointers provide reference-counted memory management and allow entities to be initialized before assets finish loading.

| Component | Purpose | Code Entity / Location |
|-----------|---------|------------------------|
| `AssetServer` | Coordinates async asset loading, caching, and dependency tracking | `pub struct AssetServer` [crates/bevy_asset/src/server/mod.rs:65-68]() |
| `Assets<T>` | Generational typed storage for loaded assets | `pub struct Assets<A: Asset>` [crates/bevy_asset/src/assets.rs:105-180]() |
| `Handle<T>` | Reference-counted or UUID-based pointer to an asset | `pub enum Handle<A: Asset>` [crates/bevy_asset/src/handle.rs:113-122]() |
| `AssetHandleProvider` | Manages handle allocation and drop event channels for type `A` | `pub struct AssetHandleProvider` [crates/bevy_asset/src/handle.rs:21-27]() |

Sources: [crates/bevy_asset/src/lib.rs:12-16](), [crates/bevy_asset/src/server/mod.rs:65-68](), [crates/bevy_asset/src/handle.rs:21-27](), [crates/bevy_asset/src/handle.rs:113-122]()

---

## Loading Assets with `AssetServer::load`

### Execution Flow and Code Mapping

When user code calls `AssetServer::load`, the request delegates to path resolution and handle creation via `AssetInfos`, launching an async task on `IoTaskPool` if the asset is not already tracked or loaded.

Title: "AssetServerLoadFlow"
```mermaid
sequenceDiagram
    participant UserSys as "UserSystem"
    participant Srv as "AssetServer"
    participant Infos as "AssetInfos"
    participant TaskPool as "IoTaskPool"
    participant Store as "Assets<T>"

    UserSys->>Srv: "load<T>(path)"
    Srv->>Infos: "get_or_create_path_handle"
    Infos-->>Srv: "Handle<T>"
    Srv-->>UserSys: "Handle<T>"
    Srv->>TaskPool: "spawn(load_internal)"
    Note over TaskPool: "Reads bytes via AssetReader, decodes via AssetLoader"
    TaskPool->>Srv: "AssetLoader::load().await"
    Srv->>Store: "insert(index, asset)"
    Srv->>Srv: "send InternalAssetEvent::Loaded"
```
Sources: [crates/bevy_asset/src/server/mod.rs:53-60](), [crates/bevy_asset/src/loader.rs:40-45](), [crates/bevy_asset/src/server/info.rs:153-165]()

### Loading Methods and Builders

The `AssetServer` and related types offer specialized loading interfaces:
- `AssetServer::load`: Loads an asset of type `A` from an `Into<AssetPath>` [crates/bevy_asset/src/lib.rs:20-23]()
- Path formats combine virtual filesystem sources, paths, and optional sub-asset labels (e.g., `"models/scene.gltf#Mesh0"`) [crates/bevy_asset/src/path.rs:19-48]()

Sources: [crates/bevy_asset/src/lib.rs:20-23](), [crates/bevy_asset/src/path.rs:19-48]()

### Load State Tracking

`AssetInfo` tracks individual and recursive dependency load states:
- `load_state`: Status of the primary asset (`LoadState::NotLoaded`, `Loading`, `Loaded`, `Failed`) [crates/bevy_asset/src/server/info.rs:29]()
- `dep_load_state`: Status of direct dependencies [crates/bevy_asset/src/server/info.rs:30]()
- `rec_dep_load_state`: Status of the full recursive dependency tree [crates/bevy_asset/src/server/info.rs:31]()

Sources: [crates/bevy_asset/src/server/info.rs:25-31]()

---

## Handles and Reference Counting

### Handle Architecture

Handles are categorized into strong and UUID references. `Handle::Strong` encapsulates an `Arc<StrongHandle>`, participating in automated reference counting.

Title: "HandleCodeMapping"
```mermaid
classDiagram
    class Handle~A~ {
        <<enumeration>>
        +Strong(Arc~StrongHandle~)
        +Uuid(Uuid, PhantomData)
        +id() AssetId~A~
    }

    class StrongHandle {
        +index: AssetIndex
        +type_id: TypeId
        +asset_server_managed: bool
        +path: Option~AssetPath~
        +drop_sender: Sender~DropEvent~
        +drop()
    }

    class AssetHandleProvider {
        +allocator: Arc~AssetIndexAllocator~
        +drop_sender: Sender~DropEvent~
        +drop_receiver: Receiver~DropEvent~
        +reserve_handle() UntypedHandle
    }

    Handle~A~ --> StrongHandle: "wraps"
    AssetHandleProvider --> StrongHandle: "creates via get_handle"
    StrongHandle --> DropEvent: "sends on drop"
```
Sources: [crates/bevy_asset/src/handle.rs:21-27](), [crates/bevy_asset/src/handle.rs:80-96](), [crates/bevy_asset/src/handle.rs:113-122]()

### Reference Counting and Drop Mechanics

When all clones of a `StrongHandle` are dropped, `StrongHandle::drop` transmits a `DropEvent` containing the `ErasedAssetIndex` to the `AssetHandleProvider` channel [crates/bevy_asset/src/handle.rs:89-95](). The asset storage subsequently reclaims the generational slot via `AssetIndexAllocator::recycle` and evicts the asset data [crates/bevy_asset/src/assets.rs:88-92](), [crates/bevy_asset/src/assets.rs:171-176]().

Sources: [crates/bevy_asset/src/handle.rs:89-95](), [crates/bevy_asset/src/assets.rs:88-92](), [crates/bevy_asset/src/assets.rs:171-176]()

---

## Asset ID, Index, and Typed Storage

`AssetIndex` combines a 32-bit `generation` and a 32-bit integer `index` (`AssetIndex::to_bits` / `AssetIndex::from_bits`) to prevent stale handle reuse [crates/bevy_asset/src/assets.rs:20-43](). The `Assets<T>` collection wraps dense storage, providing methods like `get`, `insert`, and `remove` [crates/bevy_asset/src/assets.rs:115-180](). Procedural assets are added directly via `Assets::add` [crates/bevy_asset/src/lib.rs:68-69]().

Sources: [crates/bevy_asset/src/lib.rs:65-74](), [crates/bevy_asset/src/assets.rs:20-43](), [crates/bevy_asset/src/assets.rs:115-180]()

---

## Asset Events

Asset lifecycle changes are broadcast via `AssetEvent<T>` messages emitted into the ECS world:
- `AssetEvent::Added`: Inserted into `Assets<T>` [crates/bevy_asset/src/assets.rs:143-157]()
- `AssetEvent::Modified`: Replaced or mutated in place [crates/bevy_asset/src/assets.rs:151-157]()
- `AssetEvent::Removed`: Evicted from storage upon handle drop [crates/bevy_asset/src/assets.rs:171-176]()

Sources: [crates/bevy_asset/src/assets.rs:2](), [crates/bevy_asset/src/assets.rs:143-176]()

---

# Page: Asset Loaders and Formats

# Asset Loaders and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/gltf_node_instances.md
- _release-content/migration-guides/hdr_cubemap_loading.md
- _release-content/release-notes/equirectangular_cubemaps.md
- crates/bevy_gltf/Cargo.toml
- crates/bevy_gltf/src/assets.rs
- crates/bevy_gltf/src/label.rs
- crates/bevy_gltf/src/lib.rs
- crates/bevy_gltf/src/loader/extensions/ext_mesh_gpu_instancing.rs
- crates/bevy_gltf/src/loader/extensions/khr_materials_anisotropy.rs
- crates/bevy_gltf/src/loader/extensions/khr_materials_clearcoat.rs
- crates/bevy_gltf/src/loader/extensions/khr_materials_specular.rs
- crates/bevy_gltf/src/loader/extensions/mod.rs
- crates/bevy_gltf/src/loader/gltf_ext/material.rs
- crates/bevy_gltf/src/loader/gltf_ext/texture.rs
- crates/bevy_gltf/src/loader/mod.rs
- crates/bevy_gltf/src/vertex_attributes.rs
- crates/bevy_image/Cargo.toml
- crates/bevy_image/src/basis.rs
- crates/bevy_image/src/compressed_image_saver/ctt.rs
- crates/bevy_image/src/compressed_image_saver/ctt_helpers.rs
- crates/bevy_image/src/compressed_image_saver/mod.rs
- crates/bevy_image/src/compressed_image_saver/universal.rs
- crates/bevy_image/src/ctt_format.rs
- crates/bevy_image/src/dds.rs
- crates/bevy_image/src/dynamic_texture_atlas_builder.rs
- crates/bevy_image/src/equirectangular.rs
- crates/bevy_image/src/exr_texture_loader.rs
- crates/bevy_image/src/hdr_texture_loader.rs
- crates/bevy_image/src/image.rs
- crates/bevy_image/src/image_loader.rs
- crates/bevy_image/src/image_texture_conversion.rs
- crates/bevy_image/src/ktx2.rs
- crates/bevy_image/src/lib.rs
- crates/bevy_image/src/saver.rs
- crates/bevy_image/src/texture_atlas_builder.rs

</details>



This page documents the asset loader system in Bevy, which defines how raw file bytes are parsed and converted into in-memory asset types. Asset loaders implement format-specific parsing logic (e.g., PNG decoding, glTF parsing) and integrate with the broader asset loading pipeline.

For information about the asset loading workflow and `AssetServer` coordination, see Asset Loading and Handles. For asset processing and optimization pipelines, see Asset Processing Pipeline. For I/O operations and reading asset bytes, see Asset I/O and Sources.

## Purpose and Architecture

Asset loaders bridge the gap between raw file bytes and typed `Asset` values stored in `Assets<T>` collections. Each loader:

- Implements the `AssetLoader` trait for a specific asset type.
- Supports one or more file extensions.
- Can load dependencies and create labeled sub-assets.
- Provides configurable `Settings` for customization.
- Operates asynchronously within the asset loading pipeline using background tasks.

The system supports automatic loader selection based on file extension, explicit loader specification via asset metadata, and runtime loader registration via the `AssetServer`.

Title: "Asset Loading Data Flow"
```mermaid
graph TD
    AssetPath["AssetPath"]
    AssetServer["AssetServer"]
    LoaderSelection["LoaderSelection"]
    AssetLoader["AssetLoader::load"]
    Reader["Reader"]
    LoadContext["LoadContext"]
    LoadedAsset["LoadedAsset"]
    AssetsCollection["Assets"]
    
    AssetPath --> AssetServer
    AssetServer --> LoaderSelection
    LoaderSelection --> AssetLoader
    Reader --> AssetLoader
    AssetLoader --> LoadContext
    LoadContext --> AssetLoader
    AssetLoader --> LoadedAsset
    LoadedAsset --> AssetsCollection
```

Sources: [crates/bevy_asset/src/loader.rs:32-52](), [crates/bevy_asset/src/server/mod.rs:50-68]()

## AssetLoader Trait

The `AssetLoader` trait defines the interface for converting raw bytes into typed assets. All loaders must implement this trait and be registered with the `AssetServer`.

**Core Trait Definition:**

| Component | Type | Description |
|-----------|------|-------------|
| `Asset` | Associated Type | The top level `Asset` loaded by this loader [crates/bevy_asset/src/loader.rs:34]() |
| `Settings` | Associated Type | Configuration parameters for the loader (serializable) [crates/bevy_asset/src/loader.rs:36]() |
| `Error` | Associated Type | Error type which could be encountered [crates/bevy_asset/src/loader.rs:38]() |
| `load()` | Async Method | Core loading logic that processes bytes into assets [crates/bevy_asset/src/loader.rs:40-45]() |
| `extensions()` | Method | File extensions supported by this loader [crates/bevy_asset/src/loader.rs:49-51]() |

**Type-Erased Access:**

The `ErasedAssetLoader` trait provides dynamic dispatch capabilities, allowing the `AssetServer` to work with loaders without knowing their concrete types at compile time [crates/bevy_asset/src/loader.rs:55-78]().

Title: "Asset Loader Type Erasure"
```mermaid
graph LR
    AssetLoader["AssetLoader"]
    ErasedAssetLoader["ErasedAssetLoader"]
    AssetLoaders["AssetLoaders"]
    
    AssetLoader -->|"impl"| ErasedAssetLoader
    ErasedAssetLoader -->|"stored"| AssetLoaders
```

Sources: [crates/bevy_asset/src/loader.rs:32-133](), [crates/bevy_asset/src/server/loaders.rs:14-29]()

## LoadContext and Dependency Management

The `LoadContext` provides the runtime environment for asset loading operations. It tracks dependencies, manages labeled sub-assets, and provides utilities for loading nested assets.

Title: "LoadContext Internal Components"
```mermaid
graph TD
    LoadContext["LoadContext"]
    AssetServer["AssetServer"]
    AssetPath["AssetPath"]
    Dependencies["Dependencies"]
    LoaderDeps["LoaderDependencies"]
    LabeledAssets["LabeledAssets"]
    
    LoadContext --> AssetServer
    LoadContext --> AssetPath
    LoadContext --> Dependencies
    LoadContext --> LoaderDeps
    LoadContext --> LabeledAssets
```

**Key Operations:**

| Method | Purpose | Side Effects |
|--------|---------|--------------|
| `load<A>()` | Load a dependency asset | Adds to dependencies, returns `Handle<A>` [crates/bevy_asset/src/loader.rs:571-574]() |
| `loader()` | Create nested loader builder | Enables immediate/deferred dependency loading [crates/bevy_asset/src/loader.rs:581-583]() |
| `add_labeled_asset()` | Add sub-asset with label | Stores in labeled assets, creates handle [crates/bevy_asset/src/loader.rs:422-425]() |
| `labeled_asset_scope()` | Load sub-asset with isolated context | Tracks sub-asset dependencies separately [crates/bevy_asset/src/loader.rs:401-410]() |
| `read_asset_bytes()` | Read raw asset file | Adds to loader dependencies with hash [crates/bevy_asset/src/loader.rs:511-517]() |

Sources: [crates/bevy_asset/src/loader.rs:318-588](), [crates/bevy_asset/src/loader_builders.rs:1-244]()

## Loader Registration and Selection

Asset loaders are registered with the `AssetServer` and stored in the `AssetLoaders` collection.

Title: "Loader Registration Sequence"
```mermaid
graph TD
    App["App"]
    AssetServer["AssetServer"]
    AssetLoaders["AssetLoaders"]
    TypePath["TypePathMap"]
    Extensions["ExtensionMap"]
    TypeId["TypeIdMap"]
    
    App --> AssetServer
    AssetServer --> AssetLoaders
    AssetLoaders --> TypePath
    AssetLoaders --> Extensions
    AssetLoaders --> TypeId
```

Sources: [crates/bevy_asset/src/server/mod.rs:198-201](), [crates/bevy_asset/src/server/loaders.rs:14-212]()

## Loaded Assets and Labeled Assets

The `LoadedAsset<A>` structure represents the result of a successful asset load operation, containing the root asset and any labeled sub-assets.

Title: "Labeled Asset Hierarchy"
```mermaid
graph TD
    GltfFile["GltfFile"]
    GltfAsset["Gltf"]
    Scene0["Scene0"]
    Mesh0["Mesh0"]
    Material0["Material0"]
    
    GltfFile -->|"GltfLoader::load"| GltfAsset
    GltfAsset -.->|"labeled_assets"| Scene0
    GltfAsset -.->|"labeled_assets"| Mesh0
    GltfAsset -.->|"labeled_assets"| Material0
    
    Scene0 -->|"Handle<Scene>"| SceneAsset["SceneAsset"]
    Mesh0 -->|"Handle<Mesh>"| MeshAsset["MeshAsset"]
    Material0 -->|"Handle<StandardMaterial>"| MaterialAsset["MaterialAsset"]
```

Sources: [crates/bevy_asset/src/loader.rs:135-157](), [crates/bevy_asset/src/path.rs:100-104]()

## Image Loaders and Formats

Bevy provides a comprehensive `ImageLoader` [crates/bevy_image/src/image_loader.rs:14]() that supports numerous formats through the `image` crate as well as specialized loaders for GPU-native formats such as KTX2 [crates/bevy_image/src/ktx2.rs:30]() and DDS [crates/bevy_image/src/dds.rs:20]().

### Supported Formats (`bevy_image`)

| Format | Feature Flag | Loader Type | Description |
|--------|--------------|-------------|-------------|
| PNG, JPEG, GIF, BMP, TIFF, WEBP, ICO, QOI, PNM, FF | `png`, `jpeg`, `gif`, `bmp`, `tiff`, `webp`, `ico`, `qoi`, `pnm`, `ff` | `ImageLoader` [crates/bevy_image/src/image_loader.rs:13]() | General-purpose image loader leveraging the `image` crate [crates/bevy_image/src/image_loader.rs:20-49]() |
| KTX2 | `ktx2` | `ImageLoader` (`ktx2_buffer_to_image`) [crates/bevy_image/src/ktx2.rs:30]() | Loader for KTX2 files supporting supercompression and transcoding [crates/bevy_image/src/ktx2.rs:51-104]() |
| DDS | `dds` | `ImageLoader` (`dds_buffer_to_image`) [crates/bevy_image/src/dds.rs:20]() | Loader for DirectDraw Surface files supporting D3D/DXGI formats [crates/bevy_image/src/dds.rs:138-200]() |
| HDR | `hdr` | `ImageLoader` (`hdr_buffer_to_image`) [crates/bevy_image/src/hdr_texture_loader.rs:1-10]() | Loader for High Dynamic Range environment maps |
| EXR | `exr` | `ImageLoader` (`exr_buffer_to_image`) [crates/bevy_image/src/exr_texture_loader.rs:1-10]() | Loader for OpenEXR high-fidelity images |

The `ImageLoaderSettings` struct [crates/bevy_image/src/image_loader.rs:134]() configures decoding options, format detection settings [crates/bevy_image/src/image_loader.rs:90-101](), and texture array layouts [crates/bevy_image/src/image_loader.rs:104-129]().

Title: "CompressedImageSaver Workflow"
```mermaid
graph TD
    InputImage["InputImage"]
    CompressedImageSaver["CompressedImageSaver"]
    Transcoding["Transcoding"]
    MipmapGeneration["MipmapGeneration"]
    OutputKtx2["OutputKtx2"]

    InputImage --> CompressedImageSaver
    CompressedImageSaver --> Transcoding
    Transcoding --> MipmapGeneration
    MipmapGeneration --> OutputKtx2
```

Sources: [crates/bevy_image/src/image_loader.rs:1-45](), [crates/bevy_image/Cargo.toml:18-52](), [crates/bevy_image/src/ktx2.rs:30](), [crates/bevy_image/src/dds.rs:20]()

## Settings and Metadata

Asset loaders can be configured via `Settings` types serialized in asset metadata files [crates/bevy_asset/src/loader.rs:36]().

Title: "Asset Settings and Meta Resolution"
```mermaid
graph TD
    AssetMeta["AssetMeta"]
    LoaderSettings["LoaderSettings"]
    LoadWithSettings["LoadWithSettings"]
    MetaTransform["MetaTransform"]
    DefaultSettings["DefaultSettings"]
    FileSettings["FileSettings"]
    RuntimeSettings["RuntimeSettings"]
    FinalSettings["FinalSettings"]
    AssetLoader["AssetLoader"]
    
    AssetMeta --> LoaderSettings
    DefaultSettings -.-> FileSettings
    FileSettings -.-> RuntimeSettings
    RuntimeSettings --> FinalSettings
    LoadWithSettings --> MetaTransform
    MetaTransform --> RuntimeSettings
    FinalSettings --> AssetLoader
```

Sources: [crates/bevy_asset/src/loader.rs:36](), [crates/bevy_asset/src/handle.rs:89-92]()

## glTF Loader Implementation

The `GltfLoader` parses `.gltf` and `.glb` files into a hierarchy of Bevy assets [crates/bevy_gltf/src/loader/mod.rs:144-169]().

- **Coordination**: Uses `LoadContext` to load external buffers and textures as dependencies [crates/bevy_gltf/src/loader/mod.rs:9-11]().
- **Sub-assets**: Produces `Gltf` (root), `Scene`, `Mesh`, `GltfNode`, and `GltfMaterial` as labeled assets [crates/bevy_gltf/src/lib.rs:156-159](), indexed via `GltfAssetLabel` [crates/bevy_gltf/src/label.rs:1-10]().
- **Extensions**: Supports Khronos extensions like `KHR_lights_punctual` and `KHR_materials_transmission` via `GltfExtensionHandler` [crates/bevy_gltf/src/loader/extensions/mod.rs:62]().
- **Vertex Attributes**: Converts vertex attribute data into `MeshVertexAttribute` formats via `convert_attribute` [crates/bevy_gltf/src/vertex_attributes.rs:1-153]().

Sources: [crates/bevy_gltf/src/loader/mod.rs:144-169](), [crates/bevy_gltf/src/lib.rs:85-128](), [crates/bevy_gltf/src/label.rs:1-10](), [crates/bevy_gltf/src/loader/extensions/mod.rs:62](), [crates/bevy_gltf/src/vertex_attributes.rs:1-153]()

## Error Handling

Asset loaders can fail due to I/O issues, parsing errors, or missing dependencies.

Title: "Asset System Error Propagation"
```mermaid
graph TD
    LoaderError["LoaderError"]
    AssetLoadError["AssetLoadError"]
    ReaderError["AssetReaderError"]
    AssetEvent["AssetLoadFailedEvent"]
    
    LoaderError -->|"Into"| AssetLoadError
    ReaderError --> AssetLoadError
    AssetLoadError --> AssetEvent
```

Sources: [crates/bevy_asset/src/loader.rs:6](), [crates/bevy_asset/src/server/info.rs:26-50](), [crates/bevy_asset/src/io/mod.rs:50-64]()

---

# Page: Asset Processing Pipeline

# Asset Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/load_source_asset_typed.md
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
- crates/bevy_render/src/texture/mod.rs
- examples/asset/asset_decompression.rs
- examples/asset/custom_asset_reader.rs
- examples/asset/processing/asset_processing.rs

</details>



This page documents Bevy's asset processing architecture, which automatically transforms artist-authored source assets into optimized runtime formats. This covers the `AssetProcessor` resource, the `Process` trait, the high-level `LoadTransformAndSave` pattern, write-ahead transaction logging for crash recovery, and processed versus unprocessed server modes.

---

## Overview

The asset processing subsystem functions as a build system for game assets. It reads raw assets from an unprocessed `AssetSource`, executes user-defined processing tasks through `Process` implementations, and writes optimized outputs to a processed `AssetSource` [crates/bevy_asset/src/processor/mod.rs:83-85](). 

Key design principles include [crates/bevy_asset/src/processor/mod.rs:7-16]():
- **Automatic**: New or modified source assets are automatically reprocessed without manual intervention.
- **Configurable**: Behavior is parameterized per-asset via `.meta` files and metadata settings.
- **Lossless**: Source files remain untouched, preserving raw authoring assets.
- **Deterministic**: Consistent inputs yield identical outputs, with hashes caching results.
- **Crash-Resistant**: A write-ahead transaction log prevents corruption during unexpected interruptions.

**Server Modes** [crates/bevy_asset/src/server/mod.rs:84-89]():
- `AssetServerMode::Unprocessed`: Loads raw source assets directly [crates/bevy_asset/src/server/mod.rs:85-86]().
- `AssetServerMode::Processed`: Loads pre-built and optimized assets from the destination [crates/bevy_asset/src/server/mod.rs:87-89]().

Sources: [crates/bevy_asset/src/processor/mod.rs:1-17](), [crates/bevy_asset/src/server/mod.rs:84-89]()

---

## Core Components

### AssetProcessor

The `AssetProcessor` resource orchestrates the background processing queue and maintains an internal `AssetServer` for resolving source dependencies [crates/bevy_asset/src/processor/mod.rs:97-101]().

**Key internal fields** [crates/bevy_asset/src/processor/mod.rs:105-118]():
- `processing_state`: An `Arc<ProcessingState>` holding global and per-asset status [crates/bevy_asset/src/processor/mod.rs:107]()
- `log_factory`: A `Mutex<Option<Box<dyn ProcessorTransactionLogFactory>>>` for creating crash-recovery logs [crates/bevy_asset/src/processor/mod.rs:113]()
- `processors`: A `RwLock<Processors>` collection mapping processor type paths to concrete `Process` instances [crates/bevy_asset/src/processor/mod.rs:116]()
- `sources`: An `Arc<AssetSources>` reference containing readers and writers for both source and processed data [crates/bevy_asset/src/processor/mod.rs:117]()

Sources: [crates/bevy_asset/src/processor/mod.rs:97-118]()

### Process Trait

The low-level `Process` trait defines custom transformation routines from source bytes to processed output [crates/bevy_asset/src/processor/process.rs:31-46]().

**Associated types and functions**:
- `Settings`: User configuration serialized into `.meta` files [crates/bevy_asset/src/processor/process.rs:33]()
- `OutputLoader`: The `AssetLoader` used to load the final output [crates/bevy_asset/src/processor/process.rs:35]()
- `process`: Asynchronous method accepting a `ProcessContext`, settings, and a `Writer` [crates/bevy_asset/src/processor/process.rs:38-45]()

Sources: [crates/bevy_asset/src/processor/process.rs:31-46]()

### LoadTransformAndSave Pattern

`LoadTransformAndSave` is the standard high-level implementation of `Process`, compartmentalizing workflows into three steps [crates/bevy_asset/src/processor/process.rs:48-55]():
1. **Load**: Loads the raw asset using an `AssetLoader` (`L`) [crates/bevy_asset/src/processor/process.rs:48]()
2. **Transform**: Converts the loaded type via an `AssetTransformer` (`T`) [crates/bevy_asset/src/processor/process.rs:48-51]()
3. **Save**: Serializes the transformed output using an `AssetSaver` (`S`) [crates/bevy_asset/src/processor/process.rs:51]()

Sources: [crates/bevy_asset/src/processor/process.rs:48-74]()

---

## Processing Architecture

### Component Relationships

The following diagram maps the logical asset processing architecture to concrete code structures within `bevy_asset`.

Title: "Asset Processing Architecture and Code Entities"
```mermaid
graph TB
    subgraph "ApplicationSpace"
        App["App"]
        AssetPlugin["AssetPlugin"]
        AssetServerMode["AssetServerMode"]
    end
    
    subgraph "bevy_asset::processor"
        AssetProcessor["AssetProcessor"]
        AssetProcessorData["AssetProcessorData"]
        ProcessingState["ProcessingState"]
        ProcessorTransactionLog["ProcessorTransactionLog"]
    end
    
    subgraph "bevy_asset::io"
        AssetSources["AssetSources"]
        ErasedAssetReader["ErasedAssetReader"]
        ErasedAssetWriter["ErasedAssetWriter"]
    end
    
    subgraph "bevy_asset::processor::process"
        Process["Process"]
        LoadTransformAndSave["LoadTransformAndSave"]
    end
    
    App --> AssetPlugin
    AssetPlugin --> AssetServerMode
    AssetServerMode --> AssetProcessor
    AssetProcessor --> AssetProcessorData
    AssetProcessorData --> ProcessingState
    AssetProcessorData --> ProcessorTransactionLog
    AssetProcessorData --> AssetSources
    AssetSources --> ErasedAssetReader
    AssetSources --> ErasedAssetWriter
    AssetProcessorData --> Process
    Process --> LoadTransformAndSave
```
Sources: [crates/bevy_asset/src/processor/mod.rs:97-131](), [crates/bevy_asset/src/processor/process.rs:26-74](), [crates/bevy_asset/src/io/source.rs:119-149]()

### Processed vs Unprocessed Mode

| Mode | Reader Source | Meta Requirement | Use Case |
| :--- | :--- | :--- | :--- |
| `Unprocessed` | `AssetSource::reader` | Optional | Rapid iteration and development [crates/bevy_asset/src/server/mod.rs:85-86]() |
| `Processed` | `AssetSource::processed_reader` | Required | Production builds and optimized assets [crates/bevy_asset/src/server/mod.rs:87-89]() |

Sources: [crates/bevy_asset/src/server/mod.rs:84-89](), [crates/bevy_asset/src/io/source.rs:119-149]()

---

## Processing Workflow

### End-to-End Processing Flow

Title: "Asset Processing Lifecycle and Transaction Logging"
```mermaid
sequenceDiagram
    participant AssetProcessor as "AssetProcessor"
    participant ProcessorTransactionLog as "ProcessorTransactionLog"
    participant ErasedAssetReader as "ErasedAssetReader"
    participant Process as "Process::process()"
    participant ErasedAssetWriter as "ErasedAssetWriter"

    AssetProcessor->>ProcessorTransactionLog: "Read Log on Startup"
    ProcessorTransactionLog-->>AssetProcessor: "Unfinished Transactions"
    AssetProcessor->>AssetProcessor: "Queue unfinished assets"
    
    rect loop ["For each AssetPath"]
        AssetProcessor->>ErasedAssetReader: "Check .meta and Source Hash"
        alt "Hash Mismatch or Missing"
            AssetProcessor->>ProcessorTransactionLog: "LogEntry::BeginProcessing(path)"
            AssetProcessor->>ErasedAssetReader: "Read Source Bytes"
            ErasedAssetReader-->>AssetProcessor: "bytes"
            AssetProcessor->>Process: "Run Transformation"
            Process->>ErasedAssetWriter: "Write Processed Bytes"
            AssetProcessor->>ErasedAssetWriter: "Write Processed .meta (with Hash)"
            AssetProcessor->>ProcessorTransactionLog: "LogEntry::EndProcessing(path)"
        else "Hash Matches"
            AssetProcessor->>AssetProcessor: "Skip Processing"
        end
    end
```
Sources: [crates/bevy_asset/src/processor/mod.rs:252-556](), [crates/bevy_asset/src/processor/log.rs:1-44]()

### ProcessContext

The `ProcessContext` supplies runtime context during `Process::process`, exposing the raw source file bytes, access to dependant asset loading via the internal server, and loader dependency tracking [crates/bevy_asset/src/processor/process.rs:229-320]().

Sources: [crates/bevy_asset/src/processor/process.rs:229-320]()

---

## Transaction Log and Crash Recovery

### ProcessorTransactionLog

The `ProcessorTransactionLog` implements write-ahead logging to guarantee consistency across engine crashes during file generation [crates/bevy_asset/src/processor/mod.rs:93-95](). 

**Log Entries**:
- `BeginProcessing(AssetPath)`: Written prior to output generation [crates/bevy_asset/src/processor/log.rs:23-24]()
- `EndProcessing(AssetPath)`: Written once processed assets and their `.meta` files successfully flush [crates/bevy_asset/src/processor/log.rs:25-26]()

If an unclosed `BeginProcessing` entry is detected at startup, the processor invalidates the target and forces a re-generation [crates/bevy_asset/src/processor/mod.rs:211-250]().

Sources: [crates/bevy_asset/src/processor/log.rs:1-44](), [crates/bevy_asset/src/processor/mod.rs:211-250]()

---

## Asset Metadata and Hashing

### Hash-Based Change Detection

Reprocessing triggers when computed full hashes mismatch stored metadata. The **Full Hash** aggregates [crates/bevy_asset/src/processor/mod.rs:88-92]():
1. **Source Hash**: Cryptographic hash of the raw input file [crates/bevy_asset/src/meta.rs:1-50]()
2. **Meta Hash**: Hash representing active `AssetAction` configuration and settings [crates/bevy_asset/src/meta.rs:1-50]()
3. **Dependency Hashes**: Hashes of nested assets loaded during processing [crates/bevy_asset/src/server/info.rs:40-44]()

Sources: [crates/bevy_asset/src/processor/mod.rs:88-92](), [crates/bevy_asset/src/server/info.rs:40-44]()

---

# Page: Asset I/O and Sources

# Asset I/O and Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_asset/src/io/android.rs
- crates/bevy_asset/src/io/embedded/embedded_watcher.rs
- crates/bevy_asset/src/io/embedded/mod.rs
- crates/bevy_asset/src/io/file/file_asset.rs
- crates/bevy_asset/src/io/file/file_watcher.rs
- crates/bevy_asset/src/io/file/sync_file_asset.rs
- crates/bevy_asset/src/io/gated.rs
- crates/bevy_asset/src/io/memory.rs
- crates/bevy_asset/src/io/mod.rs
- crates/bevy_asset/src/io/processor_gated.rs
- crates/bevy_asset/src/io/wasm.rs
- crates/bevy_asset/src/io/web.rs
- crates/bevy_asset/src/processor/log.rs

</details>



This page explains Bevy's asset I/O abstraction layer, which provides a platform-agnostic interface for reading and writing asset data across various storage backends. It covers the `AssetReader` and `AssetWriter` traits, the `AssetSource` system for managing multiple backends (filesystem, HTTP, embedded), and hot reloading via asset watchers.

## Core I/O Traits

The asset I/O system abstracts hardware and platform differences through asynchronous traits.

### Reader Trait

The `Reader` trait provides a unified interface for byte-stream access. It is a combination of `AsyncRead` and `Unpin + Send + Sync` [crates/bevy_asset/src/io/mod.rs:103-103]().

Title: "Reader Trait Composition"
```mermaid
graph TB
    Reader["Reader trait<br/>(crates/bevy_asset/src/io/mod.rs:103)"]
    AsyncRead["AsyncRead<br/>(futures_io)"]
    ReadToEnd["read_to_end()<br/>StackFuture"]
    Seekable["seekable()<br/>Result<&mut dyn SeekableReader, ReaderNotSeekableError>"]
    
    Reader -->|"extends"| AsyncRead
    Reader -->|"provides"| ReadToEnd
    Reader -->|"provides"| Seekable
    
    ReadToEnd -->|"uses"| StackFutureSize["STACK_FUTURE_SIZE<br/>(crates/bevy_asset/src/io/mod.rs:93)"]
```
Sources: [crates/bevy_asset/src/io/mod.rs:93-116](), [crates/bevy_asset/src/io/mod.rs:145-146]()

The `Reader` trait is implemented for `Box<dyn Reader>` [crates/bevy_asset/src/io/mod.rs:161-161](). Its `read_to_end` method uses `StackFuture` to minimize allocations, capped at `STACK_FUTURE_SIZE` (10 pointer widths) [crates/bevy_asset/src/io/mod.rs:93-93]().

### AssetReader Trait

The `AssetReader` trait defines how to retrieve bytes for assets and their metadata. It is not object safe; for dynamic dispatch, Bevy uses the `ErasedAssetReader` wrapper [crates/bevy_asset/src/io/mod.rs:187-189]().

| Function | Return Type | Description |
| :--- | :--- | :--- |
| `read(path)` | `AssetReaderFuture<Value = Box<dyn Reader>>` | Opens a reader for the asset at `path` [crates/bevy_asset/src/io/mod.rs:198-198]() |
| `read_meta(path)` | `AssetReaderFuture<Value = Box<dyn Reader>>` | Opens a reader for the `.meta` file [crates/bevy_asset/src/io/mod.rs:200-200]() |
| `read_directory(path)` | `AssetReaderFuture<Value = Box<dyn PathStream>>` | Lists contents of a virtual directory [crates/bevy_asset/src/io/mod.rs:202-202]() |
| `is_directory(path)` | `AssetReaderFuture<Value = bool>` | Checks if the path points to a directory [crates/bevy_asset/src/io/mod.rs:204-204]() |

Sources: [crates/bevy_asset/src/io/mod.rs:187-207]()

### AssetWriter Trait

The `AssetWriter` trait provides the interface for persisting asset data. It is primarily used by the `AssetProcessor` to save transformed assets [crates/bevy_asset/src/processor/log.rs:1-1]().

| Function | Description |
| :--- | :--- |
| `write(path)` | Returns a `Writer` for the asset [crates/bevy_asset/src/io/mod.rs:295-295]() |
| `write_meta(path)` | Returns a `Writer` for metadata [crates/bevy_asset/src/io/mod.rs:297-297]() |
| `remove(path)` | Deletes the asset and its metadata [crates/bevy_asset/src/io/mod.rs:299-301]() |
| `rename(old, new)` | Moves an asset and its metadata [crates/bevy_asset/src/io/mod.rs:303-308]() |

Sources: [crates/bevy_asset/src/io/mod.rs:287-320]()

## Asset Sources

Bevy supports multiple simultaneous storage backends through `AssetSource`. Each source is identified by an `AssetSourceId`.

### AssetSourceId

Title: "Asset Source Identification"
```mermaid
graph LR
    AssetSourceId["AssetSourceId<'a><br/>(crates/bevy_asset/src/io/source.rs:24)"]
    Default["Default<br/>(None)"]
    Name["Name<br/>(CowArc&lt;str&gt;)"]
    
    AssetSourceId --> Default
    AssetSourceId --> Name
    
    Default -.->|"Path String"| P1["'textures/hero.png'"]
    Name -.->|"Path String"| P2["'remote://textures/hero.png'"]
```
Sources: [crates/bevy_asset/src/io/source.rs:24-30](), [crates/bevy_asset/src/path.rs:71-74]()

### AssetSource Structure

An `AssetSource` groups readers and writers for both "unprocessed" (source) and "processed" (optimized) assets [crates/bevy_asset/src/io/source.rs:267-285]().

Title: "AssetSource Data Model"
```mermaid
graph TB
    AssetSource["AssetSource<br/>(crates/bevy_asset/src/io/source.rs:267)"]
    
    subgraph "Unprocessed Storage"
        Reader["reader: Box&lt;dyn ErasedAssetReader&gt;"]
        Writer["writer: Option&lt;Box&lt;dyn ErasedAssetWriter&gt;&gt;"]
    end
    
    subgraph "Processed Storage"
        PReader["processed_reader: Option&lt;Arc&lt;dyn ErasedAssetReader&gt;&gt;"]
        PWriter["processed_writer: Option&lt;Box&lt;dyn ErasedAssetWriter&gt;&gt;"]
    end
    
    subgraph "Hot Reloading"
        Watcher["watcher: Option&lt;Box&lt;dyn AssetWatcher&gt;&gt;"]
    end
    
    AssetSource --> Reader
    AssetSource --> Writer
    AssetSource --> PReader
    AssetSource --> PWriter
    AssetSource --> Watcher
```
Sources: [crates/bevy_asset/src/io/source.rs:267-285]()

## Processor Gating

When the `AssetServer` is in `AssetServerMode::Processed` [crates/bevy_asset/src/server/mod.rs:88-88](), it uses a `ProcessorGatedReader` to prevent loading assets that are currently being modified by the `AssetProcessor` [crates/bevy_asset/src/io/processor_gated.rs:34-34]().

Title: "Asset Loading and Processor Gating"
```mermaid
graph TD
    AssetServer["AssetServer::load()<br/>(crates/bevy_asset/src/server/mod.rs:647)"]
    GatedReader["ProcessorGatedReader::read()<br/>(crates/bevy_asset/src/io/processor_gated.rs:34)"]
    ProcState["ProcessingState<br/>(crates/bevy_asset/src/processor/log.rs:1-1)"]
    UnderlyingReader["Original ErasedAssetReader"]
    
    AssetServer --> GatedReader
    GatedReader -->|"wait_until_processed()"| ProcState
    ProcState -->|"on success"| UnderlyingReader
```
Sources: [crates/bevy_asset/src/io/source.rs:414-444](), [crates/bevy_asset/src/io/processor_gated.rs:34-45](), [crates/bevy_asset/src/processor/log.rs:1-1](), [crates/bevy_asset/src/io/processor_gated.rs:49-55]()

## Implementation Backends

Bevy provides several built-in I/O implementations tailored for different platforms and use cases.

| Backend | Reader Implementation | Writer Implementation | Platforms / Features |
| :--- | :--- | :--- | :--- |
| **Filesystem** | `FileAssetReader` | `FileAssetWriter` | Windows, Linux, macOS, iOS [crates/bevy_asset/src/io/file/mod.rs:40-41]() |
| **Web/HTTP** | `WebAssetReader` | N/A | Native (ureq/blocking) [crates/bevy_asset/src/io/web.rs:94-99]() |
| **WASM** | `HttpWasmAssetReader` | N/A | WASM (fetch API) [crates/bevy_asset/src/io/wasm.rs:32-35]() |
| **Embedded** | `MemoryAssetReader` | N/A | All (via `EmbeddedAssetRegistry`) [crates/bevy_asset/src/io/embedded/mod.rs:39-43]() |
| **Android** | `AndroidAssetReader` | N/A | Android (APK AssetManager) [crates/bevy_asset/src/io/android.rs:19-19]() |
| **Memory** | `MemoryAssetReader` | `MemoryAssetWriter` | Testing (via `Dir` virtual FS) [crates/bevy_asset/src/io/memory.rs:40-40]() |

### Filesystem I/O
The `FileAssetReader` and `FileAssetWriter` handle local file access. `FileAssetReader` is implemented for both multi-threaded (async-fs) [crates/bevy_asset/src/io/file/file_asset.rs:74-172]() and single-threaded (std::fs) [crates/bevy_asset/src/io/file/sync_file_asset.rs:101-172]() contexts, depending on the `multi_threaded` feature. On non-Windows platforms, file access is throttled using a `Semaphore` to avoid hitting OS file handle limits [crates/bevy_asset/src/io/file/file_asset.rs:33-35](). The `FileAssetWriter` also handles creating parent directories if they don't exist [crates/bevy_asset/src/io/file/file_asset.rs:177-179]().

Sources: [crates/bevy_asset/src/io/file/mod.rs:40-41](), [crates/bevy_asset/src/io/file/file_asset.rs:74-172](), [crates/bevy_asset/src/io/file/sync_file_asset.rs:101-172](), [crates/bevy_asset/src/io/file/file_asset.rs:33-35](), [crates/bevy_asset/src/io/file/file_asset.rs:177-179]()

### Web and WASM I/O
The `WebAssetReader` handles `http` and `https` sources [crates/bevy_asset/src/io/web.rs:94-99](). On WASM platforms, Bevy utilizes `HttpWasmAssetReader`, which uses the browser's `fetch` API [crates/bevy_asset/src/io/wasm.rs:32-35](). For native targets, `ureq` is used, and HTTP compression can be enabled via features [crates/bevy_asset/src/io/web.rs:57-60](). The `WebAssetPlugin` registers these sources and includes a warning about URL safety [crates/bevy_asset/src/io/web.rs:69-73]().

Sources: [crates/bevy_asset/src/io/web.rs:94-99](), [crates/bevy_asset/src/io/wasm.rs:32-35](), [crates/bevy_asset/src/io/web.rs:57-60](), [crates/bevy_asset/src/io/web.rs:69-73]()

### Embedded I/O
The `embedded` asset source allows assets to be included directly within the application executable. The `EmbeddedAssetRegistry` manages these assets in a virtual in-memory `Dir` [crates/bevy_asset/src/io/embedded/mod.rs:39-43](). The `embedded_asset!` macro populates this registry. The `MemoryAssetReader` is used to read these assets [crates/bevy_asset/src/io/embedded/mod.rs:112-112]().

Sources: [crates/bevy_asset/src/io/embedded/mod.rs:39-43](), [crates/bevy_asset/src/io/embedded/mod.rs:112-112]()

### Android I/O
For Android devices, `AndroidAssetReader` leverages the Android `AssetManager` to load assets from the APK. It provides implementations for reading assets, metadata, and directories. A notable implementation detail is how `is_directory` is determined by attempting to open the path as a file [crates/bevy_asset/src/io/android.rs:83-96]().

Sources: [crates/bevy_asset/src/io/android.rs:19-19](), [crates/bevy_asset/src/io/android.rs:83-96]()

### Memory I/O
The `Dir` struct provides a clone-able, thread-safe in-memory filesystem, primarily used by `MemoryAssetReader` and `MemoryAssetWriter` for testing and the `embedded` backend [crates/bevy_asset/src/io/memory.rs:34-40](). It supports inserting and removing assets and metadata, as well as managing subdirectories [crates/bevy_asset/src/io/memory.rs:52-178]().

Sources: [crates/bevy_asset/src/io/memory.rs:34-40](), [crates/bevy_asset/src/io/memory.rs:52-178]()

## Hot Reloading and Watchers

Hot reloading is enabled via the `AssetWatcher` trait. When the `file_watcher` feature is active, Bevy monitors the filesystem for changes.

### FileWatcher Implementation
The `FileWatcher` monitors the local filesystem for changes using `notify_debouncer_full`. It debounces events to reduce duplicates and sends `AssetSourceEvent`s (e.g., `AddedAsset`, `ModifiedAsset`, `RemovedUnknown`) to the `AssetServer` [crates/bevy_asset/src/io/file/file_watcher.rs:27-49](). It handles both asset and meta file changes, converting absolute paths to asset-relative paths [crates/bevy_asset/src/io/file/file_watcher.rs:62-77]().

Sources: [crates/bevy_asset/src/io/mod.rs:260-260](), [crates/bevy_asset/src/io/file/file_watcher.rs:27-49](), [crates/bevy_asset/src/io/file/file_watcher.rs:62-77]()

### Embedded Watcher
If the `embedded_watcher` feature is enabled, Bevy can watch for changes to files that were originally embedded. The `EmbeddedWatcher` uses `notify_debouncer_full` to monitor the original source files on the filesystem. When a change is detected, it reads the new content from the filesystem and updates the in-memory `Dir` of the `EmbeddedAssetRegistry`, effectively hot-reloading the embedded asset [crates/bevy_asset/src/io/embedded/embedded_watcher.rs:23-45](), [crates/bevy_asset/src/io/embedded/embedded_watcher.rs:81-90]().

Title: "Asset Hot Reloading Data Flow"
```mermaid
graph TD
    OS_FS["OS Filesystem"]
    Watcher["AssetWatcher<br/>(crates/bevy_asset/src/io/mod.rs:260)"]
    Sender["async_channel::Sender&lt;AssetSourceEvent&gt;"]
    AssetServer["AssetServer<br/>(crates/bevy_asset/src/server/mod.rs:66)"]
    
    OS_FS -->|"FS Events"| Watcher
    Watcher -->|"AssetSourceEvent"| Sender
    Sender -->|"Channel"| AssetServer
    AssetServer -->|"Trigger Reload"| Assets["Assets&lt;T&gt; Storage"]
```
Sources: [crates/bevy_asset/src/io/mod.rs:260-260](), [crates/bevy_asset/src/io/embedded/embedded_watcher.rs:23-45](), [crates/bevy_asset/src/io/embedded/embedded_watcher.rs:81-90](), [crates/bevy_asset/src/io/source.rs:173-175](), [crates/bevy_asset/src/server/mod.rs:66-68]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The Rendering System is Bevy's core rendering infrastructure that manages GPU resources, coordinates rendering operations, and executes draw commands through `wgpu`. This page introduces the high-level architecture, focusing on the dual-world `RenderApp` setup, the extraction-preparation-rendering pipeline, core rendering schedules, and high-level resources.

For detailed information on specific subsystems, refer to the child pages:
- [Render Pipeline Architecture](#5.1) — Document RenderPlugin init, render world, extract/prepare/queue/render phases, RenderSet ordering, render assets.
- [RenderGraph and Execution](#5.2) — Explain RenderGraph schedule, render nodes, command recording, GPU diagnostics, custom render phases.
- [Camera and View Management](#5.3) — Document Camera, view extraction, ViewTarget/ViewUniform, bevy_camera, visibility, camera controllers.
- [Mesh Rendering Pipeline](#5.4) — Explain mesh extraction, bevy_mesh/bevy_shape, MeshUniform prep, GPU preprocessing, batching, meshlets, skinning.
- [PBR Materials and Shaders](#5.5) — Document StandardMaterial, Material trait, bevy_material, AsBindGroup, PBR shaders, bevy_shader and WESL migration.
- [Lighting and Shadows](#5.6) — Explain light extraction, shadow maps, clustered forward lighting, bevy_light, light probes, atmosphere, decals, skybox.
- [Pipeline Specialization and Caching](#5.7) — Document PipelineCache, pipeline keys, shader variants, async compilation, compute shaders.
- [Prepasses and Deferred Rendering](#5.8) — Explain depth/normal/motion prepasses, deferred, G-buffer, OIT, SSAO/SSR.
- [2D Rendering and Sprites](#5.9) — Document 2D render phases, sprite extraction, Text2d, batching, bevy_sprite_render, texture atlases.
- [View Targets and Post-Processing](#5.10) — Explain ViewTarget double-buffering, tonemapping, upscaling, bevy_post_process, bevy_anti_alias.
- [Raytraced Lighting (bevy_solari)](#5.11) — Document bevy_solari raytraced direct/indirect lighting, ReSTIR, BLAS building, pathtracer.

Sources: [crates/bevy_render/src/lib.rs:151-167](), [crates/bevy_render/src/renderer/mod.rs:33-49]()

---

## Dual-World Architecture

Bevy's rendering relies on a **SubApp** pattern where rendering executes in a separate `RenderApp` with its own ECS world, distinct from the main game world [crates/bevy_render/src/lib.rs:151-154](). This separation enables **pipelined rendering**: while the GPU executes rendering commands for frame `N`, the CPU can process game logic for frame `N+1` [crates/bevy_render/src/lib.rs:157-158]().

### RenderApp Structure

Title: Dual-World Architecture and Data Flow
```mermaid
graph TB
    MainApp["Main App MainWorld"]
    RenderApp["RenderApp SubApp"]
    
    MainApp -->|"ExtractSchedule"| RenderApp
    RenderApp -->|"Render Schedule"| RenderGraph["RenderGraph Schedule"]
    RenderGraph -->|"GPU Commands"| GPU["GPU Execution"]
    
    subgraph "Main World Systems"
        GameLogic["Game Logic Update"]
        Visibility["Visibility System"]
    end
    
    subgraph "Render World Systems"
        Extract["Extract Phase"]
        Prepare["Prepare Phase"]
        Queue["Queue Phase"]
        Render["Render Phase"]
    end
    
    MainApp --- GameLogic
    MainApp --- Visibility
    
    RenderApp --- Extract
    RenderApp --- Prepare
    RenderApp --- Queue
    RenderApp --- Render
```
*Figure 1: Dual-World Architecture and Data Flow across MainApp and RenderApp.*

Sources: [crates/bevy_render/src/lib.rs:151-167]()

---

## RenderPlugin and Core Resources

The `RenderPlugin` configures the renderer parameters, initializes the underlying `wgpu` instance, adapter, device, and queue, and sets up the `RenderApp` [crates/bevy_render/src/lib.rs:160-167](). Key global resources managed within this architecture include `RenderDevice`, `RenderQueue`, and `PipelineCache` [crates/bevy_render/src/renderer/mod.rs:143-156](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:31-39]().

For deeper architectural details on initialization, scheduling phases, and pipeline caching, see [Render Pipeline Architecture](#5.1) and [Pipeline Specialization and Caching](#5.7).

Sources: [crates/bevy_render/src/lib.rs:160-167](), [crates/bevy_render/src/renderer/mod.rs:143-156](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:31-39]()

---

# Page: Render Pipeline Architecture

# Render Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_render/compute_normals.rs
- benches/benches/bevy_render/extract_render_asset.rs
- benches/benches/bevy_render/main.rs
- crates/bevy_pbr/src/diagnostic.rs
- crates/bevy_pbr/src/extended_material.rs
- crates/bevy_render/Cargo.toml
- crates/bevy_render/macros/src/as_bind_group.rs
- crates/bevy_render/macros/src/lib.rs
- crates/bevy_render/src/diagnostic/erased_render_asset_diagnostic_plugin.rs
- crates/bevy_render/src/diagnostic/internal.rs
- crates/bevy_render/src/diagnostic/mesh_allocator_diagnostic_plugin.rs
- crates/bevy_render/src/diagnostic/render_asset_diagnostic_plugin.rs
- crates/bevy_render/src/erased_render_asset.rs
- crates/bevy_render/src/lib.rs
- crates/bevy_render/src/mesh/allocator.rs
- crates/bevy_render/src/render_asset.rs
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
- crates/bevy_render/src/slab_allocator.rs

</details>



## Purpose and Scope

This document covers the core architecture of Bevy's rendering system, focusing on `RenderPlugin` initialization, the dual-world rendering architecture, and the phased execution model (`extract`/`prepare`/`queue`/`render`) that drives GPU command generation. It details system set ordering within the `Render` schedule and how the rendering pipeline coordinates with the main application via `SubApp`.

For information about:
- Render graph nodes and GPU command recording, see RenderGraph and Execution
- Camera setup and view extraction, see Camera and View Management
- Mesh-specific rendering details, see Mesh Rendering Pipeline
- Material shader pipelines, see PBR Materials and Shaders
- Pipeline specialization and caching, see Pipeline Specialization and Caching

Sources: [crates/bevy_render/src/lib.rs:152-167]()

---

## RenderPlugin Initialization and SubApp Setup

The `RenderPlugin` struct serves as the main plugin that initializes the entire rendering subsystem. It is added to the Bevy `App` as part of `DefaultPlugins`. Rendering is performed in a separate `SubApp` named `RenderApp`, which exchanges data with the main application between schedule iterations.

Title: "RenderPlugin Initialization and SubApp Mapping"
```mermaid
graph TB
    App["bevy_app::App"]
    RenderPlugin["bevy_render::RenderPlugin"]
    RenderApp["bevy_app::SubApp"]
    MainWorld["bevy_ecs::world::World (Main)"]
    RenderWorld["bevy_ecs::world::World (Render)"]
    RenderDevice["bevy_render::RenderDevice"]
    RenderQueue["bevy_render::RenderQueue"]

    App -->|"add_plugins"| RenderPlugin
    RenderPlugin -->|"insert_sub_app(RenderApp)"| RenderApp
    RenderApp -->|"contains"| RenderWorld
    App -->|"contains"| MainWorld
    RenderWorld -->|"manages"| RenderDevice
    RenderWorld -->|"manages"| RenderQueue
```

Sources: [crates/bevy_render/src/lib.rs:152-167](), [crates/bevy_render/src/renderer/mod.rs:141-157]()

The plugin coordinates resource setup and sub-app registration:
1. **SubApp Creation**: Instantiates a `SubApp` with its own `World` (`RenderWorld`) [crates/bevy_render/src/lib.rs:152-158]().
2. **Device and Queue Initialization**: Initializes `RenderDevice` and `RenderQueue` from `wgpu` adapters [crates/bevy_render/src/renderer/mod.rs:141-157]().
3. **Core Subsystems**: Registers `ExtractPlugin`, camera plugins, mesh plugins, texture plugins (`TexturePlugin`), and asset plugins (`RenderAssetPlugin`) [crates/bevy_render/src/lib.rs:113-126]().

Sources: [crates/bevy_render/src/lib.rs:113-167](), [crates/bevy_render/src/renderer/mod.rs:141-157]()

---

## Dual World Architecture and Entity Synchronization

Bevy's rendering system operates using two separate ECS `World` instances: the **Main World** and the **Render World**.

Title: "Main World to Render World Data Flow"
```mermaid
graph LR
    subgraph MainApp["Main Application"]
        MW["bevy_ecs::world::World (Main)"]
        Update["bevy_app::Update"]
        PostUpdate["bevy_app::PostUpdate"]
    end
    
    subgraph RenderSubApp["Render SubApp"]
        ExtractSchedule["bevy_render::ExtractSchedule"]
        RenderWorld["bevy_ecs::world::World (Render)"]
        RenderSchedule["bevy_render::Render"]
        RenderGraph["bevy_render::renderer::RenderGraph"]
    end
    
    MW -->|"ExtractParam<T>"| ExtractSchedule
    ExtractSchedule -->|"Commands"| RenderWorld
    RenderWorld --> RenderSchedule
    RenderWorld --> RenderGraph
    
    Update --> PostUpdate
    PostUpdate -.->|"SubApp::extract()"| ExtractSchedule
```

Sources: [crates/bevy_render/src/lib.rs:108-111](), [crates/bevy_render/src/renderer/mod.rs:32-49]()

### Entity Synchronization

Synchronization between the worlds is managed by synchronization plugins and components in `sync_world`. Entities marked with `SyncToRenderWorld` are tracked using `RenderEntity` (on the Main World) and `MainEntity` (on the Render World).

*   **SyncToRenderWorld**: Type alias for `SubEntity<RenderApp>`, marking an entity to exist in the render world [crates/bevy_render/src/lib.rs:83-84]().
*   **RenderEntity**: Component on the main world storing the render world entity ID [crates/bevy_render/src/lib.rs:86]().
*   **MainEntity**: Component on the render world storing the main world entity ID [crates/bevy_render/src/lib.rs:90]().

Sources: [crates/bevy_render/src/lib.rs:77-91]()

---

## Render Schedule Architecture and ExtractSchedule

The rendering system uses dedicated schedules that execute in sequence within the `RenderApp`.

Title: "Render Schedule Code Entity Mapping"
```mermaid
graph TD
    ExtractSchedule["bevy_extract::ExtractPlugin::ExtractSchedule"]
    RenderSchedule["bevy_render::Render"]
    RenderGraphSchedule["bevy_render::renderer::RenderGraph"]
    RenderSystemFn["bevy_render::renderer::render_system"]

    ExtractSchedule -->|"transfers state"| RenderSchedule
    RenderSchedule -->|"runs system"| RenderSystemFn
    RenderSystemFn -->|"drives schedule"| RenderGraphSchedule
```

Sources: [crates/bevy_render/src/lib.rs:108-111](), [crates/bevy_render/src/renderer/mod.rs:32-95]()

### ExtractSchedule

Runs systems that read from the main world and write extracted data into the render world via `Extract` parameters.

*   **ExtractComponent**: Trait for defining how components are transferred.
*   **ExtractResource**: Trait for defining how resources are transferred [crates/bevy_render/src/lib.rs:56-61]().
*   **Extract<P>** - A system parameter wrapper used to safely access Main World data from the Render App [crates/bevy_render/src/lib.rs:108-111]().

Sources: [crates/bevy_render/src/lib.rs:45-61](), [crates/bevy_render/src/render_asset.rs:42-47]()

---

## RenderSystems Execution Phases and Ordering

The `Render` schedule organizes systems into ordered sets to handle preparation, resource allocation, and queueing before graph execution.

Title: RenderSystems Phase Ordering
```mermaid
graph TD
    PrepareAssets["RenderSystems::PrepareAssets"]
    PrepareViews["RenderSystems::PrepareViews"]
    Queue["RenderSystems::Queue"]
    Prepare["RenderSystems::Prepare"]
    Cleanup["RenderSystems::Cleanup"]
    
    PrepareAssets --> PrepareViews
    PrepareViews --> Queue
    Queue --> Prepare
    Prepare --> Cleanup
```

Sources: [crates/bevy_render/src/render_asset.rs:148-151](), [crates/bevy_render/src/view/window/mod.rs:61]()

### Phase Descriptions

| System Set | Purpose | Key Operations |
| :--- | :--- | :--- |
| **PrepareAssets** | Prepare extracted assets for GPU. | Generic asset preparation via `prepare_assets` [crates/bevy_render/src/render_asset.rs:148-151](). |
| **PrepareViews** | Prepare window and view targets. | Configure swapchain textures and view uniform buffers [crates/bevy_render/src/view/window/mod.rs:61](). |
| **Queue** | Add drawable entities to render phases. | Queue meshes into opaque and transparent draw phases. |
| **Prepare** | Create final GPU resources. | Bind groups, batched buffers, uniform updates. |
| **Cleanup** | Post-render frame cleanup. | Update texture caches and clear temporary buffers [crates/bevy_render/src/texture/mod.rs:40-44](). |

Sources: [crates/bevy_render/src/render_asset.rs:148-151](), [crates/bevy_render/src/view/window/mod.rs:55-63](), [crates/bevy_render/src/texture/mod.rs:40-44]()

---

## RenderGraph and Frame Execution

The `RenderGraph` is the root schedule responsible for driving the entire rendering process. It is executed within the `render_system` function which runs in the `Render` schedule [crates/bevy_render/src/renderer/mod.rs:32-49]().

### render_system Lifecycle

The `render_system` performs the following steps:

1.  **Execute RenderGraph**: Runs the `RenderGraph` schedule, which includes camera-driven rendering nodes [crates/bevy_render/src/renderer/mod.rs:82-95]().
2.  **Command Encoding**: Creates a `CommandEncoder` for finalization tasks like screenshots and GPU readbacks [crates/bevy_render/src/renderer/mod.rs:96-105]().
3.  **Submission**: Submits encoded command buffers to the `RenderQueue` [crates/bevy_render/src/renderer/mod.rs:106]().
4.  **Presentation**: Iterates through windows and calls `window.present(&render_queue)` for any window that needs presentation [crates/bevy_render/src/renderer/mod.rs:109-128]().

Sources: [crates/bevy_render/src/renderer/mod.rs:82-138]()

---

## GPU Resources and Pipeline Caching

### RenderDevice
The `RenderDevice` wraps a `wgpu::Device` and handles the creation of buffers, textures, bind group layouts, and pipelines [crates/bevy_render/src/renderer/render_device.rs:19-22]().

### Bind Groups & AsBindGroup
`BindGroup`s bind render resources (buffers, textures, samplers) to render passes [crates/bevy_render/src/render_resource/bind_group.rs:33-46](). The `AsBindGroup` derive macro facilitates converting custom material structs into GPU bind groups using attributes like `#[uniform(INDEX)]`, `#[texture(INDEX)]`, and `#[sampler(INDEX)]` [crates/bevy_render/src/render_resource/bind_group.rs:100-171](), [crates/bevy_render/macros/src/as_bind_group.rs:16-20]().

### Pipeline Cache
The `PipelineCache` manages compute and render pipelines, supporting asynchronous compilation and tracking pipeline states (`Queued`, `Creating`, `Ok`, `Err`) [crates/bevy_render/src/render_resource/pipeline_cache.rs:31-57]().

Title: Pipeline State Machine
```mermaid
graph LR
    Q["CachedPipelineState::Queued"]
    C["CachedPipelineState::Creating"]
    Ok["CachedPipelineState::Ok"]
    Err["CachedPipelineState::Err"]
    
    Q --> C
    C --> Ok
    C --> Err
```

Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:45-57]()

---

# Page: RenderGraph and Execution

# RenderGraph and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/shaders/custom_stencil.wesl
- assets/shaders/specialized_mesh_pipeline.wesl
- crates/bevy_anti_alias/Cargo.toml
- crates/bevy_anti_alias/src/dlss/mod.rs
- crates/bevy_anti_alias/src/dlss/node.rs
- crates/bevy_core_pipeline/src/mip_generation/experimental/depth.rs
- crates/bevy_core_pipeline/src/schedule.rs
- crates/bevy_dev_tools/src/render_debug.rs
- crates/bevy_ecs/src/system/system_name.rs
- crates/bevy_gizmos_render/Cargo.toml
- crates/bevy_gizmos_render/src/lib.rs
- crates/bevy_gizmos_render/src/lines.wesl
- crates/bevy_gizmos_render/src/pipeline_2d.rs
- crates/bevy_gizmos_render/src/pipeline_3d.rs
- crates/bevy_gizmos_render/src/retained.rs
- crates/bevy_post_process/Cargo.toml
- crates/bevy_render/src/diagnostic/mod.rs
- crates/bevy_render/src/renderer/render_context.rs
- crates/bevy_sprite_render/Cargo.toml
- crates/bevy_ui_render/Cargo.toml
- examples/shader_advanced/custom_phase_item.rs
- examples/shader_advanced/custom_render_phase.rs
- examples/shader_advanced/custom_shader_instancing.rs
- examples/shader_advanced/specialized_mesh_pipeline.rs

</details>



## Purpose and Scope

The `RenderGraph` schedule is Bevy's GPU command recording and submission system. It executes once per frame after all rendering data has been prepared (extracted, prepared, and queued). It is responsible for driving the entire rendering process, recording GPU commands into command encoders, submitting them to the GPU queue, and presenting rendered frames to windows.

This page covers the `RenderGraph` schedule, its internal sequencing, and the nodes/systems that record commands for 2D and 3D pipelines. For information about the data preparation phases that run before RenderGraph, see Render Pipeline Architecture.

Sources: [crates/bevy_render/src/renderer/mod.rs:33-65](), [crates/bevy_render/src/lib.rs:151-159]()

---

## RenderGraph Schedule Structure

The `RenderGraph` is a Bevy ECS schedule that runs within the `RenderApp`. It contains four ordered system sets that run sequentially each frame to manage the lifecycle of GPU command recording.

Title: RenderGraph Schedule Execution Flow bridging natural language to code entities
```mermaid
graph TB
    subgraph "RenderApp Schedule"
        RenderSchedule["RenderSchedule"]
        RenderSystemsRender["RenderSystems::Render"]
        render_system["render_system()"]
    end
    
    subgraph "RenderGraph Schedule Execution"
        RenderGraphSchedule["RenderGraph Schedule"]
        Begin["RenderGraphSystems::Begin"]
        CameraDriver["camera_driver()"]
        Submit["RenderGraphSystems::Submit"]
        Finish["RenderGraphSystems::Finish"]
    end
    
    PostRender["Post-RenderGraph Work:<br/>- submit_screenshot_commands()<br/>- submit_readback_commands()"]
    
    RenderSchedule --> RenderSystemsRender
    RenderSystemsRender --> render_system
    render_system --> RenderGraphSchedule
    
    RenderGraphSchedule --> Begin
    Begin --> CameraDriver
    CameraDriver --> Submit
    Submit --> Finish
    Finish --> PostRender
```
Sources: [crates/bevy_render/src/renderer/mod.rs:33-65](), [crates/bevy_render/src/renderer/mod.rs:68-78](), [crates/bevy_core_pipeline/src/schedule.rs:136-152]()

---

## System Set Definitions

The `RenderGraph` schedule organizes GPU work into four sequential sets defined by the `RenderGraphSystems` enum.

| System Set | Purpose | Implementation Detail |
|------------|---------|-------------------|
| `Begin` | Per-frame setup | Runs before any rendering for resource initialization. |
| `Render` | Main recording | Phase where camera-specific schedules (`Core2d`, `Core3d`) and individual pass systems run. |
| `Submit` | Submission | Submits pending command buffers generated during the Render phase. |
| `Finish` | Finalization | Cleanup and per-frame finalization (e.g., `finish_diagnostics_frame`). |

Title: RenderGraph Internal Sequencing Sequence Diagram
```mermaid
sequenceDiagram
    participant RS as Render Schedule
    participant rf as render_system()
    participant RG as RenderGraph Schedule
    participant CD as camera_driver()
    participant GPU as RenderQueue
    
    RS->>rf: Execute RenderSystems::Render
    activate rf
    
    rf->>RG: world.run_schedule(RenderGraph)
    activate RG
    
    Note over RG: RenderGraphSystems::Begin
    RG->>CD: camera_driver()
    Note over RG: RenderGraphSystems::Submit
    Note over RG: RenderGraphSystems::Finish
    
    RG-->>rf: Schedule Complete
    deactivate RG
    
    rf->>GPU: render_queue.submit()
    deactivate rf
```
Sources: [crates/bevy_render/src/renderer/mod.rs:51-65](), [crates/bevy_render/src/renderer/mod.rs:68-78](), [crates/bevy_core_pipeline/src/schedule.rs:136-152]()

---

## Core Pipeline Execution (2D & 3D)

The core pipeline populates the `RenderGraph` with specific logic for 2D and 3D rendering. Rendering in Bevy is "camera driven," meaning the `camera_driver` system iterates over all cameras and executes their associated schedules (like `Core3d` or `Core2d`).

### Core 3D and 2D Schedules
Rendering is camera-driven. The `camera_driver` system iterates over `SortedCameras` and executes their associated `CameraRenderGraph`.

- **Core3d**: Organized into `Prepass`, `MainPass`, `EarlyPostProcess`, and `PostProcess` sets. [crates/bevy_core_pipeline/src/schedule.rs:50-55]()
- **Core2d**: Follows a similar structure for 2D sprites and meshes. [crates/bevy_core_pipeline/src/schedule.rs:89-94]()

Title: Camera Driver Execution Logic
```mermaid
graph TD
    subgraph "RenderGraphSystems::Render"
        camera_driver["camera_driver()"]
    end

    subgraph "Sub-Schedules"
        Core3d["Core3d Schedule"]
        Core2d["Core2d Schedule"]
    end

    camera_driver -->|"Iterates SortedCameras"| Core3d
    camera_driver -->|"Iterates SortedCameras"| Core2d
```
Sources: [crates/bevy_core_pipeline/src/schedule.rs:36-55](), [crates/bevy_core_pipeline/src/schedule.rs:136-152](), [crates/bevy_render/src/renderer/mod.rs:33-47]()

---

## The RenderContext and Command Recording

Systems within the `RenderGraph` use `RenderContext` to record commands. `RenderContext` provides a `TrackedRenderPass` which abstracts `wgpu::RenderPass` to handle state tracking and diagnostics.

### TrackedRenderPass Implementation
The `TrackedRenderPass` is used to skip redundant operations on the GPU, such as setting the same pipeline or bind group multiple times.
1. **State Tracking**: `DrawState` tracks the currently bound `RenderPipelineId`, `BindGroupId`s, and `BufferId`s. [crates/bevy_render/src/render_phase/draw_state.rs:24-34]()
2. **Redundancy Checks**: Methods like `is_pipeline_set` and `is_bind_group_set` prevent duplicate calls to the underlying `wgpu::RenderPass`. [crates/bevy_render/src/render_phase/draw_state.rs:48-73]()

### Screen Capture and Readbacks
After the `RenderGraph` schedule finishes, the `render_system` handles final command submission for features like screenshots and GPU readbacks. These are submitted directly to the `RenderQueue`. [crates/bevy_render/src/renderer/mod.rs:101-108]()

Sources: [crates/bevy_render/src/renderer/mod.rs:7-11](), [crates/bevy_render/src/renderer/mod.rs:83-139](), [crates/bevy_render/src/render_phase/draw_state.rs:132-151]()

---

## Render Nodes

Render nodes are systems that perform specific rendering tasks within the `RenderGraph`. They typically operate on a `ViewQuery` to access camera-specific data and use `RenderContext` to record GPU commands.

### Prepass Nodes
Prepass nodes are responsible for initial rendering operations, often writing depth, normals, or motion vectors to textures.

- **`early_prepass`**: Records commands for an early prepass using `ViewPrepassTextures` and `ViewBinnedRenderPhases`. [crates/bevy_core_pipeline/src/prepass/node.rs:44-83]()
- **`late_prepass`**: Records commands for a late prepass, checking `OcclusionCulling` and `NoIndirectDrawing`. [crates/bevy_core_pipeline/src/prepass/node.rs:87-129]()
- **`early_deferred_prepass`**: Similar to `early_prepass` for deferred rendering. [crates/bevy_core_pipeline/src/deferred/node.rs:33-64]()
- **`late_deferred_prepass`**: Similar to `late_prepass` for deferred rendering. [crates/bevy_core_pipeline/src/deferred/node.rs:67-102]()

### Main Pass Nodes
Main pass nodes perform the primary rendering of opaque and transparent objects.

- **`main_opaque_pass_3d`**: Renders opaque and alpha-masked 3D objects using `ViewBinnedRenderPhases`. [crates/bevy_core_pipeline/src/core_3d/main_opaque_pass_3d_node.rs:37-113]()
- **`main_transparent_pass_3d`**: Renders transparent 3D objects using `ViewSortedRenderPhases`. [crates/bevy_core_pipeline/src/core_3d/main_transparent_pass_3d_node.rs:31-99]()
- **`main_opaque_pass_2d`**: Renders opaque 2D objects using `ViewBinnedRenderPhases`. [crates/bevy_core_pipeline/src/core_2d/main_opaque_pass_2d_node.rs:28-79]()
- **`main_transparent_pass_2d`**: Renders transparent 2D objects using `ViewSortedRenderPhases`. [crates/bevy_core_pipeline/src/core_2d/main_transparent_pass_2d_node.rs:15-75]()

Title: Example Render Node Execution Mapping to Code Entities
```mermaid
graph TD
    subgraph "Render Nodes Code Space"
        early_prepass["early_prepass()"]
        main_opaque_pass_3d["main_opaque_pass_3d()"]
        main_transparent_pass_2d["main_transparent_pass_2d()"]
    end

    subgraph "Execution Primitives"
        RenderContext["RenderContext"]
        TrackedRenderPass["TrackedRenderPass"]
        RenderPassDescriptor["RenderPassDescriptor"]
    end

    early_prepass --> RenderContext
    main_opaque_pass_3d --> RenderContext
    main_transparent_pass_2d --> RenderContext

    RenderContext -->|"begin_tracked_render_pass()"| TrackedRenderPass
    TrackedRenderPass -->|"Uses descriptor"| RenderPassDescriptor
```
Sources: [crates/bevy_core_pipeline/src/prepass/node.rs:44-83](), [crates/bevy_core_pipeline/src/core_3d/main_opaque_pass_3d_node.rs:37-113](), [crates/bevy_core_pipeline/src/core_2d/main_transparent_pass_2d_node.rs:15-75]()

---

## GPU Diagnostics

Bevy provides robust GPU diagnostics capabilities through the `RenderDiagnosticsPlugin`. This plugin enables recording CPU and GPU elapsed time per render pass, as well as pipeline statistics.

### Enabling Diagnostics
The `RenderDiagnosticsPlugin` is added to the `App` and `RenderApp`. It inserts a `RenderDiagnosticsMutex` resource and adds systems to synchronize diagnostics. [crates/bevy_render/src/diagnostic/mod.rs:64-74]()

### Recording Diagnostics
The `RecordDiagnostics` trait provides methods to record diagnostic spans:
- **`time_span`**: Records CPU and GPU time for a block of code. [crates/bevy_render/src/diagnostic/mod.rs:143-152]()
- **`pass_span`**: Records CPU/GPU time and pipeline statistics for a pass. [crates/bevy_render/src/diagnostic/mod.rs:159-171]()

Title: GPU Diagnostics Workflow
```mermaid
graph TD
    begin_diagnostics_frame["begin_diagnostics_frame()"] --> Begin["RenderGraphSystems::Begin"]
    Begin --> Render["RenderGraphSystems::Render"]
    Render --> resolve_encoder["resolve_encoder()"]
    resolve_encoder --> Submit["RenderGraphSystems::Submit"]
    Submit --> Finish["RenderGraphSystems::Finish"]
    Finish --> finish_diagnostics_frame["finish_diagnostics_frame()"]
    finish_diagnostics_frame --> sync_diagnostics["sync_diagnostics()"]
```
Sources: [crates/bevy_render/src/diagnostic/mod.rs:64-135](), [crates/bevy_render/src/diagnostic/mod.rs:139-171]()

---

## Summary of Key Classes and Resources

| Entity | Role | File |
|--------|------|------|
| `RenderGraph` | Schedule label for GPU command recording phases. | [crates/bevy_render/src/renderer/mod.rs:33-49]() |
| `RenderGraphSystems` | Enum defining sequential sets (Begin, Render, Submit, Finish). | [crates/bevy_render/src/renderer/mod.rs:68-78]() |
| `RenderContext` | Provides `TrackedRenderPass` and manages command encoders. | [crates/bevy_render/src/renderer/render_context.rs:175-176]() |
| `RenderQueue` | Resource used to submit recorded command buffers to the GPU. | [crates/bevy_render/src/renderer/mod.rs:141-143]() |
| `TrackedRenderPass` | A `wgpu::RenderPass` wrapper that skips redundant state changes. | [crates/bevy_render/src/render_phase/draw_state.rs:132-151]() |
| `DiagnosticsRecorder` | Manages GPU query sets for per-pass performance timing. | [crates/bevy_render/src/diagnostic/internal.rs:42-43]() |

Sources: [crates/bevy_render/src/renderer/mod.rs:33-78](), [crates/bevy_render/src/renderer/mod.rs:141-143](), [crates/bevy_render/src/render_phase/draw_state.rs:132-151](), [crates/bevy_render/src/diagnostic/internal.rs:42-43]()

---

# Page: Camera and View Management

# Camera and View Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/shaders/custom_material_screenspace_texture.wesl
- benches/benches/bevy_ecs/observers/lifecycle.rs
- crates/bevy_app/src/hierarchy.rs
- crates/bevy_camera/Cargo.toml
- crates/bevy_camera/src/camera.rs
- crates/bevy_camera/src/components.rs
- crates/bevy_camera/src/visibility/range.rs
- crates/bevy_ecs/src/query/error.rs
- crates/bevy_ecs/src/world/entity_fetch.rs
- crates/bevy_ecs/src/world/error.rs
- crates/bevy_pbr/src/meshlet/visibility_buffer_resolve.wesl
- crates/bevy_pbr/src/render/utils.wesl
- crates/bevy_pbr/src/render/view_transformations.wesl
- crates/bevy_pbr/src/ssr.wesl
- crates/bevy_pbr/src/ssr/raymarch.wesl
- crates/bevy_render/src/camera.rs
- crates/bevy_render/src/texture/manual_texture_view.rs
- crates/bevy_render/src/texture/texture_attachment.rs
- crates/bevy_render/src/view.wesl
- crates/bevy_render/src/view/display_target.rs
- crates/bevy_render/src/view/mod.rs
- crates/bevy_render/src/view/visibility/mod.rs
- crates/bevy_render/src/view/visibility/range.rs
- crates/bevy_render/src/view/window/mod.rs
- crates/bevy_render/src/view/window/screenshot.rs
- crates/bevy_transform/Cargo.toml
- crates/bevy_transform/src/components/global_transform.rs
- crates/bevy_transform/src/components/transform.rs
- crates/bevy_transform/src/helper.rs
- crates/bevy_transform/src/lib.rs
- crates/bevy_transform/src/plugins.rs
- crates/bevy_transform/src/systems.rs
- crates/bevy_window/src/display_target.rs
- examples/2d/mesh2d_arcs.rs
- examples/2d/pixel_grid_snap.rs
- examples/3d/3d_scene.rs
- examples/3d/camera_sub_view.rs
- examples/3d/lightmaps.rs
- examples/3d/mixed_lighting.rs
- examples/3d/orthographic.rs
- examples/3d/parenting.rs
- examples/3d/pbr.rs
- examples/3d/render_to_texture.rs
- examples/3d/split_screen.rs
- examples/3d/two_passes.rs
- examples/3d/vertex_colors.rs
- examples/3d/visibility_range.rs
- examples/asset/alter_mesh.rs
- examples/asset/alter_sprite.rs
- examples/asset/asset_loading.rs
- examples/asset/hot_asset_reloading.rs
- examples/asset/multi_asset_sync.rs
- examples/camera/2d_top_down_camera.rs
- examples/camera/camera_orbit.rs
- examples/camera/projection_zoom.rs
- examples/math/custom_primitives.rs
- examples/movement/physics_in_fixed_timestep.rs
- examples/ui/render_ui_to_texture.rs
- examples/window/multiple_windows.rs

</details>



## Purpose and Scope

This page documents the **view extraction and management** system within Bevy's rendering architecture. In Bevy, a **View** is the render-world representation of a camera or any entity that defines a perspective (such as a shadow-casting light or an atmospheric scattering probe). It encapsulates projection matrices, render targets, visibility results, and GPU-bound uniform data.

The system is primarily implemented in `bevy_render::view`, leveraging components from the `bevy_camera` crate for projection logic and visibility systems, and `bevy_transform` for spatial hierarchy propagation.

Sources: [crates/bevy_render/src/view/mod.rs:1-174](), [crates/bevy_camera/src/camera.rs:1-173](), [crates/bevy_transform/src/lib.rs:1-57]()

---

## Architecture Overview

The camera system operates by extracting data from the Main World into the Render World during the `ExtractSchedule`. Each `Camera` component in the Main World typically results in one or more `ExtractedView` entities in the Render World.

### Code Entity Relationship Diagram
This diagram maps high-level rendering concepts to the specific code entities and systems that implement them.

```mermaid
graph TB
    subgraph "Main World"
        Camera["Camera Component<br/>(bevy_camera::camera::Camera)"]
        Projection["Projection Enum<br/>(bevy_camera::projection::Projection)"]
        Visibility["Visibility<br/>(bevy_camera::visibility)"]
        Msaa["Msaa Component<br/>(bevy_camera::camera::Msaa)"]
        GlobalTransform_Main["GlobalTransform<br/>(bevy_transform::components::GlobalTransform)"]
        Transform_Main["Transform<br/>(bevy_transform::components::Transform)"]
    end
    
    subgraph "Extraction"
        ExtractCamerasSystem["extract_cameras system<br/>(bevy_render::camera::extract_cameras)"]
        ExtractedCamera["ExtractedCamera Component<br/>(bevy_render::camera::ExtractedCamera)"]
        ExtractedView["ExtractedView Component<br/>(bevy_render::view::ExtractedView)"]
    end
    
    subgraph "Render World"
        ViewTarget["ViewTarget Component<br/>(bevy_render::view::ViewTarget)"]
        ViewUniforms["ViewUniforms Resource<br/>(bevy_render::view::ViewUniforms)"]
        RenderVisibleEntities["RenderVisibleEntities<br/>(bevy_render::view::visibility::RenderVisibleEntities)"]
        RetainedViewEntity["RetainedViewEntity<br/>(bevy_render::view::RetainedViewEntity)"]
        GlobalTransform_Render["GlobalTransform<br/>(bevy_transform::components::GlobalTransform)"]
    end
    
    subgraph "Preparation Systems"
        PrepareViewUniformsSystem["prepare_view_uniforms<br/>(bevy_render::view::prepare_view_uniforms)"]
        PrepareViewTargetsSystem["prepare_view_targets<br/>(bevy_render::view::prepare_view_targets)"]
        CollectVisibleCpuCulledEntitiesSystem["collect_visible_cpu_culled_entities<br/>(bevy_render::view::visibility::collect_visible_cpu_culled_entities)"]
    end

    Camera --> ExtractCamerasSystem
    Projection --> ExtractCamerasSystem
    GlobalTransform_Main --> ExtractCamerasSystem
    Msaa --> ExtractCamerasSystem
    
    ExtractCamerasSystem --> ExtractedView
    ExtractCamerasSystem --> ExtractedCamera
    ExtractCamerasSystem --> GlobalTransform_Render
    
    ExtractedView --> PrepareViewUniformsSystem
    GlobalTransform_Render --> PrepareViewUniformsSystem
    PrepareViewUniformsSystem --> ViewUniforms
    
    ExtractedCamera --> PrepareViewTargetsSystem
    PrepareViewTargetsSystem --> ViewTarget
    
    Visibility --> CollectVisibleCpuCulledEntitiesSystem
    CollectVisibleCpuCulledEntitiesSystem --> RenderVisibleEntities
```

Sources: [crates/bevy_render/src/camera.rs:68-119](), [crates/bevy_render/src/view/mod.rs:1-33](), [crates/bevy_render/src/view/visibility/mod.rs:45-50](), [crates/bevy_transform/src/components/transform.rs:72-105]()

---

## ExtractedView and RetainedViewEntity

### ExtractedView Component
`ExtractedView` is the primary component representing a viewpoint in the render world. It holds the spatial and configuration data extracted from the main world's `Camera` and `GlobalTransform`.

| Field | Type | Purpose |
|-------|------|---------|
| `retained_view_entity` | `RetainedViewEntity` | Stable identifier across frames for temporal effects [crates/bevy_render/src/view/mod.rs:22-22](). |
| `clip_from_view` | `Mat4` | The projection matrix [crates/bevy_render/src/view/mod.rs:41-41](). |
| `world_from_view` | `GlobalTransform` | The camera's world-space transform [crates/bevy_render/src/view/mod.rs:44-44](). |
| `clip_from_world` | `Option<Mat4>` | Pre-computed view-projection matrix [crates/bevy_render/src/view/mod.rs:41-41](). |
| `hdr` | `bool` | High Dynamic Range toggle [crates/bevy_camera/src/camera.rs:28-28](). |
| `viewport` | `UVec4` | Pixel coordinates of the render area [crates/bevy_math/src/vec4.rs:1-10](). |

Sources: [crates/bevy_render/src/view/mod.rs:1-33](), [crates/bevy_camera/src/camera.rs:24-31]()

### RetainedViewEntity
Since ECS entities in the render world are transient and often recreated, `RetainedViewEntity` provides a stable mapping back to the `MainEntity`. This is essential for features like directional light shadow cascades or point light cubemaps, where one light entity generates multiple views.

Sources: [crates/bevy_render/src/view/mod.rs:22-22](), [crates/bevy_render/src/view/visibility/mod.rs:64-71]()

---

## View Targets and Render Textures

### ViewTarget Component
`ViewTarget` manages the `TextureView` objects for a view. It handles the **double buffering** pattern required for post-processing: one texture serves as the "main" color attachment, while another serves as a "sampled" texture for effects like Bloom or FXAA.

#### Double Buffering Flow
```mermaid
graph LR
    subgraph "ViewTarget Double Buffering"
        TextureA["Texture A<br/>(Main Color Attachment)"]
        TextureB["Texture B<br/>(Sampled for Post-Processing)"]
        MainPass["Main Render Pass"]
        PostProcess["Post-Process Pass"]
        FinalOutput["Final Output<br/>(Surface/Image)"]
    end

    MainPass --> TextureA
    TextureA -- "Read" --> PostProcess
    PostProcess -- "Write" --> TextureB
    TextureB -- "Final Present/Copy" --> FinalOutput
    
    subgraph "Key Methods"
        PostProcessWrite["PostProcessWrite struct"]
        GetColorAttachment["get_color_attachment()"]
        Swap["swap()"]
    end

    PostProcessWrite -- "Provides" --> TextureA
    PostProcessWrite -- "Provides" --> TextureB
    GetColorAttachment -- "Used by" --> MainPass
    Swap -- "Called between" --> MainPass
    Swap -- "Called between" --> PostProcess
```

The `post_process_write()` method swaps internal buffers and provides a `PostProcessWrite` struct containing the source view (read) and destination view (write).

Sources: [crates/bevy_render/src/view/mod.rs:1-33](), [crates/bevy_render/src/view/window/mod.rs:1-79]()

### Window and Image Targets
Cameras can render to different `RenderTarget` types:
1. **Window**: Renders to a system window via `ExtractedWindow` [crates/bevy_render/src/view/window/mod.rs:81-115]().
2. **Image**: Renders to an `Image` asset (Render-to-Texture) [crates/bevy_render/src/view/window/screenshot.rs:106-109]().
3. **TextureView**: Renders to a manually managed `wgpu::TextureView` [crates/bevy_render/src/view/window/screenshot.rs:110-114]().

Sources: [crates/bevy_render/src/view/window/mod.rs:81-115](), [crates/bevy_render/src/view/window/screenshot.rs:106-114](), [crates/bevy_camera/src/camera.rs:24-31]()

---

## View Uniforms and Shader Data

### ViewUniform Structure
The `ViewUniform` struct is the GPU-side representation of view data. It is uploaded to a `DynamicUniformBuffer` during `prepare_view_uniforms`.

| Field | Description |
|-------|-------------|
| `clip_from_world` | View-Projection matrix [crates/bevy_render/src/view/mod.rs:41-41](). |
| `world_from_view` | Inverse View matrix (Camera world transform) [crates/bevy_render/src/view/mod.rs:44-44](). |
| `view_from_world` | View matrix [crates/bevy_render/src/view/mod.rs:41-41](). |
| `clip_from_view` | Projection matrix [crates/bevy_render/src/view/mod.rs:41-41](). |
| `world_position` | Camera position in world space [crates/bevy_render/src/view/mod.rs:41-41](). |

Sources: [crates/bevy_render/src/view/mod.rs:23-32]()

---

## Visibility and Culling

### Visibility System Logic
Bevy employs a multi-stage visibility pipeline to determine what should be rendered:
1. **User Toggle**: `Visibility` (Inherited, Hidden, Visible).
2. **Hierarchy Propagation**: `InheritedVisibility` is computed in `PostUpdate` based on parent-child relationships.
3. **Render Extraction**: `ViewVisibility` is set based on `InheritedVisibility` and used by the renderer.

Sources: [crates/bevy_render/src/view/visibility/mod.rs:1-29](), [crates/bevy_camera/src/camera.rs:24-31]()

### Frustum Culling and Visibility Classes
The `collect_visible_cpu_culled_entities` system performs CPU-side intersection tests using bounding volumes. Entities are grouped into `VisibilityClass` buckets to optimize the culling process.

```mermaid
graph TD
    subgraph "Culling Pipeline"
        CalculateBoundsSystem["CalculateBounds"]
        UpdateFrustaSystem["UpdateFrusta<br/>(bevy_camera::visibility::update_frusta)"]
        CollectVisibleCpuCulledEntitiesSystem["collect_visible_cpu_culled_entities"]
    end

    AabbComp["Aabb Component"] --> CalculateBoundsSystem
    FrustumComp["Frustum Component"] --> UpdateFrustaSystem
    
    CalculateBoundsSystem --> CollectVisibleCpuCulledEntitiesSystem
    UpdateFrustaSystem --> CollectVisibleCpuCulledEntitiesSystem
    
    CollectVisibleCpuCulledEntitiesSystem --> RenderVisibleEntitiesComp["RenderVisibleEntities Component<br/>(bevy_render::view::visibility::RenderVisibleEntities)"]
```

Entities can opt-out of CPU culling using the `NoCpuCulling` component, which is useful for GPU-driven rendering or large meshes that always span the view.

The `RenderVisibleEntities` component [crates/bevy_render/src/view/visibility/mod.rs:45-50]() stores a list of all entities visible from a single view or subview, categorized by `VisibilityClass`. For shadow-casting lights, `RenderShadowMapVisibleEntities` [crates/bevy_render/src/view/visibility/mod.rs:64-71]() holds multiple `RenderVisibleEntities` instances, one for each cascade or cubemap face.

Sources: [crates/bevy_render/src/view/visibility/mod.rs:45-110](), [crates/bevy_camera/src/camera.rs:24-31]()

---

## Window and Surface Management

The `WindowRenderPlugin` handles the bridge between OS-level windows and the rendering pipeline. It extracts window data into `ExtractedWindow` and manages the `wgpu::Surface`.

| Component | Role |
|-----------|------|
| `ExtractedWindow` | Holds physical dimensions, present mode, and swap chain textures [crates/bevy_render/src/view/window/mod.rs:81-115](). |
| `extract_windows` | System that copies window state from Main World to Render World [crates/bevy_render/src/view/window/mod.rs:152-180](). |
| `create_surfaces` | System that initializes `wgpu::Surface` for new windows [crates/bevy_render/src/view/window/mod.rs:66-70](). |

Sources: [crates/bevy_render/src/view/window/mod.rs:30-79](), [crates/bevy_render/src/view/window/mod.rs:81-150]()

---

## Screenshots and Headless Rendering

### Screenshot System
The `ScreenshotPlugin` allows capturing the contents of a `RenderTarget`. When a `Screenshot` component is added to an entity, the renderer prepares a readback buffer and triggers an observer with the `ScreenshotCaptured` event.

- **Trigger**: Spawn an entity with `Screenshot::primary_window()` [crates/bevy_render/src/view/window/screenshot.rs:101-104]().
- **Process**: The screenshot preparation systems set up `ScreenshotPreparedState` with a destination buffer and pipeline [crates/bevy_render/src/view/window/screenshot.rs:116-123]().
- **Result**: The image is copied to CPU memory and sent via `CapturedScreenshots` [crates/bevy_render/src/view/window/screenshot.rs:125-126]().

Sources: [crates/bevy_render/src/view/window/screenshot.rs:51-136]()

### Headless Rendering
Bevy supports windowless rendering by configuring a `Camera` to render to an `Image` target while disabling window plugins. This is used for automated testing, CI, or server-side image generation.

Sources: [crates/bevy_render/src/view/window/screenshot.rs:106-109](), [crates/bevy_camera/src/camera.rs:24-31]()

---

# Page: Mesh Rendering Pipeline

# Mesh Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_mesh/Cargo.toml
- crates/bevy_mesh/src/index.rs
- crates/bevy_mesh/src/lib.rs
- crates/bevy_mesh/src/mesh.rs
- crates/bevy_mesh/src/mikktspace.rs
- crates/bevy_mesh/src/morph.rs
- crates/bevy_mesh/src/primitives/dim2.rs
- crates/bevy_mesh/src/primitives/dim3/capsule.rs
- crates/bevy_mesh/src/primitives/dim3/cone.rs
- crates/bevy_mesh/src/primitives/dim3/conical_frustum.rs
- crates/bevy_mesh/src/primitives/dim3/cuboid.rs
- crates/bevy_mesh/src/primitives/dim3/cylinder.rs
- crates/bevy_mesh/src/primitives/dim3/sphere.rs
- crates/bevy_mesh/src/primitives/dim3/tetrahedron.rs
- crates/bevy_mesh/src/primitives/dim3/torus.rs
- crates/bevy_mesh/src/primitives/dim3/triangle3d.rs
- crates/bevy_mesh/src/primitives/extrusion.rs
- crates/bevy_mesh/src/vertex.rs
- crates/bevy_pbr/src/meshlet/asset.rs
- crates/bevy_pbr/src/meshlet/from_mesh.rs
- crates/bevy_pbr/src/meshlet/meshlet_mesh_manager.rs
- crates/bevy_pbr/src/meshlet/mod.rs
- crates/bevy_pbr/src/meshlet/persistent_buffer.rs
- crates/bevy_pbr/src/meshlet/persistent_buffer_impls.rs
- crates/bevy_pbr/src/meshlet/pipelines.rs
- crates/bevy_pbr/src/meshlet/resource_manager.rs
- crates/bevy_pbr/src/meshlet/visibility_buffer_raster_node.rs
- crates/bevy_pbr/src/render/gpu_preprocess.rs
- crates/bevy_pbr/src/render/mesh_bindings.rs
- crates/bevy_pbr/src/render/mod.rs
- crates/bevy_pbr/src/render/morph.rs
- crates/bevy_pbr/src/render/skin.rs
- crates/bevy_render/src/batching/gpu_preprocessing.rs
- crates/bevy_render/src/batching/mod.rs
- crates/bevy_render/src/batching/no_gpu_preprocessing.rs
- crates/bevy_render/src/mesh/mod.rs
- crates/bevy_render/src/render_phase/mod.rs
- crates/bevy_render/src/render_resource/batched_uniform_buffer.rs
- crates/bevy_render/src/render_resource/buffer_vec.rs
- crates/bevy_render/src/render_resource/gpu_array_buffer.rs
- crates/bevy_render/src/render_resource/storage_buffer.rs
- crates/bevy_render/src/render_resource/uniform_buffer.rs
- crates/bevy_render/src/uniform.rs
- examples/2d/2d_shapes.rs
- examples/2d/wireframe_2d.rs
- examples/3d/3d_shapes.rs
- examples/3d/meshlet.rs

</details>



## Purpose and Scope

This document describes the mesh rendering pipeline in Bevy's PBR renderer, covering the extraction, preparation, and queueing of 3D meshes for rendering. The pipeline transforms mesh entities from the main world into GPU-ready data structures and organizes them into render phases for efficient drawing. This includes support for both CPU-driven batching and GPU-driven preprocessing (culling and indirect drawing).

The `bevy_mesh` crate provides the core data structures for mesh geometry [crates/bevy_mesh/src/mesh.rs:139-153](), while `bevy_pbr` implements the high-level rendering logic [crates/bevy_pbr/src/lib.rs:126-141]().

Sources: [crates/bevy_mesh/src/mesh.rs:139-153](), [crates/bevy_pbr/src/lib.rs:126-141]()

---

## Overview

The mesh rendering pipeline follows Bevy's extract-prepare-queue-render pattern, transforming mesh entities through several stages:

| Phase | Description | Key Systems |
| :--- | :--- | :--- |
| **Extract** | Transfers `Mesh3d`, `GlobalTransform`, and visibility from Main World to Render World. | `extract_meshes_for_cpu_building`, `extract_meshes_for_gpu_building` [crates/bevy_pbr/src/render/mesh.rs:1344-1600]() |
| **Prepare** | Builds `MeshUniform` data (CPU or GPU) and prepares vertex/index buffers. | `prepare_mesh_bind_groups`, `collect_meshes_for_gpu_building` [crates/bevy_pbr/src/render/mesh.rs:1-170]() |
| **Queue** | Determines which render phase (Opaque, Transparent, etc.) each mesh belongs to. | `queue_material_meshes`, `queue_prepass_material_meshes` [crates/bevy_pbr/src/prepass/mod.rs:54-58]() |
| **Render** | Executes draw commands organized by `RenderPhase`. | `DrawMesh`, `DrawPrepass` [crates/bevy_pbr/src/prepass/mod.rs:164-169]() |

Sources: [crates/bevy_pbr/src/render/mesh.rs:1344-1600](), [crates/bevy_pbr/src/lib.rs:132-141]()

---

## Core Data Structures

### Mesh and Vertex Attributes
The `Mesh` struct in `bevy_mesh` stores vertex attributes (Position, Normal, UV, etc.) and indices [crates/bevy_mesh/src/mesh.rs:139-153](). Attributes are identified by a `MeshVertexAttributeId` [crates/bevy_mesh/src/mesh.rs:7-7](). Geometry can be specified as a `PrimitiveTopology` (e.g., `TriangleList`) [crates/bevy_mesh/src/mesh.rs:2-2]().

Sources: [crates/bevy_mesh/src/mesh.rs:2-10](), [crates/bevy_mesh/src/mesh.rs:139-174]()

### MeshUniform
`MeshUniform` is the final GPU-side representation of a mesh instance [crates/bevy_pbr/src/render/gpu_preprocess.rs:76-79](). It is stored in a `StorageBuffer` or `UniformBuffer` depending on platform support and whether GPU preprocessing is active [crates/bevy_render/src/batching/gpu_preprocessing.rs:156-165]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `world_from_local` | `Affine3` | 4x3 transform matrix (packed as 3xVec4). |
| `previous_world_from_local` | `Affine3` | Previous frame transform for motion vectors. |
| `flags` | `u32` | Bitfield for culling, shadows, and skinning. |
| `material_and_lightmap_slot` | `u32` | Packed indices for bind group lookups. |

Sources: [crates/bevy_pbr/src/render/gpu_preprocess.rs:76-79](), [crates/bevy_render/src/batching/gpu_preprocessing.rs:156-170]()

### MeshInputUniform
When GPU preprocessing is enabled, `MeshInputUniform` is the minimal CPU-side input [crates/bevy_pbr/src/render/gpu_preprocess.rs:76-79](). A compute shader expands this into the full `MeshUniform` on the GPU to save bandwidth [crates/bevy_pbr/src/render/gpu_preprocess.rs:1-7]().

Sources: [crates/bevy_pbr/src/render/gpu_preprocess.rs:1-7](), [crates/bevy_pbr/src/render/gpu_preprocess.rs:76-79]()

---

## Extraction Phase

During extraction, Bevy populates `RenderMeshInstances`. The plugin chooses a path based on whether `use_gpu_instance_buffer_builder` is enabled in `MeshRenderPlugin` [crates/bevy_pbr/src/render/mesh.rs:115-123]().

### Code Entity Mapping: Extraction
The following diagram maps ECS components and extraction functions in `bevy_pbr` to code entities.

```mermaid
graph TD
    subgraph MainWorld["Main World ECS"]
        Mesh3D["Mesh3d"]
        GlobalTransform["GlobalTransform"]
        ViewVisibility["ViewVisibility"]
        SkinnedMesh["SkinnedMesh"]
    end

    subgraph ExtractionSystems["Extraction Functions"]
        ExtractCpu["extract_meshes_for_cpu_building"]
        ExtractGpu["extract_meshes_for_gpu_building"]
    end

    subgraph RenderWorld["Render World Resources"]
        RenderMeshInstances["RenderMeshInstances"]
        RenderMeshInstanceGpuQueues["RenderMeshInstanceGpuQueues"]
    end

    Mesh3D & GlobalTransform & ViewVisibility --> ExtractCpu
    Mesh3D & GlobalTransform & ViewVisibility --> ExtractGpu
    ExtractCpu --> RenderMeshInstances
    ExtractGpu --> RenderMeshInstanceGpuQueues
```
Sources: [crates/bevy_pbr/src/render/mesh.rs:1344-1801]()

---

## GPU Preprocessing and Batching

Bevy supports advanced GPU-driven rendering. If the hardware supports compute shaders, `MeshUniform` data can be built on the GPU [crates/bevy_pbr/src/render/gpu_preprocess.rs:3-7]().

### GPU Preprocessing Flow
This pass uses compute shaders to perform frustum culling and occlusion culling before drawing [crates/bevy_render/src/batching/gpu_preprocessing.rs:136-154](). It populates `IndirectParametersBuffers` for `multi_draw_indirect` calls [crates/bevy_render/src/batching/gpu_preprocessing.rs:73-74]().

Diagram: GPU Preprocessing Data Flow
```mermaid
graph TD
    subgraph InputBuffers["Input Buffers"]
        BufferDataInput["InstanceInputUniformBuffer"]
    end

    subgraph ComputeStage["Compute Pipeline Space"]
        PreprocessPipelines["PreprocessPipelines"]
        OcclusionCulling["OcclusionCulling"]
    end

    subgraph OutputBuffers["Output Buffers"]
        MeshUniformBuffer["MeshUniformBuffer"]
        IndirectParametersBuffers["IndirectParametersBuffers"]
    end

    BufferDataInput --> PreprocessPipelines
    OcclusionCulling --> PreprocessPipelines
    PreprocessPipelines --> MeshUniformBuffer
    PreprocessPipelines --> IndirectParametersBuffers
```
Sources: [crates/bevy_pbr/src/render/gpu_preprocess.rs:100-140](), [crates/bevy_render/src/batching/gpu_preprocessing.rs:167-170]()

### Batching and Bins
Render items are organized into `ViewBinnedRenderPhases` [crates/bevy_render/src/render_phase/mod.rs:90-94](). Items with the same `BinKey` (typically the same `AssetId<Mesh>`) and `BatchSetKey` (same pipeline and bind groups) are batched together [crates/bevy_render/src/render_phase/mod.rs:110-147]().

- **Batch Set Key**: Includes `CachedRenderPipelineId`, `DrawFunctionId`, and dynamic offset metadata [crates/bevy_render/src/batching/mod.rs:42-52]().
- **Bin Key**: Typically the `AssetId<Mesh>` [crates/bevy_render/src/render_phase/mod.rs:132-133]().

Sources: [crates/bevy_render/src/render_phase/mod.rs:90-165](), [crates/bevy_render/src/batching/mod.rs:42-52]()

---

## Render Phase Organization

Meshes are organized into specific phases to handle different transparency and depth requirements.

### 1. Opaque3d
Used for solid objects. Rendered front-to-back to maximize early-z depth test rejection [crates/bevy_core_pipeline/src/core_3d/mod.rs:123-128]().
Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:123-128]()

### 2. AlphaMask3d
Used for cutout transparency (e.g., foliage). These use `AlphaMode::Mask` and are rendered after Opaque3d [crates/bevy_core_pipeline/src/core_3d/mod.rs:124-128]().
Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:124-128]()

### 3. Transparent3d
Used for blended transparency. Rendered back-to-front to ensure correct color composition [crates/bevy_core_pipeline/src/core_3d/mod.rs:129-130]().
Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:129-130]()

### 4. Prepasses (Depth/Normal/Motion)
The `PrepassPlugin` manages early passes that populate depth and normal buffers [crates/bevy_pbr/src/prepass/mod.rs:109-113](). These are essential for effects like SSAO, TAA, and motion blur [crates/bevy_pbr/src/prepass/mod.rs:131-137]().

Sources: [crates/bevy_pbr/src/prepass/mod.rs:109-144](), [crates/bevy_pbr/src/prepass/mod.rs:169-179]()

---

## Render Commands

The final draw call is issued via `RenderCommand`. For meshes, this typically involves:
1. `SetItemPipeline`: Sets the specialized `RenderPipeline`.
2. `SetMeshViewBindGroup`: Binds view-level data (Camera, Lights).
3. `SetMeshBindGroup`: Binds mesh-instance data (`MeshUniform`).
4. `DrawMesh`: Issues the `draw` or `draw_indexed` call.

Sources: [crates/bevy_pbr/src/prepass/mod.rs:164-169](), [crates/bevy_render/src/render_phase/mod.rs:18-25]()

---

## Mesh Allocator

The `MeshAllocator` [crates/bevy_render/src/mesh/allocator.rs:60-60]() is responsible for managing GPU memory for mesh vertex and index data. It uses a slab allocation strategy, where `MeshSlabs` represent contiguous blocks of GPU memory. When a mesh is extracted, its vertex and index data are copied into these slabs, and a `RenderMeshBufferInfo` is generated, containing offsets and sizes within the slabs. This allows multiple meshes to share large GPU buffers, reducing overhead.

The `MeshAllocatorSettings` resource configures the allocator, including initial slab sizes and growth factors. For wireframe rendering, the `extra_buffer_usages` field is updated to include `BufferUsages::STORAGE` to support vertex pulling for wide wireframes [crates/bevy_pbr/src/wireframe.rs:138-143]().

Sources: [crates/bevy_render/src/mesh/allocator.rs:60-110](), [crates/bevy_pbr/src/wireframe.rs:138-143]()

---

## `bevy_mesh` and `bevy_shape` Crates

The `bevy_mesh` crate defines the fundamental `Mesh` asset [crates/bevy_mesh/src/mesh.rs:139-153](), which stores vertex attributes and indices. It also provides utilities for mesh manipulation, such as calculating normals and tangents, and handling skinning and morph targets.

The `bevy_shape` crate provides procedural generation of common 3D shapes (e.g., `Cube`, `Sphere`, `Capsule`) [crates/bevy_pbr/src/material.rs:131-132](). These shapes can be easily converted into `Mesh` assets using the `From` trait, making it simple to create geometry for rendering.

Sources: [crates/bevy_mesh/src/mesh.rs:139-153](), [crates/bevy_pbr/src/material.rs:131-132]()

---

## Skinning and Morph Targets

### Skinning
Skinned meshes are animated using a bone hierarchy. The `SkinnedMesh` component indicates that a mesh should be deformed by a skeleton. During rendering, bone uniforms are prepared and uploaded. The skinning shader library contains the GPU logic for applying these transformations. Automatic batching is bypassed for skinned meshes since vertex data is unique per instance due to deformation.

Sources: [crates/bevy_mesh/src/skinning.rs:10-10](), [crates/bevy_pbr/src/render/mesh.rs:2-170]()

### Morph Targets
Morph targets (or blend shapes) allow for vertex-level animation by blending between different mesh configurations. The `bevy_mesh::morph` module handles this. `MorphTargetsResource` stores the morph target data, and `RenderMorphTargetAllocator` manages its GPU allocation. Extraction and write systems transfer and update this data on the GPU [crates/bevy_pbr/src/render/mesh.rs:90-93](). Similar to skinning, batching is prevented for meshes with active morph targets [crates/bevy_pbr/src/render/mesh.rs:90-93]().

Sources: [crates/bevy_mesh/src/morph.rs:1-1](), [crates/bevy_render/src/mesh/morph.rs:10-11](), [crates/bevy_pbr/src/render/mesh.rs:90-93]()

---

## Meshlets

Meshlets are an experimental feature (`#[cfg(feature = "meshlet")]`) designed for efficient rendering of high-poly 3D meshes using a GPU-driven method [crates/bevy_pbr/src/lib.rs:19-25](). The `bevy_pbr::meshlet` module provides the core implementation [crates/bevy_pbr/src/meshlet/mod.rs:1-15]().

A meshlet is a small, self-contained group of triangles and vertices from a larger mesh. This allows for more efficient culling and processing on the GPU. The `MeshletPlugin` integrates this into the rendering pipeline [crates/bevy_pbr/src/meshlet/mod.rs:106-116]().

Key components and systems include:
- `MeshletMesh`: A specialized mesh asset type for meshlet rendering [crates/bevy_pbr/src/meshlet/asset.rs:24-24]().
- `InstanceManager`: Manages instances of meshlet meshes [crates/bevy_pbr/src/meshlet/mod.rs:17-17]().
- `prepare_material_meshlet_meshes_prepass`: Prepares meshlet data for prepasses [crates/bevy_pbr/src/meshlet/mod.rs:18-21]().
- `queue_material_meshlet_meshes`: Queues meshlet meshes for rendering [crates/bevy_pbr/src/meshlet/mod.rs:17-17]().

Meshlets are particularly beneficial for scenes with many complex objects, as they can significantly reduce the amount of data processed by the GPU [crates/bevy_pbr/src/meshlet/mod.rs:78-93]().

Sources: [crates/bevy_pbr/src/lib.rs:19-25](), [crates/bevy_pbr/src/meshlet/mod.rs:1-116]()

---

## 2D Mesh Rendering (`bevy_sprite_render`)

2D meshes utilize a similar pipeline but specialized for the 2D coordinate system. The `bevy_sprite_render` logic handles extraction of `Mesh2d` components into `Transparent2d` phases.

Diagram: 2D Mesh Extraction Data Flow
```mermaid
graph TD
    subgraph MainWorld2D["Main World ECS"]
        Mesh2d["Mesh2d"]
        MeshMaterial2d["MeshMaterial2d"]
    end

    subgraph Extraction2D["Extraction Logic"]
        ExtractMesh2d["extract_mesh2d"]
    end

    subgraph RenderPhase2D["Render Phase"]
        Transparent2d["Transparent2d"]
    end

    Mesh2d & MeshMaterial2d --> ExtractMesh2d
    ExtractMesh2d --> Transparent2d
```
Sources: [crates/bevy_core_pipeline/src/core_2d/mod.rs:1-12]()

---

## Implementation Summary

| Component | File Path | Role |
| :--- | :--- | :--- |
| `MeshRenderPlugin` | [crates/bevy_pbr/src/render/mesh.rs:115-123]() | Main plugin entry point for mesh rendering. |
| `Mesh` | [crates/bevy_mesh/src/mesh.rs:139-153]() | CPU-side storage for geometry data. |
| `MeshAllocator` | [crates/bevy_render/src/mesh/allocator.rs:60-60]() | Manages GPU buffer allocations for meshes. |
| `GpuMeshPreprocessPlugin` | [crates/bevy_pbr/src/render/gpu_preprocess.rs:91-97]() | Implements GPU-side uniform building and culling. |

Sources: [crates/bevy_pbr/src/render/mesh.rs:115-125](), [crates/bevy_mesh/src/mesh.rs:139-153](), [crates/bevy_pbr/src/render/gpu_preprocess.rs:90-96]()

---

# Page: PBR Materials and Shaders

# PBR Materials and Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_core_pipeline/src/core_2d/mod.rs
- crates/bevy_core_pipeline/src/core_3d/mod.rs
- crates/bevy_core_pipeline/src/deferred/mod.rs
- crates/bevy_core_pipeline/src/prepass/mod.rs
- crates/bevy_gltf/src/loader/extensions/khr_materials_dispersion.rs
- crates/bevy_gltf/src/material.rs
- crates/bevy_pbr/src/deferred/deferred_lighting.wesl
- crates/bevy_pbr/src/gltf.rs
- crates/bevy_pbr/src/lib.rs
- crates/bevy_pbr/src/material.rs
- crates/bevy_pbr/src/pbr_material.rs
- crates/bevy_pbr/src/prepass/mod.rs
- crates/bevy_pbr/src/render/light.rs
- crates/bevy_pbr/src/render/mesh.rs
- crates/bevy_pbr/src/render/pbr_fragment.wesl
- crates/bevy_pbr/src/render/pbr_functions.wesl
- crates/bevy_pbr/src/render/pbr_types.wesl
- crates/bevy_pbr/src/ssao/mod.rs
- crates/bevy_pbr/src/ssao/preprocess_depth.wesl
- crates/bevy_pbr/src/ssao/spatial_denoise.wesl
- crates/bevy_pbr/src/ssao/ssao.wesl
- crates/bevy_pbr/src/wireframe.rs
- crates/bevy_shader/Cargo.toml
- crates/bevy_shader/src/lib.rs
- crates/bevy_shader/src/shader.rs
- crates/bevy_shader/src/shader_cache.rs
- crates/bevy_sprite_render/src/mesh2d/wireframe2d.rs
- crates/bevy_utils/src/atomic_id.rs

</details>



This page documents Bevy's PBR (Physically Based Rendering) material system, focusing on `StandardMaterial`, the `Material` trait, `bevy_material`, `AsBindGroup`, PBR shaders, `bevy_shader`, and WESL migration. PBR materials use physically accurate models to simulate how light interacts with surfaces, producing realistic rendering results.

The PBR system consists of:
- **StandardMaterial**: The built-in PBR material with properties for metallic-roughness workflow `[crates/bevy_pbr/src/pbr_material.rs:22-26]()`.
- **Material Trait**: Interface for custom material implementations `[crates/bevy_pbr/src/material.rs:147]()`.
- **AsBindGroup**: Macro and trait for GPU data binding `[crates/bevy_pbr/src/material.rs:81]()`.
- **WESL Shaders**: WebGPU Shading Language Extended files implementing the PBR lighting model (e.g., `pbr_functions.wesl`, `pbr_fragment.wesl`) `[crates/bevy_pbr/src/lib.rs:183-194]()`.

## Overview

The PBR material system bridges CPU-side material data to GPU shaders through several layers:

**Material Definition** (CPU):
- `StandardMaterial` struct with PBR properties (base color, metallic, roughness, etc.) `[crates/bevy_pbr/src/pbr_material.rs:27-254]()`.
- Texture handles for various maps (albedo, normal, metallic-roughness, etc.) `[crates/bevy_pbr/src/pbr_material.rs:58-190]()`.
- Render control properties (alpha mode, opaque render method) `[crates/bevy_pbr/src/material.rs:161-175]()`.

**Shader Pipeline** (GPU):
- **WESL Integration**: Bevy uses **WESL** (WebGPU Shading Language Extended). This introduces conditional compilation and a module import syntax via `load_shader_library!` `[crates/bevy_pbr/src/render/mesh.rs:151-170]()`.
- `pbr_fragment.wesl`: Samples textures and builds PBR input structures `[crates/bevy_pbr/src/lib.rs:194]()`.
- `pbr_functions.wesl`: Core PBR lighting calculations (BRDF, shadow sampling, normal mapping) `[crates/bevy_pbr/src/lib.rs:192]()`.
- `pbr_types.wesl`: Shader type definitions matching CPU structures `[crates/bevy_pbr/src/lib.rs:183]()`.

**Data Flow**:
1. **Extraction**: `StandardMaterial` components are extracted to the render world.
2. **Preparation**: Materials are prepared as GPU bind groups via `AsBindGroup` `[crates/bevy_pbr/src/material.rs:81]()`.
3. **Binding**: Material bind groups are bound to the pipeline during the render phase, typically at `@group(3)` `[crates/bevy_pbr/src/material.rs:75]()`.
4. **Shader Execution**: PBR shaders read material data and compute final color.

Sources: `[crates/bevy_pbr/src/pbr_material.rs:22-254]()`, `[crates/bevy_pbr/src/material.rs:75-175]()`, `[crates/bevy_pbr/src/lib.rs:183-194]()`

## Material Trait

The `Material` trait provides the core interface for custom materials. All materials must implement this trait along with `AsBindGroup`, `Asset`, and `Clone`.

### Material Trait Architecture

Diagram: Material Trait to Code Entities
```mermaid
graph TD
    Material["Material"]
    AsBindGroup["AsBindGroup"]
    Asset["Asset"]
    Clone["Clone"]
    
    Material -->|"requires"| AsBindGroup
    Material -->|"requires"| Asset
    Material -->|"requires"| Clone
    
    ShaderMethods["Shader Methods"]
    vertex_shader["Material::vertex_shader"]
    fragment_shader["Material::fragment_shader"]
    
    RenderMethods["Render Control"]
    alpha_mode["Material::alpha_mode"]
    opaque_render_method["Material::opaque_render_method"]
    depth_bias["Material::depth_bias"]
    
    Material --> ShaderMethods
    Material --> RenderMethods
    
    ShaderMethods --> vertex_shader
    ShaderMethods --> fragment_shader
    
    RenderMethods --> alpha_mode
    RenderMethods --> opaque_render_method
    RenderMethods --> depth_bias
```
Sources: `[crates/bevy_pbr/src/material.rs:147-185]()`, `[crates/bevy_pbr/src/pbr_material.rs:22-26]()`

**Material Trait Method Reference**

| Method | Return Type | Purpose | Default |
|--------|-------------|---------|---------|
| `vertex_shader()` | `ShaderRef` | Main pass vertex shader | `ShaderRef::Default` `[crates/bevy_pbr/src/material.rs:150-152]()` |
| `fragment_shader()` | `ShaderRef` | Main pass fragment shader | `ShaderRef::Default` `[crates/bevy_pbr/src/material.rs:156-158]()` |
| `alpha_mode()` | `AlphaMode` | Transparency handling | `AlphaMode::Opaque` `[crates/bevy_pbr/src/material.rs:161-164]()` |
| `opaque_render_method()` | `OpaqueRendererMethod` | Forward vs Deferred | `OpaqueRendererMethod::Auto` `[crates/bevy_pbr/src/material.rs:168-172]()` |
| `depth_bias()` | `f32` | Z-fighting mitigation | `0.0` `[crates/bevy_pbr/src/material.rs:178]()` |

Sources: `[crates/bevy_pbr/src/material.rs:147-185]()`

## Material Preparation and Bindings

### Bind Groups and AsBindGroup
Materials use the `AsBindGroup` trait to define GPU resource bindings `[crates/bevy_pbr/src/material.rs:81]()`. The `AsBindGroup` derive macro handles the mapping of Rust struct fields to WESL binding indices `[crates/bevy_pbr/src/material.rs:82]`.

The macro supports attributes like uniform, texture, sampler, and storage bindings `[crates/bevy_pbr/src/pbr_material.rs:23-25]()`.

Diagram: GPU Binding Data Flow
```mermaid
graph LR
    subgraph "CPU Side"
        BaseColor["StandardMaterial::base_color"]
        Roughness["StandardMaterial::perceptual_roughness"]
        AlbedoTex["StandardMaterial::base_color_texture"]
    end

    subgraph "BindGroup Processing"
        Uniform["AsBindGroup uniform(0)"]
        Texture["AsBindGroup texture(1)"]
        Sampler["AsBindGroup sampler(2)"]
    end

    subgraph "GPU Bind Group 3"
        MaterialUniform["StandardMaterialUniform"]
        GPUTexture["GpuImage"]
        GPUSampler["Sampler"]
    end

    BaseColor --> Uniform
    Roughness --> Uniform
    AlbedoTex --> Texture
    Uniform --> MaterialUniform
    Texture --> GPUTexture
```
Sources: `[crates/bevy_pbr/src/pbr_material.rs:23-58]()`, `[crates/bevy_pbr/src/material.rs:75-82]()`

## StandardMaterial

`StandardMaterial` is Bevy's built-in PBR implementation `[crates/bevy_pbr/src/pbr_material.rs:22-27]()`. It uses `AsBindGroup` with a specialized uniform and bindless support `[crates/bevy_pbr/src/pbr_material.rs:23-25]()`.

**Core PBR Properties**:
- `base_color`: Albedo color `[crates/bevy_pbr/src/pbr_material.rs:35]()`.
- `metallic`: Metalness value `[crates/bevy_pbr/src/pbr_material.rs:145]()`.
- `perceptual_roughness`: Surface roughness value `[crates/bevy_pbr/src/pbr_material.rs:134]()`.

**Texture Maps**:
- `base_color_texture`: Albedo + alpha texture `[crates/bevy_pbr/src/pbr_material.rs:58]()`.
- `metallic_roughness_texture`: Packed metallic and roughness channels `[crates/bevy_pbr/src/pbr_material.rs:152-160]()`.
- `emissive_texture`: Self-illumination texture `[crates/bevy_pbr/src/pbr_material.rs:118]()`.

Sources: `[crates/bevy_pbr/src/pbr_material.rs:22-254]()`

## WESL Shaders and Conditional Compilation

Bevy uses **WESL** (WebGPU Shading Language Extended) for all PBR shaders. This system provides modularity and runtime specialization through conditional compilation via `bevy_shader` and `ShaderCache` `[crates/bevy_shader/src/shader_cache.rs:1-37]()`.

### WESL Features
- **Conditional Compilation**: Uses conditional blocks for branching during shader specialization based on `ShaderDefVal` `[crates/bevy_pbr/src/render/mesh.rs:152-165]()`.
- **Module Imports**: Uses standard library loading via `load_shader_library!` `[crates/bevy_pbr/src/render/mesh.rs:151]()`.
- **Naming Conventions**: Files use the `.wesl` extension `[crates/bevy_pbr/src/render/mesh.rs:151-170]()`.

### Shader Library Components
The PBR pipeline is constructed by loading multiple WESL libraries during `PbrPlugin` initialization:
- `pbr_types.wesl`: Defines shared structs like `PbrInput` and material uniforms `[crates/bevy_pbr/src/lib.rs:183]()`.
- `pbr_bindings.wesl`: Defines bind group layouts for materials `[crates/bevy_pbr/src/lib.rs:184]()`.
- `pbr_functions.wesl`: Contains lighting math, shadow sampling, and BRDF implementations `[crates/bevy_pbr/src/lib.rs:192]()`.

### Prepass and Deferred Shaders
- **Prepass**: Handles depth, normal, and motion vector passes, initialized via `PrepassPipelinePlugin` `[crates/bevy_pbr/src/prepass/mod.rs:75-104]()`.
- **Deferred**: The `DeferredPbrLightingPlugin` enables G-buffer based PBR lighting `[crates/bevy_pbr/src/lib.rs:131-147]()`.

Sources: `[crates/bevy_pbr/src/lib.rs:131-194]()`, `[crates/bevy_pbr/src/render/mesh.rs:151-170]()`, `[crates/bevy_pbr/src/prepass/mod.rs:75-104]`, `[crates/bevy_shader/src/shader_cache.rs:1-37]()`

---

# Page: Lighting and Shadows

# Lighting and Shadows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/textures/mars_mie_phase.ktx2
- crates/bevy_anti_alias/src/dlss/extract.rs
- crates/bevy_camera/src/primitives.rs
- crates/bevy_camera/src/projection.rs
- crates/bevy_camera/src/visibility/mod.rs
- crates/bevy_core_pipeline/src/blit/mod.rs
- crates/bevy_core_pipeline/src/skybox/mod.rs
- crates/bevy_dev_tools/src/world_asset_helpers.rs
- crates/bevy_gizmos/src/aabb.rs
- crates/bevy_light/LICENSE-APACHE
- crates/bevy_light/LICENSE-MIT
- crates/bevy_light/src/atmosphere.rs
- crates/bevy_light/src/cluster/assign.rs
- crates/bevy_light/src/cluster/mod.rs
- crates/bevy_light/src/cluster/test.rs
- crates/bevy_light/src/directional_light.rs
- crates/bevy_light/src/lib.rs
- crates/bevy_light/src/point_light.rs
- crates/bevy_light/src/probe.rs
- crates/bevy_light/src/spot_light.rs
- crates/bevy_pbr/src/atmosphere/environment.rs
- crates/bevy_pbr/src/atmosphere/mod.rs
- crates/bevy_pbr/src/atmosphere/node.rs
- crates/bevy_pbr/src/atmosphere/resources.rs
- crates/bevy_pbr/src/cluster/gpu.rs
- crates/bevy_pbr/src/cluster/mod.rs
- crates/bevy_pbr/src/decal/clustered.rs
- crates/bevy_pbr/src/deferred/mod.rs
- crates/bevy_pbr/src/light_probe/environment_map.rs
- crates/bevy_pbr/src/light_probe/irradiance_volume.rs
- crates/bevy_pbr/src/light_probe/mod.rs
- crates/bevy_pbr/src/medium.rs
- crates/bevy_pbr/src/render/mesh_view_bindings.rs
- crates/bevy_pbr/src/ssr/mod.rs
- crates/bevy_pbr/src/volumetric_fog/mod.rs
- crates/bevy_pbr/src/volumetric_fog/render.rs
- examples/2d/dynamic_mip_generation.rs
- examples/3d/anisotropy.rs
- examples/3d/atmosphere.rs
- examples/3d/auto_exposure.rs
- examples/3d/clearcoat.rs
- examples/3d/clustered_decals.rs
- examples/3d/color_grading.rs
- examples/3d/contact_shadows.rs
- examples/3d/irradiance_volumes.rs
- examples/3d/light_probe_blending.rs
- examples/3d/light_textures.rs
- examples/3d/mirror.rs
- examples/3d/pccm.rs
- examples/3d/pcss.rs
- examples/3d/reflection_probes.rs
- examples/3d/rotate_environment_map.rs
- examples/3d/skybox.rs
- examples/3d/specular_tint.rs
- examples/3d/ssr.rs
- examples/3d/volumetric_fog.rs
- examples/helpers/number_input_f32.rs
- examples/helpers/number_input_i32.rs
- examples/helpers/radio.rs
- examples/large_scenes/bevy_city/Cargo.toml
- examples/large_scenes/bevy_city/README.md
- examples/large_scenes/bevy_city/src/assets.rs
- examples/large_scenes/bevy_city/src/generate_city.rs
- examples/large_scenes/bevy_city/src/main.rs
- examples/large_scenes/bevy_city/src/settings.rs
- examples/ui/styling/box_shadow.rs

</details>



The lighting and shadow system manages light extraction, shadow map generation, and shadow rendering in Bevy's PBR renderer. This page covers light types (`DirectionalLight`, `PointLight`, `SpotLight`), the shadow mapping pipeline, cascaded shadow maps, clustered forward lighting (`bevy_light`, `cluster`), light probes (`LightProbe`, `EnvironmentMapLight`, `IrradianceVolume`), procedural atmosphere (`Atmosphere`), clustered decals (`ClusteredDecal`), and skyboxes (`Skybox`).

For material integration with lighting, see PBR Materials and Shaders. For prepasses, see Prepasses and Deferred Rendering. For overall rendering, see Render Pipeline Architecture.

## Light Types and Components

Bevy defines core lighting components in `bevy_light` and extracts them into render-world counterparts via `bevy_pbr` [crates/bevy_light/src/lib.rs:1-4]().

| Light Component | Main Crate | Extracted Type | GPU Uniform / Buffer |
|-----------------|------------|----------------|----------------------|
| `DirectionalLight` | `bevy_light` | `ExtractedDirectionalLight` | `GpuDirectionalLight` |
| `PointLight` / `SpotLight` | `bevy_light` | `ExtractedPointLight` | `GpuClusteredLight` |
| `AmbientLight` | `bevy_light` | `AmbientLight` | Uniform / UniformBuffer |
| `EnvironmentMapLight` | `bevy_light` | `RenderLightProbe` | `LightProbesUniform` |
| `IrradianceVolume` | `bevy_light` | `RenderLightProbe` | `LightProbesUniform` |
| `RectLight` | `bevy_light` | `ExtractedRectLight` | `GpuRectLight` |

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Directional["DirectionalLightComponent"]
        PointSpot["PointAndSpotLights"]
        Probes["LightProbesAndEnvironmentMaps"]
    end

    subgraph "CodeEntitySpace"
        DL["bevy_light::DirectionalLight"]
        PL["bevy_light::PointLight"]
        SL["bevy_light::SpotLight"]
        EM["bevy_light::EnvironmentMapLight"]
        IV["bevy_light::IrradianceVolume"]
        
        EDL["bevy_pbr::ExtractedDirectionalLight"]
        EPL["bevy_pbr::ExtractedPointLight"]
        RLP["bevy_pbr::RenderLightProbe"]
        
        GDL["bevy_pbr::GpuDirectionalLight"]
        GC["bevy_pbr::GpuClusteredLight"]
        LPU["bevy_pbr::LightProbesUniform"]
    end

    Directional --> DL --> EDL --> GDL
    PointSpot --> PL --> EPL --> GC
    PointSpot --> SL --> EPL
    Probes --> EM --> RLP --> LPU
    Probes --> IV --> RLP

    classDef default fill:none,stroke:none;
```

**Diagram: Natural Language to Code Entity Mapping for Light Extraction**

Sources: [crates/bevy_pbr/src/render/mesh_view_bindings.rs:58](), [crates/bevy_pbr/src/light_probe/mod.rs:17-19](), [crates/bevy_light/src/lib.rs:34-42](), [crates/bevy_light/src/lib.rs:50-65]()

### ExtractedPointLight and SpotLights

Point and spot lights are unified under `ExtractedPointLight`, with spot lights distinguished by their inner/outer cone angles stored in `spot_light_angles` [crates/bevy_light/src/spot_light.rs:100](). During preparation, these populate `GpuClusteredLight` buffers with flags indicating light clustering type `SPOT_LIGHT` or `POINT_LIGHT` [crates/bevy_pbr/src/cluster/mod.rs:110-134]().

Sources: [crates/bevy_light/src/spot_light.rs:100](), [crates/bevy_pbr/src/cluster/mod.rs:110-134]()

### ExtractedDirectionalLight

Directional lights configure cascaded shadow maps, sun disk properties (`sun_disk_angular_size`, `sun_disk_intensity`), and volumetric scattering flags [crates/bevy_light/src/directional_light.rs:100-115]().

Sources: [crates/bevy_light/src/directional_light.rs:100-115]()

## Light Extraction Pipeline

The light extraction pipeline executes during `ExtractSchedule`, moving component states from the main `World` into the `RenderApp` world.

```mermaid
graph LR
    subgraph "MainWorld"
        Vis["bevy_camera::visibility::ViewVisibility"]
        Transform["bevy_transform::components::GlobalTransform"]
        LightComp["bevy_light components"]
    end

    subgraph "RenderWorld"
        ExtractSch["bevy_render::ExtractSchedule"]
        ExtractFn["bevy_pbr::extract_lights"]
        ClusterMeta["bevy_pbr::GlobalClusterableObjectMeta"]
    end

    Vis --> ExtractSch
    Transform --> ExtractSch
    LightComp --> ExtractSch
    ExtractSch --> ExtractFn --> ClusterMeta
```

**Diagram: Light Extraction System Flow**

1. **Visibility Filtering**: Uses `ViewVisibility` and `RenderLayers` to filter out non-visible light entities [crates/bevy_camera/src/visibility/mod.rs:21-23]().
2. **Entity Mapping**: Main world entities map to render world entities via `MainEntityHashMap` [crates/bevy_render/src/sync_world.rs:10-11]().
3. **Cluster Assignment**: `GlobalClusterableObjectMeta` indexes lights into render buffers [crates/bevy_pbr/src/cluster/mod.rs:138-152]().

Sources: [crates/bevy_light/src/lib.rs:37-42](), [crates/bevy_pbr/src/cluster/mod.rs:138-152](), [crates/bevy_camera/src/visibility/mod.rs:21-23]()

## Light Probes and Global Illumination

Light probes provide baked global illumination via `EnvironmentMapLight` and `IrradianceVolume` [crates/bevy_pbr/src/light_probe/mod.rs:1-3]().

### RenderLightProbe and LightProbesUniform

`RenderLightProbe` stores world-to-model transposition matrices, falloff parameters, bounding spheres, and texture array indices [crates/bevy_pbr/src/light_probe/mod.rs:66-117](). The per-view `LightProbesUniform` gathers up to `MAX_VIEW_LIGHT_PROBES` reflection probes and irradiance volumes [crates/bevy_pbr/src/light_probe/mod.rs:52-159]().

Sources: [crates/bevy_pbr/src/light_probe/mod.rs:52-159]()

## Clustered Forward Lighting

Clustered forward rendering splits the view frustum into a 3D spatial grid of clusters, assigning point, spot, and rectangular lights to overlapping cells.

The `GlobalClusterSettings` resource evaluates runtime adapter capabilities (such as compute shader support via `DownlevelFlags::COMPUTE_SHADERS` and storage buffer limits) to select GPU-accelerated clustering or fall back to CPU clustering [crates/bevy_pbr/src/cluster/mod.rs:61-95]().

Sources: [crates/bevy_pbr/src/cluster/mod.rs:61-95]()

## Shadow Map Generation

Shadow maps render occluder depth from the light's point of view using `CORE_3D_DEPTH_FORMAT` (`TextureFormat::Depth32Float`) [crates/bevy_core_pipeline/src/core_3d/mod.rs:5](). Shadow biasing uses constant depth offsets and surface normal offsets (`shadow_depth_bias`, `shadow_normal_bias`) to mitigate shadow acne [crates/bevy_pbr/src/cluster/mod.rs:121-123]().

Sources: [crates/bevy_pbr/src/cluster/mod.rs:121-123](), [crates/bevy_core_pipeline/src/core_3d/mod.rs:5]()

## Cascaded Shadow Maps

Cascaded Shadow Maps (CSM) divide directional light frustums into logarithmic or practical depth slices using `CascadeShadowConfig` [crates/bevy_light/src/cascade.rs:1-10](). Each cascade stores a `clip_from_world` projection matrix inside `GpuDirectionalCascade` [crates/bevy_light/src/directional_light.rs:137-142]().

Sources: [crates/bevy_light/src/cascade.rs:1-10](), [crates/bevy_light/src/directional_light.rs:137-142]()

## Atmosphere and Volumetrics

- **Atmosphere**: Implements Hillaire's real-time atmospheric scattering model via `AtmospherePlugin` [crates/bevy_pbr/src/atmosphere/mod.rs:1-10](). Generates lookup tables (LUTs) for transmittance, multiscattering, sky view, and aerial view [crates/bevy_pbr/src/atmosphere/mod.rs:106-110]().
- **Volumetric Fog**: `VolumetricFogPlugin` and `VolumetricFogUniform` manage raymarched participating media, scattering asymmetry, and density textures [crates/bevy_pbr/src/volumetric_fog/render.rs:79-161]().

Sources: [crates/bevy_pbr/src/atmosphere/mod.rs:1-110](), [crates/bevy_pbr/src/volumetric_fog/render.rs:79-161]()

## Decals

`ClusteredDecal` projects multi-texture bounding boxes onto surfaces [crates/bevy_pbr/src/decal/clustered.rs:1-5](). `RenderClusteredDecals` manages up to 4 textures per decal (base color, normal, metallic-roughness, emissive) via bindless texture arrays [crates/bevy_pbr/src/decal/clustered.rs:58-88]().

Sources: [crates/bevy_pbr/src/decal/clustered.rs:1-88]()

## Skybox

`SkyboxPlugin` embeds cubemap rendering shaders and extracts camera exposure and orientation data into `SkyboxUniforms` [crates/bevy_core_pipeline/src/skybox/mod.rs:34-98]().

Sources: [crates/bevy_core_pipeline/src/skybox/mod.rs:34-98]()

## Screen Space Ambient Occlusion (SSAO) and Reflections (SSR)

- **SSAO**: `ScreenSpaceAmbientOcclusion` approximates local indirect diffuse occlusion using depth and normal prepass textures [crates/bevy_pbr/src/ssao/mod.rs:1-114]().
- **SSR**: `ScreenSpaceReflections` performs screen-space raymarching over depth buffers to calculate rough or specular reflection hits [crates/bevy_pbr/src/ssr/mod.rs:1-137]().

Sources: [crates/bevy_pbr/src/ssao/mod.rs:1-114](), [crates/bevy_pbr/src/ssr/mod.rs:1-137]()

## Deferred Rendering

`DeferredPbrLightingPlugin` coordinates G-buffer extraction and executes the deferred lighting pass via `deferred_lighting`, mapping materials through `PbrDeferredLightingDepthId` [crates/bevy_pbr/src/deferred/mod.rs:32-120]().

Sources: [crates/bevy_pbr/src/deferred/mod.rs:32-120]()

---

# Page: Pipeline Specialization and Caching

# Pipeline Specialization and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_dev_tools/src/fps_overlay.rs
- crates/bevy_dev_tools/src/frame_time_graph/mod.rs
- crates/bevy_pbr/src/extended_material.rs
- crates/bevy_render/Cargo.toml
- crates/bevy_render/macros/src/as_bind_group.rs
- crates/bevy_render/macros/src/lib.rs
- crates/bevy_render/src/diagnostic/internal.rs
- crates/bevy_render/src/gpu_component_array_buffer.rs
- crates/bevy_render/src/gpu_readback.rs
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
- crates/bevy_render/src/storage.rs
- crates/bevy_render/src/texture/fallback_image.rs
- crates/bevy_render/src/texture/gpu_image.rs
- examples/app/headless_renderer.rs
- examples/dev_tools/fps_overlay.rs
- examples/shader/automatic_instancing.rs
- examples/shader/gpu_readback.rs
- examples/shader/storage_buffer.rs

</details>



## Purpose and Scope

This page documents Bevy's pipeline specialization and caching system, which manages the creation and storage of GPU render and compute pipelines. Pipeline specialization creates different pipeline variants based on runtime conditions (mesh attributes, material properties, render phase, etc.), while the `PipelineCache` manages their compilation, storage, and retrieval.

The system is designed to handle the combinatorial explosion of shader variants required by modern rendering features (MSAA, HDR, skinning, morph targets) while maintaining performance through asynchronous compilation and redundant state elimination.

Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:35-57](), [crates/bevy_render/src/render_resource/mod.rs:28-31]()

## Pipeline Specialization Concept

Pipeline specialization is the process of generating a specific `RenderPipelineDescriptor` or `ComputePipelineDescriptor` from a generic template based on a specialization "key". Because GPU pipelines are immutable once created in `wgpu`, any change in state (like a different vertex layout or a new shader definition) requires a new pipeline object.

### Core Specialization Entities

The following diagram bridges high-level specialization concepts to specific code entities in Bevy.

**Specialization Architecture: Concept to Code**
```mermaid
graph TD
    subgraph "Specialization Traits"
        SRP["SpecializedRenderPipeline"]
        SMP["SpecializedMeshPipelines"]
    end

    subgraph "Implementation Entities"
        MP["MeshPipeline"]
        MatP["MaterialPipeline"]
        MEP["MaterialExtensionPipeline"]
        Mesh2dPipeline["Mesh2dPipeline"]
    end

    subgraph "Specialization Keys"
        MPK["MeshPipelineKey"]
        MatPK["MaterialPipelineKey"]
        MEK["MaterialExtensionKey"]
        Mesh2dPK["Mesh2dPipelineKey"]
    end

    SRP --> MatP
    SRP --> MEP
    SRP --> Mesh2dPipeline
    
    MP -.->|"specialize"| MPK
    MatP -.->|"specialize"| MatPK
    MEP -.->|"specialize"| MEK
    Mesh2dPipeline -.->|"specialize"| Mesh2dPK
```
Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:1-4](), [crates/bevy_render/src/render_resource/mod.rs:77-89](), [crates/bevy_pbr/src/extended_material.rs:23-26](), [crates/bevy_render/macros/src/lib.rs:56-67]()

### Why Specialization is Needed
Different rendering scenarios require different pipeline configurations:
- **Vertex Attributes:** Meshes with or without vertex colors, normals, tangents, or multiple UV sets.
- **Material Properties:** Alpha blending modes (Opaque, Mask, Transparent), double-sided rendering, or unlit flags.
- **Render Phases:** Forward vs. Deferred rendering, or specialized prepasses (Depth, Normal, Motion Vectors). 
- **Shader Defs:** Features like skinning or morph targets are toggled via flags in the pipeline key, which correspond to conditional blocks in shaders.
- **Hardware/View Constraints:** MSAA sample counts, target texture formats, and projection types [crates/bevy_render/src/render_resource/pipeline_cache.rs:29-29]().

Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:29-30]()

## PipelineCache Resource

The `PipelineCache` is the central resource in the `RenderApp` that manages all render and compute pipelines. It handles shader module creation, pipeline layout caching, and the asynchronous compilation queue.

### Core Structure and Data Flow

**PipelineCache Architecture and Data Flow**
```mermaid
graph TD
    PC["PipelineCache"] --> SC["ShaderCache"]
    PC --> LC["LayoutCache"]
    PC --> BGLC["BindGroupLayoutCache"]
    PC --> Pipelines["Vec<CachedPipeline>"]
    
    subgraph "CachedPipeline Data"
        CP["CachedPipeline"]
        Desc["PipelineDescriptor"]
        CPS["CachedPipelineState"]
    end
    
    Pipelines --> CP
    CP --> Desc
    CP --> CPS
```
Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:41-44](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:101-103](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:183-186]()

### Key Components

| Entity | Purpose |
|--------|---------|
| `PipelineCache` | Manages the lifecycle of GPU pipelines, tracking state and compilation tasks. [crates/bevy_render/src/render_resource/pipeline_cache.rs:41-57]() |
| `LayoutCache` | Deduplicates `WgpuPipelineLayout` objects based on bind group layouts and immediate data size. [crates/bevy_render/src/render_resource/pipeline_cache.rs:101-131]() |
| `BindGroupLayoutCache` | Caches `BindGroupLayout` objects to prevent redundant GPU resource creation from descriptors. [crates/bevy_render/src/render_resource/pipeline_cache.rs:183-186]() |
| `CachedPipeline` | Stores a `PipelineDescriptor` alongside its current compilation `CachedPipelineState`. [crates/bevy_render/src/render_resource/pipeline_cache.rs:41-44]() |

Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:41-188]()

## Pipeline States and Async Compilation

Bevy supports asynchronous pipeline compilation to prevent stutter during gameplay when new shader variants are encountered. This behavior can be controlled via `RenderPlugin::synchronous_pipeline_compilation` [crates/bevy_render/src/lib.rs:160-164]().

### Compilation Lifecycle

| State | Description |
|-------|-------------|
| `Queued` | The pipeline GPU object is queued for creation. [crates/bevy_render/src/render_resource/pipeline_cache.rs:49-49]() |
| `Creating(Task)` | The pipeline GPU object is being created by a background task. [crates/bevy_render/src/render_resource/pipeline_cache.rs:52-52]() |
| `Ok(Pipeline)` | The pipeline GPU object was created successfully and is available. [crates/bevy_render/src/render_resource/pipeline_cache.rs:54-54]() |
| `Err(Error)` | An error occurred while trying to create the pipeline GPU object. [crates/bevy_render/src/render_resource/pipeline_cache.rs:56-56]() |

**Async Compilation Flow**
```mermaid
graph LR
    System["render_system"] -->|"queue_render_pipeline"| PC["PipelineCache"]
    PC -->|"Create Task"| TaskPool["ComputeTaskPool"]
    TaskPool -->|"load_module"| RD["RenderDevice"]
    RD -->|"create_shader_module"| Result["WgpuShaderModule"]
    Result -->|"Update State"| State["CachedPipelineState::Ok"]
```
Sources: [crates/bevy_render/src/render_resource/pipeline_cache.rs:47-57](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:133-181]()

## Compute Shaders and Pipelines

In addition to traditional graphics pipelines, the `PipelineCache` handles compute pipelines via `ComputePipelineDescriptor` and `CachedComputePipelineId` [crates/bevy_material/descriptor.rs:1-4](). Compute shaders perform arbitrary parallel computations on the GPU independently of graphics render passes.

Compute pipelines are initialized using specialized descriptors specifying compute shader entry points and workgroup layouts, managed similarly through `PipelineCache` queueing.

Sources: [crates/bevy_material/descriptor.rs:1-4]()

## Redundancy Elimination: TrackedRenderPass

To minimize the cost of pipeline switching and bind group updates, Bevy uses a tracked render pass abstraction.

- **Redundancy Check:** Before binding pipelines, checks are performed to verify if the pipeline is already active to avoid redundant state changes.
- **Bind Group Tracking:** Tracks `BindGroupId` and dynamic offsets for each index to skip redundant bind group updates.
- **Vertex/Index Buffers:** Tracks buffer IDs, offsets, and sizes to avoid redundant buffer bindings.

Sources: [crates/bevy_render/src/render_resource/bind_group.rs:43-54](), [crates/bevy_render/src/render_resource/pipeline.rs:1-10]()

## GPU Data Buffering

The pipeline cache interacts heavily with various buffer types that store data for shaders:

- **UniformBuffer:** Best for small, constant data. Enforces std140 alignment.
- **StorageBuffer:** For large amounts of data and read/write access. Enforces std430 alignment.
- **BufferVec:** Stores raw bytes already formatted for the GPU, useful for vertex/index data.
- **GpuArrayBuffer:** An efficient way to store an array of data in a single storage buffer, commonly used for mesh transforms.

Sources: [crates/bevy_render/src/render_resource/mod.rs:1-35]()

---

# Page: Prepasses and Deferred Rendering

# Prepasses and Deferred Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_core_pipeline/src/core_2d/mod.rs
- crates/bevy_core_pipeline/src/core_3d/mod.rs
- crates/bevy_core_pipeline/src/deferred/mod.rs
- crates/bevy_core_pipeline/src/oit/mod.rs
- crates/bevy_core_pipeline/src/oit/resolve/mod.rs
- crates/bevy_core_pipeline/src/prepass/mod.rs
- crates/bevy_gltf/src/loader/extensions/khr_materials_dispersion.rs
- crates/bevy_gltf/src/material.rs
- crates/bevy_pbr/src/deferred/deferred_lighting.wesl
- crates/bevy_pbr/src/gltf.rs
- crates/bevy_pbr/src/lib.rs
- crates/bevy_pbr/src/material.rs
- crates/bevy_pbr/src/pbr_material.rs
- crates/bevy_pbr/src/prepass/mod.rs
- crates/bevy_pbr/src/render/light.rs
- crates/bevy_pbr/src/render/mesh.rs
- crates/bevy_pbr/src/render/pbr_fragment.wesl
- crates/bevy_pbr/src/render/pbr_functions.wesl
- crates/bevy_pbr/src/render/pbr_types.wesl
- crates/bevy_pbr/src/ssao/mod.rs
- crates/bevy_pbr/src/ssao/preprocess_depth.wesl
- crates/bevy_pbr/src/ssao/spatial_denoise.wesl
- crates/bevy_pbr/src/ssao/ssao.wesl
- crates/bevy_pbr/src/wireframe.rs
- crates/bevy_sprite_render/src/mesh2d/wireframe2d.rs
- examples/3d/order_independent_transparency.rs

</details>



This document describes Bevy's prepass and deferred rendering systems. Prepasses are rendering passes that execute before the main rendering pass to generate auxiliary data (depth, normals, motion vectors, or G-buffer data). Deferred rendering is a rendering technique that splits lighting calculations into two stages: a geometry pass that writes material properties to a G-buffer, followed by a lighting pass that reads from the G-buffer.

## Purpose and Scope

Prepasses serve multiple purposes in Bevy's rendering pipeline:

-   **Depth Prepass**: Generates early depth information for depth-based optimizations and shadow mapping.
-   **Normal Prepass**: Provides surface normals for screen-space effects like Screen Space Ambient Occlusion (SSAO).
-   **Motion Vector Prepass**: Computes per-pixel motion vectors for temporal effects like Temporal Anti-Aliasing (TAA) and motion blur.
-   **Deferred Prepass**: Writes material properties to a G-buffer texture and a lighting ID texture for deferred lighting.

Deferred rendering enables efficient multi-light scenarios by separating geometry processing from lighting calculations. Instead of evaluating all lights for each object during geometry rendering, deferred rendering writes material properties to textures (the G-buffer) and then performs lighting in screen space.

Sources: [crates/bevy_core_pipeline/src/prepass/mod.rs:1-27]()

## Prepass Components and Markers

Cameras opt into specific prepasses using marker components. These components enable the corresponding prepass textures to be allocated and rendered.

| Component | Purpose | Texture Format | Notes |
|-----------|---------|----------------|-------|
| `DepthPrepass` | Early depth buffer | `Depth32Float` | Standard 32-bit float depth. [crates/bevy_core_pipeline/src/core_3d/mod.rs:5]() |
| `NormalPrepass` | View-space normals | `Rgb10a2Unorm` | Packed normals for efficiency. [crates/bevy_core_pipeline/src/prepass/mod.rs:59]() |
| `MotionVectorPrepass` | Screen-space motion | `Rg16Float` | Range -1 to 1 for pixel movement. [crates/bevy_core_pipeline/src/prepass/mod.rs:60]() |
| `DeferredPrepass` | G-buffer data | `Rgba32Uint` | Packed material properties. |

Additional components like `DepthPrepassDoubleBuffer` and `DeferredPrepassDoubleBuffer` allow querying the previous frame's textures, which is essential for temporal effects.

Sources: [crates/bevy_core_pipeline/src/prepass/mod.rs:62-98]()

## Prepass Architecture

The prepass system coordinates data between the Main World and the Render World across multiple phases.

Title: "Prepass Pipeline Code Entity Architecture"
```mermaid
graph TB
    subgraph "Main_World"
        C3D["Camera3d"]
        DP["DepthPrepass"]
        NP["NormalPrepass"]
        MVP["MotionVectorPrepass"]
        DFP["DeferredPrepass"]
    end
    
    subgraph "Render_App_Nodes"
        PPT["prepare_prepass_textures"]
        EP["early_prepass"]
        LP["late_prepass"]
        EDP["early_deferred_prepass"]
        LDP["late_deferred_prepass"]
    end
    
    subgraph "Render_Resources"
        VPPT["ViewPrepassTextures"]
        PVU["PreviousViewUniforms"]
    end
    
    C3D --> DP & NP & MVP & DFP
    DP & NP & MVP & DFP -.-> PPT
    PPT --> VPPT
    VPPT --> EP & LP & EDP & LDP
    PVU --> EP
```
Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:78-93](), [crates/bevy_core_pipeline/src/prepass/mod.rs:122-144](), [crates/bevy_pbr/src/prepass/mod.rs:109-172]()

## Deferred Rendering Pipeline

Deferred rendering in Bevy moves lighting calculations to a pass that samples the G-buffer textures.

Title: "Deferred Rendering Code Entity Flow"
```mermaid
graph TD
    subgraph "Deferred_Components"
        DFP_Comp["DeferredPrepass"]
        O3DD["AlphaMask3dDeferred / Opaque3dDeferred"]
    end
    
    subgraph "Deferred_Lighting_Pass"
        DPLP["DeferredPbrLightingPlugin"]
        CDLI["copy_deferred_lighting_id"]
        DL_System["deferred_lighting"]
    end
    
    DFP_Comp --> O3DD
    O3DD -- "Writes G-buffer" --> CDLI
    CDLI -- "Populates Lighting ID" --> DL_System
    DPLP -- "Initializes Pipeline" --> DL_System
```

**Deferred Lighting Implementation**

The deferred rendering pipeline is initialized via the `DeferredPbrLightingPlugin` [crates/bevy_pbr/src/deferred/mod.rs:31-32](). This plugin adds systems to the `RenderApp` for preparing pipelines and executing the deferred lighting pass.

1.  **Early Prepass**: Renders opaque and alpha-masked objects to prepass textures using `early_prepass` [crates/bevy_core_pipeline/src/prepass/node.rs:45-83]().
2.  **Deferred ID Copy**: The `copy_deferred_lighting_id` system transfers material-specific lighting IDs to the depth/stencil buffer for mask-based lighting [crates/bevy_core_pipeline/src/core_3d/mod.rs:78-79]().
3.  **Lighting Pass**: The `deferred_lighting` system reads from the G-buffer to apply PBR lighting in screen space.

Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:78-93](), [crates/bevy_pbr/src/prepass/mod.rs:109-172]()

## G-Buffer Packing and Lighting IDs

The G-buffer uses specific formats and IDs to manage material properties.

-   **Lighting ID**: Defined by `DEFERRED_LIGHTING_PASS_ID_FORMAT` for the lighting ID texture, distinguishing between different lighting models [crates/bevy_core_pipeline/src/deferred/mod.rs:85]() (referenced via [crates/bevy_core_pipeline/src/core_3d/mod.rs:85]()).
-   **Default ID**: `DEFAULT_PBR_DEFERRED_LIGHTING_PASS_ID` serves as the fallback for standard materials [crates/bevy_pbr/src/pbr_material.rs:11]().
-   **Texture Format**: Deferred prepasses use `DEFERRED_PREPASS_FORMAT` [crates/bevy_core_pipeline/src/deferred/mod.rs:86]() (referenced via [crates/bevy_core_pipeline/src/core_3d/mod.rs:86]()).

Sources: [crates/bevy_core_pipeline/src/core_3d/mod.rs:78-98](), [crates/bevy_pbr/src/pbr_material.rs:11]()

## Previous Transforms and Temporal Effects

Temporal effects like Motion Blur and TAA rely on tracking the state of objects in the previous frame.

-   **Previous Global Transforms**: Systems preserve the transform from the previous frame to calculate per-pixel velocity via `update_mesh_previous_global_transforms` [crates/bevy_pbr/src/prepass/mod.rs:136]().
-   **Previous View Data**: `PreviousViewData` and `PreviousViewUniforms` handle camera projection and view matrices between frames [crates/bevy_core_pipeline/src/prepass/mod.rs:103-115]().
-   **Motion Vectors**: The `MotionVectorPrepass` component uses these previous transforms in the shader to output the delta between current and previous clip-space positions [crates/bevy_core_pipeline/src/prepass/mod.rs:73-79]().

Sources: [crates/bevy_core_pipeline/src/prepass/mod.rs:103-115](), [crates/bevy_pbr/src/prepass/mod.rs:136]()

## Screen Space Effects Integration

Prepass data is utilized by various post-processing and lighting effects:

-   **Screen Space Ambient Occlusion (SSAO)**: The `ScreenSpaceAmbientOcclusionPlugin` adds SSAO to a camera, requiring `DepthPrepass` and `NormalPrepass` [crates/bevy_pbr/src/ssao/mod.rs:43-113](). The `ScreenSpaceAmbientOcclusion` component allows configuring quality levels and parameters [crates/bevy_pbr/src/ssao/mod.rs:117-133]().
-   **Order-Independent Transparency (OIT)**: `OrderIndependentTransparencySettings` provides a solution for correct alpha blending of transparent objects, optionally utilizing `DepthPrepass` to cull transparent fragments [examples/3d/order_independent_transparency.rs:10-189]().

Sources: [crates/bevy_pbr/src/ssao/mod.rs:43-133](), [examples/3d/order_independent_transparency.rs:10-189]()

---

# Page: 2D Rendering and Sprites

# 2D Rendering and Sprites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/shaders/sprite_material.wesl
- crates/bevy_core_pipeline/Cargo.toml
- crates/bevy_core_pipeline/src/lib.rs
- crates/bevy_pbr/Cargo.toml
- crates/bevy_pbr/src/meshlet/instance_manager.rs
- crates/bevy_pbr/src/meshlet/material_pipeline_prepare.rs
- crates/bevy_sprite/Cargo.toml
- crates/bevy_sprite/src/lib.rs
- crates/bevy_sprite/src/sprite.rs
- crates/bevy_sprite/src/texture_slice/border_rect.rs
- crates/bevy_sprite/src/texture_slice/mod.rs
- crates/bevy_sprite/src/texture_slice/slicer.rs
- crates/bevy_sprite_render/src/lib.rs
- crates/bevy_sprite_render/src/mesh2d/material.rs
- crates/bevy_sprite_render/src/mesh2d/mesh.rs
- crates/bevy_sprite_render/src/render/mod.rs
- crates/bevy_sprite_render/src/sprite_mesh/functions.wesl
- crates/bevy_sprite_render/src/sprite_mesh/mod.rs
- crates/bevy_sprite_render/src/sprite_mesh/sprite_extended_material.rs
- crates/bevy_sprite_render/src/sprite_mesh/sprite_mesh_material.rs
- examples/2d/mesh2d_manual.rs
- examples/2d/sprite_sheet.rs
- examples/2d/sprite_slice.rs
- examples/2d/sprite_tile.rs
- examples/2d/texture_atlas.rs
- examples/ecs/generic_system.rs
- examples/shader/sprite_material.rs

</details>



This page documents Bevy's 2D rendering architecture, specifically focusing on the `bevy_sprite_render` and `bevy_sprite` crates. It covers render phases (`Opaque2d`, `Transparent2d`), sprite extraction, `Text2d` integration, and the batching mechanisms used for high-performance 2D rendering.

---

## Overview

Bevy's 2D rendering system utilizes a specialized version of the standard rendering pipeline. It operates within the `RenderApp` using distinct schedules for extraction and preparation. The system is designed to handle thousands of sprites and 2D meshes efficiently through batching and specialized pipelines.

The 2D rendering pipeline follows these stages:
1. **Extraction**: Data is copied from the Main World to the Render World via systems like `extract_2d_meshes` [crates/bevy_sprite_render/src/mesh2d/mesh.rs:106]().
2. **Preparation**: GPU buffers, including the `BatchedInstanceBuffer`, are initialized and populated [crates/bevy_sprite_render/src/mesh2d/mesh.rs:101](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-121]().
3. **Queueing**: Entities are assigned to `RenderPhase` items (`Opaque2d`, `Transparent2d`, `AlphaMask2d`) [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-119]().
4. **Specialization**: Pipelines are specialized based on view settings (MSAA, HDR, Tonemapping) [crates/bevy_sprite_render/src/mesh2d/mesh.rs:137-174]().
5. **Rendering**: Draw commands are executed using the specialized 2D pipelines [crates/bevy_sprite_render/src/mesh2d/mesh.rs:109-129]().

Sources: [crates/bevy_sprite_render/src/mesh2d/mesh.rs:101](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:106](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-121](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:137-174]()

---

## 2D Render Phases

The 2D rendering system categorizes objects into three primary phases based on their transparency and depth requirements, utilizing types defined in `bevy_core_pipeline::core_2d`.

| Phase | Item Type | Sorting / Binning | Usage |
|-------|-----------|-------------------|-------|
| `Opaque2d` | `BinnedPhaseItem` | Binned by pipeline/mesh [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-115]() | Fully opaque sprites and 2D meshes. |
| `AlphaMask2d` | `BinnedPhaseItem` | Binned by pipeline/mesh [crates/bevy_sprite_render/src/mesh2d/mesh.rs:116-117]() | Cutout textures (alpha-to-coverage). |
| `Transparent2d` | `SortedPhaseItem` | Sorted by Z-depth (Back-to-Front) [crates/bevy_sprite_render/src/mesh2d/mesh.rs:118-119]() | Elements with alpha blending. |

### 2D Phase Organization

```mermaid
graph TD
    subgraph "Render Phases (bevy_core_pipeline::core_2d)"
        Opaque2d["Opaque2d"]
        AlphaMask2d["AlphaMask2d"]
        Transparent2d["Transparent2d"]
    end

    subgraph "Systems & Logic"
        BinnedSystem["batch_and_prepare_binned_render_phase"]
        SortedSystem["batch_and_prepare_sorted_render_phase"]
    end

    Opaque2d --> BinnedSystem
    AlphaMask2d --> BinnedSystem
    Transparent2d --> SortedSystem
```
Sources: [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-119](), [crates/bevy_sprite_render/src/mesh2d/material.rs:14-16]()

---

## Sprite Component and Extraction

The `Sprite` component is the primary way to define 2D images. It includes properties for image handles, texture atlases, colors, flipping, and scaling modes [crates/bevy_sprite/src/sprite.rs:17-42]().

### Sprite Features
- **Image Mode**: Supports custom sizes, rect sub-regions, and texture atlases [crates/bevy_sprite/src/sprite.rs:22](), [crates/bevy_sprite/src/sprite.rs:31-37]().
- **Texture Atlases**: Integrates with `TextureAtlas` and `TextureAtlasLayout` for sprite sheet rendering [crates/bevy_sprite/src/sprite.rs:22](), [crates/bevy_sprite/src/lib.rs:68-70]().
- **Anchors**: Controls the origin of the sprite (e.g., Center, TopLeft) [crates/bevy_sprite/src/sprite.rs:15](), [crates/bevy_sprite/src/sprite.rs:115]().

### Sprite Pipeline Specialization
Pipeline specialization maps view settings and material requirements to cached pipeline IDs using key structs like `Mesh2dPipelineKey` [crates/bevy_sprite_render/src/mesh2d/mesh.rs:135-157]().

```mermaid
classDiagram
    class Mesh2dPipeline {
        +BindGroupLayout view_layout
        +BindGroupLayout material_layout
        +Handle~Shader~ shader
    }
    class Mesh2dPipelineKey {
        +u32 TONEMAP_IN_SHADER
        +u32 DEBAND_DITHER
        +from_msaa_samples(u32)
        +from_target_format(TextureFormat)
    }
    Mesh2dPipeline ..> Mesh2dPipelineKey : specialized by
```
Sources: [crates/bevy_sprite/src/sprite.rs:15-42](), [crates/bevy_sprite/src/lib.rs:68-70](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:135-174]()

---

## Mesh2d and Material2d

The `Mesh2d` system allows rendering arbitrary 2D geometry with custom shaders via the `Material2d` trait [crates/bevy_sprite_render/src/mesh2d/material.rs:148-180]().

### Material2d Trait
Implementing `Material2d` allows developers to define custom vertex and fragment shaders, alpha modes, and pipeline specialization logic [crates/bevy_sprite_render/src/mesh2d/material.rs:148-180]().

### 2D Mesh Pipeline Architecture

```mermaid
graph TB
    subgraph "Main World (bevy_sprite)"
        M2DComp["Mesh2d"]
        Mat2DComp["MeshMaterial2d"]
    end

    subgraph "Render App (Extraction)"
        ExtractSystem["extract_2d_meshes"]
    end

    subgraph "Render App (Preparation)"
        PrepareSystem["prepare_mesh2d_bind_group"]
        QueueSystem["batch_and_prepare_binned_render_phase"]
    end

    M2DComp --> ExtractSystem
    Mat2DComp --> ExtractSystem
    ExtractSystem --> PrepareSystem
    PrepareSystem --> QueueSystem
```
Sources: [crates/bevy_sprite_render/src/mesh2d/material.rs:148-180](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:106](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-122]()

---

## SpriteMesh System

The `SpriteMesh` component provides a hybrid approach, using the `Material2d` infrastructure to render sprites as meshes.

### SpriteMesh Implementation
- **Mesh Generation**: The `add_mesh` system automatically inserts a `Mesh2d` quad for every entity with a `Sprite` component [crates/bevy_sprite_render/src/sprite_mesh/mod.rs:61-79]().
- **Material Management**: The `add_material` system manages a `SpriteMaterialCache` to reuse material instances based on sprite properties [crates/bevy_sprite_render/src/sprite_mesh/mod.rs:176-202]().
- **Shader Library**: Loads essential 2D shader libraries like `bindings.wesl`, `functions.wesl`, and `types.wesl` [crates/bevy_sprite_render/src/sprite_mesh/mod.rs:41-43]().

Sources: [crates/bevy_sprite_render/src/sprite_mesh/mod.rs:41-79](), [crates/bevy_sprite_render/src/sprite_mesh/mod.rs:176-202]()

---

## Text2d Integration

Text2d rendering is implemented by converting text glyphs into specialized 2D geometry during layout and rendering phases.

### Text2d Components
- `Text2d`: The primary component for 2D text [crates/bevy_sprite/src/lib.rs:30]().
- `Text2dReader` / `Text2dWriter`: Used for manipulating text content in systems [crates/bevy_sprite/src/lib.rs:30]().

### Text2d Layout Update
The `update_text2d_layout` system calculates the layout of `Text2d` components during `PostUpdate` [crates/bevy_sprite/src/lib.rs:79-88](). Bounds are calculated in `calculate_bounds_text2d` and inserted as `Aabb` components [crates/bevy_sprite/src/lib.rs:90-95]().

Sources: [crates/bevy_sprite/src/lib.rs:30](), [crates/bevy_sprite/src/lib.rs:79-95]()

---

## Bounds Calculation and Frustum Culling

Bevy automatically calculates Axis-Aligned Bounding Boxes (`Aabb`) for 2D entities to enable frustum culling.

### `calculate_bounds_2d`
This system runs in `PostUpdate` within `VisibilitySystems::CalculateBounds` [crates/bevy_sprite/src/lib.rs:107]().
- **Meshes**: Uses the mesh's inherent AABB from `Mesh2d` handles [crates/bevy_sprite/src/lib.rs:148-154]().
- **Sprites**: Computes size based on `custom_size`, `rect`, or underlying `Image` dimensions [crates/bevy_sprite/src/lib.rs:166-178]().
- **Anchors**: Adjusts the `Aabb` center based on the `Anchor` component [crates/bevy_sprite/src/lib.rs:185-190]().

Sources: [crates/bevy_sprite/src/lib.rs:107-203]()

---

## Sprite Batching & GPU Buffers

Bevy's 2D rendering leverages batching to reduce draw calls and improve performance via `bevy_sprite_render`.

### BatchedInstanceBuffer
The `BatchedInstanceBuffer` stores instance data for multiple sprites or 2D meshes [crates/bevy_sprite_render/src/mesh2d/mesh.rs:46-48]().
- **Initialization**: `init_batched_instance_buffer` sets up the buffer [crates/bevy_sprite_render/src/mesh2d/mesh.rs:101]().
- **Population**: `batch_and_prepare_binned_render_phase` and `batch_and_prepare_sorted_render_phase` collect instance data [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-120]().
- **Writing**: `write_batched_instance_buffer` uploads instance data to the GPU [crates/bevy_sprite_render/src/mesh2d/mesh.rs:121-122]().

### Batching Data Flow

```mermaid
graph TD
    MainEntities["Main World Entities"] --> ExtractFn["extract_2d_meshes"]
    ExtractFn --> RenderInstances["Render App Instances"]
    RenderInstances --> PreparePhase["batch_and_prepare_binned_render_phase"]
    PreparePhase --> CPUBuffer["BatchedInstanceBuffer CPU"]
    CPUBuffer --> WriteBuffer["write_batched_instance_buffer"]
    WriteBuffer --> GPUBuffer["GPU Storage Buffer"]
    GPUBuffer --> RenderPass["TrackedRenderPass Draw"]
```
Sources: [crates/bevy_sprite_render/src/mesh2d/mesh.rs:46-48](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:101](), [crates/bevy_sprite_render/src/mesh2d/mesh.rs:114-128]()

---

# Page: View Targets and Post-Processing

# View Targets and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_anti_alias/src/contrast_adaptive_sharpening/mod.rs
- crates/bevy_anti_alias/src/contrast_adaptive_sharpening/node.rs
- crates/bevy_anti_alias/src/fxaa/mod.rs
- crates/bevy_anti_alias/src/fxaa/node.rs
- crates/bevy_anti_alias/src/smaa/mod.rs
- crates/bevy_anti_alias/src/taa/mod.rs
- crates/bevy_core_pipeline/src/core_2d/main_opaque_pass_2d_node.rs
- crates/bevy_core_pipeline/src/core_2d/main_transparent_pass_2d_node.rs
- crates/bevy_core_pipeline/src/core_3d/main_opaque_pass_3d_node.rs
- crates/bevy_core_pipeline/src/core_3d/main_transparent_pass_3d_node.rs
- crates/bevy_core_pipeline/src/deferred/node.rs
- crates/bevy_core_pipeline/src/mip_generation/downsample.wesl
- crates/bevy_core_pipeline/src/mip_generation/mod.rs
- crates/bevy_core_pipeline/src/oit/resolve/node.rs
- crates/bevy_core_pipeline/src/prepass/background_motion_vectors.rs
- crates/bevy_core_pipeline/src/prepass/node.rs
- crates/bevy_core_pipeline/src/tonemapping/mod.rs
- crates/bevy_core_pipeline/src/tonemapping/node.rs
- crates/bevy_core_pipeline/src/upscaling/mod.rs
- crates/bevy_core_pipeline/src/upscaling/node.rs
- crates/bevy_pbr/src/light_probe/generate.rs
- crates/bevy_pbr/src/meshlet/material_shade_nodes.rs
- crates/bevy_post_process/src/auto_exposure/mod.rs
- crates/bevy_post_process/src/bloom/mod.rs
- crates/bevy_post_process/src/dof/dof.wesl
- crates/bevy_post_process/src/dof/mod.rs
- crates/bevy_post_process/src/motion_blur/mod.rs
- examples/2d/mesh2d_alpha_mode.rs

</details>



## Purpose and Scope

This document describes Bevy's post-processing infrastructure centered around the `ViewTarget` component and its double-buffering mechanism. `ViewTarget` manages a pair of textures that enable post-processing effects to read from one texture while writing to another, providing the foundation for color grading, tonemapping, bloom, and other screen-space effects. This page covers the `ViewTarget` double-buffering system, the post-process write pattern, and integrated post-processing effects including tonemapping, bloom, depth of field, and anti-aliasing techniques.

Sources: [crates/bevy_core_pipeline/src/tonemapping/mod.rs:19-24](), [crates/bevy_core_pipeline/src/upscaling/mod.rs:8-10]()

## System Overview

The post-processing infrastructure is built on the `ViewTarget` component, which manages double-buffered textures and output attachments for each camera view. The `ViewTarget` enables a ping-pong rendering pattern where effects read from the current main texture and write to the alternate texture, then swap them for the next effect. This architecture supports chaining multiple post-processing passes without requiring intermediate texture allocations.

### ViewTarget Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        [CameraEntity] --> ["TonemappingPass"]
        [CameraEntity] --> ["BloomPass"]
        [CameraEntity] --> ["UpscalingPass"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        [ExtractedView] --> [ViewTarget]
        [ViewTarget] --> [tonemapping]
        [ViewTarget] --> [upscaling]
        [TonemappingPipeline] --> [tonemapping]
        [BlitPipeline] --> [upscaling]
    end

    [CameraEntity] --> [ExtractedView]
    [ExtractedView] --> [ViewTarget]
    [tonemapping] --> C1[crates/bevy_core_pipeline/src/tonemapping/node.rs]
    [upscaling] --> C2[crates/bevy_core_pipeline/src/upscaling/node.rs]
```
Sources: [crates/bevy_core_pipeline/src/tonemapping/mod.rs:19-24](), [crates/bevy_core_pipeline/src/upscaling/mod.rs:5-10](), [crates/bevy_core_pipeline/src/tonemapping/node.rs:27-43](), [crates/bevy_core_pipeline/src/upscaling/node.rs:17-28]()

## ViewTarget Component

The `ViewTarget` component is the core data structure for post-processing, managing textures and attachments for a camera view. It is typically prepared during the `RenderSystems::Prepare` phase.

| Field | Type | Description |
|-------|------|-------------|
| `main_textures` | `MainTargetTextures` | Contains the double-buffered `ColorAttachment` pair (a and b). |
| `main_texture_format` | `TextureFormat` | Format of main textures (HDR or swap chain format). |
| `main_texture` | `Arc<AtomicUsize>` | Shared atomic flag (0=a active, 1=b active) for double-buffering. |
| `out_texture` | `OutputColorAttachment` | Final output attachment (window surface or render target). |

Sources: [crates/bevy_core_pipeline/src/tonemapping/node.rs:46-48](), [crates/bevy_core_pipeline/src/upscaling/node.rs:47-48]()

## Post-Process Write Pattern

The post-process write pattern is the standard mechanism for implementing screen-space effects. It uses the `post_process_write()` method to obtain source and destination textures, atomically swaps the active texture, and provides a `PostProcessWrite` struct.

### Post-Process Write Execution and Code Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [PostProcessEffect] --> [WriteSourceToDestination]
    end

    subgraph "CodeEntitySpace"
        [ViewTarget_post_process_write] --> [PostProcessWrite]
        [PostProcessWrite] --> [source_TextureView]
        [PostProcessWrite] --> [destination_TextureView]
    end

    [WriteSourceToDestination] --> [ViewTarget_post_process_write]
```
Sources: [crates/bevy_core_pipeline/src/tonemapping/node.rs:61-63](), [crates/bevy_core_pipeline/src/upscaling/node.rs:47-48]()

**Critical Requirement**: Effects must write to the destination. Failing to copy or transform source to destination will cause the frame's image data to be lost, as the active texture pointer has already been swapped via the atomic swap.

Sources: [crates/bevy_core_pipeline/src/tonemapping/node.rs:61-63]()

## Tonemapping and Color Grading

Tonemapping converts linear HDR stimulus into a perceptually uniform image. Bevy supports several tonemapping operators via the `Tonemapping` component. The `TonemappingPlugin` handles the specialization of tonemapping pipelines, including 3D LUT (Look Up Table) management for AgX and TonyMcMapface.

### Tonemapping Operators

- **TonyMcMapface**: Neutral, intentional Bezold–Brücke shift. Uses a 3D LUT. [crates/bevy_core_pipeline/src/tonemapping/mod.rs:67-69]()
- **AgX**: By Troy Sobotka. Very neutral, little hue shifting. Requires `tonemapping_luts` feature. [crates/bevy_core_pipeline/src/tonemapping/mod.rs:63-66]()
- **AcesFitted**: High contrast, dramatic hue shifting.
- **Reinhard / ReinhardLuminance**: Classic luminance-based mapping.
- **SomewhatBoringDisplayTransform**: A compromise transform by Tomasz Stachowiak that preserves hues better than Reinhard.
- **BlenderFilmic**: Default Filmic Display Transform from Blender. [crates/bevy_core_pipeline/src/tonemapping/mod.rs:60-62]()

### Color Grading and LUTs
Bevy uses 3D textures for complex tonemapping operators. The `TonemappingLuts` resource stores handles to these textures, which are extracted to the `RenderApp`.
Sources: [crates/bevy_core_pipeline/src/tonemapping/mod.rs:37-43](), [crates/bevy_core_pipeline/src/tonemapping/mod.rs:53-87]()

The `check_tonemapping_none` system warns users if `Tonemapping::None` is used with `DebandDither::Enabled` or a non-default `ColorGrading`, as these effects require tonemapping to be active. [crates/bevy_core_pipeline/src/tonemapping/mod.rs:116-151]()

### Tonemapping Pipeline Specialization
The `TonemappingPipeline` resource manages the render pipeline for tonemapping. It specializes pipelines based on `TonemappingPipelineKey`, which includes the target format, deband dither setting, tonemapping operator, and flags indicating color grading adjustments.
Sources: [crates/bevy_core_pipeline/src/tonemapping/mod.rs:153-159](), [crates/bevy_core_pipeline/src/tonemapping/mod.rs:181-187]()

The `tonemapping` system in the render graph performs the actual tonemapping pass. It retrieves the source and destination textures from `ViewTarget::post_process_write()`, binds the necessary resources (view uniforms, source texture, sampler, LUTs), and draws a fullscreen quad.
Sources: [crates/bevy_core_pipeline/src/tonemapping/node.rs:27-43](), [crates/bevy_core_pipeline/src/tonemapping/node.rs:80-90](), [crates/bevy_core_pipeline/src/tonemapping/node.rs:105-132]()

Sources: [crates/bevy_core_pipeline/src/tonemapping/mod.rs:37-187](), [crates/bevy_core_pipeline/src/tonemapping/node.rs:27-135]()

## Anti-Aliasing (bevy_anti_alias)

Bevy provides multiple anti-aliasing techniques, ranging from spatial to temporal.

### Temporal Anti-Aliasing (TAA)
TAA blends the current frame with past frames using motion vectors to reduce aliasing.
- **Requirements**: Requires `Msaa::Off`, `DepthPrepass`, and `MotionVectorPrepass`. [crates/bevy_anti_alias/src/taa/mod.rs:114-114](), [crates/bevy_anti_alias/src/taa/mod.rs:153-156]()
- **Mechanism**: Uses temporal jitter to sample sub-pixel offsets and jitter the projection matrix.
- **Plugin**: `TemporalAntiAliasPlugin` initializes the TAA pipeline, extracts settings, prepares jitter, pipelines, and history textures. [crates/bevy_anti_alias/src/taa/mod.rs:48-76]()

### FXAA, SMAA, and CAS
- **FXAA**: Fast Approximate Anti-Aliasing. Implemented in `bevy_anti_alias::fxaa`.
- **SMAA**: Subpixel Morphological Anti-Aliasing. Implemented in `bevy_anti_alias::smaa`.
- **CAS**: Contrast Adaptive Sharpening, a sharpening filter that enhances detail. Implemented in `bevy_anti_alias::contrast_adaptive_sharpening`.

Sources: [crates/bevy_anti_alias/src/taa/mod.rs:44-76]()

## Integrated Effects (bevy_post_process)

High-level effects utilizing the `ViewTarget` infrastructure.

- **Bloom**: Creates a "glow" effect via downsampling and upsampling bright areas. The `Bloom` component can be added to a camera. [crates/bevy_post_process/src/dof/mod.rs:62-62]()
- **Motion Blur**: Blurs fast-moving objects using motion vectors from the prepass.
- **Depth of Field (DoF)**: Simulates camera lens focus, blurring objects outside the focal plane. The `DepthOfField` component controls this. [crates/bevy_post_process/src/dof/mod.rs:72-145]()
- **Auto Exposure**: Dynamically adjusts exposure based on average luminance.

Sources: [crates/bevy_post_process/src/dof/mod.rs:1-66]()

## Final Blit and Upscaling

After all post-processing passes are complete, the final image in the `ViewTarget`'s main texture must be blitted to the output target (e.g., the window surface). The `UpscalingPlugin` manages this final transition.

### Upscaling and Blit Process
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [PrepareUpscalingPipelines] --> [ExecuteUpscalingNode]
    end

    subgraph "CodeEntitySpace"
        [prepare_view_upscaling_pipelines] --> [BlitPipelineKey]
        [BlitPipelineKey] --> [SpecializedRenderPipelines_BlitPipeline]
        [upscaling] --> [RenderPass]
        [RenderPass] --> [ViewTarget_out_texture_color_attachment]
    end

    [PrepareUpscalingPipelines] --> [prepare_view_upscaling_pipelines]
    [ExecuteUpscalingNode] --> [upscaling]
```
Sources: [crates/bevy_core_pipeline/src/upscaling/mod.rs:16-35](), [crates/bevy_core_pipeline/src/upscaling/mod.rs:50-110](), [crates/bevy_core_pipeline/src/upscaling/node.rs:17-105]()

The `UpscalingPlugin` adds the `prepare_view_upscaling_pipelines` system to the `RenderSystems::Prepare` set, which specializes the `BlitPipeline` for each view based on its output format and blend state. [crates/bevy_core_pipeline/src/upscaling/mod.rs:21-31](), [crates/bevy_core_pipeline/src/upscaling/mod.rs:50-110]()

The `upscaling` system then performs the final blit. It retrieves the processed image from `ViewTarget::main_texture_view()`, creates a bind group, and draws a fullscreen quad to the `ViewTarget::out_texture_color_attachment()`. This system handles different output modes, including alpha blending for multiple cameras rendering to the same target via `CameraOutputMode`.
Sources: [crates/bevy_core_pipeline/src/upscaling/node.rs:17-28](), [crates/bevy_core_pipeline/src/upscaling/node.rs:47-60](), [crates/bevy_core_pipeline/src/upscaling/node.rs:62-74](), [crates/bevy_core_pipeline/src/upscaling/node.rs:88-102]()

Sources: [crates/bevy_core_pipeline/src/upscaling/mod.rs:16-110](), [crates/bevy_core_pipeline/src/upscaling/node.rs:1-105]()

---

# Page: Raytraced Lighting (bevy_solari)

# Raytraced Lighting (bevy_solari)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/mesh_raytracing_flags.md
- crates/bevy_pbr/src/atmosphere/functions.wesl
- crates/bevy_pbr/src/atmosphere/multiscattering_lut.wesl
- crates/bevy_pbr/src/render/pbr_lighting.wesl
- crates/bevy_pbr/src/volumetric_fog/volumetric_fog.wesl
- crates/bevy_render/src/render_resource/sparse_buffer_vec.rs
- crates/bevy_solari/src/lib.rs
- crates/bevy_solari/src/pathtracer/mod.rs
- crates/bevy_solari/src/pathtracer/pathtracer.wesl
- crates/bevy_solari/src/realtime/atmosphere.wesl
- crates/bevy_solari/src/realtime/bindings.wesl
- crates/bevy_solari/src/realtime/gbuffer_utils.wesl
- crates/bevy_solari/src/realtime/initial_path.wesl
- crates/bevy_solari/src/realtime/mod.rs
- crates/bevy_solari/src/realtime/node.rs
- crates/bevy_solari/src/realtime/prepare.rs
- crates/bevy_solari/src/realtime/resolve_dlss_rr_textures.wesl
- crates/bevy_solari/src/realtime/restir.wesl
- crates/bevy_solari/src/realtime/world_cache_compact.wesl
- crates/bevy_solari/src/realtime/world_cache_update.wesl
- crates/bevy_solari/src/scene/binder/allocator.rs
- crates/bevy_solari/src/scene/binder/assets.rs
- crates/bevy_solari/src/scene/binder/bind_group.rs
- crates/bevy_solari/src/scene/binder/instances.rs
- crates/bevy_solari/src/scene/binder/lights.rs
- crates/bevy_solari/src/scene/binder/mod.rs
- crates/bevy_solari/src/scene/binder/tlas.rs
- crates/bevy_solari/src/scene/bindings.wesl
- crates/bevy_solari/src/scene/blas.rs
- crates/bevy_solari/src/scene/brdf.wesl
- crates/bevy_solari/src/scene/extract.rs
- crates/bevy_solari/src/scene/mod.rs
- crates/bevy_solari/src/scene/sampling.wesl
- crates/bevy_solari/src/scene/types.rs
- examples/3d/solari.rs
- examples/3d/solari_reflections.rs
- examples/large_scenes/zero_day/src/main.rs

</details>



`bevy_solari` is an experimental crate providing high-performance, real-time raytraced direct and indirect lighting for Bevy. It implements modern stochastic resampling algorithms to achieve noise-free results with a low ray count, intended as a replacement for traditional shadow maps and screen-space effects.

## Overview and Purpose

The primary goal of `bevy_solari` is to provide a unified lighting solution that handles both Direct Illumination (DI) and Global Illumination (GI) using hardware-accelerated raytracing. It leverages the **ReSTIR** (Reservoir-based Spatiotemporal Importance Resampling) family of algorithms to efficiently sample complex lighting environments.

Key features include:
*   **ReSTIR DI/GI**: Efficient direct and multi-bounce indirect lighting via temporal and spatial resampling [crates/bevy_solari/src/realtime/mod.rs:114-125]().
*   **World Cache**: A persistent spatial hash-map used to cache and filter radiance across the scene, accelerating GI convergence [crates/bevy_solari/src/realtime/mod.rs:159-172]().
*   **DLSS Ray Reconstruction**: Support for NVIDIA's DLSS RR to denoise raytraced signals and upscale resolution [crates/bevy_solari/src/realtime/node.rs:6-10](), [crates/bevy_solari/src/realtime/node.rs:93-104]().
*   **BLAS/TLAS Management**: Automatic building of Bottom-Level and Top-Level Acceleration Structures for scene geometry [crates/bevy_solari/src/scene/mod.rs:39-72](), [crates/bevy_solari/src/scene/blas.rs:28-28]().
*   **Pathtracer**: A reference ground-truth pathtracer for validation and high-quality offline rendering [examples/3d/solari.rs:14-17]().

Sources: [crates/bevy_solari/src/realtime/mod.rs:114-125](), [crates/bevy_solari/src/realtime/node.rs:6-10](), [crates/bevy_solari/src/realtime/node.rs:93-104](), [crates/bevy_solari/src/realtime/mod.rs:159-172](), [crates/bevy_solari/src/scene/mod.rs:39-72](), [crates/bevy_solari/src/scene/blas.rs:28-28](), [examples/3d/solari.rs:14-17]().

---

## Architectural Data Flow

Solari operates within the `RenderApp`, extracting data from the main world and executing a series of compute passes before the main opaque rendering phase.

Title: Solari Render Pipeline Integration
```mermaid
graph TD
    subgraph MainApp["Main App"]
        A["Camera3d + SolariLighting"] --> B["ExtractSchedule"]
    end

    subgraph RenderApp["Render App (Core3d Schedule)"]
        B --> C["extract_solari_lighting (ExtractSchedule)"]
        C --> D["prepare_solari_lighting_resources (RenderSystems::PrepareResources)"]
        D --> E["solari_lighting (Core3dSystems::MainPass)"]
        E --> F["main_opaque_pass_3d (Raster)"]
    end

    subgraph SolariCompute["Solari Compute Pipeline (solari_lighting)"]
        E --> E0["decay_world_cache_pipeline"]
        E0 --> E1["compact_world_cache_single_block_pipeline"]
        E1 --> E2["compact_world_cache_blocks_pipeline"]
        E2 --> E3["compact_world_cache_write_active_cells_pipeline"]
        E3 --> E4["presample_light_tiles_pipeline"]
        E4 --> E5["initial_and_temporal_pipeline (ReSTIR) / initial_and_shade_pipeline (No ReSTIR)"]
        E5 --> E6["spatial_and_shade_pipeline (ReSTIR only)"]
        E6 --> E7["sample_di_for_world_cache_pipeline"]
        E7 --> E8["sample_gi_for_world_cache_pipeline"]
        E8 --> E9["blend_new_world_cache_samples_pipeline"]
    end
```
Sources: [crates/bevy_solari/src/realtime/mod.rs:89-110](), [crates/bevy_solari/src/realtime/node.rs:106-172]().

---

## Key Components and Resources

### `SolariLighting`
A component attached to a `Camera3d` entity to enable raytracing for that view [crates/bevy_solari/src/realtime/mod.rs:113-119](). It requires specific texture usages (`STORAGE_BINDING`) and `Msaa::Off` [examples/3d/solari.rs:155-157]().
*   `restir`: Boolean to enable/disable ReSTIR [crates/bevy_solari/src/realtime/mod.rs:130-134]().
*   `confidence_weight_cap`: Limits temporal history length [crates/bevy_solari/src/realtime/mod.rs:136-143]().
*   `primary_di_samples`: Number of DI samples for primary hits [crates/bevy_solari/src/realtime/mod.rs:144-150]().
*   `world_cache_position_base_cell_size`: Controls spatial resolution of GI [crates/bevy_solari/src/realtime/prepare.rs:91]().

### `SolariLightingPipelines`
A `Resource` holding `CachedComputePipelineId`s for all the compute shaders used in the Solari lighting process [crates/bevy_solari/src/realtime/node.rs:42-66](). This includes pipelines for world cache management, ReSTIR (initial, temporal, spatial, shade), and non-ReSTIR paths.

### `SolariLightingResources`
A render-world component that manages GPU buffers and textures for the ReSTIR reservoirs and the World Cache [crates/bevy_solari/src/realtime/prepare.rs:113-123]().
*   `reservoirs`: An `Option<SolariReservoirBuffers>` containing `a` and `b` buffers for ReSTIR candidate samples [crates/bevy_solari/src/realtime/prepare.rs:119-128]().
*   `world_cache`: Buffer storing accumulated lighting in the spatial hash-map [crates/bevy_solari/src/realtime/prepare.rs:120]().
*   `light_tile_samples`: Pre-sampled light candidates for efficient lookup [crates/bevy_solari/src/realtime/prepare.rs:117]().

Sources: [crates/bevy_solari/src/realtime/mod.rs:113-176](), [crates/bevy_solari/src/realtime/prepare.rs:91](), [crates/bevy_solari/src/realtime/prepare.rs:113-128](), [crates/bevy_solari/src/realtime/node.rs:42-66](), [examples/3d/solari.rs:155-157]().

---

## World Cache Management

The World Cache is a spatial hash-map used to store radiance at surface points, allowing for efficient multi-bounce GI.

*   **LOD Transition**: Cell size scales dynamically based on distance to the camera (`world_cache_position_lod_scale`) [crates/bevy_solari/src/realtime/prepare.rs:75-92]().
*   **Stochastic Update**: The system uses a `world_cache_cell_updates_soft_target` to limit the number of cells updated per frame, maintaining a stable frame rate [crates/bevy_solari/src/realtime/prepare.rs:73-90]().
*   **Buffer Layout**: The `WORLD_CACHE_SIZE` is currently fixed at $2^{20}$ entries [crates/bevy_solari/src/realtime/prepare.rs:45-46](). The buffer layout includes per-cell fields (84 bytes), a block array `b`, and an `active_cells_count` [crates/bevy_solari/src/realtime/prepare.rs:47-56](). The total buffer size is `WORLD_CACHE_BUFFER_SIZE` [crates/bevy_solari/src/realtime/prepare.rs:55-56]().

Sources: [crates/bevy_solari/src/realtime/prepare.rs:45-92]().

---

## Shader Entity Mapping

The following diagram maps high-level rendering concepts to the specific code entities and pipelines used in the Solari compute shaders.

Title: Solari Code Entity Map
```mermaid
graph LR
    subgraph RenderResources["Render Resources (prepare.rs)"]
        R1["SolariLightingResources (Component)"] -->|Contains| B1["reservoirs (Option<SolariReservoirBuffers>)"]
        R1 -->|Contains| B2["world_cache (Buffer)"]
        R1 -->|Contains| B3["light_tile_samples (Buffer)"]
    end

    subgraph Pipelines["Pipelines (node.rs)"]
        P1["SolariLightingPipelines (Resource)"] -->|Executes| E1["restir.initial_and_temporal (CachedComputePipelineId)"]
        P1 -->|Executes| E2["restir.spatial_and_shade (CachedComputePipelineId)"]
        P1 -->|Executes| E3["sample_gi_for_world_cache_pipeline (CachedComputePipelineId)"]
        P1 -->|Executes| E4["no_restir.initial_and_shade (CachedComputePipelineId)"]
    end

    subgraph SceneBindings["Scene Bindings (binder/mod.rs)"]
        S1["RaytracingSceneBindings (Resource)"] -->|Provides| T1["tlas (acceleration_structure)"]
        S1 -->|Provides| M1["materials (array<Material>)"]
        S1 -->|Provides| L1["light_sources (array<LightSource>)"]
    end

    E1 -.->|Reads/Writes| B1
    E2 -.->|Reads/Writes| B1
    E3 -.->|Reads/Writes| B2
    E4 -.->|Reads| B3
    E1 -.->|Traces against| T1
    E2 -.->|Traces against| T1
    E3 -.->|Traces against| T1
    E4 -.->|Traces against| T1
    E1 -.->|Uses| M1
    E2 -.->|Uses| M1
    E3 -.->|Uses| M1
    E4 -.->|Uses| M1
    E1 -.->|Samples| L1
    E2 -.->|Samples| L1
    E3 -.->|Samples| L1
    E4 -.->|Samples| L1

    subgraph ShaderFiles["Shader Files"]
        SF1["restir.wesl"] -->|Implements| E1
        SF1 -->|Implements| E2
        SF2["no_restir.wesl"] -->|Implements| E4
        SF3["world_cache_update.wesl"] -->|Implements| E3
        SF4["initial_path.wesl"] -->|Called by| SF1
        SF4 -->|Called by| SF2
        SF5["bindings.wesl"] -->|Defines structs for| B1
        SF5 -->|Defines structs for| B2
        SF5 -->|Defines structs for| B3
    end
```
Sources: [crates/bevy_solari/src/realtime/node.rs:42-66](), [crates/bevy_solari/src/realtime/prepare.rs:113-128](), [crates/bevy_solari/src/scene/binder/mod.rs:51-62](), [crates/bevy_solari/src/realtime/restir.wesl:19-74](), [crates/bevy_solari/src/realtime/initial_path.wesl:79-116](), [crates/bevy_solari/src/scene/bindings.wesl:68-71](), [crates/bevy_solari/src/scene/bindings.wesl:124-144]().

---

## Scene Bindings and Raytracing

The raytracing backend manages the transition from ECS entities to GPU-accessible acceleration structures and buffers.

### `RaytracingScenePlugin`
This plugin is responsible for setting up the necessary resources and systems for raytracing scene management. It loads shader libraries, configures `MeshAllocatorSettings` for BLAS input, and initializes GPU resources like `BlasManager` and `RaytracingSceneBindings` [crates/bevy_solari/src/scene/mod.rs:39-72](). It adds systems to the `ExtractSchedule` for extracting scene data and to the `Render` schedule for preparing BLAS, TLAS, and bind groups [crates/bevy_solari/src/scene/mod.rs:73-100]().

### `RaytracingSceneBindings`
This resource holds the `BindGroup` containing the TLAS and scene-wide buffers [crates/bevy_solari/src/scene/binder/mod.rs:51-62]().
*   **TLAS Building**: The `prepare_raytracing_scene_resources` system iterates over `RaytracingMesh3d` components to build the Top-Level Acceleration Structure [crates/bevy_solari/src/scene/binder/mod.rs:136-163](). The actual TLAS build command is issued by `build_raytracing_tlas` in the `RenderGraph` [crates/bevy_solari/src/scene/mod.rs:101-109]().
*   **Materials**: `StandardMaterial` data is extracted and packed into `GpuMaterial` structs for the GPU [crates/bevy_solari/src/scene/binder/assets.rs:33-51]().
*   **Lights**: Light entities are collected and mapped to `LightSource` entries [crates/bevy_solari/src/scene/bindings.wesl:68-71]().

### BLAS Management
The `BlasManager` handles the lifecycle of Bottom-Level Acceleration Structures for individual meshes [crates/bevy_solari/src/scene/blas.rs:28-28](). It ensures that `MeshAllocator` buffers are created with `BLAS_INPUT` and `STORAGE` flags [crates/bevy_solari/src/scene/mod.rs:61-66](). `prepare_raytracing_blas` and `compact_raytracing_blas` systems manage the BLAS lifecycle [crates/bevy_solari/src/scene/mod.rs:87-96]().

Sources: [crates/bevy_solari/src/scene/mod.rs:39-109](), [crates/bevy_solari/src/scene/binder/mod.rs:51-62](), [crates/bevy_solari/src/scene/binder/mod.rs:136-163](), [crates/bevy_solari/src/scene/binder/assets.rs:33-51](), [crates/bevy_solari/src/scene/bindings.wesl:68-71](), [crates/bevy_solari/src/scene/blas.rs:28-28]().

---

## Pathtracer (Validation)

The `Pathtracer` component provides a ground-truth reference path tracer for validating the real-time ReSTIR implementation [examples/3d/solari.rs:33-37]().

*   **Validation**: It can be toggled via command-line arguments and replaces `SolariLighting` on the camera [examples/3d/solari.rs:33-37](), [examples/3d/solari.rs:67-69](), [examples/3d/solari.rs:160-164]().
*   **Integration**: Uses the same `RaytracingSceneBindings` infrastructure as the real-time pipeline to access scene geometry and materials [crates/bevy_solari/src/scene/binder/mod.rs:51-62]().

Sources: [examples/3d/solari.rs:33-37](), [examples/3d/solari.rs:67-69](), [examples/3d/solari.rs:160-164](), [crates/bevy_solari/src/scene/binder/mod.rs:51-62]().

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_ui/src/geometry.rs
- crates/bevy_ui/src/layout/convert.rs
- crates/bevy_ui/src/layout/layout_tree.rs
- crates/bevy_ui/src/layout/mod.rs
- crates/bevy_ui/src/lib.rs
- crates/bevy_ui/src/measurement.rs
- crates/bevy_ui/src/picking_backend.rs
- crates/bevy_ui/src/ui_node.rs
- crates/bevy_ui/src/ui_transform.rs
- crates/bevy_ui/src/update.rs
- crates/bevy_ui/src/widget/image.rs
- examples/ui/layout/fixed_node.rs

</details>



## Purpose and Scope

The User Interface System provides layout computation, interaction handling, and rendering integration for 2D UI elements in Bevy. It uses the **Taffy** layout engine to implement CSS Flexbox and Grid layout algorithms, manages user interactions (hover, click), and integrates with the rendering pipeline to draw UI nodes.

As a parent page, this section offers a high-level architectural overview of Bevy's UI system. For deep technical details, refer to the child pages:
- [UI Components and Layout](#6.1) — Document Node, ComputedNode, UiSurface/Taffy, Val, layout computation, clipping.
- [UI Interaction and Focus](#6.2) — Explain hover/press states, hit testing, FocusPolicy, input focus navigation, scroll areas.
- [UI Rendering Pipeline](#6.3) — Document UI extraction, clipping, UiStack z-ordering, gradients, shadows, debug overlay, a11y.
- [UI Widgets and Feathers](#6.4) — Document bevy_ui_widgets primitives and bevy_feathers styled widget library with theming, number inputs.

**Sources:** [crates/bevy_ui/src/lib.rs:8-12]()

---

## Architecture Overview

The UI system operates primarily in the `PreUpdate` schedule for input handling and `PostUpdate` for layout computation [crates/bevy_ui/src/lib.rs:150-191](). The layout subsystem maps Bevy ECS entities to nodes inside the Taffy tree.

### System Data Flow

```mermaid
graph TB
    subgraph "ECS Components (Natural Language Space)"
        Node["Node<br/>Layout properties"]
        ComputedNode["ComputedNode<br/>Computed results"]
        TargetCam["ComputedUiTargetCamera<br/>Camera association"]
    end
    
    subgraph "Core Resources (Code Entity Space)"
        UiStack["UiStack<br/>Z-ordered node list"]
        UiScale["UiScale<br/>Global scale multiplier"]
        UiRoots["UiRoots<br/>Root nodes tracking"]
    end
    
    subgraph "Layout Engine"
        Taffy["TaffyTree<br/>External engine"]
        LayoutContext["LayoutContext<br/>Scale + physical size"]
    end
    
    subgraph "System Execution (PostUpdate)"
        PropagateCamera["propagate_ui_target_cameras"]
        Layout["update_computed_nodes"]
        Stack["ui_stack_system"]
        Clipping["update_clipping_system"]
    end
    
    Node --> Layout
    Layout --> Taffy
    LayoutContext --> Taffy
    
    PropagateCamera --> Layout
    Layout --> ComputedNode
    Layout --> Stack
    Stack --> UiStack
    
    UiStack --> ui_picking["ui_picking (PreUpdate / PickingSystems::Backend)"]
```

**Diagram: UI System Architecture**

**Sources:** [crates/bevy_ui/src/lib.rs:95-191](), [crates/bevy_ui/src/layout/mod.rs:104-170](), [crates/bevy_ui/src/update.rs:19-74](), [crates/bevy_ui/src/stack.rs:24-35]()

---

## Core Components

The UI layout and structure rely on fundamental components that define sizing units, layout styles, and computed geometry.

| Component | Role | Key Fields |
|:---|:---|:---|
| `Node` | Style Definition | `display`, `position_type`, `flex_direction`, `grid_template_columns`, `overflow` [crates/bevy_ui/src/layout/convert.rs:100-164]() |
| `ComputedNode` | Layout Result | `size`, `content_size`, `border`, `padding`, `inverse_scale_factor` [crates/bevy_ui/src/ui_node.rs:36-74]() |

The `Val` enum specifies sizes in logical pixels, percentages, or viewport units like `Vw`, `Vh`, `VMin`, and `VMax` [crates/bevy_ui/src/geometry.rs:32-68]().

For details, see [UI Components and Layout](#6.1).

**Sources:** [crates/bevy_ui/src/ui_node.rs:36-74](), [crates/bevy_ui/src/geometry.rs:32-68](), [crates/bevy_ui/src/layout/convert.rs:100-164]()

---

## Layout System (Taffy Integration)

Bevy maps its ECS hierarchy to a Taffy tree to compute layout positions and constraints.

```mermaid
graph LR
    subgraph "Bevy ECS Space"
        Entity["Entity"]
        NodeComp["Node Component"]
        ContentSize["ContentSize<br/>(NodeMeasure)"]
    end
    
    subgraph "Layout Engine (Code Entity Space)"
        TaffyTree["taffy::Style"]
        TaffyCompute["compute_flexbox_layout / compute_grid_layout"]
    end
    
    Entity --> NodeComp
    NodeComp --> TaffyTree
    ContentSize --> TaffyTree
    
    TaffyTree --> TaffyCompute
```

**Diagram: ECS to Taffy Mapping**

The layout systems synchronize changes from `Node` components into Taffy, trigger layout computation using `LayoutContext`, and update `ComputedNode` dimensions [crates/bevy_ui/src/layout/mod.rs:32-60](), [crates/bevy_ui/src/layout/convert.rs:100-164]().

For details, see [UI Components and Layout](#6.1).

**Sources:** [crates/bevy_ui/src/layout/mod.rs:32-60](), [crates/bevy_ui/src/layout/convert.rs:100-164](), [crates/bevy_ui/src/measurement.rs:97-122]()

---

## Interaction and Focus

User interaction handling is integrated into Bevy's picking backend and input schedules.

-   **Hit Testing**: The `ui_picking` system traverses the `UiStack` back-to-front, performing bounding box and layout hit tests against pointers [crates/bevy_ui/src/picking_backend.rs:101-169]().
-   **Picking Integration**: The `UiPickingPlugin` registers backend systems in `PreUpdate` under `PickingSystems::Backend` [crates/bevy_ui/src/picking_backend.rs:71-81]().

For details, see [UI Interaction and Focus](#6.2).

**Sources:** [crates/bevy_ui/src/picking_backend.rs:71-81](), [crates/bevy_ui/src/picking_backend.rs:101-169]()

---

## Rendering and Clipping

The UI rendering pipeline coordinates drawing order, clipping rectangles, and target camera assignments.

1.  **Z-Ordering**: `ui_stack_system` constructs the `UiStack` resource, organizing nodes back-to-front by hierarchical depth and `ComputedStackIndex` [crates/bevy_ui/src/stack.rs:24-35]().
2.  **Clipping**: `update_clipping_system` handles overflow bounds and calculates clipping regions for scroll containers [crates/bevy_ui/src/lib.rs:80]().
3.  **Camera Target Propagation**: `propagate_ui_target_cameras` assigns target cameras and render target scale factors down the UI tree [crates/bevy_ui/src/update.rs:18-73]().

For details, see [UI Rendering Pipeline](#6.3).

**Sources:** [crates/bevy_ui/src/lib.rs:80](), [crates/bevy_ui/src/update.rs:18-73](), [crates/bevy_ui/src/stack.rs:24-35]()

---

## Widgets and Feathers

Bevy provides primitives and styled widget libraries to build rich interfaces:
-   **ImageNode**: Renders textures with scaling, flipping, and source rectangle cropping [crates/bevy_ui/src/widget/image.rs:14-45]().
-   **Text Integration**: Renders text blocks with glyph measurement callbacks for Taffy layout integration [crates/bevy_ui/src/measurement.rs:106-122]().
-   **Widget Ecosystem**: Primitives and styled component libraries offer ready-to-use controls, layouts, and theming.

For details, see [UI Widgets and Feathers](#6.4).

**Sources:** [crates/bevy_ui/src/widget/image.rs:14-45](), [crates/bevy_ui/src/measurement.rs:106-122]()

---

# Page: UI Components and Layout

# UI Components and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_ui/src/geometry.rs
- crates/bevy_ui/src/layout/convert.rs
- crates/bevy_ui/src/layout/layout_tree.rs
- crates/bevy_ui/src/layout/mod.rs
- crates/bevy_ui/src/lib.rs
- crates/bevy_ui/src/measurement.rs
- crates/bevy_ui/src/picking_backend.rs
- crates/bevy_ui/src/ui_node.rs
- crates/bevy_ui/src/ui_transform.rs
- crates/bevy_ui/src/update.rs
- crates/bevy_ui/src/widget/image.rs
- examples/ui/layout/fixed_node.rs

</details>



This document describes Bevy's UI layout system, focusing on the core components that define UI nodes and the layout computation pipeline. It covers the `Node` component's properties, the `Val` sizing system, integration with the Taffy layout engine, and how layout results are computed and applied to entities.

For UI interaction and focus handling, see [6.2 UI Interaction and Focus](). For UI rendering, see [6.3 UI Rendering Pipeline](). For text-specific layout, see [7.2 Text Layout and Measurement]().

## Core UI Components

The UI system uses several components that work together to define and compute layout:

| Component | Purpose | Mutability |
|-----------|---------|------------|
| `Node` | User-defined layout properties (width, height, margins, etc.) | User-modified |
| `ComputedNode` | Computed layout results (size, position, borders, etc.) | System-computed |
| `ContentSize` | Enables content-based sizing (text, images) | System-managed |
| `ScrollPosition` | User-controlled scroll offset in logical pixels | User-modified |
| `FixedNode` | Viewport-relative positioning that ignores parent layout | User-modified |
| `ComputedUiRenderTargetInfo` | Scale factor and physical size of render target | System-propagated |
| `UiTransform` | Local transform relative to parent | User-modified |
| `UiGlobalTransform` | Final global transform in UI space | System-computed |
| `CalculatedClip` | Enum storing transformed clip rectangles or fully clipped state | System-computed |

The `Node` component [crates/bevy_ui/src/ui_node.rs]() is the primary component for defining UI layout. It contains properties for:

- **Display mode**: `display` field determines layout algorithm (Flex, Grid, Block, or None) [crates/bevy_ui/src/ui_node.rs]()
- **Box model**: `box_sizing` controls whether width/height include border and padding [crates/bevy_ui/src/ui_node.rs]()
- **Position**: `position_type` for relative or absolute positioning [crates/bevy_ui/src/ui_node.rs]()
- **Size constraints**: `width`, `height`, `min_width`, `max_width`, `min_height`, `max_height` [crates/bevy_ui/src/ui_node.rs]()
- **Spacing**: `margin`, `padding`, `border` [crates/bevy_ui/src/ui_node.rs]()
- **Flexbox properties**: `flex_direction`, `flex_wrap`, `flex_grow`, `flex_shrink`, `flex_basis`, `align_items`, `justify_content`, etc. [crates/bevy_ui/src/ui_node.rs]()
- **Grid properties**: `grid_template_rows`, `grid_template_columns`, `grid_auto_flow`, etc. [crates/bevy_ui/src/ui_node.rs]()
- **Overflow**: `overflow` controls clipping behavior, `scrollbar_width` reserves space for scrollbars [crates/bevy_ui/src/ui_node.rs]()

The `ComputedNode` component [crates/bevy_ui/src/ui_node.rs:36-74]() stores the results of layout computation:

- **Dimensions**: `size` (rounded physical pixels), `unrounded_size` (exact values before rounding) [crates/bevy_ui/src/ui_node.rs:40-41](), [crates/bevy_ui/src/ui_node.rs:53-54]()
- **Content**: `content_size` (size of scrollable content), `scrollbar_size` (space allocated for scrollbars) [crates/bevy_ui/src/ui_node.rs:42-45]()
- **Resolved values**: `border`, `border_radius`, `padding` (all in physical pixels) [crates/bevy_ui/src/ui_node.rs:55-60]()
- **Scroll state**: `scroll_position` (resolved scroll offset) [crates/bevy_ui/src/ui_node.rs:47-47]()
- **Scale and Fonts**: `inverse_scale_factor` for physical to logical conversion, and `em_size`/`rem_size` for resolving font-relative units [crates/bevy_ui/src/ui_node.rs:61-73]()

Sources: [crates/bevy_ui/src/ui_node.rs:36-74](), [crates/bevy_ui/src/ui_node.rs](), [crates/bevy_ui/src/update.rs:18-73]()

## The Val Type System

The `Val` enum [crates/bevy_ui/src/geometry.rs:32-68]() provides a flexible system for specifying sizes and positions:

```rust
Val::Auto         // Let layout algorithm decide
Val::Px(f32)      // Absolute pixels (logical, scaled by scale_factor)
Val::Percent(f32) // Percentage of parent dimension (0-100)
Val::Vw(f32)      // Percentage of viewport width (0-100)
Val::Vh(f32)      // Percentage of viewport height (0-100)
Val::VMin(f32)    // Percentage of min(viewport_width, viewport_height)
Val::VMax(f32)    // Percentage of max(viewport_width, viewport_height)
Val::Em(f32)      // Multiple of the node's own font size
Val::Rem(f32)     // Multiple of the root font size
```

### Val Resolution Process

The conversion from `Val` to Taffy types happens in `update_taffy_style_from_node` [crates/bevy_ui/src/layout/convert.rs:100-164](), which uses helper methods like `into_length_percentage_auto` [crates/bevy_ui/src/layout/convert.rs:13-34](). Key points:

- `Val::Px` is multiplied by `scale_factor` [crates/bevy_ui/src/layout/convert.rs:20-20]().
- `Val::Em` uses the `em_size` multiplied by `scale_factor` from the `LayoutContext` [crates/bevy_ui/src/layout/convert.rs:29-29]().
- `Val::Rem` uses the `rem_size` multiplied by `scale_factor` from the `LayoutContext` [crates/bevy_ui/src/layout/convert.rs:30-32]().
- Viewport-relative units are resolved against `physical_size` [crates/bevy_ui/src/layout/convert.rs:21-28]().

Title: Val Resolution Logic
```mermaid
graph TB
    subgraph "Input: Val + LayoutContext"
        Val["Val enum variant"]
        Context["LayoutContext<br/>- scale_factor: f32<br/>- physical_size: Vec2<br/>- em_size: f32<br/>- rem_size: f32"]
    end
    
    subgraph "Resolution Logic"
        Auto["Val::Auto"]
        Px["Val::Px(value)"]
        Em["Val::Em(value)"]
        Rem["Val::Rem(value)"]
        Viewport["Val::Vw/Vh/VMin/VMax(value)"]
        
        Auto_Taffy["taffy::style::LengthPercentageAuto::Auto"]
        Px_Calc["value * scale_factor"]
        Em_Calc["value * scale_factor * em_size"]
        Rem_Calc["value * scale_factor * rem_size"]
        Vw_Calc["physical_size.x * value / 100.0"]
    end
    
    subgraph "Output: Taffy Types"
        TaffyAuto["taffy::style::LengthPercentageAuto"]
        TaffyLength["taffy::style::LengthPercentage"]
    end
    
    Val --> Auto
    Val --> Px
    Val --> Em
    Val --> Rem
    Val --> Viewport
    
    Auto --> Auto_Taffy
    Px --> Px_Calc
    Em --> Em_Calc
    Rem --> Rem_Calc
    Viewport --> Vw_Calc
    
    Auto_Taffy --> TaffyAuto
    Px_Calc --> TaffyLength
    Em_Calc --> TaffyLength
    Rem_Calc --> TaffyLength
    Vw_Calc --> TaffyLength
```
Sources: [crates/bevy_ui/src/geometry.rs:32-68](), [crates/bevy_ui/src/layout/convert.rs:13-34](), [crates/bevy_ui/src/layout/convert.rs:100-164]()

## Layout Engine Integration (Taffy)

Bevy's UI layout is powered by the Taffy layout engine. The integration maps Bevy entities directly to Taffy node identifiers.

### Taffy Node ID Mapping

`NodeId` values wrap a `u64` that can be directly converted from an entity's bits [crates/bevy_ui/src/layout/layout_tree.rs:104-118](). The special viewport node uses a `NodeId` of zero [crates/bevy_ui/src/layout/layout_tree.rs:111-111]().

Title: Taffy Integration Architecture
```mermaid
graph TB
    subgraph "ECS World"
        Entities["UI Entities<br/>(Node, ContentSize)"]
    end
    
    subgraph "Layout Tree Functions"
        EntityNodeId["entity_node_id(entity)<br/>Maps Entity -> Taffy NodeId"]
        CollectChildren["collect_ui_children()<br/>Flattens GhostNodes"]
    end
    
    subgraph "Taffy Engine"
        TaffyTree["Taffy Tree Container<br/>- compute_flexbox_layout<br/>- compute_grid_layout"]
        TaffyStyle["TaffyStyle Component"]
    end
    
    Entities -->|"entity_to_bits()"| EntityNodeId
    EntityNodeId -->|"NodeId"| TaffyTree
    Entities -->|"update_taffy_style_from_node()"| TaffyStyle
    TaffyStyle --> TaffyTree
    TaffyTree -->|"compute_layout()"| Entities
```
Sources: [crates/bevy_ui/src/layout/layout_tree.rs:104-148](), [crates/bevy_ui/src/layout/convert.rs:100-164]()

## Layout Computation Pipeline

Layout systems execute inside the `PostUpdate` schedule within the `UiSystems` sequence [crates/bevy_ui/src/lib.rs:90-118]().

### System Execution Flow

1.  **Hierarchy and Roots Update**: `update_ui_roots` identifies parentless nodes, roots under ghost nodes, and valid `FixedNode` instances [crates/bevy_ui/src/layout/mod.rs:158-190]().
2.  **Style Synchronization**: `sync_taffy_styles_with_nodes` updates internal Taffy styles when `Node` components change [crates/bevy_ui/src/lib.rs:195-195]().
3.  **Layout Computation**: The main layout traversal executes over the `UiRoots` and computes layout values for each node branch [crates/bevy_ui/src/layout/mod.rs:63-80]().
4.  **Results Application**: Computed sizes and bounding boxes are written back to `ComputedNode` and transformation structures [crates/bevy_ui/src/ui_node.rs:25-35]().

Title: UI Layout System Data Flow
```mermaid
graph TD
    A[Changed Node/ContentSize Components] --> B{UiSystems Sequence}
    B --> C[update_ui_roots]
    C --> D[sync_taffy_styles_with_nodes]
    
    E[Hierarchy Changes (Children Added/Removed)] --> B
    B --> F[mark_dirty_ui_trees]
    F --> G[Taffy Tree Traversal]
    
    H[Root UI Nodes / FixedNodes] --> B
    B --> I[Compute Layout via Taffy]
    I --> J[Taffy Layout Results]
    
    J --> K[Update ComputedNode]
    K --> L[Update UiGlobalTransform & Clipping]
    L --> M[Rendered UI]

    style A fill:#F9F,stroke:#333,stroke-width:2px
    style E fill:#F9F,stroke:#333,stroke-width:2px
    style H fill:#F9F,stroke:#333,stroke-width:2px
    style M fill:#9FF,stroke:#333,stroke-width:2px
```
Sources: [crates/bevy_ui/src/layout/mod.rs:158-202](), [crates/bevy_ui/src/lib.rs:90-196]()

## Clipping System

Clipping is handled via clipping update routines [crates/bevy_ui/src/lib.rs:80-80](). It computes and propagates clipping rectangles down the UI hierarchy to restrict rendering and input hit-testing for overflowing contents.

### CalculatedClip Component
The `CalculatedClip` component stores clipping metrics applied during rendering and picking hit-tests.

Sources: [crates/bevy_ui/src/lib.rs:80-80](), [crates/bevy_ui/src/picking_backend.rs:94-94]()

## Measurement and Content Sizing

Nodes with a `ContentSize` component [crates/bevy_ui/src/measurement.rs:139-145]() have their size determined by their content via the `Measure` trait [crates/bevy_ui/src/measurement.rs:97-100]().

The `NodeMeasure` enum [crates/bevy_ui/src/measurement.rs:106-111]() provides variants for different measurement strategies:
- `Fixed`: Returns a constant size [crates/bevy_ui/src/measurement.rs:127-135]().
- `Text`: Measures text using `TextMeasure` [crates/bevy_ui/src/measurement.rs:108-108]().
- `Image`: Measures images using `ImageMeasure` [crates/bevy_ui/src/measurement.rs:109-109]().
- `Custom`: Allows arbitrary user-provided measurement implementations [crates/bevy_ui/src/measurement.rs:110-110]().

Sources: [crates/bevy_ui/src/measurement.rs:95-164]()

## FixedNode Component

The `FixedNode` component allows for viewport-relative positioning. Entities with `FixedNode` are treated as layout roots even if they have a parent in the hierarchy [crates/bevy_ui/src/layout/mod.rs:63-68](). This is useful for UI elements like HUDs or overlays that should not be moved by their parent's layout.

Sources: [crates/bevy_ui/src/layout/mod.rs:63-68](), [examples/ui/layout/fixed_node.rs:60-61]()

---

# Page: UI Interaction and Focus

# UI Interaction and Focus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/scroll_into_view_in_bevy_ui.md
- _release-content/release-notes/scroll_into_view.md
- crates/bevy_camera_controller/Cargo.toml
- crates/bevy_camera_controller/src/free_camera.rs
- crates/bevy_camera_controller/src/lib.rs
- crates/bevy_camera_controller/src/pan_camera.rs
- crates/bevy_feathers/src/controls/disclosure_toggle.rs
- crates/bevy_feathers/src/controls/listview.rs
- crates/bevy_feathers/src/controls/scrollbar.rs
- crates/bevy_input_focus/Cargo.toml
- crates/bevy_input_focus/src/autofocus.rs
- crates/bevy_input_focus/src/directional_navigation.rs
- crates/bevy_input_focus/src/gained_and_lost.rs
- crates/bevy_input_focus/src/lib.rs
- crates/bevy_input_focus/src/navigator.rs
- crates/bevy_input_focus/src/tab_navigation.rs
- crates/bevy_math/src/compass.rs
- crates/bevy_ui/src/auto_directional_navigation.rs
- crates/bevy_ui/src/scroll_into_view.rs
- crates/bevy_ui_widgets/src/list.rs
- crates/bevy_ui_widgets/src/popover.rs
- crates/bevy_ui_widgets/src/scrollarea.rs
- crates/bevy_ui_widgets/src/scrollbar.rs
- examples/camera/free_camera_controller.rs
- examples/ui/navigation/directional_navigation.rs
- examples/ui/navigation/directional_navigation_overrides.rs
- examples/ui/scroll_and_overflow/scrollbars.rs
- examples/ui/widgets/standard_widgets.rs
- examples/ui/widgets/standard_widgets_observers.rs
- examples/ui/widgets/tab_navigation.rs
- examples/ui/widgets/vertical_slider.rs

</details>



This document describes Bevy's UI interaction and focus system, which determines which UI nodes are under the cursor and updates their interaction states. The system handles mouse and touch input, respects z-ordering through the `UiStack`, implements focus policies for blocking interactions, and integrates with the picking backend. It also covers the `bevy_input_focus` crate for keyboard, directional, and tab navigation, as well as scroll areas and view management.

Sources: [crates/bevy_ui/src/focus.rs:1-60](), [crates/bevy_ui/src/lib.rs:188-191]()

---

## Overview and Deprecation Notice

Bevy's UI interaction system determines how UI nodes respond to mouse, touch, and keyboard input. The core loop executes in `ui_focus_system`, updating interaction states based on cursor position, hit testing via `ComputedNode::contains_point`, and respecting focus policies.

As of Bevy 0.20.0, legacy interaction mechanisms are complemented or superseded by fine-grained states (`bevy_picking::hover::Hovered`, `bevy_ui::Pressed`, and widget-specific components).

Sources: [crates/bevy_ui/src/focus.rs:50-65](), [crates/bevy_ui/src/lib.rs:64-70]()

---

## Core Components and Concepts

### Interaction and Press States

Modern UI patterns leverage `bevy_picking::hover::Hovered` and `bevy_ui::Pressed`. Nodes with hidden `InheritedVisibility` automatically evaluate to non-interactable states.

```mermaid
graph TD
    "None"["Unhovered"] -->|"Cursor enters"| "Hovered"["Hovered Component"]
    "Hovered" -->|"Cursor exits"| "None"
    "Hovered" -->|"Pointer down"| "Pressed"["Pressed Component"]
    "Pressed" -->|"Pointer release"| "Hovered"
```
Sources: [crates/bevy_ui/src/focus.rs:23-73]()

### FocusPolicy

`FocusPolicy` dictates whether a UI node blocks input events from propagating to underlying nodes in the z-order stack:
- `FocusPolicy::Block`: Halts hit testing propagation.
- `FocusPolicy::Pass`: Allows pointers/events to pass through to nodes deeper in the stack.

Sources: [crates/bevy_ui/src/focus.rs:118-136]()

### UiStack and Z-Ordering

The `UiStack` resource maintains the render and hit-testing order of UI nodes, partitioned by target renderers and ordered via computed indices.

Sources: [crates/bevy_ui/src/stack.rs:43-83](), [crates/bevy_ui/src/ui_node.rs:34-35]()

---

## The `ui_focus_system` and Hit Testing

The `ui_focus_system` updates interaction components during `PreUpdate` within the appropriate UI system sets.

### System Data Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        A["bevy_input::mouse::MouseButton"] --> B["ui_focus_system (focus.rs)"]
        C["bevy_input::touch::Touches"] --> B
        D["UiStack (stack.rs)"] --> B
        E["ComputedNode (ui_node.rs)"] --> B
        B --> F["Hovered/Pressed (bevy_picking/bevy_ui)"]
        B --> G["RelativeCursorPosition (focus.rs)"]
    end
```
Sources: [crates/bevy_ui/src/focus.rs:167-197](), [crates/bevy_ui/src/lib.rs:188-191]()

### Hit Testing Implementation

Hit testing is executed against transformed node boundaries using inverse affine transforms and boundary checks.

```mermaid
graph TB
    subgraph "Hit Test Pipeline"
        H1["Gather Cursors per Camera"] --> H2["Iterate UiStack Descending"]
        H2 --> H3["Check InheritedVisibility & Clipping"]
        H3 --> H4["ComputedNode::contains_point (ui_node.rs)"]
        H4 --> H5["Apply FocusPolicy (focus.rs)"]
    end
```
Sources: [crates/bevy_ui/src/focus.rs:170-342](), [crates/bevy_ui/src/ui_node.rs:232-256]()

---

## Input Focus Navigation (`bevy_input_focus`)

The `bevy_input_focus` crate provides UI-agnostic focus management for keyboard, gamepad, and pointer-driven workflows [crates/bevy_input_focus/src/lib.rs:9-25]().

- **`InputFocus`**: Resource tracking the currently focused entity (`current_focus: Option<Entity>`) [crates/bevy_input_focus/src/lib.rs:113-130]().
- **`Focusable`**: Component marking entities eligible for input focus [crates/bevy_input_focus/src/lib.rs:65-72]().
- **Tab Navigation**: Linear navigation controlled via `TabIndex`, `TabGroup`, and hierarchy sorting [crates/bevy_input_focus/src/tab_navigation.rs:1-102]().
- **Directional Navigation**: Graph-based 8-octant navigation using `DirectionalNavigationMap` and `AutoNavigationConfig` [crates/bevy_input_focus/src/directional_navigation.rs:15-144]().

Sources: [crates/bevy_input_focus/src/lib.rs:65-170](), [crates/bevy_input_focus/src/tab_navigation.rs:55-102](), [crates/bevy_input_focus/src/directional_navigation.rs:88-144]()

---

## Scroll Areas and View Management

Scrollable containers allow content larger than the visible viewport to be panned via mouse drag, wheel input, or scrollbar interaction.

- **`ScrollPosition`**: Component storing the horizontal and vertical scroll offset of a scroll container.
- **`Scrollbar` and `ScrollbarThumb`**: Headless widgets that directly mutate target `ScrollPosition` components based on pointer drags and track clicks [crates/bevy_ui_widgets/src/scrollbar.rs:46-79]().
- **`ScrollIntoView`**: Mechanism to programmatically bring an element into the visible viewport of a parent scroll container.

Sources: [crates/bevy_ui_widgets/src/scrollbar.rs:46-124](), [crates/bevy_ui_widgets/src/scrollarea.rs:1-50]()

---

## Picking Backend Integration

When the `bevy_picking` feature is enabled, picking plugins register a picking backend that maps pointer locations to UI entities using the `UiStack`.

```mermaid
graph TD
    subgraph "Picking Integration"
        P1["UiPickingPlugin (picking_backend.rs)"] --> P2["ui_picking system (picking_backend.rs)"]
        P2 --> P3["UiStack resource (stack.rs)"]
        P2 --> P4["Pickable component"]
    end
```
Unlike legacy focus systems, `UiPickingPlugin` relies on pickable states and pointer event bubbling.

Sources: [crates/bevy_ui/src/picking_backend.rs:72-111]()

---

## Execution Order

UI focus and interaction systems execute according to configured system sets within `PreUpdate` and `PostUpdate`.

```mermaid
graph TB
    subgraph "System Sets"
        S1["bevy_input::InputSystems"] --> S2["UiSystems::Focus<br/>(ui_focus_system)"]
        S2 --> S3["PickingSystems::Backend<br/>(ui_picking)"]
    end
```
Sources: [crates/bevy_ui/src/lib.rs:150-195]()

---

# Source File References

- Focus System Implementation: [crates/bevy_ui/src/focus.rs:1-360]()
- UI Plugin and Scheduling: [crates/bevy_ui/src/lib.rs:1-196]()
- Stack and Ordering: [crates/bevy_ui/src/stack.rs:1-83]()
- Picking Backend: [crates/bevy_ui/src/picking_backend.rs:1-112]()
- Input Focus Crate: [crates/bevy_input_focus/src/lib.rs:1-179]()
- Tab Navigation: [crates/bevy_input_focus/src/tab_navigation.rs:1-183]()
- Directional Navigation: [crates/bevy_input_focus/src/directional_navigation.rs:1-153]()
- Scrollbar Widget: [crates/bevy_ui_widgets/src/scrollbar.rs:1-125]()

---

# Page: UI Rendering Pipeline

# UI Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_a11y/Cargo.toml
- crates/bevy_a11y/src/lib.rs
- crates/bevy_feathers/Cargo.toml
- crates/bevy_solari/Cargo.toml
- crates/bevy_text/Cargo.toml
- crates/bevy_ui/Cargo.toml
- crates/bevy_ui/src/accessibility.rs
- crates/bevy_ui/src/gradients.rs
- crates/bevy_ui_render/src/box_shadow.rs
- crates/bevy_ui_render/src/debug_overlay.rs
- crates/bevy_ui_render/src/gradient.rs
- crates/bevy_ui_render/src/lib.rs
- crates/bevy_ui_render/src/text.rs
- crates/bevy_ui_render/src/ui_material.rs
- crates/bevy_ui_render/src/ui_material_pipeline.rs
- crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs
- crates/bevy_ui_widgets/Cargo.toml
- crates/bevy_winit/Cargo.toml
- crates/bevy_winit/src/accessibility.rs

</details>



## Purpose and Scope

This document describes the UI rendering pipeline in Bevy's UI framework, focusing on the data flow from the main world to the GPU. It covers the preparation phases in `bevy_ui` (extraction preparation, clipping, and z-ordering) and the actual GPU rendering implementation provided by the `bevy_ui_render` crate.

-   **UI Extraction:** Data transfer from the main world to the `RenderApp` for GPU processing.
-   **Clipping System:** Computation of `CalculatedClip` based on overflow properties and hierarchy.
-   **UiStack:** Z-ordering system that determines node draw order via `ComputedStackIndex`.
-   **UI Picking Integration:** How the UI picking backend uses pipeline data for hit testing.
-   **GPU Rendering:** The `bevy_ui_render` crate's implementation of shaders, pipelines, and render phases.

Sources: [crates/bevy_ui_render/src/lib.rs:8-40](), [crates/bevy_ui_render/src/lib.rs:117-130]()

---

## System Architecture and Execution Order

The UI rendering preparation systems execute in the `PostUpdate` schedule after layout computation but before the render world extraction. The systems are organized into labeled sets that enforce execution order.

### UI System Sets and Flow
The following diagram maps the high-level system sets to the specific systems responsible for UI rendering preparation.

```mermaid
graph TB
    subgraph "PostUpdate Schedule"
        AnimationSystems["AnimationSystems"]
        Prepare["UiSystems::Prepare"]
        Propagate["UiSystems::Propagate"]
        Content["UiSystems::Content"]
        Layout["UiSystems::Layout"]
        PostLayout["UiSystems::PostLayout"]
        TransformProp["TransformSystems::Propagate"]
        UpdateClip["update_clipping_system"]
        Stack["UiSystems::Stack"]
    end
    
    subgraph "Key Systems"
        PropCameras["propagate_ui_target_cameras"]
        UiLayout["ui_layout_system"]
        StackSystem["ui_stack_system"]
    end
    
    AnimationSystems --> Prepare
    Prepare --> Propagate
    Propagate --> Content
    Content --> Layout
    Layout --> PostLayout
    PostLayout --> TransformProp
    
    PropCameras --> Prepare
    UiLayout --> Layout
    TransformProp --> UpdateClip
    StackSystem --> Stack
```

**System Execution Order:**

| System Set | Key Systems | Purpose |
|------------|-------------|---------|
| `UiSystems::Prepare` | `propagate_ui_target_cameras` | Associate UI nodes with cameras and resolve scale factors. [crates/bevy_ui/src/update.rs:119-174]() |
| `UiSystems::Content` | `ContentSize` logic | Update content requirements (e.g., text/image measurements) before layout. [crates/bevy_ui/src/lib.rs:111-112]() |
| `UiSystems::Layout` | `ui_layout_system` | Compute layout using Taffy and update `ComputedNode`. [crates/bevy_ui/src/layout/mod.rs:68-230]() |
| `UiSystems::PostLayout` | `update_clipping_system` | Compute clipping rectangles and `CalculatedClip`. [crates/bevy_ui/src/update.rs:21-42]() |
| `UiSystems::Stack` | `ui_stack_system` | Compute draw order and `ComputedStackIndex`. [crates/bevy_ui/src/stack.rs:67-82]() |

Sources: [crates/bevy_ui/src/lib.rs:102-125](), [crates/bevy_ui/src/update.rs:21-174](), [crates/bevy_ui/src/stack.rs:67-150]()

---

## Clipping System

The clipping system computes rectangular clipping regions for UI nodes based on their `overflow` properties and hierarchy. Clipped content is not rendered outside these regions.

### Clipping Computation Algorithm

The clipping system runs recursively through the UI tree starting from root nodes.

1.  **Override Check:** If a node has `OverrideClip`, it ignores parent clipping. [crates/bevy_ui/src/update.rs:64-66]()
2.  **Display Check:** If `Display::None`, the node and all descendants are clipped to an empty rect via `CalculatedClip::FullyClipped`. [crates/bevy_ui/src/update.rs:69-71]()
3.  **CalculatedClip Management:** If a node should be clipped, `CalculatedClip` is inserted or updated; otherwise, it is removed. [crates/bevy_ui/src/update.rs:74-87]()
4.  **Overflow Calculation:**
    -   If `node.overflow.is_visible()`, the parent's clip is propagated. [crates/bevy_ui/src/update.rs:90-96]()
    -   Otherwise, a new clip rect is created from the node's bounds adjusted by `overflow_clip_margin` and intersected with the inherited clip using `clip.push_rect`. [crates/bevy_ui/src/update.rs:97-103]()

Sources: [crates/bevy_ui/src/update.rs:21-117](), [crates/bevy_ui/src/ui_node.rs:1062-1080]()

---

## Stack Ordering and Draw Order

The `UiStack` resource determines the draw order of UI nodes. It is calculated in the `ui_stack_system` and stored as a flat list of entities partitioned by camera.

### Stack Index Computation

The `ComputedStackIndex` determines the relative draw order of nodes. Nodes with a higher stack index are drawn on top of and receive interactions before nodes with lower indices.

-   **Calculation:** `ui_stack_system` traverses the UI tree, respecting `ZIndex` and `GlobalZIndex` components to order siblings. [crates/bevy_ui/src/stack.rs:67-126]()
-   **Recursive Walk:** The system performs a depth-first search, sorting children by their local `ZIndex` using a `ChildBufferCache`. [crates/bevy_ui/src/stack.rs:152-177]()
-   **Storage:** The `UiStack` resource contains a `uinodes` vector of entities and a `partition` vector of ranges mapping nodes to their target cameras. [crates/bevy_ui/src/stack.rs:30-35]()

Sources: [crates/bevy_ui/src/stack.rs:20-177]()

---

## UI Picking Integration

The UI picking backend utilizes the rendering data to perform hit testing. This process is part of the broader picking pipeline.

### Picking Pipeline and UI
The picking system is modular, using backends to produce `PointerHits`.

```mermaid
graph LR
    Pointers["Pointers (PointerLocation)"] --> Backend["ui_picking (Backend)"]
    Backend --> Hits["PointerHits (MessageWriter)"]
    Hits --> Hover["HoverMap (update_interactions)"]
    Hover --> Events["PointerEvent (PointerClick, etc)"]
    
    subgraph "UI Backend Logic"
        Stack["UiStack"]
        Clip["CalculatedClip"]
        HitTest["ui_picking System"]
    end
    
    Stack --> HitTest
    Clip --> HitTest
```

-   **UI Stack Traversal:** The `ui_picking` system iterates through `UiStack` in reverse order (top-to-bottom) to first find the node under the pointer. [crates/bevy_ui/src/picking_backend.rs:156-161]()
-   **Clipping Check:** Hit tests are only successful if the pointer is within the node's `CalculatedClip` region. [crates/bevy_ui/src/picking_backend.rs:214-220]()
-   **Hit Data:** Produces `PointerHits` containing the entity, depth, and relative position. [crates/bevy_ui/src/picking_backend.rs:109-247]()
-   **Interaction Migration:** Note that `Interaction` is deprecated in favor of `bevy_picking` events like `PointerPress`. [crates/bevy_ui/src/focus.rs:61-70]()

Sources: [crates/bevy_ui/src/picking_backend.rs:76-250](), [crates/bevy_ui/src/focus.rs:61-70]()

---

## GPU Rendering Pipeline (`bevy_ui_render`)

The `bevy_ui_render` crate provides the actual rendering logic for UI nodes in the `RenderApp`.

### Stack Z-Offsets

To avoid z-fighting when rendering multiple layers for a single node, `bevy_ui_render` defines specific local Z offsets within the `stack_z_offsets` module.

| Constant | Z-Offset | Purpose |
|:---------|:---------|:-----------------------------------|
| `BOX_SHADOW` | -0.1 | Rendered behind the node [crates/bevy_ui_render/src/lib.rs:118]() |
| `BACKGROUND_COLOR` | 0.0 | Baseline background [crates/bevy_ui_render/src/lib.rs:119]() |
| `BORDER` | 0.01 | Rendered on top of background [crates/bevy_ui_render/src/lib.rs:120]() |
| `GRADIENT` | 0.02 | UI Gradients [crates/bevy_ui_render/src/lib.rs:121]() |
| `BORDER_GRADIENT` | 0.03 | UI Border Gradients [crates/bevy_ui_render/src/lib.rs:122]() |
| `IMAGE` | 0.04 | Rendered on top of border [crates/bevy_ui_render/src/lib.rs:123]() |
| `MATERIAL` | 0.05 | Custom UI Materials [crates/bevy_ui_render/src/lib.rs:124]() |
| `TEXT_SELECTION` | 0.055 | Selection highlight [crates/bevy_ui_render/src/lib.rs:125]() |
| `TEXT` | 0.06 | Rendered on top of images [crates/bevy_ui_render/src/lib.rs:126]() |
| `TEXT_STRIKETHROUGH` | 0.07 | Text decoration [crates/bevy_ui_render/src/lib.rs:127]() |
| `TEXT_CURSOR` | 0.08 | Rendered on top of text [crates/bevy_ui_render/src/lib.rs:128]() |
| `INLINE_IMAGE` | 0.09 | Inline images within text [crates/bevy_ui_render/src/lib.rs:129]() |

### Extraction and Shaders

-   **Extraction:** Systems transfer `ComputedNode`, `BackgroundColor`, `ImageNode`, and `UiGlobalTransform` to the `RenderApp`. These are organized into sets like `RenderUiSystems::ExtractBackgrounds` and `RenderUiSystems::ExtractImages`. [crates/bevy_ui_render/src/lib.rs:132-149]()
-   **Shaders:** Standard nodes are rendered using specialized pipelines. For example, the `UiMaterialPlugin` allows custom shaders for UI nodes. [crates/bevy_ui_render/src/ui_material_pipeline.rs:45-81]()
-   **Anti-Aliasing:** The `UiAntiAlias` component allows per-camera control over UI smoothing (excluding text). [crates/bevy_ui_render/src/lib.rs:151-179]()
-   **Clipping Implementation:** The GPU uses the extracted `CalculatedClip` to discard fragments outside the transformed rects. [crates/bevy_ui_render/src/clipping.rs:88-100]()

```mermaid
graph TD
    subgraph "Main World (bevy_ui)"
        Node["Node / ComputedNode"]
        BGC["BackgroundColor"]
        Trans["UiGlobalTransform"]
        Stack["ComputedStackIndex"]
        ImgNode["ImageNode"]
        BoxShadow["BoxShadow"]
        BackgroundGradient["BackgroundGradient"]
        BorderGradient["BorderGradient"]
        Text["Text"]
        TextShadow["TextShadow"]
        ViewportNode["ViewportNode"]
        InlineImage["InlineImage"]
    end

    subgraph "Extraction Phase (RenderUiSystems)"
        ExtractChanges["RenderUiSystems::ExtractChanges"]
        ExtractCameraViews["RenderUiSystems::ExtractCameraViews"]
        ExtractBoxShadows["RenderUiSystems::ExtractBoxShadows"]
        ExtractBackgrounds["RenderUiSystems::ExtractBackgrounds"]
        ExtractImages["RenderUiSystems::ExtractImages"]
        ExtractTextureSlice["RenderUiSystems::ExtractTextureSlice"]
        ExtractBorders["RenderUiSystems::ExtractBorders"]
        ExtractViewportNodes["RenderUiSystems::ExtractViewportNodes"]
        ExtractTextBackgrounds["RenderUiSystems::ExtractTextBackgrounds"]
        ExtractTextShadows["RenderUiSystems::ExtractTextShadows"]
        ExtractText["RenderUiSystems::ExtractText"]
        ExtractCursor["RenderUiSystems::ExtractCursor"]
        ExtractDebug["RenderUiSystems::ExtractDebug"]
        ExtractGradient["RenderUiSystems::ExtractGradient"]
        ExtractInlineImages["RenderUiSystems::ExtractInlineImages"]
    end

    subgraph "Render World (bevy_ui_render)"
        UiPipeline["UiPipeline"]
        GradientPipeline["GradientPipeline"]
        BoxShadowPipeline["BoxShadowPipeline"]
        UiTextureSlicePipeline["UiTextureSlicePipeline"]
        UiMaterialPipeline["UiMaterialPipeline<M>"]
        TextPipeline["TextPipeline"]
        DebugOverlayPipeline["DebugOverlayPipeline"]
    end

    Node --> ExtractBackgrounds
    BGC --> ExtractBackgrounds
    Trans --> ExtractBackgrounds
    Stack --> ExtractBackgrounds
    ImgNode --> ExtractImages
    BoxShadow --> ExtractBoxShadows
    BackgroundGradient --> ExtractGradient
    BorderGradient --> ExtractGradient
    Text --> ExtractText
    TextShadow --> ExtractTextShadows
    ViewportNode --> ExtractViewportNodes
    InlineImage --> ExtractInlineImages

    ExtractBackgrounds --> UiPipeline
    ExtractImages --> UiPipeline
    ExtractBoxShadows --> BoxShadowPipeline
    ExtractGradient --> GradientPipeline
    ExtractTextureSlice --> UiTextureSlicePipeline
    ExtractBorders --> UiPipeline
    ExtractViewportNodes --> UiPipeline
    ExtractTextBackgrounds --> TextPipeline
    ExtractTextShadows --> TextPipeline
    ExtractText --> TextPipeline
    ExtractCursor --> TextPipeline
    ExtractDebug --> DebugOverlayPipeline
    ExtractInlineImages --> UiPipeline
    
    UiMaterialPipeline --> UiPipeline
```

Sources: [crates/bevy_ui_render/src/lib.rs:118-149](), [crates/bevy_ui_render/src/ui_material_pipeline.rs:45-81](), [crates/bevy_ui_render/src/gradient.rs:46-72]()

### Gradients

The `GradientPlugin` in `bevy_ui_render` handles the rendering of `BackgroundGradient` and `BorderGradient` components.

-   **Shader:** Gradients are rendered using the `gradient.wesl` shader. [crates/bevy_ui_render/src/gradient.rs:48]()
-   **Extraction:** `extract_gradients` system extracts `BackgroundGradient` and `BorderGradient` components from the main world to the render world. [crates/bevy_ui_render/src/gradient.rs:59-62]()
-   **Pipeline Specialization:** The `GradientPipeline` specializes based on `UiGradientPipelineKey`, which includes `anti_alias` and `InterpolationColorSpace`. This allows for different color space interpolations (e.g., `Oklaba`, `Srgba`, `Hsla`) and anti-aliasing. [crates/bevy_ui_render/src/gradient.rs:138-201]()
-   **Vertex Data:** `UiGradientVertex` contains position, UV, flags, border radius, border widths, size, gradient points, colors, and hint. [crates/bevy_ui_render/src/gradient.rs:147-181]()

Sources: [crates/bevy_ui_render/src/gradient.rs:1-203](), [crates/bevy_ui_render/src/lib.rs:121-122]()

### Box Shadows

Box shadows are rendered using the `BoxShadowPlugin`.

-   **Extraction:** The `extract_box_shadows` system extracts `BoxShadow` components. [crates/bevy_ui_render/src/box_shadow.rs:100-103]()
-   **Shader:** Shadows are rendered using the `box_shadow.wgsl` shader. [crates/bevy_ui_render/src/box_shadow.rs:48]()
-   **Pipeline Specialization:** The `BoxShadowPipeline` specializes based on `BoxShadowPipelineKey`, which includes `anti_alias` and `BoxShadowSamples`. `BoxShadowSamples` controls the quality of the shadow. [crates/bevy_ui_render/src/box_shadow.rs:140-141](), [crates/bevy_ui_render/src/lib.rs:181-190]()
-   **Vertex Data:** `UiBoxShadowVertex` contains position, UV, flags, border radius, border widths, size, and shadow properties. [crates/bevy_ui_render/src/box_shadow.rs:150-170]()
-   **Z-Offset:** Box shadows are rendered at `stack_z_offsets::BOX_SHADOW` (-0.1), placing them behind the main UI element. [crates/bevy_ui_render/src/lib.rs:118]()

Sources: [crates/bevy_ui_render/src/box_shadow.rs:1-200](), [crates/bevy_ui_render/src/lib.rs:118](), [crates/bevy_ui_render/src/lib.rs:181-190]()

### Texture Slicing

The `UiTextureSlicerPlugin` handles rendering of UI nodes with sliced textures, often used for UI elements like buttons or panels that need to scale without distorting corners.

-   **Extraction:** The `extract_texture_slice` system extracts `ImageNode` components with `NodeImageMode::Sliced`. [crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs:100-103]()
-   **Shader:** Uses `ui_texture_slice.wgsl` for rendering. [crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs:48]()
-   **Pipeline Specialization:** The `UiTextureSlicePipeline` specializes based on `UiTextureSlicePipelineKey`, which includes `anti_alias` and `TextureFormat`. [crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs:140-141]()
-   **Vertex Data:** `UiTextureSliceVertex` contains position, UV, flags, border radius, border widths, size, and texture slice information. [crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs:150-170]()

Sources: [crates/bevy_ui_render/src/ui_texture_slice_pipeline.rs:1-200]()

### Debug Overlay

When the `bevy_ui_debug` feature is enabled, a debug overlay can be rendered to visualize UI layout.

-   **Feature Flag:** Controlled by the `bevy_ui_debug` feature. [crates/bevy_ui_render/src/lib.rs:22-24]()
-   **Components:** `UiDebugOptions` (per-entity) and `GlobalUiDebugOptions` (global resource) control what is drawn. [crates/bevy_ui_render/src/lib.rs:68-69]()
-   **Extraction:** The `extract_debug_overlay` system extracts debug information. [crates/bevy_ui_render/src/debug_overlay.rs:100-103]()
-   **Shader:** Uses `debug_overlay.wgsl` for rendering. [crates/bevy_ui_render/src/debug_overlay.rs:48]()

Sources: [crates/bevy_ui_render/src/debug_overlay.rs:1-200](), [crates/bevy_ui_render/src/lib.rs:22-24]()

---

## Accessibility Integration (`bevy_a11y`)

Bevy's UI system integrates with `bevy_a11y` to provide accessibility support, allowing assistive technologies to interact with UI elements.

### Accessibility Node Updates

The `bevy_ui/src/accessibility.rs` module contains systems that update `AccessibilityNode` components based on UI changes.

-   **`AccessibilityUiSystems`:** A `SystemSet` for UI systems that update `AccessibilityNode` information. [crates/bevy_ui/src/accessibility.rs:151-155]()
-   **`sync_bounds_and_transforms`:** Updates the bounds and transforms of `AccessibilityNode`s based on `ComputedNode` and `UiGlobalTransform`. [crates/bevy_ui/src/accessibility.rs:47-86]()
-   **`image_changed`:** Detects changes in `ImageNode` components and updates or inserts an `AccessibilityNode` with `Role::Image`, extracting labels from child text nodes via `calc_label`. [crates/bevy_ui/src/accessibility.rs:88-116]()
-   **`label_changed`:** Detects changes in `Label` components and updates or inserts an `AccessibilityNode` with `Role::Label`, using the text content as the value. [crates/bevy_ui/src/accessibility.rs:118-149]()
-   **`AccessibleLabel`:** A component which permits the a11y label to be specified independently from other attributes using component hooks (`on_label_inserted`, `on_label_removed`). [crates/bevy_ui/src/accessibility.rs:168-186]()

### Winit Integration

The `bevy_winit` crate integrates `accesskit_winit` to bridge Bevy's `AccessibilityNode`s with the platform's accessibility APIs.

-   **`AccessKitAdapters`:** Stores `accesskit_winit::Adapter` instances per window. [crates/bevy_winit/src/accessibility.rs:29-38]()
-   **`WinitActionRequestHandlers`:** Stores handlers for `AccessKit` action requests. [crates/bevy_winit/src/accessibility.rs:40-42]()
-   **`prepare_accessibility_for_window`:** Initializes `AccessKit` for a new window, creating an `Adapter` and action handlers. [crates/bevy_winit/src/accessibility.rs:135-161]()
-   **`update_accessibility_nodes`:** This system is responsible for sending updates from Bevy's `AccessibilityNode`s to the `AccessKit` adapters, which then communicate with the OS accessibility tree. [crates/bevy_winit/src/accessibility.rs:195-210]()

Sources: [crates/bevy_ui/src/accessibility.rs:1-186](), [crates/bevy_winit/src/accessibility.rs:1-210](), [crates/bevy_a11y/src/lib.rs:1-188]()

---

# Page: UI Widgets and Feathers

# UI Widgets and Feathers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/migrate_numeric_input_types.md
- _release-content/migration-guides/number_input_display_units.md
- _release-content/release-notes/number_input_display_units.md
- crates/bevy_feathers/src/constants.rs
- crates/bevy_feathers/src/controls/button.rs
- crates/bevy_feathers/src/controls/checkbox.rs
- crates/bevy_feathers/src/controls/color_plane.rs
- crates/bevy_feathers/src/controls/color_slider.rs
- crates/bevy_feathers/src/controls/color_swatch.rs
- crates/bevy_feathers/src/controls/menu.rs
- crates/bevy_feathers/src/controls/mod.rs
- crates/bevy_feathers/src/controls/number_input.rs
- crates/bevy_feathers/src/controls/radio.rs
- crates/bevy_feathers/src/controls/slider.rs
- crates/bevy_feathers/src/controls/text_input.rs
- crates/bevy_feathers/src/controls/toggle_switch.rs
- crates/bevy_feathers/src/controls/virtual_keyboard.rs
- crates/bevy_feathers/src/dark_theme.rs
- crates/bevy_feathers/src/focus.rs
- crates/bevy_feathers/src/lib.rs
- crates/bevy_feathers/src/tokens.rs
- crates/bevy_ui_widgets/src/button.rs
- crates/bevy_ui_widgets/src/checkbox.rs
- crates/bevy_ui_widgets/src/lib.rs
- crates/bevy_ui_widgets/src/menu.rs
- crates/bevy_ui_widgets/src/numeric.rs
- crates/bevy_ui_widgets/src/radio.rs
- crates/bevy_ui_widgets/src/slider.rs
- examples/ui/widgets/feathers_gallery.rs
- examples/ui/widgets/feathers_number_input.rs

</details>



This page documents the UI primitive and widget architecture in Bevy, focusing on `bevy_ui_widgets` for headless widget primitives and unstyled interactive logic, and `bevy_feathers` for the opinionated styled widget library and theming system [crates/bevy_feathers/src/lib.rs:1-12](), [crates/bevy_ui_widgets/src/lib.rs:1-3]().

---

## 1. bevy_ui_widgets: Headless Primitives

`bevy_ui_widgets` provides the core logic, state management, and event handling for standard UI controls without enforcing specific visual styles [crates/bevy_ui_widgets/src/lib.rs:1-3](). This enables developers to implement custom-styled UIs while relying on robust internal event and state management systems.

### 1.1 Interactive Components
The crate defines several core components that turn standard UI nodes into interactive widgets:
*   **Button**: A primitive for clickable elements, emitting `Activate` events [crates/bevy_ui_widgets/src/lib.rs:29-30]().
*   **Checkbox**: Manages a boolean state and emits `ValueChange<bool>` events [crates/bevy_ui_widgets/src/lib.rs:18-21]().
*   **Slider**: A complex widget managing a `SliderValue` within a `SliderRange` [crates/bevy_ui_widgets/src/slider.rs:105-117](). It supports track-clicking behaviors like `TrackClick::Drag`, `TrackClick::Step`, or `TrackClick::Snap` [crates/bevy_ui_widgets/src/slider.rs:66-74]().
*   **RadioButton**: Implements mutually exclusive selection, coordinated via a `RadioGroup` [crates/bevy_ui_widgets/src/lib.rs:79]().
*   **ScrollBar**: Handles scroll offset logic and thumb positioning relative to a target entity [crates/bevy_ui_widgets/src/scrollbar.rs:49-82](). It computes thumb size dynamically based on visible vs. total content size ratios [crates/bevy_ui_widgets/src/scrollbar.rs:78-81]().
*   **TextInput**: Manages text entry utilizing `EditableText` as a headless state holder [crates/bevy_ui_widgets/src/lib.rs:31](). It processes keyboard events and queues `TextEdit` actions [crates/bevy_ui_widgets/src/lib.rs:66]().
*   **Popover**: Logic for overlay positioning relative to a parent node using `PopoverPlacement` and `PopoverSide` [examples/ui/widgets/feathers_gallery.rs:23-31]().

Sources: [crates/bevy_ui_widgets/src/lib.rs:1-86](), [crates/bevy_ui_widgets/src/slider.rs:38-121](), [crates/bevy_ui_widgets/src/scrollbar.rs:49-82]()

### 1.2 Event Flow and Logic
Widgets react to `Pointer` events (from `bevy_picking`) and `KeyboardInput` [crates/bevy_ui_widgets/src/slider.rs:17-25](). When state updates occur, they trigger `ValueChange<T>` events [crates/bevy_ui_widgets/src/lib.rs:130-143]().

Diagram: Slider Interaction and Event Dispatch

```mermaid
graph TD
    subgraph Input_Space
        P["PointerPress / PointerDrag"] --> S1["slider_on_pointer_down / slider_on_pointer_drag"]
        K["KeyboardInput"] --> S2["slider_on_key_input"]
    end

    subgraph Logic_Space
        S1 --> V["Update SliderValue"]
        S2 --> V
        V --> T["Trigger ValueChange<f32>"]
    end

    subgraph Entity_State
        V --> SV["SliderValue"]
        V --> SDS["SliderDragState"]
    end
```
Sources: [crates/bevy_ui_widgets/src/slider.rs:1-121](), [crates/bevy_ui_widgets/src/lib.rs:130-143]()

---

## 2. bevy_feathers: Styled Editor Library

`bevy_feathers` provides a collection of themed widgets designed for building tooling, editors, and inspectors with a cohesive visual style [crates/bevy_feathers/src/lib.rs:1-6]().

### 2.1 Theming and Design Tokens
Feathers uses `UiTheme` to resolve semantic design tokens into concrete color values [crates/bevy_feathers/src/lib.rs:38](), [crates/bevy_feathers/src/tokens.rs:1-8]().

*   **Design Tokens**: Abstract keys representing aspects of a widget such as `tokens::WINDOW_BG`, `tokens::BUTTON_BG`, and `tokens::SLIDER_BAR` [crates/bevy_feathers/src/tokens.rs:10-85]().
*   **Semantic Tokens**: Identifiers like `semantic::SURFACE_WINDOW` or `semantic::TEXT_DEFAULT` mapped to concrete color values inside a theme implementation [crates/bevy_feathers/src/dark_theme.rs:13-58]().
*   **Contextual Theming**: Colors adapt to the current `SurfaceLevel` (e.g., `SurfaceLevel::Base`, `SurfaceLevel::Floating`) to ensure proper contrast across nested panels [crates/bevy_feathers/src/dark_theme.rs:64-97]().
*   **Reactive Updates**: Observers like `on_changed_background` and `on_changed_text_color` automatically update Bevy `BackgroundColor` or `TextColor` components when theme tokens change [crates/bevy_feathers/src/lib.rs:121-125]().

Sources: [crates/bevy_feathers/src/tokens.rs:1-143](), [crates/bevy_feathers/src/dark_theme.rs:1-139](), [crates/bevy_feathers/src/lib.rs:115-128]()

### 2.2 Advanced Feathers Widgets
Beyond basic controls, Feathers includes specialized widgets:
*   **FeathersButton**: Styled button supporting `ButtonVariant` (Normal, Primary, Plain) [crates/bevy_feathers/src/controls/button.rs:1-50]().
*   **FeathersCheckbox**: Styled checkbox using `ThemeBackgroundColor` and `ThemeBorderColor` [crates/bevy_feathers/src/controls/checkbox.rs:1-133]().
*   **FeathersRadio**: Styled radio input with a focus indicator [crates/bevy_feathers/src/controls/radio.rs:44-116]().
*   **FeathersSlider**: Styled slider supporting background gradients and value labels [crates/bevy_feathers/src/controls/slider.rs:51-122]().
*   **FeathersNumberInput**: Text input specialized for numeric types (`f32`, `f64`, `i32`, `i64`) supporting drag-to-scrub adjustments [crates/bevy_feathers/src/controls/number_input.rs:69-100]().
*   **FeathersColorPlane**: 2D color picker emitting `ValueChange<Vec2>` backed by custom UI materials (`ColorPlaneMaterial`) [crates/bevy_feathers/src/controls/color_plane.rs:36-144]().

Sources: [crates/bevy_feathers/src/controls/number_input.rs:69-100](), [crates/bevy_feathers/src/controls/slider.rs:51-122](), [crates/bevy_feathers/src/controls/color_plane.rs:36-144]()

Diagram: Feathers Styling and Token Resolution Pipeline

```mermaid
graph LR
    subgraph Token_Space
        TB["tokens::WINDOW_BG"]
        TC["tokens::BUTTON_BG"]
    end

    subgraph Themed_Components
        TBC["ThemeBackgroundColor(ThemeToken)"]
        TTC["ThemedText"]
    end

    subgraph Theme_Logic
        RES["Res<UiTheme>"]
        SYS["theme::update_theme"]
        OBS["theme::on_changed_background"]
    end

    subgraph Bevy_UI_Core
        BG["BackgroundColor"]
        TXT["TextColor"]
    end

    TB --> TBC
    TC --> TBC
    TBC --> OBS
    RES --> OBS
    OBS --> BG
    SYS --> TXT
```
Sources: [crates/bevy_feathers/src/lib.rs:104-126](), [crates/bevy_feathers/src/tokens.rs:10-50]()

---

## 3. Implementation Details

### 3.1 Input Focus and Navigation
Feathers widgets integrate with `bevy_input_focus` to manage interaction and keyboard navigation:
*   **TabNavigationPlugin**: Automatically included via `FeathersPlugins` to enable tab ordering between controls [crates/bevy_feathers/src/lib.rs:137-140]().
*   **Focusable / FocusIndicator**: Interactive elements have `Focusable` attached and utilize `FocusIndicator` to render focus rings [crates/bevy_feathers/src/controls/radio.rs:78-96]().

Sources: [crates/bevy_feathers/src/lib.rs:131-140](), [crates/bevy_feathers/src/controls/radio.rs:78-96]()

### 3.2 Menu and Popover Lifecycle
Menus and popovers manage focus state to determine dismissal behavior. A menu remains open as long as focus resides within it or its descendants [crates/bevy_ui_widgets/src/menu.rs:1-168](). Focus loss or pressing `Escape` initiates closing sequences [crates/bevy_ui_widgets/src/menu.rs:1-168]().

Sources: [crates/bevy_ui_widgets/src/menu.rs:1-168]()

### 3.3 Text Input and Scrolling
`TextInput` wraps `EditableText` state from `bevy_text` [crates/bevy_ui_widgets/src/text_input.rs:1-165](). While IME composition is active, keyboard events restrict focus traversal to prevent unintended navigation [crates/bevy_ui_widgets/src/text_input.rs:1-165]().

Sources: [crates/bevy_ui_widgets/src/text_input.rs:1-165]()

### 3.4 Cursor Management
Cursor handling utilizes `bevy_picking`'s `EntityCursor` to assign specific `SystemCursorIcon` values (e.g., crosshair, ew-resize, pointer) dynamically on hover [crates/bevy_feathers/src/controls/number_input.rs:1-1901](), [crates/bevy_feathers/src/controls/slider.rs:90](), [crates/bevy_feathers/src/controls/color_plane.rs:158]().

Sources: [crates/bevy_feathers/src/controls/slider.rs:90](), [crates/bevy_feathers/src/controls/color_plane.rs:158]()

Diagram: Crate Dependency Architecture

```mermaid
graph TD
    FB["bevy_feathers"] --> UW["bevy_ui_widgets"]
    FB --> IF["bevy_input_focus"]
    FB --> UR["bevy_ui_render"]
    UW --> UI["bevy_ui"]
    UW --> PK["bevy_picking"]
    UI --> CAM["bevy_camera"]
    UW --> TXT["bevy_text"]
```
Sources: [crates/bevy_feathers/src/lib.rs:24-39](), [crates/bevy_ui_widgets/src/slider.rs:19-29]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/font_source_resolve_default_source_parameter.md
- crates/bevy_sprite/src/text2d.rs
- crates/bevy_text/src/error.rs
- crates/bevy_text/src/font.rs
- crates/bevy_text/src/font_loader.rs
- crates/bevy_text/src/lib.rs
- crates/bevy_text/src/parley_context.rs
- crates/bevy_text/src/pipeline.rs
- crates/bevy_text/src/text.rs
- crates/bevy_text/src/text_access.rs
- crates/bevy_ui/src/widget/text.rs
- crates/bevy_ui/src/widget/text_input_layout.rs
- examples/ui/text/generic_font_families.rs
- examples/ui/text/system_fonts.rs

</details>



This document provides an overview of Bevy's text rendering system, covering the core text pipeline, font management, and glyph rasterization. For detailed information on text components, styling properties, and font assets, see [Text Components and Fonts](#7.1). For text layout algorithms, shaping, and measurement integration, see [Text Layout and Measurement](#7.2). For glyph rasterization, caching via font atlases, and editable text input, see [Glyph Rasterization and Caching](#7.3). For UI-specific layout integration, see [UI Components and Layout](#6.1).

The text rendering system supports both UI text displayed in screen space and 2D world-space text. Both contexts share the underlying text pipeline (`TextPipeline`) and font management infrastructure (`FontCx` and `FontAtlasSet`), integrating with layout systems and rendering passes through standardized data structures [crates/bevy_text/src/lib.rs:15-31]().

## Text Rendering Architecture

The text system spans across `bevy_text` (core pipeline and font management), `bevy_ui` (UI text integration), and `bevy_sprite` (2D world-space text). Text shaping and layout are handled by the **Parley** library, while glyph rasterization is performed by the **Swash** library [crates/bevy_text/src/lib.rs:15-31]().

### Diagram: Text Rendering Architecture & Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["UITextComponent"]
        Sprite["Sprite2DTextComponent"]
        Span["ChildTextSpan"]
    end

    subgraph "CodeEntitySpace"
        TextComp["Text (crates/bevy_ui/src/widget/text.rs)"]
        Text2dComp["Text2d (crates/bevy_sprite/src/text2d.rs)"]
        TextSpanComp["TextSpan (crates/bevy_text/src/text.rs)"]
        Pipeline["TextPipeline (crates/bevy_text/src/pipeline.rs)"]
        ComputedBlock["ComputedTextBlock (crates/bevy_text/src/text.rs)"]
        FontContext["FontCx (crates/bevy_text/src/parley_context.rs)"]
    end

    UI --> TextComp
    Sprite --> Text2dComp
    Span --> TextSpanComp

    TextComp --> Pipeline
    Text2dComp --> Pipeline
    TextSpanComp --> Pipeline
    Pipeline --> ComputedBlock
    FontContext --> Pipeline
```

Sources: [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_ui/src/widget/text.rs:115-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/text.rs:38-69](), [crates/bevy_text/src/pipeline.rs:35-43](), [crates/bevy_text/src/parley_context.rs:36-40]()

---

## 7.1 Text Components and Fonts

Text blocks are composed of root text components (`Text` or `Text2d`) combined with optional child `TextSpan` entities, styling components (`TextFont`, `TextColor`, `LineHeight`, `LetterSpacing`), and `Font` assets loaded via `FontLoader` [crates/bevy_ui/src/widget/text.rs:70-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/font.rs:31-37](), [crates/bevy_text/src/font_loader.rs:6-9]().

For detailed documentation on component definitions, attributes, asset loaders, and font source resolution, see [Text Components and Fonts](#7.1).

Sources: [crates/bevy_ui/src/widget/text.rs:70-129](), [crates/bevy_sprite/src/text2d.rs:33-102](), [crates/bevy_text/src/font.rs:31-37](), [crates/bevy_text/src/font_loader.rs:6-9]()

---

## 7.2 Text Layout and Measurement

The `TextPipeline` resource coordinates text shaping, wrapping, alignment, and sizing [crates/bevy_text/src/pipeline.rs:35-43](). For UI elements, measurement functions integrate with Taffy layout constraints via `TextMeasureInfo`, while 2D text layout updates are executed directly in sprite update loops [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_sprite/src/text2d.rs:167-191]().

For detailed documentation on Parley integration, text shaping algorithms, measurement methods, and `ComputedTextBlock` management, see [Text Layout and Measurement](#7.2).

Sources: [crates/bevy_text/src/lib.rs:15-31](), [crates/bevy_text/src/pipeline.rs:35-43](), [crates/bevy_sprite/src/text2d.rs:167-191]()

---

## 7.3 Glyph Rasterization and Caching

Rasterized glyphs are packed into texture atlases managed by `FontAtlasSet` and `FontAtlas` [crates/bevy_text/src/font_atlas_set.rs:12-25](). Swash handles individual glyph scaling and rendering on cache misses [crates/bevy_text/src/pipeline.rs:14-25](). Additionally, user input and editable text buffers are processed through specialized text input and editing systems [crates/bevy_text/src/lib.rs:35-50]().

For detailed documentation on atlas lookup, Swash rasterization pipelines, and editable text components, see [Glyph Rasterization and Caching](#7.3).

### Diagram: Glyph Caching Pipeline Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RasterReq["GlyphRasterizationRequest"]
        AtlasCache["TextureAtlasCache"]
    end

    subgraph "CodeEntitySpace"
        SetRes["FontAtlasSet (crates/bevy_text/src/font_atlas_set.rs)"]
        AtlasStruct["FontAtlas (crates/bevy_text/src/font_atlas.rs)"]
        RasterFn["add_glyph_to_atlas (crates/bevy_text/src/font_atlas.rs)"]
    end

    RasterReq --> SetRes
    SetRes --> AtlasStruct
    SetRes -- "Miss" --> RasterFn
    RasterFn --> AtlasStruct
    AtlasStruct --> AtlasCache
```

Sources: [crates/bevy_text/src/font_atlas_set.rs:12-25](), [crates/bevy_text/src/pipeline.rs:14-25](), [crates/bevy_text/src/lib.rs:35-50]()

---

# Page: Text Components and Fonts

# Text Components and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/font_source_resolve_default_source_parameter.md
- crates/bevy_sprite/src/text2d.rs
- crates/bevy_text/src/error.rs
- crates/bevy_text/src/font.rs
- crates/bevy_text/src/font_loader.rs
- crates/bevy_text/src/lib.rs
- crates/bevy_text/src/parley_context.rs
- crates/bevy_text/src/pipeline.rs
- crates/bevy_text/src/text.rs
- crates/bevy_text/src/text_access.rs
- crates/bevy_ui/src/widget/text.rs
- crates/bevy_ui/src/widget/text_input_layout.rs
- examples/ui/text/generic_font_families.rs
- examples/ui/text/system_fonts.rs

</details>



This leaf page documents the declarative components used to define text in Bevy, including root text containers (`Text` and `Text2d`), hierarchical text spans (`TextSpan`), interactive text editing structures (`EditableText`), font property configuration (`TextFont`, `TextColor`, `TextLayout`), as well as font assets (`Font`) and loading mechanisms (`FontLoader` and `FontCx`).

---

## Purpose and Scope

Text rendering configuration in Bevy relies on a clear separation between declarative data components and imperative layout/rasterization engines. This page covers the component types that specify *what* text is rendered and *how* it is styled. For information on how text blocks are measured and shaped using `TextPipeline` and `Parley`, see [7.2 Text Layout and Measurement](). For glyph atlas allocation and rasterization via `Swash`, see [7.3 Glyph Rasterization and Caching]().

Sources: [crates/bevy_text/src/lib.rs:1-31]()

---

## Text Root Components

Bevy provides two primary root components to initialize text rendering, depending on whether the text belongs to the UI system or 2D world space:

- **`Text`**: A UI text container component that automatically injects layout requirements via the `#[require(...)]` attribute macro [crates/bevy_ui/src/widget/text.rs:114-125]().
- **`Text2d`**: A 2D world-space text component that integrates with `Transform`, `Anchor`, and sprite visibility systems [crates/bevy_sprite/src/text2d.rs:85-100]().

Both components wrap a `String` representing the root text span of a hierarchical text block [crates/bevy_ui/src/widget/text.rs:116](), [crates/bevy_sprite/src/text2d.rs:102]().

### UI Text Component Architecture

```mermaid
graph TB
  subgraph "Code Entity Space"
    Text["Text (crates/bevy_ui/src/widget/text.rs)"]
    Node["Node (crates/bevy_ui/src/layout/node.rs)"]
    TextLayout["TextLayout (crates/bevy_text/src/text.rs)"]
    TextFont["TextFont (crates/bevy_text/src/text.rs)"]
    TextColor["TextColor (crates/bevy_text/src/text.rs)"]
    ComputedTextBlock["ComputedTextBlock (crates/bevy_text/src/text.rs)"]
    ContentSize["ContentSize (crates/bevy_ui/src/geometry.rs)"]
  end

  Text -->|requires| Node
  Text -->|requires| TextLayout
  Text -->|requires| TextFont
  Text -->|requires| TextColor
  Text -->|requires| ComputedTextBlock
  Text -->|requires| ContentSize
```
*Figure 1: Component dependency graph for UI text entities managed by `bevy_ui`.*

Sources: [crates/bevy_ui/src/widget/text.rs:114-125]()

### 2D Text Component Architecture

```mermaid
graph TB
  subgraph "Code Entity Space"
    Text2d["Text2d (crates/bevy_sprite/src/text2d.rs)"]
    Transform["Transform (crates/bevy_transform/src/components/transform.rs)"]
    Anchor["Anchor (crates/bevy_sprite/src/anchor.rs)"]
    TextBounds["TextBounds (crates/bevy_text/src/bounds.rs)"]
    ComputedTextBlock["ComputedTextBlock (crates/bevy_text/src/text.rs)"]
    TextLayoutInfo["TextLayoutInfo (crates/bevy_text/src/glyph.rs)"]
  end

  Text2d -->|requires| Transform
  Text2d -->|requires| Anchor
  Text2d -->|requires| TextBounds
  Text2d -->|requires| ComputedTextBlock
  Text2d -->|requires| TextLayoutInfo
```
*Figure 2: Component dependency graph for 2D world-space text managed by `bevy_sprite`.*

Sources: [crates/bevy_sprite/src/text2d.rs:85-100]()

---

## Text Hierarchies and Spans

Complex text formatting often requires varying styles within a single block. Bevy supports hierarchical text structures where a root entity (`Text` or `Text2d`) contains child entities annotated with `TextSpan` [crates/bevy_text/src/text_access.rs:10-12]().

### TextSpan and Traversal

Child entities holding `TextSpan` extend the parent text block. The `TextReader` and `TextWriter` system parameters traverse these hierarchies recursively using a scratch buffer (`TextIterScratch`) to yield typed `TextElement` items [crates/bevy_text/src/text_access.rs:18-97]().

```mermaid
graph LR
  subgraph "ECS Hierarchy"
    Root["Text / Text2d (Root)"]
    Span1["TextSpan (Child 1)"]
    Span2["TextSpan (Child 2)"]
    Root --> Span1
    Root --> Span2
  end

  subgraph "System Pipeline"
    Reader["TextReader::iter()"]
    Pipeline["TextPipeline::update_buffer()"]
    Block["ComputedTextBlock"]
    Reader -->|Yields TextElement| Pipeline
    Pipeline -->|Populates Layout| Block
  end
```
*Figure 3: Data flow from entity hierarchy to `ComputedTextBlock` via `TextReader`.*

Sources: [crates/bevy_text/src/text_access.rs:18-157](), [crates/bevy_text/src/pipeline.rs:71-85]()

---

## Interactive Text with EditableText

The `EditableText` component enables headless, interactive text input fields, maintaining cursor positioning, selection ranges, and text modification buffers via Parley's `PlainEditor` abstraction [crates/bevy_text/src/editing.rs:3-6]().

- **Editing Actions**: Modifications are queued via `EditableText::pending_edits` as `TextEdit` commands [crates/bevy_text/src/editing.rs:121]().
- **System Processing**: The `apply_text_edits` system processes queued edits during the `PostUpdate` schedule [crates/bevy_text/src/lib.rs:139-144]().

Sources: [crates/bevy_text/src/editing.rs:90-140](), [crates/bevy_text/src/lib.rs:139-144]()

---

## Font Styling with TextFont and Properties

The `TextFont` component defines the typography rules for a given text span [crates/bevy_text/src/text.rs:372-374]().

### FontSource Resolution

The font source can be specified in multiple ways using `FontSource`:
- `FontSource::Default`: Resolves to the built-in default font data (`DEFAULT_FONT_DATA`) using the `DefaultFontSource` resource [crates/bevy_text/src/lib.rs:84-86](), [crates/bevy_text/src/font.rs:116]().
- `FontSource::Handle(Handle<Font>)`: References a specific loaded font asset [crates/bevy_text/src/font.rs:117]().
- `FontSource::Family(String)`: Direct family name matching [crates/bevy_text/src/font.rs:118]().
- `FontSource::Generic(GenericFontFamily)`: Generic CSS-like family mapping (e.g., `Serif`, `Monospace`) [crates/bevy_text/src/font.rs:134]().

When resolving handle-based fonts, `FontSource::resolve_font_family` takes a `DefaultFontSource` resource parameter to handle default fallback resolution [crates/bevy_text/src/pipeline.rs:128-135](), `[_release-content/migration-guides/font_source_resolve_default_source_parameter.md:6-8]().

Sources: [crates/bevy_text/src/font.rs:109-146](), [crates/bevy_text/src/parley_context.rs:46-65](), [crates/bevy_text/src/pipeline.rs:128-135]()

### FontSize Units

`FontSize` supports absolute and responsive sizing variants evaluated during layout computation:
- `FontSize::Px(f32)`: Absolute logical pixels.
- `FontSize::Vw(f32)` / `Vh(f32)`: Percentages of viewport width or height.
- `FontSize::Rem(f32)`: Scaled relative to the `RemSize` resource.

Sources: [crates/bevy_text/src/text.rs:472-514](), [crates/bevy_ui/src/widget/text.rs:113]()

---

## Layout and Visual Components

- **`TextLayout`**: Configures internal text alignment (`Justify`) and line-wrapping rules (`LineBreak`) [crates/bevy_text/src/text.rs:134-140]().
- **`TextColor`**: Specifies the RGBA tint applied to rendered text glyphs [crates/bevy_text/src/text.rs:576-580]().
- **`TextShadow` / `Text2dShadow`**: Adds offset drop shadows to UI and 2D text elements respectively [crates/bevy_ui/src/widget/text.rs:161-167](), [crates/bevy_sprite/src/text2d.rs:141-149]().

Sources: [crates/bevy_text/src/text.rs:134-266](), [crates/bevy_ui/src/widget/text.rs:161-167](), [crates/bevy_sprite/src/text2d.rs:141-149]()

---

## Font Assets and Loading Pipeline

Fonts are loaded asynchronously through Bevy's asset system via `FontLoader`, which parses `.ttf` and `.otf` byte streams into `Font` assets [crates/bevy_text/src/font_loader.rs:22-41]().

### Font Collection Integration

The `load_font_assets_into_font_collection` system registers loaded font assets into the global `FontCx` resource (`parley::fontique::Collection`) [crates/bevy_text/src/font.rs:54-103](). Each font is registered under both its embedded family name and an asset ID alias to ensure handles resolve deterministically [crates/bevy_text/src/font.rs:84-103]().

```mermaid
graph TB
  subgraph "Asset Pipeline"
    File["Font File (.ttf / .otf)"] -->|Loaded by| Loader["FontLoader (crates/bevy_text/src/font_loader.rs)"]
    Loader -->|Produces| Asset["Assets&lt;Font&gt; (crates/bevy_text/src/font.rs)"]
  end

  subgraph "System Registration"
    Asset -->|Tracked by| System["load_font_assets_into_font_collection()"]
    System -->|Registers into| FontCx["FontCx Resource (crates/bevy_text/src/parley_context.rs)"]
    FontCx -->|Updates| TextFont["TextFont Components"]
  end
```
*Figure 4: Font loading and registration pipeline flow.*

Sources: [crates/bevy_text/src/font.rs:48-146](), [crates/bevy_text/src/font_loader.rs:22-41](), [crates/bevy_text/src/parley_context.rs:36-43]()

---

# Page: Text Layout and Measurement

# Text Layout and Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/font_source_resolve_default_source_parameter.md
- crates/bevy_sprite/src/text2d.rs
- crates/bevy_text/src/error.rs
- crates/bevy_text/src/font.rs
- crates/bevy_text/src/font_loader.rs
- crates/bevy_text/src/lib.rs
- crates/bevy_text/src/parley_context.rs
- crates/bevy_text/src/pipeline.rs
- crates/bevy_text/src/text.rs
- crates/bevy_text/src/text_access.rs
- crates/bevy_ui/src/geometry.rs
- crates/bevy_ui/src/layout/convert.rs
- crates/bevy_ui/src/layout/layout_tree.rs
- crates/bevy_ui/src/layout/mod.rs
- crates/bevy_ui/src/lib.rs
- crates/bevy_ui/src/measurement.rs
- crates/bevy_ui/src/picking_backend.rs
- crates/bevy_ui/src/ui_node.rs
- crates/bevy_ui/src/ui_transform.rs
- crates/bevy_ui/src/update.rs
- crates/bevy_ui/src/widget/image.rs
- crates/bevy_ui/src/widget/text.rs
- crates/bevy_ui/src/widget/text_input_layout.rs
- examples/ui/layout/fixed_node.rs
- examples/ui/text/generic_font_families.rs
- examples/ui/text/system_fonts.rs

</details>



This page documents how text is measured for layout purposes and how text layout is computed in Bevy. This includes integration with the **Parley** shaping engine, the **Taffy** layout engine for UI, and the standalone layout computation for 2D text.

For information about text rendering and glyph rasterization, see [7.3 Glyph Rasterization and Caching](). For information about text components and font management, see [7.1 Text Components and Fonts]().

## Overview

Text layout and measurement in Bevy is a multi-stage process that transforms text content and styling information into positioned glyphs ready for rendering. The system uses two external libraries:
- **Parley** for text shaping (determining which glyphs to use and their positions) [crates/bevy_text/src/pipeline.rs:13-14]().
- **Taffy** for UI layout (only for `Text` components in UI) [crates/bevy_ui/src/widget/text.rs:26]().

The process differs slightly between UI text (`Text`) and 2D world text (`Text2d`):
- **UI text** requires a two-phase approach: measurement (to inform Taffy) followed by layout (after Taffy provides final bounds) [crates/bevy_ui/src/widget/text.rs:29-48]().
- **2D text** computes layout directly based on `TextBounds` and camera scale factors [crates/bevy_sprite/src/text2d.rs:167-193]().
- **Editable Text** introduces content size updates and text input layout handling to support dynamic cursor positioning and scrolling [crates/bevy_ui/src/widget/text_input_layout.rs:73-84]().

Sources: [crates/bevy_text/src/lib.rs:13-30](), [crates/bevy_ui/src/widget/text.rs:1-27](), [crates/bevy_text/src/pipeline.rs:37-46]()

## Text Layout Pipeline

The following diagram bridges the Natural Language concepts to the specific Code Entities involved in the layout process.

Title: Text Layout Data Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Input["Text Content & Styles"]
        Shaping["Glyph Shaping"]
        Measurement["Size Measurement"]
        Positioning["Glyph Positioning"]
    end

    subgraph "Code_Entity_Space"
        TextEntity["Text / Text2d / TextSpan"]
        Pipeline["TextPipeline::update_buffer"]
        MeasureInfo["TextMeasureInfo"]
        LayoutInfo["TextLayoutInfo"]
        Parley["parley::Layout"]
    end

    Input -.-> TextEntity
    Shaping -.-> Pipeline
    Measurement -.-> MeasureInfo
    Positioning -.-> LayoutInfo

    TextEntity --> Pipeline
    Pipeline --> Parley
    Parley --> MeasureInfo
    MeasureInfo --> LayoutInfo
```

Sources: [crates/bevy_text/src/pipeline.rs:48-75](), [crates/bevy_text/src/text.rs:33-69]()

## UI Text Measurement

UI text measurement is a two-phase process required by Taffy's layout algorithm. The measurement phase computes minimum and maximum content sizes without knowing the final container size. The layout phase then positions glyphs within the computed bounds.

### Measurement Phase

The measure system runs during layout computation and creates a measure function for each text node, populating the `ContentSize` component with a `NodeMeasure` that Taffy can call [crates/bevy_ui/src/widget/text.rs:1-4]().

Title: UI Text Measurement Sequence
```mermaid
sequenceDiagram
    participant TextNode as "Text Entity"
    participant MeasureSys as "measure_text_system"
    participant Pipeline as "TextPipeline"
    participant Parley as "Parley (via LayoutCx)"
    participant Taffy as "Taffy Layout Engine"
    
    TextNode->>MeasureSys: Text changed or added
    MeasureSys->>Pipeline: create_text_measure()
    Pipeline->>Parley: Shape text with min bounds
    Parley-->>Pipeline: Layout with min width
    Note over Pipeline: Calculate min_width_content_size
    Pipeline->>Parley: Shape text with unbounded
    Parley-->>Pipeline: Layout unbounded
    Note over Pipeline: Calculate max_width_content_size
    Pipeline-->>MeasureSys: TextMeasureInfo {min, max}
    MeasureSys->>TextNode: Set ContentSize with measure fn
    
    Note over Taffy: Layout computation begins
    Taffy->>TextNode: Call measure function
    TextNode->>Taffy: Return measured size
```

Sources: [crates/bevy_ui/src/widget/text.rs:1-27](), [crates/bevy_text/src/pipeline.rs:35-85]()

**Key Components:**

| Component | Purpose | File Pointer |
|-----------|---------|--------------|
| `TextNodeFlags` | Tracks whether text needs measurement or recomputation | [crates/bevy_ui/src/widget/text.rs:33-55]() |
| `TextMeasure` | Implements `Measure` trait for Taffy integration | [crates/bevy_ui/src/widget/text.rs:188-203]() |
| `ContentSize` | Wraps the measure function for Taffy | [crates/bevy_ui/src/widget/text.rs:1-4]() |

Sources: [crates/bevy_ui/src/widget/text.rs:33-55](), [crates/bevy_ui/src/widget/text.rs:188-203](), [crates/bevy_ui/src/widget/text.rs:1-4]()

### TextMeasure Implementation

The `TextMeasure` struct implements the `Measure` trait to provide dimensions to Taffy:

Title: TextMeasure Logic Flow
```mermaid
graph LR
    subgraph "Input_from_Taffy_MeasureArgs"
        Width["width: Option<f32>"]
        Height["height: Option<f32>"]
        AvailWidth["available_width: AvailableSpace"]
    end
    
    subgraph "TextMeasure_measure_Logic"
        CheckBuffer["needs_buffer()?"]
        UseMin["Use info.min.x"]
        UseMax["Use info.max.x"]
        UseAvail["Clamp to [min.x, max.x]"]
        CalcHeight["TextMeasureInfo::compute_size()"]
        UseMinY["Use info.min.y"]
        UseMaxY["Use info.max.y"]
    end
    
    subgraph "Output"
        Result["Vec2"]
    end
    
    AvailWidth -->|MinContent| UseMin
    AvailWidth -->|MaxContent| UseMax
    AvailWidth -->|Definite| UseAvail
    
    UseMin --> CheckBuffer
    UseMax --> CheckBuffer
    UseAvail --> CheckBuffer
    
    CheckBuffer -->|Yes| CalcHeight
    CheckBuffer -->|No| UseMinY
    CheckBuffer -->|No| UseMaxY
    
    CalcHeight --> Result
    UseMinY --> Result
    UseMaxY --> Result
```

Sources: [crates/bevy_ui/src/widget/text.rs:204-219]()

The `needs_buffer` check [crates/bevy_ui/src/widget/text.rs:194-203]() determines whether text wrapping calculation is needed:
- Returns `true` if height is unknown and width is constrained (text may wrap).
- Returns `false` otherwise (can use pre-computed min/max heights).

Sources: [crates/bevy_ui/src/widget/text.rs:194-203]()

### Layout Phase

After Taffy computes the final node size, the UI text rendering systems update the text layout with positioned glyphs.

**Physical vs Logical Coordinates:**
Coordinate scaling handles translation between logical (UI) and physical (rendering) spaces:
- Input: `ComputedNode.unrounded_size` in logical pixels [crates/bevy_ui/src/ui_node.rs:53-54]().
- Layout computation: Uses physical pixels scaled by the render scale factor [crates/bevy_ui/src/ui_node.rs:40-41]().
- Output: `TextLayoutInfo.size` scaled back to logical pixels [crates/bevy_ui/src/ui_node.rs:61-63]().

Sources: [crates/bevy_ui/src/ui_node.rs:40-63]()

## 2D Text Layout

Unlike UI text, 2D text (`Text2d`) does not use Taffy and computes layout directly from `TextBounds`. The `update_text2d_layout` system handles this in a single pass.

### Scale Factor Handling

2D text must handle multiple cameras with different scale factors. The system uses the maximum scale factor from all cameras viewing the entity:

1. Collect scale factors from all cameras that can see `Sprite` entities [crates/bevy_sprite/src/text2d.rs:169-175]().
2. Filter by render layer intersection [crates/bevy_sprite/src/text2d.rs:169-175]().
3. Use the maximum scale factor for layout [crates/bevy_sprite/src/text2d.rs:169-175]().

Sources: [crates/bevy_sprite/src/text2d.rs:167-200]()

## TextPipeline Methods

The `TextPipeline` resource [crates/bevy_text/src/pipeline.rs:35-43]() provides key methods for text layout:

### update_buffer

Shapes text spans into a Parley `Layout` stored in `ComputedTextBlock`.

**Process:**
1. Collect text spans and iterate over font elements [crates/bevy_text/src/pipeline.rs:71-100]().
2. Resolve font family mappings and validate sizes [crates/bevy_text/src/pipeline.rs:128-146]().
3. Push sections into the internal layout buffer [crates/bevy_text/src/pipeline.rs:159-177]().

Sources: [crates/bevy_text/src/pipeline.rs:71-177]()

### create_text_measure and update_text_layout_info

- `create_text_measure` shapes text with minimal and maximum width bounds to generate `TextMeasureInfo` for Taffy [crates/bevy_text/src/pipeline.rs:13-30]().
- `update_text_layout_info` finalizes text layout by resolving glyphs against the `FontAtlasSet` and populating `TextLayoutInfo` [crates/bevy_text/src/pipeline.rs:13-30]().

Sources: [crates/bevy_text/src/lib.rs:13-30]()

## Editable Text Measurement and Layout

The `bevy_ui` crate includes specialized logic for `EditableText` (TextInput) widgets, calculating dimensions based on visible character counts and line counts rather than full content unwrapped [crates/bevy_ui/src/widget/text_input_layout.rs:37-84]().

### Content Size for Input
The `update_editable_text_content_size` system calculates dimensions based on:
- **Visible Lines**: Multiplied by the resolved font line height [crates/bevy_ui/src/widget/text_input_layout.rs:177-179]().
- **Visible Width**: Multiplied by the advance width of the '0' character in the current font collection [crates/bevy_ui/src/widget/text_input_layout.rs:115-175]().

Sources: [crates/bevy_ui/src/widget/text_input_layout.rs:78-175]()

## Data Structures

### ComputedTextBlock

Stores the shaped text layout and metadata [crates/bevy_text/src/text.rs:38-69].

| Field | Type | Purpose |
|-------|------|---------|
| `layout` | `Layout<TextBrush>` | Parley layout with brush data [crates/bevy_text/src/text.rs:43]() |
| `entities` | `SmallVec<[TextEntity; 1]>` | Text span entity references [crates/bevy_text/src/text.rs:47]() |
| `needs_rerender` | `bool` | Triggers layout recomputation [crates/bevy_text/src/text.rs:58]() |
| `uses_viewport_sizes` | `bool` | Tracks viewport-relative font sizes [crates/bevy_text/src/text.rs:63]() |
| `uses_rem_sizes` | `bool` | Tracks rem-relative font sizes [crates/bevy_text/src/text.rs:68]() |

Sources: [crates/bevy_text/src/text.rs:38-122](), [crates/bevy_text/src/pipeline.rs:70]()

## System Architecture

The following diagram maps the Bevy systems to the data flow in the text crates, bridging natural language spaces and code entities.

Title: Text System Architecture
```mermaid
graph TD
    subgraph "bevy_text_Systems"
        Detect["detect_text_needs_rerender"]
        LoadFonts["load_font_assets_into_font_collection"]
    end

    subgraph "bevy_ui_Systems"
        MeasureUI["measure_text_system"]
        LayoutUI["text_system"]
        MeasureInput["update_editable_text_content_size"]
    end

    subgraph "bevy_sprite_Systems"
        Layout2D["update_text2d_layout"]
    end

    subgraph "Resources"
        TP["TextPipeline"]
        FCX["FontCx"]
        LCX["LayoutCx"]
    end

    Detect -->|Set needs_rerender| ComputedTextBlock
    LoadFonts -->|Register in Fontique| FCX
    MeasureUI -->|create_text_measure| TP
    LayoutUI -->|update_text_layout_info| TP
    Layout2D -->|update_buffer| TP
    MeasureInput -->|Font Metrics| FCX
```

Sources: [crates/bevy_text/src/lib.rs:127-141](), [crates/bevy_ui/src/widget/text.rs:1-27](), [crates/bevy_sprite/src/text2d.rs:167-191](), [crates/bevy_ui/src/widget/text_input_layout.rs:73-84]()

---

# Page: Glyph Rasterization and Caching

# Glyph Rasterization and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/editable_text_value.md
- crates/bevy_feathers/src/controls/color_input.rs
- crates/bevy_feathers/src/palette.rs
- crates/bevy_sprite_render/src/text2d/mod.rs
- crates/bevy_text/src/cursor.rs
- crates/bevy_text/src/editing.rs
- crates/bevy_text/src/font_atlas.rs
- crates/bevy_text/src/font_atlas_set.rs
- crates/bevy_text/src/glyph.rs
- crates/bevy_text/src/text_edit.rs
- crates/bevy_ui_widgets/src/text_input.rs
- examples/stress_tests/bevymark_3d.rs
- examples/stress_tests/many_cameras_lights.rs
- examples/stress_tests/many_gradients.rs
- examples/stress_tests/many_materials.rs
- examples/stress_tests/many_meshlet_materials.rs
- examples/stress_tests/many_text2d.rs
- examples/ui/text/ime_support.rs
- examples/ui/text/multiline_text_input.rs
- examples/ui/text/multiple_text_inputs.rs
- examples/ui/text/text_input.rs

</details>



## Purpose and Scope

This page documents Bevy's glyph rasterization and caching system, which converts font glyphs into GPU-ready textures and stores them efficiently in texture atlases. The system performs on-demand rasterization of glyphs as they are needed by the text layout system, caching the results to avoid redundant work [crates/bevy_text/src/font_atlas.rs:20-31]().

This section also covers the management of **Editable Text**, documenting the split between headless state management in `bevy_text` and the UI widget implementation in `bevy_ui_widgets`, alongside improvements to text viewport scrolling [crates/bevy_text/src/glyph.rs:1-12](), [crates/bevy_ui_widgets/src/text_input.rs:1-8]().

Sources: [crates/bevy_text/src/font_atlas.rs:20-31](), [crates/bevy_text/src/glyph.rs:1-12](), [crates/bevy_ui_widgets/src/text_input.rs:1-8]()

---

## Overview

The glyph rasterization and caching system operates on-demand during text layout. When the text pipeline needs to render a glyph, it checks if the glyph has been rasterized and cached via `FontAtlasSet::has_glyph` [crates/bevy_text/src/font_atlas_set.rs:33-36](). If not found, the system:

1. Rasterizes the glyph using the **Swash** library via `get_outlined_glyph_texture` [crates/bevy_text/src/font_atlas.rs:144-146]().
2. Allocates space in a texture atlas using `DynamicTextureAtlasBuilder` [crates/bevy_text/src/font_atlas.rs:34-34]().
3. Uploads the rasterized image to GPU memory by updating an `Image` asset via `FontAtlas::add_glyph` [crates/bevy_text/src/font_atlas.rs:94-123]().
4. Caches the atlas location in `FontAtlas` for future lookups [crates/bevy_text/src/font_atlas.rs:35-36]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CheckGlyph["CheckIfGlyphExists"]
        RasterizeGlyph["RasterizeGlyphWithSwash"]
        UpdateAtlas["AddGlyphToTextureAtlas"]
    end

    subgraph "CodeEntitySpace"
        FontAtlasSet["FontAtlasSet::has_glyph<br/>crates/bevy_text/src/font_atlas_set.rs"]
        AddGlyphToAtlas["add_glyph_to_atlas<br/>crates/bevy_text/src/font_atlas.rs"]
        FontAtlasAdd["FontAtlas::add_glyph<br/>crates/bevy_text/src/font_atlas.rs"]
        FontAtlas["FontAtlas<br/>crates/bevy_text/src/font_atlas.rs"]
        DynamicBuilder["DynamicTextureAtlasBuilder<br/>crates/bevy_text/src/font_atlas.rs"]
    end

    CheckGlyph --> FontAtlasSet
    RasterizeGlyph --> AddGlyphToAtlas
    UpdateAtlas --> FontAtlasAdd
    FontAtlasAdd --> FontAtlas
    FontAtlasAdd --> DynamicBuilder
```

**Diagram: Mapping Rasterization Concepts to Code Entities**

Sources: [crates/bevy_text/src/font_atlas_set.rs:33-36](), [crates/bevy_text/src/font_atlas.rs:32-41](), [crates/bevy_text/src/font_atlas.rs:94-123](), [crates/bevy_text/src/font_atlas.rs:138-144]()

---

## Architecture

```mermaid
graph TB
    subgraph "Cache Identification"
        FontAtlasKey["FontAtlasKey<br/>{id, index, font_size_bits,<br/>variations_hash, hinting,<br/>font_smoothing}"]
        GlyphCacheKey["GlyphCacheKey<br/>{glyph_id}"]
    end
    
    subgraph "Storage Resources"
        FontAtlasSet["FontAtlasSet<br/>HashMap&lt;FontAtlasKey, Vec&lt;FontAtlas&gt;&gt;"]
        FontAtlas1["FontAtlas<br/>- texture: Handle&lt;Image&gt;<br/>- texture_atlas: TextureAtlasLayout<br/>- glyph_to_atlas_index: HashMap"]
        DynamicBuilder["DynamicTextureAtlasBuilder"]
    end
    
    subgraph "Rasterization"
        Scaler["swash::scale::Scaler<br/>(rasterization context)"]
        SwashRender["get_outlined_glyph_texture<br/>(Swash integration)"]
    end
    
    subgraph "Output"
        GlyphAtlasInfo["GlyphAtlasInfo<br/>{texture, rect, offset}"]
        ImageAsset["Image Asset<br/>(GPU texture)"]
    end
    
    FontAtlasKey --> FontAtlasSet
    FontAtlasSet --> FontAtlas1
    FontAtlas1 --> DynamicBuilder
    FontAtlas1 --> GlyphCacheKey
    
    Scaler --> SwashRender
    SwashRender --> FontAtlas1
    
    FontAtlas1 --> GlyphAtlasInfo
    FontAtlas1 --> ImageAsset
```

**Diagram: Glyph Caching Architecture**

The system is organized around two-level caching:
*   **Font-level cache**: `FontAtlasSet` maps `FontAtlasKey` to a vector of `FontAtlas` instances [crates/bevy_text/src/font_atlas_set.rs:28-29]().
*   **Glyph-level cache**: Each `FontAtlas` maps `GlyphCacheKey` to `GlyphAtlasLocation` [crates/bevy_text/src/font_atlas.rs:36-36]().

Sources: [crates/bevy_text/src/font_atlas_set.rs:8-29](), [crates/bevy_text/src/font_atlas.rs:32-41](), [crates/bevy_text/src/font_atlas.rs:138-188]()

---

## FontAtlasKey: Font Atlas Identification

The `FontAtlasKey` struct uniquely identifies a set of font atlases for a specific font configuration [crates/bevy_text/src/font_atlas_set.rs:11-25]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `u32` | Font data ID [crates/bevy_text/src/font_atlas_set.rs:14-14]() |
| `index` | `u32` | Font data index (for font collections) [crates/bevy_text/src/font_atlas_set.rs:16-16]() |
| `font_size_bits` | `u32` | Font size as `f32::to_bits()` for HashMap compatibility [crates/bevy_text/src/font_atlas_set.rs:18-18]() |
| `variations_hash` | `u64` | Hash of normalized variation coordinates [crates/bevy_text/src/font_atlas_set.rs:20-20]() |
| `hinting` | `FontHinting` | Font hinting mode (Enabled/Disabled) [crates/bevy_text/src/font_atlas_set.rs:22-22]() |
| `font_smoothing` | `FontSmoothing` | Antialiasing method (None/AntiAliased) [crates/bevy_text/src/font_atlas_set.rs:24-24]() |

Sources: [crates/bevy_text/src/font_atlas_set.rs:12-25]()

---

## Editable Text and Text Inputs

Bevy separates the state of editable text from its UI representation. This allows the text editing logic to remain headless and usable in non-interactive contexts [crates/bevy_ui_widgets/src/text_input.rs:6-7]().

### Component Split

| Component | Crate | Role |
| :--- | :--- | :--- |
| `EditableText` | `bevy_text` | **Headless state holder**. Manages the string buffer, selection, cursor position, and pending edits [crates/bevy_text/src/editing.rs:109-132](). |
| `TextInput` | `bevy_ui_widgets` | **UI Widget**. Handles user interaction (keyboard/mouse), IME support, and accessibility [crates/bevy_ui_widgets/src/text_input.rs:69-77](). |

### Data Flow for Text Editing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputHandling["ProcessKeyboardInput"]
        StateUpdate["QueueTextEditActions"]
        ViewportSync["SyncViewportsAndLayout"]
    end

    subgraph "CodeEntitySpace"
        FocusedInputSys["on_focused_keyboard_input<br/>crates/bevy_ui_widgets/src/text_input.rs"]
        EditableTextComp["EditableText<br/>crates/bevy_text/src/editing.rs"]
        TextEditEnum["TextEdit<br/>crates/bevy_text/src/text_edit.rs"]
        SyncViewportSys["sync_editable_text_viewports<br/>crates/bevy_ui/src/widget/mod.rs"]
    end

    InputHandling --> FocusedInputSys
    FocusedInputSys --> TextEditEnum
    TextEditEnum --> EditableTextComp
    StateUpdate --> EditableTextComp
    ViewportSync --> SyncViewportSys
```

**Diagram: Editable Text Data Flow and Code Entities**

The `TextInput` widget processes raw input into `TextEdit` actions (e.g., `Copy`, `Paste`, `BackspaceWord`) via `on_focused_keyboard_input` [crates/bevy_ui_widgets/src/text_input.rs:118-165](). These are queued in `EditableText::pending_edits` and applied during `PostUpdate` by text editing systems [crates/bevy_text/src/editing.rs:123-126]().

Sources: [crates/bevy_ui_widgets/src/text_input.rs:1-165](), [crates/bevy_text/src/editing.rs:109-132]()

---

## TextViewport and Scrolling

For editable text that exceeds its visible bounds, Bevy uses `TextViewport` to manage scroll state [crates/bevy_text/src/editing.rs:121-123]().

*   **Headless Scroll**: `EditableText` contains a `viewport` field representing the visible region in logical pixels [crates/bevy_text/src/editing.rs:121-123]().
*   **Automatic Scrolling**: When the cursor moves outside the visible area, the system automatically adjusts the viewport to keep the cursor in view via editor driver logic [crates/bevy_text/src/text_edit.rs:1-12]().
*   **Layout Sync**: The `sync_editable_text_viewports` system ensures that the UI layout reflects the internal scroll state of the `EditableText` component [crates/bevy_ui_widgets/src/text_input.rs:27-27]().
*   **Viewport Size Constraints**: Layout systems resolve node height and width based on configuration properties in `EditableText` [crates/bevy_text/src/editing.rs:100-132]().

Sources: [crates/bevy_text/src/editing.rs:121-123](), [crates/bevy_text/src/text_edit.rs:1-12](), [crates/bevy_ui_widgets/src/text_input.rs:27-27]()

---

## Rasterization Details

### Font Smoothing
The system supports two font smoothing modes:
*   `FontSmoothing::AntiAliased`: Uses alpha values directly for smooth edges.
*   `FontSmoothing::None`: Uses `ImageSampler::nearest()` for sharp, pixelated text [crates/bevy_text/src/font_atlas.rs:58-60]().

### Texture Format
All glyph textures are initialized as `TextureFormat::Rgba8UnormSrgb` [crates/bevy_text/src/font_atlas.rs:50-57](). The `DynamicTextureAtlasBuilder` packs these into the atlas with a default 2-pixel padding (`GLYPH_ATLAS_PADDING`) to prevent bleeding [crates/bevy_text/src/font_atlas.rs:10-11]().

Sources: [crates/bevy_text/src/font_atlas.rs:10-11](), [crates/bevy_text/src/font_atlas.rs:50-61]()

---

## Memory Management

### Total Memory Tracking
`FontAtlasSet` tracks the total bytes used by all rasterized font images across the app by iterating through the `Image` data stored in `Assets<Image>` [crates/bevy_text/src/font_atlas_set.rs:38-49]().

### Reprocess Queue
Entities whose fonts are not yet loaded or whose layouts need deferred updates are tracked in reprocess queues to be handled in subsequent frames once the assets are ready.

Sources: [crates/bevy_text/src/font_atlas_set.rs:38-49]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_window/Cargo.toml
- crates/bevy_window/src/event.rs
- crates/bevy_window/src/lib.rs
- crates/bevy_window/src/monitor.rs
- crates/bevy_window/src/raw_handle.rs
- crates/bevy_window/src/system.rs
- crates/bevy_window/src/window.rs
- crates/bevy_winit/src/converters.rs
- crates/bevy_winit/src/lib.rs
- crates/bevy_winit/src/state.rs
- crates/bevy_winit/src/system.rs
- crates/bevy_winit/src/winit_config.rs
- crates/bevy_winit/src/winit_windows.rs
- examples/app/return_after_run.rs
- examples/input/mouse_grab.rs
- examples/ui/window_fallthrough.rs
- examples/window/monitor_info.rs
- examples/window/window_settings.rs

</details>



**Purpose**: This page introduces Bevy's platform integration layer, which provides OS-level windowing, event handling, and input management. The integration is primarily implemented through `bevy_winit`, which bridges the platform-agnostic `bevy_window` abstractions with the cross-platform `winit` library.

**Scope**: This parent page provides a high-level overview of Bevy's platform integration architecture and core initialization via `WinitPlugin`. 
- For detailed window management mechanisms, see [Window Management](#8.1). 
- For event loop implementation details, see [Event Loop and Application Lifecycle](#8.2). 
- For input system conversion and processing, see [Input Systems](#8.3). 
- For platform-specific considerations for mobile, WASM, and `no_std` targets, see [Mobile, WASM, and no_std Targets](#8.4).

---

## Architecture Overview

Bevy's platform integration follows a two-layer architecture:

1. **Platform-Agnostic Layer** (`bevy_window`): Defines abstract window concepts, events, and components that work across all platforms [crates/bevy_window/src/lib.rs:8-11]().
2. **Platform-Specific Layer** (`bevy_winit`): Implements platform integration using the `winit` library, translating between Bevy's abstractions and OS-specific windowing APIs [crates/bevy_winit/src/lib.rs:8-13]().

### Code Entity Association Diagram

This diagram bridges the conceptual layers to the specific code entities used in the Bevy codebase.

```mermaid
graph TB
    subgraph "Application Code (ECS Space)"
        UserSys["User Systems"]
        WindowComp["Window Component"]
        WindowEvents["WindowEvent Message"]
    end

    subgraph "Platform-Agnostic Layer (bevy_window)"
        WindowPlugin["WindowPlugin"]
        WindowType["Window struct"]
        CursorOptions["CursorOptions"]
        EventTypes["Event Types:<br/>WindowResized, CursorMoved, etc."]
    end

    subgraph "Platform-Specific Layer (bevy_winit)"
        WinitPlugin["WinitPlugin"]
        WinitWindows["WinitWindows resource"]
        WinitAppRunnerState["WinitAppRunnerState"]
        EventConversion["converters.rs"]
    end

    subgraph "OS Integration (winit crate)"
        EventLoop["EventLoop<WinitUserEvent>"]
        WinitWindow["winit::window::Window"]
        WinitWindowEvent["winit::event::WindowEvent"]
    end

    UserSys --> WindowComp
    UserSys --> WindowEvents

    WindowComp --> WindowType
    WindowPlugin --> WindowType
    WindowPlugin --> EventTypes

    WinitPlugin --> EventLoop
    WinitPlugin --> WinitAppRunnerState
    WinitWindows --> WinitWindow

    WinitAppRunnerState --> EventLoop
    EventConversion --> WinitWindowEvent
    EventConversion --> EventTypes

    EventLoop --> WinitWindowEvent
    WinitWindow --> WinitWindowEvent

    WinitPlugin -.uses.-> WindowPlugin
    EventConversion -.converts.-> EventTypes
```

Sources: [crates/bevy_winit/src/lib.rs:10-42](), [crates/bevy_window/src/lib.rs:8-33](), [crates/bevy_winit/src/state.rs:51-98]()

---

## WinitPlugin: The Primary Platform Interface

The `WinitPlugin` is the entry point for platform integration. It initializes the windowing system, creates the event loop, and sets up the application runner.

### Plugin Configuration Lifecycle

```mermaid
graph LR
    subgraph "WinitPlugin::build() Execution"
        Plugin["WinitPlugin { run_on_any_thread }"]
        EventLoopBuilder["EventLoop::with_user_event()"]
        PlatformConfig["Platform-specific cfg blocks"]
        Resources["init_resource::<br/>WinitMonitors, WinitSettings"]
        Runner["app.set_runner(winit_runner)"]
        Systems["add_systems(Last, ...)<br/>changed_windows, despawn_windows"]
    end

    Plugin --> EventLoopBuilder
    EventLoopBuilder --> PlatformConfig
    PlatformConfig --> Resources
    Resources --> Runner
    Runner --> Systems
```

The `WinitPlugin::build` method [crates/bevy_winit/src/lib.rs:86-172]() performs these key steps:

1. **Event Loop Creation**: Constructs a `winit::event_loop::EventLoop<WinitUserEvent>` using a builder that can be configured for multi-threaded support on Linux, Windows, and macOS [crates/bevy_winit/src/lib.rs:87-139]().
2. **Resource Initialization**: Inserts `WinitMonitors`, `WinitSettings`, and `EventLoopProxyWrapper` to allow cross-thread communication with the loop [crates/bevy_winit/src/lib.rs:153-156]().
3. **Runner Replacement**: Sets the app's runner to `winit_runner`, which manages the transition into the `winit` event loop [crates/bevy_winit/src/lib.rs:158]().
4. **System Registration**: Adds systems in the `Last` schedule to synchronize window state changes and handle cleanup [crates/bevy_winit/src/lib.rs:159-168]().

Sources: [crates/bevy_winit/src/lib.rs:86-178]()

---

## Window Management

The `bevy_window` crate provides platform-independent window management through ECS components and events, while `bevy_winit` maps these to actual OS windows.

For detailed documentation on the `Window` component structure, `WinitWindows` mapping, monitor selection, and raw handle wrappers, see [Window Management](#8.1).

Sources: [crates/bevy_window/src/window.rs:152-164](), [crates/bevy_winit/src/winit_windows.rs:28-42]()

---

## Event Loop and Application Lifecycle

The `bevy_winit` crate translates `winit` events to Bevy's platform-agnostic event types using the `ApplicationHandler` trait implemented by `WinitAppRunnerState`.

For detailed information on the `winit` event loop, update modes (Continuous vs. Reactive), application lifecycle states, and handler callbacks, see [Event Loop and Application Lifecycle](#8.2).

Sources: [crates/bevy_winit/src/state.rs:51-144](), [crates/bevy_winit/src/state.rs:146-184]()

---

## Input Systems

Bevy converts platform-specific raw events into structured input resources like `ButtonInput<KeyCode>` and message streams for mouse, keyboard, touch, and gamepad events.

For details on input event conversion (`converters.rs`), keyboard focus loss handling, and integration with `bevy_input` and `bevy_gilrs`, see [Input Systems](#8.3).

Sources: [crates/bevy_winit/src/converters.rs:1-30](), [crates/bevy_winit/src/system.rs:141-178]()

---

## Mobile, WASM, and no_std Targets

Bevy supports diverse deployment targets beyond standard desktop environments, including Android, iOS, WebAssembly (WASM), and constrained `no_std` environments.

For information on Android activity handling (`bevy_android`), WASM canvas integration and tooling, and `no_std` configuration via `bevy_platform`, see [Mobile, WASM, and no_std Targets](#8.4).

Sources: [crates/bevy_winit/src/lib.rs:129-135](), [crates/bevy_winit/src/system.rs:101-111]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_camera/src/components.rs
- crates/bevy_render/src/camera.rs
- crates/bevy_render/src/view/display_target.rs
- crates/bevy_render/src/view/mod.rs
- crates/bevy_render/src/view/window/mod.rs
- crates/bevy_render/src/view/window/screenshot.rs
- crates/bevy_window/Cargo.toml
- crates/bevy_window/src/display_target.rs
- crates/bevy_window/src/event.rs
- crates/bevy_window/src/lib.rs
- crates/bevy_window/src/monitor.rs
- crates/bevy_window/src/raw_handle.rs
- crates/bevy_window/src/system.rs
- crates/bevy_window/src/window.rs
- crates/bevy_winit/src/converters.rs
- crates/bevy_winit/src/lib.rs
- crates/bevy_winit/src/state.rs
- crates/bevy_winit/src/system.rs
- crates/bevy_winit/src/winit_config.rs
- crates/bevy_winit/src/winit_windows.rs
- examples/app/return_after_run.rs
- examples/input/mouse_grab.rs
- examples/ui/window_fallthrough.rs
- examples/window/monitor_info.rs
- examples/window/window_settings.rs

</details>



Window Management in Bevy provides platform-agnostic windowing functionality through the Entity Component System (ECS). The `bevy_window` crate defines cross-platform window abstractions as components, while `bevy_winit` integrates the `winit` library to create and manage actual OS windows [crates/bevy_window/src/lib.rs:8-14](), [crates/bevy_winit/src/lib.rs:8-13](). This system bridges Bevy's ECS architecture with the underlying windowing system, allowing windows to be created, configured, and destroyed as ECS entities.

For information about the event loop and application lifecycle, see [Event Loop and Application Lifecycle (8.2)](). For input handling, see [Input Systems (8.3)]().

## Architecture Overview

Window management consists of two layers: the platform-agnostic `bevy_window` layer and the `winit`-based implementation layer in `bevy_winit`.

Title: Window Management Architecture
```mermaid
graph TB
    subgraph "Application"
        App["App"] --> UserCode["UserCode"]
        UserCode --> WindowComponent["Window"]
    end
    
    subgraph "bevy_window"
        WindowComponent --> CursorOptions["CursorOptions"]
        WindowPlugin["WindowPlugin"] --> PrimaryWindow["PrimaryWindow"]
        WindowPlugin --> WindowEvents["WindowEvent"]
        WindowEvents --> WindowCreated["WindowCreated"]
        WindowEvents --> WindowResized["WindowResized"]
    end
    
    subgraph "bevy_winit"
        WinitPlugin["WinitPlugin"] --> WinitRunner["winit_runner"]
        WinitWindows["WinitWindows"] --> WindowId["WindowId"]
        CreateWindow["create_windows"] --> WinitWindows
        ChangedWindows["changed_windows"] --> WinitWindows
        WinitAppRunnerState["WinitAppRunnerState"] --> ApplicationHandler["ApplicationHandler"]
    end
    
    subgraph "bevy_render"
        RawHandleWrapper["RawHandleWrapper"] --> WindowRenderPlugin["WindowRenderPlugin"]
        WindowRenderPlugin --> ExtractedWindow["ExtractedWindow"]
    end
    
    WinitRunner --> WinitAppRunnerState
    ApplicationHandler --> CreateWindow
    CreateWindow --> RawHandleWrapper
    WinitWindows --> WinitWindowStruct["winit::window::Window"]
```
Sources: [crates/bevy_window/src/lib.rs:8-154](), [crates/bevy_winit/src/lib.rs:8-157](), [crates/bevy_winit/src/winit_windows.rs:28-42](), [crates/bevy_render/src/view/window/mod.rs:30-115]()

## Window Component and Resolution

The `Window` component (`crates/bevy_window/src/window.rs`) is the primary ECS interface for window management. Each window corresponds to an entity with a `Window` component. Modifying this component synchronizes changes to the underlying OS window [crates/bevy_window/src/window.rs:121-133]().

### Core Window Properties

| Property | Type | Description |
|----------|------|-------------|
| `title` | `String` | Window title text. Defaults to "App" or exe name [crates/bevy_window/src/window.rs:28-41]() |
| `resolution` | `WindowResolution` | Logical/physical size and scale factor [crates/bevy_window/src/window.rs:172]() |
| `position` | `WindowPosition` | Window placement (Automatic/Centered/At) [crates/bevy_window/src/window.rs:170]() |
| `mode` | `WindowMode` | Windowed/Fullscreen/BorderlessFullscreen [crates/bevy_window/src/window.rs:168]() |
| `present_mode` | `PresentMode` | VSync settings (e.g., `AutoVsync`, `Mailbox`) [crates/bevy_window/src/window.rs:166]() |
| `resizable` | `bool` | Whether window can be resized [crates/bevy_winit/src/winit_windows.rs:120]() |
| `decorations` | `bool` | Show OS window decorations [crates/bevy_winit/src/winit_windows.rs:122]() |
| `transparent` | `bool` | Window background transparency [crates/bevy_winit/src/winit_windows.rs:123]() |
| `focused` | `bool` | Current focus state [crates/bevy_winit/src/winit_windows.rs:124]() |
| `visible` | `bool` | Window visibility [examples/window/window_settings.rs:36]() |
| `window_theme` | `Option<WindowTheme>` | Preferred color theme (Light/Dark) [crates/bevy_winit/src/winit_windows.rs:119]() |
| `window_level` | `WindowLevel` | Window stacking order (Normal/AlwaysOnTop/AlwaysOnBottom) [crates/bevy_winit/src/winit_windows.rs:118]() |
| `enabled_buttons` | `EnabledButtons` | Control buttons (minimize, maximize, close) availability [crates/bevy_winit/src/winit_windows.rs:121]() |

Sources: [crates/bevy_window/src/window.rs:164-182](), [crates/bevy_winit/src/winit_windows.rs:118-124](), [examples/window/window_settings.rs:36]()

### Window Resolution System

`WindowResolution` manages the relationship between logical pixels (UI coordinates) and physical pixels (actual screen pixels). The scale factor can be explicitly overridden or derived from the OS monitor DPI, and is applied back to physical sizes via `set_scale_factor_and_apply_to_physical_size` [crates/bevy_winit/src/system.rs:84-87]().

Sources: [crates/bevy_window/src/window.rs:172](), [crates/bevy_winit/src/system.rs:84-87]()

## Window Creation Lifecycle

Windows are created by spawning entities with a `Window` component. The `create_windows` system detects newly added `Window` components and instantiates corresponding OS windows via `winit` [crates/bevy_winit/src/system.rs:49-62]().

### Creation Flow

Title: Window Creation Sequence
```mermaid
sequenceDiagram
    participant UserCode as "UserCode"
    participant World as "World"
    participant WinitRunner as "winit_runner"
    participant CreateWindows as "create_windows"
    participant WinitWindows as "WinitWindows"
    
    UserCode->>World: "Spawn(Window)"
    Note over WinitRunner: "Event Loop Wakeup"
    WinitRunner->>CreateWindows: "Call create_windows"
    CreateWindows->>WinitWindows: "create_window()"
    WinitWindows-->>CreateWindows: "WindowWrapper"
    CreateWindows->>World: "Insert(RawHandleWrapper)"
    CreateWindows->>World: "Write(WindowCreated)"
```
Sources: [crates/bevy_winit/src/lib.rs:171-172](), [crates/bevy_winit/src/system.rs:49-137](), [crates/bevy_winit/src/winit_windows.rs:56-66]()

### Platform-Specific Attributes
Creation attributes are extended per-platform within `WinitWindows::create_window`:
- **macOS**: Respects `Window::focused` on startup. The `EventLoopBuilder` uses `with_activate_ignoring_other_apps` based on initial focus [crates/bevy_winit/src/lib.rs:108-121](). During creation, `focus_window()` is invoked if `window.focused` is true [crates/bevy_winit/src/system.rs:125-131](). Additional configurations include `with_movable_by_window_background`, `with_fullsize_content_view`, and `with_has_shadow` [crates/bevy_winit/src/winit_windows.rs:135-147]().
- **Windows**: Configures `with_skip_taskbar` and `with_clip_children` [crates/bevy_winit/src/winit_windows.rs:126-133]().
- **iOS**: Configures gesture recognizers like `recognize_pinch_gesture` and `recognize_pan_gesture` [crates/bevy_winit/src/system.rs:113-123]().
- **Web**: Supports `fit_canvas_to_parent` to automatically size canvas elements relative to parent containers [crates/bevy_winit/src/system.rs:103-111]().

Sources: [crates/bevy_winit/src/lib.rs:108-121](), [crates/bevy_winit/src/system.rs:103-131](), [crates/bevy_winit/src/winit_windows.rs:126-147]()

## WinitWindows State Management

`WinitWindows` is the central resource mapping Bevy ECS entities to `winit` window instances. Because `winit` window handles are `!Send` on certain platforms, this resource is wrapped in thread-local storage via `WINIT_WINDOWS` [crates/bevy_winit/src/lib.rs:55-59]().

### WinitWindows Fields
- `windows`: Stores `WindowWrapper<WinitWindow>` indexed by `WindowId` [crates/bevy_winit/src/winit_windows.rs:33]().
- `entity_to_winit`: Maps ECS `Entity` to `WindowId` [crates/bevy_winit/src/winit_windows.rs:35]().
- `winit_to_entity`: Maps `WindowId` back to ECS `Entity` [crates/bevy_winit/src/winit_windows.rs:37]().

Sources: [crates/bevy_winit/src/lib.rs:55-59](), [crates/bevy_winit/src/winit_windows.rs:28-42]()

## Window Synchronization

The `changed_windows` system running in `Last` synchronizes modifications made to the `Window` component back to the underlying `winit` window state [crates/bevy_winit/src/lib.rs:159-168]().

### Synchronization Logic
- **Title**: Synchronized via `set_title` when properties diverge.
- **Mode**: Transitions between `Windowed`, `Fullscreen`, and `BorderlessFullscreen`.
- **Resolution**: Adjusts physical dimensions using logical resolution and scale factors.
- **Visibility & Theme**: Updates OS-level visibility and preferred color themes (`WindowTheme`).

Sources: [crates/bevy_winit/src/lib.rs:159-168](), [crates/bevy_winit/src/system.rs:49-137]()

## GPU Surface Access via RawHandleWrapper

For the rendering engine (`bevy_render`) to interface with the OS window surface, Bevy uses `RawHandleWrapper` (`crates/bevy_window/src/raw_handle.rs`). This component holds the raw window and display handles required to construct a `wgpu::Surface` [crates/bevy_window/src/raw_handle.rs:1-25]().

### Handle Lifecycle
1. **Creation**: During `create_windows`, a `RawHandleWrapper` is created from the underlying `winit` window handle and inserted into the window entity [crates/bevy_winit/src/system.rs:94-99]().
2. **Extraction**: `WindowRenderPlugin` extracts window state and handles into `ExtractedWindow` for the render world [crates/bevy_render/src/view/window/mod.rs:30-115]().

Sources: [crates/bevy_window/src/raw_handle.rs:1-40](), [crates/bevy_winit/src/system.rs:94-99](), [crates/bevy_render/src/view/window/mod.rs:30-115]()

## Monitors

The `WinitMonitors` resource tracks available physical displays reported by `winit`, while `create_monitors` synchronizes monitor entities in the Bevy world [crates/bevy_winit/src/winit_monitors.rs:1-15](), [crates/bevy_winit/src/system.rs:180-185](). This data is used to resolve monitor selections for fullscreen modes and window positioning.

Sources: [crates/bevy_winit/src/winit_monitors.rs:1-15](), [crates/bevy_winit/src/system.rs:180-185]()

## Primary Window and WindowPlugin

The `WindowPlugin` initializes global window configuration, message channels, and optionally spawns the primary window upon application startup [crates/bevy_window/src/lib.rs:67-151]().

### WindowPlugin Configuration Options
- `primary_window`: Optional `Window` configuration for the default primary window entity [crates/bevy_window/src/lib.rs:78]().
- `exit_condition`: Controls application termination behavior (e.g., `ExitCondition::OnAllClosed`, `ExitCondition::OnPrimaryClosed`) [crates/bevy_window/src/lib.rs:104]().
- `close_when_requested`: Automatically handles OS close requests by despawning windows when the close button is triggered [crates/bevy_window/src/lib.rs:111]().

Sources: [crates/bevy_window/src/lib.rs:55-176]()

## Window Events and Messages

Bevy translates raw `winit` event loop events into typed ECS messages published through message readers/writers in `bevy_window` [crates/bevy_window/src/lib.rs:118-137]().

| Bevy Message | Description |
|--------------|-------------|
| `WindowCreated` | Fired when a new window is fully initialized [crates/bevy_window/src/event.rs:77]() |
| `WindowResized` | Fired when logical dimensions change [crates/bevy_window/src/event.rs:39]() |
| `WindowCloseRequested` | Fired when the user requests closing the window [crates/bevy_window/src/event.rs:103]() |
| `WindowFocused` | Fired when OS focus state changes [crates/bevy_window/src/event.rs:228]() |
| `CursorMoved` | Fired when the mouse cursor moves within a window [crates/bevy_window/src/event.rs:192]() |

Sources: [crates/bevy_window/src/event.rs:27-195](), [crates/bevy_window/src/system.rs:20-135]()

---

# Page: Event Loop and Application Lifecycle

# Event Loop and Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/example-run/ambiguity_detection.ron
- .github/example-run/testbed_2d.ron
- .github/example-run/testbed_3d.ron
- crates/bevy_app/src/schedule_runner.rs
- crates/bevy_dev_tools/src/ci_testing/config.rs
- crates/bevy_dev_tools/src/ci_testing/mod.rs
- crates/bevy_dev_tools/src/ci_testing/systems.rs
- crates/bevy_window/Cargo.toml
- crates/bevy_window/src/event.rs
- crates/bevy_window/src/lib.rs
- crates/bevy_window/src/monitor.rs
- crates/bevy_window/src/raw_handle.rs
- crates/bevy_window/src/system.rs
- crates/bevy_window/src/window.rs
- crates/bevy_winit/src/converters.rs
- crates/bevy_winit/src/lib.rs
- crates/bevy_winit/src/state.rs
- crates/bevy_winit/src/system.rs
- crates/bevy_winit/src/winit_config.rs
- crates/bevy_winit/src/winit_windows.rs
- examples/app/custom_loop.rs
- examples/app/headless.rs
- examples/app/return_after_run.rs
- examples/ecs/ecs_guide.rs
- examples/input/mouse_grab.rs
- examples/testbed/helpers.rs
- examples/ui/window_fallthrough.rs
- examples/window/monitor_info.rs
- examples/window/window_settings.rs
- tests/ecs/ambiguity_detection.rs

</details>



This document describes the integration between Bevy's application framework and the operating system's event loop via the `winit` library. It explains how platform events are processed, when the application updates, and the lifecycle states an application transitions through. For window management details, see [Window Management](#8.1). For input event conversion specifics, see [Input Systems](#8.3).

Sources: [crates/bevy_winit/src/lib.rs:8-13](), [crates/bevy_winit/src/lib.rs:81-168](), [crates/bevy_winit/src/state.rs:53-101]()

## Overview

The `bevy_winit` crate provides the bridge between Bevy's ECS-driven logic and the operating system's event loop via the `winit` library. The [`WinitPlugin`] replaces Bevy's default runner with `winit_runner`, which constructs a `winit::event_loop::EventLoop` and implements the `ApplicationHandler` trait via the internal [`WinitAppRunnerState`]. This handler receives events from the operating system, converts them to Bevy events, and determines when to update the application based on the configured [`UpdateMode`].

Sources: [crates/bevy_winit/src/lib.rs:8-13](), [crates/bevy_winit/src/lib.rs:81-168](), [crates/bevy_winit/src/state.rs:53-101]()

## Event Loop Integration

The [`WinitPlugin`] creates the `EventLoop` during plugin build and sets it as the application runner. The event loop is platform-specific and may have special requirements depending on the target OS.

### Runner Initialization Diagram

Title: "WinitPlugin Runner Initialization and Event Loop Flow"

```mermaid
graph TB
    subgraph "Plugin Build Phase"
        WinitPlugin_build["WinitPlugin::build()"] --> EventLoopBuilder_build["EventLoopBuilder::with_user_event()"]
        EventLoopBuilder_build --> App_set_runner["app.set_runner()"]
    end
    
    subgraph "Runner Execution"
        winit_runner["winit_runner()"] --> WinitAppRunnerState_new["WinitAppRunnerState::new()"]
        WinitAppRunnerState_new --> event_loop_run_app["event_loop.run_app()"]
    end
    
    subgraph "Event Processing (ApplicationHandler)"
        WinitAppRunnerState_impl["WinitAppRunnerState"] --> new_events["new_events()"]
        WinitAppRunnerState_impl --> resumed["resumed()"]
        WinitAppRunnerState_impl --> window_event["window_event()"]
        WinitAppRunnerState_impl --> about_to_wait["about_to_wait()"]
    end
```

Sources: [crates/bevy_winit/src/lib.rs:86-158](), [crates/bevy_winit/src/state.rs:53-129](), [crates/bevy_winit/src/state.rs:146-178]()

### Platform-Specific Event Loop Configuration

The event loop builder is configured differently depending on the target platform. Some platforms support running the event loop on any thread, while others (like macOS or Android) have specific platform extensions.

| Platform | Configuration Method | Purpose |
|----------|---------------------|---------|
| Linux (X11) | `with_any_thread()` | Allows running outside main thread [crates/bevy_winit/src/lib.rs:98-98]() |
| Linux (Wayland) | `with_any_thread()` | Allows running outside main thread [crates/bevy_winit/src/lib.rs:105-105]() |
| Windows | `with_any_thread()` | Allows running outside main thread [crates/bevy_winit/src/lib.rs:126-126]() |
| Android | `with_android_app()` | Requires Android app handle from `bevy_android` [crates/bevy_winit/src/lib.rs:133-134]() |
| macOS | `with_activate_ignoring_other_apps()` | Controls app activation focus on startup [crates/bevy_winit/src/lib.rs:120-120]() |

Sources: [crates/bevy_winit/src/lib.rs:86-135]()

## WinitAppRunnerState Structure

The [`WinitAppRunnerState`] maintains all state needed to drive the application according to winit events and the configured update mode.

Title: "WinitAppRunnerState Class Diagram"

```mermaid
classDiagram
    class WinitAppRunnerState {
        -App app
        -Option~AppExit~ app_exit
        -UpdateMode update_mode
        -bool window_event_received
        -bool device_event_received
        -bool user_event_received
        -bool redraw_requested
        -bool ran_update_since_last_redraw
        -bool wait_elapsed
        -u32 startup_forced_updates
        -AppLifecycle lifecycle
        -AppLifecycle previous_lifecycle
        -Vec~bevy_window::WindowEvent~ bevy_window_events
        -Vec~RawWinitWindowEvent~ raw_winit_events
        -Vec~(Entity, Modifiers)~ pending_modifiers
        -SystemState windows_system_state
        -Option~Instant~ scheduled_tick_start
        +new(app: App) WinitAppRunnerState
        +reset_on_update()
        +world() &World
        +world_mut() &mut World
    }
    
    class ApplicationHandler {
        <<trait>>
        +new_events(event_loop, cause)
        +resumed(event_loop)
        +user_event(event_loop, event)
        +window_event(event_loop, window_id, event)
        +device_event(event_loop, device_id, event)
        +about_to_wait(event_loop)
        +suspended(event_loop)
        +exiting(event_loop)
    }
    
    WinitAppRunnerState ..|> ApplicationHandler : implements
```

Sources: [crates/bevy_winit/src/state.rs:53-128](), [crates/bevy_winit/src/state.rs:146-178]()

### State Flags

The state maintains several boolean flags to track what has happened since the last update:

- **window_event_received**: Set when any `WindowEvent` arrives [crates/bevy_winit/src/state.rs:61-61]()
- **device_event_received**: Set when any `DeviceEvent` arrives [crates/bevy_winit/src/state.rs:62-63]()
- **user_event_received**: Set when a user event is sent via the event loop proxy [crates/bevy_winit/src/state.rs:64-65]()
- **redraw_requested**: Set when the app or OS requests a redraw [crates/bevy_winit/src/state.rs:66-67]()
- **ran_update_since_last_redraw**: Prevents multiple updates per frame in reactive mode [crates/bevy_winit/src/state.rs:68-69]()
- **wait_elapsed**: Set when the wait timer expires in reactive mode [crates/bevy_winit/src/state.rs:70-71]()

These flags are reset at the start of each update cycle via `reset_on_update()`.

Sources: [crates/bevy_winit/src/state.rs:61-71](), [crates/bevy_winit/src/state.rs:131-135]()

## ApplicationHandler Implementation

The `ApplicationHandler` implementation in [`WinitAppRunnerState`] defines callbacks invoked by winit at various points in the event loop lifecycle.

### Lifecycle Sequence

Title: "Winit ApplicationHandler Execution Sequence"

```mermaid
sequenceDiagram
    participant EventLoop as "winit::EventLoop"
    participant Handler as "WinitAppRunnerState"
    participant BevyApp as "bevy_app::App"
    participant Systems as "Bevy Systems"
    
    EventLoop->>Handler: "new_events(StartCause)"
    Note over Handler: Check wait_elapsed<br/>Tick task pools if plugins loading
    
    loop For each event
        alt Window Event
            EventLoop->>Handler: "window_event(window_id, event)"
            Note over Handler: Convert to Bevy events<br/>Store in bevy_window_events
        else Device Event
            EventLoop->>Handler: "device_event(device_id, event)"
            Note over Handler: Store DeviceEvent
        else User Event
            EventLoop->>Handler: "user_event(WinitUserEvent)"
            Note over Handler: Handle WakeUp/WindowAdded
        end
    end
    
    EventLoop->>Handler: "about_to_wait()"
    Note over Handler: Create monitors<br/>Decide if should update
    
    alt Should Update
        Handler->>BevyApp: "app.update()"
        BevyApp->>Systems: Run all schedules
        Systems-->>BevyApp: Complete
        Note over Handler: Send accumulated events<br/>Check for app_exit
    end
    
    alt Should Exit
        Handler->>EventLoop: "event_loop.exit()"
    else Continue
        Handler->>EventLoop: Set ControlFlow
    end
```

Sources: [crates/bevy_winit/src/state.rs:146-178]()

### new_events Method

Called at the start of each event batch. Handles plugin initialization and checks whether enough time has elapsed for the next update.

**Key responsibilities:**
1. Tick global task pools if plugins are still loading [crates/bevy_winit/src/state.rs:157-158]()
2. Finish and cleanup plugins once they're ready [crates/bevy_winit/src/state.rs:159-162]()
3. Determine `wait_elapsed` based on the `StartCause` [crates/bevy_winit/src/state.rs:166-177]()

Sources: [crates/bevy_winit/src/state.rs:146-178]()

### window_event Method

Processes individual window events from winit, converting them into Bevy window and input events.

Sources: [crates/bevy_winit/src/state.rs:146-445](), [crates/bevy_winit/src/converters.rs:18-30]()

### about_to_wait Method

Called when winit has processed all pending events and is about to wait for more. This is where the application decides whether to update.

**Key responsibilities:**
1. Synchronize monitor entities via `create_monitors()` [crates/bevy_winit/src/system.rs:180-185]()
2. Determine if an update should occur based on current settings and events [crates/bevy_winit/src/state.rs:523-573]()

Sources: [crates/bevy_winit/src/system.rs:180-185](), [crates/bevy_winit/src/state.rs:523-573]()

## Update Modes

The [`WinitSettings`] resource controls when the application updates via the [`UpdateMode`] enum.

### UpdateMode Variants

| Mode | Description | When App Updates |
|------|-------------|------------------|
| `Continuous` | Updates every frame | Always [crates/bevy_winit/src/winit_config.rs:87-87]() |
| `Reactive { wait, .. }` | Updates only when necessary | On events or after `wait` duration [crates/bevy_winit/src/winit_config.rs:88-108]() |

The update mode can change based on window focus via [`WinitSettings::update_mode()`].

Sources: [crates/bevy_winit/src/winit_config.rs:5-11](), [crates/bevy_winit/src/winit_config.rs:64-69]()

## Application Lifecycle States

The `AppLifecycle` enum represents the application's current lifecycle state, managing active updates during pauses and resumes.

Title: "App Lifecycle State Machine"

```mermaid
stateDiagram-v2
    [*] --> Idle: "Application Created"
    Idle --> WillResume: "resumed() called"
    WillResume --> Running: "Update with AppLifecycle::Running"
    Running --> WillSuspend: "suspended() called"
    WillSuspend --> Suspended: "Update with AppLifecycle::Suspended"
    Suspended --> WillResume: "resumed() called"
    
    note right of Idle
        App not started yet
        Not updating
    end note
    
    note right of Running
        Normal operation
        Updates every frame/event
    end note
    
    note right of WillSuspend
        One frame to save state
        before suspension
    end note
    
    note right of Suspended
        App paused in background
        Not updating
    end note
    
    note right of WillResume
        One frame to restore state
        before full resume
    end note
```

Sources: [crates/bevy_window/src/event.rs:1-137](), [crates/bevy_winit/src/state.rs:180-195]()

## User Event Proxy and Custom/Headless Loops

The `EventLoopProxyWrapper` allows sending custom events to wake the event loop from other threads. For headless applications or custom loop runners, Bevy applications can be executed without `bevy_winit` using standard schedule runners or custom `app.run()` implementations.

Sources: [crates/bevy_winit/src/lib.rs:141-156](), [crates/bevy_winit/src/state.rs:146-203]()

---

# Page: Input Systems

# Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_gilrs/src/converter.rs
- crates/bevy_gilrs/src/gilrs_system.rs
- crates/bevy_gilrs/src/lib.rs
- crates/bevy_gilrs/src/rumble.rs
- crates/bevy_input/Cargo.toml
- crates/bevy_input/src/axis.rs
- crates/bevy_input/src/button_input.rs
- crates/bevy_input/src/gamepad.rs
- crates/bevy_input/src/gestures.rs
- crates/bevy_input/src/keyboard.rs
- crates/bevy_input/src/lib.rs
- crates/bevy_input/src/mouse.rs
- crates/bevy_input/src/touch.rs
- examples/input/gamepad_input.rs
- examples/input/gamepad_input_events.rs
- examples/input/gamepad_rumble.rs
- examples/input/mouse_input.rs
- examples/tools/gamepad_viewer.rs

</details>



The purpose of this page is to document Bevy's input event conversion and handling architecture across keyboard, mouse, gamepad, and touch input devices via the `bevy_input` and `bevy_gilrs` crates.

Sources: [crates/bevy_input/src/lib.rs:9-14](), [crates/bevy_input/src/lib.rs:100-167]()

---

## Input Architecture Overview

Input handling in Bevy follows a multi-stage pipeline running within the `PreUpdate` schedule:
1.  **Event Capture**: Platform-native events are captured by window backends or `bevy_gilrs::gilrs_event_system` [crates/bevy_gilrs/src/lib.rs:109-111]().
2.  **Conversion**: Native events are mapped to Bevy-specific message types (e.g., `KeyboardInput`, `MouseButtonInput`, `RawGamepadEvent`) [crates/bevy_input/src/lib.rs:113-165]().
3.  **State Update**: Systems in the `InputSystems` system set read these messages to update persistent resources like `ButtonInput<T>` and `Axis<T>` [crates/bevy_input/src/lib.rs:104-165]().
4.  **Consumption**: User systems query these resources or read the messages to implement game logic.

Title: "From Hardware to ECS Resources"
```mermaid
graph TD
    subgraph HardwareLayer["Hardware Layer"]
        HW_KBD["Keyboard"]
        HW_MSE["Mouse"]
        HW_GPD["Gamepad(gilrs)"]
    end

    subgraph PlatformIntegration["Platform Integration"]
        WinitRunner["bevy_winit::state::winit_runner"]
        GilrsSystem["bevy_gilrs::gilrs_system::gilrs_event_system"]
    end

    subgraph BevyMessageEvents["Bevy Message Events"]
        Msg_Kbd["KeyboardInput"]
        Msg_Mse["MouseButtonInput"]
        Msg_Gpd["RawGamepadEvent"]
    end

    subgraph InputResources["Input Resources (bevy_input)"]
        Res_Kbd_KeyCode["ButtonInput<KeyCode>"]
        Res_Kbd_Key["ButtonInput<Key>"]
        Res_Mse["ButtonInput<MouseButton>"]
        Res_Gpd_Btn["ButtonInput<GamepadButton>"]
        Res_Gpd_Axis["Axis<GamepadAxis>"]
    end

    HW_KBD --> WinitRunner
    HW_MSE --> WinitRunner
    HW_GPD --> GilrsSystem

    WinitRunner --> Msg_Kbd
    WinitRunner --> Msg_Mse
    GilrsSystem --> Msg_Gpd

    Msg_Kbd --> KbdSys["bevy_input::keyboard::keyboard_input_system"]
    Msg_Mse --> MseSys["bevy_input::mouse::mouse_button_input_system"]
    Msg_Gpd --> GpdSys["bevy_input::gamepad::gamepad_event_processing_system"]
    
    KbdSys --> Res_Kbd_KeyCode
    KbdSys --> Res_Kbd_Key
    MseSys --> Res_Mse
    GpdSys --> Res_Gpd_Btn
    GpdSys --> Res_Gpd_Axis
```
Sources: [crates/bevy_input/src/lib.rs:101-167](), [crates/bevy_input/src/keyboard.rs:90-141](), [crates/bevy_gilrs/src/gilrs_system.rs:38-113]()

---

## Keyboard Handling

Keyboard input is processed via the `KeyboardInput` message, which contains both the physical location of the key (`KeyCode`) and its locale-aware logical meaning (`Key`) [crates/bevy_input/src/keyboard.rs:111-141]().

### Key Resources
- `ButtonInput<KeyCode>`: Tracks the physical state of keys independent of layout [crates/bevy_input/src/lib.rs:115-115]().
- `ButtonInput<Key>`: Tracks the logical state taking keyboard layout into account [crates/bevy_input/src/lib.rs:116-116]().

### Focus Management
When a window loses focus, Bevy automatically clears pressed keys to prevent "stuck" inputs. The `KeyboardFocusLost` message is used to signal that the input system should reset its internal state [crates/bevy_input/src/keyboard.rs:149-160](). 

Sources: [crates/bevy_input/src/keyboard.rs:111-160](), [crates/bevy_input/src/lib.rs:113-118]()

---

## Mouse Handling

Mouse input is split into discrete button clicks and continuous motion/scrolling.

### Mouse Systems and Resources
- `MouseButtonInput`: Message for clicks [crates/bevy_input/src/mouse.rs:46-53]().
- `ButtonInput<MouseButton>`: Resource for checking button states [crates/bevy_input/src/lib.rs:126-126]().
- `AccumulatedMouseMotion`: A resource that sums all `MouseMotion` messages within a single frame [crates/bevy_input/src/lib.rs:123-123]().
- `AccumulatedMouseScroll`: A resource that sums all `MouseWheel` messages [crates/bevy_input/src/lib.rs:124-124]().

Title: "Mouse Input Entity Space"
```mermaid
graph LR
    subgraph Events["Messages (bevy_input::mouse)"]
        MseBtn["MouseButtonInput"]
        MseMot["MouseMotion"]
        MseWhl["MouseWheel"]
    end

    subgraph Systems["Systems (bevy_input::mouse)"]
        BtnSys["bevy_input::mouse::mouse_button_input_system"]
        MotSys["bevy_input::mouse::accumulate_mouse_motion_system"]
        WhlSys["bevy_input::mouse::accumulate_mouse_scroll_system"]
    end

    subgraph Resources["Resources (bevy_input::mouse)"]
        ResBtn["ButtonInput<MouseButton>"]
        ResMot["AccumulatedMouseMotion"]
        ResWhl["AccumulatedMouseScroll"]
    end

    MseBtn --> BtnSys
    BtnSys --> ResBtn
    MseMot --> MotSys
    MotSys --> ResMot
    MseWhl --> WhlSys
    WhlSys --> ResWhl
```
Sources: [crates/bevy_input/src/lib.rs:120-135](), [crates/bevy_input/src/mouse.rs:46-210]()

---

## Gamepad Handling

Gamepad support is provided by the `bevy_input` crate, integrated via the `bevy_gilrs` plugin which wraps the `gilrs` library for cross-platform support.

### Gamepad Plugin and Initialization
The `GilrsPlugin` initializes the `gilrs` library and sets up systems for event processing and rumble. It attempts to build a `Gilrs` instance and, if successful, inserts it as a resource along with `GilrsGamepads` and `RunningRumbleEffects` [crates/bevy_gilrs/src/lib.rs:90-115]().

### Connection and Events
Gamepads are mapped to ECS entities via `GilrsGamepads` [crates/bevy_gilrs/src/lib.rs:62-80]().
- `GamepadConnectionEvent`: Tracks when a gamepad is connected or disconnected [crates/bevy_input/src/gamepad.rs:159-164](). Emitted by `gilrs_event_system` [crates/bevy_gilrs/src/gilrs_system.rs:60-70]().
- `RawGamepadEvent`: Unfiltered events from the hardware, including `RawGamepadButtonChangedEvent` and `RawGamepadAxisChangedEvent` [crates/bevy_input/src/gamepad.rs:73-80](). Produced by `gilrs_event_system` [crates/bevy_gilrs/src/gilrs_system.rs:89-107]().
- `GamepadEvent`: A higher-level event type encapsulating `Connection`, `Button`, or `Axis` events when relative in-frame ordering matters [crates/bevy_input/src/gamepad.rs:35-53]().

### Rumble Support
Rumble is handled via `GamepadRumbleRequest` [crates/bevy_input/src/gamepad.rs:152](). The `play_gilrs_rumble` system reads requests and manages `RunningRumbleEffects` [crates/bevy_gilrs/src/rumble.rs:132-169](). It converts Bevy's `GamepadRumbleIntensity` (`f32` range from `0.0` to `1.0`) to Gilrs' `u16` magnitudes [crates/bevy_gilrs/src/rumble.rs:47-49]().

Title: "Gamepad Input and Rumble Flow"
```mermaid
graph TD
    subgraph bevy_gilrs["bevy_gilrs Crate"]
        GilrsPlugin["bevy_gilrs::GilrsPlugin::build"]
        GilrsRes["Gilrs (Resource)"]
        GilrsGamepadsRes["bevy_gilrs::GilrsGamepads (Resource)"]
        RunningRumbleEffectsRes["bevy_gilrs::rumble::RunningRumbleEffects (Resource)"]
        GilrsEventStartupSys["bevy_gilrs::gilrs_system::gilrs_event_startup_system"]
        GilrsEventSys["bevy_gilrs::gilrs_system::gilrs_event_system"]
        PlayGilrsRumbleSys["bevy_gilrs::rumble::play_gilrs_rumble"]
    end

    subgraph bevy_input["bevy_input Crate"]
        GamepadConnectionEventMsg["GamepadConnectionEvent (Message)"]
        RawGamepadEventMsg["RawGamepadEvent (Message)"]
        RawGamepadButtonChangedEventMsg["RawGamepadButtonChangedEvent (Message)"]
        RawGamepadAxisChangedEventMsg["RawGamepadAxisChangedEvent (Message)"]
        GamepadRumbleRequestMsg["GamepadRumbleRequest (Message)"]
        GamepadEventProcessingSys["bevy_input::gamepad::gamepad_event_processing_system"]
        ButtonInputGamepadButtonRes["ButtonInput<GamepadButton>"]
        AxisGamepadAxisRes["Axis<GamepadAxis>"]
    end

    GilrsPlugin --> GilrsRes
    GilrsPlugin --> GilrsGamepadsRes
    GilrsPlugin --> RunningRumbleEffectsRes

    GilrsEventStartupSys --> GamepadConnectionEventMsg
    GilrsEventSys --> RawGamepadEventMsg
    GilrsEventSys --> GamepadConnectionEventMsg
    GilrsEventSys --> RawGamepadButtonChangedEventMsg
    GilrsEventSys --> RawGamepadAxisChangedEventMsg

    RawGamepadEventMsg --> GamepadEventProcessingSys
    GamepadConnectionEventMsg --> GamepadEventProcessingSys
    RawGamepadButtonChangedEventMsg --> GamepadEventProcessingSys
    RawGamepadAxisChangedEventMsg --> GamepadEventProcessingSys

    GamepadEventProcessingSys --> ButtonInputGamepadButtonRes
    GamepadEventProcessingSys --> AxisGamepadAxisRes

    GamepadRumbleRequestMsg --> PlayGilrsRumbleSys
    PlayGilrsRumbleSys --> RunningRumbleEffectsRes

    GilrsPlugin -- "PreStartup" --> GilrsEventStartupSys
    GilrsPlugin -- "PreUpdate" --> GilrsEventSys
    GilrsPlugin -- "PostUpdate" --> PlayGilrsRumbleSys
```
Sources: [crates/bevy_input/src/gamepad.rs:35-208](), [crates/bevy_input/src/lib.rs:143-160](), [crates/bevy_gilrs/src/lib.rs:90-115](), [crates/bevy_gilrs/src/gilrs_system.rs:14-113](), [crates/bevy_gilrs/src/rumble.rs:132-169]()

---

## Touch Handling

Touch input tracks multiple active fingers across different interaction phases [crates/bevy_input/src/touch.rs:131-143]().

### Touch Resources
- `TouchInput`: Message containing `TouchPhase` (Started, Moved, Ended, Canceled), position, force, and a unique finger identifier [crates/bevy_input/src/touch.rs:53-67]().
- `Touches`: Resource storing the aggregated state of all active touches, queryable by finger ID [crates/bevy_input/src/lib.rs:164-164]().

Sources: [crates/bevy_input/src/touch.rs:53-85](), [crates/bevy_input/src/lib.rs:163-165]()

---

## Core Input Resources

### ButtonInput<T>
The `ButtonInput<T>` resource (where `T` is `KeyCode`, `MouseButton`, or `GamepadButton`) provides a high-level API for querying input states [crates/bevy_input/src/button_input.rs:125-132]():
- `pressed(button)`: Returns `true` if the button is currently held down [crates/bevy_input/src/button_input.rs:157-159]().
- `just_pressed(button)`: Returns `true` if the button was pressed during the current frame [crates/bevy_input/src/button_input.rs:172-174]().
- `just_released(button)`: Returns `true` if the button was released during the current frame [crates/bevy_input/src/button_input.rs:182-184]().

### Axis<T>
The `Axis<T>` resource stores analog values (`f32` between `-1.0` and `1.0`) for inputs like gamepad sticks or triggers [crates/bevy_input/src/axis.rs:15-20](). It provides methods like `get` (clamped) and `get_unclamped` [crates/bevy_input/src/axis.rs:55-71]().

Sources: [crates/bevy_input/src/button_input.rs:125-184](), [crates/bevy_input/src/axis.rs:15-71]()

---

## Summary of Input Systems

| System Name | Resource/Component Updated | Schedule |
| :--- | :--- | :--- |
| `keyboard_input_system` | `ButtonInput<KeyCode>`, `ButtonInput<Key>` | `PreUpdate` |
| `mouse_button_input_system` | `ButtonInput<MouseButton>` | `PreUpdate` |
| `accumulate_mouse_motion_system` | `AccumulatedMouseMotion` | `PreUpdate` |
| `accumulate_mouse_scroll_system` | `AccumulatedMouseScroll` | `PreUpdate` |
| `gamepad_connection_system` | Gamepad Entities (Spawn/Despawn) | `PreUpdate` |
| `gamepad_event_processing_system` | `ButtonInput<GamepadButton>`, `Axis<GamepadAxis>` | `PreUpdate` |
| `touch_screen_input_system` | `Touches` | `PreUpdate` |

Sources: [crates/bevy_input/src/lib.rs:107-166]()

---

# Page: Mobile, WASM, and no_std Targets

# Mobile, WASM, and no_std Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/example-run/no_renderer.ron
- crates/bevy_asset/macros/src/lib.rs
- crates/bevy_derive/src/lib.rs
- crates/bevy_encase_derive/src/lib.rs
- crates/bevy_gizmos/macros/src/lib.rs
- crates/bevy_macro_utils/Cargo.toml
- crates/bevy_macro_utils/src/bevy_manifest.rs
- crates/bevy_macro_utils/src/lib.rs
- crates/bevy_pbr/src/fog.rs
- crates/bevy_pbr/src/render/fog.rs
- crates/bevy_reflect/derive/src/meta.rs
- crates/bevy_state/macros/src/lib.rs
- docs-template/features.md.tpl
- docs/linux_dependencies.md
- errors/B0003.md
- errors/Cargo.toml
- errors/src/lib.rs
- examples/2d/bloom_2d.rs
- examples/3d/anti_aliasing.rs
- examples/3d/atmospheric_fog.rs
- examples/3d/blend_modes.rs
- examples/3d/bloom_3d.rs
- examples/3d/deferred_rendering.rs
- examples/3d/fog.rs
- examples/3d/fog_volumes.rs
- examples/3d/lighting.rs
- examples/3d/motion_blur.rs
- examples/3d/parallax_mapping.rs
- examples/3d/scrolling_fog.rs
- examples/3d/shadow_biases.rs
- examples/3d/shadow_caster_receiver.rs
- examples/3d/spotlight.rs
- examples/3d/ssao.rs
- examples/3d/tonemapping.rs
- examples/3d/transmission.rs
- examples/3d/wireframe.rs
- examples/app/no_renderer.rs
- examples/async_tasks/external_source_external_thread.rs
- examples/ecs/iter_combinations.rs
- examples/ecs/parallel_query.rs
- examples/mobile/Cargo.toml
- examples/mobile/src/lib.rs
- examples/shader/shader_prepass.rs
- tests-integration/simple-ecs-test/Cargo.toml
- tools/build-templated-pages/Cargo.toml
- tools/build-templated-pages/src/examples.rs
- tools/build-templated-pages/src/features.rs
- tools/build-templated-pages/src/main.rs
- tools/build-wasm-example/Cargo.toml
- tools/build-wasm-example/src/main.rs
- tools/ci/Cargo.toml
- tools/ci/src/main.rs
- tools/example-showcase/Cargo.toml
- tools/example-showcase/src/main.rs

</details>



This page details Bevy's support for mobile platforms (Android, iOS), WebAssembly (WASM) builds, `no_std` environments via `bevy_platform`, and required Linux build dependencies.

## Android and iOS Support

Bevy provides support for Android and iOS. The `bevy_android` crate facilitates Android integration, while iOS support is handled through `winit` and target-specific `WindowPlugin` configurations.

### Mobile Examples & Configuration

The `examples/mobile` directory demonstrates a 3D scene configured for mobile deployment [examples/mobile/src/lib.rs:1-63]().

Key mechanisms include:
- **`bevy_main` macro**: Procedural macro generating entry-point boilerplate for Android [examples/mobile/src/lib.rs:17-17]().
- **`LogPlugin` setup**: Filters and logging levels optimized for mobile native loggers [examples/mobile/src/lib.rs:24-29]().
- **`WindowPlugin` settings**: Configures non-resizable windows, borderless fullscreen, and iOS-specific flags like `recognize_rotation_gesture` and home indicator hiding [examples/mobile/src/lib.rs:31-43]().
- **`WinitSettings::mobile()`**: Reduces CPU usage by waiting more aggressively when no input is received [examples/mobile/src/lib.rs:49-50]().

```mermaid
graph TD
    Title["Mobile Application Entry Flow"]
    subgraph "Natural Language Space"
      A["Mobile App Entry"] --> B["Window & Log Config"];
      B --> C["Mobile Event Loop"];
    end
    subgraph "Code Entity Space"
      A1["pub fn main() #[bevy_main]"] --> B1["WindowPlugin & LogPlugin"];
      B1 --> C1["WinitSettings::mobile()"];
      C1 --> D1["App::run()"];
    end
    A -.-> A1;
    B -.-> B1;
    C -.-> C1;
```
Sources:
- [examples/mobile/src/lib.rs:17-17]()
- [examples/mobile/src/lib.rs:24-29]()
- [examples/mobile/src/lib.rs:31-43]()
- [examples/mobile/src/lib.rs:49-50]()

## WebAssembly (WASM) Builds and Tooling

Bevy applications can target WebAssembly (`wasm32-unknown-unknown`) to run inside modern web browsers.

### WASM Build Workflow

Building and packaging typically involve compiling via Cargo, generating bindings with `wasm-bindgen`, and optimizing using `wasm-opt` as implemented in `build-wasm-example` [tools/build-wasm-example/src/main.rs:90-108]().

```mermaid
graph TD
    Title["WASM Build Pipeline"]
    subgraph "Natural Language Space"
      A["Cargo Compilation"] --> B["Wasm Binary Generation"];
      B --> C["Wasm-Bindgen Interop"];
      C --> D["Size Optimization"];
    end
    subgraph "Code Entity Space"
      A1["cargo build --target wasm32-unknown-unknown"] --> B1["target/wasm32-unknown-unknown/release/examples/{example}.wasm"];
      B1 --> C1["wasm-bindgen --target web"];
      C1 --> D1["wasm-opt -Oz"];
    end
    A -.-> A1;
    B -.-> B1;
    C -.-> C1;
    D -.-> D1;
```
Sources:
- [tools/build-wasm-example/src/main.rs:90-108]()

## `no_std` Compatibility via `bevy_platform`

Bevy supports `no_std` targets for core crates through the `bevy_platform` crate [crates/bevy_platform/Cargo.toml:1-127]().

### `bevy_platform` Features

`bevy_platform` provides platform-agnostic APIs and conditional feature flags:
- **`std`**: Enables standard library integration (`alloc`, `critical-section`, `foldhash`, etc.) [crates/bevy_platform/Cargo.toml:33-45]().
- **`alloc`**: Enables heap allocation support via `hashbrown` and atomic utilities [crates/bevy_platform/Cargo.toml:48-48]().
- **`web`**: Enables browser APIs for `wasm32` targets (`web-time`, `wasm-bindgen`, `js-sys`) [crates/bevy_platform/Cargo.toml:55-60]().
- **`critical-section`**: Synchronization building blocks for `no_std` environments [crates/bevy_platform/Cargo.toml:50-52]().

Sources:
- [crates/bevy_platform/Cargo.toml:1-127]()

## Linux Dependencies

Building Bevy on Linux requires several system libraries for windowing (`x11`, `wayland`), audio (`alsa`), and input hardware (`udev`) [docs/linux_dependencies.md:1-10]().

### Distribution Packages

- **Ubuntu / Debian**:
  ```bash
  sudo apt-get install g++ pkg-config libx11-dev libasound2-dev libudev-dev libxkbcommon-x11-0
  sudo apt-get install libwayland-dev libxkbcommon-dev # optional for Wayland support
  ```
  [docs/linux_dependencies.md:7-13]()

- **Fedora**:
  ```bash
  sudo dnf install gcc-c++ libX11-devel alsa-lib-devel systemd-devel wayland-devel libxkbcommon-devel
  ```
  [docs/linux_dependencies.md:32-38]()

- **Arch Linux / Manjaro**:
  ```bash
  sudo pacman -S libx11 pkgconf alsa-lib libxcursor libxrandr libxi
  ```
  [docs/linux_dependencies.md:86-90]()

```mermaid
graph TD
    Title["Linux System Dependencies Architecture"]
    A["Bevy Build System"] --> B["Cargo Build on Linux"];
    B --> C["System Crate Bindings"];
    C --> D1["X11 / Wayland (Windowing)"];
    C --> D2["ALSA / PulseAudio (Audio)"];
    C --> D3["libudev / Systemd (Input Devices)"];
    C --> D4["Vulkan Loader / Drivers (Graphics)"];
```
Sources:
- [docs/linux_dependencies.md:1-160]()

---

# Page: Additional Engine Systems

# Additional Engine Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_scene/spawn.rs
- crates/bevy_animation/src/animation_curves.rs
- crates/bevy_animation/src/graph.rs
- crates/bevy_animation/src/lib.rs
- crates/bevy_animation/src/transition.rs
- crates/bevy_ecs/src/template.rs
- crates/bevy_feathers/src/controls/select.rs
- crates/bevy_feathers/src/display/label.rs
- crates/bevy_scene/macros/src/bsn/codegen.rs
- crates/bevy_scene/macros/src/bsn/mod.rs
- crates/bevy_scene/macros/src/bsn/parse.rs
- crates/bevy_scene/macros/src/bsn/types.rs
- crates/bevy_scene/macros/src/lib.rs
- crates/bevy_scene/macros/src/scene_component.rs
- crates/bevy_scene/src/lib.rs
- crates/bevy_scene/src/macro_utils.rs
- crates/bevy_scene/src/resolved_scene.rs
- crates/bevy_scene/src/scene.rs
- crates/bevy_scene/src/scene_patch.rs
- crates/bevy_scene/src/spawn.rs
- docs-rs/README.md
- docs-rs/trait-tags.html
- examples/animation/animated_transform.rs
- examples/animation/animated_ui.rs
- examples/animation/animation_events.rs
- examples/animation/animation_masks.rs
- examples/animation/eased_motion.rs
- examples/animation/morph_targets.rs
- examples/scene/bsn.rs
- examples/tools/scene_viewer/animation_plugin.rs
- examples/ui/widgets/feathers_counter.rs
- examples/ui/widgets/virtual_keyboard.rs

</details>



This page provides a high-level overview of Bevy's supplementary systems that extend the core ECS and rendering capabilities. These systems handle data persistence, motion, sound, type introspection, developer productivity, and remote interaction.

## Scene System

The scene system provides mechanisms for authoring and spawning collections of entities and components. It includes support for composable scene authoring via the Bevy Scene Notation (BSN) and world-level serialization.

*   **`Scene`**: Describes what a spawned `Entity` should look like, representing a single root entity and its hierarchy [crates/bevy_scene/src/scene.rs:16-21]().
*   **`bsn!` Macro**: A terse syntax for defining `Scene`s inline, supporting nested hierarchies and related entities [crates/bevy_scene/src/lib.rs:25-30]().
*   **`Template`**: An ECS-aware constructor that can produce components or bundles given a `TemplateContext` [crates/bevy_ecs/src/template.rs:19-24]().
*   **`SceneList`**: A list of scenes where each `Scene` in the list produces one `Entity` [crates/bevy_scene/src/lib.rs:79-80]().
*   **`ResolvedScene`**: The final spawnable representation after templates and patches are processed [crates/bevy_scene/src/resolved_scene.rs:151-162]().
*   **`bevy_world_serialization`**: Provides world-level composition, serialization, and dynamic world management.

For details, see [Scene System](#9.1).

Sources: [crates/bevy_scene/src/lib.rs:2-23](), [crates/bevy_scene/src/scene.rs:16-65](), [crates/bevy_ecs/src/template.rs:19-41](), [crates/bevy_scene/src/resolved_scene.rs:151-162]()

## Animation System

Bevy's animation system enables skeletal animation, morph targets, and property-based curves. It uses a graph-based approach to blend multiple animations together.

*   **`AnimationClip`**: An asset containing multiple animation curves mapped to `AnimationTargetId`s (e.g., bones).
*   **`AnimationPlayer`**: A component that plays back clips and manages playback state.
*   **`BlendGraph`**: A directed acyclic graph (DAG) that defines how clips are weighted and combined via blend, add, and clip nodes [crates/bevy_animation/src/graph.rs:37-55]().
*   **`AnimationTargetId`**: A UUID-based identifier that allows animations to be retargeted across different armatures [crates/bevy_animation/src/lib.rs:72-111]().
*   **`BlendableCurve`**: An adaptor that wraps a `Curve` and a `BlendableProperty` to animate specific component fields like `Transform::translation` [crates/bevy_animation/src/animation_curves.rs:1-37]().

For details, see [Animation System](#9.2).

Sources: [crates/bevy_animation/src/lib.rs:72-111](), [crates/bevy_animation/src/animation_curves.rs:1-37](), [crates/bevy_animation/src/graph.rs:37-55]()

## Audio System

The audio system provides 2D and 3D spatial sound capabilities, integrated via the `AudioPlugin` and the `rodio` backend.

*   **`AudioSource`**: Assets representing sound files like WAV, MP3, or OGG.
*   **`AudioSink`**: A handle used to control playback (volume, pausing, speed) at runtime.
*   **`AudioPlayer`**: Component placed on entities to initiate audio playback.
*   **Playback Settings**: Configures initial volume, speed, looping, and spatialization.

For details, see [Audio System](#9.3).

Sources: [crates/bevy_audio/src/lib.rs:69-120]()

## Reflection System

`bevy_reflect` allows Bevy to interact with types dynamically at runtime. This is the foundation for scenes, inspectors, and serialization.

*   **`Reflect` Trait**: The core trait for dynamic introspection, enabling downcasting and field access.
*   **`TypeRegistry`**: A runtime database used to interact with types implementing `Reflect`.
*   **Dynamic Types**: `DynamicStruct`, `DynamicEnum`, and `DynamicList` allow representing data without concrete Rust types.
*   **`FromReflect`**: A trait used to convert a dynamic reflection object back into a concrete Rust type.

For details, see [Reflection System](#9.4).

Sources: [crates/bevy_animation/src/lib.rs:43-44]()

## Math and Transforms

The math system provides geometric primitives and the hierarchy-aware transform system.

*   **`Transform`**: Local position, rotation, and scale of an entity.
*   **`GlobalTransform`**: The calculated world-space position, updated by the transform propagation system.
*   **`bevy_math`**: Includes primitives (2D/3D shapes), curves, splines, and bounding volumes.
*   **`bevy_color`**: A dedicated crate for color space conversions.
*   **`bevy_platform`**: Provides abstractions for platform compatibility, including `no_std` support.

For details, see [Math and Transforms](#9.5).

Sources: [crates/bevy_animation/src/lib.rs:43-44]()

## Diagnostics and Dev Tools

This system provides tools for monitoring engine performance and debugging.

*   **`DiagnosticsPlugin`**: Tracks metrics like FPS and frame time via `FrameTimeDiagnosticsPlugin`.
*   **`Gizmos`**: A system for drawing immediate-mode lines and shapes for debugging, supported by rendering backends.
*   **`bevy_dev_tools`**: Provides features like the FPS overlay, infinite grid, and screenshot utilities.
*   **Camera Controllers**: Utilities for free-fly and pan-orbit camera controls.

For details, see [Diagnostics and Dev Tools](#9.6).

Sources: [crates/bevy_animation/src/lib.rs:43-44]()

## Remote Protocol (BRP)

The Bevy Remote Protocol allows external applications to interact with a running Bevy app via JSON-RPC over HTTP.

*   **`bevy_remote`**: Provides an HTTP server that exposes ECS data and remote execution methods.
*   **Schema Generation**: Allows external tools to understand the structure of components and resources.

For details, see [Remote Protocol (BRP)](#9.7).

Sources: [crates/bevy_scene/src/lib.rs:2-23]()

## Picking System

The picking system handles interaction between pointers (mouse, touch) and world objects.

*   **`bevy_picking`**: Provides a unified pointer abstraction and backend trait for hit testing.
*   **Pointer Events**: Specialized structs like `PointerPress` for event-driven interaction.
*   **Backends**: Supports mesh, sprite, and UI picking via ray casting.

For details, see [Picking System](#9.8).

Sources: [crates/bevy_scene/src/lib.rs:2-23]()

## Settings and Preferences

The `bevy_settings` crate provides a standardized way to handle persistent user configurations.

*   **`PreferencesPlugin`**: Manages the lifecycle of user settings.
*   **`SettingsGroup`**: A trait for mapping Rust resources to persistent storage like TOML files.
*   **Backends**: Supports filesystem storage and WASM `localStorage`.

For details, see [Settings and Preferences](#9.9).

Sources: [crates/bevy_scene/src/lib.rs:2-23]()

## System Interconnectivity

### From Concepts to Code Entities (Natural Language Space to Code Entity Space)

This diagram associates natural language concepts with specific code entities used to implement them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A[""A Level Scene""]
        B[""A Walking Character""]
        C[""Sound Effect""]
    end

    subgraph "Code Entity Space"
        A -->|"Defined by"| S["bevy_scene::Scene"]
        S -->|"Authoring Macro"| BSN["bevy_scene::bsn!"]
        
        B -->|"Controlled by"| AP["bevy_animation::AnimationPlayer"]
        AP -->|"Evaluates"| AG["bevy_animation::BlendGraph"]
        AG -->|"Blends"| AC["bevy_animation::AnimationClip"]
        
        C -->|"Played via"| APL["bevy_audio::AudioPlayer"]
        APL -->|"Source Data"| AS["bevy_audio::AudioSource"]
        APL -->|"Control Handle"| SK["bevy_audio::AudioSink"]
    end
```
Sources: [crates/bevy_scene/src/lib.rs:77-80](), [crates/bevy_animation/src/graph.rs:37-55]()

### Scene Authoring Pipeline

This diagram shows how BSN syntax is transformed into a spawnable entity representation.

```mermaid
graph LR
    subgraph "Authoring"
        BSN_MACRO[""bsn! macro""] -- "parses to" --> BSN_ROOT[""BsnRoot""]
        BSN_ROOT -- "contains" --> BSN_ENTRIES[""Vec<BsnEntry>""]
        BSN_ENTRIES -- "codegen to" --> SCENE_TRAIT[""impl Scene""]
    end

    subgraph "Resolution"
        SCENE_TRAIT -- "resolve_box()" --> RESOLVED_SCENE_ROOT[""ResolvedSceneRoot""]
        RESOLVED_SCENE_ROOT -- "contains" --> RESOLVED_SCENE[""ResolvedScene""]
        RESOLVED_SCENE -- "uses" --> TEMPLATE_TRAIT[""bevy_ecs::template::Template""]
    end

    subgraph "ECS World"
        RESOLVED_SCENE_ROOT -- "spawn()" --> ENTITY_WORLD_MUT[""bevy_ecs::world::EntityWorldMut""]
        ENTITY_WORLD_MUT -- "triggers" --> READY_EVENT[""bevy_scene::Ready Event""]
    end
```
Sources: [crates/bevy_scene/src/lib.rs:22-26](), [crates/bevy_scene/src/scene.rs:48-58](), [crates/bevy_ecs/src/template.rs:19-24](), [crates/bevy_scene/macros/src/bsn/types.rs:4-8]()

### Summary Table of Systems

| System | Primary Entity/Component | Purpose |
| :--- | :--- | :--- |
| **Scene** | `Scene` | Composable entity hierarchy authoring [crates/bevy_scene/src/scene.rs:16](). |
| **Animation** | `BlendGraph` | Complex blending of motion data and clips [crates/bevy_animation/src/graph.rs:37](). |
| **Audio** | `AudioPlayer` | Playback of sound assets via rodio. |
| **Math** | `Transform` | Entity positioning and hierarchy management. |
| **Picking** | `PointerEvent` | Interaction between pointers and world objects. |

Sources: [crates/bevy_scene/src/scene.rs:16-48](), [crates/bevy_animation/src/graph.rs:37-55]()

---

# Page: Scene System

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_scene/spawn.rs
- crates/bevy_ecs/src/template.rs
- crates/bevy_feathers/src/controls/select.rs
- crates/bevy_feathers/src/display/label.rs
- crates/bevy_scene/macros/src/bsn/codegen.rs
- crates/bevy_scene/macros/src/bsn/mod.rs
- crates/bevy_scene/macros/src/bsn/parse.rs
- crates/bevy_scene/macros/src/bsn/types.rs
- crates/bevy_scene/macros/src/lib.rs
- crates/bevy_scene/macros/src/scene_component.rs
- crates/bevy_scene/src/lib.rs
- crates/bevy_scene/src/macro_utils.rs
- crates/bevy_scene/src/resolved_scene.rs
- crates/bevy_scene/src/scene.rs
- crates/bevy_scene/src/scene_patch.rs
- crates/bevy_scene/src/spawn.rs
- docs-rs/README.md
- docs-rs/trait-tags.html
- examples/scene/bsn.rs
- examples/tools/scene_viewer/main.rs
- examples/tools/scene_viewer/scene_viewer_plugin.rs
- examples/ui/widgets/feathers_counter.rs
- examples/ui/widgets/virtual_keyboard.rs

</details>



The Bevy Scene System provides the infrastructure for defining, serializing, and instantiating collections of entities and components. It enables data-driven workflows where world state can be stored in external files and loaded at runtime to compose complex environments. The system leverages the **Bevy Scene Notation (BSN)** for composable scene authoring and the `bevy_reflect` crate for robust serialization.

Sources: [crates/bevy_scene/src/lib.rs:2-28](), [crates/bevy_scene/src/scene.rs:17-66]()

## Core Scene Concepts

Bevy distinguishes between different scene types based on how they store, resolve, and instantiate data. The BSN system emphasizes **composability**, **granular overrides**, and **asset integration** [crates/bevy_scene/src/lib.rs:14-23]().

### Scene
A `Scene` is the primary authoring type [crates/bevy_scene/src/scene.rs:17-20](). It describes a single top-level root entity and its associated components and children [crates/bevy_scene/src/scene.rs:19-22](). Unlike static representations, `Scene` is a trait that contributes to a `ResolvedScene` through a resolution process [crates/bevy_scene/src/scene.rs:48-58]().

### SceneList
A `SceneList` is a collection of scenes, where each entry produces a separate root entity [crates/bevy_scene/src/lib.rs:79-80](). It is functionally analogous to a `Vec<Entity>` compared to a single `Entity` [crates/bevy_scene/src/scene.rs:19-20]().

### ScenePatch
A `ScenePatch` is an `Asset` that bundles a `Scene` with its dependencies and its `ResolvedScene` [crates/bevy_scene/src/scene.rs:1-2](). It is used for asset-based inheritance (e.g., using `:path/to/asset.bsn` in a macro) and supports caching to avoid redundant resolution [crates/bevy_scene/src/scene.rs:33-35]().

### ResolvedScene
A `ResolvedScene` is the final, spawnable representation of a scene after all composition and template resolution has occurred [crates/bevy_scene/src/scene.rs:25-36](). It consists of `ErasedTemplate`s, `ErasedBundleTemplate`s, related scenes, and optional cached patches [crates/bevy_scene/src/resolved_scene.rs:151-161]().

Sources: [crates/bevy_scene/src/scene.rs:17-66](), [crates/bevy_scene/src/lib.rs:75-91](), [crates/bevy_scene/src/resolved_scene.rs:151-174]()

## Scene Authoring with BSN

The Bevy Scene Notation (BSN) is a DSL provided via the `bsn!` macro for terse, inline scene definition [crates/bevy_scene/src/lib.rs:25-28]().

### Key BSN Concepts
- **Templates**: Components in a `Scene` are represented by a `Template` rather than a concrete value [crates/bevy_ecs/src/template.rs:19-25](). A `Template` produces a component value at spawn time by resolving asset paths into handles or named entity references into IDs [crates/bevy_ecs/src/template.rs:27-30]().
- **FromTemplate**: This trait associates a type with its canonical `Template` [crates/bevy_scene/src/lib.rs:85-87](). Deriving `FromTemplate` on components enables field-level patching, where unspecified fields default to their `Default` values [crates/bevy_scene/src/lib.rs:87-89]().
- **Entity Hierarchies**: Hierarchies are defined using `Children [...]` [crates/bevy_scene/src/lib.rs:113-114](). Multiple components on the same entity are listed without commas, while children are separated by `--` [crates/bevy_scene/src/lib.rs:114-122]().
- **SceneComponent**: A component-associated scene, defined using the `@` prefix (e.g., `@MySceneComp`), which includes the result of a `SceneComponent`'s scene function [crates/bevy_scene/macros/src/lib.rs:47-50]().

### Entity Relationships
BSN supports named references using the `#` prefix (e.g., `#Player`) [crates/bevy_scene/src/lib.rs:65-67](). The `SceneEntityReference` struct tracks these named references, assigning them unique indices based on their invocation location (file, line, column) and a runtime counter [crates/bevy_ecs/src/template.rs:132-168](). The `EntityRefs` struct in the codegen layer assigns sequential indices during the macro expansion [crates/bevy_scene/macros/src/bsn/codegen.rs:14-34]().

Sources: [crates/bevy_scene/src/lib.rs:2-176](), [crates/bevy_scene/macros/src/bsn/codegen.rs:11-34](), [crates/bevy_ecs/src/template.rs:132-168](), [crates/bevy_scene/macros/src/lib.rs:15-64]()

## Scene Spawning and Resolution

The spawning process involves resolving templates and managing asset dependencies.

### Spawning Lifecycle
1. **Immediate Spawning**: `World::spawn_scene` and `Commands::spawn_scene` resolve and spawn in one step [crates/bevy_scene/src/spawn.rs:15-18](). It returns an error if dependencies are not yet loaded [crates/bevy_scene/src/spawn.rs:16-18]().
2. **Queued Spawning**: `World::queue_spawn_scene` registers dependencies via `Scene::register_dependencies` and waits for them to load [crates/bevy_scene/src/spawn.rs:58-61](). Spawning occurs during the `SpawnScene` schedule [crates/bevy_scene/src/lib.rs:101-103]().
3. **Resolution**: `Scene::resolve` is called with a `ResolveContext` [crates/bevy_scene/src/scene.rs:54-58](). This context provides access to the `AssetServer` and `Assets<ScenePatch>` [crates/bevy_scene/src/resolved_scene.rs:33-37]().
4. **Instantiation**: `ResolvedSceneRoot::apply` uses `TemplateContext` to apply templates to an `EntityWorldMut` [crates/bevy_scene/src/resolved_scene.rs:65-73]().
5. **Ready Event**: Once a scene and all its descendants are fully spawned and initialized, a `Ready` event is triggered [crates/bevy_scene/src/resolved_scene.rs:1](). This enables bottom-up initialization logic that requires the full hierarchy to be present and can be observed using `add_observer` [crates/bevy_scene/src/scene.rs:11]().

### Data Flow: BSN to World
This diagram illustrates how the `bsn!` macro and the `Scene` trait interact to produce entities.

Title: "BSN Spawning Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Scene with bsn! macro"] --> B["Register Asset Dependencies"]
        B["Register Asset Dependencies"] --> C["Resolve & Spawn Entity"]
        C --> D["Trigger Ready Event"]
    end

    subgraph "Code Entity Space"
        BSN["bsn! macro (crates/bevy_scene/macros/src/bsn/codegen.rs)"] -- "Generates" --> SceneObj["impl Scene (crates/bevy_scene/src/scene.rs)"]
        SceneObj -- "register_dependencies() (crates/bevy_scene/src/scene.rs)" --> SDeps["SceneDependencies (crates/bevy_scene/src/scene.rs)"]
        SDeps -- "Tracked by" --> AServer["AssetServer (bevy_asset)"]
        AServer -- "Loaded" --> RContext["ResolveContext (crates/bevy_scene/src/resolved_scene.rs)"]
        SceneObj -- "resolve(RContext) (crates/bevy_scene/src/scene.rs)" --> RScene["ResolvedScene (crates/bevy_scene/src/resolved_scene.rs)"]
        
        subgraph "Instantiation"
            RScene -- "spawn_scene() (crates/bevy_scene/src/spawn.rs)" --> EWM["EntityWorldMut (bevy_ecs)"]
            EWM -- "build_template(TemplateContext) (crates/bevy_ecs/src/template.rs)" --> Comp["ECS Components (bevy_ecs)"]
            Comp -- "Post-Spawn" --> ReadyEv["Ready Event (crates/bevy_scene/src/resolved_scene.rs)"]
        end
    end
```
Sources: [crates/bevy_scene/src/scene.rs:48-66](), [crates/bevy_scene/src/spawn.rs:14-100](), [crates/bevy_ecs/src/template.rs:45-91](), [crates/bevy_scene/macros/src/bsn/codegen.rs:59-67](), [crates/bevy_scene/src/resolved_scene.rs:18-82](), [crates/bevy_scene/src/scene.rs:11]()

## Serialization and Reflection

Serialization relies on Bevy's reflection system to handle types known only at runtime.

### Reflective Operations
- **Entity References**: `SceneEntityReferences` maps `SceneEntityReference` to concrete `Entity` IDs [crates/bevy_ecs/src/template.rs:93-131](). If an index is unknown, it spawns a new empty entity [crates/bevy_ecs/src/template.rs:108-112]().
- **Template Building**: `Template::build_template` produces concrete component values using a `TemplateContext`, which provides access to the `World` and resources [crates/bevy_ecs/src/template.rs:33-41]().

### BSN Codegen Architecture
The BSN macro translates DSL syntax into Rust code that builds scene structures.

Title: "BSN Macro Internal Logic"
```mermaid
graph TD
    subgraph "BSN Macro Pipeline"
        Parse["BsnRoot::parse (crates/bevy_scene/macros/src/bsn/parse.rs)"] --> AST["BsnEntry (crates/bevy_scene/macros/src/bsn/types.rs)"]
        AST --> Codegen["BsnTokenStream::into_tokens (crates/bevy_scene/macros/src/bsn/codegen.rs)"]
        Codegen --> Output["TokenStream (impl Scene)"]
    end

    subgraph "Codegen Details"
        ERefs["EntityRefs (crates/bevy_scene/macros/src/bsn/codegen.rs)"] -- "Assigns" --> Indices["Sequential Indices"]
        HExpr["HoistedExpressions (crates/bevy_scene/macros/src/bsn/codegen.rs)"] -- "Hoists" --> Exprs["_expr0, _expr1..."]
        Ctx["BsnCodegenCtx (crates/bevy_scene/macros/src/bsn/codegen.rs)"] -- "Tracks" --> Errors["syn::Error"]
    end
```
Sources: [crates/bevy_ecs/src/template.rs:1-185](), [crates/bevy_scene/macros/src/bsn/parse.rs:47-108](), [crates/bevy_scene/macros/src/bsn/codegen.rs:12-67](), [crates/bevy_scene/macros/src/bsn/types.rs:11-26]()

## World Serialization (`bevy_world_serialization`)

The `bevy_world_serialization` crate provides ECS-level world composition and serialization. It handles full world state rather than individual object templates.

### Key Components
- **DynamicWorld**: A container for a serialized world, including entities, components, and resources, stored using reflection data.
- **WorldAsset**: An asset representation of a `DynamicWorld`, enabling entire ECS worlds to be loaded via the `AssetServer`.
- **WorldInstanceSpawner**: Manages the instantiation of `WorldAsset` data into a live `World`, handling the remapping of entity IDs to prevent collisions in the destination world.

Sources: [examples/tools/scene_viewer/scene_viewer_plugin.rs:9]()

## Technical Reference

| Entity | Role | Location |
| :--- | :--- | :--- |
| `Scene` | Trait for composable entity descriptions | [crates/bevy_scene/src/scene.rs:49]() |
| `SceneList` | Trait for multi-entity scene collections | [crates/bevy_scene/src/scene.rs:1-165]() |
| `Template` | Produces component values from context | [crates/bevy_ecs/src/template.rs:32]() |
| `FromTemplate` | Maps a type to its canonical `Template` | [crates/bevy_ecs/src/template.rs:2]() |
| `ResolvedScene` | Final spawnable scene representation | [crates/bevy_scene/src/resolved_scene.rs:167]() |
| `ScenePatch` | Cached or asset-backed scene data | [crates/bevy_scene/src/lib.rs:1-2]() |
| `TemplateContext` | Context for applying templates to entities | [crates/bevy_ecs/src/template.rs:45]() |
| `SceneEntityReferences` | Resolves `#Name` references to `Entity` IDs | [crates/bevy_ecs/src/template.rs:95]() |
| `WorldSceneExt` | Extension trait for `World::spawn_scene` | [crates/bevy_scene/src/spawn.rs:14]() |
| `bsn!` | Macro for inline BSN scene authoring | [crates/bevy_scene/src/lib.rs:25]() |
| `Ready` | Event triggered after full scene hierarchy spawn | [crates/bevy_scene/src/resolved_scene.rs:1]() |

Sources: [crates/bevy_scene/src/scene.rs:48-154](), [crates/bevy_ecs/src/template.rs:32-131](), [crates/bevy_scene/src/lib.rs:1-109](), [crates/bevy_scene/src/spawn.rs:14-100](), [crates/bevy_scene/src/resolved_scene.rs:165-174]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_animation/src/animation_curves.rs
- crates/bevy_animation/src/graph.rs
- crates/bevy_animation/src/lib.rs
- crates/bevy_animation/src/transition.rs
- examples/3d/lines.rs
- examples/animation/animated_transform.rs
- examples/animation/animated_ui.rs
- examples/animation/animation_events.rs
- examples/animation/animation_masks.rs
- examples/animation/custom_skinned_mesh.rs
- examples/animation/eased_motion.rs
- examples/animation/morph_targets.rs
- examples/ecs/removal_detection.rs
- examples/shader/animate_shader.rs
- examples/shader/array_texture.rs
- examples/shader/shader_defs.rs
- examples/shader/shader_material.rs
- examples/shader/shader_material_screenspace_texture.rs
- examples/stress_tests/transform_hierarchy.rs
- examples/tools/scene_viewer/animation_plugin.rs

</details>



The purpose of the `bevy_animation` crate is to provide a data-driven framework for animating entity properties, blending multiple animation clips via a directed acyclic graph (`BlendGraph`), and managing complex skeletal or morph-based deformations within Bevy's Entity Component System (ECS).

Sources: [crates/bevy_animation/src/lib.rs:8-19](), [crates/bevy_animation/Cargo.toml:1-11]()

## Core Architecture

The animation system is partitioned into raw animation data (`AnimationClip`), a composition and blending engine (`BlendGraph`), and runtime execution components (`AnimationPlayer`, `AnimatedBy`, `AnimationTargetId`).

### Entity Relationship Diagram
The following diagram illustrates how primary animation components and assets interact within the ECS and Asset frameworks, bridging natural language concepts to code entities like `AnimationClip`, `BlendGraph`, `AnimationPlayer`, and `AnimationTargetId`.

Title: "Animation System Entity and Asset Relationships"
```mermaid
graph TD
    subgraph "bevy_asset"
        Clip["AnimationClip"]
        Graph["BlendGraph"]
    end

    subgraph "bevy_ecs::component"
        Player["AnimationPlayer"]
        GraphHandle["BlendGraphHandle"]
        TargetId["AnimationTargetId"]
        Link["AnimatedBy"]
    end

    Player -->|"contains handle"| GraphHandle
    GraphHandle -->|"references AssetId"| Graph
    Graph -->|"contains clips"| Clip
    Link -->|"links entity to"| Player
    TargetId -->|"identifies curve targets"| Clip
```
Sources: [crates/bevy_animation/src/lib.rs:103-111](), [crates/bevy_animation/src/lib.rs:183-200](), [crates/bevy_animation/src/graph.rs:113-140]()

## Animation Data and Curves

Animations in Bevy consist of collections of curves that map time domains to property values.

### AnimationClip and VariableCurves
An `AnimationClip` stores a collection of curves mapped to `AnimationTargetId`s [crates/bevy_animation/src/lib.rs:103-111](), [crates/bevy_animation/src/lib.rs:161](). `AnimationTargetId` is implemented as a UUID [crates/bevy_animation/src/lib.rs:183-187](), typically generated from full hierarchy path names during asset loading (e.g., glTF bone paths), enabling robust animation retargeting across armatures with matching bone naming conventions [crates/bevy_animation/src/lib.rs:163-175]().

`VariableCurve` wraps a boxed `dyn AnimationCurve` trait object to permit heterogeneous curve types within a single clip [crates/bevy_animation/src/lib.rs:80-81]().

### Curves and Blendable Curves
The crate integrates with `bevy_curve` [crates/bevy_animation/src/animation_curves.rs:99-102]() to provide specialized concrete curves and adaptors:
- `BlendableCurve`: Wraps any `Curve` and `BlendableProperty` to turn it into an `AnimationCurve` usable by the animation system [crates/bevy_animation/src/animation_curves.rs:25-36]().
- `animated_field!`: A macro used in combination with `BlendableCurve` to select fields on components (such as `Transform::translation`, `Transform::rotation`, or `Transform::scale`) [crates/bevy_animation/src/animation_curves.rs:64-70](), [examples/animation/animated_transform.rs:56-115]().

Sources: [crates/bevy_animation/src/lib.rs:80-111](), [crates/bevy_animation/src/animation_curves.rs:25-108]()

## Animation Graph and Blending

The `BlendGraph` asset describes how multiple animation clips are weighted and blended together in a directed acyclic graph (DAG) structure [crates/bevy_animation/src/graph.rs:37-47]().

### Node Types
`BlendDiGraph` manages three primary node categories:
1. Clip nodes: Leaf nodes referencing an `AnimationClip` [crates/bevy_animation/src/graph.rs:48-52]().
2. Blend nodes: Internal nodes combining child outputs via weights [crates/bevy_animation/src/graph.rs:48-52]().
3. Add nodes: Additive combination nodes for layering animations (e.g., upper body gestures over locomotion) [crates/bevy_animation/src/graph.rs:48-52]().

### Masking
Nodes can be assigned an `AnimationMask` bitfield corresponding to `mask_groups` [crates/bevy_animation/src/graph.rs:81-93](). Setting a mask bit disables evaluation of descendants for any animation targets belonging to that mask group, enabling features like partial-body masking (e.g., holding an object in one hand while walking) [crates/bevy_animation/src/graph.rs:95-103](), [examples/animation/animation_masks.rs:16-104]().

**Animation Graph Evaluation Flow**
Title: "BlendGraph Bottom-Up Evaluation Pipeline"
```mermaid
graph BT
    ClipNodeA["BlendGraphNode::Clip(Idle)"] --> BlendNode["BlendGraphNode::Blend"]
    ClipNodeB["BlendGraphNode::Clip(Run)"] --> BlendNode
    BlendNode --> Root["BlendGraph::root"]
    
    subgraph "Evaluation_Space"
        SampleClipA["AnimationClip::sample"]
        SampleClipB["AnimationClip::sample"]
        BlendInputs["Blendable::blend"]
    end

    ClipNodeA -.-> SampleClipA
    ClipNodeB -.-> SampleClipB
    BlendNode -.-> BlendInputs
```
Sources: [crates/bevy_animation/src/graph.rs:37-53](), [crates/bevy_animation/src/graph.rs:113-132]()

## Animation Transitions

Smooth cross-fading between animations is managed by the `AnimationTransitions` component [crates/bevy_animation/src/transition.rs:31-36]().

### Transition Lifecycle Systems
- `AnimationTransitions::play`: Registers a new animation as the main animation, moving the previous main animation into the `transitions` fading vector with a computed `weight_decline_per_sec` [crates/bevy_animation/src/transition.rs:78-101]().
- `advance_transitions`: System that iterates over active transitions, updating weights using `Time::delta_secs()` in a normalized greedy layer stack [crates/bevy_animation/src/transition.rs:109-143]().
- `expire_completed_transitions`: System that removes transitions whose weights reach zero and invokes `player.stop()` [crates/bevy_animation/src/transition.rs:145-159]().

Sources: [crates/bevy_animation/src/transition.rs:31-159]()

## Specialized Animation Types

### Skinned Mesh Animation
Skeletal animations drive bone transformations via `AnimationTargetId` bindings, updating joint matrices uploaded to GPU uniform buffers for vertex skinning pipelines (`SkinnedMesh`, `SkinnedMeshInverseBindposes`) [examples/animation/custom_skinned_mesh.rs:51-187]().

### Morph Targets
Morph targets (shape keys) animate vertex attribute deformations through components and GPU morph buffers managed under `bevy_mesh` feature flags [crates/bevy_animation/src/lib.rs:16-17](), [examples/animation/morph_targets.rs:1-98]().

Sources: [crates/bevy_animation/src/lib.rs:16-17](), [examples/animation/custom_skinned_mesh.rs:51-187](), [examples/animation/morph_targets.rs:1-98]()

## Implementation Details

### System Execution and Scheduling
Animation systems are registered in the `PostUpdate` schedule [crates/bevy_animation/src/lib.rs:40-41]() and ordered relative to transform propagation [crates/bevy_animation/src/lib.rs:47]() to ensure proper hierarchical evaluation.

### Animation Events
`AnimationClip` supports timed events via `TimedAnimationEvent` containing `AnimationEventFn` wrappers around thread-safe closures (`Arc<dyn Fn(&mut Commands, Entity, f32, f32) + Send + Sync>`) [crates/bevy_animation/src/lib.rs:109-137](). When `AnimationPlayer` evaluation crosses an event timestamp, the trigger callback is invoked [crates/bevy_animation/src/lib.rs:127-131]().

**Animation System Execution Sequence**
Title: "Animation Evaluation Sequence in PostUpdate"
```mermaid
sequenceDiagram
    participant Schedule as PostUpdate
    participant Transitions as advance_transitions()
    participant Expirer as expire_completed_transitions()
    participant Player as AnimationPlayer

    Schedule->>Transitions: "advance_transitions()"
    Transitions->>Player: "Update active weights & blend factors"
    Schedule->>Expirer: "expire_completed_transitions()"
    Expirer->>Player: "Stop completed transition nodes"
    Schedule->>Player: "Evaluate animation graph clips & curves"
    Player->>Player: "Apply curves to AnimationTargetId entities"
    Player->>Player: "Trigger AnimationEvents if time crossed"
```
Sources: [crates/bevy_animation/src/lib.rs:40-48](), [crates/bevy_animation/src/transition.rs:109-159]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_audio/src/audio.rs
- crates/bevy_audio/src/audio_output.rs
- crates/bevy_audio/src/audio_source.rs
- crates/bevy_audio/src/lib.rs
- crates/bevy_audio/src/pitch.rs
- crates/bevy_audio/src/sinks.rs
- crates/bevy_audio/src/volume.rs
- examples/audio/audio.rs
- examples/audio/audio_control.rs
- examples/audio/decodable.rs
- examples/audio/pitch.rs
- examples/audio/soundtrack.rs
- examples/audio/spatial_audio_2d.rs
- examples/audio/spatial_audio_3d.rs
- tools/example-showcase/disable-audio.patch

</details>



The Bevy audio system provides a high-level ECS-driven interface for playing and controlling sound. It leverages the `rodio` library as its playback backend, supporting various file formats, spatial audio (2D/3D), and real-time playback control through components.

## Overview and Plugin Configuration

The `AudioPlugin` is the primary entry point for audio functionality. It initializes the `AudioOutput` resource, which manages the connection to the system's audio device, and sets up the internal systems for playback and spatial synchronization [crates/bevy_audio/src/lib.rs:73-84]().

### AudioPlugin Initialization
The plugin configures `AudioPlaybackSystems` in the `PostUpdate` schedule. These systems are ordered after `TransformSystems::Propagate` to ensure that spatial audio calculations use the most up-to-date global transforms [crates/bevy_audio/src/lib.rs:85-90]().

| Feature | Description |
| :--- | :--- |
| **Global Volume** | A `GlobalVolume` resource that scales all audio output [crates/bevy_audio/src/lib.rs:75](), [crates/bevy_audio/src/volume.rs:8-13](). |
| **Spatial Scale** | A `DefaultSpatialScale` used to map world units to audio distance [crates/bevy_audio/src/lib.rs:78](). |
| **Asset Support** | Conditionally registers `AudioLoader` for `mp3`, `flac`, `wav`, and `vorbis` based on features [crates/bevy_audio/src/lib.rs:97-101](). |

**Sources:** [crates/bevy_audio/src/lib.rs:73-105](), [crates/bevy_audio/src/audio_output.rs:15-33](), [crates/bevy_audio/src/volume.rs:8-13]()

## Audio Assets and Loading

Bevy represents audio data as assets. The primary asset type is `AudioSource`, which holds the raw bytes of the encoded audio file [crates/bevy_audio/src/audio_source.rs:8-21]().

### The Decodable Trait
To be playable, an asset must implement the `Decodable` trait. This trait allows Bevy to convert the asset into a `rodio::Source` (a sample iterator) [crates/bevy_audio/src/audio_source.rs:83-91]().
*   **AudioSource**: Decodes standard file formats using `rodio::Decoder` [crates/bevy_audio/src/audio_source.rs:93-99]().
*   **Pitch**: A built-in type for generating procedural sine waves [crates/bevy_audio/src/lib.rs:52](), [crates/bevy_audio/src/pitch.rs]().

### Custom Audio Sources
Users can implement `Decodable` for custom types (e.g., procedural music or synthesizers) and register them using `app.add_audio_source::<T>()` [crates/bevy_audio/src/audio_source.rs:107-118](). An example implementation involves creating a `SineDecoder` that implements `rodio::Source` and `Iterator<Item = f32>` [examples/audio/decodable.rs:20-72]().

**Sources:** [crates/bevy_audio/src/audio_source.rs:8-118](), [crates/bevy_audio/src/pitch.rs](), [examples/audio/decodable.rs:1-101]()

## Playback Mechanics

Audio playback is triggered by spawning an entity with an `AudioPlayer` component and optional `PlaybackSettings` [crates/bevy_audio/src/lib.rs:22-27]().

### Data Flow: From Entity to Speaker
The system `play_queued_audio_system` monitors entities with an `AudioPlayer` but no active "Sink" component. Once the asset is loaded, it creates a `rodio` sink and attaches it to the entity as a component [crates/bevy_audio/src/audio_output.rs:84-96]().

#### Playback Lifecycle Diagram
```mermaid
graph TD
    subgraph "ECS_World"
        A["Entity"] -- "Has" --> B["AudioPlayer&lt;Source&gt;"]
        A -- "Has" --> C["PlaybackSettings"]
        D["Assets&lt;Source&gt;"] -- "Loaded?" --> E{Check}
    end

    subgraph "System:_play_queued_audio_system"
        E -- "Yes" --> F["Create_rodio::Player"]
        F --> G["Apply_Settings_(Volume,_Speed,_Loop)"]
        G --> H["Insert_AudioSink/SpatialAudioSink"]
    end

    subgraph "Audio_Backend_(Rodio)"
        H --> I["MixerDeviceSink"]
        I --> J["System_Audio_Device"]
    end
```
**Sources:** [crates/bevy_audio/src/audio_output.rs:80-136](), [crates/bevy_audio/src/audio.rs:35-71]()

### Playback Settings
`PlaybackSettings` defines the initial state of the sound [crates/bevy_audio/src/audio.rs:35-71]():
*   **Mode**: `Once`, `Loop`, `Despawn` (entity is removed after finish), or `Remove` (audio components are removed after finish) [crates/bevy_audio/src/audio.rs:11-26]().
*   **Spatial**: Enables 3D/2D panning based on entity `GlobalTransform` [crates/bevy_audio/src/audio.rs:57]().
*   **Start/Duration**: Allows playing specific segments of a clip [crates/bevy_audio/src/audio.rs:61-70]().

**Sources:** [crates/bevy_audio/src/audio.rs:11-71](), [crates/bevy_audio/src/audio_output.rs:144-184]()

## Control and Sinks

Once playback begins, Bevy inserts an `AudioSink` (for stereo) or `SpatialAudioSink` (for spatial) component [crates/bevy_audio/src/audio_output.rs:186-205](). These components implement the `AudioSinkPlayback` trait, allowing real-time control [crates/bevy_audio/src/sinks.rs:10-126]().

### Key Functions
*   `play()` / `pause()`: Toggle playback state [crates/bevy_audio/src/sinks.rs:43, 77, 188, 202]().
*   `set_volume(volume)`: Adjusts volume (supports `Volume::Linear` or `Volume::Decibels`) [crates/bevy_audio/src/sinks.rs:26, 172-178]().
*   `set_speed(speed)`: Adjusts playback rate (pitch shifting) [crates/bevy_audio/src/sinks.rs:38, 184]().
*   `try_seek(duration)`: Jumps to a specific timestamp in the source [crates/bevy_audio/src/sinks.rs:71, 196]().

### Muting Logic
Sinks track a `managed_volume` [crates/bevy_audio/src/sinks.rs:153-154](). When a sink is muted via `mute()`, the underlying backend volume is set to 0.0, but the `managed_volume` stores the previous user setting so it can be restored on `unmute()` [crates/bevy_audio/src/sinks.rs:220-226]().

**Sources:** [crates/bevy_audio/src/sinks.rs:9-226](), [crates/bevy_audio/src/audio_output.rs:182-210]()

## Spatial Audio

Spatial audio calculates volume and panning based on the relative positions of **Emitters** and **Listeners**.

### Entities and Components
1.  **Emitter**: Any entity with `AudioPlayer` and `PlaybackSettings { spatial: true, .. }`. It requires a `GlobalTransform` [crates/bevy_audio/src/audio_output.rs:109-133]().
2.  **Listener**: An entity with the `SpatialListener` component. This defines the "ears" of the observer [crates/bevy_audio/src/audio.rs:170-178]().

### Implementation Details
*   **Ear Offsets**: `SpatialListener` defines `left_ear_offset` and `right_ear_offset` (defaulting to offset positions relative to the transform) [crates/bevy_audio/src/audio.rs:173-178]().
*   **Scale**: `SpatialScale` is applied to world coordinates to translate game units to audio units. This is critical for 2D games where 1 unit = 1 pixel [examples/audio/spatial_audio_2d.rs:12](), [crates/bevy_audio/src/audio_output.rs:126-129]().
*   **Backend**: Bevy uses `rodio::SpatialPlayer` for the underlying calculations [crates/bevy_audio/src/audio_output.rs:135-140]().

### Code-to-Entity Mapping: Spatial System
```mermaid
classDiagram
    class "SpatialListener" {
        +Vec3 left_ear_offset
        +Vec3 right_ear_offset
    }
    class "GlobalTransform" {
        +Vec3 translation()
    }
    class "AudioPlayer" {
        +Handle~Source~ 0
    }
    class "SpatialAudioSink" {
        +set_emitter_position()
        +set_listener_position()
    }

    "SpatialListener" --* "Entity_(Listener)" : "Component"
    "GlobalTransform" --* "Entity_(Listener)" : "Required"
    "AudioPlayer" --* "Entity_(Emitter)" : "Component"
    "GlobalTransform" --* "Entity_(Emitter)" : "Required"
    "SpatialAudioSink" --* "Entity_(Emitter)" : "Inserted_by_play_queued_audio_system"

    note for "SpatialAudioSink" "Updated by update_emitter_positions and update_listener_positions"
```
**Sources:** [crates/bevy_audio/src/audio.rs:166-192](), [crates/bevy_audio/src/audio_output.rs:39-71](), [crates/bevy_audio/src/lib.rs:91-95]()

## Backend Integration: Rodio

Bevy's audio is a thin wrapper around `rodio`.

*   **AudioOutput Resource**: Holds the `MixerDeviceSink`, which is the master mixer connected to the hardware [crates/bevy_audio/src/audio_output.rs:15-32](). The `AudioOutput` resource is initialized with a `DeviceSinkBuilder::open_default_sink()` call, which attempts to connect to the system's default audio device. If no device is found, a warning is logged, and the `stream` field remains `None` [crates/bevy_audio/src/audio_output.rs:22-32]().
*   **Sample Types**: Bevy standardizes on `f32` samples, but provides conversions via `rodio::cpal::FromSample` [crates/bevy_audio/src/audio_output.rs:101]().
*   **Threading**: Rodio handles its own output thread; Bevy systems simply push commands (play, pause, volume) to the sink's internal command queue.

**Sources:** [crates/bevy_audio/src/audio_output.rs:15-33](), [crates/bevy_audio/src/lib.rs:55]()

---

# Page: Reflection System

# Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/enum_from_reflect.md
- _release-content/migration-guides/reflect_path_map_keys.md
- crates/bevy_ecs/src/reflect/bundle.rs
- crates/bevy_ecs/src/reflect/component.rs
- crates/bevy_ecs/src/reflect/entity_commands.rs
- crates/bevy_ecs/src/reflect/map_entities.rs
- crates/bevy_ecs/src/reflect/mod.rs
- crates/bevy_ecs/src/reflect/resource.rs
- crates/bevy_reflect/compile_fail/tests/reflect_derive/generics_fail.rs
- crates/bevy_reflect/derive/src/container_attributes.rs
- crates/bevy_reflect/derive/src/derive_data.rs
- crates/bevy_reflect/derive/src/enum_utility.rs
- crates/bevy_reflect/derive/src/field_attributes.rs
- crates/bevy_reflect/derive/src/from_reflect.rs
- crates/bevy_reflect/derive/src/impls/enums.rs
- crates/bevy_reflect/derive/src/impls/structs.rs
- crates/bevy_reflect/derive/src/impls/tuple_structs.rs
- crates/bevy_reflect/derive/src/lib.rs
- crates/bevy_reflect/derive/src/remote.rs
- crates/bevy_reflect/derive/src/where_clause_options.rs
- crates/bevy_reflect/src/array.rs
- crates/bevy_reflect/src/enums/mod.rs
- crates/bevy_reflect/src/from_reflect.rs
- crates/bevy_reflect/src/impls/core/sync.rs
- crates/bevy_reflect/src/impls/smallvec.rs
- crates/bevy_reflect/src/lib.rs
- crates/bevy_reflect/src/list.rs
- crates/bevy_reflect/src/map.rs
- crates/bevy_reflect/src/path/access.rs
- crates/bevy_reflect/src/path/error.rs
- crates/bevy_reflect/src/path/mod.rs
- crates/bevy_reflect/src/path/parse.rs
- crates/bevy_reflect/src/reflect.rs
- crates/bevy_reflect/src/serde/mod.rs
- crates/bevy_reflect/src/set.rs
- crates/bevy_reflect/src/tuple.rs
- crates/bevy_reflect/src/tuple_struct.rs
- crates/bevy_reflect/src/type_path.rs
- crates/bevy_reflect/src/type_registry.rs
- crates/bevy_transform/src/commands.rs

</details>



The `bevy_reflect` crate provides a powerful reflection system for Rust, allowing for meta-programming by inspecting and modifying program data at runtime. It enables dynamic interaction with types, runtime metadata access, and robust serialization/deserialization [crates/bevy_reflect/src/lib.rs:15-31]().

## Core Traits

The reflection system is built upon two primary traits: `PartialReflect` and `Reflect`.

### PartialReflect
`PartialReflect` is the foundational trait for dynamic introspection [crates/bevy_reflect/src/lib.rs:37-40](). It allows types to be passed as trait objects (`&dyn PartialReflect`) and operated upon dynamically [crates/bevy_reflect/src/lib.rs:42-49](). It is a supertrait of `Reflect` [crates/bevy_reflect/src/lib.rs:53-54](). It provides methods to access the "kind" of the reflected type (e.g., Struct, List, Enum) via `reflect_kind`, `reflect_ref`, and `reflect_mut` [crates/bevy_reflect/src/reflect.rs:123-133](). It also supports fallible application of values via `try_apply`, which returns an `ApplyError` if types or structures are incompatible [crates/bevy_reflect/src/reflect.rs:20-74](), [crates/bevy_reflect/src/reflect.rs:158-160]().

### Reflect
`Reflect` builds on `PartialReflect` by ensuring that the reflected interface mirrors a single concrete Rust type [crates/bevy_reflect/src/lib.rs:61-62](). Unlike `PartialReflect`, `dyn Reflect` objects can be directly downcast to their original concrete types using `downcast_ref` or `downcast_mut` [crates/bevy_reflect/src/lib.rs:63-64](). Types implementing `Reflect` must also implement `Any`, `Send`, and `Sync` [crates/bevy_reflect/src/lib.rs:108-109]().

### FromReflect
The `FromReflect` trait allows creating a concrete Rust type from a `dyn PartialReflect` value [crates/bevy_reflect/src/lib.rs:83-84](). This is particularly important for enums and complex structures where dynamic values (like those from a file) must be converted back into static types [crates/bevy_reflect/src/lib.rs:113-115]().

### Relationship Diagram
This diagram maps the natural language concepts of "Dynamic" vs "Static" reflection to the specific code entities in `bevy_reflect`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Dynamic Introspection"]
        B["Type-Safe Downcasting"]
        C["Dynamic to Static Conversion"]
    end

    subgraph "CodeEntitySpace"
        A --- D["trait PartialReflect"]
        B --- E["trait Reflect"]
        C --- F["trait FromReflect"]
    end

    D <|-- E
    E --> F
```
Sources: [crates/bevy_reflect/src/lib.rs:37-84](), [crates/bevy_reflect/src/reflect.rs:85-105](), [crates/bevy_reflect/src/from_reflect.rs:1-15]()

## Type Registry

The `TypeRegistry` is the central store for type metadata. It maps `TypeId` to `TypeRegistration` entries, which contain `TypeInfo` and specialized "Type Data" like `ReflectSerialize` or `ReflectDefault` [crates/bevy_reflect/src/type_registry.rs:20-37]().

### Key Components
*   **TypeRegistration**: Stores the `TypeInfo` and associated data for a specific type [crates/bevy_reflect/src/type_registry.rs:33]().
*   **GetTypeRegistration**: A trait used to generate a `TypeRegistration` for a type [crates/bevy_reflect/src/type_registry.rs:76-84]().
*   **TypeInfo**: A static enum containing detailed compile-time information about a type's structure (fields, variants, etc.) [crates/bevy_reflect/src/reflect.rs:111-126]().
*   **TypeRegistryArc**: A thread-safe, synchronized wrapper around the registry [crates/bevy_reflect/src/type_registry.rs:43-46]().

### Registration Flow
```mermaid
sequenceDiagram
    participant U as "UserCode"
    participant TR as "TypeRegistry"
    participant GTR as "GetTypeRegistration"
    
    U->>TR: "register::<T>()"
    TR->>GTR: "get_type_registration()"
    GTR-->>TR: "TypeRegistration"
    TR->>GTR: "register_type_dependencies(registry)"
```
Sources: [crates/bevy_reflect/src/lib.rs:101-104](), [crates/bevy_reflect/src/type_registry.rs:76-84](), [crates/bevy_reflect/src/impls/smallvec.rs:210-225]()

## Reflection Subtraits and Dynamic Types

To handle different Rust data structures, `bevy_reflect` provides subtraits and "Dynamic" versions of those structures for values that do not have a corresponding Rust type definition at runtime [crates/bevy_reflect/src/lib.rs:122-132]().

| Structure | Subtrait | Dynamic Implementation | Info Struct |
| :--- | :--- | :--- | :--- |
| **Struct** | `Struct` | `DynamicStruct` | `StructInfo` |
| **Tuple Struct** | `TupleStruct` | `DynamicTupleStruct` | `TupleStructInfo` |
| **Enum** | `Enum` | `DynamicEnum` | `EnumInfo` |
| **List/Vec** | `List` | `DynamicList` | `ListInfo` |
| **Array** | `Array` | `DynamicArray` | `ArrayInfo` |
| **Map** | `Map` | `DynamicMap` | `MapInfo` |
| **Tuple** | `Tuple` | `DynamicTuple` | `TupleInfo` |
| **Set** | `Set` | `DynamicSet` | `SetInfo` |
| **Function** | `Function` | `DynamicFunction` | `FunctionInfo` |

Sources: [crates/bevy_reflect/src/lib.rs:122-131](), [crates/bevy_reflect/src/list.rs:57-126](), [crates/bevy_reflect/src/array.rs:53-91](), [crates/bevy_reflect/src/map.rs:51-115](), [crates/bevy_reflect/src/tuple.rs:43-78](), [crates/bevy_reflect/src/tuple_struct.rs:47-78](), [crates/bevy_reflect/src/func/info.rs:1-10]()

### Dynamic Types Usage
Dynamic types like `DynamicList` allow building a representation of a type manually without a compiled Rust definition. These types implement `PartialReflect` but return `None` for `get_represented_type_info` unless a represented type is explicitly set [crates/bevy_reflect/src/reflect.rs:111-126](), [crates/bevy_reflect/src/list.rs:186-202](). `DynamicArray` is similar but maintains a fixed size [crates/bevy_reflect/src/array.rs:172-175]().

## Reflection Paths

Bevy supports string-based path queries to access nested fields within reflected objects [crates/bevy_reflect/src/path/mod.rs:105-109]().

*   **Struct Fields**: Accessed via `.field_name` or `#index` [crates/bevy_reflect/src/path/mod.rs:113-118]().
*   **Tuple/Tuple Struct Fields**: Accessed via `.index` [crates/bevy_reflect/src/path/mod.rs:153-154]().
*   **List/Array Elements**: Accessed via `[index]` [crates/bevy_reflect/src/path/mod.rs:171]().

### Path Parsing and Access
The system uses a `PathParser` to iterate over path tokens [crates/bevy_reflect/src/path/mod.rs:88-91](). Each token is converted into an `Access` object which performs the actual traversal on the `PartialReflect` trait object [crates/bevy_reflect/src/path/access.rs:1-10](). Errors during this process are captured in `ReflectPathError` [crates/bevy_reflect/src/path/mod.rs:21-42]().

```mermaid
graph TD
    A[".field_name or #index"] --> B["PathParser::new()"]
    B --> C["Access::element()"]
    C --> D["PartialReflect object"]
    D -- "returns" --> E["Result<&dyn PartialReflect, ReflectPathError>"]

    subgraph "PathSyntaxExamples"
        S1["my_struct.value"]
        S2["my_tuple_struct.0"]
        S3["my_list[2]"]
    end
```
Sources: [crates/bevy_reflect/src/path/mod.rs:21-177](), [crates/bevy_reflect/src/path/parse.rs:1-10]()

## Function Reflection

The `bevy_reflect` crate also supports reflection for functions, allowing them to be called dynamically. This is enabled by the `functions` feature [crates/bevy_reflect/src/lib.rs:131]().

### Key Components for Function Reflection
*   **`Function` trait**: A reflection subtrait for functions [crates/bevy_reflect/src/func/function.rs:1-10]().
*   **`DynamicFunction`**: A type-erased representation of a function, allowing dynamic invocation [crates/bevy_reflect/src/func/dynamic_function.rs:1-10]().
*   **`FunctionInfo`**: Compile-time metadata about a function, including its arguments and return type [crates/bevy_reflect/src/func/info.rs:1-10]().
*   **`ReflectFn` / `ReflectFnMut`**: Traits for reflecting immutable and mutable function references [crates/bevy_reflect/src/func/reflect_fn.rs:1-10](), [crates/bevy_reflect/src/func/reflect_fn_mut.rs:1-10]().
*   **`IntoFunction`**: A trait to convert a function into a `DynamicFunction` [crates/bevy_reflect/src/func/into_function.rs:1-10]().
*   **`FunctionRegistry`**: A registry for storing and retrieving `DynamicFunction` instances by name [crates/bevy_reflect/src/func/registry.rs:1-10]().

### Function Reflection Flow
```mermaid
graph TD
    A["Function (e.g., fn my_func(arg: T) -> R)"] --> B["IntoFunction::into_function()"]
    B --> C["DynamicFunction"]
    C --> D["FunctionRegistry::register_function()"]
    D --> E["FunctionRegistry::get_function()"]
    E --> F["DynamicFunction::call()"]
    F --> G["Dynamic invocation of original function"]

    subgraph "Metadata"
        H["FunctionInfo"]
        I["ArgInfo"]
    end

    B -- "Generates" --> H
    H -- "Contains" --> I
```
Sources: [crates/bevy_reflect/src/func/mod.rs:1-10](), [crates/bevy_reflect/src/func/function.rs:1-10](), [crates/bevy_reflect/src/func/dynamic_function.rs:1-10](), [crates/bevy_reflect/src/func/info.rs:1-10](), [crates/bevy_reflect/src/func/reflect_fn.rs:1-10](), [crates/bevy_reflect/src/func/reflect_fn_mut.rs:1-10](), [crates/bevy_reflect/src/func/into_function.rs:1-10](), [crates/bevy_reflect/src/func/registry.rs:1-10](), [examples/reflection/function_reflection.rs:1-100]()

## Derive Macros

The `#[derive(Reflect)]` macro is the primary way to implement reflection for a type [crates/bevy_reflect/src/lib.rs:88-92]().

### Macro Functions
1.  **Implements `Reflect` and `PartialReflect`**: Provides the core reflection logic [crates/bevy_reflect/src/lib.rs:98-99]().
2.  **Implements `Typed`**: Provides static `TypeInfo` [crates/bevy_reflect/src/lib.rs:102]().
3.  **Implements `GetTypeRegistration`**: Allows the type to be added to the `TypeRegistry` [crates/bevy_reflect/src/lib.rs:101]().
4.  **Implements Subtraits**: Automatically implements `Struct`, `TupleStruct`, or `Enum` based on the type definition [crates/bevy_reflect/src/lib.rs:103]().

### Attributes
*   `#[reflect(ignore)]`: Prevents a specific field from being reflected [crates/bevy_reflect/derive/src/field_attributes.rs:1-10]().
*   `#[reflect(Hash, PartialEq)]`: Required for types used as keys in a reflected `Map` [crates/bevy_reflect/src/map.rs:24-27]().
*   `#[reflect(Default)]`: Registers `ReflectDefault` for the type [crates/bevy_reflect/derive/src/container_attributes.rs:1-10]().
*   `#[reflect(from_reflect = false)]`: Prevents `FromReflect` from being derived for a field [crates/bevy_reflect/derive/src/field_attributes.rs:1-10]().
*   `#[reflect(type_path = "some::path::MyType")]`: Overrides the default `TypePath` for a type [crates/bevy_reflect/derive/src/derive_data.rs:11-12]().
*   `#[reflect_remote(path = "some::path::MyType")]`: Used for implementing `Reflect` for types outside the current crate [crates/bevy_reflect/derive/src/remote.rs:1-10]().

Sources: [crates/bevy_reflect/src/lib.rs:88-116](), [crates/bevy_reflect/derive/src/derive_data.rs:29-139](), [crates/bevy_reflect/src/map.rs:24-31](), [crates/bevy_reflect/derive/src/lib.rs:121-185](), [crates/bevy_reflect/derive/src/container_attributes.rs:1-10](), [crates/bevy_reflect/derive/src/field_attributes.rs:1-10]()

## Serialization and Type Data

Reflection enables generic serialization through "Type Data" objects.

*   **ReflectSerialize**: Wraps `serde::Serialize`. Allows a `dyn Reflect` to be serialized [crates/bevy_reflect/src/serde/mod.rs:1-10]().
*   **ReflectDeserialize**: Wraps `serde::Deserialize`. Allows a type to be instantiated from a deserializer [crates/bevy_reflect/src/serde/mod.rs:1-10]().
*   **ReflectFromPtr**: Allows converting a raw pointer to a `&dyn Reflect` trait object [crates/bevy_reflect/src/impls/smallvec.rs:5-6]().

### Type Data Architecture
```mermaid
graph LR
    subgraph "TypeRegistry"
        REG["TypeRegistration"]
    end
    
    subgraph "TypeRegistration"
        INFO["TypeInfo"]
        DATA["TypeData"]
    end
    
    DATA -- "includes" --> RS["ReflectSerialize"]
    DATA -- "includes" --> RD["ReflectDeserialize"]
    
    RS -- "wraps" --> S["trait Serialize"]
    RD -- "wraps" --> DES["trait Deserialize"]
```
Sources: [crates/bevy_reflect/src/serde/mod.rs:1-10](), [crates/bevy_reflect/src/type_registry.rs:20-37](), [crates/bevy_reflect/src/impls/smallvec.rs:5-6]()

## FromReflect Implementation
The `FromReflect` trait is implemented for structs and enums via macros to allow constructing static types from dynamic reflection data. For structs, it iterates through active fields and attempts to downcast or use `FromReflect::from_reflect` [crates/bevy_reflect/derive/src/from_reflect.rs:141-142](). For implementations like `SmallVec`, it iterates over the list elements and calls `from_reflect` on each item [crates/bevy_reflect/src/impls/smallvec.rs:210-225]().

Sources: [crates/bevy_reflect/src/lib.rs:83-84](), [crates/bevy_reflect/src/impls/smallvec.rs:210-225](), [crates/bevy_reflect/derive/src/from_reflect.rs:16-106]()

## ECS Reflect Integration

Bevy's ECS integrates deeply with `bevy_reflect` through extension traits and component/bundle registration helpers, allowing entities and components to be managed dynamically using type metadata stored in the `TypeRegistry` [crates/bevy_ecs/src/reflect/component.rs:1-10]().

### Key Integration Types
*   **`ReflectComponent`**: Wraps function pointers (`ReflectComponentFns`) enabling insertion, removal, borrowing, and application of components dynamically on an entity without knowing the concrete component type at compile time [crates/bevy_ecs/src/reflect/component.rs:76-138]().
*   **`ReflectBundle`**: Similar to `ReflectComponent`, this enables dynamic manipulation and insertion of bundle types via reflection [crates/bevy_ecs/src/reflect/entity_commands.rs:1-15]().
*   **`ReflectCommandExt`**: Extension trait for `EntityCommands` providing methods like `insert_reflect` and `insert_reflect_with_registry` to insert boxed `PartialReflect` components or bundles directly into entities [crates/bevy_ecs/src/reflect/entity_commands.rs:11-103]().

### ECS Reflection Architecture
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["AppTypeRegistry"]
        B["EntityCommands"]
        C["ReflectCommandExt::insert_reflect()"]
        D["ReflectComponent"]
        E["EntityWorldMut"]
    end

    A -->|"Provides TypeMetadata"| C
    B -->|"Extends via trait"| C
    C -->|"Looks up via TypeId"| D
    D -->|"Executes pointer fn"| E
```
Sources: [crates/bevy_ecs/src/reflect/entity_commands.rs:11-103](), [crates/bevy_ecs/src/reflect/component.rs:76-138]()

---

# Page: Math and Transforms

# Math and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_ecs/change_detection.rs
- benches/benches/bevy_ecs/components/archetype_updates.rs
- benches/benches/bevy_ecs/empty_archetypes.rs
- benches/benches/bevy_ecs/iteration/iter_simple_foreach_hybrid.rs
- benches/benches/bevy_ecs/iteration/par_iter_simple_foreach_hybrid.rs
- benches/benches/bevy_ecs/observers/lifecycle.rs
- benches/benches/bevy_ecs/scheduling/schedule.rs
- benches/benches/bevy_math/bezier.rs
- crates/bevy_app/src/hierarchy.rs
- crates/bevy_color/src/color.rs
- crates/bevy_color/src/color_ops.rs
- crates/bevy_color/src/hsla.rs
- crates/bevy_color/src/hsva.rs
- crates/bevy_color/src/hwba.rs
- crates/bevy_color/src/laba.rs
- crates/bevy_color/src/lcha.rs
- crates/bevy_color/src/lib.rs
- crates/bevy_color/src/linear_rgba.rs
- crates/bevy_color/src/oklaba.rs
- crates/bevy_color/src/oklcha.rs
- crates/bevy_color/src/srgba.rs
- crates/bevy_color/src/xyza.rs
- crates/bevy_ecs/src/query/error.rs
- crates/bevy_ecs/src/world/entity_fetch.rs
- crates/bevy_ecs/src/world/error.rs
- crates/bevy_math/src/aspect_ratio.rs
- crates/bevy_math/src/common_traits.rs
- crates/bevy_math/src/direction.rs
- crates/bevy_math/src/lib.rs
- crates/bevy_math/src/rotation2d.rs
- crates/bevy_render/src/view/visibility/mod.rs
- crates/bevy_transform/Cargo.toml
- crates/bevy_transform/src/components/global_transform.rs
- crates/bevy_transform/src/components/transform.rs
- crates/bevy_transform/src/helper.rs
- crates/bevy_transform/src/lib.rs
- crates/bevy_transform/src/plugins.rs
- crates/bevy_transform/src/systems.rs

</details>



## Purpose and Scope
This page documents the mathematical and spatial primitives provided by Bevy. It covers `bevy_math` primitives, curves and splines, bounding volumes, the spatial representation and propagation pipeline in `bevy_transform` (`Transform` and `GlobalTransform`), and color space representations in `bevy_color`.

Sources: [crates/bevy_transform/src/lib.rs:1-57](), [crates/bevy_color/src/lib.rs:9-26]()

---

## Math Primitives and Geometry

Bevy defines a wide array of 2D and 3D primitives used for collision detection, rendering, and procedural generation. These are categorized into `Primitive2d` and `Primitive3d` traits under `bevy_math`. Mathematical traits like `VectorSpace` and `ScalarField` define abstract vector operations over types such as `Vec2`, `Vec3`, `Vec3A`, and `Vec4` [crates/bevy_math/src/common_traits.rs:31-138]().

### 2D and 3D Primitives
*   **2D Primitives**: Common shapes include `Circle`, `Arc2d`, and `RegularPolygon`.
*   **3D Primitives**: Common shapes include `Sphere`, `Plane3d`, `InfinitePlane3d`, and `Cuboid`.

### Directions and Rotations
Bevy uses specialized types to ensure mathematical validity:
*   **Dir2 / Dir3**: Normalized vectors representing directions. They prevent zero-length or non-finite vectors through `new` constructors and internal validation [crates/bevy_math/src/direction.rs:149-175](). The `assert_is_normalized` function is used in debug builds to check for normalization errors [crates/bevy_math/src/direction.rs:55-78]().
*   **Rot2**: A 2D rotation represented by a complex number (sine and cosine).
*   **Isometry2d / Isometry3d**: Combined translation and rotation (rigid body transformation) without scale.

Sources: [crates/bevy_math/src/direction.rs:55-78](), [crates/bevy_math/src/direction.rs:149-175](), [crates/bevy_math/src/common_traits.rs:31-138]()

---

## Curves and Splines

The `bevy_math::curve` module provides a generic API for sampling values over time.

### Curve API
The `Curve<T>` trait defines how to sample values across an `Interval`.
*   **Sampling**: Supports `sample(t)`, `sample_clamped(t)`, and `sample_unchecked(t)`.
*   **Easing**: Standard easing functions and `EasingCurve` connect values of type `Ease` (like `Vec3` or `Quat`).

### Splines
Bevy supports complex spline generation in `bevy_math::cubic_splines`:
*   **CubicBezier**: Curves defined by control points.
*   **CubicBSpline / CubicCardinalSpline**: Smooth curves passing through or near knots.

Sources: [crates/bevy_math/src/lib.rs:61-79]()

---

## Bounding Volumes and Raycasting

Bounding volumes are used for culling and intersection tests.

| Volume Type | Description |
| :--- | :--- |
| `Aabb2d` / `Aabb3d` | Axis-Aligned Bounding Box |
| `BoundingCircle` / `BoundingSphere` | Sphere-based volume |

### Intersection and Raycasting
*   **IntersectsVolume**: Trait for checking if two volumes overlap.
*   **RayCast3d**: Logic for intersecting a `Ray3d` with primitives or bounding volumes.

Sources: [crates/bevy_render/src/view/visibility/mod.rs:30-110]()

---

## Transforms and Propagation

Bevy uses two primary components for spatial representation: `Transform` and `GlobalTransform`.

### Component Definitions
*   **Transform**: Local coordinates relative to a parent. Contains `translation` (`Vec3`), `rotation` (`Quat`), and `scale` (`Vec3`) [crates/bevy_transform/src/components/transform.rs:86-105](). It can be created from various sources like `from_xyz`, `from_translation`, `from_rotation`, `from_scale`, `from_matrix`, and `from_isometry` [crates/bevy_transform/src/components/transform.rs:118-176]().
*   **GlobalTransform**: Read-only world-space coordinates, represented internally as an `Affine3A` matrix [crates/bevy_transform/src/components/global_transform.rs:60](). It provides methods to convert to `Mat4`, `Affine3A`, `Transform`, and `Isometry3d` [crates/bevy_transform/src/components/global_transform.rs:114-150](). It also includes helper methods for local axes like `forward`, `back`, `up`, `down`, `left`, and `right` [crates/bevy_transform/src/components/global_transform.rs:62-76]().

Sources: [crates/bevy_transform/src/components/transform.rs:86-105](), [crates/bevy_transform/src/components/transform.rs:118-176](), [crates/bevy_transform/src/components/global_transform.rs:60](), [crates/bevy_transform/src/components/global_transform.rs:62-76](), [crates/bevy_transform/src/components/global_transform.rs:114-150]()

### Transform Propagation Logic
The propagation system calculates the `GlobalTransform` by traversing the entity hierarchy (via `ChildOf` and `Children` components).

#### Transform Propagation Pipeline
Title: "Transform Propagation Pipeline"
```mermaid
graph TD
    subgraph "InputState"
        Transform["Transform"]
        ChildOf["ChildOf"]
    end

    subgraph "PropagationSystems"
        sync_simple_transforms["sync_simple_transforms"]
        mark_dirty_trees["mark_dirty_trees"]
        propagate_parent_transforms["propagate_parent_transforms"]
        propagate_transforms_for["propagate_transforms_for"]
    end

    subgraph "OutputState"
        GlobalTransform["GlobalTransform"]
        TransformTreeChanged["TransformTreeChanged"]
    end

    Transform -->|"Changed<Transform>"| mark_dirty_trees
    ChildOf -->|"Changed<ChildOf>"| mark_dirty_trees
    mark_dirty_trees -->|"Sets"| TransformTreeChanged
    
    Transform -->|"Without<ChildOf>"| sync_simple_transforms
    sync_simple_transforms -->|"DirectCopy"| GlobalTransform

    TransformTreeChanged -->|"Filters"| propagate_parent_transforms
    propagate_parent_transforms -->|"MatrixMultiplication"| GlobalTransform
    propagate_transforms_for -->|"Computes"| GlobalTransform
```
Sources: [crates/bevy_transform/src/systems.rs:11-31](), [crates/bevy_transform/src/systems.rs:42-79](), [crates/bevy_transform/src/systems.rs:111-130]()

### Implementation Details
1.  **sync_simple_transforms**: Updates entities that have no parents or children. It directly converts `Transform` to `GlobalTransform` [crates/bevy_transform/src/systems.rs:42-79]().
2.  **mark_dirty_trees**: An optimization for static scenes that flags subtrees as "dirty" via `TransformTreeChanged` when a local transform changes, allowing the propagator to skip unchanged branches [crates/bevy_transform/src/systems.rs:111-130](). This behavior is toggled via the `StaticTransformOptimizations` resource [crates/bevy_transform/src/systems.rs:87-95]().
3.  **propagate_parent_transforms**: Iterates through the hierarchy, multiplying the parent's `GlobalTransform` by the child's `Transform` to produce the child's `GlobalTransform` [crates/bevy_transform/src/systems.rs:33-36]().

Sources: [crates/bevy_transform/src/systems.rs:33-36](), [crates/bevy_transform/src/systems.rs:42-79](), [crates/bevy_transform/src/systems.rs:87-95](), [crates/bevy_transform/src/systems.rs:111-130]()

---

## Colors (bevy_color)

The `bevy_color` crate provides a unified `Color` enum and specific structs for various color spaces.

### Color Spaces
Bevy supports multiple spaces, each with specific strengths:
*   **Srgba**: Standard RGB with alpha (perceptual, non-linear) [crates/bevy_color/src/color.rs:59-59](). Provides methods for creating colors from `f32` components, `u8` components, and hexadecimal strings [crates/bevy_color/src/srgba.rs:77-184](). It also defines common colors like `BLACK`, `WHITE`, `RED`, `GREEN`, `BLUE`, and `NONE` (transparent) [crates/bevy_color/src/srgba.rs:51-67]().
*   **LinearRgba**: Linear RGB with alpha (used for lighting calculations) [crates/bevy_color/src/color.rs:61-61]().
*   **Hsla / Hsva / Hwba**: Cylindrical coordinates for intuitive color selection [crates/bevy_color/src/color.rs:63-67]().
*   **Oklaba / Oklcha**: Perceptually uniform spaces, ideal for gradients and mixing [crates/bevy_color/src/color.rs:73-75]().
*   **Xyza**: A foundational space (CIE 1931) used in the definition of other modern color spaces [crates/bevy_color/src/lib.rs:59-62]().
*   **Okhsla / Okhsva / Okhwba**: Perceptually uniform color spaces [crates/bevy_color/src/color.rs:78-83]().

Sources: [crates/bevy_color/src/lib.rs:59-62](), [crates/bevy_color/src/color.rs:59-83](), [crates/bevy_color/src/srgba.rs:51-67](), [crates/bevy_color/src/srgba.rs:77-184]()

### Operations and Conversions
The `Color` enum delegates operations to the underlying space. If an operation (like `hue()`) isn't supported by the current space, Bevy automatically converts to `Oklch` for the calculation and back [crates/bevy_color/src/color.rs:21-45](). The `Color` enum can be converted to `LinearRgba` or `Srgba` using `to_linear()` and `to_srgba()` methods respectively [crates/bevy_color/src/color.rs:89-97]().

#### Color Space Entity Relationship
Title: "Color Space Entity Relationship"
```mermaid
classDiagram
    class Color {
        <<enum>>
        Srgba(Srgba)
        LinearRgba(LinearRgba)
        Oklcha(Oklcha)
        Hsla(Hsla)
        Hsva(Hsva)
        Hwba(Hwba)
        Laba(Laba)
        Lcha(Lcha)
        Oklaba(Oklaba)
        Xyza(Xyza)
        Okhsla(Okhsla)
        Okhsva(Okhsva)
        Okhwba(Okhwba)
    }
    class Srgba {
        +f32 red
        +f32 green
        +f32 blue
        +f32 alpha
        +const BLACK
        +const NONE
        +const WHITE
        +const RED
        +const GREEN
        +const BLUE
        +fn new(r, g, b, a)
        +fn rgb(r, g, b)
        +fn with_red(r)
        +fn with_green(g)
        +fn with_blue(b)
        +fn hex(hex_str)
        +fn to_hex()
        +fn rgb_u8(r, g, b)
    }
    class LinearRgba {
        +f32 red
        +f32 green
        +f32 blue
        +f32 alpha
    }
    class Oklaba {
        +f32 lightness
        +f32 a
        +f32 b
        +f32 alpha
    }
    
    Color --> Srgba : "wraps"
    Color --> LinearRgba : "wraps"
    Color --> Oklaba : "wraps"
```
Sources: [crates/bevy_color/src/color.rs:46-84](), [crates/bevy_color/src/linear_rgba.rs:17-38](), [crates/bevy_color/src/oklaba.rs:15-35](), [crates/bevy_color/src/srgba.rs:19-39]()

---

# Page: Diagnostics and Dev Tools

# Diagnostics and Dev Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/src/lib.rs
- crates/bevy_dev_tools/Cargo.toml
- crates/bevy_dev_tools/src/easy_camera.rs
- crates/bevy_dev_tools/src/easy_screenshot.rs
- crates/bevy_dev_tools/src/fps_overlay.rs
- crates/bevy_dev_tools/src/frame_time_graph/mod.rs
- crates/bevy_dev_tools/src/inspection/component_inspection.rs
- crates/bevy_dev_tools/src/inspection/entity_grouping.rs
- crates/bevy_dev_tools/src/inspection/entity_inspection.rs
- crates/bevy_dev_tools/src/inspection/extension_methods.rs
- crates/bevy_dev_tools/src/inspection/fuzzy_name_matching.rs
- crates/bevy_dev_tools/src/inspection/label_resolution.rs
- crates/bevy_dev_tools/src/inspection/mod.rs
- crates/bevy_dev_tools/src/inspection/reflection_tools.rs
- crates/bevy_dev_tools/src/inspection/resource_inspection.rs
- crates/bevy_dev_tools/src/inspection/serde_conversions.rs
- crates/bevy_dev_tools/src/inspection/world_summary.rs
- crates/bevy_dev_tools/src/lib.rs
- crates/bevy_diagnostic/Cargo.toml
- crates/bevy_diagnostic/src/diagnostic.rs
- crates/bevy_diagnostic/src/entity_count_diagnostics_plugin.rs
- crates/bevy_diagnostic/src/frame_time_diagnostics_plugin.rs
- crates/bevy_diagnostic/src/lib.rs
- crates/bevy_diagnostic/src/log_diagnostics_plugin.rs
- crates/bevy_diagnostic/src/system_information_diagnostics_plugin.rs
- crates/bevy_ecs/src/label.rs
- crates/bevy_gizmos/Cargo.toml
- crates/bevy_gizmos/src/arcs.rs
- crates/bevy_gizmos/src/arrows.rs
- crates/bevy_gizmos/src/circles.rs
- crates/bevy_gizmos/src/config.rs
- crates/bevy_gizmos/src/cross.rs
- crates/bevy_gizmos/src/gizmos.rs
- crates/bevy_gizmos/src/grid.rs
- crates/bevy_gizmos/src/lib.rs
- crates/bevy_gizmos/src/primitives/dim2.rs
- crates/bevy_gizmos/src/primitives/dim3.rs
- crates/bevy_gizmos/src/primitives/helpers.rs
- crates/bevy_gizmos/src/retained.rs
- crates/bevy_gizmos/src/rounded_box.rs
- crates/bevy_gizmos/src/transform_gizmo.rs
- crates/bevy_gizmos_render/src/transform_gizmo_render.rs
- crates/bevy_material/src/labels.rs
- crates/bevy_platform/src/cfg.rs
- crates/bevy_remote/src/inspection_methods.rs
- crates/bevy_remote/tests/inspection_methods.rs
- crates/bevy_render/src/gpu_component_array_buffer.rs
- crates/bevy_render/src/gpu_readback.rs
- crates/bevy_render/src/storage.rs
- crates/bevy_render/src/texture/fallback_image.rs
- crates/bevy_render/src/texture/gpu_image.rs
- crates/bevy_ui_render/src/gradient.wesl
- examples/3d/rect_light.rs
- examples/app/headless_renderer.rs
- examples/camera/custom_projection.rs
- examples/dev_tools/fps_overlay.rs
- examples/diagnostics/custom_diagnostic.rs
- examples/diagnostics/log_diagnostics.rs
- examples/gizmos/2d_gizmos.rs
- examples/gizmos/3d_gizmos.rs
- examples/gizmos/transform_gizmo.rs
- examples/helpers/checkbox.rs
- examples/helpers/scene.rs
- examples/helpers/theme.rs
- examples/math/render_primitives.rs
- examples/shader/automatic_instancing.rs
- examples/shader/gpu_readback.rs
- examples/shader/storage_buffer.rs
- examples/ui/layout/display_and_visibility.rs
- examples/ui/layout/ghost_nodes.rs
- examples/ui/layout/size_constraints.rs
- examples/ui/styling/gradients.rs

</details>



The Bevy engine provides a robust suite of tools for monitoring performance, visualizing internal state, and facilitating the development process. This is primarily handled through three crates: `bevy_diagnostic` for metric tracking, `bevy_gizmos` for immediate-mode debug drawing, and `bevy_dev_tools` for high-level utilities like FPS overlays, screenshots, and automated CI testing [crates/bevy_diagnostic/Cargo.toml:2-5](), [crates/bevy_dev_tools/Cargo.toml:5](), [crates/bevy_gizmos/src/lib.rs:7-8]().

## 1. Diagnostics System (`bevy_diagnostic`)

The `bevy_diagnostic` crate provides a standardized way to track and log time-series data such as frame times, CPU usage, and entity counts [crates/bevy_diagnostic/Cargo.toml:2-5]().

### Core Components
- **`Diagnostic`**: Represents a timeline of measurements for a specific metric (e.g., FPS). It maintains a history, calculates sums, and computes an Exponential Moving Average (EMA) [crates/bevy_diagnostic/src/diagnostic.rs:125-136]().
- **`DiagnosticsStore`**: A central resource used to register and store multiple `Diagnostic` instances [crates/bevy_diagnostic/src/lib.rs:43-44]().
- **`DiagnosticPath`**: A unique identifier for a diagnostic, formatted as a hierarchical string (e.g., `system/cpu_usage`). It uses FNV-1a hashing for efficient lookups [crates/bevy_diagnostic/src/diagnostic.rs:22-36]().
- **`DiagnosticMeasurement`**: A struct containing a timestamp (`Instant`) and a `f64` value representing a single data point [crates/bevy_diagnostic/src/diagnostic.rs:113-120]().

### Built-in Plugins
- **`FrameTimeDiagnosticsPlugin`**: Adds diagnostics for `frame_time` and `fps` [crates/bevy_diagnostic/src/frame_time_diagnostics_plugin.rs:17-22]().
- **`LogDiagnosticsPlugin`**: Periodically prints enabled diagnostics to the console using the `log` crate [crates/bevy_diagnostic/src/log_diagnostics_plugin.rs:21-25]().
- **`EntityCountDiagnosticsPlugin`**: Tracks the total number of entities in the `World` [crates/bevy_diagnostic/src/entity_count_diagnostics_plugin.rs:9-13]().
- **`SystemInformationDiagnosticsPlugin`**: Gathers host information (OS, CPU, RAM) via `SystemInfo` and tracks process-level CPU/Memory usage using a background task in the `AsyncComputeTaskPool` [crates/bevy_diagnostic/src/system_information_diagnostics_plugin.rs:41-59](), [crates/bevy_diagnostic/src/system_information_diagnostics_plugin.rs:106-110]().

### Data Flow: Diagnostic Measurement
The following diagram illustrates how measurements are captured and stored, bridging natural language intents to code entities.

**Diagnostic Measurement Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TrackFPS["Track FPS"] --> LogConsole["Log to Console"]
    end

    subgraph "CodeEntitySpace"
        FrameTimeDiag["FrameTimeDiagnosticsPlugin"] -- "adds" --> DiagPath["DiagnosticPath('fps')"]
        LogDiag["LogDiagnosticsPlugin"] -- "reads" --> DiagStore["DiagnosticsStore"]
        AddMeas["Diagnostic::add_measurement"] -- "updates" --> DiagEma["Diagnostic.ema"]
        DiagStore -- "contains" --> Diag["Diagnostic"]
    end

    DiagPath -.-> Diag
    DiagEma -.-> DiagStore
```
Sources: [crates/bevy_diagnostic/src/diagnostic.rs:138-172](), [crates/bevy_diagnostic/src/lib.rs:37-48](), [crates/bevy_diagnostic/src/system_information_diagnostics_plugin.rs:106-110]()

---

## 2. Gizmos for Visual Debugging (`bevy_gizmos`)

Gizmos provide an immediate-mode drawing API for visual debugging, allowing developers to render geometric shapes directly in the 2D or 3D world [crates/bevy_gizmos/src/lib.rs:7-8]().

### Gizmos System Parameter
The `Gizmos` `SystemParam` is the primary interface for developers. It allows drawing lines, circles, rays, and grids directly within systems [crates/bevy_gizmos/src/gizmos.rs:143-153]().

- **Persistence**: By default, gizmos are cleared every frame. However, they can be used in `FixedUpdate` where they persist until the next fixed tick by using `Gizmos<Config, Fixed>` [crates/bevy_gizmos/src/gizmos.rs:94-103](), [crates/bevy_gizmos/src/lib.rs:163-174]().
- **Config Groups**: Gizmos can be organized into `GizmoConfigGroup`s, allowing different types of gizmos (e.g., physics vs. AI) to be toggled or styled independently [crates/bevy_gizmos/src/config.rs:27-29](). These are registered via `AppGizmoBuilder::init_gizmo_group` [crates/bevy_gizmos/src/lib.rs:126-130]().
- **Retained Gizmos**: While the `Gizmos` param is immediate-mode, `GizmoAsset` and the `Gizmo` component allow for retained gizmo rendering, which is more performant for large, static sets of lines [crates/bevy_gizmos/src/retained.rs:22-35]().

### Implementation Details
- **`GizmoStorage<Config, Clear>`**: A resource that stores the raw vertex and color data for rendering [crates/bevy_gizmos/src/gizmos.rs:32-39]().
- **`GizmoBuffer`**: An internal buffer that collects drawing commands before they are propagated to the renderer [crates/bevy_gizmos/src/gizmos.rs:148]().
- **`GizmoPrimitive3d` / `GizmoPrimitive2d`**: Traits that extend `GizmoBuffer` to support drawing complex primitives like `Aabb3d`, `Sphere`, or `Capsule3d` [crates/bevy_gizmos/src/primitives/dim3.rs:21-34](), [crates/bevy_gizmos/src/primitives/dim2.rs:22-35]().
- **GPU Rendering**: The rendering of gizmos is handled by internal plugins (`GizmoPlugin`), utilizing specialized shaders to draw lines with varying widths, styles (`Solid`, `Dotted`, `Dashed`), and joints (`Bevel`, `Miter`, `Round`) [crates/bevy_gizmos/src/lib.rs:177-180]().
- **Transform Gizmo**: The `TransformGizmoPlugin` provides an interactive gizmo for manipulating the `Transform` of selected entities, supporting translation, rotation, and scaling along axes [crates/bevy_gizmos/src/lib.rs:74-78]().

**Gizmo Lifecycle and Storage**
```mermaid
graph TD
    subgraph "SystemExecution"
        SystemExec["System(mut gizmos: Gizmos)"] -- "gizmos.line()" --> GizmoBuf["GizmoBuffer"]
    end

    subgraph "StorageAndCleanup"
        GizmoBuf -- "Deferred push" --> GizmoStore["GizmoStorage"]
        ClearContext["clear_gizmo_context"] -- "Clear" --> GizmoStore
    end

    subgraph "Rendering"
        GizmoStore -- "Extract" --> RenderWorld["Render World"]
    end
```
Sources: [crates/bevy_gizmos/src/gizmos.rs:32-39](), [crates/bevy_gizmos/src/gizmos.rs:143-153](), [crates/bevy_gizmos/src/lib.rs:154-172]()

---

## 3. Developer Tools (`bevy_dev_tools`)

The `bevy_dev_tools` crate aggregates high-level utilities that utilize the diagnostics and gizmo systems.

### Key Features
- **FPS Overlay**: A pre-configured UI overlay (`FpsOverlayPlugin`) that displays current FPS and frame time diagnostics [crates/bevy_dev_tools/src/fps_overlay.rs:25-26](). It integrates a `FrameTimeGraph` rendered via visual graph plugins [crates/bevy_dev_tools/src/fps_overlay.rs:32-33]().
- **Infinite Grid**: The `InfiniteGridPlugin` provides a visual aid that renders a grid extending to the horizon, useful for spatial orientation in 3D scenes [crates/bevy_dev_tools/src/lib.rs:48]().
- **Easy Screenshots**: Provides functionality to capture the current frame and save it to disk via screenshot managers [crates/bevy_dev_tools/src/easy_screenshot.rs:25-30]().
- **CI Testing**: Integration for automated testing (`bevy_ci_testing` feature), allowing Bevy apps to run for a fixed number of frames and exit with a result based on configuration [crates/bevy_dev_tools/Cargo.toml:12](), [crates/bevy_dev_tools/src/ci_testing.rs:10-14]().
- **Inspection**: The `bevy_dev_tools::inspection` module provides tools for runtime inspection of the ECS world, including resource and entity inspection utilities [crates/bevy_dev_tools/src/lib.rs:30]().
- **Frame Time Graph**: The `FrameTimeGraphPlugin` provides a visual graph of frame times, often used within the FPS overlay, to show performance over time [crates/bevy_dev_tools/src/frame_time_graph/mod.rs:10-14]().

### Camera Controllers
Ready-to-use camera behaviors are provided for debugging and exploration:
- **`FreeCamera`**: A "spectator" style camera with WASD movement and mouse look, powered by `FreeCameraPlugin` [crates/bevy_dev_tools/src/easy_camera.rs:39](), [examples/gizmos/3d_gizmos.rs:4-12]().

**Dev Tools Integration Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DisplayFPS["Display FPS"] --> CaptureScreen["Capture Screen"]
        DebugPhysics["Debug Physics"] --> FreeCam["Free Camera"]
        InspectWorld["Inspect World"] --> VisPerf["Visualize Performance"]
    end

    subgraph "CodeEntitySpace"
        CaptureScreen -- "calls" --> ScreenshotMgr["ScreenshotManager"]
        DisplayFPS -- "uses" --> FpsPlugin["FpsOverlayPlugin"]
        DebugPhysics -- "uses" --> AabbPlugin["AabbGizmoPlugin"]
        FreeCam -- "provided by" --> FreeCamPlugin["FreeCameraPlugin"]
        InspectWorld -- "uses" --> InspMod["inspection module"]
        VisPerf -- "uses" --> GraphPlugin["FrameTimeGraphPlugin"]
    end

    FpsPlugin -- "reads" --> DiagPlugin["FrameTimeDiagnosticsPlugin"]
    FpsPlugin -- "renders" --> GraphPlugin
    AabbPlugin -- "part of" --> GizmoPlugin["GizmoPlugin"]
```
Sources: [crates/bevy_dev_tools/src/fps_overlay.rs:25-26](), [crates/bevy_dev_tools/src/easy_screenshot.rs:25-30](), [crates/bevy_gizmos/src/lib.rs:115](), [examples/gizmos/3d_gizmos.rs:4-12](), [crates/bevy_gizmos/src/transform_gizmo.rs:10-14](), [crates/bevy_dev_tools/src/lib.rs:30,48](), [crates/bevy_dev_tools/src/ci_testing.rs:10-14](), [crates/bevy_dev_tools/src/easy_camera.rs:39]()

---

## 4. Technical Summary Table

| Feature | Crate | Primary Entity/Resource | Purpose |
| :--- | :--- | :--- | :--- |
| **Performance Tracking** | `bevy_diagnostic` | `DiagnosticsStore` | Monitor FPS, CPU, and custom metrics [crates/bevy_diagnostic/src/lib.rs:43](). |
| **Immediate Drawing** | `bevy_gizmos` | `Gizmos` (SystemParam) | Draw lines/shapes for debugging [crates/bevy_gizmos/src/gizmos.rs:143](). |
| **Config Management** | `bevy_gizmos` | `GizmoConfigStore` | Toggle gizmo groups and set line styles [crates/bevy_gizmos/src/lib.rs:149](). |
| **Transform Gizmo** | `bevy_gizmos` | `TransformGizmoPlugin` | Interactive 3D transform manipulation [crates/bevy_gizmos/src/lib.rs:74-78](). |
| **Visual Overlays** | `bevy_dev_tools` | `FpsOverlayPlugin` | On-screen performance display [crates/bevy_dev_tools/src/fps_overlay.rs:25-26](). |
| **Infinite Grid** | `bevy_dev_tools` | `InfiniteGridPlugin` | Visual grid for 3D scene orientation [crates/bevy_dev_tools/src/lib.rs:48](). |
| **Screenshot Capture** | `bevy_dev_tools` | `ScreenshotManager` | Capture and save screenshots [crates/bevy_dev_tools/src/easy_screenshot.rs:25-30](). |
| **CI Automation** | `bevy_dev_tools` | `CiTestingPlugin` | Execution and frame-counting for CI [crates/bevy_dev_tools/src/ci_testing.rs:10-14](). |
| **Frame Time Graph** | `bevy_dev_tools` | `FrameTimeGraphPlugin` | Visual graph of frame times [crates/bevy_dev_tools/src/frame_time_graph/mod.rs:10-14](). |
| **World Inspection** | `bevy_dev_tools` | `inspection` module | Runtime ECS world inspection [crates/bevy_dev_tools/src/lib.rs:30](). |
| **Camera Control** | `bevy_dev_tools` | `FreeCameraPlugin` | Utility for free-fly cameras [crates/bevy_dev_tools/src/easy_camera.rs:39](). |

Sources: [crates/bevy_diagnostic/src/lib.rs:37-48](), [crates/bevy_gizmos/src/lib.rs:95-115](), [crates/bevy_dev_tools/src/fps_overlay.rs:25-26](), [examples/gizmos/3d_gizmos.rs:4-12](), [crates/bevy_gizmos/src/transform_gizmo.rs:10-14](), [crates/bevy_dev_tools/src/lib.rs:30,48](), [crates/bevy_dev_tools/src/easy_screenshot.rs:25-30](), [crates/bevy_dev_tools/src/ci_testing.rs:10-14](), [crates/bevy_dev_tools/src/frame_time_graph/mod.rs:10-14](), [crates/bevy_dev_tools/src/easy_camera.rs:39]()

---

# Page: Remote Protocol (BRP)

# Remote Protocol (BRP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/brp_export_type_registry.md
- _release-content/migration-guides/brp_query_name_path.md
- _release-content/migration-guides/brp_schema_field_order.md
- _release-content/migration-guides/brp_schema_newtypes_and_options.md
- _release-content/release-notes/brp_input_click.md
- _release-content/release-notes/brp_query_name_path.md
- _release-content/release-notes/inspection.md
- crates/bevy_dev_tools/src/synthetic_input.rs
- crates/bevy_dev_tools/src/synthetic_input/us_layout.rs
- crates/bevy_inspector/Cargo.toml
- crates/bevy_inspector/src/column_split.rs
- crates/bevy_inspector/src/connection_panel.rs
- crates/bevy_inspector/src/details_panel.rs
- crates/bevy_inspector/src/entity_tree.rs
- crates/bevy_inspector/src/lib.rs
- crates/bevy_inspector/src/remote/mod.rs
- crates/bevy_inspector/src/remote/source.rs
- crates/bevy_inspector/src/remote/stepping.rs
- crates/bevy_inspector/src/remote/world.rs
- crates/bevy_remote/Cargo.toml
- crates/bevy_remote/src/builtin_methods.rs
- crates/bevy_remote/src/http.rs
- crates/bevy_remote/src/input_methods.rs
- crates/bevy_remote/src/lib.rs
- crates/bevy_remote/src/schemas/index.rs
- crates/bevy_remote/src/schemas/json_schema.rs
- crates/bevy_remote/src/schemas/mod.rs
- crates/bevy_remote/src/schemas/open_rpc.rs
- crates/bevy_remote/src/stepping_methods.rs
- examples/inspector/local_inspector.rs
- examples/inspector/remote_inspector.rs
- examples/remote/app_under_test.rs
- examples/remote/client.rs
- examples/remote/integration_test.rs
- examples/remote/server.rs

</details>



The Bevy Remote Protocol (BRP) provides a JSON-RPC 2.0 based communication layer enabling external tools, remote editors, and automated test suites to inspect and manipulate a running Bevy application's entity-component-system (ECS) World at runtime [crates/bevy_remote/src/lib.rs:1-9](). 

## Protocol Architecture

The BRP processes incoming JSON-RPC requests through transport layers like HTTP, dispatches them to internal handler systems with mutable or immutable access to the `World`, and returns serialized results [crates/bevy_remote/src/lib.rs:11-45]().

### Data Flow Overview

The following diagram illustrates the flow of a request from an external client through the HTTP transport into the Bevy ECS.

**BRP Request Lifecycle**
```mermaid
graph TD
    subgraph "ExternalClient"
        A["ClientApplication"]
    end

    subgraph "TransportLayer"
        B["TcpListener"]
        C["start_http_server"]
        D["BrpSender"]
    end

    subgraph "BevyECS"
        E["process_remote_requests"]
        F["BrpMessage"]
        G["BuiltinHandlers"]
    end

    A -- "JSON-RPC POST" --> B
    B --> C
    C -- "Wrap Request" --> D
    D -- "Send" --> F
    F -- "Consume" --> E
    E -- "Execute with World" --> G
    G -- "Result" --> E
    E -- "Response Channel" --> C
    C -- "HTTP Response" --> A
```
Sources: [crates/bevy_remote/src/http.rs:135-162](), [crates/bevy_remote/src/http.rs:19-22](), [crates/bevy_remote/src/lib.rs:11-45]()

### Core Components

| Component | Description | File Reference |
| :--- | :--- | :--- |
| `RemotePlugin` | Core plugin setting up the request/response channels and processing systems. | [crates/bevy_remote/src/lib.rs:3-7]() |
| `RemoteHttpPlugin` | Transport-specific plugin enabling communication over HTTP (default port 15702). | [crates/bevy_remote/src/http.rs:113-133]() |
| `BrpRequest` | Struct representing a JSON-RPC request (`method`, `id`, `params`). | [crates/bevy_remote/src/lib.rs:11-42]() |
| `BrpResponse` | Struct representing a JSON-RPC response (`result` or `error`). | [crates/bevy_remote/src/lib.rs:47-78]() |
| `Headers` | HTTP headers collection resource used by the HTTP server. | [crates/bevy_remote/src/http.rs:67-70]() |

Sources: [crates/bevy_remote/src/lib.rs:11-78](), [crates/bevy_remote/src/http.rs:49-70]()

## Built-in Methods and Schema Generation

The protocol defines numerous built-in methods for accessing and modifying entities, resources, schedules, and diagnostics [crates/bevy_remote/src/builtin_methods.rs:44-123]().

### ECS Manipulation & Inspection Methods

| Method Name | Parameter Struct | Description |
| :--- | :--- | :--- |
| `world.get_components` | `BrpGetComponentsParams` | Retrieves values of specific components for an entity [crates/bevy_remote/src/builtin_methods.rs:127-146]() |
| `world.query` | `BrpQueryParams` | Executes an ECS query and returns matching entities/data [crates/bevy_remote/src/builtin_methods.rs:161-175]() |
| `world.spawn_entity` | `BrpSpawnEntityParams` | Spawns a new entity with provided reflected components [crates/bevy_remote/src/builtin_methods.rs:177-180]() |
| `world.insert_components`| `BrpInsertComponentsParams` | Adds components to an existing entity [crates/bevy_remote/src/builtin_methods.rs:54-55]() |
| `world.remove_components`| `BrpRemoveComponentsParams` | Removes components from an entity [crates/bevy_remote/src/builtin_methods.rs:57-58]() |
| `world.despawn_entity` | `BrpDespawnEntityParams` | Despawns a specific entity [crates/bevy_remote/src/builtin_methods.rs:60-61]() |
| `world.get_resources` | `BrpGetResourcesParams` | Retrieves the value of a specific resource [crates/bevy_remote/src/builtin_methods.rs:148-155]() |
| `app.info` | - | Returns general metadata and information about the application [crates/bevy_remote/src/builtin_methods.rs:111-112]() |
| `diagnostics.list` | - | Lists all registered diagnostics [crates/bevy_remote/src/builtin_methods.rs:114-115]() |
| `diagnostics.get` | `BrpDiagnosticsGetParams` | Retrieves the value of a specific diagnostic path [crates/bevy_remote/src/builtin_methods.rs:117-118]() |

Sources: [crates/bevy_remote/src/builtin_methods.rs:44-123](), [crates/bevy_remote/src/builtin_methods.rs:127-175]()

### Schema Generation and Discovery

BRP supports self-documentation and open schema generation to allow clients to discover available types, methods, and structures at runtime [crates/bevy_remote/src/schemas/json_schema.rs:1-10](). It includes `SchemaRegistry` as an index over schemas, incorporating `bevy_annotations` (such as range, step, unit, read-only, tooltip, and display name) [_release-content/release-notes/inspection.md:26-27]().

*   **`rpc.discover`**: Returns an `OpenRpcDocument` describing all registered BRP methods [crates/bevy_remote/src/builtin_methods.rs:120-121]().
*   **`registry.schema`**: Returns the JSON Schema representation for types registered in the Bevy `TypeRegistry` [crates/bevy_remote/src/builtin_methods.rs:99-100]().

**Schema Generation Logic**
```mermaid
graph LR
    subgraph "TypeRegistry"
        TR["TypeRegistration"]
        TI["TypeInfo"]
    end

    subgraph "SchemaLogic"
        JS["JsonSchemaBevyType"]
        EM["export_type"]
        TRSR["TypeRegistrySchemaReader"]
    end

    TR --> TI
    TI --> EM
    EM --> JS
    TRSR -- "inspects" --> TR
    JS --> Result["JsonSchemaOutput"]
```
Sources: [crates/bevy_remote/src/builtin_methods.rs:35-40](), [crates/bevy_remote/src/schemas/json_schema.rs:1-10](), [_release-content/release-notes/inspection.md:26-27]()

## Implementation Details & Reflection

### Reflection and Serialization Mapping

The protocol relies extensively on `bevy_reflect`. Components and resources must be registered with the `AppTypeRegistry` and expose serialization traits to be manipulated over BRP [crates/bevy_remote/src/builtin_methods.rs:17-30]().

**Natural Language Space to Code Entity Space Mapping - ECS Methods**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["InsertComponentRequest"]
        NL2["GetResourceRequest"]
    end

    subgraph "CodeEntitySpace"
        CE1["BRP_INSERT_COMPONENTS_METHOD"]
        CE2["BrpInsertComponentsParams"]
        CE3["ReflectComponent"]
        CE4["BRP_GET_RESOURCE_METHOD"]
        CE5["BrpGetResourcesParams"]
        CE6["ReflectResource"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3

    NL2 --> CE4
    CE4 --> CE5
    CE5 --> CE6
```
Sources: [crates/bevy_remote/src/builtin_methods.rs:54-55](), [crates/bevy_remote/src/builtin_methods.rs:78-79]()

**Natural Language Space to Code Entity Space Mapping - Inspection and Schedules**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["ListSchedulesRequest"]
        NL2["GetDiagnosticsRequest"]
    end

    subgraph "CodeEntitySpace"
        CE1["BRP_SCHEDULE_LIST"]
        CE2["Schedules"]
        CE3["BRP_DIAGNOSTICS_GET_METHOD"]
        CE4["DiagnosticsStore"]
    end

    NL1 --> CE1
    CE1 --> CE2

    NL2 --> CE3
    CE3 --> CE4
```
Sources: [crates/bevy_remote/src/builtin_methods.rs:102-103](), [crates/bevy_remote/src/builtin_methods.rs:117-118]()

### Render App Access

When the `bevy_render` feature is enabled, a secondary HTTP port (default `15703`) opens specifically to query the render subapp (`RenderApp`) [crates/bevy_remote/src/http.rs:54-58](). This enables remote inspection of render-world entities, view targets, and graphics resources via startup systems initialized on the render schedule [crates/bevy_remote/src/http.rs:150-164]().

Sources: [crates/bevy_remote/src/http.rs:54-58](), [crates/bevy_remote/src/http.rs:150-164]()

## Inspector Tooling Integration (`bevy_inspector`)

The `bevy_inspector` crate provides UI panels built on `bevy_ui` and `bevy_feathers` supporting both local world inspection and remote app connection via BRP [crates/bevy_inspector/src/lib.rs:1-12](), including a local entity tree, an editable details panel [_release-content/release-notes/inspection.md:20](), and a remote source connection panel [_release-content/release-notes/inspection.md:21-25]().

**Inspector Source Architecture**
```mermaid
graph TD
    subgraph "InspectorPlugin"
        A["InspectorSource"]
        B["RemoteSource"]
        C["RemoteWorld"]
        D["RemoteConnection"]
    end

    subgraph "BevyRemoteProtocol"
        E["RemoteHttpPlugin"]
        F["BrpClient"]
    end

    A -->|"Remote(RemoteSource)"| B
    B --> C
    A -->|"Local"| LocalWorld["World"]
    B -- "Polls over BRP" --> F
    F --> E
```
Sources: [crates/bevy_inspector/src/lib.rs:45-66](), [crates/bevy_inspector/src/lib.rs:133-146](), [crates/bevy_inspector/src/remote/source.rs:150-161]()

- **`InspectorSource`**: Enum specifying whether the inspector reads from the local `World` or a `Remote(RemoteSource)` connected via BRP [crates/bevy_inspector/src/lib.rs:45-55]().
- **`RemoteWorld`**: Maintains a synchronized mirror of the remote app's ECS state locally within the inspector UI application [crates/bevy_inspector/src/lib.rs:59-66](), [crates/bevy_inspector/src/remote/source.rs:1-2]().

Sources: [crates/bevy_inspector/src/lib.rs:45-66](), [crates/bevy_inspector/src/remote/source.rs:1-2]()

## Configuration

The HTTP transport layer can be configured via `RemoteHttpPlugin` builder methods during application setup [crates/bevy_remote/src/http.rs:168-210]():

```rust
app.add_plugins(
    RemoteHttpPlugin::default()
        .with_port(15702)
        .with_address(Ipv4Addr::new(127, 0, 0, 1))
);
```

Sources: [crates/bevy_remote/src/http.rs:168-210](), [examples/remote/server.rs:15-24]()

---

# Page: Picking System

# Picking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benches/bevy_ecs/entity_cloning.rs
- benches/benches/bevy_picking/ray_mesh_intersection.rs
- crates/bevy_dev_tools/src/picking_debug.rs
- crates/bevy_picking/src/backend.rs
- crates/bevy_picking/src/events.rs
- crates/bevy_picking/src/hover.rs
- crates/bevy_picking/src/input.rs
- crates/bevy_picking/src/lib.rs
- crates/bevy_picking/src/mesh_picking/mod.rs
- crates/bevy_picking/src/mesh_picking/ray_cast/intersections.rs
- crates/bevy_picking/src/mesh_picking/ray_cast/mod.rs
- crates/bevy_picking/src/pointer.rs
- crates/bevy_picking/src/window.rs
- crates/bevy_sprite/src/picking_backend.rs
- examples/2d/sprite_animation.rs
- examples/3d/mesh_ray_cast.rs
- examples/picking/debug_picking.rs
- examples/picking/mesh_picking.rs
- examples/picking/simple_picking.rs
- examples/picking/sprite_picking.rs

</details>



The `bevy_picking` crate provides a robust, modular abstraction for interacting with entities using pointers (mouse, touch, or custom inputs). It separates the process of detecting hits from the high-level logic of handling interaction events like clicks, hovers, and drags.

## Architectural Overview

The picking system operates as a pipeline across several stages, primarily residing in `PreUpdate` [crates/bevy_picking/src/lib.rs:101-105]().

1.  **Pointers**: Input devices generate `PointerInput` events, which are collected to update `PointerLocation` components for each pointer [crates/bevy_picking/src/lib.rs:106-119]().
2.  **Backends**: Specialized systems (e.g., `update_hits` for meshes) read `PointerLocation` and produce `PointerHits` events [crates/bevy_picking/src/lib.rs:121-125](), [crates/bevy_picking/src/mesh_picking/mod.rs:77-86]().
3.  **Hover State**: The `generate_hovermap` system coalesces hits from all backends to determine the "authoritative" hover state in a `HoverMap` resource [crates/bevy_picking/src/hover.rs:93-117]().
4.  **Events**: Interaction events (e.g., `PointerClick`, `PointerDrag`) are dispatched based on changes between the current and previous hover states [crates/bevy_picking/src/lib.rs:146-150]().

### Picking Pipeline Data Flow

This diagram shows how data flows from raw input to high-level ECS observers, mapping natural language concepts to specific code entities.

**Data Flow: Input to Event**
```mermaid
graph TD
    InputDevice["Input Device (Mouse/Touch)"] --> PointerInputEvent["PointerInput (Event)"]
    PointerInputEvent --> PointerLocationComp["PointerLocation (Component)"]
    PointerLocationComp --> MeshPickingSys["mesh_picking::update_hits (System)"]
    PointerLocationComp --> SpritePickingSys["sprite_picking::sprite_picking (System)"]
    MeshPickingSys --> PointerHitsMsg["PointerHits (Message)"]
    SpritePickingSys --> PointerHitsMsg
    PointerHitsMsg --> GenerateHovermapSys["hover::generate_hovermap (System)"]
    GenerateHovermapSys --> HoverMapRes["HoverMap (Resource)"]
    HoverMapRes --> PointerEventsSys["events::pointer_events (System)"]
    PointerEventsSys --> PointerEventTrait["PointerEvent (Trait)"]
    PointerEventTrait --> ObserverCallback["Observer Callback (On<PointerClick>)"]
```
Sources: [crates/bevy_picking/src/lib.rs:101-155](), [crates/bevy_picking/src/hover.rs:93-117](), [crates/bevy_picking/src/events.rs:24-28](), [crates/bevy_sprite/src/picking_backend.rs:87-113]()

## Pointer Abstraction

A `Pointer` is an abstract representation of a user input with a screen location [crates/bevy_picking/src/pointer.rs:3-6](). Every pointer is identified by a `PointerId` [crates/bevy_picking/src/pointer.rs:31-40]():
*   `PointerId::Mouse`: The default system mouse cursor [crates/bevy_picking/src/pointer.rs:31-33]().
*   `PointerId::Touch(u64)`: Individual touch points, usually numbered by window touch events [crates/bevy_picking/src/pointer.rs:34-35]().
*   `PointerId::Custom(Uuid)`: User-defined pointers for software cursors or VR controllers [crates/bevy_picking/src/pointer.rs:36-39]().

Pointers are entities that require and maintain the following core components [crates/bevy_picking/src/pointer.rs:27-29]():
*   `PointerLocation`: Tracks the current `Location` (Render Target and position) [crates/bevy_picking/src/pointer.rs:181-189]().
*   `PointerPressState`: Tracks the state of primary, secondary, and middle buttons [crates/bevy_picking/src/pointer.rs:118-125]().
*   `PointerInteraction`: Stores a sorted list of entities the pointer is currently interacting with [crates/bevy_picking/src/pointer.rs:82-86]().

Sources: [crates/bevy_picking/src/pointer.rs:1-198]()

## Backends and Hit Testing

A backend's sole responsibility is to produce `PointerHits` events [crates/bevy_picking/src/backend.rs:16-18](). Backends are ordered by an `order` field (usually the `Camera::order`), allowing Bevy to determine which hits are "on top" [crates/bevy_picking/src/backend.rs:98-108]().

### Mesh Picking (Ray Casting)
The `MeshPickingPlugin` uses the `MeshRayCast` system parameter to perform triangle-accurate ray casting against meshes [crates/bevy_picking/src/mesh_picking/mod.rs:65-74]().
*   **Ray Generation**: Uses `RayMap` to generate rays from camera projections and pointer positions [crates/bevy_picking/src/backend.rs:28-32]().
*   **Triangle Intersections**: The system performs intersection tests using `MeshRayCast`, which handles spatial acceleration and geometry testing via `ray_mesh_intersection` [crates/bevy_picking/src/mesh_picking/mod.rs:117-129](), [crates/bevy_picking/src/mesh_picking/ray_cast/intersections.rs:80-91]().
*   **Filtering**: Backends respect the `Pickable` component. `Pickable::IGNORE` can be used to disable picking for specific entities [crates/bevy_picking/src/mesh_picking/mod.rs:3-5]().
*   **Visibility**: Configurable via `MeshPickingSettings::ray_cast_visibility`, defaulting to `VisibleInView` [crates/bevy_picking/src/mesh_picking/mod.rs:48-54]().

### Sprite Picking
The `SpritePickingPlugin` handles 2D sprite interactions [crates/bevy_sprite/src/picking_backend.rs:81-90]().
*   **Picking Modes**: Supports `BoundingBox` (rect-based) or `AlphaThreshold` (pixel-accurate) picking [crates/bevy_sprite/src/picking_backend.rs:42-51]().
*   **Sorting**: Sprites are sorted by their Z-translation to ensure correct hit ordering [crates/bevy_sprite/src/picking_backend.rs:141-144]().

### UI Picking
UI picking utilizes hit testing via computed nodes. UI backends typically use a slightly higher `order` (e.g., `camera.order + 0.5`) to ensure UI elements are picked before 3D objects when they overlap on the same camera [crates/bevy_picking/src/backend.rs:112-115]().

Sources: [crates/bevy_picking/src/backend.rs:1-148](), [crates/bevy_picking/src/mesh_picking/mod.rs:1-135](), [crates/bevy_sprite/src/picking_backend.rs:1-90](), [crates/bevy_picking/src/mesh_picking/ray_cast/intersections.rs:80-154]()

## Hover and Interaction Logic

The `HoverMap` resource is the source of truth for all hover states [crates/bevy_picking/src/hover.rs:38-41](). It maps `PointerId` to a map of `Entity` and their `HitData` [crates/bevy_picking/src/hover.rs:64]().

### Interaction Blocking
The `Pickable` component controls how an entity behaves during hit testing [crates/bevy_picking/src/hover.rs:13]().
*   `should_block_lower`: If true, this entity prevents pointers from interacting with entities behind it [crates/bevy_picking/src/mesh_picking/mod.rs:111-115]().
*   `is_hoverable`: If false, the entity is ignored by the hover system [crates/bevy_picking/src/mesh_picking/mod.rs:107-109]().

**Entity Interaction Resolution Logic**
```mermaid
graph TD
    PointerHitsMsg["PointerHits"] --> SortOrder["Sort by order (Camera Order)"]
    SortOrder --> SortDepth["Sort by depth (Distance)"]
    SortDepth --> CheckPickable["Check Pickable Component"]
    CheckPickable -- "should_block_lower == true" --> StopIteration["Stop Iteration"]
    CheckPickable -- "should_block_lower == false" --> ContinueEntity["Continue to next Entity"]
    StopIteration --> UpdateHoverMapRes["Update HoverMap"]
```
Sources: [crates/bevy_picking/src/hover.rs:139-162](), [crates/bevy_picking/src/backend.rs:93-117]()

## Event System

Interaction events use structs implementing the `PointerEvent` trait [crates/bevy_picking/src/events.rs:127-130]().

### Event Types
Events are grouped into categories [crates/bevy_picking/src/events.rs:32-35]():
*   **Hover/Movement**: `PointerOver`, `PointerOut`, `PointerEnter`, `PointerLeave`, `PointerMove` [crates/bevy_picking/src/events.rs:33]().
*   **Press/Click**: `PointerPress`, `PointerRelease`, `PointerClick` [crates/bevy_picking/src/events.rs:34]().
*   **Drag/Drop**: `PointerDragStart`, `PointerDrag`, `PointerDragEnd`, `PointerDragEnter`, `PointerDragOver`, `PointerDragDrop`, `PointerDragLeave` [crates/bevy_picking/src/events.rs:35]().

### Propagation
Events bubble from the target entity up to its parents using the `PointerTraversal` [crates/bevy_picking/src/events.rs:121-124]().
1.  **Parent Traversal**: If the entity has a `ChildOf` component, the event moves to the parent [crates/bevy_picking/src/events.rs:143-146]().
2.  **Window Propagation**: If no parent exists, the event propagates to the `Window` entity associated with the pointer's target [crates/bevy_picking/src/events.rs:148-153]().

### Usage with Observers
The preferred way to handle picking is via `Observer`s, which allow attaching logic directly to entities and utilizing bubbling [crates/bevy_picking/src/events.rs:19-22]().

```rust
// Example from crates/bevy_picking/src/lib.rs:56-59
commands.spawn(Transform::default())
    .observe(|drag: On<PointerDrag>, mut transforms: Query<&mut Transform>| {
        let mut transform = transforms.get_mut(drag.entity).unwrap();
        transform.rotate_local_y(drag.delta.x / 50.0);
    });
```

Sources: [crates/bevy_picking/src/events.rs:1-187](), [crates/bevy_picking/src/lib.rs:1-68]()

---

# Page: Settings and Preferences

# Settings and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_settings/src/lib.rs
- crates/bevy_settings/src/store_fs.rs
- crates/bevy_settings/src/store_wasm.rs
- examples/app/settings.rs
- examples/window/persisting_window_settings.rs

</details>



The `bevy_settings` crate provides a robust, cross-platform framework for managing persistent user preferences and application settings. It bridges the gap between in-memory ECS resources and persistent storage (such as the filesystem or browser `localStorage`) using a trait-based mapping system [crates/bevy_settings/src/lib.rs:1-16]().

## Overview

Bevy's settings system is centered around the `SettingsPlugin` and the `SettingsGroup` trait. It allows developers to define standard Rust structs, register them as resources, and automatically synchronize them with TOML-formatted persistent storage. The crate is part of the optional feature set of Bevy, enabled via the `bevy_settings` feature flag [crates/bevy_settings/src/lib.rs:1-16]().

### Key Definitions
*   **Settings**: Configuration files storing persistent choices made by the end user while the app is running (e.g., audio volume, window position). The term "preferences" is also used interchangeably in the context of user-facing settings.

### Key Components

| Component | Role |
|-----------|------|
| `SettingsPlugin` | Orchestrates loading and saving; requires a unique `app_name` for global uniqueness in the filesystem or `localStorage` [crates/bevy_settings/src/lib.rs:55-134](). |
| `SettingsGroup` | Trait implemented by resources to define their section name and file mapping [crates/bevy_settings/src/lib.rs:8-11](). |
| `SaveSettingsSync` | A `Command` used to trigger an immediate write to persistent storage [crates/bevy_settings/src/lib.rs:61-62](). |
| `SaveSettingsDeferred` | A `Command` for scheduling a save operation after a short interval to debounce high-frequency changes [crates/bevy_settings/src/lib.rs:61-62](). |

Sources: [crates/bevy_settings/src/lib.rs:1-16](), [crates/bevy_settings/src/lib.rs:8-11](), [crates/bevy_settings/src/lib.rs:55-134](), [crates/bevy_settings/src/lib.rs:61-62]()

## Data Flow and Architecture

The settings system operates by mapping ECS `Resource` data to a persistent backend. When the `SettingsPlugin` is added, it immediately performs a load of settings from storage and inserts them as resources into the `World` [crates/bevy_settings/src/lib.rs:103-104](). This relies on the reflection system to dynamically handle types at runtime [crates/bevy_settings/src/lib.rs:33-39]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level concepts like "Updating Window Position" map to specific ECS and `bevy_settings` entities.

**Diagram: Settings Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserResizesWindow"] --> B["RequestSave"]
    end

    subgraph "CodeEntitySpace"
        B --> C["Commands::queue(SaveSettingsDeferred(Duration))"]
        C --> D["bevy_settings::SettingsPlugin"]
        D --> E["SettingsGroup::settings_group_name"]
        E --> F["SettingsStore"]
        F --> G["toml_file_or_localStorage"]
    end
```
Sources: [crates/bevy_settings/src/lib.rs:55-134](), [crates/bevy_settings/src/lib.rs:103-104]()

## Implementing Settings

To make a resource persistent, it must implement the `SettingsGroup` trait and be registered in the `TypeRegistry`. This allows Bevy to serialize the Rust data structures into TOML format using the reflection system provided by `bevy_reflect` [crates/bevy_settings/src/lib.rs:33-39]().

### The SettingsGroup Trait
The `SettingsGroup` trait determines the logical section and the filename used for storage. By default, settings are written to a `settings.toml` file or an equivalent key in web storage [crates/bevy_settings/src/lib.rs:77-79](). The `#[settings_group(file = "...")]` attribute can be used to specify a different filename [crates/bevy_settings/src/lib.rs:100-101]().

For example, the `Counter` struct in `examples/app/settings.rs` is defined as a `SettingsGroup` [examples/app/settings.rs:38-42]():
```rust
#[derive(Resource, SettingsGroup, Reflect, Default)]
#[reflect(Resource, SettingsGroup, Default)]
struct Counter {
    count: i32,
}
```
Another example, `OtherSettings`, demonstrates how to explicitly set the `group` name, allowing multiple `SettingsGroup` resources to be merged into a single TOML section [examples/app/settings.rs:46-51]():
```rust
#[derive(Resource, SettingsGroup, Reflect)]
#[reflect(Resource, SettingsGroup, Default)]
#[settings_group(group = "counter")]
struct OtherSettings {
    enabled: bool,
}
```

### Storage Backends
`bevy_settings` automatically selects the appropriate backend based on the target platform:
1.  **Filesystem Backend**: Used on Desktop (Windows, macOS, Linux). It utilizes the `bevy_platform::dirs::preferences_dir` function to determine the OS-specific directory for user settings [crates/bevy_settings/src/store_fs.rs:8-28](). It typically utilizes atomic operations (writing to a temporary file first, then renaming) to ensure saves are crash-resistant [crates/bevy_settings/src/store_fs.rs:35-56]().
2.  **Web Storage Backend**: Used on `wasm32` targets. It utilizes the browser's `localStorage` API, mapping the `app_name` and `filename` to a storage key [crates/bevy_settings/src/store_wasm.rs:6-25]().

Sources: [crates/bevy_settings/src/lib.rs:33-39](), [crates/bevy_settings/src/lib.rs:77-79](), [crates/bevy_settings/src/lib.rs:100-101](), [crates/bevy_settings/src/store_fs.rs:8-28](), [crates/bevy_settings/src/store_fs.rs:35-56](), [crates/bevy_settings/src/store_wasm.rs:6-25](), [examples/app/settings.rs:38-42](), [examples/app/settings.rs:46-51]()

## Command Interface

Saving is handled through ECS `Commands`. This ensures that persistence operations are integrated into the standard Bevy command queue and respect frame boundaries [crates/bevy_settings/src/lib.rs:27-30]().

**Diagram: Command Execution Logic**
```mermaid
sequenceDiagram
    participant S as "System"
    participant C as "Commands"
    participant W as "World"
    participant R as "AppTypeRegistry"
    participant B as "SettingsStore"

    S->>C: "queue(SaveSettingsSync::IfChanged)"
    C->>W: "apply_command()"
    W->>R: "Lookup_TypeRegistration_for_Resource"
    W->>W: "Serialize_via_TypedReflectSerializer"
    W->>B: "save(filename, toml_table)"
    B-->>W: "IO_Result"
```
Sources: [crates/bevy_settings/src/lib.rs:27-30](), [crates/bevy_settings/src/lib.rs:33-39]()

### Command Types
*   `SaveSettingsDeferred(Duration)`: Debounces save requests. For example, moving a window triggers many events per second; this command ensures only one save occurs after the user stops moving the window for the specified duration [crates/bevy_settings/src/lib.rs:61-62]().
*   `SaveSettingsSync`: Immediately checks for changes (via Bevy's change detection) and writes to disk. This is crucial for "save-on-exit" patterns or when a user explicitly clicks a "Save" button in a UI [crates/bevy_settings/src/lib.rs:61-62](). The `IfChanged` variant only saves if the settings resource has been modified since the last save [crates/bevy_settings/src/lib.rs:61-62]().

Sources: [crates/bevy_settings/src/lib.rs:61-62]()

## Application Example: Window Persistence

A common use case is persisting window dimensions and positions across sessions. This involves the `bevy_window` crate and a "glue" system to copy loaded settings into the `Window` component during the `Startup` schedule [examples/window/persisting_window_settings.rs:48-74]().

**Diagram: Window Settings Initialization**
```mermaid
graph LR
    subgraph "StartupPhase"
        P["SettingsPlugin"] -- "Load_settings.toml" --> R["Res_WindowSettings"]
        R --> G["init_window_pos"]
        G --> W["Query_mut_Window"]
        W -- "Apply_position_size" --> D["Display_Output"]
    end
```
Sources: [examples/window/persisting_window_settings.rs:48-74]()

---

# Page: Development and CI

# Development and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- .github/scripts/unpublished-crates.sh
- .github/workflows/action-on-PR-labeled.yml
- .github/workflows/ci-comment-failures.yml
- .github/workflows/ci.yml
- .github/workflows/dependencies.yml
- .github/workflows/docs.yml
- .github/workflows/example-run-report.yml
- .github/workflows/example-run.yml
- .github/workflows/post-release.yml
- .github/workflows/release.yml
- .github/workflows/security-static-analysis.yml
- .github/workflows/send-screenshots-to-pixeleagle.yml
- .github/workflows/update-caches.yml
- .github/workflows/validation-jobs.yml
- .github/workflows/welcome.yml

</details>



This document describes Bevy's continuous integration and development infrastructure, including GitHub Actions workflows, testing strategies, cache management, and automated tooling. This covers the technical implementation of CI/CD pipelines, validation jobs, and developer feedback systems.

For information about the project structure and feature flags, see [Project Structure and Features](#1.1).

## Overview

Bevy's CI/CD infrastructure is implemented using GitHub Actions workflows located in `.github/workflows/`, with a custom CI tool located at `tools/ci/` that encapsulates common test and lint commands [[.github/workflows/ci.yml:56](), [.github/workflows/ci.yml:90]()]. The system is designed to:

- Validate code changes across multiple platforms (Linux, macOS, Windows) [[.github/workflows/ci.yml:29-30]()]
- Test against multiple Rust toolchains (stable, nightly, MSRV) [[.github/workflows/update-caches.yml:50-66]()]
- Verify compilation for diverse targets (WASM, no_std, mobile platforms) [[.github/workflows/validation-jobs.yml:54](), [.github/workflows/validation-jobs.yml:92](), [.github/workflows/validation-jobs.yml:114](), [.github/workflows/ci.yml:158]()]
- Run visual regression tests using Pixel Eagle [[.github/workflows/example-run.yml:88-96](), [.github/workflows/example-run.yml:101-102]()]
- Provide automated feedback to pull request authors [[.github/workflows/example-run-report.yml:118-127]()].
- Manage build caches to optimize CI performance [[.github/workflows/update-caches.yml:134-143]()].
- Deploy documentation automatically [[.github/workflows/docs.yml:96-98]()].

The CI system uses a hierarchical caching strategy that builds and maintains caches daily to ensure fast feedback on pull requests [[.github/workflows/update-caches.yml:10-16]()].

Sources: [.github/workflows/ci.yml](), [.github/workflows/update-caches.yml](), [.github/workflows/validation-jobs.yml]()

## CI/CD Pipeline

For detailed documentation on GitHub Actions workflows, core CI jobs, and cache management strategies, see [CI/CD Pipeline](#10.1).

The main `ci.yml` workflow triggers on pull requests, merge groups, and pushes to release branches [[.github/workflows/ci.yml:6-11]()]. It orchestrates parallel jobs for building, testing, linting, and validation. Validation jobs run primarily in merge groups to reduce CI load on individual PRs while ensuring comprehensive pre-merge verification [[.github/workflows/validation-jobs.yml:28](), [.github/workflows/validation-jobs.yml:60](), [.github/workflows/validation-jobs.yml:104]()].

Title: Bevy CI/CD Trigger and Job Flow
```mermaid
graph TB
    subgraph "Trigger_Events"
        PR["Pull Request"] --> Build["Build Job"]
        MergeGroup["Merge Group"] --> BuildIOS["Build iOS"]
        PushMain["Push to main"] --> DeployDocs["Deploy Docs"]
        Schedule["Scheduled"] --> BuildCaches["Build Caches"]
    end
    
    subgraph "Core_CI_Workflow"
        Build --> CheckCompiles["Check Compiles"]
        CILints["CI Lints"] --> CheckCompiles
        Miri["Miri Job"]
        CheckCompilesNoStd["Check Compiles No Std"]
    end
    
    subgraph "Validation_Jobs"
        BuildIOS --> ValidationIOS["iOS Validation"]
        BuildAndroid["Build Android"] --> ValidationAndroid["Android Validation"]
        RunWASM["Run WASM Examples"] --> ValidationWASM["WASM Validation"]
        CheckUnusedDeps["Check Unused Dependencies"]
    end
    
    subgraph "Example_Testing"
        RunMacOS["Run MacOS Examples"] --> PixelEagle["Pixel Eagle"]
        RunLinux["Run Linux Examples"] --> PixelEagle
        PixelEagle --> ExampleRunReport["Example Run Report"]
    end

    Build --> RunMacOS
    BuildIOS --> ValidationIOS
    BuildAndroid --> ValidationAndroid
    RunWASM --> ValidationWASM
```

Title: Mapping CI Workflows to Code and Configuration Entities
```mermaid
graph LR
    subgraph "Natural_Language_Pipelines"
        CIWorkflow["Main CI Workflow"] -->|invokes| CIJob["Cargo Run CI Tool"]
        CacheWorkflow["Cache Update Workflow"] -->|restores| ActionCache["Actions Cache"]
        ValidationJob["iOS Validation Job"] -->|builds| MobileExample["Mobile Example"]
    end

    subgraph "Code_Entity_Space"
        CIWorkflow -.-> workflow_ci[".github/workflows/ci.yml"]
        CacheWorkflow -.-> workflow_caches[".github/workflows/update-caches.yml"]
        ValidationJob -.-> workflow_validation[".github/workflows/validation-jobs.yml"]
        CIJob -.-> tools_ci_main["tools/ci/src/main.rs"]
        MobileExample -.-> mobile_dir["examples/mobile/"]
    end
```

Sources: [.github/workflows/ci.yml:1-182](), [.github/workflows/validation-jobs.yml:1-197](), [.github/workflows/update-caches.yml:1-183]()

## Testing and Validation

For detailed documentation on validation workflows, Pixel Eagle visual regression, ambiguity detection, compile-fail tests, and benchmark configurations, see [Testing and Validation](#10.2).

Bevy validates mobile, web, and desktop support through specialized integration and validation jobs, alongside visual regression testing via Pixel Eagle [[.github/workflows/example-run.yml:24](), [.github/workflows/example-run.yml:99]()]. Examples capture screenshots using the `bevy_ci_testing` feature [[.github/workflows/example-run.yml:55]()], which are then compared against the `main` branch to catch unintended graphical regressions.

Title: Mapping Testing and Validation to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Testing"
        VisualRegression["Visual Regression Testing"] -->|uploads| PixelEagleAPI["Pixel Eagle API Client"]
        CiTesting["CI Testing Feature"] -->|captures| ScreenshotOutput["Screenshot Output"]
    end

    subgraph "Code_Entity_Space"
        VisualRegression -.-> pixeleagle_yml[".github/workflows/send-screenshots-to-pixeleagle.yml"]
        CiTesting -.-> example_run_yml[".github/workflows/example-run.yml"]
        ScreenshotOutput -.-> example_run_report[".github/workflows/example-run-report.yml"]
    end
```

Sources: [.github/workflows/validation-jobs.yml](), [.github/workflows/example-run.yml](), [.github/workflows/send-screenshots-to-pixeleagle.yml]()

## Development Tools

For detailed documentation on `tools/ci`, the example showcase runner, WASM build tooling, templated page generation, and macro utilities, see [Development Tools](#10.3).

The codebase includes dedicated helper tools located in `tools/` that standardize building, testing, and documentation tasks across developer machines and CI runners.

Title: Mapping Development Tools to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Systems"
        CITool["CI Runner"] -->|executes| CargoTest["cargo test"]
        CITool -->|executes| CargoClippy["cargo clippy"]
        Showcase["Example Showcase Runner"] -->|runs| BevyCiTesting["bevy_ci_testing feature"]
        WasmBuilder["WASM Build Tooling"] -->|compiles| WasmRunner["WASM Runner"]
    end

    subgraph "Code_Entity_Space"
        CITool -.-> tools_ci["tools/ci/src/main.rs"]
        WasmBuilder -.-> tools_build_wasm_example["tools/build-wasm-example"]
        BevyCiTesting -.-> bevy_ci_testing_feature["bevy_ci_testing feature flag"]
        Showcase -.-> tools_example_showcase["tools/example-showcase"]
    end
```

Sources: [.github/workflows/ci.yml:56](), [.github/workflows/ci.yml:90]()

## Error Codes and Contribution Guidelines

For detailed documentation on engine error codes (`B0001`-`B0006`), contribution guidelines, release migration guides in `_release-content/`, and style guides, see [Error Codes and Contribution Guidelines](#10.4).

Bevy maintains strict standards for code quality, formatting, breaking change migration management, and architecture documentation. Automated workflows monitor pull requests for required migration guides and release notes when specific labels are applied [[.github/workflows/action-on-PR-labeled.yml:18-79]()].

Sources: [.github/workflows/action-on-PR-labeled.yml:1-79]()

## Examples Catalog

For a comprehensive guide to the `examples/` directory categories (including stress tests and large scenes), registration in `Cargo.toml` and `README.md`, and execution instructions, see [Examples Catalog](#10.5).

The repository hosts an extensive suite of examples demonstrating everything from core ECS features to advanced PBR rendering, UI layout, and compute shaders. These examples double as validation targets in CI/CD pipelines and visual regression test beds.

Sources: [.github/workflows/example-run.yml:51-61]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- .github/scripts/unpublished-crates.sh
- .github/workflows/action-on-PR-labeled.yml
- .github/workflows/ci-comment-failures.yml
- .github/workflows/ci.yml
- .github/workflows/dependencies.yml
- .github/workflows/docs.yml
- .github/workflows/example-run-report.yml
- .github/workflows/example-run.yml
- .github/workflows/post-release.yml
- .github/workflows/release.yml
- .github/workflows/security-static-analysis.yml
- .github/workflows/send-screenshots-to-pixeleagle.yml
- .github/workflows/update-caches.yml
- .github/workflows/validation-jobs.yml
- .github/workflows/welcome.yml

</details>



## Purpose and Scope

This page documents Bevy's continuous integration and deployment infrastructure, focusing on the GitHub Actions workflows that validate code quality, run tests, and deploy documentation. The CI/CD pipeline ensures code correctness across multiple platforms, checks for regressions, and automates repetitive tasks.

For information about development tools and local testing, see Development Tools. For details about validation procedures and visual testing, see Testing and Validation.

Sources: [.github/workflows/ci.yml:1-12](), [.github/workflows/validation-jobs.yml:1-12]()

---

## Workflow Organization and Triggers

Bevy's CI/CD system consists of multiple specialized workflows organized in `.github/workflows/`.

### Workflow Interaction Map
```mermaid
graph TB
    subgraph "Primary Workflows"
        CI["ci.yml"]
        Validation["validation-jobs.yml"]
        Examples["example-run.yml"]
    end
    
    subgraph "Support Workflows"
        Docs["docs.yml"]
        Caches["update-caches.yml"]
        Deps["dependencies.yml"]
        Security["security-static-analysis.yml"]
        Release["release.yml"]
    end
    
    subgraph "Automation Workflows"
        ExampleReport["example-run-report.yml"]
        Labeled["action-on-PR-labeled.yml"]
        PostRelease["post-release.yml"]
        Welcome["welcome.yml"]
    end
    
    subgraph "Trigger Events"
        PR["pull_request"]
        MergeGroup["merge_group"]
        Push["push"]
        Schedule["schedule"]
        WorkflowRun["workflow_run"]
        LabeledEvent["pull_request_target"]
        Manual["workflow_dispatch"]
        ReleaseTag["tag push"]
    end
    
    PR --> CI
    PR --> Validation
    PR --> Examples
    PR --> Deps
    PR --> Security
    
    MergeGroup --> CI
    MergeGroup --> Validation
    MergeGroup --> Examples
    
    Push --> Docs
    Push --> Caches
    Push --> Deps
    Push --> Security
    
    Schedule --> Caches
    
    Examples --> WorkflowRun
    WorkflowRun --> ExampleReport
    CI --> WorkflowRun
    LabeledEvent --> Labeled
    Manual --> PostRelease
    Manual --> Docs
    Manual --> Caches
    Manual --> Release
    PR --> Welcome
    ReleaseTag --> Release
```

Sources: [.github/workflows/ci.yml:6-11](), [.github/workflows/validation-jobs.yml:6-15](), [.github/workflows/example-run.yml:6-13](), [.github/workflows/docs.yml:3-8](), [.github/workflows/update-caches.yml:6-15](), [.github/workflows/security-static-analysis.yml:3-7](), [.github/workflows/example-run-report.yml:10-14](), [.github/workflows/post-release.yml:4-5](), [.github/workflows/release.yml:14-16]()

### Concurrency Control

All workflows implement concurrency groups to prevent resource waste. If a new commit is pushed to a PR, the previous run is automatically cancelled.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `group` | `${{github.workflow}}-${{github.ref}}` | Isolates runs by workflow and branch |
| `cancel-in-progress` | `${{github.event_name == 'pull_request'}}` | Only cancels if the event is a PR update |

Sources: [.github/workflows/ci.yml:22-25](), [.github/workflows/validation-jobs.yml:13-15](), [.github/workflows/dependencies.yml:18-20]()

---

## Environment Variables and Configuration

Common environment variables are synchronized across workflows to ensure consistent build behavior:

### CI Environment Configuration
```mermaid
graph LR
    subgraph "Build_Configuration"
        CARGO_TERM_COLOR["CARGO_TERM_COLOR"]
        CARGO_INCREMENTAL["CARGO_INCREMENTAL"]
        CARGO_PROFILE_TEST_DEBUG["CARGO_PROFILE_TEST_DEBUG"]
        CARGO_PROFILE_DEV_DEBUG["CARGO_PROFILE_DEV_DEBUG"]
    end
    
    subgraph "Validation_Flags"
        RUSTFLAGS["RUSTFLAGS"]
    end
    
    CARGO_TERM_COLOR --> RUSTFLAGS
    CARGO_INCREMENTAL --> RUSTFLAGS
```

| Variable | Value | Rationale |
|----------|-------|-----------|
| `CARGO_TERM_COLOR` | `always` | Ensures colored output in logs for readability. |
| `CARGO_INCREMENTAL` | `0` | Incremental compilation slows CI and wastes cache space. |
| `CARGO_PROFILE_TEST_DEBUG` | `0` | Disable debug symbols for tests to reduce build times. |
| `CARGO_PROFILE_DEV_DEBUG` | `0` | Disable debug symbols for dev builds to reduce build times. |
| `RUSTFLAGS` | `"-C debuginfo=0 -D warnings"` | Disables debug info to speed up compilation and treats warnings as errors. |

Sources: [.github/workflows/ci.yml:14-22](), [.github/workflows/validation-jobs.yml:18-27](), [.github/workflows/update-caches.yml:18-25](), [.github/workflows/example-run.yml:15-21]()

---

## Main CI Workflow (ci.yml)

The primary CI workflow validates code on every pull request and merge. It consists of multiple parallel and sequential jobs.

### CI Job Hierarchy
```mermaid
graph TD
    Start["ci.yml Workflow Start"]
    
    subgraph "Parallel Initial Jobs"
        Build["build job<br/>os: windows, ubuntu, macos"]
        CI_Job["ci job<br/>lints & formatting"]
        Miri["miri job<br/>memory safety validation"]
    end
    
    subgraph "Compilation Validation"
        CheckCompiles["check-compiles"]
        CheckNoStd["check-compiles-no-std"]
    end
    
    Start --> Build
    Start --> CI_Job
    Start --> Miri
    
    Build --> CheckCompiles
    CI_Job --> CheckCompiles
    CI_Job --> CheckNoStd
```

Sources: [.github/workflows/ci.yml:27-182]()

### Code Entity Space: CI Job Orchestration
```mermaid
graph TD
    CIWorkflow["ci.yml"] -->|Runs| CargoRunCI["cargo run -p ci"]
    CargoRunCI -->|Dispatches Command| CIWorkspace["tools/ci/src/main.rs"]
    CIWorkspace -->|Executes Tests| CargoTest["cargo test --workspace"]
    CIWorkspace -->|Executes Lints| CargoClippy["cargo clippy"]
    CIWorkspace -->|Executes Compile Check| CargoCheck["cargo check --all-targets"]
    MiriJob["ci.yml miri job"] -->|Executes| CargoMiri["cargo miri test -p bevy_ecs"]
```

Sources: [.github/workflows/ci.yml:54-135](), [tools/ci/src/main.rs]()

### Build Job: Cross-Platform Testing

The `build` job runs on all three major platforms (`windows-latest`, `ubuntu-latest`, `macos-latest`) with a 40-minute timeout. It performs a checkout, restores cached dependencies, installs the `stable` Rust toolchain, installs Linux dependencies, and then executes tests via `cargo run -p ci -- test` [.github/workflows/ci.yml:69]().

Sources: [.github/workflows/ci.yml:40-70]()

### CI Job: Linting and Format Checks

The `ci` job runs linting tools on `ubuntu-latest` with a 30-minute timeout. It installs the `stable` Rust toolchain with `clippy` and `rustfmt` components, installs Linux dependencies, and executes custom lint checks via `cargo run -p ci -- lints` [.github/workflows/ci.yml:104]().

Sources: [.github/workflows/ci.yml:71-105]()

### Miri Job: Memory Safety Validation

The `miri` job validates ECS memory safety using Rust's Miri interpreter. It runs on `macos-latest` with a 60-minute timeout. It installs the `nightly` toolchain with the `miri` component and executes `cargo miri test -p bevy_ecs --features bevy_utils/debug` [.github/workflows/ci.yml:134](). Environment variables `RUSTFLAGS: -Zrandomize-layout` and `MIRIFLAGS: -Zmiri-disable-isolation` are set [.github/workflows/ci.yml:137-140]().

Sources: [.github/workflows/ci.yml:106-141]()

---

## Cache Management Strategy

The `update-caches.yml` workflow pre-builds dependencies to speed up CI runs. It runs daily via a cron schedule (`0 1 * * *`), on every push to the `main` branch, and can be triggered manually via `workflow_dispatch` [.github/workflows/update-caches.yml:6-16]().

### Cache Generation Pipeline
```mermaid
graph TD
    Trigger["update-caches.yml Trigger"] --> EnvJob["env Job<br/>(Extract MSRV)"]
    EnvJob --> BuildCachesJob["build-caches Job"]
    
    subgraph "Cache Lifecycle"
        Checkout["actions/checkout"] --> InstallToolchain["Install Rust toolchain"]
        InstallToolchain --> CargoUpdate["cargo update"]
        CargoUpdate --> RestoreCache["actions/cache/restore"]
        RestoreCache --> CheckCacheHit{Cache Hit?}
        CheckCacheHit -->|No| CargoFetch["cargo fetch"]
        CargoFetch --> BuildProfiles["cargo build --profile dev/test"]
        BuildProfiles --> SaveCache["actions/cache/save"]
        CheckCacheHit -->|Yes| End["Done"]
    end
    
    BuildCachesJob --> Checkout
```

Sources: [.github/workflows/update-caches.yml:25-183]()

### Cache Key Structure

The cache key format incorporates the runner OS, toolchain, target, hashes of `Cargo.toml` and `Cargo.lock`, and the current date:

`${{ runner.os }}-${{ matrix.toolchain }}-${{ matrix.target }}-${{ hashFiles('**/Cargo.toml') }}-${{ hashFiles('Cargo.lock') }}-${{ steps.get-date.outputs.date }}` [.github/workflows/update-caches.yml:142]()

Sources: [.github/workflows/update-caches.yml:109-144]()

---

## Validation Workflows

The `validation-jobs.yml` workflow provides extended platform validation, running only on `merge_group` events to conserve resources [.github/workflows/validation-jobs.yml:6-28]().

*   `build-and-install-on-iOS`: Builds mobile examples in `examples/mobile` via Xcode in iOS Simulator [.github/workflows/validation-jobs.yml:27-58]().
*   `build-android`: Builds JNI shared libraries via `cargo-ndk` and packages them with Gradle [.github/workflows/validation-jobs.yml:59-102]().
*   `run-examples-on-wasm`: Builds WebAssembly targets and runs headless browser tests via Playwright [.github/workflows/validation-jobs.yml:103-160]().
*   `build-without-default-features`: Validates core crates compile without default features [.github/workflows/validation-jobs.yml:161-178]().

Sources: [.github/workflows/validation-jobs.yml:27-197]()

---

## Documentation Deployment

The `docs.yml` workflow deploys API documentation to GitHub Pages on pushes to `main` or manual trigger [.github/workflows/docs.yml:3-9](). It sets `RUSTDOCFLAGS` with `-Zunstable-options --cfg=docsrs --generate-link-to-definition` and scrapes examples using rustdoc [.github/workflows/docs.yml:64-68]().

Sources: [.github/workflows/docs.yml:1-98]()

---

## Visual Regression Testing

### Example Run Workflow

The `example-run.yml` workflow runs examples with `bevy_ci_testing` enabled to automate frame capture and exit [.github/workflows/example-run.yml:55](). It captures screenshots on macOS (Metal) and Linux (Vulkan via `xvfb-run`), uploading them as workflow artifacts [.github/workflows/example-run.yml:65-77]().

Sources: [.github/workflows/example-run.yml:1-167]()

---

## Crates.io Release Workflow

The `release.yml` workflow handles publishing workspace crates to crates.io using Trusted Publishing [.github/workflows/release.yml:3](). It uses `.github/scripts/unpublished-crates.sh` to determine which crates have newer versions not yet published on crates.io [.github/workflows/release.yml:81]().

Sources: [.github/workflows/release.yml:1-141](), [.github/scripts/unpublished-crates.sh:1-36]()

---

## Summary Table: All Workflows

| Workflow | Trigger | Primary Purpose |
|----------|---------|----------------|
| `ci.yml` | PR, merge_group, push release-* | Core validation: build, test, lint, Miri |
| `validation-jobs.yml` | merge_group | Extended platform testing (iOS, Android, WASM) |
| `example-run.yml` | PR, merge_group, push main | Visual regression testing & screenshots |
| `docs.yml` | push main, manual | Deploy API documentation to GitHub Pages |
| `update-caches.yml` | push main, schedule, manual | Pre-build dependency caches for all platforms |
| `dependencies.yml` | PR/push affecting Cargo.toml | Security advisories, license, and ban checks |
| `release.yml` | manual (on tag) | Publish Bevy crates to crates.io |
| `example-run-report.yml` | workflow_run (Example Run) | Screenshot comparison feedback on PRs |
| `action-on-PR-labeled.yml` | label added to PR | Migration guide/release note reminders |
| `post-release.yml` | manual | Version bump after release via `cargo-release` |
| `security-static-analysis.yml` | push/PR main | CodeQL analysis and workflow security (zizmor) |

Sources: [.github/workflows/ci.yml](), [.github/workflows/validation-jobs.yml](), [.github/workflows/example-run.yml](), [.github/workflows/docs.yml](), [.github/workflows/update-caches.yml](), [.github/workflows/dependencies.yml](), [.github/workflows/example-run-report.yml](), [.github/workflows/action-on-PR-labeled.yml](), [.github/workflows/post-release.yml](), [.github/workflows/security-static-analysis.yml](), [.github/workflows/release.yml]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/example-run/ambiguity_detection.ron
- .github/example-run/testbed_2d.ron
- .github/example-run/testbed_3d.ron
- benches/Cargo.toml
- benches/benches/bevy_ecs/world/entity_fetch.rs
- benches/benches/bevy_ecs/world/mod.rs
- benches/benches/bevy_ecs/world/world_get.rs
- benches/benches/bevy_reflect/list.rs
- benches/benches/bevy_reflect/map.rs
- benches/benches/bevy_reflect/path.rs
- benches/benches/bevy_reflect/struct.rs
- benches/benches/bevy_tasks/iter.rs
- crates/bevy_app/src/schedule_runner.rs
- crates/bevy_derive/Cargo.toml
- crates/bevy_dev_tools/src/ci_testing/config.rs
- crates/bevy_dev_tools/src/ci_testing/mod.rs
- crates/bevy_dev_tools/src/ci_testing/systems.rs
- crates/bevy_dev_tools/src/schedule_data/mod.rs
- crates/bevy_dev_tools/src/schedule_data/plugin.rs
- crates/bevy_dev_tools/src/schedule_data/serde.rs
- crates/bevy_ecs/macros/Cargo.toml
- crates/bevy_ecs/src/query/access_iter.rs
- crates/bevy_encase_derive/Cargo.toml
- crates/bevy_render/macros/Cargo.toml
- examples/app/custom_loop.rs
- examples/app/headless.rs
- examples/ecs/ecs_guide.rs
- examples/testbed/helpers.rs
- tests/ecs/ambiguity_detection.rs

</details>



This document describes Bevy's comprehensive testing and validation infrastructure, ensuring code quality, platform compatibility, performance stability, and visual correctness across multiple operating systems and build configurations.

## Purpose and Scope

Bevy's validation system operates across multiple dimensions:
- **Functional Testing**: Unit and integration tests executed via cargo test across platforms [`.github/workflows/ci.yml:28-62`]().
- **Ambiguity Detection**: Automated checks to ensure ECS systems do not have unhandled race conditions or conflicting accesses [tests/ecs/ambiguity_detection.rs:1-12]().
- **Visual Regression Testing**: Screenshot comparison via Pixel Eagle using automated testing plugins [`.github/workflows/send-screenshots-to-pixeleagle.yml:51-118`]() and [crates/bevy_dev_tools/src/ci_testing/mod.rs:18-30]().
- **Performance Benchmarking**: Criterion-based benchmarks defined in `benches/` for ECS, math, rendering, and reflection [`benches/Cargo.toml:1-15`]().
- **Compile-Fail Tests**: Validating that invalid API usages fail at compile-time.

Sources: [`.github/workflows/ci.yml:28-62`](), [tests/ecs/ambiguity_detection.rs:1-12](), [crates/bevy_dev_tools/src/ci_testing/mod.rs:18-30](), [`benches/Cargo.toml:1-15`]()

## Ambiguity Detection Infrastructure

Bevy's ECS scheduler includes a built-in mechanism to detect system ambiguities—situations where two systems access the same component or resource mutably without an explicit ordering constraint, which can lead to non-deterministic execution order.

The integration test `tests/ecs/ambiguity_detection.rs` verifies that initializing the engine with `DefaultPlugins` does not introduce unintended ambiguities [tests/ecs/ambiguity_detection.rs:1-12](). It configures `ScheduleBuildSettings` with `LogLevel::Warn` and disables `auto_insert_apply_deferred` to enforce a strict verification bar [tests/ecs/ambiguity_detection.rs:32-45]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestEntry["Ambiguity Detection Test"]
        MainAppCheck["Verify Main App Schedules"]
        RenderAppCheck["Verify Render App Schedules"]
    end

    subgraph "CodeEntitySpace"
        AppSetup["App::new() [tests/ecs/ambiguity_detection.rs:15]"]
        Settings["ScheduleBuildSettings [tests/ecs/ambiguity_detection.rs:32]"]
        Counter["count_ambiguities() [tests/ecs/ambiguity_detection.rs:83]"]
        Assert["assert_eq!(total, 0) [tests/ecs/ambiguity_detection.rs:55]"]
    end

    TestEntry --> AppSetup
    AppSetup --> Settings
    Settings --> MainAppCheck
    Settings --> RenderAppCheck
    MainAppCheck --> Counter
    RenderAppCheck --> Counter
    Counter --> Assert
```
*Diagram: Bridging natural language test concepts to ECS code entities in `ambiguity_detection.rs`.*

Sources: [tests/ecs/ambiguity_detection.rs:1-102]()

The `count_ambiguities` helper iterates through all registered schedules in a `SubApp`, initializes them against the world, and queries the underlying schedule graph for conflicting system pairs [tests/ecs/ambiguity_detection.rs:83-102]().

Sources: [tests/ecs/ambiguity_detection.rs:83-102]()

## Visual Regression Testing and CI Testing Plugin

Visual regression testing detects unintended graphical changes by capturing screenshots during automated example execution. 

### CI Testing Plugin

The `bevy_dev_tools` crate provides the `CiTestingPlugin` to automate headless or scripted testing scenarios [crates/bevy_dev_tools/src/ci_testing/mod.rs:18-30](). It loads a configuration file specified by the `CI_TESTING_CONFIG` environment variable (defaulting to `ci_testing_config.ron`), which controls automated events, fixed frame durations, and screenshot timing [crates/bevy_dev_tools/src/ci_testing/mod.rs:33-80]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigLoading["Load Testing Configuration"]
        EventDispatch["Dispatch Automated Events"]
        FrameStepping["Fixed Frame Time Step"]
    end

    subgraph "CodeEntitySpace"
        PluginStruct["CiTestingPlugin [crates/bevy_dev_tools/src/ci_testing/mod.rs:29]"]
        ConfigStruct["CiTestingConfig [crates/bevy_dev_tools/src/ci_testing/config.rs]"]
        SendEventsSys["send_events [crates/bevy_dev_tools/src/ci_testing/systems.rs:85]"]
        TimeStrategy["TimeUpdateStrategy::ManualDuration [crates/bevy_dev_tools/src/ci_testing/mod.rs:77]"]
    end

    ConfigLoading --> PluginStruct
    PluginStruct --> ConfigStruct
    ConfigStruct --> TimeStrategy
    EventDispatch --> SendEventsSys
    FrameStepping --> TimeStrategy
```
*Diagram: Bridging CI testing concepts to code structures in `bevy_dev_tools`.*

Sources: [crates/bevy_dev_tools/src/ci_testing/mod.rs:18-80]()

Sources: [crates/bevy_dev_tools/src/ci_testing/mod.rs:18-80](), [`.github/workflows/send-screenshots-to-pixeleagle.yml:51-118`]()

## Benchmarking Infrastructure (`benches/`)

Bevy maintains a suite of performance benchmarks under the `benches/` workspace directory using **Criterion** [benches/Cargo.toml:1-13](). Because standard benchmarks can conflict with cargo harness defaults, `benches/Cargo.toml` disables autobenches and defines explicit targets [benches/Cargo.toml:7-187]().

### Benchmark Modules and Execution

Benchmarks are categorized by engine sub-systems:
- **ECS**: Evaluates world creation, entity spawning, query fetching, command queues, and sparse-set vs table lookups [`benches/benches/bevy_ecs/world/mod.rs:20-51`]().
- **Math**: Evaluates curve evaluation, bezier interpolation, and vector math.
- **Reflection**: Measures dynamic property getting/setting across struct, map, and list types.

For instance, `world_get.rs` benchmarks entity retrieval speeds against both table-stored and sparse-set components [benches/benches/bevy_ecs/world/world_get.rs:73-100]().

Sources: [`benches/Cargo.toml:1-187`](), [`benches/benches/bevy_ecs/world/mod.rs:20-51`](), [`benches/benches/bevy_ecs/world/world_get.rs:73-100`]()

## Integration Tests (`tests/`) and Compile-Fail Tests

The `tests/` directory contains integration tests verifying multi-crate interactions, schedule runners, and edge cases.

### Schedule Runner and Headless Apps

Many logic-driven integration tests and non-visual environments run using `ScheduleRunnerPlugin` provided by `bevy_app` [crates/bevy_app/src/schedule_runner.rs:37-53](). As demonstrated in `examples/app/headless.rs`, apps can run with `RunMode::Once` or `RunMode::Loop` without requiring windowing or rendering plugins [examples/app/headless.rs:1-46]().

### Compile-Fail Testing

To ensure that incorrect type constructions, lifetime violations, or misuses of macros (such as derive macros for reflection or ECS components) are caught at compile time, Bevy uses compile-fail tests. These tests use specific harness attributes or external test macros to verify that cargo fails compilation with expected error codes when invalid code blocks are introduced.

Sources: [crates/bevy_app/src/schedule_runner.rs:37-53](), [examples/app/headless.rs:1-46]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_asset/macros/src/lib.rs
- crates/bevy_derive/src/lib.rs
- crates/bevy_encase_derive/src/lib.rs
- crates/bevy_gizmos/macros/src/lib.rs
- crates/bevy_macro_utils/Cargo.toml
- crates/bevy_macro_utils/src/bevy_manifest.rs
- crates/bevy_macro_utils/src/lib.rs
- crates/bevy_reflect/derive/src/meta.rs
- crates/bevy_state/macros/src/lib.rs
- docs-template/features.md.tpl
- errors/B0003.md
- errors/Cargo.toml
- errors/src/lib.rs
- examples/mobile/Cargo.toml
- tests-integration/simple-ecs-test/Cargo.toml
- tools/build-templated-pages/Cargo.toml
- tools/build-templated-pages/src/examples.rs
- tools/build-templated-pages/src/features.rs
- tools/build-templated-pages/src/main.rs
- tools/build-wasm-example/Cargo.toml
- tools/build-wasm-example/src/main.rs
- tools/ci/Cargo.toml
- tools/ci/src/main.rs
- tools/example-showcase/Cargo.toml
- tools/example-showcase/src/main.rs

</details>



This document describes Bevy's development automation tools, including the unified CI runner, example showcase infrastructure, WASM build tooling, templated page generation, release content export utilities, and macro support functions like `bevy_macro_utils`. These tools ensure code quality, prevent rendering regressions, and automate the maintenance of the engine's extensive documentation and example library.

## CI Runner Tool (`tools/ci`)

Bevy uses a custom Rust-based tool located in `tools/ci` to provide a unified interface for local development and GitHub Actions. This tool encapsulates complex cargo commands, feature matrix testing, and linting rules, ensuring consistency across different environments.

### Command Structure
The CI tool is executed via `cargo run -p ci -- <COMMAND>` and supports several primary actions. The main entry point uses `argh` to parse arguments and execute the CI logic [tools/ci/src/main.rs:10-12]().

The tool organizes its logic into modular components:
- `args`: Defines the CLI interface [tools/ci/src/main.rs:3-3]().
- `ci`: Contains the core logic for running the CI pipeline [tools/ci/src/main.rs:4-4]().
- `commands`: Implements the specific shell commands (cargo, clippy, etc.) [tools/ci/src/main.rs:5-5]().
- `prepare`: Handles environment preparation [tools/ci/src/main.rs:6-6]().

### Code Entity Mapping: CI Execution Flow
```mermaid
graph TD
    subgraph "CLI_Interface"
        Main["tools/ci/src/main.rs: main()"]
        Argh["argh::from_env::<CI>()"]
    end

    subgraph "Execution_Logic"
        CI_Run["ci.rs: CI::run()"]
        SubCmds["commands.rs: Command implementation"]
    end

    subgraph "External_Tools"
        Cargo["cargo test/clippy"]
        Rustfmt["rustfmt"]
    end

    Main --> Argh
    Argh --> CI_Run
    CI_Run --> SubCmds
    SubCmds --> Cargo
    SubCmds --> Rustfmt
```

Sources: [tools/ci/src/main.rs:1-12]()

## Example Showcase and Visual Testing

Bevy maintains extensive infrastructure for running examples, taking screenshots, and comparing them against a baseline to detect rendering regressions.

### Example Showcase Runner (`tools/example-showcase`)
The `example-showcase` tool is a multi-purpose utility used to run examples in bulk, generate website content, and build WASM versions of examples [tools/example-showcase/src/main.rs:1-124]().

**Key Functionalities (`Action` enum):**
- **`Run`**: Executes examples with specific configurations, such as WGPU backends (`wgpu_backend`), stop frames (`stop_frame`), and screenshot triggers (`screenshot_frame`) [tools/example-showcase/src/main.rs:47-95](). It can inject CI-specific testing logic by creating an `example_showcase_config.ron` file and enabling the `bevy_ci_testing` feature [tools/example-showcase/src/main.rs:197-215]().
- **`BuildWebsiteList`**: Generates Markdown files for the Bevy website's example gallery using `content_folder` and a specific `WebApi` [tools/example-showcase/src/main.rs:97-105]().
- **`BuildWasmExamples`**: Compiles examples to WASM with optional size optimizations via `wasm-opt` [tools/example-showcase/src/main.rs:107-123]().

Sources: [tools/example-showcase/src/main.rs:1-124](), [tools/example-showcase/Cargo.toml:1-18]()

## WASM Build Tooling

Bevy provides specialized tooling for building and testing the engine in WebAssembly environments via the `build-wasm-example` and `example-showcase` crates.

### WASM Build Process (`tools/build-wasm-example`)
The `build-wasm-example` tool orchestrates the compilation of examples for the web and optionally runs browser-based tests using Playwright [tools/build-wasm-example/src/main.rs:1-122]().

1. **Compilation**: Examples are built for the `wasm32-unknown-unknown` target [tools/build-wasm-example/src/main.rs:90-93](). It forces `getrandom_backend="wasm_js"` via `RUSTFLAGS` [tools/build-wasm-example/src/main.rs:94-94]().
2. **Binding Generation**: It uses `wasm-bindgen` to generate the JavaScript glue code and Wasm binary in `examples/wasm/target` [tools/build-wasm-example/src/main.rs:98-103]().
3. **Optimization**: If `optimize_size` is enabled, it runs `wasm-opt -Oz` [tools/build-wasm-example/src/main.rs:105-108]().
4. **Validation**: If `test` is enabled, it triggers `npx playwright test` to run the examples in headless browsers like Chromium, Firefox, or Webkit [tools/build-wasm-example/src/main.rs:110-120]().

Sources: [tools/build-wasm-example/src/main.rs:1-122](), [tools/build-wasm-example/Cargo.toml:1-14]()

## Templated Page Generation (`tools/build-templated-pages`)

The `build-templated-pages` tool is responsible for generating various documentation and website content from templates. This ensures consistency and reduces manual effort in maintaining information derived from the codebase itself, such as lists of features or examples.

### Implementation Details
The tool uses the `tera` templating engine and `toml_edit` for parsing `Cargo.toml` files to extract relevant data [tools/build-templated-pages/Cargo.toml:1-18](). It processes templates like `docs-template/features.md.tpl` to generate dynamic feature matrices and profile classifications [tools/build-templated-pages/src/examples.rs:1-148]().

### Code Entity Mapping: Templated Page Generation
```mermaid
graph TD
    subgraph "build-templated-pages"
        Main["tools/build-templated-pages/src/main.rs"]
        ExamplesMod["tools/build-templated-pages/src/examples.rs: check()"]
    end

    subgraph "Dependencies"
        Tera["tera (Templating Engine)"]
        TomlEdit["toml_edit (TOML Parser)"]
    end

    subgraph "Input_Files"
        CargoToml["Cargo.toml"]
    end

    Main --> ExamplesMod
    ExamplesMod --> Tera
    ExamplesMod --> TomlEdit
    TomlEdit --> CargoToml
```

Sources: [tools/build-templated-pages/Cargo.toml:1-18](), [tools/build-templated-pages/src/examples.rs:1-148]()

## Release Content Export Tool (`export-content`)

The `export-content` tool is designed to generate release notes and migration guides from structured Markdown files located in the `_release-content/` directory. This automates the process of compiling release information, ensuring that all relevant changes are documented and presented consistently across versions.

### Content Structure
The `_release-content/` directory contains subdirectories for release notes and migration guides. Each file corresponds to a specific feature or change (e.g., migration guides or release entries for compressed image savers or updated renderer modules).

Sources: [tools/build-templated-pages/src/main.rs:1-1]()

## Macro Utilities and Manifest Resolution (`bevy_macro_utils`)

The `bevy_macro_utils` crate provides helper types and functions for writing macros across the Bevy ecosystem, featuring robust `Cargo.toml` parsing and workspace path resolution [crates/bevy_macro_utils/Cargo.toml:1-28](), [crates/bevy_macro_utils/src/lib.rs:1-34]().

### Bevy Manifest Utility
`BevyManifest` parses `Cargo.toml` files using `toml_edit` to locate the correct path to Bevy crates, ensuring proc-macros function even when crates are renamed or aliased [crates/bevy_macro_utils/src/bevy_manifest.rs:15-18]().

**Key Functions:**
- `BevyManifest::shared`: Provides access to a globally cached map of parsed manifests protected by a `RwLock`, preventing redundant disk I/O during macro expansion [crates/bevy_macro_utils/src/bevy_manifest.rs:24-51]().
- `BevyManifest::maybe_get_path`: Resolves a crate name (e.g., `bevy_ecs`) to a valid `syn::Path`, checking direct dependencies and dev-dependencies [crates/bevy_macro_utils/src/bevy_manifest.rs:84-113]().

### Code Entity Mapping: Manifest Resolution
```mermaid
graph LR
    subgraph "bevy_manifest_rs"
        Shared["BevyManifest::shared()"]
        GetPath["BevyManifest::get_path(name)"]
        MaybePath["BevyManifest::maybe_get_path(name)"]
    end

    subgraph "External_State"
        CargoToml["Cargo.toml"]
        EnvVar["CARGO_MANIFEST_DIR"]
    end

    Shared --> EnvVar
    Shared --> CargoToml
    GetPath --> MaybePath
    MaybePath --> Shared
```

Sources: [crates/bevy_macro_utils/Cargo.toml:1-28](), [crates/bevy_macro_utils/src/lib.rs:1-34](), [crates/bevy_macro_utils/src/bevy_manifest.rs:1-136]()

## Summary of Key Tooling Entities

| Entity | Code Path | Responsibility |
| :--- | :--- | :--- |
| `ci` | `tools/ci` | Unified test/lint/compile runner [tools/ci/src/main.rs:1-12](). |
| `example-showcase` | `tools/example-showcase` | Bulk example execution and website generation [tools/example-showcase/src/main.rs:1-124](). |
| `build-wasm-example` | `tools/build-wasm-example` | WASM compilation and browser testing orchestrator [tools/build-wasm-example/src/main.rs:1-122](). |
| `build-templated-pages` | `tools/build-templated-pages` | Synchronizes documentation templates with engine features [tools/build-templated-pages/Cargo.toml:1-18](). |
| `export-content` | `_release-content/` | Generates release notes and migration guides. |
| `BevyManifest` | `crates/bevy_macro_utils` | Programmatic access to Bevy workspace structure for macros [crates/bevy_macro_utils/src/bevy_manifest.rs:15-18](). |

Sources: [tools/ci/src/main.rs:1-12](), [tools/example-showcase/src/main.rs:1-124](), [tools/build-wasm-example/src/main.rs:1-122](), [tools/build-templated-pages/Cargo.toml:1-18](), [crates/bevy_macro_utils/src/bevy_manifest.rs:15-18]()

---

# Page: Error Codes and Contribution Guidelines

# Error Codes and Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cargo/config_aliases.toml
- .cargo/config_fast_builds.toml
- .github/FUNDING.yml
- CONTRIBUTING.md
- LICENSE-APACHE
- LICENSE-MIT
- README.md
- clippy.toml
- crates/bevy_dylib/src/lib.rs
- examples/wasm/index.html
- src/lib.rs
- tools/example-showcase/asset-source-website.patch
- tools/example-showcase/window-settings-wasm.patch
- typos.toml

</details>



This section documents Bevy's standardized error reporting system, error types (`BevyError`, `Severity`, `ErrorContext`), contribution workflows, CI infrastructure, and stylistic standards required for engine and example code.

## Error Code and Handling System

Bevy provides a structured error handling and reporting architecture designed around fallible systems, commands, observers, and run conditions [crates/bevy_ecs/src/error/mod.rs:1-8](). 

### `BevyError` and Severity

The `BevyError` type acts as a universal error wrapper that implements a blanket conversion from any type implementing Rust's `Error` trait [crates/bevy_ecs/src/error/bevy_error.rs:9-10](). 

*   **Severity:** Each `BevyError` carries a `Severity` level (such as `Severity::Panic`, `Severity::Error`, `Severity::Warning`, `Severity::Info`, `Severity::Debug`, `Severity::Trace`, or `Severity::Ignore`) [crates/bevy_ecs/src/error/bevy_error.rs:14-22](). This severity controls how fallback handlers respond to the error [crates/bevy_ecs/src/error/bevy_error.rs:17-20](). Severities can be adjusted locally using `.with_severity()` or `.map_severity()` on any `Result` [crates/bevy_ecs/src/error/bevy_error.rs:23]().
*   **Backtraces:** When compiled with the `backtrace` Cargo feature, `BevyError` captures a backtrace upon construction [crates/bevy_ecs/src/error/bevy_error.rs:29-31](). Full backtraces can be unlocked via the `BEVY_BACKTRACE=full` environment variable [crates/bevy_ecs/src/error/bevy_error.rs:38-39]().
*   **Context:** Context messages can be attached to `Result` or `Option` values via `.context()` or `.with_context()` [crates/bevy_ecs/src/error/bevy_error.rs:44-50]().

Errors occurring in ECS constructs are intercepted by an `ErrorHandler` managed through `FallbackErrorHandler` [crates/bevy_ecs/src/error/handler.rs:105-117](). The default error handler is `match_severity`, which routes errors based on their severity level [crates/bevy_ecs/src/error/handler.rs:121-138](). Additional built-in handlers include `panic`, `error`, `warn`, `info`, `debug`, `trace`, and `ignore` [crates/bevy_ecs/src/error/handler.rs:149-199]().

Diagram: Universal Error Handling Flow
```mermaid
graph TD
    subgraph "ErrorCreation"
        RUST_ERR["std::error::Error"]
        BEVY_ERR_FROM["BevyError::from(E)"]
        CONTEXT_EXT["ContextExt::context()"]
    end

    subgraph "BevyErrorStructure"
        BEVY_ERROR_TYPE["bevy_ecs::error::BevyError"]
        INNER_BEVY_ERROR["InnerBevyError"]
        SEVERITY_FIELD["Severity"]
    end

    subgraph "ErrorHandlers"
        FALLBACK_HANDLER["bevy_ecs::error::handler::FallbackErrorHandler"]
        MATCH_SEVERITY["bevy_ecs::error::handler::match_severity()"]
        PANIC_HANDLER["bevy_ecs::error::handler::panic()"]
        WARN_HANDLER["bevy_ecs::error::handler::warn()"]
        IGNORE_HANDLER["bevy_ecs::error::handler::ignore()"]
    end

    RUST_ERR -- "Converted" --> BEVY_ERR_FROM
    BEVY_ERR_FROM -- "Produces" --> BEVY_ERROR_TYPE
    CONTEXT_EXT -- "Enriches" --> BEVY_ERROR_TYPE
    BEVY_ERROR_TYPE -- "Wraps" --> INNER_BEVY_ERROR
    INNER_BEVY_ERROR -- "Carries" --> SEVERITY_FIELD
    BEVY_ERROR_TYPE -- "Dispatched to" --> FALLBACK_HANDLER
    FALLBACK_HANDLER -- "Delegates to" --> MATCH_SEVERITY
    MATCH_SEVERITY -- "Severity::Panic" --> PANIC_HANDLER
    MATCH_SEVERITY -- "Severity::Warning" --> WARN_HANDLER
    MATCH_SEVERITY -- "Severity::Ignore" --> IGNORE_HANDLER
```
Sources: [crates/bevy_ecs/src/error/bevy_error.rs:1-183](), [crates/bevy_ecs/src/error/handler.rs:104-199](), [crates/bevy_ecs/src/error/mod.rs:1-82]()

---

## Contribution Guidelines

Contributing to Bevy requires following structured development guidelines, automated CI checks, and stylistic requirements [CONTRIBUTING.md:1-4]().

### Workflow and CI Checks
*   **New Contributors:** New contributors are welcomed via automated GitHub workflows that point to the contribution guide and AI usage policies [.github/workflows/welcome.yml:1-49]().
*   **PR Feedback:** Automated workflows inspect pull requests for missing example metadata or outdated readmes, posting guidance comments when checks fail [.github/workflows/ci-comment-failures.yml:1-161]().
*   **Visual Regression:** Visual tests run pixel-level comparisons using Pixel Eagle via GitHub Actions workflows [.github/workflows/send-screenshots-to-pixeleagle.yml:1-117]().
*   **Spell Checking:** Bevy enforces spelling rules via `typos.toml`, containing explicit allowances for rendering terms like `metalness`, `LOD`, and mathematical reparameterizations [typos.toml:1-44]().

### Faster Development Builds
To accelerate local compilation, developers can copy and configure [.cargo/config_fast_builds.toml]() to enable alternative linkers and nightly compiler optimizations [.cargo/config_fast_builds.toml:1-169]().
*   **Linkers:** Configures `LLD` (`rust-lld.exe`) for Windows [.cargo/config_fast_builds.toml:143-154]() and `Mold` for Linux [.cargo/config_fast_builds.toml:85-94]().
*   **Nightly Flags:** Unlocks experimental flags like `-Zshare-generics`, `-Zthreads=0`, and `-Zcache-proc-macros` [.cargo/config_fast_builds.toml:34-73]().

Sources: [CONTRIBUTING.md:1-4](), [.cargo/config_fast_builds.toml:1-169](), [.github/workflows/send-screenshots-to-pixeleagle.yml:1-117](), [typos.toml:1-44](), [.github/workflows/ci-comment-failures.yml:1-161](), [.github/workflows/welcome.yml:1-49]()

---

## Engine and Example Style Guide

Bevy code emphasizes idiomatic Rust patterns, modular ECS principles, and high test coverage.

### Fallible Systems and Error Examples
Fallible systems return `Result<(), BevyError>` and can be registered like normal systems [examples/ecs/error_handling.rs:29-33](). Errors can be caught locally or logged using customized error handlers [examples/ecs/error_handling.rs:38-44]().

```rust
fn failing_system(world: &mut World) -> Result {
    world
        .get_resource::<UninitializedResource>()
        .ok_or("Resource not initialized")
        .with_severity(Severity::Warning)?;
    Ok(())
}
```

### Example Organization and Assets
*   **Asset Path Patches:** Web and example showcase runners patch asset loading paths to reference `/assets/examples` correctly [tools/example-showcase/asset-source-website.patch:1-13]().
*   **Dependency Updates:** Dependabot manages cargo dependencies and wgpu upgrades weekly [.github/dependabot.yml:1-30]().

Diagram: CI and Build Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WELCOME_DESC["Welcome Automation"]
        FAILURE_DESC["CI Failure Feedback"]
        SCREENSHOT_DESC["Pixel Regression Testing"]
    end

    subgraph "CodeEntitySpace"
        WELCOME_WORKFLOW[".github/workflows/welcome.yml"]
        FAILURES_WORKFLOW[".github/workflows/ci-comment-failures.yml"]
        PIXELEAGLE_WORKFLOW[".github/workflows/send-screenshots-to-pixeleagle.yml"]
        FAST_BUILDS[".cargo/config_fast_builds.toml"]
        TYPOS_CONF["typos.toml"]
        BEVY_ERROR["bevy_ecs::error::BevyError"]
        FALLBACK_HANDLER["bevy_ecs::error::handler::FallbackErrorHandler"]
        ERROR_HANDLING_EXAMPLE["examples/ecs/error_handling.rs"]
    end

    WELCOME_DESC -- "Implemented by" --> WELCOME_WORKFLOW
    FAILURE_DESC -- "Implemented by" --> FAILURES_WORKFLOW
    SCREENSHOT_DESC -- "Implemented by" --> PIXELEAGLE_WORKFLOW
    WELCOME_WORKFLOW -- "Greets" --> PR["Pull Request"]
    FAILURES_WORKFLOW -- "Comments on" --> PR
    PIXELEAGLE_WORKFLOW -- "Uploads Screenshots" --> PIXEL_EAGLE["Pixel Eagle Service"]
    FAST_BUILDS -- "Optimizes" --> RUST_COMPILER["rustc / Cargo"]
    TYPOS_CONF -- "Lints Docs" --> REPO_FILES["Markdown/Source Files"]
    BEVY_ERROR -- "Handled by" --> FALLBACK_HANDLER
    ERROR_HANDLING_EXAMPLE -- "Demonstrates" --> BEVY_ERROR
```
Sources: [examples/ecs/error_handling.rs:1-189](), [tools/example-showcase/asset-source-website.patch:1-13](), [.github/dependabot.yml:1-30](), [.github/workflows/welcome.yml:1-49](), [.github/workflows/ci-comment-failures.yml:1-161](), [.github/workflows/send-screenshots-to-pixeleagle.yml:1-117]()

---

# Page: Examples Catalog

# Examples Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- crates/bevy_app/src/lib.rs
- crates/bevy_app/src/plugin.rs
- crates/bevy_app/src/plugin_group.rs
- crates/bevy_internal/Cargo.toml
- crates/bevy_internal/src/default_plugins.rs
- crates/bevy_internal/src/lib.rs
- crates/bevy_internal/src/prelude.rs
- docs-template/EXAMPLE_README.md.tpl
- docs/cargo_features.md
- examples/2d/mesh2d_arcs.rs
- examples/2d/pixel_grid_snap.rs
- examples/2d/text2d.rs
- examples/3d/3d_scene.rs
- examples/3d/camera_sub_view.rs
- examples/3d/orthographic.rs
- examples/3d/parenting.rs
- examples/3d/pbr.rs
- examples/3d/render_to_texture.rs
- examples/3d/split_screen.rs
- examples/3d/two_passes.rs
- examples/3d/vertex_colors.rs
- examples/README.md
- examples/app/plugin_group.rs
- examples/asset/alter_mesh.rs
- examples/asset/alter_sprite.rs
- examples/asset/asset_loading.rs
- examples/asset/hot_asset_reloading.rs
- examples/asset/multi_asset_sync.rs
- examples/camera/2d_top_down_camera.rs
- examples/camera/camera_orbit.rs
- examples/camera/projection_zoom.rs
- examples/math/custom_primitives.rs
- examples/movement/physics_in_fixed_timestep.rs
- examples/stress_tests/bevymark.rs
- examples/stress_tests/many_animated_sprites.rs
- examples/stress_tests/many_buttons.rs
- examples/stress_tests/many_cubes.rs
- examples/stress_tests/many_foxes.rs
- examples/stress_tests/many_gizmos.rs
- examples/stress_tests/many_glyphs.rs
- examples/stress_tests/many_lights.rs
- examples/stress_tests/many_morph_targets.rs
- examples/stress_tests/many_sprites.rs
- examples/stress_tests/text_pipeline.rs
- examples/ui/render_ui_to_texture.rs
- examples/window/multiple_windows.rs
- tests/how_to_test_apps.rs

</details>



The purpose of this page is to serve as a comprehensive guide to the `examples/` directory in the Bevy repository (`https://github.com/bevyengine/bevy`). The examples catalog demonstrates major engine subsystems, usage patterns, and performance limits under stress. This section covers example categorization, registration in `Cargo.toml` and the examples `README.md`, execution workflows, and architectural patterns.

Sources:
- [examples/README.md:1-12]()
- [Cargo.toml:1-46]()

---

## Example Categories

The `examples/` directory is partitioned by domain and subsystem to help developers locate relevant code patterns quickly.

### 2D Examples (`examples/2d/`)
Showcases 2D primitives, sprite workflows, animations, and transformations.
- `text2d.rs`: Illustrates text rendering using `Text2d`, dynamic translation, rotation, scaling, text wrapping, and font smoothing (`FontSmoothing::None`) [examples/2d/text2d.rs:1-135]().
- `pixel_grid_snap.rs`: Demonstrates pixel-perfect rendering techniques by snapping coordinates to a virtual pixel grid.

Sources:
- [examples/2d/text2d.rs:1-135]()

### 3D Examples (`examples/3d/`)
Covers lighting, PBR materials, cameras, split-screen viewports, and render-to-texture targets.
- `pbr.rs`: Demonstrates Physically Based Rendering parameters across material grids.
- `render_to_texture.rs`: Renders scene content into an image asset for multi-pass rendering workflows.

Sources:
- [examples/3d/pbr.rs:1-40]()
- [examples/3d/render_to_texture.rs:1-38]()

### Stress Tests (`examples/stress_tests/`)
Engine benchmarks designed to push subsystems to their limits with high entity counts, complex layout recalculations, skinned animation, and clustered lighting.
- `bevymark.rs`: A 2D/3D sprite and mesh benchmark controlled via `argh` arguments, spawning thousands of moving entities [examples/stress_tests/bevymark.rs:1-82]().
- `many_buttons.rs`: A UI layout and interaction benchmark testing large grids of nodes, text recomputation, and hover states (`Hovered`) [examples/stress_tests/many_buttons.rs:1-67]().
- `many_foxes.rs`: Loads a skinned glTF model (`Fox.glb`), extracts animation clips into a `BlendGraph`, and spawns hundreds of animated instances in concentric rings [examples/stress_tests/many_foxes.rs:1-37](), [examples/stress_tests/many_foxes.rs:139-210]().
- `many_cubes.rs`: A high-performance 3D benchmark evaluating per-entity draw overhead, frustum culling, batching, and indirect drawing across millions of instances [examples/stress_tests/many_cubes.rs:1-100]().

Sources:
- [examples/stress_tests/bevymark.rs:1-82]()
- [examples/stress_tests/many_buttons.rs:1-67]()
- [examples/stress_tests/many_foxes.rs:1-37](), [examples/stress_tests/many_foxes.rs:139-210]()
- [examples/stress_tests/many_cubes.rs:1-100]()

### Large Scenes (`examples/large_scenes/`)
Complex, multi-asset scenes evaluating real-world streaming, memory management, and rendering features.
- `bevy_city`: A procedurally structured large-scale urban environment integrating atmospheric effects, HDR lighting, and custom LOD pipelines.

Sources:
- [Cargo.toml:33-37]()

Sources:
- [examples/README.md:38-72]()

---

## Example Registration and Build Integration

Examples are integrated into the Bevy workspace through explicit configuration in the root workspace manifest and indexed in documentation manifests.

### Cargo Workspace Registration
Standalone examples leverage automatic binary target discovery under Cargo's standard conventions, while large scene packages and no_std examples are explicitly declared as workspace members in the root `Cargo.toml`:

```toml
[workspace]
resolver = "3"
members = [
  "crates/*",
  "examples/mobile",
  "examples/no_std/*",
  "examples/large_scenes/bistro",
  "examples/large_scenes/caldera_hotel",
  "examples/large_scenes/bevy_city",
  "examples/large_scenes/zero_day",
  "examples/large_scenes/mipmap_generator",
  "benches",
  "tools/*",
  "errors",
]
```

Sources:
- [Cargo.toml:15-46]()

### Documentation Catalog (`examples/README.md`)
The `examples/README.md` file acts as the human-readable index for all example scripts, documenting prerequisites, command-line usage, and platform targets. Templated README generators (`build-templated-pages`) compile this file from engine metadata.

Sources:
- [examples/README.md:1-13]()

Sources:
- [Cargo.toml:1-46]()
- [examples/README.md:1-13]()

---

## Running Examples

Examples are executed via Cargo using the `--example` flag. Platform-specific compositors or optimization profiles can be injected via standard Cargo flags:

```bash
# Run a specific 2D example
cargo run --example text2d

# Run a stress test with release optimizations and argh command-line arguments
cargo run --example many_cubes --release -- --layout sphere --instance-count 50000 --shadows
```

Sources:
- [examples/README.md:8-12]()
- [examples/stress_tests/many_cubes.rs:1-10]()

Sources:
- [examples/README.md:8-12]()
- [examples/stress_tests/many_cubes.rs:1-10]()

---

## Architectural Patterns and Data Flow

Most Bevy examples adhere to a consistent lifecycle pattern: initializing an `App` via `App::new()`, configuring plugins using `DefaultPlugins`, scheduling startup spawn logic into `Startup`, and executing reactive game logic within `Update` or `FixedUpdate`.

### Diagram: Example Application Initialization and Scheduling Flow
This diagram bridges natural language initialization concepts to concrete code entities in `bevy_app`.

```mermaid
graph TD
    Main["main()"] --> AppNew["App::new()"]
    AppNew --> AddPlugins["App::add_plugins(DefaultPlugins)"]
    AddPlugins --> AddStartup["App::add_systems(Startup, setup)"]
    AddStartup --> AddUpdate["App::add_systems(Update, update_systems)"]
    AddUpdate --> Run["App::run()"]

    subgraph StartupSchedule ["Startup Schedule Execution"]
        SetupFn["setup(mut commands: Commands, asset_server: Res<AssetServer>)"]
        SpawnEntities["commands.spawn(...)"]
        LoadAssets["asset_server.load(...)"]
        SetupFn --> SpawnEntities
        SetupFn --> LoadAssets
    end

    subgraph UpdateSchedule ["Update Schedule Execution"]
        UpdateSystems["update_systems"]
        QueryComponents["Query<&mut Transform, With<AnimateTranslation>>"]
        UpdateSystems --> QueryComponents
    end

    Run --> StartupSchedule
    Run --> UpdateSchedule
```

Sources:
- [crates/bevy_app/src/lib.rs:59-71]()
- [examples/2d/text2d.rs:16-25]()

### Diagram: Subsystem Integration in Stress Tests
This diagram illustrates the data flow of command-line argument parsing (`argh`), diagnostic logging, and execution loops in stress tests like `bevymark` and `many_buttons`.

```mermaid
graph TD
    EnvArgs["argh::from_env() -> Args"] --> InsertArgs["app.insert_resource(Args)"]
    InsertArgs --> DefaultPluginsSetup["DefaultPlugins.set(WindowPlugin)"]
    DefaultPluginsSetup --> AddDiagnostics["app.add_plugins((FrameTimeDiagnosticsPlugin, LogDiagnosticsPlugin))"]
    AddDiagnostics --> RegisterSystems["app.add_systems(Update, (...))"]

    subgraph StressTestExecution ["Runtime Loop"]
        ScheduledSpawner["scheduled_spawner()"]
        MovementSystem["movement_system()"]
        CollisionSystem["collision_system"]
        RegisterSystems --> ScheduledSpawner
        RegisterSystems --> MovementSystem
        RegisterSystems --> CollisionSystem
    end
```

Sources:
- [examples/stress_tests/bevymark.rs:129-172]()
- [examples/stress_tests/many_buttons.rs:70-132]()

Sources:
- [crates/bevy_app/src/lib.rs:59-71]()
- [examples/2d/text2d.rs:16-25]()
- [examples/stress_tests/bevymark.rs:129-172]()
- [examples/stress_tests/many_buttons.rs:70-132]()

---

# Page: Glossary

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