<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Engine/NativeInterop.Invoker.cs
- Source/Engine/Engine/NativeInterop.Managed.cs
- Source/Engine/Engine/NativeInterop.Marshallers.cs
- Source/Engine/Engine/NativeInterop.Unmanaged.cs
- Source/Engine/Engine/NativeInterop.cs
- Source/Engine/Scripting/BinaryModule.cpp
- Source/Engine/Scripting/BinaryModule.h
- Source/Engine/Scripting/ManagedCLR/MAssembly.h
- Source/Engine/Scripting/ManagedCLR/MClass.h
- Source/Engine/Scripting/ManagedCLR/MCore.cpp
- Source/Engine/Scripting/ManagedCLR/MCore.h
- Source/Engine/Scripting/ManagedCLR/MEvent.h
- Source/Engine/Scripting/ManagedCLR/MField.h
- Source/Engine/Scripting/ManagedCLR/MMethod.h
- Source/Engine/Scripting/ManagedCLR/MProperty.h
- Source/Engine/Scripting/Object.cs
- Source/Engine/Scripting/Runtime/DotNet.cpp
- Source/Engine/Scripting/Runtime/None.cpp
- Source/Engine/Scripting/Scripting.cpp
- Source/Engine/Scripting/Scripting.h
- Source/Engine/Scripting/ScriptingObject.cpp
- Source/Engine/Scripting/ScriptingObject.h
- Source/Engine/Scripting/ScriptingType.h
- Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs
- Source/Tools/Flax.Build/Bindings/ClassStructInfo.cs
- Source/Tools/Flax.Build/Bindings/EnumInfo.cs
- Source/Tools/Flax.Build/Bindings/EventInfo.cs
- Source/Tools/Flax.Build/Bindings/FieldInfo.cs
- Source/Tools/Flax.Build/Bindings/FileInfo.cs
- Source/Tools/Flax.Build/Bindings/FunctionInfo.cs
- Source/Tools/Flax.Build/Bindings/InheritanceInfo.cs
- Source/Tools/Flax.Build/Bindings/LangType.cs
- Source/Tools/Flax.Build/Bindings/MemberInfo.cs
- Source/Tools/Flax.Build/Bindings/ModuleInfo.cs
- Source/Tools/Flax.Build/Bindings/PropertyInfo.cs
- Source/Tools/Flax.Build/Bindings/StructureInfo.cs
- Source/Tools/Flax.Build/Bindings/TypeInfo.cs
- Source/Tools/Flax.Build/Bindings/TypedefInfo.cs
- Source/Tools/Flax.Build/Build/Plugins/VisualScriptingPlugin.cs

</details>



The Core Architecture of Flax Engine defines the foundational systems that enable the engine to run across multiple platforms while providing unified scripting interfaces. This document focuses on the platform abstraction layer, native interoperability between C# and C++, the code generation system, and foundational data types.

## Overview

Flax Engine uses a layered architecture that separates platform-specific implementation details from the engine's core functionality. At the foundation, it provides mechanisms for efficient communication between the native C++ code (performance-critical systems) and the managed C# environment (game logic and scripting).

```mermaid
flowchart TD
    Engine["ScriptingService"] --> Platform["Platform"]
    Engine --> Interop["NativeInterop"]
    Engine --> CodeGen["BindingsGenerator"]
    Engine --> CoreTypes["Variant"]
    
    Platform --> Windows["PlatformBase"]
    Interop --> Marshalling["ManagedHandle"]
    CodeGen --> Parsing["ModuleInfo"]
    CoreTypes --> Variant["VariantType"]
```

Sources: [Source/Engine/Scripting/Scripting.cpp:177-218](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:9-15](), [Source/Engine/Core/Types/Variant.h:169-174]()

## Native Interoperability System

The native interoperability system bridges C# and C++ code, handling data conversion, memory management, and function calls between the two language environments. It provides a Mono-like API for native code to access the managed runtime, especially when using modern .NET (CoreCLR).

Key components include:
- `ManagedHandle`: A system for tracking managed objects in native code using GCHandles [Source/Engine/Engine/NativeInterop.cs:34-50]().
- Marshalling: Specialized logic for converting strings, arrays, and complex structures between native and managed memory [Source/Engine/Engine/NativeInterop.Marshallers.cs:1-100]().
- `ScriptingObject`: The base class for all engine objects that exist in both C++ and C# [Source/Engine/Scripting/ScriptingObject.h:91-104]().

### Runtime Object Mapping
The engine maintains a mapping between native pointers and managed instances to ensure lifecycle consistency.

