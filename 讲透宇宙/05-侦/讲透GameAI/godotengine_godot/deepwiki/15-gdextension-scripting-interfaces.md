<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 15 GDExtension & Scripting Interfaces · fetched 2026-11-12 -->

# GDExtension & Scripting Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/extension/gdextension.cpp
- core/extension/gdextension.h
- core/extension/gdextension_interface.cpp
- core/extension/gdextension_interface.json
- core/extension/gdextension_interface.schema.json
- core/extension/gdextension_interface_header_generator.cpp
- core/extension/gdextension_interface_header_generator.h
- core/extension/gdextension_library_loader.cpp
- core/extension/gdextension_library_loader.h
- core/extension/gdextension_loader.h
- core/extension/gdextension_manager.cpp
- core/extension/gdextension_manager.h
- core/extension/make_interface_header.py
- core/io/plist.cpp
- core/io/plist.h
- doc/classes/GDExtension.xml
- doc/classes/GDExtensionManager.xml
- editor/export/codesign.h
- editor/export/gdextension_export_plugin.h
- modules/camera/camera_feed_linux.h
- modules/mbedtls/tls_context_mbedtls.h

</details>



This page provides an overview of how Godot Engine exposes its internal C++ object model to external systems, including the native GDExtension C API and the generalized `ScriptLanguage` abstraction. These systems allow the engine to be extended with new node types, resources, and entire programming languages without requiring users to modify the engine's core source code.

## GDExtension API

GDExtension is the successor to GDNative, providing a stable C API for creating native plugins. It allows developers to write high-performance code in C, C++, or other languages that can interface with Godot's `ClassDB` to register new classes that appear identical to built-in engine classes.

The core of this system is the `gdextension_interface.h` (and its implementation in `gdextension_interface.cpp`), which defines function pointers for every engine capability, from memory management to calling methods on `Object` instances [core/extension/gdextension_interface.cpp:31-43](). GDExtension uses a "dump" process to generate a JSON representation of the engine's API, which external bindings use to create wrappers.

### Key Components
*   **`GDExtension` Resource**: Represents a loaded native library and manages its lifecycle within the engine [core/extension/gdextension.h:31-40]().
*   **`ObjectGDExtension`**: A struct that stores the function pointers provided by the extension for a specific class, such as its constructor, destructor (`free_instance`), and virtual method overrides [core/object/object.h:74-130]().
*   **`GDExtensionMethodBind`**: A specialized `MethodBind` that allows the engine to call methods implemented inside the native extension library via `call_func`, `validated_call_func`, or `ptrcall_func` [core/extension/gdextension.cpp:49-67]().

