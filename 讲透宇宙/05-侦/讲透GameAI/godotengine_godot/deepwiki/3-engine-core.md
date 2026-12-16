<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 3 Engine Core · fetched 2026-11-12 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/config/project_settings.cpp
- core/config/project_settings.h
- core/core_bind.cpp
- core/core_bind.h
- core/os/os.cpp
- core/os/os.h
- doc/classes/ClassDB.xml
- doc/classes/Marshalls.xml
- doc/classes/OS.xml
- doc/classes/ProjectSettings.xml
- doc/classes/ResourceLoader.xml
- drivers/unix/os_unix.cpp
- drivers/unix/os_unix.h
- main/main.cpp
- main/main.h
- platform/windows/os_windows.cpp
- platform/windows/os_windows.h

</details>



This page provides an overview of the foundational systems that every Godot process depends on: the startup sequence, OS abstraction, project configuration, and fundamental data types and object model. These systems live primarily in the `core/` and `main/` directories.

For deeper coverage of individual subsystems, see:
- [Engine Initialization](#3.1) — Document the `Main` class and the engine startup sequence including setup phases, the main loop iteration, and cleanup.
- [OS Abstraction Layer](#3.2) — Document the `OS` abstract class and its platform-specific implementations for process management, file access, environment variables, and timekeeping.
- [ProjectSettings & EditorSettings](#3.3) — Document `ProjectSettings` for project-level configuration stored in `project.godot` and `EditorSettings` for project-independent editor configuration.
- [Core Types & String System](#3.4) — Document the `String`, `StringName`, `NodePath`, `Array`, `Dictionary`, and `Variant` types that form the foundation of Godot's data model.
- [Object & Signal System](#3.5) — Document the base `Object` class, its property system, signals and connections, `ClassDB` registration, and the notification system.
- [Input System](#3.6) — Document the `Input` singleton, `InputEvent` hierarchy, and how input is collected and dispatched through the engine.
- [Image & Texture System](#3.7) — Document the `Image` class for CPU-side pixel manipulation, supported formats, and the texture resource classes that wrap GPU-side images.
- [Math & Geometry Utilities](#3.8) — Document the core math types (`Vector2`, `Vector3`, `Basis`, `Transform`, `Quaternion`, `Color`), geometry utilities, A* pathfinding, and expression evaluation used throughout the engine.

---

## System Map

The engine core is not a monolith — it is a set of cooperating singletons and registries that are initialized in a strict order before any scene logic runs. The diagram below shows which major classes exist, where they live in the source tree, and how they relate to each other.

Title: Engine Core — Major Classes and Their Source Locations
```mermaid
graph TD
    Main["main/main.cpp<br/>Main (static class)"] --> Engine["core/config/engine.h<br/>Engine (singleton)"]
    Main --> OS["core/os/os.h<br/>OS (abstract singleton)"]
    Main --> ProjectSettings["core/config/project_settings.h<br/>ProjectSettings (singleton)"]
    Main --> ClassDB["core/object/class_db.h<br/>ClassDB (static registry)"]
    Main --> MessageQueue["core/object/message_queue.h<br/>MessageQueue (singleton)"]
    Main --> Input["core/input/input.h<br/>Input (singleton)"]

    ClassDB --> Object["core/object/object.h<br/>Object (base class)"]
    Object --> Variant["core/variant/variant.h<br/>Variant (dynamic type)"]
    Variant --> String["core/string/ustring.h<br/>String (Unicode string)"]
    Variant --> StringName["core/string/string_name.h<br/>StringName (interned string)"]
    Variant --> NodePath["core/string/node_path.h<br/>NodePath"]
    Object --> StringName
```

Sources: [main/main.cpp:164-176](), [core/os/os.h:46-78](), [core/config/project_settings.h:31-34](), [core/object/class_db.h:43-51]()

---

## Initialization Order

The `Main` class in [main/main.cpp]() is a static class with no instances. It exposes public entry points called by the platform-specific `main()` function: `Main::setup()`, `Main::setup2()`, and `Main::start()`. These run in sequence before the main loop begins.

Title: Engine Startup Sequence
```mermaid
sequenceDiagram
    participant platform as "Platform main()"
    participant Main as "Main (main/main.cpp)"
    participant OS as "OS::get_singleton()"
    participant Engine as "Engine"
    participant PS as "ProjectSettings"
    participant Scene as "SceneTree / MainLoop"

    platform->>Main: setup(argc, argv)
    Main->>OS: initialize_core()
    Main->>Engine: memnew(Engine)
    Main->>PS: memnew(ProjectSettings)
    
    platform->>Main: setup2()
    Main->>OS: initialize()
    Main->>OS: initialize_joypads()

    platform->>Main: start()
    Main->>Scene: SceneTree::new()
    Main->>OS: set_main_loop(scene_tree)

    loop "Every frame"
        platform->>Main: iteration()
        Main->>Scene: MainLoop::process_frame()
    end

    platform->>Main: cleanup()
    Main->>OS: finalize()
```

Sources: [main/main.cpp:164-180](), [core/os/os.h:132-141](), [platform/windows/os_windows.cpp:144-150]()

---

## Core Subsystems at a Glance

| Subsystem | Key Class(es) | Source Path | Role |
|---|---|---|---|
| Initialization | `Main` | `main/main.cpp` | Orchestrates startup/shutdown |
| OS Abstraction | `OS` | `core/os/os.h` | Platform-independent OS interface |
| Configuration | `ProjectSettings` | `core/config/project_settings.h` | `project.godot` key-value store |
| Engine Singleton | `Engine` | `core/config/engine.h` | Version info, frame counters |
| Object System | `Object`, `ClassDB` | `core/object/object.h`, `core/object/class_db.h` | Base class, reflection, signals |
| Type System | `Variant` | `core/variant/variant.h` | Dynamic polymorphic value container |
| Strings | `String`, `StringName`, `NodePath` | `core/string/` | Unicode strings, interned names, paths |
| Input | `Input`, `InputMap` | `core/input/` | Event collection and action mapping |
| Messaging | `MessageQueue` | `core/object/message_queue.h` | Deferred method calls |
| Images | `Image` | `core/io/image.h` | CPU-side pixel data |

Sources: [main/main.cpp:164-176](), [core/os/os.h:46-116](), [core/config/project_settings.h:31-35](), [doc/classes/ProjectSettings.xml:2-10]()

---

## OS Abstraction

`OS` ([core/os/os.h]()) is an abstract singleton. Platform-specific subclasses implement its pure virtual methods. The two primary implementations are:

- `OS_Windows` — [platform/windows/os_windows.h]() / [platform/windows/os_windows.cpp]()
- `OS_Unix` — [drivers/unix/os_unix.h]() / [drivers/unix/os_unix.cpp]() (base for Linux, macOS, Android, iOS)

Title: OS Class Hierarchy
```mermaid
classDiagram
    class OS {
        <<abstract>>
        +initialize()* void
        +finalize()* void
        +execute(path, args)* int
        +create_process(path, args)* int
        +get_singleton() OS$
    }
    class OS_Unix {
        +initialize_core() void
    }
    class OS_Windows {
        +initialize() void
        +alert(text, title) void
    }

    OS <|-- OS_Unix
    OS <|-- OS_Windows
```

Sources: [core/os/os.h:46-146](), [platform/windows/os_windows.cpp:144-150](), [drivers/unix/os_unix.cpp:152-172](), [doc/classes/OS.xml:44-103]()

Key responsibilities of `OS`:
- **Process management**: Handled via `execute`, `create_process`, and `kill` [doc/classes/OS.xml:44-103]().
- **Dynamic library loading**: Platform implementations handle library handles via `open_dynamic_library` [platform/windows/os_windows.h:174-176]().
- **Entropy source**: Used for cryptographic purposes via `get_entropy` [platform/windows/os_windows.h:172-172]().
- **Logging**: OS provides the `CompositeLogger` used by the engine for output [core/os/os.h:100-100]().
- **Benchmark tracking**: Core support for timing benchmarks via `use_benchmark` and `benchmark_marks_from` [core/os/os.h:114-117]().
- **Rendering driver tracking**: Tracks the current driver and source [core/os/os.h:105-108]().

For details, see [OS Abstraction Layer](#3.2).

---

## ProjectSettings

`ProjectSettings` ([core/config/project_settings.cpp]()) is a global singleton that loads and stores settings from `project.godot`. It provides a typed key-value store keyed by `StringName` paths.

Key behaviors:
- **Feature overrides**: Settings can be overridden based on platform or configuration using feature tags [doc/classes/ProjectSettings.xml:9-10]().
- **Path virtualization**: The `localize_path()` method converts native OS paths to `res://` virtual paths [core/config/project_settings.cpp:161-185]().
- **Feature Detection**: Supports checking for required features based on the build configuration [core/config/project_settings.cpp:81-116]().
- **Change notification**: Emits signals when configuration values are modified [doc/classes/ProjectSettings.xml:71-76]().

Sources: [core/config/project_settings.cpp:57-185](), [doc/classes/ProjectSettings.xml:2-115]()

For details, see [ProjectSettings & EditorSettings](#3.3).

---

## Object System and ClassDB

`Object` is the base class for virtually everything in the scene system and servers. It provides a property system, signal management, notification dispatch (`notification(int)`), and lifecycle hooks. `ClassDB` is a static registry tracking bound methods, properties, signals, and GDExtension integration.

Sources: [core/object/object.h:43-116](), [core/core_bind.cpp:150-156]()

For details, see [Object & Signal System](#3.5).

---

## Variant and Core Types

`Variant` is the universal dynamic value type used throughout Godot, holding primitives, strings, math types, and containers (`Array`, `Dictionary`, etc.). `String` handles Unicode text, while `StringName` provides interned string identifiers for fast lookups.

Sources: [core/core_bind.cpp:55-150]()

For details, see [Core Types & String System](#3.4).

---

## MessageQueue

`MessageQueue` ([core/object/message_queue.h]()) provides a deferred method call mechanism. Calls enqueued with `call_deferred` are held in a buffer and flushed during the main loop iteration. The singleton is allocated early in `Main::setup()` [main/main.cpp:164-176]().

Sources: [main/main.cpp:164-176]()

---

## Singletons Initialized in setup() vs setup2()

The `Main` class separates initialization into two phases because some systems require `ProjectSettings` to already be populated.

**Phase 1 — `setup()`: Core-only singletons**
- `engine` (`Engine*`) [main/main.cpp:166-166]()
- `globals` (`ProjectSettings*`) [main/main.cpp:167-167]()
- `input` (`Input*`) [main/main.cpp:168-168]()

**Phase 2 — `setup2()`: Server singletons**
- `DisplayServer` [main/main.cpp:76-77]()
- `RenderingServer` [main/main.cpp:81-81]()
- `AudioServer` [main/main.cpp:74-74]()

Sources: [main/main.cpp:74-85](), [main/main.cpp:164-180]()

---

