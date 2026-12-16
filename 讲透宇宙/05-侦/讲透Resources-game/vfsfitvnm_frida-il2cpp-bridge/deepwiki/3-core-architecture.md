<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/application.ts](lib/application.ts)
- [lib/boxed.ts](lib/boxed.ts)
- [lib/config.ts](lib/config.ts)
- [lib/exports.ts](lib/exports.ts)
- [lib/index.ts](lib/index.ts)
- [lib/module.ts](lib/module.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)

</details>



This document explains the core architectural components of frida-il2cpp-bridge, including module initialization, native function bindings, and the high-level abstraction layer. For information about specific API classes and their usage, see [API Reference](#5). For installation and setup procedures, see [Installation & Setup](#2).

## Overview

The frida-il2cpp-bridge architecture consists of four primary layers that work together to provide high-level access to IL2CPP runtime internals:

```mermaid
graph TB
    subgraph "High-Level API Layer"
        A[Il2Cpp.Assembly] 
        B[Il2Cpp.Thread]
        C[Il2Cpp.Type]
        D[Il2Cpp.Class]
        E[Il2Cpp.Object]
    end
    
    subgraph "Abstraction Support"
        F[Il2Cpp.boxed]
        G[Il2Cpp.application]
        H[Il2Cpp.$config]
    end
    
    subgraph "Native Exports Layer"
        I["Il2Cpp.exports"]
        J["NativeFunction bindings"]
    end
    
    subgraph "Module Foundation"
        K["Il2Cpp.module"]
        L["Il2Cpp.initialize()"]
    end
    
    subgraph "Target Runtime"
        M["GameAssembly.so/.dll"]
        N["IL2CPP Runtime"]
    end

    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    
    F --> I
    G --> I
    
    I --> J
    J --> K
    K --> L
    
    L --> M
    M --> N
    
    H -.-> K
    H -.-> I
```

**Core Architecture Components**

Sources: [lib/index.ts:1-48](), [lib/module.ts:1-104](), [lib/exports.ts:1-553]()

## Module System

The module system is responsible for locating and initializing the IL2CPP native library across different platforms. The `Il2Cpp.module` getter and `Il2Cpp.initialize()` function work together to establish the foundation for all other operations.

```mermaid
graph TB
    subgraph "Module Detection Flow"
        START["Il2Cpp.module access"]
        TRY["tryModule()"]
        EXPECTED["getExpectedModuleNames()"]
        FIND["Process.findModuleByName()"]
        OBSERVER["Process.attachModuleObserver()"]
        SUCCESS["Module found"]
        
        START --> TRY
        TRY --> EXPECTED
        EXPECTED --> FIND
        FIND --> |"Found"| SUCCESS
        FIND --> |"Not found"| OBSERVER
        OBSERVER --> SUCCESS
    end
    
    subgraph "Platform-Specific Names"
        ANDROID["libil2cpp.so"]
        LINUX["GameAssembly.so"] 
        WINDOWS["GameAssembly.dll"]
        IOS["UnityFramework"]
        MACOS["GameAssembly.dylib"]
    end
    
    subgraph "Initialization Flow"
        INIT_START["Il2Cpp.initialize()"]
        MODULE_READY["Module loaded"]
        CORLIB_CHECK["Il2Cpp.exports.getCorlib()"]
        INTERCEPT["Interceptor.attach(initialize)"]
        READY["IL2CPP Ready"]
        
        INIT_START --> MODULE_READY
        MODULE_READY --> CORLIB_CHECK
        CORLIB_CHECK --> |"NULL"| INTERCEPT
        CORLIB_CHECK --> |"Valid"| READY
        INTERCEPT --> READY
    end
    
    EXPECTED --> ANDROID
    EXPECTED --> LINUX
    EXPECTED --> WINDOWS
    EXPECTED --> IOS
    EXPECTED --> MACOS
    
    SUCCESS --> MODULE_READY
```

**Module Detection and Initialization**

The module detection process follows these steps:

| Platform | Primary Module Name | Fallback |
|----------|-------------------|----------|
| Android | `libil2cpp.so` | - |
| Linux | `GameAssembly.so` | - |
| Windows | `GameAssembly.dll` | - |
| iOS | `UnityFramework` | `GameAssembly.dylib` |
| macOS | `UnityFramework` | `GameAssembly.dylib` |

Sources: [lib/module.ts:88-103](), [lib/module.ts:35-76]()

## Native Exports Layer

The exports layer provides type-safe access to IL2CPP native functions through the `Il2Cpp.exports` object. Each export is dynamically resolved and wrapped in a `NativeFunction` with appropriate error handling.

```mermaid
graph TB
    subgraph "Export Resolution Process"
        EXPORT_ACCESS["Il2Cpp.exports.someFunction"]
        R_FUNCTION["r() helper function"]
        CONFIG_CHECK["Il2Cpp.$config.exports check"]
        MODULE_SEARCH["Il2Cpp.module.findExportByName()"]
        CMODULE_SEARCH["memorySnapshotExports fallback"]
        NATIVEFUNCTION["new NativeFunction()"]
        PROXY_WRAP["Proxy wrapper for error handling"]
    end
    
    subgraph "Key Export Categories"
        CLASS_EXPORTS["Class Operations"]
        OBJECT_EXPORTS["Object Operations"] 
        TYPE_EXPORTS["Type Operations"]
        GC_EXPORTS["Garbage Collection"]
        THREAD_EXPORTS["Thread Management"]
        MEMORY_EXPORTS["Memory Operations"]
    end
    
    EXPORT_ACCESS --> R_FUNCTION
    R_FUNCTION --> CONFIG_CHECK
    CONFIG_CHECK --> |"Not configured"| MODULE_SEARCH
    CONFIG_CHECK --> |"Configured"| NATIVEFUNCTION
    MODULE_SEARCH --> |"Not found"| CMODULE_SEARCH
    MODULE_SEARCH --> |"Found"| NATIVEFUNCTION
    CMODULE_SEARCH --> NATIVEFUNCTION
    NATIVEFUNCTION --> PROXY_WRAP
    
    PROXY_WRAP --> CLASS_EXPORTS
    PROXY_WRAP --> OBJECT_EXPORTS
    PROXY_WRAP --> TYPE_EXPORTS
    PROXY_WRAP --> GC_EXPORTS
    PROXY_WRAP --> THREAD_EXPORTS
    PROXY_WRAP --> MEMORY_EXPORTS
```

**Export Categories and Key Functions**

| Category | Key Exports | Purpose |
|----------|-------------|---------|
| Class Operations | `classFromName`, `classGetMethods`, `classGetFields` | Class introspection |
| Object Operations | `objectNew`, `objectGetClass`, `objectUnbox` | Object manipulation |
| Type Operations | `typeGetClass`, `typeEquals`, `typeGetName` | Type system access |
| Garbage Collection | `gcCollect`, `gcHandleNew`, `gcHandleFree` | Memory management |
| Thread Management | `threadAttach`, `threadDetach`, `threadGetCurrent` | Threading support |

The export resolution process includes fallback mechanisms and user-configurable overrides through `Il2Cpp.$config.exports`.

Sources: [lib/exports.ts:29-521](), [lib/exports.ts:529-550]()

## High-Level Abstractions

The high-level abstraction layer consists of classes that extend `NativeStruct` to provide object-oriented access to IL2CPP runtime structures. These classes use the exports layer internally while presenting a more convenient API.

```mermaid
graph TB
    subgraph "NativeStruct Hierarchy"
        NATIVESTRUCT["NativeStruct"]
        ASSEMBLY["Il2Cpp.Assembly"]
        THREAD["Il2Cpp.Thread"] 
        TYPE["Il2Cpp.Type"]
        CLASS["Il2Cpp.Class"]
        OBJECT["Il2Cpp.Object"]
        FIELD["Il2Cpp.Field"]
        METHOD["Il2Cpp.Method"]
    end
    
    subgraph "Key Relationships"
        ASSEMBLY_IMAGE["Assembly.image"]
        THREAD_OBJECT["Thread.object"]
        TYPE_CLASS["Type.class"]
        CLASS_METHODS["Class.methods"]
        CLASS_FIELDS["Class.fields"]
    end
    
    subgraph "Decorators and Utilities"
        LAZY["@lazy decorator"]
        RECYCLE["@recycle decorator"]  
        GETTER["getter() utility"]
    end
    
    NATIVESTRUCT --> ASSEMBLY
    NATIVESTRUCT --> THREAD
    NATIVESTRUCT --> TYPE
    NATIVESTRUCT --> CLASS
    NATIVESTRUCT --> OBJECT
    NATIVESTRUCT --> FIELD
    NATIVESTRUCT --> METHOD
    
    ASSEMBLY --> ASSEMBLY_IMAGE
    THREAD --> THREAD_OBJECT
    TYPE --> TYPE_CLASS
    CLASS --> CLASS_METHODS
    CLASS --> CLASS_FIELDS
    
    LAZY -.-> ASSEMBLY
    LAZY -.-> THREAD
    LAZY -.-> TYPE
    RECYCLE -.-> ASSEMBLY
    RECYCLE -.-> TYPE
    GETTER -.-> ASSEMBLY
```

**Assembly Class Architecture**

The `Il2Cpp.Assembly` class demonstrates the typical pattern used by high-level abstractions:

- **Native Handle**: Extends `NativeStruct` to wrap a native pointer
- **Lazy Properties**: Uses `@lazy` decorator for expensive computations
- **Export Integration**: Calls `Il2Cpp.exports` functions internally
- **Cross-References**: Provides access to related objects (`image`, `object`)

Sources: [lib/structs/assembly.ts:1-50](), [lib/structs/thread.ts:1-182](), [lib/structs/type.ts:1-176]()

## Supporting Systems

The architecture includes several supporting systems that provide utility functions, configuration options, and runtime helpers.

```mermaid
graph TB
    subgraph "Configuration System"
        CONFIG["Il2Cpp.$config"]
        MODULE_NAME["moduleName override"]
        UNITY_VERSION["unityVersion override"]
        EXPORT_OVERRIDES["exports overrides"]
    end
    
    subgraph "Boxing and Primitives"
        BOXED_FUNC["Il2Cpp.boxed()"]
        PRIMITIVE_MAPPING["Type mapping"]
        CORLIB_CLASSES["Corlib primitive classes"]
    end
    
    subgraph "Application Info"
        APP_OBJECT["Il2Cpp.application"]
        DATA_PATH["dataPath property"]
        IDENTIFIER["identifier property"] 
        VERSION["version property"]
        UNITY_VERSION_DETECT["unityVersion detection"]
    end
    
    CONFIG --> MODULE_NAME
    CONFIG --> UNITY_VERSION
    CONFIG --> EXPORT_OVERRIDES
    
    BOXED_FUNC --> PRIMITIVE_MAPPING
    PRIMITIVE_MAPPING --> CORLIB_CLASSES
    
    APP_OBJECT --> DATA_PATH
    APP_OBJECT --> IDENTIFIER
    APP_OBJECT --> VERSION
    APP_OBJECT --> UNITY_VERSION_DETECT
```

**Configuration Override Examples**

The configuration system allows users to override automatic detection:

```typescript
// Module name override
Il2Cpp.$config.moduleName = "CustomName.dylib";

// Export function override  
Il2Cpp.$config.exports = {
    il2cpp_class_get_parent: () => Memory.scanSync(...)[0].address
};

// Unity version override
Il2Cpp.$config.unityVersion = "2019.4.31f1";
```

**Boxing System**

The boxing system provides seamless conversion between JavaScript primitives and IL2CPP boxed objects:

| JavaScript Type | IL2CPP Class | Boxing Function |
|----------------|--------------|-----------------|
| `boolean` | `System.Boolean` | `Il2Cpp.boxed(true)` |
| `number` | `System.Int32` (default) | `Il2Cpp.boxed(42)` |
| `Int64` | `System.Int64` | `Il2Cpp.boxed(int64Value)` |
| `NativePointer` | `System.IntPtr` (default) | `Il2Cpp.boxed(ptr)` |

Sources: [lib/config.ts:1-19](), [lib/boxed.ts:1-43](), [lib/application.ts:1-128]()

---

