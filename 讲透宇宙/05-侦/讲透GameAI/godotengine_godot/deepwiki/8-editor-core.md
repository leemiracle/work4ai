<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 8 Editor Core · fetched 2026-11-12 -->

# Editor Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/docks/filesystem_dock.cpp
- editor/docks/filesystem_dock.h
- editor/docks/scene_tree_dock.cpp
- editor/docks/scene_tree_dock.h
- editor/editor_data.cpp
- editor/editor_data.h
- editor/editor_node.cpp
- editor/editor_node.h
- editor/file_system/dependency_editor.cpp
- editor/file_system/dependency_editor.h
- editor/run/editor_run.cpp
- editor/run/editor_run.h
- editor/run/run_instances_dialog.cpp
- editor/scene/editor_scene_tabs.cpp
- editor/scene/editor_scene_tabs.h
- editor/scene/scene_tree_editor.cpp
- editor/scene/scene_tree_editor.h
- misc/extension_api_validation/4.7-stable/GH-124447.txt
- platform/android/java/editor/src/main/java/org/godotengine/editor/GodotGame0.kt
- platform/android/java/editor/src/main/java/org/godotengine/editor/GodotGame1.kt
- scene/main/node.compat.inc

</details>



## Purpose and Scope

The Editor Core coordinates Godot’s editor UI, editor-specific state, plugins, and scene-editing tools. This page gives a high-level map of those relationships; the linked child pages cover each subsystem in detail. `EditorNode` is the central organizing entity, while `EditorData` holds state such as open scenes and plugin registrations. [editor/editor_node.h:125-127]()[editor/editor_data.h:106-146]()

