<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Value System · fetched 2026-11-25 -->

# Value System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/builtins/next.rs](crates/monty/src/builtins/next.rs)
- [crates/monty/src/bytecode/vm/call.rs](crates/monty/src/bytecode/vm/call.rs)
- [crates/monty/src/bytecode/vm/context_manager.rs](crates/monty/src/bytecode/vm/context_manager.rs)
- [crates/monty/src/bytecode/vm/mod.rs](crates/monty/src/bytecode/vm/mod.rs)
- [crates/monty/src/dump_format.rs](crates/monty/src/dump_format.rs)
- [crates/monty/src/exception_private.rs](crates/monty/src/exception_private.rs)
- [crates/monty/src/heap_data.rs](crates/monty/src/heap_data.rs)
- [crates/monty/src/intern.rs](crates/monty/src/intern.rs)
- [crates/monty/src/modules/math.rs](crates/monty/src/modules/math.rs)
- [crates/monty/src/object_bridge.rs](crates/monty/src/object_bridge.rs)
- [crates/monty/src/py_value.rs](crates/monty/src/py_value.rs)
- [crates/monty/src/types/long_int.rs](crates/monty/src/types/long_int.rs)
- [crates/monty/src/types/mod.rs](crates/monty/src/types/mod.rs)
- [crates/monty/src/types/py_trait.rs](crates/monty/src/types/py_trait.rs)
- [crates/monty/src/types/type.rs](crates/monty/src/types/type.rs)
- [crates/monty/src/value.rs](crates/monty/src/value.rs)
- [crates/monty/test_cases/math__module.py](crates/monty/test_cases/math__module.py)
- [crates/monty/tests/math_module.rs](crates/monty/tests/math_module.rs)

</details>



## Purpose and Scope

This page details Monty’s **value representation system**, the mechanism for representing Python objects during runtime within the interpreter. It focuses on the internal design choices distinguishing immediate values (stored inline) from heap-referenced objects, the use of IDs for referencing heap data, interning of strings/bytes/long ints, and the conversion mechanisms between internal and external value representations.

The discussion centers on the internal `Value` enum, public-facing `MontyObject` enum, and the connections with the `Heap` arena. The page covers implementation, key data structures and conversion functions, as well as the flow of values through these representations.

For related topics, see:
- [Memory Management (3.3.3)](3.3.3) for heap allocation, reference counting, and garbage collection.
- [Namespaces and Scoping (3.3.4)](3.3.4) for variable resolution involving values.
- [Built-in Types (3.4.1)](3.4.1) for detailed heap data type implementations.

---

## Internal Runtime Representation: `Value` Enum

The `Value` enum, defined in [crates/monty/src/value.rs:51-112](), is Monty’s core container for Python objects during execution. It employs a **hybrid strategy**:

- **Immediate values:** Stored directly inside the enum for efficiency; no heap allocation or reference counting is needed.
- **Heap references:** Complex or large values are stored indirectly on the heap and referred to via a unique `HeapId` [crates/monty/src/value.rs:103]().

### Immediate Values

These variants represent frequently used simple types inline, avoiding heap overhead [crates/monty/src/value.rs:53-99]():

| Variant | Description | Examples |
| :--- | :--- | :--- |
| `Undefined` | Marker for uninitialized values | (internal only) |
| `Ellipsis` | Python singleton `...` | `...` |
| `NotImplemented` | Python `NotImplemented` singleton | `NotImplemented` |
| `None` | Python `None` singleton | `None` |
| `Bool(bool)` | Boolean values | `True` / `False` |
| `Int(i64)` | 64-bit signed integer | `42`, `-1` |
| `Float(f64)` | 64-bit floating point | `3.14` |
| `InternString(StringId)` | Interned string literal (immutable) | `"hello"` |
| `InlineString(InlineStr)` | Short UTF-8 string stored directly in the value slot | `"abc"` |
| `InternBytes(BytesId)` | Interned byte string literal | `b"data"` |
| `InternLongInt(LongIntId)` | Interned arbitrary precision integer | `12345678901234567890` |
| `Builtin(Builtins)` | Built-in functions or exception types | `len`, `ValueError` |
| `ModuleFunction(ModuleFunctions)` | Functions from imported modules | `asyncio.gather` |
| `DefFunction(FunctionId)` | User-defined functions without closures | `def f(): ...` |
| `Marker(Marker)` | Special singleton values within sandbox | e.g. `sys.stdout` |
| `Property(Property)` | Managed property descriptors | `@property` |