```mermaid
classDiagram
    class "ScriptingObject" {
        +MGCHandle _gcHandle
        +Guid _id
        +ScriptingTypeHandle _type
        +GetManagedInstance() MObject*
        +CreateManaged() void
    }
    class "NativeInterop" {
        +ScriptingObjectCreate(typeHandle, unmanagedPtr, idPtr) ManagedHandle
        +RegisterNativeLibrary(name, path) void
    }
    class "ManagedHandle" {
        +IntPtr Target
        +ToIntPtr(handle) IntPtr
    }
    ScriptingObject --|> NativeInterop : "Uses for Creation"
    ScriptingObject --> ManagedHandle : "Stores reference via _gcHandle"
```

For details, see [Native Interoperability System](#2.1).

Sources: [Source/Engine/Engine/NativeInterop.cs:28-88](), [Source/Engine/Scripting/ScriptingObject.cpp:91-104](), [Source/Engine/Scripting/Runtime/DotNet.cpp:186-205](), [Source/Engine/Engine/NativeInterop.Unmanaged.cs:18-57]()

## Bindings Generation System

The code generation system automates the creation of bindings between C# and C++ code. It analyzes C++ headers, identifies API-annotated elements (like `API_CLASS` or `API_FUNCTION`), and generates the necessary glue code.

The system consists of:
- Parser: A tokenizer-based system that extracts metadata from C++ headers, handling `API_TAG` parameters and comments for documentation [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:11-50](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:171-196]().
- C# Generator: Produces the managed wrapper classes and P/Invoke signatures, mapping C++ types like `String` to C# `string` [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-76]().
- C++ Generator: Produces the native side of the internal calls and type registration logic, handling template instantiations and variant conversions [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:85-147]().

For details, see [Bindings Generation System](#2.2).

Sources: [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:47-53](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:171-196](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:49-76]()

## Core Types and Utilities

Flax provides a robust set of foundational C++ types designed for high performance and seamless integration with the scripting system.

### Variant System
The `Variant` type is a discriminated union that can store various data types, including primitives, math types (`Vector3`, `Quaternion`), and references to `ScriptingObject` or `Asset` [Source/Engine/Core/Types/Variant.h:169-201](). It uses a `VariantType` structure to track the stored data's metadata and scripting type handle [Source/Engine/Core/Types/Variant.h:18-70]().

### Serialization
The engine utilizes a flexible serialization system based on `ISerializable`. It supports binary and JSON formats, with specialized logic for C# object diffing and custom scripting types [Source/Engine/Scripting/ScriptingObject.cpp:38-64](). Core utility functions in `Serialization.h` provide optimized methods for primitives and engine types [Source/Engine/Serialization/Serialization.h:36-214]().

### Math and Transformation
Standard types like `Vector2`/`Vector3`/`Vector4`, `Quaternion`, `Transform`, and `Matrix` are optimized for SIMD and aligned memory, with built-in support for Large Worlds via `Real` type aliasing [Source/Engine/Core/Types/Variant.h:71-82](), [Source/Engine/Core/Types/Variant.cpp:59-83]().

For details, see [Core Types and Utilities](#2.3).

Sources: [Source/Engine/Core/Types/Variant.cpp:38-85](), [Source/Engine/Serialization/Serialization.h:34-214](), [Source/Engine/Core/Types/Variant.h:18-70](), [Source/Engine/Scripting/ScriptingObject.cpp:38-89]()

## Runtime Lifecycle

The engine core manages the lifecycle of the scripting environment, including domain loading, assembly tracking, and object removal.

```mermaid
sequenceDiagram
    participant Engine as "ScriptingService"
    participant MCore as "MCore"
    participant Bin as "BinaryModule"
    
    Engine->>MCore: LoadEngine()
    MCore->>MCore: CreateScriptingAssemblyLoadContext()
    Engine->>Bin: Load()
    Bin->>MCore: RegisterNativeLibrary()
    Note over Engine,Bin: "Scripting environment ready"
```

The `ScriptingService` initializes the .NET runtime [Source/Engine/Scripting/Scripting.cpp:185-191](), creates the scripting domain [Source/Engine/Scripting/Scripting.cpp:201-204](), and handles the registration of internal calls via `registerFlaxEngineInternalCalls` [Source/Engine/Scripting/Scripting.cpp:207](). During shutdown, it ensures all `ScriptingObject` instances are disposed of correctly [Source/Engine/Scripting/Scripting.cpp:117-154]().

Sources: [Source/Engine/Scripting/Scripting.cpp:41-57](), [Source/Engine/Scripting/Scripting.cpp:177-219](), [Source/Engine/Scripting/BinaryModule.cpp:24-32](), [Source/Engine/Scripting/Scripting.cpp:117-154]()

---

