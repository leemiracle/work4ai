<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 5 Runtime Inspection · fetched 2026-11-16 -->

# Runtime Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FLEXObjectListViewController.h](Classes/GlobalStateExplorers/FLEXObjectListViewController.h)
- [Classes/GlobalStateExplorers/FLEXObjectListViewController.m](Classes/GlobalStateExplorers/FLEXObjectListViewController.m)
- [Classes/GlobalStateExplorers/FLEXObjectRef.h](Classes/GlobalStateExplorers/FLEXObjectRef.h)
- [Classes/GlobalStateExplorers/FLEXObjectRef.m](Classes/GlobalStateExplorers/FLEXObjectRef.m)
- [Classes/Headers/FLEXSwiftInternal.h](Classes/Headers/FLEXSwiftInternal.h)
- [Classes/Utility/FLEXHeapEnumerator.h](Classes/Utility/FLEXHeapEnumerator.h)
- [Classes/Utility/FLEXHeapEnumerator.m](Classes/Utility/FLEXHeapEnumerator.m)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.h](Classes/Utility/Runtime/FLEXRuntimeUtility.h)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.m](Classes/Utility/Runtime/FLEXRuntimeUtility.m)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm)

</details>



Runtime Inspection provides the foundational layer for FLEX's dynamic object introspection capabilities. This system enables safe examination of live objects, heap enumeration, method invocation, and type analysis at runtime through the Objective-C runtime APIs.

The runtime inspection system supports higher-level FLEX features including object exploration, heap analysis, and live debugging. For object exploration workflows, see [Object Exploration](#3). For heap-based object discovery interfaces, see [Heap Exploration](#5.2).

## Core Components

The runtime inspection system consists of four primary components that work together to provide safe, comprehensive object introspection:

### FLEXRuntimeUtility
The central utility class providing safe wrappers around Objective-C runtime operations. It handles method invocation, property manipulation, type encoding parsing, and object validation with comprehensive error handling.

### FLEXHeapEnumerator  
Implements low-level heap scanning to discover live objects in memory. Uses malloc introspection APIs to enumerate objects across all heap zones while maintaining thread safety through zone locking.

### FLEXObjectRef
Provides a safe reference wrapper for objects that can optionally control object lifetimes. Used throughout FLEX to maintain references to discovered objects without affecting their retain counts unless explicitly requested.

### FLEXSwiftInternal
Detects Swift objects and classes by examining their class data bits, handling both legacy and stable Swift ABI formats across different iOS versions.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.h:47-116](), [Classes/Utility/FLEXHeapEnumerator.h:30-52](), [Classes/GlobalStateExplorers/FLEXObjectRef.h:11-41](), [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h:17-17]()

## Runtime Inspection Architecture

```mermaid
graph TB
    subgraph "Core Runtime Services"
        FRU["FLEXRuntimeUtility<br/>Safe Runtime Operations"]
        FHE["FLEXHeapEnumerator<br/>Memory Scanning"]
        FSI["FLEXSwiftInternal<br/>Swift Detection"]
    end
    
    subgraph "Object Reference Management"
        FOR["FLEXObjectRef<br/>Safe Object References"]
        FHS["FLEXHeapSnapshot<br/>Heap Analysis Results"]
    end
    
    subgraph "Runtime Introspection APIs"
        OBJC["objc_copyClassList<br/>Class Enumeration"]
        MALLOC["malloc_get_all_zones<br/>Heap Access"]
        RUNTIME["class_copyMethodList<br/>Method Introspection"]
    end
    
    subgraph "Client Systems"
        OE["Object Exploration<br/>System"]
        GSE["Global State<br/>Explorers"]
        OLVC["FLEXObjectListViewController<br/>Object Lists"]
    end
    
    FRU --> OBJC
    FRU --> RUNTIME
    FHE --> MALLOC
    FHE --> OBJC
    FSI --> RUNTIME
    
    FHE --> FOR
    FHE --> FHS
    FRU --> FOR
    
    OE --> FRU
    OE --> FOR
    GSE --> FHE
    GSE --> FHS
    OLVC --> FOR
    OLVC --> FHE
```

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:19-890](), [Classes/Utility/FLEXHeapEnumerator.m:37-238](), [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm:79-92]()

## Object Validation and Safety

Runtime inspection operations require careful validation to avoid crashes when examining potentially invalid memory. The system implements multiple layers of safety checks:

