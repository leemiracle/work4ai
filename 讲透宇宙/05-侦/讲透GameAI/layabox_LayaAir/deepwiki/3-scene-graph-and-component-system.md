<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 3 Scene Graph and Component System · fetched 2026-11-12 -->

# Scene Graph and Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/Const.ts
- src/layaAir/laya/bridge/Bridge3DCamera.ts
- src/layaAir/laya/bridge/Bridge3DData.ts
- src/layaAir/laya/bridge/Bridge3DScene3D.ts
- src/layaAir/laya/bridge/Bridge3DSceneInternal.ts
- src/layaAir/laya/bridge/Bridge3DSprite.ts
- src/layaAir/laya/bridge/ModuleDef.ts
- src/layaAir/laya/bridge/render/Bridge3DContext.ts
- src/layaAir/laya/bridge/render/Bridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DContext.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderProcess.ts
- src/layaAir/laya/bridge/render/WebBridge3DRenderProcess.ts
- src/layaAir/laya/components/Component.ts
- src/layaAir/laya/components/Script.ts
- src/layaAir/laya/d3/component/Script3D.ts
- src/layaAir/laya/display/Area2D.ts
- src/layaAir/laya/display/Node.ts
- src/layaAir/laya/display/Scene.ts
- src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts
- src/layaAir/laya/display/Scene2DSpecial/Scene2DSpecialManager.ts
- src/layaAir/laya/events/Event.ts
- src/layaAir/laya/events/InputManager.ts
- src/samples/2d/Camera2DDemo.ts

</details>



**Purpose**: This document describes the scene graph and component system in LayaAir, which provides the hierarchical node structure for organizing display objects and the component-based architecture for attaching behavior and rendering capabilities to nodes.

**Scope**: This document covers:
- The `Node` class hierarchy and parent-child relationships [src/layaAir/laya/display/Node.ts:36-36]().
- The component system with its lifecycle management [src/layaAir/laya/components/Component.ts:13-256]().
- High-level 2D and 3D scene graph integration, including the Bridge3D system [src/layaAir/laya/bridge/Bridge3DSprite.ts:49-73]().
- Links to specialized scripting systems and child pages for deep technical details.

