# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- README.md
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml
- book/src/SUMMARY.md
- book/src/appendices/b_migration_notes.md
- book/src/appendices/b_migration_notes/specs_migration.md
- book/src/appendices/b_migration_notes/transform_api_changes.md
- book/src/appendices/c_feature_gates.md
- book/src/getting-started.md
- book/src/intro.md
- book/src/prefabs.md
- docs/AUTHORS.md
- docs/CHANGELOG.md

</details>



Amethyst is a data-driven and data-oriented game engine written in Rust. It leverages an Entity Component System (ECS) architecture to create a massively parallel game engine with clean separation of concerns. This document provides a high-level overview of the engine's architecture, core systems, and design philosophy.

## Purpose and Design Philosophy

Amethyst is designed around three core principles:

1. **Massively parallel architecture**: Using ECS to efficiently distribute work across multiple CPU cores
2. **Data-oriented design**: Separating data from behavior to improve performance and flexibility
3. **Clean interfaces**: Creating modular, reusable components with well-defined boundaries

These principles make Amethyst particularly well-suited for projects requiring high performance, maintainable codebases, and flexibility in customization.

Sources:
- [README.md:19-29]()
- [README.md:31-41]()
- [book/src/intro.md:40-56]()

## High-Level Architecture

Amethyst's architecture consists of multiple subsystems working together as a cohesive engine:

```mermaid
graph TD
    A["Application"] --> B["State Machine"]
    A --> C["World/ECS"]
    C --> D["Resources"]
    C --> E["Entities"]
    C --> F["Components"]
    C --> G["Systems"]
    H["Dispatcher"] --> G
    A --> I["Asset Management"]
    I --> J["Loader"]
    I --> K["Asset Storage"]
    A --> L["Rendering"]
    L --> M["RenderGraph"]
    L --> N["Backends"]
    N --> N1["Vulkan"]
    N --> N2["Metal"]
    N --> N3["Empty"]
    A --> O["Input Handling"]
    A --> P["UI System"]
    A --> Q["Animation"]
    A --> R["Network"]
    A --> S["Other Subsystems"]
```

At its core, the `CoreApplication` manages the game loop and state machine, coordinating all other systems. The Entity Component System (ECS) serves as the foundation, with the World containing Entities, Components, Resources, and Systems.

Sources:
- [Cargo.toml:27-72]()
- [amethyst_core/Cargo.toml:18-44]()

## Module Structure

Amethyst is organized into multiple crates, each handling specific functionality:

```mermaid
graph TD
    A["amethyst"] --> B["amethyst_core"]
    A --> C["amethyst_assets"]
    A --> D["amethyst_rendy"]
    A --> E["amethyst_ui"]
    A --> F["amethyst_input"]
    A --> G["amethyst_animation"]
    A --> H["amethyst_audio"]
    A --> I["amethyst_controls"]
    A --> J["amethyst_tiles"]
    A --> K["amethyst_config"]
    A --> L["amethyst_window"]
    A --> M["amethyst_gltf"]
    A --> N["amethyst_network"]
    A --> O["amethyst_locale"]
    A --> P["amethyst_utils"]
    
    B --> Q["legion ECS"]
    C --> R["distill Asset System"]
    D --> S["rendy Rendering"]
```

The main `amethyst` crate acts as an aggregator, bringing together all the component crates as a unified API. The engine relies on key external libraries like Legion for ECS, Distill for asset management, and Rendy for rendering.

Sources:
- [Cargo.toml:97-126]()
- [book/src/intro.md:58-89]()

## Application Lifecycle

The application lifecycle follows a clear flow from initialization to shutdown:

```mermaid
flowchart TD
    A["Start"] --> B["Create ApplicationBuilder"]
    B --> C["Configure settings"]
    C --> D["Build Application"]
    D --> E["Application::run"]
    E --> F["initialize"]
    F --> G["Game Loop"]
    
    subgraph "Game Loop"
        G1["advance_frame"] --> G2["handle events"]
        G2 --> G3["update state"]
        G3 --> G4["fixed_update"]
        G4 --> G5["update"]
        G5 --> G6["Apply frame limiter"]
        G6 --> G1
    end
    
    G --> H["shutdown"]
    H --> I["End"]
```

The application starts with creating an `ApplicationBuilder`, configuring it, and building the `CoreApplication`. When `run()` is called, the application initializes and enters the game loop. Each frame processes events, updates the game state, and renders the scene before applying a frame limiter to control the game speed.

Sources:
- [docs/CHANGELOG.md:425-432]()
- [docs/CHANGELOG.md:541-543]()

## State Management

Amethyst uses a stack-based state machine for managing game states:

```mermaid
stateDiagram-v2
    [*] --> Started: StateMachine::start
    
    Started --> Updating: start complete
    
    state Updating {
        [*] --> Active
        Active --> Active: handle_event/update/fixed_update
        Active --> Push: Trans::Push
        Active --> Pop: Trans::Pop
        Active --> Switch: Trans::Switch
        Active --> Replace: Trans::Replace
        Active --> Quit: Trans::Quit
        
        Push --> Paused: on_pause current
        Paused --> [*]: on_start new
        
        Pop --> Stopped: on_stop current
        Stopped --> Resume: pop from stack
        Resume --> [*]: on_resume previous
        
        Switch --> SwitchStop: on_stop current
        SwitchStop --> [*]: on_start new
    }
    
    Updating --> Stopping: Trans::Quit
    Stopping --> [*]: shutdown
```

States can be pushed onto the stack (pausing the current state), popped from the stack (resuming the previous state), switched (replacing the current state), or completely replaced. Each state has lifecycle methods like `on_start`, `on_stop`, `on_pause`, `on_resume`, `handle_event`, `update`, and `fixed_update`. Amethyst 0.14.0 added `Trans::Replace`, `Trans::NewStack`, and `Trans::Sequence` to allow more complex state transitions.

Sources:
- [docs/CHANGELOG.md:219-223]()
- [book/src/SUMMARY.md:5-14]()

## Entity Component System

The Legion ECS framework serves as the foundation of Amethyst's architecture:

| Component | Description |
|-----------|-------------|
| Entities | Unique identifiers with no data or behavior |
| Components | Pure data structures attached to entities |
| Resources | Global data accessible by systems |
| Systems | Logic that operates on entities with specific components |
| World | Container for all entities, components, and resources |
| Dispatcher | Schedules and executes systems in the correct order |

This architecture separates data (components) from behavior (systems), allowing for massive parallelization as systems can run concurrently when they don't access the same components.

Sources:
- [amethyst_core/Cargo.toml:28-33]()
- [book/src/SUMMARY.md:5-14]()
- [README.md:33-40]()

## Rendering System

The rendering system is built on Rendy, a modular graphics API abstraction layer:

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["GraphCreator"]
    B --> C["RenderPlan"]
    C --> D1["RenderToWindow"]
    C --> D2["RenderPlugin"]
    
    D2 --> E1["RenderPbr3D"]
    D2 --> E2["RenderShaded3D"]
    D2 --> E3["RenderFlat3D"]
    D2 --> E4["RenderFlat2D"]
    D2 --> E5["RenderUi"]
    D2 --> E6["RenderDebugLines"]
    
    subgraph "Components"
        F1["Transform"]
        F2["Mesh"]
        F3["Material"]
        F4["Light"]
        F5["Camera"]
        F6["SpriteRender"]
        F7["UiTransform"]
        F8["UiImage"]
        F9["UiText"]
    end
    
    E1 --> F1
    E1 --> F2
    E1 --> F3
    E1 --> F4
    E1 --> F5
    
    E4 --> F1
    E4 --> F6
    E4 --> F5
    
    E5 --> F7
    E5 --> F8
    E5 --> F9
```

The `RenderingBundle` creates a rendering graph through the `GraphCreator`. Different render plugins handle specific rendering tasks, from 3D physically-based rendering to 2D sprite rendering and UI. As of 0.13.0, Amethyst supports Vulkan and Metal backends, with OpenGL support having been temporarily dropped.

Sources:
- [amethyst_rendy/Cargo.toml:14-71]()
- [docs/CHANGELOG.md:553-564]()
- [book/src/appendices/c_feature_gates.md:33-42]()

## Asset Management

Amethyst's asset management system handles loading, processing, and storing game assets:

```mermaid
flowchart LR
    A["Asset File"] --> B["AssetLoader"]
    B --> C["ProcessingQueue"]
    C --> D["AssetProcessorSystem"]
    D --> E["AssetStorage"]
    
    F["Client Code"] --> G["Handle<T>"]
    G --> E
    
    subgraph "Asset Types"
        H1["Mesh"]
        H2["Texture"]
        H3["Material"]
        H4["Prefab"]
        H5["Font"]
        H6["SpriteSheet"]
        H7["Audio"]
        H8["Animation"]
        H9["Locale"]
    end
```

Assets are loaded through an `AssetLoader`, processed in a `ProcessingQueue`, and stored in `AssetStorage`. Client code accesses assets through `Handle<T>` objects, providing safe references to the loaded assets. The system supports numerous asset types including meshes, textures, materials, prefabs, fonts, sprite sheets, audio, animations, and localized text.

Sources:
- [amethyst_assets/Cargo.toml:22-72]()
- [book/src/SUMMARY.md:27-31]()
- [docs/CHANGELOG.md:416-421]()

## Input System

The input system processes raw input events and maps them to game actions:

```mermaid
flowchart TD
    A["Input Events"] --> B["InputSystem"]
    B --> C["InputHandler"]
    C --> D["Bindings"]
    
    subgraph "Input Types"
        E1["Keyboard"]
        E2["Mouse"]
        E3["Gamepad/Controller"]
    end
    
    D --> F1["Actions"]
    D --> F2["Axes"]
    
    G["Game Code"] --> F1
    G --> F2
```

The `InputSystem` processes events through the `InputHandler`, which uses configured `Bindings` to map hardware inputs to game actions and axes. This abstraction allows game code to work with logical actions (like "Jump" or "Fire") rather than specific hardware inputs, making the game more flexible and configurable.

Sources:
- [amethyst_input/Cargo.toml:18-38]()
- [book/src/SUMMARY.md:24-26]()
- [docs/CHANGELOG.md:501-504]()

## UI System

The UI system provides components and systems for creating in-game user interfaces:

```mermaid
flowchart TD
    A["UiBundle"] --> B["UiTransformSystem"]
    A --> C["UiMouseSystem"]
    A --> D["UiButtonSystem"]
    
    E["UiTransform"] --> F["Entity"]
    G["UiImage"] --> F
    H["UiText"] --> F
    I["UiButton"] --> F
    
    J["Event Channel"] --> C
    C --> K["UiEvent"]
    K --> D
    
    L["RenderUi"] --> M["DrawUi"]
    M --> E
    M --> G
    M --> H
```

The `UiBundle` registers systems like `UiTransformSystem` (for layout), `UiMouseSystem` (for input handling), and `UiButtonSystem` (for button interactions). UI entities can have components like `UiTransform` (position/size), `UiImage` (appearance), `UiText` (text display), and `UiButton` (interactivity). The rendering is handled by the `RenderUi` plugin.

Sources:
- [amethyst_ui/Cargo.toml:19-53]()
- [book/src/SUMMARY.md:60-63]()
- [docs/CHANGELOG.md:170-184]()

## Animation System

The animation system controls and applies animations to entities:

```mermaid
flowchart TD
    A["AnimationBundle"] --> B["AnimationControlSystem"]
    A --> C["SamplerInterpolationSystem"]
    A --> D["VertexSkinningSystem"]
    
    E["AnimationSet"] --> F["Entity"]
    G["AnimationControlSet"] --> F
    H["Joint"] --> F
    I["Skin"] --> F
    
    B --> G
    C --> G
    D --> H
    D --> I
    
    J["Sampler"] --> K["Interpolation Function"]
```

The animation system is composed of several components and systems that work together to animate entities. The `AnimationBundle` registers systems like `AnimationControlSystem` (for controlling animations), `SamplerInterpolationSystem` (for interpolating between animation keyframes), and `VertexSkinningSystem` (for skinned mesh animations).

Sources:
- [amethyst_animation/Cargo.toml:19-42]()
- [book/src/SUMMARY.md:41-45]()
- [docs/CHANGELOG.md:499-500]()

## Feature Gates and Configuration

Amethyst uses feature gates to allow developers to include only the functionality they need:

| Feature Category | Examples |
|-----------------|----------|
| Core Functionality | `animation`, `audio`, `network`, `renderer`, `ui` |
| Graphics Backends | `empty`, `metal`, `vulkan` |
| Performance Options | `no-slow-safety-checks`, `profiler` |
| File Formats | `json`, `binary` |

This modular design allows developers to reduce compilation times and binary sizes by including only the features their game requires.

Sources:
- [Cargo.toml:26-72]()
- [book/src/appendices/c_feature_gates.md:1-76]()

## Current Status

As of the most recent update, Amethyst development has been halted. The project is currently marked as "Inactively Maintained." For the latest information on the project's status, users should refer to the official Amethyst website and GitHub repository.

Sources:
- [README.md:7-15]()

## Related Pages

For more detailed information on specific aspects of Amethyst, refer to the following wiki pages:
- Entity Component System: See [Entity and Component](#2.2)
- State Management: See [State](#2.1)
- Asset Management: See [Assets](#4)
- Rendering System: See [Rendering System](#3)

---

# Page: Crate Structure

# Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- README.md
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml
- book/src/SUMMARY.md
- book/src/appendices/b_migration_notes.md
- book/src/appendices/b_migration_notes/specs_migration.md
- book/src/appendices/b_migration_notes/transform_api_changes.md
- book/src/appendices/c_feature_gates.md
- book/src/getting-started.md
- book/src/intro.md
- book/src/prefabs.md

</details>



This document explains the organization of Amethyst's crates (Rust packages) and their dependencies. Understanding the crate structure is essential for navigating the codebase, extending functionality, and configuring your Amethyst projects efficiently.

## Overview

Amethyst is designed as a collection of modular crates that work together to provide game engine functionality. The main `amethyst` crate serves as an aggregator that re-exports components from specialized subcrates.

### Main Crate Organization

```mermaid
graph TD
    A["amethyst"] --> B["amethyst_core"]
    A --> C["amethyst_assets"]
    A --> D["amethyst_rendy"]
    A --> E["amethyst_ui"]
    A --> F["amethyst_input"]
    A --> G["amethyst_animation"]
    A --> H["amethyst_audio"]
    A --> I["amethyst_controls"]
    A --> J["amethyst_config"]
    A --> K["amethyst_window"]
    A --> L["amethyst_utils"]
    A --> M["amethyst_tiles"]
    A --> N["amethyst_gltf"]
    A --> O["amethyst_network"]
    A --> P["amethyst_locale"]
    
    subgraph "External Dependencies"
        B --> Q["legion (ECS)"]
        C --> R["distill (Asset Loading)"]
        D --> S["rendy (Rendering)"]
        H --> T["rodio (Audio)"]
        K --> U["winit (Windowing)"]
    end
```

Sources: [Cargo.toml:74-95](), [book/src/intro.md:61-86]()

## Core Crates

The engine consists of several core crates that provide fundamental functionality:

| Crate | Purpose | Key Dependencies |
|-------|---------|-----------------|
| `amethyst_core` | Core types, math, ECS implementation | legion, nalgebra |
| `amethyst_assets` | Asset management | distill, serde |
| `amethyst_rendy` | Rendering subsystem | rendy, gltf |
| `amethyst_input` | Input handling | winit |
| `amethyst_window` | Window management | winit |
| `amethyst_config` | Configuration loading | ron, serde |
| `amethyst_error` | Error handling | - |

Sources: [Cargo.toml:97-126](), [amethyst_core/Cargo.toml:18-43](), [amethyst_assets/Cargo.toml:22-52](), [amethyst_rendy/Cargo.toml:14-46]()

### Dependency Relationships

```mermaid
graph TD
    A["amethyst_core"] --> B["amethyst_error"]
    A --> C["legion (ECS)"]
    A --> D["nalgebra (Math)"]
    
    E["amethyst_assets"] --> A
    E --> B
    
    F["amethyst_rendy"] --> E
    F --> A
    F --> B
    F --> G["amethyst_window (optional)"]
    
    H["amethyst_ui"] --> A
    H --> E
    H --> F
    H --> I["amethyst_input"]
    H --> G
    
    I --> A
    I --> B
    
    J["amethyst_animation"] --> A
    J --> E
    J --> F
    
    K["amethyst_audio"] --> A
    K --> E
    K --> B
    
    L["amethyst_controls"] --> A
    L --> I
    
    M["amethyst_gltf"] --> E
    M --> J
    M --> F
```

Sources: [amethyst_core/Cargo.toml:18-43](), [amethyst_assets/Cargo.toml:22-52](), [amethyst_rendy/Cargo.toml:14-46](), [amethyst_ui/Cargo.toml:19-47](), [amethyst_input/Cargo.toml:18-30](), [amethyst_animation/Cargo.toml:19-34](), [amethyst_audio/Cargo.toml:21-33](), [amethyst_controls/Cargo.toml:17-26](), [amethyst_gltf/Cargo.toml:17-38]()

## Feature Gates

Amethyst uses feature gates to enable or disable specific functionality, which helps reduce compilation times by including only what's needed.

### Default Features

By default, Amethyst enables these features:

```mermaid
graph TD
    A["default features"] --> B["parallel"]
    A --> C["renderer"]
    A --> D["utils"]
    A --> E["no-slow-safety-checks"]
    A --> F["asset-daemon"]
    
    subgraph "Renderer Backends"
        C --> G["empty (default)"]
        C --> H["vulkan (optional)"]
        C --> I["metal (optional)"]
    end
```

Sources: [Cargo.toml:26-72](), [book/src/appendices/c_feature_gates.md:16-32](), [book/src/appendices/c_feature_gates.md:32-48]()

### Optional Features

Optional functionality that can be enabled:

| Feature | Purpose | Enables |
|---------|---------|---------|
| `animation` | Animation support | amethyst_animation |
| `audio` | Audio support | amethyst_audio |
| `gltf` | GLTF model loading | amethyst_gltf + animation |
| `locale` | Localization | amethyst_locale |
| `network` | Networking | amethyst_network |
| `ui` | User interface | amethyst_ui + animation/ui |
| `tiles` | Tile mapping | amethyst_tiles |
| `profiler` | Profiling tools | thread_profiler + subcrate profiling |

Sources: [Cargo.toml:26-72](), [book/src/appendices/c_feature_gates.md:16-32]()

## Enabling/Disabling Features

To customize which features are enabled:

```toml
# In your project's Cargo.toml:
[dependencies.amethyst]
version = "0.16.0"
default-features = false
features = ["animation", "audio", "ui"]  # Enable only what you need
```

For rendering backends, choose one of:
- `vulkan` (Windows/Linux)
- `metal` (macOS)
- `empty` (headless/testing)

Sources: [book/src/appendices/c_feature_gates.md:66-75](), [Cargo.toml:42-44]()

## Workspace Structure

Amethyst uses Cargo workspaces to organize its crates. The main workspace includes all `amethyst_*` crates and the examples.

### Workspace Configuration

```mermaid
graph LR
    A["Amethyst Workspace"] --> B["Main amethyst crate"]
    A --> C["amethyst_* subcrates"]
    A --> D["examples/*"]
    
    subgraph "Not in workspace"
        E["amethyst_test"]
        F["Unused examples"]
    end
```

Sources: [Cargo.toml:74-95]()

## Legion ECS Integration

Amethyst uses the Legion Entity Component System (ECS) as its core architecture. Legion replaces the previous Specs ECS implementation.

```mermaid
graph TD
    A["amethyst"] --> B["amethyst_core"]
    B --> C["legion"]
    
    C --> D["Entity"]
    C --> E["Component"]
    C --> F["System"]
    C --> G["Resource"]
    C --> H["World"]
```

Sources: [Cargo.toml:127-132](), [amethyst_core/Cargo.toml:29-33](), [book/src/intro.md:61-62]()

## External Dependencies

Amethyst relies on several key external dependencies:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `legion` | Entity Component System | amethyst_core |
| `distill` | Asset management | amethyst_assets |
| `rendy` | Rendering backend | amethyst_rendy |
| `winit` | Window creation and event handling | amethyst_window |
| `nalgebra` | Math operations | amethyst_core |
| `rodio` | Audio playback | amethyst_audio |
| `glyph_brush` | Text rendering | amethyst_ui |

Sources: [Cargo.toml:97-126](), [amethyst_core/Cargo.toml:18-43](), [amethyst_assets/Cargo.toml:22-52](), [amethyst_rendy/Cargo.toml:14-46](), [amethyst_ui/Cargo.toml:19-47](), [amethyst_audio/Cargo.toml:21-33]()

## Development Status

It's important to note that Amethyst is currently inactively maintained. The repository contains a note indicating that development has halted.

Sources: [README.md:7-11]()

## Build Configuration

Amethyst supports several build configurations via feature gates:

### Rendering Backends

```mermaid
graph TD
    A["amethyst_rendy"] --> B["Rendering Backends"]
    
    B --> C["empty"]
    B --> D["vulkan"]
    B --> E["metal"]
    
    D --> F["Windows/Linux"]
    E --> G["macOS"]
```

Sources: [Cargo.toml:42-44](), [amethyst_rendy/Cargo.toml:39-46](), [amethyst_rendy/Cargo.toml:63-65]()

### Profiling Support

```mermaid
graph TD
    A["profiler feature"] --> B["thread_profiler"]
    A --> C["Subcrate Profilers"]
    
    C --> D["amethyst_animation/profiler"]
    C --> E["amethyst_assets/profiler"]
    C --> F["amethyst_audio/profiler"]
    C --> G["amethyst_core/profiler"]
    C --> H["amethyst_rendy/profiler"]
    C --> I["...other subcrates"]
```

Sources: [Cargo.toml:46-62](), [book/src/appendices/c_feature_gates.md:56-65]()

## Subcrate Details

### amethyst_core

Contains fundamental types and utilities used throughout the engine:
- ECS implementation (Legion)
- Math utilities (nalgebra)
- Event system (shrev)
- Time/clock utilities

Sources: [amethyst_core/Cargo.toml:18-43]()

### amethyst_assets

Responsible for loading, processing, and managing game assets:
- Asset loading pipeline
- Asset storage and caching
- Format handling (ron, json, etc.)
- Asset processors

Sources: [amethyst_assets/Cargo.toml:22-52]()

### amethyst_rendy

Handles all rendering functionality:
- Graphics API abstraction (rendy)
- Shader management
- Render pipeline configuration
- Material system
- Camera system

Sources: [amethyst_rendy/Cargo.toml:14-46](), [amethyst_rendy/Cargo.toml:55-71]()

### amethyst_ui

Provides UI components and systems:
- UI layout
- Text rendering
- UI interaction (buttons, etc.)
- UI transformation

Sources: [amethyst_ui/Cargo.toml:19-47]()

## Compatibility and Requirements

For version 0.15.3 and older, Rust 1.47 is required for compilation to work. The current 0.16.0 version uses more recent Rust features.

Sources: [README.md:12-15]()

---

# Page: Engine Evolution

# Engine Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/AUTHORS.md
- docs/CHANGELOG.md

</details>



This page documents the major changes and development trajectory of the Amethyst engine over time. It focuses on significant architectural shifts, feature additions, and design philosophy changes throughout the engine's lifecycle. For information about the current architecture, see [Core Architecture](#2).

## Timeline of Major Versions

Amethyst has undergone several significant transformations since its inception, evolving from a simple state machine engine to a comprehensive game development framework with a sophisticated Entity Component System architecture.

```mermaid
timeline
    title "Amethyst Version Timeline"
    section Early Development
        2016 : "0.1.0" : State machine foundations
        2016 : "0.2.0" : Split into sub-crates
        2016 : "0.3.0" : Initial ECS implementation
    section Foundation Building
        2017 : "0.4.0" : Transform system & asset management
        2017 : "0.5.0" : RON config & audio support 
        2018 : "0.7.0" : Animation system & UI layouts
    section Maturation
        2018 : "0.8.0" : Prefab system & shape generators
        2018 : "0.9.0" : Debug lines & networking
        2018 : "0.10.0" : Switched to nalgebra
        2019 : "0.11.0" : Event system improvements  
    section Modern Architecture
        2019 : "0.12.0" : Tiles support
        2019 : "0.13.0" : SystemDesc pattern
        2020 : "0.14.0" : State machine transitions
        2020 : "0.15.0" : UI improvements
```

Sources: [docs/CHANGELOG.md:1207-1370](), [docs/CHANGELOG.md:983-1059](), [docs/CHANGELOG.md:877-981](), [docs/CHANGELOG.md:739-876](), [docs/CHANGELOG.md:402-468](), [docs/CHANGELOG.md:154-207]()

## Architectural Evolution

Amethyst's architecture has evolved significantly, with several major transitions that reshaped the engine's core design.

```mermaid
flowchart TB
    subgraph "0.1-0.3 (2016)"
        A1["Monolithic Structure"] --> A2["Custom Context"]
        A2 --> A3["Simple State Machine"]
        A3 --> A4["Custom Renderer"]
    end
    
    subgraph "0.4-0.7 (2017-2018)"
        B1["Multi-crate Architecture"] --> B2["Custom ECS"]
        B2 --> B3["Asset Management"]
        B3 --> B4["GFX-based Renderer"]
        B5["Audio Support"]
    end
    
    subgraph "0.8-0.11 (2018-2019)"
        C1["specs ECS Integration"] --> C2["Prefab System"]
        C2 --> C3["Networking"]
        C4["nalgebra Math Library"]
        C5["UI System"]
    end
    
    subgraph "0.12-0.15 (2019-2020)"
        D1["SystemDesc Pattern"] --> D2["Rendy Renderer"]
        D2 --> D3["Tile Map System"]
        D4["Legion ECS (planned)"]
    end
    
    A1 --> B1
    B1 --> C1
    C1 --> D1
```

Sources: [docs/CHANGELOG.md:1207-1240](), [docs/CHANGELOG.md:1002-1084](), [docs/CHANGELOG.md:673-737](), [docs/CHANGELOG.md:553-565](), [docs/CHANGELOG.md:342-360]()

## Major Architectural Transitions

### From Monolithic to Multi-crate Design

In early versions, Amethyst started as a monolithic crate. Version 0.2.0 marked a significant shift, splitting the engine into multiple sub-crates:

- amethyst_engine (core functionality)
- amethyst_renderer (rendering systems)
- Additional specialized crates added later

This modular approach allowed for better organization, more focused development, and gave users the ability to include only the components they needed.

Sources: [docs/CHANGELOG.md:1275-1282]()

### ECS Evolution

The Entity Component System architecture is central to Amethyst's design, but has gone through several iterations:

1. **Custom ECS (0.3.0)**: Initial implementation of a custom ECS for game data organization
2. **Specs Integration (0.7.0)**: Moved to the specs crate for a more robust ECS implementation
3. **Specs Improvements (0.10.0-0.11.0)**: Updated to specs 0.14 and improved integration
4. **SystemDesc Pattern (0.13.0)**: Introduced a new pattern for system initialization that better handled world resources
5. **Legion Plans**: Groundwork for switching to the Legion ECS for better performance

```mermaid
graph TD
    A["Custom ECS (v0.3)"] -->|"Migration to specs"| B["specs Integration (v0.7)"]
    B -->|"specs 0.14 upgrade"| C["Enhanced specs (v0.10-0.11)"]
    C -->|"System initialization pattern"| D["SystemDesc Pattern (v0.13)"]
    D -->|"Future direction"| E["Legion ECS (planned)"]

    subgraph "Core ECS Features"
        F1["Entity Creation/Deletion"]
        F2["Component Storage"]
        F3["System Execution"]
        F4["Resource Management"]
        F5["Parallel Execution"]
    end
```

Sources: [docs/CHANGELOG.md:1245](), [docs/CHANGELOG.md:1007-1008](), [docs/CHANGELOG.md:682-683](), [docs/CHANGELOG.md:343-345]()

### Rendering Backend Changes

The rendering system underwent several major transitions:

1. **Custom Renderer (0.1-0.3)**: Initial implementation focused on abstraction layers
2. **GFX Integration (0.4-0.11)**: Used gfx-rs for cross-platform rendering support
3. **Rendy Adoption (0.12+)**: Switched to Rendy for modern rendering pipeline support

The most significant rendering transition came with version 0.12.0 when Amethyst shifted to Rendy:

- Added Vulkan and Metal support
- Temporarily dropped OpenGL support (later restored)
- Introduced a more flexible rendering pipeline system
- Standardized on Y-up coordinate system for all projections
- Changed texel coordinate conventions to match Vulkan standard

Sources: [docs/CHANGELOG.md:1280-1282](), [docs/CHANGELOG.md:553-563]()

## Feature Evolution

### Asset Management

Asset management has evolved significantly:

1. **Basic Loading (0.4.0)**: Initial support for mesh and texture loading
2. **Asset Format System (0.7.0-0.8.0)**: Introduction of format-specific loaders
3. **Prefab System (0.8.0-0.10.0)**: Support for complex prefabs and scenes
4. **GLTF Support (0.11.0-0.13.0)**: Enhanced 3D model loading capabilities

```mermaid
graph TD
    A["Asset System"] --> B["Asset Loader"]
    B --> C["Asset Processor"]
    C --> D["Asset Storage"]
    
    subgraph "Format Evolution"
        E1["Wavefront OBJ (v0.4)"]
        E2["RON Format (v0.5)"]
        E3["JSON Format (v0.9)"]
        E4["GLTF Support (v0.11+)"]
    end
    
    subgraph "Features Added"
        F1["Prefab System (v0.8)"]
        F2["Progress Tracking (v0.10)"]
        F3["Scene Loading (v0.11)"]
        F4["Asynchronous Loading (v0.12)"]
    end
```

Sources: [docs/CHANGELOG.md:1193-1197](), [docs/CHANGELOG.md:1073](), [docs/CHANGELOG.md:746](), [docs/CHANGELOG.md:891-894](), [docs/CHANGELOG.md:758](), [docs/CHANGELOG.md:429-434]()

### UI System Development

The UI system was progressively built up:

1. **Initial UI (0.7.0)**: Basic UI layouts and events
2. **UI Prefabs (0.8.0)**: Specialized UI prefab format
3. **UI Widgets (0.10.0-0.11.0)**: Button components and widget system
4. **Enhanced Text (0.14.0-0.15.0)**: Text alignment, multi-line text, and editing

```mermaid
flowchart TD
    subgraph "UI Core Components"
        A1["UiTransform"] --- A2["UiText"]
        A2 --- A3["UiImage"]
        A3 --- A4["UiButton"]
    end
    
    subgraph "UI Systems"
        B1["UiTransformSystem"] --- B2["UiMouseSystem"]
        B2 --- B3["UiButtonSystem"]
    end
    
    subgraph "UI Features Timeline"
        C1["Basic Layouts (v0.7)"] --> C2["UI Prefabs (v0.8)"]
        C2 --> C3["Widget System (v0.10)"] 
        C3 --> C4["Text Alignment (v0.14)"]
        C4 --> C5["Editable Text (v0.15)"]
    end
    
    A1 -.-> B1
    A4 -.-> B3
```

Sources: [docs/CHANGELOG.md:989-991](), [docs/CHANGELOG.md:893](), [docs/CHANGELOG.md:903](), [docs/CHANGELOG.md:761-765](), [docs/CHANGELOG.md:181-184]()

### Animation System

Animation capabilities were introduced and enhanced:

1. **Initial Animation (0.7.0)**: Basic transform and texture animation
2. **Skinning Support (0.7.0-0.8.0)**: Vertex skinning for 3D models
3. **Prefab Support (0.10.0-0.11.0)**: Animation data in prefabs
4. **UI Animation (0.13.0)**: Support for animating UI elements

Sources: [docs/CHANGELOG.md:991-993](), [docs/CHANGELOG.md:993-994](), [docs/CHANGELOG.md:359-360]()

## Technical Debt and System Rewrites

Throughout its history, Amethyst has undergone several complete rewrites of key systems to address technical debt and improve architecture:

1. **Renderer Rewrite (0.5.0)**: Complete overhaul of the rendering system
2. **Asset Management Rewrite (0.5.0)**: Restructuring of asset loading
3. **Input System Rewrite (0.5.0, 0.11.0)**: Multiple iterations of input handling
4. **Network System Rewrite (0.14.0)**: Complete rewrite of networking code
5. **Renderer Migration to Rendy (0.12.0)**: Major shift in rendering architecture

Sources: [docs/CHANGELOG.md:1076-1077](), [docs/CHANGELOG.md:1073](), [docs/CHANGELOG.md:1075](), [docs/CHANGELOG.md:229-230]()

## Dependency Evolution

The engine's dependencies have changed considerably:

1. **Graphics Libraries**:
   - gfx-rs → Rendy
   - glutin updates (0.7 → 0.18 → 0.19)
   - winit updates (0.7 → 0.17 → 0.18)

2. **Math Libraries**:
   - cgmath → nalgebra (0.10.0)
   - alga → simba (0.15.3+)

3. **Audio Libraries**:
   - rodio upgrades (0.7 → 0.9 → 0.10)
   - cpal upgrades (0.8 → 0.10)

```mermaid
graph TD
    subgraph "Graphics Stack Evolution"
        G1["gfx-rs/glutin (v0.4-0.11)"] --> G2["Rendy (v0.12+)"]
    end
    
    subgraph "Math Library Evolution"
        M1["cgmath (v0.4-0.9)"] --> M2["nalgebra (v0.10+)"]
        M3["alga"] --> M4["simba"]
    end
    
    subgraph "ECS Evolution"
        E1["Custom ECS (v0.3-0.6)"] --> E2["specs (v0.7-0.15)"]
        E2 --> E3["Legion (future)"]
    end
```

Sources: [docs/CHANGELOG.md:1004-1006](), [docs/CHANGELOG.md:683-686](), [docs/CHANGELOG.md:553-557](), [docs/CHANGELOG.md:19-21]()

## Rust Integration

Amethyst has consistently kept pace with Rust language development:

1. **Early Versions (0.1-0.3)**: Required nightly Rust
2. **Middle Period (0.4-0.9)**: Gradual migration to stable Rust features
3. **Rust 2018 Edition (0.10.0)**: Partial migration to Rust 2018
4. **Full Rust 2018 (0.11.0)**: Complete migration to Rust 2018 edition, requiring Rust 1.31.0+

Sources: [docs/CHANGELOG.md:1098](), [docs/CHANGELOG.md:675-676]()

## Community and Development Process

The engine development process has matured:

1. **Early Development**: Small team with informal processes
2. **Growing Community**: Addition of contribution guidelines, templates
3. **CI/Testing Improvements**: Introduction of `amethyst_test` framework (0.10.0)
4. **Modern Process**: GitHub Actions, better testing, and feature gates

Sources: [docs/CHANGELOG.md:78](), [docs/CHANGELOG.md:656-657]()

## Summary

Amethyst has evolved from a simple state machine-based engine into a comprehensive data-driven game framework with a sophisticated Entity Component System architecture. Key architectural shifts included:

1. Moving from a monolithic design to a multi-crate architecture
2. Evolving the ECS from a custom implementation to specs and preparing for Legion
3. Transitioning the rendering backend from gfx-rs to Rendy
4. Building up comprehensive systems for UI, animation, and asset management

These evolutionary steps reflect both the changing needs of game developers and the maturing Rust ecosystem, with each major version bringing significant improvements to the engine's capabilities and design.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- amethyst_core/src/lib.rs
- book/src/SUMMARY.md
- book/src/appendices/b_migration_notes.md
- book/src/appendices/b_migration_notes/specs_migration.md
- book/src/appendices/b_migration_notes/transform_api_changes.md
- book/src/appendices/c_feature_gates.md
- book/src/getting-started.md
- book/src/intro.md
- book/src/prefabs.md
- src/app.rs
- src/game_data.rs
- src/lib.rs
- src/prelude.rs
- src/state.rs

</details>



This document explains the foundational architecture of the Amethyst game engine. It covers how the engine is structured at its core, including the central application, state management, Entity Component System (ECS), and the game loop. For specific subsystems like rendering, asset management, or input handling, please refer to their respective sections in the documentation.

## Overview

Amethyst is built on a data-driven, data-oriented architecture that emphasizes parallelism and clean separation of concerns. At its core, Amethyst uses an Entity Component System (ECS) pattern for game logic and a state-based system for managing game states and transitions.

```mermaid
flowchart TD
    A["Application"] --> B["State Machine"]
    A --> C["World/ECS"]
    C --> D["Resources"]
    C --> E["Entities"]
    C --> F["Components"]
    C --> G["Systems"]
    H["Dispatcher"] --> G
    A --> I["Game Loop"]
    I --> J["Input Handling"]
    I --> K["Update"]
    I --> L["Fixed Update"]
    I --> M["Rendering"]
    N["Data Initialization"] --> A
```

Sources: [src/app.rs:34-121](), [src/lib.rs:34-64](), [amethyst_core/src/lib.rs:44-54]()

## Application

The `CoreApplication` is the central object in Amethyst. It serves as the root of the engine, binding together all the core components including the state machine, world, resources, and the main game loop.

```mermaid
classDiagram
    class CoreApplication {
        -world: World
        -resources: Resources
        -states: StateMachine
        -events: Vec~E~
        -data: T
        +new()
        +run()
        -initialize()
        -advance_frame()
        -shutdown()
    }
    
    class ApplicationBuilder {
        +world: World
        +resources: Resources
        +new()
        +with_resource()
        +with_frame_limit()
        +build()
    }
    
    ApplicationBuilder --> CoreApplication: builds
```

### Application Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization: new()
    Initialization --> Running: run()
    Running --> GameLoop
    
    state GameLoop {
        [*] --> AdvanceFrame
        AdvanceFrame --> HandleEvents: read input
        HandleEvents --> UpdateState: state.handle_event()
        UpdateState --> FixedUpdate: state.fixed_update()
        FixedUpdate --> Update: state.update()
        Update --> FrameLimiter: apply frame rate limit
        FrameLimiter --> AdvanceFrame
    }
    
    Running --> Shutdown: when states done
    Shutdown --> [*]
```

The application lifecycle has three main phases:

1. **Initialization**: Creates the world, resources, and state machine
2. **Running**: Executes the game loop 
3. **Shutdown**: Cleans up resources when the application exits

### Game Loop

The game loop in Amethyst is managed by the `CoreApplication` and consists of several steps:

1. **Handle Events**: Process input events from the window system
2. **State Updates**: Forward events to the current state for handling
3. **Fixed Update**: Run physics and other fixed-timestep logic (typically at 60 Hz)
4. **Update**: Run the main game update logic at the current frame rate
5. **Frame Limiter**: Control the frame rate to prevent excessive CPU usage

Sources: [src/app.rs:227-256](), [src/app.rs:306-375]()

## State Management

Amethyst uses a stack-based state machine for managing different game states (like menus, gameplay, loading screens). States can be pushed, popped, switched or replaced.

```mermaid
flowchart TD
    subgraph "State Machine"
        Stack["State Stack"] --- CurrentState["Current State"]
        Stack --- PausedState1["Paused State"]
        Stack --- PausedState2["Paused State"]
    end
    
    App["Application"] --> StateMachine["State Machine"]
    
    subgraph "State Lifecycle"
        Start["on_start()"] --> Update["update()"]
        Update --> FixedUpdate["fixed_update()"]
        FixedUpdate --> HandleEvent["handle_event()"]
        HandleEvent --> Trans["Trans (transition)"]
        Trans --> |"Pop"| Stop["on_stop()"]
        Trans --> |"Push"| Pause["on_pause()"]
        Trans --> |"None"| Update
        Stop --> |"Resume previous"| Resume["on_resume()"]
    end

    StateMachine --> CurrentState
```

### State Transitions

The `Trans` enum represents different state transitions:

```mermaid
classDiagram
    class Trans {
        None
        Pop
        Push(Box~State~)
        Switch(Box~State~)
        Replace(Box~State~)
        NewStack(Vec~Box~State~~)
        Sequence(Vec~Trans~)
        Quit
    }
    
    class State {
        +on_start(data: StateData)
        +on_stop(data: StateData)
        +on_pause(data: StateData)
        +on_resume(data: StateData)
        +handle_event(data: StateData, event: E) Trans
        +fixed_update(data: StateData) Trans
        +update(data: StateData) Trans
    }
```

When a state returns a transition, the `StateMachine` processes it according to its type:

- **None**: Continue with the current state
- **Pop**: Remove the current state and resume the previous one
- **Push**: Pause the current state and add a new one on top
- **Switch**: Replace the current state with a new one
- **Replace**: Clear all states and add a new one
- **NewStack**: Clear all states and add multiple new ones
- **Sequence**: Process multiple transitions in sequence
- **Quit**: Stop the application

Sources: [src/state.rs:59-94](), [src/state.rs:113-155](), [src/state.rs:365-731]()

## Entity Component System (ECS)

Amethyst uses the Legion ECS library as its core ECS implementation. This provides a highly parallel and efficient system for managing game entities and their behaviors.

```mermaid
flowchart LR
    World["World"] --> Entities["Entities"]
    World --> Components["Components"]
    World --> Resources["Resources"]
    
    subgraph "Systems"
        System1["System"]
        System2["System"]
        System3["System"]
    end
    
    Dispatcher["Dispatcher"] --> System1
    Dispatcher --> System2
    Dispatcher --> System3
    
    System1 --> World
    System2 --> World
    System3 --> World
```

### Core ECS Components

1. **World**: The container that holds entities, components, and resources
2. **Entities**: Game objects represented by unique identifiers
3. **Components**: Data attached to entities that define their characteristics
4. **Resources**: Global data accessible by systems
5. **Systems**: Logic that operates on entities with specific component types
6. **Dispatcher**: Orchestrates system execution with proper dependencies

Sources: [amethyst_core/src/lib.rs:44-54](), [src/game_data.rs:1-74]()

## Data Initialization and Disposal

Amethyst uses a builder pattern to construct and configure the application and its systems. The `ApplicationBuilder` provides a fluent interface for adding resources, configuring the frame rate, and setting up other aspects of the engine.

```mermaid
flowchart LR
    AppBuilder["ApplicationBuilder"] --> |"build()"| App["CoreApplication"]
    
    subgraph "Data Initialization"
        DataInit["DataInit"]
        DispatcherBuilder["DispatcherBuilder"]
        DispatcherBuilder --> |"build()"| GameData["GameData"]
    end
    
    DataInit --> App
```

The `DataInit` trait defines how game data is built and initialized:

```mermaid
classDiagram
    class DataInit {
        <<trait>>
        +build(world: &mut World, resources: &mut Resources) Result~T, Error~
    }
    
    class DispatcherBuilder {
        +build(...) Result~GameData, Error~
    }
    
    class DataDispose {
        <<trait>>
        +dispose(world: &mut World, resources: &mut Resources)
    }
    
    class GameData {
        -dispatcher: Option~Dispatcher~
        +update(world: &mut World, resources: &mut Resources)
        +dispose(world: &mut World, resources: &mut Resources)
    }
    
    DataInit <|.. DispatcherBuilder
    DataDispose <|.. GameData
```

The separation between data initialization and disposal allows for clean setup and teardown of game resources.

Sources: [src/game_data.rs:6-73](), [src/app.rs:401-848]()

## Thread Management and Parallelism

Amethyst is designed to take advantage of multi-core processors through its parallel architecture. The engine uses a thread pool to execute systems in parallel when possible.

```mermaid
flowchart TD
    App["Application"] --> ThreadPool["Thread Pool"]
    
    subgraph "Parallel Execution"
        ThreadPool --> Thread1["Thread"]
        ThreadPool --> Thread2["Thread"]
        ThreadPool --> Thread3["Thread"]
        Thread1 --> System1["System A"]
        Thread1 --> System2["System B"]
        Thread2 --> System3["System C"]
        Thread3 --> System4["System D"]
        Thread3 --> System5["System E"]
    end
```

The thread pool is configured during application initialization, and the number of threads can be controlled through environment variables or application settings.

Sources: [src/app.rs:505-532]()

## Timing and Frame Control

Amethyst provides mechanisms for controlling the application's frame rate and managing time-dependent operations.

```mermaid
flowchart TD
    Time["Time"] --> FixedTimeStep["Fixed Time Step"]
    Time --> DeltaTime["Delta Time"]
    
    App["Application"] --> FrameLimiter["Frame Limiter"]
    FrameLimiter --> |"limits"| FrameRate["Frame Rate"]
    
    Stopwatch["Stopwatch"] --> |"measures"| FrameTime["Frame Time"]
    
    App --> Time
    App --> Stopwatch
```

The engine supports several frame rate limiting strategies:

1. **Sleep**: Use sleep to limit the frame rate (efficient but less precise)
2. **Yield**: Use thread yielding for frame limiting (more CPU intensive but more precise)
3. **Uncapped**: Run at the maximum possible frame rate

Sources: [src/app.rs:237-253](), [src/app.rs:730-746]()

## Putting It All Together

Let's look at how these components interact in a complete application:

```mermaid
flowchart TD
    subgraph "Application Setup"
        Builder["ApplicationBuilder"] --> |"build()"| App["CoreApplication"]
        Builder --> |"adds"| Resources["Resources"]
        Builder --> |"configures"| World["World"]
    end
    
    subgraph "Game Loop"
        App --> |"runs"| GameLoop["Game Loop"]
        GameLoop --> Events["Handle Events"]
        Events --> StateUpdate["State Update"]
        StateUpdate --> FixedUpdate["Fixed Update"]
        FixedUpdate --> Update["Update"]
        Update --> FrameLimit["Frame Limiter"]
        FrameLimit --> Events
    end
    
    subgraph "State Management"
        App --> |"manages"| StateMachine["State Machine"]
        StateMachine --> |"contains"| States["State Stack"]
        States --> |"currently active"| CurrentState["Current State"]
        CurrentState --> |"returns"| Trans["Transition"]
        Trans --> |"processed by"| StateMachine
    end
    
    subgraph "ECS"
        App --> World
        World --> |"contains"| Entities["Entities"]
        World --> |"contains"| Components["Components"]
        App --> |"contains"| Resources
        GameLoop --> |"executes"| Dispatcher["Dispatcher"]
        Dispatcher --> |"schedules"| Systems["Systems"]
        Systems --> |"operate on"| World
    end
```

Sources: [src/app.rs:142-218](), [src/app.rs:227-256](), [src/app.rs:306-375](), [src/state.rs:365-731]()

## Integration with Other Systems

The core architecture connects with the engine's other subsystems:

```mermaid
flowchart TD
    Core["Core Architecture"] --> |"manages"| Rendering["Rendering System"]
    Core --> |"provides data for"| AssetManagement["Asset Management"]
    Core --> |"processes"| Input["Input System"]
    Core --> |"updates"| UI["UI System"]
    Core --> |"controls"| Audio["Audio System"]
    Core --> |"schedules"| Physics["Physics"]
    Core --> |"coordinates"| Animation["Animation"]
    
    subgraph "Core Components"
        Application["Application"]
        StateMachine["State Machine"]
        ECS["Entity Component System"]
        GameLoop["Game Loop"]
    end
    
    Core --> Application
    Core --> StateMachine
    Core --> ECS
    Core --> GameLoop
```

Each subsystem integrates with the core architecture through resources, systems, and components, maintaining a clear separation of concerns while allowing for efficient data flow.

Sources: [src/lib.rs:79-104](), [README.md:17-66]()

## Practical Usage

Creating an Amethyst application typically involves:

1. Creating an `ApplicationBuilder`
2. Adding necessary resources and configuration
3. Defining game states
4. Building and running the application

Here's a simplified example flow:

```mermaid
flowchart LR
    Start["Start"] --> Builder["Create ApplicationBuilder"]
    Builder --> AddResources["Add Resources"]
    AddResources --> ConfigFrameRate["Configure Frame Rate"]
    ConfigFrameRate --> SetupSystems["Setup Systems via DispatcherBuilder"]
    SetupSystems --> BuildApp["Build Application"]
    BuildApp --> RunApp["Run Application"]
    RunApp --> MainLoop["Main Game Loop"]
    MainLoop --> End["End"]
```

The core architecture provides a flexible foundation that can be extended and customized for different types of games and applications.

Sources: [README.md:59-83](), [src/lib.rs:14-63]()

---

# Page: Entity Component System

# Entity Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/lib.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- src/app.rs
- src/game_data.rs
- src/lib.rs
- src/prelude.rs
- src/state.rs

</details>



The Entity Component System (ECS) is a core architectural pattern used throughout the Amethyst game engine. This page explains how the ECS pattern is implemented in Amethyst, how to use it effectively, and how it integrates with other engine systems.

For information about specific game data structures, see [Game Entities](#8). For information about the application lifecycle that uses ECS, see [Application and Game Loop](#2.2).

## What is an Entity Component System?

An Entity Component System is an architectural pattern that organizes game code into three primary concepts:

- **Entities**: Unique identifiers that represent game objects
- **Components**: Pure data structures that contain the properties of entities
- **Systems**: Logic that processes entities with specific components

The ECS pattern promotes composition over inheritance, allowing game developers to build complex behaviors by combining simple components rather than creating deep inheritance hierarchies.

```mermaid
graph TD
    subgraph "ECS Core Concepts"
        A["Entity"] --- B["Components"]
        A --- C["Systems"]
        B --- C
    end
    
    subgraph "Composition Example"
        E1["Player Entity"] --- C1["Transform Component"]
        E1 --- C2["Sprite Component"]
        E1 --- C3["Input Component"]
        E1 --- C4["Health Component"]
        
        E2["Enemy Entity"] --- C5["Transform Component"]
        E2 --- C6["Sprite Component"]
        E2 --- C7["AI Component"]
        E2 --- C8["Health Component"]
        
        S1["Movement System"] --- C1
        S1 --- C5
        S2["Rendering System"] --- C2
        S2 --- C6
        S3["Health System"] --- C4
        S3 --- C8
    end
```

Sources: 
- [book/src/pong-tutorial/pong-tutorial-02.md:6-16]()
- [book/src/concepts/system.md:3-9]()

## Amethyst's ECS Implementation

Amethyst uses the [Legion](https://github.com/amethyst/legion) ECS library, which provides a high-performance, cache-friendly implementation. Legion is designed for parallelism, allowing game logic to efficiently utilize multi-core processors.

```mermaid
graph TD
    subgraph "Amethyst ECS Architecture"
        A["Application"] --> B["World"]
        A --> C["Resources"]
        A --> D["Dispatcher"]
        
        B --> E["Entities"]
        B --> F["Components"]
        
        D --> G["Systems"]
        G --> B
        G --> C
    end
```

Sources:
- [amethyst_core/src/lib.rs:45-57]()
- [src/app.rs:53-54]()

### World

The `World` is the container for all entities and their components. It provides methods for creating, modifying, and destroying entities.

```rust
let world = World::default();
```

Sources:
- [src/app.rs:514]()

### Resources

Resources are global data structures that can be accessed by systems but aren't attached to any specific entity. Resources are stored separately from entities and components.

```rust
world.insert(resource);
```

Sources:
- [src/app.rs:596-598]()

## Entities and Components

### Creating Entities

Entities in Amethyst are essentially IDs that serve as containers for components. You create entities using the `World` object:

```mermaid
graph LR
    subgraph "Entity Creation"
        A["World.push()"] --> B["Entity"]
        B --> C["Component 1"]
        B --> D["Component 2"]
        B --> E["Component N"]
    end
```

```rust
// Create an entity with Transform and Paddle components
world.push((Transform::default(), Paddle::new(Side::Left)));
```

Sources:
- [book/src/pong-tutorial/pong-tutorial-02.md:249-250]()

### Component Definition

Components are simple data structures that store entity-specific data. In Amethyst, components can be any type that satisfies certain traits.

```rust
pub struct Paddle {
    pub side: Side,
    pub width: f32,
    pub height: f32,
}
```

Sources:
- [book/src/pong-tutorial/pong-tutorial-02.md:173-177]()

### Component Registration

In some cases, you might need to explicitly register components with the world:

```rust
world.register::<Paddle>();
```

However, when you add systems that use a component type, they will automatically register the component for you.

Sources:
- [book/src/pong-tutorial/pong-tutorial-02.md:307]()
- [book/src/pong-tutorial/pong-tutorial-03.md:350-357]()

## Systems

Systems contain the game logic that processes entities and their components. A system in Amethyst is implemented by creating a struct and implementing the `System` trait.

```mermaid
graph TD
    subgraph "System Architecture"
        A["System Trait"] --> B["SystemData"]
        A --> C["run() method"]
        
        B --> D["Component Storages"]
        B --> E["Resources"]
        
        C --> F["Query Entities"]
        F --> G["Process Components"]
    end
```

Sources:
- [book/src/concepts/system.md:10-28]()

### System Implementation

Here's a basic system implementation:

```rust
pub struct MoveBallsSystem;

impl System for MoveBallsSystem {
    type SystemData = (
        .read_component::<Ball>(),
        .write_component::<Transform>(),
        .read_resource::<Time>(),
    );

    fn run(&mut self, (balls, mut locals, time): Self::SystemData) {
        // Move every ball according to its speed, and the time passed.
        for (ball, local) in (&balls, &mut locals).join() {
            local.prepend_translation_x(ball.velocity[0] * time.delta_seconds());
            local.prepend_translation_y(ball.velocity[1] * time.delta_seconds());
        }
    }
}
```

This system iterates over all entities that have both a `Ball` and a `Transform` component and updates the transform based on the ball's velocity and the elapsed time.

Sources:
- [book/src/pong-tutorial/pong-tutorial-04.md:121-156]()

### SystemData

The `SystemData` type defines what data the system needs access to. This typically includes:

- Component storages (read or write access)
- Resources (read or write access)

```rust
type SystemData = (
    .write_component::<Transform>(),
    .read_component::<Paddle>(),
    .read_resource::<InputHandler>(),
);
```

Sources:
- [book/src/pong-tutorial/pong-tutorial-03.md:131-135]()

### Joining Components

To process entities with specific component combinations, you use the `join` method:

```rust
for (paddle, transform) in (&paddles, &mut transforms).join() {
    // Process entities that have both Paddle and Transform components
}
```

The `join` method returns an iterator over all entities that have all the specified components.

Sources:
- [book/src/concepts/system.md:94-129]()

### Accessing Entity IDs

Sometimes you need to access the entity ID during iteration:

```rust
for (e, transform, _) in (&*entities, &mut transforms, &falling).join() {
    // e is the entity ID
}
```

Sources:
- [book/src/concepts/system.md:236-244]()

## Dispatcher and System Execution

The dispatcher is responsible for running systems in the correct order and with the appropriate parallelism. Systems that don't access the same components or resources can run in parallel.

```mermaid
graph TD
    subgraph "Dispatcher Execution Flow"
        A["DispatcherBuilder"] --> B["create systems"]
        B --> C["define dependencies"]
        C --> D["build Dispatcher"]
        D --> E["add to GameData"]
        E --> F["execute each frame"]
    end
```

Sources:
- [src/game_data.rs:37-40]()
- [src/app.rs:364-369]()

### Building a Dispatcher

To add systems to your game, you create a `DispatcherBuilder` and add your systems to it:

```rust
let game_data = DispatcherBuilder::default()
    .add_bundle(TransformBundle::new())?
    .add_bundle(input_bundle)?
    .with(PaddleSystem, "paddle_system", &["input_system"])
    .with(MoveBallsSystem, "ball_system", &[])
    .with(
        BounceSystem,
        "collision_system",
        &["paddle_system", "ball_system"],
    );
```

The strings are system identifiers, and the arrays define dependencies. In this example, `collision_system` depends on both `paddle_system` and `ball_system`, meaning it will run after both of those systems have completed.

Sources:
- [book/src/pong-tutorial/pong-tutorial-04.md:316-326]()

### System Bundles

Bundles are collections of systems that can be added to your game at once. This helps organize related systems:

```rust
.add_bundle(TransformBundle::new())?
.add_bundle(input_bundle)?
```

Sources:
- [book/src/pong-tutorial/pong-tutorial-02.md:346-349]()

## Common ECS Patterns in Amethyst

### Creating New Entities in Systems

Systems can create new entities using the `Entities` resource:

```rust
fn run(&mut self, (mut transforms, mut enemies, entities): Self::SystemData) {
    entities
        .build_entity()
        .with(Transform::default(), &mut transforms)
        .with(Enemy, &mut enemies)
        .build();
}
```

Sources:
- [book/src/concepts/system.md:166-198]()

### Removing Entities

Similarly, entities can be removed:

```rust
fn run(&mut self, entities: Self::SystemData) {
    entities.delete(entity);
}
```

Sources:
- [book/src/concepts/system.md:202-216]()

### Adding or Removing Components

Components can be added to or removed from entities:

```rust
fn run(&mut self, mut write_storage: Self::SystemData) {
    // Add the component
    write_storage.insert(entity, MyComponent);

    // Remove the component
    write_storage.remove(entity);
}
```

Sources:
- [book/src/concepts/system.md:254-273]()

### Using Events

Amethyst provides an event channel system for communication between systems:

```rust
// Producer
let mut channel = resources.get_mut::<EventChannel<MyEvent>>().unwrap();
channel.single_write(MyEvent::A);

// Consumer
let events = resources.get::<EventChannel<MyEvent>>().unwrap();
for event in events.read(&mut self.reader_id) {
    // Handle the event
}
```

Sources:
- [book/src/concepts/event-channel.md:27-98]()

## Integration with State Management

The ECS system integrates closely with Amethyst's state management system. States can access the `World` and `Resources` to modify entities and components:

```rust
fn on_start(&mut self, data: StateData<'_, GameData>) {
    let world = data.world;
    
    // Create entities
    initialize_paddles(world, sprite_sheet_handle);
    initialize_camera(world);
}
```

Sources:
- [book/src/pong-tutorial/pong-tutorial-02.md:140-146]()

## Performance Considerations

### System Data Access

Be careful about what data your systems request. Systems that request write access to the same component can't run in parallel, which can create bottlenecks.

```
System A: (.write_component::<Transform>, .read_component::<Velocity>)
System B: (.write_component::<Transform>, .read_component::<Health>)
```

These systems can't run in parallel because they both request write access to `Transform`.

### Component Storage

Legion optimizes storage based on how components are used together. Components that frequently appear on the same entities are stored near each other in memory, improving cache locality.

## Example: Complete System Flow

Let's see how all these concepts come together in a simple game scenario:

```mermaid
flowchart TD
    subgraph "Entity Component System Flow"
        A["Create World"] --> B["Register Components"]
        B --> C["Create Entities with Components"]
        C --> D["Create Systems"]
        D --> E["Build Dispatcher"]
        E --> F["Run Game Loop"]
        
        F --> G["Process Input"]
        G --> H["Update Physics"]
        H --> I["Process Collisions"]
        I --> J["Render"]
        J --> F
    end
```

Sources:
- [src/app.rs:229-253]()
- [book/src/pong-tutorial/pong-tutorial-03.md:223-235]()

## Core ECS Types in Amethyst

Here's a summary of the core ECS types you'll work with:

| Type | Description | Usage |
|------|-------------|-------|
| `World` | Container for entities and components | Creating and destroying entities |
| `Entity` | Unique identifier for a game object | Reference to a specific entity |
| `Component` | Data structure attached to entities | Define properties of entities |
| `System` | Logic that processes entities | Implement game behavior |
| `Resource` | Global data shared between systems | Share data not tied to entities |
| `Dispatcher` | Executes systems in the correct order | Manage system execution |
| `EventChannel` | Communication between systems | Decouple system interactions |

Sources:
- [amethyst_core/src/lib.rs:45-57]()
- [src/lib.rs:107-120]()

## Conclusion

The Entity Component System in Amethyst provides a flexible and efficient way to organize game logic. By understanding the relationships between entities, components, and systems, you can create maintainable and performant games that scale well as complexity increases.

Remember these key points:
1. Entities are just IDs
2. Components are pure data
3. Systems contain all game logic
4. Composition gives you flexibility
5. The dispatcher handles parallelism automatically

For more detailed information about creating entities with specific behaviors, refer to [Game Entities](#8) and other related documentation.

---

# Page: Application and Game Loop

# Application and Game Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/lib.rs
- src/app.rs
- src/game_data.rs
- src/lib.rs
- src/prelude.rs
- src/state.rs

</details>



This page explains the core application structure and game loop implementation in Amethyst. It covers how the engine initializes, updates game state, and manages frame timing. For state management details, see [State Management](#2.3).

## Application Structure

The Amethyst engine's core is the `CoreApplication` class, which serves as the root object of the game engine. It manages the game loop, coordinates subsystems, and handles the lifecycle of the application.

```mermaid
classDiagram
    class CoreApplication {
        -World world
        -Resources resources
        -StateMachine states
        -EventReader reader
        -ReaderId event_reader_id
        -ReaderId trans_reader_id
        -DataType data
        +run()
        -initialize()
        -advance_frame()
        -shutdown()
    }
    
    class ApplicationBuilder {
        +World world
        +Resources resources
        +with_resource()
        +with_frame_limit()
        +with_fixed_step_length()
        +build()
    }
    
    CoreApplication --o StateMachine : manages
    ApplicationBuilder --> CoreApplication : builds
    CoreApplication --o World : contains
    CoreApplication --o Resources : contains
    CoreApplication --o "EventReader" : processes events
```

Sources: [src/app.rs:35-71](). [src/app.rs:407-849]()

The `Application` type is a commonly used alias for `CoreApplication` with sensible defaults for event handling:

```rust
pub type Application<'a, T> = CoreApplication<'a, T, StateEvent, StateEventReader>;
```

Sources: [src/app.rs:140](), [src/lib.rs:107-108]()

## Application Builder Pattern

Amethyst uses a builder pattern for creating and configuring applications. This allows for flexible configuration of the engine prior to running the game.

```mermaid
flowchart TD
    A["ApplicationBuilder::new()"] --> B["with_resource()"]
    B --> C["with_frame_limit()"]
    C --> D["with_fixed_step_length()"]
    D --> E["build()"]
    E --> F["CoreApplication"]
    F --> G["run()"]
```

Sources: [src/app.rs:419-477](), [src/app.rs:806-848]()

Key configuration options include:

| Method | Purpose |
|--------|---------|
| `with_resource` | Adds resources to the ECS |
| `with_frame_limit` | Sets maximum FPS |
| `with_fixed_step_length` | Configures fixed timestep |
| `with_source` | Registers asset stores |
| `ignore_window_close` | Controls window close behavior |

Sources: [src/app.rs:596-599](), [src/app.rs:730-732](), [src/app.rs:760-765](), [src/app.rs:779-782]()

## Game Loop

The heart of Amethyst is the game loop implemented in the `run()` method of `CoreApplication`. This loop controls the execution flow of your game.

```mermaid
flowchart TB
    subgraph "CoreApplication::run()"
        A["Initialize"] --> B["Game Loop"]
        
        subgraph "Game Loop"
            C["advance_frame()"] --> D["wait for frame limiter"]
            D --> E["update time"] --> C
        end
        
        B --> F["Shutdown"]
    end
    
    subgraph "advance_frame()"
        G["Check should_close()"] --> H["Process transitions"]
        H --> I["handle_event()"]
        I --> J["fixed_update()"]
        J --> K["update()"]
    end
```

Sources: [src/app.rs:228-256](), [src/app.rs:307-375]()

### Initialization

When you call `run()`, Amethyst performs these initialization steps:

1. Sets up the asset daemon (if enabled)
2. Starts the state machine with the initial state
3. Starts the stopwatch for timing

Sources: [src/app.rs:259-271]()

### Frame Advancement

Each frame in the game loop follows this sequence:

1. Check if the window should close
2. Process pending state transitions
3. Process input events and pass them to the active state
4. Run fixed updates (physics, etc.) at a constant rate
5. Run the main update for the active state
6. Apply frame limiting to maintain the desired frame rate

Sources: [src/app.rs:307-375]()

### Shutdown

When the game loop completes (either through a `Trans::Quit` or window close), the shutdown sequence:

1. Stops the asset daemon
2. Logs the shutdown
3. Disposes of game data resources

Sources: [src/app.rs:378-384]()

## Frame Timing

Amethyst implements a timing system that supports both variable and fixed timestep updates.

```mermaid
sequenceDiagram
    participant GL as "Game Loop"
    participant FL as "FrameLimiter"
    participant TM as "Time"
    participant ST as "State"
    
    GL->>TM: advance_frame(elapsed)
    loop while fixed_time accumulator >= fixed_step
        TM->>GL: step_fixed_update() returns true
        GL->>ST: fixed_update()
    end
    GL->>ST: update()
    GL->>FL: wait()
```

Sources: [src/app.rs:237-253]()

### Fixed Timestep

Fixed updates run at consistent intervals (default is 1/60th of a second) regardless of the actual frame rate. This is crucial for physics and other simulation systems that need predictable timing.

The `Time` resource tracks the time that has passed and triggers fixed updates when enough time has accumulated.

Sources: [src/app.rs:348-359]()

### Frame Limiting

The `FrameLimiter` controls the frame rate to prevent the game from running too fast. It can be configured with:

1. A maximum FPS setting
2. A frame rate limiting strategy

```rust
// Example of setting frame rate limit
.with_frame_limit(FrameRateLimitStrategy::SleepAndYield, 60)
```

Sources: [src/app.rs:730-732](), [src/app.rs:744-746]()

## Integration with State Machine

The application closely integrates with Amethyst's State Machine to manage game states.

```mermaid
flowchart LR
    subgraph "CoreApplication"
        A["advance_frame()"]
    end
    
    subgraph "StateMachine"
        B["handle_event()"]
        C["fixed_update()"]
        D["update()"]
        E["transition()"]
    end
    
    A -->|"events"| B
    A -->|"fixed timestep"| C
    A -->|"variable timestep"| D
    B -->|"returns Trans"| E
    C -->|"returns Trans"| E
    D -->|"returns Trans"| E
```

Sources: [src/app.rs:322-370](), [src/state.rs:406-525]()

During each frame, the application:

1. Collects state transitions from the event channel
2. Applies them via `states.transition()`
3. Sends events to the current state via `states.handle_event()`
4. Calls `states.fixed_update()` for physics and other fixed-rate logic
5. Calls `states.update()` for general game logic

The states can return transition requests (`Trans` enum) which the application processes to change game states.

Sources: [src/app.rs:323-341](), [src/app.rs:339-369]()

## Example Usage

Here's how a typical Amethyst application is created and run:

```rust
fn main() -> amethyst::Result<()> {
    // Start the logger
    amethyst::start_logger(Default::default());
    
    // Create a dispatcher for ECS systems
    let mut game_data = DispatcherBuilder::default();
    // Add systems to the dispatcher...
    
    // Build and run the application
    let assets_dir = "assets/";
    let game = Application::build(assets_dir, MyGameState)?
        .with_frame_limit(FrameRateLimitStrategy::Sleep, 60)
        .with_fixed_step_length(Duration::from_secs_f32(1.0 / 60.0))
        .build(game_data)?;
    
    game.run();
    
    Ok(())
}
```

Sources: [src/lib.rs:14-63]()

## Performance Considerations

The game loop includes built-in support for frame rate limiting and profiling:

1. The `FrameLimiter` prevents excessive CPU usage by limiting the frame rate
2. When the "profiler" feature is enabled, code sections are automatically profiled
3. Multiple strategies for frame limiting allow optimization for different platforms

Profile scopes are defined around critical sections like `handle_event`, `fixed_update`, and `update` to help identify performance bottlenecks.

Sources: [src/app.rs:242-245](), [src/app.rs:334-336](), [src/app.rs:346-347](), [src/app.rs:362-363]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/lib.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- src/app.rs
- src/game_data.rs
- src/lib.rs
- src/prelude.rs
- src/state.rs

</details>



This page explains Amethyst's state management system, a crucial component for organizing your game's logic, UI screens, and gameplay modes. The state machine provides a structured way to handle different parts of your game, such as menus, gameplay, loading screens, and pause screens.

## Overview of the State System

Amethyst implements a stack-based state machine (also known as a pushdown automaton) to manage different game states. States represent distinct modes or screens in your game, and each state can be pushed onto or popped from the stack. The state at the top of the stack is considered the active state and receives updates from the game loop.

```mermaid
flowchart TD
    A["Application"] --> B["StateMachine"]
    B --> C["State Stack"]
    C --> D["State 1 (Menu)"]
    C --> E["State 2 (Gameplay)"]
    C --> F["State 3 (Pause)"]
    
    G["Game Loop"] --> H["handle_event()"]
    G --> I["fixed_update()"]
    G --> J["update()"]
    
    H --> K["Active State"]
    I --> K
    J --> K
```

Sources: src/state.rs:365-385, src/app.rs:265-272

## State Machine Implementation

The state machine in Amethyst is implemented as the `StateMachine` struct, which manages a stack of states. During each frame of the game loop, the state machine delegates event handling and update calls to the active state on top of the stack.

```mermaid
classDiagram
    class StateMachine {
        +running: bool
        +state_stack: Vec<Box<dyn State>>
        +new()
        +start()
        +handle_event()
        +fixed_update()
        +update()
        +transition()
    }
    
    class State {
        <<trait>>
        +on_start()
        +on_stop()
        +on_pause() 
        +on_resume()
        +handle_event()
        +fixed_update()
        +update()
        +shadow_fixed_update()
        +shadow_update()
    }
    
    class Trans {
        <<enum>>
        None
        Pop
        Push
        Switch
        Replace
        NewStack
        Sequence
        Quit
    }
    
    StateMachine --> "0..*" State: contains
    State --> Trans: returns
```

Sources: src/state.rs:365-373, src/state.rs:60-80, src/state.rs:114-155

## State Lifecycle

Every state in Amethyst goes through a series of lifecycle events. Understanding these events is crucial for proper state management:

| Method | Description | Called When |
|--------|-------------|-------------|
| `on_start` | Initialize state resources | When state becomes active |
| `on_stop` | Clean up resources | When state is removed from stack |
| `on_pause` | Pause state operations | When new state is pushed on top |
| `on_resume` | Resume state operations | When state becomes active again after being paused |
| `handle_event` | Process events | On every event while state is active |
| `fixed_update` | Update at fixed intervals | At regular intervals while state is active |
| `update` | Update every frame | Every frame while state is active |
| `shadow_fixed_update` | Fixed update when inactive | At regular intervals even when state is inactive |
| `shadow_update` | Update when inactive | Every frame even when state is inactive |

Sources: src/state.rs:116-154, src/app.rs:306-369

## State Transitions

States can return a `Trans` enum to tell the state machine how to transition between states:

```mermaid
stateDiagram-v2
    [*] --> Running
    
    Running --> Running: Trans::None
    Running --> Popping: Trans::Pop
    Running --> Pushing: Trans::Push
    Running --> Switching: Trans::Switch
    Running --> Replacing: Trans::Replace
    Running --> Creating: Trans::NewStack
    Running --> Quitting: Trans::Quit
    
    Popping --> Running: Resume previous state
    Pushing --> Running: Start new state
    Switching --> Running: Start different state
    Replacing --> Running: Start new state
    Creating --> Running: Setup new stack
    
    Quitting --> [*]
```

Sources: src/state.rs:60-80, src/state.rs:437-436

The possible transitions are:

| Transition | Description |
|------------|-------------|
| `Trans::None` | No state change needed |
| `Trans::Pop` | Remove the active state, resume previous state |
| `Trans::Push(State)` | Pause the active state, add a new state on top |
| `Trans::Switch(State)` | Replace the active state with a new state |
| `Trans::Replace(State)` | Clear all states and add a new state |
| `Trans::NewStack(Vec<State>)` | Clear all states and add multiple new states |
| `Trans::Sequence(Vec<Trans>)` | Execute a series of transitions |
| `Trans::Quit` | Exit the application |

Sources: src/state.rs:60-80, src/app.rs:324-331

## Implementing States

Amethyst provides several ways to implement states, from simple to complex:

### Simple State

For most cases, implementing the `SimpleState` trait is sufficient:

```rust
struct MyGameState;

impl SimpleState for MyGameState {
    fn on_start(&mut self, data: StateData<'_, GameData>) {
        // Initialize entities, components, resources
    }
    
    fn handle_event(&mut self, data: StateData<'_, GameData>, event: StateEvent) -> SimpleTrans {
        // Handle events and return transitions
        Trans::None
    }
    
    fn update(&mut self, data: &mut StateData<'_, GameData>) -> SimpleTrans {
        // Update logic
        Trans::None
    }
}
```

Sources: src/state.rs:260-308, book/src/pong-tutorial/pong-tutorial-01.md:60-75

### Full State Implementation

For more advanced cases, you can implement the full `State` trait:

```rust
struct MyComplexState;

impl<'a, 'b> State<GameData<'a, 'b>, StateEvent> for MyComplexState {
    fn on_start(&mut self, data: StateData<'_, GameData<'a, 'b>>) {
        // Setup code
    }

    fn on_stop(&mut self, data: StateData<'_, GameData<'a, 'b>>) {
        // Cleanup code
    }

    fn on_pause(&mut self, data: StateData<'_, GameData<'a, 'b>>) {
        // Pause code
    }

    fn on_resume(&mut self, data: StateData<'_, GameData<'a, 'b>>) {
        // Resume code
    }

    fn handle_event(
        &mut self,
        data: StateData<'_, GameData<'a, 'b>>,
        event: StateEvent,
    ) -> Trans<GameData<'a, 'b>, StateEvent> {
        // Event handling code
        Trans::None
    }

    fn update(
        &mut self,
        data: StateData<'_, GameData<'a, 'b>>,
    ) -> Trans<GameData<'a, 'b>, StateEvent> {
        // Update code
        Trans::None
    }
}
```

Sources: src/state.rs:114-155, book/src/controlling_system_execution/custom_game_data.md:176-239

## State Communication

### State Data

States receive a `StateData` struct containing references to the world, resources, and game data:

```mermaid
classDiagram
    class StateData {
        +world: &mut World
        +resources: &mut Resources
        +data: &mut T
        +new()
    }
    
    class World {
        +entities
        +components
        +push()
        +register()
    }
    
    class Resources {
        +get()
        +insert()
    }
    
    class GameData {
        +dispatcher: Option<Dispatcher>
        +update()
    }
    
    StateData --> World: contains
    StateData --> Resources: contains
    StateData --> GameData: contains
```

Sources: src/state.rs:35-43, book/src/pong-tutorial/pong-tutorial-02.md:64-68

### Event Communication

States can communicate with the game through events and resources:

```mermaid
flowchart TD
    A["State A"] --> B["EventChannel"]
    B --> C["State B"]
    
    D["State A"] --> E["Resources"]
    E --> F["State B"]
    
    G["State A"] --> H["TransEvent"]
    H --> I["Application"]
    I --> J["State Transition"]
```

Sources: src/state.rs:97-104, book/src/concepts/event-channel.md:110-227

## Practical Patterns

### Menu → Game → Pause Flow

A common state flow pattern in games:

```mermaid
stateDiagram-v2
    [*] --> MainMenu
    MainMenu --> Game: Start Game
    Game --> PauseMenu: Pause Button
    PauseMenu --> Game: Resume
    PauseMenu --> MainMenu: Exit to Menu
    Game --> GameOver: Player Dies
    GameOver --> Game: Restart
    GameOver --> MainMenu: Exit to Menu
    MainMenu --> [*]: Exit Game
```

Sources: book/src/pong-tutorial/pong-tutorial-05.md:1-137, book/src/controlling_system_execution/custom_game_data.md:173-239

### Loading State Pattern

Using states for loading screens:

```mermaid
flowchart LR
    A["Loading State"] --> B{"Load Assets"}
    B -->|"Complete"| C["Game State"]
    B -->|"In Progress"| D["Show Progress"]
    D --> B
```

Sources: book/src/testing.md:30-41

## Advanced Usage

### State-Specific Systems

You can create systems that only run when specific states are active:

```mermaid
flowchart TD
    A["Main State"] --> B["Core Systems"]
    A --> C["Gameplay Systems"]
    
    D["Pause State"] --> B
    D -->|"Disabled"| C
    
    E["Menu State"] --> B
    E -->|"Disabled"| C
    
    F["Game Loop"] --> G["Active State"]
    G --> H["Run Systems"]
```

Sources: book/src/controlling_system_execution/state-specific_dispatcher.md:94-149

### Custom Game Data

For complex games, you might need custom game data to control which systems run in different states:

```mermaid
classDiagram
    class CustomGameData {
        +core_dispatcher: Option<Dispatcher>
        +running_dispatcher: Option<Dispatcher>
        +update()
    }
    
    class CustomDispatcherBuilder {
        +core: DispatcherBuilder
        +running: DispatcherBuilder
        +new()
        +with_base_bundle()
        +with_running()
        +build()
    }
    
    class DataInit {
        <<trait>>
        +build()
    }
    
    class DataDispose {
        <<trait>>
        +dispose()
    }
    
    CustomDispatcherBuilder ..|> DataInit
    CustomGameData ..|> DataDispose
    CustomDispatcherBuilder --> CustomGameData: builds
```

Sources: book/src/controlling_system_execution/custom_game_data.md:16-138, src/game_data.rs:1-73

## State Integration with the Application

The application manages the state machine and executes state lifecycle methods during the game loop:

```mermaid
flowchart TD
    A["Application::run()"] --> B["Initialize()"]
    B --> C["Game Loop"]
    
    subgraph "Game Loop"
        D["should_close()"] -->|"Yes"| E["Stop States"]
        D -->|"No"| F["Process Trans Events"]
        F --> G["handle_event()"]
        G --> H["fixed_update()"]
        H --> I["update()"]
    end
    
    C --> J["shutdown()"]
    
    K["StateMachine"] --- G
    K --- H
    K --- I
    K --- E
```

Sources: src/app.rs:228-256, src/app.rs:306-369

## Conclusion

Amethyst's state system provides a powerful way to organize your game's logic flow. By understanding the state lifecycle and transitions, you can create complex game behavior while keeping your code modular and manageable. The stack-based approach allows for intuitive handling of nested states like pause menus or popup dialogs, making it a versatile system for a wide range of game designs.

For more specific applications of state management, see [Custom Game Data](#2.4) which explores how to create state-specific systems and more advanced state patterns.

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml
- examples/rendy/main.rs

</details>



The Amethyst Rendering System provides a flexible, graph-based rendering architecture built on top of the `rendy` crate, which abstracts over graphics APIs like Vulkan and Metal. This page explains the core architecture of the rendering system, its components, and how they work together to render game scenes.

For information about sprite rendering, see [2D Tile Rendering](#3.3). For camera configuration, see [Camera System](#3.2).

## Architecture Overview

The rendering system in Amethyst uses a graph-based architecture that allows for flexible rendering pipelines and efficient rendering of different types of objects.

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["GraphCreator"]
    B --> C["RenderGraph"]
    C --> D["Render Passes"]
    D --> E["Render Groups"]
    E --> F["Draw Commands"]
    
    G["ECS World"] --> H["Components"]
    H --> E
    
    I["Asset Storage"] --> J["Textures/Meshes"]
    J --> E
    
    K["Factory"] --- B
    L["Backend"] --- K
```

Sources: [amethyst_rendy/src/system.rs:46-59](), [amethyst_rendy/src/bundle.rs]()

Key components:
- **RenderingBundle**: Entry point for configuring the rendering system
- **GraphCreator**: Builds and manages the render graph
- **RenderGraph**: Organizes rendering operations into a directed graph
- **Render Passes**: Handle specific rendering tasks
- **Backend**: Rendering backend (Vulkan, Metal, etc.)

## Render Graph System

The render graph is the core of the rendering system, organizing rendering operations and their dependencies.

```mermaid
flowchart LR
    A["GraphCreator"] --> |"rebuild()"| B["GraphBuilder"]
    B --> |"build()"| C["Graph"]
    C --> |"run()"| D["Execute Graph"]
    
    E["RenderState"] --> F["graph: Option<Graph>"]
    E --> G["families: Families"]
    E --> H["graph_creator: G"]
    
    I["World"] --> C
    J["Resources"] --> C
    K["Factory"] --> C
```

Sources: [amethyst_rendy/src/system.rs:72-135]()

The rendering system follows a data-driven approach:
1. A `GraphCreator` implementation decides when to rebuild the graph
2. When rebuilding, it provides a configured `GraphBuilder`
3. The builder constructs a `Graph` with all rendering operations
4. Each frame, the graph is executed to render the scene

## Rendering Plugins

Amethyst provides several render plugins that handle specific rendering tasks:

| Plugin | Purpose | Source |
|--------|---------|--------|
| `RenderToWindow` | Renders to a window surface | amethyst_rendy/src/plugins/window.rs |
| `RenderPbr3D` | Physically-based rendering for 3D models | amethyst_rendy/src/plugins/pbr.rs |
| `RenderShaded3D` | Simplified shaded rendering for 3D models | amethyst_rendy/src/plugins/shaded.rs |
| `RenderFlat3D` | Unlit rendering for 3D models | amethyst_rendy/src/plugins/flat.rs |
| `RenderFlat2D` | Rendering for 2D sprites | amethyst_rendy/src/plugins/flat2d.rs |
| `RenderUi` | User interface rendering | amethyst_rendy/src/plugins/ui.rs |
| `RenderDebugLines` | Debug visualization | amethyst_rendy/src/plugins/debug_lines.rs |
| `RenderSkybox` | Sky/environment rendering | amethyst_rendy/src/plugins/skybox.rs |

Sources: [amethyst_rendy/src/lib.rs:96-118](), [examples/rendy/main.rs:640-649]()

## Render Passes and Groups

The rendering system uses a hierarchical structure of passes and groups to organize rendering operations:

```mermaid
flowchart TD
    A["RenderPlugin"] --> |"on_plan()"| B["RenderPlan"]
    B --> C["RenderGroup"]
    
    subgraph "Render Groups"
        D1["DrawFlat2D"] 
        D2["DrawPbr"]
        D3["DrawShaded"]
        D4["DrawFlat"]
        D5["DrawUi"]
        D6["DrawDebugLines"]
        D7["DrawSkybox"]
    end
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    C --> D5
    C --> D6
    C --> D7
    
    E["prepare()"] --> D1
    F["draw_inline()"] --> D1
```

Sources: [amethyst_rendy/src/pass/flat2d.rs:101-210](), [amethyst_rendy/src/pass/pbr.rs:14-43]()

Each render group:
1. Prepares data for rendering during `prepare()`
2. Issues draw commands during `draw_inline()`
3. Cleans up resources during `dispose()`

## 2D Rendering

The 2D rendering system in Amethyst uses sprites and sprite sheets to render 2D graphics efficiently.

```mermaid
flowchart TD
    A["SpriteSheet"] --> B["texture: Handle<Texture>"]
    A --> C["sprites: Handle<Sprites>"]
    
    C --> D1["List(SpriteList)"]
    C --> D2["Grid(SpriteGrid)"]
    
    E["SpriteRender"] --> F["sprite_sheet: Handle<SpriteSheet>"]
    E --> G["sprite_number: usize"]
    
    H["DrawFlat2D"] --> I["prepare()"]
    I --> J["Process visible sprites"]
    H --> K["draw_inline()"]
    K --> L["Render sprites"]
```

Sources: [amethyst_rendy/src/sprite/mod.rs:11-134](), [amethyst_rendy/src/pass/flat2d.rs:36-203]()

Key components:
- **SpriteSheet**: Contains a texture and sprite definitions
- **Sprites**: Defines sprite positions within a texture (List or Grid)
- **SpriteRender**: Component that associates an entity with a sprite
- **DrawFlat2D**: Render group that draws opaque 2D sprites
- **DrawFlat2DTransparent**: Render group that draws transparent 2D sprites

## 3D Rendering

Amethyst supports multiple 3D rendering approaches, from simple unlit rendering to physically-based rendering (PBR).

```mermaid
flowchart TD
    A["Base3DPassDef"] --> B1["PbrPassDef"]
    A --> B2["ShadedPassDef"]
    A --> B3["FlatPassDef"]
    
    B1 --> C1["DrawPbr"]
    B1 --> C2["DrawPbrTransparent"]
    
    D["Material"] --> E["albedo: Handle<Texture>"]
    D --> F["emission: Handle<Texture>"]
    D --> G["normal: Handle<Texture>"]
    D --> H["metallic_roughness: Handle<Texture>"]
    D --> I["ambient_occlusion: Handle<Texture>"]
    D --> J["cavity: Handle<Texture>"]
```

Sources: [amethyst_rendy/src/pass/pbr.rs:14-52](), [amethyst_rendy/src/mtl.rs]()

Key components:
- **PbrPassDef**: Defines physically-based rendering
- **ShadedPassDef**: Defines simplified shaded rendering
- **FlatPassDef**: Defines unlit rendering
- **Material**: Defines surface properties for 3D objects

## Asset Processing

The rendering system includes systems for processing mesh and texture assets:

```mermaid
flowchart LR
    A["Asset File"] --> B["AssetLoader"]
    B --> C1["MeshProcessorSystem"]
    B --> C2["TextureProcessorSystem"]
    
    C1 --> D1["AssetStorage<Mesh>"]
    C2 --> D2["AssetStorage<Texture>"]
    
    E["Handle<Mesh>"] --> D1
    F["Handle<Texture>"] --> D2
    
    G["Rendering System"] --> E
    G --> F
```

Sources: [amethyst_rendy/src/system.rs:138-235]()

Key components:
- **MeshProcessorSystem**: Processes mesh data into GPU-compatible formats
- **TextureProcessorSystem**: Processes texture data into GPU-compatible formats
- **Handle<T>**: Reference to a loaded asset

## GPU Data Structures

The rendering system uses various GPU data structures (Plain Old Data, or POD) for efficient data transfer:

```mermaid
flowchart TD
    A["Pod Types"] --> B1["ViewArgs"]
    A --> B2["VertexArgs"]
    A --> B3["Environment"]
    A --> B4["Material"]
    A --> B5["SpriteArgs"]
    A --> B6["PointLight"]
    A --> B7["DirectionalLight"]
    A --> B8["SpotLight"]
```

Sources: [amethyst_rendy/src/pod.rs:22-417]()

These structures:
- Provide a direct mapping to GLSL shader uniforms and attributes
- Handle conversion between Rust types and GPU-compatible types
- Optimize data transfer between CPU and GPU

## Usage Example

To set up rendering in an Amethyst application, you add the `RenderingBundle` to your game data:

```rust
let game_data = GameDataBuilder::default()
    // Other systems...
    .add_bundle(
        RenderingBundle::<DefaultBackend>::new()
            .with_plugin(RenderToWindow::from_config_path(display_config_path)?)
            .with_plugin(RenderFlat2D::default())
            .with_plugin(RenderPbr3D::default())
            .with_plugin(RenderUi::default())
    )?;
```

Sources: [examples/rendy/main.rs:640-649]()

You can customize the rendering pipeline by:
1. Adding or removing render plugins
2. Configuring plugin parameters
3. Creating custom render plugins for specialized rendering

## Switchable Rendering

Amethyst allows dynamically switching between different rendering techniques:

```mermaid
flowchart LR
    A["RenderSwitchable3D"] --> B1["pbr: RenderPbr3D"]
    A --> B2["shaded: RenderShaded3D"] 
    A --> B3["flat: RenderFlat3D"]
    
    C["RenderMode"] --> D1["Flat"]
    C --> D2["Shaded"] 
    C --> D3["Pbr"]
    
    A --> |"on_plan(mode)"| E["Select appropriate plugin"]
```

Sources: [examples/rendy/main.rs:657-693]()

This allows for:
- Changing rendering quality at runtime
- Supporting multiple hardware capabilities
- Implementing artistic style changes

## Integration with the ECS

The rendering system integrates with Amethyst's Entity Component System (ECS):

1. Components like `Transform`, `Mesh`, `Material`, `SpriteRender` define renderable objects
2. The `SpriteVisibility` and `Visibility` resources determine what gets rendered
3. Render groups query the ECS for renderable entities
4. Changes to components automatically affect rendering

This architecture makes the rendering system data-driven and allows for efficient processing of rendering data in parallel with other game systems.

Sources: [amethyst_rendy/src/pass/flat2d.rs:114-158](), [amethyst_rendy/src/visibility.rs]()

---

# Page: Rendy Integration

# Rendy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml
- examples/rendy/main.rs

</details>



This page explains how the Amethyst game engine integrates with Rendy, a rendering framework built on top of gfx-hal, to provide a flexible and performant rendering system. For information about specific rendering techniques, see the [Rendering System](#3) section.

## Architecture Overview

The `amethyst_rendy` crate serves as a bridge between Amethyst's ECS-based game architecture and Rendy's graph-based rendering system. It offers a flexible API for defining rendering pipelines, supporting multiple rendering backends, and integrating with Amethyst's asset management system.

```mermaid
graph TD
    A["Amethyst Application"] --> B["RenderingBundle<Backend>"]
    B --> C["RenderState<Backend, GraphCreator>"]
    C --> D["GraphCreator"]
    D --> E["RenderGraph"]
    E --> F["RenderPlugins"]
    
    F --> G1["RenderToWindow"]
    F --> G2["RenderFlat2D"]
    F --> G3["RenderPbr3D"]
    F --> G4["RenderShaded3D"]
    F --> G5["RenderSkybox"]
    F --> G6["RenderDebugLines"]
    F --> G7["RenderUi"]
    
    H["Asset Systems"] --> H1["MeshProcessorSystem"]
    H --> H2["TextureProcessorSystem"]
    
    H1 --> I1["Mesh Assets"]
    H2 --> I2["Texture Assets"]
    
    I1 --> E
    I2 --> E
```

The main components are:

- **RenderingBundle**: Entry point for setting up the rendering system
- **RenderState**: Holds the render graph, device families, and graph creator
- **GraphCreator**: Responsible for building and rebuilding the render graph
- **RenderGraph**: Defines the sequence of rendering operations
- **RenderPlugin**: Individual rendering functionalities (2D sprites, 3D models, UI, etc.)

Sources: [amethyst_rendy/src/lib.rs:1-124](), [amethyst_rendy/src/system.rs:1-70]()

## GraphCreator and Render Flow

The `GraphCreator` trait is the key interface between Amethyst and Rendy:

```rust
pub trait GraphCreator<B: Backend> {
    fn rebuild(&mut self, world: &World, resources: &Resources) -> bool;
    
    fn builder(
        &mut self,
        factory: &mut Factory<B>,
        world: &World,
        resources: &Resources,
    ) -> GraphBuilder<B, GraphAuxData>;
}
```

The rendering process follows these steps:

```mermaid
flowchart TD
    A["render() function called"] --> B["Check if graph needs rebuild"]
    B -->|"Yes"| C["Call rebuild_graph()"]
    B -->|"No"| D["Call run_graph()"]
    C --> D
    
    subgraph "rebuild_graph()"
        C1["Dispose old graph"]
        C2["Create GraphBuilder"]
        C3["Build new graph"]
        
        C1 --> C2 --> C3
    end
    
    subgraph "run_graph()"
        D1["Maintain factory"]
        D2["Create graph auxiliary data"]
        D3["Run the graph"]
        
        D1 --> D2 --> D3
    end
```

The `render()` function is the main entry point for the rendering system. It checks if the graph needs to be rebuilt, and then either rebuilds it or runs the existing graph. This approach allows the rendering pipeline to adapt to changes in the scene while avoiding unnecessary rebuilds.

Sources: [amethyst_rendy/src/system.rs:72-135]()

## Asset Processing

The Rendy integration includes specialized systems for processing mesh and texture assets:

```mermaid
flowchart LR
    A["Raw Asset Data"] --> B["Asset Loader"]
    B --> C["ProcessingQueue<MeshData/TextureData>"]
    C --> D["MeshProcessorSystem/TextureProcessorSystem"]
    D --> E["AssetStorage<Mesh/Texture>"]
    E --> F["Used by RenderGraph"]
```

- **MeshProcessorSystem**: Takes `MeshData` from the processing queue, builds GPU meshes, and stores them in `AssetStorage<Mesh>`
- **TextureProcessorSystem**: Takes `TextureData` from the processing queue, builds GPU textures, and stores them in `AssetStorage<Texture>`

These systems handle the conversion from CPU-side asset data to GPU-ready resources, managing all the necessary layout transitions and memory transfers.

Sources: [amethyst_rendy/src/system.rs:138-235]()

## Render Plugins

Amethyst uses a plugin system for rendering. Each plugin implements the `RenderPlugin` trait:

```rust
pub trait RenderPlugin<B: Backend> {
    fn on_build<'a, 'b>(
        &mut self,
        world: &mut World,
        builder: &mut DispatcherBuilder<'a, 'b>,
    ) -> Result<(), Error>;

    fn should_rebuild(&mut self, world: &World) -> bool;

    fn on_plan(
        &mut self,
        plan: &mut RenderPlan<B>,
        factory: &mut Factory<B>,
        world: &World,
    ) -> Result<(), Error>;
}
```

### Available Plugins

```mermaid
graph TD
    A["RenderPlugin"] --> B1["RenderToWindow"]
    A --> B2["RenderFlat2D"]
    A --> B3["RenderPbr3D"]
    A --> B4["RenderShaded3D"]
    A --> B5["RenderSkybox"]
    A --> B6["RenderDebugLines"]
    A --> B7["RenderUi"]
    
    B2 --> C1["DrawFlat2D"]
    B2 --> C2["DrawFlat2DTransparent"]
    
    B3 --> D1["DrawPbr"]
    B3 --> D2["DrawPbrTransparent"]
    
    B4 --> E1["DrawShaded"]
    B4 --> E2["DrawShadedTransparent"]
```

Each plugin typically contains one or more draw groups that handle specific rendering tasks:

- **RenderToWindow**: Renders to a window surface
- **RenderFlat2D**: Renders 2D sprites without lighting
- **RenderPbr3D**: Provides physically-based rendering for 3D models
- **RenderShaded3D**: Provides simpler shaded rendering for 3D models
- **RenderSkybox**: Renders a skybox background
- **RenderDebugLines**: Renders debug lines and shapes
- **RenderUi**: Renders user interface elements

Sources: [amethyst_rendy/src/lib.rs:107-118](), [amethyst_rendy/src/pass/flat2d.rs:1-450](), [amethyst_rendy/src/pass/pbr.rs:1-52]()

## Backend Support

Amethyst's Rendy integration supports multiple graphics backends through Cargo features:

| Backend | Platform | Cargo Feature |
|---------|----------|---------------|
| Vulkan  | Windows, Linux | `vulkan` |
| Metal   | macOS | `metal` |
| Empty   | Any (for testing) | `empty` |

You select a backend using Cargo features in your project's Cargo.toml:

```toml
[dependencies]
amethyst = { version = "0.16.0", features = ["vulkan"] }
```

Sources: [Cargo.toml:42-44](), [amethyst_rendy/Cargo.toml:63-65]()

## Sprite Rendering System

Amethyst's 2D sprite rendering system uses Rendy to efficiently draw sprites. It supports features like sprite sheets, transparency, and tinting.

```mermaid
flowchart LR
    A["SpriteSheet Asset"] --> B["Sprites Collection"]
    B --> C["SpriteRender Component"]
    C --> D["Flat2D Renderer"]
    E["Transform Component"] --> D
    F["Optional Tint Component"] --> D
    G["SpriteVisibility"] --> D
    D --> H["GPU Draw Calls"]
```

The `DrawFlat2D` render group:
1. Collects visible sprite entities from the `SpriteVisibility` resource
2. Processes each entity's `SpriteRender`, `Transform`, and optional `Tint` components
3. Organizes sprites by texture for batch rendering
4. Creates GPU buffers with sprite data
5. Issues draw calls to render the sprites

Sources: [amethyst_rendy/src/pass/flat2d.rs:36-210](), [amethyst_rendy/src/sprite/mod.rs:1-186]()

## Usage Example

Here's how to set up rendering in an Amethyst application:

```rust
let game_data = DispatcherBuilder::default()
    // ... other systems ...
    .add_bundle(
        RenderingBundle::<DefaultBackend>::new()
            .with_plugin(RenderToWindow::from_config_path(display_config_path)?)
            .with_plugin(RenderFlat2D::default())
            .with_plugin(RenderPbr3D::default())
            .with_plugin(RenderSkybox::with_colors(
                Srgb::new(0.82, 0.51, 0.50),
                Srgb::new(0.18, 0.11, 0.85),
            ))
    )?;
```

This creates a rendering bundle with plugins for rendering to a window, 2D sprites, 3D models with PBR lighting, and a gradient skybox.

Sources: [examples/rendy/main.rs:641-652]()

## Custom Render Plugins

You can create custom render plugins by implementing the `RenderPlugin` trait. This example from the Rendy example demonstrates a plugin that switches between different 3D rendering modes:

```rust
#[derive(Default, Debug)]
struct RenderSwitchable3D {
    pbr: RenderPbr3D,
    shaded: RenderShaded3D,
    flat: RenderFlat3D,
    last_mode: RenderMode,
}

impl RenderPlugin<DefaultBackend> for RenderSwitchable3D {
    fn on_build<'a, 'b>(
        &mut self,
        world: &mut World,
        builder: &mut DispatcherBuilder<'a, 'b>,
    ) -> Result<(), Error> {
        <RenderPbr3D as RenderPlugin<DefaultBackend>>::on_build(&mut self.pbr, world, builder)
    }

    fn should_rebuild(&mut self, world: &World) -> bool {
        let mode = *<Read<'_, RenderMode>>::fetch(world);
        self.last_mode != mode
    }

    fn on_plan(
        &mut self,
        plan: &mut RenderPlan<DefaultBackend>,
        factory: &mut Factory<DefaultBackend>,
        world: &World,
    ) -> Result<(), Error> {
        let mode = *<Read<'_, RenderMode>>::fetch(world);
        self.last_mode = mode;
        match mode {
            RenderMode::Pbr => self.pbr.on_plan(plan, factory, world),
            RenderMode::Shaded => self.shaded.on_plan(plan, factory, world),
            RenderMode::Flat => self.flat.on_plan(plan, factory, world),
        }
    }
}
```

This plugin checks the current `RenderMode` resource and delegates to the appropriate render plugin based on the selected mode.

Sources: [examples/rendy/main.rs:657-693]()

## Advanced Features

### Shader Support

Shaders in Amethyst's Rendy integration are pre-compiled SPIR-V binaries. You can enable runtime shader compilation with the `shader-compiler` feature:

```toml
[features]
shader-compiler = ["amethyst_rendy/shader-compiler"]
```

Sources: [Cargo.toml:67](), [amethyst_rendy/Cargo.toml:68]()

### Performance Optimization

The `no-slow-safety-checks` feature disables some safety checks for better performance in release builds:

```toml
[features]
no-slow-safety-checks = ["amethyst_rendy/no-slow-safety-checks"]
```

Sources: [Cargo.toml:66](), [amethyst_rendy/Cargo.toml:67]()

### Experimental Features

For advanced users, Amethyst provides some experimental features like SPIR-V reflection:

```toml
[features]
experimental-spirv-reflection = ["amethyst_rendy/experimental-spirv-reflection"]
```

Sources: [Cargo.toml:69](), [amethyst_rendy/Cargo.toml:70]()

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/json.rs
- amethyst_config/examples/main.rs
- amethyst_config/src/lib.rs
- amethyst_controls/src/bundles.rs
- amethyst_controls/src/components.rs
- amethyst_controls/src/lib.rs
- amethyst_controls/src/systems.rs
- amethyst_input/src/util.rs
- amethyst_locale/src/lib.rs
- amethyst_rendy/src/camera.rs
- amethyst_rendy/src/sprite_visibility.rs
- amethyst_rendy/src/submodules/gather.rs
- amethyst_rendy/src/visibility.rs
- amethyst_ui/src/format.rs
- amethyst_utils/src/lib.rs
- examples/locale/main.rs

</details>



The Amethyst Camera System provides functionality for defining viewports into your game world, determining what entities are visible to the player, and providing camera movement mechanics. This document covers the camera component, camera-related resources, visibility determination systems, and camera control systems in the Amethyst engine.

For information about the coordinate systems and transforms used in Amethyst, see [Transform System](#8.1). For details about the rendering pipeline that consumes camera data, see [Rendering System](#3).

## Camera Component Overview

The `Camera` component defines a projection matrix that transforms world coordinates into normalized device coordinates for rendering. Amethyst supports both orthographic (2D) and perspective (3D) projections.

```mermaid
classDiagram
    class "Camera" {
        +Matrix4~f32~ matrix
        +Matrix4~f32~ inverse
        +standard_2d(width, height)
        +orthographic(left, right, bottom, top, near, far)
        +standard_3d(width, height)
        +perspective(aspect, fov, near)
        +from_matrix(matrix)
        +screen_ray(screen_position, screen_diagonal, transform)
        +screen_to_world_point(screen_position, screen_diagonal, transform)
        +world_to_screen(world_position, screen_diagonal, transform)
    }
    
    class "ActiveCamera" {
        +Option~Entity~ entity
    }
    
    Camera -- ActiveCamera : "referenced by"
```

Sources: [amethyst_rendy/src/camera.rs:20-290]()

The camera component works alongside the `Transform` component to position and orient the camera in the world. Together, they define the view matrix (from the transform) and the projection matrix (from the camera).

### Camera Types

Amethyst provides two standard camera configurations:

1. **Orthographic (2D) Camera**: Uses parallel projection, ideal for 2D games
2. **Perspective (3D) Camera**: Uses perspective projection with depth, ideal for 3D games

```mermaid
flowchart TD
    subgraph "Camera Creation"
        A["Application Code"] --> B{"2D or 3D?"}
        B -->|"2D Game"| C["Camera::standard_2d(width, height)"]
        B -->|"3D Game"| D["Camera::standard_3d(width, height)"]
        
        C --> E["orthographic(left, right, bottom, top, near, far)"]
        D --> F["perspective(aspect, fov, near)"]
        
        E --> G["Camera Component"]
        F --> G
    end
    
    subgraph "Coordinate Systems"
        H["World Space"] --> I["View Space"]
        I --> J["Normalized Device Coordinates"]
        
        K["Transform.global_view_matrix()"] --> I
        G --> J
    end
```

Sources: [amethyst_rendy/src/camera.rs:83-119](), [amethyst_rendy/src/camera.rs:162-198]()

## Camera Configuration Resource

The `ActiveCamera` resource determines which camera entity should be used for rendering. If no active camera is set, the system falls back to the first camera entity it finds.

```mermaid
flowchart TD
    A["ActiveCamera Resource"] -->|"Option~Entity~"| B{"Entity set?"}
    B -->|"Yes"| C["Use specified camera entity"]
    B -->|"No"| D["Find first camera in world"]
    C --> E["Camera for rendering"]
    D --> E
```

Sources: [amethyst_rendy/src/camera.rs:284-290](), [amethyst_rendy/src/submodules/gather.rs:26-57]()

## Camera Creation and Usage

### Creating a Camera Entity

To create a camera entity, you need to attach both a `Camera` component and a `Transform` component to an entity:

```mermaid
flowchart LR
    A["Create Entity"] --> B["Attach Camera Component"]
    B --> C["Attach Transform Component"]
    C --> D["Set as Active Camera (optional)"]
    
    subgraph "Example Code Flow"
        E["world.push((Camera::standard_2d(width, height), Transform::default()))"]
        F["resources.insert(ActiveCamera { entity: Some(camera_entity) })"]
    end
```

### Camera Utility Functions

The Camera component provides several utility methods for coordinate conversions:

1. **Screen to World**: Convert screen coordinates to world coordinates
2. **World to Screen**: Convert world coordinates to screen coordinates
3. **Screen Ray**: Cast a ray from the camera through a screen position

These utilities are useful for implementing features like mouse picking, UI interaction, and camera controls.

Sources: [amethyst_rendy/src/camera.rs:214-275]()

## Camera Controls

Amethyst provides pre-built camera control systems that can be added to your game to enable common camera movement patterns.

```mermaid
classDiagram
    class "FlyControlBundle" {
        +new(horizontal_axis, vertical_axis, longitudinal_axis)
        +with_sensitivity(x, y)
        +with_speed(speed)
    }
    
    class "ArcBallControlBundle" {
        +new()
        +with_sensitivity(x, y)
    }
    
    class "FlyControl" {
        <<Component>>
    }
    
    class "ArcBallControl" {
        <<Component>>
        +Entity target
        +f32 distance
    }
    
    class "FlyMovementSystem" {
        +f32 speed
        +axes...
    }
    
    class "ArcBallRotationSystem" {
    }
    
    class "FreeRotationSystem" {
        +f32 sensitivity_x
        +f32 sensitivity_y
    }
    
    FlyControlBundle ..> FlyMovementSystem : "registers"
    FlyControlBundle ..> FreeRotationSystem : "registers"
    ArcBallControlBundle ..> ArcBallRotationSystem : "registers"
    ArcBallControlBundle ..> FreeRotationSystem : "registers"
    
    FlyMovementSystem --> FlyControl : "operates on"
    ArcBallRotationSystem --> ArcBallControl : "operates on"
    FreeRotationSystem --> FlyControl : "operates on"
    FreeRotationSystem --> ArcBallControl : "operates on"
```

Sources: [amethyst_controls/src/bundles.rs:16-190](), [amethyst_controls/src/components.rs:1-17](), [amethyst_controls/src/systems.rs:24-156]()

### Fly Camera Controls

The fly camera system provides first-person-style camera controls:

1. **Movement**: Translation along three axes (horizontal, vertical, longitudinal)
2. **Rotation**: Mouse-controlled rotation around horizontal and vertical axes

To use a fly camera, add the `FlyControlBundle` to your game and attach the `FlyControl` component to your camera entity.

### Arc Ball Camera Controls

The arc ball camera system rotates a camera around a target entity at a fixed distance:

1. **Target Tracking**: The camera always points at the target entity
2. **Rotation**: Mouse-controlled orbit around the target entity
3. **Distance**: Fixed distance from the target entity

To use an arc ball camera, add the `ArcBallControlBundle` to your game and attach the `ArcBallControl` component to your camera entity.

Sources: [amethyst_controls/src/systems.rs:58-103]()

## Visibility Determination

The camera system includes subsystems to determine which entities are visible to the camera for rendering.

```mermaid
flowchart TD
    A["VisibilitySortingSystem"] --> B["Camera Entity"]
    A --> C["Transform Components"]
    A --> D["Transparent Components"]
    A --> E["BoundingSphere Components"]
    
    B --> F["Create Frustum"]
    F --> G["Frustum Culling"]
    G --> H["Visibility Resource"]
    
    H --> I["visible_unordered: Opaque Entities"]
    H --> J["visible_ordered: Transparent Entities"]
    
    K["SpriteVisibilitySortingSystem"] --> L["2D Specific Visibility"]
```

Sources: [amethyst_rendy/src/visibility.rs:20-236](), [amethyst_rendy/src/sprite_visibility.rs:1-145]()

### Frustum Culling

The visibility system uses frustum culling to determine which entities are within the camera's view:

1. Creates a frustum based on the camera's view and projection matrices
2. Tests each entity's bounding sphere against the frustum
3. Filters out entities that are outside the frustum

### Visibility Ordering

For transparent entities, the visibility system also sorts them by distance from the camera to ensure proper rendering order:

1. Opaque entities go into `visible_unordered` (can be drawn in any order)
2. Transparent entities go into `visible_ordered` (must be drawn back-to-front)

A separate system, `SpriteVisibilitySortingSystem`, performs similar operations specifically for 2D sprites.

## Camera Integration with Rendering

The camera data is gathered by the rendering system using the `CameraGatherer` helper:

```mermaid
flowchart LR
    A["Rendering System"] --> B["CameraGatherer::gather"]
    B --> C{"ActiveCamera entity?"}
    C -->|"Yes"| D["Get that camera"]
    C -->|"No"| E["Get first camera"]
    D --> F["Extract View & Projection Matrices"]
    E --> F
    F --> G["Create projview for Shaders"]
    G --> H["Render Scene"]
```

Sources: [amethyst_rendy/src/submodules/gather.rs:17-108]()

The `CameraGatherer` collects the camera entity, extracts the view matrix from its transform, and combines it with the projection matrix to create the final view-projection matrix used for rendering.

## Usage Examples

Here's a basic example of setting up a 2D camera:

1. Create a camera entity with standard 2D camera and default transform
2. Set it as the active camera
3. Use the camera for rendering and coordinate conversions

For controlling camera movement, you can:

1. Add a control bundle to your game (FlyControlBundle or ArcBallControlBundle)
2. Attach the appropriate control component to your camera entity (FlyControl or ArcBallControl)
3. Configure input axes for movement and sensitivity for rotation

## Performance Considerations

- The visibility systems are crucial for performance as they filter out entities that don't need to be rendered
- Proper use of frustum culling and bounding spheres can significantly improve rendering performance
- The camera transform should be updated before the visibility systems run

Sources: [amethyst_rendy/src/visibility.rs:83-106](), [amethyst_rendy/src/sprite_visibility.rs:46-77]()

---

# Page: 2D Tile Rendering

# 2D Tile Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_tiles/src/iters.rs
- amethyst_tiles/src/lib.rs
- amethyst_tiles/src/map.rs
- amethyst_tiles/src/morton/mod.rs
- amethyst_tiles/src/pass.rs
- amethyst_tiles/src/pod.rs
- examples/tiles/main.rs
- examples/tiles/systems/camera_movement.rs
- examples/tiles/systems/camera_switch.rs
- examples/tiles/systems/draw_selection.rs
- examples/tiles/systems/mod.rs

</details>



## Overview

The Amethyst engine provides a robust system for rendering 2D tile maps efficiently. This page documents the tile rendering system, which enables games to display tile-based environments with features like camera culling, Morton encoding for spatial locality, and flexible tile definitions.

The tile rendering system focuses specifically on displaying grid-based 2D maps - for general 2D sprite rendering, see [Sprite Rendering](#3.4), and for 3D rendering, see [3D Rendering](#3.1).

Sources: [amethyst_tiles/src/lib.rs:1-86]()

## Core Components

The tile rendering system is built around several key components that work together to define, store, and render tile-based maps:

```mermaid
classDiagram
    class Tile {
        <<trait>>
        +sprite(coord, world, resources) Option~usize~
        +tint(coord, world, resources) Srgba
    }
    
    class Map {
        <<trait>>
        +tile_dimensions() Vector3~u32~
        +dimensions() Vector3~u32~
        +origin() Point3~f32~
        +set_sprite_sheet(sheet)
        +to_world(coord, transform) Vector3~f32~
        +to_tile(coord, transform) Point3~u32~
        +transform() Matrix4~f32~
        +encode(coord) Option~u32~
        +decode(morton) Option~Point3~u32~
    }
    
    class MapStorage~T~ {
        <<trait>>
        +get(coord) Option~&T~
        +get_mut(coord) Option~&mut T~
        +get_raw(coord) Option~&T~
        +get_raw_mut(coord) Option~&mut T~
    }
    
    class TileMap~T,E~ {
        -origin: Point3~f32~
        -tile_dimensions: Vector3~u32~
        -dimensions: Vector3~u32~
        -transform: Matrix4~f32~
        -version: u64
        -sprite_sheet: Option~Handle~
        -data: Vec~T~
        -encoder: E
    }
    
    class CoordinateEncoder {
        <<trait>>
        +from_dimensions(dimensions) Self
        +encode(x, y, z) Option~u32~
        +decode(morton) Option~(u32, u32, u32)~
        +allocation_size(dimensions) usize
    }
    
    Map <|.. TileMap
    MapStorage <|.. TileMap
    TileMap --> CoordinateEncoder : "uses"
    TileMap o-- Tile : "contains"
```

Sources: [amethyst_tiles/src/map.rs:10-171](), [amethyst_tiles/src/lib.rs:30-43]()

### The Tile Trait

The `Tile` trait defines how individual tiles are rendered:

```rust
pub trait Tile: 'static + Clone + Send + Sync + Default {
    fn sprite(&self, coordinates: Point3<u32>, world: &World, resources: &Resources) -> Option<usize> {
        None
    }
    
    fn tint(&self, coordinates: Point3<u32>, world: &World, resources: &Resources) -> Srgba {
        Srgba::new(1.0, 1.0, 1.0, 1.0)
    }
}
```

This trait provides:
- `sprite` - Returns the sprite index to use for rendering this tile
- `tint` - Returns the color tint to apply to the tile sprite

Implementing this trait allows you to define the visual representation of each tile in your map.

Sources: [amethyst_tiles/src/map.rs:13-30]()

### TileMap Component

The `TileMap` struct is the central component that stores and manages a grid of tiles:

```rust
pub struct TileMap<T: Tile, E: CoordinateEncoder = MortonEncoder2D> {
    pub(crate) origin: Point3<f32>,
    pub(crate) tile_dimensions: Vector3<u32>,
    pub(crate) dimensions: Vector3<u32>,
    pub(crate) transform: Matrix4<f32>,
    pub(crate) version: u64,
    pub(crate) sprite_sheet: Option<Handle<SpriteSheet>>,
    pub(crate) data: Vec<T>,
    pub(crate) encoder: E,
}
```

Key features:
- Generic over a tile type `T` and coordinate encoder `E`
- Stores tile dimensions and map dimensions
- Uses a coordinate encoder to map 3D coordinates to a 1D array
- Tracks a version number for change detection

Sources: [amethyst_tiles/src/map.rs:114-130]()

## Coordinate Encoding

The tile rendering system uses coordinate encoders to efficiently map 3D coordinates to 1D storage:

```mermaid
flowchart TD
    A["3D Coordinates (x,y,z)"] --> B["CoordinateEncoder.encode()"]
    B --> C["1D Array Index"]
    C --> D["Vec~Tile~"]
    
    E["1D Array Index"] --> F["CoordinateEncoder.decode()"]
    F --> G["3D Coordinates (x,y,z)"]
    
    subgraph "Available Encoders"
        H["MortonEncoder"]
        I["MortonEncoder2D"]
        J["FlatEncoder"]
    end
    
    H --> B
    I --> B
    J --> B
```

Three coordinate encoders are available:

1. **FlatEncoder** - Simple linear encoding that maps (x,y,z) to `z * width * height + y * width + x`
2. **MortonEncoder** - Z-order curve encoding for better spatial locality in all dimensions
3. **MortonEncoder2D** - Z-order curve encoding for x and y dimensions, with z handled linearly

Morton encoding (also known as Z-order curve) improves cache locality by ensuring that tiles close in 2D/3D space remain close in memory.

Sources: [amethyst_tiles/src/lib.rs:44-86](), [amethyst_tiles/src/morton/mod.rs:90-181]()

## Rendering Pipeline

The tile rendering system integrates with Amethyst's rendering architecture:

```mermaid
flowchart TD
    A["RenderTiles2D Plugin"] --> B["DrawTiles2DDesc"]
    B --> C["DrawTiles2D RenderGroup"]
    
    C --> D["prepare()"]
    D --> E["draw_inline()"]
    
    D --> F["Tile.sprite()"] 
    D --> G["Tile.tint()"]
    D --> H["compute_region()"]
    
    H --> I["DrawTiles2DBounds"]
    
    subgraph "Bounds Types"
        J["DrawTiles2DBoundsDefault"]
        K["DrawTiles2DBoundsCameraCulling"]
    end
    
    J --> I
    K --> I
```

The rendering pipeline consists of:

1. **RenderTiles2D** - Plugin that integrates tilemap rendering into the render plan
2. **DrawTiles2D** - RenderGroup that handles the actual rendering of tiles
3. **DrawTiles2DBounds** - Trait that determines which tiles to render (culling)

Sources: [amethyst_tiles/src/pass.rs:79-206](), [amethyst_tiles/src/pass.rs:546-594]()

### Culling Boundaries

The system provides two types of culling boundaries:

1. **DrawTiles2DBoundsDefault** - Renders the entire tilemap (no culling)
2. **DrawTiles2DBoundsCameraCulling** - Only renders tiles visible to the camera

Camera culling works by casting rays from the four corners of the camera's viewport to determine which tiles are visible:

```mermaid
flowchart TD
    A["Camera"] --> B["Cast rays from\nviewport corners"]
    B --> C["Intersect with\ntile plane"]
    C --> D["Convert to\ntile coordinates"]
    D --> E["Create Region\nfrom min/max coords"]
    E --> F["Only render tiles\nwithin Region"]
```

Sources: [amethyst_tiles/src/pass.rs:89-100](), [amethyst_tiles/src/pass.rs:102-206]()

## Spatial Structures

The system includes spatial data structures to represent regions of tiles:

1. **Region** - Axis-aligned region of space in tile coordinates (min/max points)
2. **MortonRegion** - Region using Morton-encoded coordinates for efficient spatial operations

```rust
pub struct Region {
    pub min: Point3<u32>,
    pub max: Point3<u32>,
}
```

Regions are used for:
- Defining the culling boundary for rendering
- Iterating over a subset of tiles
- Testing if a point lies within a specific area

Sources: [amethyst_tiles/src/iters.rs:78-137](), [amethyst_tiles/src/iters.rs:10-77]()

## Usage Example

Here's a basic example of how to set up a tile map for rendering:

```rust
// Define a custom tile type
#[derive(Default, Clone)]
struct MyTile;
impl Tile for MyTile {
    fn sprite(&self, coordinates: Point3<u32>, world: &World, resources: &Resources) -> Option<usize> {
        // Return sprite index based on coordinates or other logic
        Some(1)
    }
    
    fn tint(&self, coordinates: Point3<u32>, world: &World, resources: &Resources) -> Srgba {
        // Return color tint based on coordinates or other logic
        Srgba::new(1.0, 1.0, 1.0, 1.0)
    }
}

// Create a tilemap
let map = TileMap::<MyTile, MortonEncoder>::new(
    Vector3::new(64, 64, 1),  // Map dimensions (width, height, layers)
    Vector3::new(32, 32, 1),  // Tile dimensions in pixels
    Some(sprite_sheet_handle), // Sprite sheet for rendering
);

// Add tilemap to world
world.push((map, Transform::default()));

// Add RenderTiles2D plugin to rendering bundle
let game_data = GameDataBuilder::default()
    // ...other bundles...
    .with_bundle(
        RenderingBundle::<DefaultBackend>::new()
            // ...other plugins...
            .with_plugin(RenderTiles2D::<
                MyTile,
                MortonEncoder,
                DrawTiles2DBoundsCameraCulling,
            >::default()),
    )?;
```

Sources: [examples/tiles/main.rs:71-77](), [examples/tiles/main.rs:118-122](), [examples/tiles/main.rs:173-177]()

## Performance Considerations

For optimal performance when using the tile rendering system:

1. **Choose the right coordinate encoder**:
   - `FlatEncoder` - Most memory efficient but poorest spatial locality
   - `MortonEncoder` - Best for 3D maps with frequent traversal in all dimensions
   - `MortonEncoder2D` - Best for 2D maps or 3D maps with infrequent z-axis traversal

2. **Use camera culling for large maps**:
   - `DrawTiles2DBoundsCameraCulling` significantly reduces rendering workload by only processing visible tiles
   - Most effective for large maps where only a small portion is visible

3. **Tile dimensions**:
   - Smaller tiles mean more tiles to process, but finer detail
   - Larger tiles reduce processing overhead but limit detail

Sources: [amethyst_tiles/src/pass.rs:102-206](), [amethyst_tiles/src/morton/mod.rs:90-121](), [amethyst_tiles/src/morton/mod.rs:124-181]()

## Integration with Transforms

Tilemaps work with Amethyst's transform system, allowing you to position, rotate, and scale entire maps:

```mermaid
flowchart TD
    A["TileMap Component"] --> B["Transform Component"]
    B --> C["Position/Rotate/Scale\nEntire Map"]
    
    D["Map Coordinates"] --> E["to_world()"]
    E --> F["World Coordinates"]
    
    G["World Coordinates"] --> H["to_tile()"]
    H --> I["Map Coordinates"]
    
    J["Camera"] --> K["Update View"]
    K --> L["DrawTiles2DBoundsCameraCulling"]
    L --> M["Cull Invisible Tiles"]
```

The `to_world()` and `to_tile()` methods handle conversion between tile coordinates and world coordinates, taking the tilemap's transform into account.

Sources: [amethyst_tiles/src/map.rs:49-67](), [amethyst_tiles/src/map.rs:196-208](), [amethyst_tiles/src/map.rs:293-348]()

## Debugging and Visualization

When developing with tilemaps, visual debugging can be helpful:

1. Add `RenderDebugLines` to your rendering bundle
2. Use `DebugLinesComponent` to visualize:
   - Tilemap boundaries
   - Selected regions
   - Culling frustum

This helps to understand how the camera culling is working and which tiles are being processed.

Sources: [examples/tiles/main.rs:125-126](), [examples/tiles/systems/draw_selection.rs:1-111]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_assets/src/asset.rs
- amethyst_assets/src/lib.rs
- amethyst_assets/src/loader.rs
- amethyst_assets/src/simple_importer.rs
- amethyst_assets/src/storage.rs
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml

</details>



This page documents Amethyst's asset management system, which is responsible for loading, processing, and storing game assets. The asset system enables asynchronous loading of game resources such as textures, meshes, sounds, and other data files, with support for hot-reloading during development.

For information about GLTF assets specifically, see [GLTF Support](#4.2).

## Core Concepts

The asset management system in Amethyst is built around several key abstractions:

- **Assets**: Game resources that are loaded from files or generated at runtime
- **Handles**: References to assets that may still be loading
- **Storage**: Containers that store loaded assets and manage their lifecycle
- **Formats**: Converters that transform raw bytes into usable asset data
- **Processors**: Systems that transform intermediate data into final assets

Sources: [amethyst_assets/src/lib.rs:1-67]()

## Asset System Architecture

```mermaid
flowchart TD
    AF["Asset File"]
    AL["DefaultLoader"]
    PQ["ProcessingQueue"]
    APS["AssetProcessorSystem"]
    AS["AssetStorage"]
    HC["Handle\<T>"]
    F["Format"]
    GC["Game Code"]

    AF -->|"Bytes"| F
    F -->|"Asset::Data"| AL
    AL -->|"Enqueues"| PQ
    PQ -->|"Processes"| APS
    APS -->|"Stores"| AS
    AL -->|"Creates"| HC
    HC -->|"References"| AS
    GC -->|"Uses"| HC
    GC -->|"Queries"| AS
```

The asset system follows a pipeline architecture. Raw asset files are loaded and converted by a `Format` implementation into an intermediate representation (`Asset::Data`). The `DefaultLoader` enqueues this data into a `ProcessingQueue`, which is then processed by an `AssetProcessorSystem` into the final asset type. Assets are stored in type-specific `AssetStorage` containers, and are accessed through `Handle<T>` references.

Sources: [amethyst_assets/src/loader.rs:1-601](), [amethyst_assets/src/storage.rs:1-213]()

## Asset and Handle Types

```mermaid
classDiagram
    class Asset {
        <<trait>>
        +name() static str
        +Data type
    }
    
    class ProcessableAsset {
        <<trait>>
        +process(data, storage, handle) Result~ProcessingState~
    }
    
    class AssetStorage~A~ {
        -assets HashMap~LoadHandle, AssetState~A~~
        -uncommitted HashMap~LoadHandle, AssetState~A~~
        +get(handle) Option~A~
        +get_version(handle) Option~u32~
        +contains(loadHandle) bool
    }
    
    class Handle~T~ {
        -ref_sender Sender~RefOp~
        -load_handle LoadHandle
        +clone() Handle~T~
    }
    
    class WeakHandle {
        -load_handle LoadHandle
        +upgrade() Option~Handle~
    }
    
    ProcessableAsset --|> Asset
    Handle~T~ ..> AssetStorage~A~ : references
    WeakHandle ..> Handle~T~ : can upgrade to
```

The asset system uses several key types:

- `Asset`: A trait defining what constitutes an asset type, with an associated `Data` type
- `ProcessableAsset`: A refinement of `Asset` that defines how to process raw data into the final asset
- `AssetStorage<A>`: Stores assets of type `A` and manages their lifecycle
- `Handle<T>`: A strong reference to an asset that may still be loading
- `WeakHandle`: A weak reference that doesn't prevent the asset from being unloaded

Handles implement reference counting to track when assets are no longer needed and can be unloaded.

Sources: [amethyst_assets/src/asset.rs:1-107](), [amethyst_assets/src/storage.rs:1-213]()

## Loading Assets

To load assets in Amethyst, you typically use the `Loader` trait, which is implemented by `DefaultLoader`. Here's how assets are typically loaded:

| Method | Description | Use Case |
|--------|-------------|----------|
| `load<T>` | Loads an asset by path | When you know the asset path and type |
| `load_asset<T>` | Loads an asset by UUID | When you have the asset's UUID |
| `load_asset_generic` | Loads any asset by UUID | For loading screens, when type is unknown |
| `load_from_data` | Creates an asset from in-memory data | For procedurally generated assets |

The loader returns a `Handle<T>` immediately, which you can store and use even before the asset is fully loaded. The actual loading happens asynchronously.

### Asset Loading Pipeline

```mermaid
sequenceDiagram
    participant GC as Game Code
    participant L as DefaultLoader
    participant F as Format
    participant PQ as ProcessingQueue
    participant APS as AssetProcessorSystem
    participant AS as AssetStorage

    GC->>L: load<T>(path)
    L-->>GC: Handle<T>
    L->>L: Add reference to asset
    L->>F: Import file bytes
    F->>L: Return intermediate data
    L->>PQ: Enqueue(handle, data)
    
    loop Each frame
        APS->>PQ: Process pending
        PQ->>APS: Get intermediate data
        APS->>AS: update_asset(handle, processed)
        L->>AS: commit_asset(handle)
    end

    GC->>AS: get(handle)
    AS-->>GC: Option<&T>
```

This diagram shows the complete lifecycle of asset loading, from the initial load request to the asset being available for use.

Sources: [amethyst_assets/src/loader.rs:142-266]()

## Asset Processing

Assets go through several stages during loading:

1. **Loading**: Raw bytes are read from storage
2. **Conversion**: Bytes are converted to intermediate data by a `Format`
3. **Processing**: Intermediate data is transformed into the final asset
4. **Storage**: The final asset is committed to the appropriate `AssetStorage`

The `ProcessingState` enum represents where an asset is in this pipeline:

```
ProcessingState::NotReady - Asset needs more data or time to process
ProcessingState::Loaded - Asset is fully processed and ready
ProcessingState::Error - Processing failed with an error
```

Sources: [amethyst_assets/src/processor.rs]()

## Custom Asset Types

Creating a custom asset type in Amethyst requires several steps:

1. Define your asset type and implement the `Asset` trait
2. Define your intermediate data type (what your asset is loaded from)
3. Implement `ProcessableAsset` for your asset type
4. Register your asset type using `register_asset_type!`
5. Create a `Format` implementation for your asset

```rust
// Example from the code comments
#[derive(Serialize, Deserialize, TypeUuid)]
#[uuid = "00000000-0000-0000-0000-000000000000"]
pub struct VertexData {
    buffer: Vec<u8>,
}

#[derive(Default, TypeUuid)]
#[uuid = "00000000-0000-0000-0000-000000000001"]
pub struct Vertex {
    positions: Vec<[f32; 3]>,
    tex_coords: Vec<[f32; 2]>,
}

impl Asset for Vertex {
    fn name() -> &'static str {
        "Vertex"
    }
    type Data = VertexData;
}

register_asset_type!(VertexData => Vertex; AssetProcessorSystem<Vertex>);

impl ProcessableAsset for Vertex {
   fn process(
       data: VertexData,
       _storage: &mut AssetStorage<Vertex>,
       _handle: &LoadHandle,
   ) -> Result<ProcessingState<VertexData, Vertex>, Error> {
       log::debug!("Loading Vertex");
       Ok(ProcessingState::Loaded(Vertex::default()))
   }
}
```

Sources: [amethyst_assets/src/loader.rs:548-589]()

## File Formats and Importers

Amethyst uses the concept of `Format` implementations to decode asset files. To associate file extensions with formats, use the `register_importer!` macro:

```rust
// Register a format for .wav files
register_importer!(".wav", WavFormat);
```

This allows the asset system to automatically detect and use the correct format when loading files with that extension. Formats can be customized with options that control how the asset is loaded.

Sources: [amethyst_assets/src/simple_importer.rs:1-150]()

## Asset Hot-Reloading

Amethyst supports hot-reloading of assets during development through the `asset-daemon` feature. When enabled, the asset system monitors files for changes and automatically reloads assets when their source files are modified.

The reloading system uses versioning to track asset changes. Each loaded asset has a version number that is incremented when the asset is reloaded. This allows systems to detect when an asset has changed and update accordingly.

Sources: [amethyst_assets/Cargo.toml:69-72]()

## Built-in Asset Types

Amethyst includes several built-in asset types:

| Asset Type | Description | Crate |
|------------|-------------|-------|
| Mesh | 3D model geometry | amethyst_rendy |
| Texture | 2D image data | amethyst_rendy |
| Material | Surface properties | amethyst_rendy |
| Animation | Keyframe animations | amethyst_animation |
| Audio | Sound data | amethyst_audio |
| Font | Text rendering | amethyst_ui |
| Sprite | 2D game sprites | amethyst_rendy |
| GLTF | 3D model scenes | amethyst_gltf |
| Locale | Localization text | amethyst_locale |

Each of these asset types is implemented using the asset system architecture described above, with appropriate formats and processors.

Sources: [Cargo.toml:27-72]()

## Integration with ECS

Amethyst's asset system integrates with the Entity Component System (ECS) architecture. Asset storage objects are registered as resources in the ECS world, making them accessible to systems. Asset processors are implemented as ECS systems and run during the game update loop.

```mermaid
flowchart TD
    subgraph "ECS World/Resources"
        AS1["AssetStorage<Mesh>"]
        AS2["AssetStorage<Texture>"]
        AS3["AssetStorage<Audio>"]
        PQ1["ProcessingQueue<MeshData>"]
        PQ2["ProcessingQueue<TextureData>"]
        PQ3["ProcessingQueue<AudioData>"]
    end
    
    subgraph "ECS Systems"
        PS1["MeshProcessor"]
        PS2["TextureProcessor"]
        PS3["AudioProcessor"]
    end
    
    PQ1 --> PS1
    PQ2 --> PS2
    PQ3 --> PS3
    
    PS1 --> AS1
    PS2 --> AS2
    PS3 --> AS3
    
    GC["Game Code"] --> AS1
    GC --> AS2
    GC --> AS3
```

The `LoaderBundle` is used to set up the asset system resources and systems in the ECS.

Sources: [amethyst_assets/src/loader.rs:232-245](), [amethyst_assets/src/bundle.rs]()

## Using Assets in Game Code

Here's a typical pattern for using assets in game code:

1. Load the asset and store the handle
2. Check if the asset is ready using the `AssetStorage`
3. Use the asset when it's available

The asset system provides convenience methods to check asset status:

- `get_load_status` - Returns the loading status of an asset
- `get` - Returns the asset if it's loaded, or `None` if not

This design allows your game to continue running even when assets are still loading, which is important for maintaining performance during level transitions or when loading large assets.

Sources: [amethyst_assets/src/loader.rs:85-119]()

---

# Page: Asset Loading Pipeline

# Asset Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/asset.rs
- amethyst_assets/src/lib.rs
- amethyst_assets/src/loader.rs
- amethyst_assets/src/simple_importer.rs
- amethyst_assets/src/storage.rs

</details>



## Purpose and Scope

This document details Amethyst's asset loading pipeline - the system that enables loading, processing, and accessing game assets such as textures, meshes, audio files, and more. The pipeline provides a way to load assets asynchronously, process them into game-ready formats, and access them efficiently throughout the game.

For information about specific asset types like GLTF models, see [GLTF Support](#4.2).

## Pipeline Overview

Amethyst's asset loading system follows a multi-stage pipeline that decouples loading from processing, enabling asynchronous operation. The pipeline manages the flow of assets from disk to game-ready format.

**Asset Loading Pipeline Flow**

```mermaid
flowchart LR
    A["Asset File"] --> B["AssetLoader"]
    B --> C["ProcessingQueue<T>"]
    C --> D["AssetProcessorSystem<T>"]
    D --> E["AssetStorage<T>"]
    
    F["Game Code"] --> G["Handle<T>"]
    G --> E
```

Sources: [amethyst_assets/src/loader.rs:30-139](), [amethyst_assets/src/storage.rs:10-20]()

## Core Components

### Assets and Data Types

In Amethyst, assets are represented by types that implement the `Asset` trait. Each asset type has an associated `Data` type that represents its intermediate format during loading.

**Asset Type Hierarchy**

```mermaid
classDiagram
    class Asset {
        <<trait>>
        +name() &'static str
        +type Data
    }
    
    class ProcessableAsset {
        <<trait>>
        +process(data, storage, handle) Result<ProcessingState>
    }
    
    Asset <|-- ProcessableAsset
    
    class AssetType {
        +data_uuid AssetTypeId
        +asset_uuid AssetTypeId 
        +create_storage fn()
        +register_system fn()
        +with_storage fn()
    }
```

Sources: [amethyst_assets/src/asset.rs:8-28](), [amethyst_assets/src/loader.rs:486-497]()

### Storage and Handles

Assets are stored in type-specific storage containers and accessed via handles that provide safe references.

**Asset Storage Structure**

```mermaid
classDiagram
    class AssetStorage~A~ {
        -assets FnvHashMap<LoadHandle, AssetState<A>>
        -uncommitted FnvHashMap<LoadHandle, AssetState<A>>
        -to_drop SegQueue<A>
        -indirection_table IndirectionTable
        +get(handle) Option<&A>
        +contains(handle) bool
        +commit_asset(handle, version) void
        +update_asset(handle, asset, version) void
        +remove_asset(handle, version) void
    }
    
    class Handle~T~ {
        -sender Sender<RefOp>
        -load_handle LoadHandle
    }
    
    Handle --> AssetStorage : "references"
```

Sources: [amethyst_assets/src/storage.rs:15-20](), [amethyst_assets/src/loader.rs:41-46]()

## Loading Process

The asset loading process follows these key steps:

1. **Registration**: Asset types are registered using the `register_asset_type!` macro
2. **Request**: Game code requests an asset, receiving a `Handle<T>` immediately
3. **Loading**: The asset data is loaded from a source (file, packfile, etc.)
4. **Processing**: The raw data is converted to the intermediate format and then processed
5. **Storage**: The processed asset is stored in the appropriate `AssetStorage<T>`
6. **Access**: Game code accesses the asset using the `Handle<T>` when ready

**Asset Loading Sequence**

```mermaid
sequenceDiagram
    participant Game
    participant Loader
    participant ProcessingQueue
    participant AssetProcessorSystem
    participant AssetStorage
    
    Game->>Loader: load<T>(path)
    activate Loader
    Loader-->>Game: Handle<T>
    deactivate Loader
    
    Loader->>+ProcessingQueue: enqueue(data)
    deactivate Loader
    
    loop Each frame
        AssetProcessorSystem->>+ProcessingQueue: process_queue()
        ProcessingQueue-->>-AssetProcessorSystem: data
        
        AssetProcessorSystem->>AssetStorage: update_asset(asset)
        AssetProcessorSystem->>AssetStorage: commit_asset(handle)
    end
    
    Game->>AssetStorage: get(handle)
    AssetStorage-->>Game: &Asset
```

Sources: [amethyst_assets/src/loader.rs:192-234](), [amethyst_assets/src/processor.rs]()

## The Loader Interface

The `Loader` trait defines methods for loading and tracking assets. The main implementation is `DefaultLoader`.

**Loader API Methods**

| Method | Description | Return Value |
|--------|-------------|--------------|
| `load<T>(path)` | Loads an asset from a path | `Handle<T>` |
| `load_asset<T>(uuid)` | Loads an asset by UUID | `Handle<T>` |
| `load_asset_generic(uuid)` | Loads an asset without knowing its type | `GenericHandle` |
| `get_load_status(uuid)` | Gets the loading status of an asset | `LoadStatus` |
| `get_asset<T>(uuid, storage)` | Gets a reference to a loaded asset | `Option<&T>` |
| `load_from_data<A, P, D>(data, progress, storage)` | Loads an asset from data | `Handle<A>` |

Sources: [amethyst_assets/src/loader.rs:30-139](), [amethyst_assets/src/loader.rs:192-234]()

## Asset Processing

Assets often require processing to convert from their raw form to a game-ready format. This is handled by the `AssetProcessorSystem`.

**Asset Processing States**

```mermaid
stateDiagram-v2
    [*] --> Processing
    
    Processing --> KeepProcessing: Not ready yet
    KeepProcessing --> Processing
    
    Processing --> Loaded: Processing complete
    Loaded --> [*]
    
    Processing --> Error: Processing failed
    Error --> [*]
```

Sources: [amethyst_assets/src/asset.rs:30-39](), [amethyst_assets/src/processor.rs]()

## Format and Importers

Amethyst uses a format system to handle different file types. The `Format` trait defines how to convert bytes to asset data.

**Format and Importer System**

```mermaid
flowchart TD
    A["File (.png, .wav, .obj)"] --> B["SimpleImporter<A, T>"]
    B --> C["Format<D>::import_simple"]
    C --> D["Intermediate Data"]
    D --> E["AssetProcessorSystem"]
    E --> F["Final Asset"]
```

Sources: [amethyst_assets/src/asset.rs:52-72](), [amethyst_assets/src/simple_importer.rs:20-80]()

## Reference Counting and Unloading

Assets are reference-counted through handles. When all handles to an asset are dropped, the asset can be unloaded.

**Asset Reference Counting**

```mermaid
flowchart LR
    A["Handle<T>"] -- "Clone" --> B["Handle<T> (copy)"]
    A -- "RefOp::Increase" --> C["DefaultLoader"]
    
    D["Drop Handle<T>"] -- "RefOp::Decrease" --> C
    C -- "Last reference dropped" --> E["Free Asset"]
```

Sources: [amethyst_assets/src/loader.rs:246-266]()

## Registering Asset Types

To use a custom asset type with Amethyst, you must register it using the `register_asset_type!` macro.

```
register_asset_type!(IntermediateType => AssetType; AssetProcessorSystem<AssetType>);
```

This code:
1. Creates a new `AssetType` instance
2. Sets up the necessary `AssetStorage` and `ProcessingQueue`
3. Registers the asset processor system

Sources: [amethyst_assets/src/loader.rs:510-601]()

## Progress Tracking

For loading screens, Amethyst provides a progress tracking system that can monitor multiple assets.

**Progress Tracking Components**

```mermaid
flowchart TD
    A["ProgressCounter"] --> B["add_assets(count)"]
    A --> C["create_tracker()"]
    C --> D["Tracker"]
    D --> E["success()/error()"]
    E --> F["ProgressCounter::finish_asset()"]
    F --> G["Completion::ratio()"]
```

Sources: [amethyst_assets/src/progress.rs]()

## Asset Type Storage System

The `AssetTypeStorage` trait bridges between Amethyst's asset system and the underlying `distill` loader.

**Asset Storage Integration**

```mermaid
flowchart TD
    A["distill::Loader"] --> B["WorldStorages"]
    B --> C["AssetTypeStorage"]
    C --> D1["update_asset()"]
    C --> D2["commit_asset_version()"]
    C --> D3["free()"]
    D1 --> E["AssetStorage<T>"]
    D2 --> E
    D3 --> E
```

Sources: [amethyst_assets/src/loader.rs:298-365](), [amethyst_assets/src/loader.rs:400-483]()

## Implementation Example

Here's a typical implementation for a custom asset type:

1. Define the asset data type with `TypeUuid`
2. Implement the `Asset` trait
3. Optionally implement the `ProcessableAsset` trait
4. Register the asset type with `register_asset_type!`
5. Load and use the asset in your game code

```rust
// Asset loading in game code
let texture_handle = loader.load::<Texture>("textures/player.png");

// In a system or state, access the asset when needed
if let Some(texture) = texture_storage.get(&texture_handle) {
    // Use the texture...
}
```

## Summary

The Amethyst asset loading pipeline provides a robust system for asynchronously loading and processing game assets. By decoupling loading from processing, it enables efficient resource management and improved performance. The handle-based access pattern ensures safe access to assets throughout the game code.

Key advantages of this system include:
- Asynchronous loading to prevent game stuttering
- Type-safe access through the handle system
- Automatic reference counting and cleanup
- Progress tracking for loading screens
- Easy integration with the ECS architecture

Sources: [amethyst_assets/src/lib.rs:1-67]()

---

# Page: GLTF Support

# GLTF Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/prefab/component_registry.rs
- amethyst_gltf/src/bundle.rs
- amethyst_gltf/src/importer/animation.rs
- amethyst_gltf/src/importer/gltf_bytes_converter.rs
- amethyst_gltf/src/importer/images.rs
- amethyst_gltf/src/importer/material.rs
- amethyst_gltf/src/importer/mesh.rs
- amethyst_gltf/src/importer/mod.rs
- amethyst_gltf/src/importer/skin.rs
- amethyst_gltf/src/lib.rs
- amethyst_gltf/src/system.rs
- amethyst_gltf/src/types.rs
- amethyst_rendy/src/mtl.rs
- examples/gltf_scene/main.rs

</details>



This page documents Amethyst's support for loading and processing GLTF (GL Transmission Format) 3D models. The GLTF format is a standard file format for 3D scenes and models using the JSON format, often accompanied by binary files for geometry, animations, and textures. Amethyst provides robust support for importing GLTF assets, including meshes, materials, animations, skins, and scenes with hierarchical structures.

## Overview

Amethyst's GLTF support is implemented in the `amethyst_gltf` crate, which provides importers for both `.gltf` (JSON) and `.glb` (binary) file formats. The system handles the conversion of GLTF data into Amethyst's ECS components, making 3D assets immediately usable in your game.

For general asset management information, see [Asset Management](#4) and [Asset Loading Pipeline](#4.1).

Sources: [amethyst_gltf/src/lib.rs:1-84]()

## Architecture

The GLTF support in Amethyst is structured around several key components:

```mermaid
flowchart TD
    A["File (.gltf/.glb)"] --> B["GltfImporter"]
    B --> |"parse"| C["GLTF Document"]
    C --> D["Node Processing"]
    D --> E1["Meshes"]
    D --> E2["Materials"]
    D --> E3["Textures"]
    D --> E4["Animations"]
    D --> E5["Skins"]
    D --> E6["Cameras"]
    D --> E7["Lights"]
    
    E1 --> F["Prefab Entity Hierarchy"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    E7 --> F
    
    F --> G["World Entity System"]
    
    H["GltfBundle"] --> I1["mesh_handle_loading"]
    H --> I2["material_handle_loading"]
    H --> I3["animation_hierarchy_loading"]
    
    I1 --> G
    I2 --> G
    I3 --> G
```

The GLTF loading process involves:

1. The `GltfImporter` reads and parses a GLTF file
2. The GLTF document structure is traversed node by node
3. Each node's components (meshes, materials, etc.) are processed and converted to Amethyst-compatible assets
4. A prefab entity hierarchy is created mapping to the GLTF scene structure
5. The `GltfBundle` provides systems to finalize the loading process within the game world

Sources: [amethyst_gltf/src/importer/mod.rs:1-181](), [amethyst_gltf/src/bundle.rs:1-30](), [amethyst_gltf/src/system.rs:1-83]()

## Configuration Options

The loading behavior of GLTF files can be configured using the `GltfSceneOptions` struct:

```mermaid
classDiagram
    class GltfSceneOptions {
        +generate_tex_coords: (f32, f32)
        +load_normals: bool
        +load_colors: bool
        +load_texcoords: bool
        +load_tangents: bool
        +load_animations: bool
        +flip_v_coord: bool
        +scene_index: Option~usize~
    }
```

These options provide fine-grained control over the GLTF loading process:

| Option | Default | Description |
|--------|---------|-------------|
| `generate_tex_coords` | `(0.0, 0.0)` | UV coordinates to generate if none exist in the file |
| `load_normals` | `true` | Whether to load vertex normal data |
| `load_colors` | `true` | Whether to load vertex color data |
| `load_texcoords` | `true` | Whether to load texture coordinate data |
| `load_tangents` | `true` | Whether to load vertex tangent data |
| `load_animations` | `true` | Whether to load animation data |
| `flip_v_coord` | `false` | Whether to flip the V coordinate for texture coordinates |
| `scene_index` | `None` | Which scene to load (loads default or first scene if None) |

Sources: [amethyst_gltf/src/lib.rs:55-83]()

## Loading Process

The GLTF import process is handled by the `GltfImporter` class, which implements the `Importer` trait:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Importer as "GltfImporter"
    participant Parser as "GLTF Parser"
    participant World as "ECS World"
    
    App->>Importer: import(source, options)
    Importer->>Parser: convert_bytes(file contents)
    Parser-->>Importer: (document, buffers, images)
    
    Importer->>Importer: Load materials
    loop For each material
        Importer->>Importer: load_material()
    end
    
    Importer->>Importer: Get scene index
    
    loop For each node in scene
        Importer->>Importer: load_node()
        
        alt Node has mesh
            Importer->>Importer: load_mesh()
            Importer->>World: Add mesh entity
        end
        
        alt Node has camera
            Importer->>Importer: load_camera()
            Importer->>World: Add camera component
        end
        
        alt Node has light
            Importer->>Importer: load_light()
            Importer->>World: Add light component
        end
        
        alt Node has skin
            Importer->>Importer: Record skin info
        end
        
        loop For each child node
            Importer->>Importer: load_node() (recursively)
        end
    end
    
    loop For each skin
        Importer->>Importer: load_skin()
        Importer->>World: Add skin components
    end
    
    alt load_animations is true
        Importer->>Importer: load_animations()
        Importer->>World: Add animation components
    end
    
    Importer->>Importer: Create prefab from world
    Importer-->>App: ImporterValue with assets
```

The importer follows these key steps:
1. Parse the GLTF file into a document structure
2. Process all materials first
3. Process the scene nodes recursively, creating entities for meshes, cameras, and lights
4. Process skins to connect joints and meshes
5. Process animations if enabled
6. Create a final prefab entity that represents the entire scene

Sources: [amethyst_gltf/src/importer/mod.rs:71-181](), [amethyst_gltf/src/importer/gltf_bytes_converter.rs:1-15]()

## Node Processing

The core of GLTF loading is the recursive node processing function:

```mermaid
flowchart TD
    A["load_node()"] --> B{"Has transform?"}
    B -->|"Yes"| C["Create transform component"]
    B -->|"No"| D{"Has camera?"}
    C --> D
    
    D -->|"Yes"| E["Add camera component"]
    D -->|"No"| F{"Has light?"}
    E --> F
    
    F -->|"Yes"| G["Add light component"] 
    F -->|"No"| H{"Has mesh?"}
    G --> H
    
    H -->|"Yes"| I["load_mesh()"]
    I --> J["Add MeshHandle component"]
    J --> K["Add MaterialHandle component"]
    K --> L{"Has skin?"}
    H -->|"No"| L
    
    L -->|"Yes"| M["Record mesh for skinning"]
    L -->|"No"| N["Process child nodes"]
    M --> N
    
    N --> O["Compute bounding box"]
    O --> P["Return created entities"]
```

For each node in the GLTF scene, the system:
1. Creates an entity in the ECS world
2. Processes transform data
3. Adds appropriate components (camera, light, mesh, etc.)
4. Records skinning information if present
5. Recursively processes child nodes
6. Computes bounding box information

Sources: [amethyst_gltf/src/importer/mod.rs:187-396]()

## Materials and Textures

GLTF materials are converted to Amethyst's PBR material system:

```mermaid
flowchart LR
    A["GLTF Material"] --> B["load_material()"]
    
    B --> C1["load_albedo()"]
    B --> C2["load_metallic_roughness()"]
    B --> C3["load_emission()"]
    B --> C4["load_normal()"]
    B --> C5["load_occlusion()"]
    B --> C6["load_cavity()"]
    
    C1 --> D["Amethyst Material"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    
    D --> E["Material Component"]
```

Each material in Amethyst consists of several texture maps:

| Texture Map | GLTF Source | Purpose |
|-------------|-------------|---------|
| Albedo | baseColorTexture | Diffuse color |
| Metallic-Roughness | metallicRoughnessTexture | Surface properties |
| Emission | emissiveTexture | Self-illumination |
| Normal | normalTexture | Surface detail |
| Ambient Occlusion | occlusionTexture | Shadowing |
| Cavity | Generated (defaults to white) | Fine surface detail |

The system also handles material transparency modes (opaque, masked, blended) through the `alpha_cutoff` property.

Sources: [amethyst_gltf/src/importer/material.rs:1-423](), [amethyst_rendy/src/mtl.rs:1-187]()

## Meshes and Geometry

GLTF meshes are converted to Amethyst mesh data:

```mermaid
flowchart TD
    A["GLTF Mesh"] --> B["load_mesh()"]
    
    B --> C["For each primitive"]
    
    C --> D1["Process indices"]
    C --> D2["Process positions"]
    C --> D3["Process normals"]
    C --> D4["Process texcoords"]
    C --> D5["Process tangents"]
    C --> D6["Process colors"]
    C --> D7["Process joints"]
    
    D1 --> E["MeshBuilder"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    D7 --> E
    
    E --> F["MeshData Asset"]
    F --> G["MeshHandle Component"]
```

The mesh loading system:
1. Processes each primitive in a GLTF mesh
2. Extracts vertex attributes (positions, normals, UVs, etc.)
3. Calculates missing normals/tangents if needed
4. Creates a `MeshBuilder` with all the data
5. Creates a `MeshData` asset
6. Associates the mesh with an entity through a `MeshHandle`

Sources: [amethyst_gltf/src/importer/mesh.rs:1-259](), [amethyst_gltf/src/types.rs:1-190]()

## Animation System

GLTF animations are integrated with Amethyst's animation system:

```mermaid
flowchart TD
    A["GLTF Animations"] --> B["load_animations()"]
    
    B --> C["Create animation hierarchy entity"]
    
    C --> D["For each node"]
    D --> E["Add NodeEntityIdentifier"]
    
    B --> F["For each animation"]
    F --> G["load_samplers()"]
    
    G --> H["For each channel"]
    H --> I["load_channel()"]
    
    I --> J1["Translation sampler"]
    I --> J2["Rotation sampler"]
    I --> J3["Scale sampler"]
    
    J1 --> K["Animation sampler assets"]
    J2 --> K
    J3 --> K
    
    K --> L["Animation asset"]
    L --> M["AnimationSet component"]
    
    M --> N["animation_hierarchy_loading system"]
    N --> O["AnimationHierarchy component"]
```

The animation loading process:
1. Creates a special entity for animation hierarchy
2. Marks all related node entities with identifiers
3. Processes each animation in the GLTF file
4. Extracts animation channels (translation, rotation, scale)
5. Creates animation sampler assets with keyframes
6. Builds an animation component structure
7. A system later creates `AnimationHierarchy` components to link everything

Sources: [amethyst_gltf/src/importer/animation.rs:1-247](), [amethyst_gltf/src/system.rs:53-82]()

## Skinning System

GLTF skinning (for character animation) is handled through a dedicated skinning process:

```mermaid
flowchart TD
    A["GLTF Skin"] --> B["load_skin()"]
    
    B --> C["Get joint entities"]
    B --> D["Get inverse bind matrices"]
    
    C --> E["For each joint"]
    E --> F["Add Joint component"]
    
    D --> G["Create JointTransforms"]
    G --> H["For each mesh entity"]
    H --> I["Add JointTransforms component"]
    
    B --> J["Create Skin component"]
    J --> K["Add to skin entity"]
```

The skinning system:
1. Maps GLTF joints to entities in the world
2. Loads inverse bind matrices from the GLTF file
3. Creates `Joint` components for joint entities
4. Creates `JointTransforms` components for mesh entities
5. Creates a `Skin` component to tie everything together

Sources: [amethyst_gltf/src/importer/skin.rs:1-93]()

## Integration with Amethyst ECS

After importing, GLTF-specific components need to be converted to standard Amethyst components. This is handled by three systems in the `GltfBundle`:

```mermaid
flowchart TD
    A["GltfBundle"] --> B1["mesh_handle_loading"]
    A --> B2["material_handle_loading"]
    A --> B3["animation_hierarchy_loading"]
    
    B1 --> C1["Query entities with MeshHandle"]
    C1 --> D1["Replace with Handle<Mesh>"]
    
    B2 --> C2["Query entities with MaterialHandle"]
    C2 --> D2["Replace with Handle<Material>"]
    
    B3 --> C3["Query entities with UniqueAnimationHierarchyId"]
    C3 --> D3["Create AnimationHierarchy<Transform>"]
```

These systems:
1. Convert temporary handle components to proper asset handles
2. Set up animation hierarchies
3. Prepare the loaded GLTF data for use in the game

Sources: [amethyst_gltf/src/bundle.rs:1-30](), [amethyst_gltf/src/system.rs:1-83]()

## Usage Example

Here's how to use GLTF models in an Amethyst application:

```mermaid
flowchart LR
    A["Create Application"] --> B["Add GltfBundle"]
    B --> C["Add AnimationBundle"]
    C --> D["Load GLTF asset"]
    D --> E["Access animations"]
    E --> F["Play animations"]
```

A basic implementation involves:
1. Including the `GltfBundle` in your dispatcher
2. Adding the `AnimationBundle` for animation support
3. Loading GLTF assets through the asset system
4. Working with the resulting entities

Sources: [examples/gltf_scene/main.rs:1-102]()

## Registering Component Types

For the prefab system to work with GLTF components, they need to be registered:

```mermaid
flowchart TD
    A["register_component_type!"] --> B1["Joint"]
    A --> B2["MeshHandle"]
    A --> B3["MaterialHandle"]
    A --> B4["GltfNodeExtent"]
    A --> B5["UniqueAnimationHierarchyId"]
    A --> B6["NodeEntityIdentifier"]
    
    B1 --> C["ComponentRegistry"]
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    B6 --> C
    
    C --> D["Prefab loading system"]
```

The registration system allows the prefab loader to understand how to create and manage GLTF-related components.

Sources: [amethyst_gltf/src/lib.rs:51-53](), [amethyst_gltf/src/types.rs:49-116](), [amethyst_assets/src/prefab/component_registry.rs:1-136]()

## Key Components and Data Structures

Here's a summary of the main components used in GLTF support:

| Component | Purpose |
|-----------|---------|
| `MeshHandle` | Temporary handle for mesh assets |
| `MaterialHandle` | Temporary handle for material assets |
| `GltfNodeExtent` | Stores bounding box information |
| `UniqueAnimationHierarchyId` | Identifies animation hierarchy entities |
| `NodeEntityIdentifier` | Links nodes to their animation identifiers |
| `Joint` | Component for skeletal animation joints |
| `Skin` | Component that defines a skeletal rig |
| `JointTransforms` | Stores transform matrices for skinning |
| `AnimationHierarchy` | Maps animation indices to entities |
| `AnimationSet` | Stores available animations |

Sources: [amethyst_gltf/src/types.rs:1-190](), [amethyst_gltf/src/importer/animation.rs:25-41]()

## Limitations and Considerations

- External textures referenced by URI are not currently supported ([amethyst_gltf/src/importer/images.rs:55-58]())
- Morph target animations are not implemented ([amethyst_gltf/src/importer/animation.rs:231]())
- The system uses temporary handle components which are replaced by proper handles during loading

For advanced animation control and usage, refer to the [Animation](#7) section of the documentation.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_ui/src/action_components.rs
- amethyst_ui/src/bundle.rs
- amethyst_ui/src/button/actions.rs
- amethyst_ui/src/button/builder.rs
- amethyst_ui/src/button/mod.rs
- amethyst_ui/src/button/retrigger.rs
- amethyst_ui/src/image.rs
- amethyst_ui/src/label.rs
- amethyst_ui/src/layout.rs
- amethyst_ui/src/lib.rs
- amethyst_ui/src/pass.rs
- amethyst_ui/src/text.rs
- amethyst_ui/src/transform.rs
- examples/ui/main.rs

</details>



This page documents the user interface system of the Amethyst engine, which provides components and systems for creating in-game user interfaces. The UI system enables developers to create, position, and interact with UI elements such as buttons, labels, and text fields. For information about input handling, see [Input and Controls](#6).

## Core Architecture

The UI system in Amethyst follows a component-based design that integrates with the Entity Component System (ECS). UI elements are composed of entities with various UI-specific components that determine their appearance, position, and behavior.

```mermaid
graph TD
    A["UiBundle"] --> B["UI Components"]
    A --> C["UI Systems"]
    
    B --> D["UiTransform"]
    B --> E["UiText"]
    B --> F["UiImage"]
    B --> G["Interactable"]
    
    C --> I["UiTransformSystem"]
    C --> J["UiMouseSystem"]
    C --> K["UiButtonSystem"]
    C --> L["TextEditingSystem"]
    
    M["RenderUi"] --> N["DrawUi"]
    
    O["UI Events"] --> P["EventChannel<UiEvent>"]
    P --> J
    P --> K
```

Sources:
- [amethyst_ui/src/lib.rs:1-71]()
- [amethyst_ui/src/bundle.rs:1-162]()
- [amethyst_ui/src/pass.rs:50-95]()

## UI Components

### UiTransform

The `UiTransform` component is the foundation of UI element positioning and sizing. It defines where and how a UI element appears on the screen.

```mermaid
classDiagram
    class UiTransform {
        +String id
        +Anchor anchor
        +Anchor pivot
        +Stretch stretch
        +float local_x
        +float local_y
        +float local_z
        +float width
        +float height
        +float pixel_x
        +float pixel_y
        +float global_z
        +float pixel_width
        +float pixel_height
        +ScaleMode scale_mode
        +bool opaque
        +bool transparent_target
        +position_inside()
    }
```

Key features of UiTransform:
- **Positioning**: Local coordinates (local_x, local_y) and global coordinates (pixel_x, pixel_y)
- **Sizing**: Width and height in pixels or percentage
- **Layering**: Z-order for determining which elements appear on top
- **Anchoring**: Positioning relative to parent or screen edges

Sources:
- [amethyst_ui/src/transform.rs:27-188]()
- [amethyst_ui/src/layout.rs:18-27]()

### UiText

The `UiText` component enables text rendering in the UI system.

```mermaid
classDiagram
    class UiText {
        +String text
        +float font_size
        +Array[4] color
        +Option~Handle~FontAsset~~ font
        +bool password
        +LineMode line_mode
        +Anchor align
        +Vector~CachedGlyph~ cached_glyphs
    }
    
    class LineMode {
        Single
        Wrap
    }
    
    UiText --> LineMode
```

Sources:
- [amethyst_ui/src/text.rs:33-101]()

### UiImage

The `UiImage` component is used to display images in the UI.

```mermaid
classDiagram
    class UiImage {
        <<enumeration>>
        Texture(Handle~Texture~)
        PartialTexture
        Sprite(SpriteRender)
        NineSlice
        SolidColor([f32;4])
    }
```

Sources:
- [amethyst_ui/src/image.rs:5-70]()

## UI Layout System

The UI layout system calculates the position and size of UI elements based on their parent-child relationships, anchors, and stretching behavior.

### Anchors and Pivots

Anchors define where a UI element is positioned relative to its parent, while pivots define the reference point on the element itself.

```mermaid
graph TD
    A["Anchor"] --> TL["TopLeft"]
    A --> TM["TopMiddle"]
    A --> TR["TopRight"]
    A --> ML["MiddleLeft"]
    A --> M["Middle (default)"]
    A --> MR["MiddleRight"]
    A --> BL["BottomLeft"]
    A --> BM["BottomMiddle"]
    A --> BR["BottomRight"]
```

Sources:
- [amethyst_ui/src/layout.rs:28-93]()

### Stretching

The `Stretch` enum controls how UI elements resize to fill their parent container.

```mermaid
graph TD
    S["Stretch"] --> NS["NoStretch (default)"]
    S --> X["X (horizontal stretch)"]
    S --> Y["Y (vertical stretch)"]
    S --> XY["XY (both directions)"]
```

Sources:
- [amethyst_ui/src/layout.rs:95-121]()

### UiTransformSystem

The `UiTransformSystem` is responsible for calculating the global positions and sizes of UI elements based on their local transformations, parent-child relationships, and screen dimensions.

```mermaid
flowchart TD
    A["Screen dimensions change<br>or UiTransform modified"] --> B["UiTransformSystem"]
    B --> C["Process root elements"]
    B --> D["Process elements with parents"]
    C --> E["Calculate global position<br>based on screen size"]
    D --> F["Calculate global position<br>based on parent"]
    F --> G["Apply stretching if needed"]
    E --> H["Final global positions<br>and sizes"]
    G --> H
```

Sources:
- [amethyst_ui/src/layout.rs:125-339]()
- [amethyst_ui/src/layout.rs:341-398]()

## UI Interaction

The UI system includes components and systems for handling user interactions with UI elements.

### UI Events

UI interaction is event-based, with events being generated when users interact with UI elements.

```mermaid
flowchart TD
    A["Input Events<br>(mouse, keyboard)"] --> B["UiMouseSystem"]
    B --> C["EventChannel<UiEvent>"]
    C --> D["UiEventType"]
    D --> E["ClickStart"]
    D --> F["ClickStop"]
    D --> G["HoverStart"]
    D --> H["HoverStop"]
```

Sources:
- [amethyst_ui/src/bundle.rs:99-102]()
- [examples/ui/main.rs:75-81]()

### Text Editing

The UI system supports text editing for creating input fields.

```mermaid
classDiagram
    class TextEditing {
        +isize cursor_position
        +usize max_length
        +isize highlight_vector
        +Array[4] selected_text_color
        +Array[4] selected_background_color
        +bool use_block_cursor
        +float cursor_blink_timer
    }
    
    class TextEditingMouseSystem {
        +process_input_events()
        +update_cursor_position()
        +handle_text_selection()
    }
    
    TextEditingMouseSystem --> TextEditing
```

Sources:
- [amethyst_ui/src/text.rs:104-148]()
- [amethyst_ui/src/text.rs:152-286]()

## UI Widgets

Amethyst provides several built-in UI widgets that can be easily created and customized.

### UiButton

Buttons are interactive UI elements that respond to user clicks.

```mermaid
classDiagram
    class UiButton {
        +Entity text_entity
        +Entity image_entity
    }
    
    class UiButtonBuilder {
        +with_text()
        +with_position()
        +with_size()
        +with_anchor()
        +with_image()
        +with_hover_image()
        +with_press_image()
        +build_from_world()
    }
    
    UiButtonBuilder ..> UiButton : creates
```

Sources:
- [amethyst_ui/src/button/mod.rs:25-41]()
- [amethyst_ui/src/button/builder.rs:32-449]()

### UiLabel

Labels are non-interactive UI elements that display text.

```mermaid
classDiagram
    class UiLabel {
        +Entity text_entity
    }
    
    class UiLabelBuilder {
        +with_text()
        +with_position()
        +with_size()
        +with_anchor()
        +with_font()
        +build_from_world_and_resources()
    }
    
    UiLabelBuilder ..> UiLabel : creates
```

Sources:
- [amethyst_ui/src/label.rs:26-36]()
- [amethyst_ui/src/label.rs:46-263]()

## UI Rendering

UI rendering is handled by the `RenderUi` plugin and `DrawUi` render group.

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["RenderUi plugin"]
    B --> C["DrawUi render group"]
    C --> D["Prepare UI elements"]
    D --> E["Sort by Z-order"]
    E --> F["Create vertex/uniform data"]
    F --> G["Batch render commands"]
    G --> H["Draw UI elements"]
```

The rendering process:
1. The `RenderUi` plugin registers the `DrawUi` render group
2. UI elements are collected and sorted by Z-order
3. Vertex and uniform data are prepared
4. UI elements are rendered as textured quads

Sources:
- [amethyst_ui/src/pass.rs:50-95]()
- [amethyst_ui/src/pass.rs:138-492]()
- [amethyst_ui/src/pass.rs:494-540]()

## Usage Examples

### Creating a Button

Here's an example of creating a UI button:

```mermaid
flowchart LR
    A["UiButtonBuilder"] --> B["Set properties<br>(position, size, text)"]
    B --> C["Add interaction<br>(hover/click effects)"]
    C --> D["build_from_world()"]
    D --> E["UiButton Entity"]
```

Example usage from the example file:

```
let (button_id, _) = UiButtonBuilder::<(), u32>::new("Button Text")
    .with_font_size(32.0)
    .with_position(0.0, -256.0)
    .with_size(384.0, 64.0)
    .with_anchor(Anchor::TopMiddle)
    .with_image(UiImage::SolidColor([0.8, 0.6, 0.3, 1.0]))
    .with_hover_image(UiImage::SolidColor([0.1, 0.1, 0.1, 0.5]))
    .build_from_world(&world);
```

Sources:
- [examples/ui/main.rs:44-53]()
- [amethyst_ui/src/button/builder.rs:98-257]()

### Loading UI from a File

UI can also be loaded from a RON (Rusty Object Notation) file:

```
world.exec(|mut creator: UiCreator<'_>| {
    creator.create("ui/example.ron", ());
});
```

Sources:
- [examples/ui/main.rs:61-63]()

### Handling UI Events

UI events can be handled through the `StateEvent::Ui` event or by creating a custom system:

```mermaid
flowchart LR
    A["EventChannel<UiEvent>"] --> B["UiEventHandlerSystem"]
    B --> C["Process events<br>(clicks, hovers)"]
    C --> D["Update game state"]
```

Sources:
- [examples/ui/main.rs:169-189]()

## Integration with ECS

The UI system integrates with Amethyst's ECS through the `UiBundle`, which registers all necessary UI components and systems.

```mermaid
flowchart TD
    A["GameData Builder"] --> B["add_bundle(UiBundle::new())"]
    B --> C["Register UI Components"]
    B --> D["Register UI Systems"]
    D --> E["UiTransformSystem"]
    D --> F["UiMouseSystem"]
    D --> G["UiButtonSystem"]
    D --> H["TextEditingSystem"]
    D --> I["Other UI Systems"]
```

Sources:
- [examples/ui/main.rs:147]()
- [amethyst_ui/src/bundle.rs:42-122]()

In the example, the UI systems are added to the game data:

```
.add_bundle(UiBundle::new())?
```

To render UI elements, the `RenderUi` plugin is added to the rendering bundle:

```
.with_plugin(RenderUi::default())
```

Sources:
- [examples/ui/main.rs:147-158]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_ui/src/action_components.rs
- amethyst_ui/src/bundle.rs
- amethyst_ui/src/button/actions.rs
- amethyst_ui/src/button/builder.rs
- amethyst_ui/src/button/mod.rs
- amethyst_ui/src/button/retrigger.rs
- amethyst_ui/src/image.rs
- amethyst_ui/src/label.rs
- amethyst_ui/src/layout.rs
- amethyst_ui/src/lib.rs
- amethyst_ui/src/pass.rs
- amethyst_ui/src/text.rs
- amethyst_ui/src/transform.rs
- examples/ui/main.rs

</details>



This page documents the UI component system in Amethyst, which provides the building blocks for creating in-game user interfaces. These components work together to define the appearance and behavior of UI elements. For information about how these components are laid out and rendered on screen, see [UI Layout and Rendering](#5.2).

## Overview

Amethyst's UI system is built on top of its Entity Component System (ECS) architecture. UI elements are entities with various UI-related components attached to them. The system is designed to be flexible, allowing for the creation of both simple and complex user interfaces.

### UI Component Architecture

```mermaid
graph TD
    UIEntity["UI Entity"] --> UiTransform["UiTransform (position/size)"]
    UIEntity --> UiImage["UiImage (optional)"]
    UIEntity --> UiText["UiText (optional)"]
    UIEntity --> Interactable["Interactable (optional)"]
    UIEntity --> Selectable["Selectable (optional)"]
    
    HighLevelWidgets["Higher-level Widgets"] --> UiButton["UiButton"]
    HighLevelWidgets --> UiLabel["UiLabel"]
    
    UiButton --> ButtonImageEntity["Image Entity"]
    UiButton --> ButtonTextEntity["Text Entity"]
    ButtonImageEntity --> ButtonUiTransform["UiTransform"]
    ButtonImageEntity --> ButtonUiImage["UiImage"]
    ButtonImageEntity --> ButtonInteractable["Interactable"]
    ButtonTextEntity --> TextUiTransform["UiTransform"]
    ButtonTextEntity --> TextComponent["UiText"]
```

Sources: [amethyst_ui/src/lib.rs:1-71](), [amethyst_ui/src/transform.rs:12-198](), [amethyst_ui/src/button/mod.rs:25-41]()

## Core UI Components

### UiTransform

The `UiTransform` component is fundamental to all UI elements. It handles positioning, sizing, and layout information.

```mermaid
graph TD
    UiTransform --> IdentityProps["Identity"]
    IdentityProps --> ID["id: String"]
    
    UiTransform --> PositioningProps["Positioning"]
    PositioningProps --> Anchor["anchor: Anchor"]
    PositioningProps --> Pivot["pivot: Anchor"]
    PositioningProps --> LocalCoords["local_x, local_y, local_z: f32"]
    
    UiTransform --> SizingProps["Sizing"]
    SizingProps --> Dimensions["width, height: f32"]
    SizingProps --> StretchOpt["stretch: Stretch"]
    SizingProps --> ScaleMode["scale_mode: ScaleMode"]
    
    UiTransform --> RenderProps["Rendering Properties"]
    RenderProps --> Opaque["opaque: bool"]
    RenderProps --> TransparentTarget["transparent_target: bool"]
    
    UiTransform --> ComputedValues["Computed Values (filled by system)"]
    ComputedValues --> PixelValues["pixel_x, pixel_y, pixel_width, pixel_height: f32"]
    ComputedValues --> GlobalZ["global_z: f32"]
```

Key features:
- **Position**: Local coordinates (local_x, local_y, local_z)
- **Size**: Width and height
- **Anchoring**: Controls positioning relative to parent
- **Pivoting**: Changes the reference point on the element
- **Stretching**: Controls how the element resizes
- **Event handling**: Controls if events pass through (opaque)

Sources: [amethyst_ui/src/transform.rs:30-198](), [amethyst_ui/src/layout.rs:126-339]()

### UiImage

The `UiImage` component displays visual elements like backgrounds, icons, and buttons.

```mermaid
graph TD
    UiImage --> TextureType["Texture(Handle<Texture>)"]
    UiImage --> PartialTextureType["PartialTexture{tex, left, right, bottom, top}"]
    UiImage --> SpriteType["Sprite(SpriteRender)"]
    UiImage --> NineSliceType["NineSlice{tex, dimensions, slices...}"]
    UiImage --> SolidColorType["SolidColor([f32; 4])"]
```

Supported image types:
- **Texture**: A complete texture
- **PartialTexture**: A cropped region of a texture
- **Sprite**: An image from a sprite sheet
- **NineSlice**: A texture divided into nine regions for scalable UI elements
- **SolidColor**: A solid color rectangle

Sources: [amethyst_ui/src/image.rs:4-70](), [amethyst_ui/src/pass.rs:546-713]()

### UiText

The `UiText` component renders text within UI elements.

```mermaid
graph TD
    UiText --> Content["text: String"]
    UiText --> Appearance
    Appearance --> FontSize["font_size: f32"]
    Appearance --> Color["color: [f32; 4]"]
    Appearance --> Font["font: Option<Handle<FontAsset>>"]
    UiText --> Behavior
    Behavior --> Password["password: bool"]
    Behavior --> LineMode["line_mode: LineMode"]
    Behavior --> Align["align: Anchor"]
```

Key features:
- **Text content**: String to display
- **Font properties**: Size, color, and font asset
- **Text handling**: Line wrapping, alignment, password masking
- **Text editing**: Can be made editable with `TextEditing` component

Sources: [amethyst_ui/src/text.rs:34-102]()

### TextEditing

The `TextEditing` component makes text elements editable:

```mermaid
graph TD
    TextEditing --> CursorProps["Cursor Properties"]
    CursorProps --> CursorPosition["cursor_position: isize"]
    CursorProps --> UseBlockCursor["use_block_cursor: bool"]
    CursorProps --> CursorBlinkTimer["cursor_blink_timer: f32"]
    
    TextEditing --> EditingProps["Editing Properties"]
    EditingProps --> MaxLength["max_length: usize"]
    EditingProps --> HighlightVector["highlight_vector: isize"]
    
    TextEditing --> VisualProps["Visual Properties"]
    VisualProps --> SelectedTextColor["selected_text_color: [f32; 4]"]
    VisualProps --> SelectedBackgroundColor["selected_background_color: [f32; 4]"]
```

Sources: [amethyst_ui/src/text.rs:104-148]()

## UI Widgets

Amethyst provides higher-level UI widgets that combine multiple components into functional units.

### UiButton

A `UiButton` represents a clickable button with text. It's composed of two entities: a background image entity and a text entity.

```mermaid
graph TD
    UiButton["UiButton"] --> ImageEntity["Image Entity"]
    UiButton --> TextEntity["Text Entity"]
    
    ImageEntity --> ImageTransform["UiTransform"]
    ImageEntity --> ButtonImage["UiImage"]
    ImageEntity --> ButtonInteractable["Interactable"]
    ImageEntity --> OptionalComponents["Optional Components"]
    OptionalComponents --> ActionRetrigger["UiButtonActionRetrigger"]
    OptionalComponents --> SoundRetrigger["UiSoundRetrigger"]
    OptionalComponents --> Parent["Parent"]
    
    TextEntity --> TextTransform["UiTransform"]
    TextEntity --> TextComponent["UiText"]
    TextEntity --> TextParent["Parent (points to ImageEntity)"]
```

The button system supports multiple types of feedback:
- Visual changes (image and text color) on hover/press
- Sound effects on hover/press/release
- Custom action handling

Sources: [amethyst_ui/src/button/mod.rs:25-41](), [amethyst_ui/src/button/builder.rs:32-98](), [amethyst_ui/src/button/retrigger.rs:12-34]()

### UiLabel

A `UiLabel` is a simpler widget that displays non-interactive text.

```mermaid
graph TD
    UiLabel["UiLabel"] --> TextEntity["Text Entity"]
    TextEntity --> LabelTransform["UiTransform"]
    TextEntity --> LabelText["UiText"]
    TextEntity --> OptionalComponents["Optional Components"]
    OptionalComponents --> Selectable["Selectable"]
    OptionalComponents --> Parent["Parent"]
```

Sources: [amethyst_ui/src/label.rs:26-35](), [amethyst_ui/src/label.rs:45-262]()

## Layout System

Amethyst's UI layout system uses anchors, pivots, and stretching to position and size elements.

### Anchors and Pivots

```mermaid
graph TD
    AnchorValues["Anchor Values"] --> TopLeft["TopLeft (-0.5, 0.5)"]
    AnchorValues --> TopMiddle["TopMiddle (0.0, 0.5)"]
    AnchorValues --> TopRight["TopRight (0.5, 0.5)"]
    AnchorValues --> MiddleLeft["MiddleLeft (-0.5, 0.0)"]
    AnchorValues --> Middle["Middle (0.0, 0.0)"]
    AnchorValues --> MiddleRight["MiddleRight (0.5, 0.0)"]
    AnchorValues --> BottomLeft["BottomLeft (-0.5, -0.5)"]
    AnchorValues --> BottomMiddle["BottomMiddle (0.0, -0.5)"]
    AnchorValues --> BottomRight["BottomRight (0.5, -0.5)"]
    
    AnchorUses["Anchor & Pivot Uses"] --> TransformAnchor["UiTransform.anchor: position relative to parent"]
    AnchorUses --> TransformPivot["UiTransform.pivot: position relative to self"]
    AnchorUses --> TextAlign["UiText.align: text alignment"]
```

Sources: [amethyst_ui/src/layout.rs:19-93]()

### Stretch Modes

The `Stretch` property allows UI elements to resize based on their parent:

| Stretch Mode | Description |
|--------------|-------------|
| NoStretch    | Element has fixed size |
| X            | Element stretches horizontally with margin |
| Y            | Element stretches vertically with margin |
| XY           | Element stretches in both directions, optionally preserving aspect ratio |

Sources: [amethyst_ui/src/layout.rs:95-121](), [amethyst_ui/src/transform.rs:113-168]()

## Creating UI Components

Amethyst provides builder patterns for creating common UI elements.

### Using UiButtonBuilder

The `UiButtonBuilder` creates a complete button with background and text:

```rust
let (button_id, button) = UiButtonBuilder::<(), u32>::new("Click Me")
    .with_font_size(32.0)
    .with_position(0.0, -100.0)
    .with_size(200.0, 50.0)
    .with_anchor(Anchor::Middle)
    .with_image(UiImage::SolidColor([0.8, 0.6, 0.3, 1.0]))
    .with_hover_image(UiImage::SolidColor([0.9, 0.7, 0.4, 1.0]))
    .build_from_world(&world);
```

Sources: [amethyst_ui/src/button/builder.rs:98-257](), [examples/ui/main.rs:44-53]()

### Using UiLabelBuilder

Similarly, the `UiLabelBuilder` creates text label elements:

```rust
let (label_id, label) = UiLabelBuilder::<(), u32>::new("Status Text")
    .with_font_size(24.0)
    .with_position(0.0, 50.0)
    .with_anchor(Anchor::TopMiddle)
    .with_text_color([1.0, 1.0, 1.0, 1.0])
    .build_from_world_and_resources(&mut world, &mut resources);
```

Sources: [amethyst_ui/src/label.rs:93-262]()

## UI Event Handling

Amethyst provides a robust system for handling UI events and interactions:

```mermaid
flowchart TD
    WindowEvents["Window Events"] --> UiMouseSystem
    UiMouseSystem --> UiEventChannel["UiEvent Channel"]
    UiEventChannel --> UiButtonSystem
    UiEventChannel --> EventListeners["Other Event Listeners"]
    EventListeners --> SelectionMouseSystem
    EventListeners --> TextEditingMouseSystem
    EventListeners --> DragWidgetSystem
    
    UiButtonSystem --> ActionRetriggers["Button Action Retriggers"]
    UiButtonSystem --> SoundTriggers["Sound Triggers"]
    
    ActionRetriggers --> VisualChanges["Visual Changes (Image/Text Color)"]
    SoundTriggers --> AudioPlayback["Audio Playback"]
```

Event types include:
- ClickStart/ClickStop
- HoverStart/HoverStop
- DragStart/DragStop

Sources: [amethyst_ui/src/bundle.rs:32-116](), [examples/ui/main.rs:169-189]()

## Adding UI To Your Game

To use the UI system in your Amethyst game, you need to:

1. Add the `UiBundle` to your game data:
```rust
let game_data = DispatcherBuilder::default()
    // Other bundles...
    .add_bundle(UiBundle::<u32>::default())?
    // For audio support in UI
    .add_bundle(AudioUiBundle::default())?
    .add_bundle(RenderingBundle::new()
        // Other rendering plugins...
        .with_plugin(RenderUi::default())
    )?;
```

2. Create UI elements using builders or direct component attachment
3. Update UI elements in your game state or systems

Sources: [amethyst_ui/src/bundle.rs:38-162](), [examples/ui/main.rs:143-159]()

## Conclusion

Amethyst's UI component system provides a flexible foundation for creating in-game interfaces. By combining core components like `UiTransform`, `UiImage`, and `UiText`, you can build a wide variety of UI elements. The higher-level widgets like `UiButton` and `UiLabel` offer convenient shortcuts for common UI patterns.

For more advanced UI scenarios, the system's event handling, layout, and rendering capabilities can be extended and customized to meet specific game requirements.

---

# Page: UI Layout and Rendering

# UI Layout and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_ui/src/action_components.rs
- amethyst_ui/src/bundle.rs
- amethyst_ui/src/button/actions.rs
- amethyst_ui/src/button/builder.rs
- amethyst_ui/src/button/mod.rs
- amethyst_ui/src/button/retrigger.rs
- amethyst_ui/src/image.rs
- amethyst_ui/src/label.rs
- amethyst_ui/src/layout.rs
- amethyst_ui/src/lib.rs
- amethyst_ui/src/pass.rs
- amethyst_ui/src/text.rs
- amethyst_ui/src/transform.rs
- examples/ui/main.rs

</details>



This page details how UI elements are positioned, sized, and rendered in the Amethyst engine. It covers the core UI transformation system, layout mechanisms, and the rendering pipeline that brings UI elements to the screen. For information about the UI components themselves, see [UI Components](#5.1).

## UI Layout Overview

Amethyst's UI system uses a flexible layout mechanism that allows precise positioning and sizing of UI elements. The layout system supports anchoring, pivoting, stretching, and parent-child relationships.

```mermaid
graph TD
    A["UI Entity"] --> B["UiTransform"]
    B --> C["Positioning"]
    C --> C1["Local (x,y,z)"]
    C --> C2["Global (pixel_x, pixel_y, global_z)"]
    
    B --> D["Sizing"]
    D --> D1["Logical (width, height)"]
    D --> D2["Pixel (pixel_width, pixel_height)"]
    
    B --> E["Layout Properties"]
    E --> E1["anchor"]
    E --> E2["pivot"]
    E --> E3["scale_mode"]
    E --> E4["stretch"]
    
    F["Parent Entity"] --> |"Parent"| A
    A --> |"Children"| G["Child Entities"]
    
    H["ScreenDimensions"] --> |"Used for root entities"| B
```

Sources: [amethyst_ui/src/transform.rs:30-199](), [amethyst_ui/src/layout.rs:15-93]()

### UiTransform Component

The `UiTransform` component is the foundation of the UI layout system. It defines how a UI element is positioned and sized on the screen. Each UI entity must have a `UiTransform` component to be visible.

Key properties of `UiTransform` include:

| Property | Description |
|----------|-------------|
| `id` | A string identifier for the transform |
| `anchor` | Where the element sits relative to its parent |
| `pivot` | Where the element sits relative to itself |
| `local_x, local_y, local_z` | Position coordinates relative to parent |
| `width, height` | Logical dimensions of the element |
| `pixel_x, pixel_y, global_z` | Global position calculated by UiTransformSystem |
| `pixel_width, pixel_height` | Dimensions in pixels calculated by UiTransformSystem |
| `scale_mode` | Whether position and size are in pixels or percentages |
| `stretch` | How the element should fill available space |
| `opaque` | Whether this element blocks UI events from passing through |

Sources: [amethyst_ui/src/transform.rs:30-199]()

### Anchoring System

The `Anchor` enum determines where a UI element is positioned relative to its parent (or the screen if it has no parent).

```mermaid
flowchart TD
    subgraph "Anchor Positions"
        direction TB
        TL["TopLeft"] --- TM["TopMiddle"] --- TR["TopRight"]
        TL --- ML["MiddleLeft"] --- BL["BottomLeft"]
        TR --- MR["MiddleRight"] --- BR["BottomRight"]
        TM --- M["Middle"] --- BM["BottomMiddle"]
        ML --- M --- MR
        BL --- BM --- BR
    end
```

Each anchor point corresponds to a normalized offset in the range [-0.5, 0.5] that determines how the element is positioned relative to its parent's center.

Sources: [amethyst_ui/src/layout.rs:31-53](), [amethyst_ui/src/layout.rs:55-93]()

### Scale Modes and Stretching

The UI system supports two scale modes:

1. **Pixel Mode** (`ScaleMode::Pixel`): Positions and sizes are specified in absolute pixel values
2. **Percent Mode** (`ScaleMode::Percent`): Positions and sizes are relative to the parent's dimensions

The `Stretch` enum allows UI elements to automatically resize to fill their parent container:

| Stretch Type | Description |
|--------------|-------------|
| `NoStretch` | Element maintains its defined size |
| `X { x_margin }` | Element stretches horizontally with specified margins |
| `Y { y_margin }` | Element stretches vertically with specified margins |
| `XY { x_margin, y_margin, keep_aspect_ratio }` | Element stretches in both directions |

Sources: [amethyst_ui/src/layout.rs:18-29](), [amethyst_ui/src/layout.rs:96-121]()

## UI Transform System

The `UiTransformSystem` is responsible for calculating the global positions and sizes of all UI elements based on their transforms, parent-child relationships, and the screen dimensions.

```mermaid
flowchart TD
    A["UiTransformSystem"] --> B["Process root elements"]
    A --> C["Process child elements"]
    
    B --> D["Calculate pixel_x, pixel_y from anchors"]
    B --> E["Calculate pixel_width, pixel_height from stretching"]
    B --> F["Apply pivot offsets"]
    
    C --> G["Calculate position relative to parent"]
    C --> H["Apply stretching based on parent size"]
    C --> I["Convert from logical to pixel coordinates"]
    C --> J["Apply pivot offsets"]
    
    K["ScreenDimensions"] --> B
    L["Parent UiTransforms"] --> C
```

The system uses a two-phase approach:
1. Process root UI elements (those without parents) based on screen dimensions
2. Process child UI elements relative to their parents' transforms

This ensures that changes propagate correctly through the UI hierarchy.

Sources: [amethyst_ui/src/layout.rs:127-339](), [amethyst_ui/src/layout.rs:341-398]()

### Transform Calculation

For UI elements without parents, the global position is calculated from the screen center, adjusted by the anchor offset:

```
pixel_x = screen_width / 2.0 + screen_width * anchor_norm_offset.0
pixel_y = screen_height / 2.0 + screen_height * anchor_norm_offset.1
```

For children, the position is calculated relative to the parent:

```
pixel_x = parent_pixel_x + parent_pixel_width * anchor_norm_offset.0 + local_x
pixel_y = parent_pixel_y + parent_pixel_height * anchor_norm_offset.1 + local_y
```

In both cases, pivot offsets are applied to adjust the final position.

Sources: [amethyst_ui/src/layout.rs:341-398](), [amethyst_ui/src/layout.rs:252-324]()

## UI Rendering Pipeline

The UI rendering system in Amethyst uses a specialized render plugin and draw pass to efficiently render UI elements to the screen.

```mermaid
flowchart TD
    A["RenderUi Plugin"] --> B["DrawUiDesc"]
    B --> C["DrawUi Render Group"]
    
    C --> D["prepare()"]
    D --> E["Sort elements by z-order"]
    D --> F["Process UiImage elements"]
    D --> G["Process UiText/UiGlyphs"]
    D --> H["Batch UI elements"]
    
    C --> I["draw_inline()"]
    I --> J["Bind graphics pipeline"]
    I --> K["Bind textures"]
    I --> L["Draw batched UI elements"]
    
    M["UiArgs"] --> D
    N["UiViewArgs"] --> I
```

Sources: [amethyst_ui/src/pass.rs:50-95](), [amethyst_ui/src/pass.rs:139-202](), [amethyst_ui/src/pass.rs:204-492]()

### RenderUi Plugin

The `RenderUi` plugin integrates the UI rendering system with Amethyst's rendering framework. When added to a `RenderingBundle`, it:

1. Registers the `UiGlyphsResource` for text rendering
2. Adds the `UiGlyphsSystem` to the dispatcher
3. Extends the render plan with a `DrawUiDesc` for UI rendering

Sources: [amethyst_ui/src/pass.rs:51-95]()

### DrawUi Render Group

The `DrawUi` render group handles the actual rendering of UI elements. It's instantiated by the `DrawUiDesc` and performs two main functions:

1. **Preparation Phase**: Collects and organizes UI elements for rendering
   - Sorts elements by z-order
   - Processes UiImage and UiText components
   - Batches similar elements for efficient rendering

2. **Drawing Phase**: Renders the prepared batches to the screen
   - Binds the UI shader and pipeline
   - Uploads transformation data
   - Draws all batched elements in the correct order

Sources: [amethyst_ui/src/pass.rs:204-492](), [amethyst_ui/src/pass.rs:494-540]()

### UI Element Rendering

Different UI elements are rendered using specific techniques:

#### UiImage Rendering

The `render_image` function handles rendering different types of UI images:

| Image Type | Description |
|------------|-------------|
| `UiImage::Texture` | A full texture |
| `UiImage::PartialTexture` | A cropped portion of a texture |
| `UiImage::Sprite` | An image from a sprite sheet |
| `UiImage::NineSlice` | A nine-sliced texture for scalable UI elements |
| `UiImage::SolidColor` | A solid color rectangle |

Sources: [amethyst_ui/src/pass.rs:546-712](), [amethyst_ui/src/image.rs:6-70]()

#### UiText Rendering

Text rendering requires additional processing:
1. Text is broken into glyphs
2. Glyphs are positioned according to text alignment and font metrics
3. Text selection, cursors, and other interactive elements are rendered

Sources: [amethyst_ui/src/pass.rs:374-430](), [amethyst_ui/src/text.rs:34-100]()

## UI Elements and Layout Examples

Here are examples of how different UI elements use the layout system:

### UiLabel

A simple UI element containing text with a UiTransform. Created using `UiLabelBuilder`:

```mermaid
flowchart TD
    A["UiLabel"] --> B["text_entity"]
    B --> C["UiTransform"]
    B --> D["UiText"]
    
    E["UiLabelBuilder"] --> |"Creates"| A
```

Sources: [amethyst_ui/src/label.rs:26-263]()

### UiButton

A more complex UI element with multiple entities, including an image and text:

```mermaid
flowchart TD
    A["UiButton"] --> B["image_entity"]
    A --> C["text_entity"]
    
    B --> D["UiTransform"]
    B --> E["UiImage/Texture"]
    B --> F["Interactable"]
    
    C --> G["UiTransform"]
    C --> H["UiText"]
    
    B --> |"Parent"| C
    
    I["UiButtonBuilder"] --> |"Creates"| A
```

Sources: [amethyst_ui/src/button/builder.rs:32-464](), [amethyst_ui/src/button/mod.rs:25-41]()

## UI Bundle Integration

The `UiBundle` ties together all UI systems, including the layout and rendering components:

```mermaid
flowchart TD
    A["UiBundle"] --> B["UiTransformSystem"]
    A --> C["UiMouseSystem"]
    A --> D["UiButtonSystem"]
    A --> E["Other UI Systems"]
    
    F["Application"] --> G["RenderingBundle"]
    G --> H["RenderUi Plugin"]
    
    I["Resources"] --> J["EventChannel<UiEvent>"]
    I --> K["Widgets<T>"]
    I --> L["UiGlyphsResource"]
```

To use the UI system in an Amethyst application, you need to:
1. Add the `UiBundle` to your game data
2. Add the `RenderUi` plugin to your `RenderingBundle`
3. Create UI elements with appropriate transforms

Sources: [amethyst_ui/src/bundle.rs:38-122](), [examples/ui/main.rs:143-159]()

## Performance Considerations

The UI rendering system includes several optimizations:

1. **Z-Order Caching**: UI elements are sorted by z-order and cached to avoid re-sorting every frame
2. **Batching**: Similar UI elements are batched together to minimize draw calls
3. **Change Detection**: Only modified UI elements are processed each frame
4. **Texture Management**: Texture handles are cached and reused when possible

When working with complex UIs, consider:
- Limiting the number of UI elements
- Organizing UI hierarchies efficiently
- Avoiding frequent changes to UI transforms

Sources: [amethyst_ui/src/pass.rs:214-333](), [amethyst_ui/src/pass.rs:373-458]()

## Conclusion

The UI layout and rendering system in Amethyst provides a powerful and flexible way to create user interfaces. By understanding the UiTransform component, anchoring system, and rendering pipeline, you can create complex layouts that adapt to different screen sizes and integrate seamlessly with the rest of your game.

---

# Page: Input and Controls

# Input and Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/json.rs
- amethyst_config/examples/main.rs
- amethyst_config/src/lib.rs
- amethyst_controls/src/bundles.rs
- amethyst_controls/src/components.rs
- amethyst_controls/src/lib.rs
- amethyst_controls/src/systems.rs
- amethyst_core/src/event.rs
- amethyst_input/src/axis.rs
- amethyst_input/src/bindings.rs
- amethyst_input/src/bundle.rs
- amethyst_input/src/button.rs
- amethyst_input/src/controller.rs
- amethyst_input/src/event.rs
- amethyst_input/src/input_handler.rs
- amethyst_input/src/lib.rs
- amethyst_input/src/scroll_direction.rs
- amethyst_input/src/sdl_events_system.rs
- amethyst_input/src/system.rs
- amethyst_input/src/util.rs
- amethyst_locale/src/lib.rs
- amethyst_ui/src/format.rs
- amethyst_utils/src/lib.rs
- examples/locale/main.rs
- src/state_event.rs

</details>



This page documents the input and controls system in Amethyst, explaining how player input is processed, how input bindings work, and how the built-in camera control systems function. The input system converts low-level device events into game-specific actions, while the controls system provides ready-to-use components for common gameplay camera behaviors.

For information about UI event handling, see [User Interface](#5).

## Architecture Overview

The input system in Amethyst is designed to transform low-level hardware inputs (keyboard, mouse, controllers) into higher-level game concepts through a flexible binding system. This abstraction allows game logic to respond to player intent rather than specific hardware inputs.

```mermaid
flowchart TD
    A["Winit Event System"] --> B["InputSystem"]
    B --> C["InputHandler"]
    C --> D["Internal State\n(pressed keys, mouse position, etc.)"]
    C --> E["InputEvents Channel"]
    F["Input Bindings"] <--> C
    E --> G["Game Systems"]
    H["SDL Controller Events"] --> I["SdlEventsSystem"]
    I --> C
    
    subgraph "Higher-level Controls"
        J["FlyControlBundle"]
        K["ArcBallControlBundle"]
    end
    
    G --> J
    G --> K
    J --> L["FlyMovementSystem"]
    J --> M["FreeRotationSystem"]
    K --> N["ArcBallRotationSystem"]
    K --> M
```

Sources: 
- [amethyst_input/src/lib.rs]()
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/system.rs]()
- [amethyst_controls/src/bundles.rs]()

## Input Components

### InputHandler

The `InputHandler` is the core component of the input system. It maintains the state of all input devices and processes raw events from the window system (winit) and controllers (SDL).

Key responsibilities:
- Tracks the state of pressed keys, mouse buttons, and controller buttons
- Records mouse position and movement
- Processes raw input events and generates `InputEvent`s
- Maps hardware inputs to game actions and axes via `Bindings`
- Provides methods to query the current input state

```mermaid
classDiagram
    class InputHandler {
        +Bindings bindings
        +KeyboardModifiersState modifiers
        +pressed_keys: SmallVec[(VirtualKeyCode, u32)]
        +pressed_mouse_buttons: SmallVec[MouseButton]
        +pressed_controller_buttons: SmallVec[(u32, ControllerButton)]
        +controller_axes: SmallVec[(u32, ControllerAxis, f32)]
        +mouse_position: Option~(f32, f32)~
        +send_event(event, event_handler)
        +send_controller_event(event, event_handler)
        +key_is_down(key) bool
        +mouse_button_is_down(button) bool
        +button_is_down(button) bool
        +axis_value(id) Option~f32~
        +action_is_down(action) Option~bool~
    }
    
    class Bindings {
        +axes: HashMap~String, Axis~
        +actions: HashMap~String, Button[][]~
        +insert_axis(id, axis)
        +insert_action_binding(id, binding)
        +remove_action_binding(id, binding)
        +axis_value(id)
        +action_is_down(id)
    }
    
    InputHandler --> Bindings
```

Sources:
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/bindings.rs]()

### InputSystem

The `InputSystem` is an ECS system that reads window events, sends them to the `InputHandler`, and manages event channels. It's automatically set up by the `InputBundle`.

Sources:
- [amethyst_input/src/system.rs]()
- [amethyst_input/src/bundle.rs]()

### Input Events

Amethyst defines various input events through the `InputEvent` enum:

| Event Type | Description |
|------------|-------------|
| `KeyPressed`/`KeyReleased` | Keyboard key press/release events |
| `KeyTyped` | Character input events |
| `MouseButtonPressed`/`MouseButtonReleased` | Mouse button events |
| `ButtonPressed`/`ButtonReleased` | Generic button events |
| `CursorMoved`/`MouseMoved` | Mouse movement events |
| `MouseWheelMoved` | Mouse wheel scroll events |
| `AxisMoved` | Game axis value change events |
| `ControllerAxisMoved` | Controller analog stick/trigger events |
| `ControllerButtonPressed`/`ControllerButtonReleased` | Controller button events |
| `ActionPressed`/`ActionReleased` | Game action events |

Sources:
- [amethyst_input/src/event.rs]()

## Input Bindings

The bindings system maps low-level inputs to game-specific actions and axes. This abstraction allows players to reconfigure controls and lets game code respond to logical actions rather than specific hardware inputs.

### Actions vs Axes

- **Actions**: Boolean on/off states triggered by buttons (e.g., "jump", "shoot")
- **Axes**: Continuous values ranging from -1.0 to 1.0 (e.g., "move_horizontal", "camera_rotate")

### Configuring Bindings

Bindings can be defined in code or loaded from configuration files:

```ron
(
    axes: {
        "move_horizontal": Emulated(
            pos: Key(D),
            neg: Key(A)
        ),
        "move_vertical": Multiple([
            Emulated(
                pos: Key(W),
                neg: Key(S)
            ),
            Emulated(
                pos: Key(Up),
                neg: Key(Down)
            )
        ])
    },
    actions: {
        "jump": [ [Key(Space)] ],
        "shoot": [ [Mouse(Left)], [Key(LControl)] ],  // Multiple ways to trigger
        "quit": [ [Key(Escape)], [Key(LControl), Key(Q)] ]  // Button combinations
    }
)
```

Bindings can be loaded from a file:

```rust
let input_bundle = InputBundle::new()
    .with_bindings_from_file("config/bindings.ron")?;
```

Sources:
- [amethyst_input/src/bindings.rs]()
- [amethyst_input/src/bundle.rs]()
- [amethyst_config/src/lib.rs]()

### Button Types

The `Button` enum represents different input methods:

| Button Type | Description |
|-------------|-------------|
| `Key(VirtualKeyCode)` | Keyboard key identified by meaning |
| `ScanCode(u32)` | Keyboard key identified by position |
| `Mouse(MouseButton)` | Mouse button (Left, Right, Middle, etc.) |
| `MouseWheel(ScrollDirection)` | Mouse wheel scroll direction |
| `Controller(u32, ControllerButton)` | Controller button with controller ID |

Sources:
- [amethyst_input/src/button.rs]()
- [amethyst_input/src/scroll_direction.rs]()

### Axis Types

The `Axis` enum defines different types of analog inputs:

| Axis Type | Description |
|-----------|-------------|
| `Emulated` | Digital buttons simulating an analog axis (e.g., W/S keys) |
| `Controller` | Physical analog input from a controller |
| `Mouse` | Mouse movement as an analog input |
| `MouseWheel` | Mouse wheel as an analog input |
| `Multiple` | Multiple alternative inputs for the same axis |

Sources:
- [amethyst_input/src/axis.rs]()

## Using Input in Game Systems

### Reading Input State

To check if a key is pressed:

```rust
// In a system's run method
let input = data.world.read_resource::<InputHandler>();
if input.key_is_down(VirtualKeyCode::Space) {
    // Handle space key press
}
```

To read an axis value:

```rust
if let Some(movement) = input.axis_value("move_horizontal") {
    // Use movement value (-1.0 to 1.0)
}
```

To check if an action is triggered:

```rust
if let Some(true) = input.action_is_down("jump") {
    // Handle jump action
}
```

### Reading Input Events

```rust
let mut reader_id = event_channel.register_reader();
// In system update
for event in event_channel.read(&mut reader_id) {
    match event {
        InputEvent::ActionPressed(ref action) if action == "jump" => {
            // Handle jump press
        },
        InputEvent::AxisMoved { ref axis, value } if axis == "move_horizontal" => {
            // Handle horizontal movement
        },
        _ => {},
    }
}
```

Sources:
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/util.rs]()

## Controller Support

Amethyst supports game controllers through SDL2 integration.

### SDL Controller Events

The `SdlEventsSystem` processes SDL controller events and forwards them to the `InputHandler`:

```mermaid
flowchart TD
    A["SDL Controller Events"] --> B["SdlEventsSystem"]
    B --> C["InputHandler"]
    C --> D["InputEvent Channel"]
    E["Game Systems"] --> D
    
    subgraph "Controller Events"
        F["ControllerAxisMoved"]
        G["ControllerButtonPressed"]
        H["ControllerButtonReleased"]
        I["ControllerConnected"]
        J["ControllerDisconnected"]
    end
    
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
```

To enable controller support, add controller mappings:

```rust
let input_bundle = InputBundle::new()
    .with_sdl_controller_mappings_from_file("config/gamecontrollerdb.txt");
```

Sources:
- [amethyst_input/src/sdl_events_system.rs]()
- [amethyst_input/src/controller.rs]()
- [amethyst_input/src/bundle.rs]()

## Camera Control Systems

Amethyst provides pre-built camera control systems for common gameplay scenarios.

### Fly Camera

The fly camera system allows first-person-style movement with keyboard and mouse controls.

```mermaid
flowchart TD
    A["InputHandler"] --> B["horizontal_axis"]
    A --> C["vertical_axis"]
    A --> D["longitudinal_axis"]
    A --> E["mouse_movement"]
    
    B --> F["FlyMovementSystem"]
    C --> F
    D --> F
    E --> G["FreeRotationSystem"]
    
    F --> H["Entity with\nFlyControl + Transform"]
    G --> H
```

To add a fly camera:

```rust
// Add the bundle to your game data
let game_data = GameDataBuilder::default()
    .with_bundle(FlyControlBundle::new(
        Some("move_x".into()), 
        Some("move_y".into()), 
        Some("move_z".into())
    ))?;

// Create the camera entity
world.create_entity()
    .with(Camera::standard_3d(WIDTH, HEIGHT))
    .with(Transform::default())
    .with(FlyControl)
    .build();
```

Sources:
- [amethyst_controls/src/systems.rs]()
- [amethyst_controls/src/bundles.rs]()
- [amethyst_controls/src/components.rs]()

### Arc Ball Camera

The arc ball camera system orbits around a target entity, useful for third-person games.

```mermaid
flowchart TD
    A["InputHandler"] --> B["mouse_movement"]
    B --> C["FreeRotationSystem"]
    D["Target Entity Position"] --> E["ArcBallRotationSystem"]
    
    C --> F["Entity with\nArcBallControl + Transform"]
    E --> F
    
    F -- "orbits" --> D
```

To add an arc ball camera:

```rust
// Add the bundle to your game data
let game_data = GameDataBuilder::default()
    .with_bundle(ArcBallControlBundle::new())?;

// Create the target entity
let target = world.create_entity()
    .with(Transform::default())
    .build();

// Create the camera entity
world.create_entity()
    .with(Camera::standard_3d(WIDTH, HEIGHT))
    .with(Transform::default())
    .with(ArcBallControl::new(target, 5.0)) // Target entity and distance
    .build();
```

Sources:
- [amethyst_controls/src/systems.rs]()
- [amethyst_controls/src/bundles.rs]()
- [amethyst_controls/src/components.rs]()

## Example: Complete Input Setup

Here's a complete example of setting up and using the input system:

1. Create a bindings configuration file (`config/bindings.ron`):
```ron
(
    axes: {
        "move_x": Emulated(
            pos: Key(D),
            neg: Key(A)
        ),
        "move_y": Emulated(
            pos: Key(W),
            neg: Key(S)
        ),
        "look_x": Mouse(
            axis: X,
            over_extendable: false,
            radius: 100.0
        ),
        "look_y": Mouse(
            axis: Y,
            over_extendable: false,
            radius: 100.0
        )
    },
    actions: {
        "jump": [ [Key(Space)] ],
        "shoot": [ [Mouse(Left)] ],
        "pause": [ [Key(Escape)] ]
    }
)
```

2. Set up the input bundle and camera controls in your game:
```rust
let input_bundle = InputBundle::new()
    .with_bindings_from_file("config/bindings.ron")?;

let game_data = GameDataBuilder::default()
    .with_bundle(input_bundle)?
    .with_bundle(FlyControlBundle::new(
        Some("move_x".into()),
        Some("move_y".into()),
        None
    ))?;
```

3. Add a system that uses the input for game logic:
```rust
#[derive(SystemDesc)]
struct PlayerSystem;

impl<'s> System<'s> for PlayerSystem {
    type SystemData = (
        ReadExpect<'s, InputHandler>,
        WriteStorage<'s, Transform>,
        ReadStorage<'s, Player>,
    );

    fn run(&mut self, (input, mut transforms, players): Self::SystemData) {
        for (transform, _player) in (&mut transforms, &players).join() {
            if let Some(true) = input.action_is_down("jump") {
                // Handle jump
            }
            
            if let Some(movement) = input.axis_value("move_x") {
                // Handle horizontal movement
            }
        }
    }
}
```

Sources:
- [amethyst_input/src/bundle.rs]()
- [amethyst_input/src/input_handler.rs]()
- [amethyst_controls/src/bundles.rs]()

## Internationalization Support

For text input and localization, Amethyst provides language and locale support.

```mermaid
flowchart TD
    A["Input Events"] --> B["KeyTyped Events"]
    B --> C["Text Processing"]
    C --> D["Locale System"]
    D --> E["FluentBundle"]
    F[".ftl Locale Files"] --> E
```

Sources:
- [amethyst_locale/src/lib.rs]()
- [examples/locale/main.rs]()

## Best Practices

1. **Abstraction**: Always use action and axis bindings rather than direct key checks to make your game more flexible and configurable.

2. **Configuration**: Store bindings in external files to allow for runtime reconfiguration.

3. **Input Feedback**: Provide immediate visual feedback for player inputs to improve the feel of controls.

4. **Multiple Input Methods**: Support keyboard/mouse, controllers, and touch where appropriate.

5. **Rebinding**: Allow players to rebind controls to accommodate different preferences and accessibility needs.

6. **Dead Zones**: Use appropriate dead zones for controller axes to avoid drift and jitter.

7. **Event vs. State**: Use event-based input for discrete actions (like jumping) and state-based input for continuous actions (like movement).

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/event.rs
- amethyst_input/src/axis.rs
- amethyst_input/src/bindings.rs
- amethyst_input/src/bundle.rs
- amethyst_input/src/button.rs
- amethyst_input/src/controller.rs
- amethyst_input/src/event.rs
- amethyst_input/src/input_handler.rs
- amethyst_input/src/lib.rs
- amethyst_input/src/scroll_direction.rs
- amethyst_input/src/sdl_events_system.rs
- amethyst_input/src/system.rs
- src/state_event.rs

</details>



This page documents the Amethyst engine's input system, which provides a framework for processing and responding to user inputs from various devices including keyboards, mice, and game controllers. The input system abstracts away the details of hardware-specific input handling and provides a way to bind logical actions to physical inputs.

For information about implementing specific camera control schemes using the input system, see [Camera Controls](#6.2).

## Overview

The Amethyst input system sits between the operating system's raw input events and your game code. It processes events from the windowing system (using Winit), tracks the state of input devices, and provides facilities for mapping hardware inputs to logical game actions.

```mermaid
flowchart TD
    A["OS Input Events"] --> B["WindowEvents<br>(Winit)"]
    B --> C["InputSystem"]
    C --> D["InputHandler"]
    D --> E["Event Processing"]
    
    E --> F["Button State<br>Tracking"]
    E --> G["Axis Value<br>Calculation"]
    E --> H["Action<br>Processing"]
    
    F --> I["InputEvent<br>Channel"]
    G --> I
    H --> I
    
    I --> J["Game<br>Code"]
    
    K["Bindings<br>Configuration"] --> D
```

Sources: [amethyst_input/src/input_handler.rs:1-84](), [amethyst_input/src/system.rs:1-39](), [amethyst_input/src/lib.rs:1-57]()

## Core Components

The input system consists of several key components that work together to process input events and make them available to game code:

### InputHandler

`InputHandler` is the core resource of the input system. It maintains the current state of all input devices, processes incoming events, and generates higher-level events. It tracks:

- Pressed keys and mouse buttons
- Controller buttons and axis values
- Mouse position and movement
- Mouse wheel state
- Active action bindings

```mermaid
classDiagram
    class InputHandler {
        +bindings: Bindings
        +modifiers: KeyboardModifiersState
        -pressed_keys: SmallVec[(VirtualKeyCode, u32)]
        -pressed_mouse_buttons: SmallVec[MouseButton]
        -pressed_controller_buttons: SmallVec[(u32, ControllerButton)]
        -controller_axes: SmallVec[(u32, ControllerAxis, f32)]
        -connected_controllers: SmallVec[(u32, u32)]
        -mouse_position: Option[(f32, f32)]
        +send_event(event, channel)
        +send_controller_event(event, channel)
        +key_is_down(key): bool
        +mouse_button_is_down(button): bool
        +axis_value(id): Option[f32]
        +action_is_down(action): Option[bool]
    }
```

Sources: [amethyst_input/src/input_handler.rs:60-84](), [amethyst_input/src/input_handler.rs:86-572]()

### Bindings

The `Bindings` struct maps between hardware inputs and logical game actions. It contains:

- Action bindings: Maps string identifiers to buttons or button combinations
- Axis bindings: Maps string identifiers to axes (digital or analog)

You can create bindings programmatically or load them from configuration files for user-customizable controls.

```mermaid
classDiagram
    class Bindings {
        +axes: HashMap[Cow[str], Axis]
        +actions: HashMap[Cow[str], SmallVec[SmallVec[Button]]]
        +insert_axis(id, axis): Result[Option[Axis], BindingError]
        +remove_axis(id): Option[Axis]
        +insert_action_binding(id, binding): Result[void, BindingError]
        +remove_action_binding(id, binding): Result[void, ActionRemovedError]
        +check_invariants(): Result[void, BindingError]
    }
```

Sources: [amethyst_input/src/bindings.rs:1-56](), [amethyst_input/src/bindings.rs:152-370]()

### InputSystem

The `InputSystem` is an ECS system that reads from the Winit event channel, processes the events through the `InputHandler`, and generates `InputEvent`s. It runs once per frame and is responsible for updating the input state.

```mermaid
classDiagram
    class InputSystem {
        -reader: ReaderId[Event]
        +build(): Box[dyn ParallelRunnable]
    }
```

Sources: [amethyst_input/src/system.rs:1-39]()

### InputBundle

The `InputBundle` is used to register the input system with the Amethyst application. It sets up the necessary resources and systems, including:

- Creating and registering the `InputHandler` resource
- Setting up bindings (either default or from a file)
- Registering the `InputSystem`
- Optionally setting up controller support with SDL

```mermaid
classDiagram
    class InputBundle {
        -bindings: Option[Bindings]
        -controller_mappings: Option[ControllerMappings]
        +new(): InputBundle
        +with_bindings(bindings): InputBundle
        +with_bindings_from_file(file): Result[InputBundle, BindingsFileError]
        +load(world, resources, builder): Result[void, Error]
    }
```

Sources: [amethyst_input/src/bundle.rs:34-122]()

## Input Types

Amethyst provides several abstractions for different types of input:

### Buttons (Digital Input)

The `Button` enum represents any digital (on/off) input:

- Keyboard keys (`Key(VirtualKeyCode)`)
- Keyboard scan codes (`ScanCode(u32)`)
- Mouse buttons (`Mouse(MouseButton)`)
- Mouse wheel scroll directions (`MouseWheel(ScrollDirection)`)
- Controller buttons (`Controller(u32, ControllerButton)`)

```mermaid
classDiagram
    class Button {
        <<enum>>
        Key(VirtualKeyCode)
        ScanCode(u32)
        Mouse(MouseButton)
        MouseWheel(ScrollDirection)
        Controller(u32, ControllerButton)
    }
    
    class ControllerButton {
        <<enum>>
        A
        B
        X
        Y
        DPadDown
        DPadLeft
        DPadRight
        DPadUp
        LeftShoulder
        RightShoulder
        LeftStick
        RightStick
        Back
        Start
        Guide
    }
    
    class ScrollDirection {
        <<enum>>
        ScrollUp
        ScrollDown
        ScrollLeft
        ScrollRight
    }
```

Sources: [amethyst_input/src/button.rs:1-40](), [amethyst_input/src/controller.rs:23-59](), [amethyst_input/src/scroll_direction.rs:1-15]()

### Axes (Analog Input)

The `Axis` enum represents analog (continuous value) inputs:

- `Emulated`: Digital buttons that simulate an analog axis (e.g., WASD for movement)
- `Controller`: Physical analog controller axes (joysticks, triggers)
- `Mouse`: Mouse movement along X or Y axis
- `MouseWheel`: Mouse wheel scrolling (horizontal or vertical)
- `Multiple`: Grouping of multiple axes into one logical axis

```mermaid
classDiagram
    class Axis {
        <<enum>>
        Emulated{pos: Button, neg: Button}
        Controller{controller_id: u32, axis: ControllerAxis, invert: bool, dead_zone: f64}
        Mouse{axis: MouseAxis, over_extendable: bool, radius: f32}
        MouseWheel{horizontal: bool}
        Multiple(Vec[Axis])
    }
    
    class ControllerAxis {
        <<enum>>
        LeftX
        LeftY
        RightX
        RightY
        LeftTrigger
        RightTrigger
    }
    
    class MouseAxis {
        <<enum>>
        X
        Y
    }
```

Sources: [amethyst_input/src/axis.rs:1-47](), [amethyst_input/src/controller.rs:1-22]()

## Event Flow

Input events flow through the system in the following manner:

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Window as "Winit Window"
    participant Events as "EventChannel<Event>"
    participant InputSystem as "InputSystem"
    participant InputHandler as "InputHandler"
    participant InputEvents as "EventChannel<InputEvent>"
    participant Game as "Game Code"
    
    OS->>Window: Raw input event
    Window->>Events: Window event
    InputSystem->>Events: Read events
    InputSystem->>InputHandler: send_event
    InputHandler->>InputHandler: Process event
    InputHandler->>InputEvents: Write InputEvent
    Game->>InputEvents: Read events
```

Sources: [amethyst_input/src/system.rs:20-38](), [amethyst_input/src/input_handler.rs:94-835]()

### InputEvent Types

The `InputEvent` enum represents all possible input events that can be generated:

| Event Type | Description |
|------------|-------------|
| `KeyPressed` | A keyboard key was pressed |
| `KeyReleased` | A keyboard key was released |
| `KeyTyped` | A character was typed (for text input) |
| `MouseButtonPressed` | A mouse button was pressed |
| `MouseButtonReleased` | A mouse button was released |
| `ButtonPressed` | A generic button was pressed |
| `ButtonReleased` | A generic button was released |
| `CursorMoved` | The mouse cursor position changed |
| `MouseMoved` | The mouse moved (raw input) |
| `MouseWheelMoved` | The mouse wheel was scrolled |
| `AxisMoved` | A logical axis value changed |
| `ControllerAxisMoved` | A controller axis value changed |
| `ControllerButtonPressed` | A controller button was pressed |
| `ControllerButtonReleased` | A controller button was released |
| `ControllerConnected` | A controller was connected |
| `ControllerDisconnected` | A controller was disconnected |
| `ActionPressed` | A logical action was triggered (pressed) |
| `ActionReleased` | A logical action was released |
| `ActionWheelMoved` | A logical action was triggered by wheel movement |

Sources: [amethyst_input/src/event.rs:16-115]()

## State Tracking and Querying

The `InputHandler` tracks the state of all input devices and provides methods to query that state:

### Buttons and Keys

```
// Check if a key is currently pressed
input_handler.key_is_down(VirtualKeyCode::Space)

// Check if a mouse button is currently pressed
input_handler.mouse_button_is_down(MouseButton::Left)

// Check if a controller button is pressed
input_handler.controller_button_is_down(controller_id, ControllerButton::A)

// Get all pressed keys
for key_code in input_handler.keys_that_are_down() {
    // Handle key
}
```

Sources: [amethyst_input/src/input_handler.rs:462-579]()

### Axes

```
// Get the value of a logical axis (-1.0 to 1.0)
if let Some(value) = input_handler.axis_value("move_x") {
    // Use axis value
}
```

Sources: [amethyst_input/src/input_handler.rs:583-653]()

### Actions

```
// Check if an action is active
if let Some(true) = input_handler.action_is_down("jump") {
    // Jump action is active
}
```

Sources: [amethyst_input/src/input_handler.rs:654-668]()

## Configuring Input Bindings

Input bindings map hardware inputs to logical game actions. They can be created programmatically or loaded from configuration files.

### Creating Bindings Programmatically

```
let mut bindings = Bindings::new();

// Add action bindings
bindings.insert_action_binding(
    "jump".into(),
    vec![Button::Key(VirtualKeyCode::Space)].into_iter(),
).unwrap();

// Add key combination binding (Ctrl+S)
bindings.insert_action_binding(
    "save".into(),
    vec![
        Button::Key(VirtualKeyCode::LControl), 
        Button::Key(VirtualKeyCode::S)
    ].into_iter(),
).unwrap();

// Add axis binding (WASD movement)
bindings.insert_axis(
    "move_x".into(),
    Axis::Emulated { 
        pos: Button::Key(VirtualKeyCode::D), 
        neg: Button::Key(VirtualKeyCode::A) 
    },
).unwrap();
```

Sources: [amethyst_input/src/bindings.rs:165-223](), [amethyst_input/src/bindings.rs:201-223]()

### Loading Bindings from File

Bindings can be loaded from a RON (Rusty Object Notation) file:

```ron
(
    axes: {
        "move_x": Emulated(
            pos: Key(D),
            neg: Key(A)
        ),
        "move_y": Emulated(
            pos: Key(W),
            neg: Key(S)
        ),
        "look_x": Controller(
            controller_id: 0,
            axis: RightX,
            invert: false,
            dead_zone: 0.1
        )
    },
    actions: {
        "jump": [[Key(Space)]],
        "shoot": [[Mouse(Left)], [Key(Return)]],  // Multiple ways to trigger
        "reload": [[Key(LControl), Key(R)]]       // Key combination
    }
)
```

Load these bindings using the `InputBundle`:

```
let input_bundle = InputBundle::new()
    .with_bindings_from_file("config/bindings.ron")?;
```

Sources: [amethyst_input/src/bindings.rs:18-47](), [amethyst_input/src/bundle.rs:55-63]()

## Setting Up the Input System

To set up the input system in your Amethyst application:

```
let game_data = GameDataBuilder::default()
    // Add the input bundle with custom bindings
    .with_bundle(
        InputBundle::new()
            .with_bindings_from_file("config/bindings.ron")?
    )?;
```

For SDL controller support (if enabled):

```
let game_data = GameDataBuilder::default()
    .with_bundle(
        InputBundle::new()
            .with_bindings_from_file("config/bindings.ron")?
            .with_sdl_controller_mappings_from_file("config/gamecontrollerdb.txt")
    )?;
```

Sources: [amethyst_input/src/bundle.rs:55-80](), [amethyst_input/src/bundle.rs:83-122]()

## Handling Input Events in States

In an Amethyst game, you typically handle input events in your game states:

```mermaid
flowchart TD
    A["InputSystem"] -->|"Generates"| B["EventChannel<InputEvent>"]
    B -->|"Consumed by"| C["StateEventReader"]
    C -->|"Delivers to"| D["State::handle_event"]
```

Example implementation in a game state:

```rust
fn handle_event(
    &mut self,
    _: StateData<'_, GameData>,
    event: StateEvent,
) -> SimpleTrans {
    match event {
        StateEvent::Input(input) => {
            match input {
                InputEvent::ActionPressed(action) => {
                    if action == "jump" {
                        // Handle jump action
                    } else if action == "quit" {
                        return Trans::Quit;
                    }
                },
                InputEvent::AxisMoved { axis, value } => {
                    if axis == "move_x" {
                        // Handle movement
                    }
                },
                _ => {},
            }
        },
        _ => {},
    }
    Trans::None
}
```

Sources: [src/state_event.rs:1-28](), [amethyst_input/src/event.rs:16-115]()

## Controller Support

Amethyst provides support for game controllers through the SDL integration, which is enabled via the `sdl_controller` feature.

The `SdlEventsSystem` is responsible for polling SDL events and converting them to Amethyst's input events. It handles:

- Controller connections and disconnections
- Button presses and releases
- Analog stick and trigger movements
- Loading controller mappings from files or strings

```mermaid
flowchart TD
    A["SDL2"] -->|"Controller Events"| B["SdlEventsSystem"]
    B -->|"Converts to"| C["ControllerEvent"]
    C -->|"Sent to"| D["InputHandler"]
    D -->|"Generates"| E["InputEvent"]
    
    F["Controller Mapping Files"] -->|"Loaded by"| B
```

Sources: [amethyst_input/src/sdl_events_system.rs:54-257](), [amethyst_input/src/controller.rs:1-141]()

## Best Practices

1. **Use Actions and Axes**: Always bind to logical actions and axes rather than directly checking hardware inputs. This allows for easy rebinding and controller support.

2. **Handle Multiple Input Methods**: Design your input system to work with both keyboard/mouse and controllers to improve accessibility.

3. **Provide Custom Binding Options**: Allow players to customize controls by loading and saving bindings.

4. **Use Dead Zones for Analog Inputs**: Controller analog sticks should use appropriate dead zones to prevent drift.

5. **Test on Different Devices**: Input behavior can vary between devices, especially controllers, so test on multiple hardware configurations.

Sources: [amethyst_input/src/input_handler.rs:584-647](), [amethyst_input/src/axis.rs:1-47]()

---

# Page: Camera Controls

# Camera Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/json.rs
- amethyst_config/examples/main.rs
- amethyst_config/src/lib.rs
- amethyst_controls/src/bundles.rs
- amethyst_controls/src/components.rs
- amethyst_controls/src/lib.rs
- amethyst_controls/src/systems.rs
- amethyst_input/src/util.rs
- amethyst_locale/src/lib.rs
- amethyst_ui/src/format.rs
- amethyst_utils/src/lib.rs
- examples/locale/main.rs

</details>



This page documents the camera control systems in Amethyst. Camera controls enable user interaction with camera entities, allowing for game-style camera movement and positioning. Amethyst provides two primary camera control systems: Fly Camera (first-person style) and Arc Ball Camera (third-person/orbital style). For information about the camera system itself, see [Camera System](#3.2).

## Overview

Amethyst's camera controls are implemented as ECS systems that operate on camera entities with specific control components. The controls handle:

- Movement of the camera in 3D space
- Rotation of the camera based on mouse input
- Focus and cursor handling for smooth control

```mermaid
flowchart TD
    A["Camera Entity"] --- B["Transform Component"]
    A --- C["Camera Component"]
    
    subgraph "Camera Control Types"
        D["Fly Camera"] --- D1["FlyControl Component"]
        E["Arc Ball Camera"] --- E1["ArcBallControl Component"]
        E1 --- E2["Target Entity Reference"]
    end
    
    A --- F["Control Component"]
    F --- D
    F --- E
    
    G["Input Handling"] --> H["Camera Movement"]
    G --> I["Camera Rotation"]
    H --> B
    I --> B
```

Sources: [amethyst_controls/src/components.rs:1-18](), [amethyst_controls/src/systems.rs:19-31](), [amethyst_controls/src/systems.rs:59-67]()

## Camera Control Components

Amethyst uses component tags to identify which cameras should have controls applied to them.

### FlyControl Component

The `FlyControl` component enables first-person style movement, where the camera can fly freely through the world. It's a simple tag component with no parameters.

### ArcBallControl Component

The `ArcBallControl` component creates a third-person orbital camera that circles around a target entity. It requires:

- `target`: The entity that the camera will orbit around
- `distance`: The distance to maintain from the target entity

```mermaid
classDiagram
    class FlyControl {
        +Default()
    }
    
    class ArcBallControl {
        +Entity target
        +f32 distance
        +new(target, distance)
    }
    
    class Transform {
        +translation
        +rotation
        +scale
    }
    
    Transform <-- FlyControl : operates on
    Transform <-- ArcBallControl : operates on
```

Sources: [amethyst_controls/src/components.rs:1-18]()

## Camera Control Systems

Amethyst implements camera controls through several systems that work together.

### Fly Camera Systems

The fly camera uses two primary systems:

1. **FlyMovementSystem**: Translates the camera based on input axes
2. **FreeRotationSystem**: Rotates the camera based on mouse movement

The `FlyMovementSystem` takes input from configured axes (horizontal, vertical, and longitudinal) and applies movement to any entity with a `FlyControl` component.

### Arc Ball Camera Systems

The arc ball camera uses:

1. **ArcBallRotationSystem**: Positions the camera at the correct distance from the target
2. **FreeRotationSystem**: Handles rotation (shared with the fly camera)

The `ArcBallRotationSystem` ensures the camera maintains the specified distance from its target while orbiting around it.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["InputHandler"] --> B["get_input_axis_simple()"]
        C["Mouse Input Events"] --> D["FreeRotationSystem"]
    end
    
    subgraph "Fly Camera"
        B --> E["FlyMovementSystem"]
        D --> G["Camera Transform"]
        E --> G
    end
    
    subgraph "Arc Ball Camera"
        H["ArcBallRotationSystem"] --> I["Target Entity Position"]
        H --> J["Camera Transform"]
        D --> J
    end
    
    subgraph "Cursor Management"
        K["MouseFocusUpdateSystem"] --> L["WindowFocus Resource"]
        L --> M["CursorHideSystem"]
        M --> N["Hide/Show Cursor"]
    end
```

Sources: [amethyst_controls/src/systems.rs:25-57](), [amethyst_controls/src/systems.rs:59-103](), [amethyst_controls/src/systems.rs:105-156]()

### Window Focus and Cursor Handling

The camera controls include systems for proper cursor handling:

- **MouseFocusUpdateSystem**: Tracks whether the window is focused
- **CursorHideSystem**: Hides the cursor when appropriate for camera control

These systems use the following resources:
- `WindowFocus`: Tracks window focus state
- `HideCursor`: Configuration for cursor visibility

Sources: [amethyst_controls/src/systems.rs:158-220]()

## Setting Up Camera Controls

Amethyst provides bundles for easily adding camera controls to your game.

### FlyControlBundle

The `FlyControlBundle` adds fly camera functionality, including:

- Movement based on input axes
- Rotation based on mouse movement
- Window focus tracking
- Cursor hiding

Basic setup:

```
FlyControlBundle::new(
    Some("horizontal_axis".into()),
    Some("vertical_axis".into()),
    Some("forward_axis".into())
)
.with_sensitivity(0.1, 0.1)
.with_speed(5.0)
```

The bundle adds the following systems:
- `FlyMovementSystem`
- `FreeRotationSystem`
- `MouseFocusUpdateSystem`
- `CursorHideSystem`

Sources: [amethyst_controls/src/bundles.rs:16-116]()

### ArcBallControlBundle

The `ArcBallControlBundle` adds arc ball camera functionality:

```
ArcBallControlBundle::new()
    .with_sensitivity(0.1, 0.1)
```

The bundle adds:
- `FreeRotationSystem`
- `ArcBallRotationSystem`
- `MouseFocusUpdateSystem`
- `CursorHideSystem`

After adding the bundle, you'll need to create an entity with an `ArcBallControl` component:

```
world.push((
    transform,
    camera,
    ArcBallControl::new(target_entity, distance)
))
```

Sources: [amethyst_controls/src/bundles.rs:118-190]()

## Camera Control Details

### Movement and Rotation

The `FlyMovementSystem` uses three input axes:
- Horizontal axis (left/right)
- Vertical axis (up/down)
- Longitudinal axis (forward/backward)

Movement is scaled by:
- `speed`: How fast the camera moves in world units per second
- `delta_time`: Time since the last frame

The `FreeRotationSystem` applies rotation based on mouse movement, scaled by:
- `sensitivity_x`: Horizontal rotation sensitivity
- `sensitivity_y`: Vertical rotation sensitivity

Sources: [amethyst_controls/src/systems.rs:25-57](), [amethyst_controls/src/systems.rs:105-156]()

### Arc Ball Positioning

The `ArcBallRotationSystem` positions the camera by:
1. Finding the target entity's transform
2. Calculating the desired position based on the camera's current rotation and the specified distance
3. Moving the camera to maintain that position while keeping it oriented toward the target

This creates the effect of orbiting around the target entity.

Sources: [amethyst_controls/src/systems.rs:59-103]()

## Integration with Input System

Camera controls integrate with Amethyst's input system using:

- `get_input_axis_simple`: Gets values from configured input axes
- Mouse motion events from the event system

Input binding is done through the standard Amethyst input configuration, where you define axes such as:

```
axes: {
    "horizontal": Emulated(pos: Key(D), neg: Key(A)),
    "vertical": Emulated(pos: Key(Space), neg: Key(LShift)),
    "forward": Emulated(pos: Key(W), neg: Key(S)),
}
```

Sources: [amethyst_input/src/util.rs:64-70]()

## Practical Usage

### Fly Camera Setup

1. Add the `FlyControlBundle` to your game's dispatcher
2. Create a camera entity with a `Transform`, a `Camera`, and a `FlyControl` component

### Arc Ball Camera Setup

1. Add the `ArcBallControlBundle` to your game's dispatcher
2. Create a camera entity with a `Transform`, a `Camera`, and an `ArcBallControl` component
3. Ensure the target entity exists with a valid `Transform` component

These systems will automatically update the camera's position and orientation based on user input.

---

# Page: Animation

# Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_animation/src/bundle.rs
- amethyst_animation/src/lib.rs
- amethyst_animation/src/material.rs
- amethyst_animation/src/resources.rs
- amethyst_animation/src/skinning/resources.rs
- amethyst_animation/src/skinning/systems.rs
- amethyst_animation/src/sprite.rs
- amethyst_animation/src/systems/control.rs
- amethyst_animation/src/systems/mod.rs
- amethyst_animation/src/systems/sampling.rs
- amethyst_animation/src/transform.rs
- amethyst_animation/src/util.rs
- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



The Animation system in Amethyst provides a framework for animating various properties of game entities using interpolation techniques. It supports animations for transforms (position, rotation, scale), materials, sprites, and skeletal animations via vertex skinning. This page explains the core concepts, architecture, and usage of the animation system.

Sources: [amethyst_animation/src/lib.rs:1-47](), [examples/animation/main.rs:1-40]()

## Core Concepts

### Animation and Sampler

An Animation in Amethyst is a collection of Samplers that work together as a unit. Each Sampler defines animation for a specific property (channel) of a component.

```mermaid
classDiagram
    class Animation {
        +nodes: Vec~(usize, Channel, Handle~Sampler~)~
        +new_single(index, channel, sampler)
        +add(node_index, channel, sampler)
    }
    
    class Sampler {
        +input: Vec~f32~ // Time keyframes
        +output: Vec~T~ // Values at keyframes  
        +function: InterpolationFunction
    }
    
    Animation --> Sampler : contains
```

- **Animation**: Defines a complete animation by connecting node indices (in a hierarchy) to samplers
- **Sampler**: Contains keyframe times (`input`), values at those times (`output`), and an interpolation function that determines how to blend between keyframes

Sources: [amethyst_animation/src/resources.rs:220-286](), [amethyst_animation/src/resources.rs:60-100]()

### Animation Sampling

Components that can be animated must implement the `AnimationSampling` trait, which defines how animation values are applied to a component.

```mermaid
classDiagram
    class AnimationSampling {
        <<trait>>
        +type Primitive
        +type Channel
        +apply_sample(channel, data, buffer)
        +current_sample(channel)
        +default_primitive(channel)
        +blend_method(channel)
    }
    
    class Transform {
        +implements AnimationSampling
        +Channel: TransformChannel
        +Primitive: SamplerPrimitive~f32~
    }
    
    class Material {
        +implements AnimationSampling
        +Channel: MaterialChannel
        +Primitive: MaterialPrimitive
    }
    
    class SpriteRender {
        +implements AnimationSampling
        +Channel: SpriteRenderChannel
        +Primitive: SpriteRenderPrimitive
    }
    
    AnimationSampling <|-- Transform
    AnimationSampling <|-- Material
    AnimationSampling <|-- SpriteRender
```

Sources: [amethyst_animation/src/resources.rs:32-57](), [amethyst_animation/src/transform.rs:1-81](), [amethyst_animation/src/material.rs:1-178](), [amethyst_animation/src/sprite.rs:1-135]()

### Control Structures

Amethyst provides several structures for managing and controlling animations:

- **AnimationSet**: Maps identifiers to animation handles for an entity
- **AnimationControlSet**: Contains all currently running animations for an entity
- **SamplerControlSet**: Manages active samplers for a specific component

Sources: [amethyst_animation/src/resources.rs:687-925](), [amethyst_animation/src/resources.rs:377-548]()

### Animation Hierarchy

For animations that target multiple entities (like skeletal animations), the `AnimationHierarchy` structure maps node indices to entity IDs.

```mermaid
graph TD
    A["AnimationHierarchy"] --> B["Entity Map (indices → entities)"]
    C["Animation"] --> D["(index 0, channel, sampler)"]
    C --> E["(index 1, channel, sampler)"]
    C --> F["(index 2, channel, sampler)"]
    
    D --> G["Entity #1 (via hierarchy)"]
    E --> H["Entity #2 (via hierarchy)"]
    F --> I["Entity #3 (via hierarchy)"]
```

Sources: [amethyst_animation/src/resources.rs:129-189]()

## System Architecture

The animation system consists of three main components:

### Overall Architecture

```mermaid
graph TD
    A["AnimationBundle"] --> B["AnimationControlSystem"]
    A --> C["SamplerInterpolationSystem"]
    D["VertexSkinningBundle"] --> E["VertexSkinningSystem"]
    
    B --> F["AnimationControlSet Components"]
    F --> G["SamplerControlSet Components"]
    C --> G
    G --"Apply animations"--> H["Target Components (Transform, Material, etc.)"]
    
    E --> I["Joint Components"]
    E --> J["Skin Components"]
    I --> K["Transform Components"]
    J --> L["Mesh Entities"]
```

Sources: [amethyst_animation/src/bundle.rs:1-102](), [amethyst_animation/src/systems/control.rs:1-653](), [amethyst_animation/src/systems/sampling.rs:1-263](), [amethyst_animation/src/skinning/systems.rs:1-133]()

### AnimationControlSystem

This system processes `AnimationControlSet` components and creates `SamplerControlSet` components based on the animations being played.

Key responsibilities:
- Initialize new animations
- Start, pause, and abort animations
- Manage animation playback rates
- Handle animation completion and looping

Sources: [amethyst_animation/src/systems/control.rs:22-217]()

### SamplerInterpolationSystem

This system processes `SamplerControlSet` components and applies the interpolated values to target components.

Key responsibilities:
- Interpolate between keyframes based on time
- Handle different interpolation functions
- Apply interpolated values to target components
- Blend multiple animations if supported

Sources: [amethyst_animation/src/systems/sampling.rs:30-145]()

### VertexSkinningSystem

This system handles skeletal animations by transforming vertices based on joint transforms.

Key responsibilities:
- Calculate joint matrices based on current transforms
- Apply joint matrices to meshes
- Handle binding between skeletons and meshes

Sources: [amethyst_animation/src/skinning/systems.rs:22-133]()

## Animation Flow

```mermaid
sequenceDiagram
    participant User as Game Code
    participant ACS as AnimationControlSet
    participant ACSys as AnimationControlSystem
    participant SCS as SamplerControlSet
    participant SIS as SamplerInterpolationSystem
    participant Comp as Target Component
    
    User->>ACS: add_animation(id, animation, end_control, rate)
    ACS->>ACSys: process animation control
    ACSys->>SCS: create SamplerControl objects
    
    User->>ACS: start()/pause()/toggle()/abort()
    ACS->>SCS: update sampler state
    
    SIS->>SCS: interpolate samplers based on time
    SCS->>Comp: apply_sample(channel, value)
```

Sources: [amethyst_animation/src/systems/control.rs:264-286](), [amethyst_animation/src/systems/sampling.rs:86-145]()

## Supported Animation Types

### Transform Animations

Transform animations allow you to animate the position, rotation, and scale of entities.

```rust
// Available channels for Transform
enum TransformChannel {
    Translation, // Position in 3D space
    Rotation,    // Orientation in 3D space
    Scale        // Size in 3D space
}
```

Sources: [amethyst_animation/src/transform.rs:16-25]()

### Material Animations

Material animations allow you to animate various properties of materials, such as textures and UV offsets.

```rust
// Available channels for Material
enum MaterialChannel {
    AlbedoTexture,
    EmissionTexture,
    NormalTexture,
    MetallicRoughnessTexture,
    AmbientOcclusionTexture,
    CavityTexture,
    UvOffset
}
```

Sources: [amethyst_animation/src/material.rs:84-101]()

### Sprite Animations

Sprite animations allow you to animate sprite sheets and sprite indices.

```rust
// Available channels for SpriteRender
enum SpriteRenderChannel {
    SpriteSheet, // Switch between sprite sheets
    SpriteIndex  // Switch between sprites in a sheet
}
```

Sources: [amethyst_animation/src/sprite.rs:66-73]()

### Skeletal Animations (Vertex Skinning)

Skeletal animations use joints and skins to deform meshes based on skeleton movements.

Key components:
- **Joint**: Attached to entities with transforms, forming the skeleton
- **Skin**: Contains information about how vertices deform based on joint movements

```mermaid
graph TD
    A["VertexSkinningSystem"] --> B["Joint Components"]
    A --> C["Skin Components"]
    B --> D["Transform Components"]
    C --> E["Mesh Entities"]
    F["Animation"] --> G["Joint Transforms"]
    G --> A
```

Sources: [amethyst_animation/src/skinning/resources.rs:13-96](), [amethyst_animation/src/skinning/systems.rs:22-133]()

## Using the Animation System

### Creating Animations

Here's an example of creating a simple transform animation:

```rust
// Create a sampler with three keyframes
let sampler = loader.load_from_data(
    Sampler::<SamplerPrimitive<f32>> {
        input: vec![0., 1., 2.],
        output: vec![
            SamplerPrimitive::Vec3([0., 0., 0.]),
            SamplerPrimitive::Vec3([2., 3., 0.]),
            SamplerPrimitive::Vec3([1., 2., 3.]),
        ],
        function: InterpolationFunction::Linear,
    },
    (),
    &resources.get::<ProcessingQueue<Sampler<SamplerPrimitive<f32>>>>().unwrap(),
);

// Create an animation using the sampler for a translation channel
let animation = loader.load_from_data(
    Animation::<Transform>::new_single(0, TransformChannel::Translation, sampler),
    (),
    &resources.get().unwrap(),
);

// Add to an animation set
let mut animation_set: AnimationSet<AnimationId, Transform> = AnimationSet::new();
animation_set.insert(AnimationId::Test, animation);
```

Sources: [examples/animation/main.rs:129-153]()

### Controlling Animations

Animations are controlled using `AnimationControlSet`:

```rust
// Get the animation control set for an entity
let control_set = get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    entity,
).unwrap();

// Start an animation (with looping)
control_set.add_animation(
    AnimationId::Test,
    &animation,
    EndControl::Loop(None),
    1.0,
    AnimationCommand::Start,
);

// Pause an animation
control_set.pause(&AnimationId::Test);

// Resume a paused animation
control_set.start(&AnimationId::Test);

// Toggle between playing and paused
control_set.toggle(&AnimationId::Test);

// Change playback speed
control_set.set_rate(&AnimationId::Test, 0.5);

// Abort an animation
control_set.abort(&AnimationId::Test);
```

Sources: [examples/animation/main.rs:346-400](), [amethyst_animation/src/resources.rs:708-872]()

### Animation Bundle Setup

To use animations in your game, you need to add the `AnimationBundle` to your game data:

```rust
// Add animation bundle to game data
game_data.add_bundle(
    AnimationBundle::<AnimationId, Transform>::default()
);
```

Sources: [examples/animation/main.rs:330-331]()

### Example Usage

The animation example in the Amethyst repository demonstrates creating and controlling a simple animation for a sphere:

```rust
// Add animation to an entity
let sphere = world.push((
    Transform::default(),
    mesh,
    material,
    animation_set
));

// Handle user input to control animation
if is_key_down(&event, VirtualKeyCode::Space) {
    add_animation(
        world,
        resources,
        sphere,
        AnimationId::Test,
        1.0,
        None,
        true,
    );
}
```

The example supports:
- Starting/stopping animations with Space
- Changing animation speed with F/H/V keys
- Stepping through animations with arrow keys
- Chaining multiple animations with the D key

Sources: [examples/animation/main.rs:153-154](), [examples/animation/main.rs:166-207]()

## Advanced Features

### Animation Blending

The animation system supports blending multiple animations when the target component implements a blend method. This is particularly useful for smooth transitions between animations.

### Deferred Animations

Animations can be started with delays or set to begin after other animations complete:

```rust
// Start second animation after first animation
control_set.add_deferred_animation(
    AnimationId::Rotate,
    &animation,
    EndControl::Normal,
    rate,
    AnimationCommand::Start,
    AnimationId::Translate,
    DeferStartRelation::End,
);

// Start third animation partway through second animation
control_set.add_deferred_animation(
    AnimationId::Scale,
    &animation,
    EndControl::Normal,
    rate,
    AnimationCommand::Start,
    AnimationId::Rotate,
    DeferStartRelation::Start(0.666),
);
```

Sources: [examples/animation/main.rs:189-206](), [amethyst_animation/src/resources.rs:656-665]()

### Animation End Control

The animation system provides several options for what happens when an animation ends:

```rust
enum EndControl {
    // Loop a specific number of times (None = infinite)
    Loop(Option<u32>),
    // Return to rest state when done
    Normal,
    // Remain at the final frame
    Stay,
}
```

Sources: [amethyst_animation/src/resources.rs:330-338]()

---

# Page: Animation Components and Resources

# Animation Components and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_animation/src/bundle.rs
- amethyst_animation/src/lib.rs
- amethyst_animation/src/material.rs
- amethyst_animation/src/resources.rs
- amethyst_animation/src/skinning/resources.rs
- amethyst_animation/src/skinning/systems.rs
- amethyst_animation/src/sprite.rs
- amethyst_animation/src/systems/control.rs
- amethyst_animation/src/systems/mod.rs
- amethyst_animation/src/systems/sampling.rs
- amethyst_animation/src/transform.rs
- amethyst_animation/src/util.rs

</details>



This document describes the core components and resources that form the animation system in Amethyst. It details the data structures that define animations, how they are organized, and how they interact with entities in the entity-component-system (ECS) architecture. For information about animation control and sampling systems, see [Animation Control and Sampling](#7.2).

## Animation System Overview

The animation system in Amethyst is designed to provide flexible and powerful animation capabilities for game entities. It supports various animation types, including transform animations (position, rotation, scale), sprite animations, material property animations, and skinned mesh animations.

```mermaid
flowchart TD
    subgraph "Animation Components & Resources"
        A["AnimationSampling Trait"] --> B["Sampler"]
        B --> C["Animation"]
        C --> D["AnimationSet"]
        
        E["ControlState"] --- F["AnimationCommand"]
        F --> G["AnimationControl"]
        G --> H["AnimationControlSet"]
        
        I["SamplerControl"] --> J["SamplerControlSet"]
        
        K["AnimationHierarchy"] --> C
        L["RestState"] --- K
    end
    
    subgraph "Component Types"
        M["Transform"]
        N["SpriteRender"]
        O["Material"]
        P["Joint/Skin"]
    end
    
    A --> M
    A --> N
    A --> O
    A --> P
```

Sources:
- [amethyst_animation/src/resources.rs:1-288]()
- [amethyst_animation/src/lib.rs:1-47]()

The animation system revolves around a few key concepts:
1. **Samplers** define how to interpolate between keyframes for a specific property
2. **Animations** group samplers into logical units that animate an entity or hierarchy
3. **Control Components** manage the playback state of animations
4. **Hierarchy Components** define relationships between animated entities

## Core Animation Data Structures

### AnimationSampling Trait

The `AnimationSampling` trait is the foundation of the animation system. It defines how animations can be applied to a component type.

```mermaid
classDiagram
    class AnimationSampling {
        <<trait>>
        +type Primitive
        +type Channel
        +apply_sample(channel, data, buffer)
        +current_sample(channel)
        +default_primitive(channel)
        +blend_method(channel)
    }
    
    class Transform {
        implements AnimationSampling
        +Primitive: SamplerPrimitive~f32~
        +Channel: TransformChannel
    }
    
    class SpriteRender {
        implements AnimationSampling
        +Primitive: SpriteRenderPrimitive
        +Channel: SpriteRenderChannel
    }
    
    class Material {
        implements AnimationSampling
        +Primitive: MaterialPrimitive
        +Channel: MaterialChannel
    }
```

Sources:
- [amethyst_animation/src/resources.rs:30-57]()
- [amethyst_animation/src/transform.rs:34-81]()
- [amethyst_animation/src/sprite.rs:82-135]()
- [amethyst_animation/src/material.rs:117-178]()

The `AnimationSampling` trait requires implementing types to define:
- **Primitive**: The data type used for interpolation (e.g., vectors, quaternions)
- **Channel**: An independent property that can be animated (e.g., translation, rotation)
- **Functions**: Methods for applying samples, retrieving current values, and defining blend behavior

### Sampler

A `Sampler` defines a single animation for a specific channel property.

```rust
pub struct Sampler<T> where T: InterpolationPrimitive {
    pub input: Vec<f32>,              // Timestamps for keyframes
    pub output: Vec<T>,               // Values at each keyframe
    pub function: InterpolationFunction<T>,  // How to interpolate
}
```

Sources:
- [amethyst_animation/src/resources.rs:60-90]()

Samplers contain:
- **input**: A time sequence defining when keyframes occur
- **output**: The actual values at each keyframe
- **function**: The interpolation method (Linear, Step, Spline, etc.)

### Animation

An `Animation` combines multiple samplers to animate different aspects of an entity or entity hierarchy.

```rust
pub struct Animation<T> where T: AnimationSampling {
    pub nodes: Vec<(usize, T::Channel, Handle<Sampler<T::Primitive>>)>,
}
```

Sources:
- [amethyst_animation/src/resources.rs:232-286]()

Animations contain:
- **nodes**: A collection of (node_index, channel, sampler) tuples that define what properties to animate on which entities

### AnimationHierarchy

The `AnimationHierarchy` maps node indices to entities, defining which entities should be animated by each part of an animation.

```rust
pub struct AnimationHierarchy<T> {
    pub nodes: FnvHashMap<usize, Entity>,
    m: marker::PhantomData<T>,
}
```

Sources:
- [amethyst_animation/src/resources.rs:129-189]()

An `AnimationHierarchy` is required when animating multiple related entities (like a skeletal hierarchy). For single-entity animations, a fallback is automatically created.

### RestState

The `RestState` stores the initial state of a component before animation, used for returning to the original state after animation completes.

```rust
pub struct RestState<T> where T: AnimationSampling + Clone {
    state: T,
}
```

Sources:
- [amethyst_animation/src/resources.rs:103-124]()

## Animation Control Components

These components manage the playback and state of animations at runtime.

### AnimationControl

`AnimationControl` represents a single animation instance that is actively running on an entity.

```rust
pub struct AnimationControl<T> where T: AnimationSampling {
    pub animation: Handle<Animation<T>>,
    pub id: u64,
    pub end: EndControl,
    pub state: ControlState,
    pub command: AnimationCommand<T>,
    pub rate_multiplier: f32,
}
```

Sources:
- [amethyst_animation/src/resources.rs:612-655]()

### AnimationControlSet

`AnimationControlSet` manages multiple animations on a single entity, handling animation blending and transitions.

```rust
pub struct AnimationControlSet<I, T> where T: AnimationSampling {
    pub animations: Vec<(I, AnimationControl<T>)>,
    pub(crate) deferred_animations: Vec<DeferredStart<I, T>>,
}
```

Sources:
- [amethyst_animation/src/resources.rs:687-872]()

The control set allows:
- Starting/stopping animations with specific identifiers
- Pausing/resuming animations
- Setting animation playback rates
- Controlling animation transitions

### AnimationSet

`AnimationSet` stores references to all animations that can be played on an entity, mapping identifiers to animation assets.

```rust
pub struct AnimationSet<I, T> where I: Eq + Hash, T: AnimationSampling {
    pub animations: FnvHashMap<I, Handle<Animation<T>>>,
}
```

Sources:
- [amethyst_animation/src/resources.rs:880-925]()

## Sampler Control Components

### SamplerControl

`SamplerControl` represents a single running sampler for a specific channel.

```rust
pub struct SamplerControl<T> where T: AnimationSampling {
    pub control_id: u64,
    pub channel: T::Channel,
    pub blend_weight: f32,
    pub sampler: Handle<Sampler<T::Primitive>>,
    pub state: ControlState,
    pub end: EndControl,
    pub after: T::Primitive,
    pub rate_multiplier: f32,
}
```

Sources:
- [amethyst_animation/src/resources.rs:346-366]()

### SamplerControlSet

`SamplerControlSet` manages all active samplers for a specific component.

```rust
pub struct SamplerControlSet<T> where T: AnimationSampling {
    pub samplers: Vec<SamplerControl<T>>,
}
```

Sources:
- [amethyst_animation/src/resources.rs:377-547]()

The `SamplerControlSet` handles:
- Tracking active samplers
- Blending between multiple samples
- Managing sampler states (play, pause, abort)

## Animation State Management

```mermaid
stateDiagram-v2
    [*] --> Requested: Create animation
    Requested --> Running: Start
    Running --> Paused: Pause
    Paused --> Running: Unpause
    Running --> Done: Complete/End
    Running --> Abort: Abort
    Paused --> Abort: Abort
    Abort --> [*]: Remove
    Done --> [*]: Remove
    
    note right of Running
        Running tracks elapsed time
        and can be controlled with:
        - Step
        - SetInputValue
        - SetBlendWeights
    end note
```

Sources:
- [amethyst_animation/src/resources.rs:298-327]()
- [amethyst_animation/src/resources.rs:584-604]()
- [amethyst_animation/src/systems/control.rs:296-385]()

### ControlState

`ControlState` defines the current state of an animation or sampler.

```rust
pub enum ControlState {
    Requested,                 // Animation was just requested
    Deferred(Duration),        // Start was deferred
    Running(Duration),         // Animation is running with accumulated time
    Paused(Duration),          // Animation is paused at specific time
    Abort,                     // Animation should be terminated
    Done,                      // Animation is completed
}
```

Sources:
- [amethyst_animation/src/resources.rs:298-327]()

### AnimationCommand

`AnimationCommand` specifies the next action to perform on an animation.

```rust
pub enum AnimationCommand<T> where T: AnimationSampling {
    Start,                     // Start or unpause animation
    Step(StepDirection),       // Move one step forward/backward
    SetInputValue(f32),        // Set position in animation
    SetBlendWeights(Vec<(usize, T::Channel, f32)>),  // Set blend weights
    Pause,                     // Pause animation
    Abort,                     // Terminate animation
    Init,                      // Initialize without starting
}
```

Sources:
- [amethyst_animation/src/resources.rs:584-604]()

### EndControl

`EndControl` determines what happens when an animation reaches its end.

```rust
pub enum EndControl {
    Loop(Option<u32>),         // Loop N times or infinitely
    Normal,                    // Return to rest state
    Stay,                      // Stay at last frame
}
```

Sources:
- [amethyst_animation/src/resources.rs:330-338]()

## Component-Specific Animation Types

Amethyst provides implementations of `AnimationSampling` for various component types:

### Transform Animations

```mermaid
flowchart TD
    A["TransformChannel"] --> |"Types"| B["Translation"]
    A --> |"Types"| C["Rotation"]
    A --> |"Types"| D["Scale"]
    
    E["Transform Component"] --- F["AnimationSampling Implementation"]
    F --> G["SamplerPrimitive~f32~"]
    F --> A
```

Sources:
- [amethyst_animation/src/transform.rs:16-81]()

The `Transform` component can be animated on three channels:
- **Translation**: Position in 3D space
- **Rotation**: Orientation in 3D space using quaternions
- **Scale**: Size in 3D space

### Sprite Animations

```mermaid
flowchart TD
    A["SpriteRenderChannel"] --> |"Types"| B["SpriteSheet"]
    A --> |"Types"| C["SpriteIndex"]
    
    D["SpriteRender Component"] --- E["AnimationSampling Implementation"]
    E --> F["SpriteRenderPrimitive"]
    F --> |"Types"| G["SpriteSheet Handle"]
    F --> |"Types"| H["SpriteIndex usize"]
    E --> A
```

Sources:
- [amethyst_animation/src/sprite.rs:15-135]()

The `SpriteRender` component can be animated on two channels:
- **SpriteSheet**: Changing the active sprite sheet
- **SpriteIndex**: Changing the sprite within a sprite sheet (common for frame animations)

### Material Animations

```mermaid
flowchart TD
    A["MaterialChannel"] --> |"Types"| B["Texture Channels"]
    A --> |"Types"| C["UvOffset"]
    
    D["Material Component"] --- E["AnimationSampling Implementation"]
    E --> F["MaterialPrimitive"]
    F --> |"Types"| G["Texture Handle"]
    F --> |"Types"| H["UV Offset Coords"]
    E --> A
```

Sources:
- [amethyst_animation/src/material.rs:15-178]()

The `Material` component can be animated on several channels:
- **Texture channels**: Changing textures (albedo, emission, normal, etc.)
- **UvOffset**: Changing texture coordinates

### Skinning Components

```mermaid
flowchart TD
    A["Joint"] --- B["Entity + Transform"]
    A --> C["skins: Vec<Entity>"]
    
    D["Skin"] --> E["joints: Vec<Entity>"]
    D --> F["meshes: Vec<Entity>"]
    D --> G["bind_shape_matrix: Matrix4<f32>"]
    D --> H["inverse_bind_matrices: Vec<Matrix4<f32>>"]
    D --> I["joint_matrices: Vec<Matrix4<f32>>"]
```

Sources:
- [amethyst_animation/src/skinning/resources.rs:13-96]()

Skinned mesh animations use two special components:
- **Joint**: Attached to entities that serve as joints in a skeleton
- **Skin**: Defines the relationship between joints and meshes, containing the matrices needed for skinning

## Animation Blend Methods

Amethyst supports blending between multiple animations running simultaneously:

```rust
pub enum BlendMethod {
    Linear, // Simple linear blending
}
```

Each animation sampling implementation can specify if and how its channels can be blended. For example:
- Transform allows linear blending on all channels
- Sprite and Material animations do not support blending

Sources:
- [amethyst_animation/src/resources.rs:25-29]()
- [amethyst_animation/src/transform.rs:78-80]()
- [amethyst_animation/src/sprite.rs:132-134]()
- [amethyst_animation/src/material.rs:175-177]()

## Using Animation Components

Here's a typical workflow for setting up and using animations:

1. **Create Samplers** for each property to animate
2. **Create Animations** combining samplers for different channels
3. **Create AnimationSet** to organize animations by identifier
4. **Set up AnimationHierarchy** if animating multiple entities
5. **Use AnimationControlSet** at runtime to play, pause and manage animations

```mermaid
flowchart LR
    subgraph "Setup Phase"
        A["Create Samplers"] --> B["Create Animations"]
        B --> C["Create AnimationSet"]
        C --> D["Set up AnimationHierarchy"]
    end
    
    subgraph "Runtime Phase"
        E["Get/Create AnimationControlSet"] --> F["Add Animation"]
        F --> G["Control Animation"]
        G --> H["Blend Multiple Animations"]
    end
    
    D --> E
```

Sources:
- [amethyst_animation/src/lib.rs:18-40]()
- [amethyst_animation/src/util.rs:27-49]()

The `get_animation_set` utility function helps obtain or create an animation control set for an entity, making it easy to start controlling animations:

```rust
let animation_set = get_animation_set::<AnimationId, Transform, _>(
    world, 
    buffer, 
    entity
);
```

## Relation to Animation Bundles

The animation components interact with systems provided by animation bundles:

```mermaid
flowchart TD
    A["AnimationBundle"] --> B["SamplingBundle"]
    B --> C["SamplerInterpolationSystem"]
    A --> D["AnimationControlSystem"]
    E["VertexSkinningBundle"] --> F["VertexSkinningSystem"]
    
    G["AnimationControlSet"] --> D
    D --> H["SamplerControlSet"]
    H --> C
    C --> I["Components (Transform, etc.)"]
    
    J["Joint/Skin"] --> F
    F --> K["Mesh Vertices"]
```

Sources:
- [amethyst_animation/src/bundle.rs:29-102]()
- [amethyst_animation/src/systems/control.rs:21-218]()
- [amethyst_animation/src/systems/sampling.rs:30-75]()
- [amethyst_animation/src/skinning/systems.rs:22-133]()

The bundles register systems that operate on the animation components:
- **SamplerInterpolationSystem**: Uses samplers to interpolate between keyframes
- **AnimationControlSystem**: Manages animation state and controls
- **VertexSkinningSystem**: Applies skeletal animation to mesh vertices

---

# Page: Animation Control and Sampling

# Animation Control and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_animation/src/bundle.rs
- amethyst_animation/src/lib.rs
- amethyst_animation/src/material.rs
- amethyst_animation/src/resources.rs
- amethyst_animation/src/skinning/resources.rs
- amethyst_animation/src/skinning/systems.rs
- amethyst_animation/src/sprite.rs
- amethyst_animation/src/systems/control.rs
- amethyst_animation/src/systems/mod.rs
- amethyst_animation/src/systems/sampling.rs
- amethyst_animation/src/transform.rs
- amethyst_animation/src/util.rs
- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



This page documents the animation control and sampling systems in Amethyst, which enable time-based interpolation of component attributes. These systems allow for keyframe animation of various properties like transform, materials, and sprites. For information about animation data structures and resources, see [Animation Components and Resources](#7.1).

## Core Architecture

The animation system in Amethyst is built around two primary systems: `AnimationControlSystem` and `SamplerInterpolationSystem`. These systems work together to control animation playback and apply interpolated values to components.

```mermaid
flowchart TD
    A["AnimationBundle<I, T>"] --> B["AnimationControlSystem<I, T>"]
    A --> C["SamplingBundle<T>"]
    C --> D["SamplerInterpolationSystem<T>"]

    B --> E["Animation State Management"]
    B --> F["Animation Command Processing"]
    B --> G["Animation Sequence Control"]

    D --> H["Value Interpolation"]
    D --> I["Component Updates"]
    
    J["Component T"] --> I
    K["AnimationControlSet<I, T>"] --> B
    L["SamplerControlSet<T>"] --> D
    
    M["Animation<T>"] --> B
    N["Sampler<T::Primitive>"] --> D

    B -- "creates" --> L
    L -- "used by" --> D
```

Sources: [amethyst_animation/src/bundle.rs](), [amethyst_animation/src/systems/control.rs](), [amethyst_animation/src/systems/sampling.rs]()

### Animation Control Flow

The animation system's execution follows a specific flow, where the control system manages animation states and the sampling system applies interpolated values to components.

```mermaid
sequenceDiagram
    participant App as Application
    participant ACS as AnimationControlSystem
    participant SIS as SamplerInterpolationSystem
    participant Entity as Entity Components

    App->>ACS: Control commands (start, pause, etc.)
    ACS->>ACS: Process animation states
    ACS->>Entity: Create/update SamplerControlSet
    
    SIS->>Entity: Read SamplerControlSet
    SIS->>SIS: Interpolate values
    SIS->>Entity: Apply interpolated values
    
    Note over ACS,SIS: Next frame
```

Sources: [amethyst_animation/src/systems/control.rs:43-67](), [amethyst_animation/src/systems/sampling.rs:30-76]()

## Animation Control System

The `AnimationControlSystem` manages animation states and processes animation commands. It's responsible for:

1. Starting and stopping animations
2. Pausing and resuming animations
3. Managing animation sequences
4. Handling animation timing and looping

### Animation States

Each animation in the system can be in one of the following states:

| State | Description |
|-------|-------------|
| `Requested` | Animation has been requested but not started yet |
| `Deferred` | Animation start is deferred until certain conditions are met |
| `Running` | Animation is actively playing |
| `Paused` | Animation is paused |
| `Abort` | Animation is requested to abort |
| `Done` | Animation has completed |

Sources: [amethyst_animation/src/resources.rs:298-313]()

### Animation Commands

The system processes the following animation commands:

| Command | Description |
|---------|-------------|
| `Start` | Start or resume the animation |
| `Pause` | Pause the animation |
| `Step` | Step forward/backward to a specific frame |
| `SetInputValue` | Set a specific interpolation time |
| `SetBlendWeights` | Set blend weights for animation channels |
| `Abort` | Abort the animation |
| `Init` | Initialize the animation without starting it |

Sources: [amethyst_animation/src/resources.rs:585-604]()

### Deferred Animations

The system supports deferring animation starts based on other animations:

```mermaid
flowchart LR
    A["Animation A"] --> B["Animation B (Start after A)"]
    A --> C["Animation C (Start during A at time t)"]
    
    subgraph "Defer Relations"
        D["Start(t)"] --> E["Start animation after time t of parent"]
        F["End"] --> G["Start animation when parent ends"]
    end
```

Sources: [amethyst_animation/src/resources.rs:658-664](), [amethyst_animation/src/systems/control.rs:135-176]()

## Sampling and Interpolation

The `SamplerInterpolationSystem` handles the interpolation of animation values and applies them to components. It:

1. Reads the current sample time from the animation control
2. Interpolates values based on keyframes and interpolation function
3. Applies the interpolated values to target components
4. Handles blending between multiple animations

### Interpolation Functions

The system supports various interpolation functions from the `minterpolate` crate:

| Function | Description |
|----------|-------------|
| Linear | Linear interpolation between keyframes |
| Step | No interpolation, jumps between keyframes |
| Spherical Linear | Interpolation for rotations |
| Catmull Rom Spline | Smooth curve through keyframes |
| Cubic Spline | Cubic spline interpolation |

Sources: [amethyst_animation/src/resources.rs:76-90]()

### Blending Animations

The system can blend multiple animations affecting the same component:

```mermaid
flowchart TD
    A["Animation 1 (weight: w1)"] --> C["Blend Method"]
    B["Animation 2 (weight: w2)"] --> C
    C --> D["Apply to Component"]
    
    subgraph "Blend Methods"
        E["Linear: weighted average"]
    end
```

Sources: [amethyst_animation/src/resources.rs:25-29](), [amethyst_animation/src/systems/sampling.rs:52-75]()

## Animation Hierarchies

For complex objects made up of multiple entities, the animation system uses `AnimationHierarchy` to map node indices to entities:

```mermaid
flowchart TD
    A["AnimationHierarchy<T>"] --> B["Entity Map: node_index -> Entity"]
    C["Animation<T>"] --> D["(node_index, channel, sampler)"]
    D --> E["Determines which entity and component property to animate"]
    
    subgraph "Example Hierarchy"
        F["0: Root Entity"] --> G["1: Child Entity A"]
        F --> H["2: Child Entity B"]
        G --> I["3: Grandchild Entity"]
    end
```

Sources: [amethyst_animation/src/resources.rs:129-189](), [amethyst_animation/src/lib.rs:16-36]()

## Using the Animation System

### Setting Up Animations

To use the animation system, you need to:

1. Create `Sampler`s defining keyframes and interpolation
2. Create `Animation`s linking samplers to node indices and channels
3. Add `AnimationSet`s to entities containing available animations
4. Add the `AnimationBundle` to your game data

```mermaid
flowchart LR
    A["Create Sampler"] --> B["Create Animation"]
    B --> C["Create AnimationSet"]
    C --> D["Add to Entity"]
    E["Add AnimationBundle"] --> F["Game Systems"]
```

Sources: [examples/animation/main.rs:129-153]()

### Controlling Animations

Once set up, you can control animations through `AnimationControlSet`:

| Method | Description |
|--------|-------------|
| `add_animation` | Add an animation with specified end condition and rate |
| `start` | Start an animation |
| `pause` | Pause an animation |
| `toggle` | Toggle between play/pause |
| `step` | Step forward/backward |
| `set_rate` | Change animation speed |
| `abort` | Abort the animation |

Sources: [amethyst_animation/src/resources.rs:709-872](), [examples/animation/main.rs:166-207]()

### Animation Command Flow

The control flow for processing animation commands:

```mermaid
flowchart TD
    A["Animation Command"] --> B{"Command Type"}
    
    B -->|"Start"| C["Initialize or Resume Animation"]
    B -->|"Pause"| D["Pause Animation"]
    B -->|"Step"| E["Move to Next/Previous Frame"]
    B -->|"SetInputValue"| F["Set Time Position"]
    B -->|"Abort"| G["Stop and Clean Up"]
    
    C --> H{"Animation State"}
    H -->|"Requested/Deferred"| I["Create SamplerControl"]
    H -->|"Running"| J["Update Time"]
    H -->|"Paused"| K["Change to Running"]
    
    I --> L["Apply to Components"]
    J --> L
    K --> L
```

Sources: [amethyst_animation/src/systems/control.rs:264-386]()

## Supported Animation Types

The animation system can animate various component types through channel implementations:

| Component | Channels | Description |
|-----------|----------|-------------|
| `Transform` | Translation, Rotation, Scale | Animate position, orientation, and size |
| `Material` | Textures, UvOffset | Animate material properties |
| `SpriteRender` | SpriteSheet, SpriteIndex | Animate sprite selection |

Sources: [amethyst_animation/src/transform.rs:18-25](), [amethyst_animation/src/material.rs:85-100](), [amethyst_animation/src/sprite.rs:67-73]()

## Animation End Conditions

The system supports different behaviors when an animation reaches its end:

| End Condition | Behavior |
|---------------|----------|
| `Loop(None)` | Loop indefinitely |
| `Loop(Some(n))` | Loop n times |
| `Normal` | Return to rest state |
| `Stay` | Stay at the last frame |

Sources: [amethyst_animation/src/resources.rs:329-338](), [amethyst_animation/src/systems/sampling.rs:105-140]()

## Animation System Initialization

To add the animation system to your game, use the appropriate bundle:

```mermaid
flowchart TD
    A["Game Builder"] --> B["Add AnimationBundle<I, T>"]
    B --> C["Builds AnimationControlSystem<I, T>"]
    B --> D["Builds SamplerInterpolationSystem<T>"]
    
    E["Game Loop"] --> F["Update Animation Systems"]
    F --> G["Apply to Components"]
```

Sources: [amethyst_animation/src/bundle.rs:80-102](), [examples/animation/main.rs:327-331]()

## Example: Animated Entity

The following shows the lifecycle of an animated entity:

```mermaid
stateDiagram-v2
    [*] --> Entity: Create Entity
    Entity --> WithAnimation: Add AnimationSet
    WithAnimation --> RequestedAnimation: Call add_animation
    RequestedAnimation --> RunningAnimation: Process Command
    RunningAnimation --> PausedAnimation: Pause
    PausedAnimation --> RunningAnimation: Resume
    RunningAnimation --> CompletedAnimation: End Reached
    CompletedAnimation --> [*]: Clean Up
    RunningAnimation --> AbortedAnimation: Abort
    AbortedAnimation --> [*]: Clean Up
```

Sources: [examples/animation/main.rs:296-307](), [amethyst_animation/src/systems/control.rs:298-382]()

## Performance Considerations

When working with the animation system, consider:

- Keep the number of animated entities reasonable
- Use appropriate interpolation functions for your needs
- Consider using animation LOD (Level of Detail) for distant objects
- Prefer fewer, more complex animations over many small ones

Sources: [amethyst_animation/src/systems/control.rs:1-219](), [amethyst_animation/src/systems/sampling.rs:1-100]()

---

# Page: Game Entities

# Game Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/named.rs
- amethyst_core/src/transform/bundle.rs
- amethyst_core/src/transform/components/mod.rs
- amethyst_core/src/transform/components/parent.rs
- amethyst_core/src/transform/components/transform.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- rustfmt.toml

</details>



This page explains the fundamental building blocks of games in Amethyst: entities and their components, with a focus on positioning and hierarchical relationships. For information about working with entity systems, see [Entity Component System](#2.1).

## What are Game Entities?

In Amethyst, game entities are the basic objects that exist in your game world. They follow the Entity Component System (ECS) architecture pattern, where:

- **Entities** are simple identifiers or containers
- **Components** are data attached to entities
- **Systems** process entities with specific components

This separation allows for flexible game object composition and efficient processing.

```mermaid
graph TD
    subgraph "Core Entity Concepts"
        E["Entity"] --- C["Components"]
        E --- H["Hierarchies"]
        
        C --- C1["Transform"]
        C --- C2["Named"]
        C --- C3["Parent/Children"]
        C --- C4["Game-specific<br>Components"]
        
        H --- H1["Parent-Child<br>Relationships"]
        H --- H2["Transform<br>Inheritance"]
    end
```

Sources: [amethyst_core/src/transform/components/transform.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/parent.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/parent.rs), [amethyst_core/src/named.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/named.rs)

## Creating and Managing Entities

Entities in Amethyst are created and managed through the `World` class. The `World` stores all the entities and their components.

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant World as "World"
    participant Entity as "Entity"
    participant Components as "Components"
    
    Game->>World: Create entity
    World->>Entity: Create with unique ID
    World-->>Game: Return entity
    Game->>World: Add components to entity
    World->>Components: Store components
    World->>Components: Associate with entity
    
    Game->>World: Fetch entities with component
    World->>Components: Query for entities
    Components-->>Game: Return matching entities
    
    Game->>World: Delete entity
    World->>Components: Remove all components
    World->>Entity: Remove entity
```

The basic operations with entities are:

### Creating Entities

```rust
// Create an entity with components
let entity = world.push((
    Transform::default(),
    Named::new("Player"),
));
```

### Adding Components to Entities

```rust
// Add a component to an existing entity
let component = MyComponent;
write_storage.insert(entity, component);
```

### Querying Entities with Components

```rust
// Iterate over all entities with specific components
for (entity, transform, named) in (&entities, &transforms, &names).join() {
    println!("Entity {} is at position {:?}", named.0, transform.translation());
}
```

### Removing Entities

```rust
// Remove an entity
entities.delete(entity);
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:245-252](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/concepts/system.md:166-173](https://github.com/amethyst/amethyst/blob/master/book/src/concepts/system.md)

## Core Entity Components

### Transform Component

The `Transform` component is fundamental for positioning entities in space. It handles:

- Translation (position)
- Rotation
- Scale
- Local and global space transformations

```mermaid
classDiagram
    class Transform {
        +isometry: Isometry3~f32~
        +scale: Vector3~f32~
        +global_matrix: Matrix4~f32~
        +parent_matrix: Matrix4~f32~
        +new(position, rotation, scale)
        +set_translation(position)
        +translation() Vector3~f32~
        +set_rotation(rotation)
        +rotation() UnitQuaternion~f32~
        +move_forward(amount)
        +move_right(amount)
        +move_up(amount)
        +prepend_translation(translation)
        +append_translation(translation)
        +concat(other) Transform
    }
```

The Transform component encapsulates:
- Position in 3D space via translation vector
- Orientation via quaternion rotation
- Size via scale vector
- Hierarchical relationships via matrices

Key transformation operations:
- **Translation**: Moving an entity in space
- **Rotation**: Changing an entity's orientation
- **Scaling**: Resizing an entity
- **Concatenation**: Combining transformations

Sources: [amethyst_core/src/transform/components/transform.rs:17-57](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/transform.rs:59-586](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs)

### Named Component

The `Named` component gives a name to an entity, making it easier to identify and work with.

```rust
// Create an entity with a name
world.push((
    Transform::default(),
    Named::new("Player"),
));
```

Sources: [amethyst_core/src/named.rs:5-74](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/named.rs)

## Entity Hierarchies

Amethyst supports hierarchical relationships between entities through the `Parent` and `Children` components.

```mermaid
graph TD
    subgraph "Entity Hierarchy Example"
        Root["Root Entity<br>Transform: (0,0,0)"] --- Child1["Child Entity 1<br>Transform: (1,0,0)<br>Global: (1,0,0)"]
        Root --- Child2["Child Entity 2<br>Transform: (0,1,0)<br>Global: (0,1,0)"]
        Child1 --- Grandchild["Grandchild Entity<br>Transform: (0,0,1)<br>Global: (1,0,1)"]
    end
```

When entities are in a hierarchy:

1. A child entity has a `Parent` component pointing to its parent
2. A parent entity has a `Children` component containing references to its children
3. Transform changes are propagated through the hierarchy

Creating a parent-child relationship:

```rust
// Create parent and child entities
let parent = world.push((Transform::default(), Named::new("Parent")));
let child = world.push((Transform::default(), Named::new("Child"), Parent(parent)));
```

The transform system automatically updates the global transformations based on the parent-child relationships, ensuring that:

1. Children move, rotate, and scale with their parents
2. Children's local transformations are relative to their parent's space
3. Changes to a parent cascade to all its children

Sources: [amethyst_core/src/transform/components/parent.rs:7-21](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/parent.rs), [amethyst_core/src/transform/bundle.rs:15-29](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/bundle.rs)

## Transform System

The `TransformBundle` includes multiple systems that work together to manage entity transformations and hierarchies:

```mermaid
flowchart TD
    subgraph "TransformBundle Systems"
        MPS["MissingPreviousParentSystem"] --> PUS["ParentUpdateSystem"]
        PUS --> TS["TransformSystem"]
    end
    
    subgraph "System Responsibilities"
        MPS -.- MPS1["Handles detached entities"]
        PUS -.- PUS1["Updates parent-child relationships"]
        TS -.- TS1["Calculates global transforms"]
        TS -.- TS2["Propagates changes through hierarchy"]
    end
```

The transform systems handle:

1. **MissingPreviousParentSystem**: Tracks when entities have been detached from their parent
2. **ParentUpdateSystem**: Updates parent-child relationships when they change
3. **TransformSystem**: Calculates the global transformations for all entities based on their local transformations and any parent-child relationships

Adding the transform systems to your game:

```rust
let game_data = DispatcherBuilder::default()
    .add_bundle(TransformBundle::new())?;
```

Sources: [amethyst_core/src/transform/bundle.rs:15-29](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/bundle.rs), [amethyst_core/src/transform/components/mod.rs:1-12](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/mod.rs)

## Practical Example: Creating Game Entities

Here's an example from the Pong tutorial showing how entities are created in practice:

```mermaid
graph TD
    subgraph "Pong Game Entities"
        Camera["Camera Entity"]
        LeftPaddle["Left Paddle Entity"]
        RightPaddle["Right Paddle Entity"]
        Ball["Ball Entity"]
        Score["Score Entities"]
    end
    
    subgraph "Components"
        Camera --- C1["Camera"]
        Camera --- C2["Transform"]
        
        LeftPaddle --- P1["Paddle<Side::Left>"]
        LeftPaddle --- P2["Transform"]
        LeftPaddle --- P3["SpriteRender"]
        
        RightPaddle --- R1["Paddle<Side::Right>"]
        RightPaddle --- R2["Transform"]
        RightPaddle --- R3["SpriteRender"]
        
        Ball --- B1["Ball"]
        Ball --- B2["Transform"]
        Ball --- B3["SpriteRender"]
        
        Score --- S1["UiTransform"]
        Score --- S2["UiText"]
    end
```

Creating a camera entity:

```rust
fn initialize_camera(world: &mut World) {
    let mut transform = Transform::default();
    transform.set_translation_xyz(ARENA_WIDTH * 0.5, ARENA_HEIGHT * 0.5, 1.0);

    world.push((Camera::standard_2d(ARENA_WIDTH, ARENA_HEIGHT), transform));
}
```

Creating paddle entities:

```rust
fn initialize_paddles(world: &mut World, sprite_sheet_handle: Handle<SpriteSheet>) {
    let mut left_transform = Transform::default();
    let mut right_transform = Transform::default();

    // Position the paddles
    let y = ARENA_HEIGHT / 2.0;
    left_transform.set_translation_xyz(PADDLE_WIDTH * 0.5, y, 0.0);
    right_transform.set_translation_xyz(ARENA_WIDTH - PADDLE_WIDTH * 0.5, y, 0.0);

    // Create a sprite render for the paddles
    let sprite_render = SpriteRender::new(sprite_sheet_handle, 0);

    // Create the left paddle entity
    world.push((
        sprite_render.clone(),
        Paddle::new(Side::Left),
        left_transform,
    ));

    // Create the right paddle entity
    world.push((
        sprite_render,
        Paddle::new(Side::Right),
        right_transform,
    ));
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:96-104](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/pong-tutorial/pong-tutorial-02.md:238-253](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/pong-tutorial/pong-tutorial-04.md:56-70](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-04.md)

## Common Entity Operations

Here are some common operations performed on entities:

### Moving Entities

```rust
// Move an entity
transform.prepend_translation_xyz(x, y, z);
transform.append_translation_xyz(x, y, z);

// Move in local space (relative to entity's orientation)
transform.move_forward(amount);
transform.move_right(amount);
transform.move_up(amount);
```

### Rotating Entities

```rust
// Rotate an entity
transform.prepend_rotation_x_axis(angle);
transform.append_rotation_y_axis(angle);
transform.set_rotation_euler(x, y, z);

// Make entity face a direction
transform.face_towards(target, up);
```

### Scaling Entities

```rust
// Scale an entity
transform.set_scale(Vector3::new(x, y, z));
```

Sources: [amethyst_core/src/transform/components/transform.rs:180-262](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/transform.rs:316-413](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs)

## Summary

Game entities in Amethyst use the Entity Component System architecture to create flexible, composable game objects:

1. **Entities** are identifiers created and managed via the `World`
2. **Components** like `Transform`, `Named`, `Parent`, and `Children` define an entity's behavior and relationships
3. **Systems** process entities with specific components, allowing for efficient and modular game logic
4. **Entity hierarchies** enable complex relationships between game objects
5. **The Transform system** handles positioning, rotation, and scaling of entities

Understanding game entities is fundamental to building games with Amethyst, as they form the foundation of your game world.

---

# Page: Transform System

# Transform System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/named.rs
- amethyst_core/src/transform/bundle.rs
- amethyst_core/src/transform/components/mod.rs
- amethyst_core/src/transform/components/parent.rs
- amethyst_core/src/transform/components/transform.rs
- rustfmt.toml

</details>



The Transform System in Amethyst is responsible for managing the position, rotation, and scale of game entities. It provides a hierarchical transformation system where changes to a parent entity's transform automatically propagate to its children. This system is essential for rendering, physics, spatial queries, and any feature that relies on entity positioning in the game world.

For information about creating and manipulating entity hierarchies specifically, see [Entity Hierarchies](#8.2).

## Transform Component Structure

The primary component in this system is the `Transform` component, which stores both local and global transformation data for an entity.

### Transform Component Diagram

```mermaid
classDiagram
    class "Transform" {
        +isometry: Isometry3<f32>
        +scale: Vector3<f32>
        +global_matrix: Matrix4<f32>
        +parent_matrix: Matrix4<f32>
        +translation() Vector3<f32>
        +rotation() UnitQuaternion<f32>
        +matrix() Matrix4<f32>
        +many other methods...
    }
    class "Isometry3" {
        +translation: Translation3<f32>
        +rotation: UnitQuaternion<f32>
    }
    "Transform" --> "Isometry3"
```

Sources: [amethyst_core/src/transform/components/transform.rs:17-57]()

The `Transform` component contains:
- `isometry`: Contains both position (translation) and rotation information
- `scale`: A 3D vector representing scale on each axis
- `global_matrix`: The cached global transformation matrix
- `parent_matrix`: The cached transformation matrix of the parent entity

The transformations are applied in this order: scale, then rotation, then translation.

## Hierarchical Transform System

The Transform System uses several components to manage entity hierarchies:

- `Transform`: Stores an entity's local and global transformation
- `Parent`: References an entity's parent
- `Children`: References an entity's children

### Entity Hierarchy Diagram

```mermaid
graph TD
    A["Parent Entity"] --> B["Child Entity 1"]
    A --> C["Child Entity 2"]
    
    subgraph "Parent Entity Components"
    A1["Transform"] --- A
    A2["Children"] --- A
    end
    
    subgraph "Child Entity 1 Components"
    B1["Transform"] --- B
    B2["Parent"] --- B
    end
    
    subgraph "Child Entity 2 Components"
    C1["Transform"] --- C
    C2["Parent"] --- C
    end
    
    A2 -.-> B
    A2 -.-> C
    B2 -.-> A
    C2 -.-> A
```

Sources: [amethyst_core/src/transform/components/parent.rs:7-21](), [amethyst_core/src/transform/components/transform.rs:17-57]()

## Transform System Bundle

The `TransformBundle` registers three systems that work together to manage entity transformations:

### Transform Systems Diagram

```mermaid
flowchart LR
    TB["TransformBundle"] --> MPS["MissingPreviousParentSystem"]
    MPS --> PUS["ParentUpdateSystem"]
    PUS --> TS["TransformSystem"]
```

Sources: [amethyst_core/src/transform/bundle.rs:10-29]()

- `MissingPreviousParentSystem`: Handles tracking of hierarchy changes
- `ParentUpdateSystem`: Updates parent-child relationships when they change
- `TransformSystem`: Updates global matrices based on local transformations and parent-child relationships

## Transform Calculation Process

The TransformSystem calculates global transformations by processing entities in a specific order:

### Transform Calculation Diagram

```mermaid
flowchart TD
    A["TransformSystem Process"] --> B["Process root entities\n(entities without parents)"]
    B --> C["Set global_matrix = local_matrix for roots"]
    C --> D["Process child entities"]
    D --> E["Set child global_matrix =\nparent_global_matrix * child_local_matrix"]
    E --> F["Continue recursively for all descendants"]
```

Sources: [amethyst_core/src/transform/components/transform.rs:138-144](), [amethyst_core/src/transform/components/transform.rs:524-536]()

## Using the Transform Component

The `Transform` component provides numerous methods for manipulating an entity's position, rotation, and scale.

### Translation Methods

```
translation()               - Get the translation vector
set_translation(vec)        - Set the position
set_translation_xyz(x,y,z)  - Set position with individual coordinates
prepend_translation(vec)    - Move relative to parent's orientation
append_translation(vec)     - Move relative to local orientation
move_forward(amount)        - Move forward along local z-axis
move_right(amount)          - Move right along local x-axis
move_up(amount)             - Move up along local y-axis
```

Sources: [amethyst_core/src/transform/components/transform.rs:147-263]()

### Rotation Methods

```
rotation()                   - Get the rotation quaternion
set_rotation(quat)           - Set the rotation
set_rotation_euler(x,y,z)    - Set rotation with Euler angles (radians)
prepend_rotation_x_axis(rad) - Rotate around parent's x-axis
append_rotation_y_axis(rad)  - Rotate around local y-axis
rotate_2d(rad)               - Rotate in 2D (around z-axis)
face_towards(target, up)     - Point entity toward a target position
```

Sources: [amethyst_core/src/transform/components/transform.rs:318-413](), [amethyst_core/src/transform/components/transform.rs:124-135]()

### Scale Methods

```
scale()           - Get the scale vector
set_scale(vec)    - Set the scale
```

Sources: [amethyst_core/src/transform/components/transform.rs:88-91]()

### Matrix Methods

```
matrix()             - Get the local transformation matrix
view_matrix()        - Get inverse of local transform (for cameras)
global_view_matrix() - Get inverse of global transform (for cameras)
```

Sources: [amethyst_core/src/transform/components/transform.rs:138-144](), [amethyst_core/src/transform/components/transform.rs:551-584]()

## Code Examples

### Creating a Transform

```rust
// Default transform (identity transformation)
let transform = Transform::default();

// Specific position, rotation, and scale
let position = Translation3::new(0.0, 2.0, 4.0);
let rotation = UnitQuaternion::from_euler_angles(0.4, 0.2, 0.0);
let scale = Vector3::new(1.0, 1.0, 1.0);
let transform = Transform::new(position, rotation, scale);
```

Sources: [amethyst_core/src/transform/components/transform.rs:74-86](), [amethyst_core/src/transform/components/transform.rs:594-604]()

### Moving and Rotating an Entity

```rust
// Set absolute position
transform.set_translation_xyz(1.0, 2.0, 3.0);

// Rotate using Euler angles (radians)
transform.set_rotation_euler(0.1, 0.2, 0.3);

// Move relative to current orientation
transform.move_forward(1.0);
transform.move_right(0.5);
transform.move_up(0.5);

// Rotate around axes
transform.append_rotation_x_axis(0.1);  // Local rotation
transform.prepend_rotation_y_axis(0.2); // Parent-space rotation
transform.rotate_2d(0.3);              // 2D rotation (around z-axis)

// Look at a target
transform.face_towards(Vector3::new(10.0, 0.0, 0.0), Vector3::y_axis());
```

Sources: [amethyst_core/src/transform/components/transform.rs:229-263](), [amethyst_core/src/transform/components/transform.rs:327-413](), [amethyst_core/src/transform/components/transform.rs:124-135]()

### Adding the Transform Bundle

```rust
use amethyst::core::transform::TransformBundle;

let game_data = GameDataBuilder::default()
    .with_bundle(TransformBundle::default())?
    // Other bundles...
    ;
```

Sources: [amethyst_core/src/transform/bundle.rs:10-29]()

## Common Pitfalls and Tips

1. **Parent-Child Relationships**: Remember that changing a parent entity's transform will affect all of its children.

2. **Transform Order**: Transformations are applied in the order: scale → rotation → translation. This matches the standard order in computer graphics.

3. **Euler Angles**: When using `set_rotation_euler`, angles are specified in radians, and the rotation order is x → y → z.

4. **Local vs. Global**: Methods like `prepend_translation` work in parent space, while `append_translation` work in local space. Choose the appropriate method based on your needs.

5. **2D Games**: For 2D games, use the `rotate_2d` method for rotation, which rotates around the z-axis.

6. **Performance**: The transform system caches global matrices, so accessing `global_matrix` is efficient for repeated operations.

---

# Page: Entity Hierarchies

# Entity Hierarchies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/named.rs
- amethyst_core/src/transform/bundle.rs
- amethyst_core/src/transform/components/mod.rs
- amethyst_core/src/transform/components/parent.rs
- amethyst_core/src/transform/components/transform.rs
- rustfmt.toml

</details>



Entity hierarchies in Amethyst allow you to create parent-child relationships between entities. This is a fundamental feature for organizing game objects into logical structures such as scene graphs, character rigs, and UI layouts. This document explains how to create and manage entity hierarchies and how transformations propagate through these hierarchical structures. For details about transformations themselves, see [Transform System](#8.1).

## Core Components

Entity hierarchies in Amethyst are implemented using several key components:

```mermaid
classDiagram
    class "Transform" {
        +Isometry3~f32~ isometry
        +Vector3~f32~ scale
        +Matrix4~f32~ global_matrix
        +Matrix4~f32~ parent_matrix
        +set_translation()
        +set_rotation()
        +concat()
    }
    
    class "Parent" {
        +Entity entity
    }
    
    class "Children" {
        +Vec~Entity~ entities
    }
    
    class "PreviousParent" {
        +Option~Entity~ entity
    }
    
    "Entity" --> "Transform" : has
    "Entity" --> "Parent" : has
    "Entity" --> "Children" : has
    "Entity" --> "PreviousParent" : has temporarily
```

Sources: [amethyst_core/src/transform/components/transform.rs:37-57](), [amethyst_core/src/transform/components/parent.rs:9-11](), [amethyst_core/src/transform/components/parent.rs:19-21](), [amethyst_core/src/transform/components/mod.rs:3-7]()

### Transform

The `Transform` component defines an entity's position, rotation, and scale. It includes both local and global transformation data:

- `isometry`: Stores the local translation and rotation
- `scale`: Stores the local scale
- `global_matrix`: The calculated world-space transformation
- `parent_matrix`: The transformation matrix of the parent entity

The `Transform` component handles the mathematical operations needed to propagate transformations through the hierarchy.

Sources: [amethyst_core/src/transform/components/transform.rs:37-57]()

### Parent and Children

The `Parent` component is added to an entity to define its parent. When you add a `Parent` component to an entity, the parent entity automatically receives a `Children` component that tracks its child entities.

```mermaid
flowchart TD
    subgraph "Entity Hierarchy Example"
        A["Parent Entity"] --- B["Child Entity 1"]
        A --- C["Child Entity 2"]
        C --- D["Grandchild Entity"]
    end

    subgraph "Component Structure"
        P_A["Entity A\nHas: Transform, Children"]
        P_B["Entity B\nHas: Transform, Parent(A)"]
        P_C["Entity C\nHas: Transform, Parent(A), Children"]
        P_D["Entity D\nHas: Transform, Parent(C)"]
        
        P_A --- P_B
        P_A --- P_C
        P_C --- P_D
    end
```

Sources: [amethyst_core/src/transform/components/parent.rs:8-11](), [amethyst_core/src/transform/components/mod.rs:3-7]()

### PreviousParent

The `PreviousParent` component is a temporary component used to track changes in the hierarchy. When an entity's parent changes, this component is added to record the previous parent, allowing the system to properly update the hierarchy.

Sources: [amethyst_core/src/transform/components/parent.rs:19-21]()

## Transform Systems

Entity hierarchies in Amethyst are managed by three main systems:

```mermaid
flowchart TD
    A["TransformBundle"] --> B["MissingPreviousParentSystem"]
    A --> C["ParentUpdateSystem"]
    A --> D["TransformSystem"]
    
    B["MissingPreviousParentSystem\nDetects hierarchy changes"] --> C
    C["ParentUpdateSystem\nUpdates Children components"] --> D
    D["TransformSystem\nPropagates transformations"]
```

Sources: [amethyst_core/src/transform/bundle.rs:15-29]()

1. **MissingPreviousParentSystem**: Detects when an entity's parent has changed and adds a `PreviousParent` component when necessary.

2. **ParentUpdateSystem**: Updates the `Children` components of entities when parent-child relationships change.

3. **TransformSystem**: Calculates and propagates transformations through the hierarchy, ensuring that child entities move, rotate, and scale correctly relative to their parents.

## Creating Entity Hierarchies

To establish a parent-child relationship between entities, you need to add a `Parent` component to the child entity, referencing the parent entity:

```
// The Parent component needs the Entity ID of the parent
child_entity.add_component(Parent(parent_entity));
```

The update systems will automatically handle:
- Adding the child to the parent's `Children` component
- Propagating transformations from parent to children
- Cleaning up when hierarchies change

## Transformation Propagation

When you modify a parent entity's transform, the changes propagate to all child entities. This is handled by the `TransformSystem`.

```mermaid
flowchart TD
    A["Parent Transform\nChanged"] --> B["TransformSystem\nCalculates parent_matrix and global_matrix"]
    B --> C["Update Child Entities\nApply parent_matrix to calculate global_matrix"]
    C --> D["Child's Children\nRecursively update"]
    
    subgraph "Mathematical Process"
        E["child.global_matrix = \nchild.matrix() * parent.global_matrix"]
    end
```

Sources: [amethyst_core/src/transform/components/transform.rs:37-57](), [amethyst_core/src/transform/components/transform.rs:138-144]()

Key points about transformation propagation:

1. **Local vs. Global Transformations**: 
   - The `Transform` component stores the entity's local transformation (relative to its parent)
   - The `global_matrix` field stores the calculated world-space transformation

2. **Transformation Order**:
   - Scale is applied first, then rotation, then translation
   - This matches the standard computer graphics transformation pipeline

3. **Parent Matrix**:
   - The `parent_matrix` field caches the parent's global transformation
   - This enables efficient updates when only a child's local transform changes

Sources: [amethyst_core/src/transform/components/transform.rs:21-22](), [amethyst_core/src/transform/components/transform.rs:52-56]()

## Named Entities

While optional for hierarchy purposes, the `Named` component can be useful for debugging and identifying entities in a hierarchy:

```mermaid
classDiagram
    class "Named" {
        +Cow~'static, str~ name
        +new(name)
    }
    
    "Entity" --> "Named" : has optionally
```

Sources: [amethyst_core/src/named.rs:58-62]()

You can assign names to entities in a hierarchy to make debugging easier:

```
// Adding a name to an entity
parent_entity.add_component(Named("Parent".into()));
child_entity.add_component(Named("Child".into()));
```

## Common Use Cases

Entity hierarchies are useful in several common game development scenarios:

1. **Scene Organization**: Grouping related entities together for easier management.

2. **Character Rigs**: Creating skeletal hierarchies for character animation.

3. **UI Layouts**: Building user interfaces with nested elements.

4. **Compound Objects**: Creating complex game objects composed of multiple parts.

## Best Practices

When working with entity hierarchies in Amethyst, consider these best practices:

1. **Keep hierarchies shallow**: Deep hierarchies can impact performance due to cascading transformation updates.

2. **Be careful with scaling**: Non-uniform scaling can lead to skewing when combined with rotations in the hierarchy.

3. **Avoid frequent hierarchy changes**: Changing parent-child relationships frequently can be expensive as it requires updating multiple components.

4. **Use global matrices wisely**: When you need an entity's world position, use the cached `global_matrix` rather than recalculating the transformation chain.

5. **Avoid circular dependencies**: Ensure that your entity hierarchies don't contain circular parent-child relationships, as this will cause undefined behavior.

Sources: [amethyst_core/src/transform/components/transform.rs:565-584]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/axis.rs
- amethyst_core/src/timing.rs
- amethyst_network/src/lib.rs
- amethyst_utils/src/auto_fov.rs
- amethyst_utils/src/fps_counter.rs
- amethyst_utils/src/ortho_camera.rs
- amethyst_utils/src/removal.rs
- amethyst_utils/src/tag.rs
- amethyst_utils/src/time_destroy.rs
- examples/auto_fov/main.rs
- examples/net_client/main.rs
- examples/net_server/main.rs

</details>



The Amethyst engine provides a collection of utility systems designed to simplify common game development tasks without directly fitting into the core engine architecture. These utilities enhance the engine's capabilities with additional functionality for performance monitoring, timing, camera control, entity management, and basic networking.

## Overview of Utilities

Amethyst's utilities are organized into several categories that support different aspects of game development:

```mermaid
graph TD
    A["Amethyst Utility Systems"] --> B["Performance Monitoring"]
    A --> C["Timing Utilities"]
    A --> D["Camera Utilities"]
    A --> E["Entity Management"]
    A --> F["Networking"]
    
    B --> B1["FpsCounter"]
    B --> B2["FpsCounterSystem"]
    
    C --> C1["Stopwatch"]
    
    D --> D1["CameraOrtho"]
    D --> D2["AutoFov"]
    
    E --> E1["Removal"]
    E --> E2["DestroyAtTime"]
    E --> E3["DestroyInTime"]
    E --> E4["Tag"]
    
    F --> F1["TcpNetworkBundle"]
    F --> F2["NetworkSimulationEvent"]
```

Sources: [amethyst_utils/src/fps_counter.rs](), [amethyst_core/src/timing.rs](), [amethyst_utils/src/ortho_camera.rs](), [amethyst_utils/src/auto_fov.rs](), [amethyst_utils/src/removal.rs](), [amethyst_utils/src/time_destroy.rs](), [amethyst_utils/src/tag.rs](), [amethyst_network/src/lib.rs]()

## Performance Monitoring

### FPS Counter

The FPS Counter provides a way to measure and display frame rate performance. It consists of these key components:

```mermaid
flowchart LR
    A["Time Resource"] --> B["FpsCounterSystem"]
    B --> C["FpsCounter Resource"]
    C --> D["frame_fps()"]
    C --> E["sampled_fps()"]
    F["Game Code"] --- D
    F --- E
```

The `FpsCounter` maintains a circular buffer of recent frame times and provides two methods for measuring performance:

- `frame_fps()`: Returns the FPS of just the last frame
- `sampled_fps()`: Returns the average FPS over several frames (configurable sample size)

#### Usage Example

```rust
// Add FPS counter with default sample size (20)
resources.insert(FpsCounter::default());

// Or use the bundle (recommended)
dispatcher_builder.add_bundle(FpsCounterBundle::new());
// OR with custom sample size
dispatcher_builder.add_bundle(FpsCounterBundle::sample_size(60));

// Reading FPS values
let fps = resources.get::<FpsCounter>().unwrap();
println!("Current FPS: {}", fps.frame_fps());
println!("Average FPS: {}", fps.sampled_fps());
```

Sources: [amethyst_utils/src/fps_counter.rs:15-148]()

## Timing Utilities

### Stopwatch

The `Stopwatch` utility provides precise timing functionality for gameplay logic, animations, and performance measurements.

```mermaid
stateDiagram-v2
    [*] --> "Waiting"
    
    "Waiting" --> "Started": start()
    "Started" --> "Ended": stop()
    "Started" --> "Started": elapsed()
    "Ended" --> "Started": start()
    
    "Started" --> "Waiting": reset()
    "Ended" --> "Waiting": reset()
    
    "Waiting" --> "Started": restart()
    "Started" --> "Started": restart()
    "Ended" --> "Started": restart()
```

The `Stopwatch` is implemented as a state machine with three states:

- `Waiting`: Initial state with zero elapsed time
- `Started`: Currently counting elapsed time (accumulated + current)
- `Ended`: Stopped with a fixed elapsed time

#### Usage Example

```rust
// Create a new stopwatch
let mut watch = Stopwatch::new();

// Start measuring time
watch.start();

// ... game logic ...

// Stop measuring time
watch.stop();

// Get elapsed time
let elapsed = watch.elapsed();

// Reset the stopwatch
watch.reset();

// Restart (reset and start)
watch.restart();
```

Sources: [amethyst_core/src/timing.rs:6-73]()

## Camera Utilities

### Ortho Camera

The `CameraOrtho` component automatically adjusts orthographic camera matrices based on screen dimensions.

```mermaid
flowchart TD
    A["ScreenDimensions"] --> B["build_camera_normalize_system()"]
    B --> C["CameraOrtho Component"]
    C --> D["Camera Component"]
    
    C --> E["mode: CameraNormalizeMode"]
    C --> F["world_coordinates: CameraOrthoWorldCoordinates"]
    
    E --> E1["Lossy"]
    E --> E2["Contain"]
    
    E1 --> G["Adjust camera matrix"]
    E2 --> G
```

The `CameraOrtho` system ensures consistent world coordinates regardless of screen size and provides two scaling modes:

- `Lossy`: Adjusts only one axis, potentially showing more or less content on the stretch direction
- `Contain`: Ensures all specified world coordinates are always visible

#### Usage Example

```rust
// Create a camera with normalized coordinates (0,0 to 1,1)
world.push((
    Transform::default(),
    Camera::standard_2d(1920.0, 1080.0),
    CameraOrtho::normalized(CameraNormalizeMode::Contain),
));

// Add the system to your dispatcher
dispatcher.add_system(build_camera_normalize_system());
```

Sources: [amethyst_utils/src/ortho_camera.rs:1-265]()

### Auto FOV

The `AutoFov` component automatically adjusts perspective camera field of view based on screen aspect ratio changes.

```mermaid
flowchart LR
    A["ScreenDimensions"] --> B["AutoFovSystem"]
    B --> C["AutoFov Component"]
    C --> D["Camera Component"]
    
    C --> C1["fov_y"]
    C --> C2["z_near"]
    
    B --> B1["Recalculate perspective matrix"]
    B1 --> D
```

The `AutoFov` system maintains consistent field of view when window size changes by automatically adjusting the horizontal FOV based on screen aspect ratio.

#### Usage Example

```rust
// Create a camera with auto FOV adjustment
world.push((
    Transform::default(),
    Camera::standard_3d(width, height),
    AutoFov::default(),
));

// Add the system to your dispatcher
dispatcher.add_system(AutoFovSystem);
```

Sources: [amethyst_utils/src/auto_fov.rs:1-86](), [examples/auto_fov/main.rs:227-232]()

## Entity Management Utilities

### Removal

The `Removal<I>` component marks entities for removal based on an ID of your choice.

```mermaid
flowchart TD
    A["Entity"] --> B["Removal<I> Component"]
    C["exec_removal(id)"] --> B
    C --> D["CommandBuffer"]
    D --> E["Entity removed"]
```

This utility provides type-safe batch removal of entities with the same ID.

#### Usage Example

```rust
// Define removal ID type
enum RemovalId {
    Enemy,
    Projectile,
}

// Mark entities for removal
world.push((Removal::new(RemovalId::Enemy),));
world.push((Removal::new(RemovalId::Projectile),));

// Add removal to existing entity
add_removal_to_entity(&mut world, entity, RemovalId::Enemy);

// Remove all entities with a specific removal ID
exec_removal(&mut commands, &mut world.into(), &RemovalId::Enemy);
```

Sources: [amethyst_utils/src/removal.rs:1-87]()

### Time Destroy

These components automatically destroy entities after a specified time:

```mermaid
flowchart TD
    A["Entity"] --> B["DestroyAtTime"]
    A --> C["DestroyInTime"]
    
    D["build_destroy_at_time_system()"] --> B
    E["build_destroy_in_time_system()"] --> C
    
    F["Time Resource"] --> D
    F --> E
    
    D --> G["CommandBuffer"]
    E --> G
    
    G --> H["Entity removed"]
```

Two components are provided:

- `DestroyAtTime`: Destroys at an absolute time (based on `Time::absolute_time_seconds`)
- `DestroyInTime`: Destroys after a time interval has elapsed

#### Usage Example

```rust
// Destroy at a specific time
world.push((
    DestroyAtTime { 
        time: time.absolute_time().as_secs_f64() + 10.0 
    },
));

// Destroy after 5 seconds
world.push((
    DestroyInTime { timer: 5.0 },
));

// Add the systems to your dispatcher
dispatcher.add_system(build_destroy_at_time_system());
dispatcher.add_system(build_destroy_in_time_system());
```

Sources: [amethyst_utils/src/time_destroy.rs:1-63]()

### Tag

The `Tag<T>` component provides a type-safe way to tag entities for processing.

```mermaid
flowchart TD
    A["Entity"] --> B["Tag<T> Component"]
    C["TagFinder<T>"] --> B
    C --> D["find()"]
    D --> E["Tagged Entity"]
```

This is a zero-sized component (no memory overhead) that provides type-safe tagging using generic parameters.

#### Usage Example

```rust
// Define tag types
struct PlayerTag;
struct EnemyTag;

// Tag entities
world.push((Tag::<PlayerTag>::default(),));
world.push((Tag::<EnemyTag>::default(),));

// Find tagged entities
let player_entity = TagFinder::<PlayerTag>::find(&mut world);
```

Sources: [amethyst_utils/src/tag.rs:1-51]()

## Networking Utilities

Amethyst provides basic TCP networking utilities for client-server communication.

```mermaid
flowchart TD
    A["TcpNetworkBundle"] --> B["TransportResource"]
    A --> C["EventChannel<NetworkSimulationEvent>"]
    A --> D["NetworkSimulationTime"]
    
    B --> E["send()"]
    
    C --> F["Connect"]
    C --> G["Disconnect"]
    C --> H["Message"]
    C --> I["RecvError"]
    C --> J["SendError"]
    
    K["Game Systems"] --- E
    C --- K
```

The network utility provides:

- TCP networking with non-blocking I/O
- Event-based networking through `NetworkSimulationEvent`
- Support for both client and server implementations
- Integration with Amethyst's ECS architecture

### Basic Client Example

```rust
// Add networking bundle (client)
dispatcher_builder.add_bundle(TcpNetworkBundle::new(None, 2048));

// Send message
let server_addr = "127.0.0.1:3457".parse().unwrap();
transport_resource.send(server_addr, payload.as_bytes());

// Process network events
for event in event_channel.read(&mut reader) {
    match event {
        NetworkSimulationEvent::Message(addr, payload) => {
            // Handle message
        }
        NetworkSimulationEvent::Connect(addr) => {
            // Handle new connection
        }
        // Other event types...
    }
}
```

### Basic Server Example

```rust
// Create TCP listener
let listener = TcpListener::bind("0.0.0.0:3457")?;
listener.set_nonblocking(true)?;

// Add networking bundle (server)
dispatcher_builder.add_bundle(TcpNetworkBundle::new(Some(listener), 2048));

// Process network events
for event in event_channel.read(&mut reader) {
    match event {
        NetworkSimulationEvent::Message(addr, payload) => {
            // Handle message and respond
            transport_resource.send(*addr, response.as_bytes());
        }
        // Other event types...
    }
}
```

Sources: [amethyst_network/src/lib.rs:1-15](), [examples/net_client/main.rs:1-115](), [examples/net_server/main.rs:1-106]()

## Integration with Amethyst ECS

All utility systems in Amethyst are designed to integrate with the Entity Component System architecture:

```mermaid
flowchart TD
    A["Amethyst Application"] --> B["World"]
    A --> C["Resources"]
    A --> D["Systems"]
    
    B --> E["Entities"]
    E --> E1["Components"]
    E1 --> E1a["CameraOrtho"]
    E1 --> E1b["AutoFov"]
    E1 --> E1c["Removal<I>"]
    E1 --> E1d["DestroyInTime"]
    E1 --> E1e["Tag<T>"]
    
    C --> C1["FpsCounter"]
    C --> C2["Time"]
    C --> C3["ScreenDimensions"]
    C --> C4["TransportResource"]
    
    D --> D1["FpsCounterSystem"]
    D --> D2["build_camera_normalize_system()"]
    D --> D3["AutoFovSystem"]
    D --> D4["build_destroy_in_time_system()"]
    D --> D5["build_destroy_at_time_system()"]
```

Sources: [amethyst_utils/src/fps_counter.rs:90-110](), [amethyst_utils/src/ortho_camera.rs:236-265](), [amethyst_utils/src/auto_fov.rs:59-85](), [amethyst_utils/src/time_destroy.rs:28-63]()

### Key Integration Points

- **Components**: Utility components like `CameraOrtho`, `AutoFov`, `Removal` attach to entities
- **Resources**: Global resources like `FpsCounter` and `TransportResource` store shared state
- **Systems**: Systems like `FpsCounterSystem` and `AutoFovSystem` process components and resources
- **Bundles**: Utility bundles simplify adding components, resources, and systems to your game

## Best Practices

- Use bundles when available to simplify setup (e.g., `FpsCounterBundle`)
- Choose appropriate sample sizes for FPS counter based on your needs (higher for smoother averages)
- Use camera utilities to ensure consistent rendering across different screen sizes
- Prefer entity management utilities over manual entity deletion for cleaner code
- Structure networking code with clear separation between server and client logic
- Consider combining multiple utility systems for more complex functionality

By leveraging these utilities, you can focus on game-specific code while letting Amethyst handle common tasks in a standardized way.

---

# Page: FPS Counter and Timing

# FPS Counter and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/axis.rs
- amethyst_core/src/timing.rs
- amethyst_utils/src/auto_fov.rs
- amethyst_utils/src/fps_counter.rs
- amethyst_utils/src/ortho_camera.rs
- amethyst_utils/src/removal.rs
- amethyst_utils/src/tag.rs
- amethyst_utils/src/time_destroy.rs
- examples/auto_fov/main.rs

</details>



## Overview

This document covers the timing utilities and FPS (Frames Per Second) measurement systems in the Amethyst game engine. These tools help developers monitor performance and manage time-dependent operations in their games. For information about rendering systems, see [Rendering System](#3).

The Amethyst engine provides two primary timing facilities:
1. An FPS counter for measuring and reporting game performance
2. A Stopwatch utility for precise time measurement within game logic

Sources: [amethyst_utils/src/fps_counter.rs:1-15](), [amethyst_core/src/timing.rs:1-5]()

## FPS Counter System

### Architecture

The FPS counter consists of three main components that work together to track and report frame rates:

```mermaid
flowchart TD
    A["Game Loop"] -->|"delta_real_time"| B["FpsCounterSystem"]
    B -->|"push(time)"| C["FpsCounter Resource"]
    D["Game Code"] -->|"frame_fps()/sampled_fps()"| C
    
    subgraph "FpsCounter Resource"
        E["CircularBuffer"]
        F["sum (running total)"]
    end
    
    C --- E
    C --- F
```

Sources: [amethyst_utils/src/fps_counter.rs:16-84](), [amethyst_utils/src/fps_counter.rs:86-110]()

### Components

#### FpsCounter Resource

The `FpsCounter` is a resource that stores frame timing data and calculates frame rates:

```mermaid
classDiagram
    class FpsCounter {
        CircularBuffer<u64> buf
        u64 sum
        new(samplesize: usize)
        push(elem: u64)
        frame_fps() float
        sampled_fps() float
    }
```

- **Purpose**: Stores frame timing information and calculates instantaneous and average frame rates
- **Default sample size**: 20 frames
- **Implementation**: Uses a circular buffer to store frame times in nanoseconds

Sources: [amethyst_utils/src/fps_counter.rs:37-84]()

#### FpsCounterSystem

The `FpsCounterSystem` automatically updates the `FpsCounter` resource each frame:

- **Function**: Reads the delta time from the `Time` resource and pushes it to the `FpsCounter`
- **Frequency**: Runs once per frame as part of the game loop
- **Debug output**: Optionally logs the current and sampled FPS values when debug logging is enabled

Sources: [amethyst_utils/src/fps_counter.rs:86-110]()

#### FpsCounterBundle

The `FpsCounterBundle` simplifies adding FPS measurement to your game:

- **Purpose**: Automatically adds both the `FpsCounterSystem` and the `FpsCounter` resource to your game
- **Configuration**: Allows specifying a custom sample size (defaults to 20)

Sources: [amethyst_utils/src/fps_counter.rs:112-148]()

### Usage

#### Adding to Your Application

To add FPS counting to your Amethyst application:

```rust
// In your application setup code:
let game_data = DispatcherBuilder::default()
    // Add other bundles...
    .add_bundle(FpsCounterBundle::new())
    // Or with custom sample size:
    // .add_bundle(FpsCounterBundle::sample_size(60))
    // Add other systems...
```

#### Retrieving FPS Values

To access the FPS information in your game systems:

```rust
// In your system:
fn build(self) -> Box<dyn ParallelRunnable> {
    Box::new(
        SystemBuilder::new("my_system")
            .read_resource::<FpsCounter>()
            .build(move |_, _, counter, _| {
                // Get the instantaneous FPS
                let current_fps = counter.frame_fps();
                
                // Get the average FPS over the sample window
                let average_fps = counter.sampled_fps();
                
                // Do something with the FPS values...
            }),
    )
}
```

Sources: [amethyst_utils/src/fps_counter.rs:19-36]()

## Stopwatch Utility

### Overview

The `Stopwatch` utility provides precise timing functionality with a simple state machine:

```mermaid
stateDiagram-v2
    [*] --> Waiting: new()
    
    Waiting --> Started: start()
    Started --> Ended: stop()
    Started --> Started: start() (no effect)
    
    Ended --> Started: start()
    Ended --> Ended: stop() (no effect)
    
    Started --> Waiting: reset()
    Ended --> Waiting: reset()
    
    Waiting --> Started: restart()
    Started --> Started: restart()
    Ended --> Started: restart()
```

Sources: [amethyst_core/src/timing.rs:6-73]()

### Implementation

The `Stopwatch` is implemented as an enum with three states:

```mermaid
classDiagram
    class Stopwatch {
        <<enum>>
        Waiting
        Started(Duration, Instant)
        Ended(Duration)
        new()
        elapsed() Duration
        restart()
        start()
        stop()
        reset()
    }
```

- **Waiting**: Initial state with zero elapsed time
- **Started**: Contains accumulated time from previous cycles and the start instant of the current cycle
- **Ended**: Contains the total accumulated time when the stopwatch was stopped

Sources: [amethyst_core/src/timing.rs:6-73]()

### Usage

The `Stopwatch` can be used for timing game events, animations, or performance benchmarking:

```rust
// Create a new stopwatch
let mut stopwatch = Stopwatch::new();

// Start timing
stopwatch.start();

// ... some game logic ...

// Check elapsed time without stopping
let current_time = stopwatch.elapsed();

// ... more game logic ...

// Stop timing
stopwatch.stop();

// Get final elapsed time
let total_time = stopwatch.elapsed();

// Reset for reuse
stopwatch.reset();

// Or restart immediately
stopwatch.restart();
```

The `Stopwatch` utility includes methods for starting, stopping, resetting, and checking elapsed time, making it versatile for various timing needs.

Sources: [amethyst_core/src/timing.rs:22-72]()

## Time-Based Entity Management

Amethyst provides utilities for managing entities based on time, allowing developers to create entities with predefined lifespans or scheduled destruction.

### Components

```mermaid
classDiagram
    class DestroyAtTime {
        f64 time
    }
    
    class DestroyInTime {
        f64 timer
    }
```

- **DestroyAtTime**: Destroys the entity at a specific absolute time
- **DestroyInTime**: Destroys the entity after a specified time interval has elapsed

Sources: [amethyst_utils/src/time_destroy.rs:10-25]()

### Systems

```mermaid
flowchart TD
    A["Time Resource"] -->|"absolute_time()"| B["DestroyAtTime System"]
    A -->|"delta_time()"| C["DestroyInTime System"]
    
    B -->|"remove(entity)"| D["Entity Command Buffer"]
    C -->|"remove(entity)"| D
    
    E["Entities with DestroyAtTime"] --> B
    F["Entities with DestroyInTime"] --> C
```

- **destroy_at_time_system**: Checks entities with `DestroyAtTime` components against the current absolute time
- **destroy_in_time_system**: Decrements the timer for entities with `DestroyInTime` components and removes them when the timer expires

Sources: [amethyst_utils/src/time_destroy.rs:27-63]()

### Usage

```rust
// Create an entity that will be destroyed at a specific time
world.push((
    // Other components...
    DestroyAtTime { time: time.absolute_time().as_secs_f64() + 10.0 }, // Destroy in 10 seconds
));

// Create an entity that will be destroyed after a duration
world.push((
    // Other components...
    DestroyInTime { timer: 5.0 }, // Destroy after 5 seconds
));

// Add the systems to your dispatcher
let game_data = DispatcherBuilder::default()
    // Other systems...
    .add_system(build_destroy_at_time_system())
    .add_system(build_destroy_in_time_system())
    // More systems...
```

Sources: [amethyst_utils/src/time_destroy.rs:27-63]()

## Integration with Game Systems

### Time Resource

The `Time` resource is central to Amethyst's timing systems, providing timing information to various systems:

```mermaid
flowchart TD
    A["Time Resource"] --> B["FpsCounterSystem"]
    A --> C["DestroyAtTime System"]
    A --> D["DestroyInTime System"]
    A --> E["Animation Systems"]
    A --> F["Physics Systems"]
    A --> G["Other Game Systems"]
```

The `Time` resource provides several important time values:
- `delta_time()`: Time elapsed since the last frame
- `delta_real_time()`: Actual wall-clock time elapsed since last frame
- `absolute_time()`: Total time elapsed since the game started

Sources: [amethyst_utils/src/fps_counter.rs:94-100](), [amethyst_utils/src/time_destroy.rs:36-39](), [amethyst_utils/src/time_destroy.rs:55-60]()

### FPS Visualization Example

The auto FOV example demonstrates how to display FPS and timing information in a UI:

```mermaid
flowchart TD
    A["ShowFovSystem"] --> B["UiText Components"]
    C["ScreenDimensions"] --> A
    D["Camera"] --> A
    
    A -->|"Updates"| E["Screen Aspect Ratio Text"]
    A -->|"Updates"| F["Camera Aspect Ratio Text"]
    A -->|"Updates"| G["Camera FOV Text"]
```

This example shows how timing information can be displayed in a game UI to provide real-time performance feedback to developers or players.

Sources: [examples/auto_fov/main.rs:248-298]()

## Best Practices

### Performance Monitoring

- Use `FpsCounter` during development to identify performance bottlenecks
- Consider adding a toggle to enable/disable FPS display in release builds
- Monitor both instantaneous and average FPS to identify inconsistent performance

### Time Management

- Use `Stopwatch` for precise timing of game events and performance-critical sections
- Prefer `delta_time()` for frame-dependent game logic to ensure consistent behavior across different frame rates
- Use time-based entity management for particles, temporary effects, and timed game events

### Thread Profiling

When the `profiler` feature is enabled, the timing systems include profile scopes to help identify performance issues:

```rust
#[cfg(feature = "profiler")]
profile_scope!("fps_counter_system");
```

This allows for detailed profiling of the timing systems themselves, helping to ensure they don't impact game performance.

Sources: [amethyst_utils/src/fps_counter.rs:97-98](), [amethyst_utils/src/time_destroy.rs:34-35](), [amethyst_utils/src/time_destroy.rs:52-53]()

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_network/src/lib.rs
- examples/net_client/main.rs
- examples/net_server/main.rs

</details>



This document provides an overview of Amethyst's networking capabilities, which offers a toolbox of networking utilities, resources, components, and systems for game development. The networking module in Amethyst is primarily focused on simulation-based networking for real-time games.

## Networking Architecture

Amethyst's networking system is built on a modular architecture that integrates with the engine's Entity Component System (ECS). The current implementation provides TCP-based networking with a simulation-focused approach.

```mermaid
flowchart TD
    A["TcpNetworkBundle"] --> B["NetworkSimulationTime"]
    A --> C["TransportResource"]
    A --> D["EventChannel<NetworkSimulationEvent>"]
    
    C --> E["send()"]
    
    F["Systems"] --> D
    
    D --> G["NetworkSimulationEvent::Message"]
    D --> H["NetworkSimulationEvent::Connect"]
    D --> I["NetworkSimulationEvent::Disconnect"]
    D --> J["NetworkSimulationEvent::RecvError"]
    D --> K["NetworkSimulationEvent::SendError"]
```

The networking architecture revolves around the following key components:

- **TcpNetworkBundle**: A bundle that registers the necessary systems and resources for TCP networking
- **NetworkSimulationTime**: Manages the simulation frames for networking
- **TransportResource**: Handles sending network messages
- **EventChannel<NetworkSimulationEvent>**: Channel for network events like connections, disconnections, and messages

Sources: [amethyst_network/src/lib.rs:1-15](), [examples/net_client/main.rs:6-8](), [examples/net_server/main.rs:9-11]()

## Network Simulation Events

The networking system uses an event-based architecture for communication. The primary events are:

| Event | Description |
|-------|-------------|
| Message | Received a message from a connected endpoint |
| Connect | A new client has connected |
| Disconnect | A client has disconnected |
| RecvError | An error occurred while receiving data |
| SendError | An error occurred while sending data |

Systems can subscribe to these events by registering a reader with the `EventChannel<NetworkSimulationEvent>`.

Sources: [examples/net_client/main.rs:90-108](), [examples/net_server/main.rs:81-102]()

## Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Connect to server
    Server-->>Client: Accept connection
    
    Note over Server: NetworkSimulationEvent::Connect
    
    loop Each simulation frame
        Client->>Server: Send message with simulation frame data
        Note over Client: Using TransportResource.send()
        Server-->>Client: Send acknowledgment
        Note over Server: NetworkSimulationEvent::Message
    end
    
    Client->>Server: Disconnect
    Note over Server: NetworkSimulationEvent::Disconnect
```

Network communication in Amethyst typically follows this flow:

1. The client connects to the server
2. The server recognizes the connection and begins tracking the client
3. Both sides exchange messages based on simulation frames
4. Either side can disconnect, triggering the appropriate events

Sources: [examples/net_client/main.rs:79-87](), [examples/net_server/main.rs:83-89]()

## Implementing Networking with TcpNetworkBundle

### Server Setup

Setting up a server involves creating a TCP listener and adding the `TcpNetworkBundle` to your game data:

```rust
let listener = TcpListener::bind("0.0.0.0:3457")?;
listener.set_nonblocking(true)?;

let mut game_data = DispatcherBuilder::default();
game_data.add_bundle(TcpNetworkBundle::new(Some(listener), 2048));
```

The server needs to handle network events, typically with a system that reads from the event channel:

```mermaid
flowchart TD
    A["SpamReceiveSystem"] --> B["ReaderId<NetworkSimulationEvent>"]
    A --> C["build()"]
    
    C --> D["SystemBuilder"]
    D --> E["read_resource<EventChannel<NetworkSimulationEvent>>()"]
    D --> F["write_resource<TransportResource>()"]
    
    E --> G["channel.read()"]
    G --> H["Event Handling"]
    
    H --> I["Message Processing"]
    H --> J["Connection Events"]
    H --> K["Error Handling"]
    
    I --> L["net.send()"]
```

Sources: [examples/net_server/main.rs:20-41](), [examples/net_server/main.rs:74-106]()

### Client Setup

Client setup is similar but doesn't require a listener:

```rust
let mut game_data = DispatcherBuilder::default();
game_data.add_bundle(TcpNetworkBundle::new(None, 2048));
```

Clients typically implement a system to send messages on each simulation frame and handle responses:

```mermaid
flowchart TD
    A["SpamSystem"] --> B["ReaderId<NetworkSimulationEvent>"]
    A --> C["build()"]
    
    C --> D["SystemBuilder"]
    D --> E["read_resource<NetworkSimulationTime>()"]
    D --> F["read_resource<Time>()"]
    D --> G["read_resource<EventChannel<NetworkSimulationEvent>>()"]
    D --> H["write_resource<TransportResource>()"]
    
    E --> I["sim_time.sim_frames_to_run()"]
    I --> J["net.send()"]
    
    G --> K["event.read()"]
    K --> L["Event Handling"]
```

Sources: [examples/net_client/main.rs:17-35](), [examples/net_client/main.rs:69-114]()

## Network Resource Management

Amethyst's networking system requires several resources to be registered with the ECS:

1. **TransportResource**: For sending messages
2. **NetworkSimulationTime**: For managing simulation frames
3. **EventChannel<NetworkSimulationEvent>**: For receiving network events

These are typically registered through a `SystemBundle`:

```mermaid
flowchart TD
    A["SystemBundle::load()"] --> B["Register Resources"]
    
    B --> C["EventChannel<NetworkSimulationEvent>"]
    B --> D["TransportResource"]
    B --> E["NetworkSimulationTime"]
    
    A --> F["Register Systems"]
    F --> G["Network Event Handler System"]
```

Sources: [examples/net_client/main.rs:43-61](), [examples/net_server/main.rs:49-66]()

## Implementation Example

The Amethyst repository contains complete examples of networking:

1. **Net Server**: A simple TCP server that receives messages and sends acknowledgments
2. **Net Client**: A client that sends messages to the server on each simulation frame

These examples demonstrate:
- Proper setup of network resources
- Event handling for messages, connections, and errors
- Integration with Amethyst's ECS architecture
- Simulation-based networking

Sources: [examples/net_client/main.rs:1-115](), [examples/net_server/main.rs:1-107]()

## Limitations and Future Development

The current networking implementation primarily supports TCP. According to the library documentation, there are plans to expand with:

- Additional transport options
- HTTP client capabilities
- More advanced networking features

Sources: [amethyst_network/src/lib.rs:1-3]()

## Best Practices

1. **Error Handling**: Always handle network errors appropriately
2. **Simulation Rate**: Configure your simulation frame rate carefully to balance responsiveness and bandwidth
3. **Message Size**: Keep message payloads small to minimize network traffic
4. **Reliability**: For critical game state, ensure messages are acknowledged
5. **Disconnection Handling**: Design your systems to gracefully handle disconnections

Sources: [examples/net_client/main.rs:101-106](), [examples/net_server/main.rs:97-99]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/rendy/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



This page provides an overview of the tutorials and examples available in Amethyst. These resources are designed to help you learn the engine's features through practical implementations, from a complete game tutorial to targeted examples demonstrating specific functionality.

## Overview of Learning Resources

Amethyst offers two main categories of learning materials:

1. **The Pong Tutorial** - A comprehensive, step-by-step guide to building a complete Pong game
2. **Standalone Examples** - Focused examples demonstrating specific engine features

These resources serve different learning purposes. The Pong tutorial provides a structured introduction to Amethyst's core concepts, while the standalone examples offer deeper dives into specific subsystems of the engine.

## The Pong Tutorial Series

The Pong tutorial takes you through building a complete Pong game from scratch, introducing key Amethyst concepts progressively.

```mermaid
flowchart LR
    PT1["Pong-01\nProject Setup"] --> PT2["Pong-02\nDrawing Paddles"] --> PT3["Pong-03\nMoving Paddles"] --> PT4["Pong-04\nBall Physics"] --> PT5["Pong-05\nScoring"] --> PT6["Pong-06\nAudio"]
    
    PT1 ---|"Application\nState\nRenderingBundle"| C1["Core Setup"]
    PT2 ---|"Entity\nComponent\nTransform"| C2["ECS Basics"]
    PT3 ---|"System\nInputHandler\nJoin"| C3["Systems & Input"]
    PT4 ---|"Time\nCollision\nVelocity"| C4["Physics & Logic"]
    PT5 ---|"UiText\nScoreBoard\nResources"| C5["UI & Resources"]
    PT6 ---|"AudioBundle\nSourceHandle\nOutput"| C6["Audio Integration"]
```

### Part 1: Setting up the project

This part covers creating a new Amethyst project, starting the logger, opening a window, and preparing a rendering setup.

Key concepts:
- Creating an `Application` with a `GameData` structure
- Implementing a `SimpleState`
- Setting up a render pipeline with `RenderingBundle`
- Configuring display settings with RON files

Sources: [book/src/pong-tutorial/pong-tutorial-01.md]()

### Part 2: Drawing the paddles

This part introduces Amethyst's Entity Component System (ECS) and teaches you how to create entities with components and render them.

Key concepts:
- Understanding ECS architecture
- Creating a `Paddle` component
- Using `Transform` for positioning
- Loading sprite sheets
- Rendering sprites with `SpriteRender`

Sources: [book/src/pong-tutorial/pong-tutorial-02.md]()

### Part 3: Moving the paddles

This part demonstrates how to build systems that process input and update component data.

Key concepts:
- Implementing the `System` trait
- Using `InputHandler` to capture keyboard input
- Processing input with `InputBundle`
- Using `Join` to iterate over components
- System dependencies with `with`

Sources: [book/src/pong-tutorial/pong-tutorial-03.md]()

### Part 4: Ball physics

This part adds a ball that moves and bounces around the screen.

Key concepts:
- Creating a ball entity with velocity
- Implementing movement with `MoveBallsSystem`
- Creating collision detection with `BounceSystem`
- Using `Time` for frame-independent movement
- State initialization with delays

Sources: [book/src/pong-tutorial/pong-tutorial-04.md]()

### Part 5: Winning rounds and keeping score

This part implements scoring, winning conditions, and UI elements to display the score.

Key concepts:
- Creating a `ScoreBoard` resource
- Implementing a `WinnerSystem` to detect scoring
- Using `UiText` and `UiTransform` for UI elements
- Updating UI based on game events
- Using `UiBundle` for rendering UI

Sources: [book/src/pong-tutorial/pong-tutorial-05.md]()

### Part 6: Adding audio

The final part adds sound effects and background music to the game.

Key concepts:
- Using `AudioBundle` for sound support
- Loading audio files with `OggFormat`
- Creating a `Sounds` resource to manage audio assets
- Playing sound effects on collisions and scoring
- Using `Output` for audio playback

Sources: [book/src/pong-tutorial/pong-tutorial-06.md]()

## Standalone Examples

Amethyst includes various standalone examples that demonstrate specific features of the engine. They are organized by functionality:

```mermaid
flowchart TD
    Root["Amethyst Examples"] --> Rendering["Rendering Examples"]
    Root --> Camera["Camera Examples"]
    Root --> Animation["Animation Examples"]
    Root --> Asset["Asset Management"]
    Root --> System["System Examples"]
    Root --> UI["UI Examples"]
    
    Rendering -->|"Basic 3D"| RE1["sphere.rs"]
    Rendering -->|"PBR Materials"| RE2["material.rs"]
    Rendering -->|"Model Loading"| RE3["renderable.rs"]
    Rendering -->|"Advanced"| RE4["rendy.rs"]
    
    Camera -->|"First-person"| CE1["fly_camera.rs"]
    Camera -->|"Orbiting"| CE2["arc_ball_camera.rs"]
    
    Animation -->|"Transform\nAnimation"| AE1["animation.rs"]
    
    Asset -->|"Custom Formats"| ASE1["asset_loading.rs"]
    Asset -->|"Entity Templates"| ASE2["prefab.rs"]
    
    System -->|"Multiple\nDispatchers"| SE1["custom_game_data.rs"]
    
    UI -->|"Custom UI"| UIE1["custom_ui.rs"]
```

### Rendering Examples

#### Sphere Example
A minimal example showing a shaded 3D sphere with lighting:
- Shape generation with `Shape::Sphere`
- Basic material setup
- Point light creation and positioning
- Camera configuration

Sources: [examples/sphere/main.rs]()

#### Material Example
Demonstrates physically-based rendering (PBR) materials:
- Creates spheres with varying metallic and roughness properties
- Sets up colored point lights
- Shows how to create and configure materials
- Illustrates material properties in a grid layout

```
Material Property Grid:
┌─────────────┬───────────────────────────┐
│ Property    │ Range Demonstrated        │
├─────────────┼───────────────────────────┤
│ Metallic    │ 0.0 to 1.0 (columns)      │
│ Roughness   │ 0.0 to 1.0 (rows)         │
│ Albedo      │ Consistent white          │
└─────────────┴───────────────────────────┘
```

Sources: [examples/material/main.rs]()

#### Renderable Example
Shows loading and rendering 3D models with different lighting methods:
- Uses prefabs to load models
- Implements switchable rendering modes (Flat, Shaded, PBR)
- Demonstrates different light types
- Shows UI integration with FPS counter

Sources: [examples/renderable/main.rs]()

#### Rendy Example
Advanced rendering using Rendy framework:
- Custom rendering pipelines
- Scene graph with multiple entities
- Animation integration
- Switchable rendering modes

Sources: [examples/rendy/main.rs]()

### Camera Examples

#### Fly Camera Example
Demonstrates first-person style camera movement:
- WASD keyboard movement
- Mouse look functionality
- Uses `FlyControlBundle` and `FlyControl` component
- Cursor capturing for seamless camera control

Sources: [examples/fly_camera/main.rs]()

#### Arc Ball Camera Example
Shows an orbiting camera around a target:
- Camera orbits around a selected entity
- Mouse controls for rotation
- Zoom functionality
- Uses `ArcBallControlBundle` and `ArcBallControl` component

Sources: [examples/arc_ball_camera/main.rs]()

### Animation Example

The animation example demonstrates Amethyst's animation system:
- Transform animations (position, rotation, scale)
- Animation control (play, pause, change rate)
- Animation sequencing with dependencies
- Using `AnimationBundle` and `AnimationSet`

Key components:
- `AnimationId` enum for referencing animations
- `AnimationSet` to store animations
- `AnimationControlSet` to control playback
- `DeferStartRelation` for sequencing animations

Sources: [examples/animation/main.rs]()

### Asset Management Examples

#### Asset Loading Example
Shows how to load and manage custom asset types:
- Implements a custom asset format loader
- Demonstrates the asset processing pipeline
- Shows texture and mesh loading
- Creates materials and applies them to models

Sources: [examples/asset_loading/main.rs]()

#### Prefab Example
Demonstrates the prefab system for entity templates:
- Creates prefab definitions using RON format
- Shows loading and instantiating prefabs
- Demonstrates component serialization/deserialization
- Uses the prefab entity creation pattern

Sources: [examples/prefab/main.rs]()

### System Configuration Examples

#### Custom Game Data Example
Shows advanced system configuration:
- Creates a custom `GameData` structure
- Implements multiple dispatchers (core and state-specific)
- Shows state-specific system execution
- Demonstrates resource management between states

This example is particularly useful for games with complex state management, such as separate dispatchers for gameplay, menus, and loading screens.

Sources: [examples/custom_game_data/main.rs]()

## Common Patterns in Examples

Most Amethyst examples follow similar structural patterns:

```mermaid
flowchart TD
    Main["main()"] --> Config["Configure Bundles\n(Rendering, Input, etc.)"]
    Config --> DispatcherBuilder["Create DispatcherBuilder\nwith Systems"]
    DispatcherBuilder --> Application["Build Application\nwith Initial State"]
    Application --> Run["Run application\nloop"]
    
    State["State Implementation"] --> OnStart["on_start()\nInitialize entities"]
    State --> HandleEvent["handle_event()\nProcess input"]
    State --> Update["update()\nLogic per frame"]
    
    System["System Implementation"] --> SystemData["Define SystemData\n(components and resources)"]
    System --> RunMethod["run()\nSystem logic"]
    System --> BuildMethod["build()\nCreate ParallelRunnable"]
```

### Main Function Pattern

Most examples include:
1. Logger initialization with `amethyst::start_logger`
2. Finding the application root with `application_root_dir`
3. Setting up configuration paths
4. Creating a `DispatcherBuilder` with bundles and systems
5. Building and running the `Application`

### State Implementation Pattern

Example states typically implement:
1. `on_start` to initialize entities and resources
2. `handle_event` to process input events
3. `update` for per-frame logic
4. Optional `on_stop` for cleanup

### System Implementation Pattern

Systems typically:
1. Define required components and resources as `SystemData`
2. Implement the `run` method with logic
3. Use `Join` to iterate over component combinations
4. Implement `build` to return a `ParallelRunnable`

## Running the Examples

To run any example, use the following Cargo command:

```bash
cargo run --example <example_name>
```

Examples:
- `cargo run --example pong` - Run the complete Pong game
- `cargo run --example sphere` - Run the sphere rendering example
- `cargo run --example animation` - Run the animation example

## Recommended Learning Path

For newcomers to Amethyst, a suggested learning progression would be:

1. Complete the Pong tutorial from Parts 1-6
2. Explore the sphere and material examples to understand 3D rendering
3. Try the camera control examples (fly_camera, arc_ball_camera)
4. Study the animation example
5. Explore asset loading and prefab examples
6. Investigate the more advanced custom_game_data example

This path introduces concepts gradually, starting with the fundamentals and progressing to more advanced features.

Sources: [book/src/pong-tutorial](), [examples]()

---

# Page: Pong Tutorial

# Pong Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md

</details>



## Purpose and Scope
This tutorial guides you through building a complete Pong game using the Amethyst game engine. It serves as an introduction to Amethyst's fundamental concepts, including Entity Component System (ECS), rendering, input handling, collision detection, UI, and audio systems. By following this tutorial, you'll create a fully functional 2D game while learning how the engine's architecture works in practice.

For more advanced game development topics, see [Animation Examples](#10.2) and [Rendering Examples](#10.3).

## Tutorial Structure
The tutorial is divided into six progressive chapters, each building upon the previous one:

| Chapter | Title | Primary Concepts |
|---------|-------|------------------|
| 1 | Setting up the project | Project structure, window creation, game loop |
| 2 | Drawing the paddles | ECS, entities, components, transforms |
| 3 | Moving the paddles | Systems, input handling |
| 4 | Making a ball move and bounce | Physics, collision detection |
| 5 | Winning rounds and keeping score | UI, scoring mechanics |
| 6 | Adding audio | Sound effects, music |

## Entity Component System Architecture

The Pong game is built using Amethyst's ECS architecture, which organizes code into three key elements:

```mermaid
graph TD
    subgraph "World"
        A["Entities"] --- B["Components"]
        C["Systems"] --> B
        D["Resources"]
    end
    
    subgraph "Components in Pong"
        B1["Transform"]
        B2["Paddle"]
        B3["Ball"]
        B4["SpriteRender"]
        B5["Camera"]
        B6["UiText"]
    end
    
    subgraph "Systems in Pong"
        C1["PaddleSystem"]
        C2["MoveBallsSystem"]
        C3["BounceSystem"]
        C4["WinnerSystem"]
    end
    
    subgraph "Resources in Pong"
        D1["InputHandler"]
        D2["ScoreBoard"]
        D3["Sounds"]
        D4["Time"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    B --> B6
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:6-15](), [book/src/concepts/system.md:4-18]()

## Game Entities

The Pong game consists of several key entities, each composed of different components:

```mermaid
graph TD
    subgraph "Paddles"
        A1["Left Paddle Entity"] --- A2["Transform"]
        A1 --- A3["Paddle (side: Left)"]
        A1 --- A4["SpriteRender"]
        
        B1["Right Paddle Entity"] --- B2["Transform"]
        B1 --- B3["Paddle (side: Right)"]
        B1 --- B4["SpriteRender"]
    end
    
    subgraph "Ball"
        C1["Ball Entity"] --- C2["Transform"]
        C1 --- C3["Ball (velocity, radius)"]
        C1 --- C4["SpriteRender"]
    end
    
    subgraph "UI"
        D1["Score Text Entities"] --- D2["UiTransform"]
        D1 --- D3["UiText"]
    end
    
    subgraph "Camera"
        E1["Camera Entity"] --- E2["Transform"]
        E1 --- E3["Camera"]
    end
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:153-196](), [book/src/pong-tutorial/pong-tutorial-04.md:26-30](), [book/src/pong-tutorial/pong-tutorial-05.md:209-303]()

## Game Flow and System Execution

The game logic flows through a series of systems that execute in a specific order each frame:

```mermaid
flowchart TD
    A["Game Loop Start"] --> B["Input Processing"]
    B --> C["PaddleSystem\nMoves paddles based on input"]
    C --> D["MoveBallsSystem\nUpdates ball position based on velocity"]
    D --> E["BounceSystem\nHandles collisions with paddles and arena walls"]
    E --> F["WinnerSystem\nDetects scoring and updates UI"]
    F --> G["Audio Systems\nPlay sound effects"]
    G --> H["Rendering"]
    H --> A
```

Sources: [book/src/pong-tutorial/pong-tutorial-03.md:234-245](), [book/src/pong-tutorial/pong-tutorial-04.md:316-332](), [book/src/pong-tutorial/pong-tutorial-05.md:130-137]()

## Implementation Walkthrough

### Setting Up the Project

The tutorial begins with setting up the basic project structure:

1. Creating a new Rust project with `cargo new pong`
2. Adding Amethyst as a dependency in `Cargo.toml`
3. Setting up the basic game state and application

```rust
// Creates a basic window
fn main() -> amethyst::Result<()> {
    amethyst::start_logger(Default::default());
    
    let app_root = application_root_dir()?;
    let display_config_path = app_root.join("config").join("display.ron");
    
    let game_data = DispatcherBuilder::default()
        .add_bundle(
            RenderingBundle::<DefaultBackend>::new()
                .with_plugin(
                    RenderToWindow::from_config_path(display_config_path)?
                        .with_clear([0.0, 0.0, 0.0, 1.0]),
                )
                .with_plugin(RenderFlat2D::default()),
        );
    
    let assets_dir = app_root.join("assets");
    let mut game = Application::new(assets_dir, Pong, game_data)?;
    game.run();
    
    Ok(())
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-01.md:10-24](), [book/src/pong-tutorial/pong-tutorial-01.md:167-193]()

### Drawing the Paddles

The second chapter introduces the ECS by creating paddle entities:

```mermaid
graph TD
    A["initialize_paddles"] --> B["Create Transform components\nfor left and right positions"]
    B --> C["Create Paddle components\nwith side, width, height"]
    C --> D["Add SpriteRender components\nusing the sprite sheet"]
    D --> E["Add entities to World"]
    
    F["initialize_camera"] --> G["Create Transform at arena center"]
    G --> H["Create Camera component\nwith orthographic projection"]
    H --> I["Add entity to World"]
    
    J["load_sprite_sheet"] --> K["Load texture image"]
    K --> L["Load sprite positions from RON file"]
    L --> M["Create SpriteSheet resource"]
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:79-123](), [book/src/pong-tutorial/pong-tutorial-02.md:239-252](), [book/src/pong-tutorial/pong-tutorial-02.md:400-489]()

### Moving the Paddles

The third chapter introduces systems and input handling:

```mermaid
flowchart LR
    A["bindings.ron"] --> B["InputBundle"]
    B --> C["InputHandler Resource"]
    
    D["PaddleSystem"] --> E["Read InputHandler"]
    E --> F["Get movement axis value"]
    F --> G["Update paddle position"]
    G --> H["Clamp position to arena bounds"]
```

Key code for the `PaddleSystem`:

```rust
impl System for PaddleSystem {
    type SystemData = (
        .write_component::<Transform>()
        .read_component::<Paddle>(),
        .read_resource::<InputHandler>(),
    );

    fn run(&mut self, (mut transforms, paddles, input): Self::SystemData) {
        for (paddle, transform) in (&paddles, &mut transforms).join() {
            let movement = match paddle.side {
                Side::Left => input.axis_value("left_paddle"),
                Side::Right => input.axis_value("right_paddle"),
            };
            
            if let Some(mv_amount) = movement {
                // Scale movement and clamp within bounds
                let scaled_amount = 1.2 * mv_amount as f32;
                transform.set_translation_y(
                    (transform.translation().y + scaled_amount)
                        .min(ARENA_HEIGHT - PADDLE_HEIGHT * 0.5)
                        .max(PADDLE_HEIGHT * 0.5),
                );
            }
        }
    }
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-03.md:29-47](), [book/src/pong-tutorial/pong-tutorial-03.md:104-157](), [book/src/pong-tutorial/pong-tutorial-03.md:305-347]()

### Making a Ball Move and Bounce

The fourth chapter adds a ball entity and systems for movement and collision:

```mermaid
graph TD
    A["Ball Component"] --> B["velocity: [f32; 2]"]
    A --> C["radius: f32"]
    
    D["MoveBallsSystem"] --> E["Update ball position using\nvelocity × delta time"]
    
    F["BounceSystem"] --> G["Check collision with top/bottom walls"]
    F --> H["Check collision with paddles"]
    G --> I["Reverse Y velocity"]
    H --> J["Reverse X velocity"]
```

Key implementations:

```rust
// The MoveBallsSystem updates ball positions
impl System for MoveBallsSystem {
    type SystemData = (
        .read_component::<Ball>(),
        .write_component::<Transform>(),
        .read_resource::<Time>(),
    );

    fn run(&mut self, (balls, mut locals, time): Self::SystemData) {
        // Move every ball according to its speed and the time passed
        for (ball, transform) in (&balls, &mut locals).join() {
            transform.prepend_translation_x(ball.velocity[0] * time.delta_seconds());
            transform.prepend_translation_y(ball.velocity[1] * time.delta_seconds());
        }
    }
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-04.md:26-30](), [book/src/pong-tutorial/pong-tutorial-04.md:121-156](), [book/src/pong-tutorial/pong-tutorial-04.md:208-267]()

### Winning Rounds and Keeping Score

The fifth chapter implements scoring mechanics and UI:

```mermaid
graph TD
    A["WinnerSystem"] --> B["Check if ball left arena bounds"]
    B --> C["Update ScoreBoard resource"]
    C --> D["Update UI Text components"]
    B --> E["Reset ball position"]
    
    F["initialize_scoreboard"] --> G["Load font"]
    G --> H["Create UiTransform components"]
    H --> I["Create UiText components"]
    I --> J["Store entity handles\nin ScoreText resource"]
```

Key components:

```rust
// ScoreBoard resource stores the actual score data
pub struct ScoreBoard {
    pub score_left: i32,
    pub score_right: i32,
}

// ScoreText holds UI entity handles
pub struct ScoreText {
    pub p1_score: Entity,
    pub p2_score: Entity,
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-05.md:26-75](), [book/src/pong-tutorial/pong-tutorial-05.md:209-303](), [book/src/pong-tutorial/pong-tutorial-05.md:372-428]()

### Adding Audio

The final chapter adds sound effects and background music:

```mermaid
graph TD
    A["initialize_audio"] --> B["Load sound effects"]
    B --> C["Load music tracks"]
    C --> D["Create Sounds resource"]
    D --> E["Create Music resource"]
    
    F["BounceSystem"] --> G["Detect collision"]
    G --> H["Call play_bounce_sound"]
    
    I["WinnerSystem"] --> J["Detect scoring"]
    J --> K["Call play_score_sound"]
    
    L["DjSystem"] --> M["Cycle through music tracks"]
```

Key audio resources:

```rust
// Holds handles to sound effects
pub struct Sounds {
    pub score_sfx: SourceHandle,
    pub bounce_sfx: SourceHandle,
}

// Handles cycling through background music tracks
pub struct Music {
    pub music: Cycle<IntoIter<SourceHandle>>,
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-06.md:42-57](), [book/src/pong-tutorial/pong-tutorial-06.md:98-118](), [book/src/pong-tutorial/pong-tutorial-06.md:263-355]()

## System Data and Dependencies

An important aspect of Amethyst is how systems interact with components and resources through SystemData:

```mermaid
graph TD
    subgraph "PaddleSystem"
        A1[".write_component::<Transform>()"]
        A2[".read_component::<Paddle>()"]
        A3[".read_resource::<InputHandler>()"]
    end
    
    subgraph "MoveBallsSystem"
        B1[".read_component::<Ball>()"]
        B2[".write_component::<Transform>()"]  
        B3[".read_resource::<Time>()"]
    end
    
    subgraph "BounceSystem"
        C1[".write_component::<Ball>()"]
        C2[".read_component::<Paddle>()"]
        C3[".read_component::<Transform>()"]
        C4[".read_resource::<AssetStorage<Source>>()"]
        C5["ReadExpect<'s, Sounds>"]
    end
    
    subgraph "WinnerSystem"
        D1[".write_component::<Ball>()"]
        D2[".write_component::<Transform>()"]
        D3[".write_component::<UiText>()"]
        D4["Write<'s, ScoreBoard>"]
        D5["ReadExpect<'s, ScoreText>"]
    end
```

Systems are executed in a specific order defined by their dependencies:

```mermaid
graph LR
    A["input_system"] --> B["paddle_system"]
    B --> C["ball_system"]
    C --> D["collision_system"]
    C --> E["winner_system"]
```

Sources: [book/src/pong-tutorial/pong-tutorial-03.md:234-245](), [book/src/pong-tutorial/pong-tutorial-04.md:316-332](), [book/src/concepts/system.md:108-167]()

## Complete Game Architecture

The following diagram shows the complete architecture of the Pong game:

```mermaid
graph TD
    A["Application"] --> B["Pong State"]
    B --> C["World"]
    
    C --> D["Entities"]
    C --> E["Resources"]
    C --> F["Dispatcher"]
    
    D --> D1["Left Paddle Entity"]
    D --> D2["Right Paddle Entity"]
    D --> D3["Ball Entity"]
    D --> D4["Camera Entity"]
    D --> D5["UI Score Entities"]
    
    E --> E1["InputHandler"]
    E --> E2["ScoreBoard"]
    E --> E3["Sounds"]
    E --> E4["Time"]
    E --> E5["SpriteSheet"]
    
    F --> F1["Systems"]
    
    F1 --> G1["PaddleSystem"]
    F1 --> G2["MoveBallsSystem"]
    F1 --> G3["BounceSystem"]
    F1 --> G4["WinnerSystem"]
    F1 --> G5["DjSystem"]
    F1 --> G6["RenderSystem"]
    F1 --> G7["UiSystem"]
```

Sources: [book/src/pong-tutorial/pong-tutorial-01.md:167-195](), [book/src/pong-tutorial/pong-tutorial-02.md:573-585](), [book/src/pong-tutorial/pong-tutorial-05.md:175-190]()

## Summary

The Pong tutorial provides a comprehensive introduction to game development with Amethyst through a step-by-step process of building a classic arcade game. By following this tutorial, you'll learn:

1. How to structure a game using the Entity Component System architecture
2. Creating game entities with appropriate components
3. Implementing game logic through systems
4. Handling user input
5. Detecting and resolving collisions
6. Creating UI elements for displaying game information
7. Adding sound effects and music

This knowledge forms a solid foundation for developing more complex games with Amethyst. The tutorial demonstrates how the engine's modular architecture allows for clean separation of concerns and promotes code reuse.

For more detailed information on specific Amethyst systems, see:
- [Entity Component System](#2.1)
- [Application and Game Loop](#2.2)
- [Input and Controls](#6)
- [User Interface](#5)

---

# Page: Animation Examples

# Animation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



This page demonstrates practical examples of Amethyst's animation system and how to use it in your games. It covers basic animation setup, creating and controlling animations, and complex animation sequences. For detailed information about animation components and resources, see [Animation Components and Resources](#7.1), and for information about animation control and sampling, see [Animation Control and Sampling](#7.2).

## Overview of Animation Examples

Amethyst provides several examples that demonstrate how to create and control animations in your game. These examples show how to:

- Set up the animation system
- Create animations with samplers
- Control animations (play, pause, step through, change playback rate)
- Create complex animation sequences

The main example we'll explore is located in the `examples/animation` directory, which showcases a sphere with various animations that can be controlled with keyboard inputs.

Sources: [examples/animation/main.rs:1-401]()

## Basic Animation Setup

Setting up the animation system in Amethyst requires adding the `AnimationBundle` to your game data. This bundle registers all the necessary systems for processing animations.

```mermaid
flowchart TD
    A["Application Builder"] --> B["Add AnimationBundle"]
    B --> C["Specify Animation ID Type"]
    C --> D["Specify Component Type"]
    D --> E["Build Application"]
    E --> F["Run Game Loop"]
```

Here's how to add the animation bundle to your game:

```rust
// In your main function
let mut game_data = DispatcherBuilder::default();
game_data
    // Other bundles...
    .add_bundle(AnimationBundle::<AnimationId, Transform>::default())
    // More bundles...
```

The `AnimationBundle` takes two type parameters:
1. The animation identifier type (e.g., `AnimationId`)
2. The component type that will be animated (e.g., `Transform`)

Sources: [examples/animation/main.rs:328-331]()

## Creating Animation Identifiers

To manage different animations, you'll typically create an enum to identify each animation:

```rust
#[derive(Eq, PartialOrd, PartialEq, Hash, Debug, Copy, Clone, Deserialize, Serialize)]
enum AnimationId {
    Scale,
    Rotate,
    Translate,
    Test,
}
```

This enum allows you to reference specific animations when controlling them.

Sources: [examples/animation/main.rs:31-37]()

## Creating Animations with Samplers

Animations in Amethyst are created using samplers, which define how values change over time.

```mermaid
flowchart LR
    A["Sampler"] --> B["Input (time points)"]
    A --> C["Output (values)"]
    A --> D["Interpolation Function"]
    E["Animation"] --> A
    E --> F["Animation Channel"]
```

A sampler consists of:
- Input values (time points)
- Output values (values at those time points)
- An interpolation function (how to calculate values between time points)

Here's an example of creating a sampler:

```rust
let sampler = loader.load_from_data(
    Sampler::<SamplerPrimitive<f32>> {
        input: vec![0., 1., 2.],
        output: vec![
            SamplerPrimitive::Vec3([0., 0., 0.]),
            SamplerPrimitive::Vec3([2., 3., 0.]),
            SamplerPrimitive::Vec3([1., 2., 3.]),
        ],
        function: InterpolationFunction::Linear,
    },
    (),
    &resources
        .get::<ProcessingQueue<Sampler<SamplerPrimitive<f32>>>>()
        .expect("ProcessingQueue for Sampler"),
);
```

Sources: [examples/animation/main.rs:129-143]()

## Creating Animations from Samplers

Once you have a sampler, you can create an animation by specifying which property (channel) of the component to animate:

```rust
let animation = loader.load_from_data(
    Animation::<Transform>::new_single(0, TransformChannel::Translation, sampler),
    (),
    &resources.get().unwrap(),
);
```

This creates an animation that affects the translation channel of a Transform component.

Sources: [examples/animation/main.rs:145-149]()

## Organizing Animations in Animation Sets

Animations are organized into `AnimationSet`s, which group animations by their identifier:

```rust
let mut animation_set: AnimationSet<AnimationId, Transform> = AnimationSet::new();
animation_set.insert(AnimationId::Test, animation);
```

An entity that should be animated needs both the target component (`Transform` in this case) and an `AnimationSet`:

```rust
self.sphere = Some(world.push((Transform::default(), mesh, mtl, animation_set)));
```

Sources: [examples/animation/main.rs:150-153]()

## Controlling Animations

Animations are controlled through `AnimationControlSet`s, which are automatically created for entities that have an `AnimationSet`.

```mermaid
flowchart TD
    A["Entity with AnimationSet"] --> B["Get AnimationControlSet"]
    B --> C["Add Animation"]
    B --> D["Toggle Animation"]
    B --> E["Step Animation"]
    B --> F["Set Rate"]
    C --> G["EndControl (Loop/Normal)"]
    C --> H["Rate (Speed)"]
    C --> I["AnimationCommand (Start/Stop/etc)"]
```

The animation example demonstrates several ways to control animations:

### Playing Animations

```rust
// Play an animation
add_animation(
    world,
    resources,
    self.sphere.unwrap(),
    self.current_animation,
    self.rate,
    None,
    true,
);
```

Sources: [examples/animation/main.rs:168-176]()

### Stepping Through Animations

```rust
// Step backward
get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    self.sphere.unwrap(),
)
.unwrap()
.step(&self.current_animation, StepDirection::Backward);

// Step forward
get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    self.sphere.unwrap(),
)
.unwrap()
.step(&self.current_animation, StepDirection::Forward);
```

Sources: [examples/animation/main.rs:210-227]()

### Changing Playback Rate

```rust
// Set rate to 1.0 (normal speed)
self.rate = 1.0;
get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    self.sphere.unwrap(),
)
.unwrap()
.set_rate(&self.current_animation, self.rate);

// Set rate to 0.0 (pause)
self.rate = 0.0;
get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    self.sphere.unwrap(),
)
.unwrap()
.set_rate(&self.current_animation, self.rate);
```

Sources: [examples/animation/main.rs:229-249]()

## Complex Animation Sequences

Amethyst supports complex animation sequences by allowing animations to be deferred until another animation reaches a specific point.

```mermaid
sequenceDiagram
    participant A as "Translate Animation"
    participant B as "Rotate Animation"
    participant C as "Scale Animation"
    
    A->>A: Start
    A->>B: Trigger at End
    B->>B: Start
    B->>C: Trigger at Start+0.666
    C->>C: Start
```

This example demonstrates playing three animations in sequence:

```rust
// First play the Translate animation
add_animation(
    world,
    resources,
    self.sphere.unwrap(),
    AnimationId::Translate,
    self.rate,
    None,
    false,
);

// Then play the Rotate animation after Translate ends
add_animation(
    world,
    resources,
    self.sphere.unwrap(),
    AnimationId::Rotate,
    self.rate,
    Some((AnimationId::Translate, DeferStartRelation::End)),
    false,
);

// Finally play the Scale animation after Rotate starts + 0.666 seconds
add_animation(
    world,
    resources,
    self.sphere.unwrap(),
    AnimationId::Scale,
    self.rate,
    Some((AnimationId::Rotate, DeferStartRelation::Start(0.666))),
    false,
);
```

Sources: [examples/animation/main.rs:179-206]()

## The `add_animation` Helper Function

The animation example includes a helper function `add_animation` that simplifies adding animations to an entity:

```rust
fn add_animation(
    world: &mut World,
    resources: &mut Resources,
    entity: Entity,
    id: AnimationId,
    rate: f32,
    defer: Option<(AnimationId, DeferStartRelation)>,
    toggle_if_exists: bool,
) {
    // Function implementation...
}
```

This function:
1. Retrieves the animation from the entity's `AnimationSet`
2. Gets the entity's `AnimationControlSet`
3. Adds the animation with the specified parameters

Sources: [examples/animation/main.rs:346-400]()

## Complete Animation Example Structure

The animation example ties everything together:

```mermaid
flowchart TD
    A["main()"] --> B["Create Application"]
    B --> C["Add AnimationBundle"]
    C --> D["Run Application"]
    D --> E["Example State"]
    
    E --> F["on_start()"]
    E --> G["handle_event()"]
    E --> H["update()"]
    
    F --> I["Create Sphere"]
    F --> J["Create Lights"]
    F --> K["Create Camera"]
    F --> L["Create Animation"]
    
    G --> M["Handle Key Presses"]
    M --> N["Space: Play Animation"]
    M --> O["D: Play Sequence"]
    M --> P["Left/Right: Step"]
    M --> Q["F/V/H: Change Rate"]
    M --> R["R/S/T: Select Animation"]
    
    H --> S["Check Progress"]
    S --> T["Add Initial Animation"]
```

The example demonstrates:
1. Creating a sphere with animation data
2. Creating different animations (scale, rotate, translate)
3. Controlling animations with keyboard input
4. Playing complex animation sequences

Sources: [examples/animation/main.rs:316-344](), [examples/animation/main.rs:39-314]()

## Key Bindings for the Animation Example

The animation example uses the following key bindings:

| Key | Action |
|-----|--------|
| Space | Play/toggle current animation |
| D | Play a sequence of animations |
| Left Arrow | Step backward in current animation |
| Right Arrow | Step forward in current animation |
| F | Set animation rate to 1.0 (normal speed) |
| V | Set animation rate to 0.0 (pause) |
| H | Set animation rate to 0.5 (half speed) |
| R | Select rotation animation |
| S | Select scale animation |
| T | Select translation animation |
| Escape | Quit the example |

Sources: [examples/animation/main.rs:156-276]()

## Running the Animation Example

To run the animation example, use the following command from the Amethyst root directory:

```
cargo run --example animation
```

This will compile and run the example, allowing you to experiment with the various animation features.

Sources: [examples/animation/main.rs:316-344]()

## Other Animation-Related Examples

While not focused specifically on animation, other examples in the Amethyst repository demonstrate related concepts:

1. **Arc Ball Camera Example** - Shows camera movement animations
   - [examples/arc_ball_camera/main.rs]()

2. **Fly Camera Example** - Demonstrates smooth camera movement
   - [examples/fly_camera/main.rs]()

3. **Renderable Example** - Contains animated light movement
   - [examples/renderable/main.rs]()

These examples can provide additional insight into how animations can be used in different contexts within your Amethyst game.

Sources: [examples/arc_ball_camera/main.rs:1-187](), [examples/fly_camera/main.rs:1-197](), [examples/renderable/main.rs:1-311]()

---

# Page: Rendering Examples

# Rendering Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- examples/rendy/main.rs

</details>



This page documents the rendering examples in Amethyst that demonstrate the engine's rendering capabilities through practical implementations. These examples showcase how to use Amethyst's rendering system, which is built on top of the `rendy` graphics framework, which itself is based on `gfx-hal`. The examples cover various rendering techniques including 2D sprites, 3D physically-based rendering (PBR), transparency, and more.

For information about the core rendering architecture, see [Rendering System](#3). For details about asset management used in these examples, see [Asset Management](#4).

## Overview of Rendering Examples

Amethyst provides several rendering examples to demonstrate different rendering capabilities of the engine. The main comprehensive example is found in the `examples/rendy` directory, which showcases multiple rendering techniques in a single application.

```mermaid
flowchart TD
    A["Rendering Examples"] --> B["Main Rendy Example"]
    A --> C["2D Rendering"]
    A --> D["3D Rendering"]
    A --> E["Special Effects"]
    
    B --> B1["Multiple rendering modes"]
    B --> B2["Light types"]
    B --> B3["Material properties"]
    
    C --> C1["Sprites and Spritesheets"]
    C --> C2["Flat2D rendering"]
    C --> C3["Transparency"]
    
    D --> D1["PBR rendering"]
    D --> D2["Shaded rendering"]
    D --> D3["Flat rendering"]
    
    E --> E1["Skybox"]
    E --> E2["Debug lines"]
    E --> E3["Tinted objects"]
```

Sources:
- [examples/rendy/main.rs:1-694]()
- [amethyst_rendy/src/lib.rs:1-125]()

## Main Rendy Example

The main rendering example is a comprehensive showcase that demonstrates multiple rendering techniques in a single application. It creates a scene with the following elements:

1. A grid of spheres with varying metallic and roughness properties
2. Multiple colored point lights
3. Transparent and opaque objects
4. Animation support
5. Switchable rendering modes (Flat, Shaded, PBR)

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["RenderToWindow plugin"]
    A --> C["RenderSwitchable3D plugin"]
    A --> D["RenderFlat2D plugin"]
    A --> E["RenderDebugLines plugin"]
    A --> F["RenderSkybox plugin"]
    
    C --> G["RenderPbr3D"]
    C --> H["RenderShaded3D"]
    C --> I["RenderFlat3D"]
    
    subgraph "Example State"
        J["Example struct"]
        K["Orbit system"]
        L["Toggle render mode"]
        M["Create spheres with<br/>varying materials"]
        N["Create colored lights"]
        O["Create tinted crates"]
    end
```

Sources:
- [examples/rendy/main.rs:58-323]()
- [examples/rendy/main.rs:642-693]()

### Key Components

The main rendering example demonstrates several key components:

1. **RenderSwitchable3D** - A custom render plugin that allows switching between different 3D rendering techniques (PBR, Shaded, Flat) at runtime by pressing the 'E' key.

2. **Material Properties** - The example creates a grid of spheres with varying metallic and roughness properties, demonstrating PBR material capabilities.

3. **Multiple Light Types** - The example creates several point lights with different colors and positions.

4. **Tinted Objects** - Demonstrates how to apply color tints to objects using the `Tint` component.

Sources:
- [examples/rendy/main.rs:165-245]()
- [examples/rendy/main.rs:247-300]()
- [examples/rendy/main.rs:462-500]()
- [examples/rendy/main.rs:657-693]()

### Example Initialization

The example is initialized with the following steps:

1. Create spheres with different metallic and roughness properties
2. Create colored lights
3. Create tinted crates
4. Set up a camera with fly controls
5. Set up animation components
6. Initialize debug lines

The render mode can be toggled during runtime using the 'E' key, cycling between PBR, Shaded, and Flat rendering modes.

```mermaid
sequenceDiagram
    participant M as "main()"
    participant E as "Example"
    participant R as "RenderingBundle"
    participant G as "GraphCreator"
    
    M->>E: new()
    M->>R: with_plugin(RenderSwitchable3D)
    M->>E: on_start()
    E->>E: Create materials
    E->>E: Create spheres
    E->>E: Create lights
    E->>E: Create tinted crates
    E->>E: Create camera
    
    E->>E: handle_event()
    Note over E: Toggle render mode with 'E' key
    
    E->>G: rebuild()
    G->>R: build new render graph
```

Sources:
- [examples/rendy/main.rs:58-143]()
- [examples/rendy/main.rs:325-433]()
- [examples/rendy/main.rs:545-654]()

## 2D Rendering Examples

### Sprite Rendering

The main example demonstrates 2D sprite rendering alongside 3D content. It includes:

1. Loading sprite sheets from files
2. Creating sprite entities with transforms
3. Applying tints to sprites
4. Rendering sprites with transparency

The sprite rendering system in Amethyst uses a specialized renderer (`RenderFlat2D`) that efficiently renders quads with textures. This approach is more efficient than using a general-purpose mesh renderer for 2D elements.

```mermaid
flowchart TD
    A["SpriteRender Component"] --> B["Transform Component"]
    A --> C["Optional Tint Component"]
    A --> D["SpriteSheet Asset"]
    D --> E["Texture Asset"]
    D --> F["Sprites Asset"]
    
    G["RenderFlat2D"] --> H["DrawFlat2DDesc"]
    I["RenderFlat2DTransparent"] --> J["DrawFlat2DTransparentDesc"]
    
    K["SpriteVisibility System"] --> L["Visibility Sorting"]
    
    M["Sprite Structure"] --> N["width/height"]
    M --> O["offsets"]
    M --> P["texture coordinates"]
```

Sources:
- [amethyst_rendy/src/sprite/mod.rs:1-135]()
- [amethyst_rendy/src/sprite/mod.rs:182-204]()
- [amethyst_rendy/src/pass/flat2d.rs:1-50]()
- [examples/rendy/main.rs:435-501]()

### Sprite Sheets

Amethyst supports two types of sprite sheets:

1. **List-based** - Manually defined sprites with explicit positions and sizes
2. **Grid-based** - Automatically generated sprites in a grid layout

Sprite sheets can be defined in RON format and loaded as assets:

```mermaid
flowchart LR
    A["RON Sprite Definition"] --> B["SpriteList or SpriteGrid"]
    B --> C["Sprites Asset"]
    D["Image File"] --> E["Texture Asset"]
    
    C --> F["SpriteSheet"]
    E --> F
    
    F --> G["SpriteRender Component"]
    G --> H["Entity"]
```

Sources:
- [amethyst_rendy/src/sprite/mod.rs:250-290]()
- [amethyst_rendy/src/sprite/mod.rs:367-398]()
- [amethyst_rendy/src/sprite/mod.rs:401-491]()

## 3D Rendering Examples

### PBR Rendering

Physically-Based Rendering (PBR) is one of the main 3D rendering techniques demonstrated in the examples. The PBR system in Amethyst:

1. Supports metallic-roughness workflow
2. Uses a full texture set (albedo, normal, metallic-roughness, etc.)
3. Supports different light types
4. Can render both opaque and transparent objects

The example demonstrates PBR rendering by creating spheres with varying metallic and roughness properties.

```mermaid
flowchart TD
    A["RenderPbr3D Plugin"] --> B["DrawPbrDesc"]
    B --> C["DrawPbr"]
    
    D["Entity"] --> E["Mesh Component"]
    D --> F["Material Component"]
    D --> G["Transform Component"]
    
    F --> H["TextureSet"]
    H --> I["Albedo Texture"]
    H --> J["Normal Texture"]
    H --> K["MetallicRoughness Texture"]
    H --> L["AmbientOcclusion Texture"]
    H --> M["Emission Texture"]
    H --> N["Cavity Texture"]
    
    O["Light Components"] --> P["PointLight"]
    O --> Q["DirectionalLight"]
    O --> R["SpotLight"]
```

Sources:
- [amethyst_rendy/src/pass/pbr.rs:1-53]()
- [amethyst_rendy/src/pod.rs:273-290]()
- [examples/rendy/main.rs:170-202]()
- [examples/rendy/main.rs:247-300]()

### Rendering Modes

The main rendering example demonstrates how to switch between different rendering modes at runtime:

1. **PBR** - Full physically-based rendering with metallic-roughness workflow
2. **Shaded** - Simplified lighting model without PBR properties
3. **Flat** - Basic rendering without lighting calculations

This is implemented through a custom `RenderSwitchable3D` plugin that selects the appropriate rendering pipeline based on the current mode.

```mermaid
flowchart TD
    A["RenderSwitchable3D"] --> B["KeyPress 'E'"]
    B -->|"Cycle"| C["RenderMode Enum"]
    
    C -->|"RenderMode::Pbr"| D["RenderPbr3D"]
    C -->|"RenderMode::Shaded"| E["RenderShaded3D"]
    C -->|"RenderMode::Flat"| F["RenderFlat3D"]
    
    G["GraphCreator::rebuild"] -->|"Check mode"| H["Create appropriate pipeline"]
```

Sources:
- [examples/rendy/main.rs:110-113]()
- [examples/rendy/main.rs:336-356]()
- [examples/rendy/main.rs:657-693]()

## Creating Sprites and Tinted Objects

The example demonstrates how to create sprites and apply tints to them. This is done through:

1. Loading a sprite sheet
2. Creating sprite render components
3. Applying tint components to entities

### Sprite Creation

```mermaid
flowchart TD
    A["load_crate_spritesheet()"] --> B["Create texture handle"]
    B --> C["Load spritesheet definition"]
    C --> D["Return SpriteSheet handle"]
    
    E["create_tinted_crates()"] --> F["Create SpriteRender"]
    F --> G["Create Transform"]
    G --> H["Set position and scale"]
    
    I["Create entity"] --> J["Add SpriteRender"]
    I --> K["Add Transform"]
    I --> L["Add Tint component"]
```

Sources:
- [examples/rendy/main.rs:435-459]()
- [examples/rendy/main.rs:462-501]()
- [amethyst_rendy/src/pod.rs:317-369]()

## Animation Integration

The rendering examples also demonstrate how animation integrates with the rendering system. The main example shows:

1. Loading animations from GLTF files
2. Creating animation sets
3. Controlling animations at runtime (toggling, cycling)

```mermaid
flowchart TD
    A["toggle_or_cycle_animation()"] --> B["Get AnimationSet"]
    B --> C["Check if animation exists"]
    C -->|"Yes"| D["Toggle animation"]
    C -->|"No"| E["Add animation"]
    
    F["Example::update()"] --> G["Handle animation completion"]
    G --> H["Start sprite animation"]
```

Sources:
- [examples/rendy/main.rs:9]()
- [examples/rendy/main.rs:54]()
- [examples/rendy/main.rs:339-345]()
- [examples/rendy/main.rs:396-429]()
- [examples/rendy/main.rs:503-531]()

## Implementation Details

### Sprite Processing

The sprite rendering system in Amethyst converts sprite definitions into renderable data through several transformations:

1. Loading sprite sheet definitions (either list-based or grid-based)
2. Converting to individual sprite data with proper texture coordinates
3. Creating vertex data for the GPU that includes position, rotation, texture coordinates, and tint

```mermaid
flowchart TD
    A["SpriteRender Component"] --> B["SpriteSheet Asset"]
    B --> C["Sprites Asset"]
    C --> D["build_sprites()"]
    D --> E["Array of Sprite structs"]
    
    F["DrawFlat2D::prepare"] --> G["Gather visible sprites"]
    G --> H["Create SpriteArgs for each sprite"]
    H --> I["Group by texture"]
    I --> J["Write to vertex buffer"]
```

Sources:
- [amethyst_rendy/src/sprite/mod.rs:367-398]()
- [amethyst_rendy/src/pod.rs:303-369]()
- [amethyst_rendy/src/pass/flat2d.rs:101-176]()

### Render Pipeline Creation

The rendering examples demonstrate how to create custom render pipelines:

```mermaid
flowchart TD
    A["build_sprite_pipeline()"] --> B["Create pipeline layout"]
    B --> C["Load shaders"]
    C --> D["Configure pipeline settings"]
    D --> E["Build pipeline"]
    
    F["DrawFlat2DDesc::build"] --> G["Create descriptor sets"]
    G --> H["Create vertex buffer"]
    H --> I["Call build_sprite_pipeline"]
    I --> J["Create DrawFlat2D instance"]
```

Sources:
- [amethyst_rendy/src/pass/flat2d.rs:392-450]()
- [amethyst_rendy/src/pass/flat2d.rs:49-87]()

## Creating Custom Rendering Examples

To create your own rendering examples, you would typically:

1. Create an application with a state that implements `SimpleState`
2. In the `on_start` method, create the necessary entities with rendering components
3. Configure the rendering bundle with the appropriate plugins
4. Handle input events to interact with the rendering system

The main example demonstrates a pattern for creating switchable rendering modes that can be adapted for other custom rendering examples.

```mermaid
flowchart TD
    A["Create Application"] --> B["Add RenderingBundle"]
    B --> C["Configure with plugins"]
    C --> D["Create State implementation"]
    
    E["on_start()"] --> F["Create entities"]
    F --> G["Add rendering components"]
    
    H["handle_event()"] --> I["Process input"]
    I --> J["Update render state"]
```

Sources:
- [examples/rendy/main.rs:545-654]()
- [examples/rendy/main.rs:58-143]()
- [examples/rendy/main.rs:325-433]()

## Summary

The rendering examples in Amethyst demonstrate a wide range of rendering capabilities, from simple 2D sprites to complex 3D PBR rendering. These examples provide practical implementations that can be used as a starting point for developing custom rendering systems.

Key takeaways:
1. Amethyst's rendering system is built on top of the `rendy` framework
2. The rendering pipeline can be configured with various plugins for different rendering techniques
3. The system supports 2D and 3D rendering, including sprites, PBR, and special effects
4. Custom rendering modes can be implemented by creating custom render plugins
5. The rendering system integrates with other engine systems like animation and input handling

For more detailed information about specific rendering techniques, see the [Rendering System](#3) page. For information on asset management for rendering, see [Asset Management](#4).

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/ci.yml
- .rusty-hook.toml
- bors.toml
- docs-nginx.conf.sigil
- docs/CONTRIBUTING.md
- script/pre-commit

</details>



This document provides comprehensive information for developers who want to contribute to the Amethyst game engine. It covers the contribution process, development workflows, testing procedures, and the continuous integration pipeline. For information about the engine's architecture, see [Core Architecture](#2).

## Overview of the Contribution Process

Amethyst is an open-source project that welcomes contributions from the community. All interactions with the project are subject to the project's Code of Conduct as specified in [docs/CONTRIBUTING.md:1-1]().

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Set Up Development Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Run Tests & Lints"]
    F --> G{"All Checks Pass?"}
    G -->|"No"| E
    G -->|"Yes"| H["Create Pull Request"]
    H --> I["CI Pipeline Runs"]
    I --> J{"CI Passes?"}
    J -->|"No"| E
    J -->|"Yes"| K["Code Review"]
    K --> L{"Changes Requested?"}
    L -->|"Yes"| E
    L -->|"No"| M["Reviewer: bors r+"]
    M --> N["Bors Runs Final Tests"]
    N --> O{"Tests Pass?"}
    O -->|"No"| E
    O -->|"Yes"| P["Merged into Main Branch"]
```

Sources: [docs/CONTRIBUTING.md:37-181]()

## Setting Up the Development Environment

To start contributing to Amethyst, you need to set up a proper development environment:

1. Install [git lfs](https://git-lfs.github.com/) as it's required for handling large binary assets
2. Fork the Amethyst repository on GitHub
3. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/amethyst.git
   cd amethyst
   ```
4. Set up upstream remote for syncing your fork:
   ```bash
   git remote add upstream git@github.com:amethyst/amethyst.git
   ```

Sources: [docs/CONTRIBUTING.md:41-46]()

## Development Workflow

### Branch Management

When you clone the repository, you'll be on the `main` branch, which contains all new work that hasn't been released yet. For adding new features, base your work off this branch. If you're fixing an issue in an older release, check out the appropriate tag using `git checkout TAG` (e.g., `v0.8.0`).

### Making Changes

1. Create a branch for your changes:
   ```bash
   git checkout -b my-feature-branch
   ```
2. Make your changes, following the [Git Style Guide](https://github.com/agis/git-style-guide) and [Commit Message Guidelines](https://gist.github.com/robertpainsi/b632364184e70900af4ab688decf6f53)
3. Keep your branch updated with upstream changes:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

Sources: [docs/CONTRIBUTING.md:47-181]()

### Testing Changes

Before submitting your pull request, ensure all these checks pass:

```mermaid
flowchart LR
    A["Your Code Changes"] --> B["Rust Formatting"]
    A --> C["Clippy Lints"]
    A --> D["Unit Tests"]
    A --> E["Run Examples"]
    A --> F["Documentation"]
    
    B --> B1["cargo +nightly fmt --all"]
    C --> C1["cargo +nightly clippy --workspace --all-targets --all-features -Z unstable-options"]
    D --> D1["cargo test --workspace --all-features"]
    E --> E1["cargo run -p $YOUR_EXAMPLE"]
    F --> F1["mdbook test -L ./target/debug/deps book"]
    
    B1 --> G["Ready for PR"]
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
```

The repository includes a pre-commit hook script at [script/pre-commit]() that can help automate some of these checks before committing.

Sources: [docs/CONTRIBUTING.md:53-69](), [.rusty-hook.toml:1-12](), [script/pre-commit:1-18]()

## Pull Request Process

### Submission Requirements

When submitting a pull request, ensure the following:

1. Your PR is rebased on a recent version of the target branch.
2. All linting and testing commands pass:
   - Code formatting with `cargo +nightly fmt --all`
   - Linting with `cargo +nightly clippy`
   - Tests with `cargo test --workspace --all-features`
   - Examples work correctly
   - Documentation is updated if needed
3. You have granted non-exclusive rights to your code under both the MIT License and Apache License 2.0.
4. For new features or changes to existing features, documentation and examples are updated.

Sources: [docs/CONTRIBUTING.md:53-69](), [.github/pull_request_template.md:24-31]()

### Code Review Process

After submitting your PR:

1. Wait for a review from a trusted contributor or member.
2. If no one responds, you can mention a developer or ask for review on Discord.
3. Address any feedback by making additional commits.
4. Once approved, your code will be merged using the Bors merge bot.

### Merge Process with Bors

Amethyst uses [Bors](https://bors.tech/) to manage the merging of pull requests:

```mermaid
flowchart TD
    A["Pull Request with Approvals"] --> B["Reviewer Types 'bors r+'"]
    B --> C["Bors Creates Staging Branch"]
    C --> D["CI Runs on Staging Branch"]
    D --> E{"All Tests Pass?"}
    E -->|"Yes"| F["Bors Merges to Main"]
    E -->|"No"| G["PR Marked as Failed"]
    G --> H["Author Fixes Issues"]
    H --> A
    
    subgraph "Special Cases"
        I["Urgent Fix PR"] --> J["Expedited Review"]
        J --> K["Immediate 'bors r+'"]
        K --> C
        
        L["Architecture Change / RFC"] --> M["3+ Member Approvals Required"]
        M --> N["Extended Review Period"]
        N --> B
    end
```

The merge protocol includes these rules:

1. PRs must be approved by at least one trusted contributor or member
2. Merging is done with `bors r+` or `bors r=@reviewer1, @reviewer2` for multiple reviewers
3. Only block merging if the changes are relevant to a team you've joined

Special cases include:
- Urgent fixes can bypass some review requirements
- Experimental branches have relaxed review requirements
- Architecture changes (labeled `type: RFC`) need at least three approvals from members

Sources: [docs/CONTRIBUTING.md:86-118](), [bors.toml:1-31]()

## Continuous Integration Pipeline

Amethyst uses GitHub Actions for continuous integration testing of all pull requests and pushes to protected branches.

```mermaid
flowchart TD
    A["PR Created/Updated"] --> B["GitHub Actions CI Triggered"]
    
    B --> C1["macOS Tests"]
    B --> C2["Windows Tests"] 
    B --> C3["Ubuntu Tests"]
    
    subgraph "Each Platform Matrix"
        C1 --> D1["Rust Stable"]
        C1 --> D2["Rust Beta"]
        C1 --> D3["Rust Nightly"]
    end
    
    D3 --> E1["Format Check"]
    D3 --> E2["Clippy Lint Check"]
    
    D1 --> F1["Unit Tests"]
    D1 --> F2["Documentation Tests"]
    D1 --> F3["Book Build & Test"]
    
    E1 --> G["CI Results Reported"]
    E2 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    
    G --> H["Bors Merge Decision"]
```

The CI process tests on multiple operating systems (macOS, Windows, Ubuntu) and multiple Rust toolchains (stable, beta, nightly). It performs several checks:

1. Code formatting with `rustfmt`
2. Linting with `clippy`
3. Running tests with `cargo test`
4. Testing documentation examples
5. Building and testing the book with `mdbook`

The `.github/workflows/ci.yml` file defines the complete CI pipeline configuration.

Sources: [.github/workflows/ci.yml:1-86](), [bors.toml:1-31]()

## Profiling the Engine

Amethyst includes built-in profiling capabilities that can help identify performance bottlenecks:

1. Build the engine with the `profiler` feature:
   ```bash
   cargo build --release --features profiler
   ```
   
2. Run your application or example with profiling enabled:
   ```bash
   cargo run -p my_example --release --features profiler
   ```
   
3. After the application shuts down, a `thread_profile.json` file will be generated
   
4. View this file in Chromium's tracing utility:
   - Launch Chromium/Chrome
   - Navigate to `about:tracing`
   - Click "Load" and select the `thread_profile.json` file

This provides detailed timing information about engine performance. Amethyst uses the same profiling method as [webrender](https://github.com/servo/webrender).

Sources: [docs/CONTRIBUTING.md:272-293]()

## Documentation Guidelines

Documentation is a vital part of the Amethyst project. There are two main types of documentation:

1. **API documentation** - Generated from source code comments with Rustdoc
2. **The Amethyst book** - Written in Markdown and built with mdBook

When contributing to documentation, follow these guidelines:

- Lines should not exceed 80 characters in length
- Use reference-style Markdown links for external links
- Rust code snippets should be compilable when possible
- Format code snippets with triple backticks and the `rust` modifier
- Use `#` to hide lines necessary for compilation but irrelevant to the example
- Use `//` for in-code comments

To test documentation:

```bash
# First clean up artifacts and rebuild
rm -rf ./target/debug/deps/libamethyst*
cargo test --workspace --features=empty,tiles --no-run

# Test the book
mdbook test -L ./target/debug/deps book

# Serve the book locally to preview
mdbook serve book
```

Sources: [docs/CONTRIBUTING.md:183-269]()

## Useful Resources

- [Amethyst Discord](https://discord.gg/amethyst) - The project's public chat room
- Design Inspiration resources listed in [docs/CONTRIBUTING.md:298-305]()
- Rust resources:
  - [The Rust Programming Language](https://doc.rust-lang.org/book/)
  - [Rust By Example](http://rustbyexample.com/)
- Git resources:
  - [How to write a Git commit message](https://chris.beams.io/posts/git-commit/)

Sources: [docs/CONTRIBUTING.md:294-334]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/ci.yml
- .rusty-hook.toml
- docs/CONTRIBUTING.md
- script/pre-commit

</details>



This document outlines the process and requirements for contributing to the Amethyst game engine. It covers how to submit issues, create pull requests, follow coding standards, write documentation, and adhere to the project's workflow. All interactions with the Amethyst project are subject to the project's Code of Conduct.

## Ways to Contribute

Amethyst is an open-source project that values community contributions across several areas:

| Contribution Type | Description |
|-------------------|-------------|
| Issue Reporting | Reporting bugs or requesting features |
| Code Contributions | Implementing new features or fixing bugs |
| Documentation | Improving API docs, the Amethyst book, or examples |
| Testing | Writing tests, trying experimental features |

Sources: [docs/CONTRIBUTING.md:5-11]()

## Issue Submission Process

When reporting bugs or requesting features, please submit your issue to the appropriate tracker:

- Engine issues: Issues with the game engine or documentation
- Tools issues: Issues with the toolchain surrounding the engine
- Website issues: Issues with the website and community updates

Before submitting an issue, search existing issues to avoid duplicates. Note that Amethyst does not officially support beta or nightly channels of Rust.

Sources: [docs/CONTRIBUTING.md:13-35]()

## Pull Request Workflow

```mermaid
flowchart TD
    A["Fork Amethyst Repository"] --> B["Clone Fork to Local Machine"]
    B --> C["Set up git-lfs"]
    C --> D["Make Code Changes"]
    D --> E["Lint and Test Code"]
    E --> F["Commit Changes"]
    F --> G["Push to Your Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Bors Merges PR"]
    
    style A stroke-width:2
    style J stroke-width:2
```

### Setting Up Your Environment

Before contributing code, ensure you have:

1. [git-lfs](https://git-lfs.github.com/) installed (required for repository assets)
2. A fork of the Amethyst repository
3. A local clone of your fork

When cloning, you'll be on the `master` branch, which contains all new work that hasn't been released yet. For bugfixes to older releases, check out the appropriate release tag.

Sources: [docs/CONTRIBUTING.md:38-49]()

### Coding Standards

Contributors should follow:
- [Git Style Guide](https://github.com/agis/git-style-guide)
- [Commit Message Guidelines](https://gist.github.com/robertpainsi/b632364184e70900af4ab688decf6f53)

The repository includes pre-commit hooks to help automate style checks.

Sources: [docs/CONTRIBUTING.md:50-52](), [.rusty-hook.toml:1-9](), [script/pre-commit:1-18]()

## Pull Request Requirements

```mermaid
flowchart TD
    A["PR Created"] --> B["Ensure PR is Rebased on Latest"]
    B --> C["Run Required Commands"]
    C --> D1["rustup update stable nightly"]
    C --> D2["cargo +nightly fmt --all"]
    C --> D3["cargo +nightly clippy --workspace"]
    C --> D4["cargo test --workspace --all-features"]
    C --> D5["cargo run -p $YOUR_EXAMPLE"]
    
    B --> E["Ensure Dual-License Agreement"]
    B --> F["Update Documentation & Examples"]
    
    D1 & D2 & D3 & D4 & D5 & E & F --> G["Submit PR for Review"]
    G --> H["Wait for Reviewer Feedback"]
    H --> I["Address Feedback"]
    I --> J["Approved by at least one reviewer"]
    J --> K["Merged using 'bors r+'"]
    
    style A stroke-width:2
    style K stroke-width:2
```

Before submitting your pull request, ensure:

1. Your PR is rebased on a recent version of the appropriate branch
2. All required commands complete without warnings or errors
3. You've granted non-exclusive right to your code under both MIT and Apache 2.0 licenses
4. Documentation and examples are updated for new features or changes

The CI workflow will test your PR with all features enabled across multiple platforms and Rust versions.

Sources: [docs/CONTRIBUTING.md:53-84](), [.github/workflows/ci.yml:1-86](), [.github/pull_request_template.md:1-32]()

## Protocol for Merging Pull Requests

```mermaid
stateDiagram-v2
    [*] --> PullRequestSubmitted
    
    PullRequestSubmitted --> InReview: PR opened
    
    InReview --> ChangesRequested: Reviewer requests changes
    ChangesRequested --> InReview: Author makes changes
    
    InReview --> Approved: At least one trusted contributor approves
    
    Approved --> AwaitingMerge: "bors r+" command issued
    
    AwaitingMerge --> TestingInStaging: Bors pushes to staging branch
    TestingInStaging --> Merged: CI passes
    TestingInStaging --> Failed: CI fails
    
    Failed --> InReview: Fix issues
    
    Merged --> [*]
```

The Amethyst repository follows these rules for merging pull requests:

1. PRs must be approved by at least one trusted contributor or member
2. Merging is done with `bors r+` (not manually)
3. Multiple reviewers can be specified with `bors r=@reviewer1, @reviewer2`
4. You may only block merging if the changes are relevant to an org team you have joined

Special cases exist for:
- Urgent fixes (no approval required, immediate merge)
- Experimental branches (no need to use bors, CI may fail)
- Architecture changes (labeled as `type: RFC`, requires three members' approval)

Sources: [docs/CONTRIBUTING.md:86-118]()

## Dealing With Upstream Changes

When integrating upstream changes with your branch, Amethyst recommends rebasing rather than creating merge commits:

1. Set up an upstream remote:
   ```bash
   # For ssh (preferred)
   git remote add upstream git@github.com:amethyst/amethyst.git
   # For https
   git remote add upstream https://github.com/amethyst/amethyst.git
   ```

2. Ensure your origin points to your fork

3. Rebase your branch onto upstream:
   ```bash
   git fetch upstream
   git checkout <your-branch>
   git rebase upstream/<branch-to-sync-with>
   ```

This approach keeps the commit history clean and linear.

Sources: [docs/CONTRIBUTING.md:119-181]()

## Documentation Guidelines

```mermaid
flowchart TD
    subgraph "Documentation Types"
        A1["API Documentation (Rustdoc)"]
        A2["Amethyst Book (mdBook)"]
    end
    
    A1 --> B1["Source Code Comments"]
    B1 --> C1["/// for functions, struct fields"]
    B1 --> C2["//! for modules, crates"]
    
    A2 --> B2["Markdown Files"]
    B2 --> C3["Individual chapters in book/src/"]
    
    C1 & C2 --> D1["cargo test --doc"]
    C3 --> D2["mdbook test book -L ./target/debug/deps"]
    
    D1 & D2 --> E["Documentation Passes Tests"]
    E --> F["Pull Request"]
```

Amethyst has two main types of documentation:

1. **API documentation** - Generated from source code comments using Rustdoc
2. **The Amethyst book** - Written in Markdown and generated using mdBook

Documentation standards:
- Lines must not exceed 80 characters in length
- Use reference-style Markdown links for external links
- Use inline-style links for same-page anchors
- Rust code snippets should be compilable when possible
- Code snippets should use triple backticks with the `rust` modifier

To test documentation examples:
```bash
# For API docs
cargo test --doc

# For the book
rm -rf ./target/debug/deps/libamethyst*
cargo test --workspace --features=empty,tiles --no-run
mdbook test -L ./target/debug/deps book
mdbook serve book  # Preview the book in a browser
```

Sources: [docs/CONTRIBUTING.md:183-271]()

## Profiling the Engine

To profile the Amethyst engine, build it with the `profiler` feature:

```bash
cargo build --release --features profiler
```

Or run an example with profiling enabled:

```bash
cargo run -p my_example --release --features profiler
```

After shutdown, a `thread_profile.json` file is generated with performance information. This file can be viewed in Chromium's tracing utility (accessible at `about:tracing`).

Sources: [docs/CONTRIBUTING.md:272-293]()

## Continuous Integration

```mermaid
flowchart TD
    A["Pull Request Created/Updated"] --> B["GitHub Actions CI Triggered"]
    
    B --> C1["Run on Ubuntu"]
    B --> C2["Run on Windows"]
    B --> C3["Run on macOS"]
    
    C1 & C2 & C3 --> D1["Test on Stable Rust"]
    C1 & C2 & C3 --> D2["Test on Beta Rust"]
    C1 & C2 & C3 --> D3["Test on Nightly Rust"]
    
    D1 & D2 & D3 --> E1["Compile & Check"]
    E1 --> E2["Run Rustfmt (Nightly only)"]
    E2 --> E3["Run Clippy (Nightly only)"]
    E3 --> E4["Run Tests"]
    E4 --> E5["Run Doc Tests"]
    E5 --> E6["Build & Test Book (Stable Ubuntu only)"]
    
    E6 --> F["All Tests Pass"]
    F --> G["PR Ready for Review"]
```

Amethyst uses GitHub Actions for continuous integration testing. The CI pipeline:

1. Runs on multiple platforms (Ubuntu, macOS, Windows)
2. Tests with multiple Rust toolchains (stable, beta, nightly)
3. Performs formatting checks (on nightly)
4. Runs Clippy linting (on nightly)
5. Executes all tests with all features enabled
6. Tests documentation examples
7. Builds and tests the Amethyst book (on stable Ubuntu)

PRs must pass CI before being merged. The CI configuration is defined in the repository's workflow files.

Sources: [.github/workflows/ci.yml:1-86]()

## Useful Resources

For contributors, these resources may be helpful:

- [Amethyst Discord](https://discord.gg/amethyst) - The project's public chat room
- [Rust By Example](http://rustbyexample.com/) - Get acquainted with Rust
- [The Rust Programming Language](https://doc.rust-lang.org/book/) - The canonical Rust book
- [Git Commit Message Guidelines](https://chris.beams.io/posts/git-commit/)

Sources: [docs/CONTRIBUTING.md:294-311]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/ci.yml
- .rusty-hook.toml
- bors.toml
- docs-nginx.conf.sigil
- docs/CONTRIBUTING.md
- script/pre-commit

</details>



This document describes the Continuous Integration and Continuous Deployment system used in the Amethyst game engine project. It covers the automated processes that ensure code quality, verify functionality, and deploy documentation across different platforms and Rust toolchains.

## Overview of the CI/CD Pipeline

The Amethyst project employs a robust CI/CD pipeline to maintain code quality and ensure consistent behavior across platforms. This pipeline includes local development checks, GitHub Actions workflows, a pull request review process, and automated documentation deployment.

```mermaid
flowchart TD
    A["Developer Workflow"] --> B["Local Checks"]
    A --> C["Pull Request"]
    C --> D["GitHub Actions CI"]
    D --> E["Bors Merge Bot"]
    E --> F["Merge to Main"]
    F --> G["Documentation Deployment"]
    
    B --> B1["Pre-commit Hooks"]
    B --> B2["Rustfmt"]
    B --> B3["Clippy"]
    
    D --> D1["Test Matrix"]
    D --> D2["Documentation Tests"]
    
    E --> E1["Staging Branch Tests"]
    E --> E2["Automated Merging"]
```

Sources: [.github/workflows/ci.yml](), [bors.toml](), [docs/CONTRIBUTING.md]()

## Local Development Checks

Before code reaches the CI pipeline, developers can use several local tools to ensure code quality and prevent issues.

```mermaid
flowchart TD
    A["Local Development"] --> B["Pre-commit Hooks"]
    B --> C{"Run Checks?"}
    C -->|"Yes"| D["cargo check"]
    C -->|"No"| G["Commit Code"]
    D --> E["cargo clippy"]
    E --> F["cargo fmt"]
    F --> G
    G --> H["Push to GitHub"]
    H --> I["Create Pull Request"]
```

Amethyst provides two mechanisms for pre-commit checks:

1. **Manual pre-commit script**: Can be installed by copying `script/pre-commit` to `.git/hooks/pre-commit`. This script:
   - Prompts the developer if they want to lint their code
   - Runs checks, clippy, and formatting if they agree

2. **Rusty Hook configuration**: Defined in `.rusty-hook.toml`, it automatically runs:
   - `cargo check --workspace --all-targets --all-features`
   - `cargo fix --workspace --all-features --allow-dirty --allow-staged`
   - `cargo +nightly clippy -Z unstable-options --workspace --all-features --fix --allow-dirty --allow-staged`
   - `cargo +nightly fmt --all`

These tools help maintain code quality and consistency before code reaches the repository.

Sources: [script/pre-commit:1-18](), [.rusty-hook.toml:1-12](), [docs/CONTRIBUTING.md:60-69]()

## GitHub Actions CI Workflow

The core of Amethyst's CI pipeline is implemented using GitHub Actions. The workflow runs on three events:

1. Push to `main` branch
2. Push to `staging` or `trying` branches (used by Bors)
3. All pull requests

```mermaid
flowchart TD
    A["Trigger CI"] --> B["Setup Test Matrix"]
    
    B --> C["Platform: macOS, Windows, Ubuntu"]
    B --> D["Toolchain: stable, beta, nightly"]
    
    C --> E["Test Combinations"]
    D --> E
    
    E --> F["Install Dependencies"]
    F --> G["Setup Rust Toolchain"]
    G --> H["Run Tests"]
    
    H --> H1["Format Check\n(nightly only)"]
    H --> H2["Clippy Lint\n(nightly only)"]
    H --> H3["Workspace Tests"]
    H --> H4["Doc Tests"]
    H --> H5["mdBook Build\n(Ubuntu/stable only)"]
```

The CI workflow matrix includes:

| Platform | Rust Toolchain |
|----------|---------------|
| macOS-latest | stable, beta, nightly |
| windows-latest | stable, beta, nightly |
| ubuntu-18.04 | stable, beta, nightly |

For each combination, the workflow:

1. Installs platform-specific dependencies
2. Sets up the specified Rust toolchain
3. Runs formatting checks (`cargo fmt`) on nightly builds
4. Runs linting with Clippy on nightly builds
5. Runs all tests with all features enabled
6. Tests documentation examples
7. Builds and tests the mdBook documentation on Ubuntu/stable

This comprehensive test matrix ensures Amethyst functions correctly across different platforms and Rust versions.

Sources: [.github/workflows/ci.yml:1-86]()

## Bors Integration for Pull Request Merging

Amethyst uses the Bors merge bot to ensure all code merged into the main branch passes testing. This prevents broken code from entering the main branch due to race conditions between testing and merging.

```mermaid
flowchart TD
    A["Pull Request"] --> B["Manual Code Review"]
    B --> C{"Approved?"}
    C -->|"No"| D["Request Changes"]
    D --> B
    C -->|"Yes"| E["Reviewer: bors r+"]
    E --> F["Bors pushes to staging"]
    F --> G["CI runs on staging"]
    G --> H{"Tests Pass?"}
    H -->|"No"| I["Bors reports failure"]
    I --> B
    H -->|"Yes"| J["Bors merges to main"]
    
    K["PR with Block Label"] --> L["Bors blocks merge"]
```

The Bors workflow:

1. When a PR is approved, a reviewer comments with `bors r+`
2. Bors pushes the changes to a staging branch
3. CI runs on the staging branch
4. If tests pass, Bors merges the changes to main
5. If tests fail, Bors reports the failure and does not merge

Bors is configured to check for successful tests on specific GitHub Actions matrix combinations and block PRs with labels such as:
- `status: blocked`
- `status: discussing`
- `status: in progress`
- `status: needs triage`

Bors uses a 5-hour timeout to accommodate the lengthy build process.

Sources: [bors.toml:1-31](), [docs/CONTRIBUTING.md:87-118]()

## Special Merge Protocols

Amethyst has defined special protocols for different types of changes:

```mermaid
flowchart TD
    A["Pull Request Type"] --> B["Standard Change"]
    A --> C["Urgent Fix"]
    A --> D["Experimental Branch"]
    A --> E["Architecture Change"]
    
    B --> B1["1+ Approvals"]
    B --> B2["Merge with bors r+"]
    
    C --> C1["No Approval Required"]
    C --> C2["Immediate Merge with bors"]
    
    D --> D1["CI May Fail"]
    D --> D2["Direct Merge Allowed"]
    
    E --> E1["Label: type: RFC"]
    E --> E2["3+ Member Approvals"]
    E --> E3["Longer Review Period"]
```

The protocols vary based on the type of change:

1. **Standard changes**: Require one approval and merging with `bors r+`
2. **Urgent fixes**: Can bypass approval requirements and be merged immediately
3. **Experimental branches**: May bypass CI requirements and be merged directly
4. **Architecture changes**: Labeled as `type: RFC`, require at least three member approvals, and have a longer review period

These protocols ensure appropriate scrutiny based on the impact of the change.

Sources: [docs/CONTRIBUTING.md:101-118]()

## Documentation Deployment

Amethyst's documentation deployment is part of the CI/CD pipeline, ensuring the documentation stays current with the codebase.

```mermaid
flowchart TD
    A["Main Branch Changes"] --> B["CI Documentation Build"]
    B --> C["Deploy to Documentation Server"]
    C --> D["Nginx Web Server"]
    
    D --> E["Master Version\n(/master/)"]
    D --> F["Stable Version\n(/stable/)"]
    D --> G["WASM Version\n(/wasm/)"]
    
    H["User Browser"] --> D
```

The documentation process:

1. Documentation source files are written in Markdown format
2. During CI, the following steps occur:
   - The `mdbook` tool builds HTML from Markdown sources
   - `mdbook-linkcheck` verifies all links work
   - Code examples in documentation are tested to ensure they work
3. The built documentation is deployed to a web server
4. Nginx serves the documentation with multiple version paths:
   - `/master/` for the latest development version
   - `/stable/` for the latest stable release
   - `/wasm/` for the WebAssembly version

The Nginx server is configured to handle redirects and serve appropriate content types.

Sources: [.github/workflows/ci.yml:71-85](), [docs-nginx.conf.sigil:1-43]()

## Contributor Submission Checklist

To ensure contributions can be smoothly integrated, contributors should complete the following checklist before submitting a PR:

| Check | Command/Action |
|-------|---------------|
| Update Rust toolchains | `rustup update stable nightly` |
| Format code | `cargo +nightly fmt --all` |
| Run linting | `cargo +nightly clippy --workspace --all-targets --all-features -Z unstable-options` |
| Run all tests | `cargo test --workspace --all-features` |
| Test example | `cargo run -p $YOUR_EXAMPLE` |
| Update documentation | Modify relevant book sections and docs |
| Add tests | Include tests for new functionality |
| Create examples | Provide example usage |

The pull request template reminds contributors of these requirements and includes additional checkboxes to verify license acknowledgment and documentation updates.

Sources: [docs/CONTRIBUTING.md:54-84](), [.github/pull_request_template.md:1-32]()

## Handling Upstream Changes

For contributors working on branches that need to incorporate upstream changes, Amethyst recommends using rebase instead of merge commits.

```mermaid
flowchart TD
    A["Setup Upstream Remote"] --> B["Fetch Latest Changes"]
    B --> C["Rebase Branch"]
    C --> D{"Conflicts?"}
    D -->|"Yes"| E["Resolve Conflicts"]
    E --> C
    D -->|"No"| F["Force Push to Fork"]
    F --> G["Continue PR Process"]
```

The recommended workflow:

1. Set up an upstream remote pointing to the main Amethyst repository
2. Fetch latest changes with `git fetch upstream`
3. Rebase your branch with `git rebase upstream/<branch-to-sync-with>`
4. Resolve any conflicts if they occur
5. Force push to your fork once complete

This approach maintains a clean commit history and reduces merge complexities.

Sources: [docs/CONTRIBUTING.md:119-181]()