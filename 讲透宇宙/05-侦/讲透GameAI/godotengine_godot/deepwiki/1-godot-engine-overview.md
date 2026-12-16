<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 1 Godot Engine Overview · fetched 2026-11-12 -->

# Godot Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/PULL_REQUEST_TEMPLATE.md
- CONTRIBUTING.md
- README.md
- core/config/project_settings.cpp
- core/config/project_settings.h
- core/core_bind.cpp
- core/core_bind.h
- core/input/input_map.compat.inc
- core/os/os.cpp
- core/os/os.h
- doc/classes/ClassDB.xml
- doc/classes/Marshalls.xml
- doc/classes/OS.xml
- doc/classes/ProjectSettings.xml
- doc/classes/ResourceLoader.xml
- doc/classes/Variant.xml
- drivers/unix/os_unix.cpp
- drivers/unix/os_unix.h
- editor/icons/README.md
- main/main.cpp
- main/main.h
- modules/gdscript/README.md
- modules/gdscript/tests/README.md
- modules/gdscript/tests/scripts/project.godot
- modules/gdscript/tests/test_completion.h
- platform/android/README.md
- platform/ios/README.md
- platform/linuxbsd/README.md
- platform/macos/README.md
- platform/visionos/README.md
- platform/web/README.md
- platform/windows/README.md
- platform/windows/os_windows.cpp
- platform/windows/os_windows.h

</details>



This page introduces the Godot Engine repository at a high level: what it contains, how it is structured, and how its major subsystems relate to each other. It serves as an onboarding starting point for navigating the codebase.