```mermaid
graph LR
    subgraph "Validation Pipeline"
        PTR["Pointer Validation<br/>FLEXPointerIsValidObjcObject"]
        ISA["ISA Validation<br/>Class Pointer Check"]
        RESP["Selector Response<br/>safeObject:respondsToSelector:"]
        KIND["Type Validation<br/>safeObject:isKindOfClass:"]
    end
    
    subgraph "Safe Operations"
        INVOKE["Method Invocation<br/>performSelector:onObject:"]
        DESC["Object Description<br/>safeDescriptionForObject:"]
        ENUM["Heap Enumeration<br/>enumerateLiveObjectsUsingBlock:"]
    end
    
    PTR --> ISA
    ISA --> RESP
    RESP --> KIND
    KIND --> INVOKE
    KIND --> DESC
    PTR --> ENUM
```

The validation pipeline ensures that objects are valid before attempting introspection operations. `FLEXRuntimeUtility` provides safe alternatives to standard Objective-C methods that could crash on invalid objects.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:23-25](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:183-209](), [Classes/Utility/FLEXHeapEnumerator.m:67-118]()

## Method Invocation System

The runtime inspection system supports dynamic method invocation with comprehensive argument handling and return value processing:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Argument Marshalling | `NSInvocation` + type encoding | Convert input values to proper argument types |
| Return Value Boxing | `valueForPrimitivePointer:objCType:` | Wrap primitive return values in NSValue |
| Error Handling | `FLEXRuntimeUtilityErrorDomain` | Capture and report invocation failures |
| Toll-Free Bridging | `isTollFreeBridgedValue:forCFType:` | Handle CF/Foundation type bridging |
| Swift Compatibility | `FLEXIsSwiftObjectOrClass` | Detect and handle Swift objects |

The method invocation system handles complex scenarios including struct arguments, pointer unwrapping, and exception recovery. It supports both instance and class method calls with full type safety validation.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:316-487](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:489-524](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:848-888]()

## Heap Enumeration Process 

The heap enumeration system provides the ability to discover and analyze all live objects in the application's memory space:

```mermaid
sequenceDiagram
    participant Client
    participant FHE as "FLEXHeapEnumerator"
    participant Zones as "malloc_zones"
    participant Callback as "range_callback"
    participant Classes as "registeredClasses"
    
    Client->>FHE: enumerateLiveObjectsUsingBlock:
    FHE->>Classes: updateRegisteredClasses()
    Classes-->>FHE: CFSet of valid classes
    FHE->>Zones: malloc_get_all_zones()
    Zones-->>FHE: Array of malloc zones
    
    loop For each zone
        FHE->>Zones: zone->introspect->force_lock()
        FHE->>Zones: zone->introspect->enumerator()
        Zones->>Callback: range_callback()
        
        loop For each memory range
            Callback->>Classes: CFSetContainsValue()
            alt Valid class found
                Callback->>Client: block(object, class)
            end
        end
        
        FHE->>Zones: zone->introspect->force_unlock()
    end
```

The enumeration process locks each malloc zone to ensure thread safety, then examines memory ranges to identify valid Objective-C objects by validating their `isa` pointers against the set of registered classes.

Sources: [Classes/Utility/FLEXHeapEnumerator.m:67-118](), [Classes/Utility/FLEXHeapEnumerator.m:39-60](), [Classes/Utility/FLEXHeapEnumerator.m:120-132]()

## Type Encoding Translation

Runtime inspection requires translation between Objective-C type encodings and human-readable type names. The system provides comprehensive type translation supporting both primitive and complex types:

| Encoding Category | Examples | Translation Method |
|-------------------|----------|-------------------|
| Primitives | `i`, `f`, `d` | Direct mapping to `int`, `float`, `double` |
| Objects | `@"NSString"` | Extract class name with pointer notation |
| Structures | `{CGRect=...}` | Extract struct name, enumerate fields |
| Pointers | `^i` | Recursive translation with pointer notation |
| Qualifiers | `rn^i` | Prefix translation (`const in int *`) |

The type encoding parser handles nested structures, named fields, and complex type compositions while providing readable output for debugging interfaces.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:699-843](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:618-669](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:75-85]()

## Integration with FLEX Systems

Runtime inspection serves as the foundation for multiple FLEX subsystems:

- **Object Exploration**: Uses `FLEXRuntimeUtility` for property/method introspection and safe method calling
- **Heap Analysis**: Leverages `FLEXHeapEnumerator` to discover object instances and analyze memory usage  
- **Live Object Browser**: Employs `FLEXObjectRef` to maintain safe references to discovered objects
- **Database Browser**: Uses heap enumeration to find database-related objects in memory
- **Network Monitor**: Applies runtime utilities for introspecting network-related objects

The runtime inspection system's safety guarantees and comprehensive error handling make it suitable for use in production environments where crashes must be avoided.

Sources: [Classes/GlobalStateExplorers/FLEXObjectListViewController.m:144-184](), [Classes/Utility/FLEXHeapEnumerator.m:134-151](), [Classes/Utility/FLEXHeapEnumerator.m:194-236]()

---