### Heap-Allocated Variant

| Variant | Description |
| :--- | :--- |
| `Ref(HeapId)` | Reference to heap-allocated data stored as `HeapData` |

The heap arena stores container types (e.g., `List`, `Dict`), large objects (e.g., `Str`, `LongInt`), closures, coroutines, and many others [crates/monty/src/heap_data.rs:38-144](). Interned values use stable IDs referring to immutable shared instances.

### Data Flow and Lifetime

- Immediate values carry all data inline.
- `Ref(HeapId)` points to data inside the VM’s heap arena, uniquely identified by `HeapId` [crates/monty/src/heap.rs:35-49]().
- Access to heap data is performed through the `Heap` instance, which exposes safe borrowing via `HeapReader` [crates/monty/src/heap.rs:95-124]().
- Reference counting and garbage collection manage the lifetime of heap entries.
- Interned values avoid duplication and enable fast equality by ID.

### Diagram: `Value` Enum Design and Storage

```mermaid
graph TB
    ValueEnum["Value enum (crates/monty/src/value.rs)"]
    
    subgraph Immediate["Immediate Values (Inline)"]
        Undefined["Undefined"]
        Ellipsis["Ellipsis"]
        NotImpl["NotImplemented"]
        NoneVal["None"]
        BoolVal["Bool(bool)"]
        IntVal["Int(i64)"]
        FloatVal["Float(f64)"]
        InternStr["InternString(StringId)"]
        InlineStr["InlineString(InlineStr)"]
        InternBytes["InternBytes(BytesId)"]
        InternLong["InternLongInt(LongIntId)"]
        BuiltinVal["Builtin(Builtins)"]
        ModuleFn["ModuleFunction(ModuleFunctions)"]
        DefFn["DefFunction(FunctionId)"]
        MarkerVal["Marker(Marker)"]
        PropertyVal["Property(Property)"]
    end

    subgraph HeapArena["Heap Arena (crates/monty/src/heap.rs)"]
        HeapData["HeapData variants: Str, Bytes, List, Dict, Tuple, Set, Closure, Coroutine, ..."]
        HeapIdVal["HeapId (unique identifier)"]
    end
    
    ValueEnum --> Immediate
    ValueEnum --> Ref["Ref(HeapId)"]
    Ref --> HeapIdVal
    HeapIdVal --> HeapData
```

Sources: [crates/monty/src/value.rs:51-112](), [crates/monty/src/heap.rs:35-49](), [crates/monty/src/heap_data.rs:38-144]()

---

## String, Bytes, and Long Integer Interning

To minimize memory overhead and speed up lookups and comparisons, Monty implements comprehensive interning for strings, bytes, and long integers via the `Interns` subsystem defined in [crates/monty/src/intern.rs:1-50]().

- **String Interning (`StringId`):** Single character strings (ASCII 0–127), the empty string (`StringId::EMPTY`), and executor-local interned strings are stored in a centralized table and referenced by a compact `StringId` [crates/monty/src/intern.rs:10-15, 50-88]().
- **Bytes Interning (`BytesId`):** Byte literals are interned similarly, returning a `BytesId` index.
- **Long Integer Interning (`LongIntId`):** Integer literals exceeding the 64-bit signed integer range (`i64`) are stored as `BigInt` inside the interner table and referenced via `LongIntId`, avoiding duplicate heap allocations for static big-int constants [crates/monty/src/value.rs:78-81]().

Sources: [crates/monty/src/intern.rs:1-88](), [crates/monty/src/value.rs:67-81]()

---

## Reference Counting and Safety

- `Value` does **not implement Rust’s `Clone`** directly to avoid accidental shallow copying [crates/monty/src/value.rs:46-47]().
- Instead, specialized methods handle cloning and dropping with proper reference count adjustments:
    - `clone_with_heap(&self, &mut Heap)` increments refcount for heap references.
    - `drop_with_heap(self, &mut Heap)` decrements refcount and frees heap space if refcount reaches zero.
- When enabled, the `memory-model-checks` feature adds a `Dereferenced` sentinel and runtime panics if a `Ref` is dropped without calling `drop_with` [crates/monty/src/value.rs:105-111]().
- Immediate values do not require reference counts.

Sources: [crates/monty/src/value.rs:41-112]()

---

## Public API Representation: `MontyObject`

