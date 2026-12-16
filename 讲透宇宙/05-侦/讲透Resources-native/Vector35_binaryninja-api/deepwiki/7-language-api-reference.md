<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 7 Language API Reference · fetched 2026-11-16 -->

# Language API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.cpp](architecture.cpp)
- [basicblock.cpp](basicblock.cpp)
- [binaryninjaapi.h](binaryninjaapi.h)
- [binaryninjacore.h](binaryninjacore.h)
- [binaryview.cpp](binaryview.cpp)
- [function.cpp](function.cpp)
- [platform.cpp](platform.cpp)
- [python/__init__.py](python/__init__.py)
- [python/architecture.py](python/architecture.py)
- [python/basicblock.py](python/basicblock.py)
- [python/binaryview.py](python/binaryview.py)
- [python/function.py](python/function.py)
- [python/platform.py](python/platform.py)
- [python/types.py](python/types.py)
- [rust/src/architecture.rs](rust/src/architecture.rs)
- [rust/src/binary_view.rs](rust/src/binary_view.rs)
- [rust/src/debuginfo.rs](rust/src/debuginfo.rs)
- [rust/src/function.rs](rust/src/function.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/metadata.rs](rust/src/metadata.rs)
- [rust/src/platform.rs](rust/src/platform.rs)
- [rust/src/rc.rs](rust/src/rc.rs)
- [rust/src/section.rs](rust/src/section.rs)
- [rust/src/segment.rs](rust/src/segment.rs)
- [rust/src/string.rs](rust/src/string.rs)
- [rust/src/symbol.rs](rust/src/symbol.rs)
- [rust/src/types.rs](rust/src/types.rs)
- [type.cpp](type.cpp)

</details>



This document provides a detailed reference for Binary Ninja's multi-language API architecture and the specific patterns used in Python, Rust, and C++ bindings. It serves as a guide for developers working with Binary Ninja's API in any of these languages, explaining common concepts, language-specific idioms, and how the different layers interact with the core engine.

