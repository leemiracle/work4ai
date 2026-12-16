<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 18 Gizmos, Behaviors, and Utilities · fetched 2026-11-12 -->

# Gizmos, Behaviors, and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Behaviors/Meshes/index.ts
- packages/dev/core/src/Behaviors/Meshes/pointerDragBehavior.ts
- packages/dev/core/src/Behaviors/Meshes/pointerDragEvents.ts
- packages/dev/core/src/Gizmos/axisDragGizmo.ts
- packages/dev/core/src/Gizmos/axisScaleGizmo.ts
- packages/dev/core/src/Gizmos/boundingBoxGizmo.ts
- packages/dev/core/src/Gizmos/cameraGizmo.ts
- packages/dev/core/src/Gizmos/gizmo.ts
- packages/dev/core/src/Gizmos/gizmoManager.ts
- packages/dev/core/src/Gizmos/lightGizmo.ts
- packages/dev/core/src/Gizmos/planeDragGizmo.ts
- packages/dev/core/src/Gizmos/planeRotationGizmo.ts
- packages/dev/core/src/Gizmos/positionGizmo.ts
- packages/dev/core/src/Gizmos/rotationGizmo.ts
- packages/dev/core/src/Gizmos/scaleGizmo.ts

</details>



This section covers the interactive systems in Babylon.js that facilitate scene editing, object manipulation, and efficient 2D rendering. The **Gizmo System** provides visual tools for transforming nodes such as meshes, bones, and lights. The **Behavior System** offers a modular mechanism to add functionality to meshes or cameras without class inheritance. Additionally, the **Sprite System** supports performant rendering of 2D images, and the **Action Manager** enables event-driven interactions.

---

## Gizmo System

Gizmos are visual controllers rendered atop the main scene to provide handles for interactive manipulation of `TransformNode` objects including meshes, bones, and lights. They are rendered within a `UtilityLayerRenderer` to guarantee visibility regardless of scene state and minimize interference with scene picking `[packages/dev/core/src/Gizmos/gizmo.ts:123-129]()`.

### Core Architecture

The foundation is the abstract `Gizmo` class handling attachment to a target node or mesh and managing coordinate modes (Local vs World) and scaling to maintain consistent on-screen size `[packages/dev/core/src/Gizmos/gizmo.ts:60-160]()`. The `GizmoManager` orchestrates multiple gizmos and provides auto-picking of meshes to attach appropriate gizmos `[packages/dev/core/src/Gizmos/gizmoManager.ts:10-45]()`.

### Transform Gizmos Summary

| Gizmo Type          | Class Name           | Key Features                                                                                         |
|---------------------|----------------------|----------------------------------------------------------------------------------------------------|
| Position            | `PositionGizmo`      | 3-axis drag arrows (`AxisDragGizmo`) and 3-plane drag handles (`PlaneDragGizmo`) `[packages/dev/core/src/Gizmos/positionGizmo.ts:21-100]()` |
| Rotation            | `RotationGizmo`      | 3-plane rotation rings (`PlaneRotationGizmo`) for intuitive spherical rotation `[packages/dev/core/src/Gizmos/rotationGizmo.ts:20-110]()` |
| Scale               | `ScaleGizmo`         | 3-axis scaling boxes (`AxisScaleGizmo`) and center octahedron for uniform scaling `[packages/dev/core/src/Gizmos/scaleGizmo.ts:22-96]()`|
| Bounding Box        | `BoundingBoxGizmo`   | Visual box framing mesh with corner scaling and edge rotation anchors `[packages/dev/core/src/Gizmos/boundingBoxGizmo.ts:26-144]()`       |

### Specialized Gizmos

* `CameraGizmo`: Represents cameras visually including their frustum with interactive selection support `[packages/dev/core/src/Gizmos/cameraGizmo.ts:20-140]()`.

* `LightGizmo`: Provides visual handles for various light types, enabling direct viewport manipulation `[packages/dev/core/src/Gizmos/lightGizmo.ts:20-162]()`.

### Interaction and Signal Flow in Gizmos

Gizmos internally use `PointerDragBehavior` instances to intercept pointer events, compute drag deltas, and update attached nodes. This modular design ensures consistent handling of input and transformation behavior.

### Code Entity Diagram: Gizmo System

```mermaid
graph TD
    subgraph "Natural Language Space"
        TransformController["Transform Controller"]
        SceneEditorUI["Scene Editor UI"]
        ObjectHandles["Object Handles"]
    end

    subgraph "Code Entity Space"
        GizmoManager["GizmoManager"]
        PositionGizmo["PositionGizmo"]
        RotationGizmo["RotationGizmo"]
        ScaleGizmo["ScaleGizmo"]
        BoundingBoxGizmo["BoundingBoxGizmo"]
        CameraGizmo["CameraGizmo"]
        LightGizmo["LightGizmo"]
        
        AxisDragGizmo["AxisDragGizmo"]
        PlaneDragGizmo["PlaneDragGizmo"]
        PlaneRotationGizmo["PlaneRotationGizmo"]
        AxisScaleGizmo["AxisScaleGizmo"]

        GizmoManager --> PositionGizmo
        GizmoManager --> RotationGizmo
        GizmoManager --> ScaleGizmo
        GizmoManager --> BoundingBoxGizmo
        GizmoManager --> CameraGizmo
        GizmoManager --> LightGizmo

        PositionGizmo --> AxisDragGizmo
        PositionGizmo --> PlaneDragGizmo
        RotationGizmo --> PlaneRotationGizmo
        ScaleGizmo --> AxisScaleGizmo

        TransformController --> GizmoManager
        SceneEditorUI --> GizmoManager
        ObjectHandles --> GizmoManager
    end
```

