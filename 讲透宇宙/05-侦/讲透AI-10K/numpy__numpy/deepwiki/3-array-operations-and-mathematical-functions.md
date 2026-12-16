<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 3 Array Operations and Mathematical Functions · fetched 2026-11-19 -->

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

