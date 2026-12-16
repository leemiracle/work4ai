<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 3 NumPy Integration · fetched 2026-11-17 -->

# NumPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/numpysupported.rst](docs/source/reference/numpysupported.rst)
- [numba/core/typing/arraydecl.py](numba/core/typing/arraydecl.py)
- [numba/core/typing/npydecl.py](numba/core/typing/npydecl.py)
- [numba/cpython/charseq.py](numba/cpython/charseq.py)
- [numba/np/arraymath.py](numba/np/arraymath.py)
- [numba/np/arrayobj.py](numba/np/arrayobj.py)
- [numba/np/npyimpl.py](numba/np/npyimpl.py)
- [numba/np/numpy_support.py](numba/np/numpy_support.py)
- [numba/np/ufunc/_ufunc.c](numba/np/ufunc/_ufunc.c)
- [numba/np/ufunc/decorators.py](numba/np/ufunc/decorators.py)
- [numba/np/ufunc/dufunc.py](numba/np/ufunc/dufunc.py)
- [numba/np/ufunc/gufunc.py](numba/np/ufunc/gufunc.py)
- [numba/np/ufunc/ufunc_base.py](numba/np/ufunc/ufunc_base.py)
- [numba/np/ufunc/ufuncbuilder.py](numba/np/ufunc/ufuncbuilder.py)
- [numba/tests/npyufunc/test_dufunc.py](numba/tests/npyufunc/test_dufunc.py)
- [numba/tests/npyufunc/test_gufunc.py](numba/tests/npyufunc/test_gufunc.py)
- [numba/tests/npyufunc/test_update_inplace.py](numba/tests/npyufunc/test_update_inplace.py)
- [numba/tests/test_array_manipulation.py](numba/tests/test_array_manipulation.py)
- [numba/tests/test_array_methods.py](numba/tests/test_array_methods.py)
- [numba/tests/test_array_reductions.py](numba/tests/test_array_reductions.py)
- [numba/tests/test_dyn_array.py](numba/tests/test_dyn_array.py)
- [numba/tests/test_fancy_indexing.py](numba/tests/test_fancy_indexing.py)
- [numba/tests/test_indexing.py](numba/tests/test_indexing.py)
- [numba/tests/test_np_functions.py](numba/tests/test_np_functions.py)

</details>



## Purpose and Scope

This document describes how Numba integrates with NumPy to provide high-performance compilation of NumPy array operations. It covers the type system bridge between NumPy dtypes and Numba types, the typing and lowering infrastructure for NumPy functions and array operations, universal function (ufunc) support, and memory management through the Numba Runtime (NRT).