For details, see [GDExtension API](#15.1).

Sources:
* [core/extension/gdextension_interface.cpp:31-43]()
* [core/extension/gdextension.h:31-40]()
* [core/object/object.h:74-130]()
* [core/extension/gdextension.cpp:49-67]()

---

## ScriptLanguage Abstraction

Godot uses a common interface to support multiple scripting languages (GDScript, C#, and via GDExtension, others like Rust or Python). This is achieved through three primary base classes that define how the engine interacts with a "Script."

### The Scripting Hierarchy
1.  **`ScriptLanguage`**: A singleton-per-language that handles language-wide tasks like initialization, template generation, and file extension mapping [core/object/script_language.h:40-109](). Examples include `GDScriptLanguage` and `CSharpLanguage`.
2.  **`Script`**: A `Resource` that represents the code itself (e.g., a `.gd` or `.cs` file). It acts as a factory for `ScriptInstance` objects [core/object/script_language.h:113-160]().
3.  **`ScriptInstance`**: The runtime representation of a script attached to an `Object`. It stores the script's state (variables) and provides the logic for method calls and notifications [core/object/object.cpp:183-186]().

### Bridge to GDExtension
The `ScriptExtension` and `ScriptLanguageExtension` classes allow developers to implement entirely new scripting languages as GDExtensions. They wrap the virtual methods of the scripting base classes and expose them to the C API [core/extension/gdextension_interface.cpp:40-41]().

For details, see [ScriptLanguage Abstraction](#15.2).

Sources:
* [core/object/script_language.h:40-160]()
* [core/object/object.cpp:183-186]()
* [core/extension/gdextension_interface.cpp:40-41]()

---

## Architecture Overview

The following diagrams illustrate the relationship between the engine's core `ClassDB` and the external extension/scripting layers.

### Entity Mapping: Native Extension Registration
This diagram shows how a GDExtension class is integrated into the engine's `ClassDB`.

```mermaid
graph TD
    subgraph "Native_Extension_Space"
        GDExtensionClassCreateInstance3["GDExtensionClassCreateInstance3"]
        GDExtensionClassMethodCall["GDExtensionClassMethodCall"]
        GDExtensionLibraryFile["Extension_Library_File"] -- "Provides" --> GDExtensionClassCreateInstance3
        GDExtensionLibraryFile -- "Provides" --> GDExtensionClassMethodCall
    end

    subgraph "Godot_Core_Code_Entities"
        ClassDB["ClassDB"]
        ClassInfo["ClassInfo"]
        ObjectGDExtension["ObjectGDExtension"]
        GDType["GDType"]
        GDExtensionMethodBind["GDExtensionMethodBind"]

        ClassDB -- "Manages" --> ClassInfo
        ClassInfo -- "Holds" --> ObjectGDExtension
        ObjectGDExtension -- "Points_to" --> GDExtensionClassCreateInstance3
        GDExtensionMethodBind -- "Invokes" --> GDExtensionClassMethodCall
        ClassDB -- "Registers" --> GDType
    end
```
Sources:
* [core/object/class_db.h:120-157]()
* [core/object/object.h:74-115]()
* [core/extension/gdextension.cpp:49-60]()

### Object Lifecycle and Scripting
How the engine manages the destruction of an object with an attached script instance.

```mermaid
graph TD
    subgraph "Object_Lifecycle_Management"
        Object_predelete["Object::_predelete"]
        NOTIFICATION_PREDELETE["NOTIFICATION_PREDELETE"]
        ScriptInstance["ScriptInstance"]
        GDExtensionClassFreeInstance["GDExtensionClassFreeInstance"]

        Object_predelete -- "Triggers" --> NOTIFICATION_PREDELETE
        Object_predelete -- "Deletes" --> ScriptInstance
        Object_predelete -- "Calls" --> GDExtensionClassFreeInstance
    end

    subgraph "Code_Entities"
        Object_Class["Object"]
        script_instance_field["script_instance"]
        extension_instance_field["_extension_instance"]
        ObjectGDExtension_Struct["ObjectGDExtension"]
        free_instance_field["free_instance"]

        Object_Class -- "owns" --> script_instance_field
        Object_Class -- "owns" --> extension_instance_field
        ObjectGDExtension_Struct -- "defines" --> free_instance_field
    end
```
Sources:
* [core/object/object.cpp:171-200]()
* [core/object/object.h:116-116]()

---

## Comparison Table: Native vs. Scripted Extensions

| Feature | GDExtension (Native) | ScriptLanguage (C# / GDScript) |
| :--- | :--- | :--- |
| **Binding Mechanism** | `gdextension_interface.h` [core/extension/gdextension_interface.cpp:31]() | `ScriptLanguage` singleton [core/object/script_language.h:40]() |
| **Object Storage** | `ObjectGDExtension` [core/object/object.h:74]() | `ScriptInstance` [core/object/object.cpp:183]() |
| **Registration** | `ClassDB` extension mapping [core/object/class_db.h:126]() | `ScriptServer` language registration [core/object/class_db.cpp:31]() |
| **Memory Management** | Manual via `free_instance` [core/object/object.h:116]() | Managed via `RefCounted` or `memdelete` [doc/classes/Object.xml:9]() |
| **Call Path** | `GDExtensionMethodBind::call` [core/extension/gdextension.cpp:100]() | `Object::call` via `ScriptInstance` [doc/classes/Object.xml:12]() |

Sources:
* [core/object/object.h:74-130]()
* [core/object/object.cpp:171-200]()
* [core/object/class_db.h:120-157]()
* [core/object/class_db.cpp:31-100]()
* [core/extension/gdextension.h:31-40]()
* [core/extension/gdextension.cpp:49-145]()
* [core/extension/gdextension_interface.cpp:31-174]()
* [core/object/script_language.h:40-160]()
* [doc/classes/Object.xml:7-26]()

---