For detailed technical specifications on the lifecycle and node implementation, see [Node Hierarchy and Component Lifecycle](#3.1).
For scene loading, open/close lifecycles, and the full `laya/bridge` render process details, see [Scene Loading and the 3D-in-2D Bridge](#3.2).

---

## Node Hierarchy

The scene graph in LayaAir is built on the `Node` base class, which manages all objects displayed in the runtime display list [src/layaAir/laya/display/Node.ts:29-31](). The display list is a tree structure where each node can maintain child display objects [src/layaAir/laya/display/Node.ts:31-31]().

### Node Class Structure

The following diagram maps the logical hierarchy to specific classes and files within the codebase.

Title: Node Hierarchy and Code Entity Mapping
```mermaid
graph TB
    Node["Node<br/>(laya/display/Node.ts)"]
    Sprite["Sprite<br/>(laya/display/Sprite.ts)"]
    Sprite3D["Sprite3D<br/>(laya/d3/core/Sprite3D.ts)"]
    Stage["Stage<br/>(laya/display/Stage.ts)"]
    Scene["Scene<br/>(laya/display/Scene.ts)"]
    Scene3D["Scene3D<br/>(laya/d3/core/scene/Scene3D.ts)"]
    GWidget["GWidget<br/>(laya/ui2/GWidget.ts)"]
    Area2D["Area2D<br/>(laya/display/Area2D.ts)"]
    Camera2D["Camera2D<br/>(laya/display/Scene2DSpecial/Camera2D.ts)"]
    
    Node --> Sprite
    Node --> Sprite3D
    Node --> GWidget
    Sprite --> Stage
    Sprite --> Scene
    Sprite --> Area2D
    Sprite --> Camera2D
    Sprite3D --> Scene3D
```

**Sources**: [src/layaAir/laya/display/Node.ts:36-36](), [src/layaAir/laya/display/Node.ts:22-26](), [src/layaAir/laya/display/Area2D.ts:16-17](), [src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts:15-15]()

### Parent-Child Relationships

Nodes maintain parent-child relationships through internal arrays and bit-flags. The `Node` class provides a standard interface for manipulating this hierarchy, including `addChild` and `removeChild`.

- **Node Types**: Nodes use `_nodeType` to distinguish between 2D (`0`), 3D (`1`), and New UI (`2`) nodes [src/layaAir/laya/display/Node.ts:70-72]().
- **Bit Flags**: State is managed via `NodeFlags`, such as `ACTIVE`, `DISPLAY`, and `HAS_SCRIPT` [src/layaAir/laya/Const.ts:13-37]().
- **Logical Containers**: Nodes can define a `_$container` to redirect child operations (like `addChild`) to a sub-node while maintaining the logical parent-child link [src/layaAir/laya/display/Node.ts:78-88]().

For details on the specific implementation of these relationships and the `Node` base class, see [Node Hierarchy and Component Lifecycle](#3.1).

**Sources**: [src/layaAir/laya/display/Node.ts:51-88](), [src/layaAir/laya/Const.ts:13-37]()

---

## Component System

LayaAir uses a component-based architecture where functionality is modularized and attached to nodes via components.

### Component Base Class

The `Component` class is the base class for all behaviors. It maintains a reference to its `owner` node [src/layaAir/laya/components/Component.ts:30-30]() and tracks its own lifecycle status via `_status` (0: Unawaked, 1: Awaked, 2: Starting, 3: Started, 4: Destroyed) [src/layaAir/laya/components/Component.ts:24-24]().

Title: Component Type Mapping
```mermaid
graph LR
    Component["Component<br/>(laya/components/Component.ts)"]
    Script["Script<br/>(laya/components/Script.ts)"]
    Script3D["Script3D<br/>(laya/d3/component/Script3D.ts)"]
    Widget["Widget<br/>(laya/components/Widget.ts)"]
    
    Component --> Script
    Script --> Script3D
    Component --> Widget
```

**Sources**: [src/layaAir/laya/components/Component.ts:13-38](), [src/layaAir/laya/components/Script.ts:15-28](), [src/layaAir/laya/d3/component/Script3D.ts:7-8]()

### Component Lifecycle

The lifecycle is driven by the `ComponentDriver`, which is held by the node's scene or the stage [src/layaAir/laya/components/Component.ts:262-263](). Key methods are called in a specific sequence:

| Method | Execution Context | Code Reference |
| :--- | :--- | :--- |
| `onAwake` | Called when component is first initialized. | [src/layaAir/laya/components/Component.ts:254-256]() |
| `onEnable` | Called when component or owner becomes active. | [src/layaAir/laya/components/Component.ts:268-269]() |
| `onDisable` | Called when the component or owner becomes inactive. | [src/layaAir/laya/components/Component.ts:213-214]() |
| `onDestroy` | Called when the component is removed or destroyed. | [src/layaAir/laya/components/Component.ts:221-222]() |

For a detailed breakdown of the lifecycle flow and `ComponentDriver` execution, see [Node Hierarchy and Component Lifecycle](#3.1).

**Sources**: [src/layaAir/laya/components/Component.ts:248-285]()

---

## Scripting and Input

### Script Component
The `Script` class extends `Component` to provide automatic event wiring. When a script is enabled, it automatically registers for physics and input events if the corresponding methods are implemented in the subclass [src/layaAir/laya/components/Script.ts:33-62](). `Script3D` is maintained as an alias for `Script` to ensure backward compatibility [src/layaAir/laya/d3/component/Script3D.ts:7-8]().

### Input Management
Input is handled by the `InputManager`, which coordinates mouse, touch, and keyboard events across the node hierarchy [src/layaAir/laya/events/InputManager.ts:28-28](). It tracks the active touch target (`_touchTarget`) and manages multi-touch state via `TouchInfo` [src/layaAir/laya/events/InputManager.ts:89-95](). It also supports event capturing via `onMouseDownCapture` [src/layaAir/laya/events/InputManager.ts:78-78]().

**Sources**: [src/layaAir/laya/components/Script.ts:15-62](), [src/layaAir/laya/events/InputManager.ts:28-119]()

---

## 2D and 3D Integration

LayaAir provides advanced integration between 2D and 3D spaces, allowing 3D objects to be nested within 2D hierarchies.

### Area2D and Camera2D
`Area2D` provides a localized 2D coordinate space that can be controlled by a `Camera2D` [src/layaAir/laya/display/Area2D.ts:16-17](). This system allows for screen-to-world coordinate transformations via `transformPoint` [src/layaAir/laya/display/Area2D.ts:147-174]() and camera-based culling within 2D scenes [src/layaAir/laya/display/Area2D.ts:106-110]().

### Bridge3D System
The `Bridge3D` system allows for high-performance embedding of 3D content into 2D scenes.
- **Bridge3DSprite**: A 2D/3D bridge container that allows 3D node trees to be managed as 2D children [src/layaAir/laya/bridge/Bridge3DSprite.ts:44-49](). It uses `pixelsPerUnit` to define the conversion ratio between 3D units and 2D pixels [src/layaAir/laya/bridge/Bridge3DSprite.ts:169-171]().
- **Bridge3DScene3D**: An optimized `Scene3D` implementation that handles the 3D rendering pipeline for bridged objects [src/layaAir/laya/bridge/Bridge3DScene3D.ts:31-32]().
- **Bridge3DCamera**: A specialized camera for rendering 3D nodes within 2D contexts, supporting 2D pixel-to-3D unit scaling [src/layaAir/laya/bridge/Bridge3DCamera.ts:1-25]().

For details on scene open/close lifecycles and the underlying render processes (`Bridge3DScene3D`, `Bridge3DCamera`, and render execution), see [Scene Loading and the 3D-in-2D Bridge](#3.2).

**Sources**: [src/layaAir/laya/display/Area2D.ts:16-111](), [src/layaAir/laya/bridge/Bridge3DSprite.ts:44-73](), [src/layaAir/laya/bridge/Bridge3DScene3D.ts:31-42]()

---

