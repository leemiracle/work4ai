<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 6 C API and Extension Development · fetched 2026-11-19 -->

# C API and Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/c-api/array.rst](doc/source/reference/c-api/array.rst)
- [doc/source/reference/c-api/config.rst](doc/source/reference/c-api/config.rst)
- [doc/source/reference/c-api/coremath.rst](doc/source/reference/c-api/coremath.rst)
- [doc/source/reference/c-api/dtype.rst](doc/source/reference/c-api/dtype.rst)
- [doc/source/reference/c-api/iterator.rst](doc/source/reference/c-api/iterator.rst)
- [doc/source/reference/c-api/types-and-structures.rst](doc/source/reference/c-api/types-and-structures.rst)
- [doc/source/reference/c-api/ufunc.rst](doc/source/reference/c-api/ufunc.rst)
- [doc/source/user/basics.io.genfromtxt.rst](doc/source/user/basics.io.genfromtxt.rst)
- [doc/source/user/basics.rec.rst](doc/source/user/basics.rec.rst)
- [numpy/__init__.pyi](numpy/__init__.pyi)
- [numpy/_core/fromnumeric.pyi](numpy/_core/fromnumeric.pyi)
- [numpy/_typing/__init__.py](numpy/_typing/__init__.py)
- [numpy/_typing/_char_codes.py](numpy/_typing/_char_codes.py)
- [numpy/_typing/_nbit.py](numpy/_typing/_nbit.py)
- [numpy/_typing/_nbit_base.py](numpy/_typing/_nbit_base.py)
- [numpy/_typing/_nbit_base.pyi](numpy/_typing/_nbit_base.pyi)
- [numpy/_typing/_nested_sequence.py](numpy/_typing/_nested_sequence.py)
- [numpy/core/fromnumeric.pyi](numpy/core/fromnumeric.pyi)
- [numpy/ma/core.pyi](numpy/ma/core.pyi)
- [numpy/typing/__init__.py](numpy/typing/__init__.py)
- [numpy/typing/mypy_plugin.py](numpy/typing/mypy_plugin.py)
- [numpy/typing/tests/data/fail/fromnumeric.pyi](numpy/typing/tests/data/fail/fromnumeric.pyi)
- [numpy/typing/tests/data/fail/ma.pyi](numpy/typing/tests/data/fail/ma.pyi)
- [numpy/typing/tests/data/mypy.ini](numpy/typing/tests/data/mypy.ini)
- [numpy/typing/tests/data/pass/ma.py](numpy/typing/tests/data/pass/ma.py)
- [numpy/typing/tests/data/reveal/ctypeslib.pyi](numpy/typing/tests/data/reveal/ctypeslib.pyi)
- [numpy/typing/tests/data/reveal/dtype.pyi](numpy/typing/tests/data/reveal/dtype.pyi)
- [numpy/typing/tests/data/reveal/fromnumeric.pyi](numpy/typing/tests/data/reveal/fromnumeric.pyi)
- [numpy/typing/tests/data/reveal/ma.pyi](numpy/typing/tests/data/reveal/ma.pyi)
- [numpy/typing/tests/data/reveal/ndarray_misc.pyi](numpy/typing/tests/data/reveal/ndarray_misc.pyi)
- [numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi](numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi)
- [numpy/typing/tests/test_runtime.py](numpy/typing/tests/test_runtime.py)
- [numpy/typing/tests/test_typing.py](numpy/typing/tests/test_typing.py)

</details>



## Purpose and Scope

This document provides an overview of NumPy's C API infrastructure and the resources for developing NumPy extensions in C/C++. The C API is the foundational layer that allows high-performance compiled code to interact directly with NumPy's internal structures, such as the `ndarray` and universal functions (ufuncs).

This page covers:
- The architecture of NumPy's C extension system.
- The primary C structures and types.
- API versioning and static typing integration.
- Integration points for Cython and other external tools.

