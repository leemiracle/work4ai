<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 4 Object System · fetched 2026-11-17 -->

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)

</details>



This page documents RustPython's implementation of Python's object model. The object system is the fundamental architecture that enables Python's dynamic typing, inheritance, and rich set of operators. This page explains how Python objects are represented in Rust, how the type system works, and how Python's various protocols (like numeric operations, sequences, and mappings) are implemented.

For information about specific built-in types, see their respective pages: [Numeric Types](#4.2), [Container Types](#4.3), and [String and Bytes Types](#4.4). For details on the underlying mechanics, see [Type System and Protocols](#4.1).

## Core Object Structure

At the heart of RustPython's implementation is the object system, which maps Python's dynamic object model to Rust's statically typed system. Every Python object is essentially a heap-allocated `PyObject` containing a type reference, optional extension data (like a dictionary), and a type-specific payload.

### Code Entity Space: Object Representation
The following diagram bridges the high-level Python concept of an "object" to the specific Rust structs and traits used in the `rustpython-vm` crate.

```mermaid
classDiagram
    class PyObject {
        <<struct>>
        +vtable: &'static PyObjVTable
        +typ: PyAtomicRef~PyType~
        +ext: Option~Box~PyObjExt~~
    }
    
    class PyObjVTable {
        <<struct>>
        +typeid: TypeId
        +dealloc: unsafe fn(*mut PyObject)
        +trace: Option~fn~
        +clear: Option~fn~
    }

    class PyPayload {
        <<trait>>
        +class(ctx: &Context) PyType
    }

    class PyInner_T_ {
        <<struct>>
        +ref_count: RefCount
        +vtable: &'static PyObjVTable
        +typ: PyAtomicRef~PyType~
        +payload: T
    }

    PyObject *-- PyObjVTable : uses for dispatch
    PyInner_T_ --|> PyObject : layout compatible
    PyInner_T_ ..> PyPayload : T implements
```

Sources: [crates/vm/src/object/core.rs:48-80](), [crates/vm/src/object/traverse_object.rs:14-47](), [crates/vm/src/builtins/object.rs:24-29]()

### Type System and MRO
The `PyType` struct represents Python classes. It stores the Method Resolution Order (MRO), base classes, and a collection of "slots" (function pointers) that define how the type behaves for various operations.

```mermaid
flowchart LR
    subgraph "Type Lookup"
        PyType["PyType Struct"] --> MRO["mro: PyRwLock<Vec<PyTypeRef>>"]
        PyType --> Slots["slots: PyTypeSlots"]
        PyType --> Attributes["attributes: PyRwLock<PyAttributes>"]
    end

    subgraph "Optimization"
        PyType --> Version["tp_version_tag: AtomicU32"]
        Version -.-> MCACHE["TYPE_CACHE (Global)"]
    end
```

RustPython implements a global method cache (`TYPE_CACHE`) to accelerate attribute lookups. It uses a lock-free SeqLock pattern keyed by the type's `tp_version_tag` and the interned attribute name.

Sources: [crates/vm/src/builtins/type.rs:45-56](), [crates/vm/src/builtins/type.rs:64-91](), [crates/vm/src/builtins/type.rs:181-184]()

## Memory Management and GC

RustPython uses a hybrid approach to memory management, combining reference counting with a generational garbage collector to handle circular references.

### Reference Counting and Trashcan
Every `PyObject` tracks its own reference count. To prevent stack overflows during the deallocation of deeply nested structures (like a very long list), RustPython implements a "trashcan" mechanism (`Py_TRASHCAN`) that defers nested deallocations once a depth limit is reached.

Sources: [crates/vm/src/object/core.rs:88-154](), [crates/vm/src/object/core.rs:158-167]()

### Generational Garbage Collection
The `GcState` manages three generations of objects. Objects are tracked via an intrusive doubly-linked list (`GcLink`).

- **Generation 0**: Young objects, collected most frequently.
- **Generation 1 & 2**: Older objects; survivors of collections are promoted to higher generations.
- **Permanent Generation**: Reserved for "frozen" objects that are never collected.

Sources: [crates/vm/src/gc_state.rs:139-162](), [crates/vm/src/gc_state.rs:180-200]()

## Object Protocols

Python's rich behavior is implemented via "slots" in the `PyTypeSlots` structure. These slots map to Rust traits that define how objects interact with various operators and built-in functions.

| Protocol | Rust Slot Structure | Purpose |
| :--- | :--- | :--- |
| **Number** | `PyNumberSlots` | Arithmetic (`+`, `-`), bitwise ops, and conversions. |
| **Sequence** | `PySequenceSlots` | Indexing, slicing, and length for ordered collections. |
| **Mapping** | `PyMappingSlots` | Key-based lookup and length for dictionaries. |
| **Buffer** | `as_buffer` | Raw memory access (used by `bytes`, `memoryview`). |

For details on how these are used, see [Type System and Protocols](#4.1).

Sources: [crates/vm/src/types/slot.rs:126-191](), [crates/vm/src/types/slot_defs.rs:71-168]()

## Core Data Types Overview

The object system provides the foundation for all Python types. Below is a high-level summary of the core types, which are explored in detail in their respective child pages.

### Numeric Types
Includes `int`, `float`, and `complex`. Integers use the `malachite-bigint` crate for arbitrary precision, while floats use standard IEEE 754 `f64`.
For details, see [Numeric Types](#4.2).

### Container Types
Includes `list`, `tuple`, `dict`, and `set`. These types implement the Sequence and Mapping protocols and are optimized for common Python usage patterns.
For details, see [Container Types](#4.3).

### String and Bytes Types
Includes `str` (Unicode), `bytes`, and `bytearray`. String handling uses `ICU4X` for Unicode-compliant operations and the buffer protocol for efficient byte access.
For details, see [String and Bytes Types](#4.4).

## Attribute and Method Dispatch

Attribute access (`obj.attr`) and method calls are resolved through the type's `getattro` and `setattro` slots.

```mermaid
flowchart TD
    A["getattr(obj, 'name')"] --> B{"Is 'name' in MRO?"}
    B -- "Yes (Data Descriptor)" --> C["Call __get__"]
    B -- "No / Not Data Descriptor" --> D{"Is 'name' in obj.__dict__?"}
    D -- "Yes" --> E["Return from dict"]
    D -- "No" --> F{"Is 'name' in MRO?"}
    F -- "Yes (Non-Data Descriptor)" --> G["Call __get__"]
    F -- "Yes (Regular Value)" --> H["Return value"]
    F -- "No" --> I["Raise AttributeError"]
```

RustPython uses `PyMethodDescriptor` and `PyMemberDef` to represent C-style methods and members attached to built-in types.

Sources: [crates/vm/src/builtins/descriptor.rs:34-42](), [crates/vm/src/builtins/descriptor.rs:193-199](), [crates/vm/src/builtins/object.rs:127-159]()

---

