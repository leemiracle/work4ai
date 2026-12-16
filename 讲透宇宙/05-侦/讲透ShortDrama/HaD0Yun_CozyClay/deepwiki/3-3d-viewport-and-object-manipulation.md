<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 3 3D Viewport and Object Manipulation · fetched 2026-11-12 -->

# 3D Viewport and Object Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- src/camera-follow.js
- src/controls.jsx
- src/dualview.jsx
- src/object-gizmo.jsx
- src/planview.jsx
- test/verify-camera-follow.mjs
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The CozyClay 3D environment provides a specialized dual-viewport system designed for cinematic blocking. It combines a production-standard **Shot View** with a top-down **Plan View**, allowing users to manipulate objects and characters while simultaneously monitoring the final framing. The interaction model is heavily inspired by the Unity Editor, utilizing a dedicated object gizmo for precise spatial control.

### System Overview

The editing environment is built on a React Three Fiber stack that operates in "demand-mode" rendering to conserve resources [src/dualview.jsx:113-118](). The system orchestrates multiple cameras and interaction layers to ensure that editing tools (like IK handles or transformation gizmos) do not appear in the final shot output.

The following diagram illustrates the relationship between the rendering system, the cameras, and the manipulation tools:

**Viewport and Interaction Architecture**
```mermaid
graph TD
    subgraph "React Three Fiber Canvas"
        DR["DualRender Component"]
        GL["WebGL Context"]
    end

    subgraph "Cameras & Viewports"
        SC["Shot Camera (SHOT_LAYER)"]
        PC["Plan Camera (PLAN_LAYER)"]
        PosC["Poser Camera (POSER_LAYER)"]
    end

    subgraph "Manipulation Tools"
        GZ["ObjectGizmo (GIZMO_LAYER)"]
        PB["PlanBoard Interactions"]
        FC["FlyControls (Input)"]
    end

    DR --> GL
    GL --> SC
    GL --> PC
    GL --> PosC
    
    SC -.-> GZ
    PC -.-> PB
    FC --> SC
    FC --> PosC

    style DR stroke-width:2px
    style GL stroke-dasharray: 5 5
```
**Sources:** [src/dualview.jsx:15-26](), [src/object-gizmo.jsx:4-5](), [src/controls.jsx:52-55]()

---

### Dual-Viewport Rendering
CozyClay uses a single WebGL context to render two distinct views via scissored regions [src/dualview.jsx:8-12](). 
- **Shot View:** Locked to a 16:9 aspect ratio, representing the final camera output [src/dualview.jsx:26]().
- **Plan View:** A bird's-eye orthographic projection used for spatial arrangement and actor path authoring [src/dualview.jsx:28]().

The system uses bitwise layers to manage visibility:
- `PLAN_LAYER`: Puck and wedge overlays for the top-down view [src/dualview.jsx:15-16]().
- `GIZMO_LAYER`: Transformation handles, hidden from the final export [src/dualview.jsx:22-24]().
- `INK`: A custom edge-detection shader provides a stylized "toon" outline for silhouettes [src/dualview.jsx:38-98]().

For implementation details, see **[Dual-Viewport Rendering](#3.1)**.

---

### Object Gizmo (Move / Rotate / Scale)
The `ObjectGizmo` component provides Unity-style direct manipulation of scene objects [src/object-gizmo.jsx:7-12](). It supports three primary modes: **Move** (W), **Rotate** (E), and **Scale** (R) [docs/unity-reference.md:17]().

**Key Features:**
- **Constant Screen Scaling:** Gizmos maintain a consistent size regardless of camera distance [src/object-gizmo.jsx:92-94]().
- **Pick Proxies:** Uses invisible fat volumes for reliable hit testing [src/object-gizmo.jsx:86-91]().
- **Snapping:** Translation snaps to 0.05m and rotation to 5° by default [src/object-gizmo.jsx:110-111]().
- **Screen-Space Ring:** An outer ring allows for rotation relative to the camera's view axis [src/object-gizmo.jsx:74-79]().

For implementation details, see **[Object Gizmo (Move / Rotate / Scale)](#3.2)**.

---

### Camera Controls and Plan View
CozyClay implements a unified control scheme for navigating the 3D space and managing the floor plan.

**FlyControls**
The `FlyControls` system maps the right mouse button to a first-person "flythrough" mode [src/controls.jsx:33-47]().
- **WASD + QE:** Movement and craning [src/controls.jsx:79-80]().
- **Alt + Left-Drag:** Orbits around a selection pivot [src/controls.jsx:46]().
- **Middle-Drag:** Pans the camera across its image plane [src/controls.jsx:45]().

**Plan View Interactions**
The `PlanBoard` (referenced in `planview.jsx`) provides a schematic interface for the scene.
- **Pucks:** Represent actors and cameras; can be dragged to position or rotated via outrigger handles [src/planview.jsx:77-87]().
- **Frustum Wedge:** Visualizes the camera's field of view on the floor [src/planview.jsx:47-52]().
- **Analytic Picking:** Hit testing is performed against 2D circles on the floor rather than 3D meshes for precision [src/planview.jsx:84-86]().

For implementation details, see **[Camera Controls and Plan View](#3.3)**.

---

### Manipulation Logic Flow
The following diagram maps the user input to the specific code entities responsible for transforming scene state.

**Interaction Logic Mapping**
```mermaid
graph LR
    subgraph "Input Handling"
        EV["PointerEvent"]
        FC["FlyControls.jsx"]
        GZ["ObjectGizmo.jsx"]
    end

    subgraph "Transform Logic"
        TP["translatePatch()"]
        RP["rotatePatch()"]
        SP["scalePatch()"]
    end

    subgraph "State Persistence"
        USO["updateSceneObject()"]
        SH["SceneHistoryStore"]
    end

    EV --> FC
    EV --> GZ
    
    GZ -- "Move Handle" --> TP
    GZ -- "Rotate Handle" --> RP
    GZ -- "Scale Handle" --> SP

    TP --> USO
    RP --> USO
    SP --> USO
    
    USO --> SH
```
**Sources:** [src/object-gizmo.jsx:5](), [src/scene-objects.js:5](), [src/controls.jsx:52](), [src/App.jsx:17]()

---

### Child Pages
- **[Dual-Viewport Rendering](#3.1)** — Scissored regions, Layer constants, Ink shader, and layout invalidation.
- **[Object Gizmo (Move / Rotate / Scale)](#3.2)** — Gizmo modes, pick proxies, snapping logic, and coordinate space patches.
- **[Camera Controls and Plan View](#3.3)** — FlyControls, PlanBoard pucks, and top-down authoring.

---

