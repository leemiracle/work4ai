<!-- source: DeepWiki mcp.deepwiki.com · repo defold/defold · page 3 Engine Architecture · fetched 2026-11-12 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/meta.properties
- editor/resources/localization/en.editor_localization
- editor/resources/localization/pt_BR.editor_localization
- editor/resources/localization/ru.editor_localization
- editor/resources/localization/zh_CN.editor_localization
- editor/test/resources/save_data_project/game.project
- engine/crash/wscript
- engine/engine/content/wscript
- engine/engine/src/engine.cpp
- engine/engine/src/engine_private.h
- engine/engine/src/test/test_engine.cpp
- engine/engine/src/test/wscript
- engine/gameobject/wscript
- engine/gamesys/src/gamesys/gamesys.cpp
- engine/gamesys/src/gamesys/gamesys.h
- engine/gamesys/src/gamesys/test/test_gamesys.h
- engine/gamesys/src/gamesys/test/wscript
- engine/gamesys/src/waf_gamesys.py
- engine/gamesys/wscript
- engine/graphics/src/test/test_app_graphics.cpp
- engine/graphics/src/test/wscript
- engine/graphics/src/wscript
- engine/graphics/wscript
- engine/gui/wscript
- engine/hid/src/test/wscript
- engine/liveupdate/wscript
- engine/render/src/test/wscript
- engine/render/src/waf_render.py
- engine/render/wscript
- engine/resource/src/waf_resource.py
- engine/resource/wscript
- engine/script/wscript
- engine/tools/wscript

</details>



This document covers the core game engine runtime architecture and fundamental systems of the Defold engine. It focuses on the C++ engine implementation, core data structures, and system interactions during game execution.

