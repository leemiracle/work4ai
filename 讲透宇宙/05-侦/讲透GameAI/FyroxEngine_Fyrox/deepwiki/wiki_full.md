# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- README.md
- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



Fyrox is a feature-rich, production-ready, general purpose 2D/3D game engine written in Rust. This document provides a high-level overview of the engine's architecture, its main components, and how they interact to form a comprehensive game development platform.

For detailed information about specific components, please refer to their respective documentation sections, such as the [Editor](#2), [Resource Management](#3), or [Rendering System](#5).

## Purpose and Scope

Fyrox (formerly known as rg3d) is designed to be a complete solution for creating both 2D and 3D games using Rust. The engine aims to provide:

- A comprehensive set of tools for game development
- High performance through Rust's memory safety and concurrency features
- A modular architecture allowing use of specific components or the full engine
- A visual editor for scene creation and manipulation
- Cross-platform support

Sources: [README.md:16-22](), [Cargo.toml:1-24]()

## Engine Architecture

Fyrox is structured as a collection of specialized crates, each handling specific aspects of game development. The engine follows a modular design where components can be used independently or together.

### Architecture Overview

```mermaid
graph TD
    subgraph "Core Engine"
        FyroxCore["fyrox-core\nFoundational utilities"]
        FyroxMath["fyrox-math\nMathematical operations"]
        FyroxGraph["fyrox-graph\nScene Graph"]
        FyroxResource["fyrox-resource\nAsset management"]
    end
    
    subgraph "Rendering System"
        FyroxGraphics["fyrox-graphics\nRenderer abstractions"]
        FyroxTexture["fyrox-texture\nTexture handling"]
        Renderer["Rendering pipeline\nDeferred/Forward paths"]
    end
    
    subgraph "Physics & Animation"
        FyroxAnimation["fyrox-animation\nAnimation framework"]
        Physics["Physics simulation"]
    end
    
    subgraph "UI & Sound"
        FyroxUI["fyrox-ui\nUI framework"]
        FyroxSound["fyrox-sound\nAudio system"]
    end
    
    subgraph "Scene System"
        SceneGraph["Scene graph\nNode hierarchy"]
        SceneNodes["Scene nodes\nGame objects"]
        Camera["Camera system"]
        Light["Lighting system"]
        TileMap["TileMap system"]
        Navmesh["Navigation system"]
    end
    
    subgraph "Development Tools"
        Editor["Scene editor"]
        ProjectManager["Project manager"]
        AssetBrowser["Asset browser"]
        Inspector["Property inspector"]
    end
    
    FyroxCore --> FyroxGraphics
    FyroxCore --> FyroxAnimation
    FyroxCore --> FyroxUI
    FyroxCore --> SceneGraph
    
    FyroxResource --> FyroxGraphics
    FyroxResource --> FyroxTexture
    
    SceneGraph --> Editor
    FyroxResource --> AssetBrowser
    SceneNodes --> Inspector
```

Sources: [Cargo.toml:1-24](), [README.md:16-22]()

## Core Components

### Module Relationships

The following diagram illustrates how the main Fyrox components interact with each other:

```mermaid
classDiagram
    class Engine {
        +resource_manager ResourceManager
        +user_interface UserInterface
        +scenes Pool~Scene~
        +renderer Renderer
    }

    class Scene {
        +graph Graph~Node~
        +update(dt) void
        +draw() void
    }

    class Node {
        +children Vec~Handle~
        +parent Handle~Node~
        +local_transform Transform
        +global_transform Transform
    }

    class Graph {
        +nodes Pool~T~
        +root_nodes Vec~Handle~
        +add_node(node) Handle
        +remove_node(handle) T
    }

    class ResourceManager {
        +request~T~(path) ResourceRequest
        +request_instantiation(path) ResourceRequest
    }

    class UserInterface {
        +nodes WidgetPool
        +root_canvas Handle~UiNode~
        +send_message(UiMessage)
        +poll_message() Option~UiMessage~
    }

    Engine --> ResourceManager : owns
    Engine --> UserInterface : owns
    Engine --> Scene : manages
    Scene --> Graph : contains
    Graph --> Node : contains
    UserInterface --> Widget : manages
    
    class Widget {
        +handle Handle~UiNode~
        +parent Handle~UiNode~
        +children Vec~Handle~
    }
```

Sources: [Cargo.toml:1-24]()

### Crate Functionality

The following table details the purpose and primary features of each core crate:

| Crate | Description | Key Features |
|-------|-------------|------------|
| fyrox-core | Core utilities | Reflection, property inheritance, pools, visitor pattern |
| fyrox-math | Math library | Vectors, matrices, quaternions, transformations | 
| fyrox-graph | Generic graph | Node management, hierarchical relationships |
| fyrox-resource | Resource management | Asset loading, caching, hot-reloading |
| fyrox-graphics | Rendering abstraction | Graphics API abstraction, render passes |
| fyrox-texture | Texture handling | Texture loading, processing, formats |
| fyrox-animation | Animation system | Keyframe animation, blending, transitions |
| fyrox-sound | Audio system | 3D spatial audio, effects, streaming |
| fyrox-ui | UI framework | Widget hierarchy, layout, styling |
| fyrox | Main engine | Integration of all subsystems |
| editor | Development tools | Scene editing, asset management |
| project-manager | Project tools | Project creation, templates |

Sources: [Cargo.toml:1-24]()

## Key Systems

### Rendering System

The Rendering System handles the visualization of scenes with support for:

- Deferred and forward rendering paths
- PBR (Physically Based Rendering)
- Various lighting types
- Shadow mapping (including cascaded shadow maps)
- Post-processing effects

For more details about the rendering capabilities, see [Rendering System](#5).

Sources: [Cargo.toml:20-22]()

### Resource Management

The Resource Management system handles loading, caching, and hot-reloading of assets:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant RM as "ResourceManager"
    participant Cache as "ResourceCache"
    participant IO as "ResourceIo"
    participant Factory as "ResourceFactory"
    
    Game->>RM: request<T>(path)
    
    alt "Resource in cache"
        RM->>Cache: get(path)
        Cache-->>RM: Some(resource)
        RM-->>Game: Return resource
    else "Resource not in cache"
        RM->>IO: load_file(path)
        IO-->>RM: file_data
        RM->>Factory: create_resource(file_data)
        Factory-->>RM: resource
        RM->>Cache: insert(path, resource)
        RM-->>Game: Return resource
    end
    
    note over RM,Cache: Hot Reload Process
    IO->>RM: file_changed(path)
    RM->>Cache: invalidate(path)
    RM->>Game: notify_listeners()
```

For more information about resource management, see [Resource Management](#3).

Sources: [Cargo.toml:7]()

### Scene System

The Scene System provides a hierarchical structure for game objects:

- Scene graph for managing object relationships
- Various node types (mesh, camera, light, etc.)
- Transformation hierarchy
- Scene serialization and deserialization

For more details on the scene system, see [Scene System](#6).

Sources: [Cargo.toml:14]()

### UI System

The UI System provides a comprehensive framework for creating in-game interfaces:

- Widget-based, retained-mode UI system
- Automatic layout management
- Event handling through message passing
- Customizable styling

For more information about the UI capabilities, see [UI System](#4).

Sources: [Cargo.toml:6]()

### Development Tools

Fyrox includes a suite of integrated development tools:

- Scene Editor: WYSIWYG editor for scene creation and manipulation
- World Viewer: Hierarchical view of scene objects
- Property Inspector: Editor for object properties
- Asset Browser: Management interface for project resources
- Project Manager: Creation and management of Fyrox projects

For more details on the development tools, see [Editor](#2).

Sources: [Cargo.toml:10-13](), [Cargo.toml:19]()

## Getting Started

To begin using Fyrox for game development:

1. Set up a new project using the Project Manager
2. Learn the basic concepts of the Scene system and Node types
3. Explore the Editor and its components
4. Build and run your game

For a step-by-step guide to getting started with Fyrox, see [Getting Started](#1.2).

Sources: [README.md:19-22]()

## Additional Resources

- [Fyrox Book](https://fyrox-book.github.io/): Comprehensive learning materials
- [Example Projects](https://fyrox.rs/examples.html): Practical demonstrations
- [Discord Community](https://discord.gg/xENF5Uh): Help and discussions

Sources: [README.md:19-32]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- README.md
- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/log.rs
- fyrox-core/src/net.rs
- fyrox-core/src/pool/mod.rs
- fyrox-core/src/pool/multiborrow.rs
- fyrox-core/src/pool/payload.rs
- fyrox-graph/src/lib.rs
- fyrox-graphics/src/error.rs
- fyrox-impl/src/engine/error.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/resource/model/mod.rs
- fyrox-impl/src/scene/graph/mod.rs
- fyrox-impl/src/scene/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/scene/node/mod.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs
- fyrox-ui/src/node/mod.rs

</details>



This page describes the high-level architecture of the Fyrox Engine, highlighting its major components and their relationships. The architecture provides a foundation for understanding how the different parts of the engine interact to create a cohesive game development environment. For specific details about individual systems, please refer to their dedicated pages throughout this documentation.

## High-Level Overview

Fyrox is designed as a modular game engine with a component-based architecture. The engine is organized into several major subsystems, each responsible for a specific aspect of game development functionality.

```mermaid
graph TD
    subgraph "Core Foundation"
        CoreMath["fyrox-math\nVector, Matrix, Quaternion"]
        CoreBase["fyrox-core\nReflection, Utils, Collections"]
        CoreGraph["fyrox-graph\nScene Graph Primitives"]
        CoreResource["fyrox-resource\nResource Management"]
    end
    
    subgraph "Rendering System"
        Graphics["fyrox-graphics\nAbstractions"]
        TextureManagement["fyrox-texture\nTexture Loading & Processing"]
        RenderingPipeline["Rendering Pipeline\nDeferred/Forward"]
    end
    
    subgraph "Physics & Animation"
        AnimationSystem["fyrox-animation\nAnimation Framework"]
        PhysicsSystem["Physics Integration\nRapier2D/3D"]
    end
    
    subgraph "UI System"
        UICore["fyrox-ui\nCore Framework"]
        UIWidgets["UI Widgets\nControls & Containers"]
    end
    
    subgraph "Scene Management"
        SceneGraph["Scene Graph\nNode Hierarchy"]
        Nodes["Scene Nodes\nRenderable, Light, Camera"]
        Systems["Game Systems\nTileMap, Navigation"]
    end
    
    subgraph "Sound System"
        SoundCore["fyrox-sound\nAudio Engine"]
        SoundEffects["Sound Effects\nHRTF, Reverb"]
    end
    
    subgraph "Tools & Editor"
        Editor["Editor\nScene Editing"]
        ProjectManagement["Project Manager\nTemplates & Projects"]
    end
    
    CoreFoundation["Engine Entry Point\nfyrox crate"]
    
    CoreFoundation --> CoreBase
    CoreFoundation --> CoreGraph
    CoreFoundation --> CoreResource
    CoreFoundation --> Graphics
    CoreFoundation --> AnimationSystem
    CoreFoundation --> UICore
    CoreFoundation --> SoundCore
    
    CoreBase --> CoreMath
    
    Graphics --> TextureManagement
    Graphics --> RenderingPipeline
    
    SceneGraph --> CoreGraph
    SceneGraph --> Nodes
    SceneGraph --> Systems
    
    CoreFoundation --> SceneGraph
    
    Editor --> CoreFoundation
    ProjectManagement --> CoreFoundation
```

Sources: [Cargo.toml:2-23](), [fyrox/Cargo.toml:1-25](), [fyrox-impl/Cargo.toml:17-48]()

## Crate Organization

Fyrox is organized as a Rust workspace with multiple crates, each handling specific functionality. This organization promotes modularity, maintainability, and allows for selective compilation of features.

| Crate | Purpose | Dependencies |
|-------|---------|--------------|
| fyrox | Public-facing API and integration point | fyrox-impl or fyrox-dylib |
| fyrox-impl | Core engine implementation | All core crates |
| fyrox-core | Common utilities, math, reflection | fyrox-math, fyrox-core-derive |
| fyrox-resource | Asset management system | fyrox-core |
| fyrox-graphics | Graphics abstraction layer | fyrox-core, fyrox-resource |
| fyrox-texture | Texture loading and processing | fyrox-core, fyrox-resource |
| fyrox-ui | User interface system | fyrox-core, fyrox-resource, fyrox-graph |
| fyrox-animation | Animation framework | fyrox-core, fyrox-resource |
| fyrox-sound | Audio engine | fyrox-core, fyrox-resource |
| fyrox-graph | Scene graph management | fyrox-core, fyrox-resource |
| fyrox-scripts | Standard scripts | fyrox |
| fyrox-dylib | Dynamic library version | fyrox-impl |

Sources: [Cargo.toml:2-23](), [fyrox-impl/Cargo.toml:17-48](), [fyrox-core/Cargo.toml:17-38](), [fyrox-resource/Cargo.toml:16-22]()

## Module Dependencies

The following diagram illustrates the dependency relationships between the major modules in Fyrox:

```mermaid
flowchart TD
    subgraph "API Layer"
        Fyrox["fyrox\nPublic API"]
    end
    
    subgraph "Implementation Layer"
        FyroxImpl["fyrox-impl\nEngine Implementation"]
        FyroxDylib["fyrox-dylib\nDynamic Library"]
    end
    
    subgraph "Core Layer"
        Core["fyrox-core\nFoundation"]
        Math["fyrox-math\nMath Library"]
        Graph["fyrox-graph\nGraph Management"]
        Resource["fyrox-resource\nResource Management"]
    end
    
    subgraph "Feature Layer"
        Graphics["fyrox-graphics\nRendering"]
        Texture["fyrox-texture\nTexture Handling"]
        Animation["fyrox-animation\nAnimation System"]
        UI["fyrox-ui\nUser Interface"]
        Sound["fyrox-sound\nAudio Engine"]
        Scripts["fyrox-scripts\nStandard Scripts"]
        Autotile["fyrox-autotile\nTilemap Tools"]
    end
    
    subgraph "Tools Layer"
        Editor["fyroxed_base\nEditor Base"]
        EditorStandalone["fyroxed\nStandalone Editor"]
        ProjectManager["project-manager\nProject Management"]
        Template["fyrox-template\nTemplates"]
    end
    
    Fyrox --> FyroxImpl
    Fyrox --> FyroxDylib
    
    FyroxImpl --> Core
    FyroxImpl --> Graph
    FyroxImpl --> Resource
    FyroxImpl --> Graphics
    FyroxImpl --> Texture
    FyroxImpl --> Animation
    FyroxImpl --> UI
    FyroxImpl --> Sound
    FyroxImpl --> Autotile
    
    FyroxDylib --> FyroxImpl
    
    Core --> Math
    
    Graphics --> Core
    Graphics --> Resource
    
    Texture --> Core
    Texture --> Resource
    
    Animation --> Core
    Animation --> Resource
    
    UI --> Core
    UI --> Resource
    UI --> Graph
    UI --> Animation
    UI --> Texture
    
    Sound --> Core
    Sound --> Resource
    
    Graph --> Core
    Graph --> Resource
    
    Resource --> Core
    
    Scripts --> Fyrox
    
    Editor --> Fyrox
    EditorStandalone --> Editor
    EditorStandalone --> Fyrox
    
    Template --> ProjectManager
    ProjectManager --> Fyrox
```

Sources: [Cargo.toml:2-23](), [fyrox/Cargo.toml:22-24](), [fyrox-impl/Cargo.toml:17-48](), [fyrox-ui/Cargo.toml:17-32](), [fyrox-animation/Cargo.toml:17-23]()

## Core Foundation

The core foundation of Fyrox consists of several fundamental crates that provide the building blocks for the engine.

### fyrox-core

The `fyrox-core` crate provides essential utilities and functionality:

- Math operations (through `fyrox-math`)
- Reflection system for runtime type information
- Common data structures and utilities
- Property inheritance system

### fyrox-resource

The resource management system handles loading, caching, and lifecycle management of game assets:

```mermaid
sequenceDiagram
    participant Client as Game or Editor
    participant RM as ResourceManager
    participant Cache as ResourceCache
    participant Loader as ResourceLoader
    
    Client->>RM: request_resource("path/to/asset")
    
    alt Resource in cache
        RM->>Cache: find_resource("path/to/asset")
        Cache->>RM: return cached_resource
        RM->>Client: return resource
    else Resource not in cache
        RM->>Loader: load_resource("path/to/asset")
        Loader->>RM: return loaded_resource
        RM->>Cache: store_resource(loaded_resource)
        RM->>Client: return resource
    end
    
    note over Client,RM: Hot Reload Functionality
    Loader->>RM: notify_resource_changed("path/to/asset")
    RM->>Client: propagate_change_notification()
    Client->>Client: handle_resource_change()
```

Sources: [fyrox-resource/Cargo.toml:16-22]()

### fyrox-graph

The graph management system provides a core abstraction for scene organization:

- Node hierarchy management
- Handle-based referencing
- Prefab composition and inheritance

Sources: [fyrox-graph/Cargo.toml:16-19]()

## Rendering System

The rendering system in Fyrox is built on a flexible pipeline that supports both forward and deferred rendering paths.

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        Scene["Scene Data"]
        RenderData["Render Data Collection"]
        RenderPath{"Rendering Path Selection"}
        
        DeferredPass["Deferred Rendering Path"]
        ForwardPass["Forward Rendering Path"]
        
        GBuffer["G-Buffer Pass\nPosition, Normal, Albedo, etc."]
        LightPass["Lighting Pass\nLight Accumulation"]
        
        ShadowMapping["Shadow Mapping"]
        PostProcessing["Post-Processing\nTone Mapping, Bloom, FXAA"]
        
        FinalImage["Final Rendered Image"]
    end
    
    Scene --> RenderData
    RenderData --> RenderPath
    
    RenderPath -->|Deferred| DeferredPass
    RenderPath -->|Forward| ForwardPass
    
    DeferredPass --> GBuffer
    GBuffer --> LightPass
    LightPass --> PostProcessing
    
    ForwardPass --> ShadowMapping
    ForwardPass --> PostProcessing
    
    ShadowMapping --> DeferredPass
    
    PostProcessing --> FinalImage
```

Components:
- `fyrox-graphics`: Provides the rendering abstractions and pipeline implementation
- `fyrox-texture`: Handles texture loading, processing, and management

Sources: [fyrox-impl/Cargo.toml:25-26]()

## UI System

Fyrox includes a comprehensive UI system for both game interfaces and editor tools.

```mermaid
classDiagram
    class UserInterface {
        +root_canvas: Handle~UiNode~
        +message_sender: Sender~UiMessage~
        +message_receiver: Receiver~UiMessage~
        +send_message(UiMessage)
        +poll_message() Option~UiMessage~
    }
    
    class Widget {
        +handle: Handle~UiNode~
        +parent: Handle~UiNode~
        +children: Vec~Handle~UiNode~~
        +desired_position: Vector2~f32~
        +width, height: f32
        +visibility: bool
    }
    
    class UiMessage {
        +direction: MessageDirection
        +destination: Handle~UiNode~
        +routing: RoutingStrategy
        +data: MessageData
    }
    
    UserInterface --o Widget: contains
    UserInterface --> UiMessage: processes
    
    Widget <|-- Button
    Widget <|-- Panel
    Widget <|-- TextBox
    Widget <|-- Window
    Widget <|-- Image
    Widget <|-- Menu
    Widget <|-- TabControl
```

The UI system uses a retained-mode design with a message-based architecture for UI event handling.

Sources: [fyrox-ui/Cargo.toml:17-32]()

## Scene System

The scene system is the core of game object management, providing a hierarchical structure for organizing game entities.

```mermaid
graph TD
    subgraph "Scene Structure"
        Scene["Scene"]
        
        Graph["Scene Graph"]
        
        Node["Base Node"]
        
        subgraph "2D Nodes"
            Node2D["Node2D"]
            Sprite["Sprite"]
            TileMap["TileMap"]
            Canvas["Canvas"]
            RigidBody2D["RigidBody2D"]
        end
        
        subgraph "3D Nodes"
            Node3D["Node3D"]
            Mesh["Mesh"]
            Light["Light"]
            Camera["Camera"]
            RigidBody["RigidBody"]
            Terrain["Terrain"]
            Navmesh["Navigation Mesh"]
        end
    end
    
    Scene --> Graph
    
    Graph --> Node
    
    Node --> Node2D
    Node --> Node3D
    
    Node2D --> Sprite
    Node2D --> TileMap
    Node2D --> Canvas
    Node2D --> RigidBody2D
    
    Node3D --> Mesh
    Node3D --> Light
    Node3D --> Camera
    Node3D --> RigidBody
    Node3D --> Terrain
    Node3D --> Navmesh
```

Sources: [fyrox-graph/Cargo.toml:16-19](), [fyrox-impl/Cargo.toml:17-48]()

## Engine Integration

Fyrox provides two ways to integrate the engine into applications:

1. **Static Linking**: Using the `fyrox` crate with the `fyrox-impl` dependency
2. **Dynamic Linking**: Using the `fyrox` crate with the `fyrox-dylib` dependency

The dynamic linking option is particularly useful for editor integration and hot-reloading capabilities.

```mermaid
graph TD
    subgraph "Application"
        Game["Game Application"]
        Editor["Editor Application"]
    end
    
    subgraph "Engine Integration"
        FyroxCrate["fyrox Crate"]
        
        ImplOption["Static Integration\nfyrox-impl"]
        DylibOption["Dynamic Integration\nfyrox-dylib"]
        
        FyroxImpl["fyrox-impl\nEngine Implementation"]
    end
    
    Game --> FyroxCrate
    Editor --> FyroxCrate
    
    FyroxCrate -->|"feature: default"| ImplOption
    FyroxCrate -->|"feature: dylib"| DylibOption
    
    ImplOption --> FyroxImpl
    DylibOption -.->|"dynamic loading"| FyroxImpl
```

Sources: [fyrox/Cargo.toml:17-24](), [fyrox-dylib/Cargo.toml:1-24]()

## Development Tools

Fyrox includes a comprehensive set of development tools to facilitate game creation.

### Editor

The editor (`fyroxed`) provides a complete environment for creating and editing game scenes:

- Scene editing with manipulation tools
- Asset management
- Property inspection and editing
- Prefab creation and management
- Visual debugging tools

### Project Manager and Templates

The project management system facilitates creating and managing game projects:

```mermaid
graph TD
    ProjectManager["Project Manager"]
    
    Init["Project Initialization"]
    Template["Project Template"]
    
    GameCrate["Game Crate"]
    EditorCrate["Editor Integration"]
    ExecutorCrate["Executor"]
    
    Workspace["Workspace Manifest\nCargo.toml"]
    
    ProjectManager --> Init
    Init --> Template
    Template --> GameCrate
    Template --> EditorCrate
    Template --> ExecutorCrate
    Template --> Workspace
```

The template system generates project scaffolding with the necessary crates and configurations for game development.

Sources: [template/src/main.rs:21-106](), [template/Cargo.toml:1-18]()

## Conclusion

Fyrox's architecture is designed with modularity and extensibility in mind. The engine is structured as a collection of specialized crates that work together to provide a complete game development environment. This architecture allows developers to use only the components they need and makes it easier to maintain and extend the engine.

For more detailed information on specific systems, refer to their dedicated pages:
- Rendering System [Rendering System](#5)
- UI System [UI System](#4)
- Resource Management [Resource Management](#3)
- Editor [Editor](#2)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- README.md
- editor-standalone/Cargo.toml
- editor/Cargo.toml
- fyrox-animation/Cargo.toml
- fyrox-core-derive/Cargo.toml
- fyrox-core/Cargo.toml
- fyrox-dylib/Cargo.toml
- fyrox-graph/Cargo.toml
- fyrox-graphics/Cargo.toml
- fyrox-impl/Cargo.toml
- fyrox-math/Cargo.toml
- fyrox-resource/Cargo.toml
- fyrox-scripts/Cargo.toml
- fyrox-sound/Cargo.toml
- fyrox-ui/Cargo.toml
- fyrox/Cargo.toml
- template/Cargo.toml
- template/LICENSE
- template/README.md
- template/src/main.rs

</details>



This page covers the minimum steps needed to install prerequisites, scaffold a new Fyrox project using the `fyrox-template` CLI, understand the generated workspace layout, and run the project for the first time. It does not cover engine internals — for an overview of how the crates relate to each other, see [Architecture](#1.1). For deeper coverage of the editor itself, see [Editor](#2). For the template generator's internals, see [Template Generator](#8.2).

---

## Prerequisites

All Fyrox crates declare a minimum Rust version of **1.87**. Verify your installation with:

```
rustc --version
```

If you need to update:

```
rustup update stable
```

No other system-level dependencies are required for desktop targets. WebAssembly and Android targets require additional toolchain components described in the per-platform `README.md` files generated inside the new project.

Sources: [fyrox-impl/Cargo.toml:15](), [fyrox-core/Cargo.toml:15](), [editor/Cargo.toml:8]()

---

## Installing the Template CLI

The `fyrox-template` crate ([template/Cargo.toml]()) provides the `fyrox-template` binary. Install it from crates.io:

```
cargo install fyrox-template
```

The binary wraps the `fyrox-template-core` library ([template/Cargo.toml:17]()) which contains all generation logic. The `clap`-based CLI ([template/src/main.rs:23-31]()) exposes three subcommands: `init`, `script`, and `upgrade`.

Sources: [template/Cargo.toml](), [template/src/main.rs:23-106]()

---

## Creating a New Project

Run `init` from any directory. A subdirectory with the project name is created there.

```
fyrox-template init --name my_game --style 3d
```

| Flag | Default | Description |
|---|---|---|
| `--name` | `my_game` | Project and directory name |
| `--style` | `3d` | Initial scene type: `2d` or `3d` |
| `--vcs` | `git` | Version control: `git` or `none` |
| `--overwrite` | `false` | Overwrite existing directory if present |

The call resolves to `fyrox_template_core::init_project` ([template/src/main.rs:79]()).

Sources: [template/src/main.rs:37-91](), [template/README.md:13-20]()

---

## Generated Workspace Structure

**Workspace layout after `init`**

```mermaid
graph TD
    root["Cargo.toml (workspace)"]
    game["game/\n(library crate)"]
    editor["editor/\n(binary, depends on game + fyroxed_base)"]
    executor["executor/\n(binary, depends on game)"]
    executor_wasm["executor-wasm/\n(wasm32 target)"]
    executor_android["executor-android/\n(android target)"]

    root --> game
    root --> editor
    root --> executor
    root --> executor_wasm
    root --> executor_android
```

| Crate | Role |
|---|---|
| `game` | Your game logic as a Rust library. Implements the `Plugin` trait. |
| `editor` | Compiles the Fyrox scene editor with your game plugin loaded. Uses `fyroxed_base`. |
| `executor` | Standalone runtime for your game. Runs without the editor UI. |
| `executor-wasm` | WebAssembly variant. See its generated `README.md`. |
| `executor-android` | Android variant. See its generated `README.md`. |

The `game` crate is the single source of truth for game logic. Both `editor` and `executor` depend on it. This mirrors the pattern used in the engine's own workspace where `fyrox-impl` is the implementation crate and `fyrox` is a thin re-export wrapper ([fyrox/Cargo.toml:17-24]()).

Sources: [template/src/main.rs:79-91](), [template/README.md:21-35]()

---

## How the Engine Crates Map onto Your Project

**Dependency flow from generated crates to engine crates**

```mermaid
graph LR
    game["game\n(your Plugin impl)"]
    editor_bin["editor binary"]
    executor_bin["executor binary"]

    fyrox["fyrox\n(re-export façade)"]
    fyrox_impl["fyrox-impl\n(full implementation)"]
    fyrox_dylib["fyrox-dylib\n(dylib crate-type)"]
    fyroxed_base["fyroxed_base\n(editor library)"]

    game --> fyrox
    editor_bin --> fyroxed_base
    editor_bin --> game
    executor_bin --> game

    fyrox --> fyrox_impl
    fyrox --> fyrox_dylib
    fyroxed_base --> fyrox

    fyrox_impl --> fyrox_core["fyrox-core"]
    fyrox_impl --> fyrox_ui["fyrox-ui"]
    fyrox_impl --> fyrox_resource["fyrox-resource"]
    fyrox_impl --> fyrox_sound["fyrox-sound"]
    fyrox_impl --> fyrox_graphics["fyrox-graphics"]
    fyrox_impl --> fyrox_animation["fyrox-animation"]
```

- `fyrox` ([fyrox/Cargo.toml]()) is a thin façade. With the `default` feature it re-exports `fyrox-impl`; with the `dylib` feature it uses `fyrox-dylib` for hot-reload support.
- `fyrox-impl` ([fyrox-impl/Cargo.toml]()) contains all engine implementation code.
- `fyroxed_base` ([editor/Cargo.toml]()) is the editor library that your generated `editor` binary depends on.

Sources: [fyrox/Cargo.toml](), [fyrox-impl/Cargo.toml](), [editor/Cargo.toml](), [Cargo.toml]()

---

## Running the Project

After `init`, navigate into the generated directory and use these commands:

| Command | What it does |
|---|---|
| `cargo run --package editor --release` | Starts the Fyrox scene editor with your game plugin |
| `cargo run --package executor --release` | Runs your game standalone, without the editor |

The `--release` flag is recommended even during development for acceptable performance; the engine's rendering and physics are expensive in debug builds.

For WebAssembly and Android targets, consult the `README.md` inside the respective generated crate directories. Those targets require additional `rustup target add` steps and may need `wasm-pack` or Android NDK tooling.

Sources: [template/src/main.rs:83-90](), [template/README.md:29-34]()

---

## Adding Scripts

After the project is created, add a new script from the project root:

```
fyrox-template script --name PlayerController
```

This resolves to `fyrox_template_core::init_script` ([template/src/main.rs:94]()) and creates a skeleton source file under `game/src/`. The script name is capitalized automatically. After generation, manually add the new module to your `game/src/lib.rs` module tree — the tool prints a reminder to do so.

The `Script` trait and how scripts attach to scene nodes are covered in [Script System](#7.3).

Sources: [template/src/main.rs:93-98](), [template/README.md:39-50]()

---

## Upgrading the Engine Version

To update a project's engine dependency version:

```
fyrox-template upgrade --version latest
```

| Flag | Description |
|---|---|
| `--version latest` | Pins to the latest stable release on crates.io |
| `--version nightly` | Pins to the latest commit on GitHub |
| `--version 0.34.0` | Pins to a specific SemVer version |
| `--local` | Rewrites paths to `../Fyrox/*` for local development |

This resolves to `fyrox_template_core::upgrade_project` ([template/src/main.rs:101]()). The Project Manager GUI ([project-manager/]()) provides a graphical front-end for this same operation; see [Project Manager](#8.1).

Sources: [template/src/main.rs:59-67](), [template/src/main.rs:100-103]()

---

## Summary Workflow

```mermaid
flowchart TD
    A["rustup update stable\n(>= 1.87)"]
    B["cargo install fyrox-template"]
    C["fyrox-template init --name my_game"]
    D["cd my_game"]
    E["cargo run --package editor --release"]
    F["fyrox-template script --name MyScript"]
    G["Edit game/src/myscript.rs\nAdd to module tree"]
    H["cargo run --package executor --release"]

    A --> B --> C --> D --> E
    D --> F --> G --> E
    E --> H
```

Sources: [template/src/main.rs](), [template/README.md]()

---

# Page: Editor

# Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/lib.rs
- editor/src/menu/create.rs
- editor/src/menu/edit.rs
- editor/src/menu/file.rs
- editor/src/menu/mod.rs
- editor/src/menu/ui.rs
- editor/src/message.rs
- editor/src/scene/container.rs
- editor/src/scene/controller.rs
- editor/src/scene/dialog.rs
- editor/src/scene/mod.rs
- editor/src/ui_scene/menu.rs
- editor/src/ui_scene/mod.rs
- editor/src/world/menu.rs
- fyrox-ui/src/file_browser/field.rs
- fyrox-ui/src/node/constructor.rs
- fyrox-ui/src/node/container.rs

</details>



The Fyrox Editor is the central graphical application for creating and editing games using the Fyrox Engine. It provides a comprehensive environment for manipulating 3D/2D scenes, managing assets, and editing various game components. This page covers the architecture and main components of the editor itself, not the specific game development workflows or engine features.

For information about specific editing workflows, see the corresponding documentation pages such as [Scene Editor](#2.1), [Animation Editor](#2.6), or [TileMap Editor](#2.7).

## Architecture Overview

The editor lives in the `editor/` crate and is structured around the central `Editor` struct. Components communicate asynchronously through a `MessageSender`/`Receiver<Message>` channel pair. Scene state is isolated inside `EditorSceneEntry` objects managed by `SceneContainer`.

**Editor top-level component relationships**

```mermaid
graph TD
    Editor["Editor (editor/src/lib.rs)"]

    subgraph "Message Bus"
        MessageSender["MessageSender"]
        MessageReceiver["Receiver<Message>"]
    end

    subgraph "Scene Management"
        SceneContainer["SceneContainer"]
        EditorSceneEntry["EditorSceneEntry"]
        GameScene["GameScene"]
        UiScene["UiScene"]
        CommandStack["CommandStack"]
        InteractionModeContainer["InteractionModeContainer"]
    end

    subgraph "UI Panels"
        SceneViewer["SceneViewer"]
        WorldViewer["WorldViewer"]
        AssetBrowser["AssetBrowser"]
        CommandStackViewer["CommandStackViewer"]
        InspectorPlugin["InspectorPlugin"]
        LogPanel["LogPanel"]
    end

    subgraph "Editor Plugins"
        EditorPluginsContainer["EditorPluginsContainer"]
        AnimationEditorPlugin["AnimationEditorPlugin"]
        AbsmEditorPlugin["AbsmEditorPlugin"]
        TileMapEditorPlugin["TileMapEditorPlugin"]
        MaterialPlugin["MaterialPlugin"]
    end

    Editor --> MessageSender
    Editor --> MessageReceiver
    Editor --> SceneContainer
    Editor --> SceneViewer
    Editor --> WorldViewer
    Editor --> AssetBrowser
    Editor --> CommandStackViewer
    Editor --> InspectorPlugin
    Editor --> EditorPluginsContainer

    SceneContainer --> EditorSceneEntry
    EditorSceneEntry --> GameScene
    EditorSceneEntry --> UiScene
    EditorSceneEntry --> CommandStack
    EditorSceneEntry --> InteractionModeContainer

    EditorPluginsContainer --> AnimationEditorPlugin
    EditorPluginsContainer --> AbsmEditorPlugin
    EditorPluginsContainer --> TileMapEditorPlugin
    EditorPluginsContainer --> MaterialPlugin
```

Sources: [editor/src/lib.rs:615-670](), [editor/src/scene/container.rs:52-65](), [editor/src/lib.rs:154-166]()

## Editor Core

The `Editor` struct ([editor/src/lib.rs:615-670]()) is the central owner of all editor subsystems. It is constructed via `Editor::new` or `Editor::new_with_settings`, which initializes the `Engine`, builds the docking UI layout, instantiates all panels, and registers all editor plugins.

**Editor struct key fields**

| Field | Type | Purpose |
|---|---|---|
| `scenes` | `SceneContainer` | Manages all open scene entries |
| `message_sender` | `MessageSender` | Cloneable handle for sending `Message` values |
| `message_receiver` | `Receiver<Message>` | Processes incoming messages each frame |
| `engine` | `Engine` | Fyrox engine instance |
| `plugins` | `EditorPluginsContainer` | Registered editor plugins |
| `world_viewer` | `WorldViewer` | Scene hierarchy panel |
| `scene_viewer` | `SceneViewer` | Scene viewport panel |
| `asset_browser` | `AssetBrowser` | Asset file browser panel |
| `command_stack_viewer` | `CommandStackViewer` | Undo/redo history panel |
| `settings` | `Settings` | Persistent editor configuration |
| `mode` | `Mode` | Current editor mode (Edit/Build/Play) |
| `property_editors` | `Arc<PropertyEditorDefinitionContainer>` | Registered property editors |
| `docking_manager` | `Handle<DockingManager>` | Root docking layout widget |
| `startup_data` | `Option<StartupData>` | Initial working directory and scenes to open |
| `styles` | `FxHashMap<EditorStyle, StyleResource>` | Dark/light UI style resources |

The editor runs at a fixed timestep of `FIXED_TIMESTEP = 1.0 / 60.0` seconds ([editor/src/lib.rs:206]()).

**Editor mode state machine**

```mermaid
stateDiagram-v2
    [*] --> Edit
    Edit --> Build: "SwitchToBuildMode"
    Build --> Play: "build complete, play_after_build=true"
    Build --> Edit: "SwitchToEditMode / build failed"
    Play --> Edit: "SwitchToEditMode / process exits"
    Edit --> Play: "SwitchToBuildMode (play_after_build)"
```

The `Mode` enum ([editor/src/lib.rs:327-344]()) has three variants:

| Variant | Fields | Description |
|---|---|---|
| `Edit` | — | Normal scene editing |
| `Build` | `queue`, `process`, `play_after_build` | Project compilation in progress |
| `Play` | `process`, `active` | Game subprocess is running |

Sources: [editor/src/lib.rs:206](), [editor/src/lib.rs:327-344](), [editor/src/lib.rs:615-670](), [editor/src/lib.rs:718-790]()

### Message System

`MessageSender` ([editor/src/message.rs:127-172]()) wraps an `std::sync::mpsc::Sender<Message>`. It is `Clone` and `Send + Sync`, so any panel or plugin can hold a copy and enqueue messages. The `Editor` holds the single `Receiver<Message>` and processes all messages in its update loop.

**Message dispatch flow**

```mermaid
sequenceDiagram
    participant Panel as "Panel / Plugin"
    participant Sender as "MessageSender"
    participant Receiver as "Receiver<Message> (Editor)"
    participant Entry as "EditorSceneEntry"
    participant Controller as "dyn SceneController"
    participant Stack as "CommandStack"

    Panel->>Sender: "do_command(cmd) / send(Message::X)"
    Sender->>Receiver: "mpsc channel"
    Receiver->>Entry: "route by message variant"
    Entry->>Controller: "do_command / undo / redo"
    Controller->>Stack: "execute command"
    Stack-->>Controller: "command applied"
    Controller-->>Receiver: "scene updated"
```

**Selected `Message` enum variants** ([editor/src/message.rs:47-124]()):

| Variant | Purpose |
|---|---|
| `DoCommand(Command)` | Execute a command on the active scene |
| `UndoCurrentSceneCommand` | Undo the last command |
| `RedoCurrentSceneCommand` | Redo the last undone command |
| `SaveScene { id, path }` | Save scene with given UUID to path |
| `LoadScene(PathBuf)` | Load a scene file |
| `NewScene` / `NewUiScene` | Create empty game/UI scene |
| `CloseScene(Uuid)` | Close scene by UUID |
| `SelectionChanged { old_selection }` | Notify panels of selection change |
| `SetInteractionMode(Uuid)` | Switch the active interaction mode |
| `SwitchToBuildMode { play_after_build }` | Start a build |
| `SwitchToEditMode` | Return to edit mode |
| `OpenAnimationEditor` / `OpenAbsmEditor` | Open plugin windows |
| `OpenMaterialEditor(MaterialResource)` | Open material editor for resource |
| `ShowInAssetBrowser(PathBuf)` | Navigate asset browser to path |
| `ForceSync` | Force all panels to sync with model |
| `SetAssetBrowserCurrentDir(PathBuf)` | Navigate asset browser directory |

`MessageSender` also exposes convenience methods: `do_command`, `do_command_group`, and `send_command` for common patterns ([editor/src/message.rs:139-171]()).

Sources: [editor/src/message.rs:47-172]()

## Scene Management

`SceneContainer` ([editor/src/scene/container.rs:466-580]()) manages all open scenes. It always contains a `null_scene` entry (backed by `NullSceneController`) that is active when no real scene is open, ensuring the rest of the editor never needs to handle a `None` scene.

**Scene management type hierarchy**

```mermaid
classDiagram
    class SceneContainer {
        -null_scene: "EditorSceneEntry"
        +entries: "Vec<EditorSceneEntry>"
        -current_scene: "Option<usize>"
        +add_and_select(entry)
        +set_current_scene(id: Uuid) bool
        +current_scene_entry_ref() "&EditorSceneEntry"
        +entry_by_scene_id(id: Uuid) "Option<&EditorSceneEntry>"
    }

    class EditorSceneEntry {
        +has_unsaved_changes: bool
        +path: "Option<PathBuf>"
        +selection: Selection
        +command_stack: CommandStack
        +controller: "Box<dyn SceneController>"
        +interaction_modes: InteractionModeContainer
        +current_interaction_mode: "Option<Uuid>"
        +id: Uuid
        +new_game_scene(...)
        +new_ui_scene(...)
        +new_null_scene(...)
        +need_save() bool
        +save(path, settings, engine)
        +set_interaction_mode(engine, mode)
    }

    class SceneController {
        <<interface>>
        +on_key_up() bool
        +on_key_down() bool
        +on_mouse_move()
        +on_mouse_up()
        +on_mouse_down()
        +on_mouse_wheel()
        +on_drag_over()
        +on_drop()
        +render_target() "Option<TextureResource>"
        +file_type() FileType
        +save() "Result<String,String>"
        +do_command()
        +undo()
        +redo()
        +clear_command_stack()
        +on_before_render()
        +on_after_render()
        +update() "Option<TextureResource>"
        +is_interacting() bool
        +on_destroy()
        +on_message() bool
        +command_names() "Vec<String>"
    }

    class GameScene {
        +scene: "Handle<Scene>"
        +scene_content_root: "Handle<Node>"
        +editor_objects_root: "Handle<Pivot>"
        +camera_controller: CameraController
        +clipboard: Clipboard
        +graph_switches: GraphUpdateSwitches
        +highlighter: "Option<Rc<RefCell<HighlightRenderPass>>>"
        +grid: "Handle<Mesh>"
    }

    class UiScene {
        +ui: UserInterface
        +render_target: TextureResource
        +clipboard: Clipboard
        +ui_update_switches: UiUpdateSwitches
    }

    class NullSceneController {
    }

    SceneContainer "1" *-- "0..*" EditorSceneEntry
    EditorSceneEntry --> SceneController
    SceneController <|-- GameScene
    SceneController <|-- UiScene
    SceneController <|-- NullSceneController
```

Each `EditorSceneEntry` can be constructed with `new_game_scene`, `new_ui_scene`, or `new_null_scene`. During construction, the appropriate set of `InteractionMode` implementations is registered ([editor/src/scene/container.rs:91-196]()).

`GameScene` renders into an off-screen `TextureResource` render target and freezes physics simulation (via `GraphUpdateSwitches`) while editing. Editor-only nodes (camera, grid, gizmos) are parented under `editor_objects_root` and kept separate from `scene_content_root` during save via `make_purified_scene` ([editor/src/scene/mod.rs:255-268]()).

`UiScene` wraps a second `UserInterface` instance and also renders to an off-screen render target ([editor/src/ui_scene/mod.rs:81-88]()).

Sources: [editor/src/scene/container.rs:52-465](), [editor/src/scene/mod.rs:133-152](), [editor/src/ui_scene/mod.rs:81-113](), [editor/src/scene/controller.rs:43-172]()

## Scene Viewer

`SceneViewer` ([editor/src/scene_viewer/]()), housed in `editor/src/scene_viewer/`, is the panel that renders the active scene to an off-screen texture and displays it as an `Image` widget. It owns the `SceneGizmo` (a small orientation cube rendered in a corner). Interaction mode toolbar buttons are displayed above the scene frame.

Key responsibilities:
- Hosts the `frame: Handle<Image>` that displays the rendered scene texture
- Hosts the `selection_frame` overlay widget for rubber-band selection
- Contains toolbar buttons that send `Message::SetInteractionMode(uuid)` when clicked
- Forwards mouse and keyboard events from the scene frame to the active `EditorSceneEntry`

See page [2.1]() for a detailed description of `SceneViewer`.

Sources: [editor/src/lib.rs:139-146](), [editor/src/lib.rs:810-811]()

## Camera Controller

`CameraController` (in `editor/src/camera/`) is owned by `GameScene` and manages the editor camera rig. It provides ray-cast based object picking via `pick(&graph, PickingOptions)` and handles mouse/keyboard navigation events forwarded from `EditorSceneEntry`. See page [2.8]() for further detail on the interaction mode system and camera navigation.

Sources: [editor/src/scene/mod.rs:139](), [editor/src/scene/mod.rs:206-221]()

## Interaction Modes

Each `EditorSceneEntry` owns an `InteractionModeContainer` holding the set of `InteractionMode` implementations registered for that scene type. The active mode receives forwarded mouse/keyboard events. See page [2.8]() for full documentation.

**Modes registered per scene type**

| Scene Type | Registered Modes |
|---|---|
| `GameScene` | `SelectInteractionMode`, `MoveInteractionMode`, `RotateInteractionMode`, `ScaleInteractionMode`, `EditNavmeshMode`, `TerrainInteractionMode` |
| `UiScene` | `UiSelectInteractionMode`, `MoveWidgetsInteractionMode` |

Sources: [editor/src/scene/container.rs:109-141](), [editor/src/scene/container.rs:162-178]()

## Command System

All scene mutations go through `CommandTrait` implementations stored in `CommandStack`. This provides undo/redo for all editing operations. See page [2.5]() for full documentation. The key types are:

- `Command` — type-erased wrapper around `Box<dyn CommandTrait>` ([editor/src/command/]()), routed as `Message::DoCommand`
- `CommandStack` — owns the executed and undone command lists; bounded by `max_history_entries`
- `GameSceneContext` — context object injected during command execution for game scenes, providing mutable access to the scene, selection, clipboard, and sender
- `CommandGroup` — groups multiple commands into one atomic undo/redo unit

Sources: [editor/src/message.rs:47-48](), [editor/src/scene/mod.rs:773-782]()

## Settings System

`Settings` (in `editor/src/settings/`) is loaded at startup via `Settings::load()` and persisted to disk. It is passed by reference throughout the editor.

| Settings Category | Key Controlled Behavior |
|---|---|
| `general` | Max history entries, editor style (`EditorStyle::Dark` / `Light`) |
| `graphics` | Draw grid, rendering quality |
| `selection` | Ignore back faces, picking options |
| `camera` | Speed, zoom speed, zoom range |
| `move_mode_settings` | Grid snapping for move mode |
| `rotate_mode_settings` | Angle snapping for rotate mode |
| `key_bindings` | Configurable keyboard shortcuts |
| `scene_settings` | Per-scene camera position (keyed by `PathBuf`) |
| `recent` | `RecentFiles` list for the File menu |
| `windows` | Window size, position, maximized state |
| `debugging` | Show physics, show bounds, save scene as text |

Components subscribe to `SettingsMessage::Changed` via an `mpsc::Sender<SettingsMessage>` pushed into `settings.subscribers` ([editor/src/scene/mod.rs:203-204]()).

Sources: [editor/src/settings/](), [editor/src/scene/mod.rs:151](), [editor/src/lib.rs:741-751]()

## Editor UI and Docking System

The root UI is a `Grid` widget containing the menu bar and a `DockingManager`. All major panels are arranged as `Tile` nodes inside the docking manager. The default layout is constructed in `Editor::new_with_settings` ([editor/src/lib.rs:853-960]()).

**Default docking layout (simplified)**

```mermaid
graph TD
    RootGrid["root_grid: Handle<Grid>"]
    Menu["menu.menu (row 0)"]
    DockingManager["docking_manager: Handle<DockingManager> (row 1)"]

    RootGrid --> Menu
    RootGrid --> DockingManager

    DockingManager --> TopRow["Vertical split (75% / 25%)"]

    TopRow --> Upper["Horizontal tiles"]
    TopRow --> Lower["Horizontal tiles"]

    Upper --> WorldOutliner["WorldViewer.window (25%)"]
    Upper --> CenterRight["Horizontal split (66%)"]

    CenterRight --> SceneViewerTile["SceneViewer.window() (66%)"]
    CenterRight --> InspectorTile["inspector_plugin.window (34%)"]

    Lower --> BottomLeft["Horizontal split (80%)"]
    Lower --> BottomRight["Horizontal split (50%)"]

    BottomLeft --> AssetBrowserTile["asset_browser.window (80%)"]
    BottomLeft --> CommandStackTile["command_stack_viewer.window (20%)"]

    BottomRight --> AudioTile["audio_panel.window (50%)"]
    BottomRight --> LogTile["log panel (50%)"]
```

The menu bar is composed of `FileMenu`, `EditMenu`, `CreateEntityRootMenu`, `ViewMenu`, `UtilsMenu`, and `HelpMenu`, each implemented in `editor/src/menu/`.

**File menu keyboard shortcuts**

| Action | Shortcut |
|---|---|
| New Scene | `Ctrl+N` |
| New UI Scene | — |
| Load Scene | `Ctrl+L` |
| Save Scene | `Ctrl+S` |
| Save Scene As | `Ctrl+Shift+S` |
| Save All | `Ctrl+Alt+S` |
| Close Current Scene | `Ctrl+Q` |
| Exit | `Alt+F4` |

The **Create** menu is dynamically populated from `SerializationContext.node_constructors` for game scenes, and from `WidgetConstructorContainer` for UI scenes ([editor/src/menu/create.rs:128-165]()).

Sources: [editor/src/lib.rs:853-960](), [editor/src/menu/mod.rs:61-70](), [editor/src/menu/file.rs:52-103](), [editor/src/menu/create.rs:50-115]()

## Project and File Management

Scene file management is coordinated through `Message` variants dispatched from `FileMenu`. Game scenes are saved as `.rgs` files and UI scenes as `.ui` files.

**Scene save flow**

```mermaid
sequenceDiagram
    participant FileMenu as "FileMenu (editor/src/menu/file.rs)"
    participant Sender as "MessageSender"
    participant Editor as "Editor update loop"
    participant Entry as "EditorSceneEntry"
    participant Controller as "GameScene / UiScene"
    participant FS as "File System"

    FileMenu->>Sender: "Message::SaveScene { id, path }"
    Sender->>Editor: "mpsc channel"
    Editor->>Entry: "entry.save(path, settings, engine)"
    Entry->>Controller: "controller.save(path, settings, engine)"
    Controller->>FS: "Visitor::save_ascii_to_file(path)"
    FS-->>Controller: "Ok"
    Controller-->>Editor: "Result<String, String>"
```

`GameScene::save` calls `make_purified_scene` first, which clones the scene excluding `editor_objects_root` nodes, then serializes with `Visitor` ([editor/src/scene/mod.rs:270-298]()).

When a scene has unsaved changes and the user tries to close or open another scene, `SaveSceneConfirmationDialog` intercepts the action and prompts the user ([editor/src/lib.rs:377-518]()). The `SaveSceneConfirmationDialogAction` enum encodes what to do after saving: open load dialog, load a specific scene, make a new scene, or close the scene.

The `StartupData` struct ([editor/src/lib.rs:351-362]()) carries the initial `working_directory` and a list of `scenes` to open at launch, as well as a `named_objects` flag for the graphics context.

Sources: [editor/src/menu/file.rs:363-481](), [editor/src/scene/mod.rs:270-298](), [editor/src/lib.rs:351-518]()

## Asset Browser

`AssetBrowser` (in `editor/src/asset/`) displays the project file system and generates asset previews. Assets can be dragged from the browser into the scene viewport. When a `Model` asset is dragged over the `SceneViewer`, `GameScene::on_drag_over` instantiates a preview instance; on drop, an `AddModelCommand` is issued ([editor/src/scene/mod.rs:577-706]()).

See page [2.4]() for full documentation.

Sources: [editor/src/lib.rs:811](), [editor/src/scene/mod.rs:577-706]()

## World Viewer

`WorldViewer` (in `editor/src/world/`) displays the scene graph hierarchy as a tree widget and synchronizes with the active scene. Right-clicking a node opens `SceneNodeContextMenu` (for game scenes) or `WidgetContextMenu` (for UI scenes). See page [2.2]() for full documentation.

Sources: [editor/src/lib.rs:184](), [editor/src/lib.rs:825-833]()

## Property Inspector

The inspector is implemented as an `InspectorPlugin` (in `editor/src/plugins/inspector/`). It holds a `head: Handle<UiNode>` that other panels (e.g., `BBCodePanel`, `ParticleSystemPreviewControlPanel`, `MeshControlPanel`) attach auxiliary widgets to. Property editors are registered in `Arc<PropertyEditorDefinitionContainer>` and passed through the editor as `property_editors`. See page [2.3]() for full documentation.

The `Selection` enum allows typed access to the current selection context:
- `as_graph()` → `Option<&GraphSelection>` — selected scene nodes
- `as_ui()` → `Option<&UiSelection>` — selected UI widgets
- `as_navmesh()` → `Option<&NavmeshSelection>` — selected navmesh elements
- `as_absm()` → `Option<&AbsmSelection>` — selected ABSM states/transitions
- `as_animation()` → `Option<&AnimationSelection>` — selected animation tracks

Sources: [editor/src/lib.rs:804-807](), [editor/src/lib.rs:842-848](), [editor/src/scene/mod.rs:44-98]()

## Building and Running Games

The editor triggers builds via `Message::SwitchToBuildMode { play_after_build }`. The `Mode::Build` variant carries a `VecDeque<CommandDescriptor>` queue of build steps (from `fyrox-build-tools`) and a `Option<std::process::Child>` for the running subprocess. When `play_after_build` is `true`, the game process is launched automatically on successful build as `Mode::Play` ([editor/src/lib.rs:327-344]()).

`BuildWindow` (from `fyrox_build_tools`) is displayed during compilation. The optional `ExportWindow` handles the export pipeline for distribution builds.

Sources: [editor/src/lib.rs:327-344](), [editor/src/lib.rs:636]()

## Plugin System

`EditorPluginsContainer` (in `editor/src/plugin/`) holds a `Vec<Box<dyn EditorPlugin>>`. The `EditorPlugin` trait receives callbacks on selection changes, incoming `Message` values, and UI messages.

**Built-in editor plugins**

```mermaid
graph LR
    EditorPluginsContainer["EditorPluginsContainer"]

    EditorPluginsContainer --> AbsmEditorPlugin["AbsmEditorPlugin\n(editor/src/plugins/absm/)"]
    EditorPluginsContainer --> AnimationEditorPlugin["AnimationEditorPlugin\n(editor/src/plugins/animation/)"]
    EditorPluginsContainer --> ColliderPlugin["ColliderPlugin\n(editor/src/plugins/collider/)"]
    EditorPluginsContainer --> CurveEditorPlugin["CurveEditorPlugin\n(editor/src/plugins/curve_editor/)"]
    EditorPluginsContainer --> MaterialPlugin["MaterialPlugin\n(editor/src/plugins/material/)"]
    EditorPluginsContainer --> ReflectionProbePlugin["ReflectionProbePlugin\n(editor/src/plugins/probe/)"]
    EditorPluginsContainer --> RagdollPlugin["RagdollPlugin\n(editor/src/plugins/ragdoll/)"]
    EditorPluginsContainer --> SettingsPlugin["SettingsPlugin\n(editor/src/plugins/settings/)"]
    EditorPluginsContainer --> UiStatisticsPlugin["UiStatisticsPlugin\n(editor/src/plugins/stats/)"]
    EditorPluginsContainer --> TileMapEditorPlugin["TileMapEditorPlugin\n(editor/src/plugins/tilemap/)"]
    EditorPluginsContainer --> InspectorPlugin["InspectorPlugin\n(editor/src/plugins/inspector/)"]
```

The `InspectorPlugin` is instantiated separately and its `head` and `window` handles are stored directly on `Editor` because multiple panels attach children to `inspector_plugin.head`. The remaining plugins are stored in `plugins: EditorPluginsContainer`.

Property editors for custom types can be added by accessing `editor.property_editors: Arc<PropertyEditorDefinitionContainer>` ([editor/src/lib.rs:669]()).

Sources: [editor/src/lib.rs:154-166](), [editor/src/lib.rs:647](), [editor/src/lib.rs:669](), [editor/src/lib.rs:842-843]()

## Conclusion

The Fyrox Editor provides a comprehensive environment for game development with the Fyrox Engine. Its component-based architecture, flexible UI, and extensive tools make it suitable for a wide range of game development projects. The editor seamlessly integrates with the engine's core systems while providing an intuitive interface for manipulating game assets and scenes.

For more detailed information about specific aspects of the editor, see the [Scene Editor](#2.1), [Inspector](#2.3), [Asset Browser](#2.4), or other related pages.

---

# Page: Scene Editor

# Scene Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/asset/mod.rs
- editor/src/camera/mod.rs
- editor/src/command/panel.rs
- editor/src/interaction/gizmo/move_gizmo.rs
- editor/src/interaction/gizmo/rotate_gizmo.rs
- editor/src/interaction/gizmo/scale_gizmo.rs
- editor/src/interaction/mod.rs
- editor/src/interaction/move_mode.rs
- editor/src/interaction/navmesh/mod.rs
- editor/src/interaction/rotate_mode.rs
- editor/src/interaction/scale_mode.rs
- editor/src/interaction/select_mode.rs
- editor/src/lib.rs
- editor/src/menu/create.rs
- editor/src/menu/edit.rs
- editor/src/menu/file.rs
- editor/src/menu/mod.rs
- editor/src/menu/ui.rs
- editor/src/message.rs
- editor/src/plugins/absm/mod.rs
- editor/src/plugins/absm/toolbar.rs
- editor/src/plugins/animation/mod.rs
- editor/src/plugins/animation/toolbar.rs
- editor/src/plugins/animation/track.rs
- editor/src/plugins/inspector/editors/handle.rs
- editor/src/plugins/material/mod.rs
- editor/src/plugins/stats.rs
- editor/src/scene/container.rs
- editor/src/scene/controller.rs
- editor/src/scene/dialog.rs
- editor/src/scene/mod.rs
- editor/src/scene/property.rs
- editor/src/scene/selector.rs
- editor/src/scene_viewer/gizmo.rs
- editor/src/scene_viewer/mod.rs
- editor/src/settings/camera.rs
- editor/src/ui_scene/menu.rs
- editor/src/ui_scene/mod.rs
- editor/src/utils/mod.rs
- editor/src/world/menu.rs
- editor/src/world/mod.rs
- fyrox-ui/src/file_browser/field.rs
- fyrox-ui/src/log.rs
- fyrox-ui/src/node/constructor.rs
- fyrox-ui/src/node/container.rs

</details>



The Scene Editor is the primary interface for visually creating and editing scenes in the Fyrox Engine. It provides a comprehensive set of tools for manipulating objects, editing terrain, working with navigation meshes, and visualizing game scenes in both 2D and 3D perspectives.

## Core Architecture

The Scene Editor is built around several key components that work together to provide a complete scene editing experience.

```mermaid
graph TD
    subgraph "Scene Editor System"
        SV["SceneViewer"] -->|displays| GS["GameScene"]
        SV -->|contains| CF["Camera Frame"]
        SV -->|contains| IM["Interaction Modes Panel"]
        SV -->|contains| GZ["Scene Gizmo"]
        SV -->|contains| TB["Tools Bar"]
        SV -->|contains| DF["Debug Frame"]
        
        IM -->|switches between| SelectMode["SelectInteractionMode"]
        IM -->|switches between| MoveMode["MoveInteractionMode"]
        IM -->|switches between| RotateMode["RotateInteractionMode"]
        IM -->|switches between| ScaleMode["ScaleInteractionMode"]
        IM -->|switches between| TerrainMode["TerrainInteractionMode"]
        IM -->|switches between| NavmeshMode["EditNavmeshMode"]
        
        CC["CameraController"] -->|navigates| GS
        GS -->|contains| SCR["scene_content_root"]
        GS -->|contains| EOR["editor_objects_root"]
        GS -->|contains| Grid["Grid"]
        
        CMD["Command System"] -->|modifies| GS
    end
```

Sources:
- editor/src/scene_viewer/mod.rs:275-607
- editor/src/scene/mod.rs:130-248
- editor/src/scene/container.rs:56-135

## User Interface Layout

The Scene Editor UI consists of several key components:

```mermaid
graph TD
    subgraph "Scene Editor UI"
        SW["Scene Editor Window"]
        SW -->|contains| TR["Top Ribbon"]
        SW -->|contains| SVF["Scene View Frame"]
        SW -->|contains| TC["Tab Control"]
        
        TR -->|contains| IMP["Interaction Mode Panel"]
        TR -->|contains| CA["Contextual Actions"]
        TR -->|contains| PB["Play/Build Controls"]
        
        SVF -->|displays| SR["Scene Rendering"]
        SVF -->|contains| SG["Scene Gizmo"]
        SVF -->|contains| SF["Selection Frame"]
        
        CA -->|contains| CP["Camera Projection Dropdown"]
        CA -->|contains| GS["Grid Snapping Menu"]
        CA -->|contains| GPD["Global Position Display"]
        CA -->|contains| DS["Debug Switches"]
    end
```

Sources:
- editor/src/scene_viewer/mod.rs:310-585

## Camera Controls

The camera controller provides intuitive navigation within the scene editor. It supports both perspective (3D) and orthographic (2D) projections.

| Action | Controls |
|--------|----------|
| Orbit Camera | Hold Right Mouse Button + Move Mouse |
| Pan Camera | Hold Middle Mouse Button + Move Mouse (Orthographic) or Hold Right Mouse Button + Shift + Move Mouse (Perspective) |
| Zoom | Mouse Wheel |
| Move Forward/Backward | W/S |
| Move Left/Right | A/D |
| Move Up/Down | Q/E |
| Speed Up Movement | Hold Shift |
| Slow Down Movement | Hold Ctrl |

Sources:
- editor/src/camera/mod.rs:131-248
- editor/src/camera/mod.rs:298-606
- editor/src/settings/camera.rs:33-52

## Interaction Modes

The Scene Editor provides multiple interaction modes for different editing tasks. These can be selected from the toolbar at the top of the editor.

```mermaid
classDiagram
    class InteractionMode {
        <<trait>>
        +on_left_mouse_button_down()
        +on_left_mouse_button_up()
        +on_mouse_move()
        +on_mouse_enter()
        +on_mouse_leave()
        +update()
        +activate()
        +deactivate()
        +on_key_down()
        +on_key_up()
        +on_drop()
    }
    
    InteractionMode <|-- SelectInteractionMode
    InteractionMode <|-- MoveInteractionMode
    InteractionMode <|-- RotateInteractionMode
    InteractionMode <|-- ScaleInteractionMode
    InteractionMode <|-- TerrainInteractionMode
    InteractionMode <|-- EditNavmeshMode
    
    class SelectInteractionMode {
        +preview: Handle<UiNode>
        +selection_frame: Handle<UiNode>
        +message_sender: MessageSender
        +on_left_mouse_button_down()
        +on_mouse_move()
    }
    
    class MoveInteractionMode {
        +move_gizmo: MoveGizmo
        +on_left_mouse_button_down()
        +update_plane_move()
        +update_smart_move()
    }
    
    class RotateInteractionMode {
        +rotation_gizmo: RotationGizmo
        +on_left_mouse_button_down()
        +on_mouse_move()
    }
    
    class ScaleInteractionMode {
        +scale_gizmo: ScaleGizmo
        +on_left_mouse_button_down()
        +on_mouse_move()
    }
    
    class TerrainInteractionMode {
        +brush_gizmo: BrushGizmo
        +brush: Brush
        +start_stroke()
        +draw()
    }
    
    class EditNavmeshMode {
        +move_gizmo: MoveGizmo
        +on_left_mouse_button_down()
        +on_mouse_move()
    }
```

Sources:
- editor/src/interaction/mod.rs:62-146
- editor/src/interaction/select_mode.rs:49-71
- editor/src/interaction/move_mode.rs:49-197
- editor/src/interaction/rotate_mode.rs:49-74
- editor/src/interaction/scale_mode.rs:49-66
- editor/src/interaction/terrain.rs:104-173
- editor/src/interaction/navmesh/mod.rs:202-241

### Select Mode

The Select Mode allows you to select objects in the scene. It supports rectangle selection by clicking and dragging as well as individual selection by clicking directly on objects.

Sources:
- editor/src/interaction/select_mode.rs:71-97

### Move Mode

The Move Mode enables movement of selected objects. It includes a gizmo with three axes (X, Y, Z) for precise control over the movement direction and supports grid snapping.

Sources:
- editor/src/interaction/move_mode.rs:192-206

### Rotate Mode

The Rotate Mode allows rotation of selected objects around different axes. It includes a rotation gizmo with rings for each axis of rotation.

Sources:
- editor/src/interaction/rotate_mode.rs:74-95

### Scale Mode

The Scale Mode enables scaling of selected objects, either uniformly or along specific axes. It includes a scale gizmo with handles for each axis.

Sources:
- editor/src/interaction/scale_mode.rs:66-106

### Terrain Editing Mode

The Terrain Editing Mode provides tools for modifying terrain height, texture painting, and hole creation. It offers various brush shapes, sizes, and effects.

Sources:
- editor/src/interaction/terrain.rs:229-262

### Navigation Mesh Editing Mode

The Navigation Mesh Editing Mode allows creation and editing of navigation meshes for AI pathfinding. It provides tools for adding, removing, and connecting navigation points.

Sources:
- editor/src/interaction/navmesh/mod.rs:242-282

## Command System

The Scene Editor implements an undo/redo system through commands. Each operation (move, rotate, scale, etc.) creates a command that can be undone and redone.

```mermaid
sequenceDiagram
    participant User
    participant InteractionMode
    participant MessageSender
    participant Editor
    participant CommandStack
    participant GameSceneContext
    participant Graph
    
    User->>InteractionMode: Interact (move, rotate, etc.)
    InteractionMode->>MessageSender: do_command(Command)
    MessageSender->>Editor: DoCommand(Command)
    Editor->>CommandStack: do_command(Command, Context)
    CommandStack->>Command: execute(Context)
    Command->>GameSceneContext: Get scene components
    Command->>Graph: Modify scene graph
    
    User->>Editor: Press Ctrl+Z
    Editor->>CommandStack: undo(Context)
    CommandStack->>Command: revert(Context)
    Command->>GameSceneContext: Get scene components
    Command->>Graph: Revert modification
```

Sources:
- editor/src/scene/commands/mod.rs:47-93
- editor/src/message.rs:124-135
- editor/src/scene/commands/graph.rs:42-176

### Key Commands

The command system supports various commands for manipulating the scene:

| Command | Description |
|---------|-------------|
| MoveNodeCommand | Moves one or more nodes |
| RotateNodeCommand | Rotates one or more nodes |
| ScaleNodeCommand | Scales one or more nodes |
| LinkNodesCommand | Links nodes in parent-child relationship |
| DeleteNodeCommand | Deletes a node from the scene |
| AddModelCommand | Adds a model to the scene |
| ChangeSelectionCommand | Changes the current selection |

Sources:
- editor/src/scene/commands/graph.rs:42-520
- editor/src/scene/commands/mod.rs:151-191

## Scene Management

The Scene Editor provides tools for managing scenes, including creating, loading, and saving scenes.

```mermaid
graph TD
    FileMenu["File Menu"] -->|New Scene| CreateNewScene["Create New Scene"]
    FileMenu -->|Load Scene| LoadSceneDialog["Load Scene Dialog"]
    FileMenu -->|Save Scene| SaveScene["Save Scene"]
    FileMenu -->|Save Scene As| SaveSceneDialog["Save Scene As Dialog"]
    FileMenu -->|Close Scene| CloseScene["Close Scene"]
    
    LoadSceneDialog -->|Select File| LoadScene["Load Scene From File"]
    SaveSceneDialog -->|Enter Name| SaveSceneAs["Save Scene To File"]
    
    CreateNewScene --> NewGameScene["New GameScene"]
    LoadScene --> DeserializeScene["Deserialize Scene"]
    SaveScene --> SerializeScene["Serialize Scene"]
    
    NewGameScene --> SceneContainer["Add to SceneContainer"]
    DeserializeScene --> SceneContainer
    CloseScene -->|Remove from| SceneContainer
```

Sources:
- editor/src/menu/file.rs:104-159
- editor/src/scene/mod.rs:264-292
- editor/src/scene/container.rs:66-74

## Scene Settings

The Scene Editor provides a range of settings for customizing scene behavior and appearance:

- Camera settings (speed, zoom range)
- Grid visibility and snapping settings
- Selection settings
- Graphical debug settings
- Physics settings

These settings can be accessed and modified through the Scene Settings window.

Sources:
- editor/src/scene/settings/mod.rs:59-196
- editor/src/settings/mod.rs:57-90

## Grid Snapping

The Scene Editor supports grid snapping for precise object placement. This feature can be toggled on/off and configured with different step values for each axis.

Sources:
- editor/src/scene_viewer/mod.rs:87-208

## Scene Gizmo

The Scene Gizmo is a visual aid displayed in the corner of the scene view that helps with orientation in 3D space. It shows the current orientation of the world axes and allows for quick view changes.

Sources:
- editor/src/scene_viewer/mod.rs:506-516

## Debug Visualization

The Scene Editor provides various debug visualization options to help with scene development:

- Wireframe view
- Bounds visualization
- Physics debug visualization
- Navigation mesh visualization

Sources:
- editor/src/scene_viewer/mod.rs:361-374
- editor/src/scene/mod.rs:294-419

## Camera Projections

The Scene Editor supports both 3D (perspective) and 2D (orthographic) camera projections, making it suitable for both 3D and 2D game development.

```mermaid
graph TD
    subgraph "Camera Projections"
        CP["Camera Projection"] -->|Switch Between| Perspective["Perspective Projection"]
        CP -->|Switch Between| Orthographic["Orthographic Projection"]
        
        Perspective -->|Provides| Depth["Depth Perception"]
        Perspective -->|Used for| Game3D["3D Games"]
        
        Orthographic -->|Provides| Flat["Flat View"]
        Orthographic -->|Used for| Game2D["2D Games"]
    end
```

Sources:
- fyrox-impl/src/scene/camera.rs:66-190
- editor/src/scene_viewer/mod.rs:330-341

## Integrating with Other Editor Components

The Scene Editor integrates with other components of the Fyrox Editor, including:

- **World Viewer**: For hierarchical scene structure visualization
- **Asset Browser**: For importing assets into the scene
- **Inspector**: For viewing and editing object properties
- **Command Stack Viewer**: For viewing and managing the command history

This integration provides a complete environment for game scene creation and editing.

Sources:
- editor/src/lib.rs:772-892

---

# Page: World Viewer

# World Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/asset/mod.rs
- editor/src/command/panel.rs
- editor/src/lib.rs
- editor/src/menu/create.rs
- editor/src/menu/edit.rs
- editor/src/menu/file.rs
- editor/src/menu/mod.rs
- editor/src/menu/ui.rs
- editor/src/message.rs
- editor/src/plugins/absm/mod.rs
- editor/src/plugins/absm/toolbar.rs
- editor/src/plugins/animation/mod.rs
- editor/src/plugins/animation/toolbar.rs
- editor/src/plugins/animation/track.rs
- editor/src/plugins/inspector/editors/handle.rs
- editor/src/plugins/material/mod.rs
- editor/src/plugins/stats.rs
- editor/src/scene/container.rs
- editor/src/scene/controller.rs
- editor/src/scene/dialog.rs
- editor/src/scene/mod.rs
- editor/src/scene/property.rs
- editor/src/scene/selector.rs
- editor/src/scene_viewer/mod.rs
- editor/src/ui_scene/menu.rs
- editor/src/ui_scene/mod.rs
- editor/src/utils/mod.rs
- editor/src/world/menu.rs
- editor/src/world/mod.rs
- fyrox-ui/src/file_browser/field.rs
- fyrox-ui/src/log.rs
- fyrox-ui/src/node/constructor.rs
- fyrox-ui/src/node/container.rs

</details>



The World Viewer panel displays the active scene's node hierarchy as a navigable, interactive tree. It allows the user to select nodes, search for specific objects, reparent nodes via drag-and-drop, and see at a glance which nodes belong to prefab instances. This document covers the `WorldViewer` struct, the `WorldViewerDataProvider` abstraction that decouples it from specific scene types, and the supporting `SceneItem` widget used for each tree row.

For the scene-level data that the World Viewer reads from, see the Scene Editor page ([2.1](#2.1)). For how selection changes trigger property display, see the Inspector panel ([2.3](#2.3)).

---

## Panel Layout

The World Viewer window (`"WorldOutliner"`) is structured as a vertical grid:

| Region | Widget | Purpose |
|---|---|---|
| Toolbar row | `collapse_all`, `expand_all`, `locate_selection`, `track_selection` buttons | Global tree controls |
| Toolbar row | `search_bar` (SearchBar) | Text filter |
| Scroll area | `tree_root` (TreeRoot) inside `scroll_view` | Node hierarchy tree |
| Breadcrumb row | `node_path` (WrapPanel) | Ancestor path of selected node |

Sources: [editor/src/world/mod.rs:237-386]()

---

## WorldViewer Struct

```
WorldViewer
├── window: Handle<Window>
├── tree_root: Handle<TreeRoot>
├── search_bar: Handle<SearchBar>
├── track_selection: Handle<ToggleButton>
├── filter: String
├── stack: Vec<(Handle<UiNode>, ErasedHandle)>      ← traversal work stack
├── sync_selection: bool                             ← deferred selection flag
├── node_path: Handle<WrapPanel>                     ← breadcrumbs
├── breadcrumbs: HashMap<Handle<Button>, Handle<UiNode>>
├── collapse_all / expand_all / locate_selection: Handle<Button>
├── scroll_view: Handle<ScrollViewer>
├── item_context_menu: Option<Rc<RefCell<dyn WorldViewerItemContextMenu>>>
└── node_to_view_map: HashMap<ErasedHandle, Handle<SceneItem>>
```

The `node_to_view_map` is the primary index from scene node handle to the `SceneItem` widget representing it. It is maintained during every `sync_graph` call.

Sources: [editor/src/world/mod.rs:142-162]()

---

## WorldViewerDataProvider Trait

`WorldViewer` is decoupled from any specific scene type through the `WorldViewerDataProvider` trait. All interaction with scene data goes through this interface.

**Data Provider interface diagram:**

```mermaid
classDiagram
    class WorldViewerDataProvider {
        <<trait>>
        +root_node() ErasedHandle
        +path() Option~Path~
        +children_of(node) Vec~ErasedHandle~
        +child_count_of(node) usize
        +nth_child(node, i) ErasedHandle
        +is_node_has_child(node, child) bool
        +parent_of(node) ErasedHandle
        +name_of(node) Option~Cow~str~~
        +is_valid_handle(node) bool
        +icon_of(node) Option~SceneItemIcon~
        +is_instance(node) bool
        +selection() Vec~ErasedHandle~
        +on_change_hierarchy_request(child, parent, anchor)
        +on_asset_dropped(path, node)
        +validate() Vec~(ErasedHandle, Result~()_String~)~~
        +on_selection_changed(new_selection)
    }
    class EditorSceneWrapper {
        +game_scene: GameScene
        +engine: Engine
    }
    class UiSceneWorldViewerDataProvider {
        +ui_scene: UiScene
    }
    WorldViewerDataProvider <|.. EditorSceneWrapper
    WorldViewerDataProvider <|.. UiSceneWorldViewerDataProvider
```

Sources: [editor/src/world/mod.rs:99-136](), [editor/src/lib.rs:181-185]()

| Implementation | Scene type | Location |
|---|---|---|
| `EditorSceneWrapper` | `GameScene` (3D scene graph) | `editor/src/world/graph.rs` |
| `UiSceneWorldViewerDataProvider` | `UiScene` (UI widget hierarchy) | `editor/src/ui_scene/utils.rs` |

The `WorldViewer` therefore works identically for both 3D scenes and UI scenes — the scene type is entirely hidden behind the trait boundary.

---

## Synchronization: `sync_to_model`

`sync_to_model` is the main method called each frame when the scene has changed. It drives two sub-steps:

```mermaid
flowchart TD
    A["sync_to_model(data_provider, ui, settings)"] --> B["sync_graph(ui, data_provider, settings)"]
    A --> C["validate(data_provider, ui)"]
    B --> D["Stack-based tree diff"]
    D --> E["Remove stale SceneItem widgets"]
    D --> F["Add missing SceneItem widgets"]
    D --> G["Fix item ordering if changed"]
    D --> H["Sync item names"]
    D --> I["colorize(ui)"]
    D --> J["Retain node_to_view_map"]
```

Sources: [editor/src/world/mod.rs:388-396](), [editor/src/world/mod.rs:472-627]()

### Tree Diffing Algorithm

`sync_graph` uses an explicit traversal stack: `Vec<(Handle<UiNode>, ErasedHandle)>`, pairing each UI tree node with the corresponding scene node handle. For each pair:

1. Collect existing child `SceneItem` widgets in the UI node.
2. Remove any child whose `entity_handle` is not a child of the scene node according to the data provider.
3. For each child in the data provider that has no corresponding `SceneItem`, create one via `make_graph_node_item`.
4. Check whether the ordering of children matches `data_provider.nth_child(…)`. If not, send a `TreeMessage::SetItems` to reorder.
5. Push each child pair onto the traversal stack.

After the structural sync, a second linear pass updates node names by comparing `data_provider.name_of(item.entity_handle)` against `item.name()`.

Sources: [editor/src/world/mod.rs:472-623]()

---

## SceneItem Widget

Each row in the tree is a `SceneItem` widget (defined in `editor/src/world/item.rs`). It is built via `SceneItemBuilder` and wraps a `Tree` widget.

```mermaid
classDiagram
    class SceneItem {
        +entity_handle: ErasedHandle
        +name() Cow~str~
        +tree: Tree
    }
    class SceneItemBuilder {
        +with_name(String)
        +with_entity_handle(ErasedHandle)
        +with_icon(Option~SceneItemIcon~)
        +with_text_brush(Brush)
        +build(ctx, sender) Handle~SceneItem~
    }
    class SceneItemMessage {
        Name(String)
        Icon(Option~SceneItemIcon~)
        LocateInTree
        Drop
    }
    SceneItemBuilder --> SceneItem : "creates"
    SceneItem --> SceneItemMessage : "receives"
```

Sources: [editor/src/world/mod.rs:164-191](), [editor/src/world/mod.rs:55-56]()

### Instance Highlighting

When `data_provider.is_instance(handle)` returns `true`, the `SceneItem` text is painted with a distinct brush. This brush is registered in the editor's style system:

- Style key constant: `WorldViewer::INSTANCE_BRUSH` (`"WorldViewer.InstanceBrush"`)
- Dark style value: `Brush::solid(160, 160, 200)` (blue-tinted)
- Light style value: `Brush::solid(70, 70, 120)` (darker blue-tinted)

Sources: [editor/src/world/mod.rs:182-191](), [editor/src/world/mod.rs:235](), [editor/src/lib.rs:675-699]()

### Row Colorization

After each tree sync, `colorize` traverses the entire tree and alternates row backgrounds between `Style::BRUSH_PRIMARY` and `Style::BRUSH_LIGHTER_PRIMARY` using `DecoratorMessage::NormalBrush`.

Sources: [editor/src/world/mod.rs:197-219]()

---

## Search Filtering

The search bar accepts text input. On each `SearchBarMessage::Text(filter)`, the filter string is stored in `WorldViewer::filter`, and `apply_visibility_filter` from `editor/src/utils/mod.rs` is used to walk the tree and show/hide `SceneItem` nodes whose names match (using substring or fuzzy comparison via `rust_fuzzy_search::fuzzy_compare`).

Sources: [editor/src/world/mod.rs:69-70](), [editor/src/world/mod.rs:627-680]()

---

## Selection Synchronization

Selection synchronization is intentionally deferred due to timing constraints with the UI system. The flag `sync_selection: bool` is set after `sync_to_model` completes, and the actual scroll/highlight operation runs in `post_update`.

```mermaid
sequenceDiagram
    participant "Editor update loop" as E
    participant "WorldViewer" as WV
    participant "UserInterface" as UI
    E->>WV: "sync_to_model(data_provider, ui, settings)"
    WV->>UI: "build/remove SceneItem widgets"
    WV->>WV: "sync_selection = true"
    E->>WV: "post_update(data_provider, ui, settings)"
    WV->>UI: "TreeRootMessage::Select(items)"
    WV->>UI: "ScrollViewerMessage::bring_into_view (if track_selection)"
    WV->>WV: "update_breadcrumbs(ui, data_provider)"
```

Sources: [editor/src/world/mod.rs:150-153](), [editor/src/world/mod.rs:680-740]()

---

## Drag-and-Drop Reparenting

Drop events on a `SceneItem` propagate as `SceneItemMessage::Drop { dropped_node, anchor }`. The `anchor` field is a `DropAnchor` enum indicating whether the drop was above, below, or into the target node. `WorldViewer` forwards this to `data_provider.on_change_hierarchy_request(child, parent, anchor)`, which issues the appropriate command via the command system (see [2.5](#2.5)).

Asset drops from the Asset Browser (see [2.4](#2.4)) propagate as `AssetItemMessage::Drop`, which `WorldViewer` passes to `data_provider.on_asset_dropped(path, node)`.

Sources: [editor/src/world/mod.rs:99-136](), [editor/src/world/mod.rs:122-130]()

---

## Breadcrumb Navigation

When a node is selected, the `node_path` WrapPanel is populated with `Button` widgets, one per ancestor up to the root. Each button label shows `name(handle_index:generation)`. Clicking a breadcrumb scrolls the tree to that item.

The breadcrumb map `HashMap<Handle<Button>, Handle<UiNode>>` maps each button to the `SceneItem` it represents, so clicking resolves to a `ScrollViewerMessage::bring_into_view`.

Sources: [editor/src/world/mod.rs:398-470]()

---

## Context Menu

The World Viewer supports a pluggable item context menu through `WorldViewerItemContextMenu`:

```rust
pub trait WorldViewerItemContextMenu {
    fn menu(&self) -> RcUiNodeHandle;
}
```

The concrete implementation for 3D game scenes is `SceneNodeContextMenu` in `editor/src/world/menu.rs`. For UI scenes, `WidgetContextMenu` in `editor/src/ui_scene/menu.rs` is used. The active menu is stored in `WorldViewer::item_context_menu`.

Sources: [editor/src/world/mod.rs:138-140](), [editor/src/world/mod.rs:160](), [editor/src/lib.rs:825-833]()

---

## Integration in the Editor

`WorldViewer` is a field on the top-level `Editor` struct (`editor/src/lib.rs`, field `world_viewer`). Each frame, the editor calls `world_viewer.sync_to_model(data_provider, ui, settings)` passing the appropriate `WorldViewerDataProvider` for the currently active scene.

```mermaid
flowchart LR
    subgraph "Editor"
        WV["world_viewer: WorldViewer"]
    end
    subgraph "Active scene"
        GS["GameScene"]
        US["UiScene"]
    end
    subgraph "Data providers"
        ESW["EditorSceneWrapper\n(world/graph.rs)"]
        USDP["UiSceneWorldViewerDataProvider\n(ui_scene/utils.rs)"]
    end
    GS --> ESW
    US --> USDP
    ESW -->|"impl WorldViewerDataProvider"| WV
    USDP -->|"impl WorldViewerDataProvider"| WV
```

Sources: [editor/src/lib.rs:620](), [editor/src/lib.rs:181-185]()

---

## Toolbar Controls Summary

| Control | Type | Field | Behavior |
|---|---|---|---|
| Collapse Everything | `Button` | `collapse_all` | Sends `TreeRootMessage::CollapseAll` |
| Expand Everything | `Button` | `expand_all` | Sends `TreeRootMessage::ExpandAll` |
| Locate Selection | `Button` | `locate_selection` | Scrolls tree to first selected item |
| Track Selection | `ToggleButton` | `track_selection` | If on, auto-scrolls to selection after each sync |
| Search bar | `SearchBar` | `search_bar` | Filters visible nodes by name |

Sources: [editor/src/world/mod.rs:285-386]()

---

# Page: Inspector

# Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/asset/mod.rs
- editor/src/command/panel.rs
- editor/src/plugins/absm/mod.rs
- editor/src/plugins/absm/toolbar.rs
- editor/src/plugins/animation/mod.rs
- editor/src/plugins/animation/toolbar.rs
- editor/src/plugins/animation/track.rs
- editor/src/plugins/inspector/editors/handle.rs
- editor/src/plugins/material/mod.rs
- editor/src/plugins/stats.rs
- editor/src/scene/commands/graph.rs
- editor/src/scene/commands/mod.rs
- editor/src/scene/property.rs
- editor/src/scene/selector.rs
- editor/src/scene_viewer/mod.rs
- editor/src/settings/mod.rs
- editor/src/utils/mod.rs
- editor/src/world/mod.rs
- fyrox-ui/src/inspector/editors/array.rs
- fyrox-ui/src/inspector/editors/collection.rs
- fyrox-ui/src/inspector/editors/enumeration.rs
- fyrox-ui/src/inspector/editors/inherit.rs
- fyrox-ui/src/inspector/editors/inspectable.rs
- fyrox-ui/src/inspector/editors/mod.rs
- fyrox-ui/src/inspector/editors/refcell.rs
- fyrox-ui/src/inspector/editors/style.rs
- fyrox-ui/src/inspector/mod.rs
- fyrox-ui/src/log.rs

</details>



The Inspector panel in the Fyrox editor provides a visual interface for editing properties of selected scene nodes, UI nodes, and assets. It connects the reflection system to the command stack: every field edit produces an undoable command. The panel lives in `editor/src/plugins/inspector/` and is built on the general-purpose `Inspector` widget from `fyrox-ui/src/inspector/`.

For details on the reflection system that exposes fields, see [Reflection System](#7.4). For how `InheritableVariable` tracks prefab override state, see [Property Inheritance](#7.5). For the underlying Inspector widget and `PropertyEditorDefinition` mechanics, see [Inspector UI](#4.3). For the command stack, see [Command System](#2.5).

---

## Architecture

The inspector spans two layers:

- **`fyrox-ui` layer** — The `Inspector` widget, `InspectorContext`, and `PropertyEditorDefinition` system. These are general-purpose and have no knowledge of the editor.
- **Editor layer** — The `InspectorPlugin` that populates the inspector when selection changes, receives `PropertyChanged` messages, and dispatches commands.

**Inspector System Components**
```mermaid
flowchart TD
    A["Selection change\n(WorldViewer / SceneViewer)"] --> B
    B["InspectorPlugin\neditor/src/plugins/inspector/"] --> C
    C["InspectorContext::from_object()\nfyrox-ui/src/inspector/mod.rs"] --> D
    D["PropertyEditorDefinitionContainer\nfyrox-ui/src/inspector/editors/mod.rs"] --> E
    E["PropertyEditorDefinition\n(one per Rust type)"] --> F
    F["Inspector widget\nfyrox-ui/src/inspector/mod.rs"] --> G
    G["User edits a field"] --> H
    H["InspectorMessage::PropertyChanged"] --> B
    B --> I["SetNodePropertyCommand\n/ RevertSceneNodePropertyCommand"]
    I --> J["CommandStack (undo/redo)"]
```

Sources: [fyrox-ui/src/inspector/mod.rs:525-545](), [fyrox-ui/src/inspector/editors/mod.rs:309-342](), [editor/src/scene/commands/mod.rs:307-352]()

---

## The `Inspector` Widget

`Inspector` is defined in `fyrox-ui/src/inspector/mod.rs` and holds a single `InspectorContext`:

```rust
pub struct Inspector {
    pub widget: Widget,
    pub context: InspectorContext,
}
```

The widget renders property editor widgets and emits `InspectorMessage` values. It has no knowledge of scene nodes, commands, or the editor.

### `InspectorMessage` Variants

| Variant | Direction | Purpose |
|---|---|---|
| `Context(InspectorContext)` | → Inspector | Replace the inspected object |
| `PropertyChanged(PropertyChanged)` | ← Inspector | A field was edited by the user |
| `PropertyContextMenuOpened { path }` | ← Inspector | User right-clicked a field |
| `PropertyContextMenuStatus { can_clone, can_paste }` | → Inspector | Update context menu item state |
| `CopyValue { path }` | ← Inspector | Copy field value to internal clipboard |
| `PasteValue { dest }` | ← Inspector | Paste clipboard value to a field |

Sources: [fyrox-ui/src/inspector/mod.rs:397-430]()

---

## `InspectorContext`

`InspectorContext` is a snapshot binding a reflected object to its property editor widgets. It is constructed by calling `InspectorContext::from_object(args)` with an `InspectorContextArgs`:

| Argument | Type | Purpose |
|---|---|---|
| `object` | `&dyn Reflect` | The object being inspected |
| `ctx` | `&mut BuildContext` | UI build context for widget creation |
| `definition_container` | `Arc<PropertyEditorDefinitionContainer>` | Registry of per-type property editors |
| `environment` | `Option<Arc<dyn InspectorEnvironment>>` | Editor-specific context (e.g. scene graph access) |
| `layer_index` | `usize` | Nesting depth for recursive inspectors |
| `filter` | `PropertyFilter` | Controls which fields are shown |
| `name_column_width` | `f32` | Width of the property name label column |
| `has_parent_object` | `bool` | Whether to show "Revert" buttons on `InheritableVariable` fields |
| `base_path` | `String` | Reflection path prefix for nested inspectors |
| `generate_property_string_values` | `bool` | Whether to format field values as debug strings |

Internally, `InspectorContext` holds a `Vec<ContextEntry>`. Each entry stores the property editor widget handle, the property name, and the `PropertyEditorDefinition` used for that field.

To update the inspector after the model changes without rebuilding, call `InspectorContext::sync(object, ui, ...)`. For each entry, it calls `PropertyEditorDefinition::create_message()` and delivers the resulting update message to the editor widget. If the object type has changed, `sync` returns `Err(InspectorError::OutOfSync)`, and the caller must rebuild the full context.

Sources: [fyrox-ui/src/inspector/mod.rs:444-530](), [fyrox-ui/src/inspector/mod.rs:664-679]()

---

## `PropertyEditorDefinition` Trait

Every Rust type that the inspector can display needs a `PropertyEditorDefinition`. The trait lives in `fyrox-ui/src/inspector/editors/mod.rs`:

```rust
pub trait PropertyEditorDefinition: Debug + Send + Sync {
    fn value_type_id(&self) -> TypeId;

    fn create_instance(
        &self,
        ctx: PropertyEditorBuildContext,
    ) -> Result<PropertyEditorInstance, InspectorError>;

    fn create_message(
        &self,
        ctx: PropertyEditorMessageContext,
    ) -> Result<Option<UiMessage>, InspectorError>;

    fn translate_message(
        &self,
        ctx: PropertyEditorTranslationContext,
    ) -> Option<PropertyChanged>;
}
```

### Lifecycle

**PropertyEditorDefinition Method Call Sequence**
```mermaid
sequenceDiagram
    participant FC as "InspectorContext::from_object()"
    participant PED as "PropertyEditorDefinition"
    participant W as "Editor Widget (UiNode)"
    participant INS as "Inspector::handle_routed_message()"
    participant APP as "InspectorPlugin"

    FC->>PED: "create_instance(PropertyEditorBuildContext)"
    PED-->>FC: "PropertyEditorInstance { editor: Handle<UiNode> }"
    Note over FC: "Stored in ContextEntry"

    APP->>INS: "InspectorMessage::Context(ctx)"
    Note over INS: "Renders all ContextEntry widgets"

    APP->>FC: "InspectorContext::sync(object, ui, ...)"
    FC->>PED: "create_message(PropertyEditorMessageContext)"
    PED-->>W: "UiMessage sent to update widget display value"

    W-->>INS: "UiMessage (user changed widget)"
    INS->>PED: "translate_message(PropertyEditorTranslationContext)"
    PED-->>INS: "Option<PropertyChanged>"
    INS-->>APP: "InspectorMessage::PropertyChanged(PropertyChanged)"
```

Sources: [fyrox-ui/src/inspector/editors/mod.rs:309-342](), [fyrox-ui/src/inspector/mod.rs:547-680]()

### Context Structs

The three context structs passed to the lifecycle methods share common fields but serve different phases:

| Field | `PropertyEditorBuildContext` | `PropertyEditorMessageContext` | `PropertyEditorTranslationContext` |
|---|---|---|---|
| `build_context: &mut BuildContext` | ✓ | — | — |
| `property_info: &FieldRef` | ✓ | ✓ | — |
| `instance: Handle<UiNode>` | — | ✓ | — |
| `ui: &mut UserInterface` | — | ✓ | — |
| `message: &UiMessage` | — | — | ✓ |
| `name: &str` | — | — | ✓ |
| `definition_container` | ✓ | ✓ | ✓ |
| `environment` | ✓ | ✓ | ✓ |
| `layer_index` | ✓ | ✓ | — |
| `filter` | ✓ | ✓ | — |
| `has_parent_object` | ✓ | ✓ | — |

Sources: [fyrox-ui/src/inspector/editors/mod.rs:157-261]()

### `PropertyEditorInstance`

`create_instance` returns a `PropertyEditorInstance`:

```rust
pub enum PropertyEditorInstance {
    Simple { editor: Handle<UiNode> },
    Custom { container: Handle<UiNode>, editor: Handle<UiNode> },
}
```

`Simple` provides only the editor widget; the inspector wraps it in a default label+editor row. `Custom` provides a full container (which must include its own label) and the editor handle separately.

Sources: [fyrox-ui/src/inspector/editors/mod.rs:263-307]()

---

## `PropertyEditorDefinitionContainer`

`PropertyEditorDefinitionContainer` is a thread-safe registry from `TypeId` to `PropertyEditorDefinition`:

```rust
pub struct PropertyEditorDefinitionContainer {
    pub context_type_id: Mutex<TypeId>,
    definitions: RwLock<FxHashMap<TypeId, PropertyEditorDefinitionContainerEntry>>,
}
```

Each stored entry tracks which "source" added it via `source_type_id`. This equals `context_type_id` at the time of insertion, allowing entries to be removed when a plugin is unloaded.

```rust
pub struct PropertyEditorDefinitionContainerEntry {
    pub source_type_id: TypeId,
    pub property_editor: Box<dyn PropertyEditorDefinition>,
}
```

Create a container with all built-in editors using:

```rust
let container = PropertyEditorDefinitionContainer::with_default_editors();
```

Add additional editors with `container.insert(MyEditorDefinition::new())`.

Sources: [fyrox-ui/src/inspector/editors/mod.rs:344-400]()

---

## Built-in Property Editors

`PropertyEditorDefinitionContainer::with_default_editors()` registers editors for all standard types:

| Editor Type | Handled Rust Types |
|---|---|
| `BoolPropertyEditorDefinition` | `bool` |
| `NumericPropertyEditorDefinition<T>` | `f32`, `f64`, `i8`–`i64`, `u8`–`u64`, `usize`, `isize` |
| `StringPropertyEditorDefinition` | `String` |
| `ImmutableStringPropertyEditorDefinition` | `ImmutableString` |
| `Vec2/3/4PropertyEditorDefinition` | `Vector2/3/4<f32>` and integer variants |
| `QuatPropertyEditorDefinition` | `UnitQuaternion<f32>` |
| `ColorPropertyEditorDefinition` | `Color` |
| `ColorGradientPropertyEditorDefinition` | `ColorGradient` |
| `UuidPropertyEditorDefinition` | `Uuid` |
| `PathPropertyEditorDefinition` | `PathBuf` |
| `ArrayPropertyEditorDefinition<T, N>` | Fixed arrays `[T; N]` |
| `VecCollectionPropertyEditorDefinition<T>` | `Vec<T>` with add/remove buttons |
| `RefCellPropertyEditorDefinition<T>` | `RefCell<T>` (transparently wraps inner editor) |
| `RangePropertyEditorDefinition<T>` | `Range<T>` |
| `RectPropertyEditorDefinition<T>` | `Rect<T>` |
| `CurvePropertyEditorDefinition` | `Curve` |
| `KeyBindingPropertyEditorDefinition` | `KeyBinding` |
| `InheritablePropertyEditorDefinition<T>` | `InheritableVariable<T>` (adds Revert button) |
| `EnumPropertyEditorDefinition<T>` | Enums implementing `AsRefStr + EnumString + VariantNames` |
| `InspectablePropertyEditorDefinition<T>` | Any struct implementing `Reflect` (recursive nested inspector) |
| `StyledPropertyEditorDefinition` | `StyledProperty` |
| `MatrixPropertyEditorDefinition<R,C,T>` | `SMatrix<T, R, C>` |

`InspectablePropertyEditorDefinition<T>` is the general-purpose fallback: it creates a nested `Inspector` for any `Reflect` struct. `EnumPropertyEditorDefinition<T>` renders a dropdown list of variant name strings.

Sources: [fyrox-ui/src/inspector/editors/mod.rs:419-600]()

---

## Editor-Specific Property Editors

The editor registers additional property editors on top of the `fyrox-ui` defaults. These live in `editor/src/plugins/inspector/editors/`:

### `Handle<T>` Editor (`handle.rs`)

Renders a label showing the current node's name and index (or `"Unassigned"`), plus a pick button. Clicking the button opens a `NodeSelectorWindow` that shows the scene hierarchy filtered to compatible node types. When the user confirms a selection, a `PropertyChanged` is emitted with the new `Handle<T>` value.

This editor requires an `EditorEnvironment` in the inspector's `environment` field to access the scene graph and message sender.

Sources: [editor/src/plugins/inspector/editors/handle.rs:1-100]()

### `ResourceField<T>` Editor (`resource.rs`)

Allows assigning a typed `Resource<T>` (texture, material, model, etc.) to a property. Shows the resource path and accepts drag-and-drop from the Asset Browser. Used extensively in the Material Editor.

Sources: [editor/src/plugins/material/mod.rs:21-22](), [editor/src/plugins/material/mod.rs:79-85]()

### Texture Editor (`texture.rs`)

Specialized editor for `TextureResource` properties. Displays a thumbnail preview alongside the asset path selector.

---

## `InheritableVariable` Integration

Fields wrapped in `InheritableVariable<T>` receive special handling from `InheritablePropertyEditorDefinition<T>`. The `InheritablePropertyEditor` widget (`fyrox-ui/src/inspector/editors/inherit.rs`) wraps the inner type's editor and adds a revert button:

```rust
pub struct InheritablePropertyEditor {
    widget: Widget,
    revert: Handle<Button>,
    inner_editor: Handle<UiNode>,
}
```

The revert button is hidden when `has_parent_object` is `false` (i.e., the node has no prefab parent to revert to). When clicked, it emits `InheritablePropertyEditorMessage::Revert`, which propagates to the inspector as `FieldAction::InheritableAction(InheritableAction::Revert)` inside a `PropertyChanged`.

On the editor side, this triggers `RevertSceneNodePropertyCommand`:

```rust
pub struct RevertSceneNodePropertyCommand {
    path: String,
    handle: Handle<Node>,
    value: Option<Box<dyn Reflect>>,
}
```

`execute()` calls `node.revert_inheritable_property(&self.path)`, which clears the `MODIFIED` flag and restores the prefab parent's value. `revert()` restores the previously overridden value.

Sources: [fyrox-ui/src/inspector/editors/inherit.rs:55-200](), [editor/src/scene/commands/mod.rs:307-352]()

---

## `PropertyChanged` and `PropertyAction`

When the user edits a field, the Inspector emits `InspectorMessage::PropertyChanged(PropertyChanged)`:

```rust
pub struct PropertyChanged {
    pub name: String,
    pub action: FieldAction,
}
```

`FieldAction` is recursive to handle nested and collection edits:

| `FieldAction` Variant | Meaning |
|---|---|
| `ObjectAction(ObjectValue)` | A scalar or struct field was replaced |
| `CollectionAction(CollectionAction)` | An item was added, removed, or modified in a `Vec` |
| `InspectableAction(Box<PropertyChanged>)` | A nested property changed (recursive) |
| `InheritableAction(InheritableAction)` | An `InheritableVariable` was reverted |

`PropertyChanged::path()` computes the full dot/bracket reflection path string (e.g. `"local_transform.position[0]"`).

`PropertyAction::from_field_action()` flattens the recursive `FieldAction` into a flat `PropertyAction`:

| `PropertyAction` Variant | Applied via |
|---|---|
| `Modify { value }` | `Reflect::resolve_path_mut()` + `field.set(value)` |
| `AddItem { value }` | `ReflectList::reflect_push(value)` |
| `RemoveItem { index }` | `ReflectList::reflect_remove(index)` |
| `Revert` | `Node::revert_inheritable_property(path)` |

`PropertyAction::apply(path, target, callback)` executes the action against a `&mut dyn Reflect` target using path resolution.

Sources: [fyrox-ui/src/inspector/mod.rs:67-246]()

---

## Command System Integration

**Property Edit to Command Execution**
```mermaid
flowchart LR
    A["Editor widget\nemits UiMessage"] --> B["Inspector::handle_routed_message()\nfyrox-ui/src/inspector/mod.rs"]
    B --> C["PropertyEditorDefinition::translate_message()\n→ Option<PropertyChanged>"]
    C --> D["InspectorMessage::PropertyChanged\n{ name, action: FieldAction }"]
    D --> E["InspectorPlugin::handle_ui_message()\neditor/src/plugins/inspector/"]
    E --> F["PropertyChanged::path()\n→ reflection path string"]
    F --> G["SetNodePropertyCommand\nor RevertSceneNodePropertyCommand"]
    G --> H["MessageSender::do_command()\n→ CommandStack"]
    H --> I["Reflect::resolve_path_mut()\n+ field.set(value)"]
```

The editor plugin listens for `InspectorMessage::PropertyChanged` targeting the inspector widget. For scene nodes, it builds a command that:
1. Records the old value by reading via `Reflect::resolve_path()` before execution.
2. On `execute()`, sets the new value via `Reflect::resolve_path_mut()`.
3. On `revert()`, restores the recorded old value.

For `InheritableVariable` reverts, `RevertSceneNodePropertyCommand` is used instead, which delegates directly to `Node::revert_inheritable_property()`.

Sources: [editor/src/scene/commands/mod.rs:307-352](), [fyrox-ui/src/inspector/mod.rs:148-246]()

---

## `InspectorEnvironment`

`InspectorEnvironment` is a trait that allows editor-specific context to be injected into property editors without coupling `fyrox-ui` to the editor:

```rust
pub trait InspectorEnvironment: Any + Send + Sync + ComponentProvider {
    fn name(&self) -> String;
    fn as_any(&self) -> &dyn Any;
}
```

The editor implements this as `EditorEnvironment` in `editor/src/plugins/inspector/`. Property editors such as the handle editor downcast it:

```rust
environment.as_any().downcast_ref::<EditorEnvironment>()
```

Through `EditorEnvironment`, property editors can access the `MessageSender`, `ResourceManager`, scene graph, and `SerializationContext`.

Sources: [fyrox-ui/src/inspector/mod.rs:432-442](), [editor/src/plugins/inspector/editors/handle.rs:1-50]()

---

## Registering Custom Property Editors

Plugins register custom property editors in their `register()` callback (see [Plugin System](#7.2)):

1. Obtain the `PropertyEditorDefinitionContainer` from the editor context.
2. Optionally set `container.context_type_id` to the plugin's own `TypeId` so inserted editors are tagged to this plugin.
3. Call `container.insert(MyPropertyEditorDefinition::new())`.

The editor removes all entries whose `source_type_id` matches the plugin's `TypeId` when the plugin is unloaded.

For a custom struct to be inspectable with the default `InspectablePropertyEditorDefinition<MyStruct>`, `MyStruct` must implement `Reflect`. For a custom enum, `EnumPropertyEditorDefinition<MyEnum>` requires additionally implementing `AsRefStr`, `EnumString`, and `VariantNames` (from the `strum` crate).

Sources: [fyrox-ui/src/inspector/editors/mod.rs:344-400](), [fyrox-ui/src/inspector/editors/inspectable.rs:1-80](), [fyrox-ui/src/inspector/editors/enumeration.rs:1-60]()

---

## Property Context Menu

The Inspector provides a right-click context menu on each field that allows copy/paste of property values. The implementation is in `Inspector::handle_context_menu_message()` and `handle_context_menu_message_ex()` in `fyrox-ui/src/inspector/mod.rs`.

- **Copy** — reads the field via `Reflect::resolve_path()` and stores a cloned `Box<dyn Reflect>` in an internal `Option<Box<dyn Reflect>>` clipboard.
- **Paste** — reads the clipboard value, checks `TypeId` equality with the target field, and calls `Reflect::resolve_path_mut()` to set it. Triggers a `sync()` after pasting.
- The `PropertyContextMenuStatus` message enables or disables these items based on whether the field is cloneable and whether a compatible value is in the clipboard.

Sources: [fyrox-ui/src/inspector/mod.rs:547-679]()

---

# Page: Asset Browser

# Asset Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/resources/asset.png
- editor/src/asset/item.rs
- editor/src/asset/mod.rs
- editor/src/asset/preview/cache.rs
- editor/src/asset/preview/mod.rs
- editor/src/asset/selector.rs
- editor/src/audio/bus.rs
- editor/src/audio/mod.rs
- editor/src/command/panel.rs
- editor/src/plugins/absm/mod.rs
- editor/src/plugins/absm/toolbar.rs
- editor/src/plugins/animation/mod.rs
- editor/src/plugins/animation/toolbar.rs
- editor/src/plugins/animation/track.rs
- editor/src/plugins/inspector/editors/font.rs
- editor/src/plugins/inspector/editors/handle.rs
- editor/src/plugins/inspector/editors/resource.rs
- editor/src/plugins/inspector/editors/spritesheet/window.rs
- editor/src/plugins/inspector/editors/surface.rs
- editor/src/plugins/inspector/editors/texture.rs
- editor/src/plugins/material/editor.rs
- editor/src/plugins/material/mod.rs
- editor/src/plugins/stats.rs
- editor/src/plugins/tilemap/preview.rs
- editor/src/scene/property.rs
- editor/src/scene/selector.rs
- editor/src/scene_viewer/mod.rs
- editor/src/utils/mod.rs
- editor/src/world/mod.rs
- fyrox-ui/src/log.rs

</details>



The Asset Browser is the editor panel that allows users to navigate the project's asset registry, view thumbnails, search for assets, and assign assets to scene node properties. This page covers the `AssetBrowser` panel, its internal widgets (`AssetItem`), the preview generation pipeline (`AssetPreviewGenerator`, `AssetPreviewCache`), and the `AssetSelector` dialog used by property editors.

For resource loading and the registry itself, see [Resource Management](#3) and [Resource Loading](#3.1). For how assets are edited in the Inspector after selection, see [Inspector](#2.3). For the `FileBrowser` and `FileSelector` UI widgets that the browser internally uses, see [File Browser](#4.4).

---

## Panel Layout

The `AssetBrowser` struct [editor/src/asset/mod.rs:147-171]() is composed of two sub-windows arranged side-by-side inside a `DockingManager` with a 25/75 horizontal split:

| Sub-window | Widget type | Content |
|---|---|---|
| **Folders** | `FileBrowser` | Directory tree, filtered to show only folders |
| **Folder Content** | Toolbar + `ScrollViewer` → `WrapPanel` | Toolbar with action buttons, scrollable grid of `AssetItem` widgets |

**Asset Browser internal layout**

```mermaid
graph TD
  AB["AssetBrowser"]
  DM["DockingManager\n(docking_manager)"]
  FW["Window: 'Folders'\n(folder_browser_window)"]
  MW["Window: 'Folder Content'\n(main_window)"]
  FB["FileBrowser\n(folder_browser)"]
  TB["Toolbar\n(GridBuilder)"]
  SV["ScrollViewer\n(scroll_viewer)"]
  WP["WrapPanel\n(content_panel)"]
  AI["AssetItem × N\n(items)"]

  AB --> DM
  DM --> FW
  DM --> MW
  FW --> FB
  MW --> TB
  MW --> SV
  SV --> WP
  WP --> AI
```

Sources: [editor/src/asset/mod.rs:310-388]()

The toolbar contains:
- `add_resource` — opens `ResourceCreator` dialog
- `refresh` — forces `need_refresh` flag, triggering a panel rebuild
- `resave_resources` — calls `resource_manager.resave_native_resources()`
- `search_bar` — `SearchBar` for fuzzy asset name filtering

---

## AssetItem Widget

Each file or folder entry is represented by an `AssetItem` widget defined in [editor/src/asset/item.rs](). It is a custom `Control` implementing `Deref<Target = Widget>`.

**AssetItem structure**

```mermaid
classDiagram
  class AssetItem {
    +path: PathBuf
    +selected: bool
    -widget: Widget
    -preview: Handle~Image~
    -text_border: Handle~Border~
    -sender: Option~MessageSender~
    -resource_manager: Option~ResourceManager~
    +relative_path() Result~PathBuf~
    +untyped_resource() Option~UntypedResource~
    +resource~T~() Option~Resource~T~~
    +open()
  }
  class AssetItemBuilder {
    -widget_builder: WidgetBuilder
    -path: PathBuf
    -icon: Option~TextureResource~
    +with_path(P) Self
    +with_icon(Option~TextureResource~) Self
    +build(ResourceManager, MessageSender, BuildContext) Handle~AssetItem~
  }
  class AssetItemMessage {
    <<enum>>
    Select(bool)
    Icon(texture, flip_y, color)
    MoveTo(src_item_path, dest_dir)
  }
  AssetItemBuilder --> AssetItem : creates
  AssetItem --> AssetItemMessage : sends/receives
```

Sources: [editor/src/asset/item.rs:67-97](), [editor/src/asset/item.rs:347-469]()

### Interaction Behaviour

| Event | Response |
|---|---|
| Left/right mouse down | Sends `AssetItemMessage::Select(true)` to self |
| Double-click | Calls `AssetItem::open()` |
| DragOver another item | Highlights border with `TEXT_BORDER_DROP_BRUSH` style if target is a directory and move is permitted |
| Drop onto directory item | Posts `AssetItemMessage::MoveTo { src_item_path, dest_dir }` |

The `open()` method [editor/src/asset/item.rs:141-185]() dispatches based on file extension:

| Extension | Action |
|---|---|
| `.rgs`, `.ui` | `Message::LoadScene` |
| `.material` | `Message::OpenMaterialEditor` |
| `.tileset` | `Message::OpenTileSetEditor` |
| `.tile_map_brush` | `Message::OpenTileMapBrushEditor` |
| directory | `Message::SetAssetBrowserCurrentDir` |
| other | `open_in_explorer()` |

---

## File System Watching

When the current directory changes, the asset browser registers a `notify::RecommendedWatcher` via `create_file_system_watcher()` [editor/src/asset/mod.rs:205-233](). The watcher monitors for `EventKind::Create`, `Modify`, or `Remove` events. If the affected path has an extension that the `ResourceManager` supports, it sets the `need_refresh: Arc<AtomicBool>` flag.

The `update()` loop [editor/src/asset/mod.rs:935-950]() checks this flag every tick and calls `refresh()` if needed, then resets it.

---

## Preview Generation Pipeline

Generating a preview icon for each asset item is done asynchronously to avoid blocking the UI thread.

**Preview pipeline**

```mermaid
sequenceDiagram
  participant AB as "AssetBrowser::add_asset()"
  participant Sender as "preview_sender: Sender<IconRequest>"
  participant Cache as "AssetPreviewCache"
  participant Gen as "AssetPreviewGenerator (impl)"
  participant UI as "AssetItem widget"

  AB->>Sender: send(IconRequest { widget_handle, resource, force_update:false })
  Cache->>Cache: update() polls Receiver<IconRequest>
  Cache->>Gen: generate_preview(resource, engine)
  Gen-->>Cache: Option<AssetPreviewTexture>
  Cache->>UI: send(AssetItemMessage::Icon { texture, flip_y, color })
```

Sources: [editor/src/asset/mod.rs:442-479](), [editor/src/asset/preview/cache.rs](), [editor/src/asset/preview/mod.rs:134-160]()

### IconRequest

```
pub struct IconRequest {
    pub widget_handle: Handle<UiNode>,
    pub resource: UntypedResource,
    pub force_update: bool,
}
```

`force_update` is set to `true` when a resource is reloaded (`ResourceEvent::Reloaded`) so that cached icons are refreshed. The `update_icon_queue()` method [editor/src/asset/mod.rs:913-933]() listens to the `resource_event_receiver` channel for reload events and re-submits `IconRequest`s for matching visible items.

### AssetPreviewCache

`AssetPreviewCache::new(preview_receiver, 4)` [editor/src/asset/mod.rs:414]() is constructed with a max of 4 simultaneous in-flight preview generations. Its `update()` method is called every frame from `AssetBrowser::update()`.

Sources: [editor/src/asset/preview/cache.rs]()

### AssetPreviewGenerator Trait

Defined in [editor/src/asset/preview/mod.rs:134-160]():

```rust
pub trait AssetPreviewGenerator: Send + Sync + 'static {
    fn generate_scene(...) -> Handle<Node>;
    fn generate_preview(...) -> Option<AssetPreviewTexture>;
    fn simple_icon(...) -> Option<TextureResource>;
}
```

| Method | Purpose |
|---|---|
| `generate_scene` | Creates a temporary `Scene` with geometry for 3D preview; returns `Handle::NONE` if not applicable |
| `generate_preview` | Generates a `TextureResource` icon (2D rendered image or waveform image) |
| `simple_icon` | Fast path — returns an existing texture without rendering |

### AssetPreviewGeneratorsCollection

`AssetPreviewGeneratorsCollection` [editor/src/asset/preview/mod.rs:70-97]() is a `FxHashMap<Uuid, Box<dyn AssetPreviewGenerator>>` keyed by the type UUID of the resource data type.

Built-in generators registered at construction:

| Type UUID source | Generator struct |
|---|---|
| `Texture::type_uuid()` | `TexturePreview` |
| `Model::type_uuid()` | `ModelPreview` |
| `SoundBuffer::type_uuid()` | `SoundPreview` |
| `Shader::type_uuid()` | `ShaderPreview` |
| `Material::type_uuid()` | `MaterialPreview` |
| `HrirSphereResourceData::type_uuid()` | `HrirPreview` |
| `CurveResourceState::type_uuid()` | `CurvePreview` |
| `Font::type_uuid()` | `FontPreview` |
| `UserInterface::type_uuid()` | `UserInterfacePreview` |
| `SurfaceData::type_uuid()` | `SurfaceDataPreview` |

The collection is stored as `pub preview_generators: AssetPreviewGeneratorsCollection` on `AssetBrowser`, so editor plugins can register additional generators via `preview_generators.add(type_uuid, generator)`.

`SoundPreview::generate_preview()` [editor/src/asset/preview/mod.rs:249-316]() is a notable example: it renders the audio waveform to a pixel-by-pixel `image::DynamicImage` using `imageproc`.

---

## Content Refresh and Search

**refresh()** [editor/src/asset/mod.rs:531-626]():
1. Removes all existing `AssetItem` widgets from `content_panel`.
2. Optionally adds a "return" item pointing to the parent directory (if still within the registry folder).
3. Reads directory entries via `std::fs::read_dir`, filtering with `is_path_in_registry()`.
4. Separates entries into folders and resources, sorts each group alphabetically.
5. If the current path is the registry root, also includes built-in resources from `resource_manager.state().built_in_resources`.
6. Calls `add_asset()` for each item, which submits an `IconRequest` for non-folder items.

**Search** [editor/src/asset/mod.rs:770-792]():  
When the search bar is non-empty, the browser bypasses the directory listing and instead queries `ResourceManager`'s registry directly, applying both substring and fuzzy matching (`rust_fuzzy_search::fuzzy_compare` with threshold 0.33) across all registered resource paths.

---

## Asset Selection and InspectorAddon

Clicking an `AssetItem` fires `AssetItemMessage::Select(true)`, which triggers `on_asset_selected()` [editor/src/asset/mod.rs:628-657](). This issues a `ChangeSelectionCommand` replacing the current selection with an `AssetSelection` wrapping the item's path.

On receiving `Message::SelectionChanged` with an `AssetSelection`, the browser:
1. Updates the selected state of all visible `AssetItem` widgets.
2. Lazily creates an `InspectorAddon` the first time an asset is selected. The addon contains:
   - A `PreviewPanel` (250×250) for interactive 3D preview.
   - **Apply** and **Revert** buttons for import options (`.options` sidecar files).

**Apply** saves the current import options to disk and triggers a resource reload. **Revert** replaces the current import options with the loader's default values.

Sources: [editor/src/asset/mod.rs:959-1020](), [editor/src/asset/mod.rs:140-145]()

---

## AssetSelector Dialog

`AssetSelector` [editor/src/asset/selector.rs:233-258]() is a lightweight widget used by property editors in the Inspector when a user needs to pick an asset of a specific type. It is not the full Asset Browser, but rather a filtered list view.

**AssetSelector flow**

```mermaid
flowchart LR
  PE["PropertyEditor\n(e.g. ResourceField)"]
  ASB["AssetSelectorBuilder\n::with_asset_types(Vec<Uuid>)"]
  AS["AssetSelector widget"]
  LV["ListView\n(list_view)"]
  ItemW["Item widgets\n(path + image)"]
  MSG["AssetSelectorMessage\n::Select(UntypedResource)"]
  PE2["PropertyEditor receives\nthe resource"]

  PE --> ASB
  ASB --> AS
  AS --> LV
  LV --> ItemW
  ItemW -->|"user clicks"| MSG
  MSG --> PE2
```

Sources: [editor/src/asset/selector.rs:261-340](), [editor/src/asset/selector.rs:76-80]()

`AssetSelectorBuilder::build()` [editor/src/asset/selector.rs:286-340]() enumerates the resource registry, filtering to paths whose loader's `data_type_uuid()` matches one of the requested `asset_types`. Icons are lazily requested via the same `Sender<IconRequest>` mechanism — each `Item` widget defers its request until it is visible within the scroll container (checked in `Item::update()`).

---

## Drag-and-Drop onto Property Editors

Assets can be dragged from the `content_panel` and dropped onto resource property editor fields (e.g. `ResourceField<T>`, `MaterialFieldEditor`, `TextureEditor`). These editors use an `AssetSelectorMixin<T>` component that handles `WidgetMessage::Drop` and checks whether the dropped `AssetItem`'s path resolves to the expected resource type.

**Drag-and-drop assignment path**

```mermaid
flowchart LR
  AI["AssetItem\n(dragged from content_panel)"]
  RF["ResourceField~T~\n(drop target in Inspector)"]
  ASM["AssetSelectorMixin~T~"]
  CMD["SetPropertyCommand / ResourceFieldMessage"]
  RM["ResourceManager::request"]

  AI -->|"WidgetMessage::Drop"| RF
  RF --> ASM
  ASM -->|"resolves path"| RM
  RM --> CMD
```

Sources: [editor/src/plugins/inspector/editors/resource.rs](), [editor/src/plugins/material/editor.rs:22-26]()

Assets can also be dropped onto `SceneItem` nodes in the World Viewer, handled by `WorldViewerDataProvider::on_asset_dropped()` [editor/src/world/mod.rs:786-789]().

---

## Submodule Map

```mermaid
graph TD
  AM["editor/src/asset/mod.rs\nAssetBrowser"]
  IT["editor/src/asset/item.rs\nAssetItem, AssetItemMessage, AssetItemBuilder"]
  PR["editor/src/asset/preview/mod.rs\nAssetPreviewGenerator, AssetPreviewGeneratorsCollection"]
  CA["editor/src/asset/preview/cache.rs\nAssetPreviewCache, IconRequest"]
  SE["editor/src/asset/selector.rs\nAssetSelector, AssetSelectorMixin, AssetSelectorMessage"]
  ME["editor/src/asset/menu.rs\nAssetItemContextMenu"]
  CR["editor/src/asset/creator.rs\nResourceCreator"]
  DE["editor/src/asset/dependency.rs\nDependencyViewer"]
  SL["editor/src/asset/selection.rs\nAssetSelection"]

  AM --> IT
  AM --> PR
  AM --> CA
  AM --> SE
  AM --> ME
  AM --> CR
  AM --> DE
  AM --> SL
```

Sources: [editor/src/asset/mod.rs:80-87]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/lib.rs
- editor/src/menu/create.rs
- editor/src/menu/edit.rs
- editor/src/menu/file.rs
- editor/src/menu/mod.rs
- editor/src/menu/ui.rs
- editor/src/message.rs
- editor/src/scene/commands/effect.rs
- editor/src/scene/commands/graph.rs
- editor/src/scene/commands/mod.rs
- editor/src/scene/container.rs
- editor/src/scene/controller.rs
- editor/src/scene/dialog.rs
- editor/src/scene/mod.rs
- editor/src/settings/mod.rs
- editor/src/ui_scene/menu.rs
- editor/src/ui_scene/mod.rs
- editor/src/world/menu.rs
- fyrox-ui/src/file_browser/field.rs
- fyrox-ui/src/node/constructor.rs
- fyrox-ui/src/node/container.rs

</details>



The Command System is a core component of the Fyrox Editor that implements the Command pattern to provide undo/redo functionality for all editor operations. This system enables non-destructive editing by allowing users to track, undo, and redo changes made to scenes, UI layouts, and other assets during the development process.

## Overview

The Command System encapsulates each editor action (such as moving objects, changing properties, or deleting nodes) as discrete command objects. These commands are stored in a command stack, which keeps track of the history of operations and enables navigation through that history.

```mermaid
flowchart TB
    subgraph "Editor UI"
        UI["User Interaction"]
    end
    
    subgraph "Command System"
        MessageSender["MessageSender"]
        CommandStack["CommandStack"]
        CommandGroup["CommandGroup"]
        Command["Command"]
        CommandTrait["CommandTrait"]
    end
    
    subgraph "Scene Context"
        GameSceneContext["GameSceneContext"]
        Selection["Selection"]
        Scene["Scene"]
    end
    
    UI --> MessageSender
    MessageSender -->|"do_command()"| Command
    Command -->|"execute()/revert()"| CommandTrait
    CommandStack -->|"manages"| Command
    CommandStack -->|"do_command()/undo()/redo()"| GameSceneContext
    CommandGroup -->|"contains"| Command
    CommandTrait -.->|"operates on"| GameSceneContext
    GameSceneContext -->|"contains"| Selection
    GameSceneContext -->|"contains"| Scene
```

Sources: [editor/src/command/mod.rs](), [editor/src/scene/commands/mod.rs](), [editor/src/message.rs]()

## Core Components

### Command and CommandTrait

At the heart of the system is the `CommandTrait` interface, which defines the behavior all commands must implement:

```mermaid
classDiagram
    class CommandTrait {
        +name(context: &dyn CommandContext) -> String
        +execute(context: &mut dyn CommandContext)
        +revert(context: &mut dyn CommandContext)
        +finalize(context: &mut dyn CommandContext)
    }
    
    class Command {
        -command: Box<dyn CommandTrait>
        +new(command: T) -> Command
    }
    
    Command o-- CommandTrait
```

Sources: [editor/src/command/mod.rs](), [editor/src/lib.rs:65]()

- **CommandTrait**: Interface that all command implementations must follow
- **Command**: Wrapper class that provides type erasure for different command implementations
- **Commands are reversible**: Each command knows how to execute and revert its own operation
- **Context-aware**: Commands operate within a context that provides access to necessary resources

### CommandStack

The `CommandStack` manages the history of executed commands and handles undo/redo operations:

```mermaid
classDiagram
    class CommandStack {
        -commands: Vec<Command>
        -position: usize
        -modified: bool
        -max_commands: usize
        +new(modified: bool, max_commands: usize) -> CommandStack
        +do_command(command: Command, context: &mut dyn CommandContext)
        +undo(context: &mut dyn CommandContext)
        +redo(context: &mut dyn CommandContext)
        +clear(context: &mut dyn CommandContext)
        +is_modified() -> bool
    }
    
    class CommandStackViewer {
        +window: Handle<UiNode>
        +list: Handle<UiNode>
        +undo: Handle<UiNode>
        +redo: Handle<UiNode>
        +new(ctx: &mut BuildContext, sender: MessageSender) -> Self
    }
    
    CommandStackViewer --> CommandStack: visualizes
```

Sources: [editor/src/command/panel.rs](), [editor/src/lib.rs:156]()

### GameSceneContext

The `GameSceneContext` provides access to the resources needed by commands that operate on the game scene:

```mermaid
classDiagram
    class CommandContext {
        <<interface>>
    }
    
    class GameSceneContext {
        +selection: &mut Selection
        +scene: &mut Scene
        +scene_content_root: &mut Handle<Node>
        +clipboard: &mut Clipboard
        +message_sender: MessageSender
        +resource_manager: ResourceManager
        +serialization_context: Arc<SerializationContext>
        +exec(selection, scene, scene_content_root, clipboard, message_sender, resource_manager, serialization_context, func)
    }
    
    CommandContext <|-- GameSceneContext
```

Sources: [editor/src/scene/commands/mod.rs:48-93]()

## Command Flow

The following diagram illustrates how a command flows through the system from user action to execution:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant MessageSender
    participant CommandStack
    participant Command
    participant SceneContext
    
    User->>Editor: Performs action
    Editor->>MessageSender: Creates command and sends Message::DoCommand
    MessageSender->>Editor: Processes Message::DoCommand
    Editor->>CommandStack: do_command(command, context)
    CommandStack->>SceneContext: Provides context
    CommandStack->>Command: execute(context)
    Command->>SceneContext: Modifies scene/selection
    CommandStack->>Editor: Updates command history
    Editor->>User: Updates UI
```

Sources: [editor/src/scene/mod.rs:739-793](), [editor/src/message.rs:125-135]()

## Common Command Types

The Fyrox Editor implements numerous command types for different operations:

### Scene Graph Commands

Commands for manipulating the scene graph hierarchy:

```mermaid
classDiagram
    class CommandTrait {
        <<interface>>
    }
    
    class MoveNodeCommand {
        +node: Handle<Node>
        +old_position: Vector3<f32>
        +new_position: Vector3<f32>
    }
    
    class RotateNodeCommand {
        +node: Handle<Node>
        +old_rotation: UnitQuaternion<f32>
        +new_rotation: UnitQuaternion<f32>
    }
    
    class ScaleNodeCommand {
        +node: Handle<Node>
        +old_scale: Vector3<f32>
        +new_scale: Vector3<f32>
    }
    
    class AddNodeCommand {
        +ticket: Option<Ticket<Node>>
        +handle: Handle<Node>
        +node: Option<Node>
        +parent: Handle<Node>
    }
    
    class DeleteSubGraphCommand {
        +sub_graph_root: Handle<Node>
        +sub_graph: Option<SubGraph>
        +parent: Handle<Node>
    }
    
    class LinkNodesCommand {
        +child: Handle<Node>
        +parent: Handle<Node>
    }
    
    CommandTrait <|-- MoveNodeCommand
    CommandTrait <|-- RotateNodeCommand
    CommandTrait <|-- ScaleNodeCommand
    CommandTrait <|-- AddNodeCommand
    CommandTrait <|-- DeleteSubGraphCommand
    CommandTrait <|-- LinkNodesCommand
```

Sources: [editor/src/scene/commands/graph.rs]()

### Selection Commands

Commands for changing the current selection in the editor:

```mermaid
classDiagram
    class CommandTrait {
        <<interface>>
    }
    
    class ChangeSelectionCommand {
        +new_selection: Selection
    }
    
    CommandTrait <|-- ChangeSelectionCommand
```

Sources: [editor/src/scene/commands/mod.rs:150-187]()

### Clipboard Commands

Commands for cut, copy, and paste operations:

```mermaid
classDiagram
    class CommandTrait {
        <<interface>>
    }
    
    class PasteCommand {
        +parent: Handle<Node>
        +state: PasteCommandState
    }
    
    CommandTrait <|-- PasteCommand
```

Sources: [editor/src/scene/commands/mod.rs:189-301]()

## Command Groups

For complex operations that involve multiple steps, the Command System provides a `CommandGroup` that acts as a single command but contains multiple sub-commands:

```mermaid
classDiagram
    class CommandTrait {
        <<interface>>
    }
    
    class CommandGroup {
        -commands: Vec<Command>
        +from(commands: Vec<Command>) -> Self
        +push(command: Command)
    }
    
    class Command {
        -command: Box<dyn CommandTrait>
    }
    
    CommandTrait <|-- CommandGroup
    CommandGroup o-- Command
```

Sources: [editor/src/scene/commands/mod.rs:126-148](), [editor/src/lib.rs:65]()

## Integration with Editor

The Command System is tightly integrated with the editor's UI and messaging system:

### MessageSender

The `MessageSender` provides a convenient method for executing commands:

```
sender.do_command(MyCommand::new())
```

This method wraps the command in a `Message::DoCommand` and sends it to the editor for processing.

Sources: [editor/src/message.rs:125-135]()

### Keyboard Shortcuts

The editor maps common keyboard shortcuts to undo/redo operations:

- **Ctrl+Z**: Undo the last command
- **Ctrl+Y** or **Ctrl+Shift+Z**: Redo the previously undone command

Sources: [editor/src/menu/edit.rs]()

### Command Stack Viewer

The editor provides a UI panel called the Command Stack Viewer that displays the history of commands and allows users to:

- View the list of executed commands
- Undo multiple commands by clicking on an earlier command
- Redo multiple commands by clicking on a later command

Sources: [editor/src/command/panel.rs]()

## Implementing Custom Commands

To create a custom command, you need to implement the `CommandTrait` for your command type:

1. **Define your command struct** to store any state needed for execution and reversion
2. **Implement the CommandTrait** with required methods
3. **Use it with MessageSender.do_command()**

Here's a typical pattern for implementing a command:

```rust
pub struct MyCommand {
    // Store state needed for execution and reversion
    old_value: T,
    new_value: T,
}

impl MyCommand {
    pub fn new(old_value: T, new_value: T) -> Self {
        Self { old_value, new_value }
    }
}

impl CommandTrait for MyCommand {
    fn name(&mut self, _context: &dyn CommandContext) -> String {
        "My Command".to_string()
    }

    fn execute(&mut self, context: &mut dyn CommandContext) {
        // Implement the forward operation
        // Store the old state if needed
    }

    fn revert(&mut self, context: &mut dyn CommandContext) {
        // Implement the reverse operation
        // Restore the old state
    }
}
```

Sources: [editor/src/scene/commands/graph.rs:41-85]()

## Real-World Examples

### MoveNodeCommand

This command moves a node to a new position in 3D space:

```rust
pub struct MoveNodeCommand {
    node: Handle<Node>,
    old_position: Vector3<f32>,
    new_position: Vector3<f32>,
}
```

- **execute**: Sets the node position to new_position
- **revert**: Sets the node position back to old_position

Sources: [editor/src/scene/commands/graph.rs:41-85]()

### ChangeSelectionCommand

This command changes the current selection in the editor:

```rust
pub struct ChangeSelectionCommand {
    new_selection: Selection,
}
```

- **execute**: Swaps the current selection with new_selection
- **revert**: Swaps back, restoring the previous selection

Sources: [editor/src/scene/commands/mod.rs:150-187]()

## Best Practices

1. **Store Minimal State**: Only store what's needed to execute and revert the command
2. **Use Command Groups** for complex operations that should be undone/redone as a single unit
3. **Make Commands Reversible**: Ensure that execute() and revert() properly restore the state
4. **Use Descriptive Names**: Provide clear names for commands to make the command history understandable

## Summary

The Command System is a fundamental part of the Fyrox Editor that:

- Provides undo/redo functionality for all editor operations
- Encapsulates operations as discrete, reversible commands
- Maintains a history of executed commands
- Allows navigation through the editing history
- Integrates with the editor's UI and messaging system

By understanding and leveraging the Command System, developers can create robust editor extensions that integrate seamlessly with Fyrox's non-destructive editing workflow.

Sources: [editor/src/command/mod.rs](), [editor/src/scene/commands/mod.rs](), [editor/src/lib.rs:65-66]()

---

# Page: Animation Editor

# Animation Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/asset/mod.rs
- editor/src/command/panel.rs
- editor/src/plugins/absm/mod.rs
- editor/src/plugins/absm/toolbar.rs
- editor/src/plugins/animation/mod.rs
- editor/src/plugins/animation/toolbar.rs
- editor/src/plugins/animation/track.rs
- editor/src/plugins/inspector/editors/handle.rs
- editor/src/plugins/material/mod.rs
- editor/src/plugins/stats.rs
- editor/src/preview.rs
- editor/src/scene/property.rs
- editor/src/scene/selector.rs
- editor/src/scene_viewer/mod.rs
- editor/src/utils/mod.rs
- editor/src/world/mod.rs
- fyrox-ui/src/log.rs

</details>



The Animation Editor in Fyrox Engine provides tools for creating and modifying animations for game objects. This editor allows you to visually edit animation curves, keyframes, and properties, enabling smooth and precise control over how objects animate in your game. 

For information about creating state machines that control animation blending and transitions, see the Animation Blending State Machine Editor [AbsmEditor](#2.6.1).

## Overview and Architecture

The Animation Editor is integrated into the Fyrox Editor as a plugin. It provides a visual interface for editing animation data and is accessible through the editor UI. The Animation Editor works alongside other editor components like the scene viewer, inspector, and command system to provide a comprehensive animation editing experience.

```mermaid
graph TD
    subgraph "Fyrox Editor"
        Editor["Editor Core"]
        SceneViewer["Scene Viewer"]
        Inspector["Inspector"]
        CommandStack["Command Stack"]
        
        subgraph "Animation System"
            AnimationEditor["Animation Editor Plugin"]
            CurveEditor["Curve Editor"]
            KeyframeEditor["Keyframe Editor"]
            AnimationTimeline["Animation Timeline"]
        end
        
        Editor --> SceneViewer
        Editor --> Inspector
        Editor --> CommandStack
        Editor --> AnimationEditor
        
        AnimationEditor --> CurveEditor
        AnimationEditor --> KeyframeEditor
        AnimationEditor --> AnimationTimeline
    end
    
    subgraph "Engine"
        Scene["Scene Graph"]
        AnimationPlayer["Animation Player"]
        AnimationContainer["Animation Container"]
        
        Scene --> AnimationPlayer
        AnimationPlayer --> AnimationContainer
    end
    
    AnimationEditor <--> AnimationContainer
    CommandStack <--> AnimationEditor
```

Sources: [editor/src/lib.rs:143-144](), [editor/src/message.rs:65]()

## Animation Data Model

Animations in Fyrox are represented as collections of curves that control how properties change over time. Each curve consists of keyframes with specific values at certain points in time, with different interpolation methods determining how values transition between keyframes.

```mermaid
classDiagram
    class AnimationContainer {
        +animations: Vec<Animation>
        +get(handle): Animation
        +add(animation): Handle
    }
    
    class Animation {
        +name: String
        +duration: f32
        +curves: Vec<Curve>
        +loop_mode: LoopMode
        +add_curve(curve): Handle
    }
    
    class Curve {
        +keys: Vec<Key>
        +path: String
        +add_key(time, value, kind): Handle
        +evaluate(time): f32
    }
    
    class Key {
        +position: Vector2~f32~
        +kind: CurveKeyKind
    }
    
    class CurveKeyKind {
        <<enumeration>>
        Constant
        Linear
        Cubic~left_tangent,right_tangent~
    }
    
    AnimationContainer "1" *-- "many" Animation
    Animation "1" *-- "many" Curve
    Curve "1" *-- "many" Key
    Key "1" *-- "1" CurveKeyKind
```

Sources: [fyrox-ui/src/curve/mod.rs:68-109]()

## User Interface

The Animation Editor provides a comprehensive interface for editing animations, with key components including:

1. **Animation List** - Shows all animations in the selected object
2. **Timeline** - Visualizes the animation duration and current playback position
3. **Curve Editor** - Allows editing of animation curves with various interpolation methods
4. **Property List** - Shows properties that can be animated
5. **Playback Controls** - For previewing animations

### Curve Editor

The Curve Editor is a central component that allows visual editing of animation curves. It supports multiple editing operations such as adding, moving, and deleting keyframes, as well as changing interpolation methods between keyframes.

```mermaid
graph TD
    subgraph "Curve Editor UI"
        CurveView["Curve Visualization"]
        Toolbar["Toolbar"]
        PropertyList["Property List"]
        Timeline["Timeline"]
    end
    
    subgraph "Curve Operations"
        AddKey["Add Keyframe"]
        MoveKey["Move Keyframe"]
        DeleteKey["Delete Keyframe"]
        ChangeInterpolation["Change Interpolation"]
        ZoomPan["Zoom/Pan View"]
    end
    
    CurveView --> AddKey
    CurveView --> MoveKey
    CurveView --> DeleteKey
    Toolbar --> ChangeInterpolation
    Toolbar --> ZoomPan
    PropertyList --> CurveView
    Timeline --> CurveView
```

Sources: [fyrox-ui/src/curve/mod.rs:424-463](), [fyrox-ui/src/curve/mod.rs:557-772]()

The Curve Editor supports different interpolation methods between keyframes:

| Method | Description |
|--------|-------------|
| Constant | Value remains the same until the next keyframe |
| Linear | Value changes linearly between keyframes |
| Cubic | Value follows a cubic Bézier curve with adjustable tangents |

Sources: [fyrox-ui/src/curve/mod.rs:71-89]()

## Opening and Using the Animation Editor

The Animation Editor can be accessed through the editor interface. It typically operates on selected objects that contain animations.

### Basic Workflow

1. **Select an object** with animation capabilities in the scene
2. **Open the Animation Editor** from the main menu or context menu
3. **Create or edit animations** by adding and manipulating keyframes
4. **Preview the animation** using the playback controls
5. **Save your changes** which will be applied to the selected object

```mermaid
sequenceDiagram
    actor User
    participant Editor as Editor
    participant AnimEditor as Animation Editor
    participant CurveEditor as Curve Editor
    participant Scene as Scene Object
    
    User->>Editor: Select object
    User->>Editor: Open Animation Editor
    Editor->>AnimEditor: Initialize with selected object
    AnimEditor->>Scene: Fetch animation data
    Scene-->>AnimEditor: Return animation data
    AnimEditor->>CurveEditor: Display animation curves
    
    loop Editing Process
        User->>AnimEditor: Select property to animate
        User->>CurveEditor: Add/Edit keyframe
        CurveEditor->>AnimEditor: Update curve data
        User->>AnimEditor: Preview animation
        AnimEditor->>Scene: Apply animation (preview)
    end
    
    User->>AnimEditor: Save changes
    AnimEditor->>Scene: Update animation data
```

Sources: [editor/src/message.rs:65](), [editor/src/menu/file.rs:110-152]()

## Animation Editing Operations

The Animation Editor supports several operations for creating and modifying animations:

### Adding Keyframes

You can add keyframes to an animation curve by:
- Clicking on the curve at the desired time position
- Using the "Add Key" command from the context menu
- Setting property values at specific time points

### Selecting and Editing Keyframes

Keyframes can be selected individually or in groups:
- Click on a keyframe to select it
- Drag a selection box to select multiple keyframes
- Use Ctrl+Click to add to selection or deselect individual keyframes

### Modifying Curves

Curves can be modified in several ways:
- Dragging keyframes to change their time and value
- Changing the interpolation method between keyframes
- Adjusting tangent handles for cubic interpolation
- Copying and pasting keyframe selections

Sources: [fyrox-ui/src/curve/mod.rs:494-535]()

## Integration with Command System

The Animation Editor integrates with the editor's command system, allowing all editing operations to be undone and redone. This ensures a non-destructive workflow when creating and modifying animations.

```mermaid
sequenceDiagram
    participant User
    participant AnimEditor as Animation Editor
    participant Commands as Command System
    participant AnimData as Animation Data
    
    User->>AnimEditor: Modify animation
    AnimEditor->>Commands: Create command
    Commands->>AnimData: Execute command
    AnimData-->>AnimEditor: Update display
    
    User->>AnimEditor: Undo
    AnimEditor->>Commands: Request undo
    Commands->>AnimData: Revert changes
    AnimData-->>AnimEditor: Update display
    
    User->>AnimEditor: Redo
    AnimEditor->>Commands: Request redo
    Commands->>AnimData: Reapply changes
    AnimData-->>AnimEditor: Update display
```

Sources: [editor/src/command/mod.rs](), [editor/src/plugins/animation/command/fetch_animations_container.rs]()

## Advanced Features

### Animation Curve Transformations

The Animation Editor allows for advanced transformations of animation curves:
- Scaling keyframe values
- Shifting keyframes in time
- Mirroring keyframe positions
- Smoothing curves using different algorithms

### Curve Visualization Options

To help with editing complex animations, the Curve Editor provides various visualization options:
- Different colors for different property curves
- Highlighting of selected keyframes
- Grid with adjustable snap settings
- Zoom and pan controls

Sources: [fyrox-ui/src/curve/mod.rs:112-117](), [fyrox-ui/src/curve/mod.rs:452-455]()

## Summary

The Animation Editor in Fyrox Engine provides a powerful yet intuitive interface for creating and modifying animations. By leveraging visual curve editing, keyframe manipulation, and integration with the command system, it enables developers to create sophisticated animations for their games with precise control over timing and interpolation.

The editor's non-destructive workflow and comprehensive feature set make it suitable for both simple animations and complex character movements or environmental effects, providing flexibility while maintaining ease of use.

Sources: [editor/src/lib.rs:143-144](), [editor/src/message.rs:65](), [fyrox-ui/src/curve/mod.rs]()

---

# Page: TileMap Editor

# TileMap Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/tilemap/commands.rs
- editor/src/plugins/tilemap/handle_editor.rs
- editor/src/plugins/tilemap/handle_field.rs
- editor/src/plugins/tilemap/mod.rs
- editor/src/plugins/tilemap/palette.rs
- editor/src/plugins/tilemap/panel.rs
- editor/src/plugins/tilemap/panel_preview.rs
- editor/src/plugins/tilemap/tile_bounds_editor.rs
- editor/src/plugins/tilemap/tile_editor.rs
- editor/src/plugins/tilemap/tile_inspector.rs
- editor/src/plugins/tilemap/tileset.rs
- fyrox-impl/src/scene/tilemap/brush.rs
- fyrox-impl/src/scene/tilemap/mod.rs
- fyrox-impl/src/scene/tilemap/tileset.rs

</details>



The TileMap Editor is a specialized component of the Fyrox Engine that enables developers to create and edit tile maps for 2D games. Tile maps are 2D "images" composed of small blocks called tiles, arranged in a grid pattern to build game worlds efficiently. This editor provides a comprehensive set of tools for managing tile maps, tile sets, and brushes, allowing for rapid level design and iteration.

For information about the underlying TileMap system implementation, see [TileMap System](#6.3).

## Overview of the TileMap System

The TileMap system in Fyrox Engine revolves around three core concepts:

```mermaid
graph TD
    subgraph "TileMap System Components"
        TMap["TileMap"] --> TMTiles["Tile Grid"]
        TMap --> |references| TSet["TileSet"]
        TMap --> |uses| Brush["TileMapBrush"]
        
        TSet --> Pages["Tile Pages"]
        Pages --> Tiles["Tile Definitions"]
        
        Brush --> BrushPages["Brush Pages"]
        BrushPages --> |references| Tiles
        
        TMTiles --> |contains| TMPositions["Tile Positions"]
        TMPositions --> |reference| Tiles
        
        Tiles --> TMaterial["Material & Bounds"]
        Tiles --> TColliders["Colliders"]
        Tiles --> TProperties["Properties"]
    end
```

1. **TileMap** - The actual 2D grid component placed in a game scene that contains references to tiles
2. **TileSet** - A collection of tile definitions, organized into pages, that define how tiles look and behave
3. **TileMapBrush** - A collection of tiles arranged in specific patterns for efficient drawing operations

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:21-35](), [fyrox-impl/src/scene/tilemap/tileset.rs:21-29](), [fyrox-impl/src/scene/tilemap/brush.rs:21-25]()

## TileMap Editor Architecture

`TileMapEditorPlugin` implements the `EditorPlugin` trait and is the root of the tile editing subsystem. It coordinates three major components — `TileSetEditor`, `TileMapPanel`, and `TileMapInteractionMode` — through a single shared `TileDrawStateRef` object.

**Component ownership and shared-state diagram**

```mermaid
classDiagram
    class TileMapEditorPlugin["TileMapEditorPlugin (EditorPlugin)"] {
        +state: TileDrawStateRef
        +brush_macro_list: BrushMacroListRef
        +tile_set_editor: Option~TileSetEditor~
        +panel: Option~TileMapPanel~
        +tile_map: Handle~Node~
    }
    class TileDrawStateRef {
        +lock() TileDrawStateGuard
        +lock_mut(reason) TileDrawStateGuardMut
        +check_dirty() bool
    }
    class TileDrawState {
        +tile_set: Option~TileSetResource~
        +stamp: Stamp
        +drawing_mode: DrawingMode
        +active_editor: Option~TileEditorRef~
        +visible_colliders: FxHashSet~Uuid~
        +random_mode: bool
        +selection: TileDrawSelection
        +dirty: bool
    }
    class TileMapPanel {
        +state: TileDrawStateRef
        +tile_book: TileBook
        +window: Handle~Window~
        +preview: Handle~PanelPreview~
        +pages: Handle~PaletteWidget~
        +palette: Handle~PaletteWidget~
    }
    class TileSetEditor {
        +window: Handle~Window~
        +state: TileDrawStateRef
        +tile_book: TileBook
        +pages_palette: Handle~PaletteWidget~
        +tiles_palette: Handle~PaletteWidget~
        +tile_inspector: TileInspector
        +properties_tab: PropertiesTab
        +colliders_tab: CollidersTab
        +macros_tab: MacroTab
    }
    class PaletteWidget["PaletteWidget (Control)"] {
        +content: TileBook
        +page: Option~Vector2~i32~~
        +update: TransTilesUpdate
        +tile_set_update: TileSetUpdate
        +kind: TilePaletteStage
        +editable: bool
        +state: TileDrawStateRef
    }
    class DrawingMode {
        <<enumeration>>
        Draw
        Erase
        FloodFill
        Pick
        RectFill
        NineSlice
        Line
        Editor
    }
    TileMapEditorPlugin o-- TileDrawStateRef : owns (cloned to all)
    TileDrawStateRef --> TileDrawState : Arc~Mutex~
    TileMapEditorPlugin o-- TileSetEditor : optional
    TileMapEditorPlugin o-- TileMapPanel : optional
    TileMapPanel o-- PaletteWidget : pages + palette
    TileSetEditor o-- PaletteWidget : pages_palette + tiles_palette
    TileDrawState --> DrawingMode : drawing_mode
```

Sources: [editor/src/plugins/tilemap/mod.rs:342-416](), [editor/src/plugins/tilemap/panel.rs:110-160](), [editor/src/plugins/tilemap/tileset.rs:74-126](), [editor/src/plugins/tilemap/palette.rs:168-262]()

## TileBook: Abstract Tile Source

`TileBook` is an enum that abstracts over the two possible sources of tile data that a palette or panel might display. It is passed into `PaletteWidget` and `TileMapPanel` to control what tiles are shown.

```mermaid
graph TD
    TileBook["TileBook (enum)"] --> Empty["Empty"]
    TileBook --> TileSet["TileSet(TileSetResource)"]
    TileBook --> Brush["Brush(TileMapBrushResource)"]
    TileSet --> |"get_tile_set()"| TileSetResource["TileSetResource"]
    Brush --> |"get_tile_set()"| TileSetResource
    Brush --> |"references"| TileSetResource
```

| Variant | Description |
|---|---|
| `TileBook::Empty` | No resource; palette shows nothing |
| `TileBook::TileSet(TileSetResource)` | Tiles come directly from a tile set |
| `TileBook::Brush(TileMapBrushResource)` | Tiles come from a brush; the brush itself references a `TileSetResource` for tile data |

`TileBook` provides methods used throughout the editor: `get_tile_handle`, `get_stamp_element`, `get_tile_render_data`, `page_type`, `needs_save`, and `save`. The brush variant delegates most lookups to its tile set.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:521-615]()

## TileDrawState: Shared Coordination Object

`TileDrawState` is the single mutable state object shared across the plugin, all `PaletteWidget` instances, `TileMapPanel`, `TileSetEditor`, and `TileMapInteractionMode`. It is wrapped in `TileDrawStateRef` (`Arc<Mutex<TileDrawState>>`), cloned into each component at construction time.

Access is guarded by two types:
- `TileDrawStateGuard<'a>` — immutable access; does not set `dirty`.
- `TileDrawStateGuardMut<'a>` — mutable access; sets `dirty = true` automatically on creation.

Each frame, `TileMapEditorPlugin::on_update` calls `state.check_dirty()`. If `true`, it calls `sync_to_state` on `TileSetEditor`, `TileMapPanel`, and `TileMapInteractionMode` to propagate the change to their UI widgets.

```mermaid
sequenceDiagram
    participant User
    participant PaletteWidget
    participant TileDrawStateRef
    participant TileMapEditorPlugin
    participant TileSetEditor
    participant TileMapPanel
    participant TileMapInteractionMode
    User->>PaletteWidget: "clicks tile"
    PaletteWidget->>TileDrawStateRef: "lock_mut(reason)"
    TileDrawStateRef->>TileDrawStateRef: "dirty = true"
    TileMapEditorPlugin->>TileDrawStateRef: "check_dirty() -> true"
    TileMapEditorPlugin->>TileSetEditor: "sync_to_state(ui)"
    TileMapEditorPlugin->>TileMapPanel: "sync_to_state(ui)"
    TileMapEditorPlugin->>TileMapInteractionMode: "sync_to_state()"
```

Sources: [editor/src/plugins/tilemap/mod.rs:365-478](), [editor/src/plugins/tilemap/mod.rs:794-815]()

## User Interface Components

### DrawingMode Enum

The `DrawingMode` enum controls the editing behaviour when the user interacts with a `PaletteWidget` or the scene viewport.

| Variant | Behaviour |
|---|---|
| `Draw` | Stamps the current selection wherever the user clicks or drags |
| `Erase` | Removes tiles in the shape of the current selection, or a single cell if nothing is selected |
| `FloodFill` | Flood-fills a region of identical tiles; behaves like `Draw` on tile sets and brushes |
| `Pick` | Drag-selects a rectangle of tiles to form a new stamp; hold Shift to extend the selection |
| `RectFill` | Drag to fill a rectangular area with the current stamp |
| `NineSlice` | Drag to fill a rect using the stamp's nine-slice subdivisions for corners, edges, and center |
| `Line` | Drag to draw a straight line of tiles |
| `Editor` | Active `TileEditor` applies its value to tiles when the user clicks them in the tile set editor |

The panel also provides stamp transform buttons: rotate left/right, flip X/Y, and a random-mode toggle. All mode changes write through `TileDrawStateRef::lock_mut`.

Sources: [editor/src/plugins/tilemap/mod.rs:284-309](), [editor/src/plugins/tilemap/panel.rs:579-640]()

### TileMapPanel

`TileMapPanel` (in `editor/src/plugins/tilemap/panel.rs`) is the floating control window that opens when the user activates the tile map interaction mode on a selected `TileMap` node. It exposes the drawing tools and the tile palette used for placing tiles into the scene.

**TileMapPanel widget tree**

```mermaid
graph TD
    TileMapPanel["TileMapPanel (window)"] --> toolbar["toolbar (StackPanel)"]
    TileMapPanel --> header["header (Grid)"]
    TileMapPanel --> pages_frame["pages_frame (Border)"]
    TileMapPanel --> palette_frame["palette_frame (Border)"]
    toolbar --> resource_selector["resource_selector: brush/tile-set toggle"]
    toolbar --> drawing_modes_panel["drawing_modes_panel: Draw/Erase/Fill/Pick/Rect/9-Slice/Line"]
    toolbar --> modifiers_panel["modifiers_panel: Left/Right/FlipX/FlipY/Random"]
    header --> preview_frame["preview_frame (PanelPreview)"]
    pages_frame --> pages["pages: PaletteWidget (TilePaletteStage::Pages)"]
    palette_frame --> palette["palette: PaletteWidget (TilePaletteStage::Tiles)"]
```

`TileMapPanel::set_resource` switches the panel's `TileBook` and sends `PaletteMessage::SetPage` to both palette widgets. The "Brush" and "Tile Set" buttons call `switch_to_brush` and `switch_to_tile_set` respectively.

Sources: [editor/src/plugins/tilemap/panel.rs:107-160](), [editor/src/plugins/tilemap/panel.rs:162-414](), [editor/src/plugins/tilemap/panel.rs:460-536]()

### TileSetEditor

`TileSetEditor` (in `editor/src/plugins/tilemap/tileset.rs`) is an 800×600 window that opens when a `TileSet` or `TileMapBrush` asset is double-clicked. It operates on a `TileBook` value and switches its UI for tile-set vs. brush mode.

**TileSetEditor tab layout**

```mermaid
graph TD
    TileSetEditor["TileSetEditor (Window)"] --> tab_control["tab_control (TabControl)"]
    tab_control --> tiles_tab["Tiles tab (tile_tab)"]
    tab_control --> properties_tab["Properties tab (PropertiesTab) — tile set only"]
    tab_control --> collision_tab["Collision tab (CollidersTab) — tile set only"]
    tab_control --> macros_tab["Macros tab (MacroTab) — brush only"]
    tiles_tab --> tile_panel["tile_panel (Grid)"]
    tiles_tab --> side_panel["side_panel: header + TileInspector (scroll)"]
    tile_panel --> pages_palette["pages_palette: PaletteWidget (Pages stage)"]
    tile_panel --> tiles_palette["tiles_palette: PaletteWidget (Tiles stage)"]
    side_panel --> tile_inspector["tile_inspector: TileInspector"]
```

When switching between tile set and brush, `send_tabs_visible` shows/hides the Properties and Collision tabs (tile-set only) and the Macros tab (brush only). `set_tile_resource` saves the old resource before switching.

Sources: [editor/src/plugins/tilemap/tileset.rs:74-126](), [editor/src/plugins/tilemap/tileset.rs:203-487](), [editor/src/plugins/tilemap/tileset.rs:549-557]()

## Working with Tile Sets

`TileSet` (resource type, `fyrox-impl/src/scene/tilemap/tileset.rs`) is a collection of `TileSetPage` entries keyed by `Vector2<i32>` coordinates. Each page has a `TileSetPageSource` that determines its type:

| `PageType` | `TileSetPageSource` variant | Description |
|---|---|---|
| `Atlas` | `TileSetPageSource::Atlas` | Single shared material; UV calculated from grid position |
| `Freeform` | `TileSetPageSource::Freeform` | Each tile has an independent `TileMaterialBounds` |
| `Transform` | `TileSetPageSource::Transform` | Stores transformed (rotated/flipped) references to other pages |
| `Animation` | `TileSetPageSource::Animation` | Sequence of tile handles that cycle for animation |

Each `TileDefinition` in an atlas or freeform page stores `TileMaterialBounds` (material + `TileBounds` pixel corners) and `TileData` (colliders map, color, and properties map). A `TileDefinitionHandle` encodes the page coordinates and tile coordinates as a single compact value.

The `TileSet` resource also holds:
- `properties: Vec<TileSetPropertyLayer>` — named data layers (e.g. terrain type)
- `colliders: Vec<TileSetColliderLayer>` — named collision shape layers

Sources: [fyrox-impl/src/scene/tilemap/tileset.rs:105-205](), [fyrox-impl/src/scene/tilemap/tileset.rs:289-337]()

## Working with Brushes

`TileMapBrush` (`fyrox-impl/src/scene/tilemap/brush.rs`) is a separate resource from `TileSet`. Its pages (`TileMapBrushPage`) store `TileDefinitionHandle` references into an associated `TileSetResource`. A brush page can be freely reorganized without affecting tile data, making it convenient as a painting palette.

`TileMapBrush` also holds a `BrushMacroInstanceList` — a list of `BrushMacroData` entries, each with a `macro_id: Uuid` and an optional `UntypedResource` for settings. Macros allow automated tile pattern generation (e.g. auto-tiling, wave-function collapse).

`MacroCellSetList` (in `editor/src/plugins/tilemap/mod.rs`) mirrors which brush cells are owned by each macro instance, pre-computed for fast rendering in `PaletteWidget`.

Sources: [fyrox-impl/src/scene/tilemap/brush.rs:98-262](), [editor/src/plugins/tilemap/mod.rs:178-239]()

## PaletteWidget

`PaletteWidget` (in `editor/src/plugins/tilemap/palette.rs`) is the custom `Control` implementation that renders an infinite scrollable tile grid. It handles all mouse interactions for selection, dragging, and drawing.

**PaletteWidget mouse state machine**

```mermaid
stateDiagram-v2
    [*] --> "MouseMode::None"
    "MouseMode::None" --> "MouseMode::Panning" : "middle button down"
    "MouseMode::None" --> "MouseMode::Dragging" : "left down + selected tile under cursor"
    "MouseMode::None" --> "MouseMode::Drawing" : "left button down (other)"
    "MouseMode::Panning" --> "MouseMode::None" : "button released"
    "MouseMode::Dragging" --> "MouseMode::None" : "button released (commits move command)"
    "MouseMode::Drawing" --> "MouseMode::None" : "button released (commits draw command)"
```

`PaletteWidget` holds two pending update buffers:
- `update: TransTilesUpdate` — tile position changes (place, erase, move)
- `tile_set_update: TileSetUpdate` — tile property changes when in `DrawingMode::Editor`

On mouse release, one of these is dispatched as a command group through `MessageSender`.

The widget also renders:
- The background atlas material tinted by `material_color`
- Collider shapes from `colliders: Vec<ColliderHighlight>`
- Highlight colors from the active `TileEditor` via the `highlight` map (`FxHashMap<Subposition, Color>`)
- Macro cell outlines from `MacroCellSetListRef`

`PaletteMessage` is the widget's message type, with variants: `SetPage`, `Center`, `SelectAll`, `SelectOne`, `Delete`, `MaterialColor`, `SyncToState`, `BeginMotion`.

Sources: [editor/src/plugins/tilemap/palette.rs:80-107](), [editor/src/plugins/tilemap/palette.rs:109-262]()

### Selection

`TileDrawSelection` in `TileDrawState` holds the current selection:
- `source: SelectionSource` — either `None`, `Widget(Handle<UiNode>)`, or `Node(Handle<Node>)`
- `page: Vector2<i32>` — the page the selection belongs to
- `positions: FxHashSet<Vector2<i32>>` — selected cell coordinates

When a user picks tiles in the viewport (`SelectionSource::Node`), the selection originates from the `TileMap` scene node. When tiles are selected in a palette widget, it originates from `SelectionSource::Widget`.

Sources: [editor/src/plugins/tilemap/mod.rs:482-600]()

## TileEditor Trait and TileInspector

`TileEditor` (in `editor/src/plugins/tilemap/tile_editor.rs`) is a `Send` trait that each side-panel field in the `TileSetEditor` implements. It allows a field to participate in the `DrawingMode::Editor` workflow, where the user paints a property value onto tiles by clicking them.

| Method | Purpose |
|---|---|
| `handle()` | Handle of the root UI widget |
| `draw_button()` | Handle of the button that activates this editor for painting |
| `slice_mode()` | Returns `true` if the editor targets one of nine sub-areas within a tile (for nine-slice properties) |
| `highlight(highlight, page, tile_book, update)` | Populates a `FxHashMap<Subposition, Color>` for visual feedback in `PaletteWidget` |
| `sync_to_model(state, ui)` | Refreshes the widget after the tile set data changes |
| `sync_to_state(state, ui)` | Refreshes the widget after the editor `TileDrawState` changes |
| `draw_tile(handle, subposition, state, update, tile_book)` | Called per tile when the user paints in `Editor` mode; writes to `TileSetUpdate` |
| `handle_ui_message(state, message, ui, tile_book, sender)` | Handles widget messages from the editor's own widgets |

Built-in implementations include `TileMaterialEditor` (material + `TileBounds`), `TileColorEditor` (per-tile color), and `TilePropertyEditor` (for `TileSetPropertyLayer` values).

`TileInspector` (in `editor/src/plugins/tilemap/tile_inspector.rs`) owns a `Vec<Box<dyn TileEditor>>` and forwards `sync_to_model`, `sync_to_state`, and `handle_ui_message` calls to each editor in the list.

When the user clicks a field's draw button, the active editor is stored in `TileDrawState::active_editor: Option<TileEditorRef>` and `drawing_mode` is switched to `DrawingMode::Editor`.

Sources: [editor/src/plugins/tilemap/tile_editor.rs:50-109](), [editor/src/plugins/tilemap/tile_inspector.rs:77-116]()

### Properties and Colliders

Tile sets can define property layers (`TileSetPropertyLayer`) and collider layers (`TileSetColliderLayer`). The `PropertiesTab` and `CollidersTab` in `TileSetEditor` let users add, rename, and reorder these layers. The per-tile values are edited through `TileEditor` implementations in the `TileInspector`.

Sources: [editor/src/plugins/tilemap/properties_tab.rs](), [editor/src/plugins/tilemap/colliders_tab.rs]()

## Command System and Undo/Redo

All tile editing operations produce commands that go through the editor's standard `CommandTrait` / `CommandGroup` undo/redo system (see page 2.5). Commands are dispatched via `MessageSender::do_command`.

**Commands defined in `editor/src/plugins/tilemap/commands.rs`**

| Command struct | Target resource | Operation |
|---|---|---|
| `SetTileMapTilesCommand` | `TileMap` (scene node) | Swap tile positions in the tile map grid |
| `SetTileSetTileCommand` | `TileSetResource` | Swap a single tile definition |
| `SetTileSetPageCommand` | `TileSetResource` | Insert or remove a page |
| `ModifyPageIconCommand` | `TileSetResource` | Change a page's icon handle |
| `SetBrushTilesCommand` | `TileMapBrushResource` | Swap tile handles in a brush page |
| `ModifyBrushTileSetCommand` | `TileMapBrushResource` | Change the brush's associated tile set |
| `SetColliderLayerNameCommand` | `TileSetResource` | Rename a collider layer |
| `SetColliderLayerColorCommand` | `TileSetResource` | Change a collider layer's color |
| `SetPropertyLayerNameCommand` | `TileSetResource` | Rename a property layer |
| `SetPropertyValueCommand` | `TileSetResource` | Change a named property value |
| `AddPropertyValueCommand` | `TileSetResource` | Add a new named property value |
| `RemovePropertyValueCommand` | `TileSetResource` | Remove a named property value |

All resource-modifying commands call `change_flag.set()` on the resource after swapping data. The tile set and brush resources track unsaved changes through their `ChangeFlag` field, and `TileSetEditor::try_save` is called when the window closes or the mode changes.

Sources: [editor/src/plugins/tilemap/commands.rs:50-113](), [fyrox-impl/src/scene/tilemap/mod.rs:299-318]()

## Asset Integration

The TileMap Editor integrates with the Fyrox asset system:

- Tile sets and brushes are saved as resources
- Assets can be dragged from the Asset Browser into the TileMap Editor
- Resource changes are tracked for saving

Sources: [fyrox-impl/src/scene/tilemap/tileset.rs:744-803](), [fyrox-impl/src/scene/tilemap/brush.rs:242-282]()

## TileDefinitionHandleEditor

`TileDefinitionHandleEditor` (in `editor/src/plugins/tilemap/handle_editor.rs`) is a custom inspector widget for editing `TileDefinitionHandle` values. It displays a text box in the format `(px,py):(tx,ty)` (page then tile coordinates) and a "go-to" button that sends `TileDefinitionHandleEditorMessage::Goto(handle)`.

`TileDefinitionHandlePropertyEditorDefinition` implements `PropertyEditorDefinition` so that the standard Inspector panel (see page 2.3) automatically uses this widget when a `TileDefinitionHandle` field is reflected.

Similarly, `TileHandleField` (in `editor/src/plugins/tilemap/handle_field.rs`) is a related widget used inside the `TileSetEditor` side panel. It adds a second button to open the tile in the palette window, sending `TileHandleEditorMessage::OpenPalette`.

Sources: [editor/src/plugins/tilemap/handle_editor.rs:58-228](), [editor/src/plugins/tilemap/handle_field.rs:40-184]()

## Plugin Lifecycle

`TileMapEditorPlugin` handles the following `EditorPlugin` callbacks:

| Callback | Action |
|---|---|
| `on_start` | Registers `TileSetPreview` in the asset browser preview generators; registers `AutoTileInstance` and `WfcInstance` constructors |
| `on_exit` | Saves the current tile resource if there are unsaved changes |
| `on_mode_changed` | Saves the current tile resource |
| `on_sync_to_model` | Syncs palette selection and both editor components to the model |
| `on_ui_message` | Routes `OpenTilePanelMessage`, `DelayedMessage`, `TileDefinitionHandleEditorMessage::Goto` to the appropriate components |
| `on_update` | Sends delayed messages; calls `update_state`; propagates dirty `TileDrawState` to all components |
| `on_message` | Opens `TileSetEditor` on `Message::OpenTileSetEditor` / `Message::OpenTileMapBrushEditor`; activates `TileMapPanel` on `Message::SetInteractionMode`; handles `Message::SelectionChanged` to attach/detach `TileMapInteractionMode` |

Sources: [editor/src/plugins/tilemap/mod.rs:718-913]()

## TileMap Editor Access

The TileMap Editor can be accessed in several ways:

1. By selecting a TileMap node in the scene and activating the TileMap interaction mode
2. By double-clicking a TileSet or TileMapBrush asset in the Asset Browser
3. By using the menu system to open the TileMap Editor for the selected node

Sources: [editor/src/plugins/tilemap/mod.rs:580-621](), [editor/src/message.rs:68-69]()

## Conclusion

The TileMap Editor is a powerful tool for creating 2D game levels using a tile-based approach. It provides comprehensive editing capabilities for tile maps, tile sets, and brushes, with support for advanced features like property layers, colliders, and brush macros.

Through its integration with the Fyrox Editor framework, the TileMap Editor enables efficient workflow for 2D game development while maintaining consistency with the rest of the engine's editing tools.

---

# Page: Interaction Modes

# Interaction Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/camera/mod.rs
- editor/src/interaction/gizmo/move_gizmo.rs
- editor/src/interaction/gizmo/rotate_gizmo.rs
- editor/src/interaction/gizmo/scale_gizmo.rs
- editor/src/interaction/mod.rs
- editor/src/interaction/move_mode.rs
- editor/src/interaction/navmesh/mod.rs
- editor/src/interaction/rotate_mode.rs
- editor/src/interaction/scale_mode.rs
- editor/src/interaction/select_mode.rs
- editor/src/scene_viewer/gizmo.rs
- editor/src/settings/camera.rs

</details>



This page covers the extensible interaction mode system used in the Fyrox scene editor. It describes how the `InteractionMode` trait is defined, how modes are stored and switched, how the editor camera controller handles navigation and object picking, the built-in transform modes and their associated gizmos, and the `SceneGizmo` orientation widget.

For information about the scene viewport and how interaction events are dispatched from the UI into the active mode, see [Scene Editor (2.1)](#2.1). For undo/redo commands that interaction modes produce, see [Command System (2.5)](#2.5).

---

## The `InteractionMode` Trait

The core abstraction is the `InteractionMode` trait defined in [editor/src/interaction/mod.rs:65-204](). Every interaction mode must implement it. The trait provides callback methods covering mouse events, keyboard events, UI messages, hot keys, and lifecycle hooks.

Each mode is identified by a stable `Uuid` returned from `uuid()`, which allows the container to locate and remove a specific mode without relying on position or type name.

**`InteractionMode` method summary**

| Method | Description |
|---|---|
| `on_left_mouse_button_down` | Left mouse button pressed inside the scene view |
| `on_left_mouse_button_up` | Left mouse button released |
| `on_mouse_move` | Mouse moved inside the scene view |
| `on_mouse_enter` | Cursor entered the scene viewer |
| `on_mouse_leave` | Cursor left the scene viewer |
| `update` | Called every frame while the mode is active |
| `activate` | Called when this mode becomes the active mode |
| `deactivate` | Called when a different mode is selected |
| `on_key_down` / `on_key_up` | Keyboard events; return `true` if consumed |
| `handle_ui_message` | Receives forwarded UI messages |
| `on_hot_key_pressed` / `on_hot_key_released` | Hot-key binding callbacks |
| `make_button` | Returns a toolbar button widget for mode switching |
| `uuid` | Stable identifier for this mode |

Sources: [editor/src/interaction/mod.rs:65-204]()

---

## `InteractionModeContainer`

[editor/src/interaction/mod.rs:274-342]()

Modes are stored in `InteractionModeContainer`, a `Vec<Box<dyn InteractionMode>>`. The `Vec` preserves insertion order, which determines toolbar button order. Linear search is used for lookup — acceptable because the number of modes is small (typically ≤ 6).

**Key methods**

| Method | Behaviour |
|---|---|
| `add<T>` | Appends a boxed mode and notifies via `Message::SyncInteractionModes` |
| `remove(id)` | Removes by UUID; returns the removed mode |
| `remove_typed<T>` | Removes and downcasts to the concrete type |
| `get(id)` / `get_mut(id)` | Lookup by UUID |
| `of_type<T>` / `of_type_mut<T>` | Lookup with type downcast |
| `drain` | Removes all modes and notifies |

When a mode is added or removed the container sends `Message::SyncInteractionModes` so the toolbar can rebuild its buttons.

Sources: [editor/src/interaction/mod.rs:274-342]()

---

## Interaction Mode Lifecycle Diagram

**Mode switching and lifecycle**

```mermaid
sequenceDiagram
    participant "Toolbar Button" as btn
    participant "Editor" as ed
    participant "Old Mode" as old
    participant "New Mode" as new

    btn->>"ed": "button click → set active mode"
    "ed"->>"old": "deactivate(controller, engine)"
    "ed"->>"new": "activate(controller, engine)"
    loop "each frame"
        "ed"->>"new": "update(selection, controller, engine, settings)"
    end
    "ed"->>"new": "on_left_mouse_button_down(...)"
    "ed"->>"new": "on_mouse_move(...)"
    "ed"->>"new": "on_left_mouse_button_up(...)"
```

Sources: [editor/src/interaction/mod.rs:133-203]()

---

## `CameraController`

Defined in [editor/src/camera/mod.rs:85-107](). The `CameraController` is embedded in `GameScene` and handles two independent concerns:

1. **Editor camera navigation** — WASD + mouse rotation/drag/orbit
2. **Scene object picking** — ray casting from cursor into the scene graph

### Scene Node Hierarchy

**CameraController node hierarchy**

```mermaid
graph TD
    root["root (Handle<Pivot>)"]
    pivot["pivot (Handle<Pivot>)\n'EditorCameraPivot'"]
    camera_hinge["camera_hinge (Handle<Pivot>)"]
    camera["camera (Handle<Camera>)\n'EditorCamera'"]
    listener["SoundListener"]
    grid["grid (Handle<Mesh>)"]

    root --> pivot
    pivot --> camera_hinge
    camera_hinge --> camera
    camera --> listener
    camera --> grid
```

The `pivot` node carries yaw (Y-axis rotation). The `camera_hinge` carries pitch (X-axis rotation). The `camera` is offset along -Z by `z_offset` to control zoom.

Sources: [editor/src/camera/mod.rs:150-215]()

### Mouse Control Modes

`MouseControlMode` is a private enum that governs how mouse drag is interpreted:

| Variant | Trigger | Behaviour |
|---|---|---|
| `None` | Default | Camera stationary |
| `CenteredRotation` | Right-click (perspective) | First-person yaw/pitch; camera moves to pivot |
| `OrbitalRotation` | Middle-click (perspective) | Yaw/pitch around the pivot |
| `Drag` | Shift+Right-click or Middle-click (orthographic) | Pan by shifting the pivot in camera-space |

Sources: [editor/src/camera/mod.rs:72-83](), [editor/src/camera/mod.rs:450-488]()

### Object Picking

`CameraController::pick` casts a ray from the camera through the cursor position. It separates results into two lists — `picked_meshes` (objects with triangle geometry) and `picked_non_meshes` (lights, cameras, etc. picked by AABB) — then merges them so meshes come first.

**`PickingOptions` fields**

| Field | Type | Purpose |
|---|---|---|
| `cursor_pos` | `Vector2<f32>` | Screen-space cursor position |
| `editor_only` | `bool` | Restrict to editor objects (gizmos) |
| `filter` | `Option<&mut dyn FnMut(Handle<Node>, &Node) -> bool>` | Per-node inclusion predicate |
| `ignore_back_faces` | `bool` | Skip triangles facing away from camera |
| `use_picking_loop` | `bool` | Cycle through overlapping hits on repeated clicks |
| `method` | `PickMethod` | Bitflag: `PRECISE_HULL_RAY_TEST` and/or `COARSE_AABB_RAY_TEST` |
| `settings` | `&SelectionSettings` | Radius for hull-less objects |

`use_picking_loop` enables cycling: when the cursor position and pick-list hash match a previous call, the selected index increments, cycling through overlapping objects.

Sources: [editor/src/camera/mod.rs:140-148](), [editor/src/camera/mod.rs:790-863]()

---

## Built-in Interaction Modes

The editor registers five built-in modes. Each has a static UUID and a keyboard shortcut.

**Built-in interaction modes summary**

| Type | File | Shortcut | Gizmo |
|---|---|---|---|
| `SelectInteractionMode` | `interaction/select_mode.rs` | `[1]` | Rectangle overlay |
| `MoveInteractionMode` | `interaction/move_mode.rs` | `[2]` | `MoveGizmo` |
| `RotateInteractionMode` | `interaction/rotate_mode.rs` | `[3]` | `RotationGizmo` |
| `ScaleInteractionMode` | `interaction/scale_mode.rs` | `[4]` | `ScaleGizmo` |
| `EditNavmeshMode` | `interaction/navmesh/mod.rs` | `[5]` | `MoveGizmo` |

---

### `SelectInteractionMode`

[editor/src/interaction/select_mode.rs:44-214]()

Provides both single-click picking and rectangular frame selection.

- **Mouse down**: Records click position, makes the selection rectangle widget visible and zero-sized.
- **Mouse move**: Resizes the selection rectangle to cover the drag area.
- **Mouse up**: Projects every scene node's world bounding box through the camera's view-projection matrix and selects nodes whose projected bounds intersect the rectangle. Issues a `ChangeSelectionCommand`.

Holding `Ctrl` on mouse-up for a single click adds or removes a node from the current selection.

Sources: [editor/src/interaction/select_mode.rs:74-214]()

---

### `MoveInteractionMode`

[editor/src/interaction/move_mode.rs:278-522]()

Moves selected nodes along a constrained axis or plane using the `MoveGizmo`.

**Interaction flow:**

1. **Mouse down** — picks editor-only nodes; if a gizmo part is hit, `MoveGizmo::handle_pick` returns a `PlaneKind` and a `MoveContext` is created.
2. **Mouse move** — if a `MoveContext` is active, updates each node's local position. Otherwise highlights the gizmo on hover.
3. **Mouse up** — if `MoveContext` existed, compares final vs. initial positions and issues `MoveNodeCommand` instances wrapped in a `CommandGroup`. If no gizmo was dragged, performs scene picking and issues a `ChangeSelectionCommand`.

`MoveContext` stores per-node `Entry` records with initial positions and parent inverse transforms, enabling correct local-space positioning.

The `PlaneKind::SMART` variant snaps the moved object onto the surface of whatever the cursor hovers over (via a scene pick), or onto the ground plane if no surface is found.

Sources: [editor/src/interaction/move_mode.rs:55-276]()

---

### `RotateInteractionMode`

[editor/src/interaction/rotate_mode.rs:50-309]()

Rotates selected nodes around the axis selected by picking a ring of the `RotationGizmo`.

`RotationGizmo::calculate_rotation_delta` creates two rays (current mouse position and mouse position plus delta), intersects them with a plane through the gizmo origin oriented along the selected axis, then computes the signed angle between the two intersection vectors.

When `angle_snapping` is enabled in settings, Euler angles are rounded to the configured step values before applying.

Sources: [editor/src/interaction/rotate_mode.rs:194-265](), [editor/src/interaction/gizmo/rotate_gizmo.rs:180-226]()

---

### `ScaleInteractionMode`

[editor/src/interaction/scale_mode.rs:47-284]()

Scales selected nodes using the `ScaleGizmo`. The gizmo origin (center cube) handles uniform scaling; each axis handle scales along one axis.

`ScaleGizmo::calculate_scale_delta` constructs a camera-facing plane appropriate for the selected axis, intersects two rays with it, and returns the delta as a `Vector3<f32>` scale adjustment. The scale is applied multiplicatively against the current transform scale, clamped above `f32::EPSILON`.

Sources: [editor/src/interaction/scale_mode.rs:186-240](), [editor/src/interaction/gizmo/scale_gizmo.rs:242-304]()

---

### `EditNavmeshMode`

[editor/src/interaction/navmesh/mod.rs:217-698]()

Edits `NavigationalMesh` nodes. Uses a `MoveGizmo` to move selected vertices or edges.

Supports two drag contexts:

| `DragContext` variant | Trigger | Result |
|---|---|---|
| `MoveSelection` | Drag on selected vertex/edge | Issues `MoveNavmeshVertexCommand` per vertex |
| `EdgeDuplication` | Shift + drag on a single edge | Issues `AddNavmeshEdgeCommand` to extrude a new quad |

The `Delete` key removes selected vertices. `Ctrl+A` selects all vertices.

Sources: [editor/src/interaction/navmesh/mod.rs:201-216](), [editor/src/interaction/navmesh/mod.rs:241-406]()

---

## Gizmos

All transform gizmos are scene graph objects living under `GameScene::editor_objects_root`. They are hidden when their parent mode is inactive.

### Gizmo Structure Diagram

**Gizmo scene graph nodes**

```mermaid
graph TD
    subgraph "MoveGizmo"
        MG_origin["origin (Handle<Pivot>)"]
        MG_smart["smart_dot (Mesh, white sphere)"]
        MG_xaxis["x_axis+x_arrow (Mesh, RED)"]
        MG_yaxis["y_axis+y_arrow (Mesh, GREEN)"]
        MG_zaxis["z_axis+z_arrow (Mesh, BLUE)"]
        MG_xy["xy_plane (Mesh, BLUE quad)"]
        MG_yz["yz_plane (Mesh, RED quad)"]
        MG_zx["zx_plane (Mesh, GREEN quad)"]
        MG_origin --> MG_smart
        MG_origin --> MG_xaxis
        MG_origin --> MG_yaxis
        MG_origin --> MG_zaxis
        MG_origin --> MG_xy
        MG_origin --> MG_yz
        MG_origin --> MG_zx
    end

    subgraph "RotationGizmo"
        RG_origin["origin (Handle<Pivot>)"]
        RG_x["x_axis (Mesh, RED torus)"]
        RG_y["y_axis (Mesh, GREEN torus)"]
        RG_z["z_axis (Mesh, BLUE torus)"]
        RG_origin --> RG_x
        RG_origin --> RG_y
        RG_origin --> RG_z
    end

    subgraph "ScaleGizmo"
        SG_origin["origin (Mesh, cyan cube)"]
        SG_xaxis["x_axis+x_arrow (Mesh, RED)"]
        SG_yaxis["y_axis+y_arrow (Mesh, GREEN)"]
        SG_zaxis["z_axis+z_arrow (Mesh, BLUE)"]
        SG_origin --> SG_xaxis
        SG_origin --> SG_yaxis
        SG_origin --> SG_zaxis
    end
```

Sources: [editor/src/interaction/gizmo/move_gizmo.rs:54-66](), [editor/src/interaction/gizmo/rotate_gizmo.rs:59-65](), [editor/src/interaction/gizmo/scale_gizmo.rs:59-68]()

### `PlaneKind` (Move Gizmo Constraints)

Defined in `editor/src/interaction/plane.rs`. The `MoveGizmo` maps each pickable part to a `PlaneKind` value:

| `PlaneKind` | Picked part | Constrained to |
|---|---|---|
| `X` | x_axis or x_arrow | X axis |
| `Y` | y_axis or y_arrow | Y axis |
| `Z` | z_axis or z_arrow | Z axis |
| `XY` | xy_plane | XY plane |
| `YZ` | yz_plane | YZ plane |
| `ZX` | zx_plane | ZX plane |
| `SMART` | smart_dot | Surface under cursor (or ground plane) |

Sources: [editor/src/interaction/gizmo/move_gizmo.rs:297-319]()

### Gizmo Distance Scaling

`calculate_gizmo_distance_scaling` in [editor/src/interaction/mod.rs:252-268]() keeps gizmos visually constant-sized regardless of camera distance. For a perspective camera it uses `fov.tan() * 0.1 * distance`; for orthographic it uses `0.4 * vertical_size`.

Sources: [editor/src/interaction/mod.rs:252-272]()

### Highlighting

When a gizmo part is hovered or picked, it turns yellow (`Color::opaque(255, 255, 0)`). `reset_state` restores the parts to their canonical colors. This is driven by `handle_pick` on mouse-move (without a drag context) to give hover feedback.

Sources: [editor/src/interaction/gizmo/move_gizmo.rs:249-295](), [editor/src/interaction/gizmo/rotate_gizmo.rs:139-178](), [editor/src/interaction/gizmo/scale_gizmo.rs:186-240]()

---

## `SceneGizmo` — Camera Orientation Widget

[editor/src/scene_viewer/gizmo.rs:66-380]()

`SceneGizmo` is a separate scene (not part of the edited scene) rendered to an 85×85 pixel `TextureResource` displayed as an overlay in the scene viewer corner. It shows a 3D axis indicator and supports clicking to snap the editor camera to an orthographic view.

### Structure

The gizmo scene contains a central cube mesh (`center`) with six cone children (`pos_x`, `neg_x`, `pos_y`, `neg_y`, `pos_z`, `neg_z`). A camera is placed at Z = -3.0 and its orientation is kept in sync with the editor camera's yaw and pitch via `sync_rotations`.

**SceneGizmo click actions**

| Clicked part | `SceneGizmoAction` | Resulting yaw/pitch |
|---|---|---|
| `pos_x` (red) | `Rotate` | yaw = -90°, pitch = 0° |
| `neg_x` (white) | `Rotate` | yaw = 90°, pitch = 0° |
| `pos_y` (green) | `Rotate` | yaw = 0°, pitch = 90° |
| `neg_y` (white) | `Rotate` | yaw = 0°, pitch = -90° |
| `pos_z` (blue) | `Rotate` | yaw = 0°, pitch = 0° |
| `neg_z` (white) | `Rotate` | yaw = -180°, pitch = 0° |
| `center` (cube) | `SwitchProjection` | Toggles perspective/orthographic |

Picking is done by AABB ray test against the rendered scene, returning the closest hit part.

Dragging on the gizmo widget (without clicking a part) directly controls the editor camera's yaw and pitch.

Sources: [editor/src/scene_viewer/gizmo.rs:56-380]()

---

## System Overview Diagram

**Interaction mode system: types and relationships**

```mermaid
graph TD
    IMC["InteractionModeContainer\n(Vec<Box<dyn InteractionMode>>)"]

    subgraph "Built-in Modes"
        SIM["SelectInteractionMode"]
        MIM["MoveInteractionMode"]
        RIM["RotateInteractionMode"]
        SCIM["ScaleInteractionMode"]
        ENM["EditNavmeshMode"]
    end

    subgraph "Gizmos"
        MG["MoveGizmo"]
        RG["RotationGizmo"]
        SG["ScaleGizmo"]
    end

    CC["CameraController"]
    PO["PickingOptions"]
    CPR["CameraPickResult"]
    GS["SceneGizmo"]

    IMC --> SIM
    IMC --> MIM
    IMC --> RIM
    IMC --> SCIM
    IMC --> ENM

    MIM --> MG
    RIM --> RG
    SCIM --> SG
    ENM --> MG

    MIM --> CC
    RIM --> CC
    SCIM --> CC
    ENM --> CC
    SIM --> CC

    CC --> PO
    CC --> CPR

    GS -.->|"sync_rotations"| CC
```

Sources: [editor/src/interaction/mod.rs](), [editor/src/camera/mod.rs](), [editor/src/scene_viewer/gizmo.rs]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-resource/src/builtin.rs
- fyrox-resource/src/constructor.rs
- fyrox-resource/src/graph.rs
- fyrox-resource/src/lib.rs
- fyrox-resource/src/manager.rs
- fyrox-resource/src/registry.rs
- fyrox-resource/src/state.rs
- fyrox-resource/src/untyped.rs
- fyrox-sound/src/buffer/mod.rs
- fyrox-sound/src/renderer/hrtf.rs

</details>



This page covers the `fyrox-resource` crate: the types, traits, and infrastructure used to identify, load, cache, and manage the lifecycle of all asset types in the engine. For documentation on specific asset types such as `Model`, `Texture`, `SoundBuffer`, and `Material`, see [Asset Types](#3.2). For how `ResourceManager` is initialized and registered loaders are set up during engine startup, see [Engine and Executor](#7.1).

---

## Purpose and Scope

The `fyrox-resource` crate provides a type-erased, UUID-based, asynchronous resource system. Its responsibilities are:

- Defining the core traits that all resource data types must implement (`ResourceData`, `TypedResourceData`)
- Wrapping resource data in smart pointer handles (`UntypedResource`, `Resource<T>`) that can be shared, cloned, and awaited
- Tracking load state via a state machine (`ResourceState`)
- Maintaining a registry of `UUID → file path` mappings (`ResourceRegistry`)
- Routing load requests through pluggable loaders (`ResourceLoader`)
- Supporting built-in (executable-embedded) resources alongside external (file system) ones

---

## Core Traits

### `ResourceData`

All resource data types must implement `ResourceData`, defined in [fyrox-resource/src/lib.rs:73-93]().

| Method | Purpose |
|---|---|
| `type_uuid()` | Returns the unique type UUID of the resource data |
| `save(path)` | Serializes data back to a file (optional) |
| `can_be_saved()` | Whether `save` is supported |
| `try_clone_box()` | Optional clone via type erasure |

### `TypedResourceData`

A blanket-implemented extension trait requiring `ResourceData + Default + TypeUuidProvider`. Any type implementing all three automatically implements `TypedResourceData`, which is required for use with `Resource<T>`. Defined in [fyrox-resource/src/lib.rs:99-101]().

---

## Resource Handles

**Resource type hierarchy — code entities**

```mermaid
classDiagram
    class "UntypedResource" {
        +Arc~Mutex~ResourceHeader~~
        +resource_uuid() Uuid
        +lock() MutexGuard~ResourceHeader~
        +is_ok() bool
        +is_loading() bool
        +commit(state)
        +try_cast~T~() Option~Resource~T~~
    }

    class "Resource~T~" {
        +untyped: UntypedResource
        +phantom: PhantomData~T~
        +data_ref() ResourceDataRef~T~
        +state() ResourceHeaderGuard~T~
        +is_ok() bool
        +resource_uuid() Uuid
    }

    class "ResourceHeader" {
        +uuid: Uuid
        +kind: ResourceKind
        +state: ResourceState
    }

    class "ResourceState" {
        Unloaded
        Pending wakers
        LoadError path error
        Ok data
    }

    class "ResourceKind" {
        Embedded
        External
    }

    "Resource~T~" --> "UntypedResource" : wraps
    "UntypedResource" --> "ResourceHeader" : Arc~Mutex~
    "ResourceHeader" --> "ResourceState" : contains
    "ResourceHeader" --> "ResourceKind" : contains
```

Sources: [fyrox-resource/src/lib.rs:180-478](), [fyrox-resource/src/untyped.rs:56-630](), [fyrox-resource/src/state.rs:275-297]()

### `UntypedResource`

Defined in [fyrox-resource/src/untyped.rs:257-260](). It is an `Arc<Mutex<ResourceHeader>>` behind a newtype. Because it wraps a shared pointer, cloning produces another handle to the same underlying data — not a copy.

Key behaviors:
- Implements `Future`: `.await` on an `UntypedResource` blocks (asynchronously) until the state is no longer `Pending`.
- Equality is pointer equality (`Arc::ptr_eq`), so two handles to the same resource are equal regardless of their state.
- Serialization writes only the UUID; deserialization resolves back to a shared instance via `ResourceManager`.

### `Resource<T>`

A typed wrapper around `UntypedResource` ([fyrox-resource/src/lib.rs:192-196]()). It performs runtime type checks at construction and when accessing data. Like `UntypedResource`, it implements `Future` and returns `Result<Self, LoadError>`.

Access to the inner data is via `data_ref()`, which returns a `ResourceDataRef<'_, T>`. Dereferencing panics if the resource is not in `ResourceState::Ok`.

### `ResourceKind`

Defined in [fyrox-resource/src/untyped.rs:57-72](). Controls serialization behavior:

| Variant | Behavior |
|---|---|
| `Embedded` | Data is serialized inline with the resource handle |
| `External` | Only the UUID is serialized; data is loaded from a file on demand |

---

## Resource State Machine

**ResourceState transitions**

```mermaid
stateDiagram-v2
    [*] --> "Unloaded" : new_unloaded()
    "Unloaded" --> "Pending" : request_resource()
    "Pending" --> "Ok" : commit_ok(data)
    "Pending" --> "LoadError" : commit_error(path, error)
    "LoadError" --> "Pending" : reload / switch_to_pending_state()
    "Ok" --> "Pending" : reload / switch_to_pending_state()
```

Sources: [fyrox-resource/src/state.rs:275-467]()

`ResourceState` is an enum with four variants:

| Variant | Meaning |
|---|---|
| `Unloaded` | Handle exists, no load requested |
| `Pending { wakers }` | Load in progress; wakers are notified on completion |
| `LoadError { path, error }` | Load failed; error is wrapped in `LoadError` |
| `Ok { data }` | Loaded; `data` is a `ResourceDataWrapper(Box<dyn ResourceData>)` |

The `commit()` method transitions out of `Pending`, draining and waking all registered futures.

---

## Resource Manager

### Structure

**ResourceManager and ResourceManagerState — code entities**

```mermaid
classDiagram
    class "ResourceManager" {
        +state: Arc~Mutex~ResourceManagerState~~
        +request~T~(path) Resource~T~
        +find~T~(path) Resource~T~
        +request_untyped(path) UntypedResource
        +register(resource, path) Result
        +reload_resources()
        +update_or_load_registry()
        +add_loader~T~(loader) Option~T~
        +register_built_in_resource(resource)
        +move_resource(resource, new_path, overwrite)
    }

    class "ResourceManagerState" {
        +loaders: Arc~Mutex~ResourceLoadersContainer~~
        +event_broadcaster: ResourceEventBroadcaster
        +constructors_container: ResourceConstructorContainer
        +built_in_resources: BuiltInResourcesContainer
        +resource_io: Arc~dyn ResourceIo~
        +resource_registry: Arc~Mutex~ResourceRegistry~~
        -resources: Vec~TimedEntry~UntypedResource~~
        -task_pool: Arc~TaskPool~
        -watcher: Option~FileSystemWatcher~
    }

    "ResourceManager" --> "ResourceManagerState" : Arc~Mutex~
```

Sources: [fyrox-resource/src/manager.rs:85-122]()

`ResourceManager` is a cheaply cloneable handle (`Arc<Mutex<ResourceManagerState>>`). Locking is done via `state()` which calls `safe_lock()` internally.

`ResourceManagerState` owns:
- `loaders` — registered `ResourceLoader` implementations, keyed by file extension
- `resources` — the live resource cache as `Vec<TimedEntry<UntypedResource>>`
- `resource_registry` — the `UUID → path` database
- `task_pool` — async task pool for spawning load operations
- `built_in_resources` — in-process resources not loaded from disk
- `watcher` — optional file system watcher for hot-reload

### Key Methods

| Method | Behavior |
|---|---|
| `request<T>(path)` | Looks up or creates a resource handle and begins loading if not already in progress |
| `find<T>(path)` | Returns an existing or new `Unloaded` handle without triggering a load |
| `request_resource(&mut resource)` | Begins loading an already-constructed handle |
| `register(resource, path)` | Registers a newly created resource in the registry and writes its metadata file |
| `update_or_load_registry()` | Scans the project folder (or loads an existing registry on WASM) |
| `reload_resources()` | Forces all loaded resources to reload; async, heavy operation |
| `move_resource(resource, new_path, overwrite)` | Moves a resource file and updates registry and metadata |

Sources: [fyrox-resource/src/manager.rs:376-924]()

### Request Flow

**Resource request flow — code entities**

```mermaid
sequenceDiagram
    participant "caller"
    participant "ResourceManager"
    participant "ResourceManagerState"
    participant "ResourceRegistry"
    participant "ResourceLoadersContainer"
    participant "TaskPool"
    participant "ResourceLoader"

    "caller" ->> "ResourceManager": request~T~(path)
    "ResourceManager" ->> "ResourceManagerState": state().request(path)
    "ResourceManagerState" ->> "ResourceRegistry": uuid for path
    "ResourceManagerState" ->> "ResourceManagerState": check live cache
    alt "not in cache"
        "ResourceManagerState" ->> "ResourceManagerState": create UntypedResource (Pending)
        "ResourceManagerState" ->> "ResourceLoadersContainer": find loader by extension
        "ResourceManagerState" ->> "TaskPool": spawn loader future
        "TaskPool" ->> "ResourceLoader": load(path, io)
        "ResourceLoader" -->> "TaskPool": LoaderPayload
        "TaskPool" -->> "ResourceManagerState": commit_ok(data) / commit_error(...)
    end
    "ResourceManagerState" -->> "ResourceManager": UntypedResource
    "ResourceManager" -->> "caller": Resource~T~
```

Sources: [fyrox-resource/src/manager.rs:588-621]()

---

## Resource Registry

The `ResourceRegistry` ([fyrox-resource/src/registry.rs:315-333]()) maintains a persistent `BTreeMap<Uuid, PathBuf>` mapping. It is serialized as a RON file at `data/resources.registry` by default (`ResourceRegistry::DEFAULT_PATH`).

### Scanning

`ResourceRegistry::scan()` ([fyrox-resource/src/registry.rs:482-562]()) walks the project directory, identifies files with registered extensions, and reads or creates `.meta` sidecar files (`ResourceMetadata`). Each `.meta` file stores the resource's UUID. If no `.meta` exists, a random UUID is generated and saved.

### Status

The registry uses `ResourceRegistryStatusFlag` ([fyrox-resource/src/registry.rs:125-176]()) which itself implements `Future`. Code that needs the registry to be ready before accessing resources can `.await` the flag.

| Status | Meaning |
|---|---|
| `Unknown` | Registry not yet initialized; resource requests will fail immediately |
| `Loading` | Registry scan/load in progress |
| `Loaded` | Ready for use |

### Mutation via `ResourceRegistryRefMut`

Mutations go through `registry.modify()` which returns a `ResourceRegistryRefMut`. On `Drop`, if any changes were made, the registry is automatically saved to disk ([fyrox-resource/src/registry.rs:304-310]()).

Key operations on `ResourceRegistryRefMut`:

| Method | Effect |
|---|---|
| `register(uuid, path)` | Adds a `UUID → path` entry |
| `unregister(uuid)` | Removes an entry by UUID |
| `write_metadata(uuid, path)` | Creates a `.meta` file and registers the UUID |
| `remove_metadata(path)` | Deletes the `.meta` file and unregisters the entry |

Sources: [fyrox-resource/src/registry.rs:181-310]()

---

## Built-in Resources

Built-in resources have their data embedded directly in the executable (e.g., using `include_bytes!`). They are useful for engine-internal defaults (default textures, shaders, etc.).

Types involved:

| Type | File | Role |
|---|---|---|
| `BuiltInResource<T>` | [fyrox-resource/src/builtin.rs:141-191]() | Typed wrapper with an id path and resource handle |
| `UntypedBuiltInResource` | [fyrox-resource/src/builtin.rs:69-79]() | Type-erased version |
| `BuiltInResourcesContainer` | [fyrox-resource/src/builtin.rs:207-258]() | `FxHashMap<PathBuf, UntypedBuiltInResource>` |
| `DataSource` | [fyrox-resource/src/builtin.rs:35-57]() | Holds the raw embedded bytes and file extension |

The macro `embedded_data_source!` ([fyrox-resource/src/builtin.rs:62-66]()) combines `include_bytes!` with `DataSource::new` to avoid writing the path twice.

Registration:

```
resource_manager.register_built_in_resource(BuiltInResource::new_no_source(id, resource))
```

After registration, `resource_manager.request::<T>(id)` works as normal. The manager resolves the id to the pre-loaded instance from `built_in_resources` rather than dispatching a loader.

Sources: [fyrox-resource/src/builtin.rs]()

---

## Resource Constructors

`ResourceConstructorContainer` ([fyrox-resource/src/constructor.rs:48-104]()) maps `Uuid → Box<dyn FnMut() -> Box<dyn ResourceData>>`. It is used during deserialization of embedded resources: when reading a scene file, the type UUID stored in the file is looked up here to construct a default instance into which the data can then be deserialized.

| Method | Effect |
|---|---|
| `add::<T>()` | Registers a default constructor for `T: ResourceData + Default + TypeUuidProvider` |
| `try_create(type_uuid)` | Creates a `Box<dyn ResourceData>` for the given UUID, or returns `None` |

Sources: [fyrox-resource/src/constructor.rs:48-104]()

---

## Resource Dependency Graph

`ResourceDependencyGraph` ([fyrox-resource/src/graph.rs:91-115]()) builds a tree of resource dependencies by using reflection (`collect_used_resources` from [fyrox-resource/src/lib.rs:604-696]()) to walk the fields of a loaded resource and collect any nested `UntypedResource` fields.

```mermaid
graph TD
    "ResourceDependencyGraph" --> "root: ResourceGraphNode"
    "ResourceGraphNode" --> "resource: UntypedResource"
    "ResourceGraphNode" --> "children: Vec~ResourceGraphNode~"
    "children: Vec~ResourceGraphNode~" --> "ResourceGraphNode"
```

`collect_used_resources` uses the `Reflect` trait to iterate fields recursively, skipping large numeric `Vec` types for performance. It handles arrays, hash maps, `InheritableVariable`, and plain struct fields. This enables tools like the editor's asset browser and export pipeline to know what files a scene or model depends on.

Sources: [fyrox-resource/src/graph.rs](), [fyrox-resource/src/lib.rs:604-696]()

---

## Serialization Behavior

Resources serialize differently based on their `ResourceKind`:

| Kind | Write | Read |
|---|---|---|
| `External` | Writes UUID only | Reads UUID, calls `resource_manager.state().request_resource(self)` |
| `Embedded` | Writes UUID + type UUID + full data | Reads data using `ResourceConstructorContainer`, then deserializes |

The `ResourceManager` instance must be registered in the visitor's blackboard before deserialization, or the process will panic with `"Resource manager must be available when deserializing resources!"`. See [fyrox-resource/src/untyped.rs:331-366]().

---

## Resource IO Abstraction

All file access goes through the `ResourceIo` trait ([fyrox-resource/src/io.rs]()), allowing the resource system to work on platforms without a conventional file system (e.g., WebAssembly). The concrete implementation for desktop platforms is `FsResourceIo`.

The `resource_io` field on `ResourceManagerState` is the single point through which all loaders and registry operations access the underlying storage.

---

# Page: Resource Loading

# Resource Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-resource/src/builtin.rs
- fyrox-resource/src/constructor.rs
- fyrox-resource/src/graph.rs
- fyrox-resource/src/lib.rs
- fyrox-resource/src/manager.rs
- fyrox-resource/src/registry.rs
- fyrox-resource/src/state.rs
- fyrox-resource/src/untyped.rs
- fyrox-sound/src/buffer/mod.rs
- fyrox-sound/src/renderer/hrtf.rs

</details>



This page covers the core resource loading infrastructure in the `fyrox-resource` crate: the `ResourceManager`, `ResourceRegistry` (UUID-to-path mapping), `ResourceLoader` trait, asynchronous loading via `TaskPool`, the resource state machine, built-in resources, and how the typed `Resource<T>` wrapper relates to `UntypedResource`.

For descriptions of specific asset types such as `Model`, `Texture`, `SoundBuffer`, and `Shader`, see [Asset Types (3.2)](#3.2).

---

## Overview

All assets in Fyrox flow through a single `ResourceManager` instance. Rather than identifying resources by file path at runtime, the system uses UUIDs as stable identifiers. Paths are stored in a `ResourceRegistry` that maps `UUID → file path`. Loading is asynchronous on PC (via a `TaskPool` thread pool) and single-threaded on WebAssembly.

**Crate location:** `fyrox-resource/`

**Core modules:**

| Module | File | Role |
|---|---|---|
| `manager` | `fyrox-resource/src/manager.rs` | Central `ResourceManager` and `ResourceManagerState` |
| `untyped` | `fyrox-resource/src/untyped.rs` | `UntypedResource`, `ResourceHeader`, `ResourceKind` |
| `state` | `fyrox-resource/src/state.rs` | `ResourceState` enum and `LoadError` |
| `registry` | `fyrox-resource/src/registry.rs` | `ResourceRegistry` (UUID ↔ path) |
| `loader` | `fyrox-resource/src/loader.rs` | `ResourceLoader` trait, `ResourceLoadersContainer` |
| `builtin` | `fyrox-resource/src/builtin.rs` | `BuiltInResource`, `BuiltInResourcesContainer` |
| `constructor` | `fyrox-resource/src/constructor.rs` | `ResourceConstructorContainer` |
| `lib` | `fyrox-resource/src/lib.rs` | `Resource<T>`, `ResourceData`, `TypedResourceData` |

Sources: [fyrox-resource/src/lib.rs:58-70](), [fyrox-resource/src/manager.rs:84-103]()

---

## Component Map

**ResourceManager internals and relationships:**

```mermaid
graph TD
    RM["ResourceManager\n(Arc<Mutex<ResourceManagerState>>)"] --> RMS["ResourceManagerState"]
    RMS --> loaders["loaders\nArc<Mutex<ResourceLoadersContainer>>"]
    RMS --> registry["resource_registry\nArc<Mutex<ResourceRegistry>>"]
    RMS --> builtin["built_in_resources\nBuiltInResourcesContainer"]
    RMS --> constructors["constructors_container\nResourceConstructorContainer"]
    RMS --> io["resource_io\nArc<dyn ResourceIo>"]
    RMS --> pool["task_pool\nArc<TaskPool>"]
    RMS --> resources["resources\nVec<TimedEntry<UntypedResource>>"]
    RMS --> watcher["watcher\nOption<FileSystemWatcher>"]

    registry --> RegData["RegistryContainer\nBTreeMap<Uuid,PathBuf>"]
    loaders --> LoaderList["Vec<Box<dyn ResourceLoader>>"]

    style RM fill:none
    style RMS fill:none
```

Sources: [fyrox-resource/src/manager.rs:84-103](), [fyrox-resource/src/manager.rs:927-940]()

---

## Resource State Machine

Every resource is a small state machine. The state is stored inside `ResourceState` (an enum), which lives inside `ResourceHeader`, which is behind an `Arc<Mutex<>>` in `UntypedResource`.

**State transition diagram:**

```mermaid
stateDiagram-v2
    [*] --> Unloaded : "new_unloaded()"
    Unloaded --> Pending : "request_resource() / request()"
    Pending --> Ok : "commit_ok(data)"
    Pending --> LoadError : "commit_error(path, err)"
    LoadError --> Pending : "switch_to_pending_state()"
    Ok --> Pending : "switch_to_pending_state()\n(reload)"
```

The four variants of `ResourceState` are:

| Variant | Meaning | Wakers |
|---|---|---|
| `Unloaded` | Handle exists, loading not started | No |
| `Pending { wakers }` | Loading in progress or queued | Stores `WakersList` for async await |
| `Ok { data }` | Fully loaded, `data` is a `ResourceDataWrapper` | Released on commit |
| `LoadError { path, error }` | Load failed; `error` is a `LoadError` | No |

Attempting to `.await` a `Pending` resource suspends the calling async task (adding a waker). When loading completes, `commit()` or `commit_ok()` wakes all registered wakers.

Sources: [fyrox-resource/src/state.rs:248-297](), [fyrox-resource/src/state.rs:392-424](), [fyrox-resource/src/untyped.rs:613-630]()

---

## UntypedResource and Resource\<T\>

**Type hierarchy diagram:**

```mermaid
graph LR
    ResourceT["Resource<T>\n(fyrox-resource/src/lib.rs)"] -->|"wraps"| UR["UntypedResource\n(fyrox-resource/src/untyped.rs)"]
    UR -->|"Arc<Mutex<>>"| RH["ResourceHeader"]
    RH --> uuid["uuid: Uuid"]
    RH --> kind["kind: ResourceKind"]
    RH --> state["state: ResourceState"]
    state -->|"variant Ok"| rdw["ResourceDataWrapper\nBox<dyn ResourceData>"]
```

- `UntypedResource` is a newtype `Arc<Mutex<ResourceHeader>>`. Cloning it produces another handle to the same data — no data is copied.
- `Resource<T>` adds a `PhantomData<T>` and type-checks the UUID at access time using `TypeUuidProvider`.
- `ResourceKind` is either `Embedded` (data is serialized inline) or `External` (only UUID/path is serialized; data is reloaded from disk).

`Resource<T>` implements `Future`. Awaiting it suspends until the resource reaches `Ok` or `LoadError`.

Sources: [fyrox-resource/src/untyped.rs:218-260](), [fyrox-resource/src/lib.rs:180-196](), [fyrox-resource/src/lib.rs:466-478](), [fyrox-resource/src/untyped.rs:56-98]()

---

## ResourceRegistry

`ResourceRegistry` maintains a `BTreeMap<Uuid, PathBuf>` (type alias `RegistryContainer`) persisted as a RON file (default path: `data/resources.registry`).

### Scanning

On startup, `ResourceManagerState::update_or_load_registry()` is called. On platforms with a writable filesystem (non-WASM), it calls `ResourceRegistry::scan()`:

1. Recursively walks the project folder, skipping `excluded_folders` (default: `target`, `build`).
2. For each file whose extension is handled by a registered `ResourceLoader`, it reads or creates a `.meta` sidecar file (`ResourceMetadata`).
3. The metadata file stores the stable `Uuid` for that file. If no metadata exists, a new UUID is generated and saved.
4. The resulting `UUID → path` pairs are written to the registry file.

On WASM (no filesystem writes), the registry file must be pre-built and is loaded as read-only.

### Registry Status

`ResourceRegistryStatusFlag` is a `Future` that resolves to a `ResourceRegistryStatus`:

| Status | Meaning |
|---|---|
| `Unknown` | Registry was never loaded; resource requests will fail |
| `Loading` | Scan/load in progress |
| `Loaded` | Ready; resources can be requested |

Call `ResourceManager::registry_is_loaded().await` to wait for the registry before requesting resources.

Sources: [fyrox-resource/src/registry.rs:96-176](), [fyrox-resource/src/registry.rs:312-562](), [fyrox-resource/src/manager.rs:759-761](), [fyrox-resource/src/manager.rs:398-408]()

---

## ResourceLoader Trait

Each asset type is loaded by a registered implementation of `ResourceLoader`. Loaders are stored in `ResourceLoadersContainer`.

A loader must implement three methods:

| Method | Returns | Purpose |
|---|---|---|
| `extensions()` | `&[&str]` | File extensions this loader handles (e.g. `["png", "jpg"]`) |
| `data_type_uuid()` | `Uuid` | The `TypeUuidProvider::type_uuid()` of the produced data type |
| `load(path, io)` | `BoxedLoaderFuture` | Async future that reads from `ResourceIo` and returns `LoaderPayload` |

`BoxedLoaderFuture` is `Pin<Box<dyn Future<Output = Result<LoaderPayload, LoadError>> + Send>>`.

Example from the test suite:

```
impl ResourceLoader for MyDataLoader {
    fn extensions(&self) -> &[&str] { &["my_data"] }
    fn data_type_uuid(&self) -> Uuid { <MyData as TypeUuidProvider>::type_uuid() }
    fn load(&self, path: PathBuf, io: Arc<dyn ResourceIo>) -> BoxedLoaderFuture {
        Box::pin(async move {
            let data = MyData::load_from_file(&path, io.as_ref()).await.map_err(LoadError::new)?;
            Ok(LoaderPayload::new(data))
        })
    }
}
```

Register a loader with `ResourceManager::add_loader(loader)`.

Sources: [fyrox-resource/src/lib.rs:782-799](), [fyrox-resource/src/manager.rs:763-766]()

---

## Async Loading Flow

**Request-to-completion sequence:**

```mermaid
sequenceDiagram
    participant Caller
    participant RM as "ResourceManager"
    participant RMS as "ResourceManagerState"
    participant Registry as "ResourceRegistry"
    participant TaskPool
    participant Loader as "dyn ResourceLoader"
    participant UR as "UntypedResource"

    Caller->>RM: "request::<T>(path)"
    RM->>RMS: "state().request(path)"
    RMS->>Registry: "uuid_to_path(uuid)"
    Registry-->>RMS: "PathBuf"
    RMS->>UR: "new_pending(uuid, kind)"
    RMS->>TaskPool: "spawn(loader.load(path, io))"
    RMS-->>Caller: "Resource<T> (Pending)"
    Caller->>UR: ".await"
    note over UR: "registers waker"
    TaskPool->>Loader: "load(path, io)"
    Loader-->>TaskPool: "Ok(LoaderPayload)"
    TaskPool->>UR: "commit_ok(data)"
    UR-->>Caller: "Poll::Ready(Ok(resource))"
```

If a resource with the same UUID is already tracked (in any state), `request()` returns the existing handle without spawning a new load task. This guarantees that all callers share one resource instance.

Sources: [fyrox-resource/src/manager.rs:550-621](), [fyrox-resource/src/untyped.rs:613-630](), [fyrox-resource/src/state.rs:392-409]()

---

## ResourceManager API

`ResourceManager` is a cheap-to-clone handle (`Arc<Mutex<ResourceManagerState>>`). Key methods:

| Method | Behaviour |
|---|---|
| `request::<T>(path)` | Looks up or starts loading; returns `Resource<T>` immediately |
| `try_request::<T>(path)` | Like `request`, but returns `Option` instead of panicking on type mismatch |
| `find::<T>(path)` | Returns handle without starting load (state will be `Unloaded` if new) |
| `find_uuid::<T>(uuid)` | Like `find`, but looks up by UUID |
| `request_resource(resource)` | Starts loading on an already-existing `Resource<T>` |
| `add_resource(resource)` | Registers a resource by UUID without loading |
| `register(resource, path)` | Registers a new external resource and writes its metadata file |
| `update_or_load_registry()` | Triggers registry scan/load (call once at startup) |
| `reload_resources()` | Reloads all loaded resources (expensive; for development use) |
| `add_loader(loader)` | Registers a new `ResourceLoader` implementation |
| `register_built_in_resource(r)` | Adds a built-in resource to the manager |
| `resource_path(resource)` | Looks up the file path for a loaded resource |
| `uuid_to_resource_path(uuid)` | Translates a UUID to a path via the registry |
| `move_resource(resource, new_path, overwrite)` | Moves a resource file and updates the registry |

Sources: [fyrox-resource/src/manager.rs:376-925]()

---

## Built-in Resources

Built-in resources have their data compiled directly into the executable (typically via `include_bytes!`). They are always in `ResourceState::Ok` and never involve async loading.

**Structure:**

```mermaid
graph LR
    BIR["BuiltInResource<T>"] --> id["id: PathBuf\n(unique string key)"]
    BIR --> ds["data_source: Option<DataSource>\n(raw bytes)"]
    BIR --> res["resource: Resource<T>\n(pre-loaded Ok state)"]
    BIRC["BuiltInResourcesContainer"] -->|"FxHashMap<PathBuf, UntypedBuiltInResource>"| BIR
```

To register a built-in resource:

1. Create a `BuiltInResource<T>` with `BuiltInResource::new_no_source(id, resource)` or `BuiltInResource::new(id, data_source, make_fn)`.
2. Call `ResourceManager::register_built_in_resource(resource)`.
3. Retrieve it with `ResourceManager::request::<T>(id)` — the manager finds it in `built_in_resources` instead of the file system.

The `embedded_data_source!` macro combines `include_bytes!` with `DataSource::new` to avoid typing the path twice.

Sources: [fyrox-resource/src/builtin.rs:81-202](), [fyrox-resource/src/manager.rs:106-122](), [fyrox-resource/src/manager.rs:427-433]()

---

## ResourceConstructorContainer

`ResourceConstructorContainer` maps `Uuid → ResourceDataConstructor` (a boxed `FnMut() -> Box<dyn ResourceData>`). It is used during deserialization to create a default instance of the correct resource data type when loading from a scene file.

Any resource data type that should appear in serialized scenes must be registered:

```
constructors_container.add::<MyResourceData>();
```

This is how the `Visit` implementation of `ResourceHeader` reconstructs embedded resource data during deserialization — it calls `constructors_container.try_create(&actual_type_uuid)` to get a blank instance, then populates it from the visitor.

Sources: [fyrox-resource/src/constructor.rs:46-104](), [fyrox-resource/src/untyped.rs:174-216]()

---

## ResourceData and TypedResourceData Traits

Any type used as resource data must implement `ResourceData`:

| Method | Required | Purpose |
|---|---|---|
| `type_uuid()` | Yes | Returns the `Uuid` identifying this data type |
| `save(path)` | Yes | Serializes data to a file |
| `can_be_saved()` | Yes | Whether the data supports saving |
| `try_clone_box()` | Yes | Attempts a type-erased clone |

`TypedResourceData` is a blanket supertrait combining `ResourceData + Default + TypeUuidProvider`. It is what `Resource<T>` requires for its type parameter.

The `ResourceLoadError` trait is a blanket implementation over any `'static + Debug + Display + Send + Sync` type, used to wrap loader errors inside `LoadError(Option<Arc<dyn ResourceLoadError>>)`.

Sources: [fyrox-resource/src/lib.rs:72-106](), [fyrox-resource/src/state.rs:63-84]()

---

## Serialization Behaviour

When a scene or prefab is serialized, `UntypedResource` writes only its `Uuid` (for `External` resources) or its full data (for `Embedded` resources). On deserialization, the `Visit` implementation calls `resource_manager.state().request_resource(self)`, which looks up the UUID in the registry to find the path and begins loading it.

A `ResourceManager` instance must be placed in the `Visitor::blackboard` before deserializing any scene that contains resources.

Sources: [fyrox-resource/src/untyped.rs:331-396](), [fyrox-resource/src/untyped.rs:174-216]()

---

## Dependency Graph

The `ResourceDependencyGraph` (in `fyrox-resource/src/graph.rs`) uses reflection (`collect_used_resources`) to recursively find all `UntypedResource` references embedded in a loaded resource's data. This is used by the editor to analyze asset dependencies (e.g., a model referencing textures, which reference shaders).

Sources: [fyrox-resource/src/graph.rs:86-115](), [fyrox-resource/src/lib.rs:600-696]()

---

# Page: Asset Types

# Asset Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/tilemap/commands.rs
- editor/src/plugins/tilemap/handle_editor.rs
- editor/src/plugins/tilemap/handle_field.rs
- editor/src/plugins/tilemap/mod.rs
- editor/src/plugins/tilemap/palette.rs
- editor/src/plugins/tilemap/panel.rs
- editor/src/plugins/tilemap/panel_preview.rs
- editor/src/plugins/tilemap/tile_bounds_editor.rs
- editor/src/plugins/tilemap/tile_editor.rs
- editor/src/plugins/tilemap/tile_inspector.rs
- editor/src/plugins/tilemap/tileset.rs
- examples/2d.rs
- fyrox-impl/src/scene/tilemap/brush.rs
- fyrox-impl/src/scene/tilemap/mod.rs
- fyrox-impl/src/scene/tilemap/tileset.rs
- fyrox-resource/src/builtin.rs
- fyrox-resource/src/constructor.rs
- fyrox-resource/src/graph.rs
- fyrox-resource/src/lib.rs
- fyrox-resource/src/manager.rs
- fyrox-resource/src/registry.rs
- fyrox-resource/src/state.rs
- fyrox-resource/src/untyped.rs
- fyrox-sound/src/buffer/mod.rs
- fyrox-sound/src/renderer/hrtf.rs

</details>



This page provides a comprehensive overview of asset types in the Fyrox Engine, explaining how different resources are represented, loaded, and managed within the engine. For information about the resource loading process itself, see [Resource Loading](#3.1).

## Core Resource System

The Fyrox Engine uses a robust resource management system to handle various types of game assets. At the core of this system are resources, which represent different kinds of game data loaded from files or created at runtime.

### Resource Types and States

Resources in Fyrox can exist in three possible states:

1. **Pending** - Resource is loading or queued for loading
2. **LoadError** - An error has occurred during loading
3. **Ok** - Resource is fully loaded and ready to use

Each resource also has a "kind" which determines how it's handled during serialization:

1. **Embedded** - Content is fully serialized with the resource
2. **External** - Only the path is serialized, content is loaded from external files when needed

```mermaid
stateDiagram-v2
    [*] --> Pending: Request resource
    Pending --> Ok: Successful load
    Pending --> LoadError: Failed to load
    LoadError --> Pending: Reload attempt
    
    state "Resource State" as state {
        state "Kind" as kind {
            Embedded
            External
        }
    }
```

Sources: fyrox-resource/src/state.rs:104-132, fyrox-resource/src/untyped.rs:90-140

Fyrox provides two main ways to access resources:

1. **Typed resources** (`Resource<T>`) - Type-safe wrappers for specific resource types
2. **Untyped resources** (`UntypedResource`) - Universal containers for any resource type

```mermaid
classDiagram
    class Resource~T~ {
        +UntypedResource untyped
        +Type T data
        +is_loading() bool
        +is_ok() bool
        +data_ref() ResourceDataRef~T~
    }
    
    class UntypedResource {
        +ResourceHeader header
        +ResourceState state
        +ResourceKind kind
        +is_loading() bool
        +is_ok() bool
        +type_uuid() Uuid
    }
    
    class ResourceData {
        <<interface>>
        +type_uuid() Uuid
        +save(path) Result
        +can_be_saved() bool
    }
    
    Resource o-- UntypedResource
    UntypedResource *-- "1" ResourceState
    UntypedResource *-- "1" ResourceKind
    ResourceState o-- ResourceData
```

Sources: fyrox-resource/src/lib.rs:83-99, fyrox-resource/src/lib.rs:161-194, fyrox-resource/src/untyped.rs:285-330

## Primary Asset Types

Fyrox supports various asset types, each designed for specific purposes within game development:

### Textures

Textures represent 2D image data used for rendering surfaces, UI elements, and visual effects.

**Key features:**
- Support for common formats (PNG, JPG, BMP, etc.)
- Mipmapping
- Texture compression
- Various filtering and wrapping modes

**Usage:** Used for surface textures, UI elements, skyboxes, and sprite rendering

Sources: fyrox-resource/src/lib.rs:72

### Models

Models contain 3D geometry data, including vertices, indices, materials, and possibly animations.

**Key features:**
- Support for common 3D formats (FBX, GLTF, GLB)
- Vertex attribute data (positions, normals, UVs, etc.) 
- Surface and material information
- Potentially includes skeletal rigs and animations

**Usage:** Used for characters, environments, and interactable objects in 3D games

Sources: fyrox-resource/src/lib.rs:74, fyrox-impl/src/resource/fbx/mod.rs:21-28

### Materials

Materials define how surfaces appear when rendered. They combine shader programs with specific parameter values.

**Key features:**
- Reference to shader programs
- Property groups with various value types
- Texture bindings
- Configurable rendering properties

**Property types supported:**
```
Float, FloatArray, Int, IntArray, UInt, UIntArray,
Vector2, Vector2Array, Vector3, Vector3Array, Vector4, Vector4Array,
Matrix2, Matrix2Array, Matrix3, Matrix3Array, Matrix4, Matrix4Array,
Bool, Color
```

Sources: fyrox-impl/src/material/mod.rs:87-286

### Shaders

Shaders are programs that define how 3D models and other visual elements are rendered.

**Key features:**
- Define visual appearance of objects
- Define lighting calculations
- Control special effects

Sources: fyrox-resource/src/lib.rs:78

### Sounds

Sound resources include various audio assets used for game audio.

**Key features:**
- Support for common audio formats
- Used for sound effects, music, and voice

Sources: fyrox-resource/src/lib.rs:76

### Curves

Curves represent mathematical curve data used for animations, paths, and other procedural purposes.

**Key features:**
- Control points and interpolation
- Used for animation, camera paths, procedural generation

Sources: fyrox-resource/src/lib.rs:80

### Scenes

Scenes are complex assets that contain an entire hierarchy of game objects with their properties and relationships.

**Key features:**
- Node hierarchy
- Component data
- Physics setup
- Lighting configuration

**Usage:** Used to create levels, UI screens, or any structured collection of game objects

Sources: fyrox-impl/src/scene/mod.rs:21-26

## Resource Relationships

```mermaid
graph TD
    subgraph "Primary Assets"
        Texture["Texture"]
        Model["Model"]
        Material["Material"]
        Shader["Shader"]
        Sound["Sound"]
        Curve["Curve"]
        Scene["Scene"]
    end
    
    Model --> Material
    Material --> Shader
    Material --> Texture
    Scene --> Model
    Scene --> Sound
    Scene --> Light["Light"]
    Scene --> Camera["Camera"]
    Scene --> Physics["Physics Bodies"]
    
    subgraph "Special Assets"
        TileMap["TileMap"]
        TileSet["TileSet"]
        NavMesh["NavigationalMesh"]
        Animation["Animation"]
    end
    
    TileMap --> TileSet
    Scene --> TileMap
    Scene --> NavMesh
    Model --> Animation
    Animation --> Curve
```

Sources: fyrox-impl/src/scene/node/mod.rs:29-69, fyrox-impl/src/material/mod.rs:47-58

## Asset Loading System

The asset loading system in Fyrox is designed to efficiently load, cache, and manage resources throughout the engine lifecycle.

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant RM as ResourceManager
    participant Loaders as ResourceLoaders
    participant Cache as ResourceCache
    participant Registry as ResourceRegistry
    
    Game->>RM: request<T>(path)
    
    alt Resource already loaded
        RM->>Cache: find(path)
        Cache-->>RM: return cached resource
        RM-->>Game: return Resource<T>
    else Resource not loaded
        RM->>Registry: lookup path
        Registry-->>RM: return UUID if registered
        RM->>Loaders: find appropriate loader
        Loaders->>RM: load resource asynchronously
        RM->>Cache: store resource
        RM-->>Game: return Resource<T> in Pending state
        
        Note over Game,RM: Game can await resource to be fully loaded
    end
    
    Note over RM,Registry: Hot-reload system monitors for file changes
```

Sources: fyrox-resource/src/manager.rs:99-113, fyrox-resource/src/manager.rs:177-217

### Resource Registry

The Resource Registry maintains a mapping between unique resource UUIDs and their file paths, enabling efficient resource lookups.

```mermaid
classDiagram
    class ResourceRegistry {
        +paths: Map<UUID, PathBuf>
        +status: ResourceRegistryStatusFlag
        +excluded_folders: Set<PathBuf>
        +uuid_to_path(uuid) Option<PathBuf>
        +path_to_uuid(path) Option<UUID>
        +register(uuid, path) Option<PathBuf>
        +unregister(uuid) Option<PathBuf>
    }
    
    class ResourceRegistryStatusFlag {
        +status() ResourceRegistryStatus
        +mark_as_loaded()
        +mark_as_loading()
    }
    
    ResourceRegistry *-- ResourceRegistryStatusFlag
```

Sources: fyrox-resource/src/registry.rs:258-294

## Asset Dependencies

Assets in Fyrox can reference other assets, creating dependency relationships. For example, a material may reference textures, and models may reference materials.

```mermaid
graph TD
    subgraph "Resource Dependency Graph"
        RootResource["Root Resource"]
        Dependency1["Dependency 1"]
        Dependency2["Dependency 2"]
        Dependency3["Dependency 3"]
        Dependency4["Dependency 4"]
        
        RootResource --> Dependency1
        RootResource --> Dependency2
        Dependency1 --> Dependency3
        Dependency1 --> Dependency4
    end
```

The engine provides a `ResourceDependencyGraph` to analyze and visualize these dependencies.

Sources: fyrox-resource/src/graph.rs:86-115

## Asset Preview System

The engine includes an asset preview system used in the editor to visualize different asset types.

```mermaid
classDiagram
    class PreviewPanel {
        +scene: Handle<Scene>
        +root: Handle<UiNode>
        +clear(engine)
        +set_model(model, engine)
        +set_texture(texture, engine)
        +set_material(material, engine)
    }
    
    class AssetPreviewGeneratorsCollection {
        +add_generator(id, generator)
        +remove_generator(id)
        +generate_preview(resource, engine) Option<UiNode>
    }
    
    AssetPreviewGeneratorsCollection --> PreviewPanel: uses
```

Sources: editor/src/preview.rs:65-83

## Built-in Resources

Fyrox supports built-in resources, which are packed directly into the executable rather than loaded from external files. This is useful for engine defaults or when distributing a game with embedded assets.

```mermaid
classDiagram
    class BuiltInResource~T~ {
        +id: PathBuf
        +data_source: DataSource
        +resource: UntypedResource
    }
    
    class DataSource {
        +extension: String
        +bytes: Vec<u8>
    }
    
    BuiltInResource *-- DataSource
    BuiltInResource *-- UntypedResource
```

Sources: fyrox-resource/src/manager.rs:636-642

## Common Asset Usage Patterns

### Material Assignment

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant Material as MaterialResource
    participant Texture as TextureResource
    
    Game->>Material: data_ref()
    Game->>Material: bind("diffuseTexture", texture)
    
    Note over Game,Texture: Binding texture to material property
```

Sources: editor/src/scene/commands/mesh.rs:76-81

### Model Loading and Usage

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant RM as ResourceManager
    participant Model as ModelResource
    participant Mesh as MeshBuilder
    
    Game->>RM: request::<ModelResource>(path)
    RM-->>Game: Resource<ModelResource>
    Game->>Model: data_ref().instantiate_geometry()
    Game->>Mesh: new(BaseBuilder::new())
    Mesh->>Mesh: with_surfaces(surfaces)
    
    Note over Game,Mesh: Creating a mesh from model data
```

Sources: fyrox-impl/src/resource/fbx/mod.rs:143-183

## Summary

The Fyrox Engine's asset system is designed to handle a wide variety of game assets with efficient loading, caching, and management. The core resource system provides a unified interface for working with different asset types, while specialized resource loaders handle the specifics of each format. This well-structured approach enables developers to focus on game logic while the engine handles the complexities of resource management.

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/inspector/editors/spritesheet/mod.rs
- fyrox-material/src/shader/standard/widget.shader
- fyrox-ui/src/bit.rs
- fyrox-ui/src/border.rs
- fyrox-ui/src/build.rs
- fyrox-ui/src/control.rs
- fyrox-ui/src/draw.rs
- fyrox-ui/src/formatted_text.rs
- fyrox-ui/src/formatted_text/run.rs
- fyrox-ui/src/inspector/editors/color.rs
- fyrox-ui/src/inspector/editors/numeric.rs
- fyrox-ui/src/inspector/editors/quat.rs
- fyrox-ui/src/inspector/editors/range.rs
- fyrox-ui/src/inspector/editors/rect.rs
- fyrox-ui/src/inspector/editors/texture_slice.rs
- fyrox-ui/src/inspector/editors/vec.rs
- fyrox-ui/src/lib.rs
- fyrox-ui/src/message.rs
- fyrox-ui/src/nine_patch.rs
- fyrox-ui/src/numeric.rs
- fyrox-ui/src/progress_bar.rs
- fyrox-ui/src/range.rs
- fyrox-ui/src/rect.rs
- fyrox-ui/src/text.rs
- fyrox-ui/src/text_box.rs
- fyrox-ui/src/vec.rs
- fyrox-ui/src/widget.rs

</details>



The `fyrox-ui` crate is a standalone, retained-mode, graphics-API-agnostic UI library with 35+ built-in widgets, a two-pass layout system, and HiDPI support. It serves as the foundation for both in-game interfaces and the Fyrox editor. The crate is intentionally OS- and renderer-independent; it produces a list of drawing commands (`DrawingContext`) that the engine's renderer consumes, and it accepts OS events via `OsEvent` values fed by the host application.

Sources: [fyrox-ui/src/lib.rs:21-38](), [fyrox-ui/src/lib.rs:159-191]()

## Core Concepts

The UI system is built around three fundamental principles that distinguish it from immediate-mode UIs.

### Retained Mode

Widgets are created once and stored in a `WidgetPool` (a generational `Pool<UiNode, WidgetContainer>`). They persist across frames with their full state intact. Layout recalculation only occurs when a `LayoutEvent` is posted by a widget that has changed.

Sources: [fyrox-ui/src/lib.rs:29-37](), [fyrox-ui/src/lib.rs:678](), [fyrox-ui/src/lib.rs:611-618]()

### Node-Based Hierarchy

Every UI element is a `UiNode`, which wraps a `Box<dyn Control>`. Nodes form a parent-child tree rooted at a `Canvas` (the `root_canvas` field of `UserInterface`). The `Widget` base struct embedded in every control stores the `parent` handle and the `children` handle list.

**Widget Hierarchy in Code**

```mermaid
graph TD
    rc["root_canvas: Handle<UiNode>"] --> c1["Canvas"]
    c1 --> w1["Window (UiNode)"]
    c1 --> w2["Window (UiNode)"]
    w1 --> p1["StackPanel (UiNode)"]
    p1 --> b1["Button (UiNode)"]
    p1 --> tb["TextBox (UiNode)"]
    w2 --> g1["Grid (UiNode)"]
    g1 --> img["Image (UiNode)"]
```

Sources: [fyrox-ui/src/lib.rs:40-57](), [fyrox-ui/src/lib.rs:699](), [fyrox-ui/src/widget.rs:594-597]()

### Message-Based Communication

State changes and events are communicated via `UiMessage` values queued through an `mpsc` channel. There are no callbacks. External code calls `ui.poll_message()` each frame to drain the queue. Widgets communicate internally by calling `ui.send_message(...)`. This design keeps business logic entirely outside the widget tree.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant UI as "UserInterface"
    participant W as "dyn Control (Widget)"

    App->>UI: "send_message(UiMessage { destination, data, direction: ToWidget })"
    UI->>W: "handle_routed_message(&mut UiMessage)"
    W->>UI: "send_message(UiMessage { direction: FromWidget })"
    UI-->>App: "poll_message() -> Some(UiMessage)"
```

Sources: [fyrox-ui/src/lib.rs:58-77](), [fyrox-ui/src/message.rs:138-210](), [fyrox-ui/src/control.rs:157-200]()

## Architecture Overview

**Primary Types and Their Relationships**

```mermaid
graph TD
    UI["UserInterface (struct)"] --> nodes["nodes: WidgetPool\n= Pool<UiNode, WidgetContainer>"]
    UI --> dc["drawing_context: DrawingContext"]
    UI --> sender["sender: Sender<UiMessage>"]
    UI --> receiver["receiver: Receiver<UiMessage>"]
    UI --> style["style: StyleResource"]
    UI --> root["root_canvas: Handle<UiNode>"]
    UI --> methods["methods_registry: WidgetMethodsRegistry"]
    UI --> le["layout_events_sender: Sender<LayoutEvent>"]

    nodes --> uinode["UiNode (newtype)"]
    uinode --> ctrl["Box<dyn Control>"]
    ctrl --> widget["Widget (base struct, via Deref)"]
    ctrl --> specific["specific widget fields\n(Button, TextBox, Grid, ...)"]

    widget --> parent["parent: Handle<UiNode>"]
    widget --> children["children: Vec<Handle<UiNode>>"]
    widget --> layout["layout / visual / transform fields"]
```

Sources: [fyrox-ui/src/lib.rs:692-745](), [fyrox-ui/src/widget.rs:543-668](), [fyrox-ui/src/control.rs:44-77]()

### `UserInterface`

`UserInterface` is the root struct that owns the entire widget tree. Key responsibilities:

| Field | Type | Role |
|-------|------|------|
| `nodes` | `WidgetPool` | Generational pool of all `UiNode`s |
| `drawing_context` | `DrawingContext` | Accumulated draw commands for the renderer |
| `sender` / `receiver` | `mpsc` channel | Internal message queue |
| `layout_events_sender` | `Sender<LayoutEvent>` | Signals from widgets when layout is dirty |
| `root_canvas` | `Handle<UiNode>` | Root of the widget hierarchy |
| `style` | `StyleResource` | Default style applied to all widgets |
| `render_target` | `Option<TextureResource>` | Optional off-screen render target |
| `render_mode` | `RenderMode` | `EveryFrame` or `OnChanges` |
| `keyboard_focus_node` | `Handle<UiNode>` | Currently focused widget |
| `picking_stack` | `Vec<RestrictionEntry>` | Modal/popup input restriction stack |

The `UiContainer` struct (a `Pool<UserInterface>`) allows multiple independent UIs to be managed simultaneously (e.g., game UI vs. editor UI).

Sources: [fyrox-ui/src/lib.rs:692-745](), [fyrox-ui/src/lib.rs:681-689](), [fyrox-ui/src/lib.rs:911-960]()

### `Widget` and the `Control` Trait

Every widget type embeds a `Widget` struct as its first field and implements `Deref<Target=Widget>`. The `Control` trait is the interface that `UserInterface` calls for layout, drawing, and message handling:

| `Control` method | Called when |
|------------------|-------------|
| `measure_override` | Layout measurement pass |
| `arrange_override` | Layout arrangement pass |
| `draw` | Draw pass (produces commands into `DrawingContext`) |
| `post_draw` | Draw pass after children |
| `handle_routed_message` | A message is delivered to this widget |
| `preview_message` | A message is about to be delivered (preview, opt-in) |
| `handle_os_event` | OS event routing (opt-in via `handle_os_events` flag) |
| `update` | Per-frame update (opt-in via `need_update` flag) |
| `on_remove` | Called before the widget is destroyed |

Opt-in methods are tracked via `WidgetMethodsRegistry` to avoid iterating every widget on every frame.

Sources: [fyrox-ui/src/control.rs:157-350](), [fyrox-ui/src/widget.rs:543-668](), [fyrox-ui/src/lib.rs:635-669]()

### `RcUiNodeHandle`

`RcUiNodeHandle` is a reference-counted handle to a `UiNode`. When the last clone is dropped, it automatically sends a `WidgetMessage::Remove` to destroy the widget. It is used for shared resources such as context menus and tooltips that multiple widgets may reference.

Sources: [fyrox-ui/src/lib.rs:367-450]()

### `BuildContext`

Widget builders use `BuildContext` (a newtype around `&mut UserInterface`) to add nodes to the pool during construction. After the build phase, widgets must only be mutated via messages. Using `BuildContext` at runtime (outside builders) is explicitly discouraged.

Sources: [fyrox-ui/src/build.rs:35-100]()

## Message System

### `UiMessage` Structure

**`UiMessage` and its routing enums**

```mermaid
classDiagram
    class UiMessage {
        +handled: Cell~bool~
        +data: Box~dyn MessageData~
        +destination: Handle~UiNode~
        +direction: MessageDirection
        +routing_strategy: RoutingStrategy
        +delivery_mode: DeliveryMode
        +flags: u64
        +data~T~() Option~T~
        +reverse() UiMessage
    }

    class MessageDirection {
        <<enumeration>>
        ToWidget
        FromWidget
    }

    class RoutingStrategy {
        <<enumeration>>
        BubbleUp
        Direct
    }

    class DeliveryMode {
        <<enumeration>>
        FullCycle
        SyncOnly
    }

    UiMessage --> MessageDirection
    UiMessage --> RoutingStrategy
    UiMessage --> DeliveryMode
```

- `MessageDirection::ToWidget` — a request to change the widget's state.
- `MessageDirection::FromWidget` — the widget confirms a state change happened.  
  Widgets re-emit the same message reversed after processing, creating a feedback loop that listeners subscribe to.
- `DeliveryMode::SyncOnly` — the message is processed by widgets but never returned by `poll_message()`. Used when syncing UI state from data without creating response loops.

Sources: [fyrox-ui/src/message.rs:47-135](), [fyrox-ui/src/message.rs:184-211]()

### Message Routing

**Message delivery flow through the widget tree**

```mermaid
graph TD
    Q["Sender<UiMessage> (mpsc channel)"] --> UI["UserInterface processes queue"]
    UI --> Preview["preview_message() called on registered widgets\n(WidgetMethodsRegistry::preview_message set)"]
    Preview --> Deliver["handle_routed_message() on destination"]
    Deliver --> Strategy{"routing_strategy?"}
    Strategy -->|"BubbleUp"| Parent["handle_routed_message() on parent"]
    Parent --> Root{"reached root?"}
    Root -->|"No"| Parent
    Root -->|"Yes"| Poll["Available via poll_message()"]
    Strategy -->|"Direct"| Poll
    Poll -->|"DeliveryMode::FullCycle"| App["Application code polls UiMessage"]
    Poll -->|"DeliveryMode::SyncOnly"| Discard["Never returned to caller"]
```

Sources: [fyrox-ui/src/message.rs:111-135](), [fyrox-ui/src/lib.rs:70-79]()

### Common Message Enums

Each widget module defines its own message enum implementing `MessageData`:

| Enum | Module | Purpose |
|------|--------|---------|
| `WidgetMessage` | `widget` | Universal — resize, move, focus, drag, visibility, etc. |
| `ButtonMessage` | `button` | `Click` |
| `TextMessage` | `text` | Text content, font, wrap, alignment, shadow |
| `TextBoxMessage` | `text_box` | Caret, selection, commit mode, editable |
| `NumericUpDownMessage<T>` | `numeric` | Value, min, max, step, precision |
| `WindowMessage` | `window` | Open, close, move, resize, minimize |
| `ScrollBarMessage` | `scroll_bar` | Value changes |
| `ListViewMessage` | `list_view` | Selection changes |

The `WidgetMessage` enum alone covers over 40 variants handling all base interaction events (mouse, keyboard, drag-and-drop, z-order, alignment, transforms, tooltips, context menus).

Sources: [fyrox-ui/src/widget.rs:91-452](), [fyrox-ui/src/text.rs:47-75](), [fyrox-ui/src/text_box.rs:67-84](), [fyrox-ui/src/numeric.rs:107-124]()

## Widget System

### Widget Creation Pattern

Every widget is constructed via a builder struct (e.g., `ButtonBuilder`, `TextBoxBuilder`, `GridBuilder`). All builders accept a `WidgetBuilder` as their first argument to configure the common `Widget` base fields. The final `.build(&mut ctx)` call adds the widget to the `WidgetPool` and returns a typed `Handle`.

**Widget builder pattern**

```mermaid
graph LR
    WB["WidgetBuilder\n.with_name()\n.with_margin()\n.with_visibility()\netc."] --> SB["Widget-specific Builder\ne.g. ButtonBuilder\n.with_text()\n.with_content()"]
    SB --> BC["BuildContext\n(&mut UserInterface)"]
    BC --> H["Handle<SpecificWidgetType>"]
    H --> Pool["WidgetPool (nodes)"]
```

Sources: [fyrox-ui/src/build.rs:35-130](), [fyrox-ui/src/lib.rs:174-186]()

### Widget Categories

`fyrox-ui` ships 35+ widget types organized into three functional categories. Detailed coverage is in page [4.2]().

**Module-to-widget mapping**

```mermaid
graph TD
    Containers["Containers (layout)"] --> stack_panel["stack_panel::StackPanel"]
    Containers --> grid["grid::Grid"]
    Containers --> canvas["canvas::Canvas"]
    Containers --> wrap_panel["wrap_panel::WrapPanel"]
    Containers --> window["window::Window"]
    Containers --> scroll_viewer["scroll_viewer::ScrollViewer"]
    Containers --> tab_control["tab_control::TabControl"]
    Containers --> expander["expander::Expander"]
    Containers --> dock["dock::DockingManager"]
    Containers --> tree["tree::Tree"]
    Containers --> screen["screen::Screen"]

    Controls["Controls (interactive)"] --> button["button::Button"]
    Controls --> text_box["text_box::TextBox"]
    Controls --> check_box["check_box::CheckBox"]
    Controls --> scroll_bar["scroll_bar::ScrollBar"]
    Controls --> list_view["list_view::ListView"]
    Controls --> dropdown_list["dropdown_list::DropdownList"]
    Controls --> numeric["numeric::NumericUpDown<T>"]
    Controls --> curve["curve::CurveEditor"]
    Controls --> inspector["inspector::Inspector"]

    Visual["Visual (display)"] --> text["text::Text"]
    Visual --> image["image::Image"]
    Visual --> vector_image["vector_image::VectorImage"]
    Visual --> progress_bar["progress_bar::ProgressBar"]
    Visual --> border["border::Border"]
    Visual --> decorator["decorator::Decorator"]
```

Sources: [fyrox-ui/src/lib.rs:91-157]()

## Layout System

Layout runs in two passes driven by `UserInterface`. When a widget's layout-affecting property changes, the widget emits a `LayoutEvent::MeasurementInvalidated` or `LayoutEvent::ArrangementInvalidated` via `layout_events_sender`, causing a re-layout on the next update.

**Two-pass layout flow**

```mermaid
graph LR
    Dirty["LayoutEvent received\n(MeasurementInvalidated\nor ArrangementInvalidated)"] --> Measure["Measurement pass:\nui.measure_node(handle, available_size)\n→ Control::measure_override()"]
    Measure --> DS["Widget::desired_size set"]
    DS --> Arrange["Arrangement pass:\nui.arrange_node(handle, final_rect)\n→ Control::arrange_override()"]
    Arrange --> FP["Widget::actual_local_position\nand actual_size set"]
    FP --> Draw["Draw pass:\nControl::draw(&mut DrawingContext)"]
```

Each `Control::measure_override` recursively calls `ui.measure_node(child, ...)` on its children and returns the desired size. `Control::arrange_override` recursively calls `ui.arrange_node(child, final_rect)` and returns the actual size used.

Specialized container widgets implement their own layout logic:

| Widget | Layout strategy |
|--------|----------------|
| `StackPanel` | Linear sequence along `Orientation` axis |
| `Grid` | Row/column grid with `SizeMode::Strict`, `Stretch`, or `Auto` |
| `Canvas` | Absolute positioning via `Widget::desired_local_position` |
| `WrapPanel` | Linear with wrapping to next row/column |
| `ScrollPanel` | Infinite layout with a viewport offset |

Sources: [fyrox-ui/src/lib.rs:611-618](), [fyrox-ui/src/control.rs:180-350](), [fyrox-ui/src/widget.rs:1166-1295]()

## Common Patterns

### Application Main Loop

```mermaid
graph TD
    Init["UserInterface::new(screen_size)"] --> Build["Build widgets via\nWidgetBuilder / SpecificBuilder\n.build(&mut ui.build_ctx())"]
    Build --> Loop["Per-frame loop"]
    Loop --> OsEvents["Feed OS events:\nui.process_os_event(&OsEvent)"]
    OsEvents --> Update["ui.update(dt, window_size, dt, ...)"]
    Update --> Draw["Renderer consumes\nui.draw() -> &DrawingContext"]
    Draw --> Poll["while let Some(msg) = ui.poll_message()"]
    Poll --> React["Match msg.data::<MyMessage>()\nSend new messages back to UI"]
    React --> Loop
```

Sources: [fyrox-ui/src/lib.rs:159-191]()

### Widget Composition

Complex widgets are assembled from simpler ones inside their builder's `.build()` method using `BuildContext`. The composed child handles are stored in the parent widget's fields.

**Composition example (Button internals)**

```mermaid
graph TD
    Button["Button (struct)"] --> decorator["decorator: Handle<Decorator>"]
    decorator --> Decorator["Decorator (UiNode)"]
    Decorator --> Border["Border (UiNode)"]
    Border --> content["content: Handle<UiNode>\n(Text or any child)"]
```

Sources: [fyrox-ui/src/button.rs](), [fyrox-ui/src/border.rs](), [fyrox-ui/src/decorator.rs]()

### Shared Widget Resources

Context menus and tooltips are attached as `Option<RcUiNodeHandle>` on `Widget`. `RcUiNodeHandle` uses `Arc<Mutex<...>>` internally so a single popup widget can be shared across many items. Dropping the last `RcUiNodeHandle` automatically deletes the widget.

Sources: [fyrox-ui/src/lib.rs:367-450](), [fyrox-ui/src/widget.rs:633-636]()

## Styling

Widgets are styled via `Brush` values on `Widget::background` and `Widget::foreground` (both `InheritableVariable<StyledProperty<Brush>>`). The `StyleResource` (a shared `Style` map) provides theme-level defaults that widgets inherit when no explicit brush is set. A widget-level `style: Option<StyleResource>` field can override the global style for individual subtrees.

The `WidgetMessage::Style(StyleResource)` message broadcasts a new style to a widget and its subtree.

For text rendering, `FormattedText` handles font rasterization, `WrapMode` (`NoWrap`, `Letter`, `Word`), horizontal/vertical alignment, shadow effects, and optional BBCode-markup-driven `RunSet` for rich inline styles.

Sources: [fyrox-ui/src/widget.rs:568-617](), [fyrox-ui/src/formatted_text.rs:259-308](), [fyrox-ui/src/widget.rs:447]()

## Drawing Pipeline

`DrawingContext` accumulates `Command` records during the draw pass. Each `Command` contains:

- `clip_bounds` — scissor rectangle (screen space)
- `brush` — fill color or gradient
- `texture` — `CommandTexture::None`, `Texture(TextureResource)`, or `Font { font, height, page_index }`
- `triangles` — index range into a shared triangle buffer
- `material` — `MaterialResource` (defaults to `widget.shader`)
- `transform` — `Matrix3<f32>` applied at draw time

The widget shader is defined in `fyrox-material/src/shader/standard/widget.shader` and runs in the `Forward` pass only (GBuffer and shadow passes are disabled).

Sources: [fyrox-ui/src/draw.rs:130-144](), [fyrox-ui/src/draw.rs:62-70](), [fyrox-material/src/shader/standard/widget.shader:1-20]()

## Widget Reference Summary

Detailed widget documentation is in page [4.2](). A condensed reference:

### Container Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `StackPanel` | `stack_panel` | Linear sequence, `Orientation::Vertical/Horizontal` |
| `Grid` | `grid` | Row/column layout, `SizeMode` per row/column |
| `Canvas` | `canvas` | Absolute positioning, infinite bounds |
| `WrapPanel` | `wrap_panel` | Linear with line-wrap overflow |
| `Window` | `window` | Draggable, resizable, closeable panel |
| `TabControl` | `tab_control` | Tabbed panel switcher |
| `ScrollViewer` | `scroll_viewer` | `ScrollPanel` + two `ScrollBar`s |
| `ScrollPanel` | `scroll_panel` | Offset-based viewport |
| `Popup` | `popup` | Locks input to content while open |
| `Expander` | `expander` | Accordion-style collapsible section |
| `DockingManager` | `dock` | Dockable `Window`s |
| `Tree` | `tree` | Hierarchical expandable list |
| `Screen` | `screen` | Always fills screen bounds |

Sources: [fyrox-ui/src/lib.rs:91-119]()

### Control Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `Button` | `button` | Emits `ButtonMessage::Click` |
| `TextBox` | `text_box` | Editable text, `TextCommitMode`, character filters |
| `CheckBox` | `check_box` | Three-state toggle |
| `ScrollBar` | `scroll_bar` | Value slider with `min`/`max`/`step` |
| `NumericUpDown<T>` | `numeric` | Generic numeric field, increment buttons, drag |
| `DropdownList` | `dropdown_list` | Selection list in a `Popup` |
| `ListView` | `list_view` | Scrollable item list, selection |
| `CurveEditor` | `curve` | Parametric curve editing |
| `Inspector` | `inspector` | Auto-generated property editor |
| `FileBrowser` | `file_browser` | File system tree view |
| `BitField<T>` | `bit` | Visual bit-toggle for integer types |

Sources: [fyrox-ui/src/lib.rs:140-157]()

### Visual Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `Text` | `text` | `FormattedText`-backed label, BBCode support |
| `Image` | `image` | `TextureResource` display |
| `VectorImage` | `vector_image` | Primitive shape rendering |
| `ProgressBar` | `progress_bar` | Fill bar `0.0..=1.0` |
| `Border` | `border` | Configurable stroke border around one child |
| `Decorator` | `decorator` | State-based brush switching (normal/hover/pressed) |
| `NinePatch` | `nine_patch` | Nine-slice texture scaling |

Sources: [fyrox-ui/src/lib.rs:121-135]()

## Integration with Fyrox Engine

The UI system integrates with the broader Fyrox Engine architecture:

```mermaid
graph TD
    subgraph "Fyrox Engine Integration"
        Engine["Fyrox Engine"] --> FyroxUI["UI System"]
        Engine --> Scene["Scene System"]
        Engine --> Rendering["Rendering System"]
        
        FyroxUI --> UINodes["UI Nodes"]
        FyroxUI --> DrawCommands["Draw Commands"]
        
        DrawCommands --> Rendering
        
        GameLogic["Game Logic"] --> FyroxUI
        EditorTools["Editor Tools"] --> FyroxUI
    end
```

Sources: [fyrox-ui/src/lib.rs:204-206](), [fyrox-graph/src/lib.rs:471-506]()

The UI system serves as both an in-game UI solution for games built with Fyrox and as the foundation for the engine's own editor tools.

---

# Page: Core UI Framework

# Core UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/inspector/editors/spritesheet/mod.rs
- fyrox-material/src/shader/standard/widget.shader
- fyrox-ui/src/bit.rs
- fyrox-ui/src/border.rs
- fyrox-ui/src/build.rs
- fyrox-ui/src/control.rs
- fyrox-ui/src/draw.rs
- fyrox-ui/src/formatted_text.rs
- fyrox-ui/src/formatted_text/run.rs
- fyrox-ui/src/inspector/editors/color.rs
- fyrox-ui/src/inspector/editors/numeric.rs
- fyrox-ui/src/inspector/editors/quat.rs
- fyrox-ui/src/inspector/editors/range.rs
- fyrox-ui/src/inspector/editors/rect.rs
- fyrox-ui/src/inspector/editors/texture_slice.rs
- fyrox-ui/src/inspector/editors/vec.rs
- fyrox-ui/src/lib.rs
- fyrox-ui/src/message.rs
- fyrox-ui/src/nine_patch.rs
- fyrox-ui/src/numeric.rs
- fyrox-ui/src/progress_bar.rs
- fyrox-ui/src/range.rs
- fyrox-ui/src/rect.rs
- fyrox-ui/src/text.rs
- fyrox-ui/src/text_box.rs
- fyrox-ui/src/vec.rs
- fyrox-ui/src/widget.rs

</details>



The Core UI Framework in Fyrox provides a comprehensive foundation for creating user interfaces. It's a stateful, retained mode UI system that is graphics API-agnostic, featuring a rich set of widgets, layout capabilities, and a message-based architecture for handling user interaction.

For information about specific UI widgets, see [UI Widgets](#4.2). For rendering details, see [Rendering System](#5).

## Fundamental Concepts

The Fyrox UI system is built around several key concepts that differentiate it from other UI frameworks:

```mermaid
graph TD
    subgraph "Core Concepts"
        A["Stateful Architecture"] --> B["Node-based Hierarchy"]
        A --> C["Message-based Communication"]
        B --> D["Composition"]
        C --> E["Routing Strategies"]
    end
```

Sources: [fyrox-ui/src/lib.rs:20-120](). [fyrox-ui/src/message.rs:20-180]()

### Stateful UI

Unlike immediate-mode UIs that rebuild their state every frame, Fyrox uses a stateful approach where widgets persist across frames. This allows for more complex layouts and better performance for interactive applications.

```mermaid
flowchart LR
    subgraph "Immediate Mode"
        A1["Create"] --> B1["Draw"] --> C1["Destroy"]
        C1 -->|"Next Frame"| A1
    end
    
    subgraph "Stateful (Fyrox)"
        A2["Create"] --> B2["Update State"] --> C2["Draw"]
        C2 -->|"Next Frame"| B2
    end
```

Sources: [fyrox-ui/src/lib.rs:29-37]()

### Node-based Architecture

The UI is structured as a hierarchical tree of nodes, where each node represents a UI element:

```mermaid
classDiagram
    class UiNode {
        +handle: Handle~UiNode~
        +parent: Handle~UiNode~
        +children: Vec~Handle~UiNode~~
    }
    
    class Widget {
        +visibility: bool
        +background: Brush
        +desired_position: Vector2~f32~
        +width: f32
        +height: f32
    }
    
    class Control {
        <<interface>>
        +measure_override()
        +arrange_override()
        +handle_routed_message()
        +update()
        +draw()
    }
    
    UiNode --> Widget: contains
    Widget --|> Control: implements
```

Sources: [fyrox-ui/src/lib.rs:41-52](), [fyrox-ui/src/widget.rs:22-63]()

### Message Passing

Fyrox UI uses message passing for all communication between UI elements and the application:

```mermaid
sequenceDiagram
    participant App as Application
    participant UI as UserInterface
    participant Widget as Widget
    
    App->>UI: send_message(UiMessage)
    UI->>UI: queue message
    App->>UI: poll_message()
    UI-->>App: return message
    App->>App: handle message
    
    App->>UI: send_message(response)
    UI->>Widget: deliver message
    Widget->>Widget: handle_routed_message()
    Widget->>UI: send_message(notification)
    UI-->>App: poll_message()
```

Sources: [fyrox-ui/src/lib.rs:57-75](), [fyrox-ui/src/message.rs:225-264]()

## Core Architecture

The UI framework is structured around several key components that work together to create and manage the user interface:

```mermaid
classDiagram
    class UserInterface {
        +nodes: WidgetPool
        +root_canvas: Handle~UiNode~
        +message_sender: Sender~UiMessage~
        +message_receiver: Receiver~UiMessage~
        +build_ctx(): BuildContext
        +add_node(UiNode): Handle~UiNode~
        +send_message(UiMessage)
        +poll_message(): Option~UiMessage~
    }
    
    class WidgetPool {
        +spawn(): Handle~UiNode~
        +try_borrow(): Option<&T>
        +try_borrow_mut(): Option<&mut T>
    }
    
    class UiNode {
        +handle(): Handle~UiNode~
    }
    
    class BuildContext {
        +add_node(UiNode): Handle~UiNode~
        +register_constructor()
    }
    
    UserInterface --> WidgetPool: contains
    UserInterface -- BuildContext: creates
    WidgetPool --> UiNode: manages
```

Sources: [fyrox-ui/src/lib.rs:277-298](), [fyrox-ui/src/lib.rs:653-668]()

### UserInterface

The `UserInterface` is the central component that manages the entire UI system:

- Maintains the widget pool which stores all UI nodes
- Provides message sending and receiving capabilities
- Handles event processing from the OS
- Manages focus, picking, and capturing
- Coordinates layout and drawing operations

```mermaid
graph TD
    subgraph "UserInterface"
        A["Widget Pool"] --> B["Message System"]
        A --> C["Layout System"]
        A --> D["Drawing System"]
        B --> E["Message Routing"]
        C --> F["Measurement"]
        C --> G["Arrangement"]
        D --> H["Rendering"]
    end
```

Sources: [fyrox-ui/src/lib.rs:670-814]()

### Widget

`Widget` is the base struct embedded in every concrete widget type. All concrete widgets implement `Deref<Target = Widget>` so widget methods are directly accessible on any widget.

**Key `Widget` fields** (`fyrox-ui/src/widget.rs`)

| Field | Type | Purpose |
|---|---|---|
| `handle` | `Handle<UiNode>` | Self-reference; valid only when added to the UI |
| `parent` | `Handle<UiNode>` | Parent node in the hierarchy |
| `children` | `Vec<Handle<UiNode>>` | Child nodes |
| `desired_local_position` | `InheritableVariable<Vector2<f32>>` | Hint for layout position |
| `width`, `height` | `InheritableVariable<f32>` | Explicit size; `f32::NAN` = auto |
| `min_size`, `max_size` | `InheritableVariable<Vector2<f32>>` | Layout constraints |
| `background`, `foreground` | `InheritableVariable<StyledProperty<Brush>>` | Visual appearance |
| `horizontal_alignment`, `vertical_alignment` | `InheritableVariable<…>` | Alignment within parent |
| `margin` | `InheritableVariable<Thickness>` | Space around the widget |
| `visibility` | `InheritableVariable<bool>` | Local visibility flag |
| `global_visibility` | `bool` | Computed visibility including parent chain |
| `z_index` | `InheritableVariable<usize>` | Drawing order within siblings |
| `opacity` | `InheritableVariable<Option<f32>>` | Transparency; `None` = fully opaque |
| `tab_index`, `tab_stop` | `InheritableVariable<…>` | Keyboard Tab navigation |
| `clip_to_bounds` | `InheritableVariable<bool>` | Clip children to widget's bounds |
| `layout_transform`, `render_transform` | `Matrix3<f32>` | Additional transforms |
| `visual_transform` | `Matrix3<f32>` | Combined screen-space transform |
| `tooltip`, `context_menu` | `Option<RcUiNodeHandle>` | Associated popup widgets (ref-counted) |
| `preview_messages`, `handle_os_events`, `need_update` | `bool` | Opt-in flags for extra callbacks |

Sources: [fyrox-ui/src/widget.rs:541-680]()

### Control

The `Control` trait defines the behavior all UI widgets must implement. It extends `BaseControl`, `Deref<Target = Widget>`, `Reflect`, `Visit`, and `ComponentProvider`.

**`Control` trait methods** (`fyrox-ui/src/control.rs`)

```mermaid
classDiagram
    class Control {
        <<trait>>
        +measure_override(ui, available_size: Vector2~f32~): Vector2~f32~
        +arrange_override(ui, final_size: Vector2~f32~): Vector2~f32~
        +handle_routed_message(ui: &mut UserInterface, message: &mut UiMessage)
        +preview_message(ui, message: &mut UiMessage)
        +draw(drawing_context: &mut DrawingContext)
        +post_draw(drawing_context: &mut DrawingContext)
        +update(dt: f32, ui: &mut UserInterface)
        +handle_os_event(self_handle, ui, event: &OsEvent)
        +on_remove(sender: &Sender~UiMessage~)
        +accepts_drop(widget, ui): bool
        +summary(): String
    }

    class BaseControl {
        <<trait>>
        +clone_boxed(): Box~dyn Control~
        +type_name(): &str
        +id(): Uuid
        +self_size(): usize
    }

    Control --|> BaseControl
```

The only method that **must** be implemented is `handle_routed_message`. All others have default no-op implementations. The `control_trait_proxy_impls!` macro reduces boilerplate when composing widgets.

Sources: [fyrox-ui/src/control.rs:156-350](), [fyrox-ui/src/control.rs:43-77](), [fyrox-ui/src/control.rs:79-154]()

## Message System

The message system enables all communication between widgets and the application. Every state change is expressed as a `UiMessage` flowing through the system.

**`UiMessage` struct fields and related types** (`fyrox-ui/src/message.rs`)

```mermaid
classDiagram
    class UiMessage {
        +handled: Cell~bool~
        +data: Box~dyn MessageData~
        +destination: Handle~UiNode~
        +direction: MessageDirection
        +routing_strategy: RoutingStrategy
        +delivery_mode: DeliveryMode
        +flags: u64
        +data~T~(): Option~&T~
        +reverse(): UiMessage
        +data_from~T~(): Option~&T~
        +data_for~T~(): Option~&T~
    }

    class MessageData {
        <<trait>>
        +need_perform_layout(): bool
    }

    class MessageDirection {
        <<enumeration>>
        +ToWidget
        +FromWidget
    }

    class RoutingStrategy {
        <<enumeration>>
        +BubbleUp
        +Direct
    }

    class DeliveryMode {
        <<enumeration>>
        +FullCycle
        +SyncOnly
    }

    UiMessage --> MessageDirection
    UiMessage --> RoutingStrategy
    UiMessage --> DeliveryMode
    UiMessage --> MessageData
```

Sources: [fyrox-ui/src/message.rs:183-211](), [fyrox-ui/src/message.rs:99-135]()

### Message Direction

Messages can flow in two directions:

- `ToWidget`: A request sent from the application (or another widget) to a widget, asking it to change state.
- `FromWidget`: A notification that a widget emits after actually applying a change.

Widgets typically check a message's direction and only respond when appropriate. When a widget receives a `ToWidget` message and applies the change, it re-sends the same message with the direction reversed (`FromWidget`) so external listeners can react. This pattern prevents infinite loops and decouples UI state from business logic.

Sources: [fyrox-ui/src/message.rs:46-63]()

### Routing Strategies

Two routing strategies define how messages propagate through the widget tree:

1. **`BubbleUp`** (default): The message is first delivered to `destination`, then propagated upward to each ancestor until the root. All ancestors along the path call `handle_routed_message`.
2. **`Direct`**: The message is delivered only to `destination` and does not propagate.

**BubbleUp vs Direct routing** (`RoutingStrategy` enum)

```mermaid
graph TD
    subgraph "BubbleUp"
        R1["Root"] <--|"3: bubbles up"| P1["Parent"]
        P1 <--|"2: bubbles up"| T1["destination widget"]
        T1 -.->|"1: delivered here"| T1
    end

    subgraph "Direct"
        R2["Root"]
        P2["Parent"]
        T2["destination widget"]
        R2 --- P2 --- T2
        T2 -.->|"delivered only here"| T2
    end
```

Sources: [fyrox-ui/src/message.rs:110-118](), [fyrox-ui/src/lib.rs:74-80]()

### Delivery Mode

`DeliveryMode` controls whether a processed message is returned to the caller of `poll_message`:

| Mode | Behavior |
|---|---|
| `FullCycle` (default) | Message is processed by widgets **and** returned via `poll_message` |
| `SyncOnly` | Message is processed by widgets only; never surfaces to the application |

`SyncOnly` is used to break synchronization loops when the UI state is being synced to external data.

Sources: [fyrox-ui/src/message.rs:121-135]()

## Message Processing

**Message lifecycle inside `UserInterface`**

```mermaid
flowchart TD
    A["App: ui.send_message(msg)"] --> B["Enqueued in internal mpsc channel"]
    B --> C["ui.update() dequeues message"]
    C --> D{"delivery_mode == SyncOnly?"}
    D -->|"Yes"| E["Routed to widgets only"]
    D -->|"No"| F["Routed to widgets AND enqueued for poll_message"]
    E --> G["preview_message called on registered widgets"]
    F --> G
    G --> H["handle_routed_message called on destination"]
    H --> I{"routing_strategy == BubbleUp?"}
    I -->|"Yes"| J["Repeat for each parent up to root"]
    I -->|"No"| K["Done"]
    J --> K
    K --> L["App: ui.poll_message() returns message (if FullCycle)"]
```

Sources: [fyrox-ui/src/lib.rs:57-80](), [fyrox-ui/src/message.rs:121-135]()

## Building UIs

Every widget has a corresponding `*Builder` struct that accepts a `WidgetBuilder` base and additional widget-specific options. All builders call `.build(&mut BuildContext)` to add the widget to the UI node pool and return a typed `Handle`.

**Builder pattern and `BuildContext`** (`fyrox-ui/src/build.rs`)

```mermaid
classDiagram
    class BuildContext {
        +add_node(node: UiNode): Handle~UiNode~
        +push_picking_restriction(entry: RestrictionEntry)
        +pop_picking_restriction()
        +sender(): Sender~UiMessage~
        +default_font(): FontResource
        +style(): StyleResource
    }

    class WidgetBuilder {
        +with_width(f32): Self
        +with_height(f32): Self
        +with_min_size(Vector2): Self
        +with_max_size(Vector2): Self
        +with_background(StyledProperty~Brush~): Self
        +with_foreground(StyledProperty~Brush~): Self
        +with_child(Handle~UiNode~): Self
        +with_children(Vec): Self
        +with_margin(Thickness): Self
        +with_visibility(bool): Self
        +with_name(str): Self
        +with_tooltip(RcUiNodeHandle): Self
        +with_context_menu(RcUiNodeHandle): Self
        +build(BuildContext): Widget
    }

    class UserInterface {
        +build_ctx(): &mut BuildContext
    }

    UserInterface --> BuildContext: "exposes via build_ctx()"
    WidgetBuilder --> BuildContext: "used inside build()"
```

`BuildContext` is a wrapper around `&mut UserInterface` that scopes direct mutation to build time only. At runtime, state changes must go through message passing.

Sources: [fyrox-ui/src/build.rs:35-180](), [fyrox-ui/src/widget.rs:730-950]()

## Layout System

The layout system determines the size and position of widgets through a two-phase process:

```mermaid
sequenceDiagram
    participant UI as UserInterface
    participant Parent as Parent Widget
    participant Child as Child Widget
    
    UI->>Parent: measure_override(available_size)
    Parent->>Child: measure_override(child_available_size)
    Child-->>Parent: return desired_size
    Parent-->>UI: return desired_size
    
    UI->>Parent: arrange_override(final_size)
    Parent->>Child: arrange_override(child_final_size)
    Child-->>Parent: apply layout and return actual_size
    Parent-->>UI: apply layout and return actual_size
```

1. **Measure Pass**: Each widget determines its desired size given the available space.
2. **Arrange Pass**: Each widget positions its children within its final allocated space.

The system supports properties like:
- `HorizontalAlignment` and `VerticalAlignment` for positioning
- `Margin` for spacing
- Minimum and maximum size constraints

Sources: [fyrox-ui/src/widget.rs:115-367](), [fyrox-ui/src/alignment.rs:22-49]()

## Drawing System

Each widget's `draw` method receives a `DrawingContext` and pushes geometry commands into it. The renderer later consumes these commands.

**`DrawingContext` and `Command` types** (`fyrox-ui/src/draw.rs`)

```mermaid
classDiagram
    class DrawingContext {
        +push_rect_filled(rect, tex_coords)
        +push_rect(rect, thickness)
        +push_circle_filled(origin, radius, segments, color)
        +push_rounded_rect(rect, corner_radius, segments, brush)
        +draw_text(clip_bounds, position, formatted_text)
        +commit(clip_bounds, brush, texture, material)
        +transform_stack: TransformStack
        +vertex_buffer: Vec~Vertex~
        +triangle_buffer: Vec~TriangleDefinition~
        +commands: Vec~Command~
    }

    class Command {
        +clip_bounds: Rect~f32~
        +bounds: Rect~f32~
        +brush: Brush
        +texture: CommandTexture
        +triangles: Range~usize~
        +material: MaterialResource
        +opacity: f32
        +clipping_geometry: Option~ClippingGeometry~
        +transform: Matrix3~f32~
    }

    class CommandTexture {
        <<enumeration>>
        +None
        +Texture(TextureResource)
        +Font(font, height, page_index)
    }

    class Vertex {
        +pos: Vector2~f32~
        +tex_coord: Vector2~f32~
        +color: Color
    }

    DrawingContext --> Command: "commits into"
    DrawingContext --> Vertex: "accumulates"
    Command --> CommandTexture
```

The `Draw` trait provides primitive methods (`push_vertex`, `push_triangle`, `push_rect_filled`, `push_line`, etc.) implemented by both `DrawingContext` and `ClippingGeometry`.

Sources: [fyrox-ui/src/draw.rs:43-144](), [fyrox-ui/src/draw.rs:146-500]()

### Widget Shader

All UI rendering uses the standard widget shader defined at `fyrox-material/src/shader/standard/widget.shader`. It runs only in the `Forward` pass (shadow and GBuffer passes are disabled). Key shader resources:

| Resource | Kind | Purpose |
|---|---|---|
| `fyrox_widgetTexture` | `Sampler2D` | The widget's texture (defaults to white) |
| `fyrox_widgetData` | `PropertyGroup` | Per-widget uniform data |

The vertex shader applies a model-view-projection transform; the fragment shader samples the texture and multiplies by the vertex color to support solid colors, gradients, and textured widgets with the same pipeline.

Sources: [fyrox-material/src/shader/standard/widget.shader:1-80]()

## Widget Types

Fyrox includes a wide variety of widgets for different purposes:

```mermaid
graph TD
    subgraph "Container Widgets"
        Canvas["Canvas"]
        StackPanel["StackPanel"]
        WrapPanel["WrapPanel"]
        Grid["Grid"]
        ScrollViewer["ScrollViewer"]
        Window["Window"]
        TabControl["TabControl"]
    end
    
    subgraph "Control Widgets"
        Button["Button"]
        CheckBox["CheckBox"]
        TextBox["TextBox"]
        ScrollBar["ScrollBar"]
        NumericUpDown["NumericUpDown"]
        ListView["ListView"]
        DropdownList["DropdownList"]
    end
    
    subgraph "Visual Widgets"
        Text["Text"]
        Image["Image"]
        VectorImage["VectorImage"]
        ProgressBar["ProgressBar"]
        Decorator["Decorator"]
        Border["Border"]
    end
```

Sources: [fyrox-ui/src/lib.rs:91-156]()

## FormattedText and Rich Text

`FormattedText` in `fyrox-ui/src/formatted_text.rs` is the engine's text layout engine. It is used internally by `Text`, `TextBox`, and any widget that renders text. It converts a string of characters into positioned `TextGlyph` entries organized into `TextLine` rows.

**`FormattedText` key fields**

| Field | Purpose |
|---|---|
| `text: Vec<char>` | The raw character sequence |
| `font: Option<FontResource>` | Font used for rendering |
| `font_size: StyledProperty<f32>` | Rendered font size |
| `lines: Vec<TextLine>` | Computed line layout |
| `glyphs: Vec<TextGlyph>` | Per-glyph screen bounds and UV coords |
| `wrap: WrapMode` | `NoWrap`, `Letter`, or `Word` |
| `horizontal_alignment`, `vertical_alignment` | Text block alignment |
| `shadow`, `shadow_brush`, `shadow_dilation`, `shadow_offset` | Drop shadow options |
| `runs: RunSet` | Per-character style overrides (font, size, brush, shadow) |
| `trim_text` | Whether to add ellipsis to overflowing lines |
| `padding: Thickness` | Internal padding |

`FormattedTextBuilder` provides a fluent API for constructing `FormattedText` instances.

**Text layout pipeline**

```mermaid
flowchart LR
    A["raw text: Vec~char~"] --> B["wrap pass (WrapMode)"]
    B --> C["Vec~TextLine~ with begin/end indices"]
    C --> D["glyph pass (font atlas lookup)"]
    D --> E["Vec~TextGlyph~ with Rect + UV coords"]
    E --> F["DrawingContext.draw_text()"]
    F --> G["Command with CommandTexture::Font"]
```

Sources: [fyrox-ui/src/formatted_text.rs:259-308](), [fyrox-ui/src/formatted_text.rs:310-700]()

### BBCode Rich Text

The `bbcode` module (re-exported as `pub use bbcode::*` from `lib.rs`) parses a BBCode-like markup syntax and populates a `RunSet` on `FormattedText`. This enables per-span font, size, color, and shadow overrides within a single text widget.

`TextMessage::BBCode(String)` can be sent to a `Text` widget to set text with inline markup. `TextMessage::Runs(RunSet)` can be sent to apply an arbitrary `RunSet` computed externally.

Sources: [fyrox-ui/src/lib.rs:223](), [fyrox-ui/src/text.rs:47-75](), [fyrox-ui/src/formatted_text/run.rs:1-50]()

## Inspector Widget

The `Inspector` widget and property editor framework are covered in detail on page 4.3. In brief, `Inspector` uses `InspectorContext` to drive a set of `PropertyEditorDefinition` implementations that map Rust types (via `TypeId`) to UI sub-widgets. The framework lives in `fyrox-ui/src/inspector/`.

## Summary

The Fyrox UI Framework provides a robust foundation for building complex, interactive user interfaces. Its stateful, retained mode architecture with a message-based communication system makes it well-suited for game development and other real-time applications. The comprehensive widget set, powerful layout system, and flexible drawing capabilities enable developers to create rich UIs while maintaining good performance.

Sources: [fyrox-ui/src/lib.rs:21-191]()

---

# Page: UI Widgets

# UI Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/inspector/editors/spritesheet/mod.rs
- fyrox-ui/src/bit.rs
- fyrox-ui/src/button.rs
- fyrox-ui/src/check_box.rs
- fyrox-ui/src/decorator.rs
- fyrox-ui/src/dropdown_list.rs
- fyrox-ui/src/expander.rs
- fyrox-ui/src/grid.rs
- fyrox-ui/src/image.rs
- fyrox-ui/src/inspector/editors/color.rs
- fyrox-ui/src/inspector/editors/numeric.rs
- fyrox-ui/src/inspector/editors/quat.rs
- fyrox-ui/src/inspector/editors/range.rs
- fyrox-ui/src/inspector/editors/rect.rs
- fyrox-ui/src/inspector/editors/texture_slice.rs
- fyrox-ui/src/inspector/editors/vec.rs
- fyrox-ui/src/list_view.rs
- fyrox-ui/src/menu.rs
- fyrox-ui/src/message.rs
- fyrox-ui/src/nine_patch.rs
- fyrox-ui/src/numeric.rs
- fyrox-ui/src/popup.rs
- fyrox-ui/src/progress_bar.rs
- fyrox-ui/src/range.rs
- fyrox-ui/src/rect.rs
- fyrox-ui/src/screen.rs
- fyrox-ui/src/scroll_bar.rs
- fyrox-ui/src/scroll_panel.rs
- fyrox-ui/src/scroll_viewer.rs
- fyrox-ui/src/searchbar.rs
- fyrox-ui/src/stack_panel.rs
- fyrox-ui/src/tab_control.rs
- fyrox-ui/src/tree.rs
- fyrox-ui/src/vec.rs
- fyrox-ui/src/vector_image.rs
- fyrox-ui/src/window.rs
- fyrox-ui/src/wrap_panel.rs

</details>



This page provides an overview of the UI widgets available in the Fyrox Engine, their purposes, and how to use them. Fyrox offers a rich set of UI widgets for building complex user interfaces in your games and applications. For information about the core UI framework and architecture, see [Core UI Framework](#4.1).

## Widget Overview

The Fyrox UI system is a retained-mode, graphics API-agnostic UI library with a comprehensive set of built-in widgets. These widgets are organized into three primary categories based on their function:

```mermaid
graph TD
    subgraph "UI Widgets Categories"
        Containers["Container Widgets"]
        Visual["Visual Widgets"]
        Controls["Control Widgets"]
    end
    
    Containers --> |"Examples"| ContainerExamples["Panel, Window, Canvas,\nTabControl, Menu"]
    Visual --> |"Examples"| VisualExamples["Text, Image, VectorImage,\nProgressBar, Border"]
    Controls --> |"Examples"| ControlExamples["Button, TextBox, CheckBox,\nDropdownList, ScrollBar"]
```

Sources: [fyrox-ui/src/lib.rs:82-156]()

## Widget Architecture

All widgets in Fyrox are based on a common architecture and inherit from the base `Widget` class. The widget system uses a component-based approach with message passing for communication.

```mermaid
classDiagram
    class Widget {
        +handle: Handle~UiNode~
        +parent: Handle~UiNode~
        +children: Vec~Handle~UiNode~~
        +desired_position: Vector2~f32~
        +width, height: f32
        +visibility: bool
        +background, foreground: Brush
    }
    
    class Control {
        <<interface>>
        +measure_override(available_size)
        +arrange_override(final_size)
        +handle_routed_message(message)
        +update(dt)
        +draw(drawing_context)
    }
    
    class UiMessage {
        +data: MessageData
        +destination: Handle~UiNode~
        +direction: MessageDirection
        +routing_strategy: RoutingStrategy
    }
    
    Widget ..|> Control
    Control -- UiMessage : processes
```

Sources: [fyrox-ui/src/widget.rs:22-86](), [fyrox-ui/src/message.rs:21-224]()

### Message Passing

Fyrox UI uses a message-passing mechanism for widget communication. Messages flow through the widget hierarchy, allowing both direct manipulation and response to user actions.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant UI as "UserInterface"
    participant Widget as "Widget"
    participant Parent as "Parent Widget"
    
    App->>UI: send_message(WidgetMessage)
    UI->>Widget: route_message()
    Widget->>Widget: handle_routed_message()
    
    alt Bubble Routing Strategy
        Widget->>Parent: bubble message up
        Parent->>Parent: handle_routed_message()
    end
    
    Widget-->>UI: send_message(response)
    UI-->>App: poll_message() → response
```

Sources: [fyrox-ui/src/message.rs:96-148](), [fyrox-ui/src/message.rs:215-287]()

## Container Widgets

Container widgets hold and arrange other widgets, providing layout and structural organization.

### Stack Panel

Arranges widgets in a linear fashion, either vertically or horizontally.

```rust
StackPanelBuilder::new(WidgetBuilder::new())
    .with_orientation(Orientation::Vertical)
    .with_children(children)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/stack_panel.rs:1-100]()

### Grid

Arranges widgets in rows and columns with specific sizing constraints.

```rust
GridBuilder::new(WidgetBuilder::new())
    .with_columns(columns)
    .with_rows(rows)
    .with_children(children)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/lib.rs:95]()

### Canvas

Provides a free-form layout where you can place widgets at arbitrary positions.

Sources: [fyrox-ui/src/lib.rs:96]()

### Window

A container with a title bar, optional buttons (close, maximize, etc.), and draggable behavior.

```rust
WindowBuilder::new(WidgetBuilder::new())
    .with_title("Window Title")
    .with_content(content_widget)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/lib.rs:98-100]()

### Tab Control

Manages multiple tabs, showing only one tab's content at a time.

```rust
TabControlBuilder::new(WidgetBuilder::new())
    .with_tab(TabDefinition{
        header: header_widget,
        content: content_widget,
        can_be_closed: true,
        user_data: None
    })
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/tab_control.rs:192-356]()

### Menu and Menu Items

Creates menu systems like dropdown menus and context menus.

```rust
MenuBuilder::new(WidgetBuilder::new())
    .with_items(menu_items)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/menu.rs:195-245](), [fyrox-ui/src/menu.rs:454-735]()

### Popup

Creates popups that can lock input to their content.

```rust
PopupBuilder::new(WidgetBuilder::new())
    .with_content(content_widget)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/popup.rs:43-51]()

## Visual Widgets

Visual widgets provide feedback to the user without necessarily requiring direct interaction.

### Text

Displays text with options for font, size, alignment, and wrapping.

```rust
TextBuilder::new(WidgetBuilder::new())
    .with_text("Hello World")
    .with_font_size(16.0)
    .with_horizontal_text_alignment(HorizontalAlignment::Center)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/text.rs:49-75]()

### Image

Displays bitmap images.

Sources: [fyrox-ui/src/lib.rs:126]()

### Vector Image

Displays vector graphics rendered from primitive instructions.

Sources: [fyrox-ui/src/vector_image.rs:1-250]()

### Progress Bar

Shows a visual indicator of progress.

```rust
ProgressBarBuilder::new(WidgetBuilder::new())
    .with_progress(0.5) // 50% complete
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/progress_bar.rs:1-200]()

### Border

Provides a styled border around a child widget.

```rust
BorderBuilder::new(WidgetBuilder::new())
    .with_stroke_thickness(Thickness::uniform(1.0))
    .with_content(child_widget)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/border.rs:40-70]()

### Nine Patch

Splits an image into nine sections for resizable UI elements like frames and buttons.

```rust
NinePatchBuilder::new(WidgetBuilder::new())
    .with_texture(texture)
    .with_left_margin(10)
    .with_right_margin(10)
    .with_top_margin(10)
    .with_bottom_margin(10)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/nine_patch.rs:158-189]()

## Control Widgets

Control widgets allow users to interact with and input data into your application.

### Button

A clickable control that can contain other UI elements.

```rust
ButtonBuilder::new(WidgetBuilder::new())
    .with_text("Click Me")
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/button.rs:84-115]()

### TextBox

Allows text editing and input.

```rust
TextBoxBuilder::new(WidgetBuilder::new())
    .with_text("Initial text")
    .with_multiline(false)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/text_box.rs:215-395]()

### CheckBox

A toggleable control for binary choices.

```rust
CheckBoxBuilder::new(WidgetBuilder::new())
    .with_checked(false)
    .with_content(text_widget)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/check_box.rs:1-100]()

### Dropdown List

Displays a selected item with a dropdown list for selection.

```rust
DropdownListBuilder::new(WidgetBuilder::new())
    .with_items(list_items)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/dropdown_list.rs:26-150]()

### ListView

Displays a scrollable list of selectable items.

```rust
ListViewBuilder::new(WidgetBuilder::new())
    .with_items(list_items)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/list_view.rs:50-63]()

### ScrollBar

Provides scrolling capability for content that exceeds the view area.

```rust
ScrollBarBuilder::new(WidgetBuilder::new())
    .with_orientation(Orientation::Vertical)
    .build(&mut ui.build_ctx())
```

Sources: [fyrox-ui/src/scroll_bar.rs:55-71]()

### NumericUpDown

A control for numeric input with increment/decrement buttons.

Sources: [fyrox-ui/src/lib.rs:147]()

## Message Handling

Widgets in Fyrox communicate through a message system. Each widget defines message types for manipulating its state.

Here's how to handle a button click:

```rust
// Inside your update loop
while let Some(message) = ui.poll_message() {
    if let Some(ButtonMessage::Click) = message.data() {
        if message.destination() == button_handle {
            // Handle button click
        }
    }
}
```

The message system uses different routing strategies:

1. **Bubble**: Messages start at a widget and travel up the hierarchy
2. **Direct**: Messages are sent directly to the target widget

Sources: [fyrox-ui/src/lib.rs:76-80](), [fyrox-ui/src/message.rs:215-224]()

## Creating Custom Widgets

To create custom widgets, you typically need to implement the `Control` trait and define message types for your widget:

```mermaid
classDiagram
    class Widget {
        +base widget properties
    }
    
    class Control {
        <<trait>>
        +handle_routed_message()
        +measure_override()
        +arrange_override()
        +update()
        +draw()
    }
    
    class CustomWidget {
        +widget: Widget
        +custom_properties
        +handle_routed_message()
        +measure_override()
        +arrange_override()
    }
    
    Widget <|-- Control
    Control <|.. CustomWidget
```

Sources: [fyrox-ui/src/widget.rs:38-45](), [fyrox-graph/src/lib.rs:471-548]()

## Common Widget Features

### Layout System

Widgets use a two-pass layout system:

1. **Measure Pass**: Calculates desired size
2. **Arrange Pass**: Positions widgets based on available space

Layout properties include:

- **Horizontal/Vertical Alignment**
- **Margin**
- **Min/Max Size**
- **Width/Height**

Sources: [fyrox-ui/src/widget.rs:232-272]()

### Styling

Widgets can be styled with:

- **Background/Foreground Brushes**
- **Borders and Corner Radius**
- **Fonts and Text Properties**

```rust
// Styling a button
ButtonBuilder::new(
    WidgetBuilder::new()
        .with_foreground(Brush::Solid(Color::WHITE))
        .with_background(Brush::Solid(Color::BLUE))
)
```

Sources: [fyrox-ui/src/button.rs:139-151](), [fyrox-ui/src/decorator.rs:1-100]()

### Event Handling

The widget system handles various input events:

- **Mouse**: Click, hover, wheel, drag and drop
- **Keyboard**: Key presses, text input
- **Touch**: For mobile interfaces

Events are propagated through the widget hierarchy using the message system.

Sources: [fyrox-ui/src/widget.rs:86-148](), [fyrox-ui/src/message.rs:426-447]()

## Widget Lifecycle

Widgets go through several stages in their lifecycle:

```mermaid
flowchart LR
    Creation["Creation\nwith Builder"] --> Measure["Measure\nPass"]
    Measure --> Arrange["Arrange\nPass"]
    Arrange --> Update["Update\nLoop"]
    Update --> |"Events"| HandleMessages["Handle\nMessages"]
    HandleMessages --> Update
    Update --> |"Every Frame"| Draw["Draw"]
    Draw --> Update
    Update --> Disposal["Disposal"]
```

Sources: [fyrox-ui/src/lib.rs:159-191](), [fyrox-ui/src/draw.rs:140-180]()

## Example Usage

Here's a complete example of creating a simple UI with multiple widgets:

```rust
// Create the UI
let mut ui = UserInterface::new(Vector2::new(1024.0, 768.0));

// Create a window with a button
let window = WindowBuilder::new(WidgetBuilder::new())
    .with_title("Example Window")
    .with_content(
        ButtonBuilder::new(WidgetBuilder::new())
            .with_text("Click Me!")
            .build(&mut ui.build_ctx())
    )
    .build(&mut ui.build_ctx());

// Poll messages and respond to them
while let Some(message) = ui.poll_message() {
    if let Some(ButtonMessage::Click) = message.data() {
        println!("Button was clicked!");
    }
}
```

Sources: [fyrox-ui/src/lib.rs:160-187]()

## Performance Considerations

- **Avoid deep widget hierarchies**: Each widget adds overhead
- **Limit UI updates**: Only update when necessary
- **Reuse widget instances**: Creating new widgets is expensive
- **Use appropriate containers**: Stack Panel and Canvas are more efficient than Grid for simple layouts

Sources: [fyrox-ui/src/lib.rs:456-504]()

## Conclusion

The Fyrox UI Widgets system provides a comprehensive set of tools for building complex user interfaces. By understanding the widget categories, message system, and layout principles, you can create responsive and visually appealing UIs for your games and applications.

---

# Page: Inspector UI

# Inspector UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-ui/src/inspector/editors/array.rs
- fyrox-ui/src/inspector/editors/collection.rs
- fyrox-ui/src/inspector/editors/enumeration.rs
- fyrox-ui/src/inspector/editors/inherit.rs
- fyrox-ui/src/inspector/editors/inspectable.rs
- fyrox-ui/src/inspector/editors/mod.rs
- fyrox-ui/src/inspector/editors/refcell.rs
- fyrox-ui/src/inspector/editors/style.rs
- fyrox-ui/src/inspector/mod.rs

</details>



The Inspector UI system is a generic property-editing framework built on top of the fyrox-ui widget library. It provides a single `Inspector` widget that, given any `Reflect`-capable object and a registry of `PropertyEditorDefinition` implementations, builds a tree of input widgets — one per field — and translates widget messages back into typed `PropertyChanged` events that callers can apply to the underlying data.

This page covers the implementation in `fyrox-ui/src/inspector/`. For documentation on how the Fyrox scene editor uses this widget to display and edit selected scene nodes and assets, see the Inspector panel described in [2.3](). For the reflection traits (`Reflect`, `FieldRef`, `FieldMetadata`) that supply field data to the inspector, see [7.4](). For `InheritableVariable` semantics and prefab inheritance, see [7.5]().

---

## Core Concepts

The inspector does not know the concrete type of the object it edits. Instead it uses the `Reflect` trait to enumerate fields at runtime and delegates all widget creation, synchronization, and message translation to a per-type `PropertyEditorDefinition` registered in a `PropertyEditorDefinitionContainer`.

The workflow has three distinct phases:

| Phase | Method | Direction |
|---|---|---|
| Build | `create_instance` | Inspector → widget tree |
| Sync | `create_message` | Data → widget |
| Change | `translate_message` | Widget message → `PropertyChanged` |

---

## Key Types

### `Inspector`

Defined in [fyrox-ui/src/inspector/mod.rs:525-532]().

`Inspector` is a standard `Control`-implementing widget that owns an `InspectorContext`. It is inert on its own; all display logic is encoded in the context and in the editor widgets it contains. An inspector is built with `InspectorBuilder`, which accepts an `InspectorContext` created by `InspectorContext::from_object`.

### `InspectorContext`

Defined in [fyrox-ui/src/inspector/mod.rs:807-838]().

`InspectorContext` is the snapshot of the inspector's current object binding. It holds:

| Field | Type | Purpose |
|---|---|---|
| `stack_panel` | `Handle<StackPanel>` | Root container widget for all property rows |
| `entries` | `Vec<ContextEntry>` | One entry per visible field |
| `property_definitions` | `Arc<PropertyEditorDefinitionContainer>` | Registry of all known editors |
| `environment` | `Option<Arc<dyn InspectorEnvironment>>` | Opaque application-side context |
| `object_type_id` | `TypeId` | Type of the inspected object |
| `name_column_width` | `f32` | Width of the label column |
| `has_parent_object` | `bool` | Controls "Revert" button visibility |

`InspectorContext::from_object` iterates the object's `Reflect` fields and, for each field, looks up the appropriate `PropertyEditorDefinition` in the container to call `create_instance`.

`InspectorContext::sync` is the update path. It iterates entries and calls `create_message` on the matching definition, then sends the resulting messages to each editor widget so that it reflects the current data value.

### `ContextEntry`

Defined in [fyrox-ui/src/inspector/mod.rs:758-779]().

Each field in the inspected object produces one `ContextEntry`:

| Field | Purpose |
|---|---|
| `property_name` | Field name as it appears in reflection metadata |
| `property_display_name` | Human-readable label |
| `property_editor` | Handle to the editor widget |
| `property_container` | Handle to the outer container (label + editor row) |
| `property_value_type_id` | Used to look up the definition during sync |
| `property_path` | Dot-separated reflection path to the field |

### `InspectorEnvironment`

Defined in [fyrox-ui/src/inspector/mod.rs:439-442]().

`InspectorEnvironment` is a `dyn Any + Send + Sync` trait that carries application-specific context without coupling the inspector to a specific host application. Editors that need to talk to the host (e.g., to fetch resource handles) cast this reference to a known concrete type. In the Fyrox editor, the concrete type is `EditorEnvironment`.

---

## The `PropertyEditorDefinition` Trait

Defined in [fyrox-ui/src/inspector/editors/mod.rs:312-342]().

This is the single extension point for the inspector. Every type that can be edited in an inspector panel must have a corresponding implementation registered in a `PropertyEditorDefinitionContainer`.

```text
trait PropertyEditorDefinition {
    fn value_type_id(&self) -> TypeId;
    fn create_instance(ctx: PropertyEditorBuildContext)  -> Result<PropertyEditorInstance, InspectorError>;
    fn create_message(ctx: PropertyEditorMessageContext) -> Result<Option<UiMessage>, InspectorError>;
    fn translate_message(ctx: PropertyEditorTranslationContext) -> Option<PropertyChanged>;
}
```

**Lifecycle diagram** – how the three methods integrate into the inspector's runtime loop:

*Inspector lifecycle: three-phase property editor protocol*

```mermaid
sequenceDiagram
    participant Caller
    participant Inspector
    participant Definition as "PropertyEditorDefinition"
    participant Widget as "Editor Widget"

    Caller->>Inspector: "InspectorMessage::Context(ctx)"
    Inspector->>Definition: "create_instance(PropertyEditorBuildContext)"
    Definition-->>Inspector: "PropertyEditorInstance"
    Inspector->>Widget: "(widget added to stack_panel)"

    Caller->>Inspector: "InspectorContext::sync(object)"
    Inspector->>Definition: "create_message(PropertyEditorMessageContext)"
    Definition-->>Widget: "UiMessage (sync flag set)"

    Widget->>Inspector: "UiMessage (FromWidget)"
    Inspector->>Definition: "translate_message(PropertyEditorTranslationContext)"
    Definition-->>Inspector: "Option<PropertyChanged>"
    Inspector-->>Caller: "InspectorMessage::PropertyChanged(PropertyChanged)"
```

Sources: [fyrox-ui/src/inspector/mod.rs:1-100](), [fyrox-ui/src/inspector/editors/mod.rs:157-342]()

---

## Context Structs

Three context structs carry the arguments to the three lifecycle methods.

### `PropertyEditorBuildContext`

Defined in [fyrox-ui/src/inspector/editors/mod.rs:159-192]().

Passed to `create_instance`. Provides:
- `build_context` – mutable `BuildContext` for creating widgets
- `property_info` – `FieldRef` containing the value and its metadata
- `definition_container` – so nested editors can look up sub-editors
- `layer_index` – nesting depth, used to compute left-margin indentation
- `environment` – application-provided context
- `generate_property_string_values` – whether to store `format!("{:?}", field)` in entries
- `filter` – `PropertyFilter` for hiding fields by tag or name
- `name_column_width` – propagated to nested inspectors
- `has_parent_object` – propagated for inheritance "Revert" button

### `PropertyEditorMessageContext`

Defined in [fyrox-ui/src/inspector/editors/mod.rs:196-232]().

Passed to `create_message`. Adds:
- `instance` – handle to the already-built editor widget
- `ui` – the live `UserInterface` for sending messages directly

### `PropertyEditorTranslationContext`

Defined in [fyrox-ui/src/inspector/editors/mod.rs:237-261]().

Passed to `translate_message`. Provides:
- `message` – the raw `UiMessage` received from the editor
- `name` – property name from the corresponding `ContextEntry`
- `definition_container` – for composite editors that delegate to sub-editors

---

## `PropertyEditorInstance`

Defined in [fyrox-ui/src/inspector/editors/mod.rs:266-307]().

`create_instance` returns one of two variants:

| Variant | Fields | Use case |
|---|---|---|
| `Simple { editor }` | single handle | Leaf editors (numeric, bool, string). The inspector wraps it in a default label+editor row. |
| `Custom { container, editor }` | two handles | Composite editors (enum, collection, inspectable) that build their own expander. `container` is the root widget added to the stack panel; `editor` is the inner widget that receives sync messages. |

---

## Message Types

*Message flow from inspector to application*

```mermaid
flowchart TD
    WidgetMsg["UiMessage (FromWidget)"]
    Inspector["Inspector::handle_routed_message"]
    TranslateMsg["Definition::translate_message"]
    PropChanged["PropertyChanged"]
    InspectorMsg["InspectorMessage::PropertyChanged"]
    Caller["Application code"]

    WidgetMsg --> Inspector
    Inspector --> TranslateMsg
    TranslateMsg --> PropChanged
    PropChanged --> InspectorMsg
    InspectorMsg --> Caller
```

Sources: [fyrox-ui/src/inspector/mod.rs:397-429]()

### `InspectorMessage`

Defined in [fyrox-ui/src/inspector/mod.rs:397-429]().

| Variant | Direction | Meaning |
|---|---|---|
| `Context(InspectorContext)` | To inspector | Replace the inspected object |
| `PropertyChanged(PropertyChanged)` | From inspector | A field was edited |
| `PropertyContextMenuOpened { path }` | From inspector | User right-clicked a field |
| `PropertyContextMenuStatus { can_clone, can_paste }` | To inspector | Enable/disable copy-paste menu items |
| `CopyValue { path }` | To/from | Copy a field value to clipboard |
| `PasteValue { dest }` | To/from | Paste clipboard value to a field path |

### `PropertyChanged`

Defined in [fyrox-ui/src/inspector/mod.rs:342-395]().

```text
struct PropertyChanged {
    name: String,       // field name
    action: FieldAction,
}
```

`PropertyChanged::path()` computes a reflection path string such as `transform.position[0]` by recursively traversing nested `FieldAction`s.

### `FieldAction`

Defined in [fyrox-ui/src/inspector/mod.rs:94-104]().

| Variant | Meaning |
|---|---|
| `ObjectAction(ObjectValue)` | Direct value assignment |
| `CollectionAction(Box<CollectionAction>)` | Add/remove/update a `Vec` element |
| `InspectableAction(Box<PropertyChanged>)` | Nested struct field changed |
| `InheritableAction(InheritableAction)` | Revert an `InheritableVariable` |

### `PropertyAction`

Defined in [fyrox-ui/src/inspector/mod.rs:108-126]().

`PropertyAction` is the actionable form derived from a `FieldAction` tree via `PropertyAction::from_field_action`. It can be applied directly to a `&mut dyn Reflect` target via `PropertyAction::apply`, which calls `resolve_path_mut` and then calls the appropriate `set` / `reflect_push` / `reflect_remove` on the resolved field.

---

## `PropertyEditorDefinitionContainer`

Defined in [fyrox-ui/src/inspector/editors/mod.rs:362-385]().

A type-erased map from `TypeId` → `Box<dyn PropertyEditorDefinition>`, protected by a `parking_lot::RwLock`. The `context_type_id` field tracks which source (plugin vs. built-in) added each entry, enabling entries to be removed when a plugin unloads.

Key methods:

| Method | Purpose |
|---|---|
| `empty()` | Create a container with no editors |
| `with_default_editors()` | Create a container pre-populated with all built-in editors |
| `insert(definition)` | Register a new editor |
| `definitions()` | Lock and return a read guard over the internal map |

`with_default_editors` registers editors for all numeric primitives, vectors, matrices, ranges, colors, strings, UUIDs, booleans, paths, collections, arrays, and a wide set of built-in UI types.

Sources: [fyrox-ui/src/inspector/editors/mod.rs:419-700]()

---

## Built-in Property Editors

*Map of built-in PropertyEditorDefinition types to their target value types*

```mermaid
flowchart LR
    Container["PropertyEditorDefinitionContainer"]

    Container --> NumericPED["NumericPropertyEditorDefinition<T>"]
    Container --> BoolPED["BoolPropertyEditorDefinition"]
    Container --> StringPED["StringPropertyEditorDefinition"]
    Container --> Vec2PED["Vec2PropertyEditorDefinition<T>"]
    Container --> Vec3PED["Vec3PropertyEditorDefinition<T>"]
    Container --> Vec4PED["Vec4PropertyEditorDefinition<T>"]
    Container --> QuatPED["QuatPropertyEditorDefinition<T>"]
    Container --> ColorPED["ColorPropertyEditorDefinition"]
    Container --> UuidPED["UuidPropertyEditorDefinition"]
    Container --> PathPED["PathPropertyEditorDefinition"]
    Container --> ArrayPED["ArrayPropertyEditorDefinition<T,N>"]
    Container --> VecCollPED["VecCollectionPropertyEditorDefinition<T>"]
    Container --> EnumPED["EnumPropertyEditorDefinition<T>"]
    Container --> InspPED["InspectablePropertyEditorDefinition<T>"]
    Container --> InhPED["InheritablePropertyEditorDefinition<T>"]
    Container --> RefCellPED["RefCellPropertyEditorDefinition<T>"]
    Container --> StyledPED["StyledPropertyEditorDefinition<T>"]
    Container --> CurvePED["CurvePropertyEditorDefinition"]
    Container --> RangePED["RangePropertyEditorDefinition<T>"]
    Container --> RectPED["RectPropertyEditorDefinition<T>"]
```

Sources: [fyrox-ui/src/inspector/editors/mod.rs:419-700]()

### Collection Editor (`VecCollectionPropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/collection.rs:424-664]().

Handles `Vec<T>` where `T: CollectionItem`. Renders as an expandable section with an **Add** button in the header. Each element gets its own editor row with a **Remove** button. When the item count changes between sync calls, the entire item list is rebuilt. Messages from individual item editors are wrapped in `CollectionEditorMessage::ItemChanged { index, message }` and then translated to `CollectionAction::ItemChanged`.

### Array Editor (`ArrayPropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/array.rs:287-479]().

Handles fixed-size arrays `[T; N]`. Similar to the collection editor but without add/remove buttons since the length is fixed. Elements are wrapped in `ArrayEditorMessage::ItemChanged`.

### Enum Editor (`EnumPropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/enumeration.rs:310-518]().

Handles any type implementing `InspectableEnum` (requires `Debug + Reflect + Clone + TypeUuidProvider + Send + 'static`). Renders a `DropdownList` for variant selection (using `VariantNames`, `AsRef<str>`, `FromStr`) and a nested `Inspector` for the active variant's fields. When the selected variant changes, a new `InspectorContext` is created for the new variant via `InspectorContext::from_object`.

The `EnumPropertyEditorDefinition` requires three function pointers:

| Function | Signature | Purpose |
|---|---|---|
| `variant_generator` | `fn(usize) -> T` | Construct a default instance of the variant at the given index |
| `index_generator` | `fn(&T) -> usize` | Map a current value to its variant index |
| `names_generator` | `fn() -> Vec<String>` | Produce the list of variant names for the dropdown |

`EnumPropertyEditorDefinition::new()` derives these from `strum`'s `VariantNames` and `FromStr`. `new_optional()` creates an editor for `Option<T>` with "None"/"Some" as variants.

### Inspectable Editor (`InspectablePropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/inspectable.rs:51-176]().

The general-purpose fallback for any `Reflect` struct. Creates a nested `Inspector` inside an `Expander` widget. The inner inspector's `layer_index` is incremented by one, which increases the left indent in the UI. `create_message` calls `InspectorContext::sync` directly rather than returning a message.

### Inheritable Editor (`InheritablePropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/inherit.rs:185-390]().

A proxy editor for `InheritableVariable<T>`. It unwraps the inner value, delegates `create_instance` and `create_message` to the editor for `T`, and wraps the result in an `InheritablePropertyEditor` widget that adds a **Revert To Parent** button. The button is visible only when `has_parent_object` is `true` and the variable's `is_modified()` returns `true`. Clicking the button emits `InheritablePropertyEditorMessage::Revert`, which `translate_message` converts to `FieldAction::InheritableAction(InheritableAction::Revert)`.

### RefCell Editor (`RefCellPropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/refcell.rs:39-192]().

A transparent proxy for `RefCell<T>`. Calls `borrow()` to produce a `FieldRef` for the inner `T` and delegates all three lifecycle methods to the editor for `T`.

### Styled Property Editor (`StyledPropertyEditorDefinition`)

Defined in [fyrox-ui/src/inspector/editors/style.rs:475-676]().

A proxy editor for `StyledProperty<T>`, which is a value that may be bound to a named entry in a `StyleResource`. Wraps the editor for `T` in a `StyledPropertyEditor` widget that adds a **Bind** button. Clicking the button opens a `StyledPropertySelector` dialog showing all compatible style properties from the current style resource. Selecting one emits `StyledPropertyEditorMessage::BindProperty(name)`, which `translate_message` converts into a `PropertyChanged` targeting the `name` field of `StyledProperty<T>`.

---

## Nesting and Layer Index

Editors can be nested (e.g., an `InspectablePropertyEditorDefinition` contains an `Inspector` which contains more editors). The `layer_index` tracks nesting depth. It is incremented by 1 for each nesting level. The `make_property_margin` function converts it into a `Thickness` with extra left margin, visually indenting nested properties:

```text
layer 0:  2px left  (top-level)
layer 1: 12px left  (+10)
layer 2: 22px left  (+20)
...
```

Sources: [fyrox-ui/src/inspector/mod.rs:876-890]()

---

## Copy / Paste Context Menu

The inspector provides a right-click context menu for each property row. The `Inspector::handle_context_menu_message` and `handle_context_menu_message_ex` methods in [fyrox-ui/src/inspector/mod.rs:548-679]() handle the protocol:

1. Right-click → `InspectorMessage::PropertyContextMenuOpened { path }` sent from inspector.
2. Caller checks clipboard and sends `InspectorMessage::PropertyContextMenuStatus { can_clone, can_paste }` back.
3. User clicks **Copy Value** → `InspectorMessage::CopyValue { path }`. The inspector resolves the path via `Reflect::resolve_path`, calls `try_clone_box`, stores result in caller-owned clipboard.
4. User clicks **Paste Value** → `InspectorMessage::PasteValue { dest }`. Inspector resolves path, calls `Reflect::set`, then re-syncs the affected widgets via `InspectorContext::sync`.

---

## Adding a Custom Property Editor

To make a new type editable in any inspector:

1. Derive or implement `Reflect` on the type.
2. Implement `PropertyEditorDefinition` for a marker struct.
3. Call `container.insert(MyPropertyEditorDefinition::<MyType>::new())` on the `PropertyEditorDefinitionContainer` before constructing the `InspectorContext`.

For structs, `InspectablePropertyEditorDefinition::<MyType>::new()` is sufficient without any custom implementation. For enums, use `EnumPropertyEditorDefinition::<MyEnum>::new()` (requires `strum` derives). For collections, use `VecCollectionPropertyEditorDefinition::<MyItem>::new()`.

Example (as shown in [fyrox-ui/src/inspector/mod.rs:490-523]()):

```text
let container = PropertyEditorDefinitionContainer::with_default_editors();
container.insert(InspectablePropertyEditorDefinition::<MyObject>::new());
container.insert(EnumPropertyEditorDefinition::<MyEnum>::new());

let context = InspectorContext::from_object(InspectorContextArgs {
    object: &my_object,
    ctx,
    definition_container: Arc::new(container),
    environment: None,
    layer_index: 0,
    generate_property_string_values: true,
    filter: Default::default(),
    name_column_width: 150.0,
    base_path: Default::default(),
    has_parent_object: false,
});

InspectorBuilder::new(WidgetBuilder::new())
    .with_context(context)
    .build(ctx)
```

---

## Structural Overview

*Inspector widget architecture: types and their relationships*

```mermaid
classDiagram
    class Inspector {
        +widget: Widget
        +context: InspectorContext
        +handle_context_menu_message()
        +context() InspectorContext
    }
    class InspectorContext {
        +stack_panel: Handle~StackPanel~
        +entries: Vec~ContextEntry~
        +property_definitions: Arc~PropertyEditorDefinitionContainer~
        +environment: Option~Arc~dyn InspectorEnvironment~~
        +object_type_id: TypeId
        +name_column_width: f32
        +has_parent_object: bool
        +from_object(args) InspectorContext
        +sync(object, ui, layer_index)
    }
    class ContextEntry {
        +property_name: String
        +property_editor: Handle~UiNode~
        +property_container: Handle~UiNode~
        +property_value_type_id: TypeId
        +property_path: String
    }
    class PropertyEditorDefinitionContainer {
        +context_type_id: Mutex~TypeId~
        +definitions: RwLock~FxHashMap~
        +insert(definition)
        +with_default_editors() Self
        +definitions() RwLockReadGuard
    }
    class PropertyEditorDefinition {
        <<trait>>
        +value_type_id() TypeId
        +create_instance(ctx) Result
        +create_message(ctx) Result
        +translate_message(ctx) Option~PropertyChanged~
    }
    class PropertyChanged {
        +name: String
        +action: FieldAction
        +path() String
        +is_inheritable() bool
    }
    class InspectorEnvironment {
        <<trait>>
        +name() String
        +as_any() dyn Any
    }

    Inspector *-- InspectorContext
    InspectorContext *-- "many" ContextEntry
    InspectorContext --> PropertyEditorDefinitionContainer
    InspectorContext --> InspectorEnvironment
    PropertyEditorDefinitionContainer o-- "many" PropertyEditorDefinition
    Inspector ..> PropertyChanged : "emits via InspectorMessage"
```

Sources: [fyrox-ui/src/inspector/mod.rs:525-838](), [fyrox-ui/src/inspector/editors/mod.rs:312-385]()

---

# Page: File Browser

# File Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/asset/menu.rs
- editor/src/plugins/curve_editor.rs
- fyrox-ui/.gitignore
- fyrox-ui/src/file_browser/filter.rs
- fyrox-ui/src/file_browser/fs_tree.rs
- fyrox-ui/src/file_browser/menu.rs
- fyrox-ui/src/file_browser/mod.rs
- fyrox-ui/src/file_browser/selector.rs
- fyrox-ui/src/file_browser/test.rs
- fyrox-ui/src/inspector/editors/key.rs
- fyrox-ui/src/key.rs
- fyrox-ui/src/messagebox.rs
- fyrox-ui/src/path.rs

</details>



This page covers the file browser and file selection UI components in the `fyrox-ui` crate: `FileBrowser`, `FileSelector`, `PathEditor`, `PathFilter`, `ItemContextMenu`, and the `MessageBox` dialog. These widgets provide file system navigation and path input for both in-engine tools and editor panels.

For the editor-side Asset Browser panel that uses these widgets as part of project asset management, see [Asset Browser](#2.4). For general information about the widget system and message-passing patterns, see [Core UI Framework](#4.1).

---

## Module Layout

All file browser components live under `fyrox-ui/src/file_browser/`:

| File | Contents |
|---|---|
| `mod.rs` | `FileBrowser` widget and `FileBrowserMessage` |
| `fs_tree.rs` | `FsTree`, `TreeItemPath`, tree-building helpers |
| `selector.rs` | `FileSelector` dialog and `FileSelectorMessage` |
| `filter.rs` | `PathFilter` and `FileType` |
| `menu.rs` | `ItemContextMenu` (per-item right-click menu) |
| `dialog.rs` | `FolderNameDialog` (create-folder prompt) |
| `field.rs` | Re-exported field helpers |

`PathEditor` lives separately at `fyrox-ui/src/path.rs`.

`MessageBox` lives at `fyrox-ui/src/messagebox.rs`.

Sources: [fyrox-ui/src/file_browser/mod.rs:63-70]()

---

## FileBrowser Widget

`FileBrowser` is a self-contained tree-view widget over the file system. It renders directories as expandable `Tree` nodes and files as leaf nodes, with a read-only path text field at the top and optional Home/Desktop shortcut buttons.

**Struct fields:**

| Field | Type | Role |
|---|---|---|
| `tree_root` | `Handle<TreeRoot>` | Root of the tree widget |
| `path_text` | `Handle<TextBox>` | Displays the current path |
| `scroll_viewer` | `Handle<ScrollViewer>` | Scrollable container for the tree |
| `home_dir` | `Handle<Button>` | Navigates to `~` (hidden when `root` is set) |
| `desktop_dir` | `Handle<Button>` | Navigates to Desktop (hidden when `root` is set) |
| `no_items_message` | `Handle<Text>` | Shown when the directory is empty |
| `path` | `PathBuf` | Currently selected path |
| `root` | `Option<PathBuf>` | If set, confines browsing to a subtree |
| `filter` | `PathFilter` | Controls which entries are shown |
| `item_context_menu` | `RcUiNodeHandle` | Shared right-click menu for all items |
| `watcher` | `Option<notify::RecommendedWatcher>` | File system watcher for live updates |
| `fs_events` | `VecDeque<FsEventMessage>` | Queued add/remove events |

Sources: [fyrox-ui/src/file_browser/mod.rs:104-128]()

### Component Diagram

**FileBrowser internal widget structure**

```mermaid
graph TD
    FB["FileBrowser (root container)"]
    GRID["GridBuilder (outer grid)"]
    TOPBAR["GridBuilder (path bar)"]
    H["home_dir: Button"]
    D["desktop_dir: Button"]
    PT["path_text: TextBox"]
    SV["scroll_viewer: ScrollViewer"]
    TR["tree_root: TreeRoot"]
    ITEMS["Tree items (lazy-expanded)"]
    NIM["no_items_message: Text"]

    FB --> GRID
    GRID --> TOPBAR
    GRID --> SV
    GRID --> NIM
    TOPBAR --> H
    TOPBAR --> D
    TOPBAR --> PT
    SV --> TR
    TR --> ITEMS
```

Sources: [fyrox-ui/src/file_browser/mod.rs:627-778]()

### FileBrowserMessage

`FileBrowserMessage` is the message type for communicating with `FileBrowser`. It implements `MessageData`.

| Variant | Direction | Meaning |
|---|---|---|
| `Path(PathBuf)` | To/From | Set or report the current path |
| `Root(Option<PathBuf>)` | To | Change (or clear) the root confinement |
| `Filter(PathFilter)` | To | Replace the active filter |
| `FocusCurrentPath` | To | Scroll the tree to the current path item |
| `Rescan` | To | Force a full tree rebuild |
| `Drop { dropped, path_item, path, dropped_path }` | From | A drag-and-drop operation occurred |

Sources: [fyrox-ui/src/file_browser/mod.rs:80-95]()

### Building a FileBrowser

`FileBrowserBuilder` follows the standard builder pattern used throughout `fyrox-ui`.

```
FileBrowserBuilder::new(WidgetBuilder::new())
    .with_path("./assets")
    .with_root(PathBuf::from("./assets"))
    .with_filter(
        PathFilter::new().with_file_type(
            FileType::new().with_extension("png").with_description("PNG Image")
        )
    )
    .build(&mut ctx)
```

Key builder methods:

| Method | Effect |
|---|---|
| `with_path(P)` | Initial path (does not scroll into view at build time) |
| `with_root(PathBuf)` | Restricts tree to a subtree; hides Home/Desktop buttons |
| `with_opt_root(Option<PathBuf>)` | Same, but accepts an option |
| `with_filter(PathFilter)` | Sets the initial file filter |
| `with_show_path(bool)` | Show or hide the path bar |
| `with_no_items_text(str)` | Custom message when the folder is empty |

> **Note:** `with_path` cannot bring the item into view during construction because layout has not yet been calculated. Send `FileBrowserMessage::Path` after construction to achieve that effect.

Sources: [fyrox-ui/src/file_browser/mod.rs:567-779]()

### File System Watching

When built, `FileBrowserBuilder::build` calls `setup_file_browser_fs_watcher`, which creates a `notify::RecommendedWatcher` polling at a 1-second interval. The watcher sends `FsEventMessage::Add(PathBuf)` or `FsEventMessage::Remove(PathBuf)` into the UI message channel. These are queued in `FileBrowser::fs_events` and flushed during `Control::update` each frame.

**Event flow**

```mermaid
sequenceDiagram
    participant FS as "OS file system"
    participant W as "notify::RecommendedWatcher"
    participant ER as "EventReceiver"
    participant UI as "UiMessage channel"
    participant FB as "FileBrowser::update()"

    FS->>W: "file created/removed"
    W->>ER: "handle_event(notify::Result<Event>)"
    ER->>UI: "FsEventMessage::Add / Remove"
    UI->>FB: "handle_routed_message → register_fs_event"
    FB->>FB: "update(): flush fs_events queue"
    FB->>FB: "on_file_added / on_file_removed"
```

Sources: [fyrox-ui/src/file_browser/mod.rs:781-837](), [fyrox-ui/src/file_browser/mod.rs:519-524]()

### Tree Expansion (Lazy Loading)

The tree is lazy: when a `Tree` node is collapsed, its children are cleared from the UI. When expanded, `build_single_folder` populates immediate children via `read_dir_entries`. This is handled in `on_sub_tree_expanded`.

Sources: [fyrox-ui/src/file_browser/mod.rs:412-440]()

### Drag and Drop

`FileBrowser` accepts drops onto tree items whose `user_data` is a `TreeItemPath`. When a drop lands, `on_drop` posts `FileBrowserMessage::Drop` with both the source and target paths.

The `Control::accepts_drop` implementation checks that the widget's `user_data` can be downcast to `TreeItemPath`.

Sources: [fyrox-ui/src/file_browser/mod.rs:559-565](), [fyrox-ui/src/file_browser/mod.rs:465-483]()

---

## fs_tree — File System Abstractions

`fs_tree` is the internal module that maps the file system into `Tree`/`TreeRoot` widget nodes.

### TreeItemPath

`TreeItemPath` is stored in the `user_data` field of every `Tree` and `TreeRoot` node. It carries the absolute `PathBuf` and a flag indicating whether it is the browser's root node.

| Method | Returns |
|---|---|
| `root(path)` | A `TreeItemPath` marked as root |
| `non_root(path)` | A `TreeItemPath` for a regular item |
| `path()` | `&Path` |
| `is_root()` | `bool` |
| `into_path()` | `PathBuf` (consuming) |

Sources: [fyrox-ui/src/file_browser/fs_tree.rs:41-73]()

### FsTree

`FsTree::new` builds the full tree from the file system up to a target `path`, returning handles to the created items. `FsTree::new_or_empty` wraps it with an error fallback.

| Field | Role |
|---|---|
| `root_items` | Top-level `Handle<Tree>` items (disks on Windows, or root dir on Unix) |
| `path_item` | The `Handle<Tree>` corresponding to the target path |
| `items_count` | Total items created |
| `sanitized_root` | Canonicalized root path |

The build process iterates path components from the root, expanding only the chain that leads to the target path and listing siblings at each level. Directory entries are sorted with folders first, then alphabetically, via `read_dir_entries`.

Sources: [fyrox-ui/src/file_browser/fs_tree.rs:413-537]()

### Key Helper Functions

| Function | Purpose |
|---|---|
| `sanitize_path(path)` | Canonicalizes and strips Windows verbatim prefixes (`\\?\`) |
| `find_tree_item(node, path, ui)` | Recursively searches for the tree item matching a path |
| `build_tree_item(path, parent_path, menu, expanded, filter, ctx)` | Creates a single `Tree` node with folder icon and filename label |
| `build_tree(parent, path, parent_path, menu, filter, ui)` | Creates an item and sends `AddItem` to its parent |
| `build_single_folder(parent_path, tree_item, menu, filter, ui)` | Populates one directory's children (used on expand) |
| `read_dir_entries(dir, filter)` | Returns sorted, filtered directory entries |
| `tree_path(tree_handle, ui)` | Retrieves `TreeItemPath` from a `Tree` node's user data |

Sources: [fyrox-ui/src/file_browser/fs_tree.rs:75-411]()

---

## PathFilter and FileType

`PathFilter` controls which file system entries appear in the browser.

```
pub struct PathFilter {
    pub folders_only: bool,
    pub types: Vec<FileType>,
}

pub struct FileType {
    pub description: String,  // e.g. "PNG Image"
    pub extension: String,    // e.g. "png"
}
```

| Method | Behavior |
|---|---|
| `PathFilter::new()` | Empty filter — all files visible |
| `PathFilter::folder()` | Only directories |
| `with_file_type(FileType)` | Add an accepted file type |
| `supports_all(path)` | Accepts dirs always; files only if extension matches |
| `supports_specific_type(path, index)` | Accepts a specific `FileType` index, or any if `None` |

`FileType::Display` renders as `"Description (*.ext)"` for use in dropdown lists.

Sources: [fyrox-ui/src/file_browser/filter.rs:30-144]()

---

## FileSelector Dialog

`FileSelector` is a modal `Window` that wraps a `FileBrowser` and adds:

- A **file name** `TextBox` (hidden in folder-only mode)
- A **file type** `DropdownList` (hidden in folder-only mode)
- **OK** and **Cancel** buttons
- Overwrite confirmation via `MessageBox` when saving over an existing file

Sources: [fyrox-ui/src/file_browser/selector.rs:78-94]()

### FileSelectorMode

```
pub enum FileSelectorMode {
    Open,
    Save { default_file_name: PathBuf },
}
```

In `Open` mode the OK button is only enabled when the selected path exists and matches the filter. In `Save` mode the OK button is always enabled.

Sources: [fyrox-ui/src/file_browser/selector.rs:56-63]()

### FileSelectorMessage

| Variant | Direction | Meaning |
|---|---|---|
| `Path(PathBuf)` | To | Navigate the embedded browser to this path |
| `Root(Option<PathBuf>)` | To | Set the browser's root confinement |
| `FileTypes(PathFilter)` | To | Replace the active filter |
| `FocusCurrentPath` | To | Bring current item into view |
| `Commit(PathBuf)` | From | User clicked OK; this is the final chosen path |
| `Cancel` | From | User clicked Cancel |

Sources: [fyrox-ui/src/file_browser/selector.rs:65-74]()

### FileSelector — Component Relationships

**FileSelector widget composition**

```mermaid
graph TD
    FS["FileSelector"]
    W["window: Window"]
    FB["browser: Handle<FileBrowser>"]
    FN["file_name: Handle<TextBox>"]
    FTS["file_type_selector: Handle<DropdownList>"]
    OK["ok: Handle<Button>"]
    CANCEL["cancel: Handle<Button>"]
    MB["overwrite_message_box: Cell<Handle<MessageBox>>"]

    FS --> W
    FS --> FB
    FS --> FN
    FS --> FTS
    FS --> OK
    FS --> CANCEL
    FS --> MB
```

Sources: [fyrox-ui/src/file_browser/selector.rs:78-94]()

### Building a FileSelector

`FileSelectorBuilder` wraps a `WindowBuilder`:

```
FileSelectorBuilder::new(
    WindowBuilder::new(WidgetBuilder::new().with_width(600.0).with_height(400.0))
        .with_title(WindowTitle::text("Open File"))
)
.with_path("./assets")
.with_root(PathBuf::from("./assets"))
.with_filter(
    PathFilter::new().with_file_type(FileType::new_extension("png"))
)
.with_mode(FileSelectorMode::Open)
.build(&mut ctx)
```

Sources: [fyrox-ui/src/file_browser/selector.rs:314-568]()

### Overwrite Confirmation Flow

When the selector is in `Save` mode and the user clicks OK on a path that already exists, a `MessageBox` with `YesNo` buttons is dynamically created and opened. The `FileSelector::preview_message` handler watches for `MessageBoxMessage::Close(MessageBoxResult::Yes)` and only then sends `FileSelectorMessage::Commit`.

Sources: [fyrox-ui/src/file_browser/selector.rs:141-173](), [fyrox-ui/src/file_browser/selector.rs:288-302]()

---

## ItemContextMenu

`ItemContextMenu` is a right-click context menu attached to every `Tree` item in the `FileBrowser`. It provides two actions:

| Menu item | Action |
|---|---|
| `delete` | Prompts with `MessageBox` then deletes the file or directory |
| `make_folder` | Opens `FolderNameDialog` and creates a subdirectory |

`make_folder` is only enabled when the right-clicked item is a directory. `delete` is disabled for root items (`TreeItemPath::is_root()` is true).

The target path is recovered from the placement target's `user_data` as a `TreeItemPath` via `item_path()`.

Sources: [fyrox-ui/src/file_browser/menu.rs:49-238]()

---

## PathEditor Widget

`PathEditor` (`fyrox-ui/src/path.rs`) is a compact inline widget: a read-only `TextBox` plus a `"..."` `Button`. Clicking the button dynamically creates a `FileSelector` dialog, and when the user commits a path, that path is sent back via `PathEditorMessage::Path`.

**Struct fields:**

| Field | Type | Role |
|---|---|---|
| `text_field` | `Handle<TextBox>` | Displays current path |
| `select` | `Handle<Button>` | Opens file selector |
| `selector` | `Handle<FileSelector>` | Live selector handle (NONE when closed) |
| `path` | `PathBuf` | Current value |
| `file_types` | `PathFilter` | Filter passed to the created selector |

The selector widget is removed from the UI (via `WidgetMessage::Remove`) when the user commits or cancels, keeping the node pool clean.

**PathEditor message flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant PE as "PathEditor"
    participant FS as "FileSelector (dynamic)"

    U->>PE: "clicks '...' button"
    PE->>FS: "FileSelectorBuilder::build (creates FileSelector)"
    PE->>FS: "FileSelectorMessage::Path (sets initial path)"
    PE->>FS: "WindowMessage::Open"
    PE->>FS: "FileSelectorMessage::FocusCurrentPath"
    U->>FS: "navigates and clicks OK"
    FS->>PE: "FileSelectorMessage::Commit(path) (preview_message)"
    PE->>FS: "WidgetMessage::Remove"
    PE->>PE: "PathEditorMessage::Path (FromWidget)"
```

Sources: [fyrox-ui/src/path.rs:77-163]()

---

## MessageBox Widget

`MessageBox` (`fyrox-ui/src/messagebox.rs`) is a modal `Window` for standard confirmation dialogs. It is used internally by `FileSelector` (overwrite), `ItemContextMenu` (delete confirm), and throughout the editor.

### MessageBoxButtons

| Variant | Buttons shown |
|---|---|
| `Ok` | OK |
| `YesNo` | Yes, No |
| `YesNoCancel` | Yes, No, Cancel |

### MessageBoxResult

Sent as payload of `MessageBoxMessage::Close(result)` when any button is clicked.

| Variant | Triggered by |
|---|---|
| `Ok` | OK button (`MessageBoxButtons::Ok`) |
| `Yes` | Yes button |
| `No` | No button |
| `Cancel` | Cancel button |

### Usage Pattern

```
// Build
let mb = MessageBoxBuilder::new(WindowBuilder::new(WidgetBuilder::new()))
    .with_text("Delete this file?")
    .with_buttons(MessageBoxButtons::YesNo)
    .build(ctx);

// Open
ui.send(mb, MessageBoxMessage::Open { title: None, text: None });

// Listen in handle_routed_message or preview_message:
if let Some(MessageBoxMessage::Close(result)) = message.data_from(mb) {
    if *result == MessageBoxResult::Yes { /* ... */ }
}
```

Sources: [fyrox-ui/src/messagebox.rs:55-97](), [fyrox-ui/src/messagebox.rs:169-277]()

---

## Component and Data Flow Summary

**Full file browser system — data flow**

```mermaid
flowchart TD
    User["User interaction"]

    subgraph "PathEditor (path.rs)"
        PE["PathEditor"]
        PE_BTN["select: Button"]
        PE_TF["text_field: TextBox"]
    end

    subgraph "FileSelector (selector.rs)"
        FS["FileSelector"]
        FS_OK["ok: Button"]
        FS_FN["file_name: TextBox"]
        FS_FTS["file_type_selector: DropdownList"]
        FS_MB["overwrite_message_box: MessageBox"]
    end

    subgraph "FileBrowser (mod.rs)"
        FB["FileBrowser"]
        FB_TR["tree_root: TreeRoot"]
        FB_ICM["item_context_menu: ItemContextMenu"]
        FB_W["watcher: RecommendedWatcher"]
    end

    subgraph "fs_tree (fs_tree.rs)"
        FST["FsTree::new_or_empty"]
        TIP["TreeItemPath (user_data)"]
    end

    subgraph "filter (filter.rs)"
        PF["PathFilter"]
        FT["FileType"]
    end

    User -->|"clicks '...'"| PE_BTN
    PE_BTN -->|"builds + opens"| FS
    FS --> FB
    FB --> FB_TR
    FB --> FB_ICM
    FB_TR -->|"Tree nodes via"| FST
    FST -->|"stores"| TIP
    FB --> FB_W
    FB_W -->|"FsEventMessage"| FB
    FS_OK -->|"FileSelectorMessage::Commit"| PE
    PF --> FB
    FT --> PF
    FS --> FS_MB
    FS_MB -->|"MessageBoxResult::Yes"| FS
```

Sources: [fyrox-ui/src/file_browser/mod.rs:104-128](), [fyrox-ui/src/file_browser/selector.rs:78-94](), [fyrox-ui/src/path.rs:77-92](), [fyrox-ui/src/file_browser/fs_tree.rs:413-418](), [fyrox-ui/src/file_browser/filter.rs:76-80]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/highlight.rs
- editor/src/overlay.rs
- fyrox-impl/src/renderer/bundle.rs
- fyrox-impl/src/renderer/mod.rs
- fyrox-impl/src/renderer/shadow/csm.rs
- fyrox-impl/src/renderer/shadow/point.rs
- fyrox-impl/src/renderer/shadow/spot.rs

</details>



This page describes the `Renderer` struct, the frame buffer layout, built-in rendering passes, resource caches, and the `SceneRenderPass` extension point available to engine users and plugins. For the detailed step-by-step rendering pipeline sequence (GBuffer → lighting → post-processing), see [Rendering Pipeline](#5.1). For shader compilation and the material shader system, see [Shader System](#5.2). For shadow mapping techniques, see [Shadow Mapping](#5.3).

---

## Overview

The rendering system lives entirely in `fyrox-impl/src/renderer/`. Its entry point is the `Renderer` struct, which owns all GPU state and drives the per-frame render loop. It renders:

- 3D and 2D scenes through a deferred + forward hybrid pipeline.
- The engine UI via a dedicated `UiRenderer`.
- Optional user-defined passes registered through the `SceneRenderPass` trait.
- Debug geometry via `DebugRenderer`.

The renderer is backend-agnostic: it issues all GPU commands through the `GraphicsServer` trait abstraction, so the underlying API (OpenGL, WebGL, etc.) is swappable.

Sources: [fyrox-impl/src/renderer/mod.rs:21-37]()

---

## The `Renderer` Struct

`Renderer` is the top-level owner of all GPU-side rendering resources.

**Key fields:**

| Field | Type | Purpose |
|---|---|---|
| `backbuffer` | `GpuFrameBuffer` | OS window's back buffer |
| `scene_data_map` | `FxHashMap<Handle<Scene>, SceneRenderData>` | Per-scene GPU data |
| `deferred_light_renderer` | `DeferredLightRenderer` | Deferred lighting pass |
| `ui_renderer` | `UiRenderer` | Renders `UserInterface` instances |
| `debug_renderer` | `DebugRenderer` | World-space debug geometry |
| `screen_space_debug_renderer` | `DebugRenderer` | Screen-space debug geometry |
| `texture_cache` | `TextureCache` | CPU→GPU texture upload cache |
| `geometry_cache` | `GeometryCache` | CPU→GPU geometry upload cache |
| `shader_cache` | `ShaderCache` | Compiled GPU shader programs |
| `uniform_buffer_cache` | `UniformBufferCache` | Reusable uniform buffers |
| `uniform_memory_allocator` | `UniformMemoryAllocator` | Dense uniform packing |
| `dynamic_surface_cache` | `DynamicSurfaceCache` | Dynamically generated geometry |
| `visibility_cache` | `VisibilityCache` | Occlusion query results |
| `fxaa_renderer` | `FxaaRenderer` | FXAA post-process pass |
| `scene_render_passes` | `Vec<Rc<RefCell<dyn SceneRenderPass>>>` | User-defined passes |
| `server` | `SharedGraphicsServer` | Graphics API wrapper |

Sources: [fyrox-impl/src/renderer/mod.rs:378-417]()

---

## Module Structure

**Renderer module layout** (`fyrox-impl/src/renderer/`)

```mermaid
graph TD
    mod["mod.rs\n(Renderer)"]
    
    mod --> bundle["bundle.rs\nRenderDataBundleStorage"]
    mod --> cache["cache/\nTextureCache, GeometryCache,\nShaderCache, UniformBufferCache"]
    mod --> gbuffer["gbuffer.rs\nGBuffer"]
    mod --> light["light.rs\nDeferredLightRenderer"]
    mod --> shadow["shadow/\nCsmRenderer, SpotShadowMapRenderer,\nPointShadowMapRenderer"]
    mod --> hdr["hdr.rs\nHighDynamicRangeRenderer"]
    mod --> ssao["ssao.rs\nScreenSpaceAmbientOcclusionRenderer"]
    mod --> fxaa["fxaa.rs\nFxaaRenderer"]
    mod --> bloom["bloom.rs\nBloom"]
    mod --> ui["ui_renderer.rs\nUiRenderer"]
    mod --> debug["debug_renderer.rs\nDebugRenderer"]
    mod --> observer["observer.rs\nObserver, ObserverPosition"]
    mod --> resources["resources.rs\nRendererResources"]
    mod --> stats["stats.rs\nStatistics, SceneStatistics"]
    mod --> settings["settings.rs\nQualitySettings"]
    mod --> visibility["visibility.rs\nVisibilityCache"]
    mod --> convolution["convolution.rs\nEnvironmentMapSpecularConvolution,\nEnvironmentMapIrradianceConvolution"]
    mod --> occlusion["occlusion.rs"]
```

Sources: [fyrox-impl/src/renderer/mod.rs:27-50]()

---

## Scene Render Data Hierarchy

Each active scene gets a `SceneRenderData` entry in `Renderer::scene_data_map`. Each camera inside a scene (if it has a render target) gets its own `RenderDataContainer`. The main scene output also gets a `RenderDataContainer`.

**Scene render data structure**

```mermaid
graph TD
    Renderer["Renderer"]
    smap["scene_data_map\nFxHashMap&lt;Handle&lt;Scene&gt;, SceneRenderData&gt;"]
    Renderer --> smap

    smap --> srd["SceneRenderData"]
    srd --> scene_data["scene_data: RenderDataContainer\n(default output)"]
    srd --> camera_data["camera_data:\nFxHashMap&lt;Handle&lt;Node&gt;, RenderDataContainer&gt;\n(per-camera with render target)"]

    scene_data --> gbuf["GBuffer\n(position, albedo, normal, material)"]
    scene_data --> ssao["ScreenSpaceAmbientOcclusionRenderer"]
    scene_data --> hdr_fb["hdr_scene_framebuffer\nPixelKind::RGBA16F"]
    scene_data --> ldr_fb["ldr_scene_framebuffer\nPixelKind::RGBA8"]
    scene_data --> ldr_temp["ldr_temp_framebuffer x2\n(post-process ping-pong)"]
    scene_data --> hdr_rend["HighDynamicRangeRenderer\n(tone mapping + auto-exposure)"]
    scene_data --> env_spec["environment_map_specular_convolution"]
    scene_data --> env_irr["environment_map_irradiance_convolution"]
```

Sources: [fyrox-impl/src/renderer/mod.rs:135-358]()

---

## Resource Caches

The renderer maintains several GPU-side caches to avoid redundant uploads. All caches have a time-to-live (TTL) eviction mechanism and are updated each frame via `Renderer::update_caches`.

| Cache | Struct | Eviction |
|---|---|---|
| Textures | `TextureCache` | TTL; max 5 uploads per frame to throttle bandwidth |
| Geometry (VAOs) | `GeometryCache` | TTL |
| Compiled shaders | `ShaderCache` | TTL; hot-reload on `ResourceEvent::Reloaded` |
| Uniform buffers | `UniformBufferCache` | Manual / frame-scoped |
| Dense uniform memory | `UniformMemoryAllocator` | Per-frame allocation |
| Dynamic surfaces | `DynamicSurfaceCache` | TTL |

The texture and shader caches subscribe to the `ResourceManager` event broadcaster. When a `Texture` or `Shader` resource fires a `ResourceEvent::Loaded` or `ResourceEvent::Reloaded` event, it is immediately (re-)uploaded to GPU.

Sources: [fyrox-impl/src/renderer/mod.rs:871-927]()

---

## Built-in Render Passes

Named render passes are identified by `ImmutableString` constants. Shaders declare which named passes they participate in through their definition, and can explicitly opt out by listing a pass name in `disabled_passes`.

| Pass Name Constant | Purpose |
|---|---|
| `GBUFFER_PASS_NAME` → `"GBuffer"` | Geometry buffer fill (deferred geometry) |
| `DIRECTIONAL_SHADOW_PASS_NAME` → `"DirectionalShadow"` | CSM shadow map rendering |
| `SPOT_SHADOW_PASS_NAME` → `"SpotShadow"` | Spot light shadow map rendering |
| `POINT_SHADOW_PASS_NAME` → `"PointShadow"` | Point light cube-map shadow rendering |
| `"Forward"` | Forward-rendered geometry (transparent, alpha-blended) |

The helper function `is_shadow_pass(render_pass_name: &str) -> bool` returns `true` for any of the three shadow passes.

Sources: [fyrox-impl/src/renderer/mod.rs:115-132]()

---

## The `SceneRenderPass` Extension Point

`SceneRenderPass` is the primary mechanism for adding custom rendering logic. Passes are registered on the `Renderer` and called once per scene per frame.

### Trait Definition

```
pub trait SceneRenderPass {
    fn on_hdr_render(&mut self, ctx: SceneRenderPassContext) -> Result<RenderPassStatistics, FrameworkError>;
    fn on_ldr_render(&mut self, ctx: SceneRenderPassContext) -> Result<RenderPassStatistics, FrameworkError>;
    fn source_type_id(&self) -> TypeId;
}
```

- `on_hdr_render` — called while the scene is being rendered into the HDR (`RGBA16F`) frame buffer, before tone mapping.
- `on_ldr_render` — called after tone mapping, into the LDR (`RGBA8`) frame buffer.
- `source_type_id` — must return `TypeId::of::<YourPlugin>()`. An incorrect value causes a hard crash.

Sources: [fyrox-impl/src/renderer/mod.rs:534-558]()

### `SceneRenderPassContext` Fields

The `SceneRenderPassContext` struct passed to both hooks provides:

| Field | Type | Description |
|---|---|---|
| `server` | `&dyn GraphicsServer` | GPU command issuer |
| `texture_cache` | `&mut TextureCache` | Upload/fetch GPU textures |
| `geometry_cache` | `&mut GeometryCache` | Upload/fetch GPU geometry |
| `shader_cache` | `&mut ShaderCache` | Fetch compiled shaders |
| `bundle_storage` | `&RenderDataBundleStorage` | Pre-built render bundles |
| `quality_settings` | `&QualitySettings` | Current quality settings |
| `framebuffer` | `&GpuFrameBuffer` | Current render target |
| `scene` | `&Scene` | Scene being rendered |
| `observer` | `&Observer` | Active camera/observer |
| `scene_handle` | `Handle<Scene>` | Use to filter: only act on your scene |
| `depth_texture` | `&GpuTexture` | GBuffer depth (read-only) |
| `normal_texture` | `&GpuTexture` | GBuffer normals (read-only) |
| `ambient_texture` | `&GpuTexture` | GBuffer ambient (read-only) |
| `ui_renderer` | `&mut UiRenderer` | Render UI into custom buffers |
| `uniform_buffer_cache` | `&mut UniformBufferCache` | Uniform buffer management |
| `uniform_memory_allocator` | `&mut UniformMemoryAllocator` | Dense uniform allocation |
| `dynamic_surface_cache` | `&mut DynamicSurfaceCache` | Dynamic geometry |
| `resource_manager` | `&ResourceManager` | Access engine assets |
| `renderer_resources` | `&RendererResources` | Stub textures, built-in samplers, quad |
| `elapsed_time` | `f32` | Total engine elapsed time |

Sources: [fyrox-impl/src/renderer/mod.rs:448-532]()

### Managing Passes

```
renderer.add_render_pass(pass);      // Rc<RefCell<dyn SceneRenderPass>>
renderer.remove_render_pass(pass);
renderer.clear_render_passes();
renderer.render_passes();            // &[Rc<RefCell<dyn SceneRenderPass>>]
```

Sources: [fyrox-impl/src/renderer/mod.rs:680-703]()

### Custom Pass Data Flow

**Custom SceneRenderPass execution flow**

```mermaid
sequenceDiagram
    participant Renderer
    participant SceneRenderPass
    participant RenderDataBundleStorage
    participant GpuFrameBuffer

    Renderer->>Renderer: "render scene (GBuffer, lighting, HDR)"
    loop "for each registered SceneRenderPass"
        Renderer->>SceneRenderPass: "on_hdr_render(SceneRenderPassContext)"
        SceneRenderPass->>RenderDataBundleStorage: "collect_render_data / render_to_frame_buffer"
        SceneRenderPass->>GpuFrameBuffer: "draw calls"
        SceneRenderPass-->>Renderer: "RenderPassStatistics"
    end
    Renderer->>Renderer: "tone mapping (HDR -> LDR)"
    loop "for each registered SceneRenderPass"
        Renderer->>SceneRenderPass: "on_ldr_render(SceneRenderPassContext)"
        SceneRenderPass->>GpuFrameBuffer: "draw calls"
        SceneRenderPass-->>Renderer: "RenderPassStatistics"
    end
    Renderer->>Renderer: "blit to backbuffer"
```

---

## Editor Custom Passes

Two concrete `SceneRenderPass` implementations are used by the editor.

### `HighlightRenderPass`

Located at [editor/src/highlight.rs:45-204](). Implements `on_ldr_render`. Renders selected nodes into a temporary frame buffer, then runs an edge-detect shader over the result to draw an orange outline on the LDR target. It filters by `scene_handle` to only act on the active editor scene.

### `OverlayRenderPass`

Located at [editor/src/overlay.rs:46-162](). Implements `on_hdr_render`. Draws billboarded icon sprites at the position of `SoundSource` and light nodes in the scene (sound_source.png and light_source.png). Uses its own quad geometry and a custom overlay shader.

**Editor custom render passes**

```mermaid
graph LR
    editor["Editor Plugin"]
    editor --> hrp["HighlightRenderPass\n(editor/src/highlight.rs)"]
    editor --> orp["OverlayRenderPass\n(editor/src/overlay.rs)"]

    hrp -->|"on_ldr_render"| ldr["LDR GpuFrameBuffer\n(ctx.framebuffer)"]
    hrp --> tmp["Temporary GpuFrameBuffer\n(framebuffer field)"]
    hrp --> edge["edge_detect_shader\nRenderPassContainer"]

    orp -->|"on_hdr_render"| hdr["HDR GpuFrameBuffer\n(ctx.framebuffer)"]
    orp --> quad["GpuGeometryBuffer (quad)"]
    orp --> shader["overlay.shader\nRenderPassContainer"]
```

Sources: [editor/src/highlight.rs:99-204](), [editor/src/overlay.rs:94-162]()

---

## Quality Settings

`QualitySettings` (re-exported from `settings` module via `pub use settings::*`) controls the major quality/performance tradeoffs. It is applied via `Renderer::set_quality_settings`, which propagates changes to all per-scene data and the deferred light renderer.

Key settings categories:

| Category | Examples |
|---|---|
| Shadow maps | Size, precision (`ShadowMapPrecision::Full/Half`), enabled flags per light type |
| SSAO | `ssao_radius`, enabled flag |
| Fog | Enabled flag |
| Light scatter | Point/spot/directional enabled flags |
| FXAA | Enabled flag |
| Use parallax occlusion mapping (POM) | `use_pom` flag |
| Point light shadows | `point_shadows_enabled`, `point_shadow_map_size` |

> **Note:** Avoid calling `set_quality_settings` every frame. It forces recreation of GPU resources and causes significant lag.

Sources: [fyrox-impl/src/renderer/mod.rs:752-778]()

---

## Rendering Statistics

`Renderer::get_statistics()` returns a `Statistics` value that aggregates rendering work for the previous frame. The `SceneStatistics` struct (one per scene) and `RenderPassStatistics` (one per pass invocation) accumulate draw call counts, triangle counts, and other metrics.

- `Statistics` — top-level, includes UI and all scenes combined.
- `SceneStatistics` — per-scene breakdown stored in `RenderDataContainer::statistics`.
- `RenderPassStatistics` — returned by each `SceneRenderPass` callback and by bundle rendering methods.

Sources: [fyrox-impl/src/renderer/mod.rs:705-708](), [fyrox-impl/src/renderer/mod.rs:220-223]()

---

## UI Rendering

`Renderer::render_ui` renders a `UserInterface` into an optional `TextureResource` render target, or directly to the backbuffer if no target is specified. The rendered result is registered in `texture_cache` so it becomes available as a regular texture in 3D scenes (useful for in-world UI surfaces).

UI frame buffers are cached in `ui_frame_buffers: FxHashMap<u64, GpuFrameBuffer>`, keyed by the `TextureResource`'s key.

Sources: [fyrox-impl/src/renderer/mod.rs:781-868]()

---

## Frame Buffer Texture Formats

| Buffer | Format | Purpose |
|---|---|---|
| GBuffer targets | Various (`RGBA8`, `RGBA16F`, `D24S8`) | Position, albedo, normals, material |
| `hdr_scene_framebuffer` | `RGBA16F` | HDR intermediate scene color |
| `ldr_scene_framebuffer` | `RGBA8` | Tone-mapped final color |
| `ldr_temp_framebuffer[2]` | `RGBA8` | Post-processing ping-pong |
| Depth/stencil (shared) | `D24S8` | Shared between HDR/LDR buffers |
| CSM shadow cascades | `D32F` or `D16` | Directional light shadow depth |
| Spot shadow cascades | `D32F` or `D16` | Spot light shadow depth |
| Point shadow cube maps | `R16F` color + `D32F`/`D16` depth | Point light shadow |

Sources: [fyrox-impl/src/renderer/mod.rs:248-317](), [fyrox-impl/src/renderer/shadow/csm.rs:62-88](), [fyrox-impl/src/renderer/shadow/spot.rs:64-91](), [fyrox-impl/src/renderer/shadow/point.rs:80-118]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/highlight.rs
- editor/src/overlay.rs
- fyrox-impl/src/renderer/bundle.rs
- fyrox-impl/src/renderer/mod.rs
- fyrox-impl/src/renderer/shadow/csm.rs
- fyrox-impl/src/renderer/shadow/point.rs
- fyrox-impl/src/renderer/shadow/spot.rs

</details>



## Purpose and Scope

This page documents the full frame rendering pipeline in Fyrox: how each scene is traversed to collect drawable geometry, how that geometry is batched and sorted into render bundles, the sequence of GPU passes that transform those bundles into a final image, and the extension points that allow custom passes to be injected. It also describes the GPU resource caches that underpin the renderer.

For information about how shaders are defined and compiled, see [Shader System](#5.2). For the shadow mapping techniques (CSM, spot, and point shadows), see [Shadow Mapping](#5.3). For an overview of quality and performance settings, see [Rendering System](#5).

---

## Pipeline Overview

The renderer is deferred-first: opaque geometry is written into a G-Buffer in one pass, and lighting is resolved in a separate fullscreen pass. Transparent and unlit geometry uses a separate forward path that runs afterward. The combined result is an HDR framebuffer that is tone-mapped to LDR, then passed through post-processing (bloom, FXAA) before being composited with the UI and presented.

**Full Per-Observer Rendering Pipeline**

```mermaid
flowchart TD
    A["Scene Graph nodes"] -->|"collect_render_data()"| B["RenderDataBundleStorage"]
    B --> C["GBuffer pass\n(pass name: GBuffer)"]
    C --> D["ScreenSpaceAmbientOcclusionRenderer"]
    D --> E["Shadow Maps\n(CsmRenderer / SpotShadowMapRenderer / PointShadowMapRenderer)"]
    E --> F["DeferredLightRenderer\n(reads GBuffer + shadow maps)"]
    F --> G["Forward pass\n(RenderPath::Forward bundles)"]
    G --> H["on_hdr_render()\n(custom SceneRenderPass)"]
    H --> I["HighDynamicRangeRenderer\ntonemapping + gamma correction"]
    I --> J["Bloom pass"]
    J --> K["FxaaRenderer"]
    K --> L["on_ldr_render()\n(custom SceneRenderPass)"]
    L --> M["DebugRenderer"]
    M --> N["Blit to backbuffer or render target"]
    N --> O["UiRenderer"]
    O --> P["Present"]
```

Sources: [fyrox-impl/src/renderer/mod.rs:40-51](), [fyrox-impl/src/renderer/mod.rs:378-417]()

---

## The `Renderer` Struct

`Renderer` ([fyrox-impl/src/renderer/mod.rs:378-417]()) is the central object that owns all rendering state. One instance exists per graphics context and is stored on the `Engine`.

| Field | Type | Purpose |
|---|---|---|
| `backbuffer` | `GpuFrameBuffer` | The OS window's back buffer |
| `scene_render_passes` | `Vec<Rc<RefCell<dyn SceneRenderPass>>>` | Registered custom render passes |
| `deferred_light_renderer` | `DeferredLightRenderer` | Deferred lighting resolve pass |
| `renderer_resources` | `RendererResources` | Shared stub textures, samplers, unit quad |
| `ui_renderer` | `UiRenderer` | Renders `UserInterface` drawing commands |
| `debug_renderer` | `DebugRenderer` | World-space debug line rendering |
| `screen_space_debug_renderer` | `DebugRenderer` | Screen-space debug line rendering |
| `scene_data_map` | `FxHashMap<Handle<Scene>, SceneRenderData>` | Per-scene GPU state |
| `texture_cache` | `TextureCache` | CPU→GPU texture uploads |
| `shader_cache` | `ShaderCache` | Compiled GPU shader programs |
| `geometry_cache` | `GeometryCache` | CPU→GPU mesh uploads |
| `uniform_buffer_cache` | `UniformBufferCache` | Pooled GPU uniform buffers |
| `uniform_memory_allocator` | `UniformMemoryAllocator` | Dense packing into large UBOs |
| `dynamic_surface_cache` | `DynamicSurfaceCache` | Transient geometry (particles, tiles) |
| `visibility_cache` | `VisibilityCache` | Occlusion query results |
| `fxaa_renderer` | `FxaaRenderer` | FXAA anti-aliasing pass |
| `ui_frame_buffers` | `FxHashMap<u64, GpuFrameBuffer>` | Off-screen UI render targets |
| `server` | `SharedGraphicsServer` | Abstraction over the graphics API |

Sources: [fyrox-impl/src/renderer/mod.rs:377-417]()

---

## Per-Observer Frame Buffers: `RenderDataContainer`

Each scene can have many cameras (observers). Each observer that renders to a texture (e.g., a render-to-texture camera or a reflection probe) gets its own `RenderDataContainer`. The primary scene view (the main camera or the editor viewport) uses the one stored in `SceneRenderData::scene_data`.

`SceneRenderData` ([fyrox-impl/src/renderer/mod.rs:135-162]()) holds:
- `scene_data: RenderDataContainer` — the primary container for the scene
- `camera_data: FxHashMap<Handle<Node>, RenderDataContainer>` — one container per camera that has a render target

`RenderDataContainer` ([fyrox-impl/src/renderer/mod.rs:190-223]()) allocates the following GPU framebuffers:

| Buffer | Pixel Format | Contents |
|---|---|---|
| `gbuffer` (`GBuffer`) | Multiple targets | Albedo, normals, metallic/roughness, ambient, depth (D24S8) |
| `hdr_scene_framebuffer` | `RGBA16F` | Scene after lighting, before tonemapping |
| `ldr_scene_framebuffer` | `RGBA8` or Cube | Final tonemapped + gamma-corrected image |
| `ldr_temp_framebuffer[0..1]` | `RGBA8` | Ping-pong buffers for post-processing |

The `FrameTextureKind` enum ([fyrox-impl/src/renderer/mod.rs:226-233]()) controls whether the LDR texture is a rectangle (cameras) or a cubemap face (reflection probes).

```mermaid
classDiagram
    class SceneRenderData {
        +camera_data: FxHashMap~Handle~Node~~RenderDataContainer~
        +scene_data: RenderDataContainer
        +set_quality_settings()
    }
    class RenderDataContainer {
        +gbuffer: GBuffer
        +hdr_scene_framebuffer: GpuFrameBuffer
        +ldr_scene_framebuffer: GpuFrameBuffer
        +ldr_temp_framebuffer: [GpuFrameBuffer; 2]
        +ssao_renderer: ScreenSpaceAmbientOcclusionRenderer
        +hdr_renderer: HighDynamicRangeRenderer
        +environment_map_specular_convolution: Option~EnvironmentMapSpecularConvolution~
        +environment_map_irradiance_convolution: EnvironmentMapIrradianceConvolution
        +statistics: SceneStatistics
        +hdr_scene_frame_texture() GpuTexture
        +ldr_scene_frame_texture() GpuTexture
    }
    SceneRenderData "1" --> "1" RenderDataContainer : scene_data
    SceneRenderData "1" --> "0..*" RenderDataContainer : camera_data
```

Sources: [fyrox-impl/src/renderer/mod.rs:134-358]()

---

## Bundle System

Before any GPU work begins, the scene graph is traversed to collect all drawable geometry into `RenderDataBundleStorage`. This separates scene traversal from GPU draw calls and enables instancing.

**Bundle Collection and Dispatch**

```mermaid
flowchart LR
    A["RenderDataBundleStorage::from_graph()"] -->|"per node: collect_render_data(RenderContext)"| B["RenderDataBundle\n(material + SurfaceResource)"]
    B --> C["SurfaceInstanceData\n(world_transform, bone_matrices,\nblend_shapes_weights)"]
    B --> D["RenderPath::Deferred\nor RenderPath::Forward"]
    E["RenderDataBundleStorage::render_to_frame_buffer()"] --> F["RenderDataBundle::write_uniforms()"]
    F --> G["UniformMemoryAllocator"]
    E --> H["RenderDataBundle::render_to_frame_buffer()"]
    H --> I["GpuFrameBuffer::draw()"]
```

`RenderDataBundle` ([fyrox-impl/src/renderer/bundle.rs:181-196]()) groups instances that share the same `SurfaceResource` and `MaterialResource`. Instances that differ only by world transform are drawn with the same geometry and material, reducing state changes.

`SurfaceInstanceData` ([fyrox-impl/src/renderer/bundle.rs:150-162]()) carries per-instance data:
- `world_transform: Matrix4<f32>`
- `bone_matrices: Vec<Matrix4<f32>>` — for skeletal animation
- `blend_shapes_weights: Vec<f32>` — for morph targets
- `element_range: ElementRange` — partial or full mesh draw range
- `node_handle: Handle<Node>` — the originating scene node

`BundleRenderContext` ([fyrox-impl/src/renderer/bundle.rs:131-147]()) is passed to `render_to_frame_buffer` and provides texture cache, render pass name, target framebuffer, viewport, and built-in uniforms (light position, ambient color, scene depth).

`RenderContext` ([fyrox-impl/src/renderer/bundle.rs:91-128]()) is passed to `collect_render_data` on each node and provides the observer frustum for culling, the bundle storage to write into, and the current pass name.

Bundles are sorted by `sort_index` before rendering. The `calculate_sorting_index()` method on `RenderContext` computes a view-space Z value for back-to-front transparent ordering.

Sources: [fyrox-impl/src/renderer/bundle.rs:89-196](), [fyrox-impl/src/renderer/bundle.rs:508-728]()

---

## Named Render Passes

Materials define which render passes they participate in via their shader. The renderer dispatches bundles to GPU by pass name. The following pass names are built-in constants:

| Constant | Pass Name String | Used By |
|---|---|---|
| `GBUFFER_PASS_NAME` | `"GBuffer"` | Opaque deferred geometry |
| `DIRECTIONAL_SHADOW_PASS_NAME` | `"DirectionalShadow"` | CSM shadow map |
| `SPOT_SHADOW_PASS_NAME` | `"SpotShadow"` | Spot light shadow map |
| `POINT_SHADOW_PASS_NAME` | `"PointShadow"` | Point light cube shadow map |
| (implicit) | `"Forward"` | Transparent / unlit geometry |

`is_shadow_pass(name)` ([fyrox-impl/src/renderer/mod.rs:128-132]()) checks if a pass name is one of the three shadow passes, which is used by nodes to decide whether to cull back faces during shadow rendering.

Sources: [fyrox-impl/src/renderer/mod.rs:115-132]()

---

## GBuffer

`GBuffer` stores the per-pixel surface information needed for deferred lighting. During the GBuffer pass, the renderer dispatches all `RenderPath::Deferred` bundles with the `"GBuffer"` pass name. The G-Buffer layout (albedo, world-space normal, metallic/roughness/occlusion, ambient, depth) is then consumed by the `DeferredLightRenderer`.

The `SceneRenderPassContext` exposes three individual G-Buffer textures to custom passes:
- `depth_texture` — depth values
- `normal_texture` — world-space normals
- `ambient_texture` — ambient light contribution

The GBuffer depth buffer is blitted into `hdr_scene_framebuffer` via `copy_depth_stencil_to_scene_framebuffer()` ([fyrox-impl/src/renderer/mod.rs:323-338]()) so that forward rendering can correctly depth-test against opaque objects.

Sources: [fyrox-impl/src/renderer/mod.rs:323-338](), [fyrox-impl/src/renderer/mod.rs:495-515]()

---

## Lighting

### Deferred Lighting

`DeferredLightRenderer` ([fyrox-impl/src/renderer/mod.rs:381]()) reads the G-Buffer textures and applies per-light illumination (point, spot, directional) as fullscreen and geometry-bounded passes. It reads shadow maps produced by the shadow map renderers.

### SSAO

`ScreenSpaceAmbientOcclusionRenderer` runs after the GBuffer pass. Its radius is configurable via `QualitySettings::ssao_radius` and is updated when quality settings change via `RenderDataContainer::set_quality_settings()` ([fyrox-impl/src/renderer/mod.rs:356-358]()).

### Environment Maps

`RenderDataContainer` holds two environment map processors:
- `EnvironmentMapSpecularConvolution` — prefilters the environment cubemap per roughness mip level (for specular IBL)
- `EnvironmentMapIrradianceConvolution` — computes the diffuse irradiance integral (32×32 cube)

The flag `need_recalculate_convolution` causes these to be recomputed when the environment map changes.

### Shadow Mapping

Shadow maps are rendered before the deferred lighting pass. For details on the three shadow techniques, see [Shadow Mapping](#5.3).

| Renderer | Pass Name | Map Type |
|---|---|---|
| `CsmRenderer` | `"DirectionalShadow"` | 2D depth cascades (3 levels) |
| `SpotShadowMapRenderer` | `"SpotShadow"` | 2D depth cascades (3 levels) |
| `PointShadowMapRenderer` | `"PointShadow"` | Cube map (R16F) per cascade |

Sources: [fyrox-impl/src/renderer/shadow/csm.rs:90-303](), [fyrox-impl/src/renderer/shadow/spot.rs:49-183](), [fyrox-impl/src/renderer/shadow/point.rs:50-222]()

---

## HDR and LDR Targets

After deferred lighting, the scene exists in the `hdr_scene_framebuffer` (`RGBA16F`). The pipeline converts this to `ldr_scene_framebuffer` (`RGBA8`) through:

1. **`HighDynamicRangeRenderer`** — tone mapping (maps HDR luminance to [0, 1]) and gamma correction. It tracks scene luminance for eye adaptation. Result is written to `ldr_scene_framebuffer`.
2. **Bloom** — `bloom` module applies a separable Gaussian blur to bright regions and additively blends them back.
3. **`FxaaRenderer`** — applies Fast Approximate Anti-Aliasing to the LDR image using the `ldr_temp_framebuffer` ping-pong buffers.

The `hdr_renderer` is created per `RenderDataContainer` because it stores per-scene luminance history.

Sources: [fyrox-impl/src/renderer/mod.rs:190-222](), [fyrox-impl/src/renderer/mod.rs:40-51]()

---

## Custom Render Passes: `SceneRenderPass`

The `SceneRenderPass` trait ([fyrox-impl/src/renderer/mod.rs:535-558]()) is the primary extension point for adding custom rendering to scenes. Passes are registered with `Renderer::add_render_pass()` ([fyrox-impl/src/renderer/mod.rs:680-682]()) and removed with `remove_render_pass()`.

```mermaid
classDiagram
    class SceneRenderPass {
        <<trait>>
        +on_hdr_render(ctx: SceneRenderPassContext) RenderPassStatistics
        +on_ldr_render(ctx: SceneRenderPassContext) RenderPassStatistics
        +source_type_id() TypeId
    }
    class HighlightRenderPass {
        +scene_handle: Handle~Scene~
        +nodes_to_highlight: FxHashSet~Handle~Node~~
        +on_ldr_render()
        +source_type_id() TypeId~Editor~
    }
    class OverlayRenderPass {
        +scene_handle: Handle~Scene~
        +pictogram_size: f32
        +on_hdr_render()
        +source_type_id() TypeId~Editor~
    }
    SceneRenderPass <|.. HighlightRenderPass
    SceneRenderPass <|.. OverlayRenderPass
```

- `on_hdr_render` is called while rendering into `hdr_scene_framebuffer` (before tone mapping). Use this for 3D world-space effects that should be included in HDR lighting and bloom.
- `on_ldr_render` is called while rendering into `ldr_scene_framebuffer` (after tone mapping). Use this for overlays, outlines, and screen-space effects that should not be bloomed.
- `source_type_id()` must return the `TypeId` of the plugin that registered the pass, so the renderer can remove passes safely when a plugin is unloaded.

Both methods are called for **every scene** each frame. The implementation must filter by `ctx.scene_handle` if the pass should only apply to one scene.

`SceneRenderPassContext` ([fyrox-impl/src/renderer/mod.rs:448-532]()) provides:

| Field | Type | Use |
|---|---|---|
| `server` | `&dyn GraphicsServer` | Issue GPU commands |
| `texture_cache` | `&mut TextureCache` | Look up GPU textures |
| `geometry_cache` | `&mut GeometryCache` | Look up GPU geometry |
| `shader_cache` | `&mut ShaderCache` | Look up compiled shaders |
| `bundle_storage` | `&RenderDataBundleStorage` | Reuse bundles built by the main pass |
| `framebuffer` | `&GpuFrameBuffer` | Current render target (HDR or LDR) |
| `observer` | `&Observer` | Camera position, projection, frustum, viewport |
| `depth_texture` | `&GpuTexture` | GBuffer depth (read-only) |
| `normal_texture` | `&GpuTexture` | GBuffer normals (read-only) |
| `ambient_texture` | `&GpuTexture` | GBuffer ambient (read-only) |
| `renderer_resources` | `&RendererResources` | Stub textures, samplers, quad mesh |
| `uniform_buffer_cache` | `&mut UniformBufferCache` | Allocate uniform buffers |
| `uniform_memory_allocator` | `&mut UniformMemoryAllocator` | Pack uniforms densely |
| `dynamic_surface_cache` | `&mut DynamicSurfaceCache` | Dynamic geometry |
| `resource_manager` | `&ResourceManager` | Asset access |

Sources: [fyrox-impl/src/renderer/mod.rs:448-558](), [editor/src/highlight.rs:99-203](), [editor/src/overlay.rs:94-162]()

---

## UI Rendering

`Renderer::render_ui()` ([fyrox-impl/src/renderer/mod.rs:785-869]()) renders a `UserInterface` instance. If a `render_target` is provided, it renders off-screen into a dedicated `GpuFrameBuffer` from `ui_frame_buffers`. If no render target is given, it renders directly into `backbuffer`.

Off-screen UI render targets are registered in `texture_cache` after rendering, making them available as samplers in scene materials. The throughput for on-demand texture uploads is capped at 5 textures per frame to avoid stalls ([fyrox-impl/src/renderer/mod.rs:875-876]()).

Sources: [fyrox-impl/src/renderer/mod.rs:785-869]()

---

## Resource Caches

The renderer maintains several GPU-side caches. All caches implement a time-to-live (TTL) eviction policy driven by the `update(dt: f32)` call in `Renderer::update_caches()` ([fyrox-impl/src/renderer/mod.rs:923-927]()).

| Cache | Type | Eviction Trigger |
|---|---|---|
| `TextureCache` | CPU `Texture` → `GpuTexture` | TTL expiry; reload events via `ResourceEvent` channel |
| `GeometryCache` | `SurfaceResource` → GPU vertex/index buffers | TTL expiry |
| `ShaderCache` | `Shader` resource → compiled `RenderPassContainer` | TTL expiry; reload events via `ResourceEvent` channel |
| `UniformBufferCache` | Pooled `GpuBuffer` (UBO) | Returned after each frame |
| `UniformMemoryAllocator` | Sub-allocates within large UBOs | Reset each frame |
| `DynamicSurfaceCache` | Transient geometry (particles, tile maps) | TTL expiry |
| `VisibilityCache` | Occlusion query results per node | Updated by `occlusion` module |

`TextureCache` and `ShaderCache` each receive resource events via `std::sync::mpsc::Receiver<ResourceEvent>` set up at `Renderer::new()` ([fyrox-impl/src/renderer/mod.rs:623-635]()). When a texture or shader is reloaded, the cache entry is invalidated and re-uploaded automatically.

The `flush()` method ([fyrox-impl/src/renderer/mod.rs:775-778]()) clears `texture_cache` and `geometry_cache` entirely, forcing a full re-upload. It is expensive and should be avoided in hot paths.

Sources: [fyrox-impl/src/renderer/mod.rs:871-927](), [fyrox-impl/src/renderer/mod.rs:623-635]()

---

## Statistics

`Statistics` (re-exported via `pub use stats::*` from [fyrox-impl/src/renderer/mod.rs:103]()) is returned by `Renderer::get_statistics()` ([fyrox-impl/src/renderer/mod.rs:706-708]()). It aggregates per-frame rendering metrics.

`RenderPassStatistics` tracks draw call count and triangle count for a single pass. `SceneStatistics` in `RenderDataContainer::statistics` ([fyrox-impl/src/renderer/mod.rs:222]()) tracks per-observer metrics including GBuffer, lighting, forward, and shadow pass statistics.

Custom passes return `RenderPassStatistics` from their `on_hdr_render` and `on_ldr_render` implementations; these are added to the frame totals.

Sources: [fyrox-impl/src/renderer/mod.rs:103](), [fyrox-impl/src/renderer/mod.rs:706-708](), [fyrox-impl/src/renderer/mod.rs:222]()

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/highlight.rs
- editor/src/overlay.rs
- fyrox-impl/src/renderer/bundle.rs
- fyrox-impl/src/renderer/mod.rs
- fyrox-impl/src/renderer/shadow/csm.rs
- fyrox-impl/src/renderer/shadow/point.rs
- fyrox-impl/src/renderer/shadow/spot.rs
- fyrox-material/src/shader/standard/widget.shader
- fyrox-ui/src/border.rs
- fyrox-ui/src/build.rs
- fyrox-ui/src/control.rs
- fyrox-ui/src/draw.rs
- fyrox-ui/src/formatted_text.rs
- fyrox-ui/src/formatted_text/run.rs
- fyrox-ui/src/lib.rs
- fyrox-ui/src/text.rs
- fyrox-ui/src/text_box.rs
- fyrox-ui/src/widget.rs

</details>



This page describes how shaders are defined, compiled, cached, and executed in Fyrox, covering the `.shader` file format, the widget shader, the material shader pipeline, and how the renderer caches GPU shader programs.

For the broader rendering pipeline (GBuffer, lighting, HDR, post-processing) that consumes these shaders, see [Rendering Pipeline](#5.1). For material resources and how they reference shaders, see [Asset Types](#3.2).

---

## Overview

Fyrox has two categories of shaders that serve distinct roles:

| Category | Description | Entry Point |
|---|---|---|
| **Material shaders** | `.shader` files loaded as `Shader` resources; attached to `Material` instances and used to render scene geometry | `fyrox-material/src/shader/` |
| **Internal renderer shaders** | Embedded GLSL strings compiled at startup for built-in passes (shadow maps, SSAO, UI, bloom, etc.) | `fyrox-impl/src/renderer/cache/shader/` |

Both categories converge at the `ShaderCache` and `RenderPassContainer`, which are the runtime GPU-side representations.

---

## Shader Definition File Format

Material shaders are stored as `.shader` files written in RON (Rusty Object Notation). The parser maps them into a `ShaderDefinition` struct (in `fyrox-material/src/shader/`).

A shader file has four top-level fields:

| Field | Type | Purpose |
|---|---|---|
| `name` | string | Human-readable identifier |
| `resources` | array | Texture samplers and uniform block declarations |
| `disabled_passes` | array of strings | Pass names where this shader must not render |
| `passes` | array | Named render passes, each with inline GLSL |

Each resource entry has:

| Field | Values |
|---|---|
| `name` | Binding name referenced in GLSL |
| `kind` | `Texture(kind: Sampler2D, fallback: White)` or `PropertyGroup([...])` |
| `binding` | Binding slot index |

Each pass entry has:

| Field | Values |
|---|---|
| `name` | Pass name, e.g. `"Forward"`, `"GBuffer"` |
| `vertex_shader` | Inline GLSL string |
| `fragment_shader` | Inline GLSL string |

**Widget shader structure** (abbreviated):

[fyrox-material/src/shader/standard/widget.shader:1-17]()

The widget shader declares two resources: a `fyrox_widgetTexture` sampler and a `fyrox_widgetData` property group. It disables the GBuffer and shadow passes, and defines a single `"Forward"` pass.

Sources: [fyrox-material/src/shader/standard/widget.shader:1-130]()

---

## The Widget Shader

The widget shader is the single shader used to render all UI elements (borders, text, gradients, images). It is distinct from scene rendering shaders.

**Widget Shader Flow Diagram**

```mermaid
flowchart LR
    WM["WidgetMaterial\n(widget.rs)"]
    MS["Material::standard_widget()"]
    WS["widget.shader\n(embedded)"]
    UI["UserInterface\n.standard_material"]
    UR["UiRenderer"]
    GPU["GPU Forward Pass"]

    UI --> WM
    WM --> MS
    MS --> WS
    UR --> WM
    UR --> GPU
```

Sources: [fyrox-ui/src/widget.rs:491-518](), [fyrox-ui/src/lib.rs:735]()

`WidgetMaterial` wraps a `MaterialResource` initialized by default from `Material::standard_widget()`, which embeds the `widget.shader` source.

[fyrox-ui/src/widget.rs:491-518]()

The `UserInterface` struct holds a `standard_material: WidgetMaterial` field used by `UiRenderer` when drawing widget geometry.

[fyrox-ui/src/lib.rs:735]()

### Widget Shader Uniforms

The `fyrox_widgetData` property group in the widget shader exposes the following uniforms, read from widget draw commands at render time:

| Uniform | Purpose |
|---|---|
| `worldMatrix` | 2D widget transform |
| `projectionMatrix` | Screen-space projection |
| `brushType` | `0` = solid, `1` = linear gradient, `2` = radial gradient |
| `solidColor` | Color for solid brush |
| `gradientOrigin`, `gradientEnd` | Gradient endpoints |
| `gradientStops`, `gradientColors` | Gradient stop positions and colors |
| `gradientPointCount` | Number of active gradient stops |
| `isFont` | When `1`, samples the red channel of the texture (font atlas) |
| `resolution` | Framebuffer size (for coordinate conversion) |
| `boundsMin`, `boundsMax` | Widget bounding box in screen space |
| `cornerRadius` | Rounded corner radius |
| `opacity` | Widget transparency |

[fyrox-material/src/shader/standard/widget.shader:42-115]()

---

## Material Shader System

Scene geometry is rendered using the material shader pipeline. Each `Material` holds a reference to a `Shader` resource and a set of property bindings that override shader defaults.

**Material-to-GPU Pipeline**

```mermaid
flowchart TD
    SN["Scene Node\n(Mesh, Terrain, etc.)"]
    MR["MaterialResource"]
    SR["Shader resource\n(Shader)"]
    SD["ShaderDefinition\n.resources / .passes"]
    SC["ShaderCache"]
    RPC["RenderPassContainer"]
    RDB["RenderDataBundle\n.write_uniforms()"]
    GPU["GPU Draw Call"]

    SN --> MR
    MR --> SR
    SR --> SD
    SD --> SC
    SC --> RPC
    MR --> RDB
    RDB --> RPC
    RPC --> GPU
```

Sources: [fyrox-impl/src/renderer/bundle.rs:394-500](), [fyrox-impl/src/renderer/mod.rs:73-97]()

### Uniform Assembly

When a `RenderDataBundle` is rendered, `write_uniforms()` reads the material's property groups and writes them to a `StaticUniformBuffer`. The key logic walks `shader.definition.resources`, skips built-in groups, then for each `PropertyGroup` resource calls `write_with_material()`:

[fyrox-impl/src/renderer/bundle.rs:394-440]()

`write_with_material()` iterates shader property definitions in order (preserving GPU layout) and copies matching material properties, falling back to shader defaults on type mismatch:

[fyrox-impl/src/renderer/bundle.rs:238-317]()

Texture bindings are resolved through `make_texture_binding()`, which queries `TextureCache` for the GPU texture and falls back to a sampler-specific default texture if the material has no binding:

[fyrox-impl/src/renderer/bundle.rs:350-392]()

### Built-in Pass Names

Shaders that should participate in shadow passes or the GBuffer use standard pass names. The renderer defines these as `LazyLock<ImmutableString>` constants:

| Constant | Pass Name |
|---|---|
| `GBUFFER_PASS_NAME` | `"GBuffer"` |
| `DIRECTIONAL_SHADOW_PASS_NAME` | `"DirectionalShadow"` |
| `SPOT_SHADOW_PASS_NAME` | `"SpotShadow"` |
| `POINT_SHADOW_PASS_NAME` | `"PointShadow"` |

[fyrox-impl/src/renderer/mod.rs:115-132]()

---

## ShaderCache

`ShaderCache` (in `fyrox-impl/src/renderer/cache/shader/`) manages the mapping from `Shader` resources to compiled `RenderPassContainer` instances on the GPU. It is a field of `Renderer`:

[fyrox-impl/src/renderer/mod.rs:402]()

**ShaderCache Lifetime Diagram**

```mermaid
stateDiagram-v2
    [*] --> Miss : "shader not in cache"
    Miss --> Compile : "compile GLSL via GraphicsServer"
    Compile --> Cached : "store RenderPassContainer"
    Cached --> Invalidated : "ResourceEvent (shader reload)"
    Invalidated --> Miss : "entry removed"
    Cached --> Hit : "render call"
    Hit --> Cached
```

Sources: [fyrox-impl/src/renderer/mod.rs:620-677]()

The renderer registers a `Receiver<ResourceEvent>` for shader events at construction time and uses it each frame to evict stale cache entries when shaders are reloaded from disk:

[fyrox-impl/src/renderer/mod.rs:630-635]()

The `ShaderCache` is exposed through `SceneRenderPassContext` so that custom render passes can compile and cache their own shaders:

[fyrox-impl/src/renderer/mod.rs:464-468]()

---

## RenderPassContainer

`RenderPassContainer` is the primary handle to a compiled, ready-to-run shader for internal renderer passes (it is also the output of `ShaderCache` for material shaders).

Internal shaders are embedded directly into the binary as string literals and loaded at renderer startup. Examples:

```
// In highlight.rs
RenderPassContainer::from_str(server, include_str!("../resources/shaders/highlight.shader"))

// In overlay.rs
RenderPassContainer::from_str(server, include_str!("../resources/shaders/overlay.shader"))
```

[editor/src/highlight.rs:80-84]()  
[editor/src/overlay.rs:65-69]()

### run_pass()

`RenderPassContainer::run_pass()` executes one named pass of a shader. Callers assemble a `RenderMaterial` from `binding()` calls (texture+sampler pairs or `PropertyGroup` blocks) and pass it to `run_pass()`:

[editor/src/highlight.rs:167-196]()

**run_pass Arguments Summary**

| Argument | Type | Purpose |
|---|---|---|
| `instance_count` | `usize` | Geometry instance count |
| `pass_name` | `&ImmutableString` | Which pass to run |
| `framebuffer` | `&GpuFrameBuffer` | Render target |
| `geometry` | GPU geometry | Vertex/index data |
| `viewport` | `Rect<i32>` | Scissor/viewport rect |
| `material` | `&RenderMaterial` | Texture and uniform bindings |
| `uniform_buffer_cache` | `&mut UniformBufferCache` | Buffer allocation |

---

## Shader Resource Binding Helpers

Three helper functions in `fyrox-impl/src/renderer/cache/shader/` provide an ergonomic API for building `RenderMaterial` values passed to `run_pass()`:

| Function | Purpose |
|---|---|
| `binding("name", (texture, sampler))` | Binds a texture+sampler pair to a named resource |
| `binding("name", &property_group)` | Binds a `PropertyGroup` to a named uniform block |
| `property("name", &value)` | Adds a typed scalar/vector/matrix to a `PropertyGroup` |

Usage pattern from `blit_pixels()` in the renderer:

[fyrox-impl/src/renderer/mod.rs:560-588]()

---

## Shader System Component Map

```mermaid
flowchart TB
    subgraph "Asset Layer"
        ShaderFile[".shader file\n(RON)"]
        ShaderDef["ShaderDefinition\n(fyrox-material/src/shader/)"]
        ShaderRes["Shader resource\n(fyrox-material::shader::Shader)"]
        ShaderFile --> ShaderDef
        ShaderDef --> ShaderRes
    end

    subgraph "Material Layer"
        MatRes["MaterialResource\n(fyrox-material::Material)"]
        MatRes --> ShaderRes
    end

    subgraph "Renderer Cache Layer"
        ShaderCache["ShaderCache\n(renderer/cache/shader/)"]
        RPC["RenderPassContainer"]
        ShaderRes --> ShaderCache
        ShaderCache --> RPC
    end

    subgraph "Execution Layer"
        RM["RenderMaterial"]
        PG["PropertyGroup"]
        UBC["UniformBufferCache"]
        FBO["GpuFrameBuffer"]
        RPC --> |"run_pass()"| FBO
        RM --> RPC
        PG --> RM
        UBC --> RPC
    end

    subgraph "Widget Shader"
        WShader["widget.shader\n(fyrox-material/src/shader/standard/)"]
        WMat["WidgetMaterial\n(fyrox-ui/src/widget.rs)"]
        UI["UserInterface\n.standard_material"]
        UiR["UiRenderer"]
        WShader --> WMat
        WMat --> UI
        UiR --> UI
        UiR --> RPC
    end
```

Sources: [fyrox-impl/src/renderer/mod.rs:378-417](), [fyrox-ui/src/widget.rs:491-518](), [fyrox-material/src/shader/standard/widget.shader:1-17](), [fyrox-impl/src/renderer/bundle.rs:394-500]()

---

# Page: Shadow Mapping

# Shadow Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/highlight.rs
- editor/src/overlay.rs
- fyrox-impl/src/renderer/bundle.rs
- fyrox-impl/src/renderer/mod.rs
- fyrox-impl/src/renderer/shadow/csm.rs
- fyrox-impl/src/renderer/shadow/point.rs
- fyrox-impl/src/renderer/shadow/spot.rs

</details>



Shadow mapping is a technique used in Fyrox Engine to render realistic shadows cast by light sources in a scene. This document covers the shadow mapping implementation in Fyrox, including different shadow map types, quality settings, and implementation details. For information about the general rendering pipeline, see [Rendering Pipeline](#5.1).

## Overview

Fyrox implements a robust shadow mapping system that supports three types of light sources:

1. **Directional Lights**: Using Cascaded Shadow Maps (CSM)
2. **Spot Lights**: Using standard depth shadow maps
3. **Point Lights**: Using cubemap shadow maps

Each shadow map type is optimized for its corresponding light type and includes features like variable precision, filtering, and cascaded quality levels to balance performance and visual quality.

```mermaid
flowchart TD
    subgraph "Shadow Mapping System"
        ShadowMapTypes["Shadow Map Types"]
        CSM["Cascaded Shadow Maps\n(Directional Lights)"]
        SpotShadow["Spot Shadow Maps\n(Spot Lights)"]
        PointShadow["Point Shadow Maps\n(Point Lights)"]
        
        QualitySettings["Quality Settings"]
        QualityPresets["Presets: Ultra/High/Medium/Low"]
        PrecisionOptions["Precision: Full/Half"]
        
        PCF["Percentage-Closer Filtering"]
        Cascading["Cascading Technique"]
    end
    
    ShadowMapTypes --> CSM
    ShadowMapTypes --> SpotShadow
    ShadowMapTypes --> PointShadow
    
    QualitySettings --> QualityPresets
    QualitySettings --> PrecisionOptions
    QualitySettings --> PCF
    QualitySettings --> Cascading
    
    CSM --> Cascading
    SpotShadow --> Cascading
    PointShadow --> Cascading
```

Sources: [fyrox-impl/src/renderer/mod.rs:127-133](), [fyrox-impl/src/renderer/mod.rs:142-195]()

## Shadow Map Types

### Cascaded Shadow Maps (CSM)

Cascaded Shadow Maps divide the view frustum into multiple sections (cascades), each with its own shadow map. This provides high-resolution shadows for nearby objects while using lower-resolution shadow maps for distant objects.

```mermaid
graph TD
    subgraph "Cascaded Shadow Maps"
        CameraFrustum["Camera Frustum"]
        Cascade1["Cascade 1 (Near)"]
        Cascade2["Cascade 2 (Mid)"]
        Cascade3["Cascade 3 (Far)"]
        
        SMGen1["Shadow Map Generator 1\n(High Resolution)"]
        SMGen2["Shadow Map Generator 2\n(Medium Resolution)"]
        SMGen3["Shadow Map Generator 3\n(Low Resolution)"]
        
        ShadowMaps["Combined Shadow Maps"]
    end
    
    CameraFrustum --> Cascade1
    CameraFrustum --> Cascade2
    CameraFrustum --> Cascade3
    
    Cascade1 --> SMGen1
    Cascade2 --> SMGen2
    Cascade3 --> SMGen3
    
    SMGen1 --> ShadowMaps
    SMGen2 --> ShadowMaps
    SMGen3 --> ShadowMaps
```

Fyrox's CSM implementation supports two methods of splitting the view frustum:
- **Absolute**: Using fixed far plane values for each cascade
- **Relative**: Using fractions of the camera's far plane distance

The renderer calculates an appropriate orthographic projection for each cascade and renders the scene from the directional light's perspective.

Sources: [fyrox-impl/src/renderer/shadow/csm.rs:143-292]()

### Spot Shadow Maps

Spot shadow maps use a standard depth texture to store shadow information for spot lights. Similar to CSM, spot shadow maps also use a cascading technique with three different quality levels based on distance from the camera.

```mermaid
graph TD
    subgraph "Spot Shadow Mapping"
        SpotLight["Spot Light"]
        LightFrustum["Light Frustum"]
        
        SpotCascade1["Cascade 1\n(Closest to Camera)"]
        SpotCascade2["Cascade 2\n(Medium Distance)"]
        SpotCascade3["Cascade 3\n(Far from Camera)"]
        
        SpotShadowTexture["Spot Shadow Depth Texture"]
    end
    
    SpotLight --> LightFrustum
    LightFrustum --> SpotCascade1
    LightFrustum --> SpotCascade2
    LightFrustum --> SpotCascade3
    
    SpotCascade1 --> |"High Resolution"| SpotShadowTexture
    SpotCascade2 --> |"Medium Resolution"| SpotShadowTexture
    SpotCascade3 --> |"Low Resolution"| SpotShadowTexture
```

The spot shadow renderer uses perspective projection matrices to create shadow maps from the light's point of view.

Sources: [fyrox-impl/src/renderer/shadow/spot.rs:52-182]()

### Point Shadow Maps

Point shadow maps use cubemaps to render shadows in all directions around a point light. The renderer creates six shadow maps, one for each face of the cubemap (+X, -X, +Y, -Y, +Z, -Z).

```mermaid
graph TD
    subgraph "Point Shadow Mapping"
        PointLight["Point Light"]
        CubemapFaces["Six Cubemap Faces"]
        
        Face1["+X Face"]
        Face2["-X Face"]
        Face3["+Y Face"]
        Face4["-Y Face"]
        Face5["+Z Face"]
        Face6["-Z Face"]
        
        PointCascades["Three Cascades\nBased on Distance"]
        
        ShadowCubemap["Shadow Cubemap"]
    end
    
    PointLight --> CubemapFaces
    CubemapFaces --> Face1
    CubemapFaces --> Face2
    CubemapFaces --> Face3
    CubemapFaces --> Face4
    CubemapFaces --> Face5
    CubemapFaces --> Face6
    
    Face1 --> PointCascades
    Face2 --> PointCascades
    Face3 --> PointCascades
    Face4 --> PointCascades
    Face5 --> PointCascades
    Face6 --> PointCascades
    
    PointCascades --> ShadowCubemap
```

For each face, the renderer uses a 90-degree field of view perspective projection and renders the scene from that perspective. Like the other shadow map types, point shadows also use a cascading technique with different resolutions based on distance.

Sources: [fyrox-impl/src/renderer/shadow/point.rs:47-253]()

## Integration with the Rendering Pipeline

The shadow mapping system is tightly integrated with Fyrox's rendering pipeline. Shadows are generated in dedicated render passes before the main lighting pass.

```mermaid
sequenceDiagram
    participant Scene
    participant ShadowMapper as "Shadow Mapping System"
    participant GBuffer as "G-Buffer Pass"
    participant LightPass as "Light Pass"
    participant FinalRender as "Final Render"

    Scene->>ShadowMapper: Render directional shadows (CSM)
    Note over ShadowMapper: Generate cascaded shadow maps
    
    Scene->>ShadowMapper: Render spot shadows
    Note over ShadowMapper: Generate spot shadow maps
    
    Scene->>ShadowMapper: Render point shadows
    Note over ShadowMapper: Generate cubemap shadow maps
    
    Scene->>GBuffer: Render scene to G-Buffer
    
    GBuffer->>LightPass: G-Buffer textures
    ShadowMapper->>LightPass: Shadow maps
    
    Note over LightPass: Apply lighting with shadows
    
    LightPass->>FinalRender: Apply post-processing
```

Sources: [fyrox-impl/src/renderer/mod.rs:936-989]()

## Shadow Map Quality Settings

Fyrox provides extensive control over shadow quality through the `QualitySettings` structure.

### Shadow Precision

The engine offers two precision options for shadow maps:

```rust
pub enum ShadowMapPrecision {
    // Shadow map will use 2 times less memory by switching to 16bit pixel format,
    // but "shadow acne" may occur.
    Half,
    // Shadow map will use 32bit pixel format. This option gives highest quality,
    // but could be less performant than `Half`.
    Full,
}
```

Sources: [fyrox-impl/src/renderer/mod.rs:159-166]()

### CSM Settings

Cascaded Shadow Maps have their own dedicated settings:

```rust
pub struct CsmSettings {
    // Whether cascaded shadow maps enabled or not.
    pub enabled: bool,
    // Size of texture for each cascade.
    pub size: usize,
    // Bit-wise precision for each cascade, the lower precision the better performance is,
    // but the more artifacts may occur.
    pub precision: ShadowMapPrecision,
    // Whether to use Percentage-Closer Filtering or not.
    pub pcf: bool,
}
```

Sources: [fyrox-impl/src/renderer/mod.rs:172-186]()

### Quality Presets

Fyrox includes predefined quality presets that can be used as starting points:

```mermaid
graph LR
    subgraph "Quality Presets"
        Ultra["Ultra Quality\n- Largest shadow maps\n- Full precision\n- PCF enabled"]
        High["High Quality\n- Large shadow maps\n- Full precision\n- PCF enabled"]
        Medium["Medium Quality\n- Medium shadow maps\n- Half precision\n- PCF disabled"]
        Low["Low Quality\n- Minimal shadows\n- Half precision\n- PCF disabled"]
    end
    
    Ultra --> High --> Medium --> Low
```

Sources: [fyrox-impl/src/renderer/mod.rs:275-431]()

## Implementation Details

### Shadow Map Rendering

Shadow map rendering follows these general steps:

1. **Setup View & Projection**: Compute appropriate view and projection matrices for the light
2. **Render Scene**: Render the scene from the light's perspective, storing depth information
3. **Filter (Optional)**: Apply PCF to soften shadow edges
4. **Use in Lighting**: Sample the shadow maps during lighting pass

```mermaid
flowchart TD
    subgraph "Shadow Map Rendering Process"
        A["Setup View/Projection Matrix"]
        B["Clear Shadow Map"]
        C["Render Scene to Shadow Map"]
        D["Apply Filtering (Optional)"]
        E["Use in Lighting Pass"]
    end
    
    A --> B --> C --> D --> E
```

Sources: [fyrox-impl/src/renderer/shadow/csm.rs:164-267](), [fyrox-impl/src/renderer/shadow/spot.rs:116-178](), [fyrox-impl/src/renderer/shadow/point.rs:171-251]()

### Code Architecture

The shadow mapping system is organized into well-defined classes and structures:

```mermaid
classDiagram
    class ShadowMapPrecision {
        <<enum>>
        Half
        Full
    }
    
    class CsmSettings {
        enabled: bool
        size: usize
        precision: ShadowMapPrecision
        pcf: bool
    }
    
    class CsmRenderer {
        cascades: [Cascade; CSM_NUM_CASCADES]
        size: usize
        precision: ShadowMapPrecision
        render()
    }
    
    class Cascade {
        frame_buffer: GpuFrameBuffer
        view_proj_matrix: Matrix4
        z_far: f32
        texture()
    }
    
    class SpotShadowMapRenderer {
        precision: ShadowMapPrecision
        cascades: [GpuFrameBuffer; 3]
        size: usize
        render()
    }
    
    class PointShadowMapRenderer {
        precision: ShadowMapPrecision
        cascades: [GpuFrameBuffer; 3]
        size: usize
        faces: [PointShadowCubeMapFace; 6]
        render()
    }
    
    class PointShadowCubeMapFace {
        face: CubeMapFace
        look: Vector3
        up: Vector3
    }
    
    CsmSettings --> ShadowMapPrecision
    CsmRenderer o-- Cascade
    CsmRenderer --> ShadowMapPrecision
    SpotShadowMapRenderer --> ShadowMapPrecision
    PointShadowMapRenderer o-- PointShadowCubeMapFace
    PointShadowMapRenderer --> ShadowMapPrecision
```

Sources: [fyrox-impl/src/renderer/shadow/csm.rs:20-293](), [fyrox-impl/src/renderer/shadow/spot.rs:20-182](), [fyrox-impl/src/renderer/shadow/point.rs:20-253]()

## Performance Considerations

Shadow mapping can be computationally expensive. Fyrox provides several mechanisms to optimize performance:

1. **Cascaded Quality**: Higher quality for nearby areas, lower quality for distant areas
2. **Variable Precision**: Choose between half and full precision based on performance needs
3. **Fade-out Range**: Shadows gradually fade out at distance to avoid sharp cutoffs
4. **Size Control**: Ability to adjust shadow map size for each light type
5. **Optimized Culling**: Objects outside the shadow frustum are skipped

The engine also provides controls for maximum shadow distances and other parameters on a per-light-type basis.

```mermaid
graph TD
    subgraph "Performance Optimization"
        A["Shadow Map Settings"]
        B["Quality Controls"]
        C["Distance Controls"]
        D["Rendering Optimizations"]
        
        B1["Map Size"]
        B2["Precision"]
        B3["PCF (Filtering)"]
        
        C1["Max Shadow Distance"]
        C2["Fade-out Range"]
        
        D1["Cascaded Shadow Maps"]
        D2["Frustum Culling"]
        D3["Distance-based Cascades"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> B1
    B --> B2
    B --> B3
    
    C --> C1
    C --> C2
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [fyrox-impl/src/renderer/mod.rs:275-431]()

## Conclusion

The shadow mapping system in Fyrox provides a flexible and efficient way to add realistic shadows to your 3D scenes. By supporting multiple light types and offering various quality settings, it allows developers to find the right balance between visual quality and performance for their specific application.

---

# Page: Scene System

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/2d.rs
- fyrox-core/src/log.rs
- fyrox-core/src/pool/mod.rs
- fyrox-core/src/pool/multiborrow.rs
- fyrox-core/src/pool/payload.rs
- fyrox-graph/src/lib.rs
- fyrox-graphics/src/error.rs
- fyrox-impl/src/engine/error.rs
- fyrox-impl/src/resource/model/mod.rs
- fyrox-impl/src/scene/graph/mod.rs
- fyrox-impl/src/scene/mod.rs
- fyrox-impl/src/scene/node/mod.rs
- fyrox-ui/src/node/mod.rs

</details>



The Scene System in Fyrox Engine is a fundamental architecture that organizes and manages the game world. It provides structures for representing spatial relationships between objects, rendering mechanisms, and specialized subsystems for 2D and 3D game development. This page covers the core components of the Scene System, focusing on its organization and primary features.

For resource management details, see [Resource Management](#3). For specifics about the rendering pipeline, see [Rendering System](#5).

## Overview

The Scene System serves as the central organizing structure in Fyrox, managing game objects (referred to as nodes) in a hierarchical graph. It provides mechanisms for:

1. Organizing entities in a parent-child relationship
2. Transforming nodes in local and world space
3. Updating and rendering game objects
4. Supporting specialized node types for various game features
5. Managing cameras, lighting, and visual effects

```mermaid
graph TD
    subgraph "Scene System"
        Scene["Scene"] --> Graph["Scene Graph"]
        Graph --> Node["Node"]
        Node --> |"contains"|Component["Components"]
        Node --> |"may have"|Children["Child Nodes"]
        
        Scene --> |"manages"|Physics["Physics Simulation"]
        Scene --> |"contains"|Camera["Camera System"]
        Scene --> |"contains"|Light["Lighting System"]
        Scene --> |"may contain"|TileMap["TileMap System"]
        Scene --> |"may contain"|NavMesh["Navigation System"]
    end
```

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:53-84]()

## Scene Graph

The Scene Graph is the core data structure of the Scene System, organizing all game objects in a hierarchical tree. Each node in the graph can have a parent and multiple children, creating a transformation hierarchy.

```mermaid
classDiagram
    class Scene {
        +graph: Graph
        +update(dt: f32)
        +physics_step()
        +pre_render()
        +render(context)
    }
    
    class Graph {
        +root: Handle~Node~
        +base_nodes: Pool~Base~
        +add_node(node: Node) Handle~Node~
        +find_by_name(name: String) Handle~Node~
        +try_get(handle: Handle~Node~) Option~&Node~
        +try_get_mut(handle: Handle~Node~) Option~&mut Node~
    }
    
    class Node {
        +name: String
        +parent: Handle~Node~
        +children: Vec~Handle~Node~~
        +local_transform: Transform
        +update(context)
        +pre_render(context)
        +render(context)
        +global_transform() Matrix4~f32~
    }
    
    class Base {
        +name: String
        +parent: Handle~Node~
        +children: Vec~Handle~Node~~
        +local_transform: Transform
        +visibility: bool
    }
    
    Scene --> Graph
    Graph --> Node: contains
    Node --|> Base: extends
    Node --> Node: parent/child
```

The Scene Graph provides several key capabilities:

1. **Hierarchical Organization**: Nodes can be arranged in parent-child relationships, allowing for complex scene structures
2. **Transform Inheritance**: Child nodes inherit transforms from their parents
3. **Scene Traversal**: The graph can be traversed for operations like rendering, physics updates, and other scene-wide processes
4. **Node Management**: Nodes can be added, removed, and looked up by name or handle

Every node in the scene graph has a local transform that defines its position, rotation, and scale relative to its parent. The global transform of a node is calculated by combining its local transform with the global transform of its parent.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:67-84]()

## Node System

The Node System provides different types of specialized nodes for building game worlds. Every node has a base structure with common properties and can be extended with components to add specific behaviors.

```mermaid
graph TD
    subgraph "Node Hierarchy"
        Base["Base (Common Properties)"]
        Node["Node (Abstract)"]
        
        Base --> Node
        
        Node --> Camera["Camera"]
        Node --> Light["Light"]
        Node --> Mesh["Mesh"]
        Node --> TileMap["TileMap"]
        Node --> Sound["Sound"]
        Node --> ParticleSystem["ParticleSystem"]
        Node --> NavMesh["Navigation Mesh"]
        
        Light --> PointLight["Point Light"]
        Light --> SpotLight["Spot Light"]
        Light --> DirectionalLight["Directional Light"]
        
        Camera --> PerspectiveCamera["Perspective Camera"]
        Camera --> OrthographicCamera["Orthographic Camera"]
    end
```

### Base Properties

All nodes share common properties defined in the `Base` structure:

- **Name**: Identifying string for the node
- **Parent**: Handle to the parent node
- **Children**: List of handles to child nodes
- **Local Transform**: Position, rotation, and scale relative to parent
- **Visibility**: Flag controlling whether the node is rendered

### Node Types

The Scene System provides various specialized node types:

1. **Camera**: Defines viewports into the scene (perspective or orthographic)
2. **Light**: Provides illumination (point, spot, or directional)
3. **Mesh**: Renders 3D or 2D geometry
4. **TileMap**: Creates 2D worlds using tiles (described in more detail below)
5. **NavMesh**: Enables pathfinding for AI entities
6. **Sound**: Plays audio in 3D space
7. **ParticleSystem**: Renders particle effects

Each node type implements specific functionality through the NodeTrait interface, which defines methods for updating, rendering, and other specialized behaviors.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:72-82](), [examples/2d.rs:60-131]()

## Camera System

The Camera System defines viewports that determine how the scene is rendered. Cameras capture the scene from specific positions and projections, rendering to the screen or render targets.

```mermaid
classDiagram
    class Camera {
        +projection: Projection
        +view_matrix: Matrix4~f32~
        +projection_matrix: Matrix4~f32~
        +calculate_view_matrix()
        +calculate_projection_matrix()
    }
    
    class Projection {
        <<enumeration>>
        Perspective(PerspectiveProjection)
        Orthographic(OrthographicProjection)
    }
    
    class PerspectiveProjection {
        +fov: f32
        +aspect_ratio: f32
        +z_near: f32
        +z_far: f32
    }
    
    class OrthographicProjection {
        +vertical_size: f32
        +z_near: f32
        +z_far: f32
    }
    
    Camera --> Projection
    Projection --> PerspectiveProjection
    Projection --> OrthographicProjection
```

Key features of the Camera System:

1. **Multiple Projection Types**: Supports both perspective and orthographic projections
2. **View and Projection Matrices**: Generates matrices for transforming scene objects into view space
3. **Frustum Culling**: Optimizes rendering by discarding objects outside the camera's view
4. **Camera Controllers**: Can be extended with controllers for player movement, cinematic sequences, etc.

In 2D games, orthographic cameras are typically used to provide a flat view of the scene, while 3D games generally use perspective cameras to create depth.

The code example in `examples/2d.rs` demonstrates creating an orthographic camera for a 2D scene:

```rust
let camera = CameraBuilder::new(BaseBuilder::new())
    .with_projection(Projection::Orthographic(OrthographicProjection {
        z_near: -0.1,
        z_far: 16.0,
        vertical_size: 2.0,
    }))
    .build(&mut scene.graph);
```

Sources: [examples/2d.rs:63-69]()

## TileMap System

The TileMap System is a specialized feature for 2D game development that allows creating game worlds using small reusable tiles. This system is particularly useful for creating platformers, top-down games, and other 2D genres.

```mermaid
classDiagram
    class TileMap {
        +tile_set: InheritableVariable~Option~TileSetResource~~
        +tiles: InheritableVariable~Option~TileMapDataResource~~
        +tile_scale: InheritableVariable~Vector2~f32~~
        +active_brush: InheritableVariable~Option~TileMapBrushResource~~
        +before_effects: Vec~TileMapEffectRef~
        +after_effects: Vec~TileMapEffectRef~
        +get_tile_at(position: Vector2~i32~) Option~Tile~
        +set_tile_at(position: Vector2~i32~, handle: TileDefinitionHandle)
        +clear()
    }
    
    class TileSet {
        +pages: TileGridMap~TileSetPage~
        +colliders: Vec~TileSetColliderLayer~
        +properties: Vec~TileSetPropertyLayer~
        +get_tile_render_data(handle: TileDefinitionHandle) Option~TileRenderData~
        +has_tile_at(page: Vector2~i32~, tile: Vector2~i32~) bool
    }
    
    class TileMapBrush {
        +tile_set: Option~TileSetResource~
        +pages: TileGridMap~TileMapBrushPage~
        +macros: BrushMacroInstanceList
        +tile_set() Option~TileSetResource~
        +has_tile_at(page: Vector2~i32~, tile: Vector2~i32~) bool
    }
    
    class Tile {
        +position: Vector2~i32~
        +definition_handle: TileDefinitionHandle
    }
    
    class TileDefinitionHandle {
        +page: Vector2~i16~
        +tile: Vector2~i16~
        +is_empty() bool
        +page() Vector2~i32~
        +tile() Vector2~i32~
    }
    
    TileMap --> TileSet: references
    TileMap --> "0..*" Tile: contains
    TileMap --> TileMapBrush: can use
    Tile --> TileDefinitionHandle: references
    TileMapBrush --> TileSet: references
```

### Key Components

The TileMap System consists of several interrelated components:

#### TileMap

The `TileMap` is a node type that represents a 2D grid of tiles. It references a `TileSet` resource that defines the appearance and properties of the tiles.

Key properties of TileMap:
- **TileSet**: Source of tile definitions
- **Tiles**: Collection of tiles with their positions
- **TileScale**: Size scaling for rendering tiles
- **Effects**: Processing hooks for custom rendering

#### TileSet

The `TileSet` is a resource that stores definitions for all tiles used in a TileMap. It organizes tiles into pages, with each tile having a unique identifier based on its page and position.

Key features of TileSet:
- **Pages**: Collections of tile definitions organized into pages
- **Colliders**: Define collision shapes for tiles
- **Properties**: Define custom properties for gameplay mechanics

#### TileMapBrush

The `TileMapBrush` is a tool for painting tiles onto a TileMap. It represents a collection of tiles arranged in a specific shape.

Key features of TileMapBrush:
- **TileSet**: Reference to the TileSet containing tile definitions
- **Pages**: Collections of brush patterns
- **Macros**: Automated tools for complex tile arrangements

#### TileDefinitionHandle

The `TileDefinitionHandle` is a unique identifier for a tile within a TileSet. It combines the page coordinates and tile coordinates to locate a specific tile definition.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:940-1025](), [fyrox-impl/src/scene/tilemap/tileset.rs:105-145](), [fyrox-impl/src/scene/tilemap/brush.rs:241-344](), [fyrox-impl/src/scene/tilemap/tile_source.rs:82-212]()

## TileMap Editor Integration

The Fyrox Engine includes a comprehensive editor for TileMaps, allowing designers to create and edit 2D worlds visually.

```mermaid
graph TD
    subgraph "TileMap Editor System"
        TileMapEditorPlugin["TileMapEditorPlugin"]
        TileSetEditor["TileSetEditor"]
        TileMapPanel["TileMapPanel"]
        PaletteWidget["PaletteWidget"]
        
        TileMapEditorPlugin --> TileSetEditor
        TileMapEditorPlugin --> TileMapPanel
        
        TileSetEditor --> PaletteWidget: "uses for tile selection"
        TileMapPanel --> PaletteWidget: "uses for tile selection"
        
        TileDrawState["TileDrawState (shared)"]
        
        TileMapEditorPlugin --> TileDrawState: "manages"
        TileSetEditor --> TileDrawState: "reads/writes"
        TileMapPanel --> TileDrawState: "reads/writes"
        PaletteWidget --> TileDrawState: "reads/writes"
        
        DrawingMode["DrawingMode"]
        DrawingMode --> TileDrawState: "part of"
    end
```

### Editor Components

The TileMap Editor consists of several integrated components:

#### TileMapEditorPlugin

The main plugin that integrates TileMap editing into the Fyrox Editor. It manages the TileMap interaction mode, the TileMap panel, and the TileSet editor.

#### TileSetEditor

A window for editing TileSets and TileMapBrushes. It provides tools for creating and modifying tile definitions, including their visual appearance, collision shapes, and properties.

#### TileMapPanel

A control panel for editing TileMaps. It provides tools for painting tiles, erasing tiles, filling areas, and other tile manipulation operations.

#### PaletteWidget

A widget for displaying and selecting tiles. It shows the available tiles in a grid and allows the user to select tiles for painting.

#### TileDrawState

A shared state that coordinates the actions between the different editor components. It tracks the currently selected tiles, the active drawing mode, and other editing state.

#### DrawingMode

The different modes for drawing tiles:
- **Draw**: Paint tiles onto the TileMap
- **Erase**: Remove tiles from the TileMap
- **FloodFill**: Fill connected areas with the same tile type
- **Pick**: Select tiles from the TileMap
- **RectFill**: Fill rectangular areas with tiles
- **NineSlice**: Create borders and fills using nine-slice scaling
- **Line**: Draw lines of tiles

Sources: [editor/src/plugins/tilemap/mod.rs:290-317](), [editor/src/plugins/tilemap/tileset.rs:68-96](), [editor/src/plugins/tilemap/panel.rs:112-166](), [editor/src/plugins/tilemap/palette.rs:72-77]()

## Navigation System

The Navigation System provides pathfinding capabilities for AI-controlled entities. It uses a Navigation Mesh (NavMesh) to define the walkable areas of the scene and calculate optimal paths.

```mermaid
graph TD
    subgraph "Navigation System"
        NavMesh["Navigation Mesh"] --> Pathfinding["Pathfinding Algorithms"]
        NavMesh --> NavMeshGeneration["NavMesh Generation"]
        
        NavMesh --> Areas["Walkable Areas"]
        NavMesh --> Obstacles["Obstacles"]
        
        Pathfinding --> AStar["A* Algorithm"]
        Pathfinding --> FunnelAlgorithm["Funnel Algorithm"]
        
        NavAgent["Navigation Agent"] --> NavMesh
        NavAgent --> Path["Calculated Path"]
        NavAgent --> PathFollowing["Path Following Behavior"]
    end
```

Key features of the Navigation System:

1. **Navigation Mesh**: Defines walkable areas and obstacles
2. **Pathfinding Algorithms**: Calculates optimal paths between points
3. **Navigation Agents**: Entities that can follow calculated paths
4. **Dynamic Obstacles**: Support for moving obstacles that affect pathfinding

The Navigation System is integrated with the TileMap System, allowing for automatic generation of navigation meshes from tile-based levels.

## Scene Management Lifecycle

The Scene System defines a lifecycle for scene management that handles initialization, updates, and rendering. Understanding this lifecycle is essential for properly integrating game logic.

```mermaid
sequenceDiagram
    participant Engine
    participant Scene
    participant Graph
    participant Nodes
    participant Physics
    
    Engine->>Scene: update(dt)
    
    Scene->>Graph: pre_update(dt)
    Graph->>Nodes: pre_update(dt)
    
    Scene->>Physics: step()
    
    Scene->>Graph: update(dt)
    Graph->>Nodes: update(dt)
    
    Engine->>Scene: pre_render()
    Scene->>Graph: pre_render()
    Graph->>Nodes: pre_render()
    
    Engine->>Scene: render(context)
    Scene->>Graph: render(context)
    Graph->>Nodes: render(context)
```

The scene lifecycle consists of these main phases:

1. **Pre-Update**: Prepares nodes for the physics step
2. **Physics Step**: Simulates physics for the scene
3. **Update**: Updates node logic after physics
4. **Pre-Render**: Prepares nodes for rendering
5. **Render**: Renders nodes to the screen

Each node in the scene graph participates in this lifecycle, with different node types implementing specialized behavior for each phase.

## Conclusion

The Scene System is a fundamental component of the Fyrox Engine, providing a flexible and powerful framework for organizing game worlds. Through its hierarchical scene graph, specialized node types, and integrated subsystems like TileMap and Navigation, it offers a comprehensive solution for both 2D and 3D game development.

Key strengths of the Scene System include:

1. **Hierarchical Organization**: The scene graph provides a natural way to organize game objects
2. **Component-Based Architecture**: Nodes can be extended with components for specialized behavior
3. **Rich Node Types**: Built-in support for cameras, lights, tiles, and other game elements
4. **Integration with Editor**: Comprehensive tools for visual editing of scenes and tile maps
5. **Extensibility**: Ability to create custom node types and components for specific game needs

Understanding the Scene System is essential for effective development with Fyrox, as it forms the foundation upon which game worlds are built.

---

# Page: Scene Graph

# Scene Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/log.rs
- fyrox-core/src/pool/mod.rs
- fyrox-core/src/pool/multiborrow.rs
- fyrox-core/src/pool/payload.rs
- fyrox-graph/src/lib.rs
- fyrox-graphics/src/error.rs
- fyrox-impl/src/engine/error.rs
- fyrox-impl/src/resource/model/mod.rs
- fyrox-impl/src/scene/graph/mod.rs
- fyrox-impl/src/scene/mod.rs
- fyrox-impl/src/scene/node/mod.rs
- fyrox-ui/src/node/mod.rs

</details>



The Scene Graph in Fyrox Engine is a fundamental hierarchical structure that organizes and manages all objects in a game scene. It provides the backbone for object relationships, transformations, rendering order, and scene traversal.

## Purpose and Scope

This page covers the core concepts of the Scene Graph system, including node hierarchy, handle-based access, and operations for manipulating the graph structure. For information about specific node types and their properties, see [Camera System](#6.2), [TileMap System](#6.3), and [Navigation System](#6.4).

## Core Concepts

The Scene Graph is organized as a tree structure, where each node can have one parent and multiple children, creating a hierarchical organization of game objects.

### Node Hierarchy

```mermaid
graph TD
    subgraph "Scene Graph Structure"
        Root["Root Node"]
        NodeA["Node A"]
        NodeB["Node B"]
        NodeC["Node C"]
        NodeD["Node D"]
        NodeE["Node E"]
        NodeF["Node F"]
        
        Root --> NodeA
        Root --> NodeB
        NodeA --> NodeC
        NodeA --> NodeD
        NodeB --> NodeE
        NodeB --> NodeF
    end
```

Each node in the scene graph:
- Has a unique handle for identification
- May have a parent node (except the root)
- May have multiple child nodes
- Inherits transformations from its parent
- Can be any type of scene object (camera, mesh, light, etc.)

Sources: editor/src/world/graph/mod.rs:68-165

### Handle-Based Access System

Fyrox uses a handle-based system to reference nodes in the scene graph, which provides both memory safety and performance benefits.

```mermaid
classDiagram
    class "SceneGraph" {
        +nodes: Pool~Node~
        +try_get(handle: Handle~Node~): Option~&Node~
        +get(handle: Handle~Node~): &Node
        +get_mut(handle: Handle~Node~): &mut Node
        +add_node(node: Node): Handle~Node~
        +remove_node(handle: Handle~Node~)
        +link_nodes(child: Handle~Node~, parent: Handle~Node~)
        +unlink_node(handle: Handle~Node~)
    }
    
    class "Handle~Node~" {
        +index: u32
        +generation: u32
        +is_some(): bool
    }
    
    class "Node" {
        +name: String
        +local_transform: Transform
        +children: Vec~Handle~Node~~
        +parent: Handle~Node~
    }
    
    "SceneGraph" o-- "Handle~Node~" : contains
    "SceneGraph" o-- "Node" : manages
    "Node" --> "Handle~Node~" : references
```

The handle system:
- Uses `Handle<Node>` and `ErasedHandle` types to reference nodes
- Provides validation to prevent using invalid handles
- Abstracts memory management from the user
- Enables efficient node lookup and manipulation

Sources: editor/src/world/graph/mod.rs:75-99

## Scene Graph Operations

### Node Creation and Deletion

Nodes are created using builder patterns and added to the scene graph, which returns a handle to the new node:

```mermaid
sequenceDiagram
    participant Client
    participant SceneGraph
    participant NodeBuilder
    participant Node
    
    Client->>NodeBuilder: Create builder
    NodeBuilder->>NodeBuilder: Configure properties
    Client->>NodeBuilder: build(&mut scene.graph)
    NodeBuilder->>Node: Construct node
    NodeBuilder->>SceneGraph: add_node(node)
    SceneGraph-->>Client: Return handle
```

Sources: examples/2d.rs:60-105

### Hierarchy Manipulation

The Scene Graph provides operations to manipulate the node hierarchy:

- **Link nodes**: Connect a child node to a parent node
- **Unlink nodes**: Remove a node from its parent
- **Change node order**: Modify the order of children under a parent

Sources: editor/src/world/graph/mod.rs:169-225

## Scene Graph Visualization

### World Viewer

The Editor provides a World Viewer component that visualizes the scene graph as a tree, allowing users to:
- View the node hierarchy
- Select nodes for editing
- Drag and drop to rearrange the hierarchy
- Add/remove nodes

```mermaid
graph TB
    subgraph "Scene Graph Editor Integration"
        WorldViewer["WorldViewer
        (UI Component)"]
        TreeRoot["TreeRoot
        (UI Component)"]
        TreeItems["Tree Items
        (SceneItem)"]
        SceneGraph["Scene Graph"]
        Selection["Selection System"]
        
        WorldViewer --> TreeRoot
        TreeRoot --> TreeItems
        TreeItems --> SceneGraph
        TreeItems --> Selection
    end
```

Sources: editor/src/world/mod.rs:114-135, editor/src/world/mod.rs:214-280

### Hierarchy Modification

The editor supports modifying the scene graph hierarchy through drag-and-drop operations:

```mermaid
sequenceDiagram
    participant User
    participant WorldViewer
    participant CommandSystem
    participant SceneGraph
    
    User->>WorldViewer: Drag node A onto node B
    WorldViewer->>WorldViewer: Determine drop anchor
    WorldViewer->>CommandSystem: Create LinkNodesCommand
    CommandSystem->>SceneGraph: Execute command
    SceneGraph->>SceneGraph: Update hierarchy
    SceneGraph-->>WorldViewer: Notify of changes
    WorldViewer-->>User: Update visual representation
```

The drop anchor system determines how the dragged node will be positioned relative to the target:
- `OnTop`: Node becomes a child of the target
- `Side`: Node becomes a sibling of the target at a specific position

Sources: editor/src/world/graph/item.rs:73-74, editor/src/world/graph/mod.rs:169-225

## Usage Examples

### Creating a Basic 2D Scene

This example demonstrates creating a simple 2D scene with a camera, sprites, and lights:

```mermaid
flowchart TD
    subgraph "2D Scene Creation"
        A["Create empty scene"]
        B["Add camera with orthographic projection"]
        C["Create material for sprites"]
        D["Add sprite objects"]
        E["Add light sources"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

Sources: examples/2d.rs:59-137

### Scene Graph Access from Game Code

Game code typically accesses the scene graph through the scene handle and the graph property:

```mermaid
sequenceDiagram
    participant Game
    participant Engine
    participant Scene
    participant SceneGraph
    
    Game->>Engine: Get scene by handle
    Engine-->>Game: Return scene reference
    Game->>Scene: Access scene.graph
    Scene-->>Game: Return SceneGraph reference
    Game->>SceneGraph: Access/modify nodes
```

Sources: examples/2d.rs:155-181

## Technical Details

### Node Validation

The scene graph provides validation mechanisms to ensure nodes maintain a valid state:

- Checks for cyclic relationships
- Validates transforms
- Ensures proper parent-child links

Sources: editor/src/world/graph/mod.rs:256-262

### WorldViewerDataProvider Interface

This interface provides a way for external systems to interact with the World Viewer:

| Method | Purpose |
|--------|---------|
| `root_node()` | Returns the root node of the graph |
| `children_of(node)` | Returns all children of a node |
| `name_of(node)` | Returns the name of a node |
| `is_valid_handle(node)` | Checks if a handle is valid |
| `selection()` | Returns currently selected nodes |
| `on_change_hierarchy_request()` | Handles hierarchy change requests |
| `on_selection_changed()` | Called when selection changes |

Sources: editor/src/world/mod.rs:71-108, editor/src/world/graph/mod.rs:67-281

## Integration with Editor Systems

The Scene Graph integrates with several editor systems to provide a complete editing experience:

```mermaid
graph TD
    subgraph "Editor Integration"
        SceneGraph["Scene Graph"]
        WorldViewer["World Viewer"]
        Inspector["Inspector"]
        CommandSystem["Command System"]
        Selection["Selection System"]
        AssetSystem["Asset System"]
        
        SceneGraph <--> WorldViewer
        SceneGraph <--> Inspector
        SceneGraph <--> CommandSystem
        WorldViewer <--> Selection
        AssetSystem --> SceneGraph
    end
```

Sources: editor/src/world/mod.rs:378-893, editor/src/world/graph/mod.rs:18-58

## Summary

The Scene Graph in Fyrox is a versatile and powerful system that forms the backbone of scene management. It provides a hierarchical structure for organizing scene elements, efficient handle-based access to nodes, and a comprehensive set of operations for manipulating the graph. The editor integration allows for visual manipulation of the graph, making scene creation and editing intuitive and accessible.

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/2d.rs

</details>



This page covers the `Camera` scene node, its projection models, and all other built-in scene node types available in the Fyrox scene graph. For information on how these nodes are stored and managed in the graph, see the Scene Graph page ([6.1](#6.1)). For how the renderer consumes camera data, see the Rendering Pipeline page ([5.1](#5.1)).

---

## Camera Node

The `Camera` node is the primary viewport into a scene. A scene can contain multiple cameras; which one is active determines what is rendered to the screen. The `Camera` struct extends `Base` (the common node foundation) and adds projection, viewport, environment, and post-processing configuration.

**Key struct:** `Camera` in `fyrox-impl/src/scene/camera.rs`  
**Builder:** `CameraBuilder`

### Camera Properties

| Property | Type | Description |
|---|---|---|
| `projection` | `Projection` | Perspective or orthographic projection parameters |
| `viewport` | `Rect<f32>` | Normalized [0,1] viewport rectangle within the render target |
| `enabled` | `bool` | Whether this camera is active and rendered |
| `skybox` | `Option<Box<SkyBox>>` | Optional skybox rendered behind all geometry |
| `environment` | `Option<TextureResource>` | Fallback environment texture |
| `exposure` | `Exposure` | HDR exposure mode (Auto or Manual) |
| `color_grading_lut` | `Option<ColorGradingLut>` | Optional color-grading lookup texture |
| `render_target` | `Option<TextureResource>` | Off-screen render target; `None` renders to the back buffer |

---

## Projection Types

The `Projection` enum has two variants: `Perspective` and `Orthographic`.

**Projection type diagram:**

```mermaid
classDiagram
    class Projection {
        <<enum>>
        +Perspective(PerspectiveProjection)
        +Orthographic(OrthographicProjection)
        +matrix(aspect: f32) Matrix4
        +z_near() f32
        +z_far() f32
    }
    class PerspectiveProjection {
        +fov: f32
        +z_near: f32
        +z_far: f32
    }
    class OrthographicProjection {
        +vertical_size: f32
        +z_near: f32
        +z_far: f32
    }
    Projection --> PerspectiveProjection
    Projection --> OrthographicProjection
```

Sources: [examples/2d.rs:42-69]()

### Perspective Projection (`PerspectiveProjection`)

Used for 3D scenes. Produces depth foreshortening — objects further away appear smaller.

| Field | Default | Description |
|---|---|---|
| `fov` | ~75° | Vertical field of view in radians |
| `z_near` | 0.025 | Near clip plane distance |
| `z_far` | 2048.0 | Far clip plane distance |

### Orthographic Projection (`OrthographicProjection`)

Used for 2D scenes or isometric views. Objects render at a constant size regardless of depth.

| Field | Default | Description |
|---|---|---|
| `vertical_size` | 5.0 | Half-height of the view volume in world units |
| `z_near` | -0.1 | Near clip plane (can be negative) |
| `z_far` | 16.0 | Far clip plane |

The horizontal size is derived automatically from `vertical_size` and the viewport aspect ratio.

A 2D camera is created with `CameraBuilder` and `Projection::Orthographic`:

```
CameraBuilder::new(BaseBuilder::new())
    .with_projection(Projection::Orthographic(OrthographicProjection {
        z_near: -0.1,
        z_far: 16.0,
        vertical_size: 2.0,
    }))
    .build(&mut scene.graph);
```

Sources: [examples/2d.rs:62-69]()

---

## Camera Node Relationships

The following diagram maps the logical camera system to its code entities:

```mermaid
classDiagram
    class CameraBuilder {
        +new(base: BaseBuilder) CameraBuilder
        +with_projection(p: Projection) CameraBuilder
        +with_viewport(r: Rect) CameraBuilder
        +with_skybox(s: SkyBox) CameraBuilder
        +with_render_target(t: TextureResource) CameraBuilder
        +with_enabled(v: bool) CameraBuilder
        +build(graph: &mut Graph) Handle~Node~
    }
    class Camera {
        +projection: InheritableVariable~Projection~
        +viewport: InheritableVariable~Rect~
        +enabled: InheritableVariable~bool~
        +skybox: InheritableVariable~Option~SkyBox~~
        +render_target: InheritableVariable~Option~TextureResource~~
        +exposure: InheritableVariable~Exposure~
        +projection_matrix() Matrix4
        +view_matrix() Matrix4
        +view_projection_matrix() Matrix4
    }
    class Exposure {
        <<enum>>
        +Auto
        +Manual(f32)
    }
    CameraBuilder --> Camera : "builds"
    Camera --> Projection
    Camera --> Exposure
```

Sources: [examples/2d.rs:42-69]()

---

## Built-in Scene Node Types

All scene nodes share the `Base` struct (position, rotation, scale, visibility, lifetime, tags, etc.) and implement the `NodeTrait` interface. Each node type has a corresponding builder following the `<Type>Builder` naming convention. For the common `Node` enum and trait system, see ([6.1](#6.1)).

```mermaid
graph TD
    N["Node (enum)"]
    N --> C["Camera\ncyrox-impl/src/scene/camera.rs"]
    N --> M["Mesh\nfyrox-impl/src/scene/mesh/mod.rs"]
    N --> T["Terrain\nfyrox-impl/src/scene/terrain/mod.rs"]
    N --> PS["ParticleSystem\nfyrox-impl/src/scene/particle_system/mod.rs"]
    N --> SP["Sprite\nfyrox-impl/src/scene/sprite.rs"]
    N --> R["Rectangle\nfyrox-impl/src/scene/dim2/rectangle.rs"]
    N --> D["Decal\nfyrox-impl/src/scene/decal.rs"]
    N --> DL["DirectionalLight\nfyrox-impl/src/scene/light/directional.rs"]
    N --> SL["SpotLight\nfyrox-impl/src/scene/light/spot.rs"]
    N --> PL["PointLight\nfyrox-impl/src/scene/light/point.rs"]
    N --> SND["SoundListener\nfyrox-impl/src/scene/sound/listener.rs"]
```

Sources: [examples/2d.rs:27-50]()

---

## Mesh

**Struct:** `Mesh` | **Builder:** `MeshBuilder`  
**Location:** `fyrox-impl/src/scene/mesh/mod.rs`

`Mesh` is the primary 3D geometry node. It holds a collection of `Surface` objects, each binding a `MeshBuffer` (vertex/index data) to a `MaterialResource`. The renderer iterates surfaces during the GBuffer pass.

| Property | Description |
|---|---|
| `surfaces` | `Vec<Surface>` — geometry buffers and their materials |
| `render_path` | `RenderPath::Deferred` or `RenderPath::Forward` |
| `decal_layer_index` | Layer mask for decal projection |
| `cast_shadows` | Whether this mesh contributes to shadow maps |

---

## Terrain

**Struct:** `Terrain` | **Builder:** `TerrainBuilder`  
**Location:** `fyrox-impl/src/scene/terrain/mod.rs`

`Terrain` is a heightmap-based landscape node. It divides the terrain into a grid of `Chunk` objects, each with its own mesh generated from height data. Layers contain material blending masks for multi-texture painting.

| Property | Description |
|---|---|
| `chunks` | 2D grid of `TerrainChunk` with height data |
| `layers` | Texture-blending layers (diffuse, normal, etc.) |
| `height_map_size` | Resolution of the per-chunk heightmap |
| `block_size` | World-space size of each chunk |

---

## ParticleSystem

**Struct:** `ParticleSystem` | **Builder:** `ParticleSystemBuilder`  
**Location:** `fyrox-impl/src/scene/particle_system/mod.rs`

`ParticleSystem` simulates and renders billboarded particles. Emitters define spawn volume, rate, and lifetime. Each particle carries position, velocity, size, rotation, and color.

| Property | Description |
|---|---|
| `emitters` | List of `Emitter` variants (Box, Sphere, Cylinder, etc.) |
| `texture` | Texture applied to each particle billboard |
| `acceleration` | Global acceleration vector (e.g., gravity) |
| `soft_boundary_sharpness_factor` | Soft-particle depth blending coefficient |

---

## Sprite

**Struct:** `Sprite` | **Builder:** `SpriteBuilder`  
**Location:** `fyrox-impl/src/scene/sprite.rs`

`Sprite` is a 3D billboard: a single textured quad that always faces the camera. It differs from `Rectangle` in that it lives in 3D space and auto-rotates toward the active camera.

| Property | Description |
|---|---|
| `size` | World-space radius of the billboard |
| `rotation` | Rotation angle around the view axis |
| `texture` | Texture resource applied to the quad |
| `color` | Tint color |

---

## Rectangle (2D)

**Struct:** `Rectangle` | **Builder:** `RectangleBuilder`  
**Location:** `fyrox-impl/src/scene/dim2/rectangle.rs`

`Rectangle` is the primary 2D rendering primitive. It renders a textured quad in local XY space. It is designed to be used with an orthographic camera.

| Property | Description |
|---|---|
| `material` | `MaterialResource` controlling texture and shader |
| `color` | Tint multiplier |

Usage in a 2D scene (from the example):

```
RectangleBuilder::new(
    BaseBuilder::new().with_local_transform(
        TransformBuilder::new()
            .with_local_position(Vector3::new(x, y, 0.0))
            .with_local_scale(Vector3::new(size, size, f32::EPSILON))
            .build(),
    ),
)
.with_material(material.clone())
.build(&mut scene.graph);
```

Sources: [examples/2d.rs:83-103]()

---

## Decal

**Struct:** `Decal` | **Builder:** `DecalBuilder`  
**Location:** `fyrox-impl/src/scene/decal.rs`

`Decal` projects textures onto underlying geometry within its OBB (oriented bounding box). It is applied as a screen-space pass after the GBuffer is filled. Decal nodes control which mesh surfaces are affected via `decal_layer_index`.

| Property | Description |
|---|---|
| `diffuse_texture` | Projected diffuse texture |
| `normal_texture` | Optional projected normal map |
| `color` | Tint and alpha |
| `layer` | Matches surfaces with the same `decal_layer_index` |

---

## Light Nodes

All light nodes derive from `BaseLight`, which adds color, intensity, scatter, and shadow-casting fields. For shadow map details, see ([5.3](#5.3)).

### Light Type Comparison

| Node | Builder | Shape | Shadows |
|---|---|---|---|
| `DirectionalLight` | `DirectionalLightBuilder` | Infinite parallel rays | CSM (cascaded shadow maps) |
| `PointLight` | `PointLightBuilder` | Sphere / omnidirectional | Cube-map depth |
| `SpotLight` | `SpotLightBuilder` | Cone | 2D depth texture |

**Location:** `fyrox-impl/src/scene/light/`

### DirectionalLight

Simulates distant light sources (sun, moon). Has no position-based attenuation. Uses `CsmOptions` for cascaded shadow maps.

| Property | Description |
|---|---|
| `csm_options` | Cascade count, bias, shadow distance per cascade |

### PointLight

Emits light in all directions from a point.

| Property | Description |
|---|---|
| `radius` | Maximum light influence radius |
| `shadow_bias` | Depth bias for shadow mapping |

Example usage: [examples/2d.rs:106-117]()

### SpotLight

Emits light within a cone.

| Property | Description |
|---|---|
| `distance` | Maximum range |
| `hotspot_cone_angle` | Inner cone angle (full brightness) |
| `falloff_angle_delta` | Falloff from hotspot to outer edge |
| `shadow_bias` | Depth bias |

Example usage: [examples/2d.rs:119-130]()

---

## SoundListener

**Struct:** `SoundListener` | **Builder:** `SoundListenerBuilder`  
**Location:** `fyrox-impl/src/scene/sound/listener.rs`

`SoundListener` marks a scene node as the listener for 3D audio. There should be exactly one active listener per scene (typically attached to the camera node or the player). The sound system uses its world transform to compute positional audio attenuation and HRTF filtering. For the full sound system, see ([6.6](#6.6)).

---

## Node Builder Summary

The following table lists each built-in node type alongside its builder and module path:

| Node Type | Builder | Module |
|---|---|---|
| `Camera` | `CameraBuilder` | `scene::camera` |
| `Mesh` | `MeshBuilder` | `scene::mesh` |
| `Terrain` | `TerrainBuilder` | `scene::terrain` |
| `ParticleSystem` | `ParticleSystemBuilder` | `scene::particle_system` |
| `Sprite` | `SpriteBuilder` | `scene::sprite` |
| `Rectangle` | `RectangleBuilder` | `scene::dim2::rectangle` |
| `Decal` | `DecalBuilder` | `scene::decal` |
| `DirectionalLight` | `DirectionalLightBuilder` | `scene::light::directional` |
| `SpotLight` | `SpotLightBuilder` | `scene::light::spot` |
| `PointLight` | `PointLightBuilder` | `scene::light::point` |
| `SoundListener` | `SoundListenerBuilder` | `scene::sound::listener` |

All builders accept a `BaseBuilder` as their first argument, which carries the common node properties (name, transform, visibility, children, etc.). The final `.build(&mut graph)` call inserts the node into the graph and returns a `Handle<Node>`.

Sources: [examples/2d.rs:27-50](), [examples/2d.rs:62-130]()

---

# Page: TileMap System

# TileMap System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/tilemap/commands.rs
- editor/src/plugins/tilemap/handle_editor.rs
- editor/src/plugins/tilemap/handle_field.rs
- editor/src/plugins/tilemap/mod.rs
- editor/src/plugins/tilemap/palette.rs
- editor/src/plugins/tilemap/panel.rs
- editor/src/plugins/tilemap/panel_preview.rs
- editor/src/plugins/tilemap/tile_bounds_editor.rs
- editor/src/plugins/tilemap/tile_editor.rs
- editor/src/plugins/tilemap/tile_inspector.rs
- editor/src/plugins/tilemap/tileset.rs
- fyrox-impl/src/scene/tilemap/brush.rs
- fyrox-impl/src/scene/tilemap/mod.rs
- fyrox-impl/src/scene/tilemap/tileset.rs

</details>



The TileMap System is a comprehensive framework for 2D game development in the Fyrox Engine. It provides tools and structures for creating and manipulating grid-based 2D worlds made of tiles, enabling developers to build game environments quickly and efficiently. This page covers the core concepts, data structures, and functionality of the TileMap system.

For information about the TileMap editor interface, see [TileMap Editor](#2.7).

## Core Concepts

The TileMap system revolves around several key concepts that work together to create flexible and powerful 2D environments:

1. **TileMap** - A 2D grid of tiles that forms a game world
2. **TileSet** - A collection of tile definitions that serve as templates
3. **TileDefinitionHandle** - A reference to a specific tile definition
4. **TileMapBrush** - A collection of tiles arranged for painting on a tile map

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:943-1189]()
- [fyrox-impl/src/scene/tilemap/tileset.rs:21-32]()
- [fyrox-impl/src/scene/tilemap/brush.rs:21-29]()
- [fyrox-impl/src/scene/tilemap/tile_source.rs:20-25]()

```mermaid
graph TD
    subgraph "TileMap System Core Components"
        TileMap["TileMap\nA 2D grid of tiles"]
        TileSet["TileSet\nCollection of tile definitions"]
        TileMapBrush["TileMapBrush\nTile arrangement for painting"]
        TileDefinitionHandle["TileDefinitionHandle\nReference to a specific tile"]
        TileMapEffect["TileMapEffect\nSpecial rendering effects"]
        
        TileMap -->|"uses"| TileSet
        TileMap -->|"can use"| TileMapBrush
        TileMap -->|"contains"| TileDefinitionHandle
        TileMapBrush -->|"contains"| TileDefinitionHandle
        TileMap -->|"can have"| TileMapEffect
    end
```

## TileMap

A TileMap is a 2D "image" composed of small blocks called tiles. It serves as a canvas for building game worlds, storing a collection of tiles with their positions and references to their definitions. TileMaps can be rendered with various effects and are highly optimized for 2D games.

### TileMap Structure

```mermaid
classDiagram
    class TileMap {
        +base: Base
        +tile_set: InheritableVariable<Option<TileSetResource>>
        +tiles: InheritableVariable<Option<TileMapDataResource>>
        +tile_scale: InheritableVariable<Vector2<f32>>
        +active_brush: InheritableVariable<Option<TileMapBrushResource>>
        +before_effects: Vec<TileMapEffectRef>
        +after_effects: Vec<TileMapEffectRef>
        +collect_render_data()
        +update_bounding_volume()
        +ray_cast()
    }
    
    class Tile {
        +position: Vector2<i32>
        +definition_handle: TileDefinitionHandle
    }
    
    TileMap --o Tile: "contains"
```

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:943-1030]()
- [fyrox-impl/src/scene/tilemap/mod.rs:484-495]()

### Rendering Process

When a TileMap is rendered, it goes through the following process:

1. Collect visible tiles based on camera frustum
2. Apply any "before" effects
3. Render visible tiles using the associated TileSet
4. Apply any "after" effects

TileMap rendering uses a `TileMapRenderContext` which provides methods to draw tiles and control visibility.

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:106-267]()

## TileSet

A TileSet is a special storage for tile descriptions or definitions. It serves as a database containing all the information needed to render tiles. Tiles in a TileSet are organized into pages, where each page has specific coordinates, and each tile within a page has its own coordinates.

### TileSet Structure

```mermaid
classDiagram
    class TileSet {
        +pages: FxHashMap<Vector2<i32>, TileSetPage>
        +properties: Vec<TileSetPropertyLayer>
        +colliders: Vec<TileSetColliderLayer>
        +change_flag: ChangeFlag
    }
    
    class TileSetPage {
        +icon: TileDefinitionHandle
        +source: TileSetPageSource
        +is_material(): bool
        +is_freeform(): bool
        +is_transform_set(): bool
        +is_animation(): bool
        +page_type(): PageType
    }
    
    class TileSetPageSource {
        <<enumeration>>
        Atlas(TileMaterial)
        Freeform(TileGridMap<TileDefinition>)
        Transform(TileGridMap<Option<TileDefinitionHandle>>)
        Animation(TileGridMap<Option<TileDefinitionHandle>>)
    }
    
    class PageType {
        <<enumeration>>
        Atlas
        Freeform
        Transform
        Animation
        Brush
    }
    
    class TileDefinition {
        +material_bounds: TileMaterialBounds
        +data: TileData
    }
    
    class TileData {
        +colliders: FxHashMap<Uuid, TileCollider>
        +color: Color
        +properties: FxHashMap<Uuid, TileSetPropertyValue>
    }
    
    TileSet *-- TileSetPage: contains
    TileSetPage *-- TileSetPageSource: has
    TileSetPageSource ..> TileDefinition: contains
    TileDefinition *-- TileData: has
```

Sources:
- [fyrox-impl/src/scene/tilemap/tileset.rs:105-205]()
- [fyrox-impl/src/scene/tilemap/tileset.rs:291-442]()

### Page Types

TileSet pages come in several types, each serving a specific purpose:

1. **Atlas** - A page where tiles get their material from a single shared tile atlas
2. **Freeform** - A page where each tile can be assigned any material and UV coordinates
3. **Transform** - A page containing references to tiles on other pages with transformations
4. **Animation** - A page containing references to tiles that animate over time

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:378-396]()

## TileDefinitionHandle

A TileDefinitionHandle is a reference to a specific tile definition within a TileSet. It contains two coordinate pairs: one for the page and one for the tile within that page. This handle is used to locate and retrieve tile definitions from a TileSet.

```mermaid
classDiagram
    class TileDefinitionHandle {
        +page: PalettePosition
        +tile: PalettePosition
        +is_empty(): bool
        +try_new(page: Vector2<i32>, tile: Vector2<i32>): Option<Self>
        +page(): Vector2<i32>
        +tile(): Vector2<i32>
    }
```

The format of a TileDefinitionHandle is `(page.x,page.y):(tile.x,tile.y)`.

Sources:
- [fyrox-impl/src/scene/tilemap/tile_source.rs:82-193]()

## TileMapBrush

A TileMapBrush is a set of tiles arranged in an arbitrary shape that can be used to draw on a tile map. Unlike a TileSet, which is organized for lookup efficiency, a brush is organized for editing convenience, allowing tiles to be freely moved and rearranged.

```mermaid
classDiagram
    class TileMapBrush {
        +tile_set: Option<TileSetResource>
        +pages: TileGridMap<TileMapBrushPage>
        +macros: BrushMacroInstanceList
        +change_flag: ChangeFlag
        +tile_set(): Option<TileSetResource>
        +has_tile_at(page, tile): bool
        +has_page_at(page): bool
    }
    
    class TileMapBrushPage {
        +icon: TileDefinitionHandle
        +tiles: Tiles
        +bounding_rect(): OptionTileRect
        +find_tile_at_position(position): Option<TileDefinitionHandle>
        +draw_outline(ctx, position, world_transform, color)
    }
    
    class BrushMacroInstanceList {
        <<wrapper>>
        +instances_with_uuid(uuid): Iterator<Item = &UntypedResource>
    }
    
    class BrushMacroData {
        +macro_id: Uuid
        +name: String
        +settings: Option<UntypedResource>
    }
    
    TileMapBrush *-- TileMapBrushPage: contains
    TileMapBrush *-- BrushMacroInstanceList: has
    BrushMacroInstanceList *-- BrushMacroData: contains
```

Sources:
- [fyrox-impl/src/scene/tilemap/brush.rs:242-261]()
- [fyrox-impl/src/scene/tilemap/brush.rs:179-211]()
- [fyrox-impl/src/scene/tilemap/brush.rs:102-127]()

## Update System

The TileMap system includes a sophisticated update system for handling edits to tile maps, tile sets, and brushes. Changes are first collected in update objects and then applied to the actual data structures.

```mermaid
graph TD
    subgraph "TileMap Update System"
        TilesUpdate["TilesUpdate\nStores simple tile changes"]
        TransTilesUpdate["TransTilesUpdate\nStores transformations of tiles"]
        TileSetUpdate["TileSetUpdate\nStores changes to tile sets"]
        
        TransTilesUpdate -->|"can create"| TilesUpdate
        TransTilesUpdate -->|"can create"| TileSetUpdate
        
        Command["Command System\nUndo/Redo support"]
        Command -->|"executes"| TilesUpdate
        Command -->|"executes"| TileSetUpdate
    end
```

Sources:
- [fyrox-impl/src/scene/tilemap/update.rs:21-39]()
- [editor/src/plugins/tilemap/commands.rs:21-22]()

### Update Types

1. **TileSetUpdate** - Stores various ways in which a tile set can be modified
2. **TransTilesUpdate** - Stores tile definition handles and transformations
3. **TilesUpdate** - Stores simple tile definition handles for application to a tile map

Sources:
- [fyrox-impl/src/scene/tilemap/update.rs:120-177]()
- [fyrox-impl/src/scene/tilemap/update.rs:562-573]()

## Editor Integration

The TileMap system has deep integration with the Fyrox Editor, providing a comprehensive set of tools for creating and editing tile maps.

```mermaid
classDiagram
    class TileMapEditorPlugin {
        +state: TileDrawStateRef
        +brush_macro_list: BrushMacroListRef
        +tile_set_editor: Option<TileSetEditor>
        +panel: Option<TileMapPanel>
        +on_tile_map_selected(handle, editor)
    }
    
    class TileMapPanel {
        +state: TileDrawStateRef
        +tile_book: TileBook
        +drawing_mode_buttons
        +preview
        +pages_palette
        +tiles_palette
        +set_resource(resource, ui, resource_manager)
    }
    
    class PaletteWidget {
        +content: TileBook
        +page: Option<Vector2<i32>>
        +update: TransTilesUpdate
        +state: TileDrawStateRef
        +kind: TilePaletteStage
        +draw(context)
    }
    
    class TileSetEditor {
        +window: Handle<UiNode>
        +state: TileDrawStateRef
        +tile_book: TileBook
        +tab_control: Handle<UiNode>
        +pages_palette: Handle<UiNode>
        +tiles_palette: Handle<UiNode>
    }
    
    class DrawingMode {
        <<enumeration>>
        Draw
        Erase
        FloodFill
        Pick
        RectFill
        NineSlice
        Line
        Editor
    }
    
    TileMapEditorPlugin *-- TileMapPanel: contains
    TileMapEditorPlugin *-- TileSetEditor: contains
    TileMapPanel *-- PaletteWidget: contains
    TileSetEditor *-- PaletteWidget: contains
```

Sources:
- [editor/src/plugins/tilemap/mod.rs:319-336]()
- [editor/src/plugins/tilemap/panel.rs:112-166]()
- [editor/src/plugins/tilemap/palette.rs:200-290]()
- [editor/src/plugins/tilemap/tileset.rs:69-116]()
- [editor/src/plugins/tilemap/mod.rs:264-286]()

### Drawing Modes

The editor provides various drawing modes for editing tile maps:

| Mode | Description |
|------|-------------|
| Draw | Paste selected tiles as a stamp |
| Erase | Remove tiles |
| FloodFill | Fill connected regions of identical cells |
| Pick | Select tiles from the tile map |
| RectFill | Create a rectangle filled with selected tiles |
| NineSlice | Create a rectangle with special handling for corners and sides |
| Line | Draw a line with selected tiles |
| Editor | Modify tile data in a tile set |

Sources:
- [editor/src/plugins/tilemap/mod.rs:264-286]()

## TileMapEffects

TileMap supports special rendering effects through the `TileMapEffect` system. These effects can modify how the tile map is rendered, allowing for dynamic visual changes.

```mermaid
sequenceDiagram
    participant TileMap
    participant Context as TileMapRenderContext
    participant Effect as TileMapEffect
    participant RenderSystem
    
    TileMap->>Context: Create render context
    TileMap->>Effect: Apply before_effects
    Note over Effect: Can prevent tiles from rendering
    Note over Effect: Can render custom tiles
    TileMap->>TileMap: Render normal tiles
    TileMap->>Effect: Apply after_effects
    TileMap->>RenderSystem: Submit final image
```

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:107-157]()
- [fyrox-impl/src/scene/tilemap/mod.rs:969-975]()

## Advanced Features

### Tile Colliders

Tiles can have colliders for physics interactions. These colliders are stored in the tile definition and can be edited in the TileSet editor.

Sources:
- [fyrox-impl/src/scene/tilemap/tileset.rs:173-196]()

### Tile Properties

Tile definitions can have custom properties for gameplay mechanics. Properties are organized into layers and can have various types like integer, float, string, or nine-slice.

Sources:
- [fyrox-impl/src/scene/tilemap/tileset.rs:173-205]()

### Nine-Slice Filling

Nine-slice filling is a special rectangle filling technique that preserves the corners and edges of the source tiles while filling the interior.

Sources:
- [editor/src/plugins/tilemap/mod.rs:279-281]()

### Tile Animations

Animation pages in a TileSet allow tiles to animate over time by transitioning through a sequence of frames.

Sources:
- [fyrox-impl/src/scene/tilemap/mod.rs:388-396]()

## Code Structure

The TileMap system code is organized across several files:

| File | Purpose |
|------|---------|
| `fyrox-impl/src/scene/tilemap/mod.rs` | Core TileMap implementation |
| `fyrox-impl/src/scene/tilemap/tileset.rs` | TileSet implementation |
| `fyrox-impl/src/scene/tilemap/brush.rs` | TileMapBrush implementation |
| `fyrox-impl/src/scene/tilemap/tile_source.rs` | Tile sources for drawing |
| `fyrox-impl/src/scene/tilemap/update.rs` | Update system for edits |
| `editor/src/plugins/tilemap/mod.rs` | Editor plugin implementation |
| `editor/src/plugins/tilemap/panel.rs` | TileMap control panel |
| `editor/src/plugins/tilemap/palette.rs` | Tile palette widget |
| `editor/src/plugins/tilemap/tileset.rs` | TileSet editor implementation |

Sources:
- All files reviewed for this document

## Usage Example

To create and use a TileMap in a game:

1. Create a TileSet with tile definitions
2. Create a TileMap node
3. Set the TileMap's tile_set property to the TileSet
4. Add tiles to the TileMap with positions and definition handles

At runtime, the TileMap will automatically render the tiles according to their definitions in the TileSet. You can also create TileMapBrushes for more complex tile arrangements and use them to modify the TileMap.

The TileMap editor provides a visual interface for these operations, making it easy to create and edit tile-based 2D worlds.

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/scene/commands/navmesh.rs
- examples/data/navmesh_scene.rgs
- examples/data/navmesh_scene2.rgs
- examples/navmesh.rs
- fyrox-core/src/math/mod.rs
- fyrox-core/src/reflect/external_impls.rs

</details>



This document covers the Navigation System in Fyrox Engine, which provides pathfinding capabilities for game entities. The system enables entities to intelligently navigate through complex environments by finding and following optimal paths on a navigational mesh.

## Overview

The Navigation System consists of two primary components:

1. **`NavigationalMesh` node**: A scene graph node that wraps a `Navmesh` data structure representing traversable areas as interconnected triangles.
2. **`NavmeshAgent`**: A runtime object that computes and follows paths through a `Navmesh` using an A\* search over the triangle graph.

**System component map:**

```mermaid
graph TD
    subgraph "Scene Graph"
        NavmeshNode["NavigationalMesh node\n(as_navigational_mesh_mut)"]
        NavmeshData["Navmesh\n(utils::navmesh::Navmesh)"]
        NavmeshNode -->|"navmesh_ref() / navmesh_mut()"| NavmeshData
    end

    subgraph "Navmesh Data Layout"
        Vertices["vertices: Vec(Vector3(f32))"]
        Triangles["triangles: Vec(TriangleDefinition)"]
        Edges["edges: TriangleEdge (a: u32, b: u32)"]
        Vertices -->|"indexed by"| Triangles
        Triangles -->|"share"| Edges
    end

    NavmeshData --> Vertices
    NavmeshData --> Triangles

    subgraph "Pathfinding"
        Agent["NavmeshAgent\n(utils::navmesh::NavmeshAgent)"]
        AStar["A* over triangle adjacency graph"]
        Agent -->|"update(dt, navmesh)"| AStar
        AStar -->|"produces path: Vec(Vector3(f32))"| Agent
    end

    subgraph "Editor Commands"
        AddEdge["AddNavmeshEdgeCommand"]
        ConnectEdges["ConnectNavmeshEdgesCommand"]
        MoveVertex["MoveNavmeshVertexCommand"]
        DeleteVertex["DeleteNavmeshVertexCommand"]
        AddEdge -->|"navmesh.modify()"| NavmeshData
        ConnectEdges -->|"navmesh.modify()"| NavmeshData
        MoveVertex -->|"navmesh.modify()"| NavmeshData
        DeleteVertex -->|"navmesh.modify()"| NavmeshData
    end
```

Sources: [examples/navmesh.rs:52-53](), [editor/src/scene/commands/navmesh.rs:38-343]()

## NavigationalMesh Node and Navmesh Data Structure

A `NavigationalMesh` is a scene graph node containing a `Navmesh` instance. The `Navmesh` holds the geometric data for pathfinding.

### Data Layout

| Field | Type | Description |
|-------|------|-------------|
| vertices | `Vec<Vector3<f32>>` | 3D corner positions |
| triangles | `Vec<TriangleDefinition>` | Index triples `[u32; 3]` into vertices |

`TriangleEdge` is a pair of vertex indices `{ a: u32, b: u32 }` and is used in editor operations and selection.

Adjacency between triangles (sharing an edge) forms the graph over which A\* runs during pathfinding.

### Accessing a Navmesh at Runtime

Retrieve the node by name and obtain a read lock on its `Navmesh`:

[examples/navmesh.rs:189-196]()

Key methods on the `NavigationalMesh` node:

| Method | Description |
|--------|-------------|
| `as_navigational_mesh_mut()` | Cast node to mutable `NavigationalMesh` |
| `navmesh_ref()` | Acquire a read guard on the inner `Navmesh` |
| `navmesh_mut()` | Acquire a write guard on the inner `Navmesh` |
| `debug_draw(ctx)` | Draw navmesh wireframe into a `SceneDrawingContext` |

### Modifying a Navmesh

All structural modifications go through the context returned by `Navmesh::modify()`, which invalidates cached pathfinding data:

| `NavmeshModifyContext` method | Description |
|-------------------------------|-------------|
| `add_vertex(pos)` | Appends a vertex, returns its index |
| `insert_vertex(idx, pos)` | Inserts a vertex at a specific index |
| `pop_vertex()` | Removes and returns the last vertex |
| `remove_vertex(idx)` | Removes a vertex and returns its position |
| `add_triangle(def)` | Appends a `TriangleDefinition` |
| `pop_triangle()` | Removes and returns the last triangle |
| `vertices_mut()` | Returns a mutable slice of vertex positions |

Sources: [examples/navmesh.rs:189-196](), [editor/src/scene/commands/navmesh.rs:47-51](), [editor/src/scene/commands/navmesh.rs:83-136]()

## NavmeshAgent and Pathfinding

`NavmeshAgent` (in `fyrox_impl::utils::navmesh`) is a standalone runtime object that finds and follows paths through a `Navmesh`. It is not a scene node — it is typically stored as a field in a plugin or script struct.

**NavmeshAgent update flow:**

```mermaid
sequenceDiagram
    participant Game as "Plugin::update"
    participant Agent as "NavmeshAgent"
    participant NavmeshNode as "NavigationalMesh node"
    participant Navmesh as "Navmesh (RwLock)"

    Game->>NavmeshNode: "find_by_name_from_root(\"Navmesh\")"
    Game->>NavmeshNode: "as_navigational_mesh_mut()"
    Game->>NavmeshNode: "debug_draw(&mut drawing_context)"
    NavmeshNode->>Navmesh: "navmesh_ref()"
    Game->>Agent: "set_target(target_position)"
    Game->>Agent: "update(dt, &navmesh)"
    Agent->>Navmesh: "A* search over triangle adjacency"
    Navmesh-->>Agent: "path: Vec<Vector3<f32>>"
    Agent-->>Game: "()"
    Game->>Agent: "position()"
    Game->>Game: "set_position on scene node"
    Game->>Agent: "path()"
    Game->>Game: "draw path lines for debug"
```

### A\* Pathfinding

When `update()` is called with a new target, the agent runs an A\* search over the triangle adjacency graph of the `Navmesh`. Each triangle is a node; two triangles are adjacent if they share an edge (`TriangleEdge`). The heuristic is Euclidean distance to the target triangle. The resulting waypoints are the centroids of the triangles along the shortest path, which the agent then follows by advancing its position each frame at the configured speed.

### `NavmeshAgent` API

| Method | Description |
|--------|-------------|
| `NavmeshAgent::new()` | Creates a new agent at the origin with default speed |
| `set_speed(f32)` | Sets movement speed in world units per second |
| `set_target(Vector3<f32>)` | Sets the destination; triggers path recalculation on next `update` |
| `update(dt: f32, navmesh: &Navmesh)` | Advances position along path; returns `Result` |
| `position() -> Vector3<f32>` | Returns current agent position |
| `path() -> &[Vector3<f32>]` | Returns current waypoint path |

### Typical Usage Pattern

See [examples/navmesh.rs:155-275]() for a complete working example. The relevant runtime loop is at [examples/navmesh.rs:156-208]():

1. Locate the `NavigationalMesh` node by name each frame.
2. Call `debug_draw` (optional, for editor/debug visualization).
3. Acquire `navmesh_ref()`.
4. Call `agent.set_target(pos)` then `agent.update(dt, &navmesh)`.
5. Apply `agent.position()` to the entity's local transform.
6. Optionally draw the path using `scene.drawing_context.add_line` over `agent.path().windows(2)`.

Sources: [examples/navmesh.rs:139-154](), [examples/navmesh.rs:156-208](), [examples/navmesh.rs:261-263]()

## Editor Integration

The editor provides undo/redo capable commands for all structural navmesh modifications. These are defined in `editor/src/scene/commands/navmesh.rs` and all implement `CommandTrait`. They access the `Navmesh` via the helper `fetch_navmesh`, which calls `as_navigational_mesh_mut().navmesh_mut()` on the node handle.

**Editor command relationships:**

```mermaid
graph TD
    subgraph "editor/src/scene/commands/navmesh.rs"
        FetchNavmesh["fetch_navmesh(ctx, node_handle)\nas_navigational_mesh_mut().navmesh_mut()"]
        AddEdge["AddNavmeshEdgeCommand\n(navmesh_node, edge, opposite_edge, select)"]
        ConnectEdges["ConnectNavmeshEdgesCommand\n(navmesh_node, edges: [TriangleEdge; 2])"]
        MoveVertex["MoveNavmeshVertexCommand\n(navmesh_node, vertex: usize, old_pos, new_pos)"]
        DeleteVertex["DeleteNavmeshVertexCommand\n(navmesh_node, vertex: usize)"]
    end

    subgraph "Selection"
        NavmeshSelection["NavmeshSelection\n(navmesh_node, Vec(NavmeshEntity))"]
        NavmeshEntityEdge["NavmeshEntity::Edge(TriangleEdge)"]
        NavmeshEntityVertex["NavmeshEntity::Vertex(usize)"]
        NavmeshSelection --> NavmeshEntityEdge
        NavmeshSelection --> NavmeshEntityVertex
    end

    AddEdge -->|"execute: add_vertex x2, add_triangle x2"| FetchNavmesh
    AddEdge -->|"revert: pop_triangle x2, pop_vertex x2"| FetchNavmesh
    ConnectEdges -->|"execute: add_triangle x2"| FetchNavmesh
    ConnectEdges -->|"revert: pop_triangle x2"| FetchNavmesh
    MoveVertex -->|"execute/revert: vertices_mut()[idx] = pos"| FetchNavmesh
    DeleteVertex -->|"execute: remove_vertex + collect triangles"| FetchNavmesh
    DeleteVertex -->|"revert: insert_vertex + re-add triangles"| FetchNavmesh
    AddEdge -->|"on execute: sets"| NavmeshSelection
```

### Editor Command Details

| Command | `execute` behavior | `revert` behavior |
|---------|--------------------|-------------------|
| `AddNavmeshEdgeCommand` | Adds 2 vertices and 2 triangles; optionally sets selection to new edge | Pops 2 triangles and 2 vertices; restores prior selection |
| `ConnectNavmeshEdgesCommand` | Adds 2 triangles connecting the two given `TriangleEdge`s | Pops those 2 triangles |
| `MoveNavmeshVertexCommand` | Writes `new_position` into `vertices_mut()[vertex]` | Writes `old_position` back |
| `DeleteNavmeshVertexCommand` | Removes vertex; records all triangles that referenced it | Re-inserts vertex at original index and re-adds all recorded triangles |

`AddNavmeshEdgeCommand` receives an `opposite_edge: TriangleEdge` — the existing shared edge — and creates the two new triangles that fan off it. The new vertices and triangles are always appended so that revert can simply pop them.

`DeleteNavmeshVertexCommand` must save the full list of affected `TriangleDefinition`s before removal because vertex deletion also removes all triangles containing it.

Sources: [editor/src/scene/commands/navmesh.rs:38-343](), [editor/src/scene/commands/navmesh.rs:47-51]()

## Practical Usage

### Typical Workflow

1. **Create a `NavigationalMesh` node** in the editor and use the navmesh editing tools (Add Edge, Connect Edges, Move Vertex, Delete Vertex) to define walkable triangulated surfaces.
2. **Instantiate a `NavmeshAgent`** in a plugin or script; configure its speed. The agent is not a scene node and lives purely in game code.
3. **Each frame**: locate the navmesh node, acquire `navmesh_ref()`, set the agent's target, call `update(dt, &navmesh)`, and apply `position()` to the scene entity's transform.

**Full example application flow:**

```mermaid
graph TD
    subgraph "Initialization (PluginConstructor::create_instance)"
        LoadScene["request Model(navmesh_scene.rgs)\n.instantiate(&mut scene)"]
        CreateAgent["NavmeshAgent::new()\n.set_speed(0.75)"]
        LoadScene --> CreateAgent
    end

    subgraph "Per-frame (Plugin::update)"
        RayCast["physics.cast_ray -> target_position"]
        FindNode["graph.find_by_name_from_root(\"Navmesh\")"]
        DebugDraw["navmesh_node.debug_draw(&mut drawing_context)"]
        GetRef["navmesh_node.navmesh_ref()"]
        SetTarget["agent.set_target(target_position)"]
        UpdateAgent["agent.update(dt, &navmesh)"]
        SetPos["graph[agent_handle].local_transform_mut().set_position(agent.position())"]
        DrawPath["drawing_context.add_line for each agent.path().windows(2)"]

        RayCast --> SetTarget
        FindNode --> DebugDraw
        DebugDraw --> GetRef
        GetRef --> SetTarget
        SetTarget --> UpdateAgent
        UpdateAgent --> SetPos
        UpdateAgent --> DrawPath
    end
```

Sources: [examples/navmesh.rs:156-208](), [examples/navmesh.rs:246-274]()

## Performance Considerations

| Factor | Notes |
|--------|-------|
| Navmesh triangle count | A* complexity scales with the number of triangles; keep navmeshes as coarse as gameplay allows |
| Agent count | Each agent that has a pending target recalculates a path on `update`; stagger updates if running many agents |
| Path recalculation frequency | `set_target` marks the path as dirty; avoid calling it every frame unless the target genuinely changes |
| `navmesh_ref()` locking | The navmesh is behind a `RwLock`; hold the guard only for the duration of `update`, then drop it |

Sources: [examples/navmesh.rs:193-196]()

## Integration with Other Systems

The Navigation System works alongside other Fyrox systems:

- **Physics System**: Often used to detect obstacles that should be represented in the navmesh
- **Scene System**: NavigationalMesh is a node component in the scene graph
- **Animation System**: Can be used to animate entities that follow navmesh paths
- **AI System**: Can use the Navigation System for character movement decisions

For pathfinding-related scenarios outside of navigational meshes, such as grid-based movement or waypoint systems, different approaches would be needed as they are not directly supported by this Navigation System.

Sources: [examples/navmesh.rs:170-182]()

---

# Page: Physics System

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/scene/commands/effect.rs
- fyrox-core/src/log.rs
- fyrox-core/src/pool/mod.rs
- fyrox-core/src/pool/multiborrow.rs
- fyrox-core/src/pool/payload.rs
- fyrox-graph/src/lib.rs
- fyrox-graphics/src/error.rs
- fyrox-impl/src/engine/error.rs
- fyrox-impl/src/resource/model/mod.rs
- fyrox-impl/src/scene/graph/mod.rs
- fyrox-impl/src/scene/mod.rs
- fyrox-impl/src/scene/node/mod.rs
- fyrox-ui/src/node/mod.rs

</details>



This page covers the physics integration in Fyrox: the `PhysicsWorld` subsystems embedded in the scene `Graph`, the physics scene node types (`RigidBody`, `Collider`, `Joint` and their 2D equivalents), collider shape types, and the mechanism by which physics state is synchronized with the scene graph transform hierarchy each frame.

For general scene graph structure and the `Graph` struct, see [6.1](). For the 2D scene node types (including `RigidBody2D`, `Collider2D`, etc.), this page covers both 3D and 2D physics because they share the same integration pattern.

---

## Overview

Fyrox integrates the [Rapier](https://rapier.rs/) physics library. Two independent physics worlds are embedded directly in the `Graph` struct:

- `physics` — the 3D physics world (`PhysicsWorld`)
- `physics2d` — the 2D physics world (`dim2::physics::PhysicsWorld`)

Physics objects are represented as regular scene nodes in the scene graph hierarchy. A `RigidBody` node owns one or more `Collider` children. `Joint` nodes constrain pairs of rigid bodies. Each frame, the graph synchronizes the state of these nodes into Rapier, steps the simulation, and writes the results back out.

**Key source locations:**

| Concern | Path |
|---|---|
| 3D PhysicsWorld | `fyrox-impl/src/scene/graph/physics/` |
| 2D PhysicsWorld | `fyrox-impl/src/scene/dim2/physics/` |
| Graph embedding | `fyrox-impl/src/scene/graph/mod.rs` |
| RigidBody node | `fyrox-impl/src/scene/rigidbody.rs` |
| Collider node | `fyrox-impl/src/scene/collider.rs` |
| Joint node | `fyrox-impl/src/scene/joint.rs` |
| 2D nodes | `fyrox-impl/src/scene/dim2/` |
| Node sync trait | `fyrox-impl/src/scene/node/mod.rs` |

Sources: [fyrox-impl/src/scene/graph/mod.rs:60-75](), [fyrox-impl/src/scene/graph/mod.rs:140-150](), [fyrox-impl/src/scene/node/mod.rs:96-123](), [fyrox-impl/src/scene/mod.rs:27-50]()

---

## Graph Embedding

The `Graph` struct contains both physics worlds as public fields:

```rust
pub physics: PhysicsWorld,
pub physics2d: dim2::physics::PhysicsWorld,
```

Both are initialized in `Graph::new()` and `Graph::default()`. They are not resources — they are owned, in-memory simulation states that are re-built from the node hierarchy each time the scene is loaded.

Graph methods for multi-borrow access alongside physics:

| Method | Returns |
|---|---|
| `begin_multi_borrow_with_physics_3d` | `(MultiBorrowContext, &PhysicsWorld)` |
| `begin_multi_borrow_with_physics_2d` | `(MultiBorrowContext, &PhysicsWorld)` |
| `begin_multi_borrow_with_physics` | `(MultiBorrowContext, &PhysicsWorld, &dim2::PhysicsWorld)` |

These allow game code to perform ray casts or shape queries against the physics world while simultaneously borrowing scene nodes.

Sources: [fyrox-impl/src/scene/graph/mod.rs:129-175](), [fyrox-impl/src/scene/graph/mod.rs:440-473]()

---

## Physics World Architecture

**Graph-to-PhysicsWorld data flow**

```mermaid
flowchart TD
    G["Graph (scene graph)"]
    PW["PhysicsWorld\n(3D, Rapier)"]
    PW2["dim2::PhysicsWorld\n(2D, Rapier)"]
    RB["RigidBody nodes"]
    CO["Collider nodes"]
    JO["Joint nodes"]
    RB2["RigidBody2D nodes"]
    CO2["Collider2D nodes"]
    JO2["Joint2D nodes"]

    G -->|"owns"| PW
    G -->|"owns"| PW2
    RB -->|"sync_native → native RigidBody handle"| PW
    CO -->|"sync_native → native Collider handle"| PW
    JO -->|"sync_native → native Joint handle"| PW
    RB2 -->|"sync_native → native RigidBody handle"| PW2
    CO2 -->|"sync_native → native Collider handle"| PW2
    JO2 -->|"sync_native → native Joint handle"| PW2
```

Sources: [fyrox-impl/src/scene/graph/mod.rs:140-150](), [fyrox-impl/src/scene/node/mod.rs:96-107]()

---

## Scene Node Types

### RigidBody / RigidBody2D

`RigidBody` (3D) and `RigidBody2D` (2D) are scene nodes (`NodeTrait` implementors) defined in `fyrox-impl/src/scene/rigidbody.rs` and `fyrox-impl/src/scene/dim2/rigidbody.rs`. They hold:

- **Body type** — Dynamic, Static, or Kinematic (position-based or velocity-based)
- **Mass** — scalar value
- **Linear / angular velocity** — read/write, synced both ways
- **Gravity scale** — multiplier on gravity
- **Can sleep** — whether the body may be deactivated when at rest
- **Continuous collision detection (CCD)** — enabled/disabled
- **Linear / angular damping** — drag coefficients
- **Dominance** — priority in contact resolution
- A native Rapier handle stored internally for engine-side bookkeeping

`RigidBody` nodes must be parents of their `Collider` children in the scene hierarchy. The body's global transform is used to set the Rapier rigid body isometry, and after each simulation step the Rapier position is written back to the node's local transform.

**Body type summary:**

| Type | Rapier Equivalent | Description |
|---|---|---|
| Dynamic | `RigidBodyType::Dynamic` | Fully simulated, affected by forces |
| Static | `RigidBodyType::Fixed` | Never moves, zero cost |
| Kinematic (position) | `RigidBodyType::KinematicPositionBased` | Moved by user; computes velocity from position delta |
| Kinematic (velocity) | `RigidBodyType::KinematicVelocityBased` | Moved by setting velocity directly |

### Collider / Collider2D

`Collider` and `Collider2D` are child nodes of rigid bodies and define the collision shape. They are defined in `fyrox-impl/src/scene/collider.rs` and the dim2 equivalent.

**Properties stored on a Collider:**

- **Shape** — see shape types table below
- **Friction** — sliding friction coefficient
- **Restitution** — bounciness (0–1)
- **Density / Mass / Volume** — mass override options
- **Is Sensor** — triggers overlap events but no physical response
- **Collision groups / Solver groups** — `BitMask` bitmasks controlling what collides with what
- **Active events / Active collision types** — filter which events are reported

**3D Collider Shape Types:**

| Variant | Description |
|---|---|
| `Ball(radius)` | Sphere |
| `Cylinder(half_height, radius)` | Vertical cylinder |
| `RoundCylinder(...)` | Cylinder with rounded edges |
| `Cone(half_height, radius)` | Cone |
| `Cuboid(half_extents)` | Box / AABB |
| `Capsule(begin, end, radius)` | Capsule |
| `Segment(a, b)` | Line segment |
| `Triangle(a, b, c)` | Single triangle |
| `Trimesh` | Arbitrary static triangle mesh |
| `Heightfield` | Terrain heightfield |
| `Polyline` | Sequence of connected segments |
| `ConvexPolyhedron` | Convex hull mesh |
| `CustomShape` | User-defined shape |

**2D Collider Shape Types:**

| Variant | Description |
|---|---|
| `Ball(radius)` | Circle |
| `Cuboid(half_extents)` | Rectangle |
| `Capsule(...)` | Capsule |
| `Segment(a, b)` | Line segment |
| `Triangle(a, b, c)` | Triangle |
| `Trimesh` | 2D polygon mesh |
| `Heightfield` | 1D heightfield |
| `Polyline` | Polyline |
| `ConvexPolygon` | Convex hull |
| `CustomShape` | User-defined |

### Joint / Joint2D

`Joint` and `Joint2D` are constraint nodes. They reference two rigid bodies by their `Handle<Node>` and restrict their relative motion. Defined in `fyrox-impl/src/scene/joint.rs` and the dim2 equivalent.

**Joint types (3D):**

| Type | Degrees of freedom locked |
|---|---|
| `BallJoint` | All rotational DoF free; translations locked |
| `FixedJoint` | All DoF locked (rigid attachment) |
| `PrismaticJoint` | Slide along one axis; all rotations locked |
| `RevoluteJoint` | Rotate around one axis; all translations locked |

Each joint type carries configurable limits (min/max angle, displacement) and optional motor parameters (target velocity, max force).

Sources: [fyrox-impl/src/scene/mod.rs:44-48](), [fyrox-impl/src/scene/node/mod.rs:96-123]()

---

## Synchronization Pipeline

Each frame, `Graph::update` executes the following physics-related steps in order:

**Per-frame update sequence**

```mermaid
sequenceDiagram
    participant G as "Graph::update"
    participant SC as "SyncContext"
    participant NT as "NodeTrait::sync_native"
    participant GT as "NodeTrait::on_global_transform_changed"
    participant PW as "PhysicsWorld (Rapier)"

    G->>SC: "build SyncContext (nodes, physics, physics2d)"
    G->>NT: "call sync_native on each node"
    NT->>PW: "write body type, velocity, flags → Rapier"
    G->>GT: "call on_global_transform_changed for moved nodes"
    GT->>PW: "update Rapier isometry from node global transform"
    G->>PW: "step simulation (dt)"
    PW-->>G: "read back positions/rotations"
    G->>G: "apply Rapier transforms → node local transforms"
```

The `SyncContext` struct carries mutable references to both physics worlds and is passed into every node's `sync_native` and `on_global_transform_changed` callbacks:

```rust
pub struct SyncContext<'a, 'b> {
    pub nodes: &'a NodePool,
    pub physics: &'a mut graph::physics::PhysicsWorld,
    pub physics2d: &'a mut dim2::physics::PhysicsWorld,
    pub sound_context: &'a mut SoundContext,
    pub switches: Option<&'b GraphUpdateSwitches>,
}
```

Sources: [fyrox-impl/src/scene/node/mod.rs:96-107](), [fyrox-impl/src/scene/node/mod.rs:192-211]()

### sync_native

`NodeTrait::sync_native` is called once per node per update to push node property changes into the physics world. For a `RigidBody` node, this means updating the Rapier body with any changed `body_type`, `mass`, `damping`, `ccd_enabled`, etc. For a `Collider`, it means updating shape data, friction, restitution, sensor flag, and collision masks.

### on_global_transform_changed

`NodeTrait::on_global_transform_changed` is called when a node's global transform is recalculated and differs from the previous frame. For `RigidBody` nodes (particularly Static and Kinematic types), this writes the new global position and orientation into the corresponding Rapier rigid body isometry.

For Dynamic bodies, the direction is reversed: after `PhysicsWorld::step`, Rapier's computed positions are read back and applied to the `RigidBody` node's local transform, which then propagates down to child nodes.

Sources: [fyrox-impl/src/scene/node/mod.rs:201-210]()

---

## Hierarchy Constraints

The following hierarchy rules must be observed for physics to function correctly:

```mermaid
flowchart TD
    Root["Scene Root"]
    RB["RigidBody node\n(parent of colliders)"]
    C1["Collider node (shape A)"]
    C2["Collider node (shape B)"]
    J["Joint node\n(references body_a, body_b handles)"]
    RB2["RigidBody node B"]

    Root --> RB
    RB --> C1
    RB --> C2
    Root --> RB2
    Root --> J
    J -.->|"body_a: Handle<Node>"| RB
    J -.->|"body_b: Handle<Node>"| RB2
```

- `Collider` nodes must be direct or indirect children of a `RigidBody` node. They inherit the body's motion automatically.
- `Joint` nodes can live anywhere in the hierarchy; they reference their two bodies via `Handle<Node>` fields.
- Nesting a `RigidBody` inside another `RigidBody` is supported but may produce unexpected results depending on body types.

---

## GraphUpdateSwitches

The `GraphUpdateSwitches` struct (passed into `Graph::update`) controls whether physics simulation runs each frame:

| Field | Type | Effect |
|---|---|---|
| `physics` | `bool` | Enables/disables 3D physics update |
| `physics2d` | `bool` | Enables/disables 2D physics update |
| `physics_dt` | `bool` | When false, passes `dt = 0` to Rapier (freezes simulation in place) |
| `paused` | `bool` | Pauses the entire graph update including physics |

This is used by the editor to freeze simulation while editing, and by game code to pause scenes.

Sources: [fyrox-impl/src/scene/graph/mod.rs:301-330]()

---

## Performance Statistics

`GraphPerformanceStatistics` tracks how long physics took during the last `Graph::update` call:

```rust
pub struct GraphPerformanceStatistics {
    pub physics: PhysicsPerformanceStatistics,
    pub physics2d: PhysicsPerformanceStatistics,
    // ...
}
```

`PhysicsPerformanceStatistics` breaks down into:

| Field | Measures |
|---|---|
| `step_time` | Time to advance the simulation one step |
| `total_ray_cast_time` | Cumulative time spent on ray/shape casts |

These are accessible via `scene.performance_statistics.graph.physics` and printed by the `Display` implementation on `PerformanceStatistics`.

Sources: [fyrox-impl/src/scene/graph/mod.rs:93-122](), [fyrox-impl/src/scene/mod.rs:302-335]()

---

## Ray and Shape Casting

`PhysicsWorld` exposes query methods for runtime use:

- **Ray cast** — fires a ray and returns the first (or all) intersected colliders with hit distance and normal
- **Shape cast** — sweeps a shape through space and reports first contact
- **Intersection tests** — point-in-shape, AABB overlap queries

During gameplay code, these are typically accessed via the pattern:

```rust
let (ctx, physics) = graph.begin_multi_borrow_with_physics_3d();
// use physics.cast_ray(...) or physics.intersections_with_ray(...)
// while borrowing nodes via ctx
```

This split borrow approach is necessary because Rust does not allow borrowing `graph.physics` and `graph.pool` mutably at the same time in ordinary code.

Sources: [fyrox-impl/src/scene/graph/mod.rs:440-473]()

---

## 2D vs 3D Physics

The 3D and 2D physics systems are fully independent. There is no automatic projection or sharing of bodies between them. Game objects that require physics must choose one dimension. The table below summarizes the differences:

| Aspect | 3D | 2D |
|---|---|---|
| World struct | `PhysicsWorld` | `dim2::physics::PhysicsWorld` |
| RigidBody node | `RigidBody` | `RigidBody2D` |
| Collider node | `Collider` | `Collider2D` |
| Joint node | `Joint` | `Joint2D` |
| Graph field | `graph.physics` | `graph.physics2d` |
| Switch | `GraphUpdateSwitches::physics` | `GraphUpdateSwitches::physics2d` |
| Statistics field | `graph.physics` | `graph.physics2d` |
| Simulation axes | X, Y, Z | X, Y (Z is ignored) |

Sources: [fyrox-impl/src/scene/graph/mod.rs:140-150](), [fyrox-impl/src/scene/graph/mod.rs:301-330]()

---

# Page: Sound System

# Sound System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/scene/commands/effect.rs
- fyrox-resource/src/builtin.rs
- fyrox-resource/src/constructor.rs
- fyrox-resource/src/graph.rs
- fyrox-resource/src/lib.rs
- fyrox-resource/src/manager.rs
- fyrox-resource/src/registry.rs
- fyrox-resource/src/state.rs
- fyrox-resource/src/untyped.rs
- fyrox-sound/src/buffer/mod.rs
- fyrox-sound/src/renderer/hrtf.rs

</details>



## Purpose and Scope

This page describes the audio subsystem of Fyrox, centered on `SoundContext` and the `AudioBus` graph. It covers sound source scene nodes, `SoundBuffer` resources, spatial audio via distance models and HRTF rendering, and how the sound context is embedded in and updated by the scene graph each frame.

For the general resource loading mechanism used by `SoundBufferResource` and `HrirSphereResource`, see [Resource Management](#3). For the scene graph that contains `SoundContext`, see [Scene Graph](#6.1). For the `SoundListener` scene node, see [Camera System](#6.2).

---

## Architecture Overview

The sound system is provided by the `fyrox-sound` crate. Its central object is `SoundContext`, which runs audio mixing in a dedicated background thread. The context owns an `AudioBus` graph for effects routing and a configurable spatial renderer. Scene nodes of type `Sound` hold a reference to a `SoundBuffer` resource and route their output through the bus graph.

**Sound system: code entity overview**

```mermaid
graph TD
    GR["scene.graph"] --> SC["sound_context: SoundContext"]
    SC --> ABG["AudioBusGraph"]
    SC --> REN["Renderer (enum)"]
    SC --> LIS["Listener"]
    ABG --> PB["Primary AudioBus"]
    PB --> CB["Child AudioBus (optional)"]
    SN1["Sound scene node A"] --> SC
    SN2["Sound scene node B"] --> SC
    SN1 --> SBR1["SoundBufferResource"]
    SN2 --> SBR2["SoundBufferResource"]
    REN --> DEF["Default (pan/distance)"]
    REN --> HRTF["HrtfRenderer"]
    HRTF --> HRIR["HrirSphereResource"]
```

Sources: [fyrox-sound/src/renderer/hrtf.rs:76-100](), [editor/src/scene/commands/effect.rs:21-30]()

---

## SoundContext

`SoundContext` lives inside each scene's `Graph` at `graph.sound_context`. It is updated every frame during the scene update, synchronizing node transforms and the listener position. Internally it maintains a list of active `SoundSource` objects and mixes their output through the `AudioBus` graph.

Key constants on `SoundContext`:

| Constant | Value | Description |
|---|---|---|
| `SAMPLE_RATE` | 44 100 Hz | Fixed sample rate for all audio |
| `HRTF_INTERPOLATION_STEPS` | — | Interpolation steps between HRTF frames |
| `HRTF_BLOCK_LEN` | — | Convolution block size for HRTF |

The context is accessed via `SoundContext::state()`, which returns a mutex-guarded state object that exposes `bus_graph_mut()`, `bus_graph_ref()`, and `set_renderer()`.

**SoundContext struct relationships**

```mermaid
classDiagram
    class SoundContext {
        +state() SoundContextState
        +SAMPLE_RATE u32
        +HRTF_INTERPOLATION_STEPS usize
        +HRTF_BLOCK_LEN usize
    }
    class SoundContextState {
        +bus_graph_ref() AudioBusGraph
        +bus_graph_mut() AudioBusGraph
        +set_renderer(Renderer)
    }
    class AudioBusGraph {
        +primary_bus_handle() Handle_AudioBus
        +add_bus(bus, parent) Handle_AudioBus
        +link_buses(child, parent)
        +try_take_reserve_bus(handle)
        +forget_bus_ticket(ticket)
        +try_get_bus_ref(handle)
    }
    class Renderer {
        <<enum>>
        Default
        HrtfRenderer
    }
    SoundContext --> SoundContextState
    SoundContextState --> AudioBusGraph
    SoundContextState --> Renderer
```

Sources: [fyrox-sound/src/renderer/hrtf.rs:160-175](), [editor/src/scene/commands/effect.rs:49-83]()

---

## Audio Bus Graph

The `AudioBus` graph is a tree-rooted structure for effects routing. Every `SoundContext` has exactly one *primary bus* (the master output). Additional buses are added as its children. Sound sources send their output to a specific bus handle.

| Term | Description |
|---|---|
| `AudioBus` | Single processing node; can carry audio effects (reverb, EQ, etc.) |
| Primary bus | Root bus; always present; retrieved via `primary_bus_handle()` |
| Child bus | Any bus parented to another bus |
| `Handle<AudioBus>` | Pool-based generational handle into the bus graph |

**Bus graph routing**

```mermaid
graph LR
    SRC1["SoundSource A"] --> BUS1["AudioBus (child)"]
    SRC2["SoundSource B"] --> BUS2["AudioBus (child)"]
    BUS1 --> PRIMARY["Primary AudioBus"]
    BUS2 --> PRIMARY
    PRIMARY --> OUT["Audio Output Device"]
```

The editor provides three commands for bus graph manipulation, all backed by undo/redo:

- `AddAudioBusCommand` — creates a new bus under the primary bus
- `RemoveAudioBusCommand` — removes a bus and tickets its slot for deferred release
- `LinkAudioBuses { child, parent }` — re-parents a bus to a different parent

All three commands mutate state via `scene.graph.sound_context.state().bus_graph_mut()`.

Sources: [editor/src/scene/commands/effect.rs:28-174]()

---

## Sound Source Nodes

A `Sound` scene node wraps a `SoundSource` inside `SoundContext`. Each frame, the scene update synchronizes the node's world transform and properties into the context's internal source list.

Key source properties:

| Property | Type | Description |
|---|---|---|
| `buffer` | `Option<SoundBufferResource>` | Audio data to play |
| `gain` | `f32` | Volume multiplier (0.0 = silent, 1.0 = full) |
| `looping` | `bool` | Restart playback at end |
| `spatial_blend` | `f32` | 0.0 = flat 2D, 1.0 = full 3D spatial |
| `play_once` | `bool` | Auto-remove after one play-through |
| `status` | `Status` enum | `Stopped` / `Playing` / `Paused` |

`spatial_blend` is a continuous blend between 2D and 3D rendering. At `1.0` the source is fully affected by distance attenuation and directional spatialization. At `0.0` it is a flat stereo signal unaffected by position.

A `SoundListener` node must exist in the scene for spatial audio to work. It provides the `Listener` position and orientation that the renderer uses to compute spatialization.

Sources: [fyrox-sound/src/renderer/hrtf.rs:188-243]()

---

## Distance Models

When `spatial_blend > 0`, the engine attenuates a source's volume based on the distance between source and `Listener`. The `DistanceModel` enum on `SoundContext` selects the formula.

| `DistanceModel` variant | Behaviour |
|---|---|
| `None` | No attenuation; distance is ignored |
| `InverseDistance` | Volume ∝ 1 / distance (OpenAL-compatible) |
| `LinearDistance` | Linear fall-off between near/far reference distances |
| `ExponentialDistance` | Exponential fall-off |

All sources in a scene share the same distance model, which is set on `SoundContext`.

---

## Sound Buffers

`SoundBuffer` is the resource type holding decoded audio PCM data. It is loaded by the resource manager and exposed as `SoundBufferResource` (a type alias for `Resource<SoundBuffer>`).

**SoundBuffer type hierarchy**

```mermaid
graph TD
    SBR["SoundBufferResource\n= Resource&lt;SoundBuffer&gt;"]
    SBR --> SB["SoundBuffer (enum)"]
    SB --> GB["Generic(GenericBuffer)"]
    SB --> STRB["Streaming(StreamingBuffer)"]
    GB --> DS1["DataSource::File"]
    GB --> DS2["DataSource::Memory"]
    GB --> DS3["DataSource::Raw"]
    STRB --> DS4["DataSource::File"]
    STRB --> DS5["DataSource::RawStreaming"]
```

| Variant | Best for | RAM usage |
|---|---|---|
| `Generic(GenericBuffer)` | Short sounds — SFX, UI events | All samples decoded in RAM |
| `Streaming(StreamingBuffer)` | Long audio — music, ambient | Small rolling decode buffer |

`SoundBuffer` implements `Deref<Target = GenericBuffer>`, so common buffer metadata is accessible through either variant.

### DataSource

`DataSource` selects where audio data comes from when constructing a buffer:

| Variant | Description |
|---|---|
| `File { path, data }` | Reads from a file path via `ResourceIo` |
| `Memory(Cursor<Vec<u8>>)` | Pre-loaded bytes (e.g., from a virtual FS) |
| `Raw { sample_rate, channel_count, samples }` | Procedural PCM; `Generic` only |
| `RawStreaming(Box<dyn RawStreamingDataSource>)` | Iterator-based procedural streaming |

`RawStreamingDataSource` is a trait that implements `Iterator<Item = f32>` and provides `sample_rate()`, `channel_count()`, and optional `time_seek()` for scrubbing.

Supported file formats are determined by the `symphonia` audio decoding library (WAV, OGG/Vorbis, MP3, FLAC, and others).

Sources: [fyrox-sound/src/buffer/mod.rs:59-127](), [fyrox-sound/src/buffer/mod.rs:240-366]()

---

## HRTF Rendering

HRTF (Head-Related Transfer Function) rendering produces binaural audio from spatially positioned sources, making it possible to localize sound in three dimensions through headphones. It is significantly more CPU-intensive than the default renderer — approximately 4–5× the cost per source — but the audio thread has ~100 ms per frame to mix, so a small number of HRTF sources is practical.

### HRIR Sphere Resource

The sphere data is loaded from a `.hrir` binary file via `HrirSphereLoader`, which implements the `ResourceLoader` trait. The resulting resource is `HrirSphereResource`, a type alias for `Resource<HrirSphereResourceData>`.

| Type | Role |
|---|---|
| `HrirSphereResourceData` | Wrapper around `hrtf::HrirSphere`; implements `ResourceData` |
| `HrirSphereLoader` | `ResourceLoader` impl; registered extension `"hrir"` |
| `HrirSphereResource` | `Resource<HrirSphereResourceData>` — the shareable handle |
| `HrtfRenderer` | Owns `hrtf::HrtfProcessor`; renders each source with HRTF |
| `hrtf::HrtfProcessor` | External crate; performs convolution of source samples with HRIR filters |

Pre-built HRIR spheres are available from the IRCAM collection (e.g., `IRC_1002_C.bin`). The file extension used by the loader is `.hrir`.

### Activating HRTF

To enable HRTF, swap the renderer on the `SoundContext`:

```
context.state().set_renderer(
    Renderer::HrtfRenderer(
        HrtfRenderer::new(hrir_sphere_resource)
    )
);
```

`HrtfRenderer::set_hrir_sphere_resource()` allows swapping the sphere at runtime. If the resource is still loading when `render_source()` is first called, the `HrtfProcessor` is deferred until the resource is fully available.

### HRTF Rendering Pipeline

Each `SoundSource` with `spatial_blend > 0` is rendered in two passes inside `HrtfRenderer::render_source()`:

**Per-source HRTF render pipeline**

```mermaid
flowchart LR
    PCM["frame_samples\n(decoded PCM)"]
    PCM --> P1["render_source_2d_only\nscaled by (1 - spatial_blend)"]
    PCM --> P2["HrtfProcessor::process_samples\nscaled by spatial_blend"]
    P1 --> BUF["out_buf\n(stereo f32 pairs)"]
    P2 --> BUF
    LIS["Listener\n(position, orientation)"] --> P2
    DG["calculate_distance_gain()"] --> P2
    SV["calculate_sampling_vector()"] --> P2
```

The `prev_sampling_vector` and `prev_distance_gain` fields on `SoundSource` carry state between frames so that the `HrtfProcessor` can interpolate smoothly.

Sources: [fyrox-sound/src/renderer/hrtf.rs:142-243](), [fyrox-sound/src/renderer/hrtf.rs:284-329]()

---

## Integration with the Scene Graph

`SoundContext` is a field of `Graph` and is accessed as `graph.sound_context`. Each frame, the engine's update loop:

1. Iterates `Sound` scene nodes and pushes their updated world transforms into the `SoundContext`.
2. Synchronizes the `SoundListener` node's world transform into `Listener`.
3. Signals the audio thread, which then mixes the next block.

**Frame update sequence**

```mermaid
sequenceDiagram
    participant EU as "Engine::update()"
    participant GU as "Graph::update()"
    participant SC as "SoundContext"
    participant AT as "Audio Thread"
    EU->>GU: update(dt)
    GU->>SC: sync Sound node transforms
    GU->>SC: sync SoundListener position
    SC-->>AT: new state available
    AT->>AT: mix sources via AudioBusGraph
    AT->>AT: apply Renderer (Default or HrtfRenderer)
    AT->>AT: write to output device buffer
```

The audio thread and the main thread share the context through a mutex, so `SoundContext::state()` acquires a lock before any mutation.

Sources: [editor/src/scene/commands/effect.rs:49-56](), [fyrox-sound/src/renderer/hrtf.rs:160-175]()

---

## Summary of Key Types

| Type | Source file | Role |
|---|---|---|
| `SoundContext` | `fyrox-sound/src/context.rs` | Root audio context; owns bus graph and renderer |
| `AudioBus` | `fyrox::scene::sound` | Single mixing/effects bus node |
| `AudioBusGraph` | `fyrox-sound/src/context.rs` | Pool-backed tree of `AudioBus` nodes |
| `SoundSource` | `fyrox-sound/src/source.rs` | Active playback instance inside `SoundContext` |
| `SoundBuffer` | `fyrox-sound/src/buffer/mod.rs` | Audio PCM resource; `Generic` or `Streaming` |
| `SoundBufferResource` | `fyrox-sound/src/buffer/mod.rs` | `Resource<SoundBuffer>` type alias |
| `GenericBuffer` | `fyrox-sound/src/buffer/generic.rs` | Fully decoded buffer held in RAM |
| `StreamingBuffer` | `fyrox-sound/src/buffer/streaming.rs` | Rolling decode buffer for large files |
| `DataSource` | `fyrox-sound/src/buffer/mod.rs` | Selects audio data origin for buffer construction |
| `Renderer` | `fyrox-sound/src/renderer/mod.rs` | Enum selecting spatialization algorithm |
| `HrtfRenderer` | `fyrox-sound/src/renderer/hrtf.rs` | HRTF-based spatial renderer |
| `HrirSphereResourceData` | `fyrox-sound/src/renderer/hrtf.rs` | `ResourceData` wrapper for `hrtf::HrirSphere` |
| `HrirSphereResource` | `fyrox-sound/src/renderer/hrtf.rs` | `Resource<HrirSphereResourceData>` type alias |
| `HrirSphereLoader` | `fyrox-sound/src/renderer/hrtf.rs` | `ResourceLoader` for `.hrir` files |
| `Listener` | `fyrox-sound/src/listener.rs` | Position and orientation of the audio receiver |
| `DistanceModel` | `fyrox-sound/src/context.rs` | Attenuation formula for spatial sources |

Sources: [fyrox-sound/src/buffer/mod.rs:1-366](), [fyrox-sound/src/renderer/hrtf.rs:1-330](), [editor/src/scene/commands/effect.rs:1-175]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



The Core Engine is the foundation upon which the Fyrox Engine is built. It provides fundamental systems that enable other components of the engine to operate efficiently, safely, and with a high degree of flexibility. This page introduces the key systems of the Core Engine, focusing on the runtime reflection system, property inheritance mechanisms, and handle-based memory management.

For information about the overall engine architecture, see [Overview](#1).

## Key Components

The Core Engine consists of several critical subsystems:

1. **Reflection System**: Enables runtime type inspection and property manipulation
2. **Property Inheritance**: Provides mechanisms for inheriting properties from parent objects
3. **Handle System**: Offers safe references to objects in memory pools
4. **Visitor System**: Supports serialization and deserialization of engine objects

Together, these systems create a solid foundation that allows the rest of the engine to function with robustness and flexibility.

Sources: [fyrox-core/src/reflect.rs:21-22](), [fyrox-core/src/variable.rs:21-23]()

## Reflection System

The Reflection System provides runtime type information and property access capabilities. It allows inspection and manipulation of objects at runtime, which is essential for editor functionality, serialization, and dynamic behavior.

```mermaid
classDiagram
    class Reflect {
        <<trait>>
        +source_path() static
        +derived_types() static
        +query_derived_types()
        +type_name()
        +doc()
        +fields_ref()
        +fields_mut()
        +into_any()
        +as_any()
        +as_any_mut()
        +as_reflect()
        +as_reflect_mut()
        +set()
        +set_field()
        +field()
        +field_mut()
    }

    class FieldRef {
        +metadata: FieldMetadata
        +value: dyn FieldValue
        +cast_value()
    }

    class FieldMut {
        +metadata: FieldMetadata
        +value: dyn FieldValue
    }

    class FieldMetadata {
        +name: str
        +display_name: str
        +description: str
        +tag: str
        +doc: str
        +read_only: bool
        +immutable_collection: bool
        +min_value: Option<f64>
        +max_value: Option<f64>
        +step: Option<f64>
        +precision: Option<usize>
    }

    class ReflectArray {
        <<trait>>
        +reflect_index()
        +reflect_index_mut()
        +reflect_len()
    }

    class ReflectList {
        <<trait>>
        +reflect_push()
        +reflect_pop()
        +reflect_remove()
        +reflect_insert()
    }

    class ReflectInheritableVariable {
        <<trait>>
        +try_inherit()
        +reset_modified_flag()
        +flags()
        +set_flags()
        +is_modified()
        +value_equals()
        +clone_value_box()
        +mark_modified()
        +inner_value_mut()
        +inner_value_ref()
    }

    class ResolvePath {
        <<trait>>
        +resolve_path()
        +resolve_path_mut()
        +get_resolve_path()
        +get_resolve_path_mut()
    }

    Reflect <|-- ReflectArray
    ReflectArray <|-- ReflectList
    Reflect <|-- ReflectInheritableVariable
    Reflect ..|> ResolvePath
```

### Reflect Trait

The core of the reflection system is the `Reflect` trait, which provides a standard interface for runtime type inspection and manipulation. This trait allows:

1. Type information retrieval
2. Field access and modification
3. Type casting
4. Path-based property access

```rust
pub trait Reflect: ReflectBase {
    fn source_path() -> &'static str;
    fn derived_types() -> &'static [TypeId];
    fn query_derived_types(&self) -> &'static [TypeId];
    fn type_name(&self) -> &'static str;
    fn doc(&self) -> &'static str;
    fn fields_ref(&self, func: &mut dyn FnMut(&[FieldRef]));
    fn fields_mut(&mut self, func: &mut dyn FnMut(&mut [FieldMut]));
    // ...and many other methods
}
```

The reflection system is designed to be ergonomic through procedural macros that automatically implement the `Reflect` trait for user types.

### Field Access

Fields are accessed through callback-based methods to avoid memory allocation overhead:

```rust
// To access fields by name
my_object.field("field_name", &mut |field_opt| {
    if let Some(field) = field_opt {
        // Use field...
    }
});

// To access all fields at once
my_object.fields_ref(&mut |fields| {
    for field in fields {
        // Use field.metadata.name, field.value, etc.
    }
});
```

### Path Resolution

The reflection system supports path-based property access, allowing for deep property traversal:

```rust
// Access nested properties with path syntax
my_object.resolve_path("outer.inner.value", &mut |result| {
    match result {
        Ok(value) => {/* Use value */},
        Err(error) => {/* Handle error */}
    }
});
```

Paths can include array indices and map keys:
- `some_array[0]` - Access array element by index
- `some_map[key]` - Access map element by key
- `nested.path[0].field` - Complex path with nesting

Sources: [fyrox-core/src/reflect.rs:232-251](), [fyrox-core/src/reflect.rs:516-528](), [fyrox-core-derive/src/reflect.rs:232-237]()

## Property Inheritance

The property inheritance system allows objects to inherit values from parent objects while tracking modifications. This is particularly useful for resource inheritance, where derived resources can inherit properties from their base resources.

```mermaid
classDiagram
    class InheritableVariable~T~ {
        -value: T
        -flags: Cell~VariableFlags~
        +new_modified()
        +new_non_modified()
        +new_with_flags()
        +set_value_and_mark_modified()
        +set_value_with_flags()
        +set_value_silent()
        +get_value_ref()
        +get_value_mut_and_mark_modified()
        +get_value_mut_silent()
        +is_modified()
        +mark_modified()
        +take()
    }

    class VariableFlags {
        +NONE
        +MODIFIED
        +NEED_SYNC
    }

    class Reflect {
        <<trait>>
    }

    class ReflectInheritableVariable {
        <<trait>>
        +try_inherit()
        +reset_modified_flag()
        +flags()
        +set_flags()
        +is_modified()
        +value_equals()
        +clone_value_box()
        +mark_modified()
        +inner_value_mut()
        +inner_value_ref()
    }

    InheritableVariable ..> VariableFlags
    InheritableVariable ..|> Reflect
    InheritableVariable ..|> ReflectInheritableVariable
```

### InheritableVariable

The `InheritableVariable<T>` is a wrapper type that tracks whether a value has been modified. This tracking enables the property inheritance system:

```rust
pub struct InheritableVariable<T> {
    value: T,
    flags: Cell<VariableFlags>,
}
```

Key features of `InheritableVariable<T>`:

1. **Modification Tracking**: Using the `MODIFIED` flag, it tracks when values are changed
2. **Automatic Marking**: Through the `DerefMut` implementation, values are automatically marked as modified when accessed mutably
3. **Silent Modification**: Special methods allow modifying values without marking them as modified
4. **Inheritance Control**: Values can be inherited from parent objects if not modified

### Inheritance Process

The inheritance process is handled through the `try_inherit_properties` function:

```rust
pub fn try_inherit_properties(
    child: &mut dyn Reflect,
    parent: &dyn Reflect,
    ignored_types: &[TypeId],
) -> Result<(), InheritError>
```

This function:
1. Recursively traverses the fields of both child and parent objects
2. For unmodified inheritable variables in the child, copies values from the parent
3. Handles collections specially, inheriting items individually if collections have matching sizes
4. Respects types in the `ignored_types` list by not inheriting them

### Use Cases

The property inheritance system is particularly useful for:

1. **Resource Templates**: Creating variations of resources while maintaining a link to the original
2. **Object Hierarchies**: Building complex object hierarchies with shared properties
3. **Prefab Instantiation**: Creating instances of prefabs while allowing per-instance customization

A common application is in scene editing, where modified properties of instantiated objects are preserved while unmodified ones track changes from the source template.

Sources: [fyrox-core/src/variable.rs:84-101](), [fyrox-core/src/variable.rs:637-733](), [fyrox-ui/src/node/mod.rs:249-272]()

## Handle System

The Handle System provides a safe way to reference objects in memory pools without the issues of dangling pointers or invalid references. It's a crucial part of the engine's memory management strategy.

```mermaid
classDiagram
    class Handle~T~ {
        +index: u32
        +generation: u32
        -type_marker: PhantomData~T~
        +NONE: Handle~T~ static
        +is_none()
        +is_some()
        +index()
        +generation()
        +new()
        +transmute()
        +decode_from_u128()
        +encode_to_u128()
    }

    class AtomicHandle {
        -0: AtomicUsize
        +none()
        +new()
        +set()
        +set_from_handle()
        +is_some()
        +is_none()
        +index()
        +generation()
    }

    class ErasedHandle {
        +index: u32
        +generation: u32
        +none()
        +new()
        +is_some()
        +is_none()
        +index()
        +generation()
    }

    class ReflectHandle {
        <<trait>>
        +reflect_inner_type_id()
        +reflect_inner_type_name()
        +reflect_is_some()
        +reflect_set_index()
        +reflect_index()
        +reflect_set_generation()
        +reflect_generation()
        +reflect_as_erased()
    }

    Handle ..|> ReflectHandle
    Handle --> ErasedHandle : converts to
    AtomicHandle --> Handle : converts to
    Handle --> AtomicHandle : converts from
```

### Handle<T>

The `Handle<T>` is a type-safe reference to an object in a memory pool:

```rust
pub struct Handle<T> {
    pub(super) index: u32,
    pub(super) generation: u32,
    pub(super) type_marker: PhantomData<T>,
}
```

Key components:
1. **Index**: Points to a location in the pool
2. **Generation**: Ensures the reference is still valid (matches the generation of the target object)
3. **Type Marker**: Provides type safety at compile time

### Handle Variants

The Handle System includes several specialized handle types:

1. **Handle<T>**: Type-safe reference to an object of type T
2. **AtomicHandle**: Thread-safe handle with atomic operations
3. **ErasedHandle**: Type-erased handle that can be used across type boundaries

### Safety Mechanisms

The Handle System uses several mechanisms to ensure memory safety:

1. **Generation Checking**: Each slot in a pool has a generation counter that's incremented when the object is removed. A handle is valid only if its generation matches the slot's generation.
2. **None Handles**: Special `NONE` handles that represent absence of a reference
3. **Type Safety**: Generic parameter ensures type safety at compile time

### Handle Usage

Handles are used throughout the engine to reference objects in various pools:

```rust
// Creating a handle
let handle = Handle::<Node>::new(index, generation);

// Checking if a handle is valid
if handle.is_some() {
    // Use handle...
}

// Converting between handle types
let erased_handle: ErasedHandle = handle.into();
let typed_handle: Handle<Node> = erased_handle.into();
```

The Handle System provides a balance between safety and performance, avoiding the overhead of reference counting while still preventing invalid memory access.

Sources: [fyrox-core/src/pool/handle.rs:37-51](), [fyrox-core/src/pool/handle.rs:236-280](), [fyrox-core/src/pool/handle.rs:334-395](), [fyrox-core/src/pool/handle.rs:415-507]()

## Core Engine Integration

The Core Engine components are integrated throughout the Fyrox Engine, providing essential functionality to higher-level systems.

```mermaid
flowchart TD
    CoreEngine["Core Engine"] --> SceneSystem["Scene System"]
    CoreEngine --> RenderingSystem["Rendering System"]
    CoreEngine --> UISystem["UI System"]
    CoreEngine --> ResourceSystem["Resource System"]
    CoreEngine --> AnimationSystem["Animation System"]
    
    subgraph CoreEngine["Core Engine"]
        Reflection["Reflection System"]
        PropertyInheritance["Property Inheritance"]
        HandleSystem["Handle System"]
        VisitorSystem["Visitor System"]
    end
    
    subgraph Functionality["Core Functionality"]
        Reflection --> Serialization["Serialization"]
        Reflection --> PropertyEditing["Property Editing"]
        Reflection --> TypeInspection["Type Inspection"]
        
        PropertyInheritance --> ResourceTemplates["Resource Templates"]
        PropertyInheritance --> PrefabSystem["Prefab System"]
        
        HandleSystem --> SafeReferences["Safe References"]
        HandleSystem --> ObjectPooling["Object Pooling"]
        
        VisitorSystem --> DataPersistence["Data Persistence"]
        VisitorSystem --> SceneSaving["Scene Saving"]
    end
```

### Reflection in UI System

The UI system uses reflection to provide property editing capabilities:

```rust
impl UiNode {
    pub(crate) fn set_inheritance_data(
        &mut self,
        original_handle: Handle<UiNode>,
        model: Resource<UserInterface>,
    ) {
        // Notify instantiated node about resource it was created from.
        self.resource = Some(model.clone());

        // Reset resource instance root flag
        self.is_resource_instance_root = false;

        // Reset inheritable properties
        self.as_reflect_mut(&mut |reflect| {
            variable::mark_inheritable_properties_non_modified(
                reflect,
                &[TypeId::of::<UntypedResource>()],
            )
        });

        // Fill original handles to instances.
        self.original_handle_in_resource = original_handle;
    }
}
```

### Property Inheritance in Animations

The animation system uses property inheritance for transitions between states:

```rust
impl<T: EntityId> Transition<T> {
    pub fn calculate_value(
        &self,
        parameters: &ParameterContainer,
        animations: &AnimationContainer<T>,
    ) -> bool {
        match &self.rule {
            Some(rule) => rule.calculate_value(parameters, animations),
            None => true,
        }
    }
}
```

### Handle System in Scene Graph

The scene graph heavily uses handles for node references:

```rust
pub struct Limb {
    /// A handle of a scene node, that is used as a bone in some other scene node (mesh).
    pub bone: Handle<Node>,
    /// A handle to a rigid body scene node.
    pub physical_bone: Handle<Node>,
    /// A set of children limbs.
    pub children: Vec<Limb>,
}
```

Sources: [fyrox-ui/src/node/mod.rs:249-272](), [fyrox-animation/src/machine/transition.rs:443-453](), [fyrox-impl/src/scene/ragdoll.rs:57-64]()

## Core Engine and Scripts

The Script System builds on the Core Engine to provide a flexible way to add custom behavior to scene nodes.

```mermaid
classDiagram
    class ScriptTrait {
        <<trait>>
        +on_init()
        +on_start()
        +on_deinit()
        +on_os_event()
        +on_update()
        +on_message()
    }

    class BaseScript {
        <<trait>>
        +clone_box()
        +as_any_ref()
        +as_any_ref_mut()
        +id()
    }

    class Script {
        -instance: Box~dyn ScriptTrait~
        -initialized: bool
        -started: bool
    }

    class ScriptContext {
        +dt: f32
        +elapsed_time: f32
        +plugins: PluginsRefMut
        +handle: Handle~Node~
        +scene: &mut Scene
        +scene_handle: Handle~Scene~
        +resource_manager: &ResourceManager
        +message_sender: &ScriptMessageSender
        +message_dispatcher: &mut ScriptMessageDispatcher
        +task_pool: &mut TaskPoolHandler
        +graphics_context: &mut GraphicsContext
        +user_interfaces: &mut UiContainer
        +script_index: usize
    }

    class ScriptMessageContext {
        +dt: f32
        +elapsed_time: f32
        +plugins: PluginsRefMut
        +handle: Handle~Node~
        +scene: &mut Scene
        +scene_handle: Handle~Scene~
        +resource_manager: &ResourceManager
        +message_sender: &ScriptMessageSender
        +task_pool: &mut TaskPoolHandler
        +graphics_context: &mut GraphicsContext
        +user_interfaces: &mut UiContainer
        +script_index: usize
    }

    BaseScript <|-- ScriptTrait
    Script o-- ScriptTrait
    ScriptTrait ..> ScriptContext : uses
    ScriptTrait ..> ScriptMessageContext : uses
```

The Script System demonstrates how the Core Engine's reflection capabilities enable powerful features:

1. **Dynamic Script Loading**: Scripts can be loaded and instantiated at runtime
2. **Property Editing**: Script properties can be edited in the editor
3. **Serialization**: Scripts can be saved and loaded with scenes
4. **Type Safety**: The handle system ensures safe access to scene objects

Sources: [fyrox-impl/src/script/mod.rs:572-654](), [fyrox-impl/src/script/mod.rs:657-663](), [fyrox-impl/src/script/mod.rs:315-399]()

## Summary

The Core Engine provides the foundational systems that enable the rest of the Fyrox Engine to function with flexibility, safety, and performance. Through its reflection system, property inheritance mechanism, and handle-based memory management, it creates a solid base upon which higher-level systems can be built.

The key benefits of the Core Engine include:

1. **Runtime Flexibility**: The reflection system enables dynamic behavior and editor functionality
2. **Inheritance-Based Customization**: The property inheritance system allows for efficient resource variability
3. **Memory Safety**: The handle system prevents invalid memory access without the overhead of reference counting
4. **Serialization Support**: The visitor system enables data persistence and scene loading/saving

These systems work together to create a robust foundation for game development with Fyrox.

---

# Page: Engine and Executor

# Engine and Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



This page covers the `Engine` struct — the central container for all engine subsystems — and the `Executor` struct, which manages the OS event loop, the fixed-rate game update loop, and graphics context lifecycle. For the plugin interface that `Engine` exposes to user code, see [Plugin System](#7.2). For the script system that `ScriptProcessor` drives, see [Script System](#7.3).

---

## The `Engine` Struct

`Engine` ([fyrox-impl/src/engine/mod.rs:295-346]()) is the root object of a running Fyrox application. It owns every major subsystem and is the object that both `Executor` and the editor wrap.

### Public Fields

| Field | Type | Role |
|---|---|---|
| `graphics_context` | `GraphicsContext` | Window + renderer, may be uninitialized |
| `resource_manager` | `ResourceManager` | Loads and caches all asset types |
| `user_interfaces` | `UiContainer` | All active `UserInterface` instances |
| `scenes` | `SceneContainer` | All active `Scene` instances |
| `task_pool` | `TaskPoolHandler` | Async task execution and completion callbacks |
| `serialization_context` | `Arc<SerializationContext>` | UUID → node/script constructor maps |
| `widget_constructors` | `Arc<WidgetConstructorContainer>` | UUID → UI widget constructors |
| `dyn_type_constructors` | `Arc<DynTypeConstructorContainer>` | UUID → dynamic type constructors |
| `script_processor` | `ScriptProcessor` | Drives per-scene script lifecycle each frame |

Private fields include the active `plugins: Vec<PluginContainer>`, the `sound_engine: SoundEngine` (kept alive by ownership), `input_state: InputState`, and an `error_queue` for deferred error processing.

Sources: [fyrox-impl/src/engine/mod.rs:295-346]()

---

## `SerializationContext`

`SerializationContext` ([fyrox-impl/src/engine/mod.rs:146-167]()) holds two registries used for deserialization of saved scenes and scripts:

- `node_constructors: NodeConstructorContainer` — maps UUIDs to functions that create `Node` instances. Pre-populated by `new_node_constructor_container()` with all built-in node types.
- `script_constructors: ScriptConstructorContainer` — maps UUIDs to functions that create `Script` instances. Populated by plugins in their `register` method.

Both are wrapped in `Arc` so plugins and the resource system can share references without owning `Engine`.

Sources: [fyrox-impl/src/engine/mod.rs:146-167](), [fyrox-impl/src/scene/node/constructor.rs:54-84](), [fyrox-impl/src/script/constructor.rs:51-121]()

---

## `GraphicsContext`

The `GraphicsContext` enum ([fyrox-impl/src/engine/mod.rs:247-254]()) represents whether the engine has an active window and renderer. This design supports Android, where the window surface can be created and destroyed at runtime.

```
GraphicsContext::Initialized(InitializedGraphicsContext)
    .window: Window
    .renderer: Renderer

GraphicsContext::Uninitialized(GraphicsContextParams)
    .window_attributes: WindowAttributes
    .vsync: bool
    .msaa_sample_count: Option<u8>
    ...
```

The engine transitions between states via `Engine::initialize_graphics_context()` and `Engine::destroy_graphics_context()`. When destroyed, the `GraphicsContextParams` are preserved so re-initialization can reuse the same window settings.

`InitializedGraphicsContext` also exposes convenience helpers for setting the window icon from raw bytes or a `TextureResource`.

**Diagram: GraphicsContext State Machine**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Uninitialized(GraphicsContextParams)"
    "Uninitialized(GraphicsContextParams)" --> "Initialized(InitializedGraphicsContext)": "initialize_graphics_context()"
    "Initialized(InitializedGraphicsContext)" --> "Uninitialized(GraphicsContextParams)": "destroy_graphics_context()"
```

Sources: [fyrox-impl/src/engine/mod.rs:192-276]()

---

## `ScriptProcessor` and Per-Frame Script Execution

`ScriptProcessor` ([fyrox-impl/src/engine/mod.rs:591-912]()) drives the script lifecycle for every registered scene each frame. It maintains a `Vec<ScriptedScene>`, one entry per scene.

Each `ScriptedScene` holds:
- `handle: Handle<Scene>` — identifies the scene
- `message_sender: ScriptMessageSender` — scripts use this to send inter-script messages
- `message_dispatcher: ScriptMessageDispatcher` — routes messages to subscribed nodes

Each frame, `ScriptProcessor::handle_scripts` performs the following sequence per scene:

**Diagram: Per-Frame Script Execution Order**

```mermaid
flowchart TD
    A["ScriptProcessor::handle_scripts()"] --> B{"wait_list empty?"}
    B -- "No (resources loading)" --> Z["Skip all scripts"]
    B -- "Yes" --> C["Collect init/start/update queues"]
    C --> D["'init_loop: on_init for each pending script"]
    D --> E["'init_loop: on_start for each newly initialized script"]
    E --> F{"more to init/start?"}
    F -- Yes --> D
    F -- No --> G["on_update for all started scripts"]
    G --> H{"new scripts spawned?"}
    H -- Yes --> D
    H -- No --> I["dispatch_messages()"]
    I --> J["on_deinit for queued-for-destruction scripts"]
    J --> K["on_deinit for scenes in destruction_list"]
```

The wait list (`wait_list: Vec<ResourceWaitContext>`) delays all script execution until all pending resource loads resolve. This prevents scripts from running against partially loaded scenes.

Scripts in a disabled scene (where `!*scene.enabled`) are skipped entirely.

Sources: [fyrox-impl/src/engine/mod.rs:590-912]()

---

## `ScriptMessageDispatcher`

`ScriptMessageDispatcher` ([fyrox-impl/src/engine/mod.rs:355-579]()) manages the pub/sub messaging system for scripts. It maps a `MessageTypeId` (either a static `TypeId` or a `DynamicTypeId: i64`) to a set of `Handle<Node>` subscribers.

- `subscribe_to::<T>()` — registers a node as a receiver for type `T`
- `subscribe_dynamic_to()` — registers for a dynamic type ID
- `unsubscribe()` — removes a node from all groups

`dispatch_messages` is called once per frame after all `on_update` calls. It drains the message channel and dispatches each message according to its `ScriptMessageKind`:

| Kind | Routing |
|---|---|
| `Targeted(handle)` | Delivers only to the specified node if subscribed |
| `Hierarchical { root, Up }` | Walks up the parent chain from `root` |
| `Hierarchical { root, Down }` | Traverses the subtree below `root` |
| `Global` | Delivers to every subscribed node |

Sources: [fyrox-impl/src/engine/mod.rs:354-579]()

---

## `PerformanceStatistics`

`PerformanceStatistics` ([fyrox-impl/src/engine/mod.rs:170-190]()) is populated by `Engine::update()` and exposed to plugins via `PluginContext::performance_statistics`.

| Field | Measures |
|---|---|
| `ui_time: Duration` | Time spent processing all `UserInterface` instances |
| `scripts_time: Duration` | Time spent in `ScriptProcessor::handle_scripts` |
| `plugins_time: Duration` | Time spent calling `Plugin::update` across all plugins |

Sources: [fyrox-impl/src/engine/mod.rs:170-190]()

---

## The `Executor` Struct

`Executor` ([fyrox-impl/src/engine/executor.rs:61-68]()) is the standard entry point for a game binary. It wraps `Engine` and owns the winit `EventLoop`. It `Deref`s to `Engine`, so all engine methods are accessible directly on it.

```
Executor
  .event_loop: Option<EventLoop<()>>
  .engine: Engine                      (Deref target)
  .desired_update_rate: f32            (default 60.0)
  .throttle_threshold: f32             (default 2 × time_step)
  .throttle_frame_interval: usize      (default 5)
  .resource_hot_reloading: bool        (default true)
```

### Construction

| Method | Description |
|---|---|
| `Executor::new(event_loop)` | Default window, vsync enabled |
| `Executor::from_params(event_loop, GraphicsContextParams)` | Full control over window and graphics parameters |

Pass `None` for `event_loop` to run in **headless mode** (no window, no renderer).

### `Executor::run()`

`run()` ([fyrox-impl/src/engine/executor.rs:210-254]()) performs the following startup steps before handing control to the event loop:

1. Calls `resource_manager.update_or_load_registry()` to populate the resource registry.
2. On desktop platforms (Windows, Linux, macOS), optionally installs a `FileSystemWatcher` for hot-reloading changed resources.
3. Parses `--override-scene` CLI argument via `clap`.
4. Dispatches to `run_normal()` or `run_headless()` based on whether an `EventLoop` was provided.

Sources: [fyrox-impl/src/engine/executor.rs:61-255]()

---

## The Main Event Loop

### Normal Mode: `run_normal()`

`run_normal()` ([fyrox-impl/src/engine/executor.rs:307-411]()) uses winit's `EventLoop::run()` callback. The callback processes each `Event<()>`:

**Diagram: OS Event Processing in `run_normal`**

```mermaid
flowchart TD
    OsEvent["winit Event<()>"] --> Resumed
    OsEvent --> Suspended
    OsEvent --> AboutToWait
    OsEvent --> WindowEvent
    OsEvent --> Other["(ignored)"]

    Resumed --> InitGfx["engine.initialize_graphics_context()"]
    InitGfx --> NotifyPluginsCreated["handle_graphics_context_created_by_plugins()"]

    Suspended --> DestroyGfx["engine.destroy_graphics_context()"]
    DestroyGfx --> NotifyPluginsDestroyed["handle_graphics_context_destroyed_by_plugins()"]

    AboutToWait --> RegisterScenes["register_scripted_scenes()"]
    RegisterScenes --> GameLoop["game_loop_iteration()"]

    WindowEvent --> CloseRequested["active_event_loop.exit()"]
    WindowEvent --> Resized["engine.set_frame_size()"]
    WindowEvent --> RedrawRequested["engine.render()"]
    WindowEvent --> OsInput["ui.process_os_event()"]
```

In every event, `engine.handle_os_events()` is called first to update `InputState` and forward OS events to plugins. Then `handle_os_event_by_scripts()` sends the same event to all scripts in every registered scene.

Sources: [fyrox-impl/src/engine/executor.rs:307-411]()

### Headless Mode: `run_headless()`

`run_headless()` ([fyrox-impl/src/engine/executor.rs:257-304]()) runs a bare loop controlled by an `AtomicBool`. It calls `game_loop_iteration()` each iteration and then sleeps for approximately the remaining time in the frame budget (using a 0.667 factor to avoid overshooting the sleep).

Sources: [fyrox-impl/src/engine/executor.rs:257-304]()

---

## Fixed Timestep Update Loop

`game_loop_iteration()` ([fyrox-impl/src/engine/executor.rs:430-477]()) implements a **fixed-rate update with lag accumulator** pattern.

**Diagram: `game_loop_iteration` Control Flow**

```mermaid
flowchart TD
    A["elapsed = previous.elapsed()"] --> B["lag += elapsed"]
    B --> C{"lag >= fixed_time_step?"}
    C -- No --> Done["request_redraw() if graphics initialized"]
    C -- Yes --> D{"lag >= throttle_threshold AND\nframes since last throttle >= throttle_frame_interval?"}
    D -- Yes-Throttle --> E["time_step = lag\nlag = 0"]
    D -- No --> F["time_step = fixed_time_step"]
    E --> G["engine.update(time_step, ...)"]
    F --> G
    G --> H["lag -= fixed_time_step (if lag >= fixed_time_step)"]
    H --> C
```

The throttle mechanism prevents the update loop from running indefinitely when the game falls behind. If the accumulated lag exceeds `throttle_threshold` (default: two time steps, ~33ms at 60 Hz), the engine uses the full lag as the time step and resets `lag` to 0, exiting the inner loop. This avoids the "spiral of death" where catch-up updates make the next frame even slower.

`throttle_frame_interval` (default: 5) adds hysteresis — the throttle only activates if at least 5 frames have passed since the last throttle, suppressing transient spikes.

| Parameter | Default | Setter |
|---|---|---|
| `desired_update_rate` | 60.0 fps | `set_desired_update_rate()` |
| `throttle_threshold` | `2 × (1/60)` s | `set_throttle_threshold()` |
| `throttle_frame_interval` | 5 frames | `set_throttle_frame_interval()` |

Sources: [fyrox-impl/src/engine/executor.rs:430-477]()

---

## `ApplicationLoopController`

`ApplicationLoopController` is an enum that abstracts over the three possible event loop states the engine can operate in. It is passed to `Engine::update()`, `Plugin::update()`, and other lifecycle calls so that plugins can interact with the event loop without knowing which mode is active.

| Variant | Context |
|---|---|
| `EventLoop(&EventLoop<()>)` | Before the winit loop starts; available in `enable_plugins` |
| `ActiveEventLoop(&ActiveEventLoop)` | Inside the winit callback, during normal execution |
| `Headless { running: &Cell<bool> }` | In headless mode; setting `running` to `false` exits the loop |

Sources: [fyrox-impl/src/engine/executor.rs:271-276](), [fyrox-impl/src/engine/executor.rs:321-325](), [fyrox-impl/src/plugin/mod.rs:213-216]()

---

## Scene Registration for Scripts

`register_scripted_scenes()` ([fyrox-impl/src/engine/executor.rs:414-428]()) is called each frame before `game_loop_iteration`. It iterates `engine.scenes`, and for any scene not yet tracked by `ScriptProcessor`, calls `engine.register_scripted_scene()`. This creates a new `ScriptedScene` entry and a fresh `ScriptMessageSender`/`ScriptMessageDispatcher` channel pair for that scene.

Scenes added mid-game (e.g., from a plugin's `init` callback or an async task) are picked up on the very next frame.

Sources: [fyrox-impl/src/engine/executor.rs:414-428](), [fyrox-impl/src/engine/mod.rs:598-619]()

---

## Structural Overview

**Diagram: Ownership and Component Relationships**

```mermaid
graph TD
    Executor["Executor"] -->|"owns"| EL["EventLoop<()>"]
    Executor -->|"Deref"| Engine["Engine"]

    Engine -->|"graphics_context"| GC["GraphicsContext\n(Initialized | Uninitialized)"]
    GC -->|"Initialized"| IGC["InitializedGraphicsContext\n.window: Window\n.renderer: Renderer"]

    Engine -->|"resource_manager"| RM["ResourceManager"]
    Engine -->|"user_interfaces"| UIC["UiContainer"]
    Engine -->|"scenes"| SC["SceneContainer"]
    Engine -->|"task_pool"| TP["TaskPoolHandler"]
    Engine -->|"script_processor"| SP["ScriptProcessor\n.scripted_scenes: Vec<ScriptedScene>"]
    Engine -->|"serialization_context"| SRC["Arc<SerializationContext>\n.node_constructors\n.script_constructors"]
    Engine -->|"plugins"| PL["Vec<PluginContainer>"]

    SP -->|"per scene"| SS["ScriptedScene\n.message_sender\n.message_dispatcher"]
```

Sources: [fyrox-impl/src/engine/mod.rs:295-346](), [fyrox-impl/src/engine/executor.rs:61-68]()

---

## Error Handling

Errors returned by plugin and script methods do not immediately panic or terminate the loop. Instead, they are pushed onto an internal `ErrorQueue` (`VecDeque<GameErrorContainer>`). At the end of each frame, the engine drains the queue and:

1. Passes each `GameError` to every plugin's `on_game_error()` method.
2. If no plugin returns `true` (handled), the error is logged.

`GameError` ([fyrox-impl/src/plugin/error.rs:69-74]()) carries a `GameErrorKind` (covering `GraphError`, `PoolError`, `VisitError`, `LoadError`, `FrameworkError`, user-defined errors, and string errors) and an optional `Backtrace`. Backtrace capture is disabled by default and can be enabled with `enable_backtrace_capture(true)`.

Sources: [fyrox-impl/src/plugin/error.rs:49-187](), [fyrox-impl/src/engine/mod.rs:278-292]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



This page covers the plugin extension mechanism in Fyrox: the `Plugin` trait, the contexts supplied to its methods, how plugins are stored and invoked by the engine, and the difference between statically and dynamically linked plugins, including hot reloading. For the higher-level engine lifecycle that drives plugins, see [Engine and Executor](#7.1). For the Script system that plugins register, see [Script System](#7.3).

---

## Overview

The plugin system is the primary way to attach game-specific logic to the engine. A plugin is a Rust struct that implements the `Plugin` trait. The engine calls defined methods on every registered plugin at specific points in the frame loop: registration, initialization, update, OS event handling, graphics context changes, and deinitialization.

Plugins are stored inside the `Engine` struct as a `Vec<PluginContainer>` and are owned for the entire lifetime of the application.

**Primary source:** [fyrox-impl/src/plugin/mod.rs:1-708]()

---

## The `Plugin` Trait

Defined in [fyrox-impl/src/plugin/mod.rs:574-707](), `Plugin` is the central trait all game plugins must implement. It requires that the implementing type also implements `Visit` and `Reflect`, which enables serialization of plugin state during hot reloading.

All methods have default no-op implementations returning `Ok(())`, so only the methods your plugin actually uses need to be provided.

| Method | When Called | Key Use |
|---|---|---|
| `register` | Once, when plugin is first added to engine | Register scripts, node constructors, resource loaders |
| `register_property_editors` | Once, after `register` | Register custom inspector property editors |
| `init` | Once, after registration | Load initial scene, set up state |
| `on_loaded` | Dynamic plugins only, after hot reload | Restore runtime state that cannot be serialized |
| `update` | Every fixed-rate tick | Main game logic update |
| `post_update` | After all `Plugin` and `Script` updates | Post-processing, state finalization |
| `on_os_event` | Each OS event from the main window | Input handling |
| `on_ui_message` | Each UI message from any `UserInterface` | React to UI interactions |
| `before_rendering` | Before frame render | Off-screen rendering, render-to-texture |
| `on_graphics_context_initialized` | When graphics context is created | Set up renderer resources |
| `on_graphics_context_destroyed` | When graphics context is destroyed | Release GPU resources |
| `on_deinit` | When plugin is removed or engine shuts down | Cleanup |
| `on_game_error` | After any `GameResult::Err` in any plugin or script | Custom error handling/display |

The trait bound also requires `PluginAsAny`, which is generated by the `define_as_any_trait!` macro to allow runtime downcasting via `Plugin::cast::<T>()` and `Plugin::cast_mut::<T>()`.

---

## Context Types

### `PluginContext`

[fyrox-impl/src/plugin/mod.rs:158-228]()

Passed by mutable or shared reference to most `Plugin` methods. It provides access to the full engine state for the duration of the method call.

| Field | Type | Purpose |
|---|---|---|
| `scenes` | `&mut SceneContainer` | Add/remove/access scenes |
| `resource_manager` | `&ResourceManager` | Load and query assets |
| `user_interfaces` | `&mut UiContainer` | Access UI instances |
| `graphics_context` | `&mut GraphicsContext` | Access window and renderer |
| `dt` | `f32` | Fixed time step (seconds) |
| `lag` | `&mut f32` | Remaining time accumulator; can be reset to avoid catch-up |
| `serialization_context` | `&Arc<SerializationContext>` | Access script/node constructors |
| `widget_constructors` | `&Arc<WidgetConstructorContainer>` | Widget construction registry |
| `dyn_type_constructors` | `&Arc<DynTypeConstructorContainer>` | Dynamic type registry |
| `performance_statistics` | `&PerformanceStatistics` | Previous frame timing data |
| `elapsed_time` | `f32` | Total engine uptime in seconds |
| `script_processor` | `&ScriptProcessor` | Access scripted scene list |
| `loop_controller` | `ApplicationLoopController` | Exit the app or control event loop |
| `task_pool` | `&mut TaskPoolHandler` | Spawn async tasks |
| `input_state` | `&InputState` | Snapshot of keyboard/mouse state |

`PluginContext` also provides two convenience async methods:

- `load_scene(path, is_derived, callback)` — asynchronously loads a `.rgs` scene file and calls the callback with the result. [fyrox-impl/src/plugin/mod.rs:341-445]()
- `load_ui(path, callback)` — asynchronously loads a `.ui` file. [fyrox-impl/src/plugin/mod.rs:262-290]()
- `load_scene_or_ui(path)` — dispatches to the above two based on file extension. [fyrox-impl/src/plugin/mod.rs:450-467]()

### `PluginRegistrationContext`

[fyrox-impl/src/plugin/mod.rs:143-156]()

A narrower context supplied only to `Plugin::register`. It exposes only the containers needed for type registration.

| Field | Purpose |
|---|---|
| `serialization_context` | Register script/node constructors |
| `widget_constructors` | Register custom widget constructors |
| `dyn_type_constructors` | Register dynamic type constructors |
| `resource_manager` | Register custom resource loaders |

---

## Plugin Lifecycle

**Plugin State Machine**

```mermaid
stateDiagram-v2
    [*] --> "Registered": "Executor::add_plugin / Engine::add_plugin"
    "Registered" --> "Initialized": "enable_plugins → Plugin::register + Plugin::init"
    "Initialized" --> "Running": "First update tick"
    "Running" --> "Running": "update / post_update / on_os_event / on_ui_message"
    "Running" --> "Reloading": "DynamicPlugin::is_reload_needed_now == true"
    "Reloading" --> "Running": "DynamicPlugin::reload + Plugin::on_loaded"
    "Running" --> "Deinitialized": "Engine shutdown"
    "Deinitialized" --> [*]: "Plugin::on_deinit"
```

Sources: [fyrox-impl/src/engine/executor.rs:271-278](), [fyrox-impl/src/plugin/mod.rs:574-707]()

---

## Plugin Container

[fyrox-impl/src/plugin/mod.rs:59-118]()

The `PluginContainer` enum wraps two kinds of plugins:

```
PluginContainer
├── Static(Box<dyn Plugin>)
└── Dynamic(Box<dyn DynamicPlugin>)
```

`PluginContainer` implements both `Deref` and `DerefMut` to `dyn Plugin`, so the engine interacts with both variants through the same `Plugin` interface.

**Linking Mode Comparison**

| Property | Static | Dynamic |
|---|---|---|
| Link time | Compile time | Runtime via `libloading` |
| Hot reload | No | Yes |
| Performance | Maximum | Some overhead |
| Typical use | Production builds | Development / iteration |

---

## Static Plugins

A static plugin is added to the `Executor` before calling `run()`:

```rust
// Conceptual usage (not new code)
executor.add_plugin(MyGame::default());
executor.run();
```

Internally, `Executor::add_plugin` calls `Engine::add_plugin`, which pushes a `PluginContainer::Static(Box::new(plugin))` to the `Engine::plugins` vector. [fyrox-impl/src/engine/executor.rs:202-207]()

---

## Dynamic Plugins and Hot Reloading

Defined in [fyrox-impl/src/plugin/dylib.rs]().

The `DyLibDynamicPlugin` struct implements `DynamicPlugin`. It:

1. Copies the compiled `.dll`/`.so` to a process-unique path (to avoid file locks when multiple processes share the same library).
2. Loads the copy via `libloading::Library`.
3. Looks up the exported C function `fyrox_plugin` (typed as `fn() -> Box<dyn Plugin>`), calls it to obtain the plugin instance.
4. Optionally installs a file system watcher (`notify::recommended_watcher`) on the *source* library path.
5. When the source file changes, sets an `AtomicBool` flag (`need_reload`).

The engine polls `DynamicPlugin::is_reload_needed_now()` each frame. When `true`, it:

1. Serializes the current plugin state using the `Visit` trait.
2. Calls `DynamicPlugin::reload`, which unloads the old library and loads the new copy.
3. The `fill_and_register` callback re-runs `Plugin::register` on the fresh instance and restores serialized state.
4. Calls `Plugin::on_loaded` so the plugin can restore non-serializable runtime state.

**Dynamic Plugin Loading Flow**

```mermaid
sequenceDiagram
    participant E as "Engine"
    participant DP as "DyLibDynamicPlugin"
    participant FS as "FileSystemWatcher"
    participant LIB as "libloading::Library"

    E->>DP: "is_reload_needed_now()"
    FS-->>DP: "file change event → need_reload = true"
    DP-->>E: "true"
    E->>DP: "prepare_to_reload()"
    E->>E: "serialize plugin state (Visit)"
    E->>DP: "reload(fill_and_register)"
    DP->>DP: "PluginState = Unloaded"
    DP->>DP: "copy source_lib_path → lib_path"
    DP->>LIB: "Library::new(lib_path)"
    LIB-->>DP: "DyLibHandle"
    DP->>DP: "call fill_and_register(plugin_mut())"
    Note over DP: "fill_and_register runs Plugin::register\nand restores serialized state"
    DP->>DP: "PluginState = Loaded"
    E->>DP: "as_loaded_mut() → Plugin::on_loaded()"
```

Sources: [fyrox-impl/src/plugin/dylib.rs:96-270](), [fyrox-impl/src/plugin/mod.rs:71-98]()

---

## Registering Scripts and Node Constructors

The primary job of `Plugin::register` is to populate the `SerializationContext` so that scene deserialization can reconstruct scripts and custom node types by their UUID.

**Registration Data Flow**

```mermaid
flowchart LR
    subgraph "Plugin::register(ctx)"
        A["ctx.serialization_context\n.script_constructors\n.add::<MyScript>(name)"]
        B["ctx.serialization_context\n.node_constructors\n.add::<MyNode>()"]
        C["ctx.resource_manager\n.state().loaders\n.register(MyLoader)"]
    end

    A --> SC["ScriptConstructorContainer\n(BTreeMap<Uuid, ScriptConstructor>)"]
    B --> NC["NodeConstructorContainer\n(GraphNodeConstructorContainer)"]
    C --> RM["ResourceManager loaders"]

    SC --> SER["Scene deserialization\n(Script::try_create by UUID)"]
    NC --> NSER["Scene deserialization\n(Node instantiation by UUID)"]
```

Sources: [fyrox-impl/src/plugin/mod.rs:576-582](), [fyrox-impl/src/script/constructor.rs:56-121](), [fyrox-impl/src/scene/node/constructor.rs:54-84]()

`SerializationContext` is defined in [fyrox-impl/src/engine/mod.rs:146-167]() and holds both:

- `node_constructors: NodeConstructorContainer` — pre-populated with all built-in engine nodes (Camera, Mesh, RigidBody, etc.)
- `script_constructors: ScriptConstructorContainer` — empty by default; plugins must populate it

A script constructor entry contains the script's `name`, `source_path`, `assembly_name`, and a boxed `FnMut() -> Script` factory. [fyrox-impl/src/script/constructor.rs:35-47]()

The `fyrox-scripts` crate offers a convenience function `fyrox_scripts::register(container)` that registers all built-in scripts at once. [fyrox-scripts/src/lib.rs:50-52]()

---

## Accessing Other Plugins from Scripts

Scripts can access plugins through `ScriptContext::plugins`, which is a `PluginsRefMut<'a>` wrapping `&mut [PluginContainer]`. [fyrox-impl/src/script/mod.rs:273-327]()

| Method | Description |
|---|---|
| `plugins.of_type_ref::<T>()` | Returns `Option<&T>` for a plugin of type `T` |
| `plugins.of_type_mut::<T>()` | Returns `Option<&mut T>` |
| `plugins.get::<T>()` | Returns `&T`, panics if absent |
| `plugins.get_mut::<T>()` | Returns `&mut T`, panics if absent |

This allows plugins to act as shared global state accessible from any script.

---

## Error Handling

[fyrox-impl/src/plugin/error.rs]()

All `Plugin` methods return `GameResult`, which is `Result<(), GameError>`. `GameError` carries a `GameErrorKind` and an optional `Backtrace`.

| `GameErrorKind` variant | Source type |
|---|---|
| `GraphError` | `scene::graph::GraphError` |
| `PoolError` | `core::pool::PoolError` |
| `UserError` | `Box<dyn std::error::Error + Send>` |
| `VisitError` | `core::visitor::error::VisitError` |
| `ResourceLoadError` | `asset::state::LoadError` |
| `DynTypeError` | `core::dyntype::DynTypeError` |
| `StringError` | `String` |
| `FrameworkError` | `graphics::error::FrameworkError` |

Errors returned from plugin methods are not propagated immediately. The engine collects them in an `ErrorQueue` (`VecDeque<GameErrorContainer>`) and processes them at the end of each frame, calling `Plugin::on_game_error` on each registered plugin in order. If a plugin's `on_game_error` returns `true`, the error is considered handled and is not logged; subsequent plugins do not receive it. [fyrox-impl/src/engine/mod.rs:360-367]()

Backtrace capture is disabled by default for performance. It can be enabled via `enable_backtrace_capture(true)` from `fyrox_impl::plugin::error`. [fyrox-impl/src/plugin/error.rs:39-46]()

---

## Engine Integration

**How the Engine Wires Plugins Each Frame**

```mermaid
flowchart TD
    EL["EventLoop / Headless loop"] --> GI["Event::Resumed\nEngine::initialize_graphics_context"]
    GI --> GCI["Plugin::on_graphics_context_initialized\n(for each PluginContainer)"]

    EL --> AW["Event::AboutToWait\ngame_loop_iteration"]
    AW --> EU["Engine::update(dt, ...)"]
    EU --> HT["handle_plugin_tasks (TaskPoolHandler)"]
    EU --> PU["Plugin::update (for each plugin)"]
    EU --> SU["ScriptProcessor::handle_scripts"]
    SU --> PPU["Plugin::post_update (for each plugin)"]
    SU --> EQ["Error queue processing\nPlugin::on_game_error"]

    EL --> WE["Event::WindowEvent"]
    WE --> OE["Plugin::on_os_event (for each plugin)"]
    WE --> UI["UserInterface::process_os_event"]
    UI --> UM["Plugin::on_ui_message (for each plugin)"]

    EL --> RD["WindowEvent::RedrawRequested"]
    RD --> BR["Plugin::before_rendering"]
    RD --> RE["Engine::render"]

    EL --> GD["Event::Suspended\nEngine::destroy_graphics_context"]
    GD --> GCD["Plugin::on_graphics_context_destroyed"]
```

Sources: [fyrox-impl/src/engine/executor.rs:327-411](), [fyrox-impl/src/engine/mod.rs:294-346]()

The engine's `plugins` field is a `Vec<PluginContainer>`. The `plugins_enabled` flag is set to `true` by `Engine::enable_plugins`, which is called once from `Executor::run` before the event loop starts. Before that flag is set, plugin methods are not called. [fyrox-impl/src/engine/mod.rs:322-325]()

---

## Async Tasks in Plugins

Plugins can off-thread heavy work using `PluginContext::task_pool`, which is a `TaskPoolHandler`. [fyrox-impl/src/engine/task.rs:80-167]()

The primary method is `TaskPoolHandler::spawn_plugin_task(future, on_complete)`:

- `future` is any `async` block or `Future` and runs on a background thread.
- `on_complete` is a closure called synchronously at the start of the next frame, receiving the result and a `&mut PluginContext`.

This is how `PluginContext::load_scene` and `PluginContext::load_ui` are implemented internally. [fyrox-impl/src/plugin/mod.rs:262-290]()

---

# Page: Script System

# Script System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-core/src/dyntype.rs
- fyrox-core/src/lib.rs
- fyrox-core/src/net.rs
- fyrox-impl/src/engine/executor.rs
- fyrox-impl/src/engine/mod.rs
- fyrox-impl/src/engine/task.rs
- fyrox-impl/src/plugin/dylib.rs
- fyrox-impl/src/plugin/error.rs
- fyrox-impl/src/plugin/mod.rs
- fyrox-impl/src/scene/node/constructor.rs
- fyrox-impl/src/script/constructor.rs
- fyrox-impl/src/script/mod.rs
- fyrox-scripts/src/camera.rs
- fyrox-scripts/src/lib.rs
- fyrox-ui/src/inspector/editors/curve.rs

</details>



This page describes the script system used to attach game logic to individual scene nodes. It covers the `ScriptTrait` interface, context objects, the script lifecycle, `ScriptConstructorContainer` for dynamic registration, the `ScriptProcessor` update loop, and the inter-script messaging system.

For the plugin system that hosts scripts and provides the `register` hook, see [7.2](). For the reflection system that enables script serialization and property inspection, see [7.4]().

---

## Overview

Scripts are Rust structs that implement `ScriptTrait` and are attached to scene graph nodes. Each node can carry zero or more scripts. The engine runs a fixed-order processing loop per frame that calls `on_init`, `on_start`, `on_update`, `on_message`, and `on_deinit` at the appropriate moments. Scripts are type-erased at runtime, identified by UUID, and serialized using the `Visit` + `Reflect` infrastructure.

**Script System — Key Structs**

```mermaid
graph TD
  Plugin["Plugin::register()"] -->|"adds to"| SCC["ScriptConstructorContainer"]
  SCC -->|"stored in"| SC["SerializationContext"]
  SC -->|"used by"| Engine["Engine"]

  Engine -->|"contains"| SP["ScriptProcessor"]
  SP -->|"tracks per scene"| SS["ScriptedScene"]
  SS -->|"holds"| SMSender["ScriptMessageSender"]
  SS -->|"holds"| SMD["ScriptMessageDispatcher"]

  Node["Node (scene graph)"] -->|"has scripts Vec"| ScriptEntry["ScriptEntry { script: Option<Script> }"]
  ScriptEntry -->|"wraps"| ScriptBox["Script = Box<dyn ScriptTrait>"]
```

Sources: [fyrox-impl/src/engine/mod.rs:144-167](), [fyrox-impl/src/engine/mod.rs:581-596](), [fyrox-impl/src/script/constructor.rs:49-54]()

---

## The `ScriptTrait` Interface

`ScriptTrait` is the core trait implemented by every user script. It lives in [fyrox-impl/src/script/mod.rs:200-250]().

### Required Bounds

A type implementing `ScriptTrait` must also satisfy `BaseScript`, which itself requires:

| Bound | Purpose |
|---|---|
| `Visit` | Serialization / deserialization |
| `Reflect` | Property inspection in editor |
| `Send` | Safe transfer across threads |
| `Debug` | Diagnostic output |
| `Clone` | Cloning (e.g. for prefab instantiation) |
| `TypeUuidProvider` | Stable UUID for type identification |
| `ComponentProvider` | Allows querying scripts as components |

### Lifecycle Methods

All lifecycle methods return `GameResult` (alias for `Result<(), GameError>`). All have default no-op implementations.

| Method | When Called | Context Type |
|---|---|---|
| `on_init` | Once, when the node becomes active | `ScriptContext` |
| `on_start` | After `on_init`, before first update | `ScriptContext` |
| `on_update` | Every frame (fixed rate) | `ScriptContext` |
| `on_os_event` | On OS/window events | `ScriptContext` |
| `on_message` | When a subscribed message arrives | `ScriptMessageContext` |
| `on_deinit` | When the script is destroyed | `ScriptDeinitContext` |

Sources: [fyrox-impl/src/script/mod.rs:200-250]()

---

## Context Objects

Three context types exist to provide scripts with access to engine subsystems. Each is passed by mutable reference only during the specific callback it corresponds to.

### `ScriptContext`

Used in `on_init`, `on_start`, `on_update`, `on_os_event`.

[fyrox-impl/src/script/mod.rs:330-426]()

| Field | Type | Purpose |
|---|---|---|
| `dt` | `f32` | Seconds since last update |
| `elapsed_time` | `f32` | Total elapsed engine time |
| `plugins` | `PluginsRefMut` | Access to all registered plugins |
| `handle` | `Handle<Node>` | This node's handle in the scene graph |
| `scene` | `&mut Scene` | Full mutable access to the scene |
| `scene_handle` | `Handle<Scene>` | Scene handle |
| `resource_manager` | `&ResourceManager` | Load assets |
| `message_sender` | `&ScriptMessageSender` | Send messages to other scripts |
| `message_dispatcher` | `&mut ScriptMessageDispatcher` | Subscribe to message types |
| `task_pool` | `&mut TaskPoolHandler` | Spawn async tasks |
| `graphics_context` | `&mut GraphicsContext` | Access renderer/window |
| `user_interfaces` | `&mut UiContainer` | Access UI instances |
| `input_state` | `&InputState` | Snapshot of keyboard/mouse state |

### `ScriptMessageContext`

Used in `on_message`. Has all the same fields as `ScriptContext` except `message_dispatcher`.

[fyrox-impl/src/script/mod.rs:452-510]()

### `ScriptDeinitContext`

Used in `on_deinit`. Has a reduced field set (no `dt`, no `message_dispatcher`, uses `node_handle` instead of `handle`).

[fyrox-impl/src/script/mod.rs:536-584]()

### `PluginsRefMut`

A thin wrapper around `&mut [PluginContainer]` that provides typed access:

- `of_type_ref::<T>()` → `Option<&T>`
- `of_type_mut::<T>()` → `Option<&mut T>`
- `get::<T>()` → `&T` (panics if missing)
- `get_mut::<T>()` → `&mut T` (panics if missing)

[fyrox-impl/src/script/mod.rs:274-327]()

---

## Script Registration

Scripts must be registered before the engine can deserialize them from scene files. Registration maps the script's UUID to a constructor closure.

### `ScriptConstructorContainer`

[fyrox-impl/src/script/constructor.rs:49-121]()

```mermaid
classDiagram
  class ScriptConstructorContainer {
    +map: Mutex~BTreeMap~Uuid, ScriptConstructor~~
    +add~T~(name: &str)
    +add_custom(uuid: Uuid, constructor: ScriptConstructor)
    +remove(uuid: Uuid)
    +try_create(uuid: &Uuid) Option~Script~
    +map() MutexGuard
  }

  class ScriptConstructor {
    +constructor: Box~dyn FnMut() -> Script~
    +name: String
    +source_path: &'static str
    +assembly_name: &'static str
  }

  ScriptConstructorContainer --> ScriptConstructor
```

`ScriptConstructorContainer` is stored inside `SerializationContext` and shared as `Arc<SerializationContext>` across the engine.

### Registration Hook

Scripts are registered in `Plugin::register`, which receives a `PluginRegistrationContext` containing a reference to `SerializationContext`. The typical pattern:

```rust
fn register(&self, context: PluginRegistrationContext) -> GameResult {
    context
        .serialization_context
        .script_constructors
        .add::<MyScript>("My Script Name");
    Ok(())
}
```

The `add::<T>` method requires `T: TypeUuidProvider + ScriptTrait + Default`.

Sources: [fyrox-impl/src/script/constructor.rs:56-121](), [fyrox-impl/src/plugin/mod.rs:144-156](), [fyrox-impl/src/plugin/mod.rs:576-582]()

---

## Script Processor and Update Loop

The `ScriptProcessor` struct manages the per-frame execution of all scripts across all active scenes.

[fyrox-impl/src/engine/mod.rs:590-912]()

### `ScriptProcessor` and `ScriptedScene`

```mermaid
classDiagram
  class ScriptProcessor {
    +wait_list: Vec~ResourceWaitContext~
    +scripted_scenes: Vec~ScriptedScene~
    +handle_scripts(...)
    +register_scripted_scene(scene, resource_manager)
  }

  class ScriptedScene {
    +handle: Handle~Scene~
    +message_sender: ScriptMessageSender
    -message_dispatcher: ScriptMessageDispatcher
  }

  ScriptProcessor --> ScriptedScene
```

**`wait_list`**: The processor waits until all resources are loaded before it starts calling any script methods. This prevents scripts from running on partially loaded scenes.

### Per-Frame Execution Order

**Script update flow per scene per frame**

```mermaid
flowchart TD
  A["Check wait_list: all resources loaded?"] -->|"No"| SKIP["Skip frame"]
  A -->|"Yes"| B["Collect update_queue and start_queue from live nodes"]
  B --> C["Init loop (max 64 iterations)"]
  C --> D["Drain script_message_receiver\n(NodeScriptMessage::InitializeScript)"]
  D --> E["Call on_init for each uninitialized script\nMark initialized = true\nPush to start_queue"]
  E --> F["start_queue empty?"]
  F -->|"No"| G["Call on_start for each\nPush to update_queue"]
  G --> D
  F -->|"Yes"| H["update_queue empty?"]
  H -->|"No"| I["Call on_update for each in update_queue"]
  I --> C
  H -->|"Yes"| J["dispatch_messages:\non_message for all subscribers"]
  J --> K["Destroy queued scripts:\non_deinit for each"]
```

Key implementation details:
- Disabled scenes (where `*scene.enabled == false`) are skipped entirely.
- Scripts with `should_be_deleted == true` or `script.is_none()` are removed before processing.
- Only globally-enabled nodes have their scripts processed.
- `on_init` and `on_start` are interleaved with message pumping so that scripts spawned during `on_init` are initialized in the same frame.
- Destruction is deferred to the end of the frame; `on_deinit` is called there.
- A hard limit of 64 iterations prevents infinite spawn loops, with a warning logged if the limit is hit.

Sources: [fyrox-impl/src/engine/mod.rs:622-912]()

### Scene Destruction Handling

When a scene is removed from `SceneContainer`, the `ScriptProcessor` iterates over all remaining live nodes in the detached scene and calls `on_deinit` on each initialized script.

[fyrox-impl/src/engine/mod.rs:872-911]()

---

## Script Messaging System

Scripts can send typed messages to other scripts. The system consists of three parts: a sender, a dispatcher, and a payload trait.

### Data Flow

**Script messaging data flow**

```mermaid
flowchart LR
  S["Script A\n(ScriptMessageSender.send_to_target / send_global / send_hierarchical)"]
  CH["mpsc::channel"]
  DISP["ScriptMessageDispatcher\n(dispatch_messages)"]
  REC["Script B\n(on_message)"]

  S -->|"ScriptMessage"| CH
  CH -->|"message_receiver"| DISP
  DISP -->|"routes by MessageTypeId\nand ScriptMessageKind"| REC
```

### `ScriptMessageSender`

[fyrox-impl/src/script/mod.rs:141-198]()

| Method | Kind |
|---|---|
| `send_to_target(target, payload)` | `ScriptMessageKind::Targeted` |
| `send_global(payload)` | `ScriptMessageKind::Global` |
| `send_hierarchical(root, routing, payload)` | `ScriptMessageKind::Hierarchical` |

### `ScriptMessageKind` and `RoutingStrategy`

| Kind | Behavior |
|---|---|
| `Targeted(Handle<Node>)` | Delivered only to that specific node if subscribed |
| `Hierarchical { root, routing: Up }` | Walks from `root` upward through parents |
| `Hierarchical { root, routing: Down }` | Traverses the full subtree rooted at `root` |
| `Global` | Delivered to all subscribed nodes in the scene |

[fyrox-impl/src/script/mod.rs:99-137]()

### `ScriptMessageDispatcher`

[fyrox-impl/src/engine/mod.rs:355-579]()

| Method | Purpose |
|---|---|
| `subscribe_to::<T>(receiver)` | Subscribe a node to static-typed messages |
| `subscribe_dynamic_to(receiver, DynamicTypeId)` | Subscribe to dynamically-typed messages |
| `unsubscribe_from::<T>(receiver)` | Unsubscribe from a specific type |
| `unsubscribe(receiver)` | Remove all subscriptions for a node |

Internally, the dispatcher maintains a `FxHashMap<MessageTypeId, FxHashSet<Handle<Node>>>`. `MessageTypeId` is either `Static(TypeId)` or `Dynamic(DynamicTypeId)`.

Subscriptions are managed inside `on_init` or `on_start` via the `message_dispatcher` field of `ScriptContext`.

### `ScriptMessagePayload`

[fyrox-impl/src/script/mod.rs:74-97]()

Any type used as a message payload must implement `ScriptMessagePayload`. The derive macro `#[derive(ScriptMessagePayload)]` is available. Optionally, `get_dynamic_type_id()` can return `Some(DynamicTypeId)` to override static `TypeId`-based dispatch with a user-defined integer identifier — useful for scripting language interop scenarios.

---

## Serialization and Deserialization

Scripts are serialized as part of the scene file. The scene serializer writes each script's UUID alongside its data. On load, `ScriptConstructorContainer::try_create` is called with the UUID to instantiate a default instance, then `Visit` is used to populate its fields.

**A script type must have a fixed, non-random UUID.** UUIDs generated at runtime (e.g. `Uuid::new_v4()`) will break save compatibility. The standard pattern uses the `uuid!()` macro or the `#[type_uuid(id = "...")]` attribute.

```mermaid
sequenceDiagram
  participant File as "Scene File"
  participant Visitor as "Visitor (Visit)"
  participant SCC as "ScriptConstructorContainer"
  participant Script as "Script instance"

  File->>Visitor: "Read UUID"
  Visitor->>SCC: "try_create(&uuid)"
  SCC->>Script: "FnMut() -> Script (default instance)"
  Visitor->>Script: "visit fields"
```

Sources: [fyrox-impl/src/script/constructor.rs:110-115](), [fyrox-impl/src/script/mod.rs:215-250]()

---

## Async Tasks in Scripts

`TaskPoolHandler::spawn_script_task` offloads work to a background thread. When the future completes, the provided closure runs synchronously at the start of the next frame with full `ScriptContext` access.

[fyrox-impl/src/engine/task.rs:214-246]()

```mermaid
sequenceDiagram
  participant Script as "ScriptTrait::on_start"
  participant TPool as "TaskPoolHandler"
  participant BG as "Background thread"
  participant Closure as "on_complete closure"
  participant Ctx as "ScriptContext"

  Script->>TPool: "spawn_script_task(future, on_complete)"
  TPool->>BG: "Execute future asynchronously"
  Note over Script,Ctx: "Game loop continues normally"
  BG-->>TPool: "Result ready"
  TPool->>Closure: "on_complete(result, &mut script, &mut ctx)"
  Closure->>Ctx: "Modify scene state"
```

The task handler stores `(scene_handle, node_handle, script_index)` alongside the closure so the engine can locate the right script instance when the task completes.

Sources: [fyrox-impl/src/engine/task.rs:54-59](), [fyrox-impl/src/engine/task.rs:214-246]()

---

## Error Handling

All `ScriptTrait` lifecycle methods return `GameResult = Result<(), GameError>`. Errors are collected in an `ErrorQueue` and processed at the end of each frame. For each error, the engine calls `Plugin::on_game_error` on every registered plugin. If no plugin returns `true` (handled), the engine logs the error.

[fyrox-impl/src/plugin/error.rs:49-66](), [fyrox-impl/src/plugin/mod.rs:700-706]()

`GameError` variants that scripts can produce via the `?` operator:

| Variant | Source type |
|---|---|
| `GraphError` | `GraphError` |
| `PoolError` | `PoolError` |
| `UserError` | `Box<dyn Error + Send>` |
| `VisitError` | `VisitError` |
| `ResourceLoadError` | `LoadError` |
| `DynTypeError` | `DynTypeError` |
| `StringError` | `String` |
| `FrameworkError` | `FrameworkError` |

---

## Built-in Scripts

The `fyrox-scripts` crate provides ready-made scripts. Currently it contains `FlyingCameraController`, a spectator-style camera that responds to keyboard and mouse events.

Registration of all built-in scripts:

```rust
// In Plugin::register:
fyrox_scripts::register(&context.serialization_context.script_constructors);
```

[fyrox-scripts/src/lib.rs:50-52](), [fyrox-scripts/src/camera.rs:207-299]()

---

## Relationship to the Plugin System

```mermaid
flowchart LR
  Plugin["Plugin\n(trait)"] -->|"register() adds scripts to"| SCC["ScriptConstructorContainer\n(in SerializationContext)"]
  Plugin -->|"init() loads scenes containing"| Nodes["Node (with scripts)"]
  ScriptProcessor["ScriptProcessor\n(in Engine)"] -->|"calls lifecycle methods on"| Scripts["ScriptTrait impls"]
  Scripts -->|"access game state via"| PRef["PluginsRefMut\n(ctx.plugins.get::<MyPlugin>())"]
  PRef -->|"downcasts to"| Plugin
```

Scripts access plugin-global state through `ctx.plugins.get::<T>()` / `ctx.plugins.get_mut::<T>()`. This is the recommended pattern for sharing data that outlives individual nodes.

Sources: [fyrox-impl/src/script/mod.rs:291-327](), [fyrox-impl/src/plugin/mod.rs:574-582]()

---

# Page: Reflection System

# Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-animation/src/machine/transition.rs
- fyrox-core-derive/src/lib.rs
- fyrox-core-derive/src/reflect.rs
- fyrox-core-derive/src/reflect/args.rs
- fyrox-core-derive/tests/it/reflect.rs
- fyrox-core/src/pool/handle.rs
- fyrox-core/src/reflect.rs
- fyrox-core/src/reflect/std_impls.rs
- fyrox-core/src/variable.rs
- fyrox-impl/src/scene/ragdoll.rs

</details>



The Fyrox Engine Reflection System provides runtime type inspection and property manipulation capabilities. This system enables examining and modifying object structures at runtime, which forms the foundation for features such as the property editor, serialization/deserialization, property inheritance, and script integration. For information about property inheritance specifically, see page 7.5.

## Core Concepts

The reflection system allows code to:
- Inspect types and their properties at runtime
- Access and modify object fields through a common interface
- Navigate object hierarchies using path expressions
- Handle different collection types uniformly
- Support property inheritance between objects
- Provide metadata for UI generation

**Trait hierarchy and key data structures:**

```mermaid
classDiagram
    class Reflect {
        +source_path() str
        +try_clone_box() Option~Box~dyn Reflect~~
        +derived_types() List~TypeId~
        +type_name() str
        +doc() str
        +assembly_name() str
        +fields_ref(func)
        +fields_mut(func)
        +into_any() Box~dyn Any~
        +as_any(func)
        +as_any_mut(func)
        +set(value) Result
        +set_field(field, value, func)
        +field(name, func)
        +field_mut(name, func)
        +as_array(func)
        +as_list(func)
        +as_hash_map(func)
        +as_inheritable_variable(func)
        +as_handle(func)
    }

    class ReflectBase {
        +as_any_raw() dyn Any
        +as_any_raw_mut() dyn Any
    }

    class FieldRef {
        +metadata: FieldMetadata
        +value: dyn FieldValue
        +cast_value~T~() Result
    }

    class FieldMut {
        +metadata: FieldMetadata
        +value: dyn FieldValue
    }

    class FieldMetadata {
        +name: str
        +display_name: str
        +tag: str
        +doc: str
        +read_only: bool
        +immutable_collection: bool
        +min_value: Option~f64~
        +max_value: Option~f64~
        +step: Option~f64~
        +precision: Option~usize~
    }

    class ReflectArray {
        +reflect_index(index) Option~dyn Reflect~
        +reflect_index_mut(index) Option~dyn Reflect~
        +reflect_len() usize
    }

    class ReflectList {
        +reflect_push(value) Result
        +reflect_pop() Option~Box~dyn Reflect~~
        +reflect_remove(index) Option~Box~dyn Reflect~~
        +reflect_insert(index, value) Result
    }

    class ReflectHashMap {
        +reflect_insert(key, value) Option~Box~dyn Reflect~~
        +reflect_len() usize
        +reflect_get(key, func)
        +reflect_get_mut(key, func)
        +reflect_remove(key, func)
    }

    class ReflectInheritableVariable {
        +try_inherit(parent, ignored_types) Result
        +reset_modified_flag()
        +flags() VariableFlags
        +is_modified() bool
        +mark_modified()
        +inner_value_ref() dyn Reflect
        +inner_value_mut() dyn Reflect
    }

    class ReflectHandle {
        +reflect_inner_type_id() TypeId
        +reflect_is_some() bool
        +reflect_index() u32
        +reflect_generation() u32
        +reflect_as_erased() ErasedHandle
    }

    class ResolvePath {
        +resolve_path(path, func)
        +resolve_path_mut(path, func)
        +get_resolve_path~T~(path, func)
        +get_resolve_path_mut~T~(path, func)
    }

    Reflect --|> ReflectBase
    ReflectArray --|> Reflect
    ReflectList --|> ReflectArray
    ReflectHashMap --|> Reflect
    ReflectInheritableVariable --|> Reflect
    ReflectHandle --|> Reflect
    Reflect --|> ResolvePath
    Reflect --> FieldRef : "fields_ref"
    Reflect --> FieldMut : "fields_mut"
    FieldRef --> FieldMetadata : "references"
    FieldMut --> FieldMetadata : "references"
```

Sources: [fyrox-core/src/reflect.rs:26-41](), [fyrox-core/src/reflect.rs:42-75](), [fyrox-core/src/reflect.rs:108-141](), [fyrox-core/src/reflect.rs:229-443]()

## The Reflect Trait

The `Reflect` trait is the core of the reflection system, defined in `fyrox-core/src/reflect.rs`. It provides methods for examining and manipulating types at runtime.

```mermaid
graph TD
    A["Reflect Trait"] --> B["Type Information"]
    A --> C["Field Access"]
    A --> D["Type Conversion"]
    A --> E["Property Manipulation"]
    A --> F["Path Resolution"]
    A --> G["Specialized Reflection"]
    
    B --> B1["type_name()"]
    B --> B2["doc()"]
    B --> B3["assembly_name()"]
    
    C --> C1["fields_ref()"]
    C --> C2["fields_mut()"]
    C --> C3["field()"]
    C --> C4["field_mut()"]
    
    D --> D1["into_any()"]
    D --> D2["as_any()"]
    D --> D3["as_any_mut()"]
    
    E --> E1["set()"]
    E --> E2["set_field()"]
    
    F --> F1["resolve_path()"]
    F --> F2["resolve_path_mut()"]
    
    G --> G1["as_array()/as_array_mut()"]
    G --> G2["as_list()/as_list_mut()"]
    G --> G3["as_hash_map()/as_hash_map_mut()"]
    G --> G4["as_inheritable_variable()/as_inheritable_variable_mut()"]
    G --> G5["as_handle()/as_handle_mut()"]
```

Sources: [fyrox-core/src/reflect.rs:232-384]()

Key methods:

- **Type Information**
  - `type_name()` - Returns the name of the type
  - `doc()` - Returns documentation for the type
  - `assembly_name()` - Returns the parent assembly name

- **Field Access**
  - `fields_ref()` - Provides access to all fields via an array of `FieldRef`
  - `fields_mut()` - Provides mutable access to all fields via an array of `FieldMut`
  - `field()` - Accesses a specific field by name
  - `field_mut()` - Accesses a specific field mutably by name

- **Type Conversion**
  - `into_any()` - Converts to `Box<dyn Any>`
  - `as_any()` - Provides access as `&dyn Any`
  - `as_any_mut()` - Provides mutable access as `&mut dyn Any`

- **Property Manipulation**
  - `set()` - Sets the entire value
  - `set_field()` - Sets a specific field's value

- **Specialized Reflection**
  - Collection access: `as_array()`, `as_list()`, `as_hash_map()`
  - Property inheritance: `as_inheritable_variable()`
  - Handle reflection: `as_handle()`

Sources: [fyrox-core/src/reflect.rs:232-384]()

## Field Access and Metadata

Fields are accessed through the `FieldRef` and `FieldMut` structs, which provide access to both field metadata and values.

### FieldMetadata

`FieldMetadata` contains comprehensive information about a field:

| Field | Type | Purpose |
|---|---|---|
| `name` | `&str` | Identifier used in code (e.g. `"speed"`) |
| `display_name` | `&str` | Human-readable name in Title Case |
| `tag` | `&str` | Arbitrary string for grouping or filtering |
| `doc` | `&str` | Extracted Rust doc-comment content |
| `read_only` | `bool` | Instructs UIs not to edit; does not enforce |
| `immutable_collection` | `bool` | Collection items editable, but size fixed |
| `min_value` | `Option<f64>` | Lower bound for numeric fields |
| `max_value` | `Option<f64>` | Upper bound for numeric fields |
| `step` | `Option<f64>` | Increment/decrement step for numeric fields |
| `precision` | `Option<usize>` | Decimal places for numeric fields |

Sources: [fyrox-core/src/reflect.rs:108-141]()

### FieldRef and FieldMut

These structs pair field metadata with a reference to the actual value:

- `FieldRef<'a, 'b>` — immutable access; `value: &'a dyn FieldValue`
- `FieldMut<'a, 'b>` — mutable access; `value: &'a mut dyn FieldValue`

Both dereference to `FieldMetadata`, so metadata fields (e.g. `field_ref.name`, `field_ref.read_only`) are accessible directly. `FieldRef` additionally exposes `cast_value::<T>()` which downcasts through `FieldValue::field_value_as_any_ref`.

The `FieldValue` trait is implemented for any `T: Reflect`, providing `field_value_as_reflect()` and `field_value_as_any_ref()` bridging methods.

Sources: [fyrox-core/src/reflect.rs:42-75](), [fyrox-core/src/reflect.rs:143-227]()

## Path Resolution

The `ResolvePath` trait enables accessing nested properties using a dot notation:

```mermaid
graph TD
    A["ResolvePath"] --> B["resolve_path()"]
    A --> C["resolve_path_mut()"]
    A --> D["get_resolve_path()"]
    A --> E["get_resolve_path_mut()"]
    
    B --> F["Component Parsing"]
    C --> F
    
    F --> G["Field Component"]
    F --> H["Index Component"]
    
    G --> I["Access field by name"]
    H --> J["Access array by index"]
    H --> K["Access hash map by key"]
```

Sources: [fyrox-core/src/reflect.rs:472-568](), [fyrox-core/src/reflect.rs:676-785](), [fyrox-core/src/reflect.rs:787-827]()

Path resolution supports:
- Field access: `position.x`
- Array indexing: `children[0]`
- HashMap lookups: `properties["name"]`
- Combined paths: `transform.position.x` or `nodes[5].children[0].name`

Example:
```rust
object.get_resolve_path::<f32>("transform.position.x", &mut |result| {
    match result {
        Ok(x_value) => println!("X = {}", x_value),
        Err(err) => println!("Error: {}", err),
    }
});
```

Sources: [fyrox-core/src/reflect.rs:516-567](), [fyrox-core/src/reflect.rs:787-827]()

## Specialized Reflection Traits

### ReflectArray and ReflectList

These traits provide reflection capabilities for array-like and list-like types:

```mermaid
classDiagram
    class ReflectArray {
        +reflect_index(index) Option~&dyn Reflect~
        +reflect_index_mut(index) Option~&mut dyn Reflect~
        +reflect_len() usize
    }
    
    class ReflectList {
        +reflect_push(value) Result
        +reflect_pop() Option~Box~dyn Reflect~~
        +reflect_remove(index) Option~Box~dyn Reflect~~
        +reflect_insert(index, value) Result
    }
    
    ReflectArray <|-- ReflectList
```

Sources: [fyrox-core/src/reflect.rs:457-473]()

### ReflectHashMap

Provides reflection capabilities for map-like types. Implemented for `HashMap<K, V, S>` where `K: Reflect + Eq + Hash + Clone`.

| Method | Description |
|---|---|
| `reflect_insert(key, value)` | Insert a key/value pair |
| `reflect_len()` | Number of entries |
| `reflect_get(key, func)` | Read value by key |
| `reflect_get_mut(key, func)` | Mutate value by key |
| `reflect_get_nth_value_ref(index)` | Read value by insertion index |
| `reflect_get_at(index)` | Read key+value by insertion index |
| `reflect_remove(key, func)` | Remove entry by key |

Path resolution uses string-keyed lookups optimised to avoid allocation (see `try_fetch_by_str_path_ref` in [fyrox-core/src/reflect.rs:702-715]()).

Sources: [fyrox-core/src/reflect.rs:475-493](), [fyrox-core/src/reflect/std_impls.rs:172-272]()

### ReflectHandle

`ReflectHandle` exposes the internals of a `Handle<T>` (pool generational index) through the reflection API. It is implemented for `Handle<T: Reflect>` in [fyrox-core/src/pool/handle.rs:53-85]().

| Method | Description |
|---|---|
| `reflect_inner_type_id()` | `TypeId` of the pointed-to type `T` |
| `reflect_inner_type_name()` | Type name string of `T` |
| `reflect_is_some()` | Whether the handle is non-null |
| `reflect_index()` / `reflect_set_index()` | Pool slot index |
| `reflect_generation()` / `reflect_set_generation()` | Generation counter |
| `reflect_as_erased()` | Convert to type-erased `ErasedHandle` |

A `Reflect` type that contains a handle field can be accessed with `as_handle()` / `as_handle_mut()`.

Sources: [fyrox-core/src/reflect.rs:445-454](), [fyrox-core/src/pool/handle.rs:53-215]()

### ReflectInheritableVariable

`ReflectInheritableVariable` supports property inheritance for scene graphs and hierarchical objects. It is implemented by `InheritableVariable<T>` (see page 7.5 for full coverage).

Key methods used by the inheritance engine:

| Method | Purpose |
|---|---|
| `try_inherit(parent, ignored_types)` | Copy parent value into self if not modified |
| `is_modified()` | Whether the value was changed since last inheritance |
| `reset_modified_flag()` | Clear the modified flag |
| `mark_modified()` | Force the modified flag |
| `inner_value_ref()` / `inner_value_mut()` | Access the wrapped value without marking modified |
| `flags()` / `set_flags()` | Direct access to `VariableFlags` bitfield |

Sources: [fyrox-core/src/reflect.rs:495-529](), [fyrox-core/src/variable.rs:547-638]()

## Implementing Reflection

### Using the derive macro

The `#[derive(Reflect)]` proc-macro, defined in `fyrox-core-derive`, automatically implements `Reflect` for structs and enums. It additionally emits associated constants for each visible field name (e.g. `Struct::FIELD`, `Enum::VARIANT_FIELD`).

**Code generation flow:**

```mermaid
graph LR
    A["#[derive(Reflect)]"] -->|"parsed by darling"| B["TypeArgs / FieldArgs"]
    B --> C["impl_reflect()"]
    B --> D["impl_prop_constants()"]
    C --> E["Reflect impl block"]
    D --> F["Associated field-name constants"]
    E --> G["fields_ref / fields_mut"]
    E --> H["set_field (optional setter)"]
    E --> I["type_name / doc / assembly_name"]
```

The `impl_reflect` function in [fyrox-core-derive/src/reflect.rs:34-43]() dispatches to either `impl_reflect_struct` or `impl_reflect_enum`.

For each non-hidden field the macro emits a `static METADATA: FieldMetadata` and a `FieldRef` / `FieldMut` wrapping the field reference, as shown in [fyrox-core-derive/src/reflect.rs:72-148]().

Sources: [fyrox-core-derive/src/lib.rs:141-155](), [fyrox-core-derive/src/reflect.rs:34-302](), [fyrox-core-derive/src/reflect/args.rs:31-65]()

### Attribute Options

The `#[reflect(...)]` attribute customises what the macro emits.

**Type-level attributes** (`TypeArgs`):

| Attribute | Effect |
|---|---|
| `#[reflect(hide_all)]` | Emit empty `fields_ref`/`fields_mut`; hide all fields |
| `#[reflect(bounds = "T: Reflect + Clone")]` | Add custom `where` clauses to the impl |
| `#[reflect(non_cloneable)]` | Emit `try_clone_box` returning `None` |
| `#[reflect(derived_type = "SomeBase")]` | Populate `derived_types()` with the given type's `TypeId` |

**Field-level attributes** (`FieldArgs`):

| Attribute | Effect |
|---|---|
| `#[reflect(hidden)]` | Exclude field from `fields_ref`/`fields_mut` and constants |
| `#[reflect(read_only)]` | Set `FieldMetadata::read_only = true` |
| `#[reflect(display_name = "Label")]` | Override `FieldMetadata::display_name` |
| `#[reflect(tag = "group")]` | Set `FieldMetadata::tag` |
| `#[reflect(min_value = 0.0)]` | Set `FieldMetadata::min_value` |
| `#[reflect(max_value = 1.0)]` | Set `FieldMetadata::max_value` |
| `#[reflect(step = 0.1)]` | Set `FieldMetadata::step` |
| `#[reflect(precision = 3)]` | Set `FieldMetadata::precision` |
| `#[reflect(immutable_collection)]` | Set `FieldMetadata::immutable_collection = true` |
| `#[reflect(deref)]` | Delegate access using `Deref`/`DerefMut` (useful for newtype wrappers) |
| `#[reflect(field = "expr")]` + `field_mut` | Custom field accessor expressions |
| `#[reflect(setter = "method_name")]` | Override `set_field` to call the named method |
| `#[reflect(name = "override")]` | Override the property key string |

Doc comments (`///`) on fields are automatically captured into `FieldMetadata::doc`.

Sources: [fyrox-core-derive/src/reflect/args.rs:131-248](), [fyrox-core/src/reflect.rs:248-294]()

## InheritableVariable and Property Inheritance

The `InheritableVariable<T>` wrapper tracks modifications to values, enabling property inheritance in hierarchical structures:

```mermaid
classDiagram
    class InheritableVariable~T~ {
        -value: T
        -flags: Cell~VariableFlags~
        +is_modified() bool
        +mark_modified()
        +set_value_and_mark_modified(value) T
        +set_value_silent(value) T
        +get_value_ref() &T
        +get_value_mut_and_mark_modified() &mut T
        +get_value_mut_silent() &mut T
        +try_sync_model(setter) bool
    }
    
    class VariableFlags {
        <<enumeration>>
        NONE
        MODIFIED
        NEED_SYNC
    }
    
    InheritableVariable~T~ --> VariableFlags: uses
```

Sources: [fyrox-core/src/variable.rs:37-70](), [fyrox-core/src/variable.rs:102-302]()

Key features:
- **Modification Tracking**: Keeps track of whether a value has been modified
- **Automatic Marking**: When accessed mutably, automatically marks as modified
- **Silent Access**: Special methods for non-marking mutable access
- **Property Inheritance**: Non-modified properties inherit from parent objects
- **Model Synchronization**: Can sync values with a data model when needed

Sources: [fyrox-core/src/variable.rs:102-302](), [fyrox-core/src/variable.rs:510-602]()

### Inheritance Mechanism

The `try_inherit_properties` function recursively inherits properties from a parent:

```mermaid
graph TD
    A["try_inherit_properties(child, parent)"] --> B{"Types match?"}
    B -->|"No"| C["Return error"]
    B -->|"Yes"| D{"Is InheritableVariable?"}
    
    D -->|"Yes"| E{"Is modified?"}
    D -->|"No"| F{"Is collection?"}
    
    E -->|"Yes"| G["Skip inheritance"]
    E -->|"No"| H["Inherit value"]
    
    F -->|"Yes"| I{"Same size?"}
    F -->|"No"| J["Process fields recursively"]
    
    I -->|"Yes"| K["Process items recursively"]
    I -->|"No"| L["Skip collection inheritance"]
    
    K --> M["Recurse for each item"]
    J --> N["Recurse for each field"]
```

Sources: [fyrox-core/src/variable.rs:637-732]()

This inheritance system is particularly important for:
- Scene hierarchies: Child nodes inherit properties from their parents
- Resource instances: Object instances inherit from their templates
- UI widgets: Child widgets inherit styles from their containers

Sources: [fyrox-core/src/variable.rs:84-97](), [fyrox-ui/src/node/mod.rs:249-273]()

## Using the Reflection System

### Field Enumeration

Enumerating all fields of an object:

```rust
object.fields_ref(&mut |fields| {
    for field in fields {
        println!("Field: {} = {:?}", field.metadata.name, field.value);
    }
});
```

Sources: [fyrox-core/src/reflect.rs:266-268]()

### Type-Safe Field Access

Accessing fields with type safety:

```rust
object.get_field::<f32>("position", &mut |field| {
    if let Some(value) = field {
        println!("Position: {}", value);
    }
});
```

Sources: [fyrox-core/src/reflect.rs:605-625]()

### Path Resolution

Resolving a path to a field:

```rust
object.get_resolve_path::<Vector3>("transform.position", &mut |result| {
    match result {
        Ok(position) => println!("Position: {:?}", position),
        Err(err) => println!("Error: {:?}", err),
    }
});
```

Sources: [fyrox-core/src/reflect.rs:529-553]()

### Recursive Enumeration

For complex object hierarchies, the system provides recursive enumeration:

```rust
object.enumerate_fields_recursively(&mut |path, field_info, value| {
    println!("Path: {}, Value: {:?}", path, value);
}, &[]);
```

Sources: [fyrox-core/src/reflect.rs:1018-1023]()

## Integration with Engine Systems

The reflection system underpins several major engine subsystems.

**Integration map:**

```mermaid
graph TD
    reflect["fyrox-core/src/reflect.rs\n(Reflect trait)"]
    variable["fyrox-core/src/variable.rs\n(InheritableVariable)"]
    derive["fyrox-core-derive\n(#[derive(Reflect)])"]

    reflect --> inspector["Editor Inspector\n(PropertyEditorDefinition)"]
    reflect --> inheritance["Property Inheritance\n(try_inherit_properties)"]
    reflect --> scripts["Script System\n(Script trait)"]
    reflect --> serialization["Serialization\n(Visit + Reflect)"]

    variable --> inheritance
    derive --> reflect

    inspector --> ui["fyrox-ui Inspector widget"]
    inheritance --> scene["Scene Graph\n(Model prefab instances)"]
    scripts --> plugin["Plugin/Script lifecycle"]
```

Sources: [fyrox-core/src/reflect.rs:21-39](), [fyrox-core/src/variable.rs:673-768]()

## Common Use Cases

### Editor Integration

The reflection system powers the property editor, automatically generating appropriate UI controls based on property metadata:
- Read-only fields are displayed but not editable
- Numeric fields use specified min/max/step values
- Custom display names and descriptions improve usability

Sources: [fyrox-core-derive/src/reflect.rs:72-151]()

### Scene Graph and Resources

Property inheritance is essential for scene graphs and resource systems:
- Template instances inherit properties from their source
- Modifications are tracked to maintain proper inheritance
- Resource-based workflows rely on this for efficient asset reuse

See page 7.5 for a detailed treatment of `InheritableVariable` and `try_inherit_properties`.

Sources: [fyrox-core/src/variable.rs:673-768](), [fyrox-impl/src/scene/ragdoll.rs:52-110]()

### Scripting and Extensions

The reflection system allows scripts and extensions to examine and modify objects at runtime:
- Scripts can enumerate available properties
- Type safety is maintained through the reflection API
- Complex object hierarchies can be traversed with path resolution

Sources: [fyrox-impl/src/script/mod.rs:576-653]()

## Conclusion

The Reflection System is a fundamental component of Fyrox Engine, enabling runtime type inspection and property manipulation. It powers critical features like the editor, serialization system, property inheritance, and script integration, making it one of the core building blocks of the engine architecture.

Sources: [fyrox-core/src/reflect.rs:21-39]()

---

# Page: Property Inheritance

# Property Inheritance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/scene/commands/effect.rs
- fyrox-animation/src/machine/transition.rs
- fyrox-core-derive/src/lib.rs
- fyrox-core-derive/src/reflect.rs
- fyrox-core-derive/src/reflect/args.rs
- fyrox-core-derive/tests/it/reflect.rs
- fyrox-core/src/pool/handle.rs
- fyrox-core/src/reflect.rs
- fyrox-core/src/reflect/std_impls.rs
- fyrox-core/src/variable.rs
- fyrox-impl/src/scene/ragdoll.rs

</details>



This page describes the property inheritance system in Fyrox: how `InheritableVariable<T>` tracks modification state, how values are propagated from parent prefab instances to child instances, and the recursive inheritance algorithm. This system is the runtime mechanism that enables the prefab property override behavior visible in the editor.

For information about how the reflection API that powers this system works (field traversal, path resolution, trait dispatch), see [Reflection System](#7.4). For how the editor displays `InheritableVariable` fields and lets users reset overrides, see [Inspector UI](#4.3).

---

## Overview

Fyrox's prefab (Model) instantiation system needs to handle a common case: a scene node is instantiated from a model file, and some of its properties are later overridden by the level designer. When the source model is re-imported, only the non-overridden properties should update. The property inheritance system solves this at the data level.

Every modifiable property that participates in this system is wrapped in `InheritableVariable<T>`. The wrapper records whether the value was explicitly set by the user (`MODIFIED`) or should be treated as inheritable from the parent. At scene load time, the engine calls the recursive inheritance algorithm to copy unmodified property values from parent instances down to child instances.

**Property inheritance data flow:**

```mermaid
flowchart TD
    A["Model / Prefab (parent)"]
    B["Scene Instance (child)"]
    C["try_inherit_properties"]
    D["InheritableVariable::try_inherit"]
    E["Copy value from parent"]
    F["Leave child value unchanged"]

    A --> C
    B --> C
    C --> D
    D -->|"!is_modified()"| E
    D -->|"is_modified()"| F
```

Sources: [fyrox-core/src/variable.rs:104-125](), [fyrox-core/src/variable.rs:640-768]()

---

## `InheritableVariable<T>`

Defined in [fyrox-core/src/variable.rs:122-125](), `InheritableVariable<T>` is a generic wrapper struct with two fields:

| Field | Type | Description |
|---|---|---|
| `value` | `T` | The wrapped value |
| `flags` | `Cell<VariableFlags>` | Bit flags tracking modification state |

`Cell` is used to allow flag mutation through a shared reference (e.g., to mark modified on `Deref` access without requiring `&mut self`).

### Construction

| Constructor | Initial Flags | Use Case |
|---|---|---|
| `new_modified(value)` | `MODIFIED` | Standard runtime creation; value is treated as an explicit override |
| `new_non_modified(value)` | `NONE` | Prefab baseline; value can be overwritten by inheritance |
| `new_with_flags(value, flags)` | Custom | Serialization/restoration |

Sources: [fyrox-core/src/variable.rs:197-225]()

### `VariableFlags`

`VariableFlags` is a `bitflags`-generated type wrapping a `u8`.

| Flag | Value | Meaning |
|---|---|---|
| `NONE` | `0` | No flags; value is inheritable |
| `MODIFIED` | `0b0000_0001` | Value was explicitly changed; blocks inheritance |
| `NEED_SYNC` | `0b0000_0010` | Runtime-only; signals that a data model must be synced. Never serialized. |

Sources: [fyrox-core/src/variable.rs:37-52]()

### Deref Behavior and Modification Tracking

`Deref` gives read-only access to the inner value without changing flags. `DerefMut` **automatically sets `MODIFIED | NEED_SYNC`** before returning the mutable reference. This means any code using `*my_var = value` or taking `&mut *my_var` will implicitly mark the variable as modified.

```
Deref  -> &T           (no flag change)
DerefMut -> &mut T     (sets MODIFIED | NEED_SYNC)
```

Several explicit accessor methods exist that bypass the automatic marking:

| Method | Marks Modified? | Description |
|---|---|---|
| `get_value_ref()` | No | Read access |
| `get_value_mut_and_mark_modified()` | Yes | Explicit mutable access |
| `get_value_mut_silent()` | No | Mutable access without side effects |
| `set_value_and_mark_modified(v)` | Yes | Replace and mark |
| `set_value_silent(v)` | No | Replace without marking |

Sources: [fyrox-core/src/variable.rs:307-322](), [fyrox-core/src/variable.rs:228-278]()

---

## `ReflectInheritableVariable` Trait

`ReflectInheritableVariable` is a subtrait of `Reflect` that allows the inheritance algorithm to operate on `InheritableVariable<T>` in a type-erased way.

Defined in [fyrox-core/src/reflect.rs:495-529]():

| Method | Description |
|---|---|
| `try_inherit(&mut self, parent, ignored_types)` | Copies parent value into self if not modified |
| `reset_modified_flag(&mut self)` | Clears the `MODIFIED` flag |
| `flags() -> VariableFlags` | Returns current flags |
| `set_flags(flags)` | Sets flags directly |
| `is_modified() -> bool` | Returns whether the value is overridden |
| `value_equals(other) -> bool` | Compares the inner value (ignoring flags) |
| `clone_value_box() -> Box<dyn Reflect>` | Clones the inner value as a trait object |
| `mark_modified()` | Sets `MODIFIED | NEED_SYNC` |
| `inner_value_mut() -> &mut dyn Reflect` | Mutable access without marking modified |
| `inner_value_ref() -> &dyn Reflect` | Read access to inner value |

`InheritableVariable<T>` implements `ReflectInheritableVariable` when `T: Reflect + Clone + PartialEq + Debug` [fyrox-core/src/variable.rs:547-638]().

The `Reflect` impl on `InheritableVariable<T>` is transparent: `fields_ref`, `fields_mut`, `field`, `field_mut` etc. all delegate to the inner `T` value, not to the wrapper itself. The wrapper is detectable via `as_inheritable_variable` / `as_inheritable_variable_mut`, which return `Some(self)` [fyrox-core/src/variable.rs:530-544]().

**Type and trait relationships:**

```mermaid
classDiagram
    class "Reflect" {
        +fields_ref()
        +fields_mut()
        +as_inheritable_variable()
        +as_inheritable_variable_mut()
    }
    class "ReflectInheritableVariable" {
        +try_inherit()
        +is_modified()
        +flags()
        +mark_modified()
        +reset_modified_flag()
        +inner_value_ref()
        +inner_value_mut()
        +clone_value_box()
    }
    class "InheritableVariable_T_" {
        -value: T
        -flags: Cell~VariableFlags~
        +new_modified()
        +new_non_modified()
        +set_value_and_mark_modified()
        +get_value_mut_silent()
    }
    class "VariableFlags" {
        NONE
        MODIFIED
        NEED_SYNC
    }

    "Reflect" <|-- "ReflectInheritableVariable"
    "InheritableVariable_T_" ..|> "Reflect"
    "InheritableVariable_T_" ..|> "ReflectInheritableVariable"
    "InheritableVariable_T_" --> "VariableFlags"
```

Sources: [fyrox-core/src/reflect.rs:495-529](), [fyrox-core/src/variable.rs:400-638]()

---

## `try_inherit`: Single-Variable Inheritance

`ReflectInheritableVariable::try_inherit` is the core operation for a single variable [fyrox-core/src/variable.rs:551-583]():

1. Downcasts the parent's inner value to `T`.
2. If the downcast fails, returns `Err(InheritError::TypesMismatch)`.
3. If the child variable **is modified**, returns `Ok(None)` (no change).
4. If the child variable **is not modified**:
   - Clones the parent value.
   - Calls `mark_inheritable_properties_non_modified` on the clone so that any nested `InheritableVariable` fields within the copied value are also treated as non-modified (so they remain eligible for further inheritance).
   - Replaces `self.value` with the processed clone and returns `Ok(Some(old_value))`.

The `ignored_types` parameter is a slice of `TypeId` values that the algorithm skips entirely. This prevents infinite recursion and allows certain types to opt out.

**`try_inherit` decision logic:**

```mermaid
flowchart TD
    A["try_inherit(parent, ignored_types)"]
    B{"Type matches?"}
    C{"is_modified()?"}
    D["Clone parent value"]
    E["mark_inheritable_properties_non_modified on clone"]
    F["Replace self.value with clone"]
    G["Return Ok(Some(old_value))"]
    H["Return Ok(None)"]
    I["Return Err(TypesMismatch)"]

    A --> B
    B -->|"No"| I
    B -->|"Yes"| C
    C -->|"Yes"| H
    C -->|"No"| D
    D --> E
    E --> F
    F --> G
```

Sources: [fyrox-core/src/variable.rs:551-583]()

---

## `try_inherit_properties`: Recursive Inheritance

`try_inherit_properties(child, parent, ignored_types)` in [fyrox-core/src/variable.rs:673-768]() walks two `&dyn Reflect` objects in parallel and propagates inheritance across an entire object graph.

### Algorithm

The function dispatches in priority order:

1. **Ignored types check** — if either `child` or `parent` type ID is in `ignored_types`, return immediately.
2. **Type mismatch check** — if `child.type_id() != parent.type_id()`, return `Err(TypesMismatch)`.
3. **Inheritable variable** — if both sides implement `ReflectInheritableVariable`:
   - Call `child.try_inherit(parent, ignored_types)` for the variable itself.
   - Recurse into `child.inner_value_mut()` vs `parent.inner_value_ref()` to inherit nested properties inside the value.
4. **Array/collection** — if not an inheritable variable but both sides implement `ReflectArray`:
   - Inheritance only proceeds if `child_len == parent_len` (sizes must match).
   - Recurse into each item pair.
5. **Struct fields** — iterate `child.fields_mut()` and `parent.fields_ref()` together and recurse on each field pair.

**Collection inheritance note:** The collection variable itself obeys the standard modified check. If the child collection is not modified, it is replaced wholesale. If it *is* modified (meaning the user intentionally resized or replaced it), the algorithm still recurses into each item to inherit individual element properties.

**Recursive structure:**

```mermaid
flowchart TD
    Start["try_inherit_properties(child, parent, ignored_types)"]
    IgnoreCheck{"type in ignored_types?"}
    TypeCheck{"type_ids match?"}
    InhVar{"as_inheritable_variable?"}
    TryInherit["try_inherit(parent, ignored_types)"]
    RecurseInner["try_inherit_properties(inner_value_mut, inner_value_ref, ...)"]
    ArrayCheck{"as_array?"}
    SizeCheck{"lens equal?"}
    IterItems["for each i: try_inherit_properties(child[i], parent[i], ...)"]
    FieldCheck["fields_mut / fields_ref"]
    IterFields["for each field pair: try_inherit_properties(child_field, parent_field, ...)"]

    Start --> IgnoreCheck
    IgnoreCheck -->|"Yes"| Done["return Ok"]
    IgnoreCheck -->|"No"| TypeCheck
    TypeCheck -->|"No"| Err["return Err(TypesMismatch)"]
    TypeCheck -->|"Yes"| InhVar
    InhVar -->|"Yes"| TryInherit
    TryInherit --> RecurseInner
    RecurseInner --> Done
    InhVar -->|"No"| ArrayCheck
    ArrayCheck -->|"Yes"| SizeCheck
    SizeCheck -->|"No"| Done
    SizeCheck -->|"Yes"| IterItems
    IterItems --> Done
    ArrayCheck -->|"No"| FieldCheck
    FieldCheck --> IterFields
    IterFields --> Done
```

Sources: [fyrox-core/src/variable.rs:673-768]()

---

## Serialization Behavior

`InheritableVariable<T>` implements `Visit` with special logic [fyrox-core/src/variable.rs:325-398]():

**Writing:**
- If `MODIFIED` is **not** set, writes **nothing** to the visitor. The key is absent from the serialized output entirely.
- If `MODIFIED` is set, writes a region containing the value and the flags (minus `NEED_SYNC`, which is runtime-only).
- If `VisitorFlags::SERIALIZE_EVERYTHING` is active on the visitor, behaves as if `MODIFIED` is set. This is used for full-scene exports.

**Reading:**
- If the region is present and contains a `Flags` field, reads both value and flags normally.
- If the region is present but has no `Flags` field (backward compatibility with plain values), reads the inner value directly and sets `MODIFIED`.
- If the region is entirely absent (field was non-modified when saved), leaves the default value and **removes** the `MODIFIED` flag from flags.

This design means non-modified properties cost zero bytes in serialized output and automatically receive inheritance when the scene is loaded.

| Situation | Serialized? | On Load, MODIFIED? |
|---|---|---|
| Modified variable | Yes (value + flags) | Yes |
| Non-modified variable | Nothing written | No (eligible for inheritance) |
| Old data without flags field | Yes (value only) | Yes (backward compat) |
| Region absent entirely | — | No |

Sources: [fyrox-core/src/variable.rs:325-398]()

---

## Helper Utilities

Three utility functions in [fyrox-core/src/variable.rs:770-806]() operate on entire object graphs via reflection:

| Function | Description |
|---|---|
| `do_with_inheritable_variables(root, func, ignored_types)` | Walks all fields recursively, calls `func` on every `ReflectInheritableVariable` found |
| `mark_inheritable_properties_non_modified(object, ignored_types)` | Calls `reset_modified_flag()` on every inheritable variable in the graph |
| `mark_inheritable_properties_modified(object, ignored_types)` | Calls `mark_modified()` on every inheritable variable in the graph |

`mark_inheritable_properties_non_modified` is called internally by `try_inherit` when copying a parent value, ensuring that nested inheritable variables within the copied value are reset and remain eligible for further inheritance from deeper ancestors.

Sources: [fyrox-core/src/variable.rs:770-806](), [fyrox-core/src/variable.rs:561-564]()

---

## Usage in Scene Nodes

Scene node types wrap their user-facing properties in `InheritableVariable<T>` so that they participate in prefab inheritance. The `Ragdoll` node is a representative example [fyrox-impl/src/scene/ragdoll.rs:94-110]():

```
pub character_rigid_body: InheritableVariable<Handle<RigidBody>>
pub is_active:            InheritableVariable<bool>
pub root_limb:            InheritableVariable<Limb>
pub deactivate_colliders: InheritableVariable<bool>
```

Fields that should not inherit (internal state, computed data) are plain types or `#[reflect(hidden)]`. The `Reflect` derive macro for a node struct then makes all `InheritableVariable<T>` fields visible to `try_inherit_properties` when it recurses through `fields_mut`.

**Key runtime consequence:** When you mutate a property through the standard `DerefMut` path (e.g., via `*node.is_active = false`), the `MODIFIED` flag is set automatically. Subsequent calls to `try_inherit_properties` from the scene graph will leave that property alone, preserving the override. When you clear the override in the editor (reset to prefab value), the editor calls `reset_modified_flag()` and then re-runs inheritance.

Sources: [fyrox-impl/src/scene/ragdoll.rs:94-110](), [fyrox-core/src/variable.rs:316-322]()

---

## `InheritError`

Returned when `try_inherit` or `try_inherit_properties` encounters a type mismatch between a child and parent field. Defined as [fyrox-core/src/variable.rs:76-84]():

```
InheritError::TypesMismatch {
    left_type: &'static str,
    right_type: &'static str,
}
```

This can occur if the child and parent are running different versions of a type, or if the scene graph is structurally inconsistent (e.g., prefab instance nodes were rearranged and type-matched fields are now out of order).

Sources: [fyrox-core/src/variable.rs:74-102]()

---

# Page: Project Tools

# Project Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor-standalone/Cargo.toml
- editor/Cargo.toml
- editor/src/export/mod.rs
- editor/src/interaction/terrain.rs
- editor/src/light.rs
- editor/src/plugins/absm/parameter.rs
- editor/src/plugins/inspector/editors/script.rs
- editor/src/plugins/inspector/mod.rs
- editor/src/plugins/ragdoll.rs
- editor/src/plugins/settings.rs
- editor/src/scene/settings/mod.rs
- fyrox-animation/Cargo.toml
- fyrox-core-derive/Cargo.toml
- fyrox-core/Cargo.toml
- fyrox-dylib/Cargo.toml
- fyrox-graph/Cargo.toml
- fyrox-graphics/Cargo.toml
- fyrox-impl/Cargo.toml
- fyrox-math/Cargo.toml
- fyrox-resource/Cargo.toml
- fyrox-scripts/Cargo.toml
- fyrox-sound/Cargo.toml
- fyrox-ui/Cargo.toml
- fyrox-ui/src/utils.rs
- fyrox/Cargo.toml
- project-manager/src/main.rs
- project-manager/src/manager.rs
- project-manager/src/project.rs
- project-manager/src/settings.rs
- project-manager/src/upgrade.rs
- project-manager/src/utils.rs
- template/Cargo.toml
- template/LICENSE
- template/README.md
- template/src/main.rs

</details>



Project Tools in Fyrox Engine are a suite of utilities for creating, managing, and building game projects. These tools streamline the workflow for developers, from project generation to execution. This page covers the core project management utilities and how they interact.

For information about the Fyrox Editor which is used to edit scenes within a project, see [Editor](#2).

## Project Management System Overview

The Fyrox project management system consists of several interconnected tools:

```mermaid
graph TD
    subgraph "Project Tools"
        PM["Project Manager"] -- "uses" --> TG["Template Generator"]
        PM -- "uses" --> BT["Build Tools"]
        TG -- "provides templates" --> PS["Project Structure"]
        BT -- "builds" --> PS
    end
    
    subgraph "Runtime Components"
        Editor["Fyrox Editor"]
        Executor["Game Executor"]
        PS -- "edited by" --> Editor
        PS -- "executed by" --> Executor
    end
    
    User -- "interacts with" --> PM
    User -- "runs" --> Editor
    User -- "runs" --> Executor
```

*Overview of Project Tools*

Sources: [project-manager/src/manager.rs:1-250](), [template/src/main.rs:21-106](), [project-manager/src/manager.rs:69-69]()

## Project Manager

The Project Manager is a graphical application that provides a user interface for creating, importing, editing, running, and managing Fyrox game projects. It serves as the entry point for working with Fyrox projects.

```mermaid
classDiagram
    class ProjectManager {
        +root_grid: Handle<UiNode>
        +projects: Handle<UiNode>
        +settings: Settings
        +mode: Mode
        +create()
        +import()
        +edit()
        +run()
        +delete()
        +upgrade()
        +locate()
    }
    
    class Mode {
        Normal
        CommandExecution
    }
    
    class ProjectWizard {
        +window: Handle<UiNode>
        +name: String
        +style: Style
        +create()
        +cancel()
    }
    
    class UpgradeTool {
        +window: Handle<UiNode>
        +selected_version: Version
        +upgrade()
        +cancel()
    }
    
    class Settings {
        +projects: Vec<Project>
        +open_ide_command: CommandDescriptor
        +load()
        +save()
    }
    
    class Project {
        +manifest_path: PathBuf
        +name: String
        +hot_reload: bool
    }
    
    ProjectManager --> Mode
    ProjectManager --> Settings
    ProjectManager o-- ProjectWizard
    ProjectManager o-- UpgradeTool
    Settings o-- "many" Project
```

*Project Manager Architecture*

Sources: [project-manager/src/manager.rs:77-171](), [project-manager/src/manager.rs:337-786](), [project-manager/src/settings.rs:95-211]()

### Main Features

- **Project Creation**: Creates new projects using the Template Generator
- **Project Import**: Imports existing Fyrox projects
- **Project Editing**: Opens the Fyrox Editor for a selected project
- **Project Execution**: Runs the game without the editor
- **Project Management**: Allows locating, upgrading, or deleting projects
- **Settings Management**: Configures IDE integration and other preferences

### Project Wizard

The Project Wizard is a dialog that guides users through creating a new project. It allows setting:

- Project name
- Project path
- Project style (2D or 3D)
- Version control system (Git, Mercurial, Pijul, Fossil, or none)

Sources: [project-manager/src/project.rs:102-350]()

### Upgrade Tool

The Upgrade Tool allows updating a project's Fyrox engine version. Options include:

- Latest stable version
- Nightly version (from GitHub)
- Specific version by semver
- Local engine version (for development)

Sources: [project-manager/src/upgrade.rs:44-259]()

## Template Generator

The Template Generator is responsible for scaffolding new projects and maintaining existing ones. It can be used both through the Project Manager UI and as a standalone command-line tool.

```mermaid
flowchart TD
    subgraph "Template Generator Commands"
        Init["Init Command"]
        Script["Script Command"]
        Upgrade["Upgrade Command"]
    end
    
    subgraph "Project Structure Creation"
        Workspace["Create Workspace"]
        Game["Create Game Library"]
        GameDylib["Create Game DyLib"]
        Editor["Create Editor"]
        Executor["Create Executor"]
        WasmExecutor["Create WASM Executor"]
        AndroidExecutor["Create Android Executor"]
        Data["Create Data Directory"]
    end
    
    Init --> Workspace
    Workspace --> Game
    Workspace --> GameDylib
    Workspace --> Editor
    Workspace --> Executor
    Workspace --> WasmExecutor
    Workspace --> AndroidExecutor
    Workspace --> Data
    
    Script --> |"Adds script to"| Game
    Upgrade --> |"Updates version in"| Workspace
```

*Template Generator Workflow*

Sources: [template/src/main.rs:33-106](), [template/Cargo.toml:1-18]()

### Commands

1. **Init**: Creates a new project with the specified name and style
   ```
   fyrox-template init --name my_game --style 3d --vcs git
   ```

2. **Script**: Adds a new script to an existing project
   ```
   fyrox-template script --name MyScript
   ```

3. **Upgrade**: Updates a project's engine version
   ```
   fyrox-template upgrade --version latest
   ```

### Project Structure

A template-generated project includes the following components:

| Component | Description |
|-----------|-------------|
| `game` | Core game library containing game logic |
| `game-dylib` | Dynamic library wrapper for hot-reloading |
| `editor` | Editor integration for the game |
| `executor` | Standalone game runner |
| `executor-wasm` | WebAssembly build target |
| `executor-android` | Android build target |
| `data` | Directory for game assets and scenes |

Sources: [template/src/main.rs:79-106](), [template/README.md:1-50]()

## Build Tools

The Build Tools provide functionality for building and running Fyrox projects. They handle different build configurations, hot-reloading, and provide a UI for build progress.

```mermaid
classDiagram
    class BuildProfile {
        +name: String
        +build_commands: Vec<CommandDescriptor>
        +run_command: CommandDescriptor
        +build_and_run_queue()
        +debug()
        +release()
        +debug_hot_reloading()
        +release_hot_reloading()
        +debug_editor()
        +debug_editor_hot_reloading()
    }
    
    class CommandDescriptor {
        +command: String
        +args: Vec<String>
        +environment_variables: Vec<EnvironmentVariable>
        +make_command()
    }
    
    class EnvironmentVariable {
        +name: String
        +value: String
    }
    
    class BuildWindow {
        +window: Handle<UiNode>
        +log: Arc<Mutex<String>>
        +listen()
        +update()
        +reset()
    }
    
    BuildProfile o-- "many" CommandDescriptor
    CommandDescriptor o-- "many" EnvironmentVariable
```

*Build Tools Architecture*

Sources: [fyrox-build-tools/src/lib.rs:28-83](), [fyrox-build-tools/src/lib.rs:102-249](), [fyrox-build-tools/src/build.rs:62-238]()

### Build Profiles

Build profiles define how a project is built and run. Fyrox provides several pre-configured profiles:

| Profile | Description |
|---------|-------------|
| Debug | Standard debug build |
| Release | Optimized release build |
| Debug (HR) | Debug build with hot-reloading |
| Release (HR) | Release build with hot-reloading |
| Debug Editor | Debug build of the editor |
| Debug Editor (HR) | Debug build of the editor with hot-reloading |

Sources: [fyrox-build-tools/src/lib.rs:102-249]()

### Hot Reloading

Hot reloading allows code changes to be applied without restarting the application. This is implemented using dynamic libraries:

1. The game code is compiled as a dynamic library (`game_dylib`)
2. The executor loads this library at runtime
3. When code changes, the library is recompiled and reloaded

Sources: [template-core/src/lib.rs:476-520](), [fyrox-impl/src/engine/executor.rs:276-286]()

### Build Window

The Build Window provides a UI for displaying build progress and logs:

- Shows the current build command
- Displays build output in real-time
- Allows canceling the build process
- Indicates build success or failure

Sources: [fyrox-build-tools/src/build.rs:62-238]()

## Project Execution

Once a project is created, it can be executed in different ways:

```mermaid
flowchart TD
    subgraph "Project Execution Methods"
        Editor["Editor Mode"]
        Game["Game Mode"]
        HotReload["Hot Reload"]
    end
    
    subgraph "Execution Flow"
        BuildProcess["Build Process"]
        ExecutorProcess["Executor Process"]
        PluginLoading["Plugin Loading"]
        GameLoop["Game Loop"]
    end
    
    Editor --> BuildProcess
    Game --> BuildProcess
    HotReload --> BuildProcess
    
    BuildProcess --> ExecutorProcess
    ExecutorProcess --> PluginLoading
    PluginLoading --> GameLoop
    
    subgraph "Hot Reload Specifics"
        CompileDyLib["Compile DyLib"]
        LoadDyLib["Load DyLib at Runtime"]
        ReloadOnChange["Reload on Code Change"]
    end
    
    HotReload --> CompileDyLib
    CompileDyLib --> LoadDyLib
    LoadDyLib --> ReloadOnChange
```

*Project Execution Flow*

Sources: [fyrox-impl/src/engine/executor.rs:58-248](), [project-manager/src/manager.rs:882-904]()

### Executor

The Executor is responsible for running the game:

- Initializes the engine and graphics context
- Loads game plugins
- Manages the game loop
- Handles hot-reloading if enabled

The Executor can run in different modes:

1. **Normal Mode**: Standard execution with static linking
2. **Hot Reload Mode**: Dynamic linking with runtime reloading
3. **Headless Mode**: Execution without a window (for servers or tests)

Sources: [fyrox-impl/src/engine/executor.rs:58-248]()

## Integration with the Editor

Projects created with the Project Tools can be opened in the Fyrox Editor for scene editing and game development:

1. The Project Manager launches the Editor with the selected project
2. The Editor loads the game as a plugin
3. The game plugin provides custom objects, components, and behaviors
4. Changes made in the Editor are saved to files in the project's data directory

Sources: [template-core/src/lib.rs:404-474]()

## Command Line Usage

While the Project Manager provides a graphical interface, all operations can also be performed via command line:

### Template Generator

```
# Create a new project
fyrox-template init --name my_game --style 3d --vcs git

# Add a script
fyrox-template script --name MyController

# Upgrade engine version
fyrox-template upgrade --version latest
```

### Project Building

```
# Build in debug mode
cargo build --package executor

# Run in debug mode
cargo run --package executor

# Build with hot reloading
cargo build --package game_dylib --no-default-features --features dylib-engine --profile dev-hot-reload
cargo build --package executor --no-default-features --features dylib --profile dev-hot-reload

# Run with hot reloading
cargo run --package executor --no-default-features --features dylib --profile dev-hot-reload
```

Sources: [template/src/main.rs:35-106](), [fyrox-build-tools/src/lib.rs:134-208]()

## Settings Management

The Project Manager maintains settings that affect project management and creation:

- List of projects and their properties
- IDE integration command
- Editor preferences

Settings are stored in a configuration file in the user's application data directory.

Sources: [project-manager/src/settings.rs:92-166](), [project-manager/src/manager.rs:1050-1066]()

## Cross-Platform Support

The Project Tools support multiple platforms:

- **Desktop**: Windows, macOS, Linux
- **Web**: WebAssembly via the WASM executor
- **Mobile**: Android via the Android executor

Each platform has specific build configurations and runners.

Sources: [template-core/src/lib.rs:298-402](), [template-core/src/lib.rs:522-597]()

---

# Page: Project Manager

# Project Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/export/mod.rs
- editor/src/interaction/terrain.rs
- editor/src/light.rs
- editor/src/plugins/absm/parameter.rs
- editor/src/plugins/inspector/editors/script.rs
- editor/src/plugins/inspector/mod.rs
- editor/src/plugins/ragdoll.rs
- editor/src/plugins/settings.rs
- editor/src/scene/settings/mod.rs
- fyrox-ui/src/utils.rs
- project-manager/src/main.rs
- project-manager/src/manager.rs
- project-manager/src/project.rs
- project-manager/src/settings.rs
- project-manager/src/upgrade.rs
- project-manager/src/utils.rs

</details>



The Project Manager is a standalone GUI application in the Fyrox ecosystem that provides a unified interface for creating, importing, running, and managing Fyrox game projects. It is the typical entry point for Fyrox development. See also page 8.2 (Template Generator) for the CLI tool it wraps, and page 8.3 (Build Tools) for the build infrastructure it uses.

## Overview

Core capabilities:

- Creating new projects via `ProjectWizard` (calls `fyrox_template_core::init_project`)
- Importing existing projects by reading their `Cargo.toml` metadata
- Running (`game` executor) and editing (`editor` executor) with configurable `BuildProfile`s
- Per-project hot-reload flag toggling
- Upgrading the engine version in a project's workspace via `UpgradeTool`
- Persistent settings via `Settings`/`SettingsData` stored as RON files
- Build output display via `Mode::CommandExecution` and `BuildWindow`

Sources:
- [project-manager/src/main.rs:23-29]()
- [project-manager/src/manager.rs:77-90]()
- [project-manager/src/manager.rs:132-171]()

## Architecture

The Project Manager follows a simple architecture with clear separation of responsibilities. The main application is built using the Fyrox GUI system and implements a standard event loop pattern.

### Component Architecture

**`ProjectManager` struct** ([project-manager/src/manager.rs:132-171]()) is the central struct. It owns all UI widget handles, settings, and transient dialog state. The application is initialized in `main()` ([project-manager/src/main.rs:71-277]()) using a standard Fyrox `Engine` + `EventLoop` pair.

**Component relationships:**

**`ProjectManager` struct members diagram**
```mermaid
classDiagram
    class ProjectManager {
        +root_grid: "Handle<Grid>"
        +settings: Settings
        +mode: Mode
        +update_loop_state: UpdateLoopState
        +project_wizard: "Option<ProjectWizard>"
        +build_window: "Option<BuildWindow>"
        +upgrade_tool: "Option<UpgradeTool>"
        +settings_window: "Option<SettingsWindow>"
        +focused: bool
        +handle_ui_message()
        +update()
        +run_build_profile()
        +refresh()
        +try_import()
    }

    class Settings {
        +data: SettingsData
        +need_save: bool
        +load()
        +try_save()
    }

    class SettingsData {
        +open_ide_command: CommandDescriptor
        +projects: "Vec<Project>"
        +load()
        +save()
    }

    class Project {
        +manifest_path: PathBuf
        +name: String
        +hot_reload: bool
    }

    class Mode {
        <<enumeration>>
        Normal
        "CommandExecution { queue, process, current_dir }"
        +is_build() bool
    }

    class UpdateLoopState {
        +request_update_in_next_frame()
        +request_update_in_current_frame()
        +is_suspended() bool
        +decrease_counter()
    }

    class ProjectWizard {
        +window: "Handle<Window>"
        +name: String
        +style: Style
        +vcs: Vcs
        +path: PathBuf
        +handle_ui_message()
    }

    class UpgradeTool {
        +window: "Handle<Window>"
        +selected_version: Version
        +handle_ui_message()
    }

    class SettingsWindow {
        +window: "Handle<Window>"
        +inspector: "Handle<Inspector>"
        +handle_ui_message()
    }

    ProjectManager *-- Settings
    ProjectManager *-- Mode
    ProjectManager *-- UpdateLoopState
    ProjectManager o-- ProjectWizard
    ProjectManager o-- UpgradeTool
    ProjectManager o-- SettingsWindow
    Settings *-- SettingsData
    SettingsData *-- Project
```

Sources:
- [project-manager/src/manager.rs:77-90]()
- [project-manager/src/manager.rs:92-125]()
- [project-manager/src/manager.rs:132-171]()
- [project-manager/src/settings.rs:95-204]()
- [project-manager/src/settings.rs:206-211]()
- [project-manager/src/settings.rs:213-317]()
- [project-manager/src/project.rs:102-116]()
- [project-manager/src/upgrade.rs:44-75]()

### Application Flow

**High-level event loop and user action flow**
```mermaid
sequenceDiagram
    participant User
    participant main as "main() event loop"
    participant PM as "ProjectManager"
    participant Wizard as "ProjectWizard"
    participant Template as "fyrox_template_core"
    participant Build as "Mode::CommandExecution"

    User->>main: "WindowEvent / UI interaction"
    main->>PM: "handle_ui_message()"
    main->>PM: "update()"

    alt "Create New Project"
        PM->>Wizard: "on_create_clicked() -> ProjectWizard::new()"
        Wizard->>Template: "init_project()"
        Template-->>PM: "project files created"
        PM->>PM: "settings.projects.push(); refresh()"
    else "Import Project"
        PM->>PM: "on_import_clicked() -> FileSelectorBuilder"
        PM->>PM: "try_import() - validates Cargo.toml"
        PM->>PM: "settings.projects.push(); refresh()"
    else "Run / Edit"
        PM->>PM: "on_run_clicked() or on_edit_clicked()"
        PM->>Build: "run_build_profile() enqueues CommandDescriptors"
        Build->>Build: "handle_modes() spawns child processes"
    else "Upgrade Engine"
        PM->>PM: "on_upgrade_clicked() -> UpgradeTool::new()"
        PM->>Template: "upgrade_project()"
    end
```

Sources:
- [project-manager/src/main.rs:120-276]()
- [project-manager/src/manager.rs:809-906]()
- [project-manager/src/manager.rs:969-1032]()
- [project-manager/src/project.rs:317-355]()

## Project Creation Process

Project creation is handled by `ProjectWizard` ([project-manager/src/project.rs:102-116]()). When a user clicks "Create":

1. `on_create_clicked()` instantiates `ProjectWizard::new()`.
2. The wizard collects: **Path**, **Name**, **Style** (2D/3D), and **VCS** (None, Git, Mercurial, Pijul, Fossil).
3. Name validation is done via `fyrox_template_core::check_name()` on each keystroke; the "Create" button is disabled if invalid.
4. On confirmation, `fyrox_template_core::init_project()` is called to generate the workspace.
5. The resulting project is pushed to `Settings::projects` and the list is refreshed via `ProjectManager::refresh()`.

### Project Wizard Interface

The `ProjectWizard` struct fields correspond directly to the form options:

| Field | Widget | Default |
|---|---|---|
| `path` | `PathEditor` | User home directory |
| `name` | `TextBox` | `"MyProject"` |
| `style` | `DropdownList` | `Style::ThreeD` ("3d") |
| `vcs` | `DropdownList` | `Vcs::Git` ("git") |

The full resolved project path is shown live in `full_project_path` text widget.

### Project Structure Generation

The template generator (described in detail in page 8.2) creates a Cargo workspace. The `fyrox_template_core::init_project()` function creates the following crates:

**Generated workspace layout**
```mermaid
flowchart TD
    init["init_project()"] --> workspace["init_workspace()\nCargo.toml"]
    init --> data["init_data()\ndata/scene.rgs"]
    init --> game["init_game()\ngame/"]
    init --> editor["init_editor()\neditor/"]
    init --> executor["init_executor()\nexecutor/"]
    init --> dylib["init_game_dylib()\ngame-dylib/"]
    init --> wasm["init_wasm_executor()\nexecutor-wasm/"]
    init --> android["init_android_executor()\nexecutor-android/"]
```

Sources:
- [project-manager/src/project.rs:317-355]()

## Project Structure

Generated workspaces consist of several crates. See page 8.2 for the full template generator documentation.

| Crate | Purpose |
|---|---|
| `game` | Core game logic; implements the Fyrox `Plugin` trait |
| `editor` | Wraps the game crate into the Fyrox editor executable |
| `executor` | Standalone game executable |
| `executor-wasm` | WebAssembly build target |
| `executor-android` | Android build target |
| `game-dylib` | Dynamic library wrapper enabling hot reload |

Sources:
- [project-manager/src/project.rs:317-355]()

## Project Management Operations

### Building and Running Projects

The Project Manager uses `BuildProfile` (from `fyrox-build-tools`) to determine the sequence of `CommandDescriptor`s for compilation and launch. The profiles selected in the UI:

| User Action | Hot Reload Off | Hot Reload On |
|---|---|---|
| Run | `BuildProfile::debug()` | `BuildProfile::debug_hot_reloading()` |
| Edit | `BuildProfile::debug_editor()` | `BuildProfile::debug_editor_hot_reloading()` |

`run_build_profile(target, profile, ui)` ([project-manager/src/manager.rs:969-989](), [project-manager/src/manager.rs:980-988]()) switches `ProjectManager::mode` to `Mode::CommandExecution`, initialises a `BuildWindow`, and begins draining the command queue.

**`Mode::CommandExecution` build pipeline**
```mermaid
flowchart TD
    A["on_run_clicked() / on_edit_clicked()"] --> B["run_build_profile()"]
    B --> C["mode = Mode::CommandExecution { queue, process, current_dir }"]
    C --> D["handle_modes() called each update tick"]
    D --> E{"process running?"}
    E -- "No, queue non-empty" --> F["CommandDescriptor::make_command()\nspawn child process"]
    F --> G["BuildWindow::listen(stderr, stdout)"]
    G --> H["BuildWindow::update() streams output to UI"]
    H --> E
    E -- "No, queue empty" --> I["mode = Mode::Normal\nBuildWindow::destroy()"]
    E -- "Yes: try_wait()" --> J{"exit code?"}
    J -- "error 101" --> K["Log error\nmode = Mode::Normal"]
    J -- "success, more in queue" --> L["BuildWindow::reset()\nprocess = None"]
    L --> E
    J -- "success, queue empty" --> I
```

Sources:
- [project-manager/src/manager.rs:77-90]()
- [project-manager/src/manager.rs:835-906]()
- [project-manager/src/manager.rs:969-989]()

### Project Hot Reloading

Each `Project` entry carries a `hot_reload: bool` field ([project-manager/src/settings.rs:206-211]()). When toggled via the "Hot Reloading" `CheckBox` in the sidebar, the value is persisted to the settings file. On the next Run or Edit action, `on_run_clicked()` / `on_edit_clicked()` selects the appropriate `BuildProfile`:

- `BuildProfile::debug_hot_reloading()` for running the game
- `BuildProfile::debug_editor_hot_reloading()` for opening the editor

The hot-reload profiles compile `game-dylib` as a dynamic library and link the executor against it at runtime, enabling code replacement without restarting. A flame icon is shown next to the project name in the list when hot reload is enabled.

Sources:
- [project-manager/src/manager.rs:969-988]()
- [project-manager/src/manager.rs:173-301]()
- [project-manager/src/settings.rs:206-211]()

### Project Upgrading

`on_upgrade_clicked()` ([project-manager/src/manager.rs:1028-1032]()) opens an `UpgradeTool` dialog ([project-manager/src/upgrade.rs:68-198]()). The dialog reads the current engine dependency from `Cargo.toml` via `utils::fyrox_dependency_from_path()` and displays it. The user picks a target via a `DropdownList`:

| `Version` variant | Meaning |
|---|---|
| `Version::Specific(ver)` | A specific crates.io version string, e.g. `"0.34"` |
| `Version::Local` | Path dependency pointing to a local Fyrox clone |
| `Version::Nightly` | Git dependency from the main Fyrox GitHub repository |

On confirm, `fyrox_template_core::upgrade_project()` is called, which rewrites the relevant `Cargo.toml` dependencies and runs `cargo update`.

Sources:
- [project-manager/src/manager.rs:1028-1032]()
- [project-manager/src/upgrade.rs:44-67]()
- [project-manager/src/upgrade.rs:199-258]()

## Settings and Configuration

### Settings Storage

The `Settings` struct ([project-manager/src/settings.rs:170-204]()) wraps `SettingsData` with a dirty flag (`need_save: bool`). Any mutation via `DerefMut` sets the flag; `try_save()` is called each update tick and writes the file only when dirty.

`SettingsData` ([project-manager/src/settings.rs:95-104]()) fields:

| Field | Type | Purpose |
|---|---|---|
| `open_ide_command` | `CommandDescriptor` | Command used by "Open IDE" button |
| `projects` | `Vec<Project>` | Registered project list |

The file is stored as RON at a platform-specific path resolved by the `directories` crate under the app qualifier `"Fyrox"` / `"Fyrox Project Manager"` ([project-manager/src/settings.rs:58-93]()):

| Platform | Path |
|---|---|
| Windows | `%APPDATA%\Fyrox\Fyrox Project Manager\config\pm_settings.ron` |
| macOS | `~/Library/Application Support/Fyrox/Fyrox Project Manager/config/pm_settings.ron` |
| Linux | `~/.config/Fyrox/Fyrox Project Manager/pm_settings.ron` |

On load, `SettingsData::load()` automatically removes entries for non-existent manifest paths and de-duplicates by path.

### Project Entry

`Project` ([project-manager/src/settings.rs:206-211]()) fields:

| Field | Type | Purpose |
|---|---|---|
| `manifest_path` | `PathBuf` | Absolute path to workspace `Cargo.toml` |
| `name` | `String` | Display name (taken from the `game` package name) |
| `hot_reload` | `bool` | Whether hot-reload profiles are used on run/edit |

Each rendered project item (`make_project_item()`, [project-manager/src/manager.rs:173-301]()) shows the name, path, engine version (read via `utils::read_crate_metadata`), disk size (computed asynchronously via `ProjectSize` and a background thread), and a flame icon when hot reload is active.

Sources:
- [project-manager/src/settings.rs:95-211]()
- [project-manager/src/manager.rs:127-131]()
- [project-manager/src/manager.rs:173-335]()
- [project-manager/src/utils.rs:96-160]()

## Integration with IDEs and External Tools

### IDE Integration

`SettingsData::open_ide_command` ([project-manager/src/settings.rs:100-103]()) stores a `CommandDescriptor` that the "Open IDE" button executes. Two substitution variables are supported in argument strings:

| Variable | Replaced with |
|---|---|
| `%MANIFEST_PATH%` | Full path to the project's `Cargo.toml` |
| `%MANIFEST_DIR%` | Parent directory of the project's `Cargo.toml` |

These constants are defined in [project-manager/src/settings.rs:55-56](). The default command is `rustrover64 %MANIFEST_PATH%`. Any IDE or editor can be configured.

**"Open IDE" action flow**
```mermaid
flowchart TD
    A["on_open_ide_click()"] --> B["get open_ide_command from SettingsData"]
    B --> C["replace MANIFEST_PATH_VAR and MANIFEST_DIR_VAR in args"]
    C --> D["CommandDescriptor::make_command().spawn()"]
```

### Command Execution

All build/run commands are represented as `CommandDescriptor` values (from `fyrox-build-tools`). Each descriptor holds a command string, argument list, and environment variable overrides. The `Mode::CommandExecution` queue processes them sequentially, monitoring exit codes and streaming stdout/stderr to `BuildWindow`.

Sources:
- [project-manager/src/settings.rs:55-56]()
- [project-manager/src/settings.rs:100-113]()
- [project-manager/src/manager.rs:835-906]()

## Conclusion

The Fyrox Project Manager is a critical tool in the Fyrox Engine ecosystem, providing a unified interface for managing game projects. It streamlines the development workflow by handling project creation, configuration, and execution, allowing developers to focus on game development rather than build systems and project setup.

The Project Manager's integration with the Fyrox Editor and various build profiles, including hot reloading support, creates a seamless development experience for game developers using the Fyrox Engine.

---

# Page: Template Generator

# Template Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .idea/rg3d-core.iml
- CHANGELOG.md
- editor-standalone/Cargo.toml
- editor/Cargo.toml
- editor/src/settings/build.rs
- fyrox-animation/Cargo.toml
- fyrox-build-tools/Cargo.toml
- fyrox-build-tools/src/export/mod.rs
- fyrox-core-derive/Cargo.toml
- fyrox-core/Cargo.toml
- fyrox-dylib/Cargo.toml
- fyrox-graph/Cargo.toml
- fyrox-graphics/Cargo.toml
- fyrox-impl/Cargo.toml
- fyrox-material/Cargo.toml
- fyrox-math/Cargo.toml
- fyrox-resource/Cargo.toml
- fyrox-scripts/Cargo.toml
- fyrox-sound/Cargo.toml
- fyrox-texture/Cargo.toml
- fyrox-ui/Cargo.toml
- fyrox/Cargo.toml
- project-manager/Cargo.toml
- template-core/Cargo.toml
- template-core/src/lib.rs
- template/Cargo.toml
- template/LICENSE
- template/README.md
- template/src/main.rs

</details>



The Template Generator is a command-line utility in the Fyrox Engine ecosystem that facilitates the creation and maintenance of Fyrox game projects. It provides a standardized way to initialize new projects, add scripts to existing projects, and update the engine version. This documentation focuses on the Template Generator itself, not the general project structure or development workflow. For information about broader project management, see [Project Manager](#8.1).

## Architecture and Components

The Template Generator consists of two Rust crates:

1. **`fyrox-template`** (`template/`): A thin CLI binary that parses arguments and delegates to the core library.
2. **`fyrox-template-core`** (`template-core/`): The library that implements project scaffolding, script generation, and version upgrading.

The `fyrox-project-manager` also depends directly on `fyrox-template-core`, reusing the same generation logic through its GUI.

**Component and function overview:**

```mermaid
graph TD
    CLI["fyrox-template\n(template/src/main.rs)"]
    PM["fyrox-project-manager\n(project-manager/)"]
    Core["fyrox-template-core\n(template-core/src/lib.rs)"]

    subgraph "CLI Commands (Commands enum)"
        CmdInit["Commands::Init"]
        CmdScript["Commands::Script"]
        CmdUpgrade["Commands::Upgrade"]
    end

    subgraph "Core Public Functions"
        FnInit["init_project()"]
        FnScript["init_script()"]
        FnUpgrade["upgrade_project()"]
        FnCheck["check_name()"]
        FnConvert["convert_name()"]
    end

    subgraph "Internal Init Functions"
        FnWorkspace["init_workspace()"]
        FnGame["init_game()"]
        FnGameDylib["init_game_dylib()"]
        FnEditor["init_editor()"]
        FnExecutor["init_executor()"]
        FnWasm["init_wasm_executor()"]
        FnAndroid["init_android_executor()"]
        FnExportCli["init_export_cli()"]
        FnData["init_data()"]
    end

    CLI --> CmdInit
    CLI --> CmdScript
    CLI --> CmdUpgrade
    PM --> Core
    CmdInit --> FnInit
    CmdScript --> FnScript
    CmdUpgrade --> FnUpgrade
    FnInit --> FnCheck
    FnInit --> FnConvert
    FnInit --> FnWorkspace
    FnInit --> FnGame
    FnInit --> FnGameDylib
    FnInit --> FnEditor
    FnInit --> FnExecutor
    FnInit --> FnWasm
    FnInit --> FnAndroid
    FnInit --> FnExportCli
    FnInit --> FnData
```

Sources: [template/src/main.rs:1-106](), [template/Cargo.toml:1-18](), [template-core/src/lib.rs:1-50](), [project-manager/Cargo.toml:16-19]()

## Command-Line Interface

The CLI is implemented in the `fyrox-template` crate. It defines a `Commands` enum via `clap` with three subcommands.

### 1. `init` — Initialize a New Project

Calls `fyrox_template_core::init_project()`. The project name is validated by `check_name()` before any files are written.

```
fyrox-template init --name my_game --style 3d --vcs git
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--name` | Project name (must pass `check_name` validation) | `"my_game"` |
| `--style` | Initial scene type: `2d` or `3d` | `"3d"` |
| `--vcs` | Version control system passed to `cargo init` | `"git"` |
| `--overwrite` | Allow writing into an existing non-empty directory | `false` |

Sources: [template/src/main.rs:37-49](), [template/src/main.rs:73-92](), [template-core/src/lib.rs:761-804]()

### 2. `script` — Add a Script to an Existing Project

Calls `fyrox_template_core::init_script()`. The raw name is converted to `snake_case` for the file name and `UpperCamelCase` for the struct name. A new UUID is generated for the `#[type_uuid]` attribute. The file is written to `game/src/` (or the current directory as a fallback).

```
fyrox-template script --name MyScript
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--name` | Script name; converted to appropriate case automatically | `"MyScript"` |

Sources: [template/src/main.rs:50-55](), [template/src/main.rs:93-99](), [template-core/src/lib.rs:693-759]()

### 3. `upgrade` — Update Engine Version

Calls `fyrox_template_core::upgrade_project()`. It parses the root `Cargo.toml` as a TOML document and rewrites the `[workspace.dependencies]` entries for `fyrox`, `fyroxed_base`, and `fyrox-build-tools`.

```
fyrox-template upgrade --version latest
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--version` | `latest`, `nightly`, or a semver string like `0.36.0` | Required |
| `--local` | Point dependencies to a sibling `../Fyrox/` checkout (only with `latest`) | `false` |

**Version resolution behavior:**

| `--version` value | Resulting dependency |
|---|---|
| `latest` | Sets version strings to the values baked into the binary at compile time |
| `latest --local` | Replaces version with a `path` pointing to `../Fyrox/*` |
| `nightly` | Replaces version with a `git` URL pointing to the GitHub repository |
| `X.Y.Z` (semver) | Sets the exact version; editor version is resolved from an internal table |

The internal engine-to-editor version mapping table covers versions from `0.26.0` through the current release.

Sources: [template/src/main.rs:56-66](), [template/src/main.rs:100-104](), [template-core/src/lib.rs:806-940]()

## Project Generation Flow

The following diagram illustrates how the Template Generator creates a new project:

```mermaid
sequenceDiagram
    actor User
    participant CLI as "fyrox-template CLI"
    participant Core as "fyrox-template-core"
    participant FS as "File System"
    
    User->>CLI: fyrox-template init --name game_name --style 3d
    CLI->>Core: init_project(path, name, style, vcs, overwrite)
    Core->>FS: Create project directory structure
    Core->>FS: Generate Cargo.toml files
    Core->>FS: Generate source files
    Core->>FS: Initialize VCS repository
    Core-->>CLI: Success result
    CLI-->>User: Project generated successfully message
    CLI-->>User: Display usage instructions
```

Sources: [template/src/main.rs:69-106]()

## Generated Project Structure

`init_project()` creates a Cargo workspace containing seven crates plus a `data/` directory. Each crate is scaffolded by a dedicated internal function.

**Generated workspace layout:**

```mermaid
graph TD
    Workspace["Cargo.toml\n(workspace root)"]
    Game["game/\n(init_game)\nlib crate — Plugin impl"]
    GameDylib["game-dylib/\n(init_game_dylib)\ncdylib — hot-reload entry point"]
    Editor["editor/\n(init_editor)\nbin — Editor with plugin"]
    Executor["executor/\n(init_executor)\nbin — native runner"]
    ExecutorWasm["executor-wasm/\n(init_wasm_executor)\ncdylib/rlib — WASM runner"]
    ExecutorAndroid["executor-android/\n(init_android_executor)\ncdylib — Android runner"]
    ExportCli["export-cli/\n(init_export_cli)\nbin — headless export CLI"]
    Data["data/\n(init_data)\nscene.rgs (2d or 3d)"]

    Workspace --> Game
    Workspace --> GameDylib
    Workspace --> Editor
    Workspace --> Executor
    Workspace --> ExecutorWasm
    Workspace --> ExecutorAndroid
    Workspace --> ExportCli
    Workspace --> Data
    GameDylib --> |"depends on"| Game
    Editor --> |"depends on"| Game
    Executor --> |"depends on"| Game
    ExecutorWasm --> |"depends on"| Game
    ExecutorAndroid --> |"depends on"| Game
    ExportCli --> |"depends on"| Game
```

| Crate | Init function | Crate type | Description |
|---|---|---|---|
| `game` | `init_game` | `lib` | Core game logic; implements the `Plugin` trait |
| `game-dylib` | `init_game_dylib` | `cdylib` | Thin wrapper exposing `fyrox_plugin()` for hot-reload |
| `editor` | `init_editor` | `bin` | Launches `fyroxed_base::Editor` with the game plugin |
| `executor` | `init_executor` | `bin` | Launches `Executor` for native desktop builds |
| `executor-wasm` | `init_wasm_executor` | `cdylib`/`rlib` | WASM entry point via `wasm_bindgen` |
| `executor-android` | `init_android_executor` | `cdylib` | Android entry point via `android_main` |
| `export-cli` | `init_export_cli` | `bin` | Headless CLI export using `fyrox_build_tools::export::cli_export` |

The workspace `Cargo.toml` is written by `init_workspace()`. It includes shared `[workspace.dependencies]` pinned to the engine, editor, and build-tools versions read from `engine.version`, `editor.version`, and `scripts.version` files baked into the `fyrox-template-core` binary. It also defines separate Cargo profiles (`dev-hot-reload`, `release-hot-reload`) for hot-reload builds and sets `opt-level = 3` for all third-party packages in debug builds.

Sources: [template-core/src/lib.rs:134-679](), [template-core/src/lib.rs:613-679](), [template/src/main.rs:82-91]()

### Name Validation

Before any files are created, `init_project()` calls `check_name()` which returns a `NameError` for any of the following:

| `NameError` variant | Condition |
|---|---|
| `NameError::Empty` | Name is an empty string |
| `NameError::CargoReserved(name)` | Name matches one of 53 Rust/Cargo reserved keywords |
| `NameError::StartsWithNumber` | First character is an ASCII digit |
| `NameError::InvalidCharacter(ch)` | Character not allowed by Unicode XID rules or `-` |

After validation passes, `convert_name()` lowercases the name and replaces `-` with `_` to produce a valid Rust identifier used as the Cargo package name in generated `Cargo.toml` files.

Sources: [template-core/src/lib.rs:62-132]()

### Dynamic vs Static Linking

The `executor` and `editor` crates are generated with support for both static and dynamic (hot-reload) linking, controlled by Cargo features:

- **Static linking** (`default` feature): The `Game` struct is imported directly and passed to `executor.add_plugin()` or `editor.add_game_plugin()`.
- **Dynamic linking** (`dylib` feature): The executor/editor loads the `game-dylib` shared library at runtime using `executor.add_dynamic_plugin()` / `editor.add_dynamic_plugin()`. The `game-dylib` crate exposes a `#[no_mangle] pub fn fyrox_plugin() -> Box<dyn Plugin>` symbol.

The platform-specific shared library file name used at runtime:

| OS | File name |
|---|---|
| Windows | `game_dylib.dll` |
| Linux | `libgame_dylib.so` |
| macOS | `libgame_dylib.dylib` |

Sources: [template-core/src/lib.rs:225-290](), [template-core/src/lib.rs:416-533](), [template-core/src/lib.rs:489-533]()

## Integration with the Fyrox Engine Ecosystem

**How the generated project connects to engine components:**

```mermaid
graph TD
    GameLib["game/ (Plugin trait impl)"]
    GameDylib["game-dylib/ (fyrox_plugin fn)"]
    EditorBin["editor/ (fyroxed_base::Editor)"]
    ExecutorBin["executor/ (Executor)"]
    WasmBin["executor-wasm/ (wasm_bindgen)"]
    AndroidBin["executor-android/ (android_main)"]
    ExportBin["export-cli/ (cli_export)"]

    FyroxLib["fyrox crate"]
    EditorLib["fyroxed_base crate"]
    BuildTools["fyrox-build-tools crate"]

    GameLib --> FyroxLib
    GameDylib --> GameLib
    EditorBin --> EditorLib
    EditorBin --> GameLib
    ExecutorBin --> FyroxLib
    ExecutorBin --> GameLib
    WasmBin --> FyroxLib
    WasmBin --> GameLib
    AndroidBin --> FyroxLib
    AndroidBin --> GameLib
    ExportBin --> FyroxLib
    ExportBin --> GameLib
    ExportBin --> BuildTools
    EditorLib --> FyroxLib
```

Sources: [template-core/src/lib.rs:134-533](), [template/src/main.rs:1-106]()

## Implementation Details

The `fyrox-template-core` library contains all logic. The CLI binary is a thin argument-parser that calls into the library's three public functions.

Key implementation points:

- **File writing**: All generated files are created by internal helpers `write_file` (text) and `write_file_binary` (embedded bytes). Templates for WASM (`wasm/index.html`, `wasm/styles.css`, `wasm/main.js`, `wasm/README.md`), Android (`android/README.md`, `android/release.keystore`), and NixOS (`nixos/flake.nix`) are embedded into the `fyrox-template-core` binary via `include_bytes!`.

- **Version constants**: The strings `CURRENT_ENGINE_VERSION`, `CURRENT_EDITOR_VERSION`, and `CURRENT_SCRIPTS_VERSION` are read from sibling text files (`engine.version`, `editor.version`, `scripts.version`) at compile time via `include_str!` and substituted into generated `Cargo.toml` files.

- **`upgrade_project` TOML manipulation**: Uses the `toml_edit` crate to parse and rewrite the workspace `Cargo.toml` in-place, preserving existing formatting where possible.

- **Script UUID**: `init_script()` generates a new random UUID v4 via the `uuid` crate for the `#[type_uuid(id = "...")]` attribute on the generated script struct.

- **`cargo init` delegation**: Each sub-crate directory is bootstrapped by invoking `cargo init --lib --vcs none` or `cargo init --bin --vcs none` as a child process, after which the generated `Cargo.toml` and source files are overwritten with the templates.

Sources: [template-core/src/lib.rs:36-60](), [template-core/src/lib.rs:134-140](), [template-core/src/lib.rs:693-759](), [template-core/src/lib.rs:806-940](), [template-core/Cargo.toml:1-25]()

## Usage Examples

### Creating a 2D Game Project

```
fyrox-template init --name my_2d_game --style 2d
```

### Creating a 3D Game Project with SVN

```
fyrox-template init --name my_3d_game --style 3d --vcs svn
```

### Adding a Player Controller Script

```
fyrox-template script --name PlayerController
```

### Upgrading to the Latest Engine Version

```
fyrox-template upgrade --version latest
```

### Upgrading to a Specific Engine Version

```
fyrox-template upgrade --version 0.36.2
```

Sources: [template/src/main.rs:33-66]()

---

# Page: Build Tools

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .idea/rg3d-core.iml
- CHANGELOG.md
- editor/src/export/mod.rs
- editor/src/interaction/terrain.rs
- editor/src/light.rs
- editor/src/plugins/absm/parameter.rs
- editor/src/plugins/inspector/editors/script.rs
- editor/src/plugins/inspector/mod.rs
- editor/src/plugins/ragdoll.rs
- editor/src/plugins/settings.rs
- editor/src/scene/settings/mod.rs
- editor/src/settings/build.rs
- fyrox-build-tools/Cargo.toml
- fyrox-build-tools/src/export/mod.rs
- fyrox-material/Cargo.toml
- fyrox-texture/Cargo.toml
- fyrox-ui/src/utils.rs
- project-manager/Cargo.toml
- project-manager/src/main.rs
- project-manager/src/manager.rs
- project-manager/src/project.rs
- project-manager/src/settings.rs
- project-manager/src/upgrade.rs
- project-manager/src/utils.rs
- template-core/Cargo.toml
- template-core/src/lib.rs

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) setup for the Fyrox Engine and provides guidance on integrating CI/CD into your Fyrox-based game projects. The CI/CD pipeline ensures code quality, cross-platform compatibility, and proper functioning of the engine and its tooling.

For information about creating and managing projects with Fyrox, see [Project Manager](#8.1) and [Template Generator](#8.2).

## CI/CD Pipeline Overview

The Fyrox Engine uses GitHub Actions for its CI/CD pipeline, which automatically runs on every push, pull request, and can also be triggered manually. This ensures that any changes to the codebase are thoroughly tested across multiple platforms and build targets.

### Workflow Diagram

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push Event"]
        pr["Pull Request"]
        manual["Manual Trigger\nworkflow_dispatch"]
    end

    subgraph "CI Pipeline"
        tests["Tests CI\nMulti-platform Testing"]
        wasm["WASM CI\nWebAssembly Support"]
        format["Rustfmt CI\nCode Formatting"]
        clippy["Clippy CI\nCode Quality"]
        docs["Documentation CI\nAPI Docs"]
        template_pc["Project Template (PC)\nTemplate Verification"]
        template_android["Project Template (Android)\nMobile Support"]
        template_wasm["Project Template (WASM)\nWeb Support"]
        project_manager["Project Manager\nTool Verification"]
    end

    push --> tests
    push --> wasm
    push --> format
    push --> clippy
    push --> docs
    push --> template_pc
    push --> template_android
    push --> template_wasm
    push --> project_manager

    pr --> tests
    pr --> wasm
    pr --> format
    pr --> clippy
    pr --> docs
    pr --> template_pc
    pr --> template_android
    pr --> template_wasm
    pr --> project_manager

    manual --> tests
    manual --> wasm
    manual --> format
    manual --> clippy
    manual --> docs
    manual --> template_pc
    manual --> template_android
    manual --> template_wasm
    manual --> project_manager
```

Sources: [.github/workflows/ci.yml:3-8]()

## CI Jobs in Detail

### Multi-platform Testing

Tests run on Windows, Linux, and macOS to ensure cross-platform compatibility. This job builds and tests the entire workspace with all features enabled.

```mermaid
flowchart LR
    subgraph "Matrix"
        windows["Windows"]
        linux["Linux"]
        macos["macOS"]
    end

    subgraph "Steps"
        checkout["Checkout Code"]
        toolchain["Setup Rust Toolchain"]
        cache["Cache Dependencies"]
        deps["Install Dependencies"]
        build["Build All Targets"]
        test["Run Tests"]
    end

    windows --> checkout --> toolchain --> cache --> deps --> build --> test
    linux --> checkout --> toolchain --> cache --> deps --> build --> test
    macos --> checkout --> toolchain --> cache --> deps --> build --> test
```

Sources: [.github/workflows/ci.yml:19-52]()

For Linux, the workflow installs additional dependencies required for windowing and audio:

```
libasound2-dev libudev-dev pkg-config xorg-dev libxcb-shape0-dev libxcb-xfixes0-dev libxkbcommon-dev
```

Sources: [.github/workflows/ci.yml:36-42]()

### WebAssembly Compatibility

This job ensures that the Fyrox engine core can be compiled to WebAssembly, allowing games to run in web browsers.

```mermaid
flowchart TD
    checkout["Checkout Code"] --> 
    toolchain["Setup Rust Toolchain\nwith wasm32 Target"] --> 
    cache["Cache Dependencies"] --> 
    build["Build Fyrox Package\nfor wasm32-unknown-unknown"]
```

Sources: [.github/workflows/ci.yml:53-74]()

### Code Quality Checks

Two separate jobs ensure code quality:

1. **Rustfmt CI**: Verifies all code follows the Rust formatting standards.
2. **Clippy CI**: Runs the Rust linter to catch potential issues and ensure code quality.

```mermaid
flowchart TD
    subgraph "Rustfmt"
        fmt_checkout["Checkout Code"] --> 
        fmt_toolchain["Setup Rust Toolchain"] --> 
        fmt_check["Check Formatting\ncargo fmt -- --check"]
    end

    subgraph "Clippy"
        clip_checkout["Checkout Code"] --> 
        clip_toolchain["Setup Rust Toolchain"] --> 
        clip_cache["Cache Dependencies"] --> 
        clip_deps["Install Dependencies"] --> 
        clip_check["Run Clippy\ncargo clippy --workspace --all-targets --all-features"]
    end
```

Sources: [.github/workflows/ci.yml:75-104]()

### Documentation Building

Builds the API documentation using Rust's native `cargo doc` tool on the nightly toolchain to ensure it compiles properly and has no warnings.

```mermaid
flowchart TD
    checkout["Checkout Code"] --> 
    toolchain["Setup Nightly Rust Toolchain"] --> 
    cache["Cache Dependencies"] --> 
    build["Build Documentation\ncargo doc --all-features"]
```

Sources: [.github/workflows/ci.yml:106-120]()

### Project Template Testing

Three separate jobs test the project template generator on different platforms:

1. **PC**: Tests generating and building a standard desktop project.
2. **Android**: Tests generating and building a project for Android.
3. **WASM**: Tests generating and building a project for WebAssembly.

#### Template PC Workflow

```mermaid
sequenceDiagram
    participant CI as "GitHub Runner"
    participant Template as "fyrox-template Tool"
    participant Project as "Test Project"
    
    CI->>CI: Checkout code
    CI->>CI: Setup Rust toolchain
    CI->>CI: Install template generator
    Note right of CI: cargo install fyrox-template --path=template
    
    CI->>Template: Generate new project
    Note right of Template: fyrox-template init --name test_project --style=3d
    
    Template->>Project: Create project structure
    
    CI->>Template: Upgrade project to local version
    Note right of Template: fyrox-template upgrade --version=latest --local
    
    CI->>Project: Build editor
    Note right of Project: cargo build --package editor
```

Sources: [.github/workflows/ci.yml:122-139]()

#### Template Android and WASM Workflows

Similar to the PC workflow but with additional steps to set up platform-specific tooling (Android SDK/NDK or wasm-pack).

Sources: [.github/workflows/ci.yml:140-190]()

### Project Manager Testing

Tests the Fyrox Project Manager tool to ensure it builds correctly.

```mermaid
flowchart TD
    checkout["Checkout Code"] --> 
    toolchain["Setup Rust Toolchain"] --> 
    cache["Cache Dependencies"] --> 
    build["Build Project Manager\ncargo build --package fyrox-project-manager"]
```

Sources: [.github/workflows/ci.yml:191-200]()

## Setting Up CI/CD for Your Fyrox Project

You can adapt the Fyrox CI/CD pipeline for your own game projects. Here's a simplified GitHub Actions workflow example:

```yaml
name: Game CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

env:
  CARGO_TERM_COLOR: always

jobs:
  build:
    name: Build and Test
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
      - uses: Swatinem/rust-cache@v2
      
      - name: Install Linux dependencies
        if: matrix.os == 'ubuntu-latest'
        run: |
          sudo apt-get update
          sudo apt-get install --no-install-recommends -y libasound2-dev libudev-dev pkg-config xorg-dev libxcb-shape0-dev libxcb-xfixes0-dev libxkbcommon-dev
      
      - name: Build
        run: cargo build --verbose
        
      - name: Run tests
        run: cargo test --verbose
        
  wasm:
    name: WebAssembly Build
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with:
          targets: wasm32-unknown-unknown
      - uses: Swatinem/rust-cache@v2
      
      - name: Install wasm-pack
        run: cargo install wasm-pack
        
      - name: Build for WASM
        run: |
          cd executor-wasm
          wasm-pack build --target web
```

## Best Practices for CI/CD in Fyrox Projects

When setting up CI/CD for your Fyrox game project, consider the following best practices:

1. **Test on all target platforms**: If your game targets multiple platforms, make sure to test on all of them.

2. **Set up automated builds**: Configure your CI to produce builds for distribution.

3. **Cache dependencies**: Use caching to speed up your CI/CD pipeline, as shown in the Fyrox workflow.

4. **Test game-specific logic**: Add custom tests for your game logic in addition to engine tests.

5. **Automate deployment**: Set up automatic deployment to distribution platforms when builds pass tests.

## Troubleshooting CI/CD Issues

If you encounter issues with your CI/CD pipeline:

1. **Check platform-specific dependencies**: Different platforms require different dependencies.

2. **Verify WASM configuration**: WebAssembly builds have specific requirements.

3. **Review cargo configuration**: Ensure your Cargo.toml file is correctly configured.

4. **Check disk space**: CI environments may have limited disk space; optimize your build process accordingly.

5. **Monitor timeout limits**: CI providers often have timeout limits; optimize long-running jobs.

Sources: [.github/workflows/ci.yml]()