The `MontyObject` enum is the representation exposed at language binding boundaries (Python, JavaScript, CLI). Unlike `Value`, it owns all its data and can be freely cloned, serialized, passed between threads or processes, and stored without heap lifetime constraints.

### Key Characteristics

- Fully owned data: `String`, `Vec`, `BigInt`, etc.
- Supports serialization/deserialization.
- Handles runtime cycles safely by emitting a cycle sentinel instead of infinitely recursing.
- Used by bindings to exchange data with the interpreter and for snapshots.

### Variant Overview

| Variant | Description |
| :--- | :--- |
| `None` | Python’s `None` |
| `Bool(bool)` | Boolean value |
| `Int(i64)` | 64-bit signed int |
| `BigInt(BigInt)` | Arbitrary precision integer (`num_bigint::BigInt`) |
| `Float(f64)` | Floating-point number |
| `String(String)` | Owned UTF-8 string |
| `Bytes(Vec<u8>)` | Owned byte array |
| `List(Vec<MontyObject>)` | Mutable list |
| `Tuple(Vec<MontyObject>)` | Immutable tuple |
| `Dict(DictPairs)` | Ordered dictionary of key-value pairs |
| `Set(Vec<MontyObject>)` | Mutable set |
| `FrozenSet(Vec<MontyObject>)` | Immutable set |
| `Exception{exc_type, arg}` | Exception object with type and message |
| `Date(MontyDate)` | `datetime.date` |
| `DateTime(MontyDateTime)` | `datetime.datetime` |
| `TimeDelta(MontyTimeDelta)` | `datetime.timedelta` |
| `TimeZone(MontyTimeZone)` | `datetime.timezone` |
| `Repr(String)` | Fallback string representation (output only) |
| `Cycle(HeapId, String)` | Cycle sentinel to break recursive conversion (output only) |

This model ensures Rust or JavaScript code can seamlessly interact with Monty values by owning all resources, permitting cloning, passing, and serialization without borrowing restrictions.

---

## Conversions Between `Value` and `MontyObject`

### `MontyObject::to_value()`

- Converts an owned external public representation into an internal `Value` suitable for execution, implemented in [crates/monty/src/object_bridge.rs:48-60]().
- May involve allocating new heap data.
- Requires access to the VM’s `Heap` and `Interns` tables for string interning and heap allocation.
- Handles nested structures recursively, ensuring references are properly allocated in the heap arena.

### `MontyObject::from_value()`

- Converts internal runtime `Value` back to a public representation.
- Detects and avoids infinite recursion by tracking visited `HeapId`s.
- On detecting a cycle, it produces a `MontyObject::Cycle` sentinel indicating a reference cycle.
- Uses `HeapReader` to safely access heap data during conversion [crates/monty/src/heap.rs:150-152]().

### Data Flow Chart: Conversion Boundary

```mermaid
flowchart TD
    HostLang["Host Language (Rust/Python/JS)"]
    MontyObj["MontyObject (owned, public)"]
    ToValue["to_value()"]
    ValueVar["Value (internal)"]
    HeapArena["Heap Arena (crates/monty/src/heap.rs)"]
    FromValue["from_value()"]

    HostLang --> MontyObj
    MontyObj -->|to_value| ValueVar
    ValueVar --> HeapArena
    HeapArena -->|Reference| ValueVar
    ValueVar -->|from_value| MontyObj
```

Sources: [crates/monty/src/heap.rs:150-152](), [crates/monty/src/object_bridge.rs:48-60](), [crates/monty/src/value.rs:51-112]()

---

## ID Tagging and HeapId

- Each heap-allocated object is assigned a `HeapId(usize)`, a unique opaque identifier for indexing the heap arena [crates/monty/src/heap.rs:35-49]().
- `HeapId` encapsulates a raw numeric index pointer into the arena.
- These IDs are used within the `Value::Ref(HeapId)` variant [crates/monty/src/value.rs:103]().
- Interning tables and the heap use stable IDs to deduplicate data and allow fast comparisons.
- The heap arena uses stable pointers internally for safe borrowing [crates/monty/src/heap.rs:135-143]().

Sources: [crates/monty/src/heap.rs:35-49, 135-143](), [crates/monty/src/value.rs:103]()

---

## Immediate vs Heap-Allocated: Design Tradeoffs

