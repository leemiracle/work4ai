<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 1 Overview · fetched 2026-11-12 -->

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

