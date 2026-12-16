<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 5 C++ API Reference · fetched 2026-11-17 -->

# C++ API Reference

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

This document provides an overview of the C++ API for TVM-FFI. It covers the architecture, core components, and common usage patterns for working with TVM-FFI from C++. The C++ API is built as a type-safe, RAII-compliant wrapper over a stable C API layer, enabling cross-language interoperability while providing modern C++ conveniences.

For detailed information about specific components, see:
- C API Layer: [C API Layer](#5.1)
- Object System in C++: [Object System in C++](#5.2)
- Container Types in C++: [Container Types in C++](#5.3)
- Tensor API in C++: [Tensor API in C++](#5.4)

For Python API usage, see [Python API Reference](#4).

## Architecture Layers

The TVM-FFI C++ API is structured in two primary layers:

Title: TVM-FFI C++ Architecture Layers
```mermaid
graph TB
    subgraph "C++ User Code"
        UserCode["User Application<br/>make_object, ObjectRef, Array, Map"]
    end
    
    subgraph "C++ Wrapper Layer"
        ObjectRef["ObjectRef<br/>include/tvm/ffi/object.h:754"]
        ObjectPtr["ObjectPtr&lt;T&gt;<br/>include/tvm/ffi/object.h:475"]
        WeakObjectPtr["WeakObjectPtr&lt;T&gt;<br/>include/tvm/ffi/object.h:612"]
        Array["Array&lt;T&gt;<br/>include/tvm/ffi/container/array.h"]
        Map["Map&lt;K,V&gt;<br/>include/tvm/ffi/container/map.h"]
        String["String<br/>include/tvm/ffi/string.h"]
        Function["Function<br/>include/tvm/ffi/function.h"]
        Tensor["Tensor<br/>include/tvm/ffi/container/tensor.h"]
    end
    
    subgraph "C API Layer (Stable ABI)"
        TVMFFIAny["TVMFFIAny<br/>include/tvm/ffi/c_api.h:257"]
        TVMFFIObject["TVMFFIObject<br/>include/tvm/ffi/c_api.h:203"]
        TVMFFITypeIndex["TVMFFITypeIndex<br/>include/tvm/ffi/c_api.h:86"]
        TVMFFITypeInfo["TVMFFITypeInfo<br/>include/tvm/ffi/c_api.h:944"]
        CFunctions["C API Functions<br/>TVMFFIObjectIncRef<br/>TVMFFIObjectDecRef<br/>TVMFFIFunctionCall"]
    end
    
    subgraph "Core Implementation"
        TypeTable["TypeTable<br/>src/ffi/object.cc:60"]
        Object["Object<br/>include/tvm/ffi/object.h:201"]
        RefCounting["Reference Counting<br/>IncRef/DecRef/combined_ref_count"]
    end
    
    UserCode --> ObjectRef
    UserCode --> Array
    UserCode --> Map
    
    ObjectRef --> ObjectPtr
    ObjectPtr --> Object
    Array --> ObjectRef
    Map --> ObjectRef
    String --> ObjectRef
    Function --> ObjectRef
    Tensor --> ObjectRef
    
    ObjectPtr --> TVMFFIObject
    Object --> TVMFFIObject
    Object --> RefCounting
    
    TVMFFIObject --> CFunctions
    TVMFFITypeIndex --> TVMFFITypeInfo
    CFunctions --> TypeTable
    
    TypeTable --> TVMFFITypeInfo
```

**Sources:** [include/tvm/ffi/c_api.h:19-1196](), [include/tvm/ffi/object.h:1-1205](), [src/ffi/object.cc:1-533]()

### C API Layer (Stable ABI)

The C API layer provides a stable binary interface defined in [include/tvm/ffi/c_api.h]():

| Construct | Description | Location |
|-----------|-------------|----------|
| `TVMFFIAny` | Universal value type for FFI (16 bytes) | [include/tvm/ffi/c_api.h:257-302]() |
| `TVMFFIObject` | Object header with ref counting | [include/tvm/ffi/c_api.h:203-249]() |
| `TVMFFITypeIndex` | Runtime type identifier enum | [include/tvm/ffi/c_api.h:86-192]() |
| `TVMFFITypeInfo` | Runtime type metadata | [include/tvm/ffi/c_api.h:944-980]() |
| `TVMFFISafeCallType` | Function call signature | [include/tvm/ffi/c_api.h:411-412]() |

Key characteristics:
- **Stable ABI**: Can be called across different compilers and language boundaries.
- **Plain C types**: Uses only POD types and function pointers.
- **Error handling**: Managed via thread-local storage (`TVMFFIErrorMoveFromRaised`) [include/tvm/ffi/c_api.h:543]().
- **Type-agnostic**: `TVMFFIAny` is a discriminated union holding any value [include/tvm/ffi/c_api.h:257]().

**Sources:** [include/tvm/ffi/c_api.h:19-1196]()

### C++ Wrapper Layer (Type-Safe, RAII)

The C++ layer provides type safety, automatic memory management, and modern C++ idioms:

Title: C++ Smart Pointer and Reference Hierarchy
```mermaid
graph LR
    subgraph "Smart Pointers"
        ObjectPtr["ObjectPtr&lt;T&gt;<br/>Strong ownership"]
        WeakObjectPtr["WeakObjectPtr&lt;T&gt;<br/>Weak reference"]
    end
    
    subgraph "Reference Types"
        ObjectRef["ObjectRef<br/>Base reference"]
        Array["Array&lt;T&gt;"]
        Map["Map&lt;K,V&gt;"]
        String["String"]
    end
    
    subgraph "Object Types"
        Object["Object<br/>Base class"]
        CustomObj["CustomObj<br/>User-defined"]
    end
    
    ObjectRef -->|"contains"| ObjectPtr
    Array -->|"inherits"| ObjectRef
    Map -->|"inherits"| ObjectRef
    String -->|"inherits"| ObjectRef
    
    ObjectPtr -->|"points to"| Object
    WeakObjectPtr -->|"weak ref to"| Object
    CustomObj -->|"inherits"| Object
```

**Sources:** [include/tvm/ffi/object.h:475-741]()

## Core Components

### Type System and Registration

The type system uses a global `TypeTable` [src/ffi/object.cc:60]() to manage runtime type information:

Title: Type Registration and Allocation Flow
```mermaid
graph TB
    subgraph "Type Registration Flow"
        TypeKey["Type Key String<br/>'test.Int'"]
        Macro["TVM_FFI_DECLARE_OBJECT_INFO<br/>include/tvm/ffi/object.h:982"]
        GetOrAlloc["_GetOrAllocRuntimeTypeIndex<br/>Macro-generated method"]
        TVMFFITypeGetOrAllocIndex["TVMFFITypeGetOrAllocIndex<br/>include/tvm/ffi/c_api.h:1085"]
        TypeTable["TypeTable::GetOrAllocTypeIndex<br/>src/ffi/object.cc:122"]
        TypeIndex["Allocated TypeIndex<br/>Runtime identifier"]
    end
    
    subgraph "Type Information Storage"
        TypeTableEntry["TypeTable::Entry<br/>src/ffi/object.cc:63"]
        TypeInfo["TVMFFITypeInfo<br/>Fields, methods, ancestors"]
        TypeAncestors["type_ancestors[]<br/>Inheritance chain"]
    end
    
    TypeKey --> Macro
    Macro --> GetOrAlloc
    GetOrAlloc --> TVMFFITypeGetOrAllocIndex
    TVMFFITypeGetOrAllocIndex --> TypeTable
    TypeTable --> TypeIndex
    
    TypeTable --> TypeTableEntry
    TypeTableEntry --> TypeInfo
    TypeInfo --> TypeAncestors
```

**Example Usage:**

```cpp
// Declare a custom object type
class MyObj : public Object {
 public:
  int value;
  
  // Type declaration macro
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("my.Type", MyObj, Object);
};
```

**Sources:** [include/tvm/ffi/object.h:918-1001](), [src/ffi/object.cc:60-406]()

### Memory Management

TVM-FFI uses intrusive reference counting with combined strong/weak counters:

| Component | Location | Description |
|-----------|----------|-------------|
| `combined_ref_count` | [include/tvm/ffi/c_api.h:223]() | 64-bit atomic: lower 32 bits = strong, upper 32 bits = weak |
| `IncRef()` | [include/tvm/ffi/object.h:319-326]() | Atomic increment of strong count |
| `DecRef()` | [include/tvm/ffi/object.h:374-437]() | Atomic decrement with two-phase deletion |
| `TryPromoteWeakPtr()` | [include/tvm/ffi/object.h:332-360]() | CAS-based weak-to-strong promotion |
| `deleter` | [include/tvm/ffi/c_api.h:240]() | Function pointer for custom destruction |

**Reference Count Layout:**

```
combined_ref_count (64 bits):
┌──────────────────┬──────────────────┐
│  Weak (32 bits)  │ Strong (32 bits) │
└──────────────────┴──────────────────┘
```

**Deletion Flags:**

- `kTVMFFIObjectDeleterFlagBitMaskStrong` (0x1): Call destructor [include/tvm/ffi/c_api.h:209]().
- `kTVMFFIObjectDeleterFlagBitMaskWeak` (0x2): Free memory [include/tvm/ffi/c_api.h:213]().
- `kTVMFFIObjectDeleterFlagBitMaskBoth` (0x3): Both operations [include/tvm/ffi/c_api.h:219]().

**Sources:** [include/tvm/ffi/object.h:201-467](), [include/tvm/ffi/c_api.h:203-249]()

### Object Creation Pattern

Title: Object Creation Sequence
```mermaid
graph LR
    subgraph "Creation Flow"
        make_object["make_object&lt;T&gt;(args)<br/>include/tvm/ffi/memory.h"]
        Allocate["Allocate memory<br/>SimpleObjAllocator"]
        Construct["Placement new<br/>T::T(args)"]
        SetHeader["Set TVMFFIObject header<br/>type_index, deleter"]
        ObjectPtr["Return ObjectPtr&lt;T&gt;<br/>ref_count = 1"]
    end
    
    make_object --> Allocate
    Allocate --> Construct
    Construct --> SetHeader
    SetHeader --> ObjectPtr
```

**Sources:** [include/tvm/ffi/memory.h]()

## Common Usage Patterns

### Declaring a Custom Object Type

[tests/cpp/testing_object.h:59-88]() demonstrates the complete pattern:

```cpp
// Object container (storage class)
class TIntObj : public TNumberObj {
 public:
  int64_t value;
  
  TIntObj(int64_t value) : value(value) {}
  
  // Reflection registration
  inline static void RegisterReflection();
  
  // Type info declaration - FINAL means no subclasses
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("test.Int", TIntObj, TNumberObj);
};

// Reference wrapper (handle class)
class TInt : public TNumber {
 public:
  explicit TInt(int64_t value) {
    data_ = make_object<TIntObj>(value);
  }
  
  // Define ObjectRef methods
  TVM_FFI_DEFINE_OBJECT_REF_METHODS_NOTNULLABLE(TInt, TNumber, TIntObj);
};
```

**Sources:** [tests/cpp/testing_object.h:59-88]()

### Type Checking and Casting

Title: Type Checking Logic
```mermaid
graph TB
    subgraph "Type Check Methods"
        IsInstance["obj->IsInstance&lt;T&gt;()<br/>include/tvm/ffi/object.h:219"]
        Fast["Fast path: type_index check<br/>If within reserved slots"]
        Slow["Slow path: TypeInfo lookup<br/>Check type_ancestors array"]
    end
    
    subgraph "Casting Methods"
        RefAs["ObjectRef::as&lt;T&gt;()<br/>include/tvm/ffi/object.h:824"]
        PtrCast["static_cast&lt;T*&gt;(ptr)"]
    end
    
    IsInstance --> Fast
    IsInstance --> Slow
    RefAs --> IsInstance
    RefAs --> PtrCast
```

**Sources:** [include/tvm/ffi/object.h:155-161](), [include/tvm/ffi/object.h:1046-1082]()

### Inheritance Hierarchy Example

Title: Type Hierarchy Example
```mermaid
graph TB
    Object["Object<br/>_type_index = 64<br/>_type_depth = 0"]
    TNumberObj["TNumberObj<br/>_type_depth = 1<br/>_type_child_slots = 1"]
    TIntObj["TIntObj<br/>_type_depth = 2<br/>_type_final = true"]
    TFloatObj["TFloatObj<br/>_type_depth = 2<br/>_type_final = true"]
    
    Object --> TNumberObj
    TNumberObj --> TIntObj
    TNumberObj --> TFloatObj
```

**Type Index Allocation:**
- Parent allocates slots: `type_index` to `type_index + _type_child_slots` [src/ffi/object.cc:150]().
- Children allocated within parent's range when possible [src/ffi/object.cc:153]().
- Overflow allowed if `child_slots_can_overflow` is true [src/ffi/object.cc:159]().

**Sources:** [tests/cpp/testing_object.h:46-126](), [src/ffi/object.cc:122-178]()

## Key Header Files

| Header | Description | Key Types |
|--------|-------------|-----------|
| [include/tvm/ffi/c_api.h]() | C API definitions | `TVMFFIAny`, `TVMFFIObject`, `TVMFFITypeIndex` |
| [include/tvm/ffi/object.h]() | Object system | `Object`, `ObjectRef`, `ObjectPtr`, `WeakObjectPtr` |
| [include/tvm/ffi/memory.h]() | Object allocation | `make_object`, `make_inplace_array_object` |
| [include/tvm/ffi/container/array.h]() | Array container | `Array<T>`, `ArrayObj` |
| [include/tvm/ffi/container/map.h]() | Map container | `Map<K,V>`, `MapObj` |
| [include/tvm/ffi/string.h]() | String type | `String`, `Bytes` |
| [include/tvm/ffi/function.h]() | Function objects | `Function`, `TypedFunction` |
| [include/tvm/ffi/container/tensor.h]() | Tensor type | `Tensor`, `TensorObj` |
| [include/tvm/ffi/error.h]() | Error handling | `Error`, exception macros |
| [include/tvm/ffi/reflection/registry.h]() | Type reflection | `ObjectDef`, `TypeAttrDef` |

**Sources:** [include/tvm/ffi/]()

## Type Declaration Macros

| Macro | Purpose | Usage |
|-------|---------|-------|
| `TVM_FFI_DECLARE_OBJECT_INFO` | Declare dynamic type with subclasses | [include/tvm/ffi/object.h:982-984]() |
| `TVM_FFI_DECLARE_OBJECT_INFO_FINAL` | Declare final type (no subclasses) | [include/tvm/ffi/object.h:998-1001]() |
| `TVM_FFI_DECLARE_OBJECT_INFO_STATIC` | Declare static type index | [include/tvm/ffi/object.h:931-946]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NULLABLE` | Define nullable ObjectRef | [include/tvm/ffi/object.h:1013-1024]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NOTNULLABLE` | Define non-nullable ObjectRef | [include/tvm/ffi/object.h:1033-1042]() |

**Static Type Index Range:**
- `[0, 64)`: POD types (`int`, `float`, `bool`, etc.) [include/tvm/ffi/c_api.h:98]().
- `[64, 128)`: Built-in object types (`String`, `Array`, `Map`, etc.) [include/tvm/ffi/c_api.h:132]().
- `[128, ∞)`: Dynamically allocated types [include/tvm/ffi/c_api.h:186]().

**Sources:** [include/tvm/ffi/object.h:931-1042](), [include/tvm/ffi/c_api.h:86-192]()

## Object Lifecycle Diagram

Title: Object Lifecycle and Reference Counting
```mermaid
stateDiagram-v2
    [*] --> Allocated: make_object&lt;T&gt;()
    Allocated --> StrongRef1: Initial ref_count = 1
    
    StrongRef1 --> StrongRefN: Copy ObjectPtr/ObjectRef
    StrongRefN --> StrongRef1: Destructor
    
    StrongRefN --> WeakRefs: Create WeakObjectPtr
    WeakRefs --> StrongRefN: lock() succeeds
    WeakRefs --> WeakRefsOnly: Last strong ref destroyed
    
    StrongRef1 --> WeakRefsOnly: Last strong ref destroyed
    WeakRefsOnly --> [*]: Last weak ref destroyed
    
    StrongRef1 --> [*]: No weak refs
    
    note right of Allocated
        combined_ref_count = 0x100000001
        (strong=1, weak=1)
    end note
    
    note right of WeakRefsOnly
        DeleterFlag::Strong called
        Object destroyed
        Memory still allocated
    end note
    
    note right of [*]
        DeleterFlag::Weak called
        Memory freed
    end note
```

**Sources:** [include/tvm/ffi/object.h:319-459]()

## Reflection System

The reflection system enables runtime introspection and Python binding generation:

Title: Reflection Registration and Metadata Flow
```mermaid
graph TB
    subgraph "Reflection Registration"
        RegisterReflection["T::RegisterReflection()<br/>tests/cpp/testing_object.h:90"]
        ObjectDef["ObjectDef&lt;T&gt;()<br/>reflection/registry.h"]
        DefField["def_ro/def_rw<br/>Field registration"]
        DefMethod["def<br/>Method registration"]
        TypeAttrDef["TypeAttrDef&lt;T&gt;()<br/>Custom attributes"]
    end
    
    subgraph "Stored Metadata"
        TVMFFIFieldInfo["TVMFFIFieldInfo<br/>include/tvm/ffi/c_api.h:817"]
        TVMFFIMethodInfo["TVMFFIMethodInfo<br/>include/tvm/ffi/c_api.h:871"]
        TVMFFITypeAttrColumn["TVMFFITypeAttrColumn<br/>include/tvm/ffi/c_api.h:933"]
    end
    
    RegisterReflection --> ObjectDef
    ObjectDef --> DefField
    ObjectDef --> DefMethod
    RegisterReflection --> TypeAttrDef
    
    DefField --> TVMFFIFieldInfo
    DefMethod --> TVMFFIMethodInfo
    TypeAttrDef --> TVMFFITypeAttrColumn
```

**Example Reflection Registration:**

[tests/cpp/testing_object.h:90-110]() shows field, method, and attribute registration:

```cpp
inline void TIntObj::RegisterReflection() {
  namespace refl = tvm::ffi::reflection;
  refl::ObjectDef<TIntObj>()
      .def_ro("value", &TIntObj::value)
      .def_static("static_add", &TInt::StaticAdd, "static add method");
  
  // define extra type attributes
  refl::TypeAttrDef<TIntObj>()
      .def("test.GetValue", &TIntObj::GetValue)
      .attr("test.size", sizeof(TIntObj));
}
```

**Sources:** [include/tvm/ffi/c_api.h:817-980](), [tests/cpp/testing_object.h:90-110]()

## Error Handling

TVM-FFI uses a thread-local storage (TLS) based error propagation mechanism:

| Function | Location | Purpose |
|----------|----------|---------|
| `TVMFFIErrorSetRaised` | [include/tvm/ffi/c_api.h:549]() | Set error in TLS |
| `TVMFFIErrorMoveFromRaised` | [include/tvm/ffi/c_api.h:543]() | Retrieve and clear TLS error |
| `TVM_FFI_SAFE_CALL_BEGIN/END` | [include/tvm/ffi/function.h:72-89]() | Safe call wrapper macros |
| `TVM_FFI_CHECK_SAFE_CALL` | [include/tvm/ffi/function.h:101-107]() | Check ret code and raise exception |

**Error Flow:**

Title: Cross-Language Error Propagation
```mermaid
sequenceDiagram
    participant CPP as C++ Code
    participant TLS as Thread-Local Storage
    participant CAPI as C API
    participant Caller as Caller
    
    CPP->>CPP: Exception thrown
    CPP->>TLS: TVMFFIErrorSetRaised(error_obj)
    CPP->>CAPI: return -1
    CAPI->>Caller: return -1
    Caller->>TLS: TVMFFIErrorMoveFromRaised()
    TLS->>Caller: error_obj (TLS cleared)
    Caller->>Caller: Handle or propagate error
```

**Sources:** [include/tvm/ffi/c_api.h:543-583](), [include/tvm/ffi/function.h:72-107]()

---