For information about automatic parallelization of NumPy operations, see [Parallel Computing](#4). For CUDA array support, see [CUDA GPU Support](#5).

---

## Architecture Overview

Numba's NumPy integration follows a three-layer architecture: typing, type system representation, and lowering to LLVM IR.

### High-Level Flow

```mermaid
graph TB
    subgraph "User_Code"
        NPFUNC["np.sum(arr)<br/>np.mean(arr)<br/>np.dot(a, b)"]
        METHODS["arr.sum()<br/>arr.reshape()<br/>arr[index]"]
        UFUNCS["np.add(a, b)<br/>np.sin(x)<br/>Broadcasting"]
    end
    
    subgraph "Typing_Layer"
        NPYDECL["npydecl.py<br/>NumPy function typing<br/>Numpy_rules_ufunc"]
        ARRAYDECL["arraydecl.py<br/>Array method typing<br/>get_array_index_type"]
        NPSUPPORT["numpy_support.py<br/>from_dtype()<br/>as_dtype()"]
    end
    
    subgraph "Type_System"
        ARRAYTYPES["types.Array<br/>types.Record<br/>types.Buffer"]
        UFUNCDB["ufunc_db<br/>ufunc_find_matching_loop<br/>supported_ufunc_loop"]
    end
    
    subgraph "Lowering_Layer"
        ARRAYOBJ["arrayobj.py<br/>make_array()<br/>populate_array()<br/>getitem/setitem"]
        ARRAYMATH["arraymath.py<br/>array_sum()<br/>array_mean()<br/>array_prod()"]
    end
    
    subgraph "Code_Generation"
        CGUTILS["cgutils.py<br/>Code gen utilities"]
        NRT["Numba Runtime<br/>Memory management<br/>Reference counting"]
    end
    
    NPFUNC --> NPYDECL
    METHODS --> ARRAYDECL
    UFUNCS --> NPYDECL
    
    NPYDECL --> ARRAYTYPES
    ARRAYDECL --> ARRAYTYPES
    NPYDECL --> UFUNCDB
    
    ARRAYTYPES --> NPSUPPORT
    ARRAYTYPES --> ARRAYOBJ
    ARRAYTYPES --> ARRAYMATH
    
    ARRAYOBJ --> CGUTILS
    ARRAYMATH --> CGUTILS
    
    CGUTILS --> NRT
```

**Sources:** [numba/np/arrayobj.py:1-45](), [numba/np/arraymath.py:1-32](), [numba/core/typing/arraydecl.py:1-20]()

---

## Type System Bridge

### dtype to Type Conversion

The `numpy_support.py` module provides bidirectional conversion between NumPy dtypes and Numba types through `from_dtype()` and `as_dtype()` functions.

```mermaid
graph LR
    subgraph "NumPy_dtypes"
        NPD1["np.dtype('float64')"]
        NPD2["np.dtype('int32')"]
        NPD3["np.dtype('complex128')"]
        NPD4["np.dtype([('a','f8'),('b','i4')])"]
    end
    
    subgraph "Numba_Types"
        NBT1["types.float64"]
        NBT2["types.int32"]
        NBT3["types.complex128"]
        NBT4["types.Record"]
    end
    
    NPD1 -->|"from_dtype()"| NBT1
    NPD2 -->|"from_dtype()"| NBT2
    NPD3 -->|"from_dtype()"| NBT3
    NPD4 -->|"from_dtype()"| NBT4
    
    NBT1 -->|"as_dtype()"| NPD1
    NBT2 -->|"as_dtype()"| NPD2
    NBT3 -->|"as_dtype()"| NPD3
    NBT4 -->|"as_dtype()"| NPD4
```

**Key Mapping Concepts:**

| Numba Type | NumPy Equivalent | Implementation |
|------------|------------------|----------------|
| `types.Array` | `np.ndarray` | [numba/np/arrayobj.py:66-123]() |
| `types.Record` | Structured `np.dtype` | [numba/np/numpy_support.py:161-185]() |
| `types.Integer` | `np.int8..64` | [docs/source/reference/numpysupported.rst:42-42]() |
| `NPDatetime` | `np.datetime64` | [numba/np/numpy_support.py:70-83]() |

**Sources:** [numba/np/numpy_support.py:85-114](), [numba/np/numpy_support.py:116-159](), [docs/source/reference/numpysupported.rst:37-49]()

---

## Array Type System

### Array Type Representation

Numba represents NumPy arrays using `types.Array` which contains dtype, dimensionality (ndim), and layout information.

```mermaid
graph TB
    subgraph "Array_Type_Hierarchy"
        BUFFER["types.Buffer<br/>Base class for arrays"]
        ARRAY["types.Array<br/>dtype, ndim, layout"]
    end
    
    subgraph "Array_Struct_Components"
        DATA["data: void*<br/>Pointer to array data"]
        SHAPE["shape: intp[]<br/>Dimensions"]
        STRIDES["strides: intp[]<br/>Byte offsets"]
        ITEMSIZE["itemsize: intp<br/>Element size"]
        MEMINFO["meminfo: MemInfo*<br/>Memory management"]
        PARENT["parent: pyobject*<br/>Parent reference"]
    end
    
    BUFFER --> ARRAY
    
    ARRAY -.contains.-> DATA
    ARRAY -.contains.-> SHAPE
    ARRAY -.contains.-> STRIDES
    ARRAY -.contains.-> ITEMSIZE
    ARRAY -.contains.-> MEMINFO
    ARRAY -.contains.-> PARENT
```

**Key Data Structure Implementation:**

The `make_array()` function in `numba/np/arrayobj.py` creates the LLVM structure representation:

- **Shape Access:** Overridden to inform LLVM that elements are positive to assist optimization [numba/np/arrayobj.py:101-121]().
- **Population:** `populate_array()` handles the initialization of these structure fields, including the Numba Runtime (NRT) `meminfo` [numba/np/arrayobj.py:189-210]().
- **Item Loading:** `load_item()` and `store_item()` manage element-level access with alignment considerations [numba/np/arrayobj.py:134-148]().

**Sources:** [numba/np/arrayobj.py:66-123](), [numba/np/arrayobj.py:189-210]()

---

## NumPy Function and Method Support

### Array Reductions

Reduction operations like `sum()`, `mean()`, `min()`, `max()` are implemented in `arraymath.py` using `lower_builtin` decorators and internal loop generation.

```mermaid
graph TB
    subgraph "Reduction_Functions"
        SUM["np.sum(arr)<br/>arr.sum()"]
        MEAN["np.mean(arr)<br/>arr.mean()"]
        CUMSUM["np.cumsum(arr)<br/>arr.cumsum()"]
    end
    
    subgraph "Implementation_Strategy"
        NOAXIS["No axis parameter:<br/>Iterate all elements via np.nditer<br/>Return scalar"]
        WITHAXIS["With axis parameter:<br/>Iterate specific axis via _gen_index_tuple<br/>Return array"]
    end
    
    SUM --> NOAXIS
    SUM --> WITHAXIS
    MEAN --> NOAXIS
    CUMSUM --> WITHAXIS
```

**Implementation Details:**
- **Scalar Sum:** Uses `np.nditer` for a flat summation loop lowered directly to LLVM IR [numba/np/arraymath.py:163-176]().
- **Axis Sum:** Utilizes `_gen_index_tuple` to create indexing slices for specific dimensions at compile-time [numba/np/arraymath.py:87-157]().
- **Available Reductions:** Extensive support for `all`, `any`, `cumprod`, `mean`, `var`, `std`, and `argmin/argmax` [numba/tests/test_array_reductions.py:11-144]().

**Sources:** [numba/np/arraymath.py:163-176](), [numba/np/arraymath.py:87-157](), [numba/tests/test_array_reductions.py:11-144]()

### Array Manipulation and Indexing

Numba provides high-performance implementations for reshaping, transposing, and slicing.

- **Indexing:** Supports basic indexing, slicing, and advanced "fancy" indexing with arrays. The logic for result dimensionality and layout is handled in `get_array_index_type` [numba/core/typing/arraydecl.py:23-105]().
- **Fancy Indexing:** Manages complex indexing logic involving multiple arrays or boolean masks, returning copies in accordance with NumPy semantics [numba/tests/test_fancy_indexing.py:16-41]().
- **Reshaping:** `arr.reshape()` and `np.reshape()` are supported, including negative dimension inference [numba/tests/test_array_manipulation.py:39-46]().

**Sources:** [numba/core/typing/arraydecl.py:23-105](), [numba/tests/test_array_manipulation.py:39-46](), [numba/tests/test_fancy_indexing.py:16-41]()

---

## Universal Functions (UFuncs)

### Dynamic UFuncs (DUFuncs)

`DUFunc` provides a mechanism for JIT-compiling ufuncs that specialize to input types at call-time.

```mermaid
graph TB
    subgraph "DUFunc_Execution"
        CALL["dufunc(a, b)"]
        FIND["find_ewise_function()<br/>Check type registry"]
        COMPILE["_compile_ufunc()<br/>Generate LLVM kernel"]
    end
    
    subgraph "Code_Entities"
        DUF_CLASS["DUFunc class<br/>numba/np/ufunc/dufunc.py"]
    end
    
    CALL --> FIND
    FIND --> COMPILE
    COMPILE --> DUF_CLASS
```

**Generalized UFuncs (GUFuncs):**
- **Vectorization:** The `@guvectorize` decorator allow creating functions that operate on entire array slices, utilizing symbolic dimension strings [numba/tests/npyufunc/test_gufunc.py:41-51]().
- **Broadcasting:** Numba implements the standard NumPy broadcasting rules for ufuncs and gufuncs [docs/source/reference/numpysupported.rst:17-27]().

**Sources:** [numba/np/ufunc/dufunc.py:152-192](), [numba/tests/npyufunc/test_gufunc.py:41-51]()

---

## Detailed Integration Pages

For deep dives into specific NumPy integration subsystems, see the following child pages:

*   **[Array Support and Memory Management](#3.1)** — Detail Numba's support for NumPy arrays, including array creation via `np.empty`, memory management with NRT, and array layouts.
*   **[Universal Functions (ufuncs)](#3.2)** — Document support for NumPy universal functions, including ufunc typing, loop selection, and code generation.
*   **[Array Methods and Indexing](#3.3)** — Explain support for NumPy array methods (like `.T`, `.view()`) and advanced indexing schemes including fancy indexing and boolean masking.
*   **[NumPy Type System](#3.4)** — Document the bridge between NumPy's dtype system and Numba's type system, including structured records and datetime support.

**Sources:** [numba/np/arrayobj.py:1-45](), [numba/np/ufunc/dufunc.py:1-20](), [docs/source/reference/numpysupported.rst:1-15]()

---

