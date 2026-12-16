<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 5 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)
- [test/agent/src/index.ts](test/agent/src/index.ts)

</details>



This page provides comprehensive documentation for the frida-il2cpp-bridge API. It covers all the primary classes, methods, and interfaces available when using the library to interact with IL2CPP runtime applications. 

For detailed usage examples and patterns, see [Examples & Usage Patterns](#6). For information about the underlying IL2CPP type system internals, see [IL2CPP Type System Deep Dive](#8).

## Core API Architecture

The frida-il2cpp-bridge API is built around a hierarchical structure that mirrors the IL2CPP runtime organization. All interactions begin with `Il2Cpp.perform()` and flow through domain → assemblies → images → classes → members.

### API Entry Point and Structure

```mermaid
graph TD
    PERFORM["Il2Cpp.perform()"]
    DOMAIN["Il2Cpp.domain"]
    ASSEMBLIES["Il2Cpp.Assembly[]"]
    IMAGES["Il2Cpp.Image"]
    CLASSES["Il2Cpp.Class"]
    MEMBERS["Methods & Fields"]
    OBJECTS["Il2Cpp.Object"]
    
    PERFORM --> DOMAIN
    DOMAIN --> ASSEMBLIES
    ASSEMBLIES --> IMAGES
    IMAGES --> CLASSES
    CLASSES --> MEMBERS
    CLASSES --> OBJECTS
    
    CORLIB["Il2Cpp.corlib"]
    DOMAIN -.-> CORLIB
    
    THREADING["Il2Cpp.Thread"]
    CURRENT["Il2Cpp.currentThread"]
    MAIN["Il2Cpp.mainThread"]
    ATTACHED["Il2Cpp.attachedThreads"]
    
    PERFORM --> THREADING
    THREADING --> CURRENT
    THREADING --> MAIN
    THREADING --> ATTACHED
    
    UTILITIES["Utility Functions"]
    STRING_UTIL["Il2Cpp.string()"]
    ARRAY_UTIL["Il2Cpp.array()"]
    BOXED_UTIL["Il2Cpp.boxed()"]
    REF_UTIL["Il2Cpp.reference()"]
    
    PERFORM --> UTILITIES
    UTILITIES --> STRING_UTIL
    UTILITIES --> ARRAY_UTIL
    UTILITIES --> BOXED_UTIL
    UTILITIES --> REF_UTIL
```

**Sources:** [test/agent/src/index.ts:5-576](), [lib/structs/assembly.ts:1-51](), [lib/structs/thread.ts:133-182]()

### Native Exports Integration

The high-level API abstractions are built on top of native IL2CPP C function exports. This diagram shows how the main API classes correspond to underlying native functions:

```mermaid
graph LR
    subgraph "High-Level API"
        DOMAIN_API["Il2Cpp.Domain"]
        ASSEMBLY_API["Il2Cpp.Assembly"]
        IMAGE_API["Il2Cpp.Image"]
        CLASS_API["Il2Cpp.Class"]
        METHOD_API["Il2Cpp.Method"]
        FIELD_API["Il2Cpp.Field"]
        OBJECT_API["Il2Cpp.Object"]
        TYPE_API["Il2Cpp.Type"]
        THREAD_API["Il2Cpp.Thread"]
    end
    
    subgraph "Native Exports (Il2Cpp.exports)"
        DOMAIN_EXPORTS["domainGet<br/>domainGetAssemblies"]
        ASSEMBLY_EXPORTS["assemblyGetImage"]
        IMAGE_EXPORTS["imageGetAssembly<br/>imageGetClass<br/>imageGetClassCount"]
        CLASS_EXPORTS["classFromName<br/>classGetMethods<br/>classGetFields<br/>classGetParent"]
        METHOD_EXPORTS["methodGetName<br/>methodGetClass<br/>methodGetParameters"]
        FIELD_EXPORTS["fieldGetName<br/>fieldGetType<br/>fieldGetOffset"]
        OBJECT_EXPORTS["objectNew<br/>objectGetClass<br/>objectGetSize"]
        TYPE_EXPORTS["typeGetClass<br/>typeGetName<br/>typeEquals"]
        THREAD_EXPORTS["threadGetCurrent<br/>threadAttach<br/>threadDetach"]
    end
    
    DOMAIN_API --> DOMAIN_EXPORTS
    ASSEMBLY_API --> ASSEMBLY_EXPORTS
    IMAGE_API --> IMAGE_EXPORTS
    CLASS_API --> CLASS_EXPORTS
    METHOD_API --> METHOD_EXPORTS
    FIELD_API --> FIELD_EXPORTS
    OBJECT_API --> OBJECT_EXPORTS
    TYPE_API --> TYPE_EXPORTS
    THREAD_API --> THREAD_EXPORTS
```

**Sources:** [lib/exports.ts:29-521](), [lib/structs/assembly.ts:4-30](), [lib/structs/thread.ts:2-131](), [lib/structs/type.ts:46-175]()

## Core API Components

### Entry Point
- **`Il2Cpp.perform(callback)`** - The main entry point for all IL2CPP operations. Ensures proper runtime initialization and threading context.

### Runtime Metadata
- **`Il2Cpp.unityVersion`** - Detected Unity version string
- **`Il2Cpp.application`** - Application metadata (identifier, version)
- **`Il2Cpp.module`** - The loaded IL2CPP native module

### Domain and Assembly Management
For detailed coverage of domain and assembly operations, see [IL2CPP Domain & Assembly](#5.1).

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Il2Cpp.domain` | Application domain singleton | `.assemblies`, `.tryAssembly()`, `.assembly()` |
| `Il2Cpp.Assembly` | Loaded assembly wrapper | `.name`, `.image`, `.object` |
| `Il2Cpp.Image` | Assembly image (metadata) | `.classes`, `.tryClass()`, `.class()`, `.classCount` |
| `Il2Cpp.corlib` | Core library shortcut | Direct access to `mscorlib` image |

### Type System
For comprehensive type system documentation, see [Classes & Types](#5.2).

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `Il2Cpp.Class` | Type definition | `.name`, `.namespace`, `.methods`, `.fields`, `.parent` |
| `Il2Cpp.Type` | Type metadata | `.class`, `.name`, `.isPrimitive`, `.isByReference` |
| `Il2Cpp.Type.Enum` | IL2CPP type enumeration | `VOID`, `BOOLEAN`, `INT`, `STRING`, `OBJECT`, etc. |

### Member Introspection
For complete member introspection coverage, see [Methods & Fields](#5.3).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.Method` | Method definition | `.invoke()`, `.overload()`, `.inflate()` |
| `Il2Cpp.Field` | Field definition | `.value` getter/setter, `.type`, `.isStatic` |
| `Il2Cpp.Parameter` | Method parameter | `.name`, `.type`, `.position` |

### Runtime Objects
For detailed object manipulation documentation, see [Objects & Instances](#5.4).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.Object` | Runtime instance | `.method()`, `.field()`, `.class`, `.base` |
| `Il2Cpp.ValueType` | Value type wrapper | `.box()`, `.unbox()` |

### Specialized Object Types
For array and string specific operations, see [Arrays & Strings](#5.5).

| Component | Purpose | Key Operations |
|-----------|---------|----------------|
| `Il2Cpp.String` | String objects | `.content`, `.length` |
| `Il2Cpp.Array<T>` | Array objects | `.get()`, `.set()`, `.length` |

### Threading Support
For complete threading documentation, see [Thread Management](#5.6).

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| `Il2Cpp.Thread` | Thread wrapper | `.id`, `.managedId`, `.schedule()` |
| `Il2Cpp.currentThread` | Current thread | Direct access to active thread |
| `Il2Cpp.attachedThreads` | All attached threads | Array of all IL2CPP threads |

## Utility Functions

### Object Creation
- **`Il2Cpp.string(content)`** - Creates IL2CPP string objects
- **`Il2Cpp.array<T>(elementClass, elements)`** - Creates typed arrays
- **`Il2Cpp.boxed(value, type?)`** - Boxes primitive values into objects
- **`Il2Cpp.reference(valueType)`** - Creates references to value types

### Common Usage Pattern

```typescript
Il2Cpp.perform(() => {
    // Access assemblies
    const gameAssembly = Il2Cpp.domain.assembly("GameAssembly");
    
    // Get classes
    const myClass = gameAssembly.image.class("MyNamespace.MyClass");
    
    // Create instances
    const instance = myClass.new();
    
    // Call methods
    const result = instance.method("MyMethod").invoke(arg1, arg2);
    
    // Access fields
    const fieldValue = instance.field("myField").value;
    instance.field("myField").value = newValue;
});
```

**Sources:** [test/agent/src/index.ts:5-8](), [test/agent/src/index.ts:22-43](), [test/agent/src/index.ts:264-282](), [test/agent/src/index.ts:284-293](), [test/agent/src/index.ts:308-346]()

---

