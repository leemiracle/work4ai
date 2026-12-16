<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/ULTRAJSON_LICENSE](LICENSES/ULTRAJSON_LICENSE)
- [README.md](README.md)
- [asv_bench/benchmarks/sparse.py](asv_bench/benchmarks/sparse.py)
- [ci/code_checks.sh](ci/code_checks.sh)
- [doc/source/development/community.rst](doc/source/development/community.rst)
- [doc/source/development/debugging_extensions.rst](doc/source/development/debugging_extensions.rst)
- [doc/source/development/developer.rst](doc/source/development/developer.rst)
- [doc/source/development/extending.rst](doc/source/development/extending.rst)
- [doc/source/development/index.rst](doc/source/development/index.rst)
- [doc/source/development/maintaining.rst](doc/source/development/maintaining.rst)
- [doc/source/getting_started/overview.rst](doc/source/getting_started/overview.rst)
- [doc/source/reference/aliases.rst](doc/source/reference/aliases.rst)
- [doc/source/user_guide/boolean.rst](doc/source/user_guide/boolean.rst)
- [doc/source/user_guide/gotchas.rst](doc/source/user_guide/gotchas.rst)
- [doc/source/user_guide/integer_na.rst](doc/source/user_guide/integer_na.rst)
- [doc/source/whatsnew/v1.0.2.rst](doc/source/whatsnew/v1.0.2.rst)
- [doc/source/whatsnew/v1.5.0.rst](doc/source/whatsnew/v1.5.0.rst)
- [doc/source/whatsnew/v2.0.0.rst](doc/source/whatsnew/v2.0.0.rst)
- [doc/source/whatsnew/v2.1.0.rst](doc/source/whatsnew/v2.1.0.rst)
- [doc/source/whatsnew/v3.0.0.rst](doc/source/whatsnew/v3.0.0.rst)
- [pandas/__init__.py](pandas/__init__.py)
- [pandas/_libs/arrays.pyi](pandas/_libs/arrays.pyi)
- [pandas/_libs/sparse.pyi](pandas/_libs/sparse.pyi)
- [pandas/api/typing/__init__.py](pandas/api/typing/__init__.py)
- [pandas/api/typing/aliases.py](pandas/api/typing/aliases.py)
- [pandas/core/arrays/sparse/accessor.py](pandas/core/arrays/sparse/accessor.py)
- [pandas/core/arrays/sparse/scipy_sparse.py](pandas/core/arrays/sparse/scipy_sparse.py)
- [pandas/core/frame.py](pandas/core/frame.py)
- [pandas/core/generic.py](pandas/core/generic.py)
- [pandas/core/indexes/base.py](pandas/core/indexes/base.py)
- [pandas/core/indexes/multi.py](pandas/core/indexes/multi.py)
- [pandas/core/series.py](pandas/core/series.py)
- [pandas/io/iceberg.py](pandas/io/iceberg.py)
- [pandas/tests/api/test_api.py](pandas/tests/api/test_api.py)
- [pandas/tests/arrays/sparse/test_accessor.py](pandas/tests/arrays/sparse/test_accessor.py)
- [pandas/tests/arrays/sparse/test_array.py](pandas/tests/arrays/sparse/test_array.py)
- [pandas/tests/arrays/sparse/test_libsparse.py](pandas/tests/arrays/sparse/test_libsparse.py)
- [pandas/tests/indexing/multiindex/test_indexing_slow.py](pandas/tests/indexing/multiindex/test_indexing_slow.py)
- [pandas/tests/io/test_iceberg.py](pandas/tests/io/test_iceberg.py)
- [pandas/tests/test_downstream.py](pandas/tests/test_downstream.py)
- [web/pandas/community/benchmarks.md](web/pandas/community/benchmarks.md)
- [web/pandas/community/ecosystem.md](web/pandas/community/ecosystem.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the pandas codebase architecture. It explains the major subsystems, their relationships, and key code entities that implement pandas' functionality. This overview is intended for developers seeking to understand pandas internals, contribute to the codebase, or extend pandas with custom functionality.

For detailed information on specific subsystems, see:
- Core data structures: [Core Data Structures](#2)
- Type system and extension arrays: [Data Types System](#3)
- Time series functionality: [Time Series Support](#4)
- Data manipulation operations: [Data Manipulation Operations](#5)
- I/O subsystem: [Input and Output](#6)

## What is Pandas

Pandas is a Python library for data analysis and manipulation. It provides two primary data structures: `DataFrame` (2D labeled tabular data) and `Series` (1D labeled arrays). The library is built on NumPy and provides high-performance operations through a combination of Cython-optimized code, vectorized NumPy operations, and optional PyArrow integration.

The codebase is organized as:
- **Public API**: User-facing classes in `pandas.core` (DataFrame, Series, Index, etc.)
- **Internal data management**: BlockManager system in `pandas.core.internals`
- **Type system**: ExtensionArray framework in `pandas.core.arrays` and `pandas.core.dtypes`
- **Operations**: GroupBy, merge/join, and algorithms in `pandas.core.groupby`, `pandas.core.reshape`
- **I/O**: Parsers and writers in `pandas.io`
- **Cython accelerators**: Performance-critical code in `pandas._libs`

Sources: [pandas/core/frame.py:1-10](), [pandas/core/series.py:1-10](), [pandas/core/generic.py:1-10]()

## Architectural Layers

The following diagram illustrates the relationship between user-facing entities and the internal subsystems that power them.

### High-Level System Organization
```mermaid
graph TB
    subgraph "User-Facing API"
        DataFrame["DataFrame<br/>(pandas.core.frame)"]
        Series["Series<br/>(pandas.core.series)"]
        Index["Index<br/>(pandas.core.indexes.base)"]
    end
    
    subgraph "Internal Data Storage"
        BlockManager["BlockManager<br/>(pandas.core.internals)"]
        Block["Block<br/>(pandas.core.internals.blocks)"]
        BlockValuesRefs["BlockValuesRefs<br/>(Copy-on-Write tracking)"]
    end
    
    subgraph "Type System"
        ExtensionArray["ExtensionArray<br/>(pandas.core.arrays)"]
        ExtensionDtype["ExtensionDtype<br/>(pandas.core.dtypes.dtypes)"]
        ArrowExtensionArray["ArrowExtensionArray<br/>(pandas.core.arrays.arrow)"]
    end
    
    subgraph "Operations"
        GroupBy["GroupBy<br/>(pandas.core.groupby.groupby)"]
        BaseGrouper["BaseGrouper<br/>(pandas.core.groupby.ops)"]
        merge["merge()<br/>(pandas.core.reshape.merge)"]
    end
    
    subgraph "Time Series"
        Timestamp["Timestamp<br/>(pandas._libs.tslibs.timestamps)"]
        DatetimeArray["DatetimeArray<br/>(pandas.core.arrays.datetimes)"]
        BaseOffset["BaseOffset<br/>(pandas._libs.tslibs.offsets)"]
    end
    
    subgraph "I/O"
        read_csv["read_csv()<br/>(pandas.io.parsers.readers)"]
        CParserWrapper["CParserWrapper<br/>(C engine)"]
        to_datetime["to_datetime()<br/>(pandas.core.tools.datetimes)"]
    end
    
    DataFrame --> BlockManager
    Series --> BlockManager
    BlockManager --> Block
    Block --> ExtensionArray
    Block --> BlockValuesRefs
    
    ExtensionArray --> ExtensionDtype
    ArrowExtensionArray --> ExtensionArray
    
    DataFrame --> GroupBy
    GroupBy --> BaseGrouper
    
    DatetimeArray --> ExtensionArray
    DatetimeArray --> Timestamp
    Timestamp --> BaseOffset
    
    read_csv --> CParserWrapper
    read_csv --> to_datetime
    to_datetime --> DatetimeArray
```

Sources: [pandas/core/frame.py:270-421](), [pandas/core/series.py:212-319](), [pandas/core/indexes/base.py:324-381](), [pandas/core/generic.py:208-234]()

## Core Data Structures

### NDFrame Base Class

All pandas data structures inherit from `NDFrame`, which provides common functionality for labeled, n-dimensional data. The class hierarchy is:

### Class Hierarchy and Internal State
```mermaid
graph TD
    PandasObject["PandasObject<br/>(pandas.core.base)"]
    NDFrame["NDFrame<br/>(pandas.core.generic:208)"]
    DataFrame["DataFrame<br/>(pandas.core.frame:270)"]
    Series["Series<br/>(pandas.core.series:211)"]
    
    PandasObject --> NDFrame
    NDFrame --> DataFrame
    NDFrame --> Series
    
    NDFrame --> attrs["_attrs: dict<br/>(metadata)"]
    NDFrame --> flags["_flags: Flags<br/>(behavior control)"]
    NDFrame --> _mgr["_mgr: Manager<br/>(internal storage)"]
```

`NDFrame` implements:
- **Axis management**: Internal metadata tracking via `_internal_names` [pandas/core/generic.py:220-227]().
- **Manager initialization**: Construction from internal `Manager` objects via `_init_mgr` [pandas/core/generic.py:245-272]().
- **Copy-on-Write semantics**: Reference tracking through `BlockValuesRefs` integrated into the manager system [pandas/core/indexes/base.py:37-38]().

Sources: [pandas/core/generic.py:208-272](), [pandas/core/frame.py:270-271](), [pandas/core/series.py:211]()

### DataFrame and Series

**DataFrame** ([pandas/core/frame.py:270]()):
- 2D labeled data structure with heterogeneous column types.
- Backed by `BlockManager` which manages one or more `Block` objects [pandas/core/frame.py:162]().
- Key property: `_mgr` which holds the internal data representation [pandas/core/frame.py:412]().

**Series** ([pandas/core/series.py:211]()):
- 1D labeled array with homogeneous type.
- Backed by `SingleBlockManager` which manages a single array [pandas/core/series.py:143]().
- Inherits from both `IndexOpsMixin` and `NDFrame` [pandas/core/series.py:211]().

**Index** ([pandas/core/indexes/base.py:199]()):
- Immutable sequence for axis labels.
- Supports all NumPy numeric dtypes and ExtensionArray types [doc/source/whatsnew/v2.0.0.rst:33-52]().
- Specialized subclasses include `MultiIndex` [pandas/core/indexes/multi.py:199](), `DatetimeIndex`, and `RangeIndex`.

Sources: [pandas/core/frame.py:270-412](), [pandas/core/series.py:211-342](), [pandas/core/indexes/base.py:199](), [pandas/core/indexes/multi.py:199]()

## Internal Data Management: BlockManager System

The BlockManager system consolidates columns with the same dtype into `Block` objects to improve memory efficiency and operation performance.

- **BlockManager**: Manages multiple blocks for DataFrame.
- **SingleBlockManager**: Simplified manager for Series with a single block.
- **Block**: Wraps array data with placement information.
- **BlockValuesRefs**: Tracks references for Copy-on-Write [pandas/core/indexes/base.py:37-38](). Enables lazy copying where operations return views until modification occurs [doc/source/whatsnew/v2.0.0.rst:171-175]().

Sources: [pandas/core/frame.py:162-163](), [pandas/core/series.py:143](), [doc/source/whatsnew/v2.0.0.rst:171-175]()

## Copy-on-Write (CoW) Semantics

Introduced in pandas 2.0 and made default in 3.0, Copy-on-Write provides predictable copy/view behavior.

**Key principles** ([doc/source/whatsnew/v3.0.0.rst:84-127]()):
1. Any indexing operation behaves as if it returns a copy from a user API perspective.
2. Modifications only affect the object being modified directly.
3. **Chained assignment** (e.g., `df["a"][0] = value`) is deprecated and stops working [doc/source/whatsnew/v3.0.0.rst:103-107]().
4. Under the hood, pandas uses views and defers copies until modification via the lazy copy mechanism [doc/source/whatsnew/v2.0.0.rst:171-175]().

Sources: [doc/source/whatsnew/v3.0.0.rst:82-130](), [doc/source/whatsnew/v2.0.0.rst:171-180]()

## Type System: ExtensionArray Framework

Pandas provides an extensible type system through the `ExtensionArray` and `ExtensionDtype` interfaces.

**ExtensionArray** ([pandas/core/arrays/base.py]()):
- Abstract base class defining the array interface.
- Enables custom dtypes like `CategoricalDtype`, `DatetimeTZDtype`, and `PeriodDtype` [pandas/core/indexes/base.py:99-107]().

**Key implementations**:
- **ArrowExtensionArray**: Wraps `pyarrow.ChunkedArray` [pandas/core/indexes/base.py:138]().
- **BaseMaskedArray**: Provides nullable numeric types (Integer, Floating, Boolean) [pandas/core/indexes/base.py:139]().
- **StringArray**: Dedicated string storage [pandas/core/indexes/base.py:147]().

Sources: [pandas/core/indexes/base.py:99-147](), [doc/source/whatsnew/v1.5.0.rst:29-38]()

## PyArrow Integration

PyArrow is a required dependency starting with pandas 3.0 [doc/source/whatsnew/v2.1.0.rst:19-24]().

**String dtype changes** ([doc/source/whatsnew/v3.0.0.rst:25-79]()):
- Default string inference now produces PyArrow-backed strings [doc/source/whatsnew/v2.1.0.rst:42-44]().
- `dtype: str` replaces `dtype: object` for string data [doc/source/whatsnew/v3.0.0.rst:50-57]().

**Arrow PyCapsule Interface**:
- Supports zero-copy data exchange between different DataFrame libraries [doc/source/whatsnew/v3.0.0.rst:175-180]().

**ArrowDtype**:
- Allows pandas objects to be backed by any `pyarrow.DataType` [doc/source/whatsnew/v1.5.0.rst:35-37]().

Sources: [doc/source/whatsnew/v3.0.0.rst:25-192](), [doc/source/whatsnew/v2.1.0.rst:19-53](), [doc/source/whatsnew/v1.5.0.rst:29-53]()

## Major Subsystems

### GroupBy Operations
Implements the split-apply-combine pattern. It uses a `BaseGrouper` to manage group assignments and dispatches to Cython-optimized aggregations [pandas/core/frame.py:258-259]().

### Time Series Support
Includes comprehensive support for:
- **Scalars**: `Timestamp`, `Timedelta`, `Period`, and `NaT` [pandas/tests/api/test_api.py:77-85]().
- **Arrays**: `DatetimeArray`, `TimedeltaArray`, `PeriodArray` [pandas/core/frame.py:131-135]().
- **Offsets**: `DateOffset` and frequency-based logic [pandas/tests/api/test_api.py:68]().

### Input and Output (I/O)
The I/O subsystem handles a wide variety of formats. Readers include `read_csv`, `read_parquet`, `read_excel`, `read_sql`, and the new `read_iceberg` [pandas/tests/api/test_api.py:158-179]().
- **dtype_backend**: Allows returning pyarrow-backed or numpy-backed nullable dtypes during ingestion [doc/source/whatsnew/v2.0.0.rst:108-115]().

Sources: [pandas/tests/api/test_api.py:68-185](), [pandas/core/frame.py:131-135](), [doc/source/whatsnew/v2.0.0.rst:108-115]()

## Public API Surface

The top-level `pandas` namespace exposes core classes and functions for data manipulation.

| Category | Key Entities |
| :--- | :--- |
| **Data Structures** | `DataFrame`, `Series`, `Index`, `MultiIndex`, `Categorical` |
| **Dtypes** | `CategoricalDtype`, `DatetimeTZDtype`, `Int64Dtype`, `StringDtype`, `ArrowDtype` |
| **Manipulation** | `concat`, `merge`, `pivot`, `melt`, `cut`, `qcut`, `get_dummies` |
| **I/O Readers** | `read_csv`, `read_parquet`, `read_excel`, `read_json`, `read_sql`, `read_iceberg` |
| **Scalars** | `Timestamp`, `Timedelta`, `Period`, `Interval`, `NaT`, `NA` |

Sources: [pandas/tests/api/test_api.py:46-204](), [pandas/__init__.py]()

## Key Design Principles

1. **Copy-on-Write**: Ensuring consistent copy/view behavior and improving performance by avoiding unnecessary data duplication [doc/source/whatsnew/v3.0.0.rst:84-127]().
2. **Arrow Integration**: Leveraging Apache Arrow for memory-efficient string handling and zero-copy interoperability [doc/source/whatsnew/v2.1.0.rst:27-33]().
3. **Extensibility**: Providing the `ExtensionArray` protocol to allow third-party types to integrate seamlessly with pandas [web/pandas/community/ecosystem.md:40-43]().
4. **Expression Evaluation**: Introduction of `pd.col()` syntax for deferred expression building in methods like `assign` and `loc` [doc/source/whatsnew/v3.0.0.rst:135-143]().

Sources: [doc/source/whatsnew/v3.0.0.rst:25-143](), [web/pandas/community/ecosystem.md:40-43]()

---

