<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 1 Overview · fetched 2026-11-12 -->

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

