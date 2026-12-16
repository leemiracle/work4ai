<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 5 Viewport and Scene Editing · fetched 2026-11-12 -->

# Viewport and Scene Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/Gizmo/RotationAxis.flax
- Content/Editor/Gizmo/ScaleAxis.flax
- Content/Editor/Gizmo/TranslationAxis.flax
- Source/Editor/Gizmo/DirectionGizmo.cs
- Source/Editor/Gizmo/GizmoBase.cs
- Source/Editor/Gizmo/IGizmoOwner.cs
- Source/Editor/Gizmo/TransformGizmo.cs
- Source/Editor/Gizmo/TransformGizmoBase.Draw.cs
- Source/Editor/Gizmo/TransformGizmoBase.Selection.cs
- Source/Editor/Gizmo/TransformGizmoBase.Settings.cs
- Source/Editor/Gizmo/TransformGizmoBase.Types.cs
- Source/Editor/Gizmo/TransformGizmoBase.cs
- Source/Editor/Options/ViewportOptions.cs
- Source/Editor/Options/VisualOptions.cs
- Source/Editor/SceneGraph/Actors/FoliageNode.cs
- Source/Editor/SceneGraph/Actors/StaticModelNode.cs
- Source/Editor/SceneGraph/SceneGraphNode.cs
- Source/Editor/Tools/Foliage/EditFoliageGizmo.cs
- Source/Editor/Viewport/Cameras/FPSCamera.cs
- Source/Editor/Viewport/Cameras/ViewportCamera.cs
- Source/Editor/Viewport/EditorGizmoViewport.cs
- Source/Editor/Viewport/EditorViewport.cs
- Source/Editor/Viewport/MainEditorGizmoViewport.cs
- Source/Editor/Viewport/PrefabWindowViewport.cs
- Source/Engine/Graphics/Enums.h
- Source/ThirdParty/FidelityFX/FidelityFX.Build.cs

</details>



## Purpose and Scope

This document provides a high-level overview of the 3D viewport, gizmos, scene manipulation tools, and debug drawing systems within the Flax Engine editor. The viewport and scene editing framework delivers interactive 3D window environments where developers can navigate scenes, inspect and select actors, transform objects using gizmos, and simulate gameplay in real-time.