| Aspect | Immediate Values | Heap-Allocated Values |
| :--- | :--- | :--- |
| Storage | Inline in `Value` enum, 16 bytes | Stored in heap arena; referenced by `HeapId` |
| Memory overhead | Minimal; no allocation needed | Overhead for heap allocation and ref counting |
| Performance | Fast access, no indirection | Indirection required; managed by `HeapReader` |
| Mutability | Immutable | Mutable or large immutable data |
| Examples | `None`, `bool`, `i64`, `f64`, interned literals | `List`, `Dict`, `Str`, `LongInt`, closures |
| Equality | Simple direct comparison | Defer to heap data equality methods |

The hybrid approach improves runtime speed for common cases while keeping flexibility for complex or large objects.

Sources: [crates/monty/src/value.rs:51-112](), [crates/monty/src/heap_data.rs:38-144]()

---

## Bridging Natural Language Concepts to Code Entities

### Diagram 1: Value Representation System Class Map

```mermaid
classDiagram
    class VM {
        +execute()
        +heap: Heap
        +interns: Interns
    }
    class Heap {
        +allocate(HeapData) HeapId
        +deallocate(HeapId)
        +read(HeapId) HeapReadOutput
    }
    class Value {
        <<enum>>
        -ImmediateVariants
        -Ref(HeapId)
        +clone_with_heap()
        +drop_with_heap()
    }
    class HeapId {
        -usize index
    }
    class HeapData {
        <<enum>>
        -Str
        -List
        -Dict
        -LongInt
        -Closure
        -Coroutine
        ...
    }
    class MontyObject {
        <<enum>>
        -owned data variants
        +to_value()
        +from_value()
    }
    class Interns {
        +get_string(StringId)
        +get_bytes(BytesId)
        +get_long_int(LongIntId)
    }

    VM --> Heap : manages
    VM --> Interns : manages
    Value o-- HeapId : references
    HeapId --> HeapData : indexes
    MontyObject <..> Value : conversion
    Value --o> HeapData : indirect via HeapId
    Value --o> Interns : interned literals
```

Sources: [crates/monty/src/bytecode/vm/mod.rs:36-72](), [crates/monty/src/heap.rs:35-49](), [crates/monty/src/heap_data.rs:38-144](), [crates/monty/src/intern.rs:45-88](), [crates/monty/src/object_bridge.rs:48-60](), [crates/monty/src/value.rs:51-112]()

### Diagram 2: Runtime Data Flow for Value Conversion and Heap Interaction

```mermaid
flowchart LR
    subgraph "User Code / Host"
        HostTypes["MontyObject (owned)"]
    end
    subgraph "Monty VM Internal"
        ValueEnum["Value"]
        HeapArena["Heap (HeapData)"]
        InternTbl["Interns Table"]
    end

    HostTypes -- "to_value()" --> ValueEnum
    ValueEnum -- "Ref(HeapId)" --> HeapArena
    ValueEnum -- "InternString/Bytes/LongInt IDs" --> InternTbl
    HeapArena -- "contains" --> HeapData["HeapData Types"]
    ValueEnum -- "from_value()" --> HostTypes
```

Sources: [crates/monty/src/heap.rs:35-49](), [crates/monty/src/intern.rs:45-88](), [crates/monty/src/object_bridge.rs:48-60](), [crates/monty/src/value.rs:51-112]()

---

## Summary Table of Key Code Entities

| Entity | Description | File/Lines |
| :--- | :--- | :--- |
| `Value` | Core internal runtime enum (immediate + ref) | [crates/monty/src/value.rs:51-112]() |
| `HeapData` | All heap-allocated Python objects | [crates/monty/src/heap_data.rs:38-144]() |
| `Heap` | Heap arena managing allocation, IDs, and lifecycle | [crates/monty/src/heap.rs:16-49]() |
| `HeapId` | Stable ID for heap objects | [crates/monty/src/heap.rs:35-49]() |
| `Interns` | Subsystem for interning strings, bytes, and big ints | [crates/monty/src/intern.rs:1-88]() |
| `MontyObjectExt` | Extension trait providing `export` and `to_value` boundary conversions | [crates/monty/src/object_bridge.rs:42-78]() |

Sources: [crates/monty/src/value.rs:51-112](), [crates/monty/src/heap.rs:16-49](), [crates/monty/src/heap_data.rs:38-144](), [crates/monty/src/intern.rs:1-88](), [crates/monty/src/object_bridge.rs:42-78]()

---

