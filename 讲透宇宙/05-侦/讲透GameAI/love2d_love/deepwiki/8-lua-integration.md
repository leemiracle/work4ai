<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 8 Lua Integration · fetched 2026-11-12 -->

# Lua Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h
- src/scripts/auto.lua

</details>



This page explains how LÖVE integrates Lua with C++ code, allowing game developers to interact with the engine's core functionality through Lua scripts. It covers the mechanisms for exposing C++ objects to Lua, type checking, memory management, and module registration.

## Overview

LÖVE uses a robust system to expose its C++ functionality to Lua. This integration allows developers to use simple Lua code to interact with complex subsystems like graphics, audio, and physics.

```mermaid
flowchart TD
    subgraph "Game Code"
        LuaGame["Lua Game Code"]
    end
    
    subgraph "LÖVE Integration Layer"
        TypeSystem["Type System"]
        Registry["Registry Tables"]
        Proxying["Object Proxying"]
        MemoryMgmt["Memory Management"]
    end
    
    subgraph "C++ Code"
        Modules["C++ Modules"]
        Objects["C++ Objects"]
    end
    
    LuaGame -->|"Uses"| Modules
    Modules -->|"Exposed via"| TypeSystem
    Objects -->|"Wrapped by"| Proxying
    Proxying -->|"Uses"| Registry
    Proxying -->|"Manages lifecycle"| MemoryMgmt
    TypeSystem -->|"Enforces type safety"| Proxying
```

Sources: [src/common/runtime.h:45-677](), [src/common/types.h:22-69]()

## Type System

LÖVE uses a custom type system to represent and check C++ types in Lua. This system allows for type inheritance and type checking when passing objects between Lua and C++.

### Type Class

The `Type` class handles type identification, inheritance, and type checking. Each C++ class exposed to Lua has an associated `Type` object.

```mermaid
classDiagram
    class Type {
        -name: const char*
        -parent: Type*
        -id: uint32
        -inited: bool
        -bits: bitset<MAX_TYPES>
        +init()
        +getId(): uint32
        +getName(): const char*
        +isa(Type): bool
        +isa(uint32): bool
    }
    
    class Object {
        +retain()
        +release()
    }
    
    Object --> Type : has type
```

Sources: [src/common/types.h:32-69](), [src/common/types.cpp:31-78]()

Key features of the type system:
- Each type has a unique ID and name
- Types can inherit from other types
- The `isa()` method checks if a type is a subtype of another
- Type information is used for runtime type checking

## Object Proxying

C++ objects are exposed to Lua via a proxying mechanism that wraps them in Lua userdata.

### Proxy Structure

The `Proxy` structure connects Lua userdata to C++ objects:

```
struct Proxy {
    Object* object;
    Type* type;
};
```

When a C++ object is pushed to Lua, a `Proxy` userdata is created containing a pointer to the object and its type information.

```mermaid
flowchart LR
    subgraph "Lua"
        LuaUserdata["Userdata (Proxy)"]
    end
    
    subgraph "C++"
        CppObject["C++ Object"]
        TypeInfo["Type Information"]
    end
    
    LuaUserdata -->|"object pointer"| CppObject
    LuaUserdata -->|"type information"| TypeInfo
```

Sources: [src/common/runtime.h:53-62](), [src/common/runtime.cpp:46-197]()

## Memory Management

LÖVE uses reference counting to manage the lifecycle of C++ objects exposed to Lua.

### Object Lifecycle

1. When an object is pushed to Lua, its reference count is incremented
2. When the Lua userdata is garbage collected, the reference count is decremented
3. When the reference count reaches zero, the object is deleted

```mermaid
sequenceDiagram
    participant L as Lua
    participant P as Proxy
    participant O as C++ Object
    
    L->>P: Create userdata
    P->>O: retain()
    Note over P,O: Reference count increased
    
    L->>P: GC collects userdata
    P->>O: release()
    Note over P,O: Reference count decreased
    
    O->>O: Check if count = 0
    Note over O: If zero, object is deleted
```

Sources: [src/common/runtime.cpp:46-55](), [src/common/runtime.cpp:170-197]()

### Registry for Objects

To ensure consistent access to objects, LÖVE maintains a registry of all exposed objects:

```mermaid
flowchart TD
    subgraph "Lua Registry"
        Registry["_loveobjects table"]
    end
    
    subgraph "Object Instances"
        Obj1["Object 1"]
        Obj2["Object 2"]
        Obj3["Object 3"]
    end
    
    Registry -->|"key1"| Obj1
    Registry -->|"key2"| Obj2
    Registry -->|"key3"| Obj3
```

