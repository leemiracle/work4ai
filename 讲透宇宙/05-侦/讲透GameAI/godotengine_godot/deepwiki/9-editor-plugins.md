<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 9 Editor Plugins · fetched 2026-11-12 -->

# Editor Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/classes/EditorSettings.xml
- doc/classes/ScenePaint2DEditor.xml
- editor/run/game_view_plugin.cpp
- editor/run/game_view_plugin.h
- editor/scene/2d/scene_paint_2d_editor_plugin.cpp
- editor/scene/2d/scene_paint_2d_editor_plugin.h
- editor/scene/3d/node_3d_editor_constants.h
- editor/scene/3d/node_3d_editor_plugin.cpp
- editor/scene/3d/node_3d_editor_plugin.h
- editor/scene/3d/node_3d_editor_viewport.cpp
- editor/scene/3d/node_3d_editor_viewport.h
- editor/scene/canvas_item_editor_plugin.cpp
- editor/scene/canvas_item_editor_plugin.h
- editor/settings/editor_settings.cpp
- editor/settings/editor_settings.h
- modules/tilemap/editor/tile_set_atlas_source_editor.cpp
- modules/tilemap/editor/tile_set_atlas_source_editor.h
- scene/debugger/canvas_item_manipulator.cpp
- scene/debugger/canvas_item_manipulator.h
- scene/debugger/runtime_node_select.cpp
- scene/debugger/runtime_node_select.h
- scene/debugger/scene_debugger.cpp
- scene/debugger/scene_debugger.h
- scene/debugger/view_3d_controller.cpp
- scene/debugger/view_3d_controller.h
- scene/theme/icons/SCsub

</details>



This page provides an overview of the major built-in editor plugins in Godot, specifically those implementing the 2D editing viewport, the 3D editing viewport, the gizmo system used to visualize and manipulate `Node3D` objects, and specialized editors for animations and shaders. These plugins are built on top of the `EditorPlugin` base class [editor/register_editor_types.cpp:33-48]().

## Plugin Architecture Overview

Godot's built-in editor tools are structured as `EditorPlugin` subclasses. The `EditorNode` singleton acts as the central orchestrator, managing the lifecycle of these plugins and their integration into the editor UI [editor/editor_main_screen.h:34-35](). Plugins interact with the editor through the `EditorInterface` [editor/register_editor_types.cpp:45-45](), which provides access to `EditorSettings` [doc/classes/EditorSettings.xml:13-17](), the filesystem, and viewport management.

**Plugin Registration and Context Flow**

```mermaid
flowchart TD
    subgraph EditorCore ["Editor Core"]
        EN["EditorNode"]
        EI["EditorInterface"]
        ES["EditorSettings"]
    end

    subgraph PluginSystem ["Plugin System"]
        EP["EditorPlugin"]
        CIEP["CanvasItemEditorPlugin"]
        N3DEP["Node3DEditorPlugin"]
        APEP["AnimationPlayerEditorPlugin"]
        SE["ShaderEditorPlugin"]
    end

    subgraph GizmoSystem ["Gizmo System"]
        GP["EditorNode3DGizmoPlugin"]
        GZ["EditorNode3DGizmo"]
    end

    EN -- "manages" --> EP
    EI -- "provides access to" --> ES
    CIEP -- "inherits" --> EP
    N3DEP -- "inherits" --> EP
    APEP -- "inherits" --> EP
    
    N3DEP -- "uses" --> GP
    GP -- "instantiates" --> GZ
    GZ -- "attaches to" --> N3D["Node3D Entity"]
```

Sources: [editor/editor_main_screen.h:34-35](), [doc/classes/EditorSettings.xml:2-7](), [editor/scene/3d/node_3d_editor_plugin.h:34-35](), [editor/register_editor_types.cpp:45-48]()

---

## Major Built-in Editor Plugins

| Plugin Class | Source File | Editing Context | Key Responsibility |
|---|---|---|---|
| `CanvasItemEditorPlugin` | [editor/scene/canvas_item_editor_plugin.cpp:31-31]() | 2D viewport | Select, move, rotate, scale `CanvasItem` nodes |
| `Node3DEditorPlugin` | [editor/scene/3d/node_3d_editor_plugin.cpp:31-31]() | 3D viewport | Manipulate `Node3D` objects, manage camera navigation |
| `AnimationPlayerEditorPlugin` | [editor/animation/animation_player_editor_plugin.cpp:40-41]() | Animation timeline | Keyframe editing and track management |
| `ShaderEditorPlugin` | [editor/script/script_editor_plugin.cpp:61-61]() | Shader text editor | Edit GLSL shaders |

Each plugin integrates with the editor's undo/redo system via `EditorUndoRedoManager` [editor/editor_undo_redo_manager.cpp:47-49]() and retrieves project-independent configurations from `EditorSettings` [editor/settings/editor_settings.cpp:69-73]().

