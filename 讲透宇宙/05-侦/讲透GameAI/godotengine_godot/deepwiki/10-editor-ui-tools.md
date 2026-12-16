<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 10 Editor UI Tools · fetched 2026-11-12 -->

# Editor UI Tools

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

This page provides a high-level overview of the primary tool panels and systems within the Godot editor that facilitate project development. These include the FileSystem dock, Script Editor, Output log, property Inspector, and the project Export system.

These tools are distinct from the spatial editing plugins (2D/3D viewports) covered in [Editor Plugins](#9). For the central orchestrator that manages these tools, see `EditorNode` [editor/editor_node.h:120-228](). For the public API used to interact with these tools from plugins, see `EditorInterface` [editor/editor_node.h:37-43]().

---

## Subsystem Summary

| Page | Subsystem | Key Classes | Source Path |
|------|-----------|-------------|-------------|
| [FileSystem Dock](#10.1) | FileSystem Dock | `FileSystemDock`, `EditorFileSystem` | [editor/docks/filesystem_dock.h:88-212]() |
| [Script Editor](#10.2) | Script Editor | `ScriptEditor`, `ScriptTextEditor`, `CodeTextEditor` | [editor/script/script_text_editor.h:31-100]() |
| [EditorLog & Output](#10.3) | EditorLog & Output | `EditorLog` | [editor/editor_log.h:1-40]() |
| [Editor Inspector](#10.4) | Editor Inspector | `EditorInspector`, `EditorProperty`, `EditorResourcePicker` | [editor/inspector/editor_inspector.h:320-450]() |
| [Export System](#10.5) | Export System | `EditorExportPlatform`, `EditorExportPlugin` | [editor/export/editor_export.h:1-102]() |
| [Editor Dock Manager & Layout](#10.6) | Dock Management | `EditorDockManager`, `EditorBottomPanel` | [editor/docks/editor_dock_manager.h:77-115]() |

---

## High-Level Architecture

The editor UI is composed of various `Window` and `Control` nodes orchestrated by `EditorNode` [editor/editor_node.cpp:31-150](). Most specialized tools are implemented as `EditorPlugin` subclasses to leverage the internal signaling and lifecycle system [editor/editor_node.h:37-43]().

**Editor UI Tools — Ownership and Composition**

```mermaid
graph TD
    subgraph "Core Orchestration"
        EN["EditorNode"]
    end

    subgraph "UI Tool Entities"
        FSD["FileSystemDock"]
        SE["ScriptEditor"]
        EL["EditorLog"]
        EI["EditorInspector"]
        EXP["EditorExport"]
    end

    EN --> FSD
    EN --> SE
    EN --> EL
    EN --> EI
    EN --> EXP

    FSD --> EFS["EditorFileSystem"]
    SE --> STE["ScriptTextEditor"]
    STE --> CTE["CodeTextEditor"]
    EI --> EIP["EditorInspectorPlugin"]
    EI --> EP["EditorProperty"]
    EP --> ERP["EditorResourcePicker"]
```
Sources: [editor/editor_node.h:75-106](), [editor/inspector/editor_inspector.h:70-117](), [editor/docks/editor_dock_manager.h:79-115]()

---

## FileSystem Dock

The `FileSystemDock` provides the primary interface for managing project assets within the `res://` scope [editor/docks/filesystem_dock.h:88-95](). It relies on the `EditorFileSystem` singleton to monitor disk changes and maintain a dependency graph of resources [editor/file_system/editor_file_system.h:35-50]().

For details, see [FileSystem Dock](#10.1).

Sources: [editor/docks/filesystem_dock.h:88-95]()

---

## Script Editor

The Script Editor is a multi-tabbed environment for writing GDScript, C#, and Shaders. It is managed by `ScriptEditorPlugin` and uses the `ScriptEditor` node as its primary interface, built upon `CodeEdit` and `ScriptTextEditor` components [editor/script/script_text_editor.h:31-100]().

For details, see [Script Editor](#10.2).

Sources: [editor/script/script_text_editor.h:31-100]()

---

## EditorLog & Output

`EditorLog` handles the "Output" panel at the bottom of the editor, intercepting engine messages, standard output, and errors to display formatted logs with clickable file references [editor/editor_log.h:1-40]().

For details, see [EditorLog & Output](#10.3).

Sources: [editor/editor_log.h:1-40]()

---

## Editor Inspector

The Inspector is the central hub for property editing, dynamically generating UI based on the `PropertyList` of the selected `Object` [editor/inspector/editor_inspector.cpp:107-130]().

**Inspector Architecture — Code Entity Space**

```mermaid
graph LR
    subgraph "Data Model"
        OBJ["Object"]
        ES["EditorSelectionHistory"]
    end

    subgraph "UI Generation"
        INSP["EditorInspector"]
        EIP["EditorInspectorPlugin"]
    end

    subgraph "Property Widgets"
        EP_BASE["EditorProperty"]
        ERP["EditorResourcePicker"]
    end

    OBJ --> ES
    ES --> INSP
    INSP --> EIP
    EIP --> EP_BASE
    INSP --> ERP
```
Sources: [editor/inspector/editor_inspector.h:320-450](), [editor/inspector/editor_inspector.cpp:149-166](), [editor/inspector/editor_resource_picker.h:37-75]()

For details, see [Editor Inspector](#10.4).

Sources: [editor/inspector/editor_inspector.h:320-450]()

---

## Export System

The export system converts a project into a standalone executable, defined by the `EditorExportPlatform` base class and configured via export presets and platform-specific plugins [editor/export/editor_export.h:1-102]().

**Export Platform Hierarchy**

```mermaid
graph TD
    subgraph "Base System"
        EEP["EditorExportPlatform"]
    end

    subgraph "Platform Implementations"
        PC["EditorExportPlatformPC"]
        APPLE["EditorExportPlatformAppleEmbedded"]
        WEB["EditorExportPlatformWeb"]
    end

    EEP --> PC
    EEP --> APPLE
    EEP --> WEB
```
Sources: [editor/export/editor_export.h:1-102]()

For details, see [Export System](#10.5).

Sources: [editor/export/editor_export.h:1-102]()

---

## Editor Dock Manager & Layout

The editor uses `EditorDockManager` and `EditorBottomPanel` to handle floating/docked panels, bottom panel view states, editor themes, and custom layout persistence [editor/docks/editor_dock_manager.h:77-115]().

For details, see [Editor Dock Manager & Layout](#10.6).

Sources: [editor/docks/editor_dock_manager.h:77-115]()

---