For detailed technical specifications, see the child pages:
- **[Array C API](#6.1)**: Functions for creating, manipulating, and accessing NumPy arrays from C.
- **[Creating Custom Ufuncs](#6.2)**: How to implement custom universal functions, including loop registration and the new DType extensibility system.
- **[Type Stubs and Static Typing](#6.3)**: Using `.pyi` files, type annotations, and the mypy plugin for static analysis.
- **[API Compatibility and Migration](#6.4)**: Handling the NumPy 2.0 transition, ABI compatibility, and interoperability protocols.

## Core C Structures and Types

The NumPy C API is built around a few central C structures defined in headers like `ndarraytypes.h` and `arrayobject.h`.

### The PyArrayObject

The `PyArrayObject` is the C representation of the Python `ndarray`. While it is a C struct, developers are strongly encouraged to use accessor macros rather than direct field access to maintain ABI compatibility. As of NumPy 1.20, the size of this struct is not considered part of the NumPy ABI [doc/source/reference/c-api/types-and-structures.rst:74-87]().

```mermaid
graph TD
    subgraph "PyArrayObject [NPY_AO]"
        head["PyObject_HEAD<br/>refcount, type pointer"]
        data["char *data<br/>Pointer to first element"]
        nd["int nd<br/>Number of dimensions"]
        dims["npy_intp *dimensions<br/>Shape array"]
        strides["npy_intp *strides<br/>Byte offsets per dim"]
        base["PyObject *base<br/>Memory owner"]
        descr["PyArray_Descr *descr<br/>DType information"]
        flags["int flags<br/>Memory/alignment state"]
    end

    PyArray_DATA["PyArray_DATA(arr)"] --> data
    PyArray_NDIM["PyArray_NDIM(arr)"] --> nd
    PyArray_DIMS["PyArray_DIMS(arr)"] --> dims
    PyArray_STRIDES["PyArray_STRIDES(arr)"] --> strides
    PyArray_DESCR["PyArray_DESCR(arr)"] --> descr
```
**Sources:** [doc/source/reference/c-api/types-and-structures.rst:88-101](), [doc/source/reference/c-api/array.rst:29-150]()

### Type System and Structures
Beyond the array object, several supportive types define how NumPy handles data and operations:
- **`PyArrayDescr_Type`**: The data-type-descriptor type [doc/source/reference/c-api/types-and-structures.rst:52-54]().
- **`PyUFunc_Type`**: The universal function type [doc/source/reference/c-api/types-and-structures.rst:44-46]().
- **`PyArray_DTypeMeta`**: The metaclass for data-type descriptors introduced for extensibility [doc/source/reference/c-api/types-and-structures.rst:54-55]().

## Static Typing and Type Stubs

NumPy provides extensive static typing support through `.pyi` stubs. This allows C extensions to be verified against NumPy's expected types (e.g., `ArrayLike`, `DTypeLike`, `NDArray`) using tools like `mypy` or `pyright` [numpy/typing/__init__.py:8-14]().

### The Mypy Plugin
The `numpy.typing.mypy_plugin` manages platform-specific annotations, such as assigning correct precisions to `numpy.intp` and `numpy.longlong` based on the target architecture [numpy/typing/mypy_plugin.py:1-16]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        typing["Static Type Checking"]
        platform["Platform Specifics"]
    end

    subgraph "Code Entity Space"
        stubs["numpy/__init__.pyi"]
        plugin["numpy/typing/mypy_plugin.py"]
        aliases["numpy/_typing/_nbit.py"]
        nbit["NBitBase"]
    end

    typing -.-> stubs
    platform -.-> plugin
    plugin --> aliases
    aliases --> nbit
```
**Sources:** [numpy/typing/mypy_plugin.py:49-68](), [numpy/__init__.pyi:18-47](), [numpy/typing/__init__.py:81-84]()

## API Access and Initialization

### Initialization Macros
To use the NumPy C API in an extension, developers must initialize the function pointer tables.
*   `import_array()`: Must be called in the module initialization to populate the Array API table.
*   `import_ufunc()`: Must be called to use the UFunc C API.

### API Versioning and Compatibility
NumPy 2.0 increased `NPY_MAXDIMS` to 64 [doc/source/reference/c-api/types-and-structures.rst:125-126](). Developers should use the compatibility layer to ensure extensions work across different NumPy versions.
*   **`npy_2_compat.h`**: Provides ABI compatibility for NumPy 2.x.
*   **`__array_ufunc__` / `__array_function__`**: Interoperability protocols for custom array-like objects [numpy/ma/core.pyi:102-105]().

## Development Workflow

1.  **Header Inclusion**: Include `numpy/arrayobject.h` (and `numpy/ufuncobject.h` if needed).
2.  **Initialization**: Call `import_array()` in the `PyMODINIT_FUNC`.
3.  **Data Access**: Use `PyArray_DATA`, `PyArray_DIMS`, and `PyArray_STRIDES` to manipulate array memory [doc/source/reference/c-api/array.rst:77-103]().
4.  **Static Validation**: Use `numpy.typing` to annotate Python interfaces that wrap the C code [numpy/typing/__init__.py:159-168]().

For more information on specific implementation details, refer to the [Array C API](#6.1) and [Creating Custom Ufuncs](#6.2) child pages.

---

