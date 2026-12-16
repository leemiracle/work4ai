<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 5 API Architecture and Language Bindings · fetched 2026-11-19 -->

# API Architecture and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/c++/example.cpp](examples/c++/example.cpp)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/api/api_ast.cpp](src/api/api_ast.cpp)
- [src/api/api_context.cpp](src/api/api_context.cpp)
- [src/api/api_context.h](src/api/api_context.h)
- [src/api/api_seq.cpp](src/api/api_seq.cpp)
- [src/api/api_solver.cpp](src/api/api_solver.cpp)
- [src/api/api_util.h](src/api/api_util.h)
- [src/api/c++/z3++.h](src/api/c++/z3++.h)
- [src/api/dotnet/Context.cs](src/api/dotnet/Context.cs)
- [src/api/java/Context.java](src/api/java/Context.java)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/z3/z3.py](src/api/python/z3/z3.py)
- [src/api/z3_api.h](src/api/z3_api.h)

</details>



**Purpose**: This document describes Z3's multi-language API architecture, including the stable C API foundation, language-specific bindings (Python, C++, Java, .NET, OCaml, JavaScript/TypeScript), context management, memory models, and the automated API generation system.

## Overview of API Architecture

Z3 employs a layered API architecture with the C API (`z3_api.h`) serving as the stable, version-controlled foundation. All language bindings either wrap the C API directly or provide higher-level abstractions over it. This design ensures API stability while allowing each language binding to provide idiomatic interfaces.

### System Mapping: API to Code Entities

The following diagram bridges the high-level language bindings to the specific C++ implementation files that handle their logic.

```mermaid
graph TB
    subgraph "User Applications"
        UserPython["Python Application"]
        UserCPP["C++ Application"]
        UserJS["JS/TS Application"]
        UserJava["Java Application"]
    end
    
    subgraph "Language Bindings Layer"
        PyAPI["z3.py<br/>High-level wrapper"]
        CPPAPI["z3++.h<br/>RAII + Smart pointers"]
        JSAPI["high-level.ts<br/>TypeScript Wrapper"]
        JavaAPI["Context.java<br/>JNI wrapper"]
    end
    
    subgraph "Core C API Layer (src/api/)"
        CAPI["z3_api.h<br/>Opaque Handles"]
        
        subgraph "API Implementation"
            APIContext["api_context.cpp<br/>api::context"]
            APISolver["api_solver.cpp<br/>Z3_solver_ref"]
            APIAST["api_ast.cpp<br/>AST creation"]
            APIModel["api_model.cpp<br/>Z3_model_ref"]
        end
    end
    
    UserPython --> PyAPI
    UserCPP --> CPPAPI
    UserJS --> JSAPI
    UserJava --> JavaAPI
    
    PyAPI --> CAPI
    CPPAPI --> CAPI
    JSAPI --> CAPI
    JavaAPI --> CAPI
    
    CAPI --> APIContext
    CAPI --> APISolver
    CAPI --> APIAST
    CAPI --> APIModel
```

**Sources**: [src/api/z3_api.h:1-74](), [src/api/c++/z3++.h:1-30](), [src/api/python/z3/z3.py:46-50](), [src/api/api_solver.cpp:27-34]()

## The C API Layer

The C API defined in `z3_api.h` provides the stable foundation for all Z3 interactions. It uses opaque pointer types and a procedural interface to ensure ABI stability across versions.

### Core Opaque Types

The C API defines several opaque pointer types that represent Z3 objects via the `DEFINE_TYPE` macro [src/api/z3_api.h:7-35]().

| Type | Description | Internal Representation |
|------|-------------|------------------------|
| `Z3_context` | Global context managing all Z3 objects | `api::context*` |
| `Z3_solver` | Incremental solver instance | `Z3_solver_ref*` |
| `Z3_ast` | Abstract syntax tree node (term/formula/type) | `ast*` |
| `Z3_sort` | Type/sort | `sort*` |
| `Z3_func_decl` | Function declaration | `func_decl*` |
| `Z3_model` | Satisfying assignment | `Z3_model_ref*` |
| `Z3_params` | Parameter configuration | `Z3_params_ref*` |

**Sources**: [src/api/z3_api.h:7-36](), [src/api/api_solver.cpp:145-159](), [src/api/api_ast.cpp:113-126]()

