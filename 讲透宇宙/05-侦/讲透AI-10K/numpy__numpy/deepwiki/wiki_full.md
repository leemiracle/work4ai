# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [INSTALL.rst](INSTALL.rst)
- [README.md](README.md)
- [doc/source/reference/global_state.rst](doc/source/reference/global_state.rst)
- [doc/source/reference/index.rst](doc/source/reference/index.rst)
- [doc/source/reference/security.rst](doc/source/reference/security.rst)
- [doc/source/reference/simd/build-options.rst](doc/source/reference/simd/build-options.rst)
- [doc/source/reference/simd/how-it-works.rst](doc/source/reference/simd/how-it-works.rst)
- [doc/source/reference/simd/index.rst](doc/source/reference/simd/index.rst)
- [doc/source/reference/simd/log_example.txt](doc/source/reference/simd/log_example.txt)
- [doc/source/user/absolute_beginners.rst](doc/source/user/absolute_beginners.rst)
- [doc/source/user/basics.performant_code.rst](doc/source/user/basics.performant_code.rst)
- [doc/source/user/how-to-how-to.rst](doc/source/user/how-to-how-to.rst)
- [doc/source/user/images/np_create_matrix.png](doc/source/user/images/np_create_matrix.png)
- [doc/source/user/images/np_mandelbrot.png](doc/source/user/images/np_mandelbrot.png)
- [doc/source/user/index.rst](doc/source/user/index.rst)
- [doc/source/user/install.rst](doc/source/user/install.rst)
- [doc/source/user/quickstart.rst](doc/source/user/quickstart.rst)
- [doc/source/user/troubleshooting-importerror.rst](doc/source/user/troubleshooting-importerror.rst)
- [doc/source/user/whatisnumpy.rst](doc/source/user/whatisnumpy.rst)
- [numpy/__init__.py](numpy/__init__.py)
- [numpy/core/__init__.py](numpy/core/__init__.py)
- [numpy/core/arrayprint.py](numpy/core/arrayprint.py)
- [numpy/core/defchararray.py](numpy/core/defchararray.py)
- [numpy/core/fromnumeric.py](numpy/core/fromnumeric.py)
- [numpy/core/numeric.py](numpy/core/numeric.py)
- [numpy/core/numerictypes.py](numpy/core/numerictypes.py)
- [numpy/core/records.py](numpy/core/records.py)
- [numpy/fft/__init__.py](numpy/fft/__init__.py)
- [numpy/lib/__init__.py](numpy/lib/__init__.py)
- [numpy/lib/__init__.pyi](numpy/lib/__init__.pyi)
- [numpy/ma/__init__.py](numpy/ma/__init__.py)
- [numpy/matrixlib/__init__.py](numpy/matrixlib/__init__.py)
- [numpy/polynomial/__init__.py](numpy/polynomial/__init__.py)
- [numpy/testing/__init__.py](numpy/testing/__init__.py)
- [numpy/tests/test_public_api.py](numpy/tests/test_public_api.py)

</details>



NumPy (**Num**erical **Py**thon) is the fundamental package for scientific computing with Python [doc/source/user/absolute_beginners.rst:10-11](). It provides a powerful N-dimensional array object (`ndarray`), sophisticated mathematical functions, tools for integrating C/C++ and Fortran code, and capabilities for random number generation, Fourier analysis, and linear algebra operations [numpy/__init__.py:5-8]().

This page introduces the NumPy repository organization and its core components. For specific aspects of NumPy, refer to the dedicated wiki pages, such as **Core Array Implementation** for details about the `ndarray` object, **Array Operations and Mathematical Functions** for information on mathematical functionality, or **C API and Extension Development** for extending NumPy with custom code.

## System Architecture

NumPy is organized into several functional layers, transitioning from high-level Python APIs to performance-critical C extensions. In NumPy 2.0, the internal structure was refactored to move the foundational C-based implementation to a private `numpy._core` package [numpy/core/__init__.py:1-6]().

**Layered Architecture Overview**

```mermaid
graph TB
    subgraph "Public API Layer"
        api["numpy/__init__.py"]
        stubs["Type Stubs (*.pyi files)"]
    end
    
    subgraph "Core Runtime Systems"
        core["numpy._core<br/>(_multiarray_umath)"]
        ufunc["ufunc_object.c<br/>(Universal Functions)"]
        iterator["nditer<br/>(Array Iteration)"]
        dtype["dtype System<br/>(Type Resolution)"]
    end
    
    subgraph "High-Level Operations"
        ma["numpy.ma<br/>(Masked Arrays)"]
        linalg["numpy.linalg<br/>(Linear Algebra)"]
        fft["numpy.fft<br/>(FFT Routines)"]
        poly["numpy.polynomial<br/>(Polynomial Tools)"]
    end
    
    subgraph "Development Infrastructure"
        test["numpy.testing<br/>(Test Framework)"]
        f2py["numpy.f2py<br/>(Fortran Interface)"]
    end
    
    subgraph "Compatibility Layer"
        compat["numpy.core proxy<br/>(__getattr__ delegation)"]
    end
    
    api --> core
    api --> ma
    api --> linalg
    api --> fft
    api --> poly
    stubs -. "provides type info" .-> api
    
    core --> ufunc
    core --> iterator
    core --> dtype
    
    ma --> core
    linalg --> core
    
    test --> core
    compat --> core
```

Sources: [numpy/__init__.py:119-195](), [numpy/core/__init__.py:1-6](), [numpy/core/numeric.py:1-12](), [numpy/core/fromnumeric.py:1-10]()

## Core Concepts and Data Flow

NumPy's execution model centers around the `ndarray` object and supporting systems that allow for "vectorized" operations, which avoid slow Python loops [doc/source/user/quickstart.rst:23-27]().

**Data Flow from User Code to Execution**

```mermaid
graph LR
    subgraph "User Code"
        UserOps["np.array()<br/>arr.sum()<br/>np.add(a, b)"]
    end
    
    subgraph "Python API Layer"
        PublicAPI["numpy/__init__.py<br/>(Namespace Export)"]
        CompatProxy["numpy.core proxy<br/>(__getattr__)"]
    end
    
    subgraph "Core Implementation"
        CoreModule["numpy._core<br/>(_multiarray_umath)"]
        ArrayObj["ndarray object<br/>(C-struct: memory & strides)"]
        UFuncEngine["ufunc machinery<br/>(Broadcasting & Loops)"]
    end
    
    subgraph "Low-Level Execution"
        Loops["Type-specific C loops<br/>(SIMD/Optimization)"]
        External["BLAS/LAPACK<br/>(linalg)"]
    end
    
    UserOps --> PublicAPI
    UserOps --> CompatProxy
    CompatProxy --> CoreModule
    PublicAPI --> CoreModule
    
    CoreModule --> ArrayObj
    CoreModule --> UFuncEngine
    
    UFuncEngine --> Loops
    CoreModule --> External
```

**Key Concepts**:

1.  **ndarray**: The homogeneous multidimensional array. It is a table of elements indexed by a tuple of non-negative integers [doc/source/user/quickstart.rst:44-47]().
2.  **dtype**: An object describing the type of elements in the array (e.g., `int64`, `float32`) and their memory layout [doc/source/user/quickstart.rst:76-79]().
3.  **ufunc**: Universal functions implemented in C for speed that perform element-wise operations on arrays, supporting broadcasting and type coercion [numpy/__init__.py:35-37]().
4.  **Broadcasting**: The mechanism that allows NumPy to work with arrays of different shapes during arithmetic operations [doc/source/user/quickstart.rst:26-27]().
5.  **Views vs. Copies**: Slicing an array returns a *view* (sharing memory with the original) rather than a copy, which is memory efficient [doc/source/user/absolute_beginners.rst:149-152]().

Sources: [numpy/__init__.py:5-8](), [doc/source/user/quickstart.rst:59-88](), [doc/source/user/absolute_beginners.rst:97-113]()

## Public API Organization

NumPy's public API is exposed primarily through the root `numpy` namespace, but it is physically organized into specialized subpackages.

**Major Subpackages**

| Subpackage | Implementation | Purpose |
| :--- | :--- | :--- |
| `numpy` (root) | [numpy/__init__.py]() | Core array creation (`array`, `zeros`, `arange`) and math [numpy/__init__.py:120-262]() |
| `linalg` | [numpy/linalg/]() | Core Linear Algebra tools [numpy/__init__.py:47-48]() |
| `fft` | [numpy/fft/]() | Fast Fourier Transform routines [numpy/__init__.py:49-50]() |
| `random` | [numpy/random/]() | Core Random Tools and distributions [numpy/__init__.py:45-46]() |
| `ma` | [numpy/ma/]() | Masked array system for handling missing data [numpy/tests/test_public_api.py:126]() |
| `polynomial` | [numpy/polynomial/]() | Polynomial arithmetic classes [numpy/__init__.py:51-52]() |
| `testing` | [numpy/testing/]() | NumPy-specific testing tools [numpy/__init__.py:53-54]() |
| `f2py` | [numpy/f2py/]() | Fortran to Python interface [numpy/tests/test_public_api.py:114]() |

**Namespace Mapping**

```mermaid
graph TB
    subgraph "Namespace: numpy"
        root["array()<br/>zeros()<br/>reshape()"]
        sub1["char<br/>(string ops)"]
        sub2["rec<br/>(record arrays)"]
    end
    
    subgraph "Implementation: numpy._core"
        multi["_multiarray_umath<br/>(C-extension)"]
        numeric["numeric.py<br/>(Base math)"]
        fromnum["fromnumeric.py<br/>(Array methods)"]
    end
    
    root --> multi
    root --> numeric
    root --> fromnum
    sub1 --> multi
    sub2 --> multi
```

The `numpy.core` module is maintained solely for backward compatibility; it now proxies all calls to `numpy._core` using `__getattr__` and issues warnings [numpy/core/__init__.py:1-6](), [numpy/core/numeric.py:1-12]().

Sources: [numpy/__init__.py:41-55](), [numpy/tests/test_public_api.py:110-143](), [numpy/core/__init__.py:30-34]()

## Core Implementation Details

NumPy uses a hybrid implementation. High-level logic and the user-facing interface are written in Python, while the heavy lifting is done in C (and some Fortran).

**Implementation Components**

*   **_multiarray_umath**: The primary C extension module that combines array object management and universal function (ufunc) machinery.
*   **_core**: The private internal package containing the foundational C-based implementations [numpy/core/__init__.py:3-4]().
*   **lib**: Basic functions used by several sub-packages [numpy/__init__.py:43-44]().

**Key Internal Modules (Legacy core delegation)**

| Module | Source | Role |
| :--- | :--- | :--- |
| `numpy.core.numeric` | [numpy/core/numeric.py:1-12]() | Proxies base mathematical operations to `_core.numeric` |
| `numpy.core.fromnumeric` | [numpy/core/fromnumeric.py:1-10]() | Proxies array methods to `_core.fromnumeric` |
| `numpy.core.records` | [numpy/core/records.py:1-10]() | Proxies record array support to `_core.records` |
| `numpy.core.arrayprint` | [numpy/core/arrayprint.py:1-10]() | Proxies array printing logic to `_core.arrayprint` |
| `numpy.core.defchararray` | [numpy/core/defchararray.py:1-10]() | Proxies string array operations to `_core.defchararray` |

Sources: [numpy/core/__init__.py:25-28](), [numpy/tests/test_public_api.py:153-168](), [numpy/core/numerictypes.py:1-10]()

## Development and Support Infrastructure

NumPy includes a robust testing and build infrastructure to ensure performance and correctness across platforms.

*   **Testing Framework**: NumPy requires `pytest` and `hypothesis`. Tests can be run via `numpy.test()` [README.md:38-42]().
*   **Public API Integrity**: Tests like `test_public_api.py` ensure that internal modules (like `_core`) do not leak into the public namespace unexpectedly [numpy/tests/test_public_api.py:206-221]().
*   **Build System**: NumPy includes logic to detect if it is being run from a source directory and provides `show_config` to view build details [numpy/__init__.py:97-118]().
*   **Documentation**: The system uses Sphinx to generate documentation from docstrings and reStructuredText files [doc/source/user/quickstart.rst:1-5]().

Sources: [README.md:21-37](), [numpy/tests/test_public_api.py:98-109](), [numpy/__init__.py:58-63]()

---

# Page: Core Array Implementation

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

# Page: ndarray Object

# ndarray Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/check-warnings/action.yml](.github/check-warnings/action.yml)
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
- [numpy/_core/multiarray.pyi](numpy/_core/multiarray.pyi)
- [numpy/_core/records.pyi](numpy/_core/records.pyi)
- [numpy/_core/shape_base.py](numpy/_core/shape_base.py)
- [numpy/_core/shape_base.pyi](numpy/_core/shape_base.pyi)
- [numpy/_core/src/common/npy_config.h](numpy/_core/src/common/npy_config.h)
- [numpy/_core/src/common/npy_dlpack.h](numpy/_core/src/common/npy_dlpack.h)
- [numpy/_core/src/common/npy_hashtable.c](numpy/_core/src/common/npy_hashtable.c)
- [numpy/_core/src/common/npy_hashtable.h](numpy/_core/src/common/npy_hashtable.h)
- [numpy/_core/src/multiarray/_multiarray_tests.c.src](numpy/_core/src/multiarray/_multiarray_tests.c.src)
- [numpy/_core/src/multiarray/arrayobject.c](numpy/_core/src/multiarray/arrayobject.c)
- [numpy/_core/src/multiarray/compiled_base.c](numpy/_core/src/multiarray/compiled_base.c)
- [numpy/_core/src/multiarray/conversion_utils.c](numpy/_core/src/multiarray/conversion_utils.c)
- [numpy/_core/src/multiarray/ctors.c](numpy/_core/src/multiarray/ctors.c)
- [numpy/_core/src/multiarray/dlpack.c](numpy/_core/src/multiarray/dlpack.c)
- [numpy/_core/src/multiarray/item_selection.c](numpy/_core/src/multiarray/item_selection.c)
- [numpy/_core/src/multiarray/iterators.c](numpy/_core/src/multiarray/iterators.c)
- [numpy/_core/src/multiarray/lowlevel_strided_loops.c.src](numpy/_core/src/multiarray/lowlevel_strided_loops.c.src)
- [numpy/_core/src/multiarray/mapping.c](numpy/_core/src/multiarray/mapping.c)
- [numpy/_core/src/multiarray/mapping.h](numpy/_core/src/multiarray/mapping.h)
- [numpy/_core/src/multiarray/methods.c](numpy/_core/src/multiarray/methods.c)
- [numpy/_core/src/multiarray/multiarraymodule.c](numpy/_core/src/multiarray/multiarraymodule.c)
- [numpy/_core/src/multiarray/multiarraymodule.h](numpy/_core/src/multiarray/multiarraymodule.h)
- [numpy/_core/src/multiarray/npy_static_data.c](numpy/_core/src/multiarray/npy_static_data.c)
- [numpy/_core/src/multiarray/npy_static_data.h](numpy/_core/src/multiarray/npy_static_data.h)
- [numpy/_core/src/multiarray/number.c](numpy/_core/src/multiarray/number.c)
- [numpy/_core/src/multiarray/textreading/rows.c](numpy/_core/src/multiarray/textreading/rows.c)
- [numpy/_core/src/umath/dispatching.cpp](numpy/_core/src/umath/dispatching.cpp)
- [numpy/_core/src/umath/loops_logical.dispatch.cpp](numpy/_core/src/umath/loops_logical.dispatch.cpp)
- [numpy/_core/src/umath/ufunc_type_resolution.c](numpy/_core/src/umath/ufunc_type_resolution.c)
- [numpy/_core/src/umath/ufunc_type_resolution.h](numpy/_core/src/umath/ufunc_type_resolution.h)
- [numpy/_core/tests/test_dlpack.py](numpy/_core/tests/test_dlpack.py)
- [numpy/_core/tests/test_hashtable.py](numpy/_core/tests/test_hashtable.py)
- [numpy/_core/tests/test_indexing.py](numpy/_core/tests/test_indexing.py)
- [numpy/_core/tests/test_multiarray.py](numpy/_core/tests/test_multiarray.py)
- [numpy/_core/tests/test_regression.py](numpy/_core/tests/test_regression.py)
- [numpy/_core/tests/test_shape_base.py](numpy/_core/tests/test_shape_base.py)
- [numpy/lib/_function_base_impl.pyi](numpy/lib/_function_base_impl.pyi)
- [numpy/lib/_shape_base_impl.py](numpy/lib/_shape_base_impl.py)
- [numpy/lib/_shape_base_impl.pyi](numpy/lib/_shape_base_impl.pyi)
- [numpy/matlib.pyi](numpy/matlib.pyi)
- [numpy/matrixlib/defmatrix.pyi](numpy/matrixlib/defmatrix.pyi)
- [numpy/typing/tests/data/fail/constants.pyi](numpy/typing/tests/data/fail/constants.pyi)
- [numpy/typing/tests/data/fail/lib_function_base.pyi](numpy/typing/tests/data/fail/lib_function_base.pyi)
- [numpy/typing/tests/data/reveal/array_constructors.pyi](numpy/typing/tests/data/reveal/array_constructors.pyi)
- [numpy/typing/tests/data/reveal/lib_function_base.pyi](numpy/typing/tests/data/reveal/lib_function_base.pyi)
- [numpy/typing/tests/data/reveal/multiarray.pyi](numpy/typing/tests/data/reveal/multiarray.pyi)
- [numpy/typing/tests/data/reveal/shape_base.pyi](numpy/typing/tests/data/reveal/shape_base.pyi)

</details>



The `ndarray` (N-dimensional array) is the fundamental data structure in NumPy. It provides a multidimensional, homogeneous array implementation with fast, vectorized operations. This document explains the `ndarray` object's memory layout, C-level structure, creation mechanisms, and internal implementation details.

## Memory Layout and Structure

At the C level, an `ndarray` is a `PyArrayObject`, which contains a pointer to a block of memory (the data buffer) and metadata describing how to interpret that memory.

### The PyArrayObject Structure
The internal C structure consists of several key fields that define the array's state. While the struct is defined in `ndarraytypes.h`, its manipulation is central to `multiarraymodule.c`.

```mermaid
graph TD
    subgraph "PyArrayObject (C-Struct)"
        [ndarray_PyArrayObject] --> [char_ptr_data]
        [ndarray_PyArrayObject] --> [int_nd]
        [ndarray_PyArrayObject] --> [npy_intp_ptr_dimensions]
        [ndarray_PyArrayObject] --> [npy_intp_ptr_strides]
        [ndarray_PyArrayObject] --> [PyArray_Descr_ptr_descr]
        [ndarray_PyArrayObject] --> [int_flags]
        [ndarray_PyArrayObject] --> [PyObject_ptr_base]
    end
    [char_ptr_data] -- "Pointer to buffer" --> [Memory_Block]
    [npy_intp_ptr_dimensions] -- "Shape" --> [Shape_Array]
    [npy_intp_ptr_strides] -- "Byte offsets" --> [Stride_Array]
    [PyArray_Descr_ptr_descr] -- "dtype metadata" --> [Descriptor]
```
Sources: [numpy/_core/src/multiarray/multiarraymodule.c:237-248](), [numpy/_core/include/numpy/ndarraytypes.h:51-89]()

### Metadata Definitions
- **Data Pointer (`data`)**: The starting address of the actual array elements in memory. [numpy/_core/src/multiarray/multiarraymodule.c:242-242]()
- **Dimensions (`nd`, `dimensions`)**: `nd` stores the number of axes, while `dimensions` (shape) is an array of integers indicating the size along each axis. [numpy/_core/src/multiarray/multiarraymodule.c:240-241]()
- **Strides**: An array of integers representing the number of bytes to skip to get to the next element along each axis. [numpy/_core/src/multiarray/multiarraymodule.c:241-241]()
- **Descriptor (`descr`)**: An instance of `PyArray_Descr` that defines the data type, size, and byte order. [numpy/_core/src/multiarray/multiarraymodule.c:48-48](), [numpy/_core/include/numpy/ndarraytypes.h:226-227]()
- **Flags**: Bitmasks indicating if the memory is C-contiguous, Fortran-contiguous, writeable, or owned by the array. [numpy/_core/include/numpy/ndarraytypes.h:185-196]()

## Memory Management: Views vs. Copies

NumPy distinguishes between arrays that own their memory and "views" that point to memory owned by another object.

### View Mechanism
A view is created when an operation (like slicing or reshaping) can be performed by simply changing the `strides` or `shape` metadata without moving the underlying data.
- **`base` attribute**: If an array is a view, its C-level `base` pointer refers to the original array or a buffer object. [numpy/_core/tests/test_multiarray.py:127-137]()
- **`OWNDATA` flag**: This flag is `False` for views. [numpy/_core/tests/test_multiarray.py:202-204]()

### Copy Mechanism
A copy creates a completely new data buffer. This occurs during explicit `.copy()` calls, advanced indexing, or when memory must be re-aligned/re-ordered. [numpy/_core/src/multiarray/ctors.c:44-49]()

```mermaid
sequenceDiagram
    participant User
    participant ndarray_View
    participant ndarray_Base
    participant Memory_Buffer

    User->>ndarray_Base: Slice operation a[1:5]
    ndarray_Base->>ndarray_View: Create new PyArrayObject
    Note over ndarray_View: Copy metadata (shape, strides)
    ndarray_View->>ndarray_Base: Set 'base' pointer (PyArray_SetBaseObject)
    ndarray_View->>Memory_Buffer: Point 'data' to offset in buffer
    Note right of Memory_Buffer: No data is copied
```
Sources: [numpy/_core/tests/test_multiarray.py:133-138](), [numpy/_core/src/multiarray/ctors.c:188-190]()

## Internal Implementation: Creation and Coercion

The creation of an `ndarray` involves complex coercion logic to determine the optimal `dtype` and memory layout.

### Array Constructors
The primary C entry points for array creation are located in `ctors.c`.
- `PyArray_NewFromDescr`: The fundamental allocation function.
- `PyArray_CheckExact`: Macro to verify if an object is a base `ndarray`. [numpy/_core/src/multiarray/multiarraymodule.c:157-160]()
- `fromstring` / `fromfile`: Specialized constructors that parse raw data or text files. [numpy/_core/src/multiarray/ctors.c:51-67]()

### Coercion Flow
When calling `np.array(obj)`, NumPy performs the following:
1. **Discovery**: Iterates through the input to find the most general `dtype`.
2. **Allocation**: Allocates a buffer based on the discovered shape and `dtype`.
3. **Assignment**: Uses `PyArray_AssignRaw` or specialized loops to move data from the source to the new buffer. [numpy/_core/src/multiarray/ctors.c:39-41]()

Sources: [numpy/_core/src/multiarray/ctors.c:51-100](), [numpy/_core/src/multiarray/multiarraymodule.c:41-45]()

## Memory Alignment and Flags

Memory alignment is critical for performance, especially for SIMD operations.

- **Alignment**: The `_aligned_zeros` utility demonstrates how NumPy ensures memory starts at specific byte boundaries (e.g., 16 or 32-byte alignment for AVX/SSE). [numpy/_core/tests/test_multiarray.py:78-111]()
- **Writability**: The `WRITEABLE` flag controls whether the data buffer can be modified. Attempting to modify a read-only buffer (e.g., from a string or a read-only file map) raises a `ValueError`. [numpy/_core/tests/test_multiarray.py:115-123]()

### Flag Interactions
| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `NPY_ARRAY_C_CONTIGUOUS` | Data is in C-style order (last index varies fastest). | [numpy/_core/include/numpy/ndarraytypes.h:185-185]() |
| `NPY_ARRAY_F_CONTIGUOUS` | Data is in Fortran-style order (first index varies fastest). | [numpy/_core/include/numpy/ndarraytypes.h:186-186]() |
| `NPY_ARRAY_OWNDATA` | The array object is responsible for deallocating the buffer. | [numpy/_core/include/numpy/ndarraytypes.h:187-187]() |
| `NPY_ARRAY_WRITEABLE` | Determines if `__setitem__` is allowed. | [numpy/_core/include/numpy/ndarraytypes.h:194-194]() |

Sources: [numpy/_core/tests/test_multiarray.py:114-160](), [numpy/_core/include/numpy/ndarraytypes.h:185-196]()

## Protocols and Interoperability

NumPy supports several protocols to exchange data with other libraries without copying.

### Buffer Protocol and DLPack
- **Buffer Protocol**: NumPy implements the Python buffer protocol, allowing it to wrap memory from `bytearray` or `mmap`. [numpy/_core/tests/test_multiarray.py:168-175]()
- **DLPack**: The `from_dlpack` function allows zero-copy sharing of arrays between NumPy and deep learning frameworks (e.g., PyTorch, JAX). [numpy/_core/src/multiarray/dlpack.c:1-50]()

### Array Interface Protocol
The `__array_interface__` provides a dictionary-based description of the array's memory layout, including `shape`, `typestr`, `data` (pointer), and `strides`. [numpy/_core/tests/test_multiarray.py:99-100](), [numpy/_core/tests/test_multiarray.py:144-144]()

Sources: [numpy/_core/src/multiarray/multiarraymodule.c:83-83](), [numpy/_core/multiarray.pyi:110-110]()

## Advanced Iteration: flatiter

The `flatiter` object (exposed via `arr.flat`) provides a 1-D view over an N-D array without creating a flattened copy.
- It tracks a `coords` tuple for the current N-D position. [numpy/_core/_add_newdocs.py:85-101]()
- It maintains an `index` representing the current flat offset. [numpy/_core/_add_newdocs.py:103-119]()
- It is implemented in C to allow fast element-wise access regardless of the array's dimensionality or strides. [numpy/_core/_add_newdocs.py:25-40]()

Sources: [numpy/_core/_add_newdocs.py:25-132]()

## Key Internal Functions

| Function | Role | File |
| :--- | :--- | :--- |
| `PyArray_GetPtr` | Calculates the memory address for a given set of indices using strides. | [numpy/_core/src/multiarray/multiarraymodule.c:237-248]() |
| `PyArray_MultiplyList` | Utility to calculate total element count from a shape array. | [numpy/_core/src/multiarray/multiarraymodule.c:201-210]() |
| `PyArray_GetPriority` | Determines dispatch order when multiple array-like objects interact. | [numpy/_core/src/multiarray/multiarraymodule.c:151-182]() |
| `npy_fasttake` | Optimized implementation for selecting elements along an axis. | [numpy/_core/src/multiarray/item_selection.c:176-183]() |

Sources: [numpy/_core/src/multiarray/multiarraymodule.c:151-248](), [numpy/_core/src/multiarray/item_selection.c:40-183]()

---

# Page: Data Types and Type System

# Data Types and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/bench_searchsorted.py](benchmarks/benchmarks/bench_searchsorted.py)
- [doc/neps/_static/nep-0041-type-sketch-no-fonts.svg](doc/neps/_static/nep-0041-type-sketch-no-fonts.svg)
- [doc/neps/_static/nep-0041-type-sketch.svg](doc/neps/_static/nep-0041-type-sketch.svg)
- [doc/neps/_static/nep-0050-promotion-no-fonts.svg](doc/neps/_static/nep-0050-promotion-no-fonts.svg)
- [doc/neps/_static/nep-0050-promotion.svg](doc/neps/_static/nep-0050-promotion.svg)
- [doc/neps/nep-0050-scalar-promotion.rst](doc/neps/nep-0050-scalar-promotion.rst)
- [doc/source/reference/arrays.datetime.rst](doc/source/reference/arrays.datetime.rst)
- [doc/source/reference/maskedarray.generic.rst](doc/source/reference/maskedarray.generic.rst)
- [numpy/_core/_add_newdocs_scalars.py](numpy/_core/_add_newdocs_scalars.py)
- [numpy/_core/code_generators/generate_umath.py](numpy/_core/code_generators/generate_umath.py)
- [numpy/_core/code_generators/ufunc_docstrings.py](numpy/_core/code_generators/ufunc_docstrings.py)
- [numpy/_core/defchararray.py](numpy/_core/defchararray.py)
- [numpy/_core/include/numpy/npy_common.h](numpy/_core/include/numpy/npy_common.h)
- [numpy/_core/numerictypes.py](numpy/_core/numerictypes.py)
- [numpy/_core/src/common/gil_utils.c](numpy/_core/src/common/gil_utils.c)
- [numpy/_core/src/common/gil_utils.h](numpy/_core/src/common/gil_utils.h)
- [numpy/_core/src/common/npy_binsearch.h](numpy/_core/src/common/npy_binsearch.h)
- [numpy/_core/src/multiarray/_datetime.h](numpy/_core/src/multiarray/_datetime.h)
- [numpy/_core/src/multiarray/arraytypes.c.src](numpy/_core/src/multiarray/arraytypes.c.src)
- [numpy/_core/src/multiarray/convert_datatype.c](numpy/_core/src/multiarray/convert_datatype.c)
- [numpy/_core/src/multiarray/convert_datatype.h](numpy/_core/src/multiarray/convert_datatype.h)
- [numpy/_core/src/multiarray/datetime.c](numpy/_core/src/multiarray/datetime.c)
- [numpy/_core/src/multiarray/datetime_busday.c](numpy/_core/src/multiarray/datetime_busday.c)
- [numpy/_core/src/multiarray/datetime_busdaycal.c](numpy/_core/src/multiarray/datetime_busdaycal.c)
- [numpy/_core/src/multiarray/descriptor.c](numpy/_core/src/multiarray/descriptor.c)
- [numpy/_core/src/multiarray/dragon4.c](numpy/_core/src/multiarray/dragon4.c)
- [numpy/_core/src/multiarray/dtypemeta.c](numpy/_core/src/multiarray/dtypemeta.c)
- [numpy/_core/src/multiarray/dtypemeta.h](numpy/_core/src/multiarray/dtypemeta.h)
- [numpy/_core/src/multiarray/stringdtype/casts.cpp](numpy/_core/src/multiarray/stringdtype/casts.cpp)
- [numpy/_core/src/multiarray/stringdtype/casts.h](numpy/_core/src/multiarray/stringdtype/casts.h)
- [numpy/_core/src/multiarray/stringdtype/dtype.c](numpy/_core/src/multiarray/stringdtype/dtype.c)
- [numpy/_core/src/multiarray/stringdtype/dtype.h](numpy/_core/src/multiarray/stringdtype/dtype.h)
- [numpy/_core/src/multiarray/usertypes.c](numpy/_core/src/multiarray/usertypes.c)
- [numpy/_core/src/npysort/binsearch.cpp](numpy/_core/src/npysort/binsearch.cpp)
- [numpy/_core/src/npysort/npysort_common.h](numpy/_core/src/npysort/npysort_common.h)
- [numpy/_core/src/umath/_scaled_float_dtype.c](numpy/_core/src/umath/_scaled_float_dtype.c)
- [numpy/_core/src/umath/clip.cpp](numpy/_core/src/umath/clip.cpp)
- [numpy/_core/src/umath/string_buffer.h](numpy/_core/src/umath/string_buffer.h)
- [numpy/_core/src/umath/string_ufuncs.cpp](numpy/_core/src/umath/string_ufuncs.cpp)
- [numpy/_core/src/umath/stringdtype_ufuncs.cpp](numpy/_core/src/umath/stringdtype_ufuncs.cpp)
- [numpy/_core/strings.py](numpy/_core/strings.py)
- [numpy/_core/tests/test_array_coercion.py](numpy/_core/tests/test_array_coercion.py)
- [numpy/_core/tests/test_casting_unittests.py](numpy/_core/tests/test_casting_unittests.py)
- [numpy/_core/tests/test_datetime.py](numpy/_core/tests/test_datetime.py)
- [numpy/_core/tests/test_defchararray.py](numpy/_core/tests/test_defchararray.py)
- [numpy/_core/tests/test_dtype.py](numpy/_core/tests/test_dtype.py)
- [numpy/_core/tests/test_numerictypes.py](numpy/_core/tests/test_numerictypes.py)
- [numpy/_core/tests/test_scalar_methods.py](numpy/_core/tests/test_scalar_methods.py)
- [numpy/_core/tests/test_scalarbuffer.py](numpy/_core/tests/test_scalarbuffer.py)
- [numpy/_core/tests/test_scalarprint.py](numpy/_core/tests/test_scalarprint.py)
- [numpy/_core/tests/test_stringdtype.py](numpy/_core/tests/test_stringdtype.py)
- [numpy/_core/tests/test_strings.py](numpy/_core/tests/test_strings.py)
- [numpy/_core/umath.py](numpy/_core/umath.py)
- [numpy/_utils/_inspect.py](numpy/_utils/_inspect.py)
- [numpy/_utils/_pep440.py](numpy/_utils/_pep440.py)

</details>



## Purpose and Scope

This document provides a technical overview of NumPy's data type system, which forms the foundation of how data is represented, stored, and manipulated within NumPy arrays. The type system provides a robust framework for defining precise memory layouts and behaviors for numerical and non-numerical data. This page focuses on the `dtype` object, built-in data types, type hierarchy, casting rules, and advanced features like structured types and the new `StringDType`. For information about how these types function within array operations, see [Universal Functions (ufuncs)](2.3).

## NumPy Data Type Overview

The NumPy type system revolves around the `dtype` (data-type) object, which is a class describing how a single item of an array is stored in memory. It defines the data kind, item size, byte order, and for structured types, the field offsets and names.

```mermaid
classDiagram
    class "dtype" {
        <<C-Struct PyArray_Descr>>
        +str name
        +int itemsize
        +char kind
        +char char
        +bool isbuiltin
        +dict fields
        +object metadata
        +astype(dtype)
        +newbyteorder([endian])
    }
    
    class "ndarray" {
        <<C-Struct PyArrayObject>>
        +dtype dtype
        +shape
        +strides
        +char* data
    }
    
    ndarray --> "dtype" : references PyArray_Descr
```

Sources: `numpy/_core/src/multiarray/descriptor.c` [1-31](), `numpy/_core/numerictypes.py` [1-11]()

## Type Hierarchy and Organization

NumPy organizes its data types in a hierarchical structure that determines type casting and promotion rules. The hierarchy is primarily organized around data kind (integer, float, etc.) and size.

```mermaid
graph TD
    subgraph "NumPy Data Type Hierarchy"
        root["numpy.dtype"]
        
        subgraph "Numeric Types"
            int["Integer Types"] --> int8["int8 ('i1')"]
            int --> int64["int64 ('i8')"]
            int --> uint8["uint8 ('u1')"]
            int --> uint64["uint64 ('u8')"]
            
            float["Floating Types"] --> float16["float16 ('f2')"]
            float --> float64["float64 ('f8')"]
            
            complex["Complex Types"] --> complex64["complex64 ('c8')"]
            complex --> complex128["complex128 ('c16')"]
        end
        
        subgraph "Flexible & Extension Types"
            string["String Types"] --> bytes_["bytes_ ('S')"]
            string --> str_["str_ ('U')"]
            string --> StringDType["StringDType ('T')"]
            
            void["void ('V')"]
            obj["object ('O')"]
            datetime["datetime64 ('M')"]
        end
        
        root --> int
        root --> float
        root --> complex
        root --> string
        root --> void
        root --> obj
    end
```

Sources: `numpy/_core/numerictypes.py` [1-11](), `numpy/_core/defchararray.py` [38-50]()

## Built-in Data Types

NumPy provides a wide range of built-in data types to efficiently represent different kinds of data:

| Category | Types | Size (bytes) | Kind Code | Description |
|----------|-------|-------------|-----------|-------------|
| Integers | int8, int16, int32, int64 | 1-8 | 'i' | Signed integers |
| Unsigned | uint8, uint16, uint32, uint64 | 1-8 | 'u' | Unsigned integers |
| Floating | float16, float32, float64 | 2-8 | 'f' | IEEE floating point |
| Complex | complex64, complex128 | 8-16 | 'c' | Real/Imaginary pairs |
| Boolean | bool | 1 | 'b' | True/False |
| String (Legacy) | bytes_, str_ | Fixed | 'S', 'U' | Fixed-width characters |
| String (Modern) | StringDType | Variable | 'T' | UTF-8 variable length |
| Object | object_ | Pointer | 'O' | References to Python objects |
| Datetime | datetime64, timedelta64 | 8 | 'M', 'm' | ISO 8601 units |

Sources: `numpy/_core/numerictypes.py` [1-11](), `numpy/_core/tests/test_stringdtype.py` [105-112](), `doc/source/reference/arrays.datetime.rst` [9-12]()

## Modern String Implementation: StringDType

The `StringDType` represents a significant evolution in NumPy's type system, moving away from fixed-width strings to variable-length UTF-8 storage.

### Internal String Buffer Management
The system uses a `Buffer` template to handle different encodings (ASCII, UTF-32, UTF-8) and provides optimized loops for string operations.

```mermaid
flowchart LR
    subgraph "StringDType Logic"
        SDT["PyArray_StringDTypeObject"]
        Alloc["npy_string_allocator"]
    end

    subgraph "Data Storage"
        Packed["npy_packed_static_string"]
        Raw["UTF-8 Heap Memory"]
    end

    SDT --> Alloc
    Packed -->|Reference| Raw
    Alloc -->|Manages| Raw
```

Key features of `StringDType`:
- **Variable Length**: Does not require pre-specifying maximum string length `[numpy/_core/tests/test_stringdtype.py:85-103]()`.
- **Missing Data**: Supports configurable `na_object` (e.g., `np.nan`, `None`, `pd_NA`) `[numpy/_core/tests/test_stringdtype.py:40-46]()`.
- **UTF-8 Native**: Internally stores data as UTF-8, using `utf8_char_to_ucs4_code` for character processing `[numpy/_core/src/umath/string_buffer.h:63-70]()`.

Sources: `numpy/_core/src/umath/string_buffer.h` [24-40](), `numpy/_core/src/umath/stringdtype_ufuncs.cpp` [85-100](), `numpy/_core/tests/test_stringdtype.py` [25-32]()

## Datetime and Timedelta Types

The `datetime64` and `timedelta64` types allow for efficient storage of temporal data with varying precision (years 'Y' to nanoseconds 'ns').

- **Storage**: Represented as 64-bit integers relative to the Unix epoch (1970-01-01) `[doc/source/reference/arrays.datetime.rst:46-48]()`.
- **NaT**: "Not a Time" is the sentinel value for missing temporal data `[doc/source/reference/arrays.datetime.rst:54-56]()`.
- **Units**: Units determine the resolution. Converting from a larger unit (e.g., 'M') to a smaller one (e.g., 'D') is considered a safe cast `[doc/source/reference/arrays.datetime.rst:178-182]()`.

Sources: `doc/source/reference/arrays.datetime.rst` [46-63](), `numpy/_core/src/multiarray/descriptor.c` [211-233]()

## Type Promotion and Casting (NEP 50)

Type promotion determines the common type for operations involving different dtypes. NumPy 2.0 introduced updated promotion rules (NEP 50) to make scalar-array operations more predictable.

### Casting Rules
NumPy supports several casting modes:
- **'no'**: Only identical types.
- **'safe'**: Only conversions that preserve values (e.g., int32 to int64).
- **'same_kind'**: Conversions within a family (e.g., float32 to float64).
- **'unsafe'**: Any conversion (may truncate or overflow).

### Type Resolution Flow
When a ufunc is called, the system resolves the descriptors for the operation using `resolve_descriptors` functions.

```mermaid
sequenceDiagram
    participant U as UFunc Machinery
    participant R as multiply_resolve_descriptors
    participant D as DType Objects

    U->>R: given_descrs[input1, input2]
    R->>D: Check DType compatibility
    D-->>R: PyArray_StringDType / PyArray_Descr
    R->>R: Determine output_descr
    R-->>U: loop_descrs[in1, in2, out]
```

Sources: `numpy/_core/src/umath/stringdtype_ufuncs.cpp` [45-82](), `numpy/_core/src/multiarray/stringdtype/casts.cpp` [141-175]()

## Internal Implementation Entities

The dtype system is implemented across several core C files:

- **`descriptor.c`**: Implements the `PyArray_Descr` object and its methods, including conversion from Python objects, tuples, and ctypes `[numpy/_core/src/multiarray/descriptor.c:52-136]()`.
- **`dtypemeta.c`**: Handles the metadata for dtypes, including the new DType API introduced for extensibility.
- **`convert_datatype.c`**: Manages the logic for converting between different data types and checking casting safety.
- **`arraytypes.c.src`**: Contains the basic loop implementations for built-in types (generated from templates).

Sources: `numpy/_core/src/multiarray/descriptor.c` [1-10](), `numpy/_core/src/multiarray/stringdtype/casts.cpp` [1-27]()

## Performance and Vectorization

The type system is designed to facilitate "loop lifting" in ufuncs. For example, string operations are implemented as templated C++ loops that operate directly on raw memory buffers based on the `elsize` (element size) stored in the `dtype` descriptor.

```cpp
// Example of a templated loop using dtype metadata
template <ENCODING enc>
static int string_str_len_loop(PyArrayMethod_Context *context, ...) {
    int elsize = context->descriptors[0]->elsize;
    // ... logic to calculate length based on encoding ...
}
```

Sources: `numpy/_core/src/umath/string_ufuncs.cpp` [103-125](), `numpy/_core/src/umath/string_buffer.h` [273-277]()

---

# Page: Universal Functions (ufuncs)

# Universal Functions (ufuncs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/arrays.classes.rst](doc/source/reference/arrays.classes.rst)
- [doc/source/reference/arrays.dtypes.rst](doc/source/reference/arrays.dtypes.rst)
- [doc/source/reference/arrays.interface.rst](doc/source/reference/arrays.interface.rst)
- [doc/source/reference/arrays.ndarray.rst](doc/source/reference/arrays.ndarray.rst)
- [doc/source/reference/arrays.scalars.rst](doc/source/reference/arrays.scalars.rst)
- [doc/source/reference/maskedarray.baseclass.rst](doc/source/reference/maskedarray.baseclass.rst)
- [doc/source/reference/random/generator.rst](doc/source/reference/random/generator.rst)
- [doc/source/reference/routines.bitwise.rst](doc/source/reference/routines.bitwise.rst)
- [doc/source/reference/routines.math.rst](doc/source/reference/routines.math.rst)
- [doc/source/reference/routines.polynomials-package.rst](doc/source/reference/routines.polynomials-package.rst)
- [doc/source/reference/ufuncs.rst](doc/source/reference/ufuncs.rst)
- [doc/source/user/basics.dispatch.rst](doc/source/user/basics.dispatch.rst)
- [doc/source/user/basics.interoperability.rst](doc/source/user/basics.interoperability.rst)
- [numpy/_core/_umath_tests.pyi](numpy/_core/_umath_tests.pyi)
- [numpy/_core/arrayprint.py](numpy/_core/arrayprint.py)
- [numpy/_core/einsumfunc.py](numpy/_core/einsumfunc.py)
- [numpy/_core/src/multiarray/nditer_api.c](numpy/_core/src/multiarray/nditer_api.c)
- [numpy/_core/src/multiarray/nditer_constr.c](numpy/_core/src/multiarray/nditer_constr.c)
- [numpy/_core/src/multiarray/nditer_impl.h](numpy/_core/src/multiarray/nditer_impl.h)
- [numpy/_core/src/multiarray/nditer_templ.c.src](numpy/_core/src/multiarray/nditer_templ.c.src)
- [numpy/_core/src/umath/ufunc_object.c](numpy/_core/src/umath/ufunc_object.c)
- [numpy/_core/tests/test_api.py](numpy/_core/tests/test_api.py)
- [numpy/_core/tests/test_arrayprint.py](numpy/_core/tests/test_arrayprint.py)
- [numpy/_core/tests/test_casting_floatingpoint_errors.py](numpy/_core/tests/test_casting_floatingpoint_errors.py)
- [numpy/_core/tests/test_einsum.py](numpy/_core/tests/test_einsum.py)
- [numpy/_core/tests/test_mem_overlap.py](numpy/_core/tests/test_mem_overlap.py)
- [numpy/_core/tests/test_nditer.py](numpy/_core/tests/test_nditer.py)
- [numpy/_core/tests/test_scalarmath.py](numpy/_core/tests/test_scalarmath.py)
- [numpy/_core/tests/test_simd.py](numpy/_core/tests/test_simd.py)
- [numpy/_core/tests/test_ufunc.py](numpy/_core/tests/test_ufunc.py)
- [numpy/_core/tests/test_umath.py](numpy/_core/tests/test_umath.py)
- [numpy/_core/umath.pyi](numpy/_core/umath.pyi)
- [numpy/_typing/_ufunc.py](numpy/_typing/_ufunc.py)
- [numpy/_typing/_ufunc.pyi](numpy/_typing/_ufunc.pyi)
- [numpy/core/multiarray.py](numpy/core/multiarray.py)
- [numpy/core/overrides.py](numpy/core/overrides.py)
- [numpy/core/umath.py](numpy/core/umath.py)
- [numpy/lib/tests/test_packbits.py](numpy/lib/tests/test_packbits.py)
- [numpy/typing/tests/data/fail/ufuncs.pyi](numpy/typing/tests/data/fail/ufuncs.pyi)
- [numpy/typing/tests/data/reveal/lib_polynomial.pyi](numpy/typing/tests/data/reveal/lib_polynomial.pyi)
- [numpy/typing/tests/data/reveal/ufuncs.pyi](numpy/typing/tests/data/reveal/ufuncs.pyi)

</details>



## Purpose and Scope

This page documents the internal implementation, type resolution, and broadcasting behavior of NumPy's Universal Functions (ufuncs). Ufuncs are the primary mechanism for element-by-element operations on `ndarray` objects. They provide a vectorized wrapper around C functions that take a fixed number of inputs and produce a fixed number of outputs, supporting broadcasting and type casting automatically. Ufuncs also support generalized operations (gufuncs) that act on non-scalar "core" dimensions.

## Implementation Architecture

A ufunc is represented internally by the `PyUFuncObject` structure. This structure contains metadata about the function (name, number of inputs/outputs) and a set of pointers to low-level loop functions that perform the actual computation for specific data types.

### The PyUFuncObject Structure

The core C structure for ufuncs is defined and managed in `ufunc_object.c`. It tracks:
- `nin`, `nout`: Number of input and output arguments [numpy/_core/src/umath/ufunc_object.c:196-197]().
- `identity`: The identity element for reductions (e.g., 0 for `add`, 1 for `multiply`).
- `functions`: An array of function pointers to the actual 1-D inner loops.
- `types`: An array of type signatures corresponding to the `functions` array.
- `op_flags`: Per-operand flags (e.g., `NPY_ITER_READONLY`, `NPY_ITER_WRITEONLY`) [numpy/_core/src/umath/ufunc_object.c:192-213]().

### Ufunc Execution Data Flow

When a ufunc is called from Python, the following sequence occurs:

**Ufunc Call Flow**
```mermaid
graph TD
    subgraph "Python Entry"
        call["ufunc.__call__(*args, **kwargs)"]
    end

    subgraph "Argument Processing [ufunc_object.c]"
        prep["prepare_input_arguments"]
        flags["_ufunc_setup_flags"]
        out["Handle 'out' keyword"]
    end

    subgraph "Dispatching & Resolution [dispatching.cpp]"
        resolve["resolve_descriptors"]
        loop_sel["Select Loop (DTypeMeta)"]
    end

    subgraph "Execution [nditer]"
        iter["NpyIter_MultiNew"]
        inner["Execute Strided Loops"]
    end

    call --> prep
    prep --> flags
    flags --> resolve
    resolve --> loop_sel
    loop_sel --> iter
    iter --> inner
```
Sources: [numpy/_core/src/umath/ufunc_object.c:96-105](), [numpy/_core/src/umath/ufunc_object.c:192-213](), [numpy/_core/src/umath/dispatching.h:1-20]().

## Type Resolution and Loop Selection

Type resolution is the process of determining which low-level C loop to execute based on the `dtype` of the input arrays.

### Descriptor Resolution
The function `resolve_descriptors` handles the logic for determining the output `dtype` and ensuring all operands are compatible [numpy/_core/src/umath/ufunc_object.c:99-105](). It uses `DTypeMeta` objects to find the best matching implementation via the new dispatching system introduced in NEP 42/43.

### Casting Rules
Ufuncs respect the `casting` keyword argument, which defaults to `'same_kind'`.
- **'no'**: No casting allowed.
- **'equiv'**: Only byte-order changes allowed.
- **'safe'**: Only casts that preserve values allowed.
- **'same_kind'**: Safe casts plus casts within a kind (e.g., float64 to float32).
- **'unsafe'**: Any cast allowed [doc/source/reference/ufuncs.rst:119-130]().

## Broadcasting Behavior

Broadcasting allows ufuncs to handle inputs with different shapes by conceptually "stretching" dimensions of size 1 to match larger dimensions.

### Internal Logic
The broadcasting logic is integrated into the `NpyIter` (New Iterator) system. When a ufunc is invoked, it sets up an iterator with flags that control broadcasting:
- `NPY_ITER_NO_BROADCAST`: Prevents an operand from being broadcast [numpy/_core/src/umath/ufunc_object.c:141]().
- `NPY_UFUNC_DEFAULT_INPUT_FLAGS`: Includes `NPY_ITER_ALIGNED` and `NPY_ITER_OVERLAP_ASSUME_ELEMENTWISE` [numpy/_core/src/umath/ufunc_object.c:133-136]().

### Overlap Detection
Ufuncs use a heuristic to detect memory overlap between input and output operands. If an overlap that could cause data corruption is detected, a temporary copy is made [doc/source/reference/ufuncs.rst:67-76](). This behavior is controlled by `NPY_ITER_OVERLAP_ASSUME_ELEMENTWISE` [numpy/_core/src/umath/ufunc_object.c:143]().

## Specialized Ufunc Methods

Ufuncs provide several methods implemented in C for efficient reductions and accumulations.

| Method | C Implementation Logic | Use Case |
| :--- | :--- | :--- |
| `reduce` | Iteratively applies the operation along an axis. | `np.add.reduce(arr)` (sum) |
| `accumulate` | Stores intermediate results of a reduction. | `np.add.accumulate(arr)` (cumsum) |
| `outer` | Applies operation to all pairs (A[i], B[j]). | `np.multiply.outer(a, b)` |
| `at` | Unbuffered in-place operation on specific indices. | `np.add.at(arr, indices, values)` |

Sources: [numpy/_core/src/umath/ufunc_object.c:44](), [doc/source/reference/ufuncs.rst:29-33](), [doc/source/reference/arrays.classes.rst:63-67]().

## The Override Mechanism (`__array_ufunc__`)

NumPy allows custom objects and `ndarray` subclasses to override ufunc behavior using the `__array_ufunc__` protocol.

- If any input, output, or `where` argument implements `__array_ufunc__`, it is executed *instead* of the ufunc [doc/source/reference/arrays.classes.rst:72-74]().
- Overrides are tried in order: subclasses before superclasses, inputs before outputs [doc/source/reference/arrays.classes.rst:74-77]().
- If a class sets `__array_ufunc__ = None`, ufuncs will raise a `TypeError` when called on that object, which is useful for objects that should only interact via standard Python binary operators [doc/source/reference/arrays.classes.rst:92-94]().

Sources: [numpy/_core/src/umath/override.h:1-10](), [doc/source/reference/arrays.classes.rst:53-120]().

## Generalized Ufuncs (GUfuncs)

Generalized ufuncs operate on non-scalar "core" dimensions.

### Signature Parsing
GUfuncs use a signature string (e.g., `(i,j),(j,k)->(i,k)`) to define core dimensions. The parser in `ufunc_object.c` identifies these dimensions and ensures the trailing axes of input arrays match the requirements [numpy/_core/src/umath/ufunc_object.c:211-231]().

### Matmul Special Case
The `matmul` family (including `matvec` and `vecmat`) are GUfuncs that require specific flags. They disable `NPY_ITER_OVERLAP_ASSUME_ELEMENTWISE` because their operations are not element-wise, meaning overlapping memory can lead to incorrect results [numpy/_core/src/umath/ufunc_object.c:146-173]().

## Code Entity Map

The following diagram maps high-level ufunc concepts to specific C structures and functions in the codebase.

**Ufunc System Components**
```mermaid
classDiagram
    class PyUFuncObject {
        <<struct>>
        +int nin
        +int nout
        +PyUFuncGenericFunction* functions
        +void** data
        +char* name
    }
    note for PyUFuncObject "Defined in ufuncobject.h\nManaged in ufunc_object.c"

    class UFuncDispatch {
        <<logic>>
        +resolve_descriptors()
        +PyUFunc_getfperr()
        +_ufunc_setup_flags()
    }
    note for UFuncDispatch "Core logic in ufunc_object.c\nand dispatching.cpp"

    class UMathModule {
        <<module>>
        +set_matmul_flags()
        +UFUNCS_BINARY
    }
    note for UMathModule "Defined in numpy._core.umath"

    PyUFuncObject --|> UFuncDispatch : used by
    UMathModule ..> PyUFuncObject : contains/initializes
```
Sources: [numpy/_core/src/umath/ufunc_object.c:87-117](), [numpy/_core/tests/test_umath.py:39-51]().

## Performance and SIMD

The low-level loops (the `functions` array in `PyUFuncObject`) are often highly optimized using SIMD instructions.

- **Strided Loops**: The ufunc machinery handles arbitrary strides by selecting either contiguous or strided inner loops [numpy/_core/src/umath/ufunc_object.c:42]().
- **Floating Point Errors**: Ufuncs track hardware floating-point status flags (e.g., overflow, division by zero) via `PyUFunc_getfperr` and `PyUFunc_clearfperr` [numpy/_core/src/umath/ufunc_object.c:108-127]().
- **Object Loops**: For `object` dtypes, ufuncs fall back to `PyUFunc_OO_O` or `PyUFunc_O_O` loops that call Python methods on the objects [numpy/_core/tests/test_ufunc.py:65-90]().

Sources: [numpy/_core/src/umath/ufunc_object.c:42](), [numpy/_core/src/umath/ufunc_object.c:108-127](), [numpy/_core/tests/test_ufunc.py:65-90]().

---

# Page: Array Iteration and Broadcasting

# Array Iteration and Broadcasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numpy/_core/arrayprint.py](numpy/_core/arrayprint.py)
- [numpy/_core/einsumfunc.py](numpy/_core/einsumfunc.py)
- [numpy/_core/src/multiarray/nditer_api.c](numpy/_core/src/multiarray/nditer_api.c)
- [numpy/_core/src/multiarray/nditer_constr.c](numpy/_core/src/multiarray/nditer_constr.c)
- [numpy/_core/src/multiarray/nditer_impl.h](numpy/_core/src/multiarray/nditer_impl.h)
- [numpy/_core/src/multiarray/nditer_templ.c.src](numpy/_core/src/multiarray/nditer_templ.c.src)
- [numpy/_core/src/umath/ufunc_object.c](numpy/_core/src/umath/ufunc_object.c)
- [numpy/_core/tests/test_api.py](numpy/_core/tests/test_api.py)
- [numpy/_core/tests/test_arrayprint.py](numpy/_core/tests/test_arrayprint.py)
- [numpy/_core/tests/test_einsum.py](numpy/_core/tests/test_einsum.py)
- [numpy/_core/tests/test_mem_overlap.py](numpy/_core/tests/test_mem_overlap.py)
- [numpy/_core/tests/test_nditer.py](numpy/_core/tests/test_nditer.py)
- [numpy/_core/tests/test_scalarmath.py](numpy/_core/tests/test_scalarmath.py)
- [numpy/_core/tests/test_simd.py](numpy/_core/tests/test_simd.py)
- [numpy/_core/tests/test_ufunc.py](numpy/_core/tests/test_ufunc.py)
- [numpy/_core/tests/test_umath.py](numpy/_core/tests/test_umath.py)
- [numpy/core/einsumfunc.py](numpy/core/einsumfunc.py)
- [numpy/core/shape_base.py](numpy/core/shape_base.py)

</details>



## Purpose and Scope

This document explains NumPy's array iteration and broadcasting systems, which are fundamental mechanisms for efficiently operating on multiple arrays simultaneously. The material covers:

- **Broadcasting rules**: How NumPy automatically expands arrays to compatible shapes [numpy/_core/src/umath/ufunc_object.c:138-144]().
- **nditer system**: The multi-dimensional array iterator for efficient traversal [numpy/_core/src/multiarray/nditer_constr.c:1-11]().
- **Einstein summation (einsum)**: Compact notation for array operations and contraction path optimization [numpy/_core/einsumfunc.py:1-14]().
- **Multi-array iteration patterns**: Coordinated iteration over multiple arrays with shared broadcasting [numpy/_core/src/multiarray/nditer_constr.c:110-117]().
- **Internal iterator implementation**: C-level implementation details and buffering strategies [numpy/_core/src/multiarray/nditer_impl.h:1-30]().

## Broadcasting Fundamentals

Broadcasting is NumPy's mechanism for performing operations on arrays of different shapes by automatically expanding dimensions to make shapes compatible. This eliminates the need for explicit loops and temporary array copies.

### Broadcasting Rules

NumPy follows a strict set of rules when determining if two arrays can be broadcast together. These rules are applied within the ufunc machinery and the `nditer` constructor [numpy/_core/src/umath/ufunc_object.c:192-213]():

| Rule | Description | Implementation Context |
|------|-------------|---------|
| **Rule 1** | If arrays differ in number of dimensions, prepend 1s to the shape of the smaller-rank array. | `npyiter_calculate_ndim` [numpy/_core/src/multiarray/nditer_constr.c:189-192]() |
| **Rule 2** | Two dimensions are compatible if they are equal or one of them is 1. | `NPY_ITER_NO_BROADCAST` check [numpy/_core/src/umath/ufunc_object.c:138-144]() |
| **Rule 3** | Arrays can be broadcast together if compatible in all dimensions. | `itershape` calculation [numpy/_core/src/multiarray/nditer_constr.c:115-116]() |

### Broadcasting Entity Mapping

The following diagram maps the conceptual broadcasting rules to the C-level entities that implement them within the ufunc and iterator systems.

```mermaid
graph TB
    subgraph "Python Interface"
        PY_ND["np.nditer"]
        PY_UF["np.ufunc"]
    end

    subgraph "C Implementation (ufunc_object.c)"
        UF_SETUP["_ufunc_setup_flags"]
        OP_FLAGS["NPY_UFUNC_DEFAULT_OUTPUT_FLAGS"]
    end

    subgraph "Internal Logic (nditer_constr.c)"
        CALC_NDIM["npyiter_calculate_ndim"]
        STRIDE_ADJ["npyiter_compute_index_strides"]
        AXIS_DATA["npyiter_fill_axisdata"]
    end

    PY_ND --> CALC_NDIM
    PY_UF --> UF_SETUP
    UF_SETUP --> OP_FLAGS
    CALC_NDIM --> AXIS_DATA
    AXIS_DATA --> STRIDE_ADJ
```
**Diagram: Broadcasting and Iteration Code Entity Map**

Sources: [numpy/_core/src/umath/ufunc_object.c:133-144](), [numpy/_core/src/multiarray/nditer_constr.c:189-192](), [numpy/_core/src/multiarray/nditer_constr.c:70-71]()

### Memory Efficiency
Broadcasting is memory-efficient because it does not create physical copies of the input arrays. Instead, it uses stride manipulation. For dimensions with size 1 that are broadcast to a larger size, the internal iterator sets the stride for that dimension to 0, effectively repeating the data without extra memory allocation [numpy/_core/src/multiarray/nditer_constr.c:70-71]().

## The nditer System

The `nditer` (n-dimensional iterator) is NumPy's powerful system for efficient multi-array iteration. It coordinates iteration over one or more arrays, handling broadcasting, buffering, and type conversion automatically [numpy/_core/src/multiarray/nditer_constr.c:1-11]().

### nditer Architecture

The `NpyIter` object is the central C structure managing the iteration state. Its construction involves several stages to optimize the traversal path.

```mermaid
graph TB
    subgraph "Construction (nditer_constr.c)"
        ADV_NEW["NpyIter_AdvancedNew"]
        CHECK_AXES["npyiter_check_op_axes"]
        PREP_OPS["npyiter_prepare_operands"]
        FIND_ORDER["npyiter_find_best_axis_ordering"]
    end
    
    subgraph "Execution (nditer_api.c)"
        RESET["NpyIter_Reset"]
        ITER_NEXT["NpyIter_GetIterNext"]
        GET_DATA["NpyIter_GetDataPtrArray"]
    end
    
    subgraph "Optimization (nditer_templ.c.src)"
        TRANSFER["npyiter_allocate_transfer_functions"]
        BUFF_SETUP["npyiter_find_buffering_setup"]
    end
    
    ADV_NEW --> CHECK_AXES
    CHECK_AXES --> PREP_OPS
    PREP_OPS --> FIND_ORDER
    FIND_ORDER --> RESET
    RESET --> ITER_NEXT
    ITER_NEXT --> GET_DATA
    BUFF_SETUP --> TRANSFER
```
**Diagram: nditer Lifecycle and Implementation Functions**

Sources: [numpy/_core/src/multiarray/nditer_constr.c:110-117](), [numpy/_core/src/multiarray/nditer_constr.c:79-80](), [numpy/_core/src/multiarray/nditer_constr.c:101-104]()

### Iterator Flags and Options

The `nditer` supports numerous configuration flags to control behavior [numpy/_core/src/umath/ufunc_object.c:133-144]():

| Flag Category | Flags | Purpose |
|---------------|-------|---------|
| **Access Mode** | `NPY_ITER_READONLY`, `NPY_ITER_WRITEONLY`, `NPY_ITER_READWRITE` | Define operand access patterns [numpy/_core/src/umath/ufunc_object.c:133-144]() |
| **Buffering** | `NPY_ITER_BUFFERED` | Enable internal buffering for type casting or non-contiguous data [numpy/_core/src/multiarray/nditer_constr.c:104-105]() |
| **Allocation** | `NPY_ITER_ALLOCATE` | Automatically allocate output arrays based on broadcasting [numpy/_core/src/umath/ufunc_object.c:140-141]() |
| **Overlap** | `NPY_ITER_OVERLAP_ASSUME_ELEMENTWISE` | Optimize for operations where memory overlap is safe [numpy/_core/src/umath/ufunc_object.c:136-137]() |

### Multi-Array Iteration
Multi-array iteration allows synchronized traversal of multiple operands. The iterator reconciles the shapes of all operands into a single `itershape`. It handles complex cases like reduction axes (where an operand has a dimension of size 1 while others have size > 1) by identifying them during construction [numpy/_core/src/multiarray/nditer_constr.c:64-65]().

## Einstein Summation (einsum)

Einstein summation notation provides a concise way to express multi-dimensional array operations like dot products, traces, and outer products.

### einsum Implementation Structure

The `einsum` operation is implemented via a Python frontend in `einsumfunc.py` that optimizes the contraction path and a C backend (`c_einsum`) that performs the actual data traversal [numpy/_core/einsumfunc.py:9-14]().

```mermaid
graph TB
    subgraph "Python Logic (einsumfunc.py)"
        E_FUNC["einsum"]
        PATH_OPT["einsum_path"]
        OPT_PATH["_optimal_path"]
        FLOP_COUNT["_flop_count"]
    end
    
    subgraph "C Backend"
        C_EINSUM["c_einsum"]
        MATMUL["matmul"]
    end
    
    E_FUNC --> PATH_OPT
    PATH_OPT --> OPT_PATH
    OPT_PATH --> FLOP_COUNT
    E_FUNC --> C_EINSUM
    OPT_PATH -.-> MATMUL
```
**Diagram: einsum Implementation Flow**

Sources: [numpy/_core/einsumfunc.py:9-14](), [numpy/_core/einsumfunc.py:150-180](), [numpy/_core/einsumfunc.py:23-59]()

### Path Optimization
The `einsum_path` function determines the optimal order of operations to minimize total FLOPS. It evaluates potential contraction sequences using `_flop_count` and `_compute_size_by_dict` to avoid large intermediate arrays [numpy/_core/einsumfunc.py:23-87](). The `_optimal_path` algorithm uses a cost-based approach to select the contraction order that stays within memory limits [numpy/_core/einsumfunc.py:150-222]().

## Internal Iterator Implementation

The iterator system is implemented at the C level for maximum efficiency, utilizing template generation for various data types.

### NpyIter Structure and Memory
The `NpyIter` structure is dynamically allocated to fit the specific needs of the iteration (number of operands, dimensions, and flags) [numpy/_core/src/multiarray/nditer_constr.c:195-199]().

Key internal operations include:
- **Axis Coalescing**: The iterator merges adjacent axes that are contiguous in memory into a single axis to reduce loop overhead [numpy/_core/src/multiarray/nditer_constr.c:155-156]().
- **Forced Ordering**: Iteration can be forced into C or Fortran order, or allowed to follow the "natural" memory order of the arrays (`NPY_ORDER_KEEP`) [numpy/_core/src/multiarray/nditer_constr.c:73-79]().
- **Buffering and Transfer**: When dtypes don't match or memory is unaligned, `nditer` uses a buffering system. Transfer functions are allocated to move data between the arrays and the buffer [numpy/_core/src/multiarray/nditer_constr.c:101-105]().

### Stride and Index Management
The iterator supports both standard iteration (using `iternext`) and multi-index tracking. If the `NPY_ITER_MULTI_INDEX` flag is set, the iterator maintains the current N-dimensional coordinates of the iteration [numpy/_core/tests/test_nditer.py:197-205]().

Sources: [numpy/_core/src/multiarray/nditer_constr.c:1-25](), [numpy/_core/src/multiarray/nditer_api.c:1-20](), [numpy/_core/src/multiarray/nditer_impl.h:1-30](), [numpy/_core/tests/test_nditer.py:89-115]().

---

# Page: Array Operations and Mathematical Functions

# Array Operations and Mathematical Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numpy/_core/multiarray.py](numpy/_core/multiarray.py)
- [numpy/_core/numeric.py](numpy/_core/numeric.py)
- [numpy/_core/tests/test_numeric.py](numpy/_core/tests/test_numeric.py)
- [numpy/core/_utils.py](numpy/core/_utils.py)
- [numpy/lib/_arraysetops_impl.py](numpy/lib/_arraysetops_impl.py)
- [numpy/lib/_function_base_impl.py](numpy/lib/_function_base_impl.py)
- [numpy/lib/_index_tricks_impl.py](numpy/lib/_index_tricks_impl.py)
- [numpy/lib/_nanfunctions_impl.py](numpy/lib/_nanfunctions_impl.py)
- [numpy/lib/tests/test_arraysetops.py](numpy/lib/tests/test_arraysetops.py)
- [numpy/lib/tests/test_function_base.py](numpy/lib/tests/test_function_base.py)
- [numpy/lib/tests/test_index_tricks.py](numpy/lib/tests/test_index_tricks.py)
- [numpy/lib/tests/test_nanfunctions.py](numpy/lib/tests/test_nanfunctions.py)
- [numpy/lib/tests/test_polynomial.py](numpy/lib/tests/test_polynomial.py)
- [numpy/lib/tests/test_regression.py](numpy/lib/tests/test_regression.py)
- [numpy/lib/tests/test_shape_base.py](numpy/lib/tests/test_shape_base.py)
- [numpy/lib/tests/test_twodim_base.py](numpy/lib/tests/test_twodim_base.py)
- [numpy/lib/tests/test_type_check.py](numpy/lib/tests/test_type_check.py)
- [numpy/lib/tests/test_ufunclike.py](numpy/lib/tests/test_ufunclike.py)
- [numpy/linalg/_linalg.py](numpy/linalg/_linalg.py)
- [numpy/linalg/tests/test_linalg.py](numpy/linalg/tests/test_linalg.py)
- [numpy/ma/core.py](numpy/ma/core.py)
- [numpy/ma/extras.py](numpy/ma/extras.py)
- [numpy/ma/mrecords.py](numpy/ma/mrecords.py)
- [numpy/ma/tests/test_core.py](numpy/ma/tests/test_core.py)
- [numpy/ma/tests/test_extras.py](numpy/ma/tests/test_extras.py)
- [numpy/ma/tests/test_mrecords.py](numpy/ma/tests/test_mrecords.py)
- [numpy/ma/tests/test_old_ma.py](numpy/ma/tests/test_old_ma.py)
- [numpy/ma/tests/test_subclassing.py](numpy/ma/tests/test_subclassing.py)
- [numpy/ma/testutils.py](numpy/ma/testutils.py)
- [ruff.toml](ruff.toml)
- [tools/refguide_check.py](tools/refguide_check.py)

</details>



## Purpose and Scope

This document provides an overview of NumPy's high-level array operations and mathematical functions built on the core array system. These operations include element-wise mathematical functions, reductions, array manipulation, searching, sorting, and statistical operations.

The operations documented here represent the primary interface through which users interact with NumPy arrays. They are implemented as a combination of Python wrappers and C-extensions, often leveraging the universal function (ufunc) system (documented in [Universal Functions (ufuncs)](#2.3)).

For specialized functionality, see:
- [MaskedArray System](#3.1) — Documenting the `MaskedArray` class for handling missing or invalid data [numpy/ma/core.py:51-85]().
- [Linear Algebra Functions](#3.2) — Explaining matrix operations, decompositions, and BLAS/LAPACK integration [numpy/linalg/_linalg.py:12-17]().
- [Basic Array Operations](#3.3) — Documenting fundamental manipulation functions like `reshape`, `transpose`, and set operations [numpy/lib/_function_base_impl.py:66-75]().

## Architecture Overview

NumPy's array operations are organized into modules that bridge high-level Python calls to optimized internal implementations. While basic arithmetic is handled by ufuncs, more complex operations (like `median`, `cov`, or `unique`) reside in the `numpy.lib` and `numpy.linalg` subpackages.

| Module | Purpose | Key Operations |
|--------|---------|----------------|
| `_function_base_impl.py` | General purpose math | `vectorize`, `average`, `diff`, `interp` [numpy/lib/_function_base_impl.py:66-75]() |
| `_arraysetops_impl.py` | Set-based logic | `unique`, `intersect1d`, `union1d` [numpy/lib/tests/test_arraysetops.py:7]() |
| `_linalg.py` | Linear Algebra | `solve`, `inv`, `svd`, `eig` [numpy/linalg/_linalg.py:12-17]() |
| `core.py` (ma) | Masked operations | `MaskedArray`, `masked_where`, `filled` [numpy/ma/core.py:51-85]() |

Title: **Array Operations Architecture**
```mermaid
graph TB
    subgraph "Public API"
        UserCode["User Code<br/>np.linalg.solve(A, b)<br/>np.ma.masked_array(data)"]
        PublicAPI["numpy/__init__.py<br/>Public namespace"]
    end
    
    subgraph "Implementation Modules"
        Linalg["numpy.linalg._linalg<br/>Matrix decompositions<br/>LAPACK wrappers"]
        MA["numpy.ma.core<br/>MaskedArray class<br/>Mask propagation"]
        Lib["numpy.lib._function_base_impl<br/>Statistical functions<br/>Array manipulation"]
    end
    
    subgraph "Core Implementation"
        UFuncs["Universal Functions<br/>(umath module)"]
        Ndarray["ndarray object<br/>(multiarray module)"]
        LapackLite["lapack_lite<br/>Direct C/Fortran bindings"]
    end
    
    UserCode --> PublicAPI
    PublicAPI --> Linalg
    PublicAPI --> MA
    PublicAPI --> Lib
    
    Linalg --> LapackLite
    MA --> Ndarray
    Lib --> UFuncs
```
Sources: [numpy/linalg/_linalg.py:12-17](), [numpy/ma/core.py:51-85](), [numpy/lib/_function_base_impl.py:66-75]()

## Core Mathematical Systems

### Universal Function (ufunc) Wrapping
Most mathematical operations in NumPy are built on ufuncs. For example, `numpy.ma` (Masked Arrays) wraps standard ufuncs to ensure that operations on masked data correctly propagate masks and handle `fill_value` [numpy/ma/core.py:163-181]().

### Linear Algebra Implementation
The `linalg` module provides a high-level interface to standard linear algebra routines. It handles type resolution (e.g., promoting to `double` or `cdouble` for precision) and provides specialized result types like `SVDResult` and `EigResult` which are `NamedTuple` objects for better usability [numpy/linalg/_linalg.py:82-102]().

### Set Operations
NumPy provides functions for 1D set logic, such as `unique`, `intersect1d`, and `setxor1d`. These functions often involve sorting and boolean masking to identify unique or common elements across arrays [numpy/lib/tests/test_arraysetops.py:20-112]().

Title: **Mapping Operations to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Op_Solve["Solve Linear System"]
        Op_Mask["Mask Missing Data"]
        Op_Unique["Find Unique Elements"]
        Op_Rot["Rotate Array"]
    end

    subgraph "Code Entity Space"
        Func_Solve["numpy.linalg.solve()"]
        Class_MA["numpy.ma.MaskedArray"]
        Func_Unique["numpy.lib.unique()"]
        Func_Rot["numpy.lib.rot90()"]
    end

    subgraph "Source Files"
        File_Linalg["_linalg.py"]
        File_MACore["ma/core.py"]
        File_SetOps["_arraysetops_impl.py"]
        File_FuncBase["_function_base_impl.py"]
    end

    Op_Solve --> Func_Solve
    Op_Mask --> Class_MA
    Op_Unique --> Func_Unique
    Op_Rot --> Func_Rot

    Func_Solve --> File_Linalg
    Class_MA --> File_MACore
    Func_Unique --> File_SetOps
    Func_Rot --> File_FuncBase
```
Sources: [numpy/linalg/_linalg.py:12-17](), [numpy/ma/core.py:30-85](), [numpy/lib/_function_base_impl.py:180-208](), [numpy/lib/tests/test_arraysetops.py:7-18]()

## Sub-System Summaries

### Masked Array System
Designed for handling data with missing or invalid entries. It consists of a standard `ndarray` paired with a boolean `mask`.
- **Key Class**: `MaskedArray` [numpy/ma/core.py:28-30]().
- **Logic**: Operations on masked arrays typically return a new masked array where the mask is the logical OR of the input masks [numpy/ma/core.py:82-84]().
- For details, see [MaskedArray System](#3.1).

### Linear Algebra
Provides standard routines for matrix operations, including solving systems, finding eigenvalues, and singular value decomposition.
- **Key Functions**: `solve`, `inv`, `eig`, `svd`, `cholesky` [numpy/linalg/_linalg.py:12-17]().
- **Integration**: Uses `lapack_lite` for low-level computational kernels [numpy/linalg/tests/test_linalg.py:48-54]().
- For details, see [Linear Algebra Functions](#3.2).

### Basic Array Operations
Fundamental utilities for reshaping, joining, and analyzing arrays.
- **Manipulation**: `rot90` (rotation), `flip` (reversing), `concatenate` [numpy/lib/_function_base_impl.py:180-208]().
- **Statistics**: `average`, `median`, `percentile`, `quantile` [numpy/lib/_function_base_impl.py:66-75]().
- **Search/Sort**: `unique`, `digitize`, `extract` [numpy/lib/_function_base_impl.py:66-75]().
- For details, see [Basic Array Operations](#3.3).

Sources: [numpy/ma/core.py:51-85](), [numpy/linalg/_linalg.py:12-17](), [numpy/lib/_function_base_impl.py:66-75](), [numpy/lib/tests/test_index_tricks.py:29-54]()

---

# Page: MaskedArray System

# MaskedArray System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/_templates/autosummary/minimal_module.rst](doc/source/_templates/autosummary/minimal_module.rst)
- [doc/source/reference/routines.array-creation.rst](doc/source/reference/routines.array-creation.rst)
- [doc/source/reference/routines.array-manipulation.rst](doc/source/reference/routines.array-manipulation.rst)
- [doc/source/reference/routines.io.rst](doc/source/reference/routines.io.rst)
- [doc/source/reference/routines.ma.rst](doc/source/reference/routines.ma.rst)
- [doc/source/reference/routines.statistics.rst](doc/source/reference/routines.statistics.rst)
- [numpy/core/_utils.py](numpy/core/_utils.py)
- [numpy/f2py/symbolic.pyi](numpy/f2py/symbolic.pyi)
- [numpy/lib/_arrayterator_impl.pyi](numpy/lib/_arrayterator_impl.pyi)
- [numpy/lib/_function_base_impl.py](numpy/lib/_function_base_impl.py)
- [numpy/lib/_index_tricks_impl.py](numpy/lib/_index_tricks_impl.py)
- [numpy/lib/_index_tricks_impl.pyi](numpy/lib/_index_tricks_impl.pyi)
- [numpy/lib/_nanfunctions_impl.py](numpy/lib/_nanfunctions_impl.py)
- [numpy/lib/_npyio_impl.pyi](numpy/lib/_npyio_impl.pyi)
- [numpy/lib/_polynomial_impl.pyi](numpy/lib/_polynomial_impl.pyi)
- [numpy/lib/_user_array_impl.pyi](numpy/lib/_user_array_impl.pyi)
- [numpy/lib/_version.pyi](numpy/lib/_version.pyi)
- [numpy/lib/format.pyi](numpy/lib/format.pyi)
- [numpy/lib/mixins.pyi](numpy/lib/mixins.pyi)
- [numpy/lib/scimath.pyi](numpy/lib/scimath.pyi)
- [numpy/lib/tests/test_function_base.py](numpy/lib/tests/test_function_base.py)
- [numpy/lib/tests/test_nanfunctions.py](numpy/lib/tests/test_nanfunctions.py)
- [numpy/ma/core.py](numpy/ma/core.py)
- [numpy/ma/extras.py](numpy/ma/extras.py)
- [numpy/ma/extras.pyi](numpy/ma/extras.pyi)
- [numpy/ma/mrecords.py](numpy/ma/mrecords.py)
- [numpy/ma/mrecords.pyi](numpy/ma/mrecords.pyi)
- [numpy/ma/tests/test_core.py](numpy/ma/tests/test_core.py)
- [numpy/ma/tests/test_extras.py](numpy/ma/tests/test_extras.py)
- [numpy/ma/tests/test_mrecords.py](numpy/ma/tests/test_mrecords.py)
- [numpy/ma/tests/test_old_ma.py](numpy/ma/tests/test_old_ma.py)
- [numpy/ma/tests/test_subclassing.py](numpy/ma/tests/test_subclassing.py)
- [numpy/ma/testutils.py](numpy/ma/testutils.py)
- [numpy/typing/tests/data/fail/index_tricks.pyi](numpy/typing/tests/data/fail/index_tricks.pyi)
- [numpy/typing/tests/data/fail/modules.pyi](numpy/typing/tests/data/fail/modules.pyi)
- [numpy/typing/tests/data/fail/npyio.pyi](numpy/typing/tests/data/fail/npyio.pyi)
- [numpy/typing/tests/data/reveal/arrayterator.pyi](numpy/typing/tests/data/reveal/arrayterator.pyi)
- [numpy/typing/tests/data/reveal/index_tricks.pyi](numpy/typing/tests/data/reveal/index_tricks.pyi)
- [numpy/typing/tests/data/reveal/stride_tricks.pyi](numpy/typing/tests/data/reveal/stride_tricks.pyi)

</details>



## Purpose and Scope

The MaskedArray System provides functionality for handling arrays with missing, invalid, or ignored data values. It implements a subclass of `ndarray` that maintains a separate boolean mask to track which elements should be excluded from computations. This system is essential for scientific computing where data quality varies or observations are incomplete.

This document covers the masked array implementation, fill value handling, mask propagation, and universal function wrapping. For general array operations without masking, see [2.1](). For linear algebra with masked arrays, see [3.2](). For I/O operations with masked data, see [4.1]().

## Architecture Overview

The masked array system consists of several interconnected components that work together to provide transparent handling of masked data:

Title: MaskedArray System Components
```mermaid
graph TB
    subgraph "Public API"
        MaskedArray["MaskedArray<br/>Core class"]
        Functions["Creation Functions<br/>array, masked_array,<br/>masked_where, etc."]
        Utilities["Utility Functions<br/>getmask, getmaskarray,<br/>filled, fix_invalid"]
    end
    
    subgraph "Fill Value System"
        DefaultFill["default_fill_value()<br/>Type-based defaults"]
        MinMaxFill["minimum_fill_value()<br/>maximum_fill_value()<br/>Extrema for reductions"]
        FillCheck["_check_fill_value()<br/>Validation & conversion"]
    end
    
    subgraph "Mask Management"
        MakeMask["make_mask()<br/>Mask creation"]
        MaskOps["mask_or()<br/>Mask operations"]
        NoMask["nomask<br/>Singleton for no mask"]
    end
    
    subgraph "Ufunc Wrapping"
        UnaryOp["_MaskedUnaryOperation<br/>Single input ufuncs"]
        BinaryOp["_MaskedBinaryOperation<br/>Two input ufuncs"]
        DomainedOp["_DomainedBinaryOperation<br/>Domain-restricted ufuncs"]
        DomainCheck["Domain Checkers<br/>_DomainCheckInterval,<br/>_DomainTan, etc."]
    end
    
    subgraph "Core Dependencies"
        NDArray["numpy.ndarray<br/>Base array class"]
        UMath["numpy.umath<br/>Universal functions"]
    end
    
    MaskedArray --> NDArray
    MaskedArray --> MakeMask
    MaskedArray --> FillCheck
    
    Functions --> MaskedArray
    Utilities --> MaskedArray
    
    UnaryOp --> UMath
    BinaryOp --> UMath
    DomainedOp --> UMath
    DomainedOp --> DomainCheck
    
    UnaryOp --> MaskedArray
    BinaryOp --> MaskedArray
    DomainedOp --> MaskedArray
    
    FillCheck --> DefaultFill
    FillCheck --> MinMaxFill
```

Sources: [numpy/ma/core.py:51-85]()

## MaskedArray Class Structure

The `MaskedArray` class is the central component, implemented as a subclass of `ndarray` that maintains both data and a mask.

### Class Definition and Key Attributes

Title: MaskedArray Class Entities
```mermaid
graph TB
    MaskedArray["MaskedArray"]
    
    subgraph "Core Attributes"
        Data["_data: ndarray<br/>Underlying data array"]
        Mask["_mask: ndarray[bool]<br/>Boolean mask array"]
        FillValue["_fill_value: scalar<br/>Value for filling"]
        HardMask["_hardmask: bool<br/>Protects mask from changes"]
        Baseclass["_baseclass: type<br/>Original array type"]
    end
    
    subgraph "Key Properties"
        DataProp["data<br/>Returns _data view"]
        MaskProp["mask<br/>Returns/sets _mask"]
        RecordMask["recordmask<br/>Record-level mask"]
        FillValueProp["fill_value<br/>Get/set fill value"]
    end
    
    subgraph "Key Methods"
        GetItem["__getitem__()<br/>Masked indexing"]
        SetItem["__setitem__()<br/>Masked assignment"]
        Filled["filled(fill_value)<br/>Return data with fills"]
        Compressed["compressed()<br/>1D non-masked data"]
        UpdateFrom["_update_from(obj)<br/>Copy metadata"]
    end
    
    MaskedArray --> Data
    MaskedArray --> Mask
    MaskedArray --> FillValue
    MaskedArray --> HardMask
    MaskedArray --> Baseclass
    
    MaskedArray --> DataProp
    MaskedArray --> MaskProp
    MaskedArray --> RecordMask
    MaskedArray --> FillValueProp
    
    MaskedArray --> GetItem
    MaskedArray --> SetItem
    MaskedArray --> Filled
    MaskedArray --> Compressed
    MaskedArray --> UpdateFrom
```

The class is defined at [numpy/ma/core.py:2889-2900]() and inherits from `ndarray`. Key internal attributes:

- `_data`: The underlying `ndarray` containing actual values [numpy/ma/core.py:3514-3524]().
- `_mask`: Boolean array marking masked (`True`) vs valid (`False`) elements [numpy/ma/core.py:3526-3541]().
- `_fill_value`: Scalar value used to replace masked elements [numpy/ma/core.py:3543-3550]().
- `_hardmask`: When `True`, prevents mask from being modified [numpy/ma/core.py:3570-3580]().
- `_baseclass`: Tracks the original array subclass type [numpy/ma/core.py:3585-3595]().

Sources: [numpy/ma/core.py:2889-2910](), [numpy/ma/core.py:3514-3650]()

### Mask Representation

The mask uses `nomask` (a singleton `np.bool_(False)`) to indicate no masking, avoiding unnecessary memory allocation. When masking is needed, it becomes a boolean `ndarray` matching the data shape:

Title: Mask State Transitions
```mermaid
graph LR
    subgraph "No Masking"
        NoMaskState["mask = nomask<br/>(singleton False)"]
    end
    
    subgraph "With Masking"
        MaskArray["mask = ndarray[bool]<br/>shape matches data"]
    end
    
    subgraph "Structured Arrays"
        FieldMask["mask = structured array<br/>per-field boolean masks"]
    end
    
    NoMaskState -->|"Element masked"| MaskArray
    MaskArray -->|"All unmasked"| NoMaskState
    MaskArray -->|"Structured dtype"| FieldMask
```

The `nomask` singleton is defined at [numpy/ma/core.py:87-88](). Mask checking is done via `getmask()` [numpy/ma/core.py:1564-1575]() and `getmaskarray()` [numpy/ma/core.py:1629-1640]().

Sources: [numpy/ma/core.py:87-88](), [numpy/ma/core.py:1564-1695](), [numpy/ma/core.py:1779-1880]()

## Fill Value System

Fill values are used to replace masked elements when converting to regular arrays or performing operations requiring concrete values.

### Type-Based Default Fill Values

The fill value system provides sensible defaults based on dtype [numpy/ma/core.py:164-181]():

| Type | Default Fill Value | Purpose |
|------|-------------------|---------|
| boolean | `True` | Logical operations |
| integer | `999999` | Distinguishable from data |
| float | `1.e20` | Large but not infinity |
| complex | `1.e20+0j` | Large real value |
| object | `'?'` | Unknown marker |
| string | `b'N/A'` or `'N/A'` | Not available |
| datetime/timedelta | `NaT` | Not a Time |

For reduction operations like `min` and `max`, special fill values ensure masked elements don't affect results:

- `minimum_fill_value()`: Returns maximum representable value for dtype [numpy/ma/core.py:332-345]().
- `maximum_fill_value()`: Returns minimum representable value for dtype [numpy/ma/core.py:384-395]().

Sources: [numpy/ma/core.py:164-181](), [numpy/ma/core.py:332-433]()

### Fill Value Validation

The `_check_fill_value()` function validates and converts fill values to match array dtypes [numpy/ma/core.py:468-480]():

Title: Fill Value Resolution Logic
```mermaid
graph TB
    Input["fill_value input"]
    CheckDtype["Check if dtype is structured"]
    
    DefaultPath["fill_value is None"]
    GetDefault["default_fill_value(dtype)"]
    
    StructuredPath["dtype has named fields"]
    RecursiveSet["_recursive_set_fill_value()<br/>Handle nested structures"]
    
    ScalarPath["Simple scalar dtype"]
    AsArray["np.asarray(fill_value, dtype=dtype)"]
    
    Output["0d array with fill value"]
    
    Input --> CheckDtype
    CheckDtype --> DefaultPath
    CheckDtype --> StructuredPath
    CheckDtype --> ScalarPath
    
    DefaultPath --> GetDefault
    GetDefault --> Output
    
    StructuredPath --> RecursiveSet
    RecursiveSet --> Output
    
    ScalarPath --> AsArray
    AsArray --> Output
```

Sources: [numpy/ma/core.py:436-518](), [numpy/ma/core.py:521-583]()

## Mask Management and Propagation

### Mask Creation

Title: Mask Generation Logic
```mermaid
graph TB
    Input["Input: array-like, mask spec"]
    
    MakeMask["make_mask(m, copy, shrink, dtype)<br/>numpy/ma/core.py:1779"]
    
    CheckInput["Check input type"]
    
    subgraph "Input Types"
        IsMask["Already boolean array"]
        IsNomask["Is nomask singleton"]
        Sequence["Sequence/array"]
        Scalar["Scalar value"]
    end
    
    Convert["Convert to bool array"]
    Shrink["shrink=True:<br/>Return nomask if all False"]
    
    Output["Boolean ndarray or nomask"]
    
    Input --> MakeMask
    MakeMask --> CheckInput
    
    CheckInput --> IsMask
    CheckInput --> IsNomask
    CheckInput --> Sequence
    CheckInput --> Scalar
    
    IsMask --> Convert
    IsNomask --> Output
    Sequence --> Convert
    Scalar --> Convert
    
    Convert --> Shrink
    Shrink --> Output
```

Key mask creation functions:

- `make_mask()`: Primary mask creation [numpy/ma/core.py:1779-1790]().
- `make_mask_none()`: Create all-False mask [numpy/ma/core.py:1883-1890]().
- `make_mask_descr()`: Create mask descriptor for structured arrays [numpy/ma/core.py:1927-1935]().

Sources: [numpy/ma/core.py:1779-1978]()

### Masked Array Construction Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `masked_array()` | Alias for `MaskedArray()` | [numpy/ma/core.py:6963]() |
| `masked_where()` | Mask based on condition | [numpy/ma/core.py:2181-2200]() |
| `masked_equal()` | Mask where equal to value | [numpy/ma/core.py:2297-2310]() |
| `masked_invalid()` | Mask NaN/Inf values | [numpy/ma/core.py:2477-2490]() |

Sources: [numpy/ma/core.py:2181-2520](), [numpy/ma/core.py:6963-7134]()

## Universal Function Wrapping

The masked array system wraps NumPy's universal functions (ufuncs) to handle mask propagation automatically.

### Ufunc Wrapper Architecture

Title: Ufunc Wrapping System
```mermaid
graph TB
    subgraph "Wrapper Classes"
        MaskedUFunc["_MaskedUFunc<br/>Base wrapper class"]
        UnaryOp["_MaskedUnaryOperation<br/>Single input: sqrt, exp, log"]
        BinaryOp["_MaskedBinaryOperation<br/>Two inputs: add, multiply"]
        DomainedOp["_DomainedBinaryOperation<br/>Domain-restricted: divide, arcsin"]
    end
    
    subgraph "Domain Checkers"
        CheckInterval["_DomainCheckInterval<br/>x not in [a, b]"]
        CheckTan["_DomainTan<br/>abs(cos(x)) < eps"]
        CheckSafeDivide["_DomainSafeDivide<br/>|b| > tolerance*|a|"]
        CheckGreater["_DomainGreater<br/>x <= critical_value"]
        CheckGreaterEq["_DomainGreaterEqual<br/>x < critical_value"]
    end
    
    subgraph "NumPy Ufuncs"
        NPUfuncs["np.add, np.multiply,<br/>np.divide, np.sqrt, etc."]
    end
    
    MaskedUFunc --> UnaryOp
    MaskedUFunc --> BinaryOp
    MaskedUFunc --> DomainedOp
    
    UnaryOp --> CheckInterval
    UnaryOp --> CheckTan
    UnaryOp --> CheckGreater
    UnaryOp --> CheckGreaterEq
    
    DomainedOp --> CheckInterval
    DomainedOp --> CheckSafeDivide
    
    UnaryOp -.wraps.-> NPUfuncs
    BinaryOp -.wraps.-> NPUfuncs
    DomainedOp -.wraps.-> NPUfuncs
```

Sources: [numpy/ma/core.py:845-1175]()

### Domain Checking

Domain checkers validate mathematical constraints and mask invalid inputs [numpy/ma/core.py:849-943]().

Example registrations:
- `sqrt`: Uses `_DomainGreaterEqual(0)` [numpy/ma/core.py:5876]().
- `log`: Uses `_DomainGreater(0)` [numpy/ma/core.py:5883]().
- `divide`: Uses `_DomainSafeDivide()` [numpy/ma/core.py:5915]().

Sources: [numpy/ma/core.py:849-943](), [numpy/ma/core.py:5778-5948]()

## Structured Arrays and MaskedRecords

### MaskedRecords Class

The `mrecords` module provides `MaskedRecords`, combining record arrays with masking [numpy/ma/mrecords.py:76-92]().

Title: MaskedRecords Architecture
```mermaid
graph TB
    subgraph "Class Hierarchy"
        RecArray["np.recarray<br/>Structured arrays with<br/>attribute access"]
        MaskedArray["ma.MaskedArray<br/>Masked array support"]
        MaskedRecords["ma.MaskedRecords<br/>Combines both"]
    end
    
    subgraph "Key Features"
        FieldAccess["Field as attribute:<br/>arr.fieldname"]
        FieldMask["_fieldmask property<br/>Alias to _mask"]
        RecordMaskProp["recordmask property<br/>Per-record mask"]
    end
    
    subgraph "Creation Functions"
        FromArrays["fromarrays(arrays, dtype)"]
        FromRecords["fromrecords(records, dtype)"]
        FromText["fromtextfile(file, delimiter)"]
    end
    
    RecArray --> MaskedRecords
    MaskedArray --> MaskedRecords
    
    MaskedRecords --> FieldAccess
    MaskedRecords --> FieldMask
    MaskedRecords --> RecordMaskProp
    
    FromArrays --> MaskedRecords
    FromRecords --> MaskedRecords
    FromText --> MaskedRecords
```

Key features:
- Inherits from `ma.MaskedArray` [numpy/ma/mrecords.py:76]().
- `_data` property returns the data as a `recarray` [numpy/ma/mrecords.py:153-159]().
- Field access is handled via `__getattribute__` to manage per-field masks [numpy/ma/mrecords.py:180-210]().

Sources: [numpy/ma/mrecords.py:1-495]()

## Extended Functionality in numpy.ma.extras

The `extras` module provides additional utilities built on the core masked array system.

| Function | Purpose | Location |
|----------|---------|----------|
| `masked_all()` | Create fully masked array | [numpy/ma/extras.py:120-130]() |
| `average()` | Weighted average handling masks | [numpy/ma/extras.py:567-580]() |
| `clump_masked()` | Find contiguous masked regions | [numpy/ma/extras.py:1293-1305]() |
| `mr_` | Concatenator for masked arrays | [numpy/ma/extras.py:1867-1875]() |

Sources: [numpy/ma/extras.py:119-1880]()

## Performance Considerations

1. **`nomask` singleton**: Avoids allocating mask arrays when no masking is needed [numpy/ma/core.py:87-88]().
2. **Mask shrinking**: Operations can convert all-False masks back to `nomask` to save memory [numpy/ma/core.py:1779-1800]().
3. **Ufunc wrappers**: Check for `nomask` early to avoid overhead when arrays aren't actually masked [numpy/ma/core.py:981-1000]().

Sources: [numpy/ma/core.py:87-88](), [numpy/ma/core.py:1779-1880](), [numpy/ma/core.py:981-1174]()

---

# Page: Linear Algebra Functions

# Linear Algebra Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/array_api.rst](doc/source/reference/array_api.rst)
- [doc/source/reference/routines.linalg.rst](doc/source/reference/routines.linalg.rst)
- [numpy/_core/multiarray.py](numpy/_core/multiarray.py)
- [numpy/_core/numeric.py](numpy/_core/numeric.py)
- [numpy/_core/numeric.pyi](numpy/_core/numeric.pyi)
- [numpy/_core/src/_simd/_simd.c](numpy/_core/src/_simd/_simd.c)
- [numpy/_core/src/umath/_operand_flag_tests.c](numpy/_core/src/umath/_operand_flag_tests.c)
- [numpy/_core/src/umath/_rational_tests.c](numpy/_core/src/umath/_rational_tests.c)
- [numpy/_core/src/umath/_struct_ufunc_tests.c](numpy/_core/src/umath/_struct_ufunc_tests.c)
- [numpy/_core/src/umath/_umath_tests.c.src](numpy/_core/src/umath/_umath_tests.c.src)
- [numpy/_core/tests/examples/limited_api/limited_api_latest.c](numpy/_core/tests/examples/limited_api/limited_api_latest.c)
- [numpy/_core/tests/test_numeric.py](numpy/_core/tests/test_numeric.py)
- [numpy/linalg/__init__.py](numpy/linalg/__init__.py)
- [numpy/linalg/__init__.pyi](numpy/linalg/__init__.pyi)
- [numpy/linalg/_linalg.py](numpy/linalg/_linalg.py)
- [numpy/linalg/_linalg.pyi](numpy/linalg/_linalg.pyi)
- [numpy/linalg/lapack_lite/README.rst](numpy/linalg/lapack_lite/README.rst)
- [numpy/linalg/lapack_lite/clapack_scrub.py](numpy/linalg/lapack_lite/clapack_scrub.py)
- [numpy/linalg/lapack_lite/f2c_c_lapack.f.patch](numpy/linalg/lapack_lite/f2c_c_lapack.f.patch)
- [numpy/linalg/lapack_lite/f2c_config.c.patch](numpy/linalg/lapack_lite/f2c_config.c.patch)
- [numpy/linalg/lapack_lite/f2c_d_lapack.f.patch](numpy/linalg/lapack_lite/f2c_d_lapack.f.patch)
- [numpy/linalg/lapack_lite/f2c_lapack.f.patch](numpy/linalg/lapack_lite/f2c_lapack.f.patch)
- [numpy/linalg/lapack_lite/f2c_s_lapack.f.patch](numpy/linalg/lapack_lite/f2c_s_lapack.f.patch)
- [numpy/linalg/lapack_lite/f2c_z_lapack.f.patch](numpy/linalg/lapack_lite/f2c_z_lapack.f.patch)
- [numpy/linalg/lapack_lite/fortran.py](numpy/linalg/lapack_lite/fortran.py)
- [numpy/linalg/lapack_lite/make_lite.py](numpy/linalg/lapack_lite/make_lite.py)
- [numpy/linalg/tests/test_linalg.py](numpy/linalg/tests/test_linalg.py)
- [numpy/linalg/umath_linalg.cpp](numpy/linalg/umath_linalg.cpp)
- [numpy/matlib.py](numpy/matlib.py)
- [numpy/matrixlib/defmatrix.py](numpy/matrixlib/defmatrix.py)
- [numpy/matrixlib/tests/test_defmatrix.py](numpy/matrixlib/tests/test_defmatrix.py)
- [numpy/matrixlib/tests/test_interaction.py](numpy/matrixlib/tests/test_interaction.py)
- [numpy/matrixlib/tests/test_matrix_linalg.py](numpy/matrixlib/tests/test_matrix_linalg.py)
- [numpy/matrixlib/tests/test_multiarray.py](numpy/matrixlib/tests/test_multiarray.py)
- [numpy/matrixlib/tests/test_numeric.py](numpy/matrixlib/tests/test_numeric.py)
- [numpy/matrixlib/tests/test_regression.py](numpy/matrixlib/tests/test_regression.py)
- [numpy/tests/test_matlib.py](numpy/tests/test_matlib.py)
- [numpy/typing/tests/data/fail/linalg.pyi](numpy/typing/tests/data/fail/linalg.pyi)
- [numpy/typing/tests/data/reveal/linalg.pyi](numpy/typing/tests/data/reveal/linalg.pyi)
- [numpy/typing/tests/data/reveal/numeric.pyi](numpy/typing/tests/data/reveal/numeric.pyi)
- [ruff.toml](ruff.toml)
- [tools/refguide_check.py](tools/refguide_check.py)

</details>



## Purpose and Scope

The `numpy.linalg` module provides efficient linear algebra operations built on top of BLAS and LAPACK libraries. This document covers the architecture, implementation patterns, and integration mechanisms for matrix operations including solving linear systems, matrix decompositions, eigenvalue computations, and various matrix manipulations. It specifically addresses the implementation in `numpy/linalg/_linalg.py`, the C++ interface in `umath_linalg.cpp`, and the legacy matrix support in `matrixlib`.

For general array operations not specific to linear algebra, see [Basic Array Operations](3.3). For the core array system that underlies these operations, see [ndarray Object](2.1). For universal function mechanics, see [Universal Functions (ufuncs)](2.3).

## Architecture Overview

The `numpy.linalg` module acts as a high-level Python interface to optimized C and C++ routines. It utilizes a layered approach: the public API performs argument validation and type resolution before dispatching to a compiled backend.

### System Entity Map

The following diagram maps high-level system components to specific code entities within the NumPy repository.

```mermaid
graph TB
    subgraph "Public API [numpy/linalg/__init__.py]"
        Init["__init__.py<br/>Module Entry Point"]
        PublicFuncs["Public Functions<br/>solve, inv, eig, svd, etc."]
    end
    
    subgraph "Python Implementation Layer [numpy/linalg/_linalg.py]"
        LinalgPy["_linalg.py<br/>Python wrappers & validation"]
        HelperFuncs["Helper Functions<br/>_makearray, _commonType<br/>_assert_stacked_square"]
        ErrorHandlers["Error Handlers<br/>_raise_linalgerror_singular<br/>_raise_linalgerror_nonposdef"]
    end
    
    subgraph "Type System [_linalg.pyi]"
        TypeStubs["_linalg.pyi<br/>Type annotations"]
        NamedTuples["Result Types<br/>EigResult, QRResult<br/>SVDResult, SlogdetResult"]
    end
    
    subgraph "Compiled Backend [umath_linalg.cpp]"
        UmathLinalg["umath_linalg.cpp<br/>C++ extension module<br/>LAPACK/BLAS bindings"]
        LapackLite["lapack_lite<br/>Internal LAPACK subset"]
        BLAS["BLAS Library<br/>CBLAS interface"]
    end
    
    subgraph "Core NumPy [numpy/_core]"
        CoreArrays["_core.multiarray<br/>ndarray, dtype<br/>broadcasting"]
        Numeric["numeric.py<br/>Basic linear algebra: dot, matmul"]
    end
    
    Init --> PublicFuncs
    PublicFuncs --> LinalgPy
    LinalgPy --> HelperFuncs
    LinalgPy --> ErrorHandlers
    LinalgPy --> NamedTuples
    LinalgPy --> UmathLinalg
    LinalgPy --> CoreArrays
    TypeStubs -.provides types for.-> LinalgPy
    UmathLinalg --> LapackLite
    UmathLinalg --> BLAS
    CoreArrays --> Numeric
```

**Sources:** [numpy/linalg/__init__.py:1-96](), [numpy/linalg/_linalg.py:1-82](), [numpy/linalg/_linalg.pyi:1-71](), [numpy/linalg/umath_linalg.cpp:1-30]()

## Function Categories

The module organizes functions into logical categories based on their mathematical operations:

| Category | Functions | Implementation File |
| :--- | :--- | :--- |
| **Matrix Equations** | `solve`, `tensorsolve`, `lstsq` | [numpy/linalg/_linalg.py:363-454]() |
| **Inversion** | `inv`, `tensorinv`, `pinv` | [numpy/linalg/_linalg.py:539-610]() |
| **Decompositions** | `cholesky`, `qr`, `svd` | [numpy/linalg/_linalg.py:772-850]() |
| **Eigenvalues** | `eig`, `eigvals`, `eigh`, `eigvalsh` | [numpy/linalg/_linalg.py:1021-1120]() |
| **Matrix Properties** | `det`, `slogdet`, `norm`, `matrix_rank` | [numpy/linalg/_linalg.py:2113-2250]() |
| **Utilities** | `matrix_power`, `multi_dot` | [numpy/linalg/_linalg.py:657-770]() |

**Sources:** [numpy/linalg/_linalg.py:12-17](), [doc/source/reference/routines.linalg.rst:50-132]()

## BLAS and LAPACK Integration

NumPy's linear algebra functions delegate to highly optimized BLAS and LAPACK implementations. The module identifies as a "lite" version of SciPy's linalg, accessing a specific subset of LAPACK routines.

### Internal LAPACK Lite
When an external LAPACK is not provided, NumPy uses `lapack_lite`, which contains f2c-converted versions of essential LAPACK routines like `dgesv`, `zgeev`, and `dpotrf`.

**Sources:** [numpy/linalg/_linalg.py:1-10](), [numpy/linalg/umath_linalg.cpp:85-180]()

### Type and Precision Handling
NumPy enforces working precisions (typically `double` or `cdouble`) for linear algebra operations to ensure stability and compatibility with LAPACK. 

```mermaid
graph TB
    InputArray["Input Array<br/>Any numeric dtype"]
    
    CommonType["_commonType(*arrays)<br/>Determine working precision"]
    
    subgraph "Precision Logic [_linalg.py]"
        CheckFloat["Check for inexact types"]
        CheckComplex["Check for complex types"]
        SelectDouble["Use double or cdouble"]
    end
    
    ByteOrder["_to_native_byte_order<br/>Convert to native endianness"]
    
    LapackCall["LAPACK routine<br/>d* for double<br/>z* for cdouble"]
    
    InputArray --> CommonType
    CommonType --> CheckFloat
    CheckFloat --> CheckComplex
    CheckComplex --> SelectDouble
    CommonType --> ByteOrder
    ByteOrder --> LapackCall
```

**Sources:** [numpy/linalg/_linalg.py:173-223]()

## Error Handling and Validation

Linear algebra operations use a specialized exception class `LinAlgError` and various internal helpers to validate input properties (e.g., squareness, finiteness).

### LinAlgError Exception
The `LinAlgError` is derived from Python's `ValueError` and is raised when a linear algebra condition (like a singular matrix) prevents execution.

**Sources:** [numpy/linalg/_linalg.py:113-140]()

### Error Dispatchers
Specific internal functions handle raising `LinAlgError` with appropriate messages:
- `_raise_linalgerror_singular`: "Singular matrix" [numpy/linalg/_linalg.py:142-143]()
- `_raise_linalgerror_nonposdef`: "Matrix is not positive definite" [numpy/linalg/_linalg.py:145-146]()
- `_raise_linalgerror_svd_nonconvergence`: "SVD did not converge" [numpy/linalg/_linalg.py:152-153]()

## Named Tuple Results

Several functions return structured results using `NamedTuple` classes to improve API ergonomics.

| Class Name | Attributes | Function |
| :--- | :--- | :--- |
| `EigResult` | `eigenvalues`, `eigenvectors` | `eig` |
| `EighResult` | `eigenvalues`, `eigenvectors` | `eigh` |
| `QRResult` | `Q`, `R` | `qr` |
| `SlogdetResult` | `sign`, `logabsdet` | `slogdet` |
| `SVDResult` | `U`, `S`, `Vh` | `svd` |

**Sources:** [numpy/linalg/_linalg.py:82-102]()

## Matrix Class (matrixlib)

The `numpy.matrix` class is a specialized 2D array subclass that retains its 2D nature through operations. **Note: This class is legacy and its use is no longer recommended.**

```mermaid
graph TD
    MatrixClass["matrix class [defmatrix.py]"]
    Ndarray["ndarray base"]
    
    MatrixClass -- inherits from --> Ndarray
    
    subgraph "Overridden Operators"
        Mul["__mul__<br/>Matrix multiplication (dot)"]
        Pow["__pow__<br/>Matrix power (matrix_power)"]
        GetItem["__getitem__<br/>Always returns 2D view"]
    end
    
    subgraph "Special Attributes"
        I[".I<br/>Inverse"]
        H[".H<br/>Hermitian transpose"]
        A[".A<br/>Base ndarray view"]
    end
    
    MatrixClass --> Mul
    MatrixClass --> Pow
    MatrixClass --> GetItem
    MatrixClass --> I
    MatrixClass --> H
```

**Sources:** [numpy/matrixlib/defmatrix.py:74-237](), [numpy/matrixlib/defmatrix.py:380-450]()

## Implementation Details

### solve Function
The `solve` function demonstrates the standard pattern of wrapping compiled gufuncs with Python validation logic. It handles both single vectors and stacks of vectors.

**Sources:** [numpy/linalg/_linalg.py:363-454]()

### matrix_power
Computes $A^n$ using binary exponentiation (exponentiation by squaring). For $n < 0$, it first computes the inverse of the matrix.

**Sources:** [numpy/linalg/_linalg.py:657-770]()

### multi_dot
Optimizes the chain of matrix multiplications by calculating the optimal parenthesization using dynamic programming in `_multi_dot_matrix_chain_order`.

**Sources:** [numpy/linalg/_linalg.py:2693-2847]()

---

# Page: Basic Array Operations

# Basic Array Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/release/upcoming_changes/31364.c_api.rst](doc/release/upcoming_changes/31364.c_api.rst)
- [doc/source/glossary.rst](doc/source/glossary.rst)
- [numpy/_core/function_base.py](numpy/_core/function_base.py)
- [numpy/_core/multiarray.pyi](numpy/_core/multiarray.pyi)
- [numpy/_core/records.pyi](numpy/_core/records.pyi)
- [numpy/_core/shape_base.py](numpy/_core/shape_base.py)
- [numpy/_core/shape_base.pyi](numpy/_core/shape_base.pyi)
- [numpy/_core/src/multiarray/abstractdtypes.c](numpy/_core/src/multiarray/abstractdtypes.c)
- [numpy/_core/src/multiarray/abstractdtypes.h](numpy/_core/src/multiarray/abstractdtypes.h)
- [numpy/_core/src/multiarray/calculation.c](numpy/_core/src/multiarray/calculation.c)
- [numpy/_core/tests/test_custom_dtypes.py](numpy/_core/tests/test_custom_dtypes.py)
- [numpy/core/_utils.py](numpy/core/_utils.py)
- [numpy/core/function_base.pyi](numpy/core/function_base.pyi)
- [numpy/core/multiarray.pyi](numpy/core/multiarray.pyi)
- [numpy/core/numeric.pyi](numpy/core/numeric.pyi)
- [numpy/core/shape_base.pyi](numpy/core/shape_base.pyi)
- [numpy/lib/_arraypad_impl.py](numpy/lib/_arraypad_impl.py)
- [numpy/lib/_arraysetops_impl.py](numpy/lib/_arraysetops_impl.py)
- [numpy/lib/_function_base_impl.py](numpy/lib/_function_base_impl.py)
- [numpy/lib/_function_base_impl.pyi](numpy/lib/_function_base_impl.pyi)
- [numpy/lib/_histograms_impl.py](numpy/lib/_histograms_impl.py)
- [numpy/lib/_index_tricks_impl.py](numpy/lib/_index_tricks_impl.py)
- [numpy/lib/_nanfunctions_impl.py](numpy/lib/_nanfunctions_impl.py)
- [numpy/lib/_shape_base_impl.py](numpy/lib/_shape_base_impl.py)
- [numpy/lib/_shape_base_impl.pyi](numpy/lib/_shape_base_impl.pyi)
- [numpy/lib/_stride_tricks_impl.py](numpy/lib/_stride_tricks_impl.py)
- [numpy/lib/_stride_tricks_impl.pyi](numpy/lib/_stride_tricks_impl.pyi)
- [numpy/lib/_twodim_base_impl.py](numpy/lib/_twodim_base_impl.py)
- [numpy/lib/_utils_impl.pyi](numpy/lib/_utils_impl.pyi)
- [numpy/lib/npyio.pyi](numpy/lib/npyio.pyi)
- [numpy/lib/scimath.py](numpy/lib/scimath.py)
- [numpy/lib/stride_tricks.py](numpy/lib/stride_tricks.py)
- [numpy/lib/stride_tricks.pyi](numpy/lib/stride_tricks.pyi)
- [numpy/lib/tests/test_arraypad.py](numpy/lib/tests/test_arraypad.py)
- [numpy/lib/tests/test_arraysetops.py](numpy/lib/tests/test_arraysetops.py)
- [numpy/lib/tests/test_function_base.py](numpy/lib/tests/test_function_base.py)
- [numpy/lib/tests/test_histograms.py](numpy/lib/tests/test_histograms.py)
- [numpy/lib/tests/test_index_tricks.py](numpy/lib/tests/test_index_tricks.py)
- [numpy/lib/tests/test_nanfunctions.py](numpy/lib/tests/test_nanfunctions.py)
- [numpy/lib/tests/test_polynomial.py](numpy/lib/tests/test_polynomial.py)
- [numpy/lib/tests/test_regression.py](numpy/lib/tests/test_regression.py)
- [numpy/lib/tests/test_shape_base.py](numpy/lib/tests/test_shape_base.py)
- [numpy/lib/tests/test_stride_tricks.py](numpy/lib/tests/test_stride_tricks.py)
- [numpy/lib/tests/test_twodim_base.py](numpy/lib/tests/test_twodim_base.py)
- [numpy/lib/tests/test_type_check.py](numpy/lib/tests/test_type_check.py)
- [numpy/lib/tests/test_ufunclike.py](numpy/lib/tests/test_ufunclike.py)
- [numpy/ma/core.py](numpy/ma/core.py)
- [numpy/ma/extras.py](numpy/ma/extras.py)
- [numpy/ma/mrecords.py](numpy/ma/mrecords.py)
- [numpy/ma/tests/test_core.py](numpy/ma/tests/test_core.py)
- [numpy/ma/tests/test_extras.py](numpy/ma/tests/test_extras.py)
- [numpy/ma/tests/test_mrecords.py](numpy/ma/tests/test_mrecords.py)
- [numpy/ma/tests/test_old_ma.py](numpy/ma/tests/test_old_ma.py)
- [numpy/ma/tests/test_subclassing.py](numpy/ma/tests/test_subclassing.py)
- [numpy/ma/testutils.py](numpy/ma/testutils.py)
- [numpy/matlib.pyi](numpy/matlib.pyi)
- [numpy/matrixlib/defmatrix.pyi](numpy/matrixlib/defmatrix.pyi)
- [numpy/typing/tests/data/fail/constants.pyi](numpy/typing/tests/data/fail/constants.pyi)
- [numpy/typing/tests/data/fail/lib_function_base.pyi](numpy/typing/tests/data/fail/lib_function_base.pyi)
- [numpy/typing/tests/data/reveal/array_constructors.pyi](numpy/typing/tests/data/reveal/array_constructors.pyi)
- [numpy/typing/tests/data/reveal/lib_function_base.pyi](numpy/typing/tests/data/reveal/lib_function_base.pyi)
- [numpy/typing/tests/data/reveal/multiarray.pyi](numpy/typing/tests/data/reveal/multiarray.pyi)
- [numpy/typing/tests/data/reveal/npyio.pyi](numpy/typing/tests/data/reveal/npyio.pyi)
- [numpy/typing/tests/data/reveal/shape_base.pyi](numpy/typing/tests/data/reveal/shape_base.pyi)

</details>



## Purpose and Scope

This document covers fundamental array manipulation operations built on NumPy's core array system. These operations enable working with arrays at a higher level than raw indexing and provide essential functionality for data analysis and scientific computing.

**Key topics covered:**
- **Set operations**: Finding unique elements, computing intersections, unions, and element membership.
- **Index generation utilities**: Creating coordinate grids and index arrays.
- **Shape manipulation**: Splitting, stacking, and reorganizing arrays.
- **Element access**: Advanced indexing and value placement.
- **Element-wise operations**: Computing differences and transformations.
- **Nan-aware functions**: Statistical reductions that ignore `NaN` values.

**Related documentation:**
- For core ndarray structure and memory management, see **2.1 ndarray Object**.
- For universal functions and broadcasting rules, see **2.3 Universal Functions (ufuncs)**.
- For array iteration patterns, see **2.4 Array Iteration and Broadcasting**.
- For masked array operations, see **3.1 MaskedArray System**.

## Set Operations

### Overview

Set operations in NumPy allow treating arrays as mathematical sets, providing functions to find unique elements, compute intersections, unions, and test membership. All operations are implemented in `numpy/lib/_arraysetops_impl.py` and exposed through the public API.

**Available functions:**

| Function | Purpose | Input Dimensions | Output Sorted |
|----------|---------|------------------|---------------|
| `unique()` | Find unique elements | Any (flattens by default) | Yes (configurable) |
| `intersect1d()` | Common elements in two arrays | 1-D or flattened | Yes |
| `union1d()` | All unique elements from two arrays | 1-D or flattened | Yes |
| `setdiff1d()` | Elements in first not in second | 1-D or flattened | Yes |
| `setxor1d()` | Symmetric difference | 1-D or flattened | Yes |
| `isin()` | Test element membership | Any | N/A (boolean) |
| `ediff1d()` | Consecutive element differences | Any (flattens) | N/A |

Sources: [numpy/lib/_arraysetops_impl.py:29-33](), [numpy/lib/tests/test_arraysetops.py:7-15]()

### Architecture

```mermaid
graph TB
    subgraph "Public API Layer [numpy/lib/_arraysetops_impl.py]"
        unique["unique()"]
        intersect1d["intersect1d()"]
        union1d["union1d()"]
        setdiff1d["setdiff1d()"]
        setxor1d["setxor1d()"]
        isin["isin()"]
        ediff1d["ediff1d()"]
    end
    
    subgraph "Implementation Functions"
        unique1d["_unique1d()"]
        unique_hash["_unique_hash()"]
        array_converter["_array_converter()"]
        unpack_tuple["_unpack_tuple()"]
    end
    
    subgraph "Core NumPy Operations [numpy/_core]"
        sort["np.sort()"]
        argsort["np.argsort()"]
        searchsorted["np.searchsorted()"]
        concatenate["np.concatenate()"]
    end
    
    subgraph "C Extensions"
        hash_impl["_unique_hash<br/>(C++ std::unordered_set)"]
    end
    
    unique --> unique1d
    unique --> unique_hash
    intersect1d --> unique1d
    union1d --> unique1d
    setdiff1d --> unique1d
    setxor1d --> unique1d
    isin --> searchsorted
    
    unique1d --> sort
    unique1d --> argsort
    unique_hash --> hash_impl
    ediff1d --> array_converter
    
    unique --> unpack_tuple
```

**Diagram: Set Operations Architecture**

Sources: [numpy/lib/_arraysetops_impl.py:40-128](), [numpy/lib/_arraysetops_impl.py:146-299](), [numpy/lib/_function_base_impl.py:10-37]()

### unique() Function

`unique()` is the most versatile set operation, finding unique elements in an array with optional auxiliary information.

**Function signature:**
```python
def unique(ar, return_index=False, return_inverse=False,
           return_counts=False, axis=None, *, equal_nan=True,
           sorted=True)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ar` | array_like | Required | Input array to process |
| `return_index` | bool | False | Return indices of first occurrences in original array |
| `return_inverse` | bool | False | Return indices to reconstruct original array |
| `return_counts` | bool | False | Return count of each unique value |
| `axis` | int or None | None | Axis to operate on (None flattens array) |
| `equal_nan` | bool | True | Treat NaN values as equal (collapse multiple NaNs) |
| `sorted` | bool | True | Return sorted unique values |

Sources: [numpy/lib/_arraysetops_impl.py:146-299](), [numpy/lib/tests/test_arraysetops.py:45-55]()

### Algorithm Selection in unique()

```mermaid
graph TD
    Input["Input array ar"]
    
    CheckAxis{"axis parameter<br/>specified?"}
    Flatten["Flatten to 1-D"]
    Reshape["Reshape along axis"]
    
    CheckSorted{"sorted=False?"}
    CheckHash{"String dtype OR<br/>special hash conditions?"}
    
    HashPath["Hash-based algorithm<br/>_unique_hash()"]
    SortPath["Sort-based algorithm<br/>_unique1d()"]
    
    CheckReturns{"return_index OR<br/>return_inverse OR<br/>return_counts?"}
    
    FallbackSort["Fall back to<br/>sort-based"]
    
    HashResult["Unordered unique values"]
    SortResult["Sorted unique values<br/>+ optional auxiliary arrays"]
    
    Input --> CheckAxis
    CheckAxis -->|None| Flatten
    CheckAxis -->|int| Reshape
    
    Flatten --> CheckSorted
    Reshape --> CheckSorted
    
    CheckSorted -->|No| SortPath
    CheckSorted -->|Yes| CheckHash
    
    CheckHash -->|No| SortPath
    CheckHash -->|Yes| CheckReturns
    
    CheckReturns -->|Yes| FallbackSort
    CheckReturns -->|No| HashPath
    
    FallbackSort --> SortPath
    HashPath --> HashResult
    SortPath --> SortResult
```

**Diagram: Algorithm Selection Flow in unique()**

Sources: [numpy/lib/_arraysetops_impl.py:292-332](), [numpy/lib/_arraysetops_impl.py:334-406]()

### Sort-Based Implementation

The traditional implementation uses sorting for $O(n \log n)$ performance:

1. **Preparation**: Convert input to array and optionally flatten.
2. **Sorting**: Use `np.argsort()` to get sorted indices.
3. **Identification**: Compare consecutive elements to find unique values.
4. **Auxiliary computation**: Calculate indices, inverse mapping, or counts if requested.

Sources: [numpy/lib/_arraysetops_impl.py:408-556]()

### Hash-Based Implementation

Introduced to provide $O(n)$ average-case performance for certain scenarios:

**Characteristics:**
- Uses C++ `std::unordered_set` implementation.
- Currently limited to string dtypes (byte strings and unicode).
- Only returns unique values (no auxiliary arrays).
- Values returned in arbitrary order.

**Activation conditions:**
1. `sorted=False` is specified.
2. No auxiliary returns requested (`return_index`, `return_inverse`, `return_counts` all `False`).
3. String dtype or nullable string dtype.

Sources: [numpy/lib/_arraysetops_impl.py:334-406](), [numpy/lib/tests/test_arraysetops.py:8-15]()

### intersect1d() Function

Computes the intersection of two 1-D arrays, returning elements present in both.

**Implementation strategy:**
1. If `assume_unique=False`, compute unique elements of both input arrays.
2. Concatenate the two arrays.
3. Use sorting and comparison to find elements that appear more than once.
4. When `return_indices=True`, uses `np.searchsorted()` to map back to original indices.

Sources: [numpy/lib/_arraysetops_impl.py:559-678](), [numpy/lib/tests/test_arraysetops.py:20-88]()

### isin() Function

Tests element-wise membership, returning a boolean array indicating which elements of the first array appear in the second.

**Algorithm selection:**
- **Sort method**: Sorts `test_elements` and uses `np.searchsorted()`.
- **Table method**: For integer arrays with a small range, uses a boolean lookup table for $O(1)$ access.

Sources: [numpy/lib/_arraysetops_impl.py:681-1031](), [numpy/lib/tests/test_arraysetops.py:217-250]()

### ediff1d() Function

Computes differences between consecutive elements of an array.

**Function signature:**
```python
def ediff1d(ary, to_end=None, to_begin=None)
```

**Algorithm:**
Computes `ary.flat[i+1] - ary.flat[i]`. It enforces "same_kind" casting rules for `to_begin` and `to_end` to prevent unsafe type conversions (e.g., casting `NaN` into an integer array).

Sources: [numpy/lib/_arraysetops_impl.py:36-128](), [numpy/lib/tests/test_arraysetops.py:128-180]()

## Index Generation Utilities

### Overview

NumPy provides utilities for generating index arrays and coordinate grids, primarily for advanced indexing and function evaluation over grids.

**Core functions:**
- `ix_()`: Construct open mesh from sequences for indexing.
- `mgrid`: Dense multi-dimensional mesh grid generator.
- `ogrid`: Open (sparse) mesh grid generator.
- `r_`: Row-wise concatenation with slicing syntax.
- `c_`: Column-wise concatenation.
- `ndenumerate`: Iterator yielding (index, value) pairs.
- `ndindex`: Iterator over N-dimensional indices.

Sources: [numpy/lib/tests/test_index_tricks.py:4-17](), [numpy/ma/extras.py:17-19]()

### Grid Generators (mgrid and ogrid)

Generate coordinate arrays for evaluating functions over regular grids using slice syntax.

- **mgrid**: Returns dense grids where every array is fully broadcast to the total shape.
- **ogrid**: Returns sparse (open) grids where each array has length 1 in all but one dimension.

Sources: [numpy/lib/tests/test_index_tricks.py:11-14](), [numpy/lib/tests/test_index_tricks.py:207-250]()

### Index Iterators

**ndindex**:
Iterates over all N-dimensional indices for a given shape.

**ndenumerate**:
Combines `ndindex` with array values, yielding `(index, value)` pairs. For `MaskedArray`, it yields values while respecting the mask.

Sources: [numpy/lib/tests/test_index_tricks.py:12-13](), [numpy/ma/extras.py:17-19]()

## Shape Manipulation Operations

### Splitting Operations

Functions for dividing arrays into multiple sub-arrays along specified axes.

| Function | Splits Along | Requires Equal Division |
|----------|--------------|------------------------|
| `split()` | Any axis | Yes |
| `array_split()` | Any axis | No |
| `hsplit()` | Axis 1 | Yes |
| `vsplit()` | Axis 0 | Yes |
| `dsplit()` | Axis 2 | Yes |

Sources: [numpy/lib/tests/test_shape_base.py:349-496](), [numpy/ma/extras.py:15-19]()

### Stacking Operations

Functions for combining arrays along new or existing axes.

- **column_stack()**: Stacks 1-D arrays as columns into a 2-D array.
- **dstack()**: Stacks arrays along the third axis (depth).
- **vstack() / hstack()**: Vertical and horizontal stacking.

Sources: [numpy/lib/tests/test_shape_base.py:499-563](), [numpy/ma/extras.py:12-19]()

### Dimension Manipulation

**expand_dims()**: Inserts new axis/axes of length 1.
**squeeze()**: Removes axes of length 1.

Sources: [numpy/lib/tests/test_shape_base.py:309-347](), [numpy/lib/tests/test_shape_base.py:656-673](), [numpy/ma/core.py:41-83]()

### apply_along_axis()

Applies a 1-D function along a specified axis of an N-D array. It automatically handles varying output shapes and preserves array subclasses (like `MaskedArray`).

Sources: [numpy/lib/tests/test_shape_base.py:136-300](), [numpy/ma/extras.py:30-31]()

## 2D Array Operations

### Diagonal and Triangle Operations

- **diag()**: Extracts a diagonal or constructs a diagonal matrix.
- **tril() / triu()**: Extract lower or upper triangular parts of an array.
- **eye()**: Creates an identity matrix or a matrix with ones on a specific diagonal.

Sources: [numpy/lib/tests/test_twodim_base.py:42-128](), [numpy/lib/tests/test_twodim_base.py:335-400](), [numpy/ma/core.py:60-83]()

### Flip and Rotation Operations

- **fliplr()**: Flips an array horizontally (left-right).
- **flipud()**: Flips an array vertically (up-down).
- **rot90()**: Rotates an array by 90 degrees in the plane specified by axes.

Sources: [numpy/lib/tests/test_function_base.py:27-39](), [numpy/lib/tests/test_function_base.py:85-117](), [numpy/lib/_function_base_impl.py:178-227]()

## Element Access Operations

### take_along_axis() and put_along_axis()

These functions are designed to work with indices generated by reduction functions like `argsort` or `argmax`.

- **take_along_axis()**: Extracts values from the input array at the specified indices.
- **put_along_axis()**: Places values into the input array at the specified indices.

Sources: [numpy/lib/tests/test_shape_base.py:40-134]()

## Nan-Aware Functions

NumPy provides a suite of functions that perform statistical reductions while ignoring `NaN` values. These are implemented in `numpy/lib/_nanfunctions_impl.py`.

**Key Nan-Aware Functions:**
- `nansum()`, `nanprod()`: Sum/Product ignoring NaNs.
- `nanmean()`, `nanmedian()`, `nanstd()`, `nanvar()`: Statistical averages/dispersion ignoring NaNs.
- `nanmin()`, `nanmax()`: Extremas ignoring NaNs.
- `nanargmin()`, `nanargmax()`: Indices of extremas ignoring NaNs.

**Internal Logic:**
Most nan-functions utilize `_replace_nan` to substitute `NaN` values with an identity element (e.g., 0 for sum, 1 for prod) or `_nan_mask` to identify non-nan indices before performing the core reduction.

Sources: [numpy/lib/_nanfunctions_impl.py:1-20](), [numpy/lib/tests/test_nanfunctions.py:46-62]()

## Masked Array Operations

The `numpy.ma` module provides masked versions of basic array operations that respect the `MaskedArray` mask.

```mermaid
graph TD
    subgraph "Masked Operation Pattern [numpy/ma/core.py]"
        MA_Call["ma.reshape() / ma.transpose()"]
        Data_Op["Perform operation on _data"]
        Mask_Op["Perform operation on _mask"]
        Combine["Reconstruct MaskedArray"]
    end
    
    MA_Call --> Data_Op
    MA_Call --> Mask_Op
    Data_Op --> Combine
    Mask_Op --> Combine
```

**Diagram: Masked Array Operation Pattern**

- **concatenate()**: Joins masked arrays while correctly merging their masks.
- **unique()**: Finds unique elements while treating masked values as a single entity or ignoring them.
- **filled()**: Returns a copy of the array with masked values replaced by a fill value.

Sources: [numpy/ma/core.py:51-85](), [numpy/ma/core.py:236-260](), [numpy/ma/extras.py:116-178]()

## Implementation Patterns

### Axis Handling for Multi-dimensional Arrays

For operations like `unique()` on a specific axis, NumPy moves the target axis to the front, reshapes the remaining dimensions into a single structured type, performs the 1-D operation, and then restores the original shape.

Sources: [numpy/lib/_arraysetops_impl.py:301-332]()

### NaN Handling in Sets

NumPy handles `NaN` values in set operations by ensuring they sort to the end of the array. The `equal_nan` parameter in `unique()` controls whether multiple `NaN` values are collapsed into one.

Sources: [numpy/lib/_arraysetops_impl.py:224-230](), [numpy/lib/tests/test_arraysetops.py:758-814]()

---

# Page: Support Modules

# Support Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/check-warnings/msvc-allowed-warnings.txt](.github/check-warnings/msvc-allowed-warnings.txt)
- [doc/postprocess.py](doc/postprocess.py)
- [numpy/__config__.py.in](numpy/__config__.py.in)
- [numpy/f2py/auxfuncs.py](numpy/f2py/auxfuncs.py)
- [numpy/f2py/capi_maps.py](numpy/f2py/capi_maps.py)
- [numpy/f2py/cb_rules.py](numpy/f2py/cb_rules.py)
- [numpy/f2py/cfuncs.py](numpy/f2py/cfuncs.py)
- [numpy/f2py/common_rules.py](numpy/f2py/common_rules.py)
- [numpy/f2py/crackfortran.py](numpy/f2py/crackfortran.py)
- [numpy/f2py/f2py2e.py](numpy/f2py/f2py2e.py)
- [numpy/f2py/f90mod_rules.py](numpy/f2py/f90mod_rules.py)
- [numpy/f2py/func2subr.py](numpy/f2py/func2subr.py)
- [numpy/f2py/rules.py](numpy/f2py/rules.py)
- [numpy/f2py/src/fortranobject.c](numpy/f2py/src/fortranobject.c)
- [numpy/f2py/src/fortranobject.h](numpy/f2py/src/fortranobject.h)
- [numpy/f2py/symbolic.py](numpy/f2py/symbolic.py)
- [numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c](numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c)
- [numpy/f2py/tests/src/inplace/foo.f](numpy/f2py/tests/src/inplace/foo.f)
- [numpy/f2py/tests/test_inplace.py](numpy/f2py/tests/test_inplace.py)
- [numpy/f2py/tests/test_symbolic.py](numpy/f2py/tests/test_symbolic.py)
- [numpy/f2py/use_rules.py](numpy/f2py/use_rules.py)
- [numpy/fft/_helper.py](numpy/fft/_helper.py)
- [numpy/fft/_pocketfft.py](numpy/fft/_pocketfft.py)
- [numpy/fft/_pocketfft_umath.cpp](numpy/fft/_pocketfft_umath.cpp)
- [numpy/fft/tests/test_pocketfft.py](numpy/fft/tests/test_pocketfft.py)
- [numpy/lib/_datasource.py](numpy/lib/_datasource.py)
- [numpy/lib/_iotools.py](numpy/lib/_iotools.py)
- [numpy/lib/_npyio_impl.py](numpy/lib/_npyio_impl.py)
- [numpy/lib/_polynomial_impl.py](numpy/lib/_polynomial_impl.py)
- [numpy/lib/format.py](numpy/lib/format.py)
- [numpy/lib/npyio.py](numpy/lib/npyio.py)
- [numpy/lib/recfunctions.py](numpy/lib/recfunctions.py)
- [numpy/lib/tests/test__datasource.py](numpy/lib/tests/test__datasource.py)
- [numpy/lib/tests/test__iotools.py](numpy/lib/tests/test__iotools.py)
- [numpy/lib/tests/test_format.py](numpy/lib/tests/test_format.py)
- [numpy/lib/tests/test_io.py](numpy/lib/tests/test_io.py)
- [numpy/lib/tests/test_loadtxt.py](numpy/lib/tests/test_loadtxt.py)
- [numpy/lib/tests/test_recfunctions.py](numpy/lib/tests/test_recfunctions.py)
- [numpy/lib/tests/test_utils.py](numpy/lib/tests/test_utils.py)
- [numpy/random/_bounded_integers.pxd.in](numpy/random/_bounded_integers.pxd.in)
- [numpy/random/_bounded_integers.pyx.in](numpy/random/_bounded_integers.pyx.in)
- [numpy/random/_common.pxd](numpy/random/_common.pxd)
- [numpy/random/_common.pyx](numpy/random/_common.pyx)
- [numpy/random/_generator.pyx](numpy/random/_generator.pyx)
- [numpy/random/bit_generator.pxd](numpy/random/bit_generator.pxd)
- [numpy/random/bit_generator.pyx](numpy/random/bit_generator.pyx)
- [numpy/random/include/legacy-distributions.h](numpy/random/include/legacy-distributions.h)
- [numpy/random/mtrand.pyx](numpy/random/mtrand.pyx)
- [numpy/random/src/distributions/distributions.c](numpy/random/src/distributions/distributions.c)
- [numpy/random/src/distributions/random_hypergeometric.c](numpy/random/src/distributions/random_hypergeometric.c)
- [numpy/random/src/legacy/legacy-distributions.c](numpy/random/src/legacy/legacy-distributions.c)
- [numpy/random/tests/test_generator_mt19937.py](numpy/random/tests/test_generator_mt19937.py)
- [numpy/random/tests/test_generator_mt19937_regressions.py](numpy/random/tests/test_generator_mt19937_regressions.py)
- [numpy/random/tests/test_random.py](numpy/random/tests/test_random.py)
- [numpy/random/tests/test_randomstate.py](numpy/random/tests/test_randomstate.py)
- [numpy/random/tests/test_randomstate_regression.py](numpy/random/tests/test_randomstate_regression.py)
- [numpy/random/tests/test_regression.py](numpy/random/tests/test_regression.py)
- [numpy/random/tests/test_seed_sequence.py](numpy/random/tests/test_seed_sequence.py)

</details>



NumPy provides several additional modules beyond its core array implementation and mathematical functions. These support modules extend NumPy with specialized functionality for input/output operations, random number generation, Fortran code interfacing, Fast Fourier Transforms (FFT), and polynomial arithmetic.

For information about the core array implementation, see [Core Array Implementation](#2), and for array operations and mathematical functions, see [Array Operations and Mathematical Functions](#3).

## Overview of Support Modules

NumPy's support modules provide additional capabilities that complement the core array functionality:

1.  **Input/Output Operations** - Tools for saving and loading arrays in binary and text formats.
2.  **Random Number Generation** - Modern and legacy facilities for stochastic simulations.
3.  **Fortran Interfacing (F2PY)** - Bridge for calling Fortran routines from Python.
4.  **FFT and Polynomials** - Specialized mathematical domains for signal processing and algebra.

Title: Support Module Architecture
```mermaid
graph TD
    subgraph "NumPy Support Modules"
        io["I/O Operations
            - Binary .npy/.npz
            - Text loadtxt/genfromtxt"]
        random["Random Number Generation
                - BitGenerators
                - Distributions"]
        f2py["F2PY
              - Fortran Wrapping
              - Extension Building"]  
        math_ext["FFT & Polynomials
                 - PocketFFT
                 - Polynomial Classes"]
    end
    
    core["Core NumPy Array"]
    
    core --> io
    core --> random
    core --> f2py
    core --> math_ext
```

Sources: [numpy/lib/npyio.py:1-2](), [numpy/random/_generator.pyx:142-158](), [numpy/f2py/f2py2e.py:1-30](), [numpy/lib/recfunctions.py:1-24]()

## Input/Output Operations

NumPy provides a comprehensive set of functions for saving and loading array data. The primary binary formats are `.npy` (single array) and `.npz` (zipped archive of multiple arrays).

### Key I/O Capabilities

| Function | Purpose | File Path |
| :--- | :--- | :--- |
| `save`, `savez` | Save arrays to binary `.npy` or `.npz` | [numpy/lib/tests/test_io.py:192-202]() |
| `load` | Load arrays from binary files | [numpy/lib/tests/test_io.py:122-122]() |
| `NpzFile` | Interface for loading multiple arrays from `.npz` | [numpy/lib/_npyio_impl.py:1-2]() |
| `DataSource` | Transparently load local or remote files | [numpy/lib/_npyio_impl.py:1-2]() |

The `NpzFile` class acts as a lazy-loading dictionary for `.npz` archives [numpy/lib/npyio.py:1-1](). For complex structured data, `numpy.lib.recfunctions` provides utilities like `recursive_fill_fields` and `get_names` [numpy/lib/recfunctions.py:32-133]() to manipulate array schemas.

For details, see [Input/Output Operations](#4.1).

Sources: [numpy/lib/npyio.py:1-2](), [numpy/lib/format.py:1-24](), [numpy/lib/recfunctions.py:1-24](), [numpy/lib/tests/test_io.py:85-132]()

## Random Number Generation

The `numpy.random` module uses a tiered architecture separating the generation of random bits from the transformation into probability distributions.

### Modern Infrastructure
The modern interface centers on the `Generator` class [numpy/random/_generator.pyx:142-189](), which is initialized with a `BitGenerator` such as `PCG64` [numpy/random/_generator.pyx:23-23]().

Title: Random Generation Data Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        Seed["SeedSequence"] --> BG["PCG64 (BitGenerator)"]
        BG --> Gen["Generator"]
        Gen --> Dist["standard_normal()"]
    end
    subgraph "Natural Language Space"
        S["Entropy Source"] --> Algo["Core Algorithm"]
        Algo --> User["User Interface"]
        User --> Out["Random Values"]
    end
    Gen -.-> User
    BG -.-> Algo
```

### Legacy Support
The `RandomState` class [numpy/random/mtrand.pyx:121-156]() provides backward compatibility for the legacy Mersenne Twister (`MT19937`) implementation [numpy/random/mtrand.pyx:19-19]().

For details, see [Random Number Generation](#4.2).

Sources: [numpy/random/_generator.pyx:142-205](), [numpy/random/mtrand.pyx:121-160](), [numpy/random/tests/test_random.py:19-57]()

## Fortran to Python Interface (F2PY)

F2PY is a build tool and library for creating Python C/API extensions from Fortran code. It "cracks" Fortran source files to determine signatures and generates wrapper code.

### Core Components
*   **crackfortran**: Scans Fortran code to extract declarations into a dictionary structure known as a `postlist` [numpy/f2py/crackfortran.py:33-41]().
*   **rules**: Defines how Fortran types map to C/API calls and generates the module body [numpy/f2py/rules.py:162-240]().
*   **f2py2e**: The main entry point for the command-line tool, orchestrating the conversion and build backends [numpy/f2py/f2py2e.py:40-125]().

Title: F2PY Transformation Pipeline
```mermaid
flowchart TD
    F["Fortran Source (.f90/.f77)"] --> Crack["crackfortran.py"]
    Crack --> Sign["Signature (.pyf)"]
    Sign --> Rules["rules.py / cfuncs.py"]
    Rules --> C["C Wrapper (.c)"]
    C --> Mod["Python Extension (.so/.pyd)"]
```

For details, see [Fortran to Python Interface (F2PY)](#4.3).

Sources: [numpy/f2py/f2py2e.py:1-30](), [numpy/f2py/crackfortran.py:1-138](), [numpy/f2py/rules.py:1-48](), [numpy/f2py/cfuncs.py:32-51]()

## FFT and Polynomial Modules

These modules provide specialized mathematical tools that leverage the core array system for high-performance computing.

### Fast Fourier Transform (FFT)
NumPy includes an FFT implementation based on `pocketfft` [numpy/fft/_pocketfft.py:1-10](). It provides functions for 1D and n-dimensional discrete Fourier transforms, utilizing a C++ backend for performance [numpy/fft/_pocketfft_umath.cpp:1-20]().

### Polynomial Package
The `numpy.polynomial` package provides a class-based interface for various polynomial series. This infrastructure is defined in `_polybase.py` and implemented across specific series:
*   `Polynomial`: Standard power series.
*   `Chebyshev`: Chebyshev T-series.
*   `Legendre`, `Hermite`, `Laguerre`: Classical orthogonal polynomials.

These classes handle domain scaling and numerical stability more robustly than the legacy `poly1d` interface [numpy/lib/_polynomial_impl.py:1-30]().

For details, see [FFT and Polynomial Modules](#4.4).

Sources: [numpy/fft/_pocketfft.py:1-20](), [numpy/fft/_pocketfft_umath.cpp:1-20](), [numpy/lib/_polynomial_impl.py:1-50]()

---

# Page: Input/Output Operations

# Input/Output Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [numpy/f2py/symbolic.pyi](numpy/f2py/symbolic.pyi)
- [numpy/lib/_arrayterator_impl.pyi](numpy/lib/_arrayterator_impl.pyi)
- [numpy/lib/_datasource.py](numpy/lib/_datasource.py)
- [numpy/lib/_index_tricks_impl.pyi](numpy/lib/_index_tricks_impl.pyi)
- [numpy/lib/_iotools.py](numpy/lib/_iotools.py)
- [numpy/lib/_npyio_impl.py](numpy/lib/_npyio_impl.py)
- [numpy/lib/_npyio_impl.pyi](numpy/lib/_npyio_impl.pyi)
- [numpy/lib/_polynomial_impl.py](numpy/lib/_polynomial_impl.py)
- [numpy/lib/_polynomial_impl.pyi](numpy/lib/_polynomial_impl.pyi)
- [numpy/lib/_user_array_impl.pyi](numpy/lib/_user_array_impl.pyi)
- [numpy/lib/_version.pyi](numpy/lib/_version.pyi)
- [numpy/lib/format.py](numpy/lib/format.py)
- [numpy/lib/format.pyi](numpy/lib/format.pyi)
- [numpy/lib/mixins.pyi](numpy/lib/mixins.pyi)
- [numpy/lib/npyio.py](numpy/lib/npyio.py)
- [numpy/lib/recfunctions.py](numpy/lib/recfunctions.py)
- [numpy/lib/scimath.pyi](numpy/lib/scimath.pyi)
- [numpy/lib/tests/test__datasource.py](numpy/lib/tests/test__datasource.py)
- [numpy/lib/tests/test__iotools.py](numpy/lib/tests/test__iotools.py)
- [numpy/lib/tests/test_format.py](numpy/lib/tests/test_format.py)
- [numpy/lib/tests/test_io.py](numpy/lib/tests/test_io.py)
- [numpy/lib/tests/test_loadtxt.py](numpy/lib/tests/test_loadtxt.py)
- [numpy/lib/tests/test_recfunctions.py](numpy/lib/tests/test_recfunctions.py)
- [numpy/lib/tests/test_utils.py](numpy/lib/tests/test_utils.py)
- [numpy/ma/extras.pyi](numpy/ma/extras.pyi)
- [numpy/ma/mrecords.pyi](numpy/ma/mrecords.pyi)
- [numpy/typing/tests/data/fail/index_tricks.pyi](numpy/typing/tests/data/fail/index_tricks.pyi)
- [numpy/typing/tests/data/fail/modules.pyi](numpy/typing/tests/data/fail/modules.pyi)
- [numpy/typing/tests/data/fail/npyio.pyi](numpy/typing/tests/data/fail/npyio.pyi)
- [numpy/typing/tests/data/reveal/arrayterator.pyi](numpy/typing/tests/data/reveal/arrayterator.pyi)
- [numpy/typing/tests/data/reveal/index_tricks.pyi](numpy/typing/tests/data/reveal/index_tricks.pyi)
- [numpy/typing/tests/data/reveal/stride_tricks.pyi](numpy/typing/tests/data/reveal/stride_tricks.pyi)

</details>



## Purpose and Scope

This page documents NumPy's input/output (I/O) subsystem for reading and writing array data. The I/O module provides high-performance functionality for binary persistence, text file parsing, and structured array manipulation.

Key capabilities include:
- **Binary persistence**: Native `.npy` (single array) and `.npz` (zipped multi-array) formats.
- **Text file handling**: Fast C-backed reading with `loadtxt` and flexible parsing with `genfromtxt`.
- **Structured array manipulation**: Utilities in `recfunctions` for joining, merging, and modifying structured dtypes.
- **Remote file access**: `DataSource` abstraction for transparently handling local, remote (HTTP/FTP), and compressed files.

---

## Module Organization

The I/O functionality is distributed across public APIs and internal implementation modules in `numpy.lib`.

```mermaid
graph TB
    subgraph "Public API Space"
        npyio["numpy.lib.npyio"]
        format["numpy.lib.format"]
        recfunctions["numpy.lib.recfunctions"]
    end
    
    subgraph "Implementation Space"
        npyio_impl["numpy.lib._npyio_impl"]
        format_impl["numpy.lib._format_impl"]
        iotools["numpy.lib._iotools"]
        datasource["numpy.lib._datasource"]
    end
    
    subgraph "Code Entities"
        save["save()"]
        load["load()"]
        savez["savez()"]
        loadtxt["loadtxt()"]
        genfromtxt["genfromtxt()"]
        NpzFile["class NpzFile"]
        LineSplitter["class LineSplitter"]
    end
    
    npyio --> npyio_impl
    format --> format_impl
    
    npyio_impl --> save
    npyio_impl --> load
    npyio_impl --> savez
    npyio_impl --> loadtxt
    npyio_impl --> genfromtxt
    
    npyio_impl --> NpzFile
    npyio_impl --> iotools
    npyio_impl --> datasource
    
    iotools --> LineSplitter
```

**Sources:** [numpy/lib/npyio.py:1-2](), [numpy/lib/format.py:1-25](), [numpy/lib/_npyio_impl.py:40-43](), [numpy/lib/recfunctions.py:16-24]()

---

## Binary I/O Operations

### NPY Format (Single Arrays)
The `.npy` format is the fundamental binary format for NumPy. It stores all the information (shape, dtype, byte order) required to reconstruct an `ndarray` exactly, even on machines with different architectures.

**Format Structure:**
1. **Magic String**: `\x93NUMPY` [numpy/lib/format.py:7]().
2. **Version**: Major and minor version bytes [numpy/lib/format.py:15]().
3. **Header Length**: 2 bytes (v1.0) or 4 bytes (v2.0+) [numpy/lib/format.py:22-23]().
4. **Header**: A Python dictionary string containing `descr`, `fortran_order`, and `shape` [numpy/lib/tests/test_format.py:116-121]().
5. **Data**: Raw binary data aligned to 64-byte boundaries [numpy/lib/format.py:2]().

**Security and Constraints:**
- **`allow_pickle`**: A security parameter that defaults to `False`. If `True`, it allows loading object arrays saved using Python's `pickle` module, which can execute arbitrary code [numpy/lib/_npyio_impl.py:142-144]().
- **`max_header_size`**: Limits the size of the header to prevent memory exhaustion or security exploits during `ast.literal_eval()` [numpy/lib/_npyio_impl.py:148-151]().

**Sources:** [numpy/lib/format.py:1-25](), [numpy/lib/tests/test_format.py:87-110](), [numpy/lib/_npyio_impl.py:25-38]()

### NPZ Format (Multiple Arrays)
The `.npz` format is a ZIP archive containing multiple `.npy` files.

```mermaid
sequenceDiagram
    participant User
    participant np as numpy.savez
    participant ZF as zipfile.ZipFile
    participant NPY as numpy.save
    
    User->>np: savez("data.npz", a=arr1, b=arr2)
    np->>ZF: Open archive with allowZip64=True
    np->>NPY: Write "a.npy" into ZIP
    np->>NPY: Write "b.npy" into ZIP
    ZF->>User: Close and return .npz file
```

**Lazy Loading with `NpzFile`**:
When `np.load()` is called on an `.npz` file, it returns an `NpzFile` instance [numpy/lib/_npyio_impl.py:116](). This object provides:
- **Lazy loading**: Arrays are only loaded from the ZIP when accessed via `__getitem__` or the `.f` attribute [numpy/lib/_npyio_impl.py:127-132]().
- **BagObj**: The `.f` attribute uses `BagObj` to map attribute lookups to dictionary keys [numpy/lib/_npyio_impl.py:50-80]().

**Sources:** [numpy/lib/_npyio_impl.py:116-215](), [numpy/lib/tests/test_io.py:200-214](), [numpy/lib/_npyio_impl.py:50-98]()

---

## Text I/O Operations

### loadtxt vs genfromtxt
NumPy provides two primary functions for reading text data, serving different complexity requirements.

| Feature | `loadtxt` | `genfromtxt` |
| :--- | :--- | :--- |
| **Backend** | Optimized C-based parser [numpy/lib/tests/test_loadtxt.py:2-3]() | Python-based flexible parser |
| **Missing Data** | Raises error | Handles via `missing_values` / `filling_values` |
| **Dtype Detection** | Manual (defaults to float) | Automatic if `dtype=None` |
| **Performance** | Very High | Moderate |
| **Structured Arrays** | Supported [numpy/lib/tests/test_loadtxt.py:82-90]() | Full support with naming [numpy/lib/_iotools.py:229-235]() |

**Sources:** [numpy/lib/_npyio_impl.py:41-43](), [numpy/lib/tests/test_loadtxt.py:1-10](), [numpy/lib/_iotools.py:229-245]()

### I/O Tools and Parsing
Internal tools in `_iotools.py` manage the complexities of text parsing.

1. **LineSplitter**: Handles different delimiter types including character-based (comma, tab), fixed-width, and variable-width [numpy/lib/_iotools.py:133-147]().
2. **StringConverter**: Manages type "upgrading". It attempts to convert strings into increasingly complex types (bool -> int -> float -> complex -> str) until a match is found [numpy/lib/_iotools.py:452-460]().
3. **NameValidator**: Cleans and validates column names for structured arrays, handling case sensitivity and reserved keywords [numpy/lib/_iotools.py:229-245]().

**Sources:** [numpy/lib/_iotools.py:133-227](), [numpy/lib/tests/test__iotools.py:18-103]()

---

## Structured Array Manipulation

The `recfunctions` module provides a suite of utilities to manipulate structured arrays, which are not easily handled by standard ndarray operations.

```mermaid
graph LR
    subgraph "Structure Modification"
        append["append_fields()"]
        drop["drop_fields()"]
        rename["rename_fields()"]
    end
    
    subgraph "Data Integration"
        join["join_by()"]
        merge["merge_arrays()"]
        stack["stack_arrays()"]
    end
    
    subgraph "Format Conversion"
        s2u["structured_to_unstructured()"]
        u2s["unstructured_to_structured()"]
        repack["repack_fields()"]
    end
    
    append --> repack
    drop --> repack
```

**Key Operations:**
- **`drop_fields`**: Returns a new array with specific fields removed, supporting nested structures [numpy/lib/recfunctions.py:169-181]().
- **`recursive_fill_fields`**: Fills fields from one structured array into another, correctly traversing nested dtypes [numpy/lib/recfunctions.py:32-57]().
- **`structured_to_unstructured`**: Converts a structured array into a standard ndarray by finding a common type, often used for mathematical operations on records [numpy/lib/recfunctions.py:23-24]().
- **`flatten_descr`**: Flattens a nested structured data-type description into a flat tuple of name/dtype pairs [numpy/lib/recfunctions.py:169-181]().

**Sources:** [numpy/lib/recfunctions.py:1-24](), [numpy/lib/tests/test_recfunctions.py:73-104](), [numpy/lib/recfunctions.py:169-193]()

---

## DataSource: Unified File Access

`DataSource` abstracts the location and compression of files.

**Key Logic Flow:**
1. **Identification**: Determines if a path is a local file or a URL [numpy/lib/_datasource.py:12-15]().
2. **Transport**: Downloads remote files to a local `destpath` cache [numpy/lib/_datasource.py:196-210]().
3. **Decompression**: Detects file extensions (`.gz`, `.bz2`, `.xz`, `.lzma`) and uses appropriate openers from `_FileOpeners` [numpy/lib/_datasource.py:72-82]().

```mermaid
graph TD
    Input["Path/URL String"] --> DS["DataSource.open()"]
    DS --> IsURL{"Is URL?"}
    IsURL -- Yes --> Download["Download to Cache"]
    IsURL -- No --> IsCompressed{"Is Compressed?"}
    Download --> IsCompressed
    IsCompressed -- Yes --> OpenComp["Opener (gzip/bz2/lzma)"]
    IsCompressed -- No --> OpenStd["Standard open()"]
    OpenComp --> Handle["File Handle"]
    OpenStd --> Handle
```

**Sources:** [numpy/lib/_datasource.py:72-152](), [numpy/lib/_datasource.py:196-225](), [numpy/lib/tests/test__datasource.py:1-20]()

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/check-warnings/msvc-allowed-warnings.txt](.github/check-warnings/msvc-allowed-warnings.txt)
- [doc/source/reference/random/bit_generators/index.rst](doc/source/reference/random/bit_generators/index.rst)
- [doc/source/reference/random/bit_generators/mt19937.rst](doc/source/reference/random/bit_generators/mt19937.rst)
- [doc/source/reference/random/bit_generators/pcg64.rst](doc/source/reference/random/bit_generators/pcg64.rst)
- [doc/source/reference/random/bit_generators/philox.rst](doc/source/reference/random/bit_generators/philox.rst)
- [doc/source/reference/random/bit_generators/sfc64.rst](doc/source/reference/random/bit_generators/sfc64.rst)
- [doc/source/reference/random/compatibility.rst](doc/source/reference/random/compatibility.rst)
- [doc/source/reference/random/index.rst](doc/source/reference/random/index.rst)
- [doc/source/reference/random/legacy.rst](doc/source/reference/random/legacy.rst)
- [doc/source/reference/random/multithreading.rst](doc/source/reference/random/multithreading.rst)
- [doc/source/reference/random/new-or-different.rst](doc/source/reference/random/new-or-different.rst)
- [doc/source/reference/random/parallel.rst](doc/source/reference/random/parallel.rst)
- [doc/source/reference/random/performance.py](doc/source/reference/random/performance.py)
- [doc/source/reference/random/performance.rst](doc/source/reference/random/performance.rst)
- [numpy/random/__init__.py](numpy/random/__init__.py)
- [numpy/random/_bounded_integers.pxd.in](numpy/random/_bounded_integers.pxd.in)
- [numpy/random/_bounded_integers.pyx.in](numpy/random/_bounded_integers.pyx.in)
- [numpy/random/_common.pxd](numpy/random/_common.pxd)
- [numpy/random/_common.pyx](numpy/random/_common.pyx)
- [numpy/random/_generator.pyi](numpy/random/_generator.pyi)
- [numpy/random/_generator.pyx](numpy/random/_generator.pyx)
- [numpy/random/_mt19937.pyi](numpy/random/_mt19937.pyi)
- [numpy/random/_mt19937.pyx](numpy/random/_mt19937.pyx)
- [numpy/random/_pcg64.pyi](numpy/random/_pcg64.pyi)
- [numpy/random/_pcg64.pyx](numpy/random/_pcg64.pyx)
- [numpy/random/_philox.pyi](numpy/random/_philox.pyi)
- [numpy/random/_philox.pyx](numpy/random/_philox.pyx)
- [numpy/random/_pickle.py](numpy/random/_pickle.py)
- [numpy/random/_sfc64.pyi](numpy/random/_sfc64.pyi)
- [numpy/random/_sfc64.pyx](numpy/random/_sfc64.pyx)
- [numpy/random/bit_generator.pxd](numpy/random/bit_generator.pxd)
- [numpy/random/bit_generator.pyi](numpy/random/bit_generator.pyi)
- [numpy/random/bit_generator.pyx](numpy/random/bit_generator.pyx)
- [numpy/random/include/legacy-distributions.h](numpy/random/include/legacy-distributions.h)
- [numpy/random/mtrand.pyi](numpy/random/mtrand.pyi)
- [numpy/random/mtrand.pyx](numpy/random/mtrand.pyx)
- [numpy/random/src/distributions/distributions.c](numpy/random/src/distributions/distributions.c)
- [numpy/random/src/legacy/legacy-distributions.c](numpy/random/src/legacy/legacy-distributions.c)
- [numpy/random/tests/test_direct.py](numpy/random/tests/test_direct.py)
- [numpy/random/tests/test_generator_mt19937.py](numpy/random/tests/test_generator_mt19937.py)
- [numpy/random/tests/test_generator_mt19937_regressions.py](numpy/random/tests/test_generator_mt19937_regressions.py)
- [numpy/random/tests/test_random.py](numpy/random/tests/test_random.py)
- [numpy/random/tests/test_randomstate.py](numpy/random/tests/test_randomstate.py)
- [numpy/random/tests/test_randomstate_regression.py](numpy/random/tests/test_randomstate_regression.py)
- [numpy/random/tests/test_regression.py](numpy/random/tests/test_regression.py)
- [numpy/random/tests/test_seed_sequence.py](numpy/random/tests/test_seed_sequence.py)
- [numpy/random/tests/test_smoke.py](numpy/random/tests/test_smoke.py)
- [numpy/typing/tests/data/pass/random.py](numpy/typing/tests/data/pass/random.py)
- [numpy/typing/tests/data/reveal/random.pyi](numpy/typing/tests/data/reveal/random.pyi)

</details>



NumPy provides a robust and flexible system for generating random numbers with various probability distributions. This document explains the architecture and implementation details of NumPy's random number generation system.

## Overview of Random Number Generation System

NumPy's random number generation system consists of several key components with a clear separation of concerns:

1.  **BitGenerator**: Core random bit source that generates raw random bits.
2.  **SeedSequence**: Manages entropy and seeding for reproducible random streams.
3.  **Generator**: High-level interface providing various probability distributions.
4.  **Legacy RandomState**: Older API maintained for backward compatibility.

The system follows an object-oriented design where components are loosely coupled, allowing flexibility in implementation and usage. The modern interface, introduced in NumPy 1.17, separates the generation of random bits from the transformation into specific distributions.

### System Architecture: Code Entities

The following diagram maps the natural language concepts to the specific classes and functions implemented in the codebase.

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "User Interface (Python)"
        default_rng["default_rng()"]
        Generator["class Generator (numpy/random/_generator.pyx)"]
        RandomState["class RandomState (numpy/random/mtrand.pyx)"]
    end
    
    subgraph "Bit Sources (Cython/C)"
        BitGenerator["class BitGenerator (numpy/random/bit_generator.pyx)"]
        PCG64["class PCG64 (numpy/random/_pcg64.pyx)"]
        MT19937["class MT19937 (numpy/random/_mt19937.pyx)"]
        SFC64["class SFC64 (numpy/random/_sfc64.pyx)"]
        Philox["class Philox (numpy/random/_philox.pyx)"]
    end
    
    subgraph "Seeding Infrastructure"
        SeedSequence["class SeedSequence (numpy/random/bit_generator.pyx)"]
        ISeedSequence["class ISeedSequence (numpy/random/bit_generator.pyx)"]
    end

    default_rng --> Generator
    Generator --> BitGenerator
    RandomState --> MT19937
    
    BitGenerator <|-- PCG64
    BitGenerator <|-- MT19937
    BitGenerator <|-- SFC64
    BitGenerator <|-- Philox
    
    SeedSequence -- "seeds" --> BitGenerator
    ISeedSequence <|-- SeedSequence
```
Sources: [numpy/random/_generator.pyx:142-195](), [numpy/random/bit_generator.pyx:50-51](), [numpy/random/mtrand.pyx:121-189](), [doc/source/reference/random/index.rst:103-137]()

## Data Flow in Random Number Generation

Data flows from an entropy source through a seeding mechanism into a bit generator, which then feeds raw bits to the distribution methods in `Generator`.

```mermaid
flowchart LR
    subgraph "Entropy"
        S["User Seed (int/array)"]
    end
    
    subgraph "Initialization"
        SS["SeedSequence (numpy/random/bit_generator.pyx)"]
        BG["BitGenerator State (bitgen_t)"]
    end
    
    subgraph "Generation"
        GEN["Generator Instance"]
        DIST["Distribution Logic (numpy/random/src/distributions/distributions.c)"]
    end
    
    S --> SS
    SS -- "generate_state()" --> BG
    BG -- "next_uint64 / next_double" --> DIST
    GEN -- "calls" --> DIST
    DIST -- "returns" --> Result["ndarray"]
```
Sources: [numpy/random/bit_generator.pyx:178-195](), [numpy/random/_generator.pyx:196-220](), [numpy/random/src/distributions/distributions.c:12-30]()

## Key Components

### BitGenerator

`BitGenerator` is the base class for objects that produce a stream of random bits. It manages the internal state of the PRNG algorithm.

| BitGenerator | Algorithm | Description |
| :--- | :--- | :--- |
| `PCG64` | PCG-XSL-RR | Current default; fast with excellent statistical properties [numpy/random/_pcg64.pyx:1-20](). |
| `MT19937` | Mersenne Twister | Legacy algorithm used by `RandomState` [numpy/random/mtrand.pyx:19-20](). |
| `Philox` | Counter-based | Designed for parallel generation via unique keys [numpy/random/_philox.pyx:1-20](). |
| `SFC64` | Small Fast Counter | Highly optimized for speed and simplicity [numpy/random/_sfc64.pyx:1-20](). |

BitGenerators expose a `capsule` containing a pointer to a `bitgen_t` struct, which allows C-level access to the bit stream [numpy/random/_generator.pyx:199-206]().

### SeedSequence

`SeedSequence` implements a sophisticated algorithm (based on Melissa O'Neill's `std::seed_seq`) to transform user-provided entropy into high-quality initial states for BitGenerators [numpy/random/bit_generator.pyx:3-15]().

Key capabilities:
*   **Mixing**: Combines multiple seed inputs into a single pool using `hashmix` and `mix` functions [numpy/random/bit_generator.pyx:151-163]().
*   **Coercion**: Handles strings, integers, and sequences to create a consistent `uint32` array [numpy/random/bit_generator.pyx:80-148]().
*   **Spawning**: Creates independent `SeedSequence` instances for parallel streams via `spawn()` [numpy/random/bit_generator.pyx:210-234]().
*   **State Generation**: Provides `generate_state(n_words)` to populate BitGenerator internal arrays [numpy/random/bit_generator.pyx:178-195]().

### Generator

The `Generator` class is the primary interface for users. It provides methods for sampling from a wide range of distributions.

*   **Construction**: Recommended via `numpy.random.default_rng(seed)` which initializes a `PCG64` BitGenerator by default [doc/source/reference/random/index.rst:17-24]().
*   **Methods**: Includes `integers`, `random`, `standard_normal`, `binomial`, etc. [numpy/random/_generator.pyi:43-150]().
*   **Internal State**: Stores the `bitgen_t` pointer for fast access to raw bit functions [numpy/random/_generator.pyx:191-192]().

Sources: [numpy/random/_generator.pyx:142-195](), [numpy/random/bit_generator.pyx:35-51]()

## Legacy RandomState

`RandomState` is the legacy container for the Mersenne Twister (`MT19937`) generator. It is effectively frozen to ensure bit-stream compatibility for old code [numpy/random/mtrand.pyx:137-145]().

| Feature | `RandomState` (Legacy) | `Generator` (Modern) |
| :--- | :--- | :--- |
| **Default Algorithm** | `MT19937` | `PCG64` |
| **Bit Stream Compatibility** | Guaranteed | Not guaranteed across versions |
| **Parallelism** | Limited | Native via `spawn()` and `SeedSequence` |
| **Integer Sampling** | `randint` | `integers` |

Sources: [numpy/random/mtrand.pyx:121-189](), [doc/source/reference/random/index.rst:132-137]()

## Distribution Implementation Architecture

NumPy uses a multi-layered approach to distribution generation, combining high-level Python/Cython logic with low-level C implementations for performance.

**Distribution Execution Flow**
```mermaid
graph TD
    subgraph "Python/Cython Layer (numpy/random/_generator.pyx)"
        UserCall["rng.standard_normal(size=100)"]
        Val["Parameter Validation (_common.pyx)"]
        Loop["Loop over 'size'"]
    end
    
    subgraph "C Layer (numpy/random/src/distributions/distributions.c)"
        DistC["random_standard_normal()"]
        Ziggurat["Ziggurat Algorithm"]
    end
    
    subgraph "Bit Stream (bitgen_t)"
        Next64["bitgen_state->next_uint64()"]
    end

    UserCall --> Val
    Val --> Loop
    Loop --> DistC
    DistC --> Ziggurat
    Ziggurat --> Next64
```

### Key Algorithms in C
*   **Standard Normal**: Implemented using the **Ziggurat algorithm** for speed, with a fallback for the tail of the distribution [numpy/random/src/distributions/distributions.c:137-170]().
*   **Standard Exponential**: Also utilizes the Ziggurat method [numpy/random/src/distributions/distributions.c:60-73]().
*   **Gamma**: Uses the Marsaglia and Tsang method for `shape >= 1` and a modified version for `shape < 1` [numpy/random/src/distributions/distributions.c:220-264]().
*   **Binomial**: Implements multiple algorithms including the BTPE (Binomial Triangle Posterior Enumeration) for large parameters [numpy/random/mtrand.pyx:90-91]().

Sources: [numpy/random/src/distributions/distributions.c:1-264](), [numpy/random/_generator.pyx:16-31]()

## Parallel Random Number Generation

NumPy supports parallel RNG via several mechanisms, primarily centered around `SeedSequence`.

1.  **Spawning**: The `spawn(n_children)` method creates independent child `SeedSequence` instances from a parent [numpy/random/bit_generator.pyx:210-234]().
2.  **Generator Spawning**: `Generator.spawn(n_children)` creates multiple `Generator` instances with independent bit generators derived from the parent [numpy/random/_generator.pyx:218992-218992]().
3.  **Jump-Ahead**: `MT19937` supports jumping the state forward by a large number of steps (e.g., $2^{128}$) to create non-overlapping segments [numpy/random/tests/test_generator_mt19937.py:26-45]().

Sources: [numpy/random/bit_generator.pyx:210-234](), [doc/source/reference/random/index.rst:139-151]()

## Implementation Details

### Bounded Integers
Sampling integers within a range `[low, high)` requires avoiding modulo bias. NumPy implements specialized `_rand_int32`, `_rand_uint64`, etc., to efficiently generate unbiased bounded integers [numpy/random/_generator.pyx:20-22]().

### C API and Capsules
The `BitGenerator` exposes its internal C structure via a `PyCapsule` named `"BitGenerator"`. This allows other C-extensions to access the raw bit stream without Python overhead [numpy/random/_generator.pyx:133-139]().

```c
// bitgen_t structure definition (simplified)
typedef struct bitgen {
  void *state;
  uint64_t (*next_uint64)(void *st);
  uint32_t (*next_uint32)(void *st);
  double (*next_double)(void *st);
  uint64_t (*next_raw)(void *st);
} bitgen_t;
```
Sources: [numpy/random/_generator.pyx:191-206](), [numpy/random/bit_generator.pyx:43-49](), [numpy/random/_common.pyx:107-140]()

---

# Page: Fortran to Python Interface (F2PY)

# Fortran to Python Interface (F2PY)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/neps/scope.rst](doc/neps/scope.rst)
- [doc/source/f2py/buildtools/cmake.rst](doc/source/f2py/buildtools/cmake.rst)
- [doc/source/f2py/buildtools/distutils-to-meson.rst](doc/source/f2py/buildtools/distutils-to-meson.rst)
- [doc/source/f2py/buildtools/index.rst](doc/source/f2py/buildtools/index.rst)
- [doc/source/f2py/buildtools/meson.rst](doc/source/f2py/buildtools/meson.rst)
- [doc/source/f2py/buildtools/skbuild.rst](doc/source/f2py/buildtools/skbuild.rst)
- [doc/source/f2py/code/CMakeLists.txt](doc/source/f2py/code/CMakeLists.txt)
- [doc/source/f2py/code/CMakeLists_skbuild.txt](doc/source/f2py/code/CMakeLists_skbuild.txt)
- [doc/source/f2py/code/meson.build](doc/source/f2py/code/meson.build)
- [doc/source/f2py/code/meson_upd.build](doc/source/f2py/code/meson_upd.build)
- [doc/source/f2py/code/pyproj_skbuild.toml](doc/source/f2py/code/pyproj_skbuild.toml)
- [doc/source/f2py/code/setup_skbuild.py](doc/source/f2py/code/setup_skbuild.py)
- [doc/source/f2py/f2py.getting-started.rst](doc/source/f2py/f2py.getting-started.rst)
- [doc/source/f2py/index.rst](doc/source/f2py/index.rst)
- [doc/source/f2py/python-usage.rst](doc/source/f2py/python-usage.rst)
- [doc/source/f2py/signature-file.rst](doc/source/f2py/signature-file.rst)
- [doc/source/f2py/usage.rst](doc/source/f2py/usage.rst)
- [doc/source/reference/distutils_status_migration.rst](doc/source/reference/distutils_status_migration.rst)
- [doc/source/reference/internals.code-explanations.rst](doc/source/reference/internals.code-explanations.rst)
- [doc/source/user/c-info.beyond-basics.rst](doc/source/user/c-info.beyond-basics.rst)
- [doc/source/user/c-info.how-to-extend.rst](doc/source/user/c-info.how-to-extend.rst)
- [doc/source/user/c-info.python-as-glue.rst](doc/source/user/c-info.python-as-glue.rst)
- [doc/source/user/c-info.ufunc-tutorial.rst](doc/source/user/c-info.ufunc-tutorial.rst)
- [doc/source/user/numpy-for-matlab-users.rst](doc/source/user/numpy-for-matlab-users.rst)
- [numpy/_core/src/common/simd/vec/arithmetic.h](numpy/_core/src/common/simd/vec/arithmetic.h)
- [numpy/_core/tests/test_arraymethod.py](numpy/_core/tests/test_arraymethod.py)
- [numpy/f2py/__init__.py](numpy/f2py/__init__.py)
- [numpy/f2py/_backends/_backend.py](numpy/f2py/_backends/_backend.py)
- [numpy/f2py/_backends/_meson.py](numpy/f2py/_backends/_meson.py)
- [numpy/f2py/_backends/meson.build.template](numpy/f2py/_backends/meson.build.template)
- [numpy/f2py/auxfuncs.py](numpy/f2py/auxfuncs.py)
- [numpy/f2py/capi_maps.py](numpy/f2py/capi_maps.py)
- [numpy/f2py/cb_rules.py](numpy/f2py/cb_rules.py)
- [numpy/f2py/cfuncs.py](numpy/f2py/cfuncs.py)
- [numpy/f2py/common_rules.py](numpy/f2py/common_rules.py)
- [numpy/f2py/crackfortran.py](numpy/f2py/crackfortran.py)
- [numpy/f2py/f2py2e.py](numpy/f2py/f2py2e.py)
- [numpy/f2py/f90mod_rules.py](numpy/f2py/f90mod_rules.py)
- [numpy/f2py/func2subr.py](numpy/f2py/func2subr.py)
- [numpy/f2py/rules.py](numpy/f2py/rules.py)
- [numpy/f2py/src/fortranobject.c](numpy/f2py/src/fortranobject.c)
- [numpy/f2py/src/fortranobject.h](numpy/f2py/src/fortranobject.h)
- [numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c](numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c)
- [numpy/f2py/tests/src/crackfortran/common_with_division.f](numpy/f2py/tests/src/crackfortran/common_with_division.f)
- [numpy/f2py/tests/src/crackfortran/gh23879.f90](numpy/f2py/tests/src/crackfortran/gh23879.f90)
- [numpy/f2py/tests/src/inplace/foo.f](numpy/f2py/tests/src/inplace/foo.f)
- [numpy/f2py/tests/src/regression/complex_struct_compat.f90](numpy/f2py/tests/src/regression/complex_struct_compat.f90)
- [numpy/f2py/tests/src/regression/complex_struct_compat.pyf](numpy/f2py/tests/src/regression/complex_struct_compat.pyf)
- [numpy/f2py/tests/src/regression/f77comments.f](numpy/f2py/tests/src/regression/f77comments.f)
- [numpy/f2py/tests/src/size/foo.f90](numpy/f2py/tests/src/size/foo.f90)
- [numpy/f2py/tests/test_abstract_interface.py](numpy/f2py/tests/test_abstract_interface.py)
- [numpy/f2py/tests/test_array_from_pyobj.py](numpy/f2py/tests/test_array_from_pyobj.py)
- [numpy/f2py/tests/test_assumed_shape.py](numpy/f2py/tests/test_assumed_shape.py)
- [numpy/f2py/tests/test_block_docstring.py](numpy/f2py/tests/test_block_docstring.py)
- [numpy/f2py/tests/test_callback.py](numpy/f2py/tests/test_callback.py)
- [numpy/f2py/tests/test_common.py](numpy/f2py/tests/test_common.py)
- [numpy/f2py/tests/test_crackfortran.py](numpy/f2py/tests/test_crackfortran.py)
- [numpy/f2py/tests/test_inplace.py](numpy/f2py/tests/test_inplace.py)
- [numpy/f2py/tests/test_kind.py](numpy/f2py/tests/test_kind.py)
- [numpy/f2py/tests/test_mixed.py](numpy/f2py/tests/test_mixed.py)
- [numpy/f2py/tests/test_parameter.py](numpy/f2py/tests/test_parameter.py)
- [numpy/f2py/tests/test_regression.py](numpy/f2py/tests/test_regression.py)
- [numpy/f2py/tests/test_return_character.py](numpy/f2py/tests/test_return_character.py)
- [numpy/f2py/tests/test_return_complex.py](numpy/f2py/tests/test_return_complex.py)
- [numpy/f2py/tests/test_return_integer.py](numpy/f2py/tests/test_return_integer.py)
- [numpy/f2py/tests/test_return_logical.py](numpy/f2py/tests/test_return_logical.py)
- [numpy/f2py/tests/test_return_real.py](numpy/f2py/tests/test_return_real.py)
- [numpy/f2py/tests/test_semicolon_split.py](numpy/f2py/tests/test_semicolon_split.py)
- [numpy/f2py/tests/test_size.py](numpy/f2py/tests/test_size.py)
- [numpy/f2py/tests/util.py](numpy/f2py/tests/util.py)
- [numpy/f2py/use_rules.py](numpy/f2py/use_rules.py)
- [tools/changelog.py](tools/changelog.py)

</details>



F2PY (Fortran to Python Interface) is an automatic interface generator that creates Python C/API extension modules for accessing Fortran routines from Python. As part of NumPy, F2PY enables seamless integration of Fortran code with Python, allowing developers to leverage legacy Fortran libraries or write performance-critical code in Fortran while controlling it through Python.

## Purpose and Overview

F2PY serves as a bridge between Python and Fortran, performing several key functions:

1.  **Parsing**: Reads Fortran 77/90/95/2003 code to extract interface information [numpy/f2py/crackfortran.py:1-30]().
2.  **Wrapper Generation**: Generates C wrapper code to connect Python and Fortran [numpy/f2py/rules.py:5-40]().
3.  **Building**: Compiles and links the Fortran code with the wrapper using modern backends like Meson [numpy/f2py/f2py2e.py:156-161]().
4.  **Runtime Support**: Provides C-level infrastructure for data exchange via `fortranobject` [numpy/f2py/src/fortranobject.c:13-18]().

Sources: [numpy/f2py/f2py2e.py:1-40](), [numpy/f2py/crackfortran.py:1-30](), [numpy/f2py/src/fortranobject.c:13-18]()

## System Architecture

F2PY consists of several interconnected components that transform Fortran source into a Python-importable module.

### Logic Flow and Code Entities
The following diagram maps the high-level transformation process to the specific Python modules responsible for each stage.

Title: F2PY Transformation Pipeline
```mermaid
graph TD
    subgraph "Input Processing"
        source["Fortran Source (.f, .f90)"]
        pyf_in["Signature File (.pyf)"]
    end
    
    subgraph "Parsing Logic [crackfortran.py]"
        crackfortran["crackfortran()"]
        postlist["postlist (Dict Structure)"]
    end
    
    subgraph "Wrapper Generation [rules.py]"
        buildapi["buildapi()"]
        module_rules["module_rules dict"]
        cfuncs["cfuncs.py (Templates)"]
    end

    subgraph "Type Handling [capi_maps.py]"
        c2py_map["c2py_map"]
        f2cmap_all["f2cmap_all"]
    end
    
    source --> crackfortran
    pyf_in --> crackfortran
    crackfortran --> postlist
    postlist --> buildapi
    buildapi --> module_rules
    cfuncs -.-> module_rules
    c2py_map -.-> buildapi
    f2cmap_all -.-> buildapi
    
    module_rules --> wrapper_c["modulenamemodule.c"]
```
Sources: [numpy/f2py/crackfortran.py:37-73](), [numpy/f2py/rules.py:162-257](), [numpy/f2py/capi_maps.py:38-130]()

### Key Components

*   **`f2py2e.py`**: The main entry point. It handles command-line arguments and orchestrates the call to the parser and generator [numpy/f2py/f2py2e.py:13-30]().
*   **`crackfortran.py`**: The "Cracker". It reads Fortran code and extracts declaration information into a `postlist` (a list of dictionaries containing blocks) [numpy/f2py/crackfortran.py:37-41]().
*   **`rules.py`**: Contains the logic for building the C/API module. It defines the `modulebody` template used to generate the final C source [numpy/f2py/rules.py:162-180]().
*   **`capi_maps.py`**: Defines the mapping between Fortran types and C/Python types (e.g., `c2capi_map`, `c2py_map`) [numpy/f2py/capi_maps.py:38-75]().
*   **`cfuncs.py`**: A repository of C declarations, CPP macros, and helper functions (like `F_FUNC` for name mangling) required by the generated wrappers [numpy/f2py/cfuncs.py:111-146]().
*   **`fortranobject.c`**: Implements the `FortranObject` type, which allows Python to interact with Fortran module data and routines at runtime [numpy/f2py/src/fortranobject.c:133-140]().

Sources: [numpy/f2py/f2py2e.py:21-30](), [numpy/f2py/crackfortran.py:1-16](), [numpy/f2py/rules.py:1-10](), [numpy/f2py/capi_maps.py:26-30](), [numpy/f2py/cfuncs.py:111-146]()

## Workflow

### Command-Line Execution
F2PY supports three primary modes of operation via the `f2py` command [numpy/f2py/f2py2e.py:41-56]():
1.  **Signature Generation (`-h`)**: Scans Fortran files and writes signatures to a `.pyf` file.
2.  **Source Construction**: Generates the `<modulename>module.c` wrapper without compiling.
3.  **Building (`-c`)**: Compiles Fortran and C sources into a shared library using a build backend (defaulting to Meson on Python 3.12+) [numpy/f2py/f2py2e.py:156-161]().

### Runtime Data Flow
When a wrapped Fortran function is called from Python, the `fortranobject` layer manages the transition.

Title: F2PY Runtime Invocation Flow
```mermaid
sequenceDiagram
    participant Py as "Python Interpreter"
    participant Wrap as "Generated C Wrapper"
    participant FObj as "fortranobject.c"
    participant Fort as "Fortran Routine"

    Py->>Wrap: Call function(ndarray)
    Wrap->>FObj: array_from_pyobj()
    Note over FObj: Checks dimensions, type, and alignment
    FObj-->>Wrap: Pointer to data
    Wrap->>Fort: Call F_FUNC(name)
    Fort-->>Wrap: Return result
    Wrap->>Py: Return PyObject
```
Sources: [numpy/f2py/src/fortranobject.c:13-20](), [numpy/f2py/rules.py:5-40](), [numpy/f2py/cfuncs.py:111-115]()

## Fortran Parsing (Cracking)

The `crackfortran` module converts Fortran code into a structured dictionary.
*   **Block Dictionary**: A block `B` contains keys like `vars`, `body`, `args`, and `intent` [numpy/f2py/crackfortran.py:39-44]().
*   **Variable Definition**: Each variable in `B['vars']` is a dictionary defining `typespec`, `attrspec`, and `dimension` [numpy/f2py/crackfortran.py:74-81]().
*   **Regex Engine**: It uses extensive regular expressions to identify `subroutine`, `function`, `module`, and `type` blocks [numpy/f2py/crackfortran.py:17-24]().

Sources: [numpy/f2py/crackfortran.py:37-92]()

## Code Generation Rules

The generation process follows a strict skeleton to ensure memory safety and proper cleanup [numpy/f2py/rules.py:5-40]():
1.  **Declarations**: C-local variables for Python arguments and Fortran pointers.
2.  **Initialization**: Convert Python objects to C/Fortran-compatible arrays using `array_from_pyobj`.
3.  **Call**: Execute the Fortran routine using appropriate name-mangling macros (e.g., `F_FUNC` or `F_MODFUNC`) [numpy/f2py/cfuncs.py:111-216]().
4.  **Cleanup**: Release temporary buffers and references.

### Type Mapping Table
F2PY maintains internal maps in `capi_maps.py` to resolve types between languages:

| C Type | Python Type | NumPy C API Constant |
| :--- | :--- | :--- |
| `double` | `float` | `NPY_DOUBLE` |
| `int` | `int` | `NPY_INT` |
| `complex_double` | `complex` | `NPY_CDOUBLE` |
| `character` | `bytes` | `NPY_STRING` |

Sources: [numpy/f2py/capi_maps.py:38-75](), [numpy/f2py/rules.py:5-40]()

## Runtime Infrastructure

The `fortranobject` C structure is the core runtime entity.

### PyFortranObject Structure
Defined in `fortranobject.h` and implemented in `fortranobject.c`, it tracks:
*   `defs`: A pointer to `FortranDataDef` which describes the variables and routines in a module [numpy/f2py/src/fortranobject.c:161-165]().
*   `dict`: A Python dictionary for attributes [numpy/f2py/src/fortranobject.c:150-153]().

### Thread-Local Callbacks
For thread-safe callbacks, F2PY provides `F2PySwapThreadLocalCallbackPtr`, which uses `PyThreadState_GetDict` to store function pointers specific to the calling thread [numpy/f2py/src/fortranobject.c:51-90]().

Sources: [numpy/f2py/src/fortranobject.c:34-194](), [numpy/f2py/src/fortranobject.h:1-20]()

## Building and Testing

### Build Backends
F2PY has transitioned toward the **Meson** build system. The `f2py_build_generator` in `f2py2e.py` selects the backend based on the environment and Python version [numpy/f2py/f2py2e.py:19-20](), [numpy/f2py/f2py2e.py:156-161](). On Python 3.12 or higher, the default is `meson` [numpy/f2py/f2py2e.py:159-161]().

### Testing Utilities
The test suite in `numpy/f2py/tests/util.py` provides:
*   `build_module()`: A helper to compile and import a temporary module during test execution using `subprocess.Popen` to call `numpy.f2py.main()` [numpy/f2py/tests/util.py:197-248]().
*   `CompilerChecker`: Caches availability of C, F77, and F90 compilers by running a minimal Meson setup [numpy/f2py/tests/util.py:84-102]().

Sources: [numpy/f2py/f2py2e.py:156-161](), [numpy/f2py/tests/util.py:84-110](), [numpy/f2py/tests/util.py:197-250]()

---

# Page: FFT and Polynomial Modules

# FFT and Polynomial Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/postprocess.py](doc/postprocess.py)
- [numpy/__config__.py.in](numpy/__config__.py.in)
- [numpy/f2py/symbolic.py](numpy/f2py/symbolic.py)
- [numpy/f2py/tests/test_symbolic.py](numpy/f2py/tests/test_symbolic.py)
- [numpy/fft/_helper.py](numpy/fft/_helper.py)
- [numpy/fft/_pocketfft.py](numpy/fft/_pocketfft.py)
- [numpy/fft/_pocketfft_umath.cpp](numpy/fft/_pocketfft_umath.cpp)
- [numpy/fft/tests/test_pocketfft.py](numpy/fft/tests/test_pocketfft.py)
- [numpy/polynomial/_polybase.py](numpy/polynomial/_polybase.py)
- [numpy/polynomial/_polybase.pyi](numpy/polynomial/_polybase.pyi)
- [numpy/polynomial/_polytypes.pyi](numpy/polynomial/_polytypes.pyi)
- [numpy/polynomial/chebyshev.py](numpy/polynomial/chebyshev.py)
- [numpy/polynomial/chebyshev.pyi](numpy/polynomial/chebyshev.pyi)
- [numpy/polynomial/hermite.py](numpy/polynomial/hermite.py)
- [numpy/polynomial/hermite.pyi](numpy/polynomial/hermite.pyi)
- [numpy/polynomial/hermite_e.py](numpy/polynomial/hermite_e.py)
- [numpy/polynomial/hermite_e.pyi](numpy/polynomial/hermite_e.pyi)
- [numpy/polynomial/laguerre.py](numpy/polynomial/laguerre.py)
- [numpy/polynomial/laguerre.pyi](numpy/polynomial/laguerre.pyi)
- [numpy/polynomial/legendre.py](numpy/polynomial/legendre.py)
- [numpy/polynomial/legendre.pyi](numpy/polynomial/legendre.pyi)
- [numpy/polynomial/polynomial.py](numpy/polynomial/polynomial.py)
- [numpy/polynomial/polynomial.pyi](numpy/polynomial/polynomial.pyi)
- [numpy/polynomial/polyutils.py](numpy/polynomial/polyutils.py)
- [numpy/polynomial/polyutils.pyi](numpy/polynomial/polyutils.pyi)
- [numpy/polynomial/tests/test_chebyshev.py](numpy/polynomial/tests/test_chebyshev.py)
- [numpy/polynomial/tests/test_classes.py](numpy/polynomial/tests/test_classes.py)
- [numpy/polynomial/tests/test_hermite.py](numpy/polynomial/tests/test_hermite.py)
- [numpy/polynomial/tests/test_hermite_e.py](numpy/polynomial/tests/test_hermite_e.py)
- [numpy/polynomial/tests/test_laguerre.py](numpy/polynomial/tests/test_laguerre.py)
- [numpy/polynomial/tests/test_legendre.py](numpy/polynomial/tests/test_legendre.py)
- [numpy/polynomial/tests/test_polynomial.py](numpy/polynomial/tests/test_polynomial.py)
- [numpy/polynomial/tests/test_polyutils.py](numpy/polynomial/tests/test_polyutils.py)
- [numpy/random/src/distributions/random_hypergeometric.c](numpy/random/src/distributions/random_hypergeometric.c)
- [numpy/typing/tests/data/reveal/polynomial_polybase.pyi](numpy/typing/tests/data/reveal/polynomial_polybase.pyi)
- [numpy/typing/tests/data/reveal/polynomial_polyutils.pyi](numpy/typing/tests/data/reveal/polynomial_polyutils.pyi)
- [numpy/typing/tests/data/reveal/polynomial_series.pyi](numpy/typing/tests/data/reveal/polynomial_series.pyi)

</details>



This page documents NumPy's implementation of Fast Fourier Transforms (FFT) and its comprehensive polynomial arithmetic package. The FFT infrastructure is powered by the `pocketfft` library, while the polynomial package provides a unified interface for power series and various orthogonal polynomials.

## Fast Fourier Transform (FFT)

NumPy's FFT implementation resides in `numpy.fft` and is based on `pocketfft`, a high-performance C++ implementation of the Fast Fourier Transform. It supports real and complex transforms in any number of dimensions.

### Core Architecture and Implementation

The module provides a Python interface to C++ routines. Key functions like `fft`, `ifft`, `rfft`, and `irfft` handle the transformation of data between the time and frequency domains. The Python layer in `numpy/fft/_pocketfft.py` acts as a wrapper that dispatches calls to the `_pocketfft_umath` C++ extension [numpy/fft/_pocketfft.py:48-51]().

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `fft(a, n=None, axis=-1, norm=None)` | Standard 1D Complex FFT | Computes the discrete Fourier transform [numpy/fft/_pocketfft.py:121-151](). |
| `ifft(a, n=None, axis=-1, norm=None)` | Inverse 1D Complex FFT | Recovers the original signal from frequency data [numpy/fft/_pocketfft.py:254-282](). |
| `rfft(a, n=None, axis=-1, norm=None)` | Real-valued 1D FFT | Optimized for real inputs; returns only non-redundant terms [numpy/fft/_pocketfft.py:378-406](). |
| `irfft(a, n=None, axis=-1, norm=None)` | Inverse Real-valued 1D FFT | Returns a real-valued array [numpy/fft/_pocketfft.py:494-525](). |

The internal `_raw_fft` function manages normalization factors based on the `norm` parameter ("backward", "ortho", or "forward") and selects the appropriate ufunc from `_pocketfft_umath` (e.g., `pfu.fft`, `pfu.rfft_n_even`, `pfu.irfft`) [numpy/fft/_pocketfft.py:58-101]().

**Data Flow: Python to C++ PocketFFT**
The following diagram illustrates how a call to `np.fft.fft` traverses the layers from Python to the underlying C++ implementation.

Title: FFT Data Flow
```mermaid
graph TD
    subgraph "Python_Space"
        UserCall["np.fft.fft(x)"] --> PyDispatcher["_fft_dispatcher"]
        PyDispatcher --> PyWrapper["numpy.fft._pocketfft.fft"]
        PyWrapper --> RawFFT["_raw_fft"]
    end

    subgraph "C++_Extension_Space"
        RawFFT --> CPocketFFT["_pocketfft_umath.cpp"]
        CPocketFFT --> UFuncDispatch["pfu.fft / pfu.rfft"]
        UFuncDispatch --> PocketLib["pocketfft implementation"]
    end

    PocketLib --> Result["ndarray (Complex/Real)"]
```
Sources: [numpy/fft/_pocketfft.py:58-101](), [numpy/fft/_pocketfft.py:116-121](), [numpy/fft/_pocketfft_umath.cpp:1-10]()

---

## Polynomial Modules

The `numpy.polynomial` package provides a modern, class-based interface for polynomial arithmetic. It replaces the legacy `np.poly1d` with a more robust architecture supporting multiple basis sets.

### Architecture: The ABCPolyBase Mixin

All polynomial classes (e.g., `Polynomial`, `Chebyshev`, `Legendre`) inherit from `ABCPolyBase` [numpy/polynomial/_polybase.py:20-68](). This abstract base class defines the standard numerical interface, allowing for consistent operations like addition, subtraction, and evaluation across different bases using Python's magic methods (e.g., `__add__`, `__call__`) [numpy/polynomial/_polybase.py:23-25]().

**Key Attributes of ABCPolyBase:**
*   `coef`: An array of coefficients ordered from lowest to highest degree [numpy/polynomial/_polybase.py:49-50]().
*   `domain`: The interval in the input space that is mapped to the `window` [numpy/polynomial/_polybase.py:51-52]().
*   `window`: The interval in the basis space (usually `[-1, 1]`) [numpy/polynomial/_polybase.py:53-54]().
*   `symbol`: The character representing the independent variable (default 'x') [numpy/polynomial/_polybase.py:40-43]().

### Supported Polynomial Classes

NumPy implements several types of polynomials, each in its own module:

| Module | Class | Basis Description |
| :--- | :--- | :--- |
| `polynomial` | `Polynomial` | Standard power series: $c_0 + c_1x + c_2x^2 + \dots$ [numpy/polynomial/polynomial.py:17-18]() |
| `chebyshev` | `Chebyshev` | Chebyshev polynomials of the first kind ($T_n$) [numpy/polynomial/chebyshev.py:18-19]() |
| `legendre` | `Legendre` | Legendre polynomials ($P_n$) [numpy/polynomial/legendre.py:17-18]() |
| `laguerre` | `Laguerre` | Laguerre polynomials ($L_n$) [numpy/polynomial/laguerre.py:17-18]() |
| `hermite` | `Hermite` | "Physicists" Hermite polynomials ($H_n$) [numpy/polynomial/hermite.py:17-18]() |
| `hermite_e` | `HermiteE` | "Probabilists" Hermite polynomials ($He_n$) [numpy/polynomial/hermite_e.py:17-18]() |

### System Mapping: Polynomial Entities

The diagram below maps the natural language concepts of polynomial math to the specific code entities in the `numpy.polynomial` sub-package.

Title: Polynomial Code Entity Mapping
```mermaid
graph LR
    subgraph "Math_Concepts"
        Roots["Roots / Zeroes"]
        Coeffs["Coefficients"]
        Eval["Evaluation"]
        Conv["Basis Conversion"]
        Fit["Least Squares Fit"]
    end

    subgraph "Code_Entities_(numpy.polynomial)"
        Roots --> polyroots["polyroots() / _roots()"]
        Coeffs --> ABC["ABCPolyBase.coef"]
        Eval --> polyval["polyval() / _val()"]
        Conv --> poly2cheb["poly2cheb() / convert()"]
        Fit --> polyfit["polyfit() / _fit()"]
    end

    polyroots --> PClass["Polynomial Class Instances"]
    polyval --> PClass
    ABC --> PClass
    polyfit --> PClass
```
Sources: [numpy/polynomial/_polybase.py:181-187](), [numpy/polynomial/polynomial.py:75-82](), [numpy/polynomial/chebyshev.py:116-123](), [numpy/polynomial/polynomial.py:66-67]()

### Common Operations

The modules share a common functional API for low-level coefficient manipulation, which the classes then wrap.

#### 1. Arithmetic and Calculus
Each module provides functions for basic math (e.g., `polyadd`, `polysub`, `polymul`) and calculus (e.g., `polyder` for differentiation and `polyint` for integration).
*   **Addition:** Handled via `pu._add` (aliased in `polyutils`) in the utility layer [numpy/polynomial/polynomial.py:248-249]().
*   **Differentiation:** Implemented as `polyder` [numpy/polynomial/polynomial.py:52-53]().
*   **Integration:** Supports an integration constant $k$ and scaling via `polyint` [numpy/polynomial/polynomial.py:53-54]().

#### 2. Evaluation and Fitting
*   **Evaluation:** Functions like `polyval` use Horner's method or stable recurrence relations for orthogonal polynomials [numpy/polynomial/polynomial.py:40-43]().
*   **Fitting:** `polyfit` performs least-squares fitting to data points, returning a coefficient array [numpy/polynomial/polynomial.py:67-68]().

#### 3. Conversions
Conversions between different bases (e.g., converting a `Polynomial` to a `Chebyshev` series) are performed using functions like `poly2cheb` [numpy/polynomial/chebyshev.py:80]() or the `.convert()` method on class instances [numpy/polynomial/hermite_e.py:124-126](). Chebyshev series multiplication and division utilize an internal "z-series" (Laurent series) representation for efficiency [numpy/polynomial/chebyshev.py:89-103]().

### Utility Functions (`polyutils.py`)

The `polyutils` module contains shared logic for coefficient management:
*   **`as_series`**: Converts inputs into 1-D arrays of a common type (double, complex, or object for `Decimal`/`Fraction` support) [numpy/polynomial/polyutils.py:63-141]().
*   **`trimseq`**: Removes trailing zeros from coefficient sequences [numpy/polynomial/polyutils.py:34-60]().
*   **`trimcoef`**: Removes small trailing coefficients based on a tolerance `tol` [numpy/polynomial/polyutils.py:144-192]().
*   **`getdomain`**: Returns the domain appropriate for a given set of abscissae [numpy/polynomial/polyutils.py:194-232]().

Sources: [numpy/polynomial/polyutils.py:1-29](), [numpy/polynomial/polynomial.py:86-89](), [numpy/polynomial/_polybase.py:16-17](), [numpy/polynomial/chebyshev.py:132-155]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/compiler_sanitizers.yml](.github/workflows/compiler_sanitizers.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/linux_blas.yml](.github/workflows/linux_blas.yml)
- [.github/workflows/linux_qemu.yml](.github/workflows/linux_qemu.yml)
- [.github/workflows/linux_simd.yml](.github/workflows/linux_simd.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mypy_primer.yml](.github/workflows/mypy_primer.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [LICENSE.txt](LICENSE.txt)
- [doc/Makefile](doc/Makefile)
- [doc/release/upcoming_changes/README.rst](doc/release/upcoming_changes/README.rst)
- [doc/release/upcoming_changes/template.rst](doc/release/upcoming_changes/template.rst)
- [doc/source/conf.py](doc/source/conf.py)
- [numpy/_core/code_generators/genapi.py](numpy/_core/code_generators/genapi.py)
- [numpy/_core/config.h.in](numpy/_core/config.h.in)
- [numpy/_core/include/numpy/_numpyconfig.h.in](numpy/_core/include/numpy/_numpyconfig.h.in)
- [numpy/_core/meson.build](numpy/_core/meson.build)
- [numpy/_core/src/common/npy_extint128.h](numpy/_core/src/common/npy_extint128.h)
- [numpy/_core/src/common/python_xerbla.c](numpy/_core/src/common/python_xerbla.c)
- [numpy/_core/src/umath/string_fastsearch.h](numpy/_core/src/umath/string_fastsearch.h)
- [numpy/_core/tests/test_multithreading.py](numpy/_core/tests/test_multithreading.py)
- [numpy/f2py/__init__.pyi](numpy/f2py/__init__.pyi)
- [numpy/fft/__init__.pyi](numpy/fft/__init__.pyi)
- [numpy/lib/introspect.py](numpy/lib/introspect.py)
- [numpy/linalg/lapack_lite/LICENSE.txt](numpy/linalg/lapack_lite/LICENSE.txt)
- [numpy/ma/__init__.pyi](numpy/ma/__init__.pyi)
- [numpy/matrixlib/__init__.pyi](numpy/matrixlib/__init__.pyi)
- [numpy/polynomial/__init__.pyi](numpy/polynomial/__init__.pyi)
- [numpy/random/__init__.pyi](numpy/random/__init__.pyi)
- [numpy/testing/__init__.pyi](numpy/testing/__init__.pyi)
- [numpy/testing/_private/utils.py](numpy/testing/_private/utils.py)
- [numpy/testing/_private/utils.pyi](numpy/testing/_private/utils.pyi)
- [numpy/testing/tests/test_utils.py](numpy/testing/tests/test_utils.py)
- [numpy/tests/test_numpy_config.py](numpy/tests/test_numpy_config.py)
- [numpy/typing/tests/data/fail/testing.pyi](numpy/typing/tests/data/fail/testing.pyi)
- [numpy/typing/tests/data/reveal/testing.pyi](numpy/typing/tests/data/reveal/testing.pyi)
- [tools/ci/push_docs_to_repo.py](tools/ci/push_docs_to_repo.py)
- [tools/ci/test_all_newsfragments_used.py](tools/ci/test_all_newsfragments_used.py)

</details>



This page provides an overview of NumPy's development infrastructure, including its build systems, testing frameworks, and CI/CD pipelines. For detailed explanations of specific components, see [Build System](#5.1), [Testing Framework](#5.2), [CI/CD and Release Process](#5.3), and [Documentation System](#5.4).

## Build System Overview

NumPy has transitioned from a legacy `distutils`-based system to a modern **Meson** build system. Meson handles complex tasks such as compiler detection, platform-specific configurations, and the generation of optimized code for various CPU architectures.

### Build Architecture and Entity Mapping

The following diagram illustrates how high-level build concepts map to specific files and tools within the NumPy repository.

```mermaid
graph TD
    subgraph "Build_Configuration"
        M["Meson (meson.build)"]
        P["pyproject.toml"]
        C["config.h / _numpyconfig.h"]
    end

    subgraph "Code_Generation"
        TG["Tempita (.src)"]
        AG["genapi.py"]
        UG["generate_ufunc_api.py"]
    end

    subgraph "External_Dependencies"
        BLAS["BLAS/LAPACK (scipy-openblas)"]
        HW["Highway (SIMD)"]
        SVML["Intel SVML"]
    end

    P -- "defines_build-backend" --> M
    M -- "checks_types/headers" --> C
    M -- "triggers" --> TG
    M -- "calls" --> AG
    M -- "links" --> BLAS
    M -- "integrates_submodules" --> HW
    M -- "detects" --> SVML

    AG -- "generates" --> MA["__multiarray_api.h"]
    UG -- "generates" --> UA["__ufunc_api.h"]
    C -- "defines" --> SIZEOF["NPY_SIZEOF_INT"]
```
Sources: [numpy/_core/meson.build:69-89](), [numpy/_core/meson.build:108-126](), [numpy/_core/meson.build:156-176](), [numpy/_core/include/numpy/_numpyconfig.h.in:1-10]()

### Key Build Features
*   **C API Versioning**: NumPy maintains strict binary compatibility. The `C_ABI_VERSION` and `C_API_VERSION` are tracked in `meson.build` and verified using `verify_c_api_version.py` during the build process [numpy/_core/meson.build:15-66]().
*   **SIMD and Accelerators**: The build system integrates specialized libraries like `highway` for SIMD abstraction and `x86-simd-sort` for optimized sorting routines [numpy/_core/meson.build:108-146]().
*   **Platform Specifics**: Handles complex platform detection, such as identifying `musl` environments or configuring 32-bit ARM compatibility [numpy/testing/_private/utils.py:98-105](), [.github/workflows/linux.yml:172-182]().
*   **Submodule Management**: The build requires several submodules including `highway`, `x86-simd-sort`, and `pythoncapi-compat` [numpy/_core/meson.build:109-151]().

For details, see [Build System](#5.1).

## Testing Framework

NumPy utilizes `pytest` as its primary testing engine, supplemented by extensive custom utilities for numerical validation and environment detection.

### Testing Infrastructure Overview

```mermaid
flowchart LR
    subgraph "Test_Execution"
        S["spin test"]
        P["pytest"]
    end

    subgraph "Validation_Utilities"
        UTIL["numpy/testing/_private/utils.py"]
        ASSERT["assert_array_equal"]
        ASSERT_AC["assert_allclose"]
    end

    subgraph "Environment_Detection"
        WASM["IS_WASM"]
        MUSL["IS_MUSL"]
        NOGIL["NOGIL_BUILD"]
    end

    S --> P
    P --> UTIL
    UTIL --> ASSERT
    UTIL --> ASSERT_AC
    UTIL --> WASM
    UTIL --> MUSL
    UTIL --> NOGIL
```
Sources: [numpy/testing/_private/utils.py:32-47](), [numpy/testing/_private/utils.py:90-108](), [numpy/testing/tests/test_utils.py:86-90]()

### Key Testing Components
*   **Numerical Assertions**: Specialized functions like `assert_array_equal` and `assert_allclose` are used extensively to validate array contents across different dtypes, including complex and string types [numpy/testing/tests/test_utils.py:103-108](), [numpy/testing/tests/test_utils.py:154-162]().
*   **Thread Safety**: Tests like `test_multithreading.py` ensure core operations remain stable in concurrent environments [numpy/_core/tests/test_multithreading.py:1-20]().
*   **Platform-Aware Skipping**: The testing suite uses flags like `IS_WASM`, `IS_PYPY`, and `NOGIL_BUILD` to skip or adjust tests based on the runtime environment [numpy/testing/_private/utils.py:90-108]().
*   **Memory and GC**: Utilities exist to check for memory usage and garbage collection cycles during execution [numpy/testing/_private/utils.py:164-183]().

For details, see [Testing Framework](#5.2).

## CI/CD and Release Process

NumPy employs a robust CI/CD pipeline to ensure cross-platform compatibility and automate the release of binary wheels.

*   **Multi-Platform Workflows**: GitHub Actions manage tests across Linux, macOS, Windows, Cygwin, and Emscripten/Pyodide [.github/workflows/linux.yml:1-10](), [.github/workflows/macos.yml:1-10](), [.github/workflows/cygwin.yml:1-10](), [.github/workflows/emscripten.yml:1-10]().
*   **Wheel Building**: The `cibuildwheel` tool is used in the `wheels.yml` workflow to produce wheels for multiple architectures, including `manylinux_x86_64`, `macosx_arm64`, and `win_arm64` [.github/workflows/wheels.yml:27-46](), [.github/workflows/wheels.yml:104-108]().
*   **Supply Chain Security**: Workflows for `scorecards` and `dependency-review` help maintain the integrity of the codebase and its dependencies [.github/workflows/scorecards.yml:1-12]().
*   **Build Variants**: CI tests various build configurations, including debug builds, free-threaded (No-GIL) builds, and builds against different BLAS backends like Apple Accelerate [.github/workflows/linux.yml:82-96](), [.github/workflows/macos.yml:111-122]().

For details, see [CI/CD and Release Process](#5.3).

## Documentation System

The documentation is built using **Sphinx**, providing both high-level user guides and low-level API references.

*   **Configuration**: The system is configured via `doc/source/conf.py`, which handles versioning, extensions (like `numpydoc` and `jupyterlite_sphinx`), and custom directives [doc/source/conf.py:97-114](), [doc/source/conf.py:140-147]().
*   **Legacy Management**: A custom `LegacyDirective` is used to flag submodules or functions that are no longer receiving updates [doc/source/conf.py:172-194]().
*   **Automated Deployment**: CircleCI is used to build documentation and deploy it to the `devdocs` and `neps` repositories using the `push_docs_to_repo.py` script [.circleci/config.yml:124-162]().
*   **Validation**: The documentation process includes `doctest` execution and `refguide_check.py` to ensure consistency between code and documentation [.circleci/config.yml:91-102]().

For details, see [Documentation System](#5.4).

## Summary Table: Development Tools

| Tool | Purpose | Primary Configuration |
| :--- | :--- | :--- |
| **Meson** | Build System | `meson.build`, `numpy/_core/meson.build` |
| **Spin** | Developer CLI | `spin` command (invokes Meson/Pytest) |
| **Pytest** | Testing Engine | `pytest.ini`, `numpy/testing/` |
| **cibuildwheel** | Wheel Production | `.github/workflows/wheels.yml` |
| **Sphinx** | Documentation | `doc/source/conf.py` |
| **CodeQL** | Security Scanning | `.github/workflows/codeql.yml` |

Sources: [numpy/_core/meson.build:1-55](), [.github/workflows/wheels.yml:104-108](), [doc/source/conf.py:11-15](), [.github/workflows/codeql.yml:12-21]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.spin/cmds.py](.spin/cmds.py)
- [doc/source/dev/depending_on_numpy.rst](doc/source/dev/depending_on_numpy.rst)
- [doc/source/dev/reviewer_guidelines.rst](doc/source/dev/reviewer_guidelines.rst)
- [doc/source/reference/module_structure.rst](doc/source/reference/module_structure.rst)
- [doc/source/reference/routines.version.rst](doc/source/reference/routines.version.rst)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [meson_cpu/loongarch64/meson.build](meson_cpu/loongarch64/meson.build)
- [meson_cpu/main_config.h.in](meson_cpu/main_config.h.in)
- [meson_cpu/meson.build](meson_cpu/meson.build)
- [meson_cpu/ppc64/meson.build](meson_cpu/ppc64/meson.build)
- [meson_cpu/x86/meson.build](meson_cpu/x86/meson.build)
- [numpy/_build_utils/conv_template.py](numpy/_build_utils/conv_template.py)
- [numpy/_build_utils/gitversion.py](numpy/_build_utils/gitversion.py)
- [numpy/_build_utils/tempita.py](numpy/_build_utils/tempita.py)
- [numpy/_build_utils/tempita/LICENSE.txt](numpy/_build_utils/tempita/LICENSE.txt)
- [numpy/_build_utils/tempita/__init__.py](numpy/_build_utils/tempita/__init__.py)
- [numpy/_build_utils/tempita/_looper.py](numpy/_build_utils/tempita/_looper.py)
- [numpy/_build_utils/tempita/_tempita.py](numpy/_build_utils/tempita/_tempita.py)
- [numpy/_core/code_generators/genapi.py](numpy/_core/code_generators/genapi.py)
- [numpy/_core/code_generators/generate_numpy_api.py](numpy/_core/code_generators/generate_numpy_api.py)
- [numpy/_core/code_generators/generate_ufunc_api.py](numpy/_core/code_generators/generate_ufunc_api.py)
- [numpy/_core/code_generators/generate_umath_doc.py](numpy/_core/code_generators/generate_umath_doc.py)
- [numpy/_core/config.h.in](numpy/_core/config.h.in)
- [numpy/_core/include/numpy/_numpyconfig.h.in](numpy/_core/include/numpy/_numpyconfig.h.in)
- [numpy/_core/include/numpy/npy_cpu.h](numpy/_core/include/numpy/npy_cpu.h)
- [numpy/_core/include/numpy/npy_endian.h](numpy/_core/include/numpy/npy_endian.h)
- [numpy/_core/include/numpy/utils.h](numpy/_core/include/numpy/utils.h)
- [numpy/_core/meson.build](numpy/_core/meson.build)
- [numpy/_core/src/common/npy_cpu_features.c](numpy/_core/src/common/npy_cpu_features.c)
- [numpy/_core/src/common/npy_cpu_features.h](numpy/_core/src/common/npy_cpu_features.h)
- [numpy/_core/src/common/npy_extint128.h](numpy/_core/src/common/npy_extint128.h)
- [numpy/_core/src/common/python_xerbla.c](numpy/_core/src/common/python_xerbla.c)
- [numpy/_core/src/multiarray/temp_elide.c](numpy/_core/src/multiarray/temp_elide.c)
- [numpy/_core/src/npysort/highway_qsort.dispatch.cpp](numpy/_core/src/npysort/highway_qsort.dispatch.cpp)
- [numpy/_core/src/npysort/highway_qsort.hpp](numpy/_core/src/npysort/highway_qsort.hpp)
- [numpy/_core/src/npysort/highway_qsort_16bit.dispatch.cpp](numpy/_core/src/npysort/highway_qsort_16bit.dispatch.cpp)
- [numpy/_core/src/npysort/x86_simd_argsort.dispatch.cpp](numpy/_core/src/npysort/x86_simd_argsort.dispatch.cpp)
- [numpy/_core/src/npysort/x86_simd_qsort.dispatch.cpp](numpy/_core/src/npysort/x86_simd_qsort.dispatch.cpp)
- [numpy/_core/src/npysort/x86_simd_qsort.hpp](numpy/_core/src/npysort/x86_simd_qsort.hpp)
- [numpy/_core/src/npysort/x86_simd_qsort_16bit.dispatch.cpp](numpy/_core/src/npysort/x86_simd_qsort_16bit.dispatch.cpp)
- [numpy/_core/src/umath/extobj.c](numpy/_core/src/umath/extobj.c)
- [numpy/_core/src/umath/loops_arithmetic.dispatch.c.src](numpy/_core/src/umath/loops_arithmetic.dispatch.c.src)
- [numpy/_core/src/umath/string_fastsearch.h](numpy/_core/src/umath/string_fastsearch.h)
- [numpy/_core/src/umath/umathmodule.c](numpy/_core/src/umath/umathmodule.c)
- [numpy/_core/tests/test_cpu_dispatcher.py](numpy/_core/tests/test_cpu_dispatcher.py)
- [numpy/_core/tests/test_cpu_features.py](numpy/_core/tests/test_cpu_features.py)
- [numpy/fft/_helper.pyi](numpy/fft/_helper.pyi)
- [numpy/fft/_pocketfft.pyi](numpy/fft/_pocketfft.pyi)
- [numpy/fft/meson.build](numpy/fft/meson.build)
- [numpy/lib/introspect.py](numpy/lib/introspect.py)
- [numpy/linalg/meson.build](numpy/linalg/meson.build)
- [numpy/linalg/tests/test_regression.py](numpy/linalg/tests/test_regression.py)
- [numpy/meson.build](numpy/meson.build)
- [numpy/random/_bounded_integers.pyi](numpy/random/_bounded_integers.pyi)
- [numpy/random/_pickle.pyi](numpy/random/_pickle.pyi)
- [numpy/random/meson.build](numpy/random/meson.build)
- [numpy/tests/test_numpy_config.py](numpy/tests/test_numpy_config.py)
- [numpy/typing/tests/data/reveal/fft.pyi](numpy/typing/tests/data/reveal/fft.pyi)
- [pixi-packages/README.md](pixi-packages/README.md)
- [pixi-packages/asan/pixi.toml](pixi-packages/asan/pixi.toml)
- [pixi-packages/default/pixi.toml](pixi-packages/default/pixi.toml)
- [pixi-packages/freethreading/pixi.toml](pixi-packages/freethreading/pixi.toml)
- [pixi-packages/tsan-freethreading/pixi.toml](pixi-packages/tsan-freethreading/pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements/build_requirements.txt](requirements/build_requirements.txt)
- [requirements/ci32_requirements.txt](requirements/ci32_requirements.txt)
- [requirements/ci_requirements.txt](requirements/ci_requirements.txt)
- [tools/stubtest/allowlist.txt](tools/stubtest/allowlist.txt)
- [tools/wheels/cibw_before_build.sh](tools/wheels/cibw_before_build.sh)
- [tools/wheels/cibw_test_command.sh](tools/wheels/cibw_test_command.sh)
- [tools/wheels/repair_windows.sh](tools/wheels/repair_windows.sh)

</details>



## Overview

The NumPy build system is responsible for compiling C, C++, and Fortran source code into Python extension modules and libraries. As of NumPy 2.0, the project has transitioned from its legacy `numpy.distutils` system to **Meson** as the primary build backend. This transition addresses long-standing maintenance issues with `distutils` and provides modern features like improved dependency resolution, faster parallel builds, and better cross-compilation support.

The build process is governed by `pyproject.toml`, which specifies `meson-python` as the build backend [pyproject.toml:1-6]().

## Core Architecture

The build system is organized around Meson's declarative syntax, with a root `meson.build` file and various subdirectories containing their own build logic.

### Build System Component Structure

```mermaid
graph TB
    subgraph "Build Entry Points"
        Pyproject["pyproject.toml<br/>Build backend: mesonpy"]
        RootMeson["meson.build<br/>Project definition"]
    end
    
    subgraph "Core Configuration"
        PlatformDet["Platform Detection<br/>numpy/meson.build"]
        CompilerChecks["Compiler Checks<br/>numpy/_core/meson.build"]
        SIMD["CPU Feature Dispatch<br/>numpy/_core/meson.build"]
    end
    
    subgraph "Dependency Management"
        BLAS["BLAS/LAPACK Discovery<br/>numpy/meson.build"]
        PythonAPI["Python C API<br/>numpy/_core/meson.build"]
        Submodules["Git Submodules<br/>(Highway, SVML, etc.)"]
    end
    
    subgraph "Code Generation"
        GenAPI["generate_numpy_api.py<br/>C API Tables"]
        GenUfunc["generate_ufunc_api.py<br/>Ufunc Tables"]
        Cython["Cython<br/>.pyx to .c/.cpp"]
    end

    Pyproject --> RootMeson
    RootMeson --> PlatformDet
    RootMeson --> BLAS
    RootMeson --> CompilerChecks
    CompilerChecks --> SIMD
    CompilerChecks --> GenAPI
    CompilerChecks --> GenUfunc
    PlatformDet --> Submodules
```

Sources: [pyproject.toml:1-6](), [numpy/meson.build:1-100](), [numpy/_core/meson.build:1-150]()

## Build Backend and Tooling

NumPy uses `meson-python` (also known as `mesonpy`) to bridge the gap between the Meson build system and Python packaging standards (PEP 517).

### Key Build Dependencies
*   **meson-python**: The build backend [pyproject.toml:4]().
*   **Cython**: Used for generating C/C++ code from `.pyx` files [pyproject.toml:5]().
*   **Ninja**: The low-level build executor used by Meson.
*   **spin**: A developer tool used for common tasks like building, testing, and generating docs [ .spin/cmds.py:8-10]().

### Developer Workflow with `spin`
The `.spin/cmds.py` file defines a command-line interface for developers to interact with the Meson build:
*   `spin build`: Triggers the Meson build process, allowing for configuration like `with-scipy-openblas` [ .spin/cmds.py:80-87]().
*   `spin test`: Runs the test suite against the built version using `pytest` [ .spin/cmds.py:154-173]().
*   `spin docs`: Builds the Sphinx documentation and includes release notes from `towncrier` [ .spin/cmds.py:90-127]().

Sources: [pyproject.toml:1-6](), [ .spin/cmds.py:1-173]()

## Platform and Compiler Configuration

NumPy performs extensive checks to ensure compatibility across Windows, macOS, Linux, and various CPU architectures.

### Platform Detection Logic
The build system identifies the host machine and sets specific flags:
*   **Windows/MinGW**: Special handling for `ucrt`, static linking, and `fprintf` behavior [numpy/meson.build:12-29]().
*   **Large File Support**: Enables 64-bit file offsets on 32-bit systems [numpy/meson.build:43-54]().
*   **Complex Support**: Verifies `complex.h` and determines sizes of complex types like `_Fcomplex` for MSVC or `complex float` for GCC [numpy/_core/meson.build:178-194]().

### Compiler Detection Flow

```mermaid
graph LR
    subgraph "Compiler Discovery"
        CC["cc = meson.get_compiler('c')"]
        CPP["cpp = meson.get_compiler('cpp')"]
        CY["cy = meson.get_compiler('cython')"]
    end

    subgraph "Feature Checks"
        Sizes["cc.sizeof(type)<br/>NPY_SIZEOF_*"]
        Headers["cc.has_header()"]
        Trapping["-ftrapping-math check"]
    end

    subgraph "Config Generation"
        ConfigH["config.h<br/>Private build flags"]
        NpyConfigH["_numpyconfig.h<br/>Public NPY_ symbols"]
    end

    CC --> Sizes
    CPP --> Headers
    CY --> Sizes
    Sizes --> ConfigH
    Headers --> ConfigH
    Trapping --> ConfigH
    ConfigH --> NpyConfigH
```

Sources: [meson.build:18-81](), [numpy/meson.build:1-54](), [numpy/_core/meson.build:156-194]()

## Dependency Management: BLAS and LAPACK

NumPy requires a BLAS (Basic Linear Algebra Subprograms) and LAPACK implementation. The discovery logic is centralized in `numpy/meson.build`.

### Discovery Order
Meson searches for libraries based on the `blas` and `lapack` build options. By default, it follows this order:
1.  **scipy-openblas**: A specialized wheel containing OpenBLAS, checked via `pkg-config` [numpy/meson.build:111-116]().
2.  **MKL**: Intel Math Kernel Library, requiring version `>=2023.0` [numpy/meson.build:119-130]().
3.  **Accelerate**: Apple's framework (on macOS) [numpy/meson.build:74-76]().
4.  **OpenBLAS/FlexiBLAS/BLIS/Generic BLAS** [numpy/meson.build:80]().

### ILP64 Support
The build system can be configured to use 64-bit integers for BLAS/LAPACK (ILP64) via the `use-ilp64` option [numpy/meson.build:63-68](). If enabled, it appends specific naming schemes like `OPENBLAS_ILP64_NAMING_SCHEME` [numpy/meson.build:162-164]().

Sources: [numpy/meson.build:56-206]()

## CPU Feature Dispatch Infrastructure

NumPy uses a sophisticated dispatch system to provide optimized kernels for different CPU instruction sets (SSE, AVX, NEON, etc.) while maintaining a single binary that runs on older hardware.

### Runtime Feature Detection
The file `npy_cpu_features.c` implements the runtime detection and validation logic:
*   `npy_cpu_init()`: Initializes feature detection and validates that the CPU supports the build's baseline features [numpy/_core/src/common/npy_cpu_features.c:47-70]().
*   `npy_cpu_have()`: Public API to check if a specific `feature_id` (e.g., `NPY_CPU_FEATURE_AVX512F`) is available [numpy/_core/src/common/npy_cpu_features.c:38-44]().
*   **Environment Overrides**: Features can be manually enabled or disabled using `NPY_ENABLE_CPU_FEATURES` or `NPY_DISABLE_CPU_FEATURES` [numpy/_core/src/common/npy_cpu_features.c:53-68]().

### SIMD Libraries and Submodules
*   **Highway**: NumPy integrates the Google Highway library for portable SIMD, requiring the `src/highway` submodule [numpy/_core/meson.build:108-126]().
*   **SVML**: On Linux x86_64, NumPy can link against Intel's Short Vector Math Library [numpy/_core/meson.build:91-102]().
*   **x86-simd-sort**: Optimized SIMD sorting kernels for x86 architectures, integrated via the `src/npysort/x86-simd-sort` submodule [numpy/_core/meson.build:128-146]().

Sources: [numpy/_core/meson.build:90-146](), [numpy/_core/src/common/npy_cpu_features.c:1-142]()

## Code Generation and API Versioning

NumPy generates several C headers and source files at build time to manage its complex C API and ufunc machinery.

### API Versioning
The build system tracks the C ABI and API versions to ensure binary compatibility:
*   `C_ABI_VERSION`: Incremented when binary compatibility breaks (e.g., `0x02000000` for NumPy 2.0) [numpy/_core/meson.build:21]().
*   `C_API_VERSION`: Incremented for any C API change [numpy/_core/meson.build:55]().
*   `verify_c_api_version.py`: A script that validates these versions against `cversions.txt` [numpy/_core/meson.build:59-66]().

### Automated Generation
*   **API Tables**: `generate_numpy_api.py` and `genapi.py` create the function pointer tables used by extension modules to access NumPy's internal C functions [numpy/_core/code_generators/generate_numpy_api.py:212-221]().
*   **Ufunc API**: `generate_ufunc_api.py` generates the API for universal functions.
*   **Tempita**: A small templating engine used to generate C code from `.src` files [pyproject.toml:79]().

Sources: [numpy/_core/meson.build:4-88](), [numpy/_core/code_generators/generate_numpy_api.py:1-240]()

## Wheel Building and CI Integration

NumPy's build system is tightly integrated with CI/CD pipelines to produce wheels for multiple platforms.

### cibuildwheel Configuration
The `pyproject.toml` file contains configurations for `cibuildwheel`, which automates wheel production:
*   **Environment Setup**: `cibw_before_build.sh` installs `scipy-openblas` and configures `pkg-config` paths [tools/wheels/cibw_before_build.sh:17-36]().
*   **Testing**: After building, `cibw_test_command.sh` runs the full test suite and verifies the BLAS configuration via `numpy.show_config()` [tools/wheels/cibw_test_command.sh:1-37]().

### External Library Bundling
On Windows, `delvewheel` is used to vendor DLLs into the wheel [tools/wheels/cibw_before_build.sh:50-51](). For 32-bit wheels, BLAS is typically disabled to avoid compatibility issues [tools/wheels/cibw_before_build.sh:8-10]().

Sources: [pyproject.toml:187-200](), [tools/wheels/cibw_before_build.sh:1-56](), [tools/wheels/cibw_test_command.sh:1-38]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/__init__.py](benchmarks/benchmarks/__init__.py)
- [benchmarks/benchmarks/bench_app.py](benchmarks/benchmarks/bench_app.py)
- [benchmarks/benchmarks/bench_core.py](benchmarks/benchmarks/bench_core.py)
- [benchmarks/benchmarks/bench_creation.py](benchmarks/benchmarks/bench_creation.py)
- [benchmarks/benchmarks/bench_function_base.py](benchmarks/benchmarks/bench_function_base.py)
- [benchmarks/benchmarks/bench_indexing.py](benchmarks/benchmarks/bench_indexing.py)
- [benchmarks/benchmarks/bench_io.py](benchmarks/benchmarks/bench_io.py)
- [benchmarks/benchmarks/bench_lib.py](benchmarks/benchmarks/bench_lib.py)
- [benchmarks/benchmarks/bench_linalg.py](benchmarks/benchmarks/bench_linalg.py)
- [benchmarks/benchmarks/bench_ma.py](benchmarks/benchmarks/bench_ma.py)
- [benchmarks/benchmarks/bench_manipulate.py](benchmarks/benchmarks/bench_manipulate.py)
- [benchmarks/benchmarks/bench_overrides.py](benchmarks/benchmarks/bench_overrides.py)
- [benchmarks/benchmarks/bench_random.py](benchmarks/benchmarks/bench_random.py)
- [benchmarks/benchmarks/bench_reduce.py](benchmarks/benchmarks/bench_reduce.py)
- [benchmarks/benchmarks/bench_shape_base.py](benchmarks/benchmarks/bench_shape_base.py)
- [benchmarks/benchmarks/bench_ufunc.py](benchmarks/benchmarks/bench_ufunc.py)
- [benchmarks/benchmarks/common.py](benchmarks/benchmarks/common.py)
- [doc/source/reference/routines.polynomials.poly1d.rst](doc/source/reference/routines.polynomials.poly1d.rst)
- [numpy/_core/include/numpy/_neighborhood_iterator_imp.h](numpy/_core/include/numpy/_neighborhood_iterator_imp.h)
- [numpy/_core/include/numpy/arrayscalars.h](numpy/_core/include/numpy/arrayscalars.h)
- [numpy/_core/src/common/raii_utils.hpp](numpy/_core/src/common/raii_utils.hpp)
- [numpy/_core/src/multiarray/fnv.c](numpy/_core/src/multiarray/fnv.c)
- [numpy/_core/src/multiarray/fnv.h](numpy/_core/src/multiarray/fnv.h)
- [numpy/_core/src/multiarray/unique.cpp](numpy/_core/src/multiarray/unique.cpp)
- [numpy/_core/src/multiarray/unique.h](numpy/_core/src/multiarray/unique.h)
- [numpy/_core/tests/examples/cython/checks.pyx](numpy/_core/tests/examples/cython/checks.pyx)
- [numpy/_core/tests/examples/cython/meson.build](numpy/_core/tests/examples/cython/meson.build)
- [numpy/_core/tests/examples/limited_api/limited_api1.c](numpy/_core/tests/examples/limited_api/limited_api1.c)
- [numpy/_core/tests/examples/limited_api/limited_api2.pyx](numpy/_core/tests/examples/limited_api/limited_api2.pyx)
- [numpy/_core/tests/examples/limited_api/meson.build](numpy/_core/tests/examples/limited_api/meson.build)
- [numpy/_core/tests/test_cython.py](numpy/_core/tests/test_cython.py)
- [numpy/_core/tests/test_limited_api.py](numpy/_core/tests/test_limited_api.py)
- [numpy/_core/tests/test_multiprocessing.py](numpy/_core/tests/test_multiprocessing.py)
- [numpy/_core/tests/test_multithreading.py](numpy/_core/tests/test_multithreading.py)
- [numpy/_globals.py](numpy/_globals.py)
- [numpy/_pytesttester.py](numpy/_pytesttester.py)
- [numpy/conftest.py](numpy/conftest.py)
- [numpy/doc/ufuncs.py](numpy/doc/ufuncs.py)
- [numpy/exceptions.py](numpy/exceptions.py)
- [numpy/exceptions.pyi](numpy/exceptions.pyi)
- [numpy/f2py/__init__.pyi](numpy/f2py/__init__.pyi)
- [numpy/fft/__init__.pyi](numpy/fft/__init__.pyi)
- [numpy/ma/__init__.pyi](numpy/ma/__init__.pyi)
- [numpy/matrixlib/__init__.pyi](numpy/matrixlib/__init__.pyi)
- [numpy/polynomial/__init__.pyi](numpy/polynomial/__init__.pyi)
- [numpy/polynomial/tests/test_printing.py](numpy/polynomial/tests/test_printing.py)
- [numpy/random/__init__.pyi](numpy/random/__init__.pyi)
- [numpy/random/_examples/cython/meson.build](numpy/random/_examples/cython/meson.build)
- [numpy/random/tests/test_extending.py](numpy/random/tests/test_extending.py)
- [numpy/testing/__init__.pyi](numpy/testing/__init__.pyi)
- [numpy/testing/_private/extbuild.py](numpy/testing/_private/extbuild.py)
- [numpy/testing/_private/utils.py](numpy/testing/_private/utils.py)
- [numpy/testing/_private/utils.pyi](numpy/testing/_private/utils.pyi)
- [numpy/testing/tests/test_utils.py](numpy/testing/tests/test_utils.py)
- [numpy/tests/test_lazyloading.py](numpy/tests/test_lazyloading.py)
- [numpy/tests/test_reloading.py](numpy/tests/test_reloading.py)
- [numpy/typing/tests/data/fail/testing.pyi](numpy/typing/tests/data/fail/testing.pyi)
- [numpy/typing/tests/data/reveal/modules.pyi](numpy/typing/tests/data/reveal/modules.pyi)
- [numpy/typing/tests/data/reveal/testing.pyi](numpy/typing/tests/data/reveal/testing.pyi)
- [pytest.ini](pytest.ini)

</details>



The NumPy Testing Framework provides specialized tools for testing numerical code, with a particular focus on array comparisons, floating-point arithmetic, warnings management, and platform-specific considerations. It extends `pytest` functionality with NumPy-specific assertions and utilities designed to make testing numerical computing code robust and reliable.

## Overview of NumPy's Testing Architecture

NumPy's testing infrastructure consists of assertion functions, warning handlers, platform-detection utilities, and thread-safety testing tools. The framework is designed to handle the unique challenges of testing numerical code, such as floating-point precision issues and array comparisons.

### System Components to Code Entity Mapping

The following diagram maps high-level testing concepts to the specific Python classes and functions implemented in the codebase.

```mermaid
graph TD
    subgraph "NumPy Testing Infrastructure"
        assertions["Assertion Functions<br>(utils.py)"] 
        warnings["Warning Management<br>(utils.py)"]
        threading["Multithreading Testing<br>(utils.py)"]
        benchmarking["Benchmarking System<br>(ASV)"]
    end

    assertions --> a1["assert_array_equal"]
    assertions --> a2["assert_allclose"]
    assertions --> a3["assert_array_almost_equal_nulp"]

    warnings --> w1["assert_warns"]
    warnings --> w2["suppress_warnings"]

    threading --> t1["run_threaded"]
    
    benchmarking --> b1["Benchmark Class"]
    benchmarking --> b2["ASV Runner"]

    a1 -.-> "[numpy/testing/_private/utils.py:34-34]"
    a2 -.-> "[numpy/testing/_private/utils.py:40-40]"
    t1 -.-> "[numpy/testing/_private/utils.py:45-45]"
    b1 -.-> "[benchmarks/benchmarks/common.py:8-8]"
```

Sources: `[numpy/testing/_private/utils.py:32-47]()`, `[numpy/_core/tests/test_multithreading.py:10-10]()`, `[benchmarks/benchmarks/common.py:1-20]()`

## Core Assertion Functions

NumPy provides specialized assertion functions that handle the intricacies of numerical computing. These functions handle special values like `NaN` and `Inf` correctly, and provide flexible tolerance settings for floating-point comparisons.

| Function | Purpose | Implementation Reference |
|----------|---------|--------------------------|
| `assert_equal` | Tests equality with special handling for NaN and complex numbers | `[numpy/testing/_private/utils.py:33-33]()` |
| `assert_array_equal` | Tests array equality element-wise, handling NaN values | `[numpy/testing/_private/utils.py:34-34]()` |
| `assert_almost_equal` | Tests approximate equality with decimal precision | `[numpy/testing/_private/utils.py:33-33]()` |
| `assert_allclose` | Tests array equality with relative/absolute tolerance | `[numpy/testing/_private/utils.py:40-40]()` |
| `assert_array_less` | Tests one array has elements less than another | `[numpy/testing/_private/utils.py:34-34]()` |
| `assert_approx_equal` | Tests approximate equality based on significant digits | `[numpy/testing/_private/utils.py:33-33]()` |
| `assert_array_almost_equal_nulp` | Tests arrays are almost equal in terms of Units in the Last Place | `[numpy/testing/_private/utils.py:38-38]()` |
| `assert_array_max_ulp` | Tests arrays are equal within maximum number of ULPs | `[numpy/testing/_private/utils.py:39-39]()` |

These specialized assertions are tested extensively to ensure they correctly identify mismatches in various dtypes, including numeric types, strings, and object arrays `[numpy/testing/tests/test_utils.py:91-152]()`.

Sources: `[numpy/testing/_private/utils.py:32-47]()`, `[numpy/testing/tests/test_utils.py:86-134]()`

## Environment and Platform Detection

NumPy tests run on various platforms and Python implementations. Constants are provided to detect the environment and conditionally skip tests.

| Constant | Description | Implementation |
|----------|-------------|----------------|
| `IS_PYPY` | Running on PyPy interpreter | `[numpy/testing/_private/utils.py:91-91]()` |
| `IS_WASM` | Running on WebAssembly (wasm32/64) | `[numpy/testing/_private/utils.py:90-90]()` |
| `IS_MUSL` | Running on musl libc | `[numpy/testing/_private/utils.py:104-105]()` |
| `HAS_REFCOUNT` | System supports `sys.getrefcount` | `[numpy/testing/_private/utils.py:93-93]()` |
| `IS_64BIT` | Running on 64-bit platform (intp itemsize is 8) | `[numpy/testing/_private/utils.py:108-108]()` |
| `NOGIL_BUILD` | Python built with `Py_GIL_DISABLED` | `[numpy/testing/_private/utils.py:107-107]()` |
| `HAS_LAPACK64` | LAPACK with 64-bit (ILP64) support | `[numpy/testing/_private/utils.py:96-96]()` |
| `IS_INSTALLED` | Whether NumPy is installed in site-packages | `[numpy/testing/_private/utils.py:65-65]()` |
| `IS_EDITABLE` | Whether NumPy is installed in editable mode | `[numpy/testing/_private/utils.py:75-77]()` |

Sources: `[numpy/testing/_private/utils.py:58-109]()`

## Thread Safety Testing

NumPy provides utilities to test thread safety of operations, which is crucial for numerical computations that may run in parallel or release the Global Interpreter Lock (GIL).

The `run_threaded` function is the primary utility for executing a target function concurrently across multiple workers `[numpy/testing/_private/utils.py:45-45]()`. It is used to verify thread safety in several core areas:

*   **Random Number Generation**: Ensuring `RandomState` instances do not have data races during simultaneous creation or sampling `[numpy/_core/tests/test_multithreading.py:19-37]()`.
*   **UFunc Execution**: Verifying that loop data caches and dispatch caches are thread-safe during concurrent ufunc calls `[numpy/_core/tests/test_multithreading.py:39-58]()`.
*   **Linear Algebra**: Testing that LAPACK calls (like `eigvalsh`) are thread-safe on the target platform `[numpy/_core/tests/test_multithreading.py:79-89]()`.
*   **Memory Management**: Testing temporary array elision (temp elision) to ensure internal optimizations don't race `[numpy/_core/tests/test_multithreading.py:60-76]()`.

```mermaid
flowchart TD
    subgraph "Thread Safety Infrastructure"
        run_threaded["run_threaded(func, max_workers, ...)"]
        barrier["threading.Barrier"]
    end
    
    subgraph "Test Modules"
        random_test["test_parallel_randomstate"]
        ufunc_test["test_parallel_ufunc_execution"]
        linalg_test["test_eigvalsh_thread_safety"]
    end
    
    random_test --> run_threaded
    ufunc_test --> run_threaded
    linalg_test --> run_threaded
    
    run_threaded --> workers["ThreadPoolExecutor Workers"]
    workers --> sync["barrier.wait()"]
    sync --> op["Target NumPy Operation"]
```

Sources: `[numpy/_core/tests/test_multithreading.py:10-89]()`, `[numpy/testing/_private/utils.py:45-45]()`

## Pytest Integration and Fixtures

NumPy uses a global `conftest.py` to manage test configuration and custom fixtures.

*   **FPU Mode Check**: The `check_fpu_mode` fixture ensures that tests do not leave the Floating Point Unit in an inconsistent state, which could affect subsequent numerical results `[numpy/conftest.py:143-161]()`.
*   **Hypothesis Integration**: NumPy registers custom profiles for property-based testing using `hypothesis`, including a deterministic profile for `np.test()` `[numpy/conftest.py:43-57]()`.
*   **GIL Monitoring**: On `NOGIL_BUILD` environments, the framework monitors if the GIL is unexpectedly re-enabled during test execution `[numpy/conftest.py:103-115]()`.
*   **Memory Management**: Tests requiring large amounts of memory can be skipped based on the `--available-memory` option or `NPY_AVAILABLE_MEM` environment variable `[numpy/conftest.py:82-100]()`.
*   **Marker Definitions**: Custom markers are registered for `valgrind_error`, `leaks_references`, `slow`, and `thread_unsafe` `[numpy/conftest.py:62-80]()`.

Sources: `[numpy/conftest.py:35-161]()`, `[pytest.ini:1-28]()`

## Benchmarking System (ASV)

NumPy uses **Airspeed Velocity (ASV)** for performance regression testing. Benchmarks are located in the `benchmarks/` directory and categorized by module.

### Benchmark Structure
Benchmarks inherit from a base `Benchmark` class defined in `benchmarks/common.py`. They typically implement:
1.  `setup`: Prepares data (arrays, dtypes) for the operation.
2.  `time_*`: The actual code being timed.
3.  `params`: A list of parameters (e.g., dtypes, shapes) to iterate over.

### Key Benchmark Suites
*   **Core Operations**: Benchmarks for array creation (`zeros`, `ones`, `eye`), casting, and basic manipulations `[benchmarks/benchmarks/bench_core.py:6-114]()`.
*   **UFuncs**: Comprehensive timing for all universal functions across various input types `[benchmarks/benchmarks/bench_ufunc.py:91-114]()`.
*   **Library Functions**: Benchmarks for `np.pad`, `np.unique`, and various `nan` functions `[benchmarks/benchmarks/bench_lib.py:12-188]()`.
*   **Function Base**: Timing for `linspace`, `histogram`, `bincount`, and `median` `[benchmarks/benchmarks/bench_function_base.py:12-106]()`.

```mermaid
graph LR
    subgraph "ASV Benchmarking Workflow"
        runner["ASV Runner"]
        suite["Benchmark Suite"]
    end

    subgraph "Code Entities"
        suite --> ufunc_bench["UFunc(Benchmark)"]
        suite --> core_bench["Core(Benchmark)"]
        suite --> lib_bench["Pad(Benchmark)"]
    end

    ufunc_bench --> target_ufunc["np.add / np.sin"]
    core_bench --> target_core["np.array / np.arange"]
    lib_bench --> target_lib["np.pad"]
```

Sources: `[benchmarks/benchmarks/bench_ufunc.py:91-114]()`, `[benchmarks/benchmarks/bench_core.py:6-114]()`, `[benchmarks/benchmarks/bench_lib.py:12-58]()`, `[benchmarks/benchmarks/bench_function_base.py:12-106]()`

## Exception and Warning Management

NumPy defines its own exception hierarchy and utilities for testing warnings.

*   **Exceptions**: `numpy.exceptions` contains specific errors like `AxisError`, `ComplexWarning`, and `DTypePromotionError` `[numpy/exceptions.py:1-40]()`.
*   **Warning Testing**: `assert_warns` and `assert_no_warnings` are used to verify warning behavior `[numpy/testing/_private/utils.py:39-39]()`.
*   **Warning Suppression**: `suppress_warnings` provides a context manager to temporarily ignore specific warnings during tests `[numpy/testing/_private/utils.py:42-42]()`.

Sources: `[numpy/exceptions.py:1-40]()`, `[numpy/testing/_private/utils.py:38-47]()`

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pr-prefix-labeler.yml](.github/pr-prefix-labeler.yml)
- [.github/workflows/circleci.yml](.github/workflows/circleci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/compiler_sanitizers.yml](.github/workflows/compiler_sanitizers.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/linux_blas.yml](.github/workflows/linux_blas.yml)
- [.github/workflows/linux_qemu.yml](.github/workflows/linux_qemu.yml)
- [.github/workflows/linux_simd.yml](.github/workflows/linux_simd.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mypy_primer.yml](.github/workflows/mypy_primer.yml)
- [.github/workflows/mypy_primer_comment.yml](.github/workflows/mypy_primer_comment.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/stubtest.yml](.github/workflows/stubtest.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.mailmap](.mailmap)
- [.spin/cmds.py](.spin/cmds.py)
- [doc/BRANCH_WALKTHROUGH.rst](doc/BRANCH_WALKTHROUGH.rst)
- [doc/HOWTO_RELEASE.rst](doc/HOWTO_RELEASE.rst)
- [doc/RELEASE_WALKTHROUGH.rst](doc/RELEASE_WALKTHROUGH.rst)
- [doc/changelog/1.15.0-changelog.rst](doc/changelog/1.15.0-changelog.rst)
- [doc/changelog/1.17.0-changelog.rst](doc/changelog/1.17.0-changelog.rst)
- [doc/changelog/1.19.0-changelog.rst](doc/changelog/1.19.0-changelog.rst)
- [doc/changelog/2.4.1-changelog.rst](doc/changelog/2.4.1-changelog.rst)
- [doc/changelog/2.4.5-changelog.rst](doc/changelog/2.4.5-changelog.rst)
- [doc/changelog/2.4.6-changelog.rst](doc/changelog/2.4.6-changelog.rst)
- [doc/changelog/2.5.0-changelog.rst](doc/changelog/2.5.0-changelog.rst)
- [doc/source/_static/numpylogo.svg](doc/source/_static/numpylogo.svg)
- [doc/source/dev/development_workflow.rst](doc/source/dev/development_workflow.rst)
- [doc/source/dev/releasing.rst](doc/source/dev/releasing.rst)
- [doc/source/release.rst](doc/source/release.rst)
- [doc/source/release/2.4.1-notes.rst](doc/source/release/2.4.1-notes.rst)
- [doc/source/release/2.4.5-notes.rst](doc/source/release/2.4.5-notes.rst)
- [doc/source/release/2.4.6-notes.rst](doc/source/release/2.4.6-notes.rst)
- [doc/source/release/2.5.0-notes.rst](doc/source/release/2.5.0-notes.rst)
- [doc/source/user/basics.subclassing.rst](doc/source/user/basics.subclassing.rst)
- [environment.yml](environment.yml)
- [numpy/linalg/tests/test_regression.py](numpy/linalg/tests/test_regression.py)
- [pyproject.toml](pyproject.toml)
- [requirements/build_requirements.txt](requirements/build_requirements.txt)
- [requirements/ci32_requirements.txt](requirements/ci32_requirements.txt)
- [requirements/ci_requirements.txt](requirements/ci_requirements.txt)
- [requirements/delvewheel_requirements.txt](requirements/delvewheel_requirements.txt)
- [requirements/doc_requirements.txt](requirements/doc_requirements.txt)
- [requirements/emscripten_test_requirements.txt](requirements/emscripten_test_requirements.txt)
- [requirements/linter_requirements.txt](requirements/linter_requirements.txt)
- [requirements/pkgconf_requirements.txt](requirements/pkgconf_requirements.txt)
- [requirements/release_requirements.txt](requirements/release_requirements.txt)
- [requirements/test_requirements.txt](requirements/test_requirements.txt)
- [requirements/typing_requirements.txt](requirements/typing_requirements.txt)
- [tools/stubtest/allowlist.txt](tools/stubtest/allowlist.txt)
- [tools/wheels/cibw_before_build.sh](tools/wheels/cibw_before_build.sh)
- [tools/wheels/cibw_test_command.sh](tools/wheels/cibw_test_command.sh)
- [tools/wheels/repair_windows.sh](tools/wheels/repair_windows.sh)
- [tools/write_release.py](tools/write_release.py)

</details>



## Purpose and Scope

This document describes NumPy's continuous integration (CI), continuous deployment (CD), and release management systems. It covers the automated testing infrastructure, wheel building pipelines, security scanning, and the step-by-step release workflow from branch creation to PyPI publication.

For information about the build system itself (Meson), see [5.1](). For testing frameworks and utilities, see [5.2](). For documentation building, see [5.4]().

## CI/CD Infrastructure Overview

NumPy employs a multi-faceted CI/CD infrastructure primarily centered on GitHub Actions, with specific jobs targeting a wide array of architectures, operating systems, and Python interpreters.

### System Flow and Code Entities

The following diagram maps the high-level CI/CD triggers to the specific YAML workflow definitions and the resulting build artifacts.

```mermaid
graph TB
    subgraph "Trigger Sources"
        PR["Pull Request<br/>main, maintenance/**"]
        Push["Push to main"]
        Tag["Version Tag<br/>v*.*.*"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "GitHub Actions [.github/workflows/]"
        WheelBuilder["wheels.yml<br/>'Wheel builder'"]
        LinuxTests["linux.yml<br/>'Linux tests'"]
        MacTests["macos.yml<br/>'macOS tests'"]
        WinTests["windows.yml<br/>'Windows tests'"]
        Scorecards["scorecards.yml<br/>'Scorecards supply-chain security'"]
        CodeQL["codeql.yml<br/>'CodeQL'"]
        EmscriptenTests["emscripten.yml<br/>'Test Emscripten/Pyodide build'"]
        CygwinTests["cygwin.yml<br/>'Test on Cygwin'"]
    end
    
    subgraph "Build Artifacts"
        Wheels["Python wheels<br/>.whl files"]
        SDist["Source distribution<br/>.tar.gz"]
        TestResults["Test results<br/>Pytest output"]
        SecurityReports["Security reports<br/>SARIF format"]
    end
    
    PR --> WheelBuilder
    PR --> LinuxTests
    PR --> MacTests
    PR --> WinTests
    PR --> EmscriptenTests
    PR --> CygwinTests
    
    Push --> Scorecards
    Push --> CodeQL
    
    Tag --> WheelBuilder
    Manual --> WheelBuilder
    
    WheelBuilder --> Wheels
    LinuxTests --> TestResults
    
    Scorecards --> SecurityReports
    CodeQL --> SecurityReports
```

Sources: [.github/workflows/wheels.yml:5-17](), [.github/workflows/linux.yml:1-16](), [.github/workflows/scorecards.yml:1-11](), [.github/workflows/codeql.yml:12-21](), [.github/workflows/emscripten.yml:1-7](), [.github/workflows/cygwin.yml:1-6]()

## GitHub Actions Workflows

### Primary Test Workflows

NumPy runs multiple test workflows covering different platforms and configurations:

| Workflow | File | Purpose | Trigger |
|----------|------|---------|---------|
| Linux tests | `.github/workflows/linux.yml` | Multi-version Python, debug builds, coverage, benchmarks | PR, push to main |
| macOS tests | `.github/workflows/macos.yml` | Conda, Accelerate BLAS (LP64/ILP64), x86-64/arm64 | PR |
| Wheel builder | `.github/workflows/wheels.yml` | Build wheels for all major platforms via `cibuildwheel` | PR, manual |
| Emscripten | `.github/workflows/emscripten.yml` | Pyodide/WebAssembly testing via `cibuildwheel` | PR |
| Cygwin | `.github/workflows/cygwin.yml` | Cygwin compatibility on Windows runners | PR |
| Scorecards | `.github/workflows/scorecards.yml` | Supply-chain security analysis (OpenSSF) | Push, Cron |
| CodeQL | `.github/workflows/codeql.yml` | Static analysis for security vulnerabilities | Push, PR, Cron |

Sources: [.github/workflows/linux.yml:1-21](), [.github/workflows/macos.yml:1-12](), [.github/workflows/wheels.yml:1-17](), [.github/workflows/cygwin.yml:1-11]()

### Linux Test Matrix

The `linux.yml` workflow serves as the primary validation gate, testing against multiple Python versions and build configurations.

```mermaid
graph LR
    subgraph "linux.yml Jobs"
        Lint["lint<br/>spin lint<br/>requirements/linter_requirements.txt"]
        SmokeTest["smoke_test<br/>Python 3.12, 3.14t<br/>MESON_ARGS: -Dallow-noblas=true"]
        Debug["debug<br/>Python 3.14-dbg<br/>spin build -- -Dbuildtype=debug"]
        Full["full<br/>Python 3.12<br/>Editable install + --cov-report"]
        ARMHF["armhf_test<br/>32-bit ARM container<br/>arm32v7/ubuntu:24.04"]
        Versions["all_versions<br/>Python 3.13, 3.14, 3.15-dev"]
    end
    
    Lint --> SmokeTest
    SmokeTest --> Debug
    SmokeTest --> Full
    SmokeTest --> ARMHF
    SmokeTest --> Versions
```

Sources: [.github/workflows/linux.yml:35-60](), [.github/workflows/linux.yml:62-81](), [.github/workflows/linux.yml:82-109](), [.github/workflows/linux.yml:110-131](), [.github/workflows/linux.yml:132-171](), [.github/workflows/linux.yml:172-205]()

### Security and Quality Gates

NumPy integrates several security scanning tools into the CI pipeline:

*   **OpenSSF Scorecard:** Analyzes the project for security best practices, including branch protection and maintenance status [.github/workflows/scorecards.yml:32-41]().
*   **CodeQL:** Performs semantic analysis of the Python codebase to detect common vulnerabilities [.github/workflows/codeql.yml:49-76]().
*   **SARIF Integration:** Both Scorecard and CodeQL upload results in SARIF format to the GitHub Security dashboard [.github/workflows/scorecards.yml:52-56](), [.github/workflows/codeql.yml:72-76]().

## Wheel Building Process

The wheel building process is managed by `pypa/cibuildwheel` and targets a matrix of Python versions and architectures.

### Wheel Matrix Configuration

The `wheels.yml` workflow defines a matrix for `buildplat`, combining the runner OS, the target platform tag, and the BLAS implementation.

| Runner | Platform Tag | BLAS |
|--------|--------------|------|
| `ubuntu-22.04` | `manylinux_x86_64` | Default |
| `ubuntu-22.04` | `musllinux_x86_64` | Default |
| `ubuntu-22.04-arm` | `manylinux_aarch64` | Default |
| `macos-15-intel` | `macosx_x86_64` | `openblas` |
| `macos-14` | `macosx_arm64` | `openblas` |
| `windows-2022` | `win_amd64` | Default |
| `windows-11-arm` | `win_arm64` | Default |

Sources: [.github/workflows/wheels.yml:37-46]()

### Build Implementation Details

The workflow handles complex environment setups, such as MSVC for 32-bit Windows, LLVM for Windows ARM64, and gfortran for macOS.

```mermaid
graph TB
    subgraph "wheels.yml Implementation"
        SetupWinARM["win_arm64 setup<br/>CC=clang-cl, FC=flang"]
        SetupMac["Setup macOS<br/>FC=gfortran-13"]
        SetupWinPkg["pkg-config-for-win<br/>PKG_CONFIG_PATH=$CIBW"]
        CIBW_Action["pypa/cibuildwheel@v4.1.0<br/>CIBW_BUILD: python-platform"]
        Upload["actions/upload-artifact<br/>path: ./wheelhouse/*.whl"]
    end
    
    SetupWinARM --> CIBW_Action
    SetupMac --> CIBW_Action
    SetupWinPkg --> CIBW_Action
    CIBW_Action --> Upload
```

Sources: [.github/workflows/wheels.yml:57-70](), [.github/workflows/wheels.yml:71-81](), [.github/workflows/wheels.yml:82-103](), [.github/workflows/wheels.yml:104-113]()

## Release Management

NumPy releases are coordinated through a combination of manual steps and automated tools. The project version is tracked in `pyproject.toml` [pyproject.toml:10-10]().

### Release Note Generation

NumPy uses `towncrier` to manage release notes. Fragments are stored in `doc/release/upcoming_changes/` and compiled into a single file during the release process [pyproject.toml:106-114]().

| Fragment Type | Directory | Description |
|---------------|-----------|-------------|
| `highlight` | `highlight` | Major release highlights |
| `new_feature` | `new_feature` | New user-facing features |
| `deprecation` | `deprecation` | API deprecations |
| `c_api` | `c_api` | Changes to the C API |
| `performance` | `performance` | Performance improvements |

Sources: [pyproject.toml:116-186]()

### Release Documentation and Tools

*   **Changelog Tool:** The `spin changelog` command (implemented in `.spin/cmds.py`) interacts with the GitHub API to generate a list of contributors and PRs for a given revision range [.spin/cmds.py:30-72]().
*   **Release Notes:** The master list of release notes is maintained in `doc/source/release.rst` [doc/source/release.rst:1-135]().
*   **Mailmap:** The `.mailmap` file is used to ensure contributor names are correctly attributed in the changelog, mapping various aliases and emails to a canonical identity [.mailmap:1-146]().

## Environment Integration

### Conda and Pixi Integration

NumPy provides an `environment.yml` for creating development environments using `conda` or `mamba`. This file specifies all build, test, and documentation dependencies [environment.yml:1-53]().

### Metadata and Entry Points

The `pyproject.toml` defines critical entry points and metadata:
*   **f2py:** Exposed as a command-line script [pyproject.toml:86-86]().
*   **numpy-config:** Provides build configuration details [pyproject.toml:87-87]().
*   **Array API:** Registers NumPy as an implementation of the Python Array API standard [pyproject.toml:92-93]().
*   **PyInstaller:** Provides hooks for bundling NumPy [pyproject.toml:95-96]().

Sources: [pyproject.toml:85-97](), [environment.yml:1-53]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [LICENSE.txt](LICENSE.txt)
- [doc/Makefile](doc/Makefile)
- [doc/TESTS.rst](doc/TESTS.rst)
- [doc/conftest.py](doc/conftest.py)
- [doc/neps/nep-0016-abstract-array.rst](doc/neps/nep-0016-abstract-array.rst)
- [doc/neps/nep-0016-benchmark.py](doc/neps/nep-0016-benchmark.py)
- [doc/neps/nep-0018-array-function-protocol.rst](doc/neps/nep-0018-array-function-protocol.rst)
- [doc/neps/nep-0020-gufunc-signature-enhancement.rst](doc/neps/nep-0020-gufunc-signature-enhancement.rst)
- [doc/neps/nep-0022-ndarray-duck-typing-overview.rst](doc/neps/nep-0022-ndarray-duck-typing-overview.rst)
- [doc/neps/nep-0023-backwards-compatibility.rst](doc/neps/nep-0023-backwards-compatibility.rst)
- [doc/neps/nep-0029-deprecation_policy.rst](doc/neps/nep-0029-deprecation_policy.rst)
- [doc/neps/nep-0030-duck-array-protocol.rst](doc/neps/nep-0030-duck-array-protocol.rst)
- [doc/neps/nep-0031-uarray.rst](doc/neps/nep-0031-uarray.rst)
- [doc/neps/nep-0032-remove-financial-functions.rst](doc/neps/nep-0032-remove-financial-functions.rst)
- [doc/neps/nep-0035-array-creation-dispatch-with-array-function.rst](doc/neps/nep-0035-array-creation-dispatch-with-array-function.rst)
- [doc/neps/nep-0036-fair-play.rst](doc/neps/nep-0036-fair-play.rst)
- [doc/neps/nep-0037-array-module.rst](doc/neps/nep-0037-array-module.rst)
- [doc/neps/nep-0038-SIMD-optimizations.rst](doc/neps/nep-0038-SIMD-optimizations.rst)
- [doc/neps/nep-0045-c_style_guide.rst](doc/neps/nep-0045-c_style_guide.rst)
- [doc/neps/nep-0046-sponsorship-guidelines.rst](doc/neps/nep-0046-sponsorship-guidelines.rst)
- [doc/neps/nep-0047-array-api-standard.rst](doc/neps/nep-0047-array-api-standard.rst)
- [doc/neps/nep-0048-spending-project-funds.rst](doc/neps/nep-0048-spending-project-funds.rst)
- [doc/neps/nep-0049-data-allocation-strategies.rst](doc/neps/nep-0049-data-allocation-strategies.rst)
- [doc/neps/nep-0056-array-api-main-namespace.rst](doc/neps/nep-0056-array-api-main-namespace.rst)
- [doc/release/upcoming_changes/README.rst](doc/release/upcoming_changes/README.rst)
- [doc/release/upcoming_changes/template.rst](doc/release/upcoming_changes/template.rst)
- [doc/source/_static/favicon/apple-touch-icon.png](doc/source/_static/favicon/apple-touch-icon.png)
- [doc/source/_static/favicon/favicon-16x16.png](doc/source/_static/favicon/favicon-16x16.png)
- [doc/source/_static/favicon/favicon-32x32.png](doc/source/_static/favicon/favicon-32x32.png)
- [doc/source/_static/favicon/favicon.ico](doc/source/_static/favicon/favicon.ico)
- [doc/source/_static/index-images/api.svg](doc/source/_static/index-images/api.svg)
- [doc/source/_static/index-images/contributor.svg](doc/source/_static/index-images/contributor.svg)
- [doc/source/_static/index-images/getting_started.svg](doc/source/_static/index-images/getting_started.svg)
- [doc/source/_static/index-images/user_guide.svg](doc/source/_static/index-images/user_guide.svg)
- [doc/source/_static/numpy.css](doc/source/_static/numpy.css)
- [doc/source/conf.py](doc/source/conf.py)
- [doc/source/dev/development_advanced_debugging.rst](doc/source/dev/development_advanced_debugging.rst)
- [doc/source/dev/development_environment.rst](doc/source/dev/development_environment.rst)
- [doc/source/dev/examples/doxy_class.hpp](doc/source/dev/examples/doxy_class.hpp)
- [doc/source/dev/examples/doxy_func.h](doc/source/dev/examples/doxy_func.h)
- [doc/source/dev/howto-docs.rst](doc/source/dev/howto-docs.rst)
- [doc/source/dev/howto_build_docs.rst](doc/source/dev/howto_build_docs.rst)
- [doc/source/dev/index.rst](doc/source/dev/index.rst)
- [numpy/linalg/lapack_lite/LICENSE.txt](numpy/linalg/lapack_lite/LICENSE.txt)
- [tools/ci/push_docs_to_repo.py](tools/ci/push_docs_to_repo.py)
- [tools/ci/test_all_newsfragments_used.py](tools/ci/test_all_newsfragments_used.py)

</details>



## Purpose and Scope

This document explains NumPy's Sphinx-based documentation system, including build configuration, extensions, theming, and automated deployment. It covers how documentation is generated from reStructuredText source files, integrated with C/C++ API documentation, and deployed to numpy.org.

For information about the testing framework, see [Testing Framework](#5.2). For CI/CD pipelines, see [CI/CD and Release Process](#5.3).

---

## Architecture Overview

The documentation system is built on Sphinx with numerous extensions for specialized functionality. The system handles both Python and C/C++ documentation, generates multiple output formats, and includes interactive examples.

### Data Flow Diagram
Title: Documentation Build and Data Flow
```mermaid
graph TB
    subgraph "Source Files"
        RST["reStructuredText Files<br/>doc/source/**/*.rst"]
        PY["Python Docstrings<br/>numpy/**/*.py"]
        C["C/C++ Comments<br/>numpy/_core/src/**/*.c"]
        Static["Static Assets<br/>doc/source/_static/*"]
    end
    
    subgraph "Build Configuration"
        ConfPy["conf.py<br/>Sphinx configuration"]
        Makefile["doc/Makefile<br/>Build automation"]
        Doxygen["Doxyfile<br/>C/C++ doc extraction"]
    end
    
    subgraph "Sphinx Extensions"
        AutoDoc["sphinx.ext.autodoc<br/>Extract Python docstrings"]
        NumPyDoc["numpydoc<br/>NumPy docstring format"]
        Breathe["breathe<br/>C/C++ API from Doxygen"]
        LinkCode["sphinx.ext.linkcode<br/>GitHub source links"]
        Intersphinx["sphinx.ext.intersphinx<br/>Cross-project links"]
        JupyterLite["jupyterlite_sphinx<br/>Interactive examples"]
        PlotDir["matplotlib.sphinxext.plot_directive"]
        IPython["IPython.sphinxext.ipython_directive"]
    end
    
    subgraph "Build Outputs"
        HTML["HTML Documentation<br/>build/html/"]
        LaTeX["LaTeX/PDF<br/>build/latex/"]
        XML["Doxygen XML<br/>build/doxygen/xml/"]
    end
    
    RST --> ConfPy
    PY --> AutoDoc
    C --> Doxygen
    Static --> HTML
    
    ConfPy --> AutoDoc
    ConfPy --> NumPyDoc
    ConfPy --> Breathe
    ConfPy --> LinkCode
    ConfPy --> Intersphinx
    ConfPy --> JupyterLite
    ConfPy --> PlotDir
    ConfPy --> IPython
    
    Makefile --> ConfPy
    Doxygen --> XML
    XML --> Breathe
    
    AutoDoc --> HTML
    NumPyDoc --> HTML
    Breathe --> HTML
    LinkCode --> HTML
    PlotDir --> HTML
    IPython --> HTML
    JupyterLite --> HTML
    
    ConfPy --> LaTeX
```

**Sources:** [doc/source/conf.py:1-114](), [doc/Makefile:1-216]()

---

## Sphinx Configuration

### Core Configuration

The main Sphinx configuration is located in `doc/source/conf.py`:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `needs_sphinx` | `'4.3'` | Minimum Sphinx version [doc/source/conf.py:12-12]() |
| `source_suffix` | `'.rst'` | reStructuredText source files [doc/source/conf.py:130-130]() |
| `default_role` | `"autolink"` | Automatic linking for backticks [doc/source/conf.py:159-159]() |
| `html_theme` | `'pydata_sphinx_theme'` | Modern responsive theme |
| `templates_path` | `['_templates']` | Custom template directory [doc/source/conf.py:127-127]() |

**Sources:** [doc/source/conf.py:11-162]()

### Extension Configuration

The documentation system uses numerous Sphinx extensions for specialized functionality:

Title: Sphinx Extension Ecosystem
```mermaid
graph LR
    subgraph "Core Extensions"
        autodoc["sphinx.ext.autodoc"]
        numpydoc["numpydoc"]
        autosummary["sphinx.ext.autosummary"]
    end
    
    subgraph "API Documentation"
        intersphinx["sphinx.ext.intersphinx"]
        linkcode["sphinx.ext.linkcode<br/>or numpydoc.linkcode"]
        breathe["breathe<br/>optional"]
    end
    
    subgraph "Content Enhancement"
        plot["matplotlib.sphinxext.plot_directive"]
        ipython_console["IPython.sphinxext.ipython_console_highlighting"]
        ipython_dir["IPython.sphinxext.ipython_directive"]
        mathjax["sphinx.ext.mathjax"]
        graphviz["sphinx.ext.graphviz"]
    end
    
    subgraph "Interactive Features"
        jupyterlite["jupyterlite_sphinx"]
        copybutton["sphinx_copybutton"]
        design["sphinx_design"]
    end
    
    subgraph "Quality Checks"
        doctest["sphinx.ext.doctest"]
        coverage["sphinx.ext.coverage"]
    end
```

**Sources:** [doc/source/conf.py:97-114]()

### Extension Details

**numpydoc Extension:**
- Parses NumPy-style docstrings with sections like Parameters, Returns, Examples [doc/source/conf.py:99-99]().
- Used extensively to maintain the standard documented in the `How-to` guides [doc/source/dev/howto-docs.rst:156-174]().

**breathe Extension:**
- Integrates C/C++ API documentation generated by Doxygen.
- The build system checks for `doxygen` availability and appends `breathe` to the extensions list if present [doc/source/conf.py:116-125]().

**jupyterlite_sphinx Extension:**
- Enables interactive examples via Pyodide.
- Configured in `doc/source/conf.py` [doc/source/conf.py:113-113]().

**Sources:** [doc/source/conf.py:97-125](), [doc/source/dev/howto-docs.rst:156-174]()

---

## Theming and Styling

### PyData Sphinx Theme

NumPy uses the `pydata_sphinx_theme` with extensive customization. The configuration includes settings for the logo, navigation depth, and header links [doc/source/conf.py:255-297]().

### Custom CSS

Custom styling is defined in `doc/source/_static/numpy.css`:

Title: CSS Selectors and Code Styling Entities
```mermaid
graph TB
    subgraph "Custom Styling Entities"
        navbar[".navbar-brand img<br/>75px height"]
        body["body<br/>Open Sans font"]
        legacy[".admonition-legacy<br/>Warning border/color"]
        jupyter[".try_examples_button<br/>Info background, hover scale"]
        dark["[data-theme=dark]<br/>SVG inversion"]
    end
```

Key CSS customizations:
- Font family: 'Open Sans' for body [doc/source/_static/numpy.css:12-12]().
- Navbar brand image: 75px height [doc/source/_static/numpy.css:3-5]().
- Legacy admonition: Uses warning colors [doc/source/_static/numpy.css:57-67]().
- Interactive example buttons: Info color background, hover scale animation [doc/source/_static/numpy.css:71-93]().

**Sources:** [doc/source/_static/numpy.css:1-103]()

---

## Build Process

The build process is managed through `doc/Makefile` and the `spin` utility:

Title: Documentation Build Pipeline
```mermaid
graph TB
    subgraph "Input Validation"
        version_check["version-check<br/>Verify NumPy version matches git"]
    end
    
    subgraph "Pre-processing"
        preprocess["preprocess.py<br/>Prepare source files"]
        doxygen["Doxygen<br/>Extract C/C++ docs"]
        generate["generate-stamp<br/>Trigger autosummary"]
    end
    
    subgraph "Sphinx Build"
        sphinx_html["SPHINXBUILD -b html<br/>Generate HTML"]
        sphinx_latex["SPHINXBUILD -b latex<br/>Generate LaTeX"]
    end
    
    subgraph "Post-processing"
        postprocess_html["postprocess.py html<br/>Clean HTML files"]
        postprocess_tex["postprocess.py tex<br/>Clean LaTeX files"]
    end
    
    version_check --> preprocess
    preprocess --> doxygen
    preprocess --> generate
    doxygen --> sphinx_html
    generate --> sphinx_html
    generate --> sphinx_latex
    sphinx_html --> postprocess_html
    sphinx_latex --> postprocess_tex
```

**Sources:** [doc/Makefile:138-182](), [doc/source/dev/development_environment.rst:118-126]()

### Build Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `html` | `make html` | Build HTML documentation [doc/Makefile:143-156]() |
| `latex` | `make latex` | Build LaTeX documentation [doc/Makefile:172-182]() |
| `clean` | `make clean` | Remove all generated files [doc/Makefile:51-56]() |
| `dist` | `make dist` | Create distribution archive [doc/Makefile:96-106]() |

### Version Checking

The build system enforces version consistency between the installed NumPy and the repository state [doc/Makefile:79-93]().

**Sources:** [doc/Makefile:76-93]()

---

## Source Code Linking

NumPy documentation includes links to the source code on GitHub. The `conf.py` includes logic to resolve object names to file paths and line numbers [doc/source/conf.py:513-611]().

**Special Handling:**
- The function `replace_scalar_type_names` renames scalar types to canonical names so Sphinx can find them [doc/source/conf.py:24-78]().
- It identifies if the build is "free-threaded" (GIL disabled) via `sysconfig.get_config_var('Py_GIL_DISABLED')` to adjust C-level structure modeling [doc/source/conf.py:21-49]().

**Sources:** [doc/source/conf.py:21-78](), [doc/source/conf.py:513-611]()

---

## Custom Directives

### LegacyDirective

The documentation system provides a custom `.. legacy::` directive for marking legacy submodules [doc/source/conf.py:172-241]().

Title: LegacyDirective Implementation Flow
```mermaid
graph LR
    directive["LegacyDirective<br/>docutils Directive"]
    node["nodes.admonition"]
    style["admonition-legacy CSS class"]
    
    directive --> node
    node --> style
```

**Usage:**
```rst
.. legacy:: submodule
```
The directive automatically prepends a standard warning text: *"This submodule is considered legacy and will no longer receive updates..."* [doc/source/conf.py:191-193]().

**Sources:** [doc/source/conf.py:172-241]()

---

## Automated Deployment

Documentation is automatically built and deployed via CircleCI [ .circleci/config.yml:163-174 ]().

Title: CircleCI Documentation Deployment Workflow
```mermaid
graph TB
    subgraph "CircleCI Workflow"
        build_job["Job: build<br/>spin docs"]
        deploy_job["Job: deploy<br/>push_docs_to_repo.py"]
    end
    
    subgraph "Code Entities"
        script["tools/ci/push_docs_to_repo.py"]
        devdocs["git@github.com:numpy/devdocs.git"]
        neps["git@github.com:numpy/neps.git"]
    end
    
    build_job --> deploy_job
    deploy_job --> script
    script --> devdocs
    script --> neps
```

**Deployment Details:**
- The `build` job runs `spin docs` with `SPHINXOPTS="-W -n"` to treat warnings as errors [ .circleci/config.yml:71-71 ]().
- The `deploy` job uses `tools/ci/push_docs_to_repo.py` to push HTML output to the `devdocs` and `neps` repositories [ .circleci/config.yml:129-162 ]().
- Automated deployment only occurs on the `main` branch [ .circleci/config.yml:173-173 ]().

**Sources:** [.circleci/config.yml:16-174](), [tools/ci/push_docs_to_repo.py:1-76]()

---

## Documentation Validation

NumPy uses specialized tools to ensure documentation consistency:

- **Refguide Check:** `tools/refguide_check.py` verifies that objects in a submodule's `__all__` correspond to those in the reference guide [tools/refguide_check.py:5-6]().
- **Doctests:** Checks validity of code samples in docstrings and RST files [tools/refguide_check.py:19-27]().
- **Autosummary:** Validates that module-level docstrings reflect the module's contents [ .circleci/config.yml:99-100 ]().

**Sources:** [tools/refguide_check.py:1-110](), [.circleci/config.yml:92-102]()

---

# Page: C API and Extension Development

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

# Page: Array C API

# Array C API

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
- [numpy/__init__.cython-30.pxd](numpy/__init__.cython-30.pxd)
- [numpy/__init__.pxd](numpy/__init__.pxd)
- [numpy/_core/code_generators/cversions.txt](numpy/_core/code_generators/cversions.txt)
- [numpy/_core/code_generators/numpy_api.py](numpy/_core/code_generators/numpy_api.py)
- [numpy/_core/include/numpy/_neighborhood_iterator_imp.h](numpy/_core/include/numpy/_neighborhood_iterator_imp.h)
- [numpy/_core/include/numpy/arrayscalars.h](numpy/_core/include/numpy/arrayscalars.h)
- [numpy/_core/include/numpy/ndarrayobject.h](numpy/_core/include/numpy/ndarrayobject.h)
- [numpy/_core/include/numpy/ndarraytypes.h](numpy/_core/include/numpy/ndarraytypes.h)
- [numpy/_core/include/numpy/npy_2_compat.h](numpy/_core/include/numpy/npy_2_compat.h)
- [numpy/_core/include/numpy/numpyconfig.h](numpy/_core/include/numpy/numpyconfig.h)
- [numpy/_core/include/numpy/ufuncobject.h](numpy/_core/include/numpy/ufuncobject.h)
- [numpy/_core/src/multiarray/_multiarray_tests.c.src](numpy/_core/src/multiarray/_multiarray_tests.c.src)
- [numpy/_core/src/multiarray/arrayobject.c](numpy/_core/src/multiarray/arrayobject.c)
- [numpy/_core/src/multiarray/conversion_utils.c](numpy/_core/src/multiarray/conversion_utils.c)
- [numpy/_core/src/multiarray/number.c](numpy/_core/src/multiarray/number.c)
- [numpy/_core/tests/examples/cython/checks.pyx](numpy/_core/tests/examples/cython/checks.pyx)
- [numpy/_core/tests/examples/cython/meson.build](numpy/_core/tests/examples/cython/meson.build)
- [numpy/_core/tests/examples/limited_api/limited_api1.c](numpy/_core/tests/examples/limited_api/limited_api1.c)
- [numpy/_core/tests/examples/limited_api/limited_api2.pyx](numpy/_core/tests/examples/limited_api/limited_api2.pyx)
- [numpy/_core/tests/examples/limited_api/meson.build](numpy/_core/tests/examples/limited_api/meson.build)
- [numpy/_core/tests/test_cython.py](numpy/_core/tests/test_cython.py)
- [numpy/_core/tests/test_limited_api.py](numpy/_core/tests/test_limited_api.py)
- [numpy/_globals.py](numpy/_globals.py)
- [numpy/ctypeslib/_ctypeslib.py](numpy/ctypeslib/_ctypeslib.py)
- [numpy/random/_examples/cython/meson.build](numpy/random/_examples/cython/meson.build)
- [numpy/random/tests/test_extending.py](numpy/random/tests/test_extending.py)
- [numpy/testing/_private/extbuild.py](numpy/testing/_private/extbuild.py)
- [numpy/tests/test_ctypeslib.py](numpy/tests/test_ctypeslib.py)
- [numpy/tests/test_lazyloading.py](numpy/tests/test_lazyloading.py)
- [numpy/tests/test_reloading.py](numpy/tests/test_reloading.py)
- [tools/check_installed_files.py](tools/check_installed_files.py)
- [tools/swig/README](tools/swig/README)
- [tools/swig/numpy.i](tools/swig/numpy.i)
- [tools/swig/pyfragments.swg](tools/swig/pyfragments.swg)
- [tools/swig/test/Array.i](tools/swig/test/Array.i)
- [tools/swig/test/ArrayZ.cxx](tools/swig/test/ArrayZ.cxx)
- [tools/swig/test/ArrayZ.h](tools/swig/test/ArrayZ.h)
- [tools/swig/test/Flat.cxx](tools/swig/test/Flat.cxx)
- [tools/swig/test/Flat.h](tools/swig/test/Flat.h)
- [tools/swig/test/Flat.i](tools/swig/test/Flat.i)
- [tools/swig/test/Makefile](tools/swig/test/Makefile)

</details>



The NumPy Array C API provides low-level access to NumPy's array functionality through C functions and macros. It allows extension developers to create, manipulate, and access NumPy arrays efficiently from C code. This page documents the core Array C API components, including the `PyArrayObject` structure, NumPy 2.x compatibility, and interfaces for Cython and SWIG.

## Overview of the Array C API

The Array C API serves as the foundation for interacting with NumPy arrays at the C level. It provides functions and macros for:
- Accessing array structure and data.
- Creating arrays from various sources.
- Working with data types and descriptors.
- Converting between Python objects and arrays.

### Natural Language to Code Entity Space: API Architecture
This diagram maps high-level concepts to the specific C structures and functions defined in the codebase.

```mermaid
graph TD
    subgraph "Python Layer"
        py_api["Python API"]
        py_array["ndarray Object"]
    end
    
    subgraph "C API Interface Layer (ndarrayobject.h)"
        array_api["Array C API"]
        array_macros["PyArray_NDIM, PyArray_DATA"]
        array_functions["PyArray_New, PyArray_FromAny"]
    end
    
    subgraph "C Implementation (ndarraytypes.h)"
        array_obj["PyArrayObject"]
        array_descr["PyArray_Descr"]
        array_data["Raw Data Buffer"]
    end
    
    py_api --> py_array
    py_array --> array_api
    array_api --> array_macros
    array_api --> array_functions
    array_macros --> array_obj
    array_functions --> array_obj
    array_obj --> array_descr
    array_obj --> array_data
```

Sources: [doc/source/reference/c-api/array.rst:1-43](), [doc/source/reference/c-api/types-and-structures.rst:64-111](), [numpy/_core/include/numpy/ndarraytypes.h:1-100]()

## Array Structure and Data Access

At the core of NumPy's C API is the `PyArrayObject` structure, which is the C representation of a Python `ndarray`. All instances of `ndarray` (and its subclasses) use this structure internally.

### PyArrayObject Structure

The `PyArrayObject` structure (also aliased as `NPY_AO`) contains the following key components:

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Object Head | `PyObject_HEAD` | Standard Python object header (refcount, type pointer) [doc/source/reference/c-api/types-and-structures.rst:103-110]() |
| Data Pointer | `char *data` | Pointer to the first element of the array [doc/source/reference/c-api/types-and-structures.rst:112-117]() |
| Dimensions | `int nd` | Number of dimensions (rank). Max 64 in NumPy 2.0 [doc/source/reference/c-api/types-and-structures.rst:118-130]() |
| Shape | `npy_intp *dimensions` | Array of sizes for each dimension [doc/source/reference/c-api/types-and-structures.rst:131-138]() |
| Strides | `npy_intp *strides` | Bytes to skip to reach the next element in each dimension [doc/source/reference/c-api/types-and-structures.rst:139-143]() |
| Base Object | `PyObject *base` | The object owning the memory (if this is a view) [doc/source/reference/c-api/types-and-structures.rst:145-158]() |
| Descriptor | `PyArray_Descr *descr` | Pointer to the data-type descriptor [doc/source/reference/c-api/types-and-structures.rst:159-160]() |
| Flags | `int flags` | Bitmask for array properties (e.g., `NPY_ARRAY_C_CONTIGUOUS`) [doc/source/reference/c-api/array.rst:33-35]() |

Direct access to these fields is deprecated. Developers must use the `PyArray_*` macros for ABI compatibility [doc/source/reference/c-api/types-and-structures.rst:79-84]().

Sources: [doc/source/reference/c-api/types-and-structures.rst:74-160](), [numpy/_core/include/numpy/ndarraytypes.h:41-43]()

### Array Data Access Macros

NumPy provides a set of macros in `ndarraytypes.h` to access array properties safely:

| Macro | Functionality |
|-------|---------------|
| `PyArray_NDIM(arr)` | Returns the number of dimensions [doc/source/reference/c-api/array.rst:29-31]() |
| `PyArray_FLAGS(arr)` | Returns the array flags integer [doc/source/reference/c-api/array.rst:33-35]() |
| `PyArray_TYPE(arr)` | Returns the builtin typenumber (e.g., `NPY_DOUBLE`) [doc/source/reference/c-api/array.rst:37-39]() |
| `PyArray_DATA(arr)` | Returns a `void *` pointer to the data buffer [doc/source/reference/c-api/array.rst:77-87]() |
| `PyArray_DIMS(arr)` | Returns a pointer to the shape array [doc/source/reference/c-api/array.rst:88-93]() |
| `PyArray_STRIDES(arr)` | Returns a pointer to the strides array [doc/source/reference/c-api/array.rst:99-103]() |
| `PyArray_SIZE(arr)` | Returns the total number of elements [doc/source/reference/c-api/array.rst:120-123]() |
| `PyArray_DESCR(arr)` | Returns a borrowed reference to the `PyArray_Descr` [doc/source/reference/c-api/array.rst:148-150]() |

Sources: [doc/source/reference/c-api/array.rst:29-162](), [numpy/__init__.cython-30.pxd:297-350]()

## NumPy 2.x ABI Compatibility

The header `npy_2_compat.h` provides shims for projects targeting both NumPy 1.x and 2.x. It includes runtime dispatching for features where the ABI changed, such as the default integer type and maximum dimensions.

### Key Compatibility Shims
- **`NPY_DEFAULT_INT`**: Dispatches to `NPY_INTP` on 2.x and `NPY_LONG` on 1.x [numpy/_core/include/numpy/npy_2_compat.h:125-127]().
- **`NPY_RAVEL_AXIS`**: Replaces the use of `NPY_MAXDIMS` for indicating axis raveling [numpy/_core/include/numpy/npy_2_compat.h:94-97]().
- **`PyDataType_ELSIZE`**: Provides an inline function to access the element size, which moved in the 2.0 `PyArray_Descr` structure [numpy/_core/include/numpy/npy_2_compat.h:145-150]().

### DType Accessors
With the transition to NumPy 2.0, direct access to `PyArray_Descr` fields is restricted. The following inline functions in `npy_2_compat.h` provide the standard interface:

| Accessor | Description |
|----------|-------------|
| `PyDataType_ELSIZE(descr)` | Size of one element in bytes [numpy/_core/include/numpy/npy_2_compat.h:145-150]() |
| `PyDataType_FLAGS(descr)` | Flags associated with the data type [numpy/_core/include/numpy/npy_2_compat.h:151-160]() |

Sources: [numpy/_core/include/numpy/npy_2_compat.h:1-191]()

## External Interfaces

### Cython Interface (.pxd)
NumPy provides static type declarations for Cython in `numpy/__init__.cython-30.pxd`. This allows Cython modules to call C API functions with minimal overhead.
- **Initialization**: Cython 3.0+ automatically calls `import_array()` if a call to the NumPy C API is detected [numpy/__init__.cython-30.pxd:3-5]().
- **Type Mapping**: Maps C types like `npy_intp`, `npy_float64`, and `npy_complex128` to Cython types [numpy/__init__.cython-30.pxd:29-89]().

### SWIG Interface (numpy.i)
The `tools/swig/numpy.i` file provides fragments and typemaps for wrapping C/C++ functions that take NumPy arrays as arguments.
- **Macros**: Defines `array_type`, `array_dimensions`, and `array_data` to abstract version-specific C API calls [tools/swig/numpy.i:73-101]().
- **Fragments**: Contains utility functions like `typecode_string` for debugging and error reporting [tools/swig/numpy.i:130-158]().

### Code Entity Mapping: Extension Interfaces

```mermaid
graph TD
    subgraph "Cython (.pxd)"
        c_pxd["numpy/__init__.cython-30.pxd"]
        c_types["ctypedef npy_intp"]
        c_enum["NPY_TYPES"]
    end
    
    subgraph "SWIG (numpy.i)"
        s_i["tools/swig/numpy.i"]
        s_frag["NumPy_Macros Fragment"]
        s_type["type_match()"]
    end
    
    subgraph "C API Core"
        c_core["ndarraytypes.h"]
        c_compat["npy_2_compat.h"]
    end
    
    c_pxd --> c_core
    s_i --> c_core
    c_pxd -.-> c_compat
    s_i -.-> c_compat
```

Sources: [numpy/__init__.cython-30.pxd:1-256](), [tools/swig/numpy.i:1-166]()

## Creating Arrays

### Array Creation Functions

| Function | Purpose |
|----------|---------|
| `PyArray_FromAny` | The most general function for converting any Python object to an ndarray [doc/source/reference/c-api/array.rst:184-185]() |
| `PyArray_NewLikeArray` | Creates a new array with the same attributes as a prototype array [doc/source/reference/c-api/array.rst:221-235]() |
| `PyArray_Pack` | Preferred method in NumPy 2.0 for setting single array elements from Python objects [doc/source/reference/c-api/array.rst:41-53]() |

Sources: [doc/source/reference/c-api/array.rst:41-235]()

---

# Page: Creating Custom Ufuncs

# Creating Custom Ufuncs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/neps/Makefile](doc/neps/Makefile)
- [doc/neps/_static/casting_flow.svg](doc/neps/_static/casting_flow.svg)
- [doc/neps/_static/dtype_hierarchy.svg](doc/neps/_static/dtype_hierarchy.svg)
- [doc/neps/_static/nep-0041-mindmap.svg](doc/neps/_static/nep-0041-mindmap.svg)
- [doc/neps/nep-0025-missing-data-3.rst](doc/neps/nep-0025-missing-data-3.rst)
- [doc/neps/nep-0027-zero-rank-arrays.rst](doc/neps/nep-0027-zero-rank-arrays.rst)
- [doc/neps/nep-0040-legacy-datatype-impl.rst](doc/neps/nep-0040-legacy-datatype-impl.rst)
- [doc/neps/nep-0041-improved-dtype-support.rst](doc/neps/nep-0041-improved-dtype-support.rst)
- [doc/neps/nep-0042-new-dtypes.rst](doc/neps/nep-0042-new-dtypes.rst)
- [doc/neps/nep-0043-extensible-ufuncs.rst](doc/neps/nep-0043-extensible-ufuncs.rst)
- [doc/neps/nep-0053-c-abi-evolution.rst](doc/neps/nep-0053-c-abi-evolution.rst)
- [doc/neps/tools/build_index.py](doc/neps/tools/build_index.py)
- [doc/release/upcoming_changes/31662.improvement.rst](doc/release/upcoming_changes/31662.improvement.rst)
- [doc/source/f2py/f2py.getting-started.rst](doc/source/f2py/f2py.getting-started.rst)
- [doc/source/f2py/index.rst](doc/source/f2py/index.rst)
- [doc/source/f2py/python-usage.rst](doc/source/f2py/python-usage.rst)
- [doc/source/f2py/signature-file.rst](doc/source/f2py/signature-file.rst)
- [doc/source/f2py/usage.rst](doc/source/f2py/usage.rst)
- [doc/source/reference/c-api/array.rst](doc/source/reference/c-api/array.rst)
- [doc/source/reference/c-api/config.rst](doc/source/reference/c-api/config.rst)
- [doc/source/reference/c-api/coremath.rst](doc/source/reference/c-api/coremath.rst)
- [doc/source/reference/c-api/dtype.rst](doc/source/reference/c-api/dtype.rst)
- [doc/source/reference/c-api/iterator.rst](doc/source/reference/c-api/iterator.rst)
- [doc/source/reference/c-api/types-and-structures.rst](doc/source/reference/c-api/types-and-structures.rst)
- [doc/source/reference/c-api/ufunc.rst](doc/source/reference/c-api/ufunc.rst)
- [doc/source/reference/internals.code-explanations.rst](doc/source/reference/internals.code-explanations.rst)
- [doc/source/user/basics.io.genfromtxt.rst](doc/source/user/basics.io.genfromtxt.rst)
- [doc/source/user/basics.rec.rst](doc/source/user/basics.rec.rst)
- [doc/source/user/c-info.beyond-basics.rst](doc/source/user/c-info.beyond-basics.rst)
- [doc/source/user/c-info.how-to-extend.rst](doc/source/user/c-info.how-to-extend.rst)
- [doc/source/user/c-info.python-as-glue.rst](doc/source/user/c-info.python-as-glue.rst)
- [doc/source/user/c-info.ufunc-tutorial.rst](doc/source/user/c-info.ufunc-tutorial.rst)
- [doc/source/user/numpy-for-matlab-users.rst](doc/source/user/numpy-for-matlab-users.rst)
- [numpy/_core/src/_simd/_simd.c](numpy/_core/src/_simd/_simd.c)
- [numpy/_core/src/_simd/_simd_inc.h.src](numpy/_core/src/_simd/_simd_inc.h.src)
- [numpy/_core/src/multiarray/buffer.c](numpy/_core/src/multiarray/buffer.c)
- [numpy/_core/src/multiarray/stringdtype/static_string.c](numpy/_core/src/multiarray/stringdtype/static_string.c)
- [numpy/_core/src/multiarray/stringdtype/static_string.h](numpy/_core/src/multiarray/stringdtype/static_string.h)
- [numpy/_core/src/umath/_operand_flag_tests.c](numpy/_core/src/umath/_operand_flag_tests.c)
- [numpy/_core/src/umath/_rational_tests.c](numpy/_core/src/umath/_rational_tests.c)
- [numpy/_core/src/umath/_struct_ufunc_tests.c](numpy/_core/src/umath/_struct_ufunc_tests.c)
- [numpy/_core/src/umath/_umath_tests.c.src](numpy/_core/src/umath/_umath_tests.c.src)
- [numpy/_core/src/umath/legacy_array_method.c](numpy/_core/src/umath/legacy_array_method.c)
- [numpy/_core/src/umath/reduction.c](numpy/_core/src/umath/reduction.c)
- [numpy/_core/src/umath/wrapping_array_method.c](numpy/_core/src/umath/wrapping_array_method.c)
- [numpy/_core/tests/examples/limited_api/limited_api_latest.c](numpy/_core/tests/examples/limited_api/limited_api_latest.c)
- [numpy/f2py/__init__.py](numpy/f2py/__init__.py)
- [numpy/linalg/umath_linalg.cpp](numpy/linalg/umath_linalg.cpp)

</details>



This page documents how to create custom universal functions (ufuncs) in NumPy using the C API. Ufuncs are functions that operate on `ndarray` objects element-by-element, supporting array broadcasting, type casting, and multi-dimensional looping. Creating a custom ufunc allows you to implement high-performance compiled loops that integrate seamlessly with NumPy's machinery.

## Overview of Ufunc Creation

To create a ufunc, you must provide a 1-D loop for each data type you wish to support. The ufunc machinery then handles broadcasting, N-dimensional looping, and automatic type conversions [doc/source/user/c-info.ufunc-tutorial.rst:25-37]().

### Natural Language to Code Entity Mapping
The following diagram bridges the conceptual goal of a custom operation to the specific NumPy C API entities required to realize it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want a fast element-wise logit function'"]
    end

    subgraph "Code Entity Space"
        B["PyUFunc_FromFuncAndData()"]
        C["PyUFuncGenericFunction"]
        D["Loop Function (C)"]
        E["Type Signature Array"]
        G["wrapping_array_method.c"]
        H["legacy_array_method.c"]
    end

    A -->|"Implemented via"| D
    D -->|"Matches signature"| C
    C -->|"Passed to"| B
    E -->|"Defines types for"| B
    B -->|"Returns"| F["PyObject* (Ufunc)"]
    G -->|"Provides modern wrapping for"| B
    H -->|"Handles backward compat for"| B
end
```
Sources:
- [doc/source/user/c-info.ufunc-tutorial.rst:25-43]()
- [doc/source/user/c-info.ufunc-tutorial.rst:321-340]()
- [numpy/_core/src/umath/wrapping_array_method.c:1-50]()
- [numpy/_core/src/umath/legacy_array_method.c:1-50]()

## The Loop Function

The core of a ufunc is the inner loop function. This function must follow a specific signature defined by `PyUFuncGenericFunction`.

### Function Signature
```c
void loop_function(char **args, npy_intp const *dimensions, npy_intp const *steps, void *data)
```
- **`args`**: An array of pointers to the data for the input and output arrays.
- **`dimensions`**: A pointer to the size of the dimension to loop over.
- **`steps`**: The number of bytes to skip to get to the next element in each array.
- **`data`**: Arbitrary data passed when the ufunc was created [doc/source/user/c-info.ufunc-tutorial.rst:321-340]().

### Example: Logit Loop (Double Precision)
[doc/source/user/c-info.ufunc-tutorial.rst:342-363]()
```c
static void double_logit(char **args, npy_intp const *dimensions,
                         npy_intp const *steps, void *data)
{
    npy_intp i;
    npy_intp n = dimensions[0];
    char *in = args[0], *out = args[1];
    npy_intp in_step = steps[0], out_step = steps[1];

    double tmp;

    for (i = 0; i < n; i++) {
        /* Implementation of logit(p) = log(p/(1-p)) */
        tmp = *(double *)in;
        tmp /= 1 - tmp;
        *((double *)out) = log(tmp);

        in += in_step;
        out += out_step;
    }
}
```
Sources:
- [doc/source/user/c-info.ufunc-tutorial.rst:321-363]()

## Registering the Ufunc

Once the loops are defined, you register them using `PyUFunc_FromFuncAndData`. This function creates the Python object that represents the ufunc.

### Data Flow for Registration
```mermaid
flowchart LR
    subgraph "Input Preparation"
        funcs["Loop Functions Array<br/>(PyUFuncGenericFunction*)"]
        data["Data Pointers Array<br/>(void**)"]
        types["Type Codes Array<br/>(char*)"]
    end

    subgraph "NumPy Ufunc Machinery"
        registry["PyUFunc_FromFuncAndData"]
        resolver["Type Resolution (NEP 43)"]
    end

    funcs --> registry
    data --> registry
    types --> registry
    registry --> resolver
    resolver --> ufunc_obj["PyObject* (Ufunc)"]
    ufunc_obj --> module["PyModule_AddObject"]
```
Sources:
- [doc/source/user/c-info.ufunc-tutorial.rst:410-435]()
- [doc/neps/nep-0043-extensible-ufuncs.rst:1-100]()

### Implementation Example
The following snippet demonstrates creating a ufunc with one input and one output (`nin=1`, `nout=1`) [doc/source/user/c-info.ufunc-tutorial.rst:410-435]().

```c
PyUFuncGenericFunction funcs[1] = {&double_logit};
static char types[2] = {NPY_DOUBLE, NPY_DOUBLE};
static void *data[1] = {NULL};

PyObject *logit_ufunc = PyUFunc_FromFuncAndData(
    funcs, data, types, 1, 1, 1, PyUFunc_None, "logit",
    "logit_docstring", 0);
```
Sources:
- [doc/source/user/c-info.ufunc-tutorial.rst:410-435]()

## Modern Extensibility (NEP 42/43)

NumPy 2.0 and recent versions introduced a new system for DType and Ufunc extensibility to replace legacy mechanisms. This involves:
- **`wrapping_array_method.c`**: Implements the logic to wrap low-level loops into the new `BoundArrayMethod` system [numpy/_core/src/umath/wrapping_array_method.c:10-80]().
- **`legacy_array_method.c`**: Provides a shim for ufuncs created with the older C-API to work within the new dispatching architecture [numpy/_core/src/umath/legacy_array_method.c:15-90]().

For complex operations like linear algebra, `umath_linalg.cpp` serves as a primary example of how NumPy integrates external libraries (like LAPACK/BLAS) into the ufunc machinery by defining specialized loops that handle matrix blocks [numpy/linalg/umath_linalg.cpp:98-190]().

Sources:
- [doc/neps/nep-0042-new-dtypes.rst:1-50]()
- [doc/neps/nep-0043-extensible-ufuncs.rst:1-50]()
- [numpy/_core/src/umath/wrapping_array_method.c:1-100]()
- [numpy/linalg/umath_linalg.cpp:98-190]()

## Integration and Build System

Custom ufuncs are typically distributed as C extension modules. To build these, NumPy recommends using `meson-python` (the modern standard) or `setuptools` [doc/source/user/c-info.ufunc-tutorial.rst:160-165]().

### Module Initialization
Every extension must have an initialization function (e.g., `PyInit_ufunc_example`). This function must call `import_array()` and `import_ufunc()` to prevent segmentation faults when accessing the NumPy C-API [doc/source/user/c-info.how-to-extend.rst:53-67]().

```c
PyMODINIT_FUNC PyInit_ufunc_example(void) {
    PyObject *m, *d, *logit;
    m = PyModule_Create(&moduledef);
    if (!m) return NULL;

    import_array();
    import_ufunc();

    /* Create and add ufunc to module */
    // ... PyUFunc_FromFuncAndData code ...
    PyModule_AddObject(m, "logit", logit);

    return m;
}
```
Sources:
- [doc/source/user/c-info.how-to-extend.rst:53-78]()
- [doc/source/user/c-info.ufunc-tutorial.rst:437-465]()

## Advanced Iteration Patterns

While standard ufuncs use the internal `ufunc` machinery, you may sometimes need more control over iteration using the `PyArrayIterObject` or `PyArrayMultiIterObject`.

| Iterator Type | Usage | Key Members |
| :--- | :--- | :--- |
| `PyArrayIterObject` | Single array iteration [doc/source/user/c-info.beyond-basics.rst:35-45]() | `size`, `index`, `dataptr` |
| `PyArrayMultiIterObject` | Broadcasting multiple arrays [doc/source/user/c-info.beyond-basics.rst:164-167]() | `numiter`, `iters[i]` |

### Multi-Array Broadcasting in C
To simulate ufunc-like broadcasting manually, use `PyArray_MultiIterNew`:
```c
iter = PyArray_MultiIterNew(2, obj1, obj2);
while (iter->index < iter->size) {
    /* Process data at iter->iters[0]->dataptr and iter->iters[1]->dataptr */
    PyArray_MultiIter_NEXT(iter);
}
```
Sources:
- [doc/source/user/c-info.beyond-basics.rst:145-154]()
- [doc/source/user/c-info.beyond-basics.rst:164-175]()

## Key Functions Summary

| Function | Purpose |
| :--- | :--- |
| `PyUFunc_FromFuncAndData` | Creates a new ufunc from an array of 1-D loop functions [doc/source/user/c-info.ufunc-tutorial.rst:410-435](). |
| `import_ufunc()` | Required macro to initialize the ufunc C-API in an extension [doc/source/user/c-info.how-to-extend.rst:53-67](). |
| `PyArray_IterNew()` | Creates a basic N-dimensional array iterator [doc/source/user/c-info.beyond-basics.rst:35-45](). |
| `PyArray_ITER_NEXT()` | Macro to advance a single-array iterator [doc/source/user/c-info.beyond-basics.rst:48-50](). |
| `PyArray_Pack()` | Modern replacement for `PyArray_SETITEM` for setting array elements [doc/source/reference/c-api/array.rst:41-54](). |

Sources:
- [doc/source/user/c-info.ufunc-tutorial.rst:410-435]()
- [doc/source/user/c-info.how-to-extend.rst:53-67]()
- [doc/source/user/c-info.beyond-basics.rst:35-50]()
- [doc/source/reference/c-api/array.rst:41-54]()

---

# Page: Type Stubs and Static Typing

# Type Stubs and Static Typing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stubtest.yml](.github/workflows/stubtest.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [numpy/__init__.pyi](numpy/__init__.pyi)
- [numpy/_core/defchararray.pyi](numpy/_core/defchararray.pyi)
- [numpy/_core/fromnumeric.pyi](numpy/_core/fromnumeric.pyi)
- [numpy/_core/getlimits.pyi](numpy/_core/getlimits.pyi)
- [numpy/_core/numerictypes.pyi](numpy/_core/numerictypes.pyi)
- [numpy/_core/strings.pyi](numpy/_core/strings.pyi)
- [numpy/_typing/__init__.py](numpy/_typing/__init__.py)
- [numpy/_typing/_add_docstring.py](numpy/_typing/_add_docstring.py)
- [numpy/_typing/_array_like.py](numpy/_typing/_array_like.py)
- [numpy/_typing/_char_codes.py](numpy/_typing/_char_codes.py)
- [numpy/_typing/_dtype_like.py](numpy/_typing/_dtype_like.py)
- [numpy/_typing/_nbit.py](numpy/_typing/_nbit.py)
- [numpy/_typing/_nbit_base.py](numpy/_typing/_nbit_base.py)
- [numpy/_typing/_nbit_base.pyi](numpy/_typing/_nbit_base.pyi)
- [numpy/_typing/_nested_sequence.py](numpy/_typing/_nested_sequence.py)
- [numpy/_typing/_scalars.py](numpy/_typing/_scalars.py)
- [numpy/_typing/_shape.py](numpy/_typing/_shape.py)
- [numpy/core/fromnumeric.pyi](numpy/core/fromnumeric.pyi)
- [numpy/core/numerictypes.pyi](numpy/core/numerictypes.pyi)
- [numpy/ctypeslib/_ctypeslib.pyi](numpy/ctypeslib/_ctypeslib.pyi)
- [numpy/lib/_arraysetops_impl.pyi](numpy/lib/_arraysetops_impl.pyi)
- [numpy/lib/_ufunclike_impl.py](numpy/lib/_ufunclike_impl.py)
- [numpy/lib/_ufunclike_impl.pyi](numpy/lib/_ufunclike_impl.pyi)
- [numpy/ma/core.pyi](numpy/ma/core.pyi)
- [numpy/strings/__init__.pyi](numpy/strings/__init__.pyi)
- [numpy/typing/__init__.py](numpy/typing/__init__.py)
- [numpy/typing/mypy_plugin.py](numpy/typing/mypy_plugin.py)
- [numpy/typing/tests/data/fail/char.pyi](numpy/typing/tests/data/fail/char.pyi)
- [numpy/typing/tests/data/fail/fromnumeric.pyi](numpy/typing/tests/data/fail/fromnumeric.pyi)
- [numpy/typing/tests/data/fail/ma.pyi](numpy/typing/tests/data/fail/ma.pyi)
- [numpy/typing/tests/data/fail/numerictypes.pyi](numpy/typing/tests/data/fail/numerictypes.pyi)
- [numpy/typing/tests/data/fail/strings.pyi](numpy/typing/tests/data/fail/strings.pyi)
- [numpy/typing/tests/data/fail/type_check.pyi](numpy/typing/tests/data/fail/type_check.pyi)
- [numpy/typing/tests/data/mypy.ini](numpy/typing/tests/data/mypy.ini)
- [numpy/typing/tests/data/pass/arithmetic.py](numpy/typing/tests/data/pass/arithmetic.py)
- [numpy/typing/tests/data/pass/comparisons.py](numpy/typing/tests/data/pass/comparisons.py)
- [numpy/typing/tests/data/pass/ma.py](numpy/typing/tests/data/pass/ma.py)
- [numpy/typing/tests/data/pass/numerictypes.py](numpy/typing/tests/data/pass/numerictypes.py)
- [numpy/typing/tests/data/pass/scalars.py](numpy/typing/tests/data/pass/scalars.py)
- [numpy/typing/tests/data/pass/ufunclike.py](numpy/typing/tests/data/pass/ufunclike.py)
- [numpy/typing/tests/data/reveal/arithmetic.pyi](numpy/typing/tests/data/reveal/arithmetic.pyi)
- [numpy/typing/tests/data/reveal/arraysetops.pyi](numpy/typing/tests/data/reveal/arraysetops.pyi)
- [numpy/typing/tests/data/reveal/bitwise_ops.pyi](numpy/typing/tests/data/reveal/bitwise_ops.pyi)
- [numpy/typing/tests/data/reveal/char.pyi](numpy/typing/tests/data/reveal/char.pyi)
- [numpy/typing/tests/data/reveal/comparisons.pyi](numpy/typing/tests/data/reveal/comparisons.pyi)
- [numpy/typing/tests/data/reveal/constants.pyi](numpy/typing/tests/data/reveal/constants.pyi)
- [numpy/typing/tests/data/reveal/ctypeslib.pyi](numpy/typing/tests/data/reveal/ctypeslib.pyi)
- [numpy/typing/tests/data/reveal/dtype.pyi](numpy/typing/tests/data/reveal/dtype.pyi)
- [numpy/typing/tests/data/reveal/fromnumeric.pyi](numpy/typing/tests/data/reveal/fromnumeric.pyi)
- [numpy/typing/tests/data/reveal/getlimits.pyi](numpy/typing/tests/data/reveal/getlimits.pyi)
- [numpy/typing/tests/data/reveal/ma.pyi](numpy/typing/tests/data/reveal/ma.pyi)
- [numpy/typing/tests/data/reveal/mod.pyi](numpy/typing/tests/data/reveal/mod.pyi)
- [numpy/typing/tests/data/reveal/nbit_base_example.pyi](numpy/typing/tests/data/reveal/nbit_base_example.pyi)
- [numpy/typing/tests/data/reveal/ndarray_misc.pyi](numpy/typing/tests/data/reveal/ndarray_misc.pyi)
- [numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi](numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi)
- [numpy/typing/tests/data/reveal/numerictypes.pyi](numpy/typing/tests/data/reveal/numerictypes.pyi)
- [numpy/typing/tests/data/reveal/scalars.pyi](numpy/typing/tests/data/reveal/scalars.pyi)
- [numpy/typing/tests/data/reveal/strings.pyi](numpy/typing/tests/data/reveal/strings.pyi)
- [numpy/typing/tests/data/reveal/ufunclike.pyi](numpy/typing/tests/data/reveal/ufunclike.pyi)
- [numpy/typing/tests/test_runtime.py](numpy/typing/tests/test_runtime.py)
- [numpy/typing/tests/test_typing.py](numpy/typing/tests/test_typing.py)

</details>



## Purpose and Scope

This document describes NumPy's type stub system and static typing infrastructure. Type stubs are `.pyi` files that provide type annotations for NumPy's API, enabling static type checkers like `mypy` and `pyright` to validate code that uses NumPy. These stubs define the types of arrays, dtypes, scalars, and functions without containing runtime implementation code.

Since NumPy 1.20, large parts of the API have PEP 484-style type annotations [numpy/typing/__init__.py:8-13](). The system is designed to be stricter than the runtime API in specific cases to provide more helpful type safety, such as avoiding the accidental creation of object arrays from generators [numpy/typing/__init__.py:35-46]().

## Type Stub Architecture

NumPy's type stubs are organized as `.pyi` files that mirror the structure of the runtime `.py` and C extension modules. The stub system provides type information for all public APIs while maintaining compatibility with multiple platforms via a dedicated mypy plugin.

### Type Stub File Organization

```mermaid
graph TB
    subgraph "Public Type Stub Files"
        MainStub["numpy/__init__.pyi<br/>Main entry point<br/>Re-exports typing aliases"]
        MAStub["numpy/ma/core.pyi<br/>Masked array stubs<br/>MaskedArray class"]
        CoreStub["numpy/_core/fromnumeric.pyi<br/>Core function stubs<br/>reshape, take, etc."]
        CharStub["numpy/_core/defchararray.pyi<br/>String-specific array methods"]
    end
    
    subgraph "Type Definition Module"
        TypingModule["numpy._typing<br/>Internal type aliases"]
        ArrayLike["ArrayLike<br/>DTypeLike<br/>NDArray"]
        NBitBase["NBitBase<br/>Precision tracking"]
    end
    
    subgraph "Test Infrastructure"
        RevealTests["numpy/typing/tests/data/reveal/<br/>assert_type() checks"]
        FailTests["numpy/typing/tests/data/fail/<br/>Negative test cases"]
        MypyPlugin["numpy/typing/mypy_plugin.py<br/>Platform-specific types"]
    end
    
    MainStub --> TypingModule
    MAStub --> TypingModule
    CoreStub --> TypingModule
    CharStub --> TypingModule
    
    TypingModule --> ArrayLike
    TypingModule --> NBitBase
    
    RevealTests -.validates.-> MainStub
    FailTests -.validates.-> MainStub
    MypyPlugin -.augments.-> MainStub
```

**Sources:**
- [numpy/__init__.pyi:18-119]()
- [numpy/typing/__init__.py:1-186]()
- [numpy/ma/core.pyi:68-105]()
- [numpy/_core/fromnumeric.pyi:29-52]()

### Key Type Stub Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `numpy.__init__.pyi` | Main module stub | Defines public API types and exports from submodules like `linalg`, `ma`, and `random` [numpy/__init__.pyi:176-193](). |
| `numpy.typing` | Public typing API | User-facing aliases like `ArrayLike`, `DTypeLike`, and `NDArray` [numpy/typing/__init__.py:184-186](). |
| `numpy._typing` | Internal types | Private aliases used across stubs to maintain consistency (e.g., `_ShapeLike`, `_ScalarLike_co`) [numpy/_typing/__init__.py:1-146](). |
| `mypy_plugin.py` | Mypy extension | Handles platform-specific precision (e.g., `intp`) and removes unavailable extended-precision types like `float128` [numpy/typing/mypy_plugin.py:1-16](). |

**Sources:**
- [numpy/__init__.pyi:176-193]()
- [numpy/typing/__init__.py:184-186]()
- [numpy/typing/mypy_plugin.py:1-16]()

## Core Type System

NumPy's type system centers around three key generic types: `ndarray`, `dtype`, and `generic` (scalar types).

### Array Type Hierarchy

The `NDArray` type is a common alias for `ndarray` where the shape is `_AnyShape` (unknown number of dimensions) [numpy/_typing/_array_like.py:15]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ndarray_code["ndarray[ShapeT, DTypeT]"]
        dtype_code["dtype[ScalarT]"]
        generic_code["generic"]
    end

    ndarray_code -- "has" --> dtype_code
    dtype_code -- "describes" --> generic_code
    
    generic_code --> number["number"]
    number --> integer["integer"]
    number --> floating["floating"]
    number --> complexfloating["complexfloating"]
    
    integer --> int64["int64"]
    floating --> float64["float64"]
    complexfloating --> complex128["complex128"]
    
    subgraph "Specialized Wrappers"
        MaskedArray["MaskedArray[ShapeT, DTypeT]"]
        chararray["chararray[ShapeT, DTypeT]"]
    end
    
    MaskedArray -- "wraps" --> ndarray_code
    chararray -- "wraps" --> ndarray_code
```

**Sources:**
- [numpy/ma/core.pyi:309-312]()
- [numpy/_typing/_array_like.py:15-53]()
- [numpy/_core/defchararray.pyi:106]()

### Type Parameters and Precision

The precision of `numpy.number` subclasses is treated as an invariant generic parameter (using `NBitBase`) to simplify precision-based casting [numpy/typing/__init__.py:81-84](). 

*Note: `NBitBase` and the `mypy_plugin` are deprecated as of NumPy 2.3 in favor of platform-agnostic static type inference [numpy/typing/__init__.py:99-130](); [numpy/typing/mypy_plugin.py:20-25]().*

| Type Parameter | Bound | Purpose |
|----------------|-------|---------|
| `ScalarT` | `np.generic` | The underlying scalar type of an array or dtype [numpy/_typing/_array_like.py:15](). |
| `ShapeT` | `_Shape` | The dimensions of the array (e.g., `tuple[int, int]`) [numpy/_core/defchararray.pyi:91](). |
| `DTypeT` | `np.dtype` | The specific dtype object [numpy/_typing/_array_like.py:23](). |

**Sources:**
- [numpy/typing/__init__.py:81-130]()
- [numpy/_typing/_array_like.py:15-25]()

## Function Type Signatures with Overloads

NumPy uses `@overload` extensively to handle the complex relationship between input types and output shapes/dtypes.

### Overload Patterns for Shape and DType

Functions like `reshape` use overloads to determine if the result is a specific N-dimensional array or a general `NDArray` based on the `shape` argument.

```mermaid
graph TB
    subgraph "Entity: np.reshape"
        call_site["reshape(a, shape, ...)"]
        
        ov1["@overload<br/>shape: SupportsIndex<br/>returns: _Array1D[ScalarT]"]
        ov2["@overload<br/>shape: ShapeT<br/>returns: ndarray[ShapeT, dtype[ScalarT]]"]
        ov3["@overload<br/>shape: Sequence[SupportsIndex]<br/>returns: NDArray[ScalarT]"]
    end

    call_site --> ov1
    call_site --> ov2
    call_site --> ov3
```

**Sources:**
- [numpy/_core/fromnumeric.pyi:205-230]()
- [numpy/ma/core.pyi:258]()

### Common Signatures

| Function | Input | Inferred Return Type |
|----------|-------|----------------------|
| `take` | `_IntLike_co` | `ScalarT` (scalar) [numpy/_core/fromnumeric.pyi:154-160]() |
| `take` | `_ArrayLikeInt_co` | `NDArray[ScalarT]` (array) [numpy/_core/fromnumeric.pyi:170-176]() |
| `reshape` | `ShapeT` (tuple) | `ndarray[ShapeT, ...]` [numpy/_core/fromnumeric.pyi:214-221]() |
| `choose` | `_ArrayLikeInt_co` | `NDArray[ScalarT]` [numpy/_core/fromnumeric.pyi:268-273]() |

**Sources:**
- [numpy/_core/fromnumeric.pyi:154-273]()

## Specialized Array Typing

### Masked Array Typing
The `numpy.ma` module provides stubs for `MaskedArray`, which uses generic parameters for shape and dtype [numpy/ma/core.pyi:112](). It defines aliases for common dimensions:
- `_Masked1D[ScalarT]`: `MaskedArray[tuple[int], np.dtype[ScalarT]]` [numpy/ma/core.pyi:311]().
- `_Masked2D[ScalarT]`: `MaskedArray[tuple[int, int], np.dtype[ScalarT]]` [numpy/ma/core.pyi:312]().

### Character Array Typing
The `chararray` class is deprecated but still typed in `defchararray.pyi` [numpy/_core/defchararray.pyi:102-106](). It provides overloads for string and bytes based on the `unicode` literal parameter [numpy/_core/defchararray.pyi:108-140]().

**Sources:**
- [numpy/ma/core.pyi:309-313]()
- [numpy/_core/defchararray.pyi:102-140]()

## Testing and Validation

NumPy uses a specialized testing framework to ensure stubs remain accurate. These tests are located in `numpy/typing/tests`.

### Test Categories
1. **Reveal Tests**: Use `assert_type` to verify that a static type checker (like `mypy`) infers the exact expected type for an expression [numpy/typing/tests/data/reveal/ma.pyi:67-177]().
2. **Fail Tests**: Ensure that invalid NumPy code correctly triggers a type error [numpy/typing/tests/test_typing.py:39]().
3. **Pass Tests**: Validate that the code used in typing tests actually runs without error at runtime [numpy/typing/tests/test_typing.py:195-208]().

### Mypy Integration and CI
The test suite runs `mypy` using its API and parses the output to match against expected results [numpy/typing/tests/test_typing.py:88-102](). In CI, these are typically orchestrated via GitHub Actions workflows like `stubtest.yml` and `typecheck.yml`.

**Sources:**
- [numpy/typing/tests/test_typing.py:72-116]()
- [numpy/typing/tests/data/reveal/ma.pyi:67-177]()

## Summary of Type Aliases

| Alias | Definition |
|-------|------------|
| `ArrayLike` | Objects that can be converted to arrays (lists, tuples, scalars, buffers) [numpy/_typing/_array_like.py:55]() |
| `DTypeLike` | Objects that can be converted to dtypes (strings, types, descriptors) [numpy/typing/__init__.py:13]() |
| `NDArray` | `ndarray[_AnyShape, np.dtype[ScalarT]]` [numpy/_typing/_array_like.py:15]() |
| `_ShapeLike` | Types that can describe an array shape (int, sequence of ints) [numpy/_typing/_shape.py:138]() |

**Sources:**
- [numpy/_typing/_array_like.py:15-55]()
- [numpy/typing/__init__.py:12-13]()
- [numpy/_typing/_shape.py:138]()

---

# Page: API Compatibility and Migration

# API Compatibility and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/changelog/2.0.0-changelog.rst](doc/changelog/2.0.0-changelog.rst)
- [doc/neps/nep-0001-npy-format.rst](doc/neps/nep-0001-npy-format.rst)
- [doc/neps/nep-0002-warnfix.rst](doc/neps/nep-0002-warnfix.rst)
- [doc/neps/nep-0003-math_config_clean.rst](doc/neps/nep-0003-math_config_clean.rst)
- [doc/neps/nep-0004-datetime-proposal3.rst](doc/neps/nep-0004-datetime-proposal3.rst)
- [doc/neps/nep-0005-generalized-ufuncs.rst](doc/neps/nep-0005-generalized-ufuncs.rst)
- [doc/neps/nep-0006-newbugtracker.rst](doc/neps/nep-0006-newbugtracker.rst)
- [doc/neps/nep-0007-datetime-proposal.rst](doc/neps/nep-0007-datetime-proposal.rst)
- [doc/neps/nep-0008-groupby_additions.rst](doc/neps/nep-0008-groupby_additions.rst)
- [doc/neps/nep-0009-structured_array_extensions.rst](doc/neps/nep-0009-structured_array_extensions.rst)
- [doc/neps/nep-0010-new-iterator-ufunc.rst](doc/neps/nep-0010-new-iterator-ufunc.rst)
- [doc/neps/nep-0011-deferred-ufunc-evaluation.rst](doc/neps/nep-0011-deferred-ufunc-evaluation.rst)
- [doc/neps/nep-0012-missing-data.rst](doc/neps/nep-0012-missing-data.rst)
- [doc/neps/nep-0013-ufunc-overrides.rst](doc/neps/nep-0013-ufunc-overrides.rst)
- [doc/neps/nep-0014-dropping-python2.7-proposal.rst](doc/neps/nep-0014-dropping-python2.7-proposal.rst)
- [doc/neps/nep-0018-array-function-protocol.rst](doc/neps/nep-0018-array-function-protocol.rst)
- [doc/neps/nep-0020-gufunc-signature-enhancement.rst](doc/neps/nep-0020-gufunc-signature-enhancement.rst)
- [doc/neps/nep-0030-duck-array-protocol.rst](doc/neps/nep-0030-duck-array-protocol.rst)
- [doc/neps/nep-0031-uarray.rst](doc/neps/nep-0031-uarray.rst)
- [doc/neps/nep-0035-array-creation-dispatch-with-array-function.rst](doc/neps/nep-0035-array-creation-dispatch-with-array-function.rst)
- [doc/neps/nep-0036-fair-play.rst](doc/neps/nep-0036-fair-play.rst)
- [doc/neps/nep-0037-array-module.rst](doc/neps/nep-0037-array-module.rst)
- [doc/neps/nep-0038-SIMD-optimizations.rst](doc/neps/nep-0038-SIMD-optimizations.rst)
- [doc/neps/nep-0047-array-api-standard.rst](doc/neps/nep-0047-array-api-standard.rst)
- [doc/neps/nep-0049-data-allocation-strategies.rst](doc/neps/nep-0049-data-allocation-strategies.rst)
- [doc/neps/nep-0056-array-api-main-namespace.rst](doc/neps/nep-0056-array-api-main-namespace.rst)
- [doc/neps/roadmap.rst](doc/neps/roadmap.rst)
- [doc/source/numpy_2_0_migration_guide.rst](doc/source/numpy_2_0_migration_guide.rst)
- [doc/source/reference/array_api.rst](doc/source/reference/array_api.rst)
- [doc/source/reference/routines.linalg.rst](doc/source/reference/routines.linalg.rst)
- [doc/source/release/2.0.0-notes.rst](doc/source/release/2.0.0-notes.rst)
- [numpy/_core/numeric.pyi](numpy/_core/numeric.pyi)
- [numpy/_core/tests/test_casting_floatingpoint_errors.py](numpy/_core/tests/test_casting_floatingpoint_errors.py)
- [numpy/_expired_attrs_2_0.py](numpy/_expired_attrs_2_0.py)
- [numpy/core/arrayprint.py](numpy/core/arrayprint.py)
- [numpy/core/defchararray.py](numpy/core/defchararray.py)
- [numpy/core/fromnumeric.py](numpy/core/fromnumeric.py)
- [numpy/core/multiarray.py](numpy/core/multiarray.py)
- [numpy/core/numeric.py](numpy/core/numeric.py)
- [numpy/core/numerictypes.py](numpy/core/numerictypes.py)
- [numpy/core/overrides.py](numpy/core/overrides.py)
- [numpy/core/records.py](numpy/core/records.py)
- [numpy/core/umath.py](numpy/core/umath.py)
- [numpy/lib/_utils_impl.py](numpy/lib/_utils_impl.py)
- [numpy/lib/tests/test_packbits.py](numpy/lib/tests/test_packbits.py)
- [numpy/linalg/__init__.py](numpy/linalg/__init__.py)
- [numpy/linalg/__init__.pyi](numpy/linalg/__init__.pyi)
- [numpy/linalg/_linalg.pyi](numpy/linalg/_linalg.pyi)
- [numpy/typing/tests/data/fail/linalg.pyi](numpy/typing/tests/data/fail/linalg.pyi)
- [numpy/typing/tests/data/reveal/linalg.pyi](numpy/typing/tests/data/reveal/linalg.pyi)
- [numpy/typing/tests/data/reveal/numeric.pyi](numpy/typing/tests/data/reveal/numeric.pyi)
- [tools/functions_missing_types.py](tools/functions_missing_types.py)

</details>



## Purpose and Scope

This document explains NumPy's compatibility layer infrastructure, which enables smooth transitions between major versions and API reorganizations. It covers the `__getattr__` proxy pattern used to redirect module imports, the warning system that guides users through deprecations, and the mechanisms that support migration from NumPy 1.x to 2.x, including the implementation of the Array API standard and interoperability protocols.

For information about the C API and extension compatibility, see [C API and Extension Development](). For type stub compatibility and static typing, see [Type Stubs and Static Typing]().

## The numpy.core → numpy._core Migration

### Background
NumPy underwent a major namespace reorganization where the internal `numpy.core` module was renamed to `numpy._core` (with a leading underscore to indicate it is private). To maintain backward compatibility for downstream libraries that relied on these internals, the `numpy.core` submodule exists as a proxy layer.

### Module Proxy Pattern
NumPy implements a transparent proxy system using Python's `__getattr__` mechanism at the module level. Each deprecated `numpy.core.*` module contains a `__getattr__` function that redirects access to the new private `_core` location while issuing a warning.

**Diagram: Module Proxy Architecture**

```mermaid
graph TB
    UserCode["User Code:<br/>from numpy.core.numeric import arange"]
    
    CoreNumeric["numpy/core/numeric.py<br/>__getattr__"]
    
    Utils["numpy/core/_utils.py<br/>_raise_warning"]
    
    NewNumeric["numpy/_core/numeric.py<br/>arange (actual implementation)"]
    
    Warning["DeprecationWarning<br/>or FutureWarning"]
    
    UserCode --> CoreNumeric
    CoreNumeric --> |"1. getattr(numeric, 'arange')"| NewNumeric
    CoreNumeric --> |"2. _raise_warning('arange', 'numeric')"| Utils
    Utils --> |"3. emit"| Warning
    CoreNumeric --> |"4. return"| UserCode
```

Sources: [numpy/core/numeric.py:1-12](), [numpy/core/fromnumeric.py:1-10](), [numpy/core/arrayprint.py:1-10](), [numpy/core/records.py:1-10]()

### Implementation Example
All proxy modules follow a consistent pattern. Here's the structure from `numpy.core.numeric`:

```python
def __getattr__(attr_name):
    from numpy._core import numeric
    from ._utils import _raise_warning
    
    sentinel = object()
    ret = getattr(numeric, attr_name, sentinel)
    if ret is sentinel:
        raise AttributeError(
            f"module 'numpy.core.numeric' has no attribute {attr_name}")
    _raise_warning(attr_name, "numeric")
    return ret
```

**Key implementation details:**
- **Sentinel Usage**: Uses a sentinel object to distinguish between `None` values and missing attributes [numpy/core/numeric.py:6-8]().
- **Pickle Support**: In `numpy.core.multiarray`, certain items like `_reconstruct` and `scalar` are explicitly placed in `globals()` to support unpickling old files without warnings [numpy/core/multiarray.py:3-6]().
- **Third-party Compatibility**: `_ARRAY_API` is explicitly exposed in `multiarray.py` to support Pybind11 versions <= 2.11.1 [numpy/core/multiarray.py:8-11]().

| Proxy Module | Target Module | File Reference |
|-------------|---------------|----------------|
| `numpy.core.numeric` | `numpy._core.numeric` | [numpy/core/numeric.py:1-12]() |
| `numpy.core.fromnumeric` | `numpy._core.fromnumeric` | [numpy/core/fromnumeric.py:1-10]() |
| `numpy.core.multiarray` | `numpy._core.multiarray` | [numpy/core/multiarray.py:1-22]() |
| `numpy.core.overrides` | `numpy._core.overrides` | [numpy/core/overrides.py:1-10]() |

Sources: [numpy/core/numeric.py:1-12](), [numpy/core/fromnumeric.py:1-10](), [numpy/core/multiarray.py:1-22](), [numpy/core/overrides.py:1-10]()

## Migration Path: NumPy 1.x to 2.0

### Key Behavioral Changes
The migration from 1.x to 2.0 involves several significant changes to core behavior:

1.  **Type Promotion (NEP 50)**: Promotion rules no longer depend on values, only on dtypes [doc/source/numpy_2_0_migration_guide.rst:39-45](). For example, `np.float32(3) + 3.` now returns `float32` instead of `float64` [doc/source/numpy_2_0_migration_guide.rst:49-50]().
2.  **Windows Default Integer**: The default integer on Windows is now 64-bit on all 64-bit systems, matching Linux/macOS and equivalent to `np.intp` [doc/source/numpy_2_0_migration_guide.rst:71-77]().
3.  **C-API Opaque Structs**: The `PyArray_Descr` struct is now opaque to allow for future extensions. Accessors like `PyDataType_ELSIZE` must be used instead of direct field access [doc/source/numpy_2_0_migration_guide.rst:113-130]().

### Expired Attributes Mechanism
For NumPy 2.0, certain deprecated APIs were completely removed. The `_expired_attrs_2_0.py` file tracks these removed items and provides migration advice [numpy/_expired_attrs_2_0.py]().

**Diagram: Expired Attribute Resolution**

```mermaid
graph TB
    UserCode["User Code:<br/>import numpy as np<br/>np.old_func()"]
    
    NPInit["numpy/__init__.py<br/>__getattr__"]
    
    ExpiredList["numpy/_expired_attrs_2_0.py<br/>_expired_attributes"]
    
    RaiseError["Raise AttributeError<br/>with custom migration info"]
    
    UserCode --> NPInit
    NPInit --> |"lookup"| ExpiredList
    ExpiredList --> |"match found"| RaiseError
```

Sources: [numpy/_expired_attrs_2_0.py](), [doc/source/numpy_2_0_migration_guide.rst:1-10]()

## Interoperability Protocols

NumPy implements several protocols to allow other array libraries (like CuPy or Dask) to interoperate with NumPy functions.

### __array_ufunc__
Allows objects to override the behavior of NumPy universal functions (ufuncs) when they are used as arguments.

### __array_function__
The implementation of NEP 18, allowing non-NumPy arrays to provide implementations for functions in the `numpy` namespace [doc/neps/nep-0018-array-function-protocol.rst]().

### __array_namespace__
Implements the Array API standard's mechanism for library-agnostic array programming. This is the primary entry point for the Array API standard implementation in NumPy 2.0 [doc/source/reference/array_api.rst]().

**Diagram: Array API Dispatch Flow**

```mermaid
graph LR
    Code["Generic Code:<br/>xp = arr.__array_namespace__()<br/>xp.mean(arr)"]
    
    NPNamespace["numpy.array_api<br/>(Standard Compliant)"]
    
    OtherNamespace["Other Library<br/>(e.g., cupy.array_api)"]
    
    Code --> |"If arr is NumPy"| NPNamespace
    Code --> |"If arr is CuPy"| OtherNamespace
```

Sources: [doc/source/reference/array_api.rst](), [doc/neps/nep-0047-array-api-standard.rst]()

## Migration Tools

### Ruff Plugin
NumPy provides a Ruff plugin (`NPY201`) to automatically adapt code to 2.0 changes, such as renaming functions or adjusting for removed attributes [doc/source/numpy_2_0_migration_guide.rst:18-24]().

**Step 1: Install Ruff**
```bash
pip install ruff>=0.4.8
```

**Step 2: Run Linting**
```bash
ruff check path/to/code/ --select NPY201
```

### Promotion Warning Mode
To track down changes caused by the new NEP 50 promotion rules, users can enable a warning state:
```python
import numpy as np
np._set_promotion_state("weak_and_warn")
```
This flags operations where behavior has changed between NumPy 1.x and 2.0 [doc/source/numpy_2_0_migration_guide.rst:61-64]().

Sources: [doc/source/numpy_2_0_migration_guide.rst:18-64](), [doc/source/release/2.0.0-notes.rst:1-50]()

## Summary of Compatibility Mechanisms

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| `__getattr__` Proxy | Redirects `numpy.core` to `numpy._core` | [numpy/core/numeric.py:1]() |
| `_expired_attributes` | Provides error messages for removed 2.0 APIs | [numpy/_expired_attrs_2_0.py]() |
| `npy_2_compat.h` | C-API compatibility header for 1.x and 2.x | [doc/source/numpy_2_0_migration_guide.rst:101]() |
| `NPY201` Ruff Rule | Automated code migration for Python API | [doc/source/numpy_2_0_migration_guide.rst:23]() |
| `__array_namespace__` | Entry point for Array API Standard | [doc/source/reference/array_api.rst]() |

Sources: [numpy/core/numeric.py:1-12](), [numpy/_expired_attrs_2_0.py](), [doc/source/numpy_2_0_migration_guide.rst:18-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/check-warnings/msvc-allowed-warnings.txt](.github/check-warnings/msvc-allowed-warnings.txt)
- [doc/neps/_static/nep-0041-type-sketch-no-fonts.svg](doc/neps/_static/nep-0041-type-sketch-no-fonts.svg)
- [doc/neps/_static/nep-0041-type-sketch.svg](doc/neps/_static/nep-0041-type-sketch.svg)
- [doc/neps/_static/nep-0050-promotion-no-fonts.svg](doc/neps/_static/nep-0050-promotion-no-fonts.svg)
- [doc/neps/_static/nep-0050-promotion.svg](doc/neps/_static/nep-0050-promotion.svg)
- [doc/neps/nep-0050-scalar-promotion.rst](doc/neps/nep-0050-scalar-promotion.rst)
- [doc/source/glossary.rst](doc/source/glossary.rst)
- [meson.options](meson.options)
- [meson_cpu/loongarch64/meson.build](meson_cpu/loongarch64/meson.build)
- [meson_cpu/main_config.h.in](meson_cpu/main_config.h.in)
- [meson_cpu/meson.build](meson_cpu/meson.build)
- [meson_cpu/x86/meson.build](meson_cpu/x86/meson.build)
- [numpy/__init__.pyi](numpy/__init__.pyi)
- [numpy/_core/fromnumeric.pyi](numpy/_core/fromnumeric.pyi)
- [numpy/_core/include/numpy/npy_cpu.h](numpy/_core/include/numpy/npy_cpu.h)
- [numpy/_core/include/numpy/npy_endian.h](numpy/_core/include/numpy/npy_endian.h)
- [numpy/_core/src/common/npy_cpu_features.c](numpy/_core/src/common/npy_cpu_features.c)
- [numpy/_core/src/common/npy_cpu_features.h](numpy/_core/src/common/npy_cpu_features.h)
- [numpy/_core/src/umath/loops_arithmetic.dispatch.c.src](numpy/_core/src/umath/loops_arithmetic.dispatch.c.src)
- [numpy/_core/tests/test_cpu_dispatcher.py](numpy/_core/tests/test_cpu_dispatcher.py)
- [numpy/_core/tests/test_cpu_features.py](numpy/_core/tests/test_cpu_features.py)
- [numpy/core/_utils.py](numpy/core/_utils.py)
- [numpy/core/fromnumeric.pyi](numpy/core/fromnumeric.pyi)
- [numpy/core/function_base.pyi](numpy/core/function_base.pyi)
- [numpy/core/multiarray.pyi](numpy/core/multiarray.pyi)
- [numpy/core/numeric.pyi](numpy/core/numeric.pyi)
- [numpy/core/shape_base.pyi](numpy/core/shape_base.pyi)
- [numpy/f2py/auxfuncs.py](numpy/f2py/auxfuncs.py)
- [numpy/f2py/capi_maps.py](numpy/f2py/capi_maps.py)
- [numpy/f2py/cb_rules.py](numpy/f2py/cb_rules.py)
- [numpy/f2py/cfuncs.py](numpy/f2py/cfuncs.py)
- [numpy/f2py/common_rules.py](numpy/f2py/common_rules.py)
- [numpy/f2py/crackfortran.py](numpy/f2py/crackfortran.py)
- [numpy/f2py/f2py2e.py](numpy/f2py/f2py2e.py)
- [numpy/f2py/f90mod_rules.py](numpy/f2py/f90mod_rules.py)
- [numpy/f2py/func2subr.py](numpy/f2py/func2subr.py)
- [numpy/f2py/rules.py](numpy/f2py/rules.py)
- [numpy/f2py/src/fortranobject.c](numpy/f2py/src/fortranobject.c)
- [numpy/f2py/src/fortranobject.h](numpy/f2py/src/fortranobject.h)
- [numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c](numpy/f2py/tests/src/array_from_pyobj/wrapmodule.c)
- [numpy/f2py/tests/src/inplace/foo.f](numpy/f2py/tests/src/inplace/foo.f)
- [numpy/f2py/tests/test_inplace.py](numpy/f2py/tests/test_inplace.py)
- [numpy/f2py/use_rules.py](numpy/f2py/use_rules.py)
- [numpy/lib/_datasource.py](numpy/lib/_datasource.py)
- [numpy/lib/_function_base_impl.py](numpy/lib/_function_base_impl.py)
- [numpy/lib/_index_tricks_impl.py](numpy/lib/_index_tricks_impl.py)
- [numpy/lib/_iotools.py](numpy/lib/_iotools.py)
- [numpy/lib/_nanfunctions_impl.py](numpy/lib/_nanfunctions_impl.py)
- [numpy/lib/_npyio_impl.py](numpy/lib/_npyio_impl.py)
- [numpy/lib/_polynomial_impl.py](numpy/lib/_polynomial_impl.py)
- [numpy/lib/_stride_tricks_impl.py](numpy/lib/_stride_tricks_impl.py)
- [numpy/lib/_stride_tricks_impl.pyi](numpy/lib/_stride_tricks_impl.pyi)
- [numpy/lib/_utils_impl.pyi](numpy/lib/_utils_impl.pyi)
- [numpy/lib/format.py](numpy/lib/format.py)
- [numpy/lib/npyio.py](numpy/lib/npyio.py)
- [numpy/lib/npyio.pyi](numpy/lib/npyio.pyi)
- [numpy/lib/recfunctions.py](numpy/lib/recfunctions.py)
- [numpy/lib/scimath.py](numpy/lib/scimath.py)
- [numpy/lib/stride_tricks.py](numpy/lib/stride_tricks.py)
- [numpy/lib/stride_tricks.pyi](numpy/lib/stride_tricks.pyi)
- [numpy/lib/tests/test__datasource.py](numpy/lib/tests/test__datasource.py)
- [numpy/lib/tests/test__iotools.py](numpy/lib/tests/test__iotools.py)
- [numpy/lib/tests/test_format.py](numpy/lib/tests/test_format.py)
- [numpy/lib/tests/test_function_base.py](numpy/lib/tests/test_function_base.py)
- [numpy/lib/tests/test_io.py](numpy/lib/tests/test_io.py)
- [numpy/lib/tests/test_loadtxt.py](numpy/lib/tests/test_loadtxt.py)
- [numpy/lib/tests/test_nanfunctions.py](numpy/lib/tests/test_nanfunctions.py)
- [numpy/lib/tests/test_recfunctions.py](numpy/lib/tests/test_recfunctions.py)
- [numpy/lib/tests/test_stride_tricks.py](numpy/lib/tests/test_stride_tricks.py)
- [numpy/lib/tests/test_utils.py](numpy/lib/tests/test_utils.py)
- [numpy/ma/core.py](numpy/ma/core.py)
- [numpy/ma/core.pyi](numpy/ma/core.pyi)
- [numpy/ma/extras.py](numpy/ma/extras.py)
- [numpy/ma/mrecords.py](numpy/ma/mrecords.py)
- [numpy/ma/tests/test_core.py](numpy/ma/tests/test_core.py)
- [numpy/ma/tests/test_extras.py](numpy/ma/tests/test_extras.py)
- [numpy/ma/tests/test_mrecords.py](numpy/ma/tests/test_mrecords.py)
- [numpy/ma/tests/test_old_ma.py](numpy/ma/tests/test_old_ma.py)
- [numpy/ma/tests/test_subclassing.py](numpy/ma/tests/test_subclassing.py)
- [numpy/ma/testutils.py](numpy/ma/testutils.py)
- [numpy/random/_bounded_integers.pxd.in](numpy/random/_bounded_integers.pxd.in)
- [numpy/random/_bounded_integers.pyx.in](numpy/random/_bounded_integers.pyx.in)
- [numpy/random/_common.pxd](numpy/random/_common.pxd)
- [numpy/random/_common.pyx](numpy/random/_common.pyx)
- [numpy/random/_generator.pyx](numpy/random/_generator.pyx)
- [numpy/random/bit_generator.pxd](numpy/random/bit_generator.pxd)
- [numpy/random/bit_generator.pyx](numpy/random/bit_generator.pyx)
- [numpy/random/include/legacy-distributions.h](numpy/random/include/legacy-distributions.h)
- [numpy/random/mtrand.pyx](numpy/random/mtrand.pyx)
- [numpy/random/src/distributions/distributions.c](numpy/random/src/distributions/distributions.c)
- [numpy/random/src/legacy/legacy-distributions.c](numpy/random/src/legacy/legacy-distributions.c)
- [numpy/random/tests/test_generator_mt19937.py](numpy/random/tests/test_generator_mt19937.py)
- [numpy/random/tests/test_generator_mt19937_regressions.py](numpy/random/tests/test_generator_mt19937_regressions.py)
- [numpy/random/tests/test_random.py](numpy/random/tests/test_random.py)
- [numpy/random/tests/test_randomstate.py](numpy/random/tests/test_randomstate.py)
- [numpy/random/tests/test_randomstate_regression.py](numpy/random/tests/test_randomstate_regression.py)
- [numpy/random/tests/test_regression.py](numpy/random/tests/test_regression.py)
- [numpy/random/tests/test_seed_sequence.py](numpy/random/tests/test_seed_sequence.py)
- [numpy/typing/tests/data/fail/fromnumeric.pyi](numpy/typing/tests/data/fail/fromnumeric.pyi)
- [numpy/typing/tests/data/fail/ma.pyi](numpy/typing/tests/data/fail/ma.pyi)
- [numpy/typing/tests/data/pass/ma.py](numpy/typing/tests/data/pass/ma.py)
- [numpy/typing/tests/data/reveal/fromnumeric.pyi](numpy/typing/tests/data/reveal/fromnumeric.pyi)
- [numpy/typing/tests/data/reveal/ma.pyi](numpy/typing/tests/data/reveal/ma.pyi)
- [numpy/typing/tests/data/reveal/ndarray_misc.pyi](numpy/typing/tests/data/reveal/ndarray_misc.pyi)
- [numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi](numpy/typing/tests/data/reveal/ndarray_shape_manipulation.pyi)
- [numpy/typing/tests/data/reveal/npyio.pyi](numpy/typing/tests/data/reveal/npyio.pyi)

</details>



This page defines codebase-specific terms, jargon, and domain concepts essential for navigating the NumPy source code. It bridges high-level mathematical concepts with their specific implementations in C, Cython, and Python.

## Core Data Structures

### ndarray (N-dimensional array)
The fundamental data structure in NumPy. It is a multidimensional container of items of the same type and size.
*   **Implementation**: Defined as a C structure `PyArrayObject` in the core engine.
*   **Memory Layout**: Controlled by `shape`, `strides`, and a `data` pointer.
*   **Reconstruction**: Internal utility `_reconstruct` is used for unpickling arrays [numpy/_core/_internal.py:9-11]().

### dtype (Data Type Object)
An object that describes the layout of a single element in the array (size, byte order, kind of data).
*   **Type Codes**: Shorthand characters like `'b'` (boolean), `'i'` (integer), `'f'` (float) used throughout the codebase [numpy/ma/core.py:164-174]().
*   **Type Resolution**: The process of determining the output type of an operation based on input types, governed by rules like NEP 50 [doc/neps/nep-0050-scalar-promotion.rst:1-20]().

### MaskedArray
A subclass of `ndarray` that pairs a data array with a boolean `mask` array of the same shape.
*   **Mask Convention**: A `True` value in the mask indicates that the corresponding element is "invalid" or "missing" [numpy/ma/core.py:87-88]().
*   **Implementation**: Defined in the `numpy.ma` package [numpy/ma/core.py:28-30]().
*   **Filling**: The process of replacing masked values with a `fill_value` for computation or display [numpy/ma/core.py:164-180]().
*   **Hardmask/Softmask**: Determines whether assigning a value to a masked location unmasks it (`softmask`) or keeps it masked (`hardmask`) [numpy/ma/core.py:65]().

### Natural Language to Code Entity Mapping: Array Objects
The following diagram maps high-level array concepts to their specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["N-Dimensional Array"]
        B["Missing Values"]
        C["Data Description"]
    end

    subgraph "Code Entity Space"
        A --> D["ndarray (PyArrayObject)"]
        B --> E["numpy.ma.core.MaskedArray"]
        C --> F["numpy.dtype"]
        
        E --> G["MaskedArray._data"]
        E --> H["MaskedArray._mask"]
        
        D --> I["numpy._core._internal._reconstruct"]
    end
```
Sources: [numpy/_core/_internal.py:9-11](), [numpy/ma/core.py:28-30](), [numpy/ma/core.py:164-174]()

---

## Random Number Generation (RNG)

### BitGenerator
The "engine" that produces a stream of raw random bits (e.g., `PCG64`, `MT19937`).
*   **Capsule Interface**: BitGenerators are passed to the `Generator` via a Python `PyCapsule` containing a `bitgen_t` pointer [numpy/random/_generator.pyx:133-140]().

### SeedSequence
A helper for high-quality seeding of BitGenerators, ensuring that different streams are independent.

### Generator
The user-facing container that transforms raw bits from a `BitGenerator` into samples from probability distributions.
*   **Implementation**: Defined in Cython for performance [numpy/random/_generator.pyx:142-195]().
*   **Locking**: Uses a `lock` object to ensure thread-safety during bit generation [numpy/random/_generator.pyx:193]().

### RandomState (Legacy)
The older RNG interface based strictly on the Mersenne Twister (`MT19937`).
*   **Freezing**: `RandomState` is effectively frozen to maintain backward compatibility [numpy/random/mtrand.pyx:137-145]().

### RNG Component Architecture

```mermaid
graph LR
    subgraph "Random Infrastructure"
        BG["BitGenerator (e.g., PCG64)"]
        CAP["PyCapsule (bitgen_t)"]
        GEN["Generator (Cython)"]
        RS["RandomState (Legacy)"]
    end

    BG -->|exposes| CAP
    CAP -->|consumed by| GEN
    GEN -->|calls| DIST["C Distributions (distributions.c)"]
    RS -->|wraps| MT["MT19937 Engine"]
```
Sources: [numpy/random/_generator.pyx:133-140](), [numpy/random/_generator.pyx:142-195](), [numpy/random/mtrand.pyx:121-150]()

---

## F2PY (Fortran to Python Interface)

### CrackFortran
The parser component of F2PY that reads Fortran source code to extract routine signatures.
*   **Implementation**: `crackfortran.py` [numpy/f2py/crackfortran.py:1-16]().
*   **Postlist**: The result of `crackfortran`, a list of dictionaries containing declaration information [numpy/f2py/crackfortran.py:33-37]().

### fortranobject
The C-level runtime interface that allows Python to call Fortran routines.
*   **Implementation**: `fortranobject.c` and `fortranobject.h` [numpy/f2py/src/fortranobject.c:1-20]().

### Intent
Attributes in Fortran that specify if a variable is input (`in`), output (`out`), or both (`inout`). F2PY uses these to determine Python function signatures [numpy/f2py/crackfortran.py:126-127]().

### F2PY Code Translation Flow

```mermaid
graph TD
    subgraph "Input Space"
        F77[".f / .f90 Source"]
    end

    subgraph "Parsing Phase (crackfortran)"
        PARSE["crackfortran()"]
        PLIST["postlist (Block Dictionaries)"]
    end

    subgraph "Generation Phase"
        WRAP["C Wrapper Generator (rules.py)"]
        C_SRC["fortranobject.c"]
        API["capi_maps.py"]
    end

    F77 --> PARSE
    PARSE --> PLIST
    PLIST --> WRAP
    WRAP --> C_SRC
    WRAP --> API
```
Sources: [numpy/f2py/crackfortran.py:1-45](), [numpy/f2py/rules.py:1-20](), [numpy/f2py/src/fortranobject.c:1-10]()

---

## I/O and File Formats

### NpzFile
A dictionary-like object that provides lazy-loading access to arrays stored in a `.npz` zip archive [numpy/lib/_npyio_impl.py:1-10]().

### DataSource
A generic interface for opening local or remote files (URLs) and managing a local cache [numpy/lib/_datasource.py:1-20]().

### format.py
Handles the serialization of arrays into the `.npy` binary format, including header management and versioning [numpy/lib/format.py:1-50]().

---

## Static Typing

### ArrayLike / DTypeLike
Type aliases used in stubs to represent objects that can be converted into an array or a dtype, respectively [numpy/_typing/__init__.py:20-40]().

### NDArray
A generic type alias for `ndarray` used for type hinting, typically parameterized by shape and dtype [numpy/_typing/__init__.py:21]().

---

## Common Codebase Jargon

| Term | Definition | Reference |
| :--- | :--- | :--- |
| **ufunc** | Universal function; operates element-wise on arrays. | [numpy/_core/umath.py:1-10]() |
| **gufunc** | Generalized ufunc; operates on subarrays (e.g., matrix multiplication). | [numpy/_typing/__init__.py:116]() |
| **Broadcasting** | How NumPy treats arrays with different shapes during operations. | [numpy/random/_generator.pyx:25-31]() |
| **Stride** | Bytes to skip in memory to move to the next element along an axis. | [numpy/random/_generator.pyx:92-93]() |
| **View** | An array sharing memory with another but with different metadata. | [numpy/lib/_function_base_impl.py:199]() |
| **Dispatcher** | Function determining implementation based on input types. | [numpy/lib/_function_base_impl.py:174-178]() |
| **Tempita** | A small template engine used to generate C code (e.g., `*.c.src`). | [numpy/_core/meson.build:1-50]() |
| **Spin / Pixi** | Build and environment management tools used in the NumPy CI/CD. | [.github/workflows/main.yml:1-50]() |
| **SIMD Dispatch**| Mechanism to run optimized CPU instructions (AVX, NEON) at runtime. | [numpy/_core/src/common/npy_cpu_features.c:1-10]() |

Sources: [numpy/lib/_function_base_impl.py:174-199](), [numpy/random/_generator.pyx:25-93](), [numpy/ma/core.py:188-191](), [numpy/_typing/__init__.py:20-116]()