Sources: `[packages/dev/core/src/Gizmos/gizmo.ts:20-180]()`, `[packages/dev/core/src/Gizmos/gizmoManager.ts]()` (overview), `[packages/dev/core/src/Gizmos/positionGizmo.ts:21-100]()`, `[packages/dev/core/src/Gizmos/rotationGizmo.ts:20-110]()`, `[packages/dev/core/src/Gizmos/scaleGizmo.ts:22-96]()`, `[packages/dev/core/src/Gizmos/boundingBoxGizmo.ts:26-144]()`, `[packages/dev/core/src/Gizmos/cameraGizmo.ts:20-140]()`, `[packages/dev/core/src/Gizmos/lightGizmo.ts:20-162]()`.

For implementation details, see the child page [Gizmo System](#18.1).

---

## Behaviors, Sprites, and Actions

### Mesh and Camera Behaviors

The Behavior system defines reusable components adhering to the `Behavior<T>` interface that can be attached to nodes to augment functionality with clear lifecycle events `[packages/dev/core/src/Behaviors/behavior.ts]()`.

One key built-in behavior is the `PointerDragBehavior` which enables dragging of meshes along specified axes or planes. It uses an internal drag plane mesh and pointer event observers to compute drag deltas and update attached mesh positions accordingly, exposing hooks such as `onDragObservable` for event-driven code `[packages/dev/core/src/Behaviors/Meshes/pointerDragBehavior.ts:22-176]()`.

Common mesh/camera behaviors include:

- `FramingBehavior`: Automatically frames a target mesh.
- `PointerDragBehavior`: Enables drag-based positional interaction.
- `FadeInOut` and `Interpolating`: Manage animations like fading or smooth interpolation.

### Sprite System

The sprite subsystem renders numerous 2D images ('sprites') efficiently using a single texture atlas. It comprises:

- `SpriteManager`: Manages sprite collections, handles picking, and batching `[packages/dev/core/src/Sprites/spriteManager.ts]()`.
- `SpriteRenderer`: Low-level draw calls implementation supporting instancing when GPU capabilities allow `[packages/dev/core/src/Sprites/spriteRenderer.ts]()`.

This design enables performant 2D overlays or UI elements within 3D scenes.

### Action Manager

The `ActionManager` subsystem provides an event-trigger system for meshes and scenes. Using triggers such as `OnPickTrigger`, developers can define actions responding to user inputs or other runtime conditions.

### Behavior Interaction Flow Diagram

This diagram shows how user pointer input flows through a behavior to mesh transformation in the system.

```mermaid
graph LR
    subgraph "User Input"
        PointerInfo["PointerInfo Events"]
    end

    subgraph "Behavior Logic"
        PDB["PointerDragBehavior"]
        PDB --> PointerInfo
        PDB --> DragPlane["_dragPlane"]
        PDB --> OnDragObs["onDragObservable"]
    end

    subgraph "Mesh Transformation"
        Mesh["AbstractMesh (attachedNode)"]
        PDB --> Mesh
    end

    subgraph "Code Entities"
        PointerDragBehavior_Class["PointerDragBehavior (class)"]
        OnDragObservable_Class["Observable<DragEvent>"]
        PointerEventTypes_Enum["PointerEventTypes (enum)"]
    end

    PointerDragBehavior_Class -.-> PDB
    OnDragObservable_Class -.-> OnDragObs
    PointerEventTypes_Enum -.-> PointerInfo
```

Sources: `[packages/dev/core/src/Behaviors/Meshes/pointerDragBehavior.ts:20-176]()`, `[packages/dev/core/src/Sprites/spriteManager.ts]()` (overview), `[packages/dev/core/src/Sprites/spriteRenderer.ts]()` (overview), `[packages/dev/core/src/Rendering/renderingManager.ts]()` (integration).

For complete information, see the child page [Behaviors, Sprites, and Actions](#18.2).

---

# Summary

The Gizmo, Behavior, Sprite, and ActionManager systems equip Babylon.js with powerful tools for scene editing, runtime interaction, and efficient 2D rendering. The **Gizmo System** offers a range of visual transform controls tailored for different node types and use cases. **Behaviors** provide modular augmentation of mesh and camera functionalities, facilitating complex interactions like dragging or framing. Meanwhile, the **Sprite System** supports high-performance 2D image rendering, and the **ActionManager** powers event-driven interactions.

Together, these subsystems enable developers to build interactive and visually rich applications in Babylon.js with extensibility and performance in mind.

For more detailed technical documentation on each topic, navigate to their respective child pages:

- [Gizmo System](#18.1)  
- [Behaviors, Sprites, and Actions](#18.2)

---

