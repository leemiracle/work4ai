<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 4 Python API Reference · fetched 2026-11-17 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [python/tvm_ffi/_dunder.py](python/tvm_ffi/_dunder.py)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [python/tvm_ffi/registry.py](python/tvm_ffi/registry.py)
- [tests/python/test_dataclass_init.py](tests/python/test_dataclass_init.py)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)
- [tests/python/test_object.py](tests/python/test_object.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the TVM-FFI Python API, which exposes the C++ FFI functionality to Python users through a carefully designed multi-layer architecture. The Python API provides high-level abstractions for working with FFI objects, functions, containers, tensors, and modules while maintaining low overhead through Cython-based bridging.

This document covers the overall structure and organization of the Python API. For detailed information on specific subsystems, see:
- Functions and calling conventions: [Functions & Calling Convention](#4.1)
- Object system and lifecycle: [Object System](#4.2)
- Container types (Array, Map, Tuple): [Container Types](#4.3)
- Tensors and device management: [Tensors & Device Management](#4.4)
- Data type system: [Data Types & Conversion](#4.5)
- Module loading and management: [Module System](#4.6)

For C++ API reference, see [C++ API Reference](#5).

## API Structure and Module Organization

The Python API is organized into several key modules that expose different aspects of TVM-FFI functionality:

```mermaid
graph TB
    subgraph "python/tvm_ffi/__init__.py"
        Init["Package Entry Point"]
    end
    
    subgraph "Core Modules"
        Core["core.py<br/>Object, ObjectConvertible, Function"]
        Base["base.py<br/>Library loading, error handling"]
        Registry["registry.py<br/>register_object, register_global_func<br/>get_global_func, init_ffi_api"]
    end
    
    subgraph "Type System"
        Dtype["_dtype.py<br/>dtype class<br/>DataTypeCode enum"]
        Tensor["_tensor.py<br/>Device, Tensor, Shape<br/>from_dlpack, DLDeviceType"]
        Container["container.py<br/>Array, Map"]
    end
    
    subgraph "Advanced Features"
        Module["module.py<br/>Module, system_lib<br/>load_module"]
        Stream["stream.py<br/>StreamContext<br/>use_torch_stream, use_raw_stream"]
        Convert["_convert.py<br/>convert function<br/>Type conversions"]
        Serialization["serialization.py<br/>Pickle support"]
        Dataclasses["dataclasses/py_class.py<br/>Reflection-driven classes"]
    end
    
    subgraph "Cython Bridge Layer"
        ObjectPxi["cython/object.pxi<br/>Object lifecycle, TypeInfo"]
        FunctionPxi["cython/function.pxi<br/>Function calls, arg conversion"]
        TensorPxi["cython/tensor.pxi<br/>DLPack, tensor conversion"]
        StringPxi["cython/string.pxi<br/>String, Bytes classes"]
        DtypePxi["cython/dtype.pxi<br/>Type conversion"]
        DevicePxi["cython/device.pxi<br/>Device management"]
    end
    
    subgraph "Optional Integrations"
        TorchDlpack["_optional_torch_c_dlpack.py<br/>JIT-compiled PyTorch integration"]
    end
    
    Init --> Core
    Init --> Base
    Init --> Registry
    Init --> Dtype
    Init --> Tensor
    Init --> Container
    Init --> Module
    Init --> Stream
    Init --> Convert
    Init --> Serialization
    Init --> Dataclasses
    Init --> TorchDlpack
    
    Core --> ObjectPxi
    Registry --> FunctionPxi
    Tensor --> TensorPxi
    Tensor --> DevicePxi
    Dtype --> DtypePxi
    Container --> ObjectPxi
    Module --> FunctionPxi
    Convert --> FunctionPxi
    Convert --> StringPxi
```

**Sources:** [python/tvm_ffi/__init__.py:54-91](), [python/tvm_ffi/cython/object.pxi:91-187]()

## Layered Architecture

The Python API is built on a multi-layer architecture that progressively bridges high-level Python code to low-level C++ implementations. A significant feature of this architecture is the reflection-driven dunder method installation, which allows Python classes to automatically support constructors and serialization based on C++ metadata.

```mermaid
graph TB
    subgraph "Layer 1: Python High-Level API"
        PyCode["User Python Code"]
        PyAPI_Registry["@register_object<br/>register_global_func"]
        PyAPI_Dunder["_dunder.py<br/>_make_init, _make_copy<br/>Signature generation"]
    end
    
    subgraph "Layer 2: Cython Bridge"
        Cython_Object["object.pxi<br/>cdef class CObject<br/>void* chandle, __dealloc__"]
        Cython_Function["function.pxi<br/>TVMFFIPyCallManager"]
        Cython_TypeInfo["type_info.pxi<br/>TypeInfo, TypeField, TypeMethod"]
    end
    
    subgraph "Layer 3: C API Boundary"
        CAPI_Obj["TVMFFIObjectDecRef"]
        CAPI_Func["TVMFFIFunctionCall"]
        CAPI_Attr["TVMFFIGetTypeAttr"]
    end
    
    subgraph "Layer 4: C++ Implementation"
        CPP_Obj["ObjectPtr, ObjectRef"]
        CPP_Type["TypeTable, TypeInfo"]
        CPP_Reflection["TypeAttrColumn<br/>__ffi_init__, __ffi_shallow_copy__"]
    end
    
    PyCode --> PyAPI_Registry
    PyAPI_Registry --> PyAPI_Dunder
    PyAPI_Dunder --> Cython_TypeInfo
    
    PyAPI_Dunder --> Cython_Object
    Cython_Object --> CAPI_Obj
    Cython_Function --> CAPI_Func
    Cython_TypeInfo --> CAPI_Attr
    
    CAPI_Obj --> CPP_Obj
    CAPI_Func --> CPP_Obj
    CAPI_Attr --> CPP_Type
```

**Sources:** [python/tvm_ffi/_dunder.py:31-104](), [python/tvm_ffi/registry.py:36-90](), [python/tvm_ffi/cython/object.pxi:91-116]()

## Core API Components

The following table summarizes the main components exposed by the Python API:

| Component | Module | Key Classes/Functions | Purpose |
|-----------|--------|----------------------|---------|
| **Object System** | `core`, `object.pxi` | `Object`, `ObjectConvertible`, `OpaquePyObject` | Base class for all FFI objects, lifecycle management |
| **Functions** | `core`, `function.pxi` | `Function`, `register_global_func`, `get_global_func` | Function calls, argument conversion, global registry |
| **Reflection** | `_dunder.py`, `dataclasses` | `_make_init`, `py_class`, `method` | Auto-generation of `__init__`, `__copy__`, and methods from C++ |
| **Type System** | `_dtype.py`, `dtype.pxi` | `dtype`, `DataType` | Data type representation (bits, lanes, type_code) |
| **Devices** | `_tensor.py`, `device.pxi` | `Device`, `device()`, `DLDeviceType` | Device abstraction (CPU, CUDA, etc.) |
| **Tensors** | `_tensor.py`, `tensor.pxi` | `Tensor`, `Shape`, `from_dlpack()` | Multi-dimensional arrays with DLPack support |
| **Containers** | `container.py`, `object.pxi` | `Array`, `Map`, `Dict`, `List` | Dynamic containers with copy-on-write semantics |
| **Modules** | `module.py` | `Module`, `load_module()`, `system_lib()` | Dynamic library loading and function discovery |
| **Streams** | `stream.py` | `StreamContext`, `use_torch_stream()` | CUDA stream management and synchronization |

**Sources:** [python/tvm_ffi/__init__.py:60-114](), [python/tvm_ffi/core.pyi:37-185]()

## Import and Initialization Flow

The package initialization ensures that the C++ library is loaded and the core Cython types are registered before any high-level API usage.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "__init__.py"
    participant Libinfo as "libinfo.py"
    participant CorePyx as "core.pyx (Cython)"
    participant Registry as "registry.py"
    
    User->>Init: import tvm_ffi
    Init->>Libinfo: load_lib_ctypes("apache-tvm-ffi", ...)
    Libinfo-->>Init: LIB (ctypes handle)
    
    Init->>CorePyx: from .core import Object, ...
    Note over CorePyx: _register_object_by_index(kTVMFFIObject, Object)
    Note over CorePyx: _register_object_by_index(kTVMFFIDataType, DataType)
    
    Init->>Registry: from .registry import register_object, ...
    
    Init->>Init: from ._tensor import Tensor, Device
    Init->>Init: from .container import Array, Map
    
    Init-->>User: tvm_ffi ready
```

**Sources:** [python/tvm_ffi/__init__.py:54-77](), [python/tvm_ffi/cython/core.pyx:24-40]()

## Common Usage Patterns

### Reflection-Driven Object Creation
TVM-FFI can automatically generate Python `__init__` methods by inspecting C++ reflection metadata. This includes support for positional arguments, keyword-only arguments, and default values.

```python
import tvm_ffi.testing

# TestIntPair is a registered C++ object with reflection
# The Python __init__ is automatically generated to accept (a, b)
pair = tvm_ffi.testing.TestIntPair(3, 7)
assert pair.a == 3
assert pair.b == 7
```

**Sources:** [tests/python/test_object.py:156-170](), [python/tvm_ffi/_dunder.py:107-158]()

### Inline C++ Compilation
The Python API allows JIT compilation of C++ and CUDA code into FFI modules, which can then be called as standard Python functions.

```python
import tvm_ffi.cpp
import numpy as np

mod = tvm_ffi.cpp.load_inline(
    name="my_lib",
    cpp_sources="void add(tvm::ffi::TensorView x, tvm::ffi::TensorView y) { ... }",
    functions=["add"]
)

x = np.array([1, 2, 3], dtype="float32")
y = np.empty_like(x)
mod.add(x, y)
```

**Sources:** [tests/python/test_load_inline.py:32-55]()

### Global Function Registry
Functions registered on the C++ side (or Python side) can be retrieved and called by name.

```python
import tvm_ffi

# Retrieve a function registered in C++
f = tvm_ffi.get_global_func("testing.echo")
result = f("Hello FFI")

# Register a Python function for C++ to call
@tvm_ffi.register_global_func("my_py_func")
def my_func(x):
    return x + 1
```

**Sources:** [python/tvm_ffi/registry.py:109-159](), [python/tvm_ffi/registry.py:184-220]()

## Next Steps

For detailed information on specific subsystems:

- **Function calling and argument conversion:** [Functions & Calling Convention](#4.1)
- **Object system and custom types:** [Object System](#4.2)
- **Container types (Array, Map):** [Container Types](#4.3)
- **Tensors and DLPack integration:** [Tensors & Device Management](#4.4)
- **Data type system:** [Data Types & Conversion](#4.5)
- **Module loading and compilation:** [Module System](#4.6)

For C++ API reference: [C++ API Reference](#5)

For advanced topics like PyTorch integration and stream management: [PyTorch Integration](#6.2), [Stream Management & Environment Context](#6.5)

---