For build system details, see [Build System](#2). For individual subsystem deep-dives and third-party dependencies, refer to the child pages:
- [Major Systems](#1.1)
- [Third-Party Libraries](#1.2)

---

## Repository Structure

The repository is a monorepo containing the engine runtime, editor, platform backends, optional modules, third-party libraries, and class reference documentation.

| Directory | Contents |
|-----------|----------|
| `core/` | Fundamental types, object model, OS abstraction, I/O, configuration |
| `scene/` | Scene graph, nodes, GUI controls, animation, resources |
| `servers/` | Rendering, physics, audio, navigation, display, text servers |
| `modules/` | Optional compiled-in modules (GDScript, C#/Mono, etc.) |
| `editor/` | Full editor UI and tools (compiled only when `TOOLS_ENABLED`) |
| `platform/` | Platform-specific OS and display implementations |
| `drivers/` | Low-level hardware drivers (Vulkan, D3D12, GLES3, file I/O, audio) |
| `main/` | Engine entry point and initialization sequence (`main/main.cpp`) |
| `thirdparty/` | Bundled third-party libraries |
| `doc/` | Class reference documentation in XML format |
| `tests/` | Unit and integration test suite |

Sources: [main/main.cpp:31-157](), [README.md:1-27]()

---

## Build Configurations

The same source tree produces three distinct binary types, selected at compile time via the SCons build system:

| Build Type | Compile Flag | Contents |
|---|---|---|
| Editor | `target=editor` | Runtime + full editor UI + import pipeline (`TOOLS_ENABLED`) |
| Debug export template | `target=template_debug` | Runtime + debug helpers, no editor (`DEBUG_ENABLED`) |
| Release export template | `target=template_release` | Minimal runtime only |

The `editor/` directory is guarded throughout by `#ifdef TOOLS_ENABLED` [main/main.cpp:120-142](). The `Main` class checks flags at runtime to decide which `MainLoop` to instantiate [main/main.cpp:164-168]().

Sources: [main/main.cpp:118-142](), [README.md:35-46]()

---

## High-Level Architecture

The engine is organized into layers, from low-level OS abstractions to high-level scene and editor nodes. The diagram below maps system names to the primary C++ classes that implement them.

**Diagram: Engine Layered Architecture (Code Entities)**

```mermaid
graph TD
  subgraph "Platform Layer"
    OS_Win["OS_Windows" platform/windows/os_windows.h]
    OS_Unix["OS_Unix" drivers/unix/os_unix.h]
    DS["DisplayServer" servers/display/display_server.h]
  end

  subgraph "Core Layer"
    OS["OS" core/os/os.h]
    PS["ProjectSettings" core/config/project_settings.h]
    Obj["Object" core/object/object.h]
    ClassDB["ClassDB" core/object/class_db.h]
    Input["Input" core/input/input.h]
  end

  subgraph "Server Layer"
    RS["RenderingServer" servers/rendering/rendering_server.h]
    PHS2["PhysicsServer2D" servers/physics_2d/physics_server_2d.h]
    PHS3["PhysicsServer3D" servers/physics_3d/physics_server_3d.h]
    AS["AudioServer" servers/audio/audio_server.h]
    TS["TextServer" servers/text/text_server.h]
  end

  subgraph "Scene Layer"
    SceneTree["SceneTree" scene/main/scene_tree.h]
    Node["Node" scene/main/node.h]
    Viewport["Viewport" scene/main/viewport.h]
    Window["Window" scene/main/window.h]
    Control["Control" scene/gui/control.h]
  end

  subgraph "Scripting Layer"
    GDScript["GDScript" modules/gdscript/gdscript.h]
    CSharp["CSharpLanguage" modules/mono/csharp_script.h]
    ScriptLang["ScriptLanguage" core/object/script_language.h]
  end

  subgraph "Editor Layer"
    Main["Main" main/main.cpp]
    EditorNode["EditorNode" editor/editor_node.h]
  end

  OS_Win --> OS
  OS_Unix --> OS
  OS --> Main
  PS --> Main
  Main --> SceneTree
  Main --> RS
  Main --> AS
  Main --> PHS2
  Main --> PHS3
  Main --> DS
  SceneTree --> Node
  Node --> Viewport
  Viewport --> Window
  Window --> Control
  GDScript --> ScriptLang
  CSharp --> ScriptLang
  ScriptLang --> Obj
  Obj --> ClassDB
  EditorNode --> SceneTree
```

Sources: [main/main.cpp:31-110](), [core/os/os.h:46-145](), [core/config/project_settings.h:1-25]()

---

## Engine Initialization Sequence

The `Main` class in [main/main.cpp]() is responsible for bootstrapping the engine, initializing singletons, and running the main loop.

**Diagram: Main Startup Sequence**

```mermaid
sequenceDiagram
  participant Exe as "OS Entry Point"
  participant Main as "Main (main/main.cpp)"
  participant Core as "Core Singletons"
  participant Servers as "Server Singletons"
  participant Loop as "MainLoop (SceneTree / EditorNode)"

  Exe->>Main: "Main::setup(argc, argv)"
  Main->>Core: "Engine, ProjectSettings, Input, InputMap"
  Main->>Main: "Main::setup2()"
  Main->>Servers: "DisplayServer, RenderingServer, AudioServer"
  Main->>Main: "Main::start()"
  Main->>Loop: "new SceneTree() or EditorNode"
  loop "Per-frame Iteration"
    Exe->>Main: "Main::iteration()"
    Main->>Loop: "MainLoop::process()"
  end
  Exe->>Main: "Main::cleanup()"
```

Sources: [main/main.cpp:31-88](), [core/os/os.h:122-145]()

Singletons initialized during setup include `Engine`, `ProjectSettings` (`globals`), `Input` (`input`), `DisplayServer`, and `RenderingServer` [main/main.cpp:166-180]().

Sources: [main/main.cpp:166-180](), [core/config/project_settings.cpp:57-59]()

---

## Object and Type System

All engine objects inherit from `Object` [core/object/object.h](). The `ClassDB` singleton maintains a registry of all classes, methods, properties, and signals. This registry powers GDScript introspection, the editor inspector, and GDExtension bindings.

`Node` extends `Object` and forms the basis of the scene tree. `Resource` represents loadable/saveable data managed via `ResourceLoader` and `ResourceSaver` [core/core_bind.h:48-124]().

**Diagram: Core Type Hierarchy**

```mermaid
classDiagram
  class "Object" {
    +ClassDB registration
    +property system
    +signals and notifications
  }
  class "Resource" {
    +path management
    +ResourceLoader / ResourceSaver
  }
  class "Node" {
    +scene tree membership
    +_process() / _physics_process()
  }
  class "Viewport" {
    +RenderingServer viewport RID
    +input dispatch
  }
  class "Window" {
    +DisplayServer integration
  }
  class "Control" {
    +layout and anchors
    +theming
  }

  Object <|-- Resource
  Object <|-- Node
  Node <|-- Viewport
  Viewport <|-- Window
  Node <|-- CanvasItem
  CanvasItem <|-- Control
```

Sources: [core/object/object.h:120-230](), [core/core_bind.h:48-124](), [core/os/os.h:46-145]()

---

## Major Systems

Godot's functionality is divided into major subsystems that interact through well-defined APIs. For detailed documentation on each subsystem, see [Major Systems](#1.1).

- **Scene System**: Nodes, scene tree, viewports, GUI controls, and 2D/3D components.
- **Rendering System**: `RenderingServer`, `RenderingDevice`, Vulkan/D3D12/GLES3 drivers, and pipelines.
- **Scripting System**: GDScript, C#/.NET integration, GDExtension, and the `ScriptLanguage` interface.
- **Editor Core**: `EditorNode`, editor plugins, docks, inspector, and project management.

Sources: [main/main.cpp:67-88](), [core/core_bind.h:147-167]()

---

## Platform Layer

Platform-specific code resides in `platform/`. Each platform provides a concrete `OS` subclass (e.g., `OS_Windows` in [platform/windows/os_windows.h:92]() and Unix equivalents) handling process management, dynamic library loading, and timekeeping.

The abstract `OS` interface [core/os/os.h:46-145]() coordinates with `DisplayServer` for window management and input events.

Sources: [platform/windows/os_windows.cpp:31-90](), [core/os/os.h:46-145](), [drivers/unix/os_unix.cpp:31-55]()

---

## Third-Party Libraries

Godot bundles third-party libraries under `thirdparty/` for graphics, audio, physics, and file parsing to guarantee build reproducibility across platforms.

For detailed breakdowns of bundled libraries, versions, and licenses, see [Third-Party Libraries](#1.2).

Sources: [README.md:19-27]()

---