This registry ensures:
- Each C++ object has at most one corresponding Lua userdata
- Objects can be used as keys in Lua tables
- Consistent identity for objects across Lua/C++ boundaries

Sources: [src/common/runtime.cpp:624-692](), [src/common/runtime.h:457-476]()

## Module Registration and Function Exposure

LÖVE exposes its C++ modules to Lua through a structured registration process.

### Module Registration

Modules are registered using the `luax_register_module` function, which:
1. Creates a Lua table for the module
2. Registers all module functions
3. Registers all module types
4. Adds the module to the global `love` table

```mermaid
flowchart TD
    subgraph "C++ Module"
        ModuleObj["Module Object"]
        ModuleFuncs["Module Functions"]
        ModuleTypes["Module Types"]
    end
    
    subgraph "Lua Environment"
        LoveTable["love table"]
        ModuleTable["Module Table"]
        Registry["modules registry"]
    end
    
    ModuleObj -->|"register"| Registry
    ModuleFuncs -->|"expose"| ModuleTable
    ModuleTypes -->|"register"| ModuleTable
    ModuleTable -->|"add to"| LoveTable
```

Sources: [src/common/runtime.cpp:434-477](), [src/common/runtime.h:293-294]()

### Type Registration

Types are registered using `luax_register_type`, which sets up the metatable for the type with:
- Garbage collection (`__gc`)
- Type checking (`type` and `typeOf` methods)
- Object identity comparison (`__eq`)
- String representation (`__tostring`)
- Object release method (`release`)

Sources: [src/common/runtime.cpp:489-562](), [src/common/runtime.h:309-310]()

## Object Handling Functions

LÖVE provides numerous utility functions for handling objects between Lua and C++:

| Function | Purpose |
|----------|---------|
| `luax_pushtype` | Pushes a C++ object to Lua, creating or reusing the userdata |
| `luax_checktype` | Retrieves and type-checks a C++ object from Lua |
| `luax_istype` | Checks if a Lua value is a C++ object of a specific type |
| `luax_totype` | Converts a Lua value to a C++ object if possible |
| `luax_getmodule` | Gets a module object from the registry |

Sources: [src/common/runtime.h:342-676](), [src/common/runtime.cpp:624-705]()

## Lua Compiled Scripts

LÖVE can compile Lua scripts to C++ headers using an automated process. This allows core Lua scripts to be embedded in the executable.

```mermaid
flowchart LR
    LuaScript["Lua Script (.lua)"]
    BuildScript["auto.lua"]
    CppHeader["C++ Header (.lua.h)"]
    Executable["LÖVE Executable"]
    
    LuaScript -->|"processed by"| BuildScript
    BuildScript -->|"generates"| CppHeader
    CppHeader -->|"compiled into"| Executable
```

The build system uses `auto.lua` to convert Lua scripts into C++ headers containing byte arrays representing the script content.

Sources: [src/scripts/auto.lua:1-127]()

## Variant System for Lua-C++ Data Exchange

LÖVE includes a `Variant` class that can represent values from both Lua and C++, facilitating data exchange between the two languages.

```mermaid
flowchart TD
    subgraph "Lua Values"
        LuaBool["boolean"]
        LuaNum["number"]
        LuaStr["string"]
        LuaTable["table"]
        LuaUserdata["userdata"]
    end
    
    subgraph "Variant"
        VData["Variant Data Storage"]
    end
    
    subgraph "C++ Values"
        CppBool["bool"]
        CppNum["double"]
        CppStr["std::string"]
        CppObj["Object*"]
    end
    
    LuaBool & LuaNum & LuaStr & LuaTable & LuaUserdata -->|"convert to"| VData
    VData -->|"convert to"| CppBool & CppNum & CppStr & CppObj
```

The `luax_checkvariant` and `luax_pushvariant` functions convert between Lua values and `Variant` objects.

Sources: [src/common/runtime.cpp:722-859](), [src/common/runtime.h:372-378]()

## Error Handling

LÖVE provides functions for consistent error handling between Lua and C++:

- `luax_traceback` for generating stack traces
- `luax_typerror` for type errors
- `luax_enumerror` for enumeration errors
- `luax_catchexcept` for catching C++ exceptions and converting them to Lua errors

Sources: [src/common/runtime.cpp:212-241](), [src/common/runtime.h:686-728]()

## Platform Compatibility

LÖVE ensures compatibility with different versions of Lua (5.1, 5.2, 5.3, and 5.4) and platforms through:

- Compatibility macros
- Pointer size detection for 32-bit and 64-bit systems
- Special handling for LuaJIT limitations on 64-bit pointers

Sources: [src/common/runtime.cpp:92-169](), [src/common/runtime.h:1193-1192]()

---

