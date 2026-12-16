<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 17 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .mailmap
- AUTHORS.md
- CONTRIBUTING.md
- DONORS.md
- README.md
- core/core_constants.cpp
- core/input/SCsub
- core/input/default_controller_mappings.h
- core/input/gamecontrollerdb.txt
- core/input/godotcontrollerdb.txt
- core/input/input_builders.py
- core/input/input_map.compat.inc
- core/math/math_funcs.cpp
- core/math/math_funcs.h
- core/object/class_db.cpp
- core/object/class_db.h
- core/object/gdtype.cpp
- core/object/gdtype.h
- core/object/make_virtuals.py
- core/object/method_bind.cpp
- core/object/method_bind.h
- core/object/method_bind_common.h
- core/object/object.cpp
- core/object/object.h
- core/variant/variant_utility.cpp
- core/variant/variant_utility.h
- doc/classes/@GlobalScope.xml
- doc/classes/Object.xml
- doc/classes/Signal.xml
- doc/classes/Variant.xml
- editor/icons/README.md
- misc/dist/linux/godot.6
- misc/dist/linux/org.godotengine.Godot.appdata.xml
- misc/dist/linux/org.godotengine.Godot.desktop
- misc/dist/linux/org.godotengine.Godot.xml
- misc/dist/shell/_godot.zsh-completion
- misc/dist/shell/godot.bash-completion
- misc/dist/shell/godot.fish
- modules/gdscript/README.md
- modules/gdscript/doc_classes/@GDScript.xml
- modules/gdscript/gdscript_utility_functions.cpp
- modules/gdscript/tests/README.md
- modules/gdscript/tests/scripts/project.godot
- modules/gdscript/tests/test_completion.h
- modules/mono/class_db_api_json.cpp
- modules/mono/class_db_api_json.h
- platform/android/README.md
- platform/ios/README.md
- platform/linuxbsd/README.md
- platform/macos/README.md
- platform/visionos/README.md
- platform/web/README.md
- platform/windows/README.md
- tests/core/object/test_class_db.cpp
- tests/core/object/test_method_bind.cpp

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and architectural concepts used within the Godot Engine repository.

## Core Architecture Terms

### ClassDB
The central runtime database of all classes registered with the engine. It stores inheritance hierarchies, methods, properties, signals, and constants. It is the foundation for the scripting API and the Editor Inspector.
*   **Implementation**: `ClassDB` maintains a static map of class names to `ClassInfo` structures. [core/object/class_db.h:1-100]()
*   **Key Functions**: `ClassDB::register_class<T>()`, `ClassDB::bind_method()`, `ClassDB::instantiate()`. [core/object/class_db.cpp:45-51]()
*   **Sources**: [core/object/class_db.cpp:1-100](), [core/object/object.h:1-50]()

### Variant
A dynamic container type that can hold almost any Godot-specific data type (e.g., `int`, `Vector3`, `Array`, `Object*`). It is used extensively for type-safe but dynamic communication between the engine core and scripting languages.
*   **Implementation**: A union-based structure with a type discriminator. [core/variant/variant.h:46-90]()
*   **Sources**: [core/variant/variant.h:1-50](), [core/variant/variant_utility.cpp:31-45]()

### MainLoop / SceneTree
The `MainLoop` is the abstract interface for the engine's execution cycle. `SceneTree` is the primary implementation of this loop for games, managing the hierarchy of `Node` entities and their lifecycle.
*   **Sources**: [scene/main/scene_tree.cpp:1-100]()

## Scene & Node System

### Node Lifecycle
Nodes follow a strict lifecycle managed by the `SceneTree`.
1.  **Instantiated**: `memnew(NodeClass)`.
2.  **Enter Tree**: `NOTIFICATION_ENTER_TREE`. This is where the node receives a reference to the `SceneTree`.
3.  **Ready**: `NOTIFICATION_READY`. Called once when the node and all its children are in the tree.
4.  **Process**: `NOTIFICATION_PROCESS`. Logic executed every frame.
5.  **Physics Process**: `NOTIFICATION_PHYSICS_PROCESS`. Logic executed at a fixed frequency.
*   **Sources**: [doc/classes/Object.xml:1-31]()

### Viewport & Window
A `Viewport` is a rendering surface. A `Window` is a specialized `Viewport` that represents a top-level display surface (OS window) or an embedded window.
*   **Implementation**: `Viewport` handles input picking and 2D/3D rendering orchestration.
*   **Sources**: [core/object/object.h:1-50]()

### CanvasItem
The base class for all 2D objects. It provides a 2D transform and visibility logic. It is the parent of both `Control` (UI) and `Node2D`.
*   **Sources**: [core/object/object.h:1-50]()

## Rendering System

### RenderingServer (RS)
The API for all rendering operations. It manages the lifecycle of textures, meshes, and materials on the GPU. In the codebase, it is accessed via a singleton.
*   **Sources**: [core/object/object.h:1-50]()

### RenderingDevice (RD)
The low-level abstraction layer over modern graphics APIs (Vulkan, D3D12, Metal). It handles command buffers, pipelines, and descriptor sets.
*   **Sources**: [core/object/object.h:1-50]()

### GLES3 Backend
The OpenGL ES 3.0 implementation of the rendering server, used for compatibility. It uses specialized rasterizers for scene and canvas rendering.
*   **Sources**: [core/object/object.h:1-50]()

