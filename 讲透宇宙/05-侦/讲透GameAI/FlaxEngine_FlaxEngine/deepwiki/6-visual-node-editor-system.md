<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 6 Visual Node Editor System · fetched 2026-11-12 -->

# Visual Node Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs

</details>



**Purpose**: This document provides a high-level overview of the Visject node-based visual editing system used throughout Flax Engine for visual scripting, animation graphs, material shaders, particle emitters, and behavior trees. Visject provides a unified surface-based editing framework where nodes can be spawned, connected, and evaluated.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Visject Surface Architecture](#6.1) — VisjectSurface control, context system, input handling, serialization, copy/paste, VisjectCM context menu, node/group archetypes, SurfaceStyle.
- [Node System and Archetypes](#6.2) — SurfaceNode base class, Box connections, type inference, node lifecycle, NodeElementArchetype, ResizableSurfaceNode, SurfaceComment, material/texture/tools archetypes.
- [Specialized Graph Editors](#6.3) — AnimGraphSurface, VisualScriptSurface, BehaviorTreeSurface, VisjectGraph/ShaderGraph runtimes, and MaterialGenerator HLSL code generation.

Sources: [Source/Editor/Surface/VisjectSurface.cs:19-26](), [Source/Editor/Surface/SurfaceNode.cs:36-42]()

---

## Architecture Overview

The Visject system is built around a container control (`VisjectSurface`) that hosts a root surface control (`SurfaceRootControl`) containing individual nodes (`SurfaceNode`) and comment boxes (`SurfaceComment`) linked via connection boxes (`Box`).

```mermaid
graph TB
    subgraph "Source/Editor/Surface/VisjectSurface.cs"
        VisjectSurface["VisjectSurface"]
    end
    
    subgraph "Source/Editor/Surface/SurfaceRootControl.cs"
        SurfaceRootControl["SurfaceRootControl"]
    end
    
    subgraph "Source/Editor/Surface/SurfaceNode.cs"
        SurfaceNode["SurfaceNode"]
    end
    
    subgraph "Source/Editor/Surface/Elements/Box.cs"
        Box["Box (InputBox/OutputBox)"]
    end
    
    subgraph "Source/Editor/Surface/ContextMenu/VisjectCM.cs"
        VisjectCM["VisjectCM"]
    end

    VisjectSurface -->|"_rootControl"| SurfaceRootControl
    SurfaceRootControl -->|"Contains Children"| SurfaceNode
    SurfaceNode -->|"Contains Elements"| Box
    VisjectSurface -->|"_cmPrimaryMenu"| VisjectCM
```

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-150](), [Source/Editor/Surface/SurfaceNode.cs:41-114](), [Source/Editor/Surface/Elements/Box.cs:18-64]()

---

## Visject Surface Architecture

The `VisjectSurface` class manages the high-level graph editing workspace, including panning, zooming, selection rectangles, context menus (`VisjectCM`), and undo/redo history tracking. It coordinates input processing through `InputActionsContainer` and delegates rendering of background grids and connections.

For detailed information on the surface control hierarchy, input handling, serialization, and styling, see [Visject Surface Architecture](#6.1).

```mermaid
graph LR
    subgraph "Source/Editor/Surface/VisjectSurface.cs"
        VS["VisjectSurface"]
    end
    subgraph "Source/Editor/Surface/VisjectSurface.Input.cs"
        Input["InputActionsContainer & Mouse Handling"]
    end
    subgraph "Source/Editor/Surface/ContextMenu/VisjectCM.cs"
        CM["VisjectCM Context Menu"]
    end
    
    VS -->|"Processes Input"| Input
    VS -->|"Spawns Nodes via"| CM
```

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-165](), [Source/Editor/Surface/VisjectSurface.Input.cs:17-45](), [Source/Editor/Surface/VisjectSurface.Draw.cs:12-160]()

---

## Node System and Archetypes

Nodes derive from `SurfaceNode` (or specialized subclasses like `ResizableSurfaceNode` and `SurfaceComment`) and are instantiated using metadata defined in `NodeArchetype` and `GroupArchetype`. Connection points are managed via `Box` elements (`InputBox` and `OutputBox`), which perform type validation and maintain connection line geometry using Bezier curves.

For detailed information on node lifecycles, archetypes, and custom node UI elements, see [Node System and Archetypes](#6.2).

Sources: [Source/Editor/Surface/SurfaceNode.cs:41-159](), [Source/Editor/Surface/SurfaceComment.cs:17-70](), [Source/Editor/Surface/Elements/Box.cs:18-64]()

---

## Specialized Graph Editors

Flax embeds the Visject framework into multiple editors across the engine:
- **Materials**: `MaterialGenerator` translates material graphs into HLSL shader code (`MaterialGenerator.Material.cpp`).
- **Visual Scripts**: Provides flow control, variable access, and debugging integration.
- **Animations & Behavior Trees**: `AnimGraphSurface` and `BehaviorTreeSurface` manage state machines (`Animation.StateMachine`) and task trees.

For detailed information on specialized graph implementations and code generators, see [Specialized Graph Editors](#6.3).

Sources: [Source/Editor/Surface/Archetypes/Material.cs:46-75](), [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp:9-20](), [Source/Editor/Surface/Archetypes/Animation.StateMachine.cs:24-80]()

---

## Code Entity Reference

| Concept | Class / Struct Name | File Path |
| :--- | :--- | :--- |
| **Surface Control** | `VisjectSurface` | [Source/Editor/Surface/VisjectSurface.cs]() |
| **Node Base** | `SurfaceNode` | [Source/Editor/Surface/SurfaceNode.cs]() |
| **Connection Box** | `Box`, `InputBox`, `OutputBox` | [Source/Editor/Surface/Elements/Box.cs]() |
| **Comment Box** | `SurfaceComment` | [Source/Editor/Surface/SurfaceComment.cs]() |
| **Context Menu** | `VisjectCM` | [Source/Editor/Surface/ContextMenu/VisjectCM.cs]() |
| **Material Code Gen**| `MaterialGenerator` | [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.h]() |

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-40](), [Source/Editor/Surface/SurfaceNode.cs:36-45](), [Source/Editor/Surface/Elements/Box.cs:14-25]()

---