### Context Management

The `api::context` class (implemented in `api_context.cpp`) manages the lifecycle of all Z3 objects. It provides an `ast_manager` for expression hash-consing, theory plugins (arithmetic, bit-vectors, etc.), and error handling [src/api/api_context.cpp:125-157](). For details on the C API design, see [API Design and C API](#5.1).

**Sources**: [src/api/api_context.h:62-100](), [src/api/api_ast.cpp:18-26](), [src/api/api_context.cpp:35-69]()

## Language Bindings

### Python API

The Python API (`z3.py`) provides a high-level interface using `ctypes` to call the C API. It offers operator overloading and automatic type coercion.

*   **Context**: Manages the underlying `Z3_context` [src/api/python/z3/z3.py:190-221]().
*   **Solver**: Wraps `Z3_solver` for assertion and checking [src/api/python/z3/z3.py:23-28]().
*   **Reference Counting**: Python objects like `Context` handle `Z3_del_context` in their `__del__` method [src/api/python/z3/z3.py:222-227]().

For details, see [Python API](#5.2).

### C++ and Other Language Bindings

Z3 supports a wide range of languages, each using different wrapping strategies:

*   **C++**: Header-only RAII wrapper in `z3++.h` providing smart pointers and operator overloading [src/api/c++/z3++.h:4-13]().
*   **Java**: JNI-based wrapper with classes like `Context` [src/api/java/Context.java:36-82]() and `Solver`.
*   ** .NET**: P/Invoke wrapper in `Microsoft.Z3` namespace [src/api/dotnet/Context.cs:33-83]().
*   **OCaml**: FFI-based interface in `z3.ml` with a high-level module structure [src/api/ml/z3.ml:1-13]().

For details, see [C++ and Other Language Bindings](#5.3).

## API Generation and Build System

Z3 uses an automated system to maintain consistency across its many APIs.

### Automated Binding Generation

The script `update_api.py` parses C API headers to auto-generate parts of the Python, Java, .NET, and OCaml bindings. It defines type mappings for primitive types like `INT`, `STRING`, and `BOOL` [scripts/update_api.py:46-64]().

```mermaid
graph LR
    subgraph "Build Process (scripts/)"
        MK["mk_util.py<br/>Build orchestration"]
        UA["update_api.py<br/>API Parser"]
    end
    
    subgraph "Input"
        H["z3_api.h<br/>Source of Truth"]
    end
    
    subgraph "Generated Outputs"
        PY["z3core.py"]
        JV["Native.java"]
        CS["Native.cs"]
        ML["z3native.ml"]
    end
    
    H --> UA
    UA --> PY
    UA --> JV
    UA --> CS
    UA --> ML
    MK --> UA
```

**Sources**: [scripts/update_api.py:10-17](), [scripts/update_api.py:75-95](), [scripts/mk_util.py:57-66]()

### Build System Components

The build system (driven by `mk_util.py`) organizes the API into specific components:
*   `api`: The core C API implementation [scripts/mk_util.py:60]().
*   `api_dll`: The shared library/DLL wrapper [scripts/mk_util.py:57]().
*   `python`, `cpp`, `java`, `dotnet`, `ml`: Language-specific binding components [scripts/mk_util.py:61-66]().

**Sources**: [scripts/mk_util.py:57-66](), [scripts/mk_util.py:91-98]()

## Memory and Object Management

Z3 uses a reference-counting scheme to manage memory for ASTs and other objects.
*   **Context Ownership**: The `api::context` manages a set of `allocated_objects` and `free_object_ids` to track object lifecycles [src/api/api_context.cpp:43-69]().
*   **Manual vs Auto RC**: The C API requires explicit `Z3_inc_ref` calls, while high-level wrappers like Java [src/api/java/Context.java:42]() and OCaml [src/api/ml/z3.ml:45]() use `Z3_mk_context_rc` to enable automatic reference counting.
*   **Concurrent GC**: The API supports `Z3_enable_concurrent_dec_ref` to safely decrement references from garbage collection threads [src/api/ml/z3.ml:49](), [src/api/dotnet/Context.cs:45]().

**Sources**: [src/api/api_context.cpp:35-108](), [src/api/c++/z3++.h:191-235](), [src/api/java/Context.java:42-45](), [src/api/ml/z3.ml:41-51]()

---

