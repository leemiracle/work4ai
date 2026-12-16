<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 3 Python-C++ Interoperability · fetched 2026-11-18 -->

# Python-C++ Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/c_api.cc](cpp/c_api.cc)
- [include/mlc/core/typing.h](include/mlc/core/typing.h)
- [python/mlc/_cython/__init__.py](python/mlc/_cython/__init__.py)
- [python/mlc/_cython/core.pyx](python/mlc/_cython/core.pyx)

</details>



This document describes the architecture and mechanisms that enable seamless interoperation between Python and C++ code in MLC Python. It explains the core bridging system, type conversion, memory management, and function calling across language boundaries. For details on defining hybrid classes that work in both languages, see [Hybrid Class Definition](#3.1). For information about the foreign function interface, see [Foreign Function Interface](#3.2).

## Overview

MLC Python provides a sophisticated interoperability layer that allows Python code to interact with high-performance C++ implementations efficiently. This enables developers to:

1. Write high-level APIs in Python while leveraging C++ for performance-critical components
2. Define data structures that work identically in both languages
3. Pass complex objects between Python and C++ without data copying
4. Preserve type safety across language boundaries

```mermaid
flowchart TD
    subgraph "Python Layer"
        PY["Python Code"]
        PyTypes["Python Classes"]
    end

    subgraph "Bridge Layer"
        CythonBridge["Cython Bridge"]
        CAPI["C API Functions"]
    end

    subgraph "C++ Layer"
        CPP["C++ Implementation"]
        TypeReg["Type Registry"]
        ObjSystem["Object System"]
    end

    PY -->|"calls"| PyTypes
    PyTypes -->|"uses"| CythonBridge
    CythonBridge -->|"calls"| CAPI
    CAPI -->|"interacts with"| CPP
    CAPI -->|"registers with"| TypeReg
    CPP -->|"uses"| ObjSystem
    TypeReg -->|"defines"| ObjSystem
```

Sources: [python/mlc/_cython/core.pyx:10-15](), [python/mlc/_cython/__init__.py:3-64](), [cpp/c_api.cc:44-64]()

## Bridge Architecture

The interoperability layer consists of three main components:

1. **Python Classes**: Pure Python classes that present a Pythonic interface to users
2. **Cython Bridge**: Translates between Python objects and C++ data structures
3. **C API**: C interface for the C++ implementation that handles type conversion and function calls

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant PyObj as "Python Objects"
    participant Cython as "Cython Bridge"
    participant CAPI as "C API"
    participant CPP as "C++ Objects"
    
    PyCode->>PyObj: Create/call object
    PyObj->>Cython: Convert to C representation
    Cython->>CAPI: Call C API function
    CAPI->>CPP: Convert to C++ objects
    CPP-->>CAPI: Return result
    CAPI-->>Cython: Convert to Python-compatible form
    Cython-->>PyObj: Create Python wrapper
    PyObj-->>PyCode: Return result
```

Sources: [python/mlc/_cython/core.pyx:16-246](), [cpp/c_api.cc:56-245]()

### Key Components of the Bridge

1. **`PyAny` Class**: Base Python class that wraps a C++ object and manages its memory
   ```python
   class PyAny:
       _mlc_any: MLCAny  # Holds the C++ object reference
   ```

2. **`MLCAny` C Structure**: Represents any value in the C layer
   ```c
   typedef struct MLCAny {
       int32_t type_index;  // Type identifier
       int32_t ref_cnt;     // Reference count
       MLCPODValueUnion v;  // Actual value or pointer to object
   }
   ```

3. **Type Conversion Functions**: Convert between Python and C++ representations
   - `_any_c2py_no_inc_ref`: C++ to Python without increasing reference count
   - `_any_c2py_inc_ref`: C++ to Python with reference count increment
   - `_any_py2c`: Python to C++ conversion

Sources: [python/mlc/_cython/core.pyx:312-334](), [python/mlc/_cython/core.pyx:108-115](), [python/mlc/_cython/core.pyx:533-706]()

## Type System and Registration

The interoperability layer maintains a dynamic type system that bridges Python and C++ types. Types are registered at runtime, with information about their fields, methods, and inheritance relationships.

```mermaid
classDiagram
    class MLCTypeInfo {
        +type_index: int32_t
        +type_key: const char*
        +type_depth: int32_t
        +type_ancestors: int32_t*
        +fields: MLCTypeField*
        +methods: MLCTypeMethod*
    }
    
    class MLCTypeField {
        +name: const char*
        +index: int32_t
        +offset: int64_t
        +num_bytes: int32_t
        +frozen: int32_t
        +ty: MLCAny*
    }
    
    class MLCTypeMethod {
        +name: const char*
        +func: MLCFunc*
        +kind: int32_t
    }
    
    class TypeTable {
        +TypeRegister()
        +GetTypeInfo()
        +SetFields()
        +AddMethod()
    }
    
    TypeTable --> MLCTypeInfo : manages
    MLCTypeInfo --> MLCTypeField : contains
    MLCTypeInfo --> MLCTypeMethod : contains
```

Sources: [python/mlc/_cython/core.pyx:189-215](), [cpp/c_api.cc:62-101]()

### Type Registration Process

1. Register a type in the type table with a unique type index and type key
2. Define fields and their types, offsets, and sizes
3. Register methods for the type
4. Associate functions with the type's vtable

```mermaid
flowchart LR
    RegType["Type Registration"]-->RegFields["Field Registration"]
    RegFields-->RegMethods["Method Registration"]
    RegMethods-->VTable["VTable Population"]
    
    subgraph Python
        PyClass["@c_class Decorator"]-->RegType
    end
    
    subgraph "C++"
        CPPClass["MLC_DEF_OBJ_REF"]-->RegType
    end
```

Sources: [python/mlc/_cython/core.pyx:792-817](), [cpp/c_api.cc:62-101](), [include/mlc/core/typing.h:14-258]()

## Memory Management

Memory management across language boundaries is handled through reference counting. Each object maintains a reference count that is incremented when a new reference is created and decremented when a reference is removed.

```mermaid
sequenceDiagram
    participant PyObj as "Python Object"
    participant Bridge as "Cython Bridge"
    participant CObj as "C++ Object"
    
    PyObj->>Bridge: Create object
    Bridge->>CObj: Allocate memory
    CObj-->>Bridge: Return handle
    Bridge-->>PyObj: Return wrapped object
    
    PyObj->>Bridge: Copy object
    Bridge->>CObj: Increment ref count
    CObj-->>Bridge: Confirm
    Bridge-->>PyObj: Return new reference
    
    PyObj->>Bridge: Delete reference
    Bridge->>CObj: Decrement ref count
    alt Ref count == 0
        CObj->>CObj: Free memory
    end
```

Sources: [python/mlc/_cython/core.pyx:156-177](), [cpp/c_api.cc:156-177]()

### Key Memory Management Functions

1. **Reference Count Manipulation**:
   - `MLCAnyIncRef`: Increments the reference count of a C++ object
   - `MLCAnyDecRef`: Decrements the reference count and frees memory if it reaches zero

2. **View-to-Owned Conversion**:
   - `MLCAnyInplaceViewToOwned`: Converts a view (non-owning reference) to an owned object

Sources: [python/mlc/_cython/core.pyx:156-177](), [cpp/c_api.cc:156-177]()

## Function Interoperability

Functions can be defined in either Python or C++ and called from the other language. The function calling mechanism handles argument conversion, error propagation, and return value conversion.

```mermaid
classDiagram
    class MLCFunc {
        +MLCAny _mlc_header
        +MLCFuncCallType call
        +MLCFuncSafeCallType safe_call
    }
    
    class MLCFuncCallType {
        <<function pointer>>
        +void call(const void*, int32_t, const MLCAny*, MLCAny*)
    }
    
    class MLCFuncSafeCallType {
        <<function pointer>>
        +int32_t safe_call(const void*, int32_t, const MLCAny*, MLCAny*)
    }
    
    MLCFunc --> MLCFuncCallType
    MLCFunc --> MLCFuncSafeCallType
```

Sources: [python/mlc/_cython/core.pyx:132-135](), [cpp/c_api.cc:192-205]()

### Function Calling Process

1. Convert Python arguments to C++ objects
2. Call the function through the C API
3. Handle any exceptions that occur during execution
4. Convert the C++ return value back to Python

```mermaid
flowchart TD
    PyFunc["Python Function Call"]-->ConvArgs["Convert Arguments"]
    ConvArgs-->CallCFunc["Call C Function"]
    CallCFunc-->HandleErr["Handle Errors"]
    HandleErr-->ConvRet["Convert Return Value"]
    ConvRet-->PyRet["Python Return"]
```

Sources: [python/mlc/_cython/core.pyx:768-789](), [cpp/c_api.cc:192-205]()

## Type Conversion

Type conversion between Python and C++ is handled by specialized conversion functions for each type. The system supports primitive types (bool, int, float), container types (List, Dict), and complex objects.

### Basic Type Conversion Table

| Python Type | C++ Type | Conversion Functions |
|-------------|----------|---------------------|
| `None` | `nullptr_t` | `_MLCAnyNone()` |
| `bool` | `bool` | `_MLCAnyBool()` |
| `int` | `int64_t` | `_MLCAnyInt()` |
| `float` | `double` | `_MLCAnyFloat()` |
| `str` | `Str` | `_MLCAnyRawStr()` |
| `list` | `UList` | `_any_py2c_list()` |
| `dict` | `UDict` | `_any_py2c_dict()` |
| `PyAny` | `ObjectRef` | Direct reference |

Sources: [python/mlc/_cython/core.pyx:433-501](), [python/mlc/_cython/core.pyx:533-596](), [python/mlc/_cython/core.pyx:665-717]()

### Container Type Conversion

Container types like `List` and `Dict` receive special handling to preserve type information and ensure efficient conversion:

```mermaid
flowchart TD
    PyList["Python list"]-->MLCList["MLCList"]
    PyDict["Python dict"]-->MLCDict["MLCDict"]
    
    MLCList-->UList["UList (Untyped)"]
    MLCDict-->UDict["UDict (Untyped)"]
    
    UList-->TypedList["List<T> (Typed)"]
    UDict-->TypedDict["Dict<K,V> (Typed)"]
```

Sources: [python/mlc/_cython/core.pyx:707-717](), [include/mlc/core/typing.h:190-258]()

## Error Handling

Errors and exceptions are propagated across language boundaries with preserved stack traces and error information.

```mermaid
flowchart LR
    CPPErr["C++ Exception"]-->Translate["Translate to MLCError"]
    Translate-->CErr["C Error Code"]
    CErr-->PyTranslate["Translate to Python Exception"]
    PyTranslate-->PyErr["Python Exception"]
    
    PyErr["Python Exception"]-->PyTranslate2["Capture in C"]
    PyTranslate2-->CErr2["C Error Code"]
    CErr2-->Translate2["Translate to C++ Exception"]
    Translate2-->CPPErr2["C++ Exception"]
```

Sources: [python/mlc/_cython/core.pyx:281-308](), [cpp/c_api.cc:207-220]()

### Key Error Handling Components

1. **Error Translation**:
   - Python to C++: Captures exception information to pass through C boundary
   - C++ to Python: Recreates appropriate exception type with stack trace

2. **Error Propagation**:
   - Return codes indicate error states (-1 for runtime error, -2 for translated exception)
   - Error information is stored in thread-local storage for retrieval

Sources: [python/mlc/_cython/core.pyx:281-308](), [cpp/c_api.cc:53-60](), [cpp/c_api.cc:207-220]()

## Conclusion

The Python-C++ interoperability layer in MLC Python provides a robust foundation for building hybrid systems that leverage the strengths of both languages. Its core features include:

1. Seamless object exchange between Python and C++
2. Efficient memory management with reference counting
3. Type-safe function calls across language boundaries
4. Rich container type support
5. Comprehensive error handling

This interoperability enables developers to build high-performance machine learning compilers and runtimes that are accessible through a Pythonic interface.

---