## Scripting (GDScript)

### Parser, Analyzer, and Compiler
The GDScript pipeline converts source code into executable bytecode.
1.  **Parser**: Tokenizes source code and builds an Abstract Syntax Tree (AST). It also handles script annotations like `@tool` and `@icon`. [modules/gdscript/doc_classes/@GDScript.xml:1-15]()
2.  **Analyzer**: Performs semantic analysis, type checking, and inheritance resolution.
3.  **Compiler**: Generates `GDScriptFunction` bytecode from the analyzed AST.
*   **Sources**: [modules/gdscript/doc_classes/@GDScript.xml:1-25]()

### GDScriptVM
The virtual machine that executes GDScript bytecode. It operates on `Variant` stacks and handles function calls and property access.
*   **Sources**: [modules/gdscript/doc_classes/@GDScript.xml:1-25]()

## Build System & Modules

### SCons
Godot's build tool. It uses `SConstruct` as the entry point and `SCsub` files in subdirectories to define build targets. It leverages helper modules like `methods.py` for source file registration.
*   **Sources**: [core/object/class_db.cpp:1-50]()

### Modules
Independent extensions located in `modules/`. They are detected at build time and can register their own classes to `ClassDB`.
*   **Sources**: [core/object/class_db.cpp:1-50]()

### SCU (Single Compilation Unit)
A build optimization that groups multiple `.cpp` files into a single compilation unit to reduce compiler overhead.
*   **Implementation**: Managed via source grouping in the build system.
*   **Sources**: [core/object/class_db.cpp:1-50]()

---

## Logic Flow Diagrams

### Engine Initialization Sequence
The following diagram bridges the high-level startup logic to the specific C++ classes and functions involved in the engine's setup phase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["EngineStart"]
        Config["LoadSettings"]
        Servers["InitServers"]
        Loop["MainLoop"]
    end

    subgraph "Code Entity Space"
        Main_Setup["Main::setup"]
        Main_Setup2["Main::setup2"]
        ProjSet["ProjectSettings::get_singleton"]
        RS_Init["RenderingServer::get_singleton"]
        ST_Init["SceneTree::init"]
        Main_Iter["Main::iteration"]
    end

    Start --> Main_Setup
    Main_Setup --> ProjSet
    Config --> Main_Setup2
    Main_Setup2 --> RS_Init
    Servers --> ST_Init
    Loop --> Main_Iter
```
**Sources**: [core/object/class_db.cpp:1-60](), [core/object/object.h:1-50]()

### GDScript Execution Pipeline
This diagram maps the conceptual "Script Processing" to the internal classes that handle the conversion from text to execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Source["SourceCode"]
        Tokens["Tokens"]
        AST["SyntaxTree"]
        Bytecode["VMBytecode"]
    end

    subgraph "Code Entity Space"
        Tokenizer["GDScriptTokenizer"]
        Parser["GDScriptParser"]
        Analyzer["GDScriptAnalyzer"]
        Compiler["GDScriptCompiler"]
        VM["GDScriptVM"]
    end

    Source --> Tokenizer
    Tokenizer --> Parser
    Parser --> Analyzer
    Analyzer --> Compiler
    Compiler --> VM
    VM --> Bytecode
```
<p><b>Sources:</b> [modules/gdscript/doc_classes/@GDScript.xml:1-25](), [core/object/class_db.cpp:1-50]()</p>

---

## Technical Glossary Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **RID** | `core/templates/rid.h` | Resource ID. A unique handle used to reference internal server objects (Textures, Meshes) without holding a full pointer. |
| **SNAME** | `core/string/string_name.h` | Macro for `StringName`. Creates a unique, thread-safe, and fast-to-compare string pointer. |
| **GDCLASS** | `core/object/object.h` | Macro required in the header of any class inheriting from `Object` to enable signals and `ClassDB` registration. [core/object/object.h:1-50]() |
| **ProjectSettings** | `core/config/project_settings.h` | Global singleton managing `project.godot` data and overrides. |
| **EditorNode** | `editor/editor_node.h` | The root node of the Godot Editor UI. Orchestrates all plugins and main screens. |
| **DisplayServer** | `servers/display/display_server.h` | Abstraction for OS windowing, mouse, keyboard, and clipboard. |
| **GDExtension** | `core/extension/gdextension.h` | System for linking external C/C++ libraries as first-class engine citizens. |
| **OS** | `core/os/os.h` | Abstract base class for platform-specific operating system functionalities (files, time, processes). |
| **Control** | `scene/gui/control.h` | Base class for all GUI elements, handling layout, input, and theming. |
| **Node** | `scene/main/node.h` | The fundamental building block of Godot's scene system. |
| **Variant** | `core/variant/variant.h` | The most important data type in Godot, acting as a union for all engine types. [core/variant/variant.h:1-50]() |
| **PackedScene** | `scene/resources/packed_scene.h` | A resource representing a serialized branch of the node tree. |
| **ShaderLanguage** | `servers/rendering/shader_language.h` | The parser and compiler for Godot's custom GLSL-like shading language. |
| **EditorPlugin** | `editor/plugins/editor_plugin.h` | Base class for extending the editor's functionality. |

**Sources**: [core/object/object.h:1-50](), [core/variant/variant.h:1-50](), [core/object/class_db.cpp:1-50]()