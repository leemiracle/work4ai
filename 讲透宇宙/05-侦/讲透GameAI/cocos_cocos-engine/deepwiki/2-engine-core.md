<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 2 Engine Core · fetched 2026-11-12 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/globals.d.ts
- EngineErrorMap.md
- cocos/core/algorithm/index.ts
- cocos/core/data/class-decorator.ts
- cocos/core/data/class-stash.ts
- cocos/core/data/class.ts
- cocos/core/data/decorators/component.ts
- cocos/core/data/decorators/editable.ts
- cocos/core/data/decorators/override.ts
- cocos/core/data/decorators/property.ts
- cocos/core/data/decorators/serializable.ts
- cocos/core/data/decorators/utils.ts
- cocos/core/data/utils/attribute-defines.ts
- cocos/core/event/callbacks-invoker.ts
- cocos/core/event/event-target-factory.ts
- cocos/core/event/event-target.ts
- cocos/core/event/eventify.ts
- cocos/core/event/index.ts
- cocos/core/platform/debug.ts
- cocos/core/platform/index.ts
- cocos/core/platform/sys.ts
- cocos/core/platform/visible-rect.ts
- cocos/core/utils/js-typed.ts
- cocos/core/utils/js.ts
- cocos/game/director.ts
- cocos/game/game.ts
- cocos/rendering/custom/binary-archive.ts
- cocos/rendering/custom/index.jsb.ts
- cocos/rendering/custom/index.ts
- cocos/rendering/custom/serialization.ts
- cocos/rendering/deferred/deferred-pipeline.ts
- cocos/rendering/index.jsb.ts
- cocos/rendering/index.ts
- cocos/rendering/legacy/index.jsb.ts
- cocos/rendering/legacy/index.ts
- cocos/rendering/post-process/index.ts
- cocos/root.jsb.ts
- cocos/root.ts
- editor/assets/default_renderpipeline/builtin-pipeline.ts.meta
- exports/custom-pipeline-post-process.ts
- exports/custom-pipeline.ts
- exports/legacy-pipeline.ts
- native/cocos/core/Root.cpp
- native/cocos/core/Root.h
- native/cocos/core/builtin/DebugInfos.cpp
- predefine.ts
- tests/core/ccclass.test.ts
- tests/core/decorator.test.ts
- tests/core/eventify.test.ts
- tests/core/logging.test.ts

</details>



This document describes the core engine systems of the Cocos Creator engine, focusing on configuration, the main game loop, and scene management. It provides a technical overview of the foundational runtime systems that underpin all higher-level features.

**Scope:**  
- Engine initialization and configuration
- The main game loop and director system
- Scene graph and node/component management
- Core utility functions and patterns

