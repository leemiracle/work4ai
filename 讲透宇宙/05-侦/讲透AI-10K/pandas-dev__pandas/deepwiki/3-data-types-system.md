<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 3 Data Types System · fetched 2026-11-19 -->

# Data Types System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [pandas/_libs/lib.pyi](pandas/_libs/lib.pyi)
- [pandas/_libs/lib.pyx](pandas/_libs/lib.pyx)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/dtypes/astype.py](pandas/core/dtypes/astype.py)
- [pandas/core/dtypes/common.py](pandas/core/dtypes/common.py)
- [pandas/core/dtypes/dtypes.py](pandas/core/dtypes/dtypes.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/dtypes/test_common.py](pandas/tests/dtypes/test_common.py)
- [pandas/tests/dtypes/test_dtypes.py](pandas/tests/dtypes/test_dtypes.py)
- [pandas/tests/dtypes/test_inference.py](pandas/tests/dtypes/test_inference.py)
- [pandas/tests/frame/methods/test_astype.py](pandas/tests/frame/methods/test_astype.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/series/methods/test_astype.py](pandas/tests/series/methods/test_astype.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)

</details>



## Purpose and Scope

The Data Types System provides pandas' extensible type infrastructure that allows both NumPy dtypes and custom `ExtensionDtype` objects to coexist. This system enables pandas to support nullable numeric types, categorical data, strings backed by PyArrow, intervals, sparse arrays, and other specialized data types beyond NumPy's native capabilities.