As a parent page, this section summarizes the primary subsystem domains and links directly to detailed child pages:
- **Editor Viewport Architecture**: Covers `EditorViewport`, `EditorGizmoViewport`, camera models like `FPSCamera`, scene render tasks, debug drawing, and selection outlines. For details, see [Editor Viewport Architecture](#5.1).
- **Gizmo and Transform System**: Covers transformation gizmos (`TransformGizmo`, `TransformGizmoBase`), vertex snapping, `DirectionGizmo`, `GridGizmo`, and the `IGizmoOwner` contract. For details, see [Gizmo and Transform System](#5.2).
- **Game Window and Play Mode**: Covers the `GameWindow`, `ScaledRenderOutputControl`, play mode simulation lifecycles, and audio management. For details, see [Game Window and Play Mode](#5.3).

---

## Architectural Overview

The viewport system integrates UI control rendering (`RenderOutputControl`), scene render tasks (`SceneRenderTask`), camera controllers (`ViewportCamera`), and interactive tools (`GizmosCollection`) to provide a complete editing experience [Source/Editor/Viewport/EditorViewport.cs:22](), [Source/Editor/Viewport/EditorGizmoViewport.cs:32]().

```mermaid
graph TB
    sub[Natural Language Space: Viewport Subsystems]
    sub1["Viewport Control Foundation"]
    sub2["Gizmo & Transformation Tools"]
    sub3["Play Mode Simulation"]

    sub -.-> code[Code Entity Space: Classes & Interfaces]
    
    sub1 --> ROC["RenderOutputControl<br/>(FlaxEngine.GUI)"]
    ROC --> EV["EditorViewport<br/>Source/Editor/Viewport/EditorViewport.cs"]
    EV --> EGV["EditorGizmoViewport<br/>Source/Editor/Viewport/EditorGizmoViewport.cs"]
    
    sub2 --> IG["IGizmoOwner<br/>Source/Editor/Gizmo/IGizmoOwner.cs"]
    IG --> TGB["TransformGizmoBase<br/>Source/Editor/Gizmo/TransformGizmoBase.cs"]
    TGB --> TG["TransformGizmo<br/>Source/Editor/Gizmo/TransformGizmo.cs"]
    
    sub3 --> GW["GameWindow<br/>Source/Editor/Windows/GameWindow.cs"]
    GW --> SROC["ScaledRenderOutputControl"]
```
**Viewport and Editing Subsystem Architecture**

Sources: [Source/Editor/Viewport/EditorViewport.cs:22](), [Source/Editor/Viewport/EditorGizmoViewport.cs:21-36](), [Source/Editor/Gizmo/IGizmoOwner.cs:13](), [Source/Editor/Gizmo/TransformGizmoBase.cs:23]()

---

## 5.1 Editor Viewport Architecture

The viewport architecture establishes the foundational GUI control for rendering interactive 3D scenes. `EditorViewport` handles input gathering (such as mouse and keyboard states via `EditorViewport.Input`), coordinate projection, and camera management [Source/Editor/Viewport/EditorViewport.cs:22-148](). Derived classes such as `EditorGizmoViewport` add support for gizmo collections, raycasting, and tool interactions [Source/Editor/Viewport/EditorGizmoViewport.cs:21]().

Cameras like `FPSCamera` provide first-person flight and orbiting capabilities (`Alt + LMB`) [Source/Editor/Viewport/Cameras/FPSCamera.cs:15](). Rendering is driven by `SceneRenderTask` integration, supplemented by post-processing effects like `SelectionOutline` and debug drawing facilities (`ViewportDebugDrawData`) [Source/Editor/Viewport/MainEditorGizmoViewport.cs:31-155]().

For deep technical details on viewport inheritance, camera math, render task execution, and selection outlining, see [Editor Viewport Architecture](#5.1).

Sources: [Source/Editor/Viewport/EditorViewport.cs:22-148](), [Source/Editor/Viewport/EditorGizmoViewport.cs:21-36](), [Source/Editor/Viewport/Cameras/FPSCamera.cs:15-35](), [Source/Editor/Viewport/MainEditorGizmoViewport.cs:31-155]()

---

## 5.2 Gizmo and Transform System

Interactive manipulation of actors in the viewport is coordinated through the gizmo framework. The `IGizmoOwner` interface acts as a contract between viewports and gizmo tools, exposing properties for input state, undo buffers (`Undo`), and scene roots [Source/Editor/Gizmo/IGizmoOwner.cs:13-95]().

The base transformation logic resides in `TransformGizmoBase` and `TransformGizmo`, which handle translation, rotation, and scaling across world and local coordinate spaces [Source/Editor/Gizmo/TransformGizmoBase.cs:23](), [Source/Editor/Gizmo/TransformGizmo.cs:21](). Specialized tools include:
- `DirectionGizmo`: An on-screen orientation widget enabling quick axis snapping and camera alignment [Source/Editor/Gizmo/DirectionGizmo.cs:12]().
- `GridGizmo`: Visualizes spatial grid lines for alignment and snapping.
- **Vertex Snapping**: Allows precise alignment using mesh vertex data (e.g., via `StaticModelNode.OnVertexSnap`) [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]().

For detailed architectures of transformation math, snapping modes, and gizmo collections, see [Gizmo and Transform System](#5.2).

Sources: [Source/Editor/Gizmo/IGizmoOwner.cs:13-95](), [Source/Editor/Gizmo/TransformGizmoBase.cs:23](), [Source/Editor/Gizmo/TransformGizmo.cs:21](), [Source/Editor/Gizmo/DirectionGizmo.cs:12-25](), [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]()

---

## 5.3 Game Window and Play Mode

The `GameWindow` manages in-editor game simulation and rendering output. It inherits from or utilizes `ScaledRenderOutputControl` to handle resolution scaling and DPI adjustments during play mode [Source/Editor/Windows/GameWindow.cs:19-123]().

The play mode lifecycle is synchronized with the editor's state machine via `SimulationModule`, handling simulation start, pause, and stop transitions. Additionally, the window provides audio management controls (such as volume adjustments and muting) and configurable focus behavior upon entering play mode [Source/Editor/Windows/GameWindow.cs:127-165]().

For comprehensive details on play mode simulation states, audio controls, and window rendering scaling, see [Game Window and Play Mode](#5.3).

Sources: [Source/Editor/Windows/GameWindow.cs:19-165]()

---