For information about the editor architecture and tools, see [Editor Architecture](#4). For build system and asset compilation, see [Build System](#5).

## Core Architecture Overview

The Defold engine is built around a component-based game object system with integrated scripting, GUI, and rendering subsystems. The engine follows an entity-component architecture where game objects (`dmGameObject::Instance`) contain multiple components that provide specific functionality.

### Engine Core Systems

```mermaid
graph TB
    subgraph "Engine Core"
        Register["dmGameObject::HRegister<br/>Component Type Registry"]
        Collection["dmGameObject::HCollection<br/>Game World Container"]
        MessageSystem["dmMessage<br/>Inter-object Communication"]
    end
    
    subgraph "Game Object System"
        Instance["dmGameObject::HInstance<br/>Game Object Entity"]
        Prototype["dmGameObject::HPrototype<br/>Object Template"]
        ComponentWorlds["Component Worlds<br/>Type-specific Storage"]
    end
    
    subgraph "Component Types"
        ScriptComp["dmGameObject::ComponentType<br/>ResourceTypeScript"]
        GuiComp["dmGameSystem::GuiComponent<br/>ResourceTypeGui"]
        AnimComp["dmGameObject::ComponentType<br/>ResourceTypeAnim"]
    end
    
    subgraph "Scripting Integration"
        ScriptContext["dmScript::HContext<br/>Lua State Management"]
        LuaState["lua_State*<br/>LUA_CONTEXT_NAME"]
    end
    
    Register --> Collection
    Collection --> Instance
    Instance --> Prototype
    Collection --> ComponentWorlds
    ComponentWorlds --> ScriptComp
    ComponentWorlds --> GuiComp
    ComponentWorlds --> AnimComp
    
    ScriptContext --> LuaState
    ScriptComp --> ScriptContext
    
    Instance -.-> MessageSystem
    ComponentWorlds -.-> MessageSystem
```

Sources: [engine/engine/src/engine.cpp:143-164](), [engine/gamesys/src/gamesys/gamesys.cpp:125-155](), [engine/gamesys/src/gamesys/test/test_gamesys.h:160-191]()

The engine core consists of three primary subsystems:

- **Register**: Component type registry (`dmGameObject::HRegister`) managing all available component types and their lifecycle functions.
- **Collection**: Game world container (`dmGameObject::HCollection`) holding instances and providing message routing.
- **Message System**: Asynchronous communication infrastructure between game objects and components via `dmMessage` (implemented in `dlib`).

## Subsystem Architecture

The engine is divided into specialized systems that are initialized and updated by the main engine loop.

### Graphics and Rendering
The engine uses a multi-backend graphics abstraction. The `dmGraphics` layer handles low-level API calls (OpenGL, Vulkan, etc.), while `dmRender` manages the high-level frame state and draw calls.
For details, see [Graphics System](#3.2).

### GUI System
Defold features a retained-mode GUI system. GUI scenes are composed of nodes (Box, Text, Pie) and are scripted via a dedicated Lua context.
For details, see [GUI System](#3.3).

### Game Object and Component System
Game objects are the primary entities in the engine. They are containers for components, which provide logic (Scripts), visuals (Sprites, Models), and physics (CollisionObjects).
For details, see [Game Object System](#3.4) and [Game Components](#3.5).

### Resource Management
Assets are loaded and managed by the `dmResource` system. It supports asynchronous loading, resource mounting (archives, files), and Live Update for dynamic content.
For details, see [Resource Management](#3.6).

### Scripting System
Logic is primarily written in Lua. The engine integrates Lua/LuaJIT and exposes various APIs (`go.*`, `gui.*`, `sys.*`) to the script environment.
For details, see [Scripting System](#3.7).

### Input and Platform Abstraction
Input events from the OS (via GLFW) are processed by the `dmHID` (Human Interface Device) layer and routed through input bindings to scripts.
For details, see [Input and Platform Abstraction](#3.8).

## Core Lifecycle and Data Flow

### Engine Step and Update
The engine execution is driven by `dmEngineUpdate`. This function orchestrates the update of all subsystems by accessing contexts stored in the `ContextRegistry`.

```mermaid
graph TD
    EngineUpdate["dmEngineUpdate<br/>engine.cpp"] --> HIDUpdate["dmHID::Update<br/>HID_CONTEXT_NAME"]
    HIDUpdate --> ScriptUpdate["dmGameObject::Update<br/>GAMEOBJECT_CONTEXT_NAME"]
    ScriptUpdate --> PhysicsUpdate["dmPhysics::Step<br/>Physics Simulation"]
    PhysicsUpdate --> ComponentUpdate["Component Updates<br/>Sprite, Model, ParticleFX"]
    ComponentUpdate --> PostUpdate["dmGameObject::PostUpdate<br/>Transform Sync"]
    PostUpdate --> Render["dmRender::Render<br/>RENDER_CONTEXT_NAME"]
```

Sources: [engine/engine/src/engine.cpp:149-164](), [engine/engine/src/engine.cpp:90-91](), [engine/engine/src/test/test_engine.cpp:84-91]()

### System Interaction Table

| System | Primary Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Core** | `dmEngine::HEngine` | Orchestrates lifecycle and global contexts via `ContextRegistry`. |
| **Game Object** | `dmGameObject::HCollection` | Manages object hierarchies and component updates. |
| **Resource** | `dmResource::HFactory` | Handles loading and caching of `.arci/.arcd` data. |
| **Scripting** | `dmScript::HContext` | Manages Lua state and API bindings. |
| **Graphics** | `dmGraphics::HContext` | Abstraction over Vulkan/OpenGL/Metal/WebGPU. |
| **Physics** | `PhysicsContext` | Wraps Box2D (2D) and Bullet (3D). |

Sources: [engine/engine/src/engine.cpp:149-164](), [engine/gamesys/src/gamesys/test/test_gamesys.h:160-191](), [engine/gamesys/src/gamesys/gamesys.cpp:125-155]()

## Core Utility Library (dlib)
All engine subsystems rely on `dlib`, a foundational C++ utility library. It provides platform-independent abstractions for:
- **Networking**: Sockets (`dlib/ socket.h`) and HTTP client (`dlib/http/http_client.h`).
- **Memory**: Custom allocators and memory profiling (`dlib/memprofile.h`).
- **Threading**: Mutexes, threads, and a job system (`dmsdk/dlib/jobsystem.h`).
- **Data Structures**: Hash tables (`dlib/hash.h`), arrays, and buffers (`dlib/buffer.h`).

For details, see [Core Utility Library (dlib)](#3.9).

Sources: [engine/engine/src/engine.cpp:19-50](), [engine/gamesys/src/gamesys/test/test_gamesys.h:20-23]()

---