This is a **parent page** providing a high-level overview. For deep technical details, see the following child pages:
- [Type Inference and Casting](#3.1) — Detailed documentation on `maybe_promote`, `ensure_dtype_can_hold_na`, and the construction pipeline.
- [Extension Arrays Framework](#3.2) — Deep dive into the `ExtensionArray` and `ExtensionDtype` interfaces and implementation contracts.
- [PyArrow Integration and String Handling](#3.3) — Details on `ArrowExtensionArray`, `ArrowDtype`, and the migration to Arrow-backed strings.
- [Specialized Array Implementations](#3.4) — Documentation for `Categorical`, `SparseArray`, `IntervalArray`, and masked nullable arrays.

---

## Architecture Overview

The type system consists of three main layers:

1. **Base Interfaces**: `ExtensionDtype` and `ExtensionArray` abstract base classes that define the contract for custom types [pandas/core/dtypes/base.py:58-60](), [pandas/core/arrays/base.py:115]().
2. **Concrete Implementations**: Specific dtype/array pairs like `CategoricalDtype`/`Categorical` [pandas/core/arrays/categorical.py:52](), `ArrowDtype`/`ArrowExtensionArray` [pandas/core/dtypes/dtypes.py:109](), and nullable types.
3. **Infrastructure**: Type inference, casting, and construction utilities that orchestrate the system [pandas/core/construction.py:88-91]().

### Type System Class Hierarchy

Title: Data Type Entity Mapping
```mermaid
graph TB
    subgraph "Base Classes"
        ExtDtype["ExtensionDtype<br/>pandas/core/dtypes/base.py"]
        ExtArray["ExtensionArray<br/>pandas/core/arrays/base.py"]
    end
    
    subgraph "Concrete Dtypes"
        CatDtype["CategoricalDtype<br/>pandas/core/dtypes/dtypes.py"]
        ArrowDtype["ArrowDtype<br/>pandas/core/dtypes/dtypes.py"]
        StringDtype["StringDtype<br/>pandas/core/dtypes/dtypes.py"]
        BaseMaskedDtype["BaseMaskedDtype<br/>pandas/core/dtypes/dtypes.py"]
        IntervalDtype["IntervalDtype<br/>pandas/core/dtypes/dtypes.py"]
        SparseDtype["SparseDtype<br/>pandas/core/dtypes/dtypes.py"]
    end
    
    subgraph "Concrete Arrays"
        Categorical["Categorical<br/>pandas/core/arrays/categorical.py"]
        ArrowExtArray["ArrowExtensionArray<br/>pandas/core/arrays/arrow/array.py"]
        BaseMaskedArray["BaseMaskedArray<br/>pandas/core/arrays/masked.py"]
        IntervalArray["IntervalArray<br/>pandas/core/arrays/interval.py"]
        SparseArray["SparseArray<br/>pandas/core/arrays/sparse/array.py"]
    end
    
    ExtDtype --> CatDtype
    ExtDtype --> ArrowDtype
    ExtDtype --> BaseMaskedDtype
    
    ExtArray --> Categorical
    ExtArray --> BaseMaskedArray
    ExtArray --> IntervalArray
    
    CatDtype -."construct_array_type()".-> Categorical
    BaseMaskedDtype -."construct_array_type()".-> BaseMaskedArray
```
Sources: [pandas/core/dtypes/base.py:58-62](), [pandas/core/arrays/base.py:115-234](), [pandas/core/dtypes/dtypes.py:164-221](), [pandas/core/arrays/masked.py:127-132]()

---

## ExtensionDtype and ExtensionArray Framework

### ExtensionDtype Interface
`ExtensionDtype` is the duck-typed equivalent of a NumPy `dtype`. It defines metadata and identity for custom types [pandas/core/dtypes/dtypes.py:114-119](). For details on implementing custom dtypes, see [Extension Arrays Framework](#3.2).

**Key Responsibilities:**
- Providing a unique `name` (e.g., "category" or "Int64") [pandas/core/dtypes/dtypes.py:223]().
- Defining the `type` of scalars it holds [pandas/core/dtypes/dtypes.py:224]().
- Mapping to an array implementation via `construct_array_type()` [pandas/core/dtypes/base.py:116]().

### ExtensionArray Interface
`ExtensionArray` is the abstract base class for 1-D array types. It allows pandas to store custom data directly in a `DataFrame` or `Series` without coercing to Python objects [pandas/core/arrays/base.py:115-122]().

**Core Implementation Requirements:**
- `_from_sequence`: Create a new array from a sequence of scalars [pandas/core/arrays/base.py:159]().
- `__getitem__`: Support positional and slice indexing [pandas/core/arrays/base.py:182]().
- `take`: Reindex or select specific positions [pandas/core/arrays/base.py:188]().
- `isna`: Identify missing values [pandas/core/arrays/base.py:187]().

Sources: [pandas/core/arrays/base.py:115-234](), [pandas/core/dtypes/base.py:43-116]()

---

## Concrete Type Implementations

### Categorical
`Categorical` uses an integer-based representation (`codes`) to map to a fixed set of unique `categories` [pandas/core/arrays/categorical.py:153-155](). It inherits from `NDArrayBackedExtensionArray` to optimize operations by performing them on the underlying codes [pandas/core/arrays/categorical.py:79]().
For implementation details, see [Specialized Array Implementations](#3.4).

### Nullable Numeric Types (Masked Arrays)
Nullable types (like `Int64`, `Float64`, and `boolean`) are implemented via `BaseMaskedArray` [pandas/core/arrays/masked.py:127](). These maintain two parallel NumPy arrays:
1. `_data`: The actual numeric values [pandas/core/arrays/masked.py:135]().
2. `_mask`: A boolean array where `True` indicates a missing value (`pd.NA`) [pandas/core/arrays/masked.py:136]().

### PyArrow Integration
`ArrowDtype` and `ArrowExtensionArray` allow pandas to wrap PyArrow arrays directly, providing zero-copy data exchange via the Arrow PyCapsule Interface [pandas/core/dtypes/dtypes.py:109](). This is central to the `StringDtype` implementation with the `pyarrow` backend [pandas/core/arrays/string_arrow.py]().
For details on Arrow integration, see [PyArrow Integration and String Handling](#3.3).

---

## Type Inference and Casting

Pandas employs a sophisticated inference engine to determine the narrowest possible type for a set of values.

Title: Type Inference and Casting Logic
```mermaid
graph LR
    subgraph "Inference Entry"
        infer["lib.infer_dtype<br/>pandas/_libs/lib.pyx"]
        pd_array["pd.array()<br/>pandas/core/construction.py"]
    end
    
    subgraph "Casting & Promotion"
        maybe_promote["maybe_promote<br/>pandas/core/dtypes/cast.py"]
        ensure_na["ensure_dtype_can_hold_na<br/>pandas/core/dtypes/cast.py"]
        astype["astype_array<br/>pandas/core/dtypes/astype.py"]
    end
    
    subgraph "Array Construction"
        sanitize["sanitize_array<br/>pandas/core/construction.py"]
        from_seq["_from_sequence<br/>ExtensionArray"]
    end
    
    infer --> pd_array
    pd_array --> sanitize
    sanitize --> maybe_promote
    maybe_promote --> ensure_na
    ensure_na --> from_seq
    astype --> from_seq
```
Sources: [pandas/_libs/lib.pyx:158](), [pandas/core/construction.py:139-160](), [pandas/core/dtypes/cast.py:425-451](), [pandas/core/dtypes/astype.py:104]()

### Key Infrastructure Functions:
- `lib.infer_dtype`: The Cython-level routine for detecting types from Python objects [pandas/_libs/lib.pyx:158]().
- `maybe_promote`: Determines if a dtype needs to be changed to accommodate a new value (e.g., promoting `int64` to `float64` to hold `NaN`) [pandas/core/dtypes/cast.py:451]().
- `astype_array`: The primary dispatch point for converting one array type to another [pandas/core/dtypes/astype.py:104]().

For the full construction pipeline and promotion logic, see [Type Inference and Casting](#3.1).

---

## Summary of Specialized Types

| Dtype | Array Class | Storage Mechanism |
| :--- | :--- | :--- |
| `CategoricalDtype` | `Categorical` | Integer codes + Index of categories [pandas/core/arrays/categorical.py:153]() |
| `SparseDtype` | `SparseArray` | Compressed values + `SparseIndex` [pandas/core/arrays/sparse/array.py:25-30]() |
| `IntervalDtype` | `IntervalArray` | Left and Right bound arrays [pandas/core/arrays/interval.py:201-202]() |
| `BaseMaskedDtype` | `BaseMaskedArray` | Value array + Boolean mask array [pandas/core/arrays/masked.py:135-136]() |
| `ArrowDtype` | `ArrowExtensionArray` | `pyarrow.ChunkedArray` [pandas/core/dtypes/dtypes.py:109]() |

Sources: [pandas/core/arrays/categorical.py:52](), [pandas/core/arrays/sparse/array.py:61](), [pandas/core/arrays/interval.py:64](), [pandas/core/arrays/masked.py:52](), [pandas/core/dtypes/dtypes.py:51]()

---