For information about creating plugins and extending Binary Ninja, see [Plugin and Extension System](#6). For details about specific analysis components, see [Core Analysis Engine](#2) and [Intermediate Language System](#3).

## Multi-Language Architecture

Binary Ninja provides three language bindings that all interface with the same C++ core engine through a stable C FFI boundary. This architecture enables consistent functionality across languages while allowing each to provide idiomatic APIs.

### Language Binding Layers

```mermaid
graph TB
    subgraph "Python Layer"
        PyModule["binaryninja module"]
        PyBV["binaryview.py: BinaryView"]
        PyFunc["function.py: Function"]
        PyTypes["types.py: Type, Structure, etc"]
        PyLLIL["lowlevelil.py: LowLevelILFunction"]
        PyMLIL["mediumlevelil.py: MediumLevelILFunction"]
        PyHLIL["highlevelil.py: HighLevelILFunction"]
    end
    
    subgraph "Rust Layer"
        RustCrate["binaryninja crate"]
        RustBV["binary_view.rs: BinaryView"]
        RustFunc["function.rs: Function"]
        RustTypes["types.rs: Type, Structure, etc"]
        RustSys["binaryninjacore-sys"]
    end
    
    subgraph "C++ Layer"
        CppAPI["BinaryNinja namespace"]
        CppBV["binaryview.cpp: BinaryView class"]
        CppFunc["function.cpp: Function class"]
        CppTypes["type.cpp: Type, Structure, etc"]
        CppRef["binaryninjaapi.h: Ref<T> template"]
    end
    
    subgraph "C FFI Boundary"
        CoreHeader["binaryninjacore.h"]
        BNBinaryView["BNBinaryView*"]
        BNFunction["BNFunction*"]
        BNType["BNType*"]
        Callbacks["Callback structs"]
    end
    
    subgraph "Core Engine"
        CoreLib["binaryninjacore.so/dll"]
        CoreImpl["C++ Implementation"]
    end
    
    PyModule --> PyBV
    PyModule --> PyFunc
    PyModule --> PyTypes
    PyFunc --> PyLLIL
    PyFunc --> PyMLIL
    PyFunc --> PyHLIL
    
    RustCrate --> RustBV
    RustCrate --> RustFunc
    RustCrate --> RustTypes
    RustSys --> RustCrate
    
    CppAPI --> CppBV
    CppAPI --> CppFunc
    CppAPI --> CppTypes
    CppRef -.manages lifetime.-> CppBV
    CppRef -.manages lifetime.-> CppFunc
    
    PyBV -.ctypes.-> CoreHeader
    PyFunc -.ctypes.-> CoreHeader
    PyTypes -.ctypes.-> CoreHeader
    
    RustSys -.bindgen.-> CoreHeader
    RustBV --> RustSys
    
    CppBV --> CoreHeader
    CppFunc --> CoreHeader
    CppTypes --> CoreHeader
    
    CoreHeader --> BNBinaryView
    CoreHeader --> BNFunction
    CoreHeader --> BNType
    CoreHeader --> Callbacks
    
    BNBinaryView --> CoreLib
    BNFunction --> CoreLib
    BNType --> CoreLib
    Callbacks --> CoreLib
    
    CoreLib --> CoreImpl
```

**Sources:** [binaryninjaapi.h:1-100](), [binaryninjacore.h:1-100](), [python/__init__.py:1-100](), [rust/src/lib.rs:1-100]()

## Common Concepts

### Reference Counting

All three language bindings use reference counting to manage object lifetimes. The core engine maintains counts for objects exposed through the FFI boundary.

- **C++**: Implements reference counting via `Ref<T>` [binaryninjaapi.h:243-260]() and `CoreRefCountObject` [binaryninjaapi.h:133-150]().
- **Python**: Wraps handles and calls `BNFree...` functions (e.g., `BNFreeBinaryView`) during garbage collection [python/binaryview.py:1000-1050]().
- **Rust**: Uses the `Ref<T>` wrapper and `RefCountable` trait to interface with `BNNew...Reference` and `BNFree...` functions [rust/src/rc.rs:1-100]().

**Sources:** [binaryninjaapi.h:107-196](), [binaryninjacore.h:37-48](), [python/binaryview.py:1000-1050]()

### Opaque Handle Pattern

The C FFI boundary uses opaque pointers (handles) to hide implementation details. For example, `BNBinaryView` [binaryninjacore.h:237-355]() and `BNFunction` are used across all bindings to refer to core analysis objects.

### Callback Mechanisms

Bidirectional communication is handled via callback structures. For instance, `BNBinaryDataNotification` [binaryview.cpp:41-480]() allows the core to notify language wrappers of data changes or analysis events.

**Sources:** [binaryninjacore.h:365-500](), [binaryview.cpp:41-100]()

## Python API

The Python API uses `ctypes` to interface with `_binaryninjacore`. It provides a high-level, "Pythonic" interface to the analysis engine. For details, see [Python API](#7.1).

### Module Structure
The `binaryninja` package exports major analysis classes:
- `BinaryView`: Data access and view management [python/binaryview.py:667-800]().
- `Function`: Function-level analysis and IL access [python/function.py:186-250]().
- `Type`: The type system representation [python/types.py:1-100]().

### Handle Lifecycle Management
Python wrappers store core handles (e.g., `self.handle`) and decrement reference counts in `__del__` methods [python/function.py:108-110]().

**Sources:** [python/__init__.py:29-86](), [python/binaryview.py:667-800](), [python/function.py:186-250]()

## Rust API

The Rust API provides safe abstractions using the `binaryninja` crate and low-level bindings in `binaryninjacore-sys`. For details, see [Rust API](#7.2).

### RefCountable Trait
Rust objects implement `RefCountable` to manage `BN*` handles. This ensures that `Ref<T>` correctly increments and decrements core reference counts [rust/src/rc.rs:1-100]().

### Safety and Types
The Rust API maps core types like `BNType` to safe `Type` structs [rust/src/types.rs:83-100](). It uses `Conf<T>` to represent `BNConfidence` [rust/src/types.rs:45]().

**Sources:** [rust/src/lib.rs:1-100](), [rust/src/rc.rs:1-100](), [rust/src/types.rs:1-100]()

## C++ API

The C++ API is a thin, performant wrapper around the C core. For details, see [C++ API](#7.3).

### Ref<T> Smart Pointer
The `Ref<T>` template [binaryninjaapi.h:243-367]() is the primary way to manage lifetimes in C++. It automatically calls `AddRef` and `Release` on objects inheriting from `RefCountObject` [binaryninjaapi.h:110-127]().

### API Classes
- `BinaryView`: Defined in `binaryninjaapi.h` and implemented in `binaryview.cpp`.
- `Function`: Defined in `binaryninjaapi.h` and implemented in `function.cpp`.
- `Type`: Defined in `binaryninjaapi.h` and implemented in `type.cpp`.

**Sources:** [binaryninjaapi.h:243-367](), [binaryview.cpp:1-100](), [function.cpp:1-100](), [type.cpp:1-100]()

## API Correspondence Table

| Operation | Python | Rust | C++ |
|-----------|--------|------|-----|
| Load binary | `binaryninja.load(path)` [python/__init__.py:106]() | `binaryninja::load(path)` [rust/src/lib.rs:116]() | `BinaryView::Load(path)` |
| Get function | `bv.get_function_at(addr)` | `bv.function_at(addr)` | `bv->GetFunctionAt(addr)` |
| Reference counting | `BNFree...` in `__del__` | `RefCountable` / `Drop` | `Ref<T>` template |
| Handle type | `ctypes.POINTER(core.BNBinaryView)` | `*mut BNBinaryView` | `BNBinaryView*` |

## Language Selection Guidelines

- **Python**: Best for scripting, rapid prototyping, and UI plugins.
- **Rust**: Best for high-performance, memory-safe plugins and analysis tools.
- **C++**: Best for core extensions, architecture plugins, and performance-critical tasks.

## Cross-Language Interoperability

All bindings share the same underlying core objects. A `BNBinaryView*` handle created in Python is the same entity when passed to a C++ plugin.

```mermaid
graph LR
    subgraph "Language Entity Space"
        PyObj["Python: Function Object"]
        RustObj["Rust: Function Struct"]
        CppObj["C++: Function Class"]
    end

    subgraph "Code Entity Space"
        CoreHandle["binaryninjacore.h: BNFunction*"]
        CoreImpl["function.cpp: BinaryNinja::Function"]
    end

    PyObj -- "self.handle" --> CoreHandle
    RustObj -- "self.handle" --> CoreHandle
    CppObj -- "m_object" --> CoreHandle
    CoreHandle -- "Internal Pointer" --> CoreImpl
```

**Sources:** [binaryninjaapi.h:186-190](), [python/function.py:111](), [rust/src/function.rs:1-100]()

---

