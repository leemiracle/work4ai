<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 9 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/exports.ts](lib/exports.ts)
- [lib/structs/assembly.ts](lib/structs/assembly.ts)
- [lib/structs/thread.ts](lib/structs/thread.ts)
- [lib/structs/type.ts](lib/structs/type.ts)
- [test/GameAssembly.cs](test/GameAssembly.cs)

</details>



This document covers advanced usage scenarios and internal implementation details of frida-il2cpp-bridge that go beyond basic API usage. It explores complex runtime manipulation techniques, internal architecture patterns, and sophisticated type system handling.

For basic API usage and examples, see [Examples & Usage Patterns](#6). For deep dives into specific type system mechanics, see [IL2CPP Type System Deep Dive](#8).

## Native Structure Abstractions

The frida-il2cpp-bridge architecture is built around a sophisticated native structure abstraction layer that provides high-level interfaces to IL2CPP runtime structures. These abstractions handle the complexity of different Unity versions and platform-specific implementations.

### NativeStruct Foundation

All core IL2CPP entities inherit from a `NativeStruct` base class that provides memory management and lazy initialization patterns. Key implementations include:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Il2Cpp.Assembly` | Assembly metadata access | Image resolution, object mapping |
| `Il2Cpp.Thread` | Thread management | Cross-platform ID resolution, scheduling |
| `Il2Cpp.Class` | Type definitions | Generic inflation, inheritance chains |
| `Il2Cpp.Method` | Method metadata | Parameter resolution, invocation |

### Assembly Resolution Strategy

The `Il2Cpp.Assembly` class demonstrates advanced runtime adaptation techniques for handling Unity version differences:

```mermaid
graph TD
    Assembly["Il2Cpp.Assembly"] --> ImageResolution["Image Resolution Strategy"]
    ImageResolution --> ExportAvailable{"il2cpp_assembly_get_image available?"}
    ExportAvailable -->|Yes| DirectExport["Direct Export Call"]
    ExportAvailable -->|No| FallbackStrategy["Fallback Strategy"]
    
    FallbackStrategy --> GetType["GetType('<Module>')"]
    GetType --> GetModule["get_Module()"]
    GetModule --> ExtractImpl["Extract _impl field"]
    
    DirectExport --> Image["Il2Cpp.Image"]
    ExtractImpl --> Image
    
    Image --> Name["Assembly Name Resolution"]
```

**Assembly Image Resolution Fallback Strategy**

Sources: [lib/structs/assembly.ts:6-29]()

### Thread Management Complexity

The `Il2Cpp.Thread` implementation handles significant platform-specific complexity:

```mermaid
graph TD
    ThreadId["Thread ID Resolution"] --> Platform{"Platform Check"}
    Platform -->|Windows| WindowsImpl["Direct thread_id field"]
    Platform -->|POSIX| PosixStrategy["POSIX Thread Strategy"]
    
    PosixStrategy --> CurrentThread["Get Current Thread"]
    CurrentThread --> FindOffset["Find Kernel ID Offset"]
    FindOffset --> OffsetCalculation["Offset-based ID Resolution"]
    
    WindowsImpl --> ThreadIdResult["Native Thread ID"]
    OffsetCalculation --> ThreadIdResult
    
    ThreadScheduling["Thread Scheduling"] --> SyncContext{"Synchronization Context Available?"}
    SyncContext -->|Yes| PostDelegate["Post Delegate"]
    SyncContext -->|No| RunOnThread["Process.runOnThread()"]
    
    PostDelegate --> ScriptBinding["Script Cleanup Binding"]
    ScriptBinding --> CallbackSafety["Callback Memory Safety"]
```

**Thread Management Architecture**

Sources: [lib/structs/thread.ts:4-26](), [lib/structs/thread.ts:84-116]()

## Export Resolution & Native Function Binding

The `Il2Cpp.exports` system provides a sophisticated native function resolution mechanism that handles Unity version differences, obfuscation, and missing exports gracefully.

### Export Resolution Hierarchy

```mermaid
graph TD
    ExportRequest["Export Function Request"] --> ConfigOverride{"Configuration Override?"}
    ConfigOverride -->|Yes| ConfigFunction["Il2Cpp.$config.exports[name]()"]
    ConfigOverride -->|No| ModuleSearch["Module.findExportByName()"]
    
    ModuleSearch --> MemorySnapshot["memorySnapshotExports[name]"]
    
    ConfigFunction --> FunctionCreation["NativeFunction Creation"]
    MemorySnapshot --> FunctionCreation
    
    FunctionCreation --> NullCheck{"Function Handle NULL?"}
    NullCheck -->|Yes| ProxyCreation["Error Proxy Creation"]
    NullCheck -->|No| ValidFunction["Valid NativeFunction"]
    
    ProxyCreation --> LazyError["Lazy Error on Invocation"]
    ValidFunction --> FunctionReady["Function Ready"]
```

**Export Resolution Strategy**

The proxy mechanism provides informative error messages for missing exports:

| Error Type | Cause | Resolution Strategy |
|------------|-------|-------------------|
| Unresolved Export | Function name not found | Check Unity version compatibility |
| NULL Handle | Export points to NULL | Library stripped/obfuscated |
| Missing Override | Custom export needed | Use `Il2Cpp.$config.exports` |

Sources: [lib/exports.ts:529-550]()

## Advanced Type System Operations

The IL2CPP type system requires sophisticated handling for complex scenarios involving generics, inheritance, and value types.

### Type Enumeration & Classification

The `Il2Cpp.Type.Enum` system provides runtime type classification:

```mermaid
graph TD
    TypeSystem["Il2Cpp.Type System"] --> EnumInit["Type.Enum Initialization"]
    EnumInit --> CoreTypes["Core Type Resolution"]
    CoreTypes --> GenericHandling["Generic Type Handling"]
    
    CoreTypes --> PrimitiveTypes["Primitive Types<br/>VOID, BOOLEAN, INT, etc."]
    CoreTypes --> ReferenceTypes["Reference Types<br/>OBJECT, STRING, CLASS"]
    CoreTypes --> ComplexTypes["Complex Types<br/>ARRAY, GENERIC_INSTANCE"]
    
    GenericHandling --> VarTypes["VAR/MVAR Resolution"]
    VarTypes --> ActionGeneric["System.Action`1 Analysis"]
    VarTypes --> ArrayGeneric["System.Array AsReadOnly Analysis"]
    
    TypeClassification["Type Classification"] --> FridaMapping["Frida Type Mapping"]
    FridaMapping --> ValueTypeFields["Value Type Field Analysis"]
    FridaMapping --> ReferenceCheck["By-Reference Check"]
```

**Type System Classification**

Sources: [lib/structs/type.ts:6-44](), [lib/structs/type.ts:54-106]()

### Complex Generic Resolution

The test scenarios in `GameAssembly.cs` demonstrate advanced generic handling requirements:

```mermaid
graph TD
    GenericInflation["Generic Type Inflation"] --> ClassGeneric["Class-Level Generics"]
    GenericInflation --> MethodGeneric["Method-Level Generics"]
    
    ClassGeneric --> ParentClass["Parent<ClassType>"]
    ParentClass --> ChildClass["Child : Parent<Object>"]
    
    MethodGeneric --> MethodOverloads["Generic Method Overloads"]
    MethodOverloads --> TypeConstraints["Type Constraint Resolution"]
    
    MethodOverloads --> SingleGeneric["A<T>()"]
    MethodOverloads --> DoubleGeneric["A<T,U>()"]
    MethodOverloads --> TripleGeneric["A<T,U,V>()"]
    
    TypeConstraints --> InflationStrategy["Method Inflation Strategy"]
    InflationStrategy --> ParameterMatching["Parameter Type Matching"]
```

**Generic Method Inflation Test Cases**

Sources: [test/GameAssembly.cs:286-330]()

## Memory Management & Performance Considerations

Advanced usage requires understanding memory management patterns and performance implications.

### Garbage Collection Integration

```mermaid
graph TD
    GCOperations["GC Operations"] --> Collection["Collection Control"]
    GCOperations --> Monitoring["Heap Monitoring"]
    GCOperations --> Handles["GC Handle Management"]
    
    Collection --> Disable["il2cpp_gc_disable"]
    Collection --> Enable["il2cpp_gc_enable"]
    Collection --> Collect["il2cpp_gc_collect"]
    Collection --> Incremental["il2cpp_gc_start_incremental_collection"]
    
    Monitoring --> HeapSize["il2cpp_gc_get_heap_size"]
    Monitoring --> UsedSize["il2cpp_gc_get_used_size"]
    Monitoring --> TimeSlice["il2cpp_gc_get_max_time_slice_ns"]
    
    Handles --> NewHandle["il2cpp_gchandle_new"]
    Handles --> WeakHandle["il2cpp_gchandle_new_weakref"]
    Handles --> FreeHandle["il2cpp_gchandle_free"]
    Handles --> GetTarget["il2cpp_gchandle_get_target"]
```

**Garbage Collection Integration Points**

Sources: [lib/exports.ts:230-296]()

### Memory Snapshot Analysis

The memory snapshot system provides advanced debugging capabilities:

| Function | Purpose | Usage Scenario |
|----------|---------|----------------|
| `il2cpp_capture_memory_snapshot` | Capture runtime state | Memory leak analysis |
| `il2cpp_memory_snapshot_get_classes` | Enumerate loaded classes | Type discovery |
| `il2cpp_memory_snapshot_get_objects` | Enumerate live objects | Object tracking |
| `il2cpp_free_captured_memory_snapshot` | Release snapshot memory | Resource cleanup |

Sources: [lib/exports.ts:346-360]()

## Runtime Manipulation Patterns

Advanced scenarios require sophisticated runtime manipulation techniques that go beyond simple method invocation.

### Complex Overload Resolution

The test framework demonstrates complex overload resolution scenarios:

```mermaid
graph TD
    OverloadResolution["Method Overload Resolution"] --> InheritanceChain["Inheritance Chain Analysis"]
    OverloadResolution --> GenericConstraints["Generic Constraint Matching"]
    OverloadResolution --> ParameterVariance["Parameter Variance Rules"]
    
    InheritanceChain --> RootClass["Root"]
    InheritanceChain --> Child1["Child1 : Root"]
    InheritanceChain --> Child11["Child11 : Child1"]
    InheritanceChain --> Child2["Child2 : Root"]
    InheritanceChain --> Child3["Child3 : Root"]
    
    GenericConstraints --> OpenGeneric["Child4<T> : Root"]
    GenericConstraints --> ClosedGeneric["Child4<Root>"]
    GenericConstraints --> MultiGeneric["Child41<T,U> : Child4<T>"]
    
    ParameterVariance --> StaticVsInstance["Static vs Instance Methods"]
    ParameterVariance --> NewKeyword["new Keyword Hiding"]
    ParameterVariance --> NestedClass["Nested Class Resolution"]
```

**Complex Overload Resolution Test Matrix**

Sources: [test/GameAssembly.cs:36-166]()

### Thread Synchronization & Scheduling

Advanced thread management requires understanding synchronization context integration:

```mermaid
graph TD
    ThreadOps["Thread Operations"] --> Attachment["Thread Attachment"]
    ThreadOps --> Scheduling["Callback Scheduling"]
    ThreadOps --> Synchronization["Object Synchronization"]
    
    Attachment --> AttachDomain["il2cpp_thread_attach"]
    Attachment --> DetachDomain["il2cpp_thread_detach"]
    
    Scheduling --> SyncContext["Synchronization Context"]
    SyncContext --> MainThread["Main Thread Context"]
    SyncContext --> BackgroundThread["Background Thread Context"]
    
    Synchronization --> Monitor["Monitor Operations"]
    Monitor --> Enter["il2cpp_monitor_enter"]
    Monitor --> Exit["il2cpp_monitor_exit"]
    Monitor --> Wait["il2cpp_monitor_wait"]
    Monitor --> Pulse["il2cpp_monitor_pulse"]
```

**Thread Management Integration**

Sources: [lib/exports.ts:482-500](), [lib/exports.ts:410-436]()

## Debugging & Troubleshooting Advanced Scenarios

Complex IL2CPP applications require sophisticated debugging approaches.

### Export Resolution Failures

Common export resolution issues and diagnostic approaches:

| Issue | Symptoms | Diagnostic Strategy |
|-------|----------|-------------------|
| Stripped Library | NULL export handles | Use `Il2Cpp.$config.exports` overrides |
| Obfuscated Names | Export not found | Memory scanning for patterns |
| Version Incompatibility | Runtime errors | Check Unity version matrix |
| Custom IL2CPP Build | Unexpected behavior | Hook internal functions |

### Memory Analysis Techniques

Advanced memory analysis requires understanding the interaction between Frida and IL2CPP memory management:

```mermaid
graph TD
    MemoryAnalysis["Memory Analysis"] --> LivenessAnalysis["Liveness Analysis"]
    MemoryAnalysis --> ObjectTracking["Object Tracking"]
    MemoryAnalysis --> LeakDetection["Leak Detection"]
    
    LivenessAnalysis --> AllocateStruct["il2cpp_unity_liveness_allocate_struct"]
    LivenessAnalysis --> CalculationBegin["il2cpp_unity_liveness_calculation_begin"]
    LivenessAnalysis --> FromStatics["il2cpp_unity_liveness_calculation_from_statics"]
    LivenessAnalysis --> CalculationEnd["il2cpp_unity_liveness_calculation_end"]
    
    ObjectTracking --> MemorySnapshot["Memory Snapshot Capture"]
    ObjectTracking --> ClassEnumeration["Class Enumeration"]
    ObjectTracking --> ObjectEnumeration["Object Enumeration"]
    
    LeakDetection --> HeapMonitoring["Heap Size Monitoring"]
    LeakDetection --> GCTrigger["Manual GC Triggering"]
    LeakDetection --> HandleTracking["GC Handle Tracking"]
```

**Advanced Memory Debugging Architecture**

Sources: [lib/exports.ts:322-344]()

---

