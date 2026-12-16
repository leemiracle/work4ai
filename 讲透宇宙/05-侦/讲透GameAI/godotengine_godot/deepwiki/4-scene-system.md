<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 4 Scene System · fetched 2026-11-12 -->

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/os/main_loop.cpp
- core/os/main_loop.h
- doc/classes/Control.xml
- doc/classes/MainLoop.xml
- doc/classes/MultiplayerAPI.xml
- doc/classes/Node.xml
- doc/classes/SceneTree.xml
- doc/classes/Viewport.xml
- doc/classes/Window.xml
- scene/gui/control.cpp
- scene/gui/control.h
- scene/main/node.cpp
- scene/main/node.h
- scene/main/scene_tree.cpp
- scene/main/scene_tree.h
- scene/main/viewport.cpp
- scene/main/viewport.h
- scene/main/window.cpp
- scene/main/window.h
- scene/resources/packed_scene.cpp
- scene/resources/packed_scene.h

</details>



## Purpose and Scope

The Scene System is the core framework for organizing, rendering, and managing game objects in Godot. It provides a hierarchical tree structure where all game entities are represented as nodes, orchestrates their lifecycle, manages rendering targets, and processes frame updates. This page covers the overall architecture and interaction between major scene system components.

For detailed information on specific subsystems, refer to the child pages:
- **Node Hierarchy** — Document the `Node` class as the base for all scene objects: see [Node Hierarchy](#4.1)
- **SceneTree & MainLoop** — Document the `SceneTree` as the main loop implementation: see [SceneTree & MainLoop](#4.2)
- **Viewport System** — Document the `Viewport` class as a rendering surface and input handler: see [Viewport System](#4.3)
- **Control & UI System** — Document the `Control` class as the foundation for all GUI elements: see [Control & UI System](#4.4)
- **Window Management** — Document the `Window` class as a top-level or embedded display surface: see [Window Management](#4.5)
- **CanvasItem System** — Document the `CanvasItem` class for 2D rendering: see [CanvasItem System](#4.6)
- **Animation System** — Overview of the animation system: see [Animation System](#4.7)
- **AnimationPlayer & AnimationMixer** — Direct playback control: see [AnimationPlayer & AnimationMixer](#4.8)
- **AnimationTree & AnimationNodes** — Advanced blending and state machines: see [AnimationTree & AnimationNodes](#4.9)
- **TileMap System** — Tile-based map components: see [TileMap System](#4.10)
- **GUI Controls** — Common GUI controls: see [GUI Controls](#4.11)
- **Physics System** — Physics servers and collision shapes: see [Physics System](#4.12)
- **Navigation System** — Navigation servers and pathfinding: see [Navigation System](#4.13)
- **Audio System** — AudioServer and player nodes: see [Audio System](#4.14)

---

## Architecture Overview

The Scene System bridges abstract execution loops (`MainLoop`) with concrete scene graph objects (`Node`, `Viewport`, `Control`, `Window`, `CanvasItem`).

### Scene System Code Entities
```mermaid
graph TB
    subgraph "Core Loop (core/os/)"
        MainLoop["MainLoop"]
        SceneTree["SceneTree"]
    end
    
    subgraph "Scene Graph (scene/main/ & scene/gui/)"
        Node["Node"]
        Viewport["Viewport"]
        Control["Control"]
        Window["Window"]
        CanvasItem["CanvasItem"]
    end
    
    subgraph "Resources (scene/resources/)"
        PackedScene["PackedScene"]
        World2D["World2D"]
        World3D["World3D"]
    end
    
    MainLoop --> SceneTree
    SceneTree --> Node
    Node --> Viewport
    Viewport --> Control
    Viewport --> Window
    Node --> CanvasItem
    
    Viewport --> World2D
    Viewport --> World3D
    Control --> CanvasItem
    Node --> PackedScene
```

Sources: [scene/main/node.h:54-55](), [scene/main/viewport.h:98-99](), [scene/gui/control.h:45-46]()

---

## Core Components

| Component | File | Responsibilities |
| :--- | :--- | :--- |
| `MainLoop` | `core/os/main_loop.h` | Abstract base class defining the game loop interface. |
| `SceneTree` | `scene/main/scene_tree.h` | Manages node hierarchy, processing frames, groups, and scene transitions. |
| `Node` | [scene/main/node.h:54-55]() | Base class for all scene objects; provides tree structure and lifecycle notifications. |
| `Viewport` | [scene/main/viewport.h:98-99]() | Rendering target and input handling boundary; manages 2D/3D worlds. |
| `Control` | [scene/gui/control.h:45-46]() | UI base class with anchor-based positioning, layout management, and theming. |
| `Window` | `scene/main/window.h` | Native or embedded window management, inheriting from `Viewport`. |
| `PackedScene` | [scene/resources/packed_scene.cpp:62-64]() | Resource that stores a serialized node tree for instantiation. |

Sources: [scene/main/node.h:54-55](), [scene/main/viewport.h:98-99](), [scene/gui/control.h:45-46](), [scene/resources/packed_scene.cpp:62-64]()

---

## Scene Graph Structure

Nodes are organized in a tree hierarchy where each node can have multiple children but only one parent. The root of the tree is managed by the `SceneTree`. For details, see [Node Hierarchy](#4.1).

### Scene Tree Node Hierarchy
```mermaid
graph TB
    SceneTree["SceneTree"]
    Root["Root (Window)"]
    Node1["Node (Player)"]
    Node2["Node (Level)"]
    Viewport1["SubViewport"]
    Control1["Control (HUD)"]
    
    SceneTree -->|"root"| Root
    Root -->|"add_child()"| Node1
    Root -->|"add_child()"| Node2
    Node1 -->|"add_child()"| Viewport1
    Node2 -->|"add_child()"| Control1
```

Sources: [scene/main/scene_tree.cpp:156-173](), [scene/main/node.cpp:107-169]()

---

## Node Lifecycle

Nodes follow a specific sequence of notifications when entering or exiting the `SceneTree`. For more details, see [Node Hierarchy](#4.1).

### Node Lifecycle - Enter Tree Flow
```mermaid
sequenceDiagram
    participant Code
    participant Parent
    participant Node
    participant SceneTree
    
    Code->>Parent: add_child(node)
    Parent->>Node: _propagate_enter_tree()
    Node->>Node: NOTIFICATION_ENTER_TREE
    Node->>Node: _enter_tree() virtual
    Node->>SceneTree: node_added(this)
    
    Note over Node: For each child recursively
    Node->>Node: child->_propagate_enter_tree()
    
    Note over Node: After all children enter
    Node->>Node: _propagate_ready()
    Node->>Node: NOTIFICATION_READY
    Node->>Node: _ready() virtual
```

Sources: [scene/main/node.cpp:107-169](), [doc/classes/Node.xml:25-38]()

---

## Processing System

The `SceneTree` manages frame updates. Nodes can subscribe to idle processing (`_process`) or physics processing (`_physics_process`). 

Nodes control their behavior using `ProcessMode` [scene/main/node.h:79-85]():
- `PROCESS_MODE_INHERIT`: Follow parent behavior [scene/main/node.cpp:122-132]().
- `PROCESS_MODE_PAUSABLE`: Stop when `SceneTree` is paused.
- `PROCESS_MODE_WHEN_PAUSED`: Run only when paused.
- `PROCESS_MODE_ALWAYS`: Run regardless of pause state.
- `PROCESS_MODE_DISABLED`: Stop processing entirely.

Sources: [scene/main/node.h:79-85](), [scene/main/node.cpp:122-132]()

---

## Viewport and UI System

### Viewport System
`Viewport` nodes serve as rendering surfaces and input event dispatchers. They manage `World2D` and `World3D` rendering environments [doc/classes/Viewport.xml:7-12](). For full documentation, see [Viewport System](#4.3).

### Control and UI
`Control` nodes form the base for user interfaces, implementing anchor-based positioning, minimum sizing, and layout constraints [doc/classes/Control.xml:3-18](). For details, see [Control & UI System](#4.4).

Sources: [scene/main/viewport.h:98-99](), [scene/gui/control.h:45-46](), [doc/classes/Viewport.xml:7-12](), [doc/classes/Control.xml:3-18]()

---

## Summary

The Scene System provides the hierarchical backbone of Godot, coordinating node lifecycles, tree management, rendering via viewports, and UI layout processing.

Refer to the child pages for complete technical documentation:
- [Node Hierarchy](#4.1)
- [SceneTree & MainLoop](#4.2)
- [Viewport System](#4.3)
- [Control & UI System](#4.4)
- [Window Management](#4.5)
- [CanvasItem System](#4.6)
- [Animation System](#4.7)
- [AnimationPlayer & AnimationMixer](#4.8)
- [AnimationTree & AnimationNodes](#4.9)
- [TileMap System](#4.10)
- [GUI Controls](#4.11)
- [Physics System](#4.12)
- [Navigation System](#4.13)
- [Audio System](#4.14)

Sources: [scene/main/node.h:54-55](), [scene/main/viewport.h:98-99](), [scene/gui/control.h:45-46]()

---

