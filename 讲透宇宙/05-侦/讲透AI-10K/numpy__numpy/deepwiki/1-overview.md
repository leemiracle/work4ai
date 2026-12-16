<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 1 Overview · fetched 2026-11-19 -->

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

