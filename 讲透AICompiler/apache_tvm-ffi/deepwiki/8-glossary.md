<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [python/tvm_ffi/_optional_torch_c_dlpack.py](python/tvm_ffi/_optional_torch_c_dlpack.py)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [python/tvm_ffi/cython/type_info.pxi](python/tvm_ffi/cython/type_info.pxi)
- [python/tvm_ffi/dataclasses/py_class.py](python/tvm_ffi/dataclasses/py_class.py)
- [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py](python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_container_dlpack_conversion.py](tests/python/test_container_dlpack_conversion.py)
- [tests/python/test_current_work_stream_gpu.py](tests/python/test_current_work_stream_gpu.py)
- [tests/python/test_dataclass_py_class.py](tests/python/test_dataclass_py_class.py)
- [tests/python/test_dlpack_exchange_api.py](tests/python/test_dlpack_exchange_api.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_object.py](tests/python/test_object.py)
- [tests/python/test_optional_torch_c_dlpack.py](tests/python/test_optional_torch_c_dlpack.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used in TVM-FFI. It serves as a reference for onboarding engineers to understand the internal nomenclature and implementation details.

## FFI Core Terminology

### Any (TVMFFIAny)
The fundamental tagged union used to pass arguments and return values across the C ABI boundary. It can represent POD types (int, float, bool), handles to objects, or raw pointers.
*   **Implementation**: A C struct containing a `type_index` and a union of data fields.
*   **Code Pointers**:
    *   `TVMFFIAny` definition: [include/tvm/ffi/c_api.h:165-175]()
    *   Cython mapping: [python/tvm_ffi/cython/base.pxi:165-175]()

### TypeIndex
A unique integer identifier for every type known to the FFI system.
*   **Static Indices**: Pre-defined for primitive types (e.g., `kTVMFFIInt = 1`) and core objects (e.g., `kTVMFFITensor = 70`).
*   **Dynamic Indices**: Allocated at runtime for user-defined types (starting from 128).
*   **Code Pointers**:
    *   `TVMFFITypeIndex` enum: [include/tvm/ffi/c_api.h:86-192]()
    *   Dynamic allocation logic: [src/ffi/object.cc:122-185]()

### TypeTable
The global registry in C++ that manages the mapping between `type_key` (string) and `type_index` (int), as well as inheritance hierarchies.
*   **Code Pointers**:
    *   `TypeTable` class: [src/ffi/object.cc:60-116]()
    *   `GetOrAllocTypeIndex`: [src/ffi/object.cc:122-124]()

## Object System Concepts

### Object (TVMFFIObject)
The base class for all reference-counted heap objects in TVM-FFI. Every object starts with a header containing the reference count and `type_index`.
*   **Code Pointers**:
    *   C struct definition: [include/tvm/ffi/c_api.h:159-164]()
    *   C++ base class: [include/tvm/ffi/object.h:46-50]()

### ObjectPtr
A C++ smart pointer that manages the reference count of a `TVMFFIObject`. It performs an automatic `IncRef` on copy and `DecRef` on destruction.
*   **Code Pointers**:
    *   `ObjectPtr` implementation: [include/tvm/ffi/object.h:200-300]()

### ObjectRef
The user-facing C++ handle for an object. It wraps an `ObjectPtr` and provides a type-safe interface to the underlying object.
*   **Code Pointers**:
    *   `ObjectRef` base: [include/tvm/ffi/object.h:400-450]()
    *   Macro for defining refs: [include/tvm/ffi/object.h:550-600]()

### ObjectRValueRef
A wrapper used in Python to signal move semantics. When passed to an FFI function, it indicates that the Python side is relinquishing ownership of the handle.
*   **Code Pointers**:
    *   Python class: [python/tvm_ffi/cython/object.pxi:72-90]()
    *   Type index: `kTVMFFIObjectRValueRef` [include/tvm/ffi/c_api.h:125-126]()

## DLPack & Tensor Protocol

### DLPackExchangeAPI
A protocol and C-struct that enables zero-copy tensor sharing and stream synchronization between frameworks (e.g., PyTorch and TVM-FFI) without a direct dependency.
*   **Code Pointers**:
    *   C struct definition: [python/tvm_ffi/cython/base.pxi:116-123]()
    *   PyTorch JIT bridge: [python/tvm_ffi/_optional_torch_c_dlpack.py:73-89]()

### EnvTensorAllocator
A mechanism to intercept tensor allocations within an FFI function and redirect them to a framework's allocator (like PyTorch's caching allocator) via the `DLPackExchangeAPI`.
*   **Code Pointers**:
    *   Usage in JIT: [python/tvm_ffi/_optional_torch_c_dlpack.py:181-184]()