Sources: [editor/scene/canvas_item_editor_plugin.cpp:31-31](), [editor/scene/3d/node_3d_editor_plugin.cpp:31-31](), [editor/animation/animation_player_editor_plugin.cpp:40-41](), [editor/script/script_editor_plugin.cpp:61-61](), [editor/settings/editor_settings.cpp:69-73]()

---

## 2D Editor Plugin (CanvasItem Editor)

The `CanvasItemEditorPlugin` provides the primary 2D editing viewport. It handles selection of `CanvasItem` nodes (including `Node2D` and `Control`), transform operations, and snapping via the `SnapDialog` [editor/scene/canvas_item_editor_plugin.cpp:89-105](). The editor supports various display options such as grid visibility, rulers, and transformation handles with defined thresholds.

For detailed documentation, see [CanvasItem Editor](#9.1).

Sources: [editor/scene/canvas_item_editor_plugin.cpp:31-105](), [editor/scene/canvas_item_editor_plugin.h:76-90]()

---

## 3D Editor Plugin (Node3D Editor)

The `Node3DEditorPlugin` manages the 3D editing environment. It utilizes `Node3DEditorViewport` instances [editor/scene/3d/node_3d_editor_plugin.h:100-100]() to render the scene. Key features include camera navigation, multi-viewport arrangements, and transform tool modes.

For detailed documentation, see [Node3D Editor](#9.2).

Sources: [editor/scene/3d/node_3d_editor_plugin.cpp:31-115](), [editor/scene/3d/node_3d_editor_plugin.h:60-100]()

---

## Gizmo System

The gizmo system provides visual overlays and interactive handles for `Node3D` nodes. The `Node3DEditorPlugin` registers specialized plugins for different node types, such as `Camera3DGizmoPlugin`, `Light3DGizmoPlugin`, and `CollisionShape3DGizmoPlugin` [editor/scene/3d/node_3d_editor_plugin.cpp:51-71]().

**Gizmo Entity Mapping**

```mermaid
classDiagram
    class Node3D {
        +Transform3D transform
    }
    class EditorNode3DGizmo {
        +redraw()
        +set_handle()
    }
    class EditorNode3DGizmoPlugin {
        +create_gizmo(Node3D)
        +get_gizmo_name()
    }
    class MeshInstance3DGizmoPlugin {
        <<Internal>>
    }

    Node3D "1" <.. "1" EditorNode3DGizmo : "visualizes"
    EditorNode3DGizmoPlugin "1" --> "*" EditorNode3DGizmo : "produces"
    MeshInstance3DGizmoPlugin --|> EditorNode3DGizmoPlugin : "inherits"
```

Sources: [editor/scene/3d/node_3d_editor_gizmos.h:35-45](), [editor/scene/3d/node_3d_editor_plugin.cpp:66-71]()

### EditorNode3DGizmoPlugin
A base class that defines how gizmos are generated for specific nodes, producing specialized `EditorNode3DGizmo` instances for nodes in the 3D scene [editor/scene/3d/node_3d_editor_plugin.cpp:51-84]().

### EditorNode3DGizmo
The instance-level object attached to a `Node3D` that handles rendering lines and meshes in the 3D viewport and manages interaction handles [editor/scene/3d/node_3d_editor_plugin.h:135-137]().

For detailed documentation, see [Gizmo System](#9.3).

Sources: [editor/scene/3d/node_3d_editor_plugin.cpp:51-84](), [editor/scene/3d/node_3d_editor_plugin.h:135-137]()

---

## Animation Editor

The Animation Editor suite manages the lifecycle of animation tracks and libraries through the `AnimationPlayerEditorPlugin` [editor/animation/animation_player_editor_plugin.cpp:40-41](), coordinating sub-editors such as `AnimationTrackEditor` and `AnimationBezierEditor` [editor/animation/animation_track_editor.cpp:31-40]().

For detailed documentation, see [Animation Editor](#9.4).

Sources: [editor/animation/animation_track_editor.cpp:31-40](), [editor/animation/animation_player_editor_plugin.cpp:40-41]()

---

## Shader Editor

The Shader Editor provides a workspace for writing text-based shaders and editing node-based visual shaders. It includes components for syntax highlighting, live preview, and resource management [editor/script/script_editor_plugin.cpp:61-61]().

For detailed documentation, see [Shader Editor](#9.5).

Sources: [editor/register_editor_types.cpp:39-130](), [editor/script/script_editor_plugin.cpp:61-61]()

---

## Subpage References

| Page | Content |
|---|---|
| [CanvasItem Editor](#9.1) | 2D viewport: selection, transforms, snapping |
| [Node3D Editor](#9.2) | 3D viewport: camera navigation, transform tools |
| [Gizmo System](#9.3) | Detailed `EditorNode3DGizmo` and `EditorNode3DGizmoPlugin` API |
| [Animation Editor](#9.4) | AnimationPlayer and AnimationTree editing |
| [Shader Editor](#9.5) | Text-based and VisualShader graph editors |

Sources: [editor/scene/canvas_item_editor_plugin.cpp:31-40](), [editor/scene/3d/node_3d_editor_plugin.cpp:31-100](), [editor/register_editor_types.cpp:31-130]()

---

