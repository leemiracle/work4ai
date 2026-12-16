<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 2 Core Array Implementation · fetched 2026-11-19 -->

# Core Array Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numpy/__init__.cython-30.pxd](numpy/__init__.cython-30.pxd)
- [numpy/__init__.pxd](numpy/__init__.pxd)
- [numpy/_core/_add_newdocs.py](numpy/_core/_add_newdocs.py)
- [numpy/_core/code_generators/cversions.txt](numpy/_core/code_generators/cversions.txt)
- [numpy/_core/code_generators/numpy_api.py](numpy/_core/code_generators/numpy_api.py)
- [numpy/_core/fromnumeric.py](numpy/_core/fromnumeric.py)
- [numpy/_core/include/numpy/ndarrayobject.h](numpy/_core/include/numpy/ndarrayobject.h)
- [numpy/_core/include/numpy/ndarraytypes.h](numpy/_core/include/numpy/ndarraytypes.h)
- [numpy/_core/include/numpy/npy_2_compat.h](numpy/_core/include/numpy/npy_2_compat.h)
- [numpy/_core/include/numpy/numpyconfig.h](numpy/_core/include/numpy/numpyconfig.h)
- [numpy/_core/include/numpy/ufuncobject.h](numpy/_core/include/numpy/ufuncobject.h)
- [numpy/_core/src/common/npy_longdouble.c](numpy/_core/src/common/npy_longdouble.c)
- [numpy/_core/src/multiarray/_multiarray_tests.c.src](numpy/_core/src/multiarray/_multiarray_tests.c.src)
- [numpy/_core/src/multiarray/arrayobject.c](numpy/_core/src/multiarray/arrayobject.c)
- [numpy/_core/src/multiarray/common.c](numpy/_core/src/multiarray/common.c)
- [numpy/_core/src/multiarray/common.h](numpy/_core/src/multiarray/common.h)
- [numpy/_core/src/multiarray/conversion_utils.c](numpy/_core/src/multiarray/conversion_utils.c)
- [numpy/_core/src/multiarray/convert.c](numpy/_core/src/multiarray/convert.c)
- [numpy/_core/src/multiarray/ctors.c](numpy/_core/src/multiarray/ctors.c)
- [numpy/_core/src/multiarray/flagsobject.c](numpy/_core/src/multiarray/flagsobject.c)
- [numpy/_core/src/multiarray/getset.c](numpy/_core/src/multiarray/getset.c)
- [numpy/_core/src/multiarray/methods.c](numpy/_core/src/multiarray/methods.c)
- [numpy/_core/src/multiarray/multiarraymodule.c](numpy/_core/src/multiarray/multiarraymodule.c)
- [numpy/_core/src/multiarray/multiarraymodule.h](numpy/_core/src/multiarray/multiarraymodule.h)
- [numpy/_core/src/multiarray/number.c](numpy/_core/src/multiarray/number.c)
- [numpy/_core/src/multiarray/scalartypes.c.src](numpy/_core/src/multiarray/scalartypes.c.src)
- [numpy/_core/tests/test_deprecations.py](numpy/_core/tests/test_deprecations.py)
- [numpy/_core/tests/test_multiarray.py](numpy/_core/tests/test_multiarray.py)
- [numpy/_core/tests/test_regression.py](numpy/_core/tests/test_regression.py)

</details>



## Purpose and Scope

This document describes NumPy's core array implementation, which provides the foundational C/C++ layer that powers all array operations in NumPy. The core implementation is primarily exposed through the `_multiarray_umath` C extension module and encompasses the fundamental building blocks: array objects, data type handling, memory management, and basic operations.

The core array system is the most critical component of NumPy, serving as the foundation upon which all higher-level functionality is built. This document provides an architectural overview of how these components work together.