## Python/C++ Bridge

### PyArgSetter
A function pointer type used by the Python bridge to convert a Python `PyObject*` into a `TVMFFIAny` for C API calls.
*   **Code Pointers**:
    *   Setter for Tensors: [python/tvm_ffi/cython/function.pxi:133-144]()
    *   Setter for Objects: [python/tvm_ffi/cython/function.pxi:146-152]()

### py_class
A Python decorator that allows defining new FFI-compatible object types in pure Python with dataclass-like semantics.
*   **Code Pointers**:
    *   Decorator implementation: [python/tvm_ffi/dataclasses/py_class.py:93-112]()
    *   Field registration: [python/tvm_ffi/dataclasses/py_class.py:139-154]()

## System Architecture Diagrams

### Object Type Hierarchy Mapping
This diagram bridges the conceptual "Type System" to the actual C++ and Python entities.

```mermaid
graph TD
    subgraph "C++ Entity Space"
        CPP_Base["tvm::ffi::Object [include/tvm/ffi/object.h]"]
        CPP_Table["tvm::ffi::TypeTable [src/ffi/object.cc]"]
        CPP_Info["tvm::ffi::TypeInfo [include/tvm/ffi/object.h]"]
    end

    subgraph "Python Entity Space"
        PY_Base["tvm_ffi.core.CObject [python/tvm_ffi/cython/object.pxi]"]
        PY_Dec["@py_class [python/tvm_ffi/dataclasses/py_class.py]"]
    end

    CPP_Base -- "Registers in" --> CPP_Table
    CPP_Table -- "Stores" --> CPP_Info
    PY_Base -- "Wraps C Handle" --> CPP_Base
    PY_Dec -- "Allocates Index in" --> CPP_Table
```
Sources: [include/tvm/ffi/object.h:46-50](), [src/ffi/object.cc:60-63](), [python/tvm_ffi/cython/object.pxi:91-98](), [python/tvm_ffi/dataclasses/py_class.py:93-112]()

### FFI Call Data Flow
This diagram traces a function call from Python through the Cython bridge into the C++ implementation.

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant CY as Cython Bridge (function.pxi)
    participant C_API as C ABI (c_api.h)
    participant CPP as C++ Registry (function.cc)

    PY->>CY: Function.__call__(*args)
    Note over CY: TVMFFIPyArgSetterFactory_<br/>converts PyObject to TVMFFIAny
    CY->>C_API: TVMFFIFunctionCall(handle, args, num_args, &result)
    C_API->>CPP: Dispatch to Registered C++ Function
    CPP-->>C_API: Return TVMFFIAny
    C_API-->>CY: Status Code
    Note over CY: make_ret(result)<br/>converts TVMFFIAny to PyObject
    CY-->>PY: Python Object
```
Sources: [python/tvm_ffi/cython/function.pxi:65-79](), [include/tvm/ffi/c_api.h:201-203](), [src/ffi/function.cc:20-30]()

## Build System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **tvm_ffi_objs** | CMake object library containing the core FFI implementation files. | [CMakeLists.txt:61-94]() |
| **tvm_ffi_header** | Interface library providing the FFI and DLPack headers. | [CMakeLists.txt:40-55]() |
| **scikit-build-core** | The backend used to bridge CMake with Python packaging. | [CMakeLists.txt:1-20]() |
| **libbacktrace** | Optional dependency used to provide detailed C++ backtraces in Error objects. | [CMakeLists.txt:30-32]() |

Sources: [CMakeLists.txt:1-110]()