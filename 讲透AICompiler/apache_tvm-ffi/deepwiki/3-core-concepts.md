<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 3 Core Concepts · fetched 2026-11-17 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/any.h](include/tvm/ffi/any.h)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/function.h](include/tvm/ffi/function.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/string.h](include/tvm/ffi/string.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_function.cc](tests/cpp/test_function.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/test_string.cc](tests/cpp/test_string.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_string.py](tests/python/test_string.py)

</details>



## Purpose and Scope

This page introduces the fundamental concepts underlying TVM-FFI's design and operation. It provides an overview of the multi-layered architecture, the type system, object lifecycle management, and data representation strategies that enable efficient foreign function interface (FFI) operations between Python, C, and C++.

For detailed information about specific aspects:
- FFI architecture and layer interactions: see [FFI Architecture & Layers](#3.1)
- Type registration and reflection: see [Type System & Registration](#3.2)
- Reference counting and smart pointers: see [Object Lifecycle & Memory Management](#3.3)

## The FFI Boundary

TVM-FFI enables interoperability between Python and C++/C code through a carefully designed boundary layer. The core challenge is to safely marshal data structures and function calls across language boundaries while maintaining efficiency and type safety.

Title: FFI Boundary and Object Mapping
```mermaid
graph TB
    subgraph "Python_Space"
        PyObjects["Python Objects<br/>(PyObject*)"]
        PyAPI["Python API Functions"]
    end
    
    subgraph "FFI_Boundary"
        TVMFFIAny["TVMFFIAny<br/>16-byte union type"]
        TVMFFIObject["TVMFFIObject<br/>Reference-counted header"]
    end
    
    subgraph "CPP_Space"
        ObjectRef["ObjectRef<br/>Smart reference wrapper"]
        Object["Object<br/>Base class with header_"]
        ObjectPtr["ObjectPtr[T]<br/>Strong reference"]
    end
    
    PyObjects -->|"Conversion"| TVMFFIAny
    TVMFFIAny -->|"Type dispatch"| ObjectRef
    ObjectRef -->|"Wraps"| ObjectPtr
    ObjectPtr -->|"Points to"| Object
    Object -->|"Inherits from"| TVMFFIObject
    
    PyAPI -->|"Calls via Cython"| TVMFFIAny
    TVMFFIAny -->|"Safe function calls"| ObjectRef
```
Sources: [include/tvm/ffi/c_api.h:257-302](), [include/tvm/ffi/object.h:163-220]()

### Universal Type Representation

At the heart of the FFI boundary is `TVMFFIAny`, a 16-byte structure that can represent any value crossing the FFI:

| Field | Size | Purpose |
|-------|------|---------|
| `type_index` | 4 bytes | Runtime type identifier (see `TVMFFITypeIndex`) |
| `zero_padding` / `small_str_len` | 4 bytes | Padding for alignment, or small string length |
| Value union | 8 bytes | Holds `v_int64`, `v_float64`, `v_obj`, `v_device`, or small byte arrays |

The type index determines how to interpret the 8-byte value field. This design allows efficient on-stack storage for small values while supporting arbitrary heap-allocated objects through pointers.

Sources: [include/tvm/ffi/c_api.h:257-302]()

## Type Index System

Every value in TVM-FFI has a runtime type index that identifies its type. Type indices fall into several categories defined in the `TVMFFITypeIndex` enum.

Title: Type Index Categories
```mermaid
graph LR
    subgraph "Type_Index_Space"
        POD["POD Types<br/>[0, 64)<br/>kTVMFFINone=0<br/>kTVMFFIInt=1<br/>kTVMFFIFloat=3"]
        Static["Static Object Types<br/>[64, 128)<br/>kTVMFFIObject=64<br/>kTVMFFIStr=65<br/>kTVMFFIFunction=68<br/>kTVMFFITensor=70"]
        Dynamic["Dynamic Object Types<br/>[128, ∞)<br/>User-defined types<br/>Allocated at runtime"]
    end
    
    POD -->|"Compile-time fixed"| Static
    Static -->|"Can extend"| Dynamic
```
Sources: [include/tvm/ffi/c_api.h:84-192]()

### Type Categories

1. **Plain Old Data (POD) Types** (`[0, kTVMFFIStaticObjectBegin)`):
   - `kTVMFFINone` (0): Null/None value [include/tvm/ffi/c_api.h:105-106]()
   - `kTVMFFIInt` (1): 64-bit integer [include/tvm/ffi/c_api.h:107-108]()
   - `kTVMFFIBool` (2): Boolean value [include/tvm/ffi/c_api.h:109-110]()
   - `kTVMFFIFloat` (3): 64-bit floating point [include/tvm/ffi/c_api.h:111-112]()
   - `kTVMFFIDevice` (6): DLPack device descriptor [include/tvm/ffi/c_api.h:117-118]()
   - `kTVMFFISmallStr` (11): Small string (≤7 bytes) stored inline [include/tvm/ffi/c_api.h:127-128]()

2. **Static Object Types** (`[kTVMFFIStaticObjectBegin, kTVMFFIDynObjectBegin)`):
   - Pre-allocated indices for built-in object types.
   - `kTVMFFIObject` (64): Base object type [include/tvm/ffi/c_api.h:133-137]()
   - `kTVMFFIStr` (65): String object [include/tvm/ffi/c_api.h:138-141]()
   - `kTVMFFIFunction` (68): Function object [include/tvm/ffi/c_api.h:148-149]()
   - `kTVMFFITensor` (70): Tensor object [include/tvm/ffi/c_api.h:154-157]()
   - `kTVMFFIArray` (71): Array container [include/tvm/ffi/c_api.h:158-159]()

3. **Dynamic Object Types** (`[kTVMFFIDynObjectBegin, ∞)`):
   - Allocated at runtime for user-defined types.
   - Type index assigned via `GetOrAllocTypeIndex` in the `TypeTable`. [src/ffi/object.cc:122-124]()

Sources: [include/tvm/ffi/c_api.h:84-192](), [src/ffi/object.cc:122-186]()

## Type Registration and Hierarchy

Types are registered in a global `TypeTable` that maintains metadata about each type including its type key (string identifier), parent type, and reflection information.

Title: Type Registration Hierarchy
```mermaid
graph TB
    subgraph "TypeTable_Global_Registry"
        TypeKey["Type Key String<br/>e.g., 'ffi.Object'<br/>'test.Int'"]
        TypeIndex["Type Index<br/>Runtime integer ID"]
        TypeInfo["TVMFFITypeInfo Structure<br/>- type_key<br/>- type_depth<br/>- type_ancestors[]<br/>- num_fields<br/>- fields[]<br/>- methods[]"]
    end
    
    subgraph "Type_Hierarchy_Example"
        Object["Object<br/>index=64, depth=0"]
        TNumber["TNumberObj<br/>index=dynamic, depth=1"]
        TInt["TIntObj<br/>index=dynamic, depth=2"]
        TFloat["TFloatObj<br/>index=dynamic, depth=2"]
    end
    
    TypeKey -->|"Maps to"| TypeIndex
    TypeIndex -->|"Indexes into"| TypeInfo
    
    Object -->|"Parent"| TNumber
    TNumber -->|"Parent"| TInt
    TNumber -->|"Parent"| TFloat
    
    TypeInfo -->|"Describes hierarchy"| Object
```
Sources: [src/ffi/object.cc:60-116](), [include/tvm/ffi/c_api.h:943-980]()

### Type Depth and Ancestors

Each type stores its depth in the inheritance hierarchy and an array of ancestor types. This enables efficient runtime type checking via the `TVMFFITypeInfo` structure. [include/tvm/ffi/c_api.h:943-980]()

In `TypeTable::Entry`, ancestors are copied from the parent and the parent itself is added as the last ancestor. [src/ffi/object.cc:91-101]() This allows O(1) type checking by verifying if a target type's index appears at the correct depth in the object's ancestor list.

Sources: [src/ffi/object.cc:63-116](), [include/tvm/ffi/c_api.h:943-980]()

## Object System Architecture

All heap-allocated objects in TVM-FFI inherit from the `Object` base class, which provides intrusive reference counting and runtime type information.

Title: Object Model and Lifecycle
```mermaid
graph TB
    subgraph "CPP_Object_Model"
        Object["Object<br/>- header_: TVMFFIObject<br/>- type_index()<br/>- use_count()"]
        CustomObj["CustomObj : Object<br/>- custom fields<br/>- _type_key<br/>- _type_index"]
    end
    
    subgraph "Smart_Pointer_Wrappers"
        ObjectPtr["ObjectPtr[T]<br/>Strong reference<br/>Calls IncRef/DecRef"]
        WeakObjectPtr["WeakObjectPtr[T]<br/>Weak reference<br/>Can expire"]
        ObjectRef["ObjectRef<br/>Base wrapper class<br/>data_: ObjectPtr[Object]"]
    end
    
    subgraph "Reference_Counting"
        Header["TVMFFIObject header_<br/>- combined_ref_count: uint64_t<br/>  [0:31] strong count<br/>  [32:63] weak count<br/>- type_index: int32_t<br/>- deleter: function pointer"]
    end
    
    Object -->|"Contains"| Header
    CustomObj -->|"Inherits"| Object
    ObjectPtr -->|"Manages"| Object
    WeakObjectPtr -->|"Observes"| Object
    ObjectRef -->|"Wraps"| ObjectPtr
    Header -->|"Atomic operations"| ObjectPtr
```
Sources: [include/tvm/ffi/object.h:163-220](), [include/tvm/ffi/c_api.h:203-249]()

### Object Header Structure

Every object begins with a `TVMFFIObject` header that contains all the metadata needed for lifecycle management:

| Field | Type | Purpose |
|-------|------|---------|
| `combined_ref_count` | `uint64_t` | Combined strong (lower 32 bits) and weak (upper 32 bits) reference counts [include/tvm/ffi/object.h:141-147]() |
| `type_index` | `int32_t` | Runtime type identifier [include/tvm/ffi/c_api.h:239-240]() |
| `deleter` | Function pointer | Called when reference counts reach zero [include/tvm/ffi/c_api.h:244-245]() |

The combined reference count enables atomic operations on both counts simultaneously, which is critical for the weak pointer promotion algorithm. [include/tvm/ffi/object.h:141-147]()

Sources: [include/tvm/ffi/c_api.h:232-249](), [include/tvm/ffi/object.h:141-147]()

## Memory Management Model

TVM-FFI uses intrusive reference counting with support for both strong and weak references.

Title: Reference Counting State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created: make_object[T]()
    Created --> StrongRef: strong_count=1, weak_count=1
    
    StrongRef --> StrongRef: IncRef / DecRef
    StrongRef --> WeakOnly: DecRef (strong to 0)
    StrongRef --> Deleted: DecRef (both to 0)
    
    WeakOnly --> WeakOnly: IncWeakRef / DecWeakRef
    WeakOnly --> MemoryFreed: DecWeakRef (weak to 0)
    WeakOnly --> StrongRef: TryPromoteWeakPtr (success)
    
    Deleted --> MemoryFreed: DecWeakRef (weak to 0)
    MemoryFreed --> [*]
    
    note right of WeakOnly
        Strong deleter called
        Object destroyed but
        memory block retained
    end note
    
    note right of MemoryFreed
        Weak deleter called
        Memory block freed
    end note
```
Sources: [include/tvm/ffi/c_api.h:201-225](), logic inferred from `TVMFFIObjectDeleterFlagBitMask`

### Two-Phase Deletion

When an object's strong reference count reaches zero:

1. **Strong Deletion Phase**: The object's destructor is called via the strong deleter flag (`kTVMFFIObjectDeleterFlagBitMaskStrong`). This destroys the object's contents but does not free the memory block. [include/tvm/ffi/c_api.h:209-210]()

2. **Weak Deletion Phase**: When the weak reference count subsequently reaches zero, the weak deleter flag (`kTVMFFIObjectDeleterFlagBitMaskWeak`) triggers memory deallocation. [include/tvm/ffi/c_api.h:211-212]()

Sources: [include/tvm/ffi/c_api.h:201-225]()

## Data Flow Across the FFI Boundary

When a function call crosses the FFI boundary, arguments and return values are converted through `TVMFFIAny` and `AnyView`.

Title: FFI Function Call Sequence
```mermaid
sequenceDiagram
    participant Python as Python Layer
    participant Setter as TVMFFIPyArgSetter
    participant Any as TVMFFIAny
    participant C_API as TVMFFIFunctionCall
    participant Traits as TypeTraits[T]
    participant Cpp as C++ Implementation
    
    Python->>Setter: Python object
    Setter->>Any: Convert to TVMFFIAny
    Note over Any: type_index + value union
    
    Python->>C_API: Call with args[]
    C_API->>Traits: TryCastFromAnyView
    Traits->>Cpp: Reconstructed C++ type
    Cpp->>Cpp: Function execution
    Cpp->>Traits: Result T
    Traits->>Any: MoveToAny
    Any->>Python: Return to Python
```
Sources: [include/tvm/ffi/type_traits.h:42-67](), [include/tvm/ffi/function.h:113-149]()

### Type Dispatch Mechanism

The conversion from `TVMFFIAny` to concrete C++ types is handled by `TypeTraits<T>` specializations. Each type provides:

- `CopyToAnyView`: Convert a value T to `AnyView`. [include/tvm/ffi/type_traits.h:46-46]()
- `TryCastFromAnyView`: Convert an `AnyView` to a T, applying type conversion if necessary. [include/tvm/ffi/type_traits.h:51-51]()
- `CheckAnyStrict`: Check if an `Any` stores a result of `CopyToAnyView` of current T. [include/tvm/ffi/type_traits.h:48-48]()

Sources: [include/tvm/ffi/type_traits.h:42-114]()

## Reflection and Metadata

Types can register reflection metadata that enables runtime introspection, serialization, and dynamic property access.

| Metadata Type | Code Entity | Purpose |
|---------------|-------------|---------|
| Fields | `TVMFFIFieldInfo` | Field name, offset, flags, and default values. [include/tvm/ffi/c_api.h:721-744]() |
| Methods | `TVMFFIMethodInfo` | Method name, function handle, and docstrings. [include/tvm/ffi/c_api.h:764-783]() |
| Type Metadata | `TVMFFITypeMetadata` | Size, alignment, and structural equality/hash kinds. [include/tvm/ffi/c_api.h:925-941]() |

The reflection system enables Python to dynamically access C++ object fields via `FieldGetter` and `FieldSetter` without manual binding code. [tests/cpp/test_reflection.cc:89-104]()

Sources: [include/tvm/ffi/c_api.h:694-941](), [src/ffi/object.cc:196-271]()

### Example: Field Registration

In C++, types use `ObjectDef` to register their structure:

```cpp
refl::ObjectDef<TIntObj>()
    .def_ro("value", &TIntObj::value)  // Read-only field
    .def_static("static_add", &TInt::StaticAdd, "static add method");
```
Sources: [tests/cpp/testing_object.h:92-94]()

This registration populates the `TVMFFITypeInfo` fields and methods arrays, allowing the FFI to discover these properties at runtime. [src/ffi/object.cc:196-271]()

## Summary

The core concepts of TVM-FFI revolve around:

1. **Universal Representation**: `TVMFFIAny` acts as the standard exchange format.
2. **Global Type Registry**: `TypeTable` manages the hierarchy and reflection data.
3. **Intrusive Memory Management**: `TVMFFIObject` provides atomic reference counting for shared ownership.
4. **Extensible Reflection**: Automatic binding of fields and methods via metadata registration.

For details, see [FFI Architecture & Layers](#3.1), [Type System & Registration](#3.2), and [Object Lifecycle & Memory Management](#3.3).

---