For details on the build system and feature toggles, see [Package System and Configuration](#2.1). For rendering, see [Rendering System](#3). For animation, see [Animation System](#5).

---

## Purpose and Scope

The Engine Core is responsible for:
- Loading and applying engine configuration
- Managing the main game loop and update cycle
- Handling scene graph structure, node hierarchy, and component lifecycle
- Providing core utilities and error handling mechanisms

It acts as the foundation for all runtime features, including rendering, animation, and user interaction.

---

## High-Level Architecture

The Engine Core sits at the heart of the runtime, bridging configuration, the game loop, and the scene graph. The following diagram shows its relationship to other major systems:

### Diagram: Engine Core in Overall Architecture

```mermaid
graph TB
    "cc.config.json[\"cc.config.json\"]" --> "EngineFeatures[\"Engine Features\"]"
    "EngineFeatures" --> "GameDirector[\"Game/Director (cocos/game/game.ts)\"]"
    "GameDirector" --> "SceneGraph[\"Scene Graph\"]"
    "SceneGraph" --> "NodeSystem[\"Node System (cocos/scene-graph)\"]"
    "SceneGraph" --> "ComponentSystem[\"Component System (cocos/scene-graph)\"]"
    "GameDirector" --> "RootSystem[\"Root (cocos/root.ts)\"]"
    "RootSystem" --> "RenderPipeline[\"Render Pipeline\"]"
```
Sources:  
- [cocos/game/game.ts:187-190]()
- [cocos/root.ts:67-70]()

---

## Engine Initialization and Configuration

The engine loads configuration from files such as `cc.config.json` and applies feature toggles and constants at startup. This configuration determines which engine features are enabled and how the engine is optimized. The `Game` class [cocos/game/game.ts:187-190]() is central to this process, handling the initialization sequence and applying settings.

**Key responsibilities:**
- Reading configuration files
- Setting up feature flags and constants
- Initializing core systems

**Related code:**
- Configuration loading and feature toggles are handled in the engine's startup scripts and configuration files. The `IGameConfig` interface [cocos/game/game.ts:55-184]() defines the structure for game configuration, allowing overrides for various settings categories like `SettingsCategory.PROFILING`, `SettingsCategory.SCREEN`, `SettingsCategory.RENDERING`, `SettingsCategory.ASSETS`, `SettingsCategory.ANIMATION`, and `SettingsCategory.PHYSICS`.

**For more details:**  
See [Package System and Configuration](#2.1).

Sources:  
- [cocos/game/game.ts:55-184]()
- [cocos/game/game.ts:187-190]()

---

## Main Game Loop and Director

The main game loop is managed by the `Director` system, which is responsible for:
- Advancing the simulation by updating all active scenes and nodes
- Managing scene transitions and the scene lifecycle
- Scheduling updates for components and systems

The `Game` class [cocos/game/game.ts:187-190]() initializes the engine, including the `Director` singleton [cocos/game/game.ts:41](), which then orchestrates the main loop. The `sys` namespace [cocos/core/platform/sys.ts:56-56]() provides platform-specific information and capabilities, influencing how the game loop behaves across different environments.

**Key code entities:**
- `director` (singleton, manages the main loop) [cocos/game/director.ts]()
- `Game` (initializes the engine and director) [cocos/game/game.ts:187-190]()
- `sys` (platform detection and capabilities) [cocos/core/platform/sys.ts:56-56]()
- `Root` (manages the render pipeline and ties together the scene and rendering subsystems) [cocos/root.ts:67-70]()

### Diagram: Game Loop and Director System

```mermaid
flowchart TD
    GameInit["Game.init() (cocos/game/game.ts)"] --> DirectorInit["Director.init() (cocos/game/director.ts)"]
    DirectorInit --> RootInit["Root.initialize() (cocos/root.ts)"]
    DirectorInit --> SysInfo["sys (cocos/core/platform/sys.ts)"]
    DirectorInit --> ScreenAdapter["screenAdapter (pal/screen-adapter)"]
    DirectorInit --> Pacer["Pacer (pal/pacer)"]
    DirectorInit --> AssetManagerInit["assetManager.init() (cocos/asset/asset-manager/asset-manager)"]
    DirectorInit --> BuiltinResMgrInit["builtinResMgr.initBuiltinRes() (cocos/asset/asset-manager/builtin-res-mgr)"]
    DirectorInit --> SplashScreen["SplashScreen (cocos/game/splash-screen.ts)"]
    DirectorInit --> DebugSetting["_resetDebugSetting (cocos/core/platform/debug.ts)"]
    DirectorInit --> InputInit["input.init() (cocos/input)"]
    DirectorInit --> DeviceManagerInit["deviceManager.init() (cocos/gfx)"]
    DirectorInit --> LayersInit["Layers.init() (cocos/scene-graph)"]
    DirectorInit --> DirectorMainLoop["Director.mainLoop()"]
    DirectorMainLoop --> UpdateScene["Update Active Scene"]
    DirectorMainLoop --> RenderScene["Render Active Scene"]
    DirectorMainLoop --> SchedulerUpdate["Scheduler.update()"]
    DirectorMainLoop --> GarbageCollection["garbageCollectionManager.mainLoop()"]
```

Sources:  
- [cocos/game/game.ts:320-320]()
- [cocos/game/game.ts:32-41]()
- [cocos/core/platform/sys.ts:56-56]()
- [cocos/root.ts:67-70]()
- [cocos/game/director.ts:1-955]()

For more details on the game loop and director, see [Game Loop and Director](#2.2).

---

## Scene Graph and Node System

The scene graph is a hierarchical structure of nodes, each of which can have components attached. This system is responsible for:
- Managing the parent-child relationships between nodes
- Handling transforms and spatial organization
- Enabling the component-based architecture

The `Node` class [cocos/scene-graph/node.ts]() represents a fundamental building block in the scene, allowing for hierarchical organization. Components, derived from `Component` [cocos/scene-graph/component.ts](), can be attached to nodes to add specific behaviors and functionalities. The engine also provides mechanisms for bridging native C++ `Node` implementations via JavaScript Bindings (JSB).

**Key code entities:**
- `Node` (represents a node in the scene graph) [cocos/scene-graph/node.ts]()
- `Component` (base class for all attachable behaviors) [cocos/scene-graph/component.ts]()
- Scene management utilities

### Diagram: Scene Graph and Node/Component System

```mermaid
graph TD
    Scene["Scene (cocos/scene-graph/scene.ts)"] --> Node["Node (cocos/scene-graph/node.ts)"]
    Node --> Component["Component (cocos/scene-graph/component.ts)"]
    Node --> ChildNode["Node (child)"]
    Component --> CustomComponent["User-defined Component"]
    Node -- "JSB Bridge" --> NativeNode["Native C++ Node Implementation"]
```

Sources:  
- [cocos/scene-graph/node.ts]()
- [cocos/scene-graph/component.ts]()

For more details, see [Scene Graph and Node System](#2.3).

---

## Error Handling and Debugging

The engine core includes mechanisms for error reporting, warnings, and debugging support. This includes:
- Warning and error utilities (e.g., `warnID`, `errorID`, `logID`) [cocos/core/platform/debug.ts:27-28]()
- Development-only checks and assertions [cocos/core/platform/debug.ts:27-28]()
- Debugging helpers for property definitions and component management

The `EngineErrorMap.md` file [EngineErrorMap.md]() provides a comprehensive catalog of error codes and their corresponding messages, which are also mapped in the native C++ `DebugInfos.cpp` [native/cocos/core/builtin/DebugInfos.cpp:30-628]() for consistent error reporting across platforms. The `_resetDebugSetting` function [cocos/core/platform/debug.ts:121-121]() allows dynamic adjustment of debug output levels.

**Key code entities:**
- `log`, `warn`, `error`, `assert`, `debug` functions [cocos/core/platform/debug.ts:65-116]()
- `warnID`, `errorID`, `logID` for localized error messages [cocos/core/platform/debug.ts:27-28]()
- `EngineErrorMap.md` (error code catalog) [EngineErrorMap.md]()
- `DebugInfos.cpp` (native error mapping) [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

For more details, see [Error Handling and Debugging](#2.4).

Sources:  
- [cocos/core/platform/debug.ts:27-28]()
- [cocos/core/platform/debug.ts:65-116]()
- [cocos/core/platform/debug.ts:121-121]()
- [EngineErrorMap.md]()
- [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

---

## Relationship to Other Systems

The Engine Core is foundational and interacts with nearly all other subsystems. It is especially closely related to:
- [Rendering System](#3): The core manages the scene and root, which are inputs to the rendering pipeline. The `Root` class [cocos/root.ts:67-70]() directly manages the `pipeline` [cocos/root.ts:129-132]() and `customPipeline` [cocos/root.ts:137-140]() instances.
- [Animation System](#5): The scene graph and node/component system are the basis for animation targets.
- [UI System](#4): UI nodes and components are managed as part of the scene graph.

---

## Summary Table: Key Engine Core Entities

| System/Entity         | File/Location                        | Description                                 |
|-----------------------|--------------------------------------|---------------------------------------------|
| `Game`                | `cocos/game/game.ts`                 | Engine initialization and configuration     |
| `director`            | `cocos/game/director.ts`             | Main game loop and scene management         |
| `Root`                | `cocos/root.ts`                      | Manages rendering and pipeline integration  |
| `Node`                | `cocos/scene-graph/node.ts`          | Scene graph node                            |
| `Component`           | `cocos/scene-graph/component.ts`     | Base class for attachable behaviors         |
| `sys`                 | `cocos/core/platform/sys.ts`         | Platform detection and capabilities         |
| `debug` utilities     | `cocos/core/platform/debug.ts`       | Error reporting and logging                 |
| `EngineErrorMap.md`   | `EngineErrorMap.md`                  | Catalog of engine error codes               |
| `DebugInfos.cpp`      | `native/cocos/core/builtin/DebugInfos.cpp` | Native mapping for error messages           |

Sources:  
- [cocos/game/game.ts:187-190]()
- [cocos/game/director.ts:1-955]()
- [cocos/root.ts:67-70]()
- [cocos/scene-graph/node.ts]()
- [cocos/scene-graph/component.ts]()
- [cocos/core/platform/sys.ts:56-56]()
- [cocos/core/platform/debug.ts:27-28]()
- [EngineErrorMap.md]()
- [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

---

## Further Reading

- [Package System and Configuration](#2.1)
- [Game Loop and Director](#2.2)
- [Scene Graph and Node System](#2.3)
- [Error Handling and Debugging](#2.4)
- [Asset Management](#2.5)
- [Rendering System](#3)
- [Animation System](#5)

---