- [EditorNode](#8.1) — Editor UI, scene operations, and lifecycle.
- [EditorData](#8.2) — Editor state, scene history, plugin states, and custom types.
- [EditorInterface](#8.3) — Public API for editor access from plugins and scripts.
- [EditorPlugin System](#8.4) — Plugin base class, extension points, and lifecycle.
- [Scene Management](#8.5) — Scene tree dock, scene workflows, and reparenting.
- [Project Manager](#8.6) — Project creation, import, and project-list management.
- [Editor Debugger](#8.7) — Debugger UI, profiling, and remote debugging.

## Architecture Overview

`EditorNode` derives from `Node` and includes editor state and plugin definitions. Its implementation brings together UI, docks, scene tools, debugging, importing, exporting, and other editor subsystems. `EditorData` complements this orchestrator by maintaining open-scene records, plugin registrations, custom types, and undo/redo-related state. [editor/editor_node.h:33-38]()[editor/editor_node.h:125-127]()[editor/editor_node.cpp:52-81]()[editor/editor_data.h:106-146]()

**Title: Editor Core — Natural-Language Responsibilities and Code Entities**

```mermaid
flowchart LR
    Orchestrate["Coordinate editor"] --> EditorNode["EditorNode"]
    StoreState["Store editor and scene state"] --> EditorData["EditorData"]
    ExposeAPI["Expose editor access"] --> EditorInterface["EditorInterface"]
    Extend["Provide editor extensions"] --> EditorPlugin["EditorPlugin"]
    EditScene["Edit scene hierarchy"] --> SceneTreeDock["SceneTreeDock"]
    RepresentTree["Represent scene nodes in UI"] --> SceneTreeEditor["SceneTreeEditor"]
    BrowseFiles["Browse project files"] --> FileSystemDock["FileSystemDock"]
    SwitchScenes["Switch open scenes"] --> EditorSceneTabs["EditorSceneTabs"]
```

Sources: [editor/editor_node.h:125-127](), [editor/editor_node.cpp:67-71](), [editor/editor_data.h:106-146](), [editor/docks/scene_tree_dock.h:53-54](), [editor/scene/scene_tree_editor.h:44-45](), [editor/docks/filesystem_dock.h:89-90](), [editor/scene/editor_scene_tabs.cpp:87-101]()

## Core Components

### EditorNode

`EditorNode` is the editor’s central coordinator and a `Node` subclass. Its header defines scene and project menu actions, while its implementation includes the editor’s docks, main-screen and scene tools, debugger, import/export systems, and plugin-related components. See [EditorNode](#8.1) for its responsibilities and lifecycle. [editor/editor_node.h:125-127]()[editor/editor_node.h:148-183]()[editor/editor_node.cpp:52-81]()

Sources: [editor/editor_node.h:125-127](), [editor/editor_node.h:148-183](), [editor/editor_node.cpp:52-81]()

### EditorData

`EditorData` stores editor-managed state. Its `EditedScene` record includes a scene root, packed scene, path, selection, editor states, and selection history; the class also tracks plugin registrations and custom types. `EditorSelectionHistory` supports navigation among edited objects and nested properties. See [EditorData](#8.2) for details. [editor/editor_data.h:43-68]()[editor/editor_data.h:106-146]()

Sources: [editor/editor_data.h:43-68](), [editor/editor_data.h:106-146]()

### EditorInterface

`EditorNode` includes `editor/editor_interface.h`, showing the interface as part of the editor’s integration surface. The public API’s methods and intended plugin usage are covered in [EditorInterface](#8.3). [editor/editor_node.cpp:69-71]()

Sources: [editor/editor_node.cpp:69-71]()

## Plugin Architecture

The editor includes an `EditorPlugin` base class and an `EditorPluginList`; `EditorData` stores editor plugin references and provides methods to add, remove, and enumerate them. These entities form the code-level basis for editor extensions. For plugin hooks and lifecycle details, see [EditorPlugin System](#8.4). [editor/editor_node.cpp:121-123]()[editor/editor_data.h:131-132]()[editor/editor_data.h:173-177]()

**Title: Editor Plugin Concepts and Code Entities**

```mermaid
flowchart LR
    Register["Register editor plugin"] --> AddPlugin["EditorData::add_editor_plugin"]
    AddPlugin --> StorePlugins["EditorData::editor_plugins"]
    StorePlugins --> Plugin["EditorPlugin"]
    Query["Find editor by name"] --> GetEditor["EditorData::get_editor_by_name"]
    PluginAPI["Access editor API"] --> Interface["EditorInterface"]
    Orchestrator["Coordinate editor systems"] --> EditorNode["EditorNode"]
```

Sources: [editor/editor_data.h:131-132](), [editor/editor_data.h:157-177](), [editor/editor_node.cpp:69-71](), [editor/editor_node.cpp:121-123]()

## Scene and Project Editing

Scene editing connects `EditorData`’s per-scene records with `EditorSceneTabs`, `SceneTreeDock`, and `SceneTreeEditor`. The scene tree dock references both `EditorData` and `SceneTreeEditor`; the latter obtains the edited scene root through the scene tree. The dock also connects selection and inspector workflows to editor components. See [Scene Management](#8.5) for scene loading, saving, and hierarchy operations. [editor/editor_data.h:114-128]()[editor/docks/scene_tree_dock.h:33-34]()[editor/docks/scene_tree_dock.h:147-149]()[editor/scene/scene_tree_editor.cpp:64-68]()[editor/docks/scene_tree_dock.cpp:126-131]()

Sources: [editor/editor_data.h:114-128](), [editor/docks/scene_tree_dock.h:33-34](), [editor/docks/scene_tree_dock.h:147-149](), [editor/scene/scene_tree_editor.cpp:64-68](), [editor/docks/scene_tree_dock.cpp:126-131]()

## Editor Tools and Adjacent Subsystems

The editor core is integrated with specialized tools rather than implementing every workflow in `EditorNode`. For example, `FileSystemDock` is an editor dock that works with `EditorFileSystem` and resource-loading and saving facilities; `EditorSceneTabs` signals tab changes and uses `EditorData` to retrieve scene paths. The debugger is also among the subsystems included by `EditorNode`. See [Project Manager](#8.6) for project-level workflows and [Editor Debugger](#8.7) for debugging. [editor/docks/filesystem_dock.h:33-35]()[editor/docks/filesystem_dock.h:89-90]()[editor/docks/filesystem_dock.cpp:33-40]()[editor/scene/editor_scene_tabs.cpp:87-101]()[editor/scene/editor_scene_tabs.cpp:121-124]()[editor/editor_node.cpp:57-60]()

Sources: [editor/docks/filesystem_dock.h:33-35](), [editor/docks/filesystem_dock.h:89-90](), [editor/docks/filesystem_dock.cpp:33-40](), [editor/scene/editor_scene_tabs.cpp:87-101](), [editor/scene/editor_scene_tabs.cpp:121-124](), [editor/editor_node.cpp:57-60]()

---