For detailed information about specific components, see:
- Array object internals: [ndarray Object](#2.1)
- Type system details: [Data Types and Type System](#2.2)
- Universal function machinery: [Universal Functions (ufuncs)](#2.3)
- Iteration mechanisms: [Array Iteration and Broadcasting](#2.4)

## Architecture Overview

The core array implementation is organized into several tightly integrated subsystems that work together to provide efficient multi-dimensional array operations.

```mermaid
graph TB
    subgraph "Python_Layer"
        PublicAPI["numpy.__init__.py<br/>Public API"]
        CoreProxy["numpy._core<br/>Internal core namespace"]
    end
    
    subgraph "Core_C_Extension_multiarray_umath"
        PyArrayObject["PyArrayObject<br/>ndarray C struct<br/>Array data + metadata"]
        PyArray_Descr["PyArray_Descr<br/>dtype descriptor<br/>Type metadata"]
        PyUFuncObject["PyUFuncObject<br/>ufunc object<br/>Vectorized operations"]
        NpyIter["NpyIter<br/>Iterator engine<br/>Multi-array traversal"]
    end
    
    subgraph "Memory_Management"
        ArrayData["Array Data Buffer<br/>Contiguous/strided memory"]
        ViewSystem["View Management<br/>Shared data, refcounting"]
    end
    
    subgraph "Type_System"
        DTypeRegistry["DType Registry<br/>Type definitions"]
        CastingRules["Casting Rules<br/>Type coercion"]
    end
    
    subgraph "Computation"
        UFuncLoops["Type-specific loops<br/>SIMD optimized"]
        Broadcasting["Broadcasting Engine<br/>Shape compatibility"]
    end
    
    PublicAPI --> CoreProxy
    CoreProxy --> PyArrayObject
    CoreProxy --> PyUFuncObject
    
    PyArrayObject --> ArrayData
    PyArrayObject --> PyArray_Descr
    PyArrayObject --> ViewSystem
    
    PyArray_Descr --> DTypeRegistry
    PyArray_Descr --> CastingRules
    
    PyUFuncObject --> UFuncLoops
    PyUFuncObject --> Broadcasting
    PyUFuncObject --> NpyIter
    
    NpyIter --> PyArrayObject
    NpyIter --> Broadcasting
    
    UFuncLoops --> ArrayData
```

**Diagram: Core Array System Architecture**

The architecture consists of four primary layers:

1. **Python Interface Layer**: Provides Python-accessible objects and internal core modules like `numpy._core`.
2. **Core C Extension**: Implements the fundamental data structures (`PyArrayObject`, `PyArray_Descr`) and algorithms in C/C++.
3. **Memory Management**: Handles allocation, views, and reference counting.
4. **Computation Engine**: Executes optimized operations with broadcasting and type-specific code paths.

Sources: [numpy/_core/src/multiarray/multiarraymodule.c:1-88](), [numpy/_core/src/multiarray/ctors.c:1-40](), [numpy/_core/include/numpy/ndarraytypes.h:1-100]()

## The _multiarray_umath Module

The `_multiarray_umath` C extension module is the heart of NumPy's core implementation. This module is compiled from C source code and provides the foundational types and operations that Python code interacts with. It integrates both the multiarray (container) and umath (computation) capabilities.

### Module Organization

```mermaid
graph LR
    subgraph "numpy_core_multiarray_umath"
        ndarray["PyArray_Type<br/>ndarray"]
        dtype["PyArrayDescr_Type<br/>dtype descriptor"]
        ufunc["PyUFunc_Type<br/>ufunc"]
        flagsobj["PyArrayFlags_Type<br/>flags"]
    end
    
    subgraph "Core_Functions"
        ArrayCreation["PyArray_NewFromDescr<br/>PyArray_Zeros<br/>PyArray_Empty"]
        ArrayOps["PyArray_Reshape<br/>PyArray_Transpose"]
        MemOps["PyArray_AssignZero<br/>PyArray_CopyInto"]
    end
    
    subgraph "Ufunc_Registry"
        MathUfuncs["add<br/>multiply<br/>sin<br/>exp"]
        CompUfuncs["equal<br/>less<br/>logical_and"]
    end
    
    subgraph "Type_System"
        TypeAPI["PyArray_CanCastTo<br/>PyArray_ResultType"]
        DTypeClasses["PyBoolArrType_Type<br/>PyFloatArrType_Type<br/>PyIntArrType_Type"]
    end
    
    ndarray --> ArrayCreation
    ndarray --> ArrayOps
    ndarray --> MemOps
    
    ufunc --> MathUfuncs
    ufunc --> CompUfuncs
    
    dtype --> TypeAPI
    dtype --> DTypeClasses
```

**Diagram: _multiarray_umath Module Contents**

The module exposes several key types and APIs defined in the C source:

| Type | Purpose | Key Attributes |
|------|---------|----------------|
| `ndarray` | Multi-dimensional array container | `shape`, `dtype`, `data`, `strides` |
| `dtype` | Data type descriptor | `itemsize`, `byteorder`, `fields`, `names` |
| `ufunc` | Universal function object | `nin`, `nout`, `ntypes`, `types` |
| `flagsobj` | Array flags object | `C_CONTIGUOUS`, `F_CONTIGUOUS`, `WRITEABLE` |

Sources: [numpy/_core/src/multiarray/multiarraymodule.c:38-88](), [numpy/_core/src/multiarray/ctors.c:1-36](), [numpy/_core/src/multiarray/scalartypes.c.src:57-81]()

## Core Components Overview

### PyArrayObject Structure
The `ndarray` is implemented as a C structure (`PyArrayObject`) that manages the raw memory buffer and metadata. Key C functions for pointer arithmetic and list multiplication handle the underlying offsets.
- **Data access**: `PyArray_DATA` and `PyArray_GetPtr` provide direct access to elements [numpy/_core/src/multiarray/multiarraymodule.c:237-248]().
- **Shape/Stride math**: Functions like `PyArray_MultiplyList` calculate total size and memory offsets [numpy/_core/src/multiarray/multiarraymodule.c:201-210]().
- **Constructors**: Array creation is handled by functions in `ctors.c`, including those reading from strings or files [numpy/_core/src/multiarray/ctors.c:83-126]().

### Data Type System
The `dtype` system is implemented through the `PyArray_Descr` C structure. It handles everything from basic numeric types to complex structured types.
- **Legacy Types**: Enumerated in `NPY_TYPES` for ABI compatibility [numpy/_core/include/numpy/ndarraytypes.h:51-89]().
- **Scalar Hierarchy**: Scalar types (e.g., `Integer`, `Floating`) follow a specific inheritance hierarchy [numpy/_core/src/multiarray/scalartypes.c.src:70-81]().
- **New DTypes**: NumPy 2.0 introduced non-legacy DTypes like `NPY_VSTRING` [numpy/_core/include/numpy/ndarraytypes.h:83-89]().

### Universal Function Engine
The `ufunc` type implements vectorized operations across arrays.
- **Dispatching**: The engine resolves descriptors and signatures to find the correct loop implementation.
- **Methods**: Arrays provide methods like `take`, `put`, and `reshape` which often interface with the core umath machinery [numpy/_core/src/multiarray/methods.c:119-216]().

### Iterator System
The `NpyIter` engine (and its Python wrapper `nditer`) provides efficient multi-array iteration.
- **Flat Iteration**: The `flatiter` object allows 1-D iteration over multi-dimensional arrays [numpy/_core/_add_newdocs.py:25-67]().
- **Configuration**: `nditer` supports complex flags like `external_loop`, `buffered`, and `multi_index` to optimize traversal [numpy/_core/_add_newdocs.py:163-218]().

## Memory Model and Data Representation

### Array Memory Layout
NumPy arrays can have different memory layouts affecting performance. The `flags` attribute tracks properties like writability and ownership.
- **Writability**: The `writeable` flag can be toggled, but only if the base memory allows it. Attempts to set it to `True` on read-only buffers will fail [numpy/_core/tests/test_multiarray.py:115-167]().
- **Alignment**: The system provides utilities like `_aligned_zeros` to ensure memory is aligned to the requirements of the `dtype` [numpy/_core/tests/test_multiarray.py:78-111]().

### View and Copy Semantics
The core distinguishes between views (shared data) and copies (independent data).
- **Views**: Created via methods like `.view()` or slicing. They do not own their data and point to a `base` object [numpy/_core/tests/test_multiarray.py:127-137]().
- **Buffer Interface**: Arrays can be created from arbitrary Python buffers (e.g., `bytearray`), inheriting the buffer's properties [numpy/_core/tests/test_multiarray.py:168-184]().

## Compatibility and Deprecations

NumPy maintains a rigorous deprecation process to evolve the core implementation while supporting downstream users.
- **Deprecation Testing**: The `_DeprecationTestCase` class is used to ensure that deprecated behaviors trigger correct warnings before they become errors [numpy/_core/tests/test_deprecations.py:21-74]().
- **Integer Conversion**: For example, conversion of out-of-bound Python integers to scalar types is deprecated [numpy/_core/tests/test_deprecations.py:157-183]().

Sources: [numpy/_core/src/multiarray/multiarraymodule.c:1-88](), [numpy/_core/src/multiarray/methods.c:1-40](), [numpy/_core/tests/test_multiarray.py:1-184](), [numpy/_core/tests/test_deprecations.py:1-150]()

---

