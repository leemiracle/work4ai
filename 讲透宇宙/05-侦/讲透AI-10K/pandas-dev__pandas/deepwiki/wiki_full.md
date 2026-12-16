# Page: Overview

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

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/code_checks.sh](ci/code_checks.sh)
- [doc/source/whatsnew/v1.5.0.rst](doc/source/whatsnew/v1.5.0.rst)
- [doc/source/whatsnew/v2.0.0.rst](doc/source/whatsnew/v2.0.0.rst)
- [doc/source/whatsnew/v2.1.0.rst](doc/source/whatsnew/v2.1.0.rst)
- [doc/source/whatsnew/v3.0.0.rst](doc/source/whatsnew/v3.0.0.rst)
- [pandas/core/frame.py](pandas/core/frame.py)
- [pandas/core/generic.py](pandas/core/generic.py)
- [pandas/core/indexes/base.py](pandas/core/indexes/base.py)
- [pandas/core/indexes/multi.py](pandas/core/indexes/multi.py)
- [pandas/core/internals/blocks.py](pandas/core/internals/blocks.py)
- [pandas/core/internals/managers.py](pandas/core/internals/managers.py)
- [pandas/core/series.py](pandas/core/series.py)
- [pandas/tests/arrays/categorical/test_replace.py](pandas/tests/arrays/categorical/test_replace.py)
- [pandas/tests/copy_view/__init__.py](pandas/tests/copy_view/__init__.py)
- [pandas/tests/copy_view/test_chained_assignment_deprecation.py](pandas/tests/copy_view/test_chained_assignment_deprecation.py)
- [pandas/tests/copy_view/test_clip.py](pandas/tests/copy_view/test_clip.py)
- [pandas/tests/copy_view/test_methods.py](pandas/tests/copy_view/test_methods.py)
- [pandas/tests/copy_view/test_replace.py](pandas/tests/copy_view/test_replace.py)
- [pandas/tests/copy_view/test_util.py](pandas/tests/copy_view/test_util.py)
- [pandas/tests/copy_view/util.py](pandas/tests/copy_view/util.py)
- [pandas/tests/internals/test_internals.py](pandas/tests/internals/test_internals.py)

</details>



pandas' data structures are built around three primary user-facing classes: `DataFrame`, `Series`, and `Index`. These inherit from common base classes and are backed by internal storage managers.

**Architecture overview:**
- User API: `DataFrame` (2D), `Series` (1D), `Index` (axis labels)
- Base class: `NDFrame` in [pandas/core/generic.py:208]()
- Internal storage: `BlockManager` and `SingleBlockManager` in [pandas/core/internals/managers.py:143]()
- Memory management: Copy-on-Write via `BlockValuesRefs` in [pandas/core/internals/blocks.py:24]()

**Related documentation:**
- [DataFrame and Series](#2.1)
- [Index Objects](#2.2)
- [Internal Storage: BlockManager and Blocks](#2.3)
- [Copy-on-Write Semantics](#2.4)

## The Three Core Structures

### DataFrame

**Class:** `pandas.core.frame.DataFrame` at [pandas/core/frame.py:270]()

Two-dimensional tabular structure with labeled axes.

| Attribute | Type | Description |
|-----------|------|-------------|
| `_mgr` | `BlockManager` | Internal columnar storage |
| `index` | `Index` | Row labels |
| `columns` | `Index` | Column labels |
| `_typ` | `str` | Set to `"dataframe"` |
| `ndim` | `int` | Always `2` |

**Key features:**
- Size-mutable: columns can be inserted/deleted [pandas/core/frame.py:272]()
- Heterogeneous dtypes: each column has independent dtype [pandas/core/frame.py:272]()
- Operations align on both row and column labels [pandas/core/frame.py:275]()
- Accessing a column (`df["col"]`) returns a `Series` [pandas/core/frame.py:276]()

### Series

**Class:** `pandas.core.series.Series` at [pandas/core/series.py:211]()

One-dimensional labeled array.

| Attribute | Type | Description |
|-----------|------|-------------|
| `_mgr` | `SingleBlockManager` | Internal 1D storage |
| `index` | `Index` | Row labels |
| `_name` | `Hashable` | Series name (optional) |
| `_typ` | `str` | Set to `"series"` |
| `ndim` | `int` | Always `1` |

**Key features:**
- Homogeneous dtype for all values [pandas/core/series.py:213]()
- Building block for DataFrame columns [pandas/core/frame.py:276]()
- Operations align on index labels [pandas/core/series.py:221]()
- More memory-efficient than single-column DataFrame

### Index

**Class:** `pandas.core.indexes.base.Index` at [pandas/core/indexes/base.py:324]()

Immutable sequence for axis labels.

| Attribute | Type | Description |
|-----------|------|-------------|
| `_data` | `ndarray` or `ExtensionArray` | Underlying array |
| `_name` | `Hashable` | Index name (optional) |
| `_engine` | `libindex.IndexEngine` | Fast lookup engine |
| `_typ` | `str` | Set to `"index"` |

**Key features:**
- Immutable: cannot modify values after creation
- Hashable elements: enables dict-like indexing [pandas/core/series.py:215]()
- Set operations: `union()`, `intersection()`, `difference()` [pandas/core/indexes/base.py:236]()
- Specialized subclasses: `RangeIndex`, `MultiIndex`, `DatetimeIndex`, etc. [pandas/core/indexes/base.py:108]()

**Sources:** [pandas/core/frame.py:270-300](), [pandas/core/series.py:211-250](), [pandas/core/indexes/base.py:324-380]()

## Class Hierarchy and Inheritance

**Diagram: Class Inheritance Hierarchy**

```mermaid
graph TB
    PandasObject["PandasObject"]
    IndexOpsMixin["IndexOpsMixin"]
    NDFrame["NDFrame<br/>pandas.core.generic:208"]
    DataFrame["DataFrame<br/>pandas.core.frame:270<br/>_typ='dataframe'"]
    Series["Series<br/>pandas.core.series:211<br/>_typ='series'"]
    Index["Index<br/>pandas.core.indexes.base:324"]
    RangeIndex["RangeIndex<br/>pandas.core.indexes.range"]
    MultiIndex["MultiIndex<br/>pandas.core.indexes.multi:199"]
    DatetimeIndex["DatetimeIndex<br/>pandas.core.indexes.datetimes"]
    
    PandasObject --> NDFrame
    IndexOpsMixin --> NDFrame
    IndexOpsMixin --> Index
    PandasObject --> Index
    
    NDFrame --> DataFrame
    NDFrame --> Series
    
    Index --> RangeIndex
    Index --> MultiIndex
    Index --> DatetimeIndex
    
    DataFrame -.has Index attributes.-> Index
    Series -.has Index attribute.-> Index
```

**NDFrame: Common Base Class**

`pandas.core.generic.NDFrame` at [pandas/core/generic.py:208]() provides shared functionality:

**Shared attributes:**
- `_mgr`: Manager object (`BlockManager` or `SingleBlockManager`) [pandas/core/generic.py:231]()
- `_attrs`: Dict for user-defined metadata [pandas/core/generic.py:232]()
- `_flags`: Flags object controlling behavior (e.g., `allows_duplicate_labels`) [pandas/core/generic.py:241]()

**Shared functionality:**
- Axis operations: `set_axis()` [pandas/core/generic.py:271]()
- Alignment: `align()`, `reindex()`
- Arithmetic: via `OpsMixin` [pandas/core/frame.py:270]()
- Aggregation: `sum()`, `mean()`, `std()`, `agg()`
- Copy-on-Write: Reference tracking via `_mgr.blocks[i].refs` [pandas/core/internals/blocks.py:148]()

**Sources:** [pandas/core/generic.py:208-250](), [pandas/core/frame.py:270](), [pandas/core/series.py:211]()

## Relationship Between Structures

**Diagram: Object Composition and Relationships**

```mermaid
graph TB
    DataFrame["DataFrame"]
    DF_index["index<br/>Index"]
    DF_columns["columns<br/>Index"]
    DF_mgr["_mgr<br/>BlockManager"]
    
    Series["Series"]
    SER_index["index<br/>Index"]
    SER_mgr["_mgr<br/>SingleBlockManager"]
    SER_name["_name<br/>Hashable"]
    
    Index["Index"]
    IDX_data["_data<br/>ndarray/ExtensionArray"]
    IDX_engine["_engine<br/>libindex.IndexEngine"]
    
    DataFrame --> DF_index
    DataFrame --> DF_columns
    DataFrame --> DF_mgr
    
    Series --> SER_index
    Series --> SER_mgr
    Series --> SER_name
    
    Index --> IDX_data
    Index --> IDX_engine
    
    DataFrame -- "df['col']" --> Series
```

**DataFrame to Series Relationship**

Accessing a column creates a `Series` from the internal manager:
- `df["col"]` creates a Series backed by the same data (Copy-on-Write) [doc/source/whatsnew/v3.0.0.rst:89]()
- Series `index` is the same Index object as `df.index`
- Implemented via `SingleBlockManager` construction [pandas/core/series.py:143]()

**Data Alignment**

Operations between pandas objects align on `Index` labels automatically:
- `DataFrame + DataFrame`: aligns on both `index` and `columns` [pandas/core/frame.py:275]()
- `Series + Series`: aligns on `index` [pandas/core/series.py:221]()
- Missing labels filled with `NaN` [pandas/core/series.py:219]()

**Sources:** [pandas/core/frame.py:270-280](), [pandas/core/series.py:211-225](), [doc/source/whatsnew/v3.0.0.rst:89-100]()

## Internal Storage Architecture

**Diagram: Internal Storage Stack**

```mermaid
graph TB
    DataFrame["DataFrame<br/>pandas.core.frame:270"]
    Series["Series<br/>pandas.core.series:211"]
    
    NDFrame["NDFrame<br/>pandas.core.generic:208<br/>_mgr attribute"]
    
    BlockManager["BlockManager<br/>pandas.core.internals.managers:570"]
    SingleBlockManager["SingleBlockManager<br/>pandas.core.internals.managers:1602"]
    
    Block["Block<br/>pandas.core.internals.blocks:138<br/>values: ArrayLike<br/>refs: BlockValuesRefs"]
    
    ndarray["numpy.ndarray"]
    ExtensionArray["ExtensionArray<br/>pandas.core.arrays"]
    
    DataFrame --> NDFrame
    Series --> NDFrame
    
    NDFrame -- "_mgr (2D)" --> BlockManager
    NDFrame -- "_mgr (1D)" --> SingleBlockManager
    
    BlockManager --> Block
    SingleBlockManager --> Block
    
    Block -- "values" --> ndarray
    Block -- "values" --> ExtensionArray
```

**BlockManager**

`pandas.core.internals.managers.BlockManager` manages 2D data by grouping columns with the same dtype [pandas/core/internals/managers.py:143]().

| Attribute | Type | Purpose |
|-----------|------|---------|
| `blocks` | `tuple[Block]` | Homogeneous dtype chunks [pandas/core/internals/managers.py:198]() |
| `axes` | `list[Index]` | `[columns, index]` [pandas/core/internals/managers.py:199]() |
| `_blknos` | `ndarray[intp]` | Maps column → block index [pandas/core/internals/managers.py:224]() |
| `_blklocs` | `ndarray[intp]` | Maps column → position in block [pandas/core/internals/managers.py:240]() |

**SingleBlockManager**

`pandas.core.internals.managers.SingleBlockManager` is a simplified manager for 1D `Series` data [pandas/core/internals/managers.py:1602]().
- Always contains exactly one `Block`
- Shares interface with `BlockManager` for code reuse

**Block**

`pandas.core.internals.blocks.Block` at [pandas/core/internals/blocks.py:138]() stores homogeneous dtype data.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `values` | `ndarray` or `ExtensionArray` | Actual data array [pandas/core/internals/blocks.py:146]() |
| `refs` | `BlockValuesRefs` | Copy-on-Write tracking [pandas/core/internals/blocks.py:148]() |
| `mgr_locs` | `BlockPlacement` | Column positions in manager [pandas/core/internals/blocks.py:221]() |

**Sources:** [pandas/core/internals/managers.py:143-250](), [pandas/core/internals/blocks.py:138-240]()

## Constructor Patterns

### DataFrame Construction

The `DataFrame` constructor at [pandas/core/frame.py:457]() routes various input types through internal managers:

| Input Type | Manager Function | File |
|------------|------------------|------|
| `dict` | `dict_to_mgr()` | [pandas/core/internals/construction.py:397]() |
| `ndarray` | `ndarray_to_mgr()` | [pandas/core/internals/construction.py:176]() |
| `list[dict]` | `nested_data_to_arrays()` | [pandas/core/internals/construction.py:583]() |

All paths produce a `BlockManager` passed to `NDFrame.__init__()` at [pandas/core/generic.py:238]().

**Sources:** [pandas/core/frame.py:457-600](), [pandas/core/internals/construction.py:109-600]()

### Series Constructor

`Series.__init__()` at [pandas/core/series.py:347]() handles input types like dicts, scalars, and arrays, feeding into `SingleBlockManager` at [pandas/core/series.py:143]().

**Sources:** [pandas/core/series.py:347-500]()

### Index Constructor

`Index.__new__()` at [pandas/core/indexes/base.py:486]() performs dtype-based subclass selection via `_dtype_to_subclass()` [pandas/core/indexes/base.py:614]().

| Dtype | Subclass |
|-------|----------|
| `datetime64[ns]` | `DatetimeIndex` |
| `range` | `RangeIndex` |
| `MultiIndex` | `MultiIndex` |

**Sources:** [pandas/core/indexes/base.py:486-630]()

## Copy-on-Write Semantics

Copy-on-Write (CoW) is the default behavior in pandas 3.0 [doc/source/whatsnew/v3.0.0.rst:81]().

**Key principles:**
1. **All derived objects behave as copies**: Indexing or methods return objects that act as copies [doc/source/whatsnew/v3.0.0.rst:89]().
2. **Lazy copying**: Data is shared via views until a modification is attempted, at which point a copy is made [doc/source/whatsnew/v2.0.0.rst:171]().
3. **Reference tracking**: `BlockValuesRefs` tracks how many objects reference each `Block` [pandas/core/internals/blocks.py:148]().

**Chained Assignment**: Updating a DataFrame with multiple indexing steps (e.g., `df["a"]["b"] = 1`) will raise `ChainedAssignmentError` [pandas/core/frame.py:51]().

**Sources:** [doc/source/whatsnew/v3.0.0.rst:81-131](), [pandas/core/internals/blocks.py:148-160](), [pandas/core/frame.py:51-58]()

## Summary

The core data structures form a cohesive hierarchy:
1. **NDFrame** provides common base logic for data manipulation and axis management.
2. **DataFrame** and **Series** are the primary user containers for 2D and 1D data.
3. **Index** objects manage labeling, alignment, and fast lookups.
4. **BlockManager** and **Blocks** handle efficient internal memory storage.
5. **Copy-on-Write** ensures predictable behavior and performance by deferring copies.

For more detailed information, see the child pages documenting each component.

**Sources:** [pandas/core/frame.py:270](), [pandas/core/series.py:211](), [pandas/core/generic.py:208](), [pandas/core/internals/managers.py:143]()

---

# Page: DataFrame and Series

# DataFrame and Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/code_checks.sh](ci/code_checks.sh)
- [doc/source/whatsnew/v1.5.0.rst](doc/source/whatsnew/v1.5.0.rst)
- [doc/source/whatsnew/v2.0.0.rst](doc/source/whatsnew/v2.0.0.rst)
- [doc/source/whatsnew/v2.1.0.rst](doc/source/whatsnew/v2.1.0.rst)
- [doc/source/whatsnew/v3.0.0.rst](doc/source/whatsnew/v3.0.0.rst)
- [pandas/core/apply.py](pandas/core/apply.py)
- [pandas/core/construction.py](pandas/core/construction.py)
- [pandas/core/dtypes/cast.py](pandas/core/dtypes/cast.py)
- [pandas/core/frame.py](pandas/core/frame.py)
- [pandas/core/generic.py](pandas/core/generic.py)
- [pandas/core/indexes/base.py](pandas/core/indexes/base.py)
- [pandas/core/indexes/multi.py](pandas/core/indexes/multi.py)
- [pandas/core/internals/construction.py](pandas/core/internals/construction.py)
- [pandas/core/series.py](pandas/core/series.py)
- [pandas/tests/apply/test_frame_apply.py](pandas/tests/apply/test_frame_apply.py)
- [pandas/tests/apply/test_frame_transform.py](pandas/tests/apply/test_frame_transform.py)
- [pandas/tests/apply/test_invalid_arg.py](pandas/tests/apply/test_invalid_arg.py)
- [pandas/tests/apply/test_series_apply.py](pandas/tests/apply/test_series_apply.py)
- [pandas/tests/arrays/test_array.py](pandas/tests/arrays/test_array.py)
- [pandas/tests/frame/constructors/test_from_records.py](pandas/tests/frame/constructors/test_from_records.py)
- [pandas/tests/frame/methods/test_rename.py](pandas/tests/frame/methods/test_rename.py)
- [pandas/tests/frame/test_api.py](pandas/tests/frame/test_api.py)
- [pandas/tests/frame/test_constructors.py](pandas/tests/frame/test_constructors.py)
- [pandas/tests/generic/test_frame.py](pandas/tests/generic/test_frame.py)
- [pandas/tests/generic/test_generic.py](pandas/tests/generic/test_generic.py)
- [pandas/tests/generic/test_series.py](pandas/tests/generic/test_series.py)
- [pandas/tests/series/methods/test_map.py](pandas/tests/series/methods/test_map.py)
- [pandas/tests/series/test_api.py](pandas/tests/series/test_api.py)
- [pandas/tests/series/test_constructors.py](pandas/tests/series/test_constructors.py)

</details>



## Overview

`DataFrame` and `Series` are the two primary user-facing data structures in pandas. `Series` [pandas/core/series.py:211]() is a one-dimensional labeled array, while `DataFrame` [pandas/core/frame.py:270]() is a two-dimensional tabular data structure with labeled axes. Both inherit from `NDFrame` [pandas/core/generic.py:208](), which provides the common interface for n-dimensional labeled data structures.

**Key characteristics:**
- **Series**: 1D structure with a single data axis, managed by `SingleBlockManager` [pandas/core/series.py:143]().
- **DataFrame**: 2D structure with row and column axes, managed by `BlockManager` [pandas/core/frame.py:162]().
- **NDFrame**: Abstract base class defining shared behavior (construction, indexing, arithmetic, metadata management) [pandas/core/generic.py:208]().

This page documents the class hierarchy, constructors, internal storage architecture, and key properties/methods. Related topics covered in other pages:
- **Index objects** for axis labels: See page 2.2
- **Internal Storage: BlockManager and Blocks**: See page 2.3
- **Copy-on-Write Semantics**: See page 2.4

Sources: [pandas/core/frame.py:270-350](), [pandas/core/series.py:211-300](), [pandas/core/generic.py:208-242]()

## Class Hierarchy and Core Components

```mermaid
graph TB
    subgraph "Mixin Classes"
        PandasObject["PandasObject<br/>base.py"]
        IndexOpsMixin["IndexOpsMixin<br/>base.py"]
        IndexingMixin["IndexingMixin<br/>indexing.py"]
        OpsMixin["OpsMixin<br/>arraylike.py"]
    end
    
    subgraph "Abstract Base"
        NDFrame["NDFrame<br/>generic.py:208<br/>_mgr: Manager<br/>_typ: str"]
    end
    
    subgraph "Concrete Classes"
        DataFrame["DataFrame<br/>frame.py:270<br/>_typ='dataframe'<br/>_mgr: BlockManager"]
        Series["Series<br/>series.py:211<br/>_typ='series'<br/>_mgr: SingleBlockManager"]
    end
    
    subgraph "Manager Layer"
        BlockManager["BlockManager<br/>internals/managers.py"]
        SingleBlockManager["SingleBlockManager<br/>internals/managers.py"]
    end
    
    subgraph "Index Types"
        Index["Index<br/>indexes/base.py:223"]
        MultiIndex["MultiIndex<br/>indexes/multi.py:199"]
    end
    
    PandasObject --> NDFrame
    IndexingMixin --> NDFrame
    
    NDFrame --> DataFrame
    NDFrame --> Series
    
    IndexOpsMixin --> Series
    OpsMixin --> DataFrame
    
    DataFrame -.uses.-> BlockManager
    Series -.uses.-> SingleBlockManager
    
    BlockManager -.uses.-> Index
    SingleBlockManager -.uses.-> Index
    Index --> MultiIndex
```

**Diagram: Class Hierarchy with Code Entities**

The inheritance structure shows:
- `NDFrame` [pandas/core/generic.py:208]() as the base, defining `_mgr` [pandas/core/generic.py:231]() and axis handling.
- `DataFrame` [pandas/core/frame.py:270]() uses `BlockManager` for 2D storage.
- `Series` [pandas/core/series.py:211]() uses `SingleBlockManager` for 1D storage.
- Both classes use mixin classes for specific functionality like arithmetic dispatch (`OpsMixin`) and common index operations (`IndexOpsMixin`).

Sources: [pandas/core/frame.py:270-278](), [pandas/core/series.py:211-224](), [pandas/core/generic.py:208-233]()

## NDFrame Base Class

`NDFrame` is the N-dimensional analogue serving as the foundation for both `DataFrame` and `Series`. It defines the core protocol that all pandas data structures must implement.

### Key Attributes

| Attribute | Type | Description | Line Reference |
|-----------|------|-------------|----------------|
| `_mgr` | `Manager` | BlockManager or SingleBlockManager storing the data | [pandas/core/generic.py:231]() |
| `_cache` | `dict` | Cache for computed properties | [pandas/core/generic.py:222]() |
| `_attrs` | `dict` | User-defined metadata dictionary | [pandas/core/generic.py:232]() |
| `_flags` | `Flags` | Configuration flags (e.g., duplicate labels) | [pandas/core/generic.py:225]() |
| `_metadata` | `list[str]` | Attribute names to preserve during operations | [pandas/core/generic.py:230]() |
| `_typ` | `str` | Type identifier ("series" or "dataframe") | [pandas/core/generic.py:233]() |

The `_mgr` attribute is initialized in `NDFrame.__init__` [pandas/core/generic.py:238-241]() and is the critical link to the internal storage layer.

### Constructor Pattern

```mermaid
graph LR
    UserInput["User Input<br/>dict, list, array, etc."]
    Constructor["DataFrame.__init__<br/>or Series.__init__"]
    Sanitization["sanitize_array<br/>construction.py"]
    MgrConstruction["arrays_to_mgr<br/>dict_to_mgr"]
    NDFrameInit["NDFrame.__init__<br/>Sets _mgr attribute"]
    
    UserInput --> Constructor
    Constructor --> Sanitization
    Sanitization --> MgrConstruction
    MgrConstruction --> NDFrameInit
```

**Diagram: Construction Flow from User Input to NDFrame**

All user-facing constructors eventually call helper functions to produce a `Manager` object, which is then passed to `NDFrame.__init__` [pandas/core/generic.py:238]().

Sources: [pandas/core/generic.py:220-241](), [pandas/core/frame.py:613-620](), [pandas/core/series.py:445-511]()

## DataFrame Implementation

### Class Definition

The `DataFrame` class is defined at [pandas/core/frame.py:270](). It provides a 2D tabular data structure with labeled axes (rows and columns).

Key class-level attributes:

| Attribute | Value | Purpose | Line Reference |
|-----------|-------|---------|----------------|
| `_typ` | `"dataframe"` | Type identifier for dispatch | [pandas/core/frame.py:488]() |
| `__pandas_priority__` | `4000` | Priority for operation dispatch | [pandas/core/frame.py:492]() |
| `_mgr` | `BlockManager` | Internal data storage manager | [pandas/core/frame.py:162]() |

### Constructor and Sanitization Pipeline

The `DataFrame.__init__` method [pandas/core/frame.py:613]() routes various input types through a sanitization pipeline:

```mermaid
graph TB
    Init["DataFrame.__init__<br/>frame.py:613"]
    
    CheckType{"Input Type?"}
    
    DataFrame_Path["isinstance(data, DataFrame)"]
    Dict_Path["isinstance(data, dict)"]
    Array_Path["ndarray / Iterable"]
    
    DictToMgr["dict_to_mgr<br/>internals/construction.py:166"]
    ArraysToMgr["arrays_to_mgr<br/>internals/construction.py:163"]
    NdarrayToMgr["ndarray_to_mgr<br/>internals/construction.py:167"]
    
    Sanitize["sanitize_array<br/>construction.py:140"]
    
    Manager["BlockManager"]
    NDFrameInit["NDFrame.__init__"]
    
    Init --> CheckType
    CheckType --> DataFrame_Path --> Manager
    CheckType --> Dict_Path --> DictToMgr --> Manager
    CheckType --> Array_Path --> Sanitize --> ArraysToMgr --> Manager
    Manager --> NDFrameInit
```

**Diagram: DataFrame Construction Pipeline**

Helper functions from `pandas/core/internals/construction.py` used in construction:
- `dict_to_mgr` [pandas/core/internals/construction.py:166](): Converts dictionaries to `BlockManager`.
- `arrays_to_mgr` [pandas/core/internals/construction.py:163](): Converts sequences of arrays.
- `ndarray_to_mgr` [pandas/core/internals/construction.py:167](): Converts 2D NumPy arrays.

Sources: [pandas/core/frame.py:613-650](), [pandas/core/internals/construction.py:163-172]()

## Series Implementation

### Class Definition

The `Series` class is defined at [pandas/core/series.py:211](). It represents a 1-dimensional array with axis labels.

Key class-level attributes:

| Attribute | Value | Purpose | Line Reference |
|-----------|-------|---------|----------------|
| `_typ` | `"series"` | Type identifier | [pandas/core/series.py:337]() |
| `__pandas_priority__` | `3000` | Priority for operation dispatch | [pandas/core/series.py:350]() |
| `_mgr` | `SingleBlockManager` | Internal 1D data storage | [pandas/core/series.py:143]() |

### Constructor Lifecycle

The `Series.__init__` method [pandas/core/series.py:368]() handles 1D data. If the input is already a `SingleBlockManager`, it uses a fast path [pandas/core/series.py:377-380](). Otherwise, it calls `sanitize_array` [pandas/core/series.py:486]() to ensure data is in a supported format before creating the manager via `SingleBlockManager.from_array` [pandas/core/series.py:510]().

Sources: [pandas/core/series.py:368-513](), [pandas/core/construction.py:140]()

## Key Methods and Operations

### Type Casting (astype)

The `astype` method is implemented in `NDFrame` [pandas/core/generic.py:6281](). It dispatches to `astype_array` or specific manager methods to convert data types. It supports both NumPy dtypes and pandas `ExtensionDtype` [pandas/core/generic.py:6281]().

### Copying (copy)

The `copy` method [pandas/core/generic.py:6393]() creates a copy of the object. In pandas 3.0+, with **Copy-on-Write** (CoW) enabled, `copy(deep=False)` creates a shallow copy that shares the underlying data blocks until a modification occurs [doc/source/whatsnew/v3.0.0.rst:83-111]().

### Renaming and Axis Setting

- `rename`: Allows changing axis labels. It creates a new object with updated `Index` objects in the manager [pandas/core/generic.py:1182]().
- `set_axis`: Assigns a new `Index` to a specified axis [pandas/core/generic.py:769](). It validates the length of the new index against the manager's dimensions.

Sources: [pandas/core/generic.py:6281](), [pandas/core/generic.py:6393](), [pandas/core/generic.py:769](), [doc/source/whatsnew/v3.0.0.rst:83-111]()

## Construction Lifecycle and Sanitization

The `sanitize_array` function [pandas/core/construction.py:140]() is critical for ensuring consistency across different input types (scalars, lists, arrays).

1. **Scalar expansion**: If data is a scalar and an index is provided, `sanitize_array` expands the scalar to match the index length [pandas/core/construction.py:140]().
2. **Type inference**: If no dtype is provided, pandas infers the most appropriate type using `infer_dtype_from_object` or `infer_dtype_from_scalar` [pandas/core/frame.py:84-97]().
3. **Validation**: Ensures that the data length matches the index length [pandas/core/series.py:486]().

Sources: [pandas/core/construction.py:140](), [pandas/core/series.py:486](), [pandas/core/frame.py:84-97]()

## Summary of Dispatch Priority

Pandas uses a priority system to determine which class handles an operation when multiple pandas objects are involved (e.g., `df + ser`).

| Class | Priority | Reference |
|-------|----------|-----------|
| `DataFrame` | 4000 | [pandas/core/frame.py:492]() |
| `Series` | 3000 | [pandas/core/series.py:350]() |
| `Index` | 2000 | [pandas/core/indexes/base.py:379]() |

Sources: [pandas/core/frame.py:492](), [pandas/core/series.py:350](), [pandas/core/indexes/base.py:379]()

---

# Page: Index Objects

# Index Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/multiindex_object.py](asv_bench/benchmarks/multiindex_object.py)
- [ci/code_checks.sh](ci/code_checks.sh)
- [doc/source/whatsnew/v1.5.0.rst](doc/source/whatsnew/v1.5.0.rst)
- [doc/source/whatsnew/v2.0.0.rst](doc/source/whatsnew/v2.0.0.rst)
- [doc/source/whatsnew/v2.1.0.rst](doc/source/whatsnew/v2.1.0.rst)
- [doc/source/whatsnew/v2.1.3.rst](doc/source/whatsnew/v2.1.3.rst)
- [doc/source/whatsnew/v3.0.0.rst](doc/source/whatsnew/v3.0.0.rst)
- [pandas/_libs/include/pandas/vendored/klib/khash_python.h](pandas/_libs/include/pandas/vendored/klib/khash_python.h)
- [pandas/_libs/index.pyi](pandas/_libs/index.pyi)
- [pandas/_libs/index.pyx](pandas/_libs/index.pyx)
- [pandas/_libs/index_class_helper.pxi.in](pandas/_libs/index_class_helper.pxi.in)
- [pandas/core/frame.py](pandas/core/frame.py)
- [pandas/core/generic.py](pandas/core/generic.py)
- [pandas/core/indexes/base.py](pandas/core/indexes/base.py)
- [pandas/core/indexes/multi.py](pandas/core/indexes/multi.py)
- [pandas/core/indexes/range.py](pandas/core/indexes/range.py)
- [pandas/core/series.py](pandas/core/series.py)
- [pandas/tests/base/test_fillna.py](pandas/tests/base/test_fillna.py)
- [pandas/tests/base/test_unique.py](pandas/tests/base/test_unique.py)
- [pandas/tests/copy_view/index/test_index.py](pandas/tests/copy_view/index/test_index.py)
- [pandas/tests/frame/methods/test_set_index.py](pandas/tests/frame/methods/test_set_index.py)
- [pandas/tests/indexes/base_class/test_indexing.py](pandas/tests/indexes/base_class/test_indexing.py)
- [pandas/tests/indexes/multi/test_compat.py](pandas/tests/indexes/multi/test_compat.py)
- [pandas/tests/indexes/multi/test_constructors.py](pandas/tests/indexes/multi/test_constructors.py)
- [pandas/tests/indexes/multi/test_duplicates.py](pandas/tests/indexes/multi/test_duplicates.py)
- [pandas/tests/indexes/multi/test_equivalence.py](pandas/tests/indexes/multi/test_equivalence.py)
- [pandas/tests/indexes/multi/test_get_set.py](pandas/tests/indexes/multi/test_get_set.py)
- [pandas/tests/indexes/multi/test_indexing.py](pandas/tests/indexes/multi/test_indexing.py)
- [pandas/tests/indexes/multi/test_integrity.py](pandas/tests/indexes/multi/test_integrity.py)
- [pandas/tests/indexes/multi/test_missing.py](pandas/tests/indexes/multi/test_missing.py)
- [pandas/tests/indexes/multi/test_setops.py](pandas/tests/indexes/multi/test_setops.py)
- [pandas/tests/indexes/multi/test_sorting.py](pandas/tests/indexes/multi/test_sorting.py)
- [pandas/tests/indexes/numeric/test_indexing.py](pandas/tests/indexes/numeric/test_indexing.py)
- [pandas/tests/indexes/numeric/test_join.py](pandas/tests/indexes/numeric/test_join.py)
- [pandas/tests/indexes/numeric/test_numeric.py](pandas/tests/indexes/numeric/test_numeric.py)
- [pandas/tests/indexes/object/test_indexing.py](pandas/tests/indexes/object/test_indexing.py)
- [pandas/tests/indexes/ranges/test_indexing.py](pandas/tests/indexes/ranges/test_indexing.py)
- [pandas/tests/indexes/ranges/test_join.py](pandas/tests/indexes/ranges/test_join.py)
- [pandas/tests/indexes/ranges/test_range.py](pandas/tests/indexes/ranges/test_range.py)
- [pandas/tests/indexes/ranges/test_setops.py](pandas/tests/indexes/ranges/test_setops.py)
- [pandas/tests/indexes/test_any_index.py](pandas/tests/indexes/test_any_index.py)
- [pandas/tests/indexes/test_base.py](pandas/tests/indexes/test_base.py)
- [pandas/tests/indexes/test_common.py](pandas/tests/indexes/test_common.py)
- [pandas/tests/indexes/test_datetimelike.py](pandas/tests/indexes/test_datetimelike.py)
- [pandas/tests/indexes/test_numpy_compat.py](pandas/tests/indexes/test_numpy_compat.py)
- [pandas/tests/indexes/test_old_base.py](pandas/tests/indexes/test_old_base.py)
- [pandas/tests/indexes/test_setops.py](pandas/tests/indexes/test_setops.py)
- [pandas/tests/indexing/multiindex/test_sorted.py](pandas/tests/indexing/multiindex/test_sorted.py)
- [pandas/tests/series/methods/test_isin.py](pandas/tests/series/methods/test_isin.py)

</details>



## Purpose and Scope

This document describes the Index class hierarchy in pandas, which provides immutable labeled sequences for data alignment and indexing. Index objects serve as axis labels for `DataFrame` and `Series` objects, enabling automatic data alignment, efficient lookups, and hierarchical indexing. This page covers the evolution from type-specific classes to the unified `Index` model, the engine architecture for lookups, and specialized implementations like `MultiIndex` and `RangeIndex`.

---

## Index Class Hierarchy

The Index system in pandas is built around a base `Index` class with several specialized subclasses. In recent versions (pandas 2.0+), many type-specific subclasses like `Int64Index` or `Float64Index` were removed in favor of a unified `Index` class that can hold any NumPy numeric dtype [doc/source/whatsnew/v2.0.0.rst:33-53]().

```mermaid
graph TB
    IndexOpsMixin["IndexOpsMixin<br/>pandas.core.base"]
    PandasObject["PandasObject<br/>pandas.core.base"]
    Index["Index<br/>pandas.core.indexes.base"]
    
    RangeIndex["RangeIndex<br/>pandas.core.indexes.range"]
    CategoricalIndex["CategoricalIndex<br/>(categorical data)"]
    MultiIndex["MultiIndex<br/>pandas.core.indexes.multi"]
    DatetimeIndex["DatetimeIndex<br/>pandas.core.indexes.datetimes"]
    TimedeltaIndex["TimedeltaIndex<br/>pandas.core.indexes.timedeltas"]
    PeriodIndex["PeriodIndex<br/>pandas.core.indexes.period"]
    IntervalIndex["IntervalIndex<br/>pandas.core.indexes.interval"]
    
    IndexOpsMixin --> Index
    PandasObject --> Index
    
    Index --> RangeIndex
    Index --> MultiIndex
    Index --> DatetimeIndex
    Index --> TimedeltaIndex
    Index --> PeriodIndex
    
    Index -. "dtype-based dispatch" .-> DatetimeIndex
    Index -. "dtype-based dispatch" .-> TimedeltaIndex
```

**Sources:** [pandas/core/indexes/base.py:150-153](), [pandas/core/indexes/multi.py:199-201](), [pandas/core/indexes/range.py:82-84]()

---

## Core Index Class

The `Index` class is the fundamental indexing structure. It is designed to be immutable; any operation that would modify an index returns a new instance.

### Construction and Dispatch

The `Index` constructor is a factory that dispatches to specialized subclasses based on the input data type. Since pandas 2.0, `Index` can directly hold all numpy numeric dtypes (e.g., `int8`, `float32`) [doc/source/whatsnew/v2.0.0.rst:52-59]().

```mermaid
graph LR
    subgraph "Construction Logic"
        Input["Input Data"]
        Ctor["Index.__new__"]
        Inference["Type Inference<br/>(pandas.core.dtypes.common)"]
    end
    
    subgraph "Target Classes"
        RI["RangeIndex"]
        DTI["DatetimeIndex"]
        MI["MultiIndex"]
        BaseIdx["Index (Numeric/Object)"]
    end
    
    Input --> Ctor
    Ctor --> Inference
    Inference -->|"range object"| RI
    Inference -->|"datetime64"| DTI
    Inference -->|"list of tuples"| MI
    Inference -->|"numeric/object"| BaseIdx
```

**Key Properties:**
- **Immutability**: Ensures index integrity for alignment [pandas/core/indexes/base.py:150-153]().
- **Data Storage**: Data is typically stored in a 1D NumPy array or an `ExtensionArray` [pandas/core/indexes/base.py:137-144]().
- **Alignment**: Facilitates automatic alignment between `Series` and `DataFrame` objects [pandas/core/frame.py:7-10]().

**Sources:** [pandas/core/indexes/base.py:1-223](), [doc/source/whatsnew/v2.0.0.rst:33-53]()

---

## Index Engine System

For high-performance label lookups, `Index` objects utilize specialized "engines" implemented in Cython. These engines manage hash tables for mapping labels to integer locations.

### Engine Architecture

The engine is accessed via the `_engine` property and is instantiated based on the index's dtype [pandas/core/indexes/base.py:229-256]().

| Dtype Group | Engine Class (from `pandas._libs.index`) |
| :--- | :--- |
| **Signed Integer** | `Int64Engine`, `Int32Engine`, etc. |
| **Unsigned Integer** | `UInt64Engine`, `UInt32Engine`, etc. |
| **Floating** | `Float64Engine`, `Float32Engine` |
| **Object** | `ObjectEngine` |
| **Masked/Nullable** | `MaskedInt64Engine`, `MaskedFloat64Engine`, etc. |

The `_masked_engines` dictionary maps string-based dtype names to specialized engines that handle missing values (NA) efficiently [pandas/core/indexes/base.py:229-256]().

**Sources:** [pandas/core/indexes/base.py:229-256](), [pandas/core/indexes/range.py:148-150]()

---

## Specialized Index Types

### RangeIndex
`RangeIndex` is a memory-saving special case that represents a monotonic integer range (start, stop, step) [pandas/core/indexes/range.py:84-88](). It avoids materializing the full array of integers in memory unless absolutely necessary.
- **Default**: It is the default index type when no index is provided [pandas/core/indexes/range.py:90-91]().
- **Implementation**: Wraps a Python `range` object internally [pandas/core/indexes/range.py:145]().

### MultiIndex
`MultiIndex` enables hierarchical indexing, allowing multiple keys to refer to a single row/column [pandas/core/indexes/multi.py:201-205]().
- **Levels**: The unique labels for each level [pandas/core/indexes/multi.py:209-210]().
- **Codes**: Integer arrays designating which label from the level is at each location [pandas/core/indexes/multi.py:211-212]().
- **Engines**: Uses specialized engines like `MultiIndexUInt64Engine` which map label combinations to integers to avoid expensive tuple hashing [pandas/core/indexes/multi.py:127-131]().

### DatetimeIndex
Specialized for `datetime64[ns]` data. It inherits from `DatetimeIndexOpsMixin` and typically wraps a `DatetimeArray` [pandas/core/indexes/base.py:111-118](). It provides temporal properties like `.year`, `.month`, and `.day`.

**Sources:** [pandas/core/indexes/range.py:82-145](), [pandas/core/indexes/multi.py:199-232]()

---

## Operations and Data Alignment

### Set Operations
Indexes support high-performance set operations (union, intersection, difference) which are critical for data alignment during arithmetic between pandas objects.
- **Union**: `Index.union` combines labels from two indexes [pandas/core/indexes/base.py:264-274]().
- **Join**: `Index.join` facilitates relational-style joins (left, right, inner, outer) [pandas/core/indexes/base.py:265-273]().

### Data Flow: Alignment during Arithmetic
When two Series `s1 + s2` are added, pandas performs the following:
1. Calls `s1.index.union(s2.index)` to find the result index.
2. Calls `s1.index.get_indexer(result_index)` and `s2.index.get_indexer(result_index)` to find the positional mapping.
3. Reindexes both Series to the new union index.
4. Performs the element-wise addition on the aligned underlying arrays.

**Sources:** [pandas/core/indexes/base.py:259-281](), [pandas/core/series.py:221-223]()

---

## Evolution and Modern Semantics

### String Dtype (Pandas 3.0)
In pandas 3.0, a dedicated `str` data type (backed by PyArrow) is the default for string data [doc/source/whatsnew/v3.0.0.rst:27-39](). This replaces the legacy `object` dtype for strings in Index objects, improving memory efficiency and performance.

### Copy-on-Write (CoW)
Under CoW (default in 3.0), Index objects participate in lazy copying [doc/source/whatsnew/v3.0.0.rst:86-118]().
- **Reference Tracking**: `Index` objects track data references via `BlockValuesRefs` [pandas/core/indexes/base.py:37]().
- **Mutation**: Since Indexes are immutable, "mutation" usually refers to operations like `rename` or `reindex`. These return new Index objects that may share the underlying data buffer with the original until a write occurs on either side.

**Sources:** [doc/source/whatsnew/v3.0.0.rst:27-118](), [pandas/core/indexes/base.py:37]()

---

# Page: Internal Storage: BlockManager and Blocks

# Internal Storage: BlockManager and Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/algos.pyi](pandas/_libs/algos.pyi)
- [pandas/_libs/algos.pyx](pandas/_libs/algos.pyx)
- [pandas/_libs/algos_common_helper.pxi.in](pandas/_libs/algos_common_helper.pxi.in)
- [pandas/_libs/algos_take_helper.pxi.in](pandas/_libs/algos_take_helper.pxi.in)
- [pandas/_libs/hashing.pyx](pandas/_libs/hashing.pyx)
- [pandas/_libs/internals.pyi](pandas/_libs/internals.pyi)
- [pandas/_libs/internals.pyx](pandas/_libs/internals.pyx)
- [pandas/_libs/interval.pyi](pandas/_libs/interval.pyi)
- [pandas/_libs/interval.pyx](pandas/_libs/interval.pyx)
- [pandas/_libs/join.pyx](pandas/_libs/join.pyx)
- [pandas/core/arrays/arrow/_arrow_utils.py](pandas/core/arrays/arrow/_arrow_utils.py)
- [pandas/core/internals/__init__.py](pandas/core/internals/__init__.py)
- [pandas/core/internals/api.py](pandas/core/internals/api.py)
- [pandas/core/internals/blocks.py](pandas/core/internals/blocks.py)
- [pandas/core/internals/concat.py](pandas/core/internals/concat.py)
- [pandas/core/internals/managers.py](pandas/core/internals/managers.py)
- [pandas/core/reshape/concat.py](pandas/core/reshape/concat.py)
- [pandas/tests/arrays/categorical/test_replace.py](pandas/tests/arrays/categorical/test_replace.py)
- [pandas/tests/arrays/interval/test_interval.py](pandas/tests/arrays/interval/test_interval.py)
- [pandas/tests/arrays/period/test_arrow_compat.py](pandas/tests/arrays/period/test_arrow_compat.py)
- [pandas/tests/arrays/period/test_constructors.py](pandas/tests/arrays/period/test_constructors.py)
- [pandas/tests/copy_view/__init__.py](pandas/tests/copy_view/__init__.py)
- [pandas/tests/copy_view/test_chained_assignment_deprecation.py](pandas/tests/copy_view/test_chained_assignment_deprecation.py)
- [pandas/tests/copy_view/test_clip.py](pandas/tests/copy_view/test_clip.py)
- [pandas/tests/copy_view/test_methods.py](pandas/tests/copy_view/test_methods.py)
- [pandas/tests/copy_view/test_replace.py](pandas/tests/copy_view/test_replace.py)
- [pandas/tests/copy_view/test_util.py](pandas/tests/copy_view/test_util.py)
- [pandas/tests/copy_view/util.py](pandas/tests/copy_view/util.py)
- [pandas/tests/frame/methods/test_cov_corr.py](pandas/tests/frame/methods/test_cov_corr.py)
- [pandas/tests/indexes/datetimes/methods/test_delete.py](pandas/tests/indexes/datetimes/methods/test_delete.py)
- [pandas/tests/indexes/datetimes/methods/test_repeat.py](pandas/tests/indexes/datetimes/methods/test_repeat.py)
- [pandas/tests/indexes/datetimes/methods/test_tz_localize.py](pandas/tests/indexes/datetimes/methods/test_tz_localize.py)
- [pandas/tests/indexes/datetimes/methods/test_unique.py](pandas/tests/indexes/datetimes/methods/test_unique.py)
- [pandas/tests/internals/test_api.py](pandas/tests/internals/test_api.py)
- [pandas/tests/internals/test_internals.py](pandas/tests/internals/test_internals.py)
- [pandas/tests/reshape/concat/test_concat.py](pandas/tests/reshape/concat/test_concat.py)
- [pandas/tests/series/methods/test_drop.py](pandas/tests/series/methods/test_drop.py)

</details>



## Purpose and Scope

This page documents pandas' internal storage architecture based on the `BlockManager` and `Block` classes. These components form the hidden layer between user-facing data structures (DataFrame, Series) and the underlying array storage. Understanding this architecture is essential for:

- Contributing to pandas internals.
- Understanding memory layout and performance characteristics.
- Debugging internal issues and type-coercion side effects.
- Understanding how Copy-on-Write (CoW) semantics are implemented via reference tracking.

**Related pages:**
- **2.1. DataFrame and Series**: For the user-facing API.
- **2.4. Copy-on-Write Semantics**: For reference tracking built on this architecture.
- **3.2. Extension Arrays Framework**: For the array types that blocks can contain.

This is **not** a public API—these classes are internal implementation details subject to change.

---

## Architecture Overview

The storage architecture consists of three layers:

**Storage Architecture Hierarchy**

```mermaid
graph TB
    subgraph "User-Facing Layer"
        DF["DataFrame"]
        SER["Series"]
        NDFRAME["NDFrame base class"]
    end
    
    subgraph "Manager Layer"
        BM["BlockManager<br/>(2D coordinator)"]
        SBM["SingleBlockManager<br/>(1D coordinator)"]
        AM["ArrayManager<br/>(Experimental Columnar)"]
    end
    
    subgraph "Block Layer"
        BLOCK["Block objects"]
        BP["BlockPlacement<br/>(column mapping)"]
        REFS["BlockValuesRefs<br/>(COW tracking)"]
    end
    
    subgraph "Storage Layer"
        NDARRAY["NumPy ndarray"]
        EA["ExtensionArray"]
        DTARRAY["DatetimeArray"]
        CATARRAY["Categorical"]
        SPARSE["SparseArray"]
    end
    
    DF --> NDFRAME
    SER --> NDFRAME
    
    NDFRAME -->|"_mgr attribute"| BM
    NDFRAME -->|"_mgr attribute"| SBM
    NDFRAME -.->|"_mgr attribute"| AM
    
    BM -->|"contains tuple of"| BLOCK
    SBM -->|"contains single"| BLOCK
    
    BLOCK -->|"has"| BP
    BLOCK -->|"has"| REFS
    BLOCK -->|"values attribute"| NDARRAY
    BLOCK -->|"values attribute"| EA
    
    EA --> DTARRAY
    EA --> CATARRAY
    EA --> SPARSE
```

Sources: [pandas/core/internals/managers.py:143-209](), [pandas/core/internals/blocks.py:138-152]()

---

## BlockManager: The 2D Data Coordinator

The `BlockManager` class manages a collection of `Block` objects for 2D data structures (DataFrame). Its primary responsibility is coordinating access to blocks of homogeneous-dtype data organized by columns.

### Core Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **Block organization** | Maintains a tuple of `Block` objects, each containing data for one or more columns [pandas/core/internals/managers.py:198-198](). |
| **Axis management** | Stores column index (axis 0) and row index (axis 1) [pandas/core/internals/managers.py:199-199](). |
| **Column location tracking** | Maps column positions to blocks via `blknos` and `blklocs` arrays [pandas/core/internals/managers.py:224-248](). |
| **Block consolidation** | Combines blocks with the same dtype when beneficial to reduce fragmentation [pandas/core/internals/blocks.py:175-182](). |
| **Copy-on-Write integration** | Tracks references via `BlockValuesRefs` to enable efficient shallow copying [pandas/core/internals/blocks.py:24-25](). |

### Key Attributes

```mermaid
graph LR
    BM["BlockManager"]
    
    BM --> BLOCKS["blocks: tuple[Block, ...]<br/>Ordered collection of Block objects"]
    BM --> AXES["axes: list[Index]<br/>[columns_index, rows_index]"]
    BM --> BLKNOS["_blknos: ndarray[intp]<br/>Block number for each column"]
    BM --> BLKLOCS["_blklocs: ndarray[intp]<br/>Location within block for each column"]
    BM --> CONSOLIDATED["_is_consolidated: bool<br/>Whether blocks are consolidated"]
```

Sources: [pandas/core/internals/managers.py:194-206]()

### Column Location Mapping

The `blknos` and `blklocs` arrays provide O(1) column lookup:

```mermaid
graph TB
    subgraph "Column Mapping Example"
        COLS["DataFrame columns:<br/>['A', 'B', 'C', 'D', 'E']"]
        
        BLKNOS["blknos = [0, 0, 1, 0, 2]<br/>Which block contains each column"]
        BLKLOCS["blklocs = [0, 1, 0, 2, 0]<br/>Position within that block"]
        
        COLS --> BLKNOS
        COLS --> BLKLOCS
        
        BLOCK0["Block 0: float64<br/>Columns A, B, D<br/>Shape: (3, n_rows)"]
        BLOCK1["Block 1: object<br/>Column C<br/>Shape: (1, n_rows)"]
        BLOCK2["Block 2: int64<br/>Column E<br/>Shape: (1, n_rows)"]
        
        BLKNOS --> BLOCK0
        BLKNOS --> BLOCK1
        BLKNOS --> BLOCK2
    end
```

Sources: [pandas/core/internals/managers.py:224-248]()

The lookup algorithm:
1. For column `i`, find the block number: `blkno = blknos[i]`.
2. Find the position within that block: `loc = blklocs[i]`.
3. Access the data: `blocks[blkno].values[loc]`.

### SingleBlockManager for Series

`SingleBlockManager` is a specialized manager for 1D data (Series) containing exactly one block [pandas/core/internals/managers.py:258-262]().

| Feature | BlockManager | SingleBlockManager |
|---------|-------------|-------------------|
| **Dimensionality** | 2D (DataFrame) | 1D (Series) |
| **Number of blocks** | Multiple (typically) | Always 1 |
| **Axes** | [columns, rows] | [rows] |
| **Use case** | `DataFrame._mgr` | `Series._mgr` |

Sources: [pandas/core/internals/managers.py:250-266]()

---

## Block Objects

A `Block` is the fundamental unit of homogeneous-dtype storage. Each block holds a contiguous array of values with the same dtype for one or more columns.

### Block Structure

```mermaid
graph TB
    subgraph "Block Components"
        BLOCK["Block instance"]
        
        VALUES["values: ndarray | ExtensionArray<br/>The actual data"]
        PLACEMENT["_mgr_locs: BlockPlacement<br/>Which columns this block represents"]
        NDIM["ndim: int<br/>Number of dimensions (1 or 2)"]
        REFS["refs: BlockValuesRefs<br/>Reference tracking for COW"]
        DTYPE["dtype: DtypeObj<br/>Cached dtype property"]
        
        BLOCK --> VALUES
        BLOCK --> PLACEMENT
        BLOCK --> NDIM
        BLOCK --> REFS
        BLOCK --> DTYPE
    end
```

Sources: [pandas/core/internals/blocks.py:138-152]()

### BlockPlacement: Column Mapping

`BlockPlacement` is a Cython class (defined in `pandas/_libs.internals`) that efficiently represents which column positions a block manages [pandas/_libs/internals.pyx:36-41]().

```python
# From pandas._libs.internals import BlockPlacement

# Example: Block manages columns at positions 0, 2, 4
placement = BlockPlacement(slice(0, 5, 2))

# Properties
placement.indexer     # Returns slice or array [pandas/_libs/internals.pyx:121-129]
placement.as_array    # Always returns ndarray [pandas/_libs/internals.pyx:132-145]
len(placement)        # Number of columns managed [pandas/_libs/internals.pyx:93-97]
```

Sources: [pandas/_libs/internals.pyx:36-224]()

### Block Types and Characteristics

All blocks are instances of the `Block` class (no longer specialized subclasses like `FloatBlock` as of pandas 2.0+). Behavior varies based on the dtype of the `values` attribute [pandas/core/internals/blocks.py:138-152]().

| Values Type | Characteristics |
|------------|----------------|
| `np.ndarray` | Standard NumPy storage. `is_extension` is False [pandas/core/internals/blocks.py:170-171](). |
| `ExtensionArray` | Specialized pandas storage (e.g., Categorical, DatetimeArray). `is_extension` is True [pandas/core/internals/blocks.py:170-171](). |
| `Object` | Dtype is `np.dtype("object")`. `is_object` is True [pandas/core/internals/blocks.py:165-166](). |

Sources: [pandas/core/internals/blocks.py:154-206]()

---

## Block Operations

Blocks implement core data manipulation operations that propagate through the BlockManager to DataFrame/Series.

### Key Block Methods

#### apply: Generic Function Application
The `apply` method applies a function to the block's values and returns a list of result blocks. It uses `maybe_coerce_values` to ensure the result is wrapped in an appropriate array type [pandas/core/internals/blocks.py:2274-2322]().

#### setitem: Setting Values
`Block.setitem` handles value assignment. It checks if the block can hold the element without upcasting via `can_hold_element` [pandas/core/internals/blocks.py:42-46](). If the block is referenced by other objects, it performs a copy before modification if Copy-on-Write is enabled [pandas/core/internals/blocks.py:655-670]().

#### replace: Value Replacement
The `replace` method handles scalar and regex replacement. If the replacement value requires a different dtype, the block may be coerced or split [pandas/core/internals/blocks.py:675-740]().

Sources: [pandas/core/internals/blocks.py:655-740](), [pandas/core/array_algos/replace.py:85-90]()

---

## Block Consolidation

Consolidation combines blocks with compatible dtypes into larger blocks to reduce fragmentation and improve performance.

### Consolidation Rules

| Condition | Can Consolidate? | Reason |
|-----------|-----------------|--------|
| **Same NumPy dtype** | ✓ Yes | Can be stacked into a single 2D ndarray [pandas/core/internals/blocks.py:175-177](). |
| **ExtensionDtype** | ✗ No | ExtensionArrays are typically 1D and cannot be easily stacked [pandas/core/internals/blocks.py:175-177](). |
| **DatetimeTZDtype** | ✗ No | Not consolidated for implementation simplicity [pandas/core/internals/blocks.py:175-177](). |

Sources: [pandas/core/internals/blocks.py:173-183]()

---

## Integration with Copy-on-Write

Blocks integrate with pandas' Copy-on-Write (CoW) mechanism via `BlockValuesRefs`. This class tracks references to the underlying array [pandas/core/internals/blocks.py:24-25]().

### Lazy Copy Mechanism

When a shallow copy of a DataFrame is made, the `BlockManager` and its `Block` objects are copied, but the underlying arrays are shared. The `refs` attribute in the new blocks points to the same `BlockValuesRefs` object as the original blocks [pandas/core/internals/blocks.py:244-261]().

```mermaid
graph TB
    subgraph "Shallow Copy Operation"
        ORIG["Original Block<br/>refs.has_reference() = False"]
        COPY_OP["df2 = df1.copy(deep=False)"]
        
        ORIG --> COPY_OP
        
        COPY_OP --> ORIG_AFTER["Original Block<br/>refs.has_reference() = True"]
        COPY_OP --> COPY_BLOCK["Copy Block<br/>Same values array<br/>refs.has_reference() = True"]
    end
```

Sources: [pandas/core/internals/blocks.py:655-670](), [pandas/tests/copy_view/test_methods.py:45-67]()

---

## Internal Storage API

The `pandas.core.internals` namespace provides utility functions for block and manager creation.

### Creation Functions

| Function | Purpose |
|----------|---------|
| `new_block` | Canonical way to create a new block instance [pandas/core/internals/blocks.py:2185-2206](). |
| `new_block_2d` | Specialized for 2D data in BlockManagers [pandas/core/internals/blocks.py:2209-2214](). |
| `make_block` | High-level constructor used by internal APIs [pandas/core/internals/blocks.py:2250-2271](). |
| `concatenate_managers` | Merges multiple BlockManagers along an axis [pandas/core/internals/concat.py:61-155](). |

Sources: [pandas/core/internals/blocks.py:2185-2271](), [pandas/core/internals/concat.py:61-155]()

### Concatenation Logic

The `concatenate_managers` function handles the complex logic of aligning blocks from multiple managers. It attempts a "fastpath" if all managers are homogeneous and have the same dtype [pandas/core/internals/concat.py:91-105]().

```mermaid
sequenceDiagram
    participant CONCAT as concatenate_managers
    participant PLAN as _get_combined_plan
    participant BM as BlockManager
    
    CONCAT->>PLAN: Determine block layout
    PLAN-->>CONCAT: List of (placement, join_units)
    loop For each join_unit
        CONCAT->>CONCAT: Concatenate arrays
        CONCAT->>BM: Create new Blocks
    end
    CONCAT-->>BM: Return new BlockManager
```

Sources: [pandas/core/internals/concat.py:61-155](), [pandas/core/reshape/concat.py:158-170]()

---

# Page: Copy-on-Write Semantics

# Copy-on-Write Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/development/copy_on_write.rst](doc/source/development/copy_on_write.rst)
- [doc/source/reference/arrays.rst](doc/source/reference/arrays.rst)
- [doc/source/user_guide/index.rst](doc/source/user_guide/index.rst)
- [doc/source/user_guide/migration.rst](doc/source/user_guide/migration.rst)
- [doc/source/user_guide/pyarrow.rst](doc/source/user_guide/pyarrow.rst)
- [doc/source/user_guide/text.rst](doc/source/user_guide/text.rst)
- [doc/source/user_guide/user_defined_functions.rst](doc/source/user_guide/user_defined_functions.rst)
- [doc/source/whatsnew/v2.3.0.rst](doc/source/whatsnew/v2.3.0.rst)
- [doc/source/whatsnew/v2.3.1.rst](doc/source/whatsnew/v2.3.1.rst)
- [pandas/core/dtypes/api.py](pandas/core/dtypes/api.py)
- [pandas/core/indexers/__init__.py](pandas/core/indexers/__init__.py)
- [pandas/core/indexers/utils.py](pandas/core/indexers/utils.py)
- [pandas/core/internals/blocks.py](pandas/core/internals/blocks.py)
- [pandas/core/internals/managers.py](pandas/core/internals/managers.py)
- [pandas/tests/api/test_types.py](pandas/tests/api/test_types.py)
- [pandas/tests/arrays/categorical/test_replace.py](pandas/tests/arrays/categorical/test_replace.py)
- [pandas/tests/copy_view/__init__.py](pandas/tests/copy_view/__init__.py)
- [pandas/tests/copy_view/test_chained_assignment_deprecation.py](pandas/tests/copy_view/test_chained_assignment_deprecation.py)
- [pandas/tests/copy_view/test_clip.py](pandas/tests/copy_view/test_clip.py)
- [pandas/tests/copy_view/test_constructors.py](pandas/tests/copy_view/test_constructors.py)
- [pandas/tests/copy_view/test_functions.py](pandas/tests/copy_view/test_functions.py)
- [pandas/tests/copy_view/test_indexing.py](pandas/tests/copy_view/test_indexing.py)
- [pandas/tests/copy_view/test_methods.py](pandas/tests/copy_view/test_methods.py)
- [pandas/tests/copy_view/test_replace.py](pandas/tests/copy_view/test_replace.py)
- [pandas/tests/copy_view/test_util.py](pandas/tests/copy_view/test_util.py)
- [pandas/tests/copy_view/util.py](pandas/tests/copy_view/util.py)
- [pandas/tests/frame/methods/test_explode.py](pandas/tests/frame/methods/test_explode.py)
- [pandas/tests/indexes/datetimes/test_indexing.py](pandas/tests/indexes/datetimes/test_indexing.py)
- [pandas/tests/indexes/timedeltas/test_indexing.py](pandas/tests/indexes/timedeltas/test_indexing.py)
- [pandas/tests/indexing/test_indexers.py](pandas/tests/indexing/test_indexers.py)
- [pandas/tests/internals/test_internals.py](pandas/tests/internals/test_internals.py)
- [pandas/tests/io/data/legacy_pickle/2.0.3/2.0.3_AMD64_windows_3.11.12.pickle](pandas/tests/io/data/legacy_pickle/2.0.3/2.0.3_AMD64_windows_3.11.12.pickle)
- [pandas/tests/io/data/legacy_pickle/2.1.4/2.1.4_AMD64_windows_3.11.12.pickle](pandas/tests/io/data/legacy_pickle/2.1.4/2.1.4_AMD64_windows_3.11.12.pickle)
- [pandas/tests/io/data/legacy_pickle/2.2.3/2.2.3_AMD64_windows_3.11.12.pickle](pandas/tests/io/data/legacy_pickle/2.2.3/2.2.3_AMD64_windows_3.11.12.pickle)
- [pandas/tests/series/indexing/test_getitem.py](pandas/tests/series/indexing/test_getitem.py)
- [pandas/tests/series/indexing/test_indexing.py](pandas/tests/series/indexing/test_indexing.py)
- [pandas/tests/series/methods/test_explode.py](pandas/tests/series/methods/test_explode.py)
- [web/pandas/pdeps/0014-string-dtype.md](web/pandas/pdeps/0014-string-dtype.md)

</details>



## Purpose and Scope

This document describes the Copy-on-Write (CoW) mechanism introduced in pandas 3.0. CoW provides a consistent memory management strategy where any DataFrame or Series derived from another always **behaves as if** it were a copy, while internally using views and lazy copying to optimize performance. This ensures predictable behavior and eliminates the confusing copy/view distinction that existed in earlier versions.

For information about internal data storage structures that CoW operates on, see [Internal Storage: BlockManager and Blocks](2.3). For general DataFrame and Series construction, see [DataFrame and Series](2.1).

**Sources**: [doc/source/whatsnew/v2.3.0.rst:68-90](), [pandas/core/internals/blocks.py:138-152]()

---

## Core Principles

Copy-on-Write introduces two fundamental behavioral guarantees:

1. **Any indexing operation or method returning a new DataFrame/Series always behaves as if it were a copy** from the user's perspective [doc/source/whatsnew/v2.3.0.rst:77-80]().
2. **Modifying an object only affects that specific object**, never its parent or any derived objects [doc/source/whatsnew/v2.3.0.rst:81-82]().

These principles eliminate the previous unpredictable copy/view behavior and remove the `SettingWithCopyWarning` [doc/source/whatsnew/v2.3.0.rst:86-87](). As a consequence, **chained assignment no longer works** because each indexing step creates what behaves as an independent copy [doc/source/whatsnew/v2.3.0.rst:84-86]().

**Sources**: [doc/source/whatsnew/v2.3.0.rst:71-110]()

---

## Architecture Overview

The CoW system sits between the user-facing API (`DataFrame`/`Series`) and the internal storage (`BlockManager`/`Block`). It intercepts data access and modification operations to manage references and trigger copies only when necessary.

### Code Entity Relationship Diagram

The following diagram associates high-level concepts with specific classes and attributes in the pandas codebase.

```mermaid
graph TB
    subgraph "User API Layer"
        DF["DataFrame (pandas.core.frame)"]
        SR["Series (pandas.core.series)"]
    end
    
    subgraph "Copy-on-Write Logic"
        REFS["BlockValuesRefs (pandas._libs.internals)"]
        HAS_REF["has_reference() check"]
        TRIGGER["_copy_on_write() / lazy copy"]
    end
    
    subgraph "Internal Storage Layer"
        BM["BaseBlockManager (pandas.core.internals.managers)"]
        BLK["Block (pandas.core.internals.blocks)"]
        VALS["values (numpy.ndarray / ExtensionArray)"]
    end
    
    DF -- "holds" --> BM
    SR -- "holds" --> BM
    BM -- "manages" --> BLK
    BLK -- "has attribute" --> REFS
    BLK -- "wraps" --> VALS
    
    BLK -- "calls" --> HAS_REF
    HAS_REF -- "accesses" --> REFS
    TRIGGER -- "duplicates" --> VALS
    
    style REFS stroke-width:4px
    style BLK stroke-width:2px
```

**Sources**: [pandas/core/internals/blocks.py:138-152](), [pandas/core/internals/managers.py:143-200](), [pandas/_libs/internals.pyi]() (implied by imports in blocks.py:22-25)

---

## Reference Tracking System

### BlockValuesRefs

The `BlockValuesRefs` class is the core reference tracking mechanism. Each `Block` maintains a `refs` attribute that tracks whether the underlying data is shared with other objects [pandas/core/internals/blocks.py:148]().

```mermaid
graph LR
    subgraph "Block Instance A"
        BA_REFS["refs: BlockValuesRefs"]
        BA_VALS["values: ndarray"]
    end
    
    subgraph "Block Instance B (Shallow Copy)"
        BB_REFS["refs: BlockValuesRefs (Shared)"]
        BB_VALS["values: ndarray (View)"]
    end
    
    BA_REFS --- BB_REFS
    BB_VALS -- "np.shares_memory" --> BA_VALS
```

When a shallow copy is made (e.g., via `df.copy(deep=False)`), the new blocks share the same `BlockValuesRefs` instance as the original blocks [pandas/tests/copy_view/test_methods.py:55-58]().

**Sources**: [pandas/core/internals/blocks.py:138-152](), [pandas/tests/copy_view/test_methods.py:45-67]()

---

## Data Flow During Operations

### Modification and Copy Triggering

When a modification is attempted on a `Block`, the system checks `self.refs.has_reference()`. If true, the block must perform a "lazy copy" before applying the change.

| Operation | Logic Site | CoW Impact |
| :--- | :--- | :--- |
| `setitem` | `Block.setitem` | Triggers copy if references exist [pandas/core/internals/blocks.py:1469-1531]() |
| `replace` | `Block.replace` | Splits blocks to avoid copying unchanged columns [pandas/tests/copy_view/test_replace.py:12-26]() |
| `inplace` methods | `NDFrame` methods | Now trigger copies internally if data is shared [pandas/tests/copy_view/test_replace.py:154-162]() |

**Sources**: [pandas/core/internals/blocks.py:1469-1531](), [pandas/tests/copy_view/test_replace.py:27-46]()

### Construction and Reference Propagation

When creating new objects from existing ones, pandas now defaults to shallow copies with reference tracking.

```python
# pandas/tests/copy_view/test_constructors.py:26-38
ser = Series([1, 2, 3])
# New Series is a shallow copy/view by default
result = Series(ser) 
assert np.shares_memory(get_array(ser), get_array(result))
assert result._mgr.blocks[0].refs.has_reference()
```

If the original is mutated, the reference tracking ensures the derived object remains unchanged by triggering a copy [pandas/tests/copy_view/test_constructors.py:48-50]().

**Sources**: [pandas/tests/copy_view/test_constructors.py:25-61]()

---

## Behavioral Changes from Pre-3.0

### Chained Assignment Fails

Chained assignment (e.g., `df["a"][0] = 100`) no longer works because `df["a"]` returns a Series that behaves as an independent copy. Modifying it does not propagate back to `df` [doc/source/whatsnew/v2.3.0.rst:84-87]().

### Method Copy Keyword Deprecation

Many methods previously had a `copy` keyword to control behavior. In pandas 3.0, these are often deprecated or ignored because CoW manages the "copy vs view" decision automatically based on whether the object is mutated [pandas/tests/copy_view/test_methods.py:69-109]().

| Method | CoW Behavior |
| :--- | :--- |
| `rename` | Returns view, shares memory until mutation [pandas/tests/copy_view/test_methods.py:74]() |
| `reindex` | Returns view if index matches, otherwise copy [pandas/tests/copy_view/test_methods.py:75]() |
| `astype` | Returns view if types match, otherwise copy [pandas/tests/copy_view/test_methods.py:81]() |

**Sources**: [pandas/tests/copy_view/test_methods.py:69-125](), [doc/source/whatsnew/v2.3.0.rst:122-124]()

---

## Performance and Memory Impact

### Optimization via Lazy Copying

CoW significantly improves performance for "read-only" pipelines. Operations like slicing, subsetting, and reindexing (when indices align) are now O(1) metadata operations rather than O(N) data copies.

```mermaid
sequenceDiagram
    participant DF as DataFrame
    participant BM as BlockManager
    participant BLK as Block
    participant REFS as BlockValuesRefs

    Note over DF: df2 = df[1:3]
    DF->>BM: get_slice()
    BM->>BLK: slice(BlockPlacement)
    BLK->>REFS: add_reference()
    BLK-->>BM: New Block (shared values)
    BM-->>DF: New DataFrame (df2)
    Note over DF, REFS: df and df2 share memory
```

**Sources**: [pandas/core/internals/managers.py:143-200](), [pandas/tests/copy_view/test_indexing.py:95-117]()

### Block Splitting

In `BlockManager`, CoW allows for "block splitting." If a single block contains multiple columns and only one column is modified, pandas can split that block, copying only the modified column and keeping the others as views [pandas/tests/copy_view/test_replace.py:85-100]().

**Sources**: [pandas/core/internals/managers.py:143-200](), [pandas/tests/copy_view/test_replace.py:12-26]()

---

## Summary of Key Implementation Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `Block` | `pandas/core/internals/blocks.py` | Base class managing data and `refs` [pandas/core/internals/blocks.py:138]() |
| `BlockValuesRefs` | `pandas/_libs/internals.pyx` | Cython class for atomic reference counting |
| `BaseBlockManager` | `pandas/core/internals/managers.py` | Orchestrates CoW across multiple blocks [pandas/core/internals/managers.py:143]() |
| `new_block` | `pandas/core/internals/blocks.py` | Factory function that initializes `refs` [pandas/core/internals/blocks.py:2237]() |

**Sources**: [pandas/core/internals/blocks.py:1-264](), [pandas/core/internals/managers.py:1-200]()

---

# Page: Data Types System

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

# Page: Type Inference and Casting

# Type Inference and Casting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/lib.pyi](pandas/_libs/lib.pyi)
- [pandas/_libs/lib.pyx](pandas/_libs/lib.pyx)
- [pandas/_libs/missing.pxd](pandas/_libs/missing.pxd)
- [pandas/_libs/missing.pyi](pandas/_libs/missing.pyi)
- [pandas/_libs/missing.pyx](pandas/_libs/missing.pyx)
- [pandas/core/construction.py](pandas/core/construction.py)
- [pandas/core/dtypes/astype.py](pandas/core/dtypes/astype.py)
- [pandas/core/dtypes/cast.py](pandas/core/dtypes/cast.py)
- [pandas/core/dtypes/common.py](pandas/core/dtypes/common.py)
- [pandas/core/dtypes/dtypes.py](pandas/core/dtypes/dtypes.py)
- [pandas/core/dtypes/missing.py](pandas/core/dtypes/missing.py)
- [pandas/core/internals/construction.py](pandas/core/internals/construction.py)
- [pandas/tests/arrays/boolean/test_comparison.py](pandas/tests/arrays/boolean/test_comparison.py)
- [pandas/tests/arrays/boolean/test_reduction.py](pandas/tests/arrays/boolean/test_reduction.py)
- [pandas/tests/arrays/floating/conftest.py](pandas/tests/arrays/floating/conftest.py)
- [pandas/tests/arrays/integer/conftest.py](pandas/tests/arrays/integer/conftest.py)
- [pandas/tests/arrays/test_array.py](pandas/tests/arrays/test_array.py)
- [pandas/tests/dtypes/test_common.py](pandas/tests/dtypes/test_common.py)
- [pandas/tests/dtypes/test_dtypes.py](pandas/tests/dtypes/test_dtypes.py)
- [pandas/tests/dtypes/test_inference.py](pandas/tests/dtypes/test_inference.py)
- [pandas/tests/dtypes/test_missing.py](pandas/tests/dtypes/test_missing.py)
- [pandas/tests/frame/constructors/test_from_records.py](pandas/tests/frame/constructors/test_from_records.py)
- [pandas/tests/frame/methods/test_astype.py](pandas/tests/frame/methods/test_astype.py)
- [pandas/tests/frame/methods/test_compare.py](pandas/tests/frame/methods/test_compare.py)
- [pandas/tests/frame/test_constructors.py](pandas/tests/frame/test_constructors.py)
- [pandas/tests/scalar/test_na_scalar.py](pandas/tests/scalar/test_na_scalar.py)
- [pandas/tests/series/methods/test_astype.py](pandas/tests/series/methods/test_astype.py)
- [pandas/tests/series/methods/test_equals.py](pandas/tests/series/methods/test_equals.py)
- [pandas/tests/series/test_constructors.py](pandas/tests/series/test_constructors.py)

</details>



## Purpose and Scope

This document covers the type inference and casting system in pandas, which is responsible for:

1.  **Inferring data types** from Python objects, lists, arrays, and scalars.
2.  **Converting and casting** data between different dtype representations (e.g., from object strings to datetime64).
3.  **Promoting types** to find compatible dtypes when mixing different types (e.g., integer and float).
4.  **Handling missing values** and ensuring dtypes can represent NA/NaN values (e.g., promoting `int64` to `float64` to hold `np.nan`).

This system is a foundational layer used throughout pandas whenever data needs to be converted to a specific dtype or when the appropriate dtype must be determined automatically during construction.

**Sources:** [pandas/core/dtypes/cast.py:1-4]()

---

## Architecture Overview

The type inference and casting system consists of specialized routines in `dtypes/cast.py`, high-level construction logic in `construction.py`, and performance-critical Cython routines in `lib.pyx`.

### Data Flow: Natural Language to Code Entity Space

The following diagram maps the logical steps of type handling to the specific code entities responsible for them:

```mermaid
graph TB
    subgraph "Construction Entry"
        USER["Raw Input Data"]
        DF_INIT["DataFrame.__init__"]
        SERIES_INIT["Series.__init__"]
    end
    
    subgraph "Sanitization & Inference"
        SANITIZE["sanitize_array()"]
        INFER_FROM["infer_dtype_from()"]
        LIB_INFER["lib.infer_dtype()"]
    end
    
    subgraph "Casting & Conversion"
        MAYBE_CONV["maybe_convert_platform()"]
        LIB_CONV_OBJ["lib.maybe_convert_objects()"]
        MAYBE_CAST_DT["maybe_cast_to_datetime()"]
    end
    
    subgraph "Promotion & Storage"
        PROMOTE["maybe_promote()"]
        ENSURE_NA["ensure_dtype_can_hold_na()"]
        MGR["BlockManager"]
    end

    USER --> DF_INIT
    USER --> SERIES_INIT
    DF_INIT --> SANITIZE
    SERIES_INIT --> SANITIZE
    
    SANITIZE --> INFER_FROM
    INFER_FROM --> LIB_INFER
    
    SANITIZE --> MAYBE_CONV
    MAYBE_CONV --> LIB_CONV_OBJ
    
    SANITIZE --> MAYBE_CAST_DT
    
    MAYBE_CONV --> PROMOTE
    PROMOTE --> ENSURE_NA
    ENSURE_NA --> MGR
```

**Sources:** [pandas/core/dtypes/cast.py:1-115](), [pandas/core/construction.py:1-100](), [pandas/core/internals/construction.py:1-100]()

---

## Type Inference System

### Core Inference Dispatch

The main entry point for determining a dtype from unknown data is `infer_dtype_from()`. It branches based on whether the input is a scalar or a collection.

| Input Type | Logic Path | Result |
| :--- | :--- | :--- |
| **Scalar** | `infer_dtype_from_scalar()` | Returns `(dtype, value)` tuple. [pandas/core/dtypes/cast.py:678-764]() |
| **Array-like** | `infer_dtype_from_array()` | Dispatches to `lib.infer_dtype()` for object arrays. [pandas/core/dtypes/cast.py:782-823]() |

### lib.infer_dtype() (Cython)

For performance, pandas uses a Cython routine `lib.infer_dtype` to traverse object arrays and determine the most specific common type. It returns a string identifier used for further dispatch.

| String Return | Meaning |
| :--- | :--- |
| `"string"` | All elements are strings. |
| `"integer"` | All elements are integers. |
| `"floating"` | All elements are floats. |
| `"boolean"` | All elements are booleans. |
| `"datetime64"` | Elements are `np.datetime64` or `Timestamp`. |
| `"mixed"` | No single type dominates. |

**Sources:** [pandas/_libs/lib.pyx:157-243](), [pandas/_libs/lib.pyi:42]()

---

## Type Promotion and NA Handling

### maybe_promote()

When a value (like an NA scalar) is inserted into an array, pandas must determine if the array's dtype needs to change. `maybe_promote` handles this logic, often used in `fillna` or `setitem` operations.

```mermaid
graph TD
    START["maybe_promote(dtype, fill_value)"]
    CHECK_NA{"is_valid_na_for_dtype<br/>(fill_value, dtype)?"}
    
    ENSURE_NA["ensure_dtype_can_hold_na(dtype)"]
    INFER_SCALAR["infer_dtype_from_scalar(fill_value)"]
    
    START --> CHECK_NA
    CHECK_NA -->|"Yes"| ENSURE_NA
    CHECK_NA -->|"No"| INFER_SCALAR
    
    ENSURE_NA -->|"int64 + NaN"| FLOAT64["float64"]
    ENSURE_NA -->|"bool + None"| OBJ["object"]
    INFER_SCALAR -->|"int64 + 'str'"| OBJ
```

**Sources:** [pandas/core/dtypes/cast.py:451-506](), [pandas/core/dtypes/cast.py:633-638]()

### ensure_dtype_can_hold_na()

This function returns a dtype that is "NA-safe" for a given input dtype.
- **Integers:** Promoted to `float64` (since NumPy integers cannot represent `np.nan`). [pandas/core/dtypes/cast.py:438]()
- **Booleans:** Promoted to `object`. [pandas/core/dtypes/cast.py:436]()
- **Extension Dtypes:** Usually handle their own NA (e.g., `Int64` has a mask). [pandas/core/dtypes/cast.py:428-431]()

---

## The Casting Pipeline

### maybe_convert_platform()

This is the primary routine for converting Python sequences (lists, tuples) into typed NumPy arrays or ExtensionArrays. It calls `lib.maybe_convert_objects` to perform the heavy lifting.

```mermaid
graph LR
    subgraph "lib.maybe_convert_objects"
        IN["Object Array"]
        TRY_NUM["Try Numeric?"]
        TRY_DT["Try Datetime?"]
        OUT["Typed Array"]
    end
    
    MAYBE_CONV["maybe_convert_platform"]
    MAYBE_CONV --> IN
    TRY_NUM --> OUT
    TRY_DT --> OUT
```

**Sources:** [pandas/core/dtypes/cast.py:126-143](), [pandas/_libs/lib.pyi:88-120]()

### maybe_cast_to_datetime()

Specifically handles the conversion of data to `datetime64[ns]` or `timedelta64[ns]`. It ensures that resolutions finer than nanoseconds are handled or truncated appropriately and enforces nanosecond-only storage for standard NumPy-backed datetime columns.

**Sources:** [pandas/core/dtypes/cast.py:1076-1156]()

### maybe_downcast_to_dtype()

Used to optimize storage after operations. It attempts to cast data to a "smaller" dtype if no information is lost (e.g., `float64` to `int64` if all values are integers).

**Sources:** [pandas/core/dtypes/cast.py:242-273]()

---

## Construction Pipeline

When `DataFrame(data)` is called, the data flow goes through `pandas/core/internals/construction.py`.

1.  **`ndarray_to_mgr()`**: Entry point for ndarray/list inputs. [pandas/core/internals/construction.py:193]()
2.  **`sanitize_array()`**: Ensures the array is 1D and applies inference/casting. [pandas/core/construction.py:400]()
3.  **`_homogenize()`**: Ensures all columns in a new DataFrame share a common index and are converted to proper arrays. [pandas/core/internals/construction.py:598]()

### Summary Table: Key Predicates

The following predicates in `dtypes/common.py` are used throughout the system to gate casting logic:

| Predicate | Purpose |
| :--- | :--- |
| `is_object_dtype()` | Checks if data is stored as generic Python objects. [pandas/core/dtypes/common.py:143]() |
| `is_integer_dtype()` | Checks for any integer representation (NumPy or EA). [pandas/core/dtypes/common.py:1188]() |
| `is_string_dtype()` | Checks if the dtype is a string or object-string. [pandas/core/dtypes/common.py:188]() |
| `is_bool_dtype()` | Checks for boolean representation. [pandas/core/dtypes/common.py:1255]() |

**Sources:** [pandas/core/dtypes/common.py:1-2000]()

---

# Page: Extension Arrays Framework

# Extension Arrays Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [doc/source/whatsnew/v3.0.2.rst](doc/source/whatsnew/v3.0.2.rst)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/array_algos/masked_reductions.py](pandas/core/array_algos/masked_reductions.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/col.py](pandas/core/col.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/extension/base/__init__.py](pandas/tests/extension/base/__init__.py)
- [pandas/tests/extension/base/accumulate.py](pandas/tests/extension/base/accumulate.py)
- [pandas/tests/extension/base/casting.py](pandas/tests/extension/base/casting.py)
- [pandas/tests/extension/base/constructors.py](pandas/tests/extension/base/constructors.py)
- [pandas/tests/extension/base/dim2.py](pandas/tests/extension/base/dim2.py)
- [pandas/tests/extension/base/dtype.py](pandas/tests/extension/base/dtype.py)
- [pandas/tests/extension/base/getitem.py](pandas/tests/extension/base/getitem.py)
- [pandas/tests/extension/base/methods.py](pandas/tests/extension/base/methods.py)
- [pandas/tests/extension/base/missing.py](pandas/tests/extension/base/missing.py)
- [pandas/tests/extension/base/ops.py](pandas/tests/extension/base/ops.py)
- [pandas/tests/extension/base/reduce.py](pandas/tests/extension/base/reduce.py)
- [pandas/tests/extension/base/reshaping.py](pandas/tests/extension/base/reshaping.py)
- [pandas/tests/extension/base/setitem.py](pandas/tests/extension/base/setitem.py)
- [pandas/tests/extension/decimal/test_decimal.py](pandas/tests/extension/decimal/test_decimal.py)
- [pandas/tests/extension/json/test_json.py](pandas/tests/extension/json/test_json.py)
- [pandas/tests/extension/test_categorical.py](pandas/tests/extension/test_categorical.py)
- [pandas/tests/extension/test_datetime.py](pandas/tests/extension/test_datetime.py)
- [pandas/tests/extension/test_interval.py](pandas/tests/extension/test_interval.py)
- [pandas/tests/extension/test_numpy.py](pandas/tests/extension/test_numpy.py)
- [pandas/tests/extension/test_period.py](pandas/tests/extension/test_period.py)
- [pandas/tests/extension/test_sparse.py](pandas/tests/extension/test_sparse.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/indexing/test_floats.py](pandas/tests/indexing/test_floats.py)
- [pandas/tests/series/indexing/test_get.py](pandas/tests/series/indexing/test_get.py)
- [pandas/tests/series/methods/test_case_when.py](pandas/tests/series/methods/test_case_when.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)
- [pandas/tests/test_col.py](pandas/tests/test_col.py)

</details>



This page documents the `ExtensionArray` and `ExtensionDtype` interfaces that enable custom 1-D array types to integrate with pandas. For information about specific array implementations like `Categorical` or `IntervalArray`, see [Specialized Array Implementations](#3.4). For PyArrow-backed arrays, see [PyArrow Integration and String Handling](#3.3).

---

## Purpose and Scope

The Extension Arrays Framework provides a standardized interface for adding custom data types to pandas. The framework consists of two key abstract base classes:

- **`ExtensionDtype`** - Defines the type metadata, scalar type, and array construction rules. [pandas/core/dtypes/base.py:46-82]()
- **`ExtensionArray`** - Implements the 1-D array data structure and operations. [pandas/core/arrays/base.py:114-263]()

By implementing these interfaces, third-party libraries and pandas itself can create rich data types that integrate seamlessly with `DataFrame`, `Series`, `Index`, and pandas operations like `groupby`, `merge`, and I/O functions.

**Sources:** [pandas/core/arrays/base.py:114-263](), [pandas/core/dtypes/base.py:46-82]()

---

## Architecture Overview

The framework follows a dual-class design where dtype and array classes are paired. The `ExtensionDtype` acts as the factory for the `ExtensionArray`.

### System Entity Map

The following diagram maps high-level concepts to the specific code entities in the pandas codebase.

```mermaid
graph TB
    subgraph "Type System Interface"
        ED["ExtensionDtype<br/>(pandas/core/dtypes/base.py)"]
        EA["ExtensionArray<br/>(pandas/core/arrays/base.py)"]
    end
    
    subgraph "Concrete Implementations"
        CD["CategoricalDtype<br/>(pandas/core/dtypes/dtypes.py)"]
        CAT["Categorical<br/>(pandas/core/arrays/categorical.py)"]
        
        AD["ArrowDtype<br/>(pandas/core/dtypes/dtypes.py)"]
        AEA["ArrowExtensionArray<br/>(pandas/core/arrays/arrow/array.py)"]
        
        BMD["BaseMaskedDtype<br/>(pandas/core/dtypes/dtypes.py)"]
        BMA["BaseMaskedArray<br/>(pandas/core/arrays/masked.py)"]
        
        SD["SparseDtype<br/>(pandas/core/dtypes/dtypes.py)"]
        SA["SparseArray<br/>(pandas/core/arrays/sparse/array.py)"]
    end
    
    subgraph "Pandas Integration Points"
        DF["DataFrame<br/>(pandas/core/frame.py)"]
        SER["Series<br/>(pandas/core/series.py)"]
        ALGO["algorithms.py<br/>(factorize, unique, isin)"]
    end
    
    ED -->|"construct_array_type()"| EA
    EA -->|"dtype property"| ED
    
    CD -.implements.-> ED
    CAT -.implements.-> EA
    CD -->|paired with| CAT
    
    AD -.implements.-> ED
    AEA -.implements.-> EA
    AD -->|paired with| AEA
    
    BMD -.implements.-> ED
    BMA -.implements.-> EA
    BMD -->|paired with| BMA
    
    SD -.implements.-> ED
    SA -.implements.-> EA
    SD -->|paired with| SA
    
    DF --> EA
    SER --> EA
    ALGO --> EA
```

**Sources:** [pandas/core/arrays/base.py:114-263](), [pandas/core/dtypes/base.py:45-232](), [pandas/core/arrays/categorical.py:250-364](), [pandas/core/arrays/masked.py:127-132](), [pandas/core/arrays/sparse/array.py:138-142]()

---

## ExtensionDtype Interface

### Required Methods

The `ExtensionDtype` class defines abstract methods that subclasses must implement to be recognized by pandas:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `type` | Python type | The scalar type for a single element (e.g., `int`, `str`). [pandas/core/dtypes/base.py:155-162]() |
| `name` | str | A string identifying the dtype (e.g., `"category"`, `"Int64"`). [pandas/core/dtypes/base.py:171-180]() |
| `construct_array_type` | type | Returns the `ExtensionArray` class to pair with this dtype. [pandas/core/dtypes/base.py:196-213]() |

**Sources:** [pandas/core/dtypes/base.py:83-232]()

### Common Dtype Properties

`ExtensionDtype` provides several optional class attributes that affect behavior:

- `na_value`: The scalar missing value (default is `np.nan`). [pandas/core/dtypes/base.py:124-135]()
- `_is_numeric`: Whether the dtype is numeric (affects aggregation defaults). [pandas/core/dtypes/base.py:112-114]()
- `_is_boolean`: Whether the dtype is boolean. [pandas/core/dtypes/base.py:116-118]()

**Sources:** [pandas/core/dtypes/base.py:78-135]()

---

## ExtensionArray Interface

### Required Abstract Methods

Every `ExtensionArray` subclass must implement these methods to participate in pandas' array protocol:

```mermaid
graph TD
    EA["ExtensionArray (pandas/core/arrays/base.py)"]
    
    CONSTRUCT["Construction Methods"]
    FS["_from_sequence(scalars, dtype, copy)"]
    FF["_from_factorized(values, original)"]
    
    ACCESS["Data Access"]
    GI["__getitem__(item)"]
    LEN["__len__()"]
    EQ["__eq__(other)"]
    
    PROPS["Properties"]
    DT["dtype"]
    NB["nbytes"]
    
    OPS["Core Operations"]
    ISN["isna()"]
    TK["take(indices, allow_fill, fill_value)"]
    CP["copy()"]
    CC["_concat_same_type(to_concat)"]
    INTERP["interpolate(...)"]
    
    EA --> CONSTRUCT
    EA --> ACCESS
    EA --> PROPS
    EA --> OPS
    
    CONSTRUCT --> FS
    CONSTRUCT --> FF
    
    ACCESS --> GI
    ACCESS --> LEN
    ACCESS --> EQ
    
    PROPS --> DT
    PROPS --> NB
    
    OPS --> ISN
    OPS --> TK
    OPS --> CP
    OPS --> CC
    OPS --> INTERP
```

**Sources:** [pandas/core/arrays/base.py:172-192](), [pandas/core/arrays/base.py:280-422]()

### Optional Performance Overrides

Subclasses should override these for performance, otherwise they fallback to expensive object-dtype conversions:
- `fillna`, `dropna`, `unique`. [pandas/core/arrays/base.py:205-208]()
- `factorize` / `_values_for_factorize`. [pandas/core/arrays/base.py:209]()
- `argsort`, `argmax`, `argmin` / `_values_for_argsort`. [pandas/core/arrays/base.py:210]()
- `_reduce` (for aggregations like `sum`, `mean`). [pandas/core/arrays/base.py:221]()

**Sources:** [pandas/core/arrays/base.py:196-221]()

---

## Common Implementation Patterns

### Pattern 1: NDArrayBackedExtensionArray

For arrays backed by a single NumPy ndarray, `NDArrayBackedExtensionArray` (a mixin) provides default implementations for methods like `take`, `view`, and `equals`.

```mermaid
graph TB
    NDBE["NDArrayBackedExtensionArray<br/>(pandas/core/arrays/_mixins.py)"]
    
    subgraph "Implementations"
        CAT["Categorical<br/>(codes)"]
        DTA["DatetimeArray<br/>(i8)"]
        TDA["TimedeltaArray<br/>(i8)"]
    end
    
    NDBE -->|"_ndarray: np.ndarray"| CAT
    NDBE --> DTA
    NDBE --> TDA
```

- **Categorical**: Backed by an integer codes array. [pandas/core/arrays/categorical.py:250-270]()
- **DatetimeArray**: Backed by `int64` nanosecond values. [pandas/core/arrays/_mixins.py:146-149]()

**Sources:** [pandas/core/arrays/_mixins.py:92-104](), [pandas/core/arrays/categorical.py:26-26]()

### Pattern 2: BaseMaskedArray

For nullable dtypes using a separate boolean mask to track `NA` values.

- **`_data`**: NumPy array holding the raw data. [pandas/core/arrays/masked.py:135]()
- **`_mask`**: Boolean NumPy array where `True` indicates a missing value. [pandas/core/arrays/masked.py:136]()

This pattern is used by `IntegerArray`, `FloatingArray`, and `BooleanArray`. It utilizes optimized routines in `pandas/core/array_algos/masked_reductions.py` for aggregations.

**Sources:** [pandas/core/arrays/masked.py:127-143](), [pandas/core/arrays/masked.py:76-77]()

### Pattern 3: SparseArray

`SparseArray` handles data where most values are a specific `fill_value`. It uses a `SparseIndex` (either `BlockIndex` or `IntIndex`) to track the locations of non-fill values. [pandas/core/arrays/sparse/array.py:25-30]()

**Sources:** [pandas/core/arrays/sparse/array.py:138-160]()

---

## Integration with Pandas Operations

### Factorization and Sorting

The framework allows custom arrays to define how they are factorized (converted to codes and uniques) and sorted.

```mermaid
graph LR
    ALGO["algorithms.factorize()"]
    EA["ExtensionArray"]
    VFF["_values_for_factorize()"]
    VFA["_values_for_argsort()"]
    
    ALGO -->|"calls"| VFF
    EA -->|"implements"| VFF
    EA -->|"implements"| VFA
    
    VFF -->|"returns (values, na_value)"| ALGO
    VFA -->|"returns ndarray for np.argsort"| ALGO
```

- `_values_for_factorize`: Returns a NumPy array and a scalar `na_value` to be used by the hashtable-based factorization. [pandas/core/arrays/base.py:848-853]()
- `_values_for_argsort`: Returns a NumPy array that defines the sort order. [pandas/core/arrays/base.py:1022-1025]()

**Sources:** [pandas/core/algorithms.py:61-73](), [pandas/core/arrays/base.py:815-853](), [pandas/core/arrays/base.py:1022-1025]()

### Algorithms Dispatch

Generic functions in `pandas.core.algorithms` (like `unique`, `isin`, `factorize`) detect `ExtensionArray` instances and dispatch to the corresponding EA methods.

- **`factorize_array`**: Dispatches to `ExtensionArray.factorize`. [pandas/core/algorithms.py:67-68]()
- **`isin`**: Handles `ExtensionArray` targets by dispatching to `ExtensionArray.isin`. [pandas/core/algorithms.py:433-465]()
- **`take_nd`**: Dispatches to `ExtensionArray.take`. [pandas/core/algorithms.py:74-74]()

**Sources:** [pandas/core/algorithms.py:67-74](), [pandas/core/algorithms.py:433-465]()

### Binary Operations

ExtensionArrays can implement binary operations (arithmetic, comparison) by inheriting from `OpsMixin` and implementing `__getitem__`, `__len__`, and `_reduce`. [pandas/core/arrays/masked.py:80-82]()

For comparison, `Categorical` implements `_cat_compare_op` to handle logic specific to ordered and unordered categories. [pandas/core/arrays/categorical.py:125-195]()

**Sources:** [pandas/core/arrays/masked.py:127-127](), [pandas/core/arrays/categorical.py:125-195]()

---

## Implementation Checklist

To implement a fully integrated `ExtensionArray`, the following checklist of methods should be addressed:

| Category | Method | File Reference |
|----------|--------|----------------|
| **Construction** | `_from_sequence` | [pandas/core/arrays/base.py:282]() |
| | `_from_factorized` | [pandas/core/arrays/base.py:855]() |
| **Data Access** | `__getitem__` | [pandas/core/arrays/base.py:438]() |
| | `take` | [pandas/core/arrays/base.py:910]() |
| **Metadata** | `dtype` | [pandas/core/arrays/base.py:265]() |
| | `nbytes` | [pandas/core/arrays/base.py:346]() |
| **Missing Data**| `isna` | [pandas/core/arrays/base.py:633]() |
| | `fillna` | [pandas/core/arrays/base.py:660]() |
| **Algorithms** | `unique` | [pandas/core/arrays/base.py:791]() |
| | `factorize` | [pandas/core/arrays/base.py:815]() |
| | `argsort` | [pandas/core/arrays/base.py:1027]() |
| **I/O** | `_from_sequence_of_strings` | [pandas/core/arrays/base.py:312]() |

**Sources:** [pandas/core/arrays/base.py:172-227]()

---

# Page: PyArrow Integration and String Handling

# PyArrow Integration and String Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/development/copy_on_write.rst](doc/source/development/copy_on_write.rst)
- [doc/source/reference/arrays.rst](doc/source/reference/arrays.rst)
- [doc/source/user_guide/index.rst](doc/source/user_guide/index.rst)
- [doc/source/user_guide/migration.rst](doc/source/user_guide/migration.rst)
- [doc/source/user_guide/pyarrow.rst](doc/source/user_guide/pyarrow.rst)
- [doc/source/user_guide/text.rst](doc/source/user_guide/text.rst)
- [doc/source/user_guide/user_defined_functions.rst](doc/source/user_guide/user_defined_functions.rst)
- [doc/source/whatsnew/v2.2.0.rst](doc/source/whatsnew/v2.2.0.rst)
- [doc/source/whatsnew/v2.3.2.rst](doc/source/whatsnew/v2.3.2.rst)
- [doc/source/whatsnew/v2.3.3.rst](doc/source/whatsnew/v2.3.3.rst)
- [pandas/core/arrays/_arrow_string_mixins.py](pandas/core/arrays/_arrow_string_mixins.py)
- [pandas/core/arrays/arrow/array.py](pandas/core/arrays/arrow/array.py)
- [pandas/core/arrays/string_.py](pandas/core/arrays/string_.py)
- [pandas/core/arrays/string_arrow.py](pandas/core/arrays/string_arrow.py)
- [pandas/core/dtypes/api.py](pandas/core/dtypes/api.py)
- [pandas/core/dtypes/base.py](pandas/core/dtypes/base.py)
- [pandas/core/strings/__init__.py](pandas/core/strings/__init__.py)
- [pandas/core/strings/accessor.py](pandas/core/strings/accessor.py)
- [pandas/core/strings/object_array.py](pandas/core/strings/object_array.py)
- [pandas/tests/api/test_types.py](pandas/tests/api/test_types.py)
- [pandas/tests/arrays/string_/test_string.py](pandas/tests/arrays/string_/test_string.py)
- [pandas/tests/arrays/string_/test_string_arrow.py](pandas/tests/arrays/string_/test_string_arrow.py)
- [pandas/tests/extension/test_arrow.py](pandas/tests/extension/test_arrow.py)
- [pandas/tests/extension/test_string.py](pandas/tests/extension/test_string.py)
- [pandas/tests/strings/__init__.py](pandas/tests/strings/__init__.py)
- [pandas/tests/strings/conftest.py](pandas/tests/strings/conftest.py)
- [pandas/tests/strings/test_api.py](pandas/tests/strings/test_api.py)
- [pandas/tests/strings/test_extract.py](pandas/tests/strings/test_extract.py)
- [pandas/tests/strings/test_find_replace.py](pandas/tests/strings/test_find_replace.py)
- [pandas/tests/strings/test_split_partition.py](pandas/tests/strings/test_split_partition.py)
- [pandas/tests/strings/test_string_array.py](pandas/tests/strings/test_string_array.py)
- [pandas/tests/strings/test_strings.py](pandas/tests/strings/test_strings.py)
- [web/pandas/pdeps/0014-string-dtype.md](web/pandas/pdeps/0014-string-dtype.md)

</details>



## Purpose and Scope

This document describes pandas' integration with Apache Arrow (PyArrow) for efficient data storage and processing, with a focus on string handling. PyArrow provides memory-efficient columnar storage and fast operations through compute kernels. The integration allows pandas to leverage PyArrow's capabilities while maintaining pandas' API.

For information about the broader Extension Array framework that enables PyArrow integration, see [Extension Arrays Framework](#3.2). For I/O operations that utilize PyArrow, see [Input and Output](#6).

## String Storage System

pandas provides multiple storage backends for string data through the `StringDtype` class, which offers both Python-based and PyArrow-based implementations.

### StringDtype Configuration

The `StringDtype` supports two storage parameters: `"python"` and `"pyarrow"`, controlled by `pd.options.mode.string_storage` [pandas/core/arrays/string_.py:203-210]().

**Key characteristics:**

| Storage | Implementation | Memory | Performance | NA Value Options |
|---------|---------------|---------|-------------|------------------|
| `"python"` | NumPy object array | Higher | Slower | `pd.NA` or `np.nan` |
| `"pyarrow"` | Arrow large_string | Lower | Faster | `pd.NA` or `np.nan` |

```mermaid
graph TB
    subgraph "StringDtype Configuration"
        SD["StringDtype(storage, na_value)"]
        
        PY_NA["storage='python'<br/>na_value=pd.NA"]
        PY_NAN["storage='python'<br/>na_value=np.nan"]
        PA_NA["storage='pyarrow'<br/>na_value=pd.NA"]
        PA_NAN["storage='pyarrow'<br/>na_value=np.nan"]
        
        SD --> PY_NA
        SD --> PY_NAN
        SD --> PA_NA
        SD --> PA_NAN
    end
    
    subgraph "Array Implementations"
        SA["StringArray"]
        ASA["ArrowStringArray"]
    end
    
    PY_NA --> SA
    PY_NAN --> SA
    PA_NA --> ASA
    PA_NAN --> ASA
    
    subgraph "Underlying Storage"
        NPO["NumPy ndarray[object]"]
        PAC["pa.ChunkedArray<br/>pa.large_string()"]
    end
    
    SA --> NPO
    ASA --> PAC
```

**Diagram: StringDtype storage options and their corresponding array implementations**

Sources: [pandas/core/arrays/string_.py:102-139](), [pandas/core/arrays/string_arrow.py:84-127]()

The `StringDtype` class determines which array implementation to use based on its `storage` attribute:

- [pandas/core/arrays/string_.py:271-290]() - `construct_array_type()` method returns `StringArray` or `ArrowStringArray`.
- [pandas/core/arrays/string_.py:197-231]() - Constructor validates storage and na_value parameters.

## ArrowExtensionArray Base Class

The `ArrowExtensionArray` serves as the foundation for all PyArrow-backed pandas arrays, wrapping PyArrow's `ChunkedArray` type [pandas/core/arrays/arrow/array.py:244-245]().

```mermaid
graph TB
    subgraph "Class Hierarchy"
        EA["ExtensionArray<br/>(ABC)"]
        AEA["ArrowExtensionArray"]
        ASA["ArrowStringArray"]
        
        EA --> AEA
        AEA --> ASA
    end
    
    subgraph "Core Components"
        PAA["_pa_array:<br/>pa.ChunkedArray"]
        ADT["_dtype:<br/>ArrowDtype"]
        
        AEA --> PAA
        AEA --> ADT
    end
    
    subgraph "PyArrow Types"
        PADT["pa.DataType"]
        PACA["pa.ChunkedArray"]
        PASC["pa.Scalar"]
        
        ADT -.wraps.-> PADT
        PAA -.wraps.-> PACA
    end
    
    subgraph "Key Methods"
        BOX["_box_pa()/_box_pa_array()/<br/>_box_pa_scalar()"]
        SEQ["_from_sequence()"]
        SEQS["_from_sequence_of_strings()"]
        
        AEA --> BOX
        AEA --> SEQ
        AEA --> SEQS
    end
```

**Diagram: ArrowExtensionArray class structure and relationships**

Sources: [pandas/core/arrays/arrow/array.py:244-318](), [pandas/core/arrays/arrow/array.py:500-680]()

### Key Responsibilities

**Data Construction:**
- [pandas/core/arrays/arrow/array.py:320-329]() - `_from_sequence()` constructs arrays from scalars.
- [pandas/core/arrays/arrow/array.py:332-415]() - `_from_sequence_of_strings()` handles string conversion to various PyArrow types.
- [pandas/core/arrays/arrow/array.py:561-680]() - `_box_pa_array()` converts Python/pandas objects to PyArrow arrays.

**Type Handling:**
- [pandas/core/arrays/arrow/array.py:228-241]() - `to_pyarrow_type()` converts pandas dtypes to PyArrow types.
- Supports all PyArrow types: integers, floats, strings, timestamps, durations, decimals, etc [pandas/tests/extension/test_arrow.py:94-148]().

**Operations:**
- [pandas/core/arrays/arrow/array.py:95-193]() - Arithmetic, comparison, and logical operators using PyArrow compute (`pc`) functions.
- [pandas/core/arrays/arrow/array.py:424-498]() - `_cast_pointwise_result()` handles dtype preservation in operations.

## ArrowStringArray Implementation

`ArrowStringArray` extends `ArrowExtensionArray` specifically for string data, using PyArrow's `large_string` type for efficiency [pandas/core/arrays/string_arrow.py:84-87]().

```mermaid
graph LR
    subgraph "ArrowStringArray Internals"
        ASA["ArrowStringArray"]
        DTYPE["_dtype: StringDtype"]
        PAA["_pa_array:<br/>pa.ChunkedArray<br/>type=pa.large_string()"]
        
        ASA --> DTYPE
        ASA --> PAA
    end
    
    subgraph "String Method Dispatch"
        MIXIN["ArrowStringArrayMixin"]
        OBJ["ObjectStringArrayMixin"]
        BASE["BaseStringArray"]
        
        ASA -.inherits.-> MIXIN
        ASA -.inherits.-> OBJ
        ASA -.inherits.-> BASE
    end
    
    subgraph "PyArrow Compute"
        PC["pyarrow.compute"]
        FUNCS["pc.utf8_upper()<br/>pc.utf8_lower()<br/>pc.match_substring()<br/>pc.string_is_ascii()<br/>etc."]
        
        MIXIN --> PC
        PC --> FUNCS
    end
```

**Diagram: ArrowStringArray structure and string method dispatch**

Sources: [pandas/core/arrays/string_arrow.py:84-159](), [pandas/core/arrays/_arrow_string_mixins.py:31-50]()

### Construction and Validation

The `ArrowStringArray` constructor enforces specific type requirements:

- [pandas/core/arrays/string_arrow.py:155-159]() - Validates input is `pa.large_string` type.
- [pandas/core/arrays/string_arrow.py:135-147]() - Accepts `string`, `large_string`, `string_view`, and dictionary-encoded variants, casting them to `large_string`.
- [pandas/core/arrays/string_arrow.py:168-182]() - `_box_pa_scalar()` and `_box_pa_array()` automatically cast to `large_string`.

### String Method Implementation

String methods are primarily implemented through PyArrow compute functions in `ArrowStringArrayMixin`:

**Pattern Matching:**
- [pandas/core/arrays/_arrow_string_mixins.py:51-107]() - `_has_unsupported_regex()` determines if regex features (like lookarounds) are supported by the RE2 backend used by PyArrow.
- [pandas/core/strings/accessor.py:150-208]() - `StringMethods` accessor dispatches calls to the underlying array.

**Text Operations:**
- [pandas/core/arrays/_arrow_string_mixins.py:109-117]() - `_str_len()`, `_str_lower()`, and `_str_upper()` use `pc.utf8_length`, `pc.utf8_lower`, and `pc.utf8_upper`.
- [pandas/core/arrays/_arrow_string_mixins.py:119-138]() - `_str_strip()`, `_str_lstrip()`, and `_str_rstrip()` map to PyArrow trim kernels.

**Fallback Behavior:**
- [pandas/core/arrays/string_arrow.py:79-82]() - Falls back to `ObjectStringArrayMixin` for operations that PyArrow doesn't yet support.
- [pandas/core/arrays/_arrow_string_mixins.py:151-158]() - Example of fallback to object dtype when `pc.utf8_center` is unavailable (PyArrow < 17.0).

## I/O Integration with dtype_backend

The `dtype_backend` parameter in I/O functions enables automatic conversion to PyArrow-backed types during data loading [doc/source/whatsnew/v2.2.0.rst:173-176]().

```mermaid
graph TB
    subgraph "I/O Functions with dtype_backend"
        READ_CSV["read_csv(dtype_backend)"]
        READ_SQL["read_sql(dtype_backend)"]
        READ_EXCEL["read_excel(dtype_backend)"]
        READ_JSON["read_json(dtype_backend)"]
        READ_PARQUET["read_parquet(dtype_backend)"]
        TO_NUMERIC["to_numeric(dtype_backend)"]
    end
    
    subgraph "dtype_backend Options"
        NP["'numpy_nullable'"]
        PA["'pyarrow'"]
        NONE["None (default)"]
    end
    
    READ_CSV --> NP
    READ_CSV --> PA
    READ_CSV --> NONE
    
    subgraph "Result Types"
        subgraph "pyarrow backend"
            PASTR["string[pyarrow]"]
            PAINT["int64[pyarrow]"]
            PAFLT["float64[pyarrow]"]
            PABOOL["bool[pyarrow]"]
            PATIME["timestamp[us][pyarrow]"]
        end
        
        subgraph "numpy_nullable backend"
            INTNA["Int64"]
            FLTNA["Float64"]
            BOOLNA["boolean"]
            STRNA["string"]
        end
        
        subgraph "default backend"
            NPT["numpy dtypes"]
        end
    end
    
    PA --> PASTR
    PA --> PAINT
    PA --> PAFLT
    PA --> PABOOL
    PA --> PATIME
    
    NP --> INTNA
    NP --> FLTNA
    NP --> BOOLNA
    NP --> STRNA
    
    NONE --> NPT
```

**Diagram: I/O functions with dtype_backend parameter and resulting types**

Sources: [doc/source/whatsnew/v2.2.0.rst:100-134](), [pandas/io/_util.py:92]()

### ADBC Support
Starting in pandas 2.2, `read_sql` and `to_sql` support Apache Arrow ADBC drivers, providing better type support and performance [doc/source/whatsnew/v2.2.0.rst:100-109]().

### Type Mapping
The Arrow type system offers a wider array of types compared to NumPy [doc/source/whatsnew/v2.2.0.rst:134-168]():

| Data Type | default | pyarrow | Postgres Equivalent |
|-----------|---------|---------|---------------------|
| Integer | `int64` | `int64` | BIGINT |
| Float | `float64` | `float64` | DOUBLE PRECISION |
| String | `object` | `string` | TEXT |
| Boolean | `bool` | `bool_` | BOOLEAN |
| Datetime | `datetime64[ns]` | `timestamp(us)` | TIMESTAMP |

## Future: PyArrow Strings as Default (pandas 3.0)

Starting in pandas 3.0, string columns will be inferred as PyArrow-backed `string` dtype by default instead of NumPy `object` dtype [doc/source/whatsnew/v2.2.0.rst:47-55]().

### Migration Path

**Current Behavior (pandas 2.x):**
```python
pd.Series(["a", "b"])
# dtype: object
```

**Future Behavior (pandas 3.0):**
```python
pd.Series(["a", "b"])
# dtype: string (backed by PyArrow)
```

**Preview Mode:**
Users can enable the future behavior now using the `infer_string` option [doc/source/whatsnew/v2.2.0.rst:89-94]():
```python
pd.options.future.infer_string = True
```

### Key Changes

1. **String Inference:**
   - Object dtype with strings → `string[pyarrow]` [doc/source/whatsnew/v2.2.0.rst:52-54]().
   - Applies to Series, DataFrame, Index construction, and column names [doc/source/whatsnew/v2.2.0.rst:86]().

2. **dtype="string" Behavior:**
   - Currently creates Python-backed `StringArray`.
   - Will create PyArrow-backed `ArrowStringArray` in pandas 3.0 [doc/source/whatsnew/v2.2.0.rst:82-85]().

3. **PyArrow Requirement:**
   - PyArrow will become a required dependency [doc/source/whatsnew/v2.2.0.rst:87]().

## Type Conversions and Interoperability

### Converting Between Storage Types

```mermaid
graph LR
    subgraph "Conversion Paths"
        OBJ["object dtype<br/>(NumPy)"]
        STR_PY["string[python]"]
        STR_PA["string[pyarrow]"]
        ARROW["ArrowDtype<br/>pa.string()"]
        
        OBJ -->|"astype('string')"| STR_PY
        OBJ -->|"astype('string[pyarrow]')"| STR_PA
        STR_PY -->|"astype('string[pyarrow]')"| STR_PA
        STR_PA -->|"astype('string[python]')"| STR_PY
        STR_PA -.equivalent.-> ARROW
    end
    
    subgraph "Arrow Ecosystem"
        PA_TABLE["pa.Table"]
        PA_ARRAY["pa.Array"]
        FEATHER["Feather/IPC files"]
        PARQUET["Parquet files"]
        
        STR_PA -->|"__arrow_array__()"| PA_ARRAY
        PA_TABLE -->|"to_pandas()"| STR_PA
        STR_PA --> FEATHER
        STR_PA --> PARQUET
    end
```

**Diagram: Type conversion paths between string storage types**

Sources: [pandas/core/arrays/string_arrow.py:202-230](), [pandas/core/arrays/string_.py:236-269]()

### __from_arrow__ Protocol

The `StringDtype` class implements the `__from_arrow__` protocol to handle zero-copy or efficient data exchange from Arrow tables [pandas/core/arrays/string_.py:431-470]().

- [pandas/core/arrays/string_.py:431-470]() - `__from_arrow__` handles conversion of `pa.Array` or `pa.ChunkedArray` to `StringArray` or `ArrowStringArray`.
- [pandas/core/arrays/string_arrow.py:161-166]() - `_from_pyarrow_array()` preserves the specific `StringDtype` (including its `na_value`) during operations.

## Testing and Validation

The test suite ensures compatibility across both storage backends:

- [pandas/tests/extension/test_string.py:103-111]() - `TestStringArray` inherits from `base.ExtensionTests` to ensure compliance with the EA interface.
- [pandas/tests/arrays/string_/test_string.py:39-58]() - Tests for `StringDtype` equality across different storage backends and NA values.
- [pandas/tests/arrays/string_/test_string_arrow.py:43-62]() - Verifies that `ArrowStringArray` rejects non-string PyArrow types.
- [pandas/tests/extension/test_arrow.py:87-149]() - General compliance tests for `ArrowDtype` across all supported PyArrow types.

Sources: [pandas/tests/extension/test_string.py:103-111](), [pandas/tests/arrays/string_/test_string.py:39-58](), [pandas/core/arrays/string_arrow.py:66-73]()

---

# Page: Specialized Array Implementations

# Specialized Array Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/boolean.py](pandas/core/arrays/boolean.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/floating.py](pandas/core/arrays/floating.py)
- [pandas/core/arrays/integer.py](pandas/core/arrays/integer.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/numeric.py](pandas/core/arrays/numeric.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/indexes/accessors.py](pandas/core/indexes/accessors.py)
- [pandas/tests/arrays/boolean/test_arithmetic.py](pandas/tests/arrays/boolean/test_arithmetic.py)
- [pandas/tests/arrays/categorical/test_analytics.py](pandas/tests/arrays/categorical/test_analytics.py)
- [pandas/tests/arrays/categorical/test_api.py](pandas/tests/arrays/categorical/test_api.py)
- [pandas/tests/arrays/categorical/test_astype.py](pandas/tests/arrays/categorical/test_astype.py)
- [pandas/tests/arrays/categorical/test_constructors.py](pandas/tests/arrays/categorical/test_constructors.py)
- [pandas/tests/arrays/categorical/test_dtypes.py](pandas/tests/arrays/categorical/test_dtypes.py)
- [pandas/tests/arrays/categorical/test_indexing.py](pandas/tests/arrays/categorical/test_indexing.py)
- [pandas/tests/arrays/categorical/test_operators.py](pandas/tests/arrays/categorical/test_operators.py)
- [pandas/tests/arrays/categorical/test_repr.py](pandas/tests/arrays/categorical/test_repr.py)
- [pandas/tests/arrays/floating/test_arithmetic.py](pandas/tests/arrays/floating/test_arithmetic.py)
- [pandas/tests/arrays/integer/test_arithmetic.py](pandas/tests/arrays/integer/test_arithmetic.py)
- [pandas/tests/arrays/integer/test_reduction.py](pandas/tests/arrays/integer/test_reduction.py)
- [pandas/tests/arrays/masked/test_arithmetic.py](pandas/tests/arrays/masked/test_arithmetic.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/frame/methods/test_to_records.py](pandas/tests/frame/methods/test_to_records.py)
- [pandas/tests/indexes/base_class/test_formats.py](pandas/tests/indexes/base_class/test_formats.py)
- [pandas/tests/indexes/categorical/test_category.py](pandas/tests/indexes/categorical/test_category.py)
- [pandas/tests/indexes/categorical/test_formats.py](pandas/tests/indexes/categorical/test_formats.py)
- [pandas/tests/indexes/multi/test_formats.py](pandas/tests/indexes/multi/test_formats.py)
- [pandas/tests/series/accessors/test_cat_accessor.py](pandas/tests/series/accessors/test_cat_accessor.py)
- [pandas/tests/series/accessors/test_dt_accessor.py](pandas/tests/series/accessors/test_dt_accessor.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)

</details>



## Purpose and Scope

This page documents pandas' specialized `ExtensionArray` implementations that provide memory-efficient or domain-specific storage for non-temporal data. These implementations extend the abstract `ExtensionArray` interface (see [Extension Arrays Framework](#3.2)) with custom internal storage strategies tailored to specific use cases.

**Covered implementations:**
- **Categorical**: Memory-efficient storage for data with a limited set of unique values using integer codes.
- **BaseMaskedArray**: Nullable integer, float, and boolean types with separate mask arrays.
- **SparseArray**: Memory-efficient storage for data with a high frequency of a specific fill value.
- **IntervalArray**: Storage for interval data using left and right boundary arrays.

**Not covered here:**
- Datetime-like arrays (`DatetimeArray`, `TimedeltaArray`, `PeriodArray`) are documented in [Time Series Support](#4).
- PyArrow-backed arrays are documented in [PyArrow Integration and String Handling](#3.3).

---

## Array Implementation Hierarchy

**Class Hierarchy and Storage Patterns**

```mermaid
graph TB
    ["ExtensionArray<br/>pandas/core/arrays/base.py"] -- "Inherits" --> ["NDArrayBackedExtensionArray<br/>pandas/core/arrays/_mixins.py"]
    ["ExtensionArray<br/>pandas/core/arrays/base.py"] -- "Inherits" --> ["BaseMaskedArray<br/>pandas/core/arrays/masked.py"]
    ["ExtensionArray<br/>pandas/core/arrays/base.py"] -- "Inherits" --> ["SparseArray<br/>pandas/core/arrays/sparse/array.py"]
    ["ExtensionArray<br/>pandas/core/arrays/base.py"] -- "Inherits" --> ["IntervalArray<br/>pandas/core/arrays/interval.py"]
    
    subgraph "Categorical Implementation"
        ["NDArrayBackedExtensionArray<br/>pandas/core/arrays/_mixins.py"] -- "Inherits" --> CAT["Categorical<br/>pandas/core/arrays/categorical.py"]
        CAT -- "Storage" --> CAT_STORAGE["_codes: ndarray[int8/16/32]<br/>_dtype.categories: Index"]
    end
    
    subgraph "Masked Implementation"
        ["BaseMaskedArray<br/>pandas/core/arrays/masked.py"] -- "Inherits" --> INT_ARR["IntegerArray<br/>pandas/core/arrays/integer.py"]
        ["BaseMaskedArray<br/>pandas/core/arrays/masked.py"] -- "Inherits" --> FLOAT_ARR["FloatingArray<br/>pandas/core/arrays/floating.py"]
        ["BaseMaskedArray<br/>pandas/core/arrays/masked.py"] -- "Inherits" --> BOOL_ARR["BooleanArray<br/>pandas/core/arrays/boolean.py"]
        INT_ARR -- "Storage" --> MASK_STORAGE["_data: ndarray<br/>_mask: ndarray[bool]"]
    end
```

Sources: [pandas/core/arrays/base.py:115-257](), [pandas/core/arrays/_mixins.py:92-114](), [pandas/core/arrays/categorical.py:248-362](), [pandas/core/arrays/masked.py:127-160](), [pandas/core/arrays/sparse/array.py:292-372](), [pandas/core/arrays/interval.py:122-204]()

---

## Categorical Array

`Categorical` represents data with a limited set of unique values by storing integer codes that map to a categories index. This provides memory efficiency and enables ordered comparisons when the categorical is ordered.

### Core Architecture

**Internal Storage Structure**

```mermaid
graph LR
    subgraph "Categorical Instance"
        CODES["_codes: ndarray<br/>(int8/int16/int32/int64)"]
        DTYPE["_dtype: CategoricalDtype"]
    end
    
    subgraph "CategoricalDtype"
        CATS["categories: Index<br/>(unique values)"]
        ORD["ordered: bool"]
    end
    
    DTYPE --> CATS
    DTYPE --> ORD
    
    subgraph "Example Logic"
        EX_CODES["_codes = [0, 1, 2, 0, 1, -1]"]
        EX_CATS["categories = ['a', 'b', 'c']"]
        RESULT["Resulting logical view:<br/>['a', 'b', 'c', 'a', 'b', NaN]"]
    end
    
    EX_CODES --> RESULT
    EX_CATS --> RESULT
```

Sources: [pandas/core/arrays/categorical.py:248-502](), [pandas/core/dtypes/dtypes.py:52-53]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `_codes` | `ndarray[int]` | Integer codes pointing to category positions. `-1` represents missing values. |
| `_dtype.categories` | `Index` | Unique values that codes map to. Must be unique. |
| `_dtype.ordered` | `bool` | Whether categories have a meaningful order for comparisons. |

**Code Dtype Selection**: The codes array uses the smallest integer dtype that can represent all categories, managed via `coerce_indexer_dtype`.

Sources: [pandas/core/arrays/categorical.py:33-34](), [pandas/core/arrays/categorical.py:248-362]()

### Construction Patterns

**Primary Construction Methods**

- **`Categorical.__init__`** [pandas/core/arrays/categorical.py:385-502](): Main constructor that handles values and inferred categories.
- **`from_codes`** [pandas/core/arrays/categorical.py:703-800](): Efficient construction when codes are already known.
- **`_from_inferred_categories`** [pandas/core/arrays/categorical.py:630-700](): Internal helper for constructing from raw data and potentially inferred categories.
- **`recode_for_categories`** [pandas/core/arrays/categorical.py:2646-2733](): Maps codes from one set of categories to another.

Sources: [pandas/core/arrays/categorical.py:385-800]()

### Operations and Comparisons

Categorical supports different operations depending on whether it is ordered. Comparisons are implemented in `_cat_compare_op` [pandas/core/arrays/categorical.py:125-195]().

| Operation | Unordered | Ordered |
|-----------|-----------|---------|
| `==`, `!=` | ✓ | ✓ |
| `<`, `>`, `<=`, `>=` | ✗ (raises TypeError) | ✓ |
| `min()`, `max()` | ✗ | ✓ |

Sources: [pandas/core/arrays/categorical.py:125-195](), [pandas/core/arrays/categorical.py:2018-2040]()

---

## Nullable Types (BaseMaskedArray)

`BaseMaskedArray` is the base class for nullable integer, float, and boolean arrays. It stores data in two separate arrays: `_data` for values and `_mask` for tracking missing values with `True` indicating NA.

### Storage Architecture

**Dual Array Pattern**

```mermaid
graph TB
    subgraph "BaseMaskedArray (masked.py)"
        DATA["_data: np.ndarray<br/>(values)"]
        MASK["_mask: npt.NDArray[np.bool_]<br/>(True = NA)"]
    end
    
    subgraph "Concrete Implementations"
        INT["IntegerArray (integer.py)"]
        FLOAT["FloatingArray (floating.py)"]
        BOOL["BooleanArray (boolean.py)"]
    end
    
    DATA --- INT
    DATA --- FLOAT
    DATA --- BOOL
```

Sources: [pandas/core/arrays/masked.py:127-143](), [pandas/core/arrays/boolean.py:29-32]()

### Key Characteristics

| Aspect | Implementation |
|--------|---------------|
| NA Representation | `_mask[i] == True` indicates position `i` is NA [pandas/core/arrays/masked.py:136](). |
| NA Value | `pd.NA` (pandas' missing value singleton). |
| Underlying Data | Native NumPy dtype (int64, float64, bool). |
| Logic | Kleene logic for `BooleanArray` [pandas/core/arrays/boolean.py:54-55](). |

Sources: [pandas/core/arrays/masked.py:135-136](), [pandas/core/arrays/boolean.py:48-90]()

### Construction and Coercion

Concrete types implement `_coerce_to_array` to handle type-specific conversion and mask generation. For example, `BooleanArray` uses a dedicated `coerce_to_array` function [pandas/core/arrays/boolean.py:182-206]().

Sources: [pandas/core/arrays/masked.py:165-167](), [pandas/core/arrays/boolean.py:182-206]()

---

## SparseArray

`SparseArray` provides memory-efficient storage for data with a high frequency of a specific `fill_value`. Only non-fill values (called "sparse values") and their positions are stored.

### Sparse Storage Strategy

**Internal Representation**

```mermaid
graph TB
    subgraph "SparseArray (sparse/array.py)"
        VALUES["_sparse_values: ndarray<br/>(non-fill values)"]
        INDEX["_sparse_index: SparseIndex<br/>(locations)"]
        FILL["fill_value: scalar"]
    end
    
    subgraph "SparseIndex (from _libs.sparse)"
        INT_IDX["IntIndex<br/>(integer locations)"]
        BLOCK_IDX["BlockIndex<br/>(contiguous blocks)"]
    end
    
    INDEX --> INT_IDX
    INDEX --> BLOCK_IDX
```

Sources: [pandas/core/arrays/sparse/array.py:292-372](), [pandas/core/arrays/sparse/array.py:25-30]()

### Sparse Operations

Binary operations between `SparseArray` instances are handled by `_sparse_array_op` [pandas/core/arrays/sparse/array.py:163-290](). It dispatches to Cython-optimized routines in `pandas._libs.sparse` like `sparse_and_uint8` or `sparse_add_float64`.

Sources: [pandas/core/arrays/sparse/array.py:163-290](), [pandas/core/arrays/sparse/array.py:244-254]()

---

## IntervalArray

`IntervalArray` stores interval data by maintaining separate arrays for left and right boundaries. Each interval can be closed on the left, right, both, or neither side.

### Storage Structure

**Boundary Arrays Pattern**

| Attribute | Type | Purpose |
|----------|------|---------|
| `_left` | `IntervalSide` | Array of left boundaries [pandas/core/arrays/interval.py:201](). |
| `_right` | `IntervalSide` | Array of right boundaries [pandas/core/arrays/interval.py:202](). |
| `_dtype` | `IntervalDtype` | Includes `subtype` and `closed` [pandas/core/arrays/interval.py:203](). |

Sources: [pandas/core/arrays/interval.py:122-204]()

### Construction Methods

`IntervalArray` provides specialized class methods for different construction patterns:
- **`from_arrays`** [pandas/core/arrays/interval.py:437-513](): Construct from separate left and right arrays.
- **`from_tuples`** [pandas/core/arrays/interval.py:515-573](): Construct from an array-like of tuples.
- **`from_breaks`** [pandas/core/arrays/interval.py:575-651](): Construct from a single array of split points.

Sources: [pandas/core/arrays/interval.py:437-651]()

### Key Operations

- **`contains`** [pandas/core/arrays/interval.py:1084-1146](): Check element-wise if values are contained in intervals.
- **`overlaps`** [pandas/core/arrays/interval.py:1148-1218](): Check if intervals overlap with other intervals.
- **`set_closed`** [pandas/core/arrays/interval.py:1240-1265](): Return a new `IntervalArray` with a different `closed` property.

Sources: [pandas/core/arrays/interval.py:1084-1265]()

---

## Implementation Comparison Table

| Feature | Categorical | BaseMaskedArray | SparseArray | IntervalArray |
|---------|-------------|-----------------|-------------|---------------|
| **Backing Class** | `NDArrayBackedExtensionArray` | `BaseMaskedArray` | `ExtensionArray` | `ExtensionArray` |
| **Storage** | Codes + Categories | Data + Mask | Sparse values + Index | Left + Right arrays |
| **NA Value** | `-1` in codes | `pd.NA` | `fill_value` | `np.nan` in boundaries |
| **Arithmetic** | ✗ (via `codes`) | ✓ (NA-aware) | ✓ (sparse-optimized) | ✗ (via boundaries) |

Sources: [pandas/core/arrays/categorical.py:248-362](), [pandas/core/arrays/masked.py:127-143](), [pandas/core/arrays/sparse/array.py:292-372](), [pandas/core/arrays/interval.py:122-204]()

---

# Page: Time Series Support

# Time Series Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/offset_frequency.rst](doc/source/reference/offset_frequency.rst)
- [doc/source/user_guide/timeseries.rst](doc/source/user_guide/timeseries.rst)
- [pandas/_libs/tslibs/offsets.pyi](pandas/_libs/tslibs/offsets.pyi)
- [pandas/_libs/tslibs/offsets.pyx](pandas/_libs/tslibs/offsets.pyx)
- [pandas/_libs/tslibs/period.pyi](pandas/_libs/tslibs/period.pyi)
- [pandas/_libs/tslibs/period.pyx](pandas/_libs/tslibs/period.pyx)
- [pandas/core/arrays/datetimelike.py](pandas/core/arrays/datetimelike.py)
- [pandas/core/arrays/datetimes.py](pandas/core/arrays/datetimes.py)
- [pandas/core/arrays/period.py](pandas/core/arrays/period.py)
- [pandas/core/arrays/timedeltas.py](pandas/core/arrays/timedeltas.py)
- [pandas/core/indexes/category.py](pandas/core/indexes/category.py)
- [pandas/core/indexes/datetimelike.py](pandas/core/indexes/datetimelike.py)
- [pandas/core/indexes/datetimes.py](pandas/core/indexes/datetimes.py)
- [pandas/core/indexes/interval.py](pandas/core/indexes/interval.py)
- [pandas/core/indexes/period.py](pandas/core/indexes/period.py)
- [pandas/core/indexes/timedeltas.py](pandas/core/indexes/timedeltas.py)
- [pandas/tests/arrays/test_period.py](pandas/tests/arrays/test_period.py)
- [pandas/tests/indexes/period/test_constructors.py](pandas/tests/indexes/period/test_constructors.py)
- [pandas/tests/indexes/period/test_period_range.py](pandas/tests/indexes/period/test_period_range.py)
- [pandas/tests/scalar/period/test_period.py](pandas/tests/scalar/period/test_period.py)
- [pandas/tests/tseries/frequencies/test_freq_code.py](pandas/tests/tseries/frequencies/test_freq_code.py)
- [pandas/tests/tseries/frequencies/test_inference.py](pandas/tests/tseries/frequencies/test_inference.py)
- [pandas/tests/tseries/offsets/test_offsets.py](pandas/tests/tseries/offsets/test_offsets.py)
- [pandas/tests/tslibs/test_period.py](pandas/tests/tslibs/test_period.py)
- [pandas/tests/tslibs/test_to_offset.py](pandas/tests/tslibs/test_to_offset.py)
- [pandas/tseries/frequencies.py](pandas/tseries/frequencies.py)
- [scripts/validate_rst_title_capitalization.py](scripts/validate_rst_title_capitalization.py)

</details>



## Purpose and Scope

This document describes pandas' comprehensive time series subsystem, which provides temporal data types, date arithmetic, frequency handling, and datetime parsing. The time series layer is one of pandas' core strengths, originally designed for financial and scientific analysis involving temporal data.

**Related Documentation:**
- For scalar types' detailed properties and methods, see [Timestamp, Timedelta, and Period Scalars](#4.1)
- For date arithmetic and frequency strings, see [DateOffset and Frequency System](#4.2)
- For array implementations and timezone management, see [Datetime-like Arrays](#4.3)
- For parsing and conversion utilities, see [DateTime Conversion and Parsing](#4.4)

---

## Architecture Overview

The time series subsystem is organized into three layers: scalar types for representing individual points/durations, array types for vectorized operations, and offset types for date arithmetic. All temporal types share a common resolution system supporting second, millisecond, microsecond, and nanosecond precision.

### Core Type Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        DT_Concept["Date times"]
        TD_Concept["Time durations"]
        TS_Concept["Time spans"]
        NA_Concept["Missing Time"]
    end

    subgraph "Code Entity Space (Scalars)"
        Timestamp["Timestamp<br/>(datetime.datetime subclass)"]
        Timedelta["Timedelta<br/>(datetime.timedelta subclass)"]
        Period["Period<br/>(fixed frequency span)"]
        NaT["NaT<br/>(Not-a-Time sentinel)"]
    end
    
    subgraph "Code Entity Space (Arrays)"
        DatetimeArray["DatetimeArray<br/>(ExtensionArray[datetime64])"]
        TimedeltaArray["TimedeltaArray<br/>(ExtensionArray[timedelta64])"]
        PeriodArray["PeriodArray<br/>(ExtensionArray[int64 ordinals])"]
    end
    
    subgraph "Code Entity Space (Indices)"
        DatetimeIndex["DatetimeIndex"]
        TimedeltaIndex["TimedeltaIndex"]
        PeriodIndex["PeriodIndex"]
    end

    DT_Concept --> Timestamp
    TD_Concept --> Timedelta
    TS_Concept --> Period
    NA_Concept --> NaT
    
    Timestamp --> DatetimeArray
    Timedelta --> TimedeltaArray
    Period --> PeriodArray
    
    DatetimeArray --> DatetimeIndex
    TimedeltaArray --> TimedeltaIndex
    PeriodArray --> PeriodIndex
```

**Sources:** [pandas/core/arrays/datetimes.py:181-232](), [pandas/core/arrays/timedeltas.py:116-159](), [pandas/core/arrays/period.py:121-174](), [pandas/core/arrays/datetimelike.py:202-238](), [doc/source/user_guide/timeseries.rst:80-87]()

---

## Scalar Types

### Timestamp: Point in Time

`Timestamp` is a timezone-aware or timezone-naive datetime object, implemented as a subclass of `datetime.datetime`. It extends the standard library datetime with high-resolution support and pandas-specific functionality.

Key properties:
- **Internal Storage**: 64-bit integer representing time offset from Unix epoch (1970-01-01).
- **Resolution**: Supports `s`, `ms`, `us`, `ns` units.
- **Timezone Storage**: Optional `tzinfo` attribute for timezone-aware timestamps.

**Sources:** [pandas/core/arrays/datetimes.py:33-48](), [pandas/core/indexes/datetimes.py:16-27]()

### Timedelta: Duration

`Timedelta` represents a duration between two timestamps, implemented as a subclass of `datetime.timedelta` with extended resolution.

| Property | Description | Range |
|----------|-------------|-------|
| `days` | Whole number of days | -999999999 to 999999999 |
| `seconds` | Seconds component (0-86399) | 0 to 86399 |
| `microseconds` | Microseconds component | 0 to 999999 |
| `nanoseconds` | Nanoseconds component | 0 to 999 |

**Sources:** [pandas/core/arrays/timedeltas.py:22-41](), [pandas/core/arrays/timedeltas.py:178-187]()

### Period: Fixed-Frequency Time Span

`Period` represents a time span with a fixed frequency (e.g., "2024-Q1" for quarterly data). Unlike `Timestamp`, a `Period` covers an interval defined by its frequency.

The `ordinal` is an efficient integer representation that enables fast arithmetic and comparison operations.

**Sources:** [pandas/_libs/tslibs/period.pyx:127-134](), [pandas/core/arrays/period.py:157-164]()

### NaT: Not-a-Time

`NaT` (Not-a-Time) is the missing value representation for temporal types, analogous to `NaN` for floats. It is a singleton object that compares unequal to all timestamps/timedeltas/periods and returns `NaT` for most operations.

**Sources:** [pandas/core/arrays/datetimelike.py:36-37](), [pandas/core/arrays/datetimes.py:28-29]()

---

## Array Types

### DatetimeArray

`DatetimeArray` is the underlying storage for `DatetimeIndex` and datetime-valued `Series`. It stores `datetime64` values with optional timezone and frequency information.

**Timezone Handling:**
- Timezone-naive: `dtype` is `np.dtype('datetime64[ns]')` (or other supported units).
- Timezone-aware: `dtype` is `DatetimeTZDtype` with embedded timezone. [pandas/core/arrays/datetimes.py:122-140]()
- Localization: `tz_localize()` adds timezone, while `tz_convert()` changes the displayed timezone. [pandas/core/indexes/datetimes.py:228-229]()

**Sources:** [pandas/core/arrays/datetimes.py:181-232](), [pandas/core/arrays/datetimelike.py:202-218]()

### TimedeltaArray

`TimedeltaArray` stores `timedelta64` values representing durations. It inherits from `TimelikeOps` and provides accessors for days, seconds, and sub-second components.

**Sources:** [pandas/core/arrays/timedeltas.py:116-179]()

### PeriodArray

`PeriodArray` stores period data as integer ordinals with an associated frequency. Unlike `DatetimeArray`, it stores raw `int64` ordinals representing the span.

**Sources:** [pandas/core/arrays/period.py:121-174](), [pandas/core/arrays/period.py:247-248]()

---

## DateOffset and Frequency System

The `DateOffset` hierarchy provides date arithmetic with calendar-aware logic. Unlike simple timedelta arithmetic, offsets understand concepts like "business days" or "fiscal quarters."

### BaseOffset Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        Fixed_Duration["Fixed Time Increment"]
        Calendar_Rule["Calendar Logic Rule"]
        Business_Rule["Business Calendar Rule"]
    end

    subgraph "Code Entity Space (offsets.pyx)"
        BaseOffset["BaseOffset<br/>(abstract base)"]
        Tick["Tick<br/>(fixed duration)"]
        MonthOffset["MonthOffset"]
        BusinessDay["BDay / BusinessDay"]
        CustomBusinessDay["CustomBusinessDay"]
    end
    
    subgraph "Concrete Implementations"
        Day["Day"]
        Hour["Hour"]
        MonthEnd["MonthEnd"]
        MonthBegin["MonthBegin"]
    end
    
    Fixed_Duration --> Tick
    Calendar_Rule --> MonthOffset
    Business_Rule --> BusinessDay
    
    BaseOffset --> Tick
    BaseOffset --> MonthOffset
    BaseOffset --> BusinessDay
    
    Tick --> Day
    Tick --> Hour
    MonthOffset --> MonthEnd
    MonthOffset --> MonthBegin
    BusinessDay --> CustomBusinessDay
```

**Sources:** [pandas/_libs/tslibs/offsets.pyx:128-134](), [pandas/_libs/tslibs/offsets.pyx:233-260](), [pandas/tests/tseries/offsets/test_offsets.py:41-61]()

### Business Day Calendar

`CustomBusinessDay` supports custom calendars with specified holidays and weekmasks. It uses `np.busdaycalendar` internally to manage holiday logic.

**Sources:** [pandas/_libs/tslibs/offsets.pyx:233-258]()

---

## DateTime Conversion and Parsing

The parsing subsystem converts strings, numbers, and datetime objects to pandas temporal types.

### Conversion Pipeline

- **to_datetime**: The primary entry point for converting list-likes or scalars to `DatetimeIndex` or `Timestamp`. [pandas/core/arrays/datetimes.py:221]()
- **to_timedelta**: Converts strings or numeric durations to `Timedelta` objects. [pandas/core/arrays/timedeltas.py:151]()
- **Resolution Support**: Default resolution is microsecond ("us"), though second ("s"), millisecond ("ms"), and nanosecond ("ns") are supported. [doc/source/user_guide/timeseries.rst:89-91]()

**Sources:** [pandas/core/arrays/datetimes.py:221-222](), [pandas/core/arrays/timedeltas.py:151-152](), [doc/source/user_guide/timeseries.rst:80-91]()

---

## Summary of Capabilities

| Concept | Scalar Class | Array Class | Primary Creation Method |
|---------|--------------|-------------|-------------------------|
| Date times | `Timestamp` | `DatetimeIndex` | `to_datetime` / `date_range` |
| Time deltas | `Timedelta` | `TimedeltaIndex` | `to_timedelta` / `timedelta_range` |
| Time spans | `Period` | `PeriodIndex` | `Period` / `period_range` |
| Date offsets | `DateOffset` | `None` | `DateOffset` |

**Sources:** [doc/source/user_guide/timeseries.rst:80-87]()

---

# Page: Timestamp, Timedelta, and Period Scalars

# Timestamp, Timedelta, and Period Scalars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/offset_frequency.rst](doc/source/reference/offset_frequency.rst)
- [doc/source/user_guide/timeseries.rst](doc/source/user_guide/timeseries.rst)
- [pandas/_libs/tslibs/nattype.pyi](pandas/_libs/tslibs/nattype.pyi)
- [pandas/_libs/tslibs/nattype.pyx](pandas/_libs/tslibs/nattype.pyx)
- [pandas/_libs/tslibs/offsets.pyi](pandas/_libs/tslibs/offsets.pyi)
- [pandas/_libs/tslibs/offsets.pyx](pandas/_libs/tslibs/offsets.pyx)
- [pandas/_libs/tslibs/timedeltas.pxd](pandas/_libs/tslibs/timedeltas.pxd)
- [pandas/_libs/tslibs/timedeltas.pyi](pandas/_libs/tslibs/timedeltas.pyi)
- [pandas/_libs/tslibs/timedeltas.pyx](pandas/_libs/tslibs/timedeltas.pyx)
- [pandas/_libs/tslibs/timestamps.pxd](pandas/_libs/tslibs/timestamps.pxd)
- [pandas/_libs/tslibs/timestamps.pyi](pandas/_libs/tslibs/timestamps.pyi)
- [pandas/_libs/tslibs/timestamps.pyx](pandas/_libs/tslibs/timestamps.pyx)
- [pandas/tests/arrays/datetimes/test_constructors.py](pandas/tests/arrays/datetimes/test_constructors.py)
- [pandas/tests/indexes/timedeltas/test_constructors.py](pandas/tests/indexes/timedeltas/test_constructors.py)
- [pandas/tests/scalar/test_nat.py](pandas/tests/scalar/test_nat.py)
- [pandas/tests/scalar/timedelta/test_arithmetic.py](pandas/tests/scalar/timedelta/test_arithmetic.py)
- [pandas/tests/scalar/timedelta/test_constructors.py](pandas/tests/scalar/timedelta/test_constructors.py)
- [pandas/tests/scalar/timedelta/test_timedelta.py](pandas/tests/scalar/timedelta/test_timedelta.py)
- [pandas/tests/scalar/timestamp/test_timestamp.py](pandas/tests/scalar/timestamp/test_timestamp.py)
- [pandas/tests/tseries/frequencies/test_inference.py](pandas/tests/tseries/frequencies/test_inference.py)
- [pandas/tests/tseries/offsets/test_offsets.py](pandas/tests/tseries/offsets/test_offsets.py)
- [pandas/tests/tseries/offsets/test_year.py](pandas/tests/tseries/offsets/test_year.py)
- [pandas/tests/tslibs/test_timedeltas.py](pandas/tests/tslibs/test_timedeltas.py)
- [pandas/tseries/frequencies.py](pandas/tseries/frequencies.py)
- [scripts/validate_rst_title_capitalization.py](scripts/validate_rst_title_capitalization.py)

</details>



This page documents the scalar types used in pandas for representing points in time (`Timestamp`), durations (`Timedelta`), and time spans (`Period`). These scalars are the building blocks for pandas' time series functionality and are implemented as high-performance Cython extension types.

## Overview and Type Hierarchy

Pandas provides three primary temporal scalar types that extend or mimic Python's standard library `datetime` module while adding nanosecond precision, multi-resolution support, and frequency awareness.

*   **Timestamp**: Represents a single point in time. It is a subclass of `datetime.datetime`.
*   **Timedelta**: Represents a duration or difference between two points in time. It is a subclass of `datetime.timedelta`.
*   **Period**: Represents a span of time (e.g., a specific month or day) defined by an ordinal and a frequency.
*   **NaT (Not a Time)**: A sentinel value representing missing temporal data, analogous to `np.nan` for floats.

### Class Hierarchy and C Extension Structure

`Timestamp` and `Timedelta` are implemented as C extension types (`_Timestamp` and `_Timedelta`) to allow for efficient memory layout and fast arithmetic while maintaining compatibility with Python's `datetime` API.

Title: Temporal Scalar Class Hierarchy
```mermaid
classDiagram
    class datetime {
        <<stdlib>>
    }
    class timedelta {
        <<stdlib>>
    }
    class _Timestamp {
        <<Cython cdef class>>
        int64_t _value
        NPY_DATETIMEUNIT _creso
        int64_t _year
        int64_t _nanosecond
    }
    class _Timedelta {
        <<Cython cdef class>>
        int64_t _value
        NPY_DATETIMEUNIT _creso
        bint _is_populated
    }
    class _NaT {
        <<Cython cdef class>>
    }
    class Timestamp {
        <<Python Class>>
    }
    class Timedelta {
        <<Python Class>>
    }
    class NaTType {
        <<Python Class>>
    }

    datetime <|-- _Timestamp
    _Timestamp <|-- Timestamp
    timedelta <|-- _Timedelta
    _Timedelta <|-- Timedelta
    datetime <|-- _NaT
    _NaT <|-- NaTType
```

Sources:
- [pandas/_libs/tslibs/timestamps.pyx:2-8]()
- [pandas/_libs/tslibs/timestamps.pyx:236-243]()
- [pandas/_libs/tslibs/timedeltas.pyx:89-100]()
- [pandas/_libs/tslibs/nattype.pyx:86-92]()

---

## Internal Storage and Resolution System

A key feature of pandas 2.0+ is the multi-resolution support for `Timestamp` and `Timedelta`. While previously restricted to nanoseconds, these scalars now support seconds (s), milliseconds (ms), microseconds (us), and nanoseconds (ns).

### Core Attributes
The internal state is primarily defined by two fields:
1.  **`_value`**: An `int64_t` representing the number of units since the epoch (1970-01-01) for Timestamps, or the total duration for Timedeltas.
2.  **`_creso`**: An enum (`NPY_DATETIMEUNIT`) defining the resolution of the `_value`.

Title: Data Flow from Raw Value to Scalar Entity
```mermaid
flowchart LR
    RawValue["int64_t value"] --> Constructor["_from_value_and_reso"]
    ResoEnum["NPY_DATETIMEUNIT reso"] --> Constructor
    TZ["tzinfo / None"] --> Constructor
    
    Constructor --> TS["Timestamp / Timedelta Instance"]
    
    TS --> ValueProp["property: value<br/>(Returns i8)"]
    TS --> UnitProp["property: unit<br/>(Returns str)"]
    TS --> AsUnit["method: as_unit()<br/>(Changes reso)"]

    subgraph "Internal Mapping"
        NPY_FR_s["NPY_FR_s (7)"]
        NPY_FR_ms["NPY_FR_ms (8)"]
        NPY_FR_us["NPY_FR_us (9)"]
        NPY_FR_ns["NPY_FR_ns (10)"]
    end
    
    UnitProp -.-> NPY_FR_s
```

Sources:
- [pandas/_libs/tslibs/timestamps.pyx:165-170]()
- [pandas/_libs/tslibs/timestamps.pyx:312-320]()
- [pandas/_libs/tslibs/timedeltas.pyx:57-65]()
- [pandas/_libs/tslibs/np_datetime.pxd:12-25]()

---

## Timestamp Scalars

`Timestamp` is the pandas equivalent of python’s `datetime.datetime` and is used as the entry type for `DatetimeIndex`.

### Construction
Timestamps are constructed via `Timestamp.__new__`, which dispatches to `convert_to_tsobject` to handle strings, integers, and other datetime-like inputs. For high-performance internal creation, `_from_value_and_reso` is used.

### Properties and Methods
- **Field Accessors**: `year`, `month`, `day`, `hour`, `minute`, `second`, `microsecond`, `nanosecond`.
- **Calendar Logic**: `dayofweek`, `dayofyear`, `week`, `is_leap_year`, `days_in_month`.
- **Period Markers**: `is_month_start`, `is_month_end`, `is_quarter_start`, etc.
- **Localization**: `tz_localize` (naive to aware) and `tz_convert` (aware to aware).

Sources:
- [pandas/_libs/tslibs/timestamps.pyx:244-265]()
- [pandas/_libs/tslibs/timestamps.pyx:390-410]()
- [pandas/_libs/tslibs/timestamps.pyx:87-101]()
- [pandas/tests/scalar/timestamp/test_timestamp.py:46-88]()

---

## Timedelta Scalars

`Timedelta` represents a duration. It is the scalar type for `TimedeltaIndex`.

### Components
Unlike the standard library `timedelta` which only stores days, seconds, and microseconds, pandas `Timedelta` tracks components down to nanoseconds. These are lazily populated via `_is_populated` and exposed through the `components` property.

### Arithmetic and Offsets
Timedeltas support addition/subtraction with `Timestamp` and other `Timedelta` objects. They also interact with `Tick` offsets (Day, Hour, Minute, Second, Milli, Micro, Nano).

Title: Timedelta Parsing and Component Extraction
```mermaid
flowchart TD
    InputString["'1 days 02:03:04.005'"] --> Parse["parse_timedelta_string"]
    Parse --> TotalNS["Total Nanoseconds"]
    TotalNS --> TD_Obj["Timedelta Instance"]
    
    TD_Obj --> CompProp["property: components"]
    CompProp --> CompStruct["Components(days, hours, minutes, ... )"]
    
    subgraph "Parsing Logic"
        direction LR
        ISO["ISO8601"]
        Human["'1 day'"]
        Colon["'01:00:00'"]
    end
    ISO --> Parse
    Human --> Parse
    Colon --> Parse
```

Sources:
- [pandas/_libs/tslibs/timedeltas.pyx:101-112]()
- [pandas/_libs/tslibs/timedeltas.pyx:499-510]()
- [pandas/_libs/tslibs/timedeltas.pyx:239-245]()
- [pandas/tests/scalar/timedelta/test_timedelta.py:32-53]()

---

## NaT (Not a Time)

`NaT` is the null value for all datetime-like types. It is a singleton that behaves like `np.nan` but for temporal data.

### Characteristics
- **Identity**: There is only one `NaT` instance (`c_NaT`).
- **Arithmetic**: Any arithmetic operation involving `NaT` typically returns `NaT`.
- **Comparison**: `NaT == NaT` is `False` (mirroring `NaN`).
- **Value**: Internally represented by the minimum `int64` value (`iNaT` or `NPY_NAT`).

Sources:
- [pandas/_libs/tslibs/nattype.pyx:27-31]()
- [pandas/_libs/tslibs/nattype.pyx:93-114]()
- [pandas/_libs/tslibs/nattype.pyx:126-148]()

---

## Arithmetic and Type Interactions

Pandas scalars define strict rules for arithmetic between types.

| Operation | Result Type | Notes |
| :--- | :--- | :--- |
| `Timestamp + Timedelta` | `Timestamp` | Preserves timezone of Timestamp |
| `Timestamp - Timestamp` | `Timedelta` | Must have compatible timezones |
| `Timedelta + Timedelta` | `Timedelta` | |
| `Timestamp + DateOffset` | `Timestamp` | Uses calendar logic (e.g., MonthEnd) |
| `NaT + <Any>` | `NaT` | |

### Resolution Matching
When performing arithmetic between two scalars with different resolutions (e.g., a millisecond `Timestamp` and a nanosecond `Timedelta`), pandas automatically promotes the result to the finer resolution to avoid precision loss.

Sources:
- [pandas/_libs/tslibs/timestamps.pyx:546-560]()
- [pandas/_libs/tslibs/timestamps.pyx:600-615]()
- [pandas/_libs/tslibs/offsets.pyx:149-165]()
- [pandas/tests/scalar/timedelta/test_arithmetic.py:1-20]()

---

## Min, Max, and Resolution Descriptors

Both `Timestamp` and `Timedelta` provide `min`, `max`, and `resolution` attributes. These are implemented via the `MinMaxReso` descriptor, which ensures that the values returned match the resolution of the instance (or default to nanoseconds if accessed on the class).

| Property | Timestamp (ns) | Timedelta (ns) |
| :--- | :--- | :--- |
| `min` | 1677-09-21 00:12:43.145224193 | -106751 days +23:47:16.854775808 |
| `max` | 2262-04-11 23:47:16.854775807 | 106751 days 23:47:16.854775807 |
| `resolution` | 1 nanosecond | 1 nanosecond |

Sources:
- [pandas/_libs/tslibs/timestamps.pyx:196-229]()
- [pandas/_libs/tslibs/timestamps.pyx:308-311]()
- [pandas/tests/scalar/timestamp/test_timestamp.py:213-225]()

---

# Page: DateOffset and Frequency System

# DateOffset and Frequency System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/offset_frequency.rst](doc/source/reference/offset_frequency.rst)
- [doc/source/user_guide/timeseries.rst](doc/source/user_guide/timeseries.rst)
- [pandas/_libs/tslibs/offsets.pyi](pandas/_libs/tslibs/offsets.pyi)
- [pandas/_libs/tslibs/offsets.pyx](pandas/_libs/tslibs/offsets.pyx)
- [pandas/core/resample.py](pandas/core/resample.py)
- [pandas/tests/frame/methods/test_asfreq.py](pandas/tests/frame/methods/test_asfreq.py)
- [pandas/tests/groupby/aggregate/test_other.py](pandas/tests/groupby/aggregate/test_other.py)
- [pandas/tests/indexes/datetimes/methods/test_to_period.py](pandas/tests/indexes/datetimes/methods/test_to_period.py)
- [pandas/tests/indexes/datetimes/test_date_range.py](pandas/tests/indexes/datetimes/test_date_range.py)
- [pandas/tests/indexes/datetimes/test_datetime.py](pandas/tests/indexes/datetimes/test_datetime.py)
- [pandas/tests/resample/test_base.py](pandas/tests/resample/test_base.py)
- [pandas/tests/resample/test_datetime_index.py](pandas/tests/resample/test_datetime_index.py)
- [pandas/tests/resample/test_period_index.py](pandas/tests/resample/test_period_index.py)
- [pandas/tests/resample/test_resample_api.py](pandas/tests/resample/test_resample_api.py)
- [pandas/tests/resample/test_resampler_grouper.py](pandas/tests/resample/test_resampler_grouper.py)
- [pandas/tests/resample/test_time_grouper.py](pandas/tests/resample/test_time_grouper.py)
- [pandas/tests/tseries/frequencies/test_inference.py](pandas/tests/tseries/frequencies/test_inference.py)
- [pandas/tests/tseries/offsets/test_offsets.py](pandas/tests/tseries/offsets/test_offsets.py)
- [pandas/tseries/frequencies.py](pandas/tseries/frequencies.py)
- [scripts/validate_rst_title_capitalization.py](scripts/validate_rst_title_capitalization.py)

</details>



This page documents the DateOffset class hierarchy and frequency system used throughout pandas for date arithmetic and time series operations. DateOffsets represent relative time durations that respect calendar arithmetic (e.g., adding a month respects variable month lengths), as opposed to absolute durations like Timedelta.

For information about temporal scalar types (Timestamp, Timedelta, Period), see [4.1](). For datetime array types and their arithmetic operations, see [4.3](). For parsing datetime strings, see [4.4]().

---

## Core Architecture

The offset system is built around the `BaseOffset` abstract class, which defines the interface for all date offsets. Offsets can be added to or subtracted from datetime-like objects to produce new datetime values.

### Class Hierarchy

```mermaid
graph TB
    BaseOffset["BaseOffset"]
    SingleCtor["SingleConstructorOffset"]
    Tick["Tick<br/>(Fixed Frequency)"]
    RelDelta["RelativeDeltaOffset<br/>(Variable Frequency)"]
    
    BaseOffset --> SingleCtor
    BaseOffset --> RelDelta
    SingleCtor --> Tick
    
    subgraph "Fixed_Frequency_Offsets"
        Tick --> Day["Day"]
        Tick --> Hour["Hour"]
        Tick --> Minute["Minute"]
        Tick --> Second["Second"]
        Tick --> Milli["Milli"]
        Tick --> Micro["Micro"]
        Tick --> Nano["Nano"]
    end
    
    subgraph "Business_Calendar_Offsets"
        SingleCtor --> BusinessMixin["BusinessMixin"]
        BusinessMixin --> BDay["BusinessDay (BDay)"]
        BusinessMixin --> BHour["BusinessHour"]
        BDay --> CBD["CustomBusinessDay (CDay)"]
        BHour --> CBH["CustomBusinessHour"]
    end
    
    subgraph "Month_Offsets"
        SingleCtor --> MonthOffset["MonthOffset"]
        MonthOffset --> MonthEnd["MonthEnd (ME)"]
        MonthOffset --> MonthBegin["MonthBegin (MS)"]
        MonthOffset --> BMonthEnd["BusinessMonthEnd (BME)"]
        MonthOffset --> BMonthBegin["BusinessMonthBegin (BMS)"]
        MonthOffset --> SemiMonthEnd["SemiMonthEnd (SME)"]
        MonthOffset --> SemiMonthBegin["SemiMonthBegin (SMS)"]
    end
    
    subgraph "Quarter_And_Year_Offsets"
        SingleCtor --> QuarterOffset["QuarterOffset"]
        QuarterOffset --> QE["QuarterEnd"]
        QuarterOffset --> QS["QuarterBegin"]
        QuarterOffset --> BQE["BQuarterEnd"]
        QuarterOffset --> BQS["BQuarterBegin"]
        
        SingleCtor --> YearOffset["YearOffset"]
        YearOffset --> YE["YearEnd"]
        YearOffset --> YS["YearBegin"]
        YearOffset --> BYE["BYearEnd"]
        YearOffset --> BYS["BYearBegin"]
    end
    
    subgraph "Special_Offsets"
        SingleCtor --> Week["Week"]
        SingleCtor --> WeekOfMonth["WeekOfMonth"]
        SingleCtor --> LastWeekOfMonth["LastWeekOfMonth"]
        SingleCtor --> FY5253["FY5253<br/>(Retail Calendar)"]
        SingleCtor --> FY5253Q["FY5253Quarter"]
        SingleCtor --> Easter["Easter"]
    end
    
    RelDelta --> DateOffset["DateOffset<br/>(Generic)"]
```
Sources: [pandas/_libs/tslibs/offsets.pyi:33-250](), [pandas/tests/tseries/offsets/test_offsets.py:42-61]()

---

## BaseOffset Interface

All offset classes inherit from `BaseOffset`, which provides the core interface for date arithmetic. Offsets are immutable [pandas/tests/tseries/offsets/test_offsets.py:188-196]().

| Property/Method | Description |
|----------------|-------------|
| `n` | Integer multiplier for the offset (e.g., `3` in `3 * Day()`) |
| `normalize` | Boolean flag to round result to midnight |
| `freqstr` | String representation of the frequency (e.g., "3D", "BME") |
| `rule_code` | Base frequency code without multiplier (e.g., "D", "ME") |
| `name` | Alias for `rule_code` |
| `kwds` | Dictionary of extra parameters (excluding `n` and `normalize`) |
| `base` | Copy of the offset with `n=1` |

| Method | Description |
|--------|-------------|
| `_apply(other)` | Apply offset to a datetime object (returns new datetime) |
| `_apply_array(dtarr)` | Vectorized application to datetime array |
| `rollback(dt)` | Roll date backward to previous offset boundary if not on offset |
| `rollforward(dt)` | Roll date forward to next offset boundary if not on offset |
| `is_on_offset(dt)` | Check if datetime is on an offset boundary |

Sources: [pandas/_libs/tslibs/offsets.pyi:33-99](), [pandas/tests/tseries/offsets/test_offsets.py:188-210]()

### Offset Arithmetic

Offsets support arithmetic operations with datetime objects, other offsets, and integers. The `apply_wraps` decorator handles the logic of adding an offset to a scalar.

```mermaid
graph LR
    subgraph "Addition_Subtraction"
        TS["Timestamp"] -->|"+ Offset"| TS2["New Timestamp"]
        DT["datetime"] -->|"+ Offset"| DT2["New datetime"]
        OFF1["Offset"] -->|"- Offset"| OFF2["Offset (n adjusted)"]
    end
    
    subgraph "Multiplication"
        OFF["Offset"] -->|"* int"| OFFN["Offset (n scaled)"]
        INT["int"] -->|"* Offset"| OFFN2["Offset (n scaled)"]
    end
```
Sources: [pandas/_libs/tslibs/offsets.pyx:145-207](), [pandas/_libs/tslibs/offsets.pyi:44-79]()

---

## Offset Categories

### Fixed Frequency Offsets (Tick)

`Tick` subclasses represent fixed durations. They include `Day`, `Hour`, `Minute`, `Second`, `Milli`, `Micro`, and `Nano`. These offsets have a `nanos` property returning the total nanoseconds [pandas/_libs/tslibs/offsets.pyi:117-132]().

### Variable Frequency Offsets

Variable frequency offsets like `DateOffset` handle calendar arithmetic (e.g., months, years) where the absolute duration depends on the start date. `DateOffset` accepts parameters like `years`, `months`, `weeks`, `days`, etc. [pandas/tests/tseries/offsets/test_offsets.py:63-73]().

### Business Calendar Offsets

Business calendar offsets skip weekends and optionally custom holidays.

- `BusinessDay` (BDay): Standard business days (Mon-Fri).
- `CustomBusinessDay` (CDay): Allows custom `weekmask` and `holidays`.
- `BusinessHour`: Business hours within a business day.

The `_get_calendar` helper handles the generation of `np.busdaycalendar` objects from holiday/weekmask inputs [pandas/_libs/tslibs/offsets.pyx:233-260]().

### Month, Quarter, and Year Offsets

These offsets anchor to specific calendar boundaries.

| Offset Class | Boundary | Alias |
|-------------|----------|-------|
| `MonthEnd` | Last day of month | `ME` |
| `MonthBegin` | First day of month | `MS` |
| `QuarterEnd` | Last day of quarter | `QE` |
| `YearEnd` | Last day of year | `YE` |

Sources: [pandas/_libs/tslibs/offsets.pyi:173-203](), [pandas/tseries/frequencies.py:68-72]()

---

## Frequency Strings and Aliases

Pandas uses short string codes to represent offsets, enabling concise specification in functions like `date_range` and `resample`.

### Frequency String Parsing

The `to_offset` function is the primary entry point for converting strings or timedeltas into offset objects.

```mermaid
graph TD
    Input["'3D' or 'BME' or 'h'"]
    
    Input --> to_offset["to_offset(freq)"]
    
    to_offset --> Map["Check prefix_mapping"]
    
    Map --> Extract["Extract n (multiplier) and code"]
    
    Extract --> Construct["Return BaseOffset subclass instance"]
```
Sources: [pandas/_libs/tslibs/offsets.pyx:26-27](), [pandas/_libs/tslibs/offsets.pyi:109-115]()

### Frequency Inference

The `infer_freq` function attempts to deduce the frequency of a `DatetimeIndex`, `TimedeltaIndex`, or `Series`.

```mermaid
graph TD
    Data["DatetimeIndex / Series"] --> infer_freq["infer_freq(index)"]
    infer_freq --> Inferer["_FrequencyInferer"]
    Inferer --> Deltas["Calculate unique deltas"]
    Deltas --> Match["Match deltas to known frequencies"]
    Match --> Result["'D', 'h', 'min', etc."]
```
Sources: [pandas/tseries/frequencies.py:89-175]()

---

## Resampling and Grouping

Offsets are central to the `Resampler` system. When calling `obj.resample(freq)`, pandas uses the frequency to define "bins" for aggregation.

- **Downsampling**: Reducing frequency (e.g., 'D' to 'W').
- **Upsampling**: Increasing frequency (e.g., 'D' to 'h'), often involving `ffill`, `bfill`, or `interpolate` [pandas/core/resample.py:118-194]().

### Resampler Components
- `TimeGrouper`: A specialized `Grouper` that handles frequency-based grouping [pandas/core/resample.py:158-183]().
- `BinGrouper`: Manages the actual binning of the time series data [pandas/core/resample.py:59-60]().

Sources: [pandas/core/resample.py:118-248](), [pandas/tests/resample/test_datetime_index.py:56-91]()

---

## Rollback and Rollforward

These methods are used to "snap" a date to the nearest offset boundary.

- `rollforward(dt)`: If `dt` is not on the offset, move it forward to the next valid point.
- `rollback(dt)`: If `dt` is not on the offset, move it backward to the previous valid point.
- `is_on_offset(dt)`: Returns a boolean indicating if the date matches the offset rule.

Sources: [pandas/_libs/tslibs/offsets.pyi:93-95](), [pandas/tests/tseries/offsets/test_offsets.py:141-184]()

---

# Page: Datetime-like Arrays

# Datetime-like Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/sparse.pyx](pandas/_libs/sparse.pyx)
- [pandas/_libs/tslibs/__init__.py](pandas/_libs/tslibs/__init__.py)
- [pandas/_libs/tslibs/dtypes.pxd](pandas/_libs/tslibs/dtypes.pxd)
- [pandas/_libs/tslibs/dtypes.pyi](pandas/_libs/tslibs/dtypes.pyi)
- [pandas/_libs/tslibs/dtypes.pyx](pandas/_libs/tslibs/dtypes.pyx)
- [pandas/_libs/tslibs/np_datetime.pxd](pandas/_libs/tslibs/np_datetime.pxd)
- [pandas/_libs/tslibs/np_datetime.pyi](pandas/_libs/tslibs/np_datetime.pyi)
- [pandas/_libs/tslibs/np_datetime.pyx](pandas/_libs/tslibs/np_datetime.pyx)
- [pandas/_libs/tslibs/period.pyi](pandas/_libs/tslibs/period.pyi)
- [pandas/_libs/tslibs/period.pyx](pandas/_libs/tslibs/period.pyx)
- [pandas/_libs/tslibs/timezones.pyx](pandas/_libs/tslibs/timezones.pyx)
- [pandas/_libs/tslibs/tzconversion.pxd](pandas/_libs/tslibs/tzconversion.pxd)
- [pandas/_libs/tslibs/tzconversion.pyi](pandas/_libs/tslibs/tzconversion.pyi)
- [pandas/_libs/tslibs/tzconversion.pyx](pandas/_libs/tslibs/tzconversion.pyx)
- [pandas/_libs/tslibs/vectorized.pyi](pandas/_libs/tslibs/vectorized.pyi)
- [pandas/_libs/tslibs/vectorized.pyx](pandas/_libs/tslibs/vectorized.pyx)
- [pandas/core/arrays/datetimelike.py](pandas/core/arrays/datetimelike.py)
- [pandas/core/arrays/datetimes.py](pandas/core/arrays/datetimes.py)
- [pandas/core/arrays/period.py](pandas/core/arrays/period.py)
- [pandas/core/arrays/timedeltas.py](pandas/core/arrays/timedeltas.py)
- [pandas/core/indexes/category.py](pandas/core/indexes/category.py)
- [pandas/core/indexes/datetimelike.py](pandas/core/indexes/datetimelike.py)
- [pandas/core/indexes/datetimes.py](pandas/core/indexes/datetimes.py)
- [pandas/core/indexes/interval.py](pandas/core/indexes/interval.py)
- [pandas/core/indexes/period.py](pandas/core/indexes/period.py)
- [pandas/core/indexes/timedeltas.py](pandas/core/indexes/timedeltas.py)
- [pandas/tests/arrays/test_datetimelike.py](pandas/tests/arrays/test_datetimelike.py)
- [pandas/tests/arrays/test_datetimes.py](pandas/tests/arrays/test_datetimes.py)
- [pandas/tests/arrays/test_period.py](pandas/tests/arrays/test_period.py)
- [pandas/tests/arrays/test_timedeltas.py](pandas/tests/arrays/test_timedeltas.py)
- [pandas/tests/indexes/period/test_constructors.py](pandas/tests/indexes/period/test_constructors.py)
- [pandas/tests/indexes/period/test_period_range.py](pandas/tests/indexes/period/test_period_range.py)
- [pandas/tests/scalar/period/test_period.py](pandas/tests/scalar/period/test_period.py)
- [pandas/tests/tseries/frequencies/test_freq_code.py](pandas/tests/tseries/frequencies/test_freq_code.py)
- [pandas/tests/tslibs/test_api.py](pandas/tests/tslibs/test_api.py)
- [pandas/tests/tslibs/test_conversion.py](pandas/tests/tslibs/test_conversion.py)
- [pandas/tests/tslibs/test_np_datetime.py](pandas/tests/tslibs/test_np_datetime.py)
- [pandas/tests/tslibs/test_period.py](pandas/tests/tslibs/test_period.py)
- [pandas/tests/tslibs/test_to_offset.py](pandas/tests/tslibs/test_to_offset.py)

</details>



## Purpose and Scope

This document covers the internal array implementations for datetime-like data in pandas: `DatetimeArray`, `TimedeltaArray`, and `PeriodArray`. These ExtensionArray implementations provide efficient storage and operations for temporal data types, with features including timezone handling, frequency metadata, and variable resolution support.

For information about the scalar types (Timestamp, Timedelta, Period), see [4.1](). For the user-facing Index types that wrap these arrays, see [2.2]().

## Overview: Three Array Types

Pandas provides three specialized array types for temporal data, all sharing a common base class hierarchy:

### Class Hierarchy

```mermaid
graph TB
    EA["ExtensionArray"]
    NDAB["NDArrayBackedExtensionArray"]
    DTLAM["DatetimeLikeArrayMixin"]
    TO["TimelikeOps"]
    DO["DatelikeOps"]
    
    DTA["DatetimeArray"]
    TDA["TimedeltaArray"]
    PA["PeriodArray"]
    
    EA --> NDAB
    NDAB --> DTLAM
    DTLAM --> TO
    DTLAM --> DO
    TO --> DTA
    TO --> TDA
    DO --> DTA
    DO --> PA
    
    DTA -.has._ndarray.-> DT64["np.ndarray dtype=datetime64[unit]"]
    TDA -.has._ndarray.-> TD64["np.ndarray dtype=timedelta64[unit]"]
    PA -.has._ndarray.-> I64["np.ndarray dtype=int64"]
```

**Internal Storage Details:**

| Array Class | `_ndarray` dtype | `_dtype` attribute | `_creso` (resolution code) | `_scalar_type` |
|------------|------------------|-------------------|---------------------------|----------------|
| `DatetimeArray` | `datetime64[unit]` | `np.dtype` or `DatetimeTZDtype` | `NPY_FR_s/ms/us/ns` | `Timestamp` |
| `TimedeltaArray` | `timedelta64[unit]` | `np.dtype[timedelta64]` | `NPY_FR_s/ms/us/ns` | `Timedelta` |
| `PeriodArray` | `int64` | `PeriodDtype` | N/A | `Period` |

All three classes inherit from `NDArrayBackedExtensionArray` which stores data in a single `_ndarray` attribute accessible via the `asi8` property (returning an int64 view).

Sources: [pandas/core/arrays/datetimelike.py:202-236](), [pandas/core/arrays/datetimes.py:181-241](), [pandas/core/arrays/timedeltas.py:116-192](), [pandas/core/arrays/period.py:121-188]()

## Class Hierarchy and Base Classes

The datetime-like arrays inherit from a sophisticated hierarchy designed for code reuse:

```mermaid
graph TB
    subgraph "Base Infrastructure"
        EA["ExtensionArray"]
        NDAB["NDArrayBackedExtensionArray"]
        OM["OpsMixin"]
    end
    
    subgraph "Datetime-like Mixins"
        DTLAM["DatetimeLikeArrayMixin"]
        TO["TimelikeOps"]
        DO["DatelikeOps"]
    end
    
    subgraph "Concrete Implementations"
        DTA["DatetimeArray"]
        TDA["TimedeltaArray"]
        PA["PeriodArray"]
    end
    
    EA --> NDAB
    OM --> NDAB
    NDAB --> DTLAM
    DTLAM --> TO
    DTLAM --> DO
    
    TO --> DTA
    TO --> TDA
    DO --> DTA
    DO --> PA
    
    DTA --> DTI["DatetimeIndex"]
    TDA --> TDI["TimedeltaIndex"]
    PA --> PI["PeriodIndex"]
```

**Mixin Responsibilities:**

- **`NDArrayBackedExtensionArray`**: Provides storage backed by a single numpy ndarray (`_ndarray` attribute).
- **`OpsMixin`**: Implements arithmetic and comparison operator dispatch.
- **`DatetimeLikeArrayMixin`**: Common datetime-like functionality (validation, frequency, NA handling).
- **`TimelikeOps`**: Operations specific to time-based arrays (`DatetimeArray`, `TimedeltaArray`).
- **`DatelikeOps`**: Operations specific to date-like arrays (`DatetimeArray`, `PeriodArray`).

Sources: [pandas/core/arrays/datetimelike.py:202-212](), [pandas/core/arrays/datetimes.py:181-181](), [pandas/core/arrays/timedeltas.py:116-116](), [pandas/core/arrays/period.py:121-121]()

## DatetimeLikeArrayMixin: Common Base

The `DatetimeLikeArrayMixin` class provides shared functionality for all datetime-like arrays:

### Core Attributes and Properties

```mermaid
graph LR
    subgraph "Storage"
        NDARRAY["_ndarray: np.ndarray<br/>(int64 view)"]
        DTYPE["dtype: ExtensionDtype<br/>or np.dtype"]
    end
    
    subgraph "Metadata"
        FREQ["freq: BaseOffset | None<br/>(frequency metadata)"]
        CRESO["_creso: int<br/>(resolution code)"]
    end
    
    subgraph "Derived Properties"
        ASI8["asi8: np.ndarray[int64]<br/>view(_ndarray, 'i8')"]
        ISNAN["_isnan: np.ndarray[bool]<br/>(NaT mask)"]
        HASNA["_hasna: bool<br/>(has any NaT)"]
    end
    
    NDARRAY -.-> ASI8
    NDARRAY -.-> ISNAN
    ISNAN -.-> HASNA
```

**Key Methods:**

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `_scalar_type` | Returns the scalar class (Timestamp/Timedelta/Period) | [pandas/core/arrays/datetimelike.py:230-238]() |
| `_unbox_scalar` | Convert scalar to internal int64 representation | [pandas/core/arrays/datetimelike.py:260-281]() |
| `_check_compatible_with` | Verify compatibility (tz, freq) | [pandas/core/arrays/datetimelike.py:283-301]() |
| `_box_func` | Convert int64 to scalar type | [pandas/core/arrays/datetimelike.py:305-309]() |
| `_validate_scalar` | Validate and convert scalar values | [pandas/core/arrays/datetimelike.py:570-629]() |
| `_validate_listlike` | Validate and convert array-like values | [pandas/core/arrays/datetimelike.py:662-718]() |

Sources: [pandas/core/arrays/datetimelike.py:202-861]()

### Frequency Management

Datetime-like arrays can have an optional frequency (`freq`) attribute that describes regular intervals:

```mermaid
graph TB
    FREQ["freq: BaseOffset | None"]
    
    subgraph "Frequency Preservation"
        GETITEM["__getitem__<br/>preserves freq for slices"]
        SETITEM["__setitem__<br/>clears freq on mutation"]
        ARITH["Arithmetic ops<br/>preserve Tick freqs"]
    end
    
    subgraph "Frequency Properties"
        FREQSTR["freqstr: str | None<br/>string representation"]
        INFERRED["inferred_freq: str | None<br/>auto-detected frequency"]
        RESOLUTION["resolution: str<br/>day/hour/minute/etc"]
    end
    
    FREQ --> GETITEM
    FREQ --> SETITEM
    FREQ --> ARITH
    
    FREQ --> FREQSTR
    FREQ --> INFERRED
    FREQ --> RESOLUTION
```

The frequency is preserved during certain operations but cleared when the array is modified in ways that might invalidate the regularity:

- **Preserved**: Slicing with step (`arr[::2]` with `freq='D'` becomes `freq='2D'`).
- **Cleared**: Most `__setitem__` operations, irregular filtering.
- **Arithmetic**: Preserved when adding/subtracting Tick offsets to arrays with Tick frequencies.

Sources: [pandas/core/arrays/datetimelike.py:399-424](), [pandas/core/arrays/datetimelike.py:449-454](), [pandas/core/arrays/datetimelike.py:860-949](), [pandas/core/arrays/datetimelike.py:1060-1099]()

### Comparison Operations

The `_cmp_method` at [pandas/core/arrays/datetimelike.py:968-1023]() handles all comparison operations:

```python
# Comparison logic flow:
# 1. Validate comparison value (type, tz, freq compatibility)
# 2. Handle resolution mismatches via compare_mismatched_resolutions
# 3. Perform i8 view comparison (faster than native datetime64)
# 4. Handle NaT values (always compare as not equal except for !=)
```

Sources: [pandas/core/arrays/datetimelike.py:968-1023]()

## DatetimeArray: Timestamp Storage

`DatetimeArray` at [pandas/core/arrays/datetimes.py:181-2221]() stores tz-aware or tz-naive datetime data:

```mermaid
graph TB
    subgraph "DatetimeArray Structure"
        NDARRAY["_ndarray: np.ndarray[datetime64[unit]]<br/>(UTC or naive storage)"]
        DTYPE["_dtype: np.dtype[datetime64]<br/>or DatetimeTZDtype"]
        FREQ["_freq: BaseOffset | None"]
    end
    
    subgraph "Timezone Handling"
        TZ["tz property<br/>(from dtype)"]
        LOC["tz_localize()<br/>(attach timezone)"]
        CONV["tz_convert()<br/>(change timezone)"]
        LOCAL["_local_timestamps()<br/>(convert to local i8)"]
    end
    
    subgraph "Field Accessors"
        YEAR["year, month, day"]
        TIME["hour, minute, second"]
        WEEK["weekday, dayofweek"]
        BOOL["is_month_start, is_leap_year"]
    end
    
    NDARRAY -.-> TZ
    TZ --> LOC
    TZ --> CONV
    TZ --> LOCAL
    
    NDARRAY --> YEAR
    NDARRAY --> TIME
    NDARRAY --> WEEK
    NDARRAY --> BOOL
```

### Timezone Storage Model

DatetimeArray uses a specific storage model for timezones:

- **Tz-naive**: Stored directly as `datetime64[unit]` in `_ndarray`, `_dtype` is `np.dtype`.
- **Tz-aware**: Stored as **UTC** in `datetime64[unit]` in `_ndarray`, `_dtype` is `DatetimeTZDtype` containing timezone info.

```mermaid
graph TB
    subgraph "Tz-Naive DatetimeArray"
        NAI_NDARRAY["_ndarray: np.ndarray<br/>dtype=datetime64[ns]<br/>(local time values)"]
        NAI_DTYPE["_dtype: np.dtype<br/>('datetime64[ns]')"]
        NAI_TZ["tz property: None"]
    end
    
    subgraph "Tz-Aware DatetimeArray"
        AWR_NDARRAY["_ndarray: np.ndarray<br/>dtype=datetime64[ns]<br/>(UTC values only)"]
        AWR_DTYPE["_dtype: DatetimeTZDtype<br/>(unit='ns', tz=ZoneInfo)"]
        AWR_TZ["tz property: tzinfo<br/>(from _dtype.tz)"]
    end
    
    subgraph "Field Access Methods"
        LOCALTS["_local_timestamps()"]
        UTCCONV["tz_convert_from_utc()"]
    end
    
    AWR_NDARRAY --> LOCALTS
    LOCALTS --> UTCCONV
    AWR_TZ -.provides timezone to.-> UTCCONV
```

The `_local_timestamps()` method converts UTC-stored values to local time for field access:

```python
# pandas/core/arrays/datetimes.py:842-852
def _local_timestamps(self) -> npt.NDArray[np.int64]:
    if self.tz is None or timezones.is_utc(self.tz):
        return self.asi8
    return tz_convert_from_utc(self.asi8, self.tz, reso=self._creso)
```

**Key timezone methods:**

- `tz_localize()`: Attach timezone to naive array [pandas/core/arrays/datetimes.py:1061-1175]().
- `tz_convert()`: Convert between timezones [pandas/core/arrays/datetimes.py:1177-1224]().
- Both use Cython functions `tz_localize_to_utc()` and `tz_convert_from_utc()` from `tslibs.tzconversion`.

Sources: [pandas/core/arrays/datetimes.py:568-648](), [pandas/core/arrays/datetimes.py:842-852](), [pandas/core/arrays/datetimes.py:1061-1224]()

### Field Accessors

DatetimeArray provides field accessors implemented via the `_field_accessor` factory function:

```mermaid
graph TB
    subgraph "Field Accessor Pattern"
        CALL["getattr(dta, 'year')"]
        FACTORY["_field_accessor():<br/>creates property"]
        IMPL["Implementation:<br/>def f(self): ..."]
    end
    
    subgraph "Implementation Steps"
        LOCAL["values = self._local_timestamps()"]
        FIELD["fields.get_date_field(<br/>values, 'year', reso=self._creso)"]
        MASK["self._maybe_mask_results()"]
        RETURN["return result"]
    end
    
    subgraph "Cython Calls"
        GET_FIELD["fields.get_date_field()"]
        GET_SE["fields.get_start_end_field()"]
    end
    
    CALL --> FACTORY
    FACTORY --> IMPL
    IMPL --> LOCAL
    LOCAL --> FIELD
    FIELD --> MASK
    MASK --> RETURN
    
    FIELD -.calls.-> GET_FIELD
    FIELD -.or calls.-> GET_SE
```

**Field categories defined in** [pandas/core/arrays/datetimes.py:250-280]():

- `_field_ops`: `["year", "month", "day", "hour", "minute", "second", "weekday", ...]`
- `_bool_ops`: `["is_month_start", "is_month_end", "is_leap_year", ...]`
- `_other_ops`: `["date", "time", "timetz"]`

All field accessors:
1. Call `_local_timestamps()` to get timezone-adjusted int64 values.
2. Pass to Cython function `get_date_field()` or `get_start_end_field()` from `tslibs.fields`.
3. Pass `reso=self._creso` to handle different resolutions.

Sources: [pandas/core/arrays/datetimes.py:143-178](), [pandas/core/arrays/datetimes.py:250-280]()

## TimedeltaArray: Duration Storage

`TimedeltaArray` at [pandas/core/arrays/timedeltas.py:116-774]() stores duration data:

```mermaid
graph TB
    subgraph "TimedeltaArray Structure"
        NDARRAY["_ndarray: np.ndarray[timedelta64[unit]]"]
        DTYPE["dtype: np.dtype[timedelta64]"]
        FREQ["_freq: Tick | Day | None"]
    end
    
    subgraph "Field Accessors"
        DAYS["days: int array"]
        SECS["seconds: int array"]
        MICRO["microseconds: int array"]
        NANO["nanoseconds: int array"]
    end
    
    subgraph "Arithmetic Operations"
        MUL["__mul__, __rmul__<br/>(scalar multiplication)"]
        DIV["__truediv__, __floordiv__<br/>(division by scalar/array)"]
    end
    
    NDARRAY --> DAYS
    NDARRAY --> SECS
    NDARRAY --> MICRO
    NDARRAY --> NANO
    
    NDARRAY --> MUL
    NDARRAY --> DIV
```

### Field Accessors

TimedeltaArray provides field accessors via `_field_accessor` at [pandas/core/arrays/timedeltas.py:93-112]():

- **`days`**: Uses `get_timedelta_days()` from `tslibs.fields`.
- **`seconds`**, **`microseconds`**, **`nanoseconds`**: Use `get_timedelta_field()` from `tslibs.fields`.

Sources: [pandas/core/arrays/timedeltas.py:93-112](), [pandas/core/arrays/timedeltas.py:178-187]()

### Arithmetic Operations

TimedeltaArray supports multiplication and division, unlike DatetimeArray:

```mermaid
graph TB
    subgraph "Multiplication Operations"
        MUL_SCALAR["__mul__(scalar)<br/>__rmul__(scalar)"]
        MUL_ARRAY["__mul__(array)"]
        MUL_IMPL["Multiply _ndarray,<br/>scale freq if present"]
    end
    
    subgraph "Division Operations"
        DIV_SCALAR["__truediv__(scalar)<br/>__floordiv__(scalar)"]
        DIV_TD["__truediv__(TimedeltaArray)<br/>returns float array"]
    end
    
    MUL_SCALAR --> MUL_IMPL
    MUL_ARRAY --> MUL_IMPL
    
    DIV_TD --> TD_DIV["Timedelta / Timedelta:<br/>returns ndarray[float64]"]
```

**Multiplication implementation** at [pandas/core/arrays/timedeltas.py:470-505]():
Scales the underlying array and the frequency metadata if present. If frequency becomes zero, it is cleared.

Sources: [pandas/core/arrays/timedeltas.py:470-505](), [pandas/core/arrays/timedeltas.py:543-651]()

## PeriodArray: Period Storage

`PeriodArray` at [pandas/core/arrays/period.py:121-1109]() stores period data as integer ordinals:

```mermaid
graph TB
    subgraph "PeriodArray Structure"
        NDARRAY["_ndarray: np.ndarray[int64]<br/>(ordinal values)"]
        DTYPE["_dtype: PeriodDtype<br/>(contains freq)"]
    end
    
    subgraph "Frequency Requirement"
        FREQ["freq: BaseOffset<br/>(required, from dtype)"]
    end
    
    subgraph "Conversion Methods"
        TODT["to_timestamp()<br/>(Period → Datetime)"]
        ASFREQ["asfreq()<br/>(change frequency)"]
    end
    
    DTYPE --> FREQ
    NDARRAY --> TODT
    NDARRAY --> ASFREQ
```

### Ordinal-Based Storage

Unlike DatetimeArray and TimedeltaArray which store temporal values directly, PeriodArray stores **ordinal integers** that represent periods at a specific frequency.

```python
# pandas/core/arrays/period.py:221-248
def __init__(self, values, dtype: Dtype | None = None, copy: bool = False) -> None:
    # ...
    if not copy:
        values = np.asarray(values, dtype="int64")
    else:
        values = np.array(values, dtype="int64", copy=copy)
    # ...
    NDArrayBacked.__init__(self, values, dtype)
```

The ordinal representation allows efficient storage and frequency conversions via `period_asfreq_arr()` from `tslibs`.

Sources: [pandas/core/arrays/period.py:121-248](), [pandas/core/arrays/period.py:162-166]()

## Resolution Management (_creso)

DatetimeArray and TimedeltaArray support multiple temporal resolutions (second, millisecond, microsecond, nanosecond) stored in the `_creso` attribute.

### Resolution Representation

```mermaid
graph LR
    subgraph "Resolution Attributes"
        NDARRAY["_ndarray<br/>dtype=datetime64[unit]<br/>or timedelta64[unit]"]
        CRESO["_creso: int<br/>NPY_DATETIMEUNIT enum"]
        UNIT["unit property: str<br/>returns 's'/'ms'/'us'/'ns'"]
    end
    
    subgraph "NPY_DATETIMEUNIT Codes"
        NPY_S["NPY_FR_s = 9"]
        NPY_MS["NPY_FR_ms = 10"]
        NPY_US["NPY_FR_us = 11"]
        NPY_FR_NS["NPY_FR_ns = 12"]
    end
    
    NDARRAY -.get_unit_from_dtype.-> CRESO
    CRESO -.npy_unit_to_abbrev.-> UNIT
```

The `_creso` attribute is set during construction via `get_unit_from_dtype()` from `tslibs`.

### Resolution Conversion with as_unit()

The `as_unit()` method converts between resolutions:

```mermaid
graph TB
    INPUT["as_unit(unit='ms', round_ok=True)"]
    
    subgraph "Conversion Steps"
        VAL["Validate unit in ['s','ms','us','ns']"]
        DTYPE["Create target dtype:<br/>np.dtype('M8[ms]')"]
        CONVERT["astype_overflowsafe():<br/>safely convert or raise"]
        NEW["Return new array with<br/>converted _ndarray"]
    end
    
    INPUT --> VAL
    VAL --> DTYPE
    DTYPE --> CONVERT
    CONVERT --> NEW
```

**`astype_overflowsafe()` behavior**:
- Converts between resolutions checking for overflow.
- If `round_ok=False`, raises if conversion loses precision (e.g., 'ns' → 's' with non-zero nanoseconds).

Sources: [pandas/core/arrays/datetimelike.py:997-1023](), [pandas/_libs/tslibs/np_datetime.pyx:58-107]()

## Array Construction and Validation

All three array types follow a common construction pattern:

```mermaid
graph TB
    subgraph "Construction Methods"
        SIMPLE["_simple_new(values, dtype, freq)<br/>(fast path, no validation)"]
        SEQ["_from_sequence(scalars, dtype, copy)<br/>(standard construction)"]
        GEN["_generate_range(start, end, periods, freq)<br/>(create regular ranges)"]
    end
    
    subgraph "Validation Steps"
        DTYPE_VAL["_validate_dtype(values, dtype)<br/>(check dtype compatibility)"]
        SCALAR_VAL["_validate_scalar(value)<br/>(validate single value)"]
        LIST_VAL["_validate_listlike(value)<br/>(validate array-like)"]
    end
    
    SEQ --> DTYPE_VAL
    GEN --> SIMPLE
    
    SCALAR_VAL --> COMPAT["_check_compatible_with(other)"]
    LIST_VAL --> COMPAT
```

### Construction Hierarchy

1. **`_simple_new()`**: Fast path that skips validation, used internally when data is already in correct format [pandas/core/arrays/datetimes.py:296-331]().
2. **`_from_sequence()`**: Standard ExtensionArray protocol for construction from scalars [pandas/core/arrays/datetimes.py:333-405]().
3. **`_generate_range()`**: Special method for creating regular date/time ranges [pandas/core/arrays/datetimes.py:408-531]().

Sources: [pandas/core/arrays/datetimes.py:296-531](), [pandas/core/arrays/timedeltas.py:208-246](), [pandas/core/arrays/period.py:254-291]()

## Arithmetic and Comparison Operations

The datetime-like arrays implement sophisticated arithmetic via the mixins:

```mermaid
graph TB
    subgraph "TimelikeOps Methods"
        ADDOFF["_add_offset(offset)<br/>(add non-Tick offset)"]
        ADDDT["_add_datetimelike_scalar()<br/>(DatetimeArray-specific)"]
    end
    
    subgraph "Comparison Methods"
        CMP["_cmp_method(other, op)<br/>(unified comparison logic)"]
        MISRES["compare_mismatched_resolutions()<br/>(handle resolution differences)"]
    end
    
    subgraph "Special Cases"
        NAT["NaT handling<br/>(always != except for !=)"]
        FREQ_PRES["Frequency preservation<br/>(Tick arithmetic only)"]
    end
    
    CMP --> MISRES
    CMP --> NAT
    ADDOFF --> FREQ_PRES
```

### Arithmetic Dispatch

Arithmetic operations are dispatched through `OpsMixin`. For Tick frequencies, the frequency metadata is preserved and scaled. For non-Tick offsets, `_add_offset` is called.

### Comparison Implementation

The `_cmp_method` at [pandas/core/arrays/datetimelike.py:968-1023]() implements comparisons:

1. Validate the comparison value.
2. Handle special case: comparison with NaT (always returns False except for `!=`).
3. Check for resolution mismatches and handle via `compare_mismatched_resolutions()`.
4. Perform comparison on int64 views for performance.

Sources: [pandas/core/arrays/datetimelike.py:968-1099]()

## Key Cython Integration Points

The datetime-like arrays rely heavily on Cython functions from `_libs.tslibs` for performance:

| Cython Module | Key Functions | Purpose |
|---------------|---------------|---------|
| `tslibs` | `get_unit_from_dtype`, `astype_overflowsafe` | Resolution management |
| `tslibs.fields` | `get_date_field`, `get_timedelta_field` | Field accessor computation |
| `tslibs.tzconversion` | `tz_convert_from_utc`, `tz_localize_to_utc` | Timezone operations |
| `tslibs.period` | `get_period_field_arr`, `period_asfreq_arr` | Period operations |
| `tslibs.np_datetime` | `compare_mismatched_resolutions` | Cross-resolution comparisons |

Sources: [pandas/core/arrays/datetimelike.py:31-58](), [pandas/core/arrays/datetimes.py:26-46](), [pandas/core/arrays/timedeltas.py:13-41](), [pandas/core/arrays/period.py:18-36]()

---

# Page: DateTime Conversion and Parsing

# DateTime Conversion and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/inference.py](asv_bench/benchmarks/inference.py)
- [pandas/_libs/tslib.pyi](pandas/_libs/tslib.pyi)
- [pandas/_libs/tslib.pyx](pandas/_libs/tslib.pyx)
- [pandas/_libs/tslibs/conversion.pxd](pandas/_libs/tslibs/conversion.pxd)
- [pandas/_libs/tslibs/conversion.pyx](pandas/_libs/tslibs/conversion.pyx)
- [pandas/_libs/tslibs/parsing.pyi](pandas/_libs/tslibs/parsing.pyi)
- [pandas/_libs/tslibs/parsing.pyx](pandas/_libs/tslibs/parsing.pyx)
- [pandas/_libs/tslibs/strptime.pxd](pandas/_libs/tslibs/strptime.pxd)
- [pandas/_libs/tslibs/strptime.pyx](pandas/_libs/tslibs/strptime.pyx)
- [pandas/core/tools/datetimes.py](pandas/core/tools/datetimes.py)
- [pandas/core/tools/numeric.py](pandas/core/tools/numeric.py)
- [pandas/core/tools/timedeltas.py](pandas/core/tools/timedeltas.py)
- [pandas/tests/indexes/datetimes/test_constructors.py](pandas/tests/indexes/datetimes/test_constructors.py)
- [pandas/tests/scalar/timestamp/test_constructors.py](pandas/tests/scalar/timestamp/test_constructors.py)
- [pandas/tests/tools/test_to_datetime.py](pandas/tests/tools/test_to_datetime.py)
- [pandas/tests/tools/test_to_numeric.py](pandas/tests/tools/test_to_numeric.py)
- [pandas/tests/tools/test_to_timedelta.py](pandas/tests/tools/test_to_timedelta.py)
- [pandas/tests/tslibs/test_array_to_datetime.py](pandas/tests/tslibs/test_array_to_datetime.py)
- [pandas/tests/tslibs/test_parsing.py](pandas/tests/tslibs/test_parsing.py)
- [pandas/tests/tslibs/test_strptime.py](pandas/tests/tslibs/test_strptime.py)

</details>



## Purpose and Scope

This page documents pandas' datetime conversion and parsing infrastructure, which transforms diverse input data (strings, numbers, datetime objects) into `DatetimeArray` objects with appropriate resolution and timezone information. For information about the resulting `DatetimeArray` and `DatetimeIndex` data structures, see [Datetime-like Arrays](4.3). For scalar types like `Timestamp`, see [Timestamp, Timedelta, and Period Scalars](4.1).

The conversion system handles:
- String parsing with explicit formats or heuristic inference.
- Numeric conversion (Unix timestamps, ordinals).
- Resolution inference (nanosecond, microsecond, second, etc.).
- Timezone localization and conversion.
- Mixed input types in a single array.

---

## High-Level API: to_datetime()

The primary entry point is `pd.to_datetime()`, defined in [pandas/core/tools/datetimes.py:734-1135](). This function accepts scalar or array-like inputs and returns `Timestamp`, `DatetimeIndex`, or `Series` depending on the input.

### Key Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `arg` | scalar, array-like, Series, DataFrame | Input data to convert |
| `format` | str, None | Strftime format string or 'ISO8601'/'mixed' |
| `unit` | str, None | Unit for numeric inputs ('s', 'ms', 'us', 'ns') |
| `origin` | str, Timestamp | Reference date for numeric conversion |
| `utc` | bool | Convert/localize to UTC |
| `errors` | 'raise', 'coerce', 'ignore' | Error handling strategy |
| `dayfirst` | bool | Interpret ambiguous dates as day-first |
| `yearfirst` | bool | Interpret ambiguous dates as year-first |
| `exact` | bool | Require exact format match (when format specified) |
| `cache` | bool | Cache unique dates to improve performance |

**Sources:** [pandas/core/tools/datetimes.py:734-1135]()

---

## Conversion Pipeline

```mermaid
graph TD
    Input["Input Data<br/>(strings, numbers, objects)"]
    CheckType{"Input Type?"}
    
    Input --> CheckType
    
    CheckType -->|"Scalar"| ScalarPath["_convert_and_box_cache<br/>or convert_listlike"]
    CheckType -->|"Array-like"| ArrayPath["_convert_listlike_datetimes"]
    CheckType -->|"DataFrame"| DictPath["_assemble_from_unit_mappings"]
    
    ArrayPath --> CheckDtype{"Already datetime<br/>dtype?"}
    CheckDtype -->|"Yes"| ShortCircuit["Return as DatetimeIndex<br/>with timezone handling"]
    CheckDtype -->|"No"| ConversionFlow
    
    ConversionFlow["Prepare for conversion"]
    ConversionFlow --> CheckFormat{"Format<br/>specified?"}
    
    CheckFormat -->|"Yes"| FormatPath["array_strptime"]
    CheckFormat -->|"ISO8601"| ISOPath["ISO8601 fast path<br/>(string_to_dts)"]
    CheckFormat -->|"mixed"| MixedPath["_attempt_DATETIME_to_string<br/>+ heuristic parsing"]
    CheckFormat -->|"No format"| HeuristicPath["array_to_datetime<br/>(heuristic parsing)"]
    
    FormatPath --> BuildDTA["objects_to_datetime64<br/>or _sequence_to_dt64"]
    ISOPath --> BuildDTA
    MixedPath --> BuildDTA
    HeuristicPath --> BuildDTA
    
    BuildDTA --> ResolutionInference["Resolution Inference<br/>(DatetimeParseState)"]
    ResolutionInference --> TZHandling["Timezone Handling<br/>(tz_localize/tz_convert)"]
    TZHandling --> Result["DatetimeArray<br/>with inferred resolution"]
    
    DictPath --> DictConv["Convert year/month/day<br/>components separately"]
    DictConv --> Result
```

**Sources:** [pandas/core/tools/datetimes.py:441-481](), [pandas/core/tools/datetimes.py:734-1135]()

---

## Resolution Inference System

Pandas automatically infers the appropriate datetime resolution (second, millisecond, microsecond, nanosecond) based on input data precision.

### DatetimeParseState Class

The `DatetimeParseState` class tracks resolution and timezone information during array conversion in the Cython layer:

```mermaid
graph TB
    subgraph "DatetimeParseState<br/>[_libs/tslibs/strptime.pxd:12-25]"
        State["State Tracking"]
        State --> Creso["creso: NPY_DATETIMEUNIT<br/>(current resolution)"]
        State --> FoundTZ["found_tz: bint<br/>(tz-aware data seen)"]
        State --> FoundNaive["found_naive: bint<br/>(tz-naive data seen)"]
        State --> TZOffsets["out_tzoffset_vals: set<br/>(distinct offsets)"]
        State --> CresoChanged["creso_ever_changed: bint"]
    end
    
    UpdateCreso["update_creso(item_reso)<br/>Upgrades resolution if needed"]
    UpdateCreso --> Rule["Rule: s < ms < us < ns<br/>Always upgrade, never downgrade"]
    
    ProcessDT["process_datetime(dt, tz, utc)<br/>Validates timezone consistency"]
    ProcessDT --> MixedCheck["Raises ValueError<br/>if mixed timezones detected"]
    
    Creso -.updates.-> UpdateCreso
    FoundTZ -.tracks.-> ProcessDT
```

### Resolution Priority

The system follows this resolution hierarchy (lower to higher precision):

1. **Second (`s`)**: Date objects, most string formats without subsecond precision.
2. **Millisecond (`ms`)**: Timestamps with 3 decimal places.
3. **Microsecond (`us`)**: Python datetime objects (default), 6 decimal places.
4. **Nanosecond (`ns`)**: Timestamps with 9 decimal places, explicit ns inputs.

**Sources:** [pandas/_libs/tslibs/strptime.pxd:12-25](), [pandas/_libs/tslib.pyx:261-428]()

---

## Format-Based Parsing

When a `format` parameter is provided, pandas uses optimized format-based parsing via `array_strptime`.

### array_strptime Function

The `array_strptime` function in [pandas/_libs/tslibs/strptime.pyx:250-450]() is the core format-based parser:

```mermaid
graph LR
    Input["String array + format"]
    Input --> CheckISO{"Is ISO8601<br/>format?"}
    
    CheckISO -->|"Yes"| FastPath["string_to_dts<br/>(C-level ISO parser)"]
    CheckISO -->|"No"| SlowPath["Python strptime<br/>with regex compilation"]
    
    FastPath --> ParseLoop["Parse each element"]
    SlowPath --> CacheRegex["Cache compiled<br/>format regex"]
    CacheRegex --> ParseLoop
    
    ParseLoop --> ExtractDTS["Extract<br/>npy_datetimestruct"]
    ExtractDTS --> ConvertInt64["Convert to int64<br/>(datetime64 value)"]
    ConvertInt64 --> InferReso["Infer resolution<br/>from format codes"]
    InferReso --> Result["datetime64 array<br/>+ inferred resolution"]
```

### ISO8601 Fast Path

The ISO8601 format detection uses a regex pattern [pandas/_libs/tslibs/strptime.pyx:93-107]():

```python
# Matches formats like:
# %Y-%m-%d
# %Y-%m-%dT%H:%M:%S
# %Y-%m-%d %H:%M:%S.%f
# %Y-%m-%d %H:%M:%S%z
```

This fast path delegates to the C-level `string_to_dts` function for significant performance gains [pandas/_libs/tslibs/strptime.pyx:110-116]().

**Sources:** [pandas/_libs/tslibs/strptime.pyx:93-116](), [pandas/_libs/tslibs/strptime.pyx:250-450]()

---

## Heuristic Parsing

Without an explicit format, pandas uses multiple parsing strategies in sequence.

### Parsing Function Hierarchy

```mermaid
graph TD
    ArrayInput["array_to_datetime<br/>[tslib.pyx:261-428]"]
    
    ArrayInput --> IterateElements["Iterate array elements"]
    IterateElements --> CheckNull{"Is null/NaT?"}
    
    CheckNull -->|"Yes"| SetNaT["Set to NaT"]
    CheckNull -->|"No"| CheckType{"Element Type?"}
    
    CheckType -->|"datetime"| ParsePyDT["parse_pydatetime<br/>Extract fields"]
    CheckType -->|"date"| PyDateConv["pydate_to_dt64<br/>Convert date object"]
    CheckType -->|"np.datetime64"| GetDT64["get_datetime64_nanos<br/>Extract value"]
    CheckType -->|"int/float"| CastUnit["cast_from_unit<br/>Apply unit conversion"]
    CheckType -->|"str"| StringParsing
    
    StringParsing["String Parsing Path"]
    StringParsing --> CheckToday{"'today' or 'now'?"}
    CheckToday -->|"Yes"| ParseTodayNow["parse_today_now<br/>Get current timestamp"]
    CheckToday -->|"No"| ConvertStr["convert_str_to_tsobject"]
    
    ConvertStr --> TryISO["Try ISO8601<br/>string_to_dts"]
    TryISO -->|"Success"| ExtractValue["Extract int64 value"]
    TryISO -->|"Fail"| TryDelimited["Try delimited date<br/>_parse_delimited_date"]
    TryDelimited -->|"Fail"| DateUtil["Fallback to dateutil.parser"]
    
    ParsePyDT --> UpdateState["Update DatetimeParseState<br/>(resolution + timezone)"]
    PyDateConv --> UpdateState
    GetDT64 --> UpdateState
    CastUnit --> UpdateState
    ExtractValue --> UpdateState
    DateUtil --> UpdateState
    ParseTodayNow --> UpdateState
    SetNaT --> UpdateState
    
    UpdateState --> NextElement{"More elements?"}
    NextElement -->|"Yes"| IterateElements
    NextElement -->|"No"| ReturnArray["Return datetime64 array<br/>+ inferred timezone"]
```

### parse_datetime_string Function

The `parse_datetime_string` function [pandas/_libs/tslibs/parsing.pyx:268-350]() handles individual string parsing:

1. **Quick rejection**: Check if string looks like a datetime using `_does_string_look_like_datetime`.
2. **Time-only detection**: Check if string is time-only format (e.g., "14:30:00").
3. **Delimited date parsing**: Try fast parsers for common formats (MM/DD/YYYY, DD/MM/YYYY, MM/YYYY) via `_parse_delimited_date` [pandas/_libs/tslibs/parsing.pyx:133-221]().
4. **dateutil fallback**: Use `dateutil.parser.parse` for complex formats.

**Sources:** [pandas/_libs/tslib.pyx:261-428](), [pandas/_libs/tslibs/parsing.pyx:133-221](), [pandas/_libs/tslibs/parsing.pyx:268-350]()

---

## Timezone Handling During Conversion

Timezone handling differs based on the `utc` parameter and input data characteristics.

### Timezone Conversion Strategies

```mermaid
graph TD
    Input["Input with TZ info"]
    Input --> CheckUTC{"utc=True?"}
    
    CheckUTC -->|"Yes"| AllToUTC["Convert all to UTC<br/>tz_localize_to_utc"]
    CheckUTC -->|"No"| CheckMixed{"Mixed TZs?"}
    
    CheckMixed -->|"Yes"| RaiseError["Raise ValueError<br/>'Mixed timezones detected'"]
    CheckMixed -->|"No, all same TZ"| PreserveTZ["Preserve original TZ"]
    CheckMixed -->|"All naive"| NoTZ["Return tz-naive"]
    
    AllToUTC --> ResultUTC["DatetimeArray<br/>dtype: datetime64[unit, UTC]"]
    PreserveTZ --> ResultTZ["DatetimeArray<br/>dtype: datetime64[unit, tz]"]
    NoTZ --> ResultNaive["DatetimeArray<br/>dtype: datetime64[unit]"]
```

### Key Implementation Details

- **Consistency**: The `DatetimeParseState` ensures that if one element is timezone-aware, all must be, or an error is raised (unless `utc=True`) [pandas/_libs/tslibs/strptime.pyx:15-30]().
- **Localization**: Localizing naive timestamps to UTC is handled by `tz_localize_to_utc_single` in the conversion layer [pandas/_libs/tslibs/conversion.pyx:76]().

**Sources:** [pandas/_libs/tslibs/strptime.pyx:15-30](), [pandas/_libs/tslibs/conversion.pyx:74-77]()

---

## Type-Specific Conversion Paths

### Numeric Input Conversion

Numeric conversion leverages `cast_from_unit_vectorized` for efficiency [pandas/_libs/tslibs/conversion.pyx:93-173]().

```mermaid
graph LR
    NumInput["Numeric Input<br/>(int, float)"]
    NumInput --> CheckUnit{"unit parameter?"}
    
    CheckUnit -->|"Specified"| CastUnit["cast_from_unit_vectorized<br/>Apply unit multiplier"]
    CheckUnit -->|"None, inferred 'ns'"| DirectNS["Treat as nanoseconds<br/>(legacy behavior)"]
    
    CastUnit --> CheckOrigin{"origin parameter?"}
    CheckOrigin -->|"'unix' (default)"| UnixEpoch["Base: 1970-01-01"]
    CheckOrigin -->|"'julian'"| JulianBase["Base: Julian day number"]
    CheckOrigin -->|"Timestamp"| CustomOrigin["Base: specified timestamp"]
    
    DirectNS --> ConvertInt64["Convert to int64"]
    UnixEpoch --> ConvertInt64
    JulianBase --> ConvertInt64
    CustomOrigin --> ConvertInt64
    
    ConvertInt64 --> CheckOverflow{"Value in<br/>valid range?"}
    CheckOverflow -->|"Yes"| ValidResult["datetime64 array"]
    CheckOverflow -->|"No"| OverflowHandle{"errors='coerce'?"}
    OverflowHandle -->|"Yes"| SetNaT["Set to NaT"]
    OverflowHandle -->|"No"| RaiseOOB["Raise OutOfBoundsDatetime"]
```

### Timedelta Conversion

The `to_timedelta` function [pandas/core/tools/timedeltas.py:18-185]() provides a similar pipeline for durations, supporting mixed unit strings (e.g., "1 days 06:05:01") and numeric inputs with units [pandas/tests/tools/test_to_timedelta.py:26-31]().

**Sources:** [pandas/_libs/tslibs/conversion.pyx:93-173](), [pandas/core/tools/timedeltas.py:18-185]()

---

## Performance Optimizations

### Caching Strategy

The `should_cache` function [pandas/core/tools/datetimes.py:156-214]() determines when to cache parsed dates based on uniqueness and array size.

- **Threshold**: Caching starts at 50 items [pandas/core/tools/datetimes.py:127]().
- **Heuristic**: For large arrays (>5000), it checks the first 500 elements. If unique share is `< 0.7`, it proceeds with caching [pandas/core/tools/datetimes.py:193-213]().

### Format Guessing

If no format is provided, pandas attempts to guess the format from the first non-null element to avoid repeated heuristic parsing for the entire array [pandas/core/tools/datetimes.py:133-153]().

**Sources:** [pandas/core/tools/datetimes.py:127-214](), [pandas/core/tools/datetimes.py:133-153]()

---

## Summary: Key Functions and Their Roles

| Function | Location | Role |
|----------|----------|------|
| `to_datetime` | [pandas/core/tools/datetimes.py:734]() | Main entry point for datetime conversion. |
| `array_to_datetime` | [pandas/_libs/tslib.pyx:261]() | Heuristic parsing of object arrays in Cython. |
| `array_strptime` | [pandas/_libs/tslibs/strptime.pyx:376]() | Format-based vectorized parsing. |
| `parse_datetime_string` | [pandas/_libs/tslibs/parsing.pyx:268]() | Individual string parsing with heuristic fallbacks. |
| `cast_from_unit_vectorized` | [pandas/_libs/tslibs/conversion.pyx:93]() | Vectorized conversion of numeric timestamps. |
| `to_timedelta` | [pandas/core/tools/timedeltas.py:18]() | Main entry point for duration conversion. |
| `should_cache` | [pandas/core/tools/datetimes.py:156]() | Decision logic for parsing cache activation. |

**Sources:** All files listed in table above.

---

# Page: Data Manipulation Operations

# Data Manipulation Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/groupby.pyi](pandas/_libs/groupby.pyi)
- [pandas/_libs/groupby.pyx](pandas/_libs/groupby.pyx)
- [pandas/core/groupby/generic.py](pandas/core/groupby/generic.py)
- [pandas/core/groupby/groupby.py](pandas/core/groupby/groupby.py)
- [pandas/core/groupby/grouper.py](pandas/core/groupby/grouper.py)
- [pandas/core/groupby/ops.py](pandas/core/groupby/ops.py)
- [pandas/core/indexing.py](pandas/core/indexing.py)
- [pandas/tests/frame/indexing/test_indexing.py](pandas/tests/frame/indexing/test_indexing.py)
- [pandas/tests/frame/indexing/test_mask.py](pandas/tests/frame/indexing/test_mask.py)
- [pandas/tests/frame/indexing/test_setitem.py](pandas/tests/frame/indexing/test_setitem.py)
- [pandas/tests/frame/indexing/test_where.py](pandas/tests/frame/indexing/test_where.py)
- [pandas/tests/frame/methods/test_clip.py](pandas/tests/frame/methods/test_clip.py)
- [pandas/tests/groupby/aggregate/test_aggregate.py](pandas/tests/groupby/aggregate/test_aggregate.py)
- [pandas/tests/groupby/test_apply.py](pandas/tests/groupby/test_apply.py)
- [pandas/tests/groupby/test_categorical.py](pandas/tests/groupby/test_categorical.py)
- [pandas/tests/groupby/test_groupby.py](pandas/tests/groupby/test_groupby.py)
- [pandas/tests/groupby/test_groupby_dropna.py](pandas/tests/groupby/test_groupby_dropna.py)
- [pandas/tests/groupby/test_grouping.py](pandas/tests/groupby/test_grouping.py)
- [pandas/tests/groupby/test_raises.py](pandas/tests/groupby/test_raises.py)
- [pandas/tests/groupby/test_reductions.py](pandas/tests/groupby/test_reductions.py)
- [pandas/tests/groupby/test_timegrouper.py](pandas/tests/groupby/test_timegrouper.py)
- [pandas/tests/groupby/transform/test_transform.py](pandas/tests/groupby/transform/test_transform.py)
- [pandas/tests/indexing/test_coercion.py](pandas/tests/indexing/test_coercion.py)
- [pandas/tests/indexing/test_iloc.py](pandas/tests/indexing/test_iloc.py)
- [pandas/tests/indexing/test_indexing.py](pandas/tests/indexing/test_indexing.py)
- [pandas/tests/indexing/test_loc.py](pandas/tests/indexing/test_loc.py)
- [pandas/tests/series/indexing/test_setitem.py](pandas/tests/series/indexing/test_setitem.py)
- [pandas/tests/series/methods/test_clip.py](pandas/tests/series/methods/test_clip.py)

</details>



Data manipulation is a core capability in pandas, providing functionality to transform, filter, combine, and aggregate data. This page provides a high-level overview of the major data manipulation subsystems, including indexing, grouping, joining, and reshaping.

## Data Manipulation Architecture

The following diagram illustrates the relationship between core data structures and the various manipulation subsystems.

```mermaid
graph TD
    subgraph "Core Data Structures"
        DataFrame["DataFrame"]
        Series["Series"]
        NDFrame["NDFrame"]
    end

    subgraph "Indexing Subsystem"
        IndexingMixin["IndexingMixin"]
        LocIndexer["_LocIndexer"]
        iLocIndexer["_iLocIndexer"]
    end

    subgraph "GroupBy Subsystem"
        BaseGroupBy["BaseGroupBy"]
        GroupBy["GroupBy"]
        BaseGrouper["BaseGrouper"]
    end

    subgraph "Merge & Reshape Subsystem"
        MergeOp["_MergeOperation"]
        Concatenator["_Concatenator"]
        PivotTable["PivotTable"]
    end

    NDFrame --> IndexingMixin
    DataFrame --> BaseGroupBy
    Series --> BaseGroupBy
    IndexingMixin --> LocIndexer
    IndexingMixin --> iLocIndexer
    BaseGroupBy --> GroupBy
    GroupBy --> BaseGrouper
    DataFrame --> MergeOp
    DataFrame --> Concatenator
```
Sources: [pandas/core/indexing.py:162-165](), [pandas/core/groupby/groupby.py:191-205](), [pandas/core/groupby/ops.py:5-7]()

---

## Indexing and Selection
Pandas provides a sophisticated indexing system for accessing and modifying data. This is primarily implemented through the `IndexingMixin` which exposes the `loc`, `iloc`, `at`, and `iat` accessors.

*   **Label-based (`loc`)**: Selection by index labels [pandas/core/indexing.py:302-305]().
*   **Position-based (`iloc`)**: Selection by integer offset [pandas/core/indexing.py:168-171]().
*   **Scalar Access (`at`, `iat`)**: Optimized paths for single-value access.

For details, see [Indexing and Selection](#5.1).

## GroupBy Operations
The GroupBy system implements the "split-apply-combine" pattern. It involves partitioning data into groups via a `BaseGrouper`, applying functions (often using optimized Cython paths in `WrappedCythonOp`), and reassembling the results.

*   **Class Hierarchy**: `SeriesGroupBy` and `DataFrameGroupBy` inherit from the base `GroupBy` class [pandas/core/groupby/generic.py:193-194](), [pandas/core/groupby/generic.py:657-658]().
*   **Optimization**: Common reductions (sum, mean, etc.) are dispatched to `libgroupby` Cython routines [pandas/core/groupby/ops.py:143-163]().

For details, see [GroupBy Operations](#5.2).

## Merge and Join Operations
Pandas supports complex relational algebra operations to combine datasets. This includes SQL-like joins, ordered merges for time-series, and simple concatenation.

*   **Merge**: Managed by the `_MergeOperation` class, supporting inner, outer, left, and right joins.
*   **Concatenation**: Handled by `concat`, which aligns data along a specified axis.
*   **Reshaping**: Operations like `pivot`, `melt`, `stack`, and `unstack` for changing data layout.

For details, see [Merge and Join Operations](#5.3).

## Core Algorithms
The library includes a suite of generic algorithms used across the codebase for data alignment and analysis.

*   **Factorization & Uniqueness**: Functions like `unique` and `factorize` [pandas/core/groupby/groupby.py:94-96]().
*   **Sorting**: Logic for sorting values and indices, often leveraging `get_group_index_sorter` [pandas/core/groupby/groupby.py:131-131]().
*   **Value Counts**: Frequency distribution calculations.

For details, see [Core Algorithms](#5.4).

## Replacement and Missing Data
Handling missing values (`NA`, `NaN`, `NaT`) is central to pandas. The system provides tools for detection, filling, and interpolation.

*   **Detection**: `isna` and `notna` utilities [pandas/core/groupby/groupby.py:87-91]().
*   **Filling**: `fillna` and `interpolate` methods.
*   **CoW Integration**: Modern pandas uses Copy-on-Write to optimize memory during replacements.

For details, see [Replacement and Missing Data Operations](#5.5).

## Window and Rolling Operations
Windowing operations allow for calculations over sliding or expanding windows of data.

*   **Rolling**: Moving window calculations via the `Rolling` class.
*   **Expanding**: Cumulative calculations that grow with the data.
*   **EWM**: Exponentially weighted moving averages and variances.

For details, see [Window and Rolling Operations](#5.6).

## Apply, Map, and Expression Evaluation
For operations not covered by built-in methods, pandas provides flexible mapping and application interfaces.

*   **Apply**: `DataFrame.apply` and `Series.apply` for row/column-wise function application.
*   **Eval/Query**: A high-performance expression evaluation engine for string-based queries.
*   **Numba JIT**: Integration for accelerating custom Python functions [pandas/core/groupby/groupby.py:132-136]().

For details, see [Apply, Map, and Expression Evaluation](#5.7).

---

## GroupBy Class Association
The following diagram bridges the natural language concepts of "Splitting" and "Applying" to the specific code entities that perform them.

```mermaid
graph LR
    subgraph "Natural Language: Split"
        S1["'Group by Column A'"]
        S2["'Group by Time'"]
    end

    subgraph "Code Entity: Grouper"
        G1["get_grouper()"]
        G2["BaseGrouper"]
        G3["BinGrouper"]
    end

    subgraph "Natural Language: Apply"
        A1["'Sum the values'"]
        A2["'Custom Function'"]
    end

    subgraph "Code Entity: Operations"
        O1["WrappedCythonOp"]
        O2["libgroupby.group_sum"]
        O3["GroupByApply"]
    end

    S1 --> G1
    S2 --> G1
    G1 --> G2
    G2 --> G3
    A1 --> O1
    O1 --> O2
    A2 --> O3
```
Sources: [pandas/core/groupby/grouper.py:71-72](), [pandas/core/groupby/ops.py:118-120](), [pandas/core/groupby/groupby.py:119-119]()

---

# Page: Indexing and Selection

# Indexing and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/core/indexers/__init__.py](pandas/core/indexers/__init__.py)
- [pandas/core/indexers/utils.py](pandas/core/indexers/utils.py)
- [pandas/core/indexes/accessors.py](pandas/core/indexes/accessors.py)
- [pandas/core/indexing.py](pandas/core/indexing.py)
- [pandas/tests/arrays/categorical/test_analytics.py](pandas/tests/arrays/categorical/test_analytics.py)
- [pandas/tests/arrays/categorical/test_api.py](pandas/tests/arrays/categorical/test_api.py)
- [pandas/tests/arrays/categorical/test_dtypes.py](pandas/tests/arrays/categorical/test_dtypes.py)
- [pandas/tests/arrays/categorical/test_indexing.py](pandas/tests/arrays/categorical/test_indexing.py)
- [pandas/tests/arrays/integer/test_reduction.py](pandas/tests/arrays/integer/test_reduction.py)
- [pandas/tests/copy_view/test_constructors.py](pandas/tests/copy_view/test_constructors.py)
- [pandas/tests/copy_view/test_indexing.py](pandas/tests/copy_view/test_indexing.py)
- [pandas/tests/frame/indexing/test_indexing.py](pandas/tests/frame/indexing/test_indexing.py)
- [pandas/tests/frame/indexing/test_mask.py](pandas/tests/frame/indexing/test_mask.py)
- [pandas/tests/frame/indexing/test_setitem.py](pandas/tests/frame/indexing/test_setitem.py)
- [pandas/tests/frame/indexing/test_where.py](pandas/tests/frame/indexing/test_where.py)
- [pandas/tests/frame/methods/test_clip.py](pandas/tests/frame/methods/test_clip.py)
- [pandas/tests/indexes/datetimes/test_indexing.py](pandas/tests/indexes/datetimes/test_indexing.py)
- [pandas/tests/indexes/timedeltas/test_indexing.py](pandas/tests/indexes/timedeltas/test_indexing.py)
- [pandas/tests/indexing/test_coercion.py](pandas/tests/indexing/test_coercion.py)
- [pandas/tests/indexing/test_iloc.py](pandas/tests/indexing/test_iloc.py)
- [pandas/tests/indexing/test_indexers.py](pandas/tests/indexing/test_indexers.py)
- [pandas/tests/indexing/test_indexing.py](pandas/tests/indexing/test_indexing.py)
- [pandas/tests/indexing/test_loc.py](pandas/tests/indexing/test_loc.py)
- [pandas/tests/series/accessors/test_cat_accessor.py](pandas/tests/series/accessors/test_cat_accessor.py)
- [pandas/tests/series/accessors/test_dt_accessor.py](pandas/tests/series/accessors/test_dt_accessor.py)
- [pandas/tests/series/indexing/test_getitem.py](pandas/tests/series/indexing/test_getitem.py)
- [pandas/tests/series/indexing/test_indexing.py](pandas/tests/series/indexing/test_indexing.py)
- [pandas/tests/series/indexing/test_setitem.py](pandas/tests/series/indexing/test_setitem.py)
- [pandas/tests/series/methods/test_clip.py](pandas/tests/series/methods/test_clip.py)

</details>



This page documents pandas' indexing and selection systems, which allow users to access and modify data in DataFrames and Series. These systems provide different ways to select data based on labels, positions, or boolean conditions, while managing memory efficiently through the BlockManager and Copy-on-Write (CoW).

## Overview

Pandas provides multiple indexing methods that serve different purposes:

1.  **Label-based indexing** - Using `.loc[]` to access data by labels.
2.  **Position-based indexing** - Using `.iloc[]` to access data by integer positions.
3.  **Fast scalar access** - Using `.at[]` and `.iat[]` for single element access.
4.  **Boolean indexing** - Using boolean arrays or Series to filter data.

These indexing methods are implemented as properties on DataFrame and Series objects, returning specialized indexer objects that handle the actual data selection and modification.

Title: Indexing User Interface to Code Entities
```mermaid
flowchart TD
    subgraph "Public API (IndexingMixin)"
        loc["obj.loc"]
        iloc["obj.iloc"]
        at["obj.at"]
        iat["obj.iat"]
        getitem["obj.__getitem__"]
    end
    
    subgraph "Indexer Classes (pandas/core/indexing.py)"
        _LocIndexer["_LocIndexer"]
        _iLocIndexer["_iLocIndexer"]
        _AtIndexer["_AtIndexer"]
        _iAtIndexer["_iAtIndexer"]
    end
    
    subgraph "Data Access Layer"
        BM["BlockManager / ArrayManager"]
        Refs["BlockValuesRefs (CoW)"]
    end
    
    loc --> _LocIndexer
    iloc --> _iLocIndexer
    at --> _AtIndexer
    iat --> _iAtIndexer
    
    _LocIndexer --> BM
    _iLocIndexer --> BM
    BM --> Refs
```
Sources: [pandas/core/indexing.py:162-168](), [pandas/core/indexing.py:302-308](), [pandas/core/indexing.py:616-622]()

## Indexing Architecture

The indexing system is built around a set of indexer classes inheriting from `_LocationIndexer`. These classes encapsulate the logic for translating user-provided keys into internal positional indexers used by the `BlockManager`.

### Indexer Hierarchy
- `_LocIndexer`: Handles label-based indexing. It uses the `Index` objects to find the positional locations of labels. [pandas/core/indexing.py:302-308]()
- `_iLocIndexer`: Handles integer position-based indexing. It bypasses label lookups and works directly with axis offsets. [pandas/core/indexing.py:162-168]()
- `_AtIndexer` / `_iAtIndexer`: Optimized for scalar access. They avoid the overhead of creating Series/DataFrame objects for the result when only a single value is requested. [pandas/core/indexing.py:616-682]()

### The Role of BlockManager
When an indexing operation occurs, the indexer interacts with the object's internal storage (`_mgr`). For DataFrames, the `BlockManager` coordinates access across multiple `Block` objects. If a selection spans multiple blocks, the manager may consolidate them or return a new manager with a subset of blocks. [pandas/core/indexing.py:124-132]()

Sources: [pandas/core/indexing.py:16-29](), [pandas/core/indexing.py:733-750]()

## Label-based Indexing (`.loc`)

The `.loc` accessor selects data based on labels. Unlike standard Python slicing, `.loc` slicing is **inclusive** of the stop element. [pandas/core/indexing.py:302-315]()

### Key Implementation Details
- **Key Validation**: `.loc` validates that keys exist in the index. If a label is missing, it raises a `KeyError`. [pandas/tests/indexing/test_loc.py:84-92]()
- **Expansion**: Setting via `.loc` with a new label can expand the DataFrame or Series. [pandas/tests/series/indexing/test_setitem.py:186-193]()
- **MultiIndex**: Supports tuple-based indexing and the `IndexSlice` utility for complex hierarchical selection. [pandas/core/indexing.py:107-158]()

Sources: [pandas/core/indexing.py:302-350](), [pandas/tests/indexing/test_loc.py:178-196]()

## Position-based Indexing (`.iloc`)

The `.iloc` accessor is purely integer-position based (0 to length-1). It follows standard Python slicing semantics (exclusive of the stop element). [pandas/core/indexing.py:168-198]()

### Behavior and Constraints
- **Bounds Checking**: Unlike `.loc`, `.iloc` raises `IndexError` if a single integer indexer is out of bounds. However, slice indexers allow out-of-bounds indexing to match NumPy behavior. [pandas/core/indexing.py:194-197]()
- **Type Handling**: `.iloc` is often used in performance-critical loops because it avoids the overhead of hash-table lookups in the `Index`. [pandas/tests/indexing/test_iloc.py:142-150]()

Sources: [pandas/core/indexing.py:168-206](), [pandas/tests/indexing/test_iloc.py:155-183]()

## Copy-on-Write (CoW) and Indexing

Starting in pandas 3.0, Copy-on-Write is the default behavior. This fundamentally changes how indexing operations interact with memory.

### Selection (Getitem)
When you take a subset (e.g., `subset = df.iloc[1:3]`), pandas creates a **shallow copy**. The `subset` shares the same underlying data buffers as `df`. The `Block` objects in the `BlockManager` track these references using `BlockValuesRefs`. [pandas/tests/copy_view/test_indexing.py:51-68]()

### Assignment (Setitem)
When you modify either the parent or the subset:
1.  Pandas checks if the underlying array has multiple references.
2.  If it does, a **lazy copy** is triggered before the modification.
3.  The reference is broken, and the modified object now owns a unique copy of the data.

Title: Copy-on-Write Data Flow during Setitem
```mermaid
sequenceDiagram
    participant User
    participant Indexer as _iLocIndexer
    participant Mgr as BlockManager
    participant Refs as BlockValuesRefs
    participant Array as NumPy/EA Array

    User->>Indexer: df.iloc[0, 0] = 10
    Indexer->>Mgr: __setitem__(key, value)
    Mgr->>Refs: has_reference()
    Note right of Refs: Checks if other objects share this buffer
    Refs-->>Mgr: True
    Mgr->>Array: copy()
    Note right of Array: Lazy copy triggered
    Mgr->>Array: update_values(10)
    Mgr->>Refs: clear_reference()
```
Sources: [pandas/tests/copy_view/test_indexing.py:95-117](), [pandas/tests/copy_view/test_constructors.py:26-43]()

## Chained Assignment and Indexing Errors

### Chained Assignment
Chained assignment (e.g., `df['A'][0] = 1`) is problematic because it involves two separate operations: `__getitem__` followed by `__setitem__`. Under CoW, this will often raise a `ChainedAssignmentError` if the first operation returns a temporary view that cannot be safely modified. [pandas/core/indexing.py:23-30]()

### Boolean Indexing
Boolean indexing (e.g., `df[df['A'] > 0]`) typically creates a copy because the resulting indices are non-contiguous, making it impossible to represent as a simple view in most cases. [pandas/tests/frame/indexing/test_indexing.py:118-135]()

Sources: [pandas/core/indexing.py:23-30](), [pandas/tests/frame/indexing/test_where.py:179-197]()

## Utility Modules

### `pandas.core.indexers`
This module provides internal utilities for processing indexers:
- `check_array_indexer`: Validates that an array-like indexer is compatible with the target axis. [pandas/core/indexing.py:70-75]()
- `is_scalar_indexer`: Determines if a key will result in a scalar return value. [pandas/core/indexing.py:73-75]()
- `length_of_indexer`: Calculates the number of elements an indexer will select. [pandas/core/indexing.py:74-75]()

Sources: [pandas/core/indexing.py:70-75](), [pandas/core/indexers/utils.py:1-50]() (referenced via import)

## Performance Summary

| Accessor | Access Type | Logic Complexity | Best Use Case |
| :--- | :--- | :--- | :--- |
| `.at` | Label Scalar | Lowest | Single value lookup/update by label |
| `.iat` | Position Scalar | Lowest | Single value lookup/update by position |
| `.loc` | Label | Medium | Label-based slicing and boolean selection |
| `.iloc` | Position | Low | Position-based slicing and integer indexing |
| `__getitem__` | Mixed | High | Column selection or quick row slicing |

Sources: [pandas/core/indexing.py:168-206](), [pandas/core/indexing.py:302-350](), [pandas/core/indexing.py:616-682]()

---

# Page: GroupBy Operations

# GroupBy Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/groupby.pyi](pandas/_libs/groupby.pyi)
- [pandas/_libs/groupby.pyx](pandas/_libs/groupby.pyx)
- [pandas/core/groupby/generic.py](pandas/core/groupby/generic.py)
- [pandas/core/groupby/groupby.py](pandas/core/groupby/groupby.py)
- [pandas/core/groupby/grouper.py](pandas/core/groupby/grouper.py)
- [pandas/core/groupby/ops.py](pandas/core/groupby/ops.py)
- [pandas/core/resample.py](pandas/core/resample.py)
- [pandas/tests/frame/methods/test_asfreq.py](pandas/tests/frame/methods/test_asfreq.py)
- [pandas/tests/groupby/aggregate/test_aggregate.py](pandas/tests/groupby/aggregate/test_aggregate.py)
- [pandas/tests/groupby/aggregate/test_numba.py](pandas/tests/groupby/aggregate/test_numba.py)
- [pandas/tests/groupby/aggregate/test_other.py](pandas/tests/groupby/aggregate/test_other.py)
- [pandas/tests/groupby/conftest.py](pandas/tests/groupby/conftest.py)
- [pandas/tests/groupby/test_apply.py](pandas/tests/groupby/test_apply.py)
- [pandas/tests/groupby/test_categorical.py](pandas/tests/groupby/test_categorical.py)
- [pandas/tests/groupby/test_groupby.py](pandas/tests/groupby/test_groupby.py)
- [pandas/tests/groupby/test_groupby_dropna.py](pandas/tests/groupby/test_groupby_dropna.py)
- [pandas/tests/groupby/test_grouping.py](pandas/tests/groupby/test_grouping.py)
- [pandas/tests/groupby/test_numba.py](pandas/tests/groupby/test_numba.py)
- [pandas/tests/groupby/test_raises.py](pandas/tests/groupby/test_raises.py)
- [pandas/tests/groupby/test_reductions.py](pandas/tests/groupby/test_reductions.py)
- [pandas/tests/groupby/test_timegrouper.py](pandas/tests/groupby/test_timegrouper.py)
- [pandas/tests/groupby/transform/test_numba.py](pandas/tests/groupby/transform/test_numba.py)
- [pandas/tests/groupby/transform/test_transform.py](pandas/tests/groupby/transform/test_transform.py)
- [pandas/tests/indexes/datetimes/methods/test_to_period.py](pandas/tests/indexes/datetimes/methods/test_to_period.py)
- [pandas/tests/indexes/datetimes/test_date_range.py](pandas/tests/indexes/datetimes/test_date_range.py)
- [pandas/tests/indexes/datetimes/test_datetime.py](pandas/tests/indexes/datetimes/test_datetime.py)
- [pandas/tests/resample/test_base.py](pandas/tests/resample/test_base.py)
- [pandas/tests/resample/test_datetime_index.py](pandas/tests/resample/test_datetime_index.py)
- [pandas/tests/resample/test_period_index.py](pandas/tests/resample/test_period_index.py)
- [pandas/tests/resample/test_resample_api.py](pandas/tests/resample/test_resample_api.py)
- [pandas/tests/resample/test_resampler_grouper.py](pandas/tests/resample/test_resampler_grouper.py)
- [pandas/tests/resample/test_time_grouper.py](pandas/tests/resample/test_time_grouper.py)
- [pandas/tests/window/test_numba.py](pandas/tests/window/test_numba.py)
- [pandas/tests/window/test_online.py](pandas/tests/window/test_online.py)

</details>



## Purpose and Scope

This document describes the GroupBy system in pandas, which implements the **split-apply-combine** pattern for data aggregation and transformation. GroupBy operations divide a DataFrame or Series into groups based on one or more keys, apply a function to each group, and combine the results. This page covers the class hierarchy, grouping mechanics, operation dispatch, optimized Cython paths, and Numba integration.

For indexing and selection operations, see [5.1](). For merge and join operations, see [5.3](). For core algorithms like `unique` and `factorize`, see [5.4]().

---

## Architecture Overview

The GroupBy system consists of multiple layers: user-facing API classes, internal grouping machinery, operation dispatch logic, and Cython-optimized implementations.

```mermaid
graph TB
    subgraph "User API Layer"
        GB["GroupBy (base class)"]
        SGB["SeriesGroupBy"]
        DFGB["DataFrameGroupBy"]
    end
    
    subgraph "Grouping Layer"
        Grouper["Grouper (user-facing)"]
        Grouping["Grouping (single key)"]
        BaseGrouper["BaseGrouper (internal)"]
        BinGrouper["BinGrouper (resampling)"]
    end
    
    subgraph "Operation Dispatch"
        WrappedCythonOp["WrappedCythonOp"]
        GroupByApply["GroupByApply"]
        NumbaExec["numba.executor"]
    end
    
    subgraph "Cython Layer"
        libgroupby["_libs.groupby (Cython functions)"]
    end
    
    GB --> SGB
    GB --> DFGB
    
    GB --> BaseGrouper
    BaseGrouper --> Grouping
    Grouper --> Grouping
    BaseGrouper <|-- BinGrouper
    
    GB --> WrappedCythonOp
    GB --> GroupByApply
    GB --> NumbaExec
    
    WrappedCythonOp --> libgroupby
    BaseGrouper --> libgroupby
```

**Sources:** [pandas/core/groupby/groupby.py:1-8](), [pandas/core/groupby/generic.py:1-7](), [pandas/core/groupby/ops.py:1-7](), [pandas/core/groupby/grouper.py:1-4]()

---

## Core Class Hierarchy

The GroupBy class hierarchy separates common functionality from Series/DataFrame-specific operations. `BaseGroupBy` provides the core interface, while `GroupBy` contains the logic for split-apply-combine.

```mermaid
classDiagram
    class BaseGroupBy {
        +_grouper: BaseGrouper
        +obj: NDFrame
        +keys: _KeysArgType
        +level: IndexLabel
        +as_index: bool
        +sort: bool
        +group_keys: bool
        +observed: bool
        +dropna: bool
        +groups: dict
        +indices: dict
        +ngroups: int
        +__iter__()
        +get_group(name)
        +pipe(func)
    }
    
    class GroupBy {
        +aggregate(func)
        +transform(func)
        +apply(func)
        +filter(func)
        +_python_apply_general()
        +_concat_objects()
        +plot: GroupByPlot
    }
    
    class SeriesGroupBy {
        +_wrap_agged_manager()
        +_get_data_to_aggregate()
        +nlargest()
        +nsmallest()
        +value_counts()
    }
    
    class DataFrameGroupBy {
        +_wrap_agged_manager()
        +_get_data_to_aggregate()
        +corrwith()
        +boxplot()
    }
    
    BaseGroupBy <|-- GroupBy
    GroupBy <|-- SeriesGroupBy
    GroupBy <|-- DataFrameGroupBy
```

**Key Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `BaseGroupBy` | [pandas/core/groupby/groupby.py:191-443]() | Abstract base providing iteration, group access, and properties like `groups` and `indices`. |
| `GroupBy` | [pandas/core/groupby/groupby.py:447-2215]() | Core implementation of split-apply-combine operations including `agg`, `transform`, and `apply`. |
| `SeriesGroupBy` | [pandas/core/groupby/generic.py:193-925]() | Series-specific aggregation and specialized methods like `nlargest`. |
| `DataFrameGroupBy` | [pandas/core/groupby/generic.py:928-1936]() | DataFrame-specific multi-column operations and selection logic. |
| `Resampler` | [pandas/core/resample.py:118-1113]() | Specialization of `BaseGroupBy` for time-series resampling using `BinGrouper`. |

**Sources:** [pandas/core/groupby/groupby.py:191-447](), [pandas/core/groupby/generic.py:193-928](), [pandas/core/resample.py:118-137]()

---

## Internal Grouping Machinery

Grouping is managed by `BaseGrouper`, which holds one or more `Grouping` objects. Each `Grouping` represents a single key (column, index level, or array).

### Grouping and BaseGrouper

| Method/Attribute | Purpose | Location |
|------------------|---------|----------|
| `BaseGrouper.ngroups` | Returns the total number of unique groups. | [pandas/core/groupby/ops.py:603-605]() |
| `BaseGrouper.get_iterator()` | Yields (group_key, subsetted_data) during iteration. | [pandas/core/groupby/ops.py:615-627]() |
| `BaseGrouper._cython_operation()` | Dispatches to optimized Cython code for reductions/transforms. | [pandas/core/groupby/ops.py:777-830]() |
| `Grouping.codes` | Integer array representing group membership for each row. | [pandas/core/groupby/grouper.py:734-738]() |
| `get_grouper()` | Factory function that parses keys and levels into a `BaseGrouper`. | [pandas/core/groupby/grouper.py:827-1018]() |

### TimeGrouper and Resampling
`TimeGrouper` (a subclass of `Grouper`) handles frequency-based grouping. When `resample()` is called, it creates a `BinGrouper` which uses pre-defined bins rather than unique values.

**Sources:** [pandas/core/groupby/ops.py:572-615](), [pandas/core/groupby/grouper.py:71-131](), [pandas/core/resample.py:58-59]()

---

## Aggregation and Dispatch

Aggregation reduces groups to a single value per group. The dispatch logic prioritizes Cython and Numba over pure Python.

### The WrappedCythonOp Dispatcher
`WrappedCythonOp` manages the mapping between high-level pandas operations (e.g., "mean") and low-level Cython implementations in `pandas/_libs.groupby`.

```mermaid
graph TB
    GB["GroupBy.sum()"] --> CyOp["WrappedCythonOp(kind='aggregate', how='sum')"]
    CyOp --> GetFunc["_get_cython_function()"]
    GetFunc --> lib["libgroupby.group_sum"]
    
    subgraph "libgroupby implementations"
        group_sum["group_sum"]
        group_mean["group_mean"]
        group_median["group_median_float64"]
        group_var["group_var"]
        group_ohlc["group_ohlc"]
    end
    
    lib --> group_sum
```

| Operation | Cython Function | Arity | Location |
|-----------|-----------------|-------|----------|
| `sum` | `group_sum` | 1 | [pandas/core/groupby/ops.py:147]() |
| `mean` | `group_mean` | 1 | [pandas/core/groupby/ops.py:153]() |
| `median` | `group_median_float64` | 1 | [pandas/_libs/groupby.pyx:191-261]() |
| `ohlc` | `group_ohlc` | 4 | [pandas/core/groupby/ops.py:162]() |
| `rank` | `group_rank` | 1 | [pandas/core/groupby/ops.py:169]() |

**Sources:** [pandas/core/groupby/ops.py:118-171](), [pandas/_libs/groupby.pyx:191-261]()

---

## Numba-Accelerated Paths

Pandas supports JIT-compiled GroupBy operations using Numba for both aggregations and transforms.

```mermaid
graph LR
    User["gb.agg(func, engine='numba')"] --> GB["GroupBy._aggregate_with_numba()"]
    GB --> Numba_["numba_.generate_numba_agg_func()"]
    Numba_ --> Exec["executor.execute()"]
    Exec --> JIT["Numba JIT Engine"]
```

- **Aggregations**: `_aggregate_with_numba` generates a kernel that iterates over group indices and applies the Numba-jitted function. [pandas/core/groupby/groupby.py:1594-1627]()
- **Transforms**: `_transform_with_numba` provides similar acceleration for operations returning original-sized arrays. [pandas/core/groupby/groupby.py:1865-1898]()

**Sources:** [pandas/core/groupby/groupby.py:1594-1627](), [pandas/core/groupby/numba_.py:1-50]()

---

## Split-Apply-Combine Implementation

### Split Phase
Handled by `BaseGrouper` and `DataSplitter`. It computes the `group_index` and `indexer` (sorting indices by group).
- `get_group_index_sorter`: Computes the sorting order to group data contiguously. [pandas/core/sorting.py:71]()

### Apply Phase
- **General Apply**: `_python_apply_general` iterates over groups and calls the provided function. [pandas/core/groupby/groupby.py:1154-1212]()
- **Optimized Reductions**: `_cython_agg_general` bypasses iteration for supported operations. [pandas/core/groupby/groupby.py:1652-1712]()

### Combine Phase
- **Aggregation**: `_wrap_aggregated_output` constructs the final Index (from unique group keys) and associates the aggregated values. [pandas/core/groupby/groupby.py:1714-1778]()
- **Transformation**: `_wrap_transformed_output` ensures the result is re-ordered to match the original input index. [pandas/core/groupby/groupby.py:1900-1940]()

**Sources:** [pandas/core/groupby/groupby.py:1154-1212](), [pandas/core/groupby/groupby.py:1652-1778](), [pandas/core/groupby/ops.py:67-73]()

---

## Categorical Grouping

Grouping by `Categorical` data allows for "unobserved" groups.
- `observed=False`: Includes categories that do not appear in the data in the result (filled with NA/0). [pandas/core/groupby/groupby.py:201]()
- `recode_for_groupby`: Optimizes categorical grouping by handling unused categories. [pandas/core/groupby/categorical.py:42]()

**Sources:** [pandas/core/groupby/groupby.py:191-203](), [pandas/core/groupby/categorical.py:1-42]()

---

## Technical Details: Cython Median

The `group_median_float64` implementation in Cython demonstrates the complexity of group-wise operations. It uses a custom `groupsort_indexer` to organize data and `kth_smallest_c` (Quickselect) to find medians without a full sort of each group.

| Step | Logic | Location |
|------|-------|----------|
| 1. Sort | `groupsort_indexer(labels, ngroups)` | [pandas/_libs/groupby.pyx:221]() |
| 2. Take | `take_2d_axis1_float64_float64` to align data | [pandas/_libs/groupby.pyx:227]() |
| 3. Calc | `median_linear_mask` per group | [pandas/_libs/groupby.pyx:244]() |

**Sources:** [pandas/_libs/groupby.pyx:191-261]()

---

# Page: Merge and Join Operations

# Merge and Join Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/algos.pyi](pandas/_libs/algos.pyi)
- [pandas/_libs/algos.pyx](pandas/_libs/algos.pyx)
- [pandas/_libs/algos_common_helper.pxi.in](pandas/_libs/algos_common_helper.pxi.in)
- [pandas/_libs/algos_take_helper.pxi.in](pandas/_libs/algos_take_helper.pxi.in)
- [pandas/_libs/hashing.pyx](pandas/_libs/hashing.pyx)
- [pandas/_libs/internals.pyi](pandas/_libs/internals.pyi)
- [pandas/_libs/internals.pyx](pandas/_libs/internals.pyx)
- [pandas/_libs/join.pyx](pandas/_libs/join.pyx)
- [pandas/core/internals/concat.py](pandas/core/internals/concat.py)
- [pandas/core/reshape/concat.py](pandas/core/reshape/concat.py)
- [pandas/core/reshape/encoding.py](pandas/core/reshape/encoding.py)
- [pandas/core/reshape/melt.py](pandas/core/reshape/melt.py)
- [pandas/core/reshape/merge.py](pandas/core/reshape/merge.py)
- [pandas/core/reshape/pivot.py](pandas/core/reshape/pivot.py)
- [pandas/core/reshape/reshape.py](pandas/core/reshape/reshape.py)
- [pandas/tests/frame/methods/test_cov_corr.py](pandas/tests/frame/methods/test_cov_corr.py)
- [pandas/tests/frame/methods/test_dropna.py](pandas/tests/frame/methods/test_dropna.py)
- [pandas/tests/frame/methods/test_join.py](pandas/tests/frame/methods/test_join.py)
- [pandas/tests/frame/test_stack_unstack.py](pandas/tests/frame/test_stack_unstack.py)
- [pandas/tests/groupby/test_libgroupby.py](pandas/tests/groupby/test_libgroupby.py)
- [pandas/tests/reshape/concat/test_concat.py](pandas/tests/reshape/concat/test_concat.py)
- [pandas/tests/reshape/merge/test_join.py](pandas/tests/reshape/merge/test_join.py)
- [pandas/tests/reshape/merge/test_merge.py](pandas/tests/reshape/merge/test_merge.py)
- [pandas/tests/reshape/merge/test_merge_asof.py](pandas/tests/reshape/merge/test_merge_asof.py)
- [pandas/tests/reshape/merge/test_multi.py](pandas/tests/reshape/merge/test_multi.py)
- [pandas/tests/reshape/test_from_dummies.py](pandas/tests/reshape/test_from_dummies.py)
- [pandas/tests/reshape/test_get_dummies.py](pandas/tests/reshape/test_get_dummies.py)
- [pandas/tests/reshape/test_melt.py](pandas/tests/reshape/test_melt.py)
- [pandas/tests/reshape/test_pivot.py](pandas/tests/reshape/test_pivot.py)
- [pandas/tests/reshape/test_union_categoricals.py](pandas/tests/reshape/test_union_categoricals.py)
- [pandas/tests/series/methods/test_dropna.py](pandas/tests/series/methods/test_dropna.py)

</details>



This document describes pandas' SQL-style merge and join operations, which combine DataFrames and Series based on common columns or indices. It also covers concatenation internals and reshaping operations like pivot, melt, and stack/unstack.

## Overview

Pandas provides three primary merge functions and the `DataFrame.join()` method for combining datasets:

- **`merge()`**: SQL-style joins on columns or indices with support for inner, outer, left, right, cross, and anti joins. [pandas/core/reshape/merge.py:147-161]()
- **`merge_ordered()`**: Merge for ordered data (typically time series) with optional group-wise operations. [pandas/core/reshape/merge.py:513-535]()
- **`merge_asof()`**: Merge on nearest key values rather than exact matches, useful for time-based alignment. [pandas/core/reshape/merge.py:657-695]()
- **`concat()`**: Concatenate pandas objects along a particular axis (0/index or 1/columns). [pandas/core/reshape/concat.py:158-170]()
- **`DataFrame.join()`**: Convenience method for index-based joins with suffix handling.

All merge operations are coordinated by the internal `_MergeOperation` class. [pandas/core/reshape/merge.py:938]()

**Sources:** [pandas/core/reshape/merge.py:1-938](), [pandas/core/reshape/concat.py:1-170]()

## Public API and Internal Entity Mapping

The following diagram maps high-level user functions to the internal classes and Cython engines that execute the operations.

```mermaid
graph TB
    subgraph "Public API (Natural Language Space)"
        merge_api["merge()"]
        concat_api["concat()"]
        asof_api["merge_asof()"]
        pivot_api["pivot_table()"]
    end

    subgraph "Code Entity Space (Implementation)"
        MergeOp["class _MergeOperation<br/>pandas/core/reshape/merge.py"]
        AsOfOp["class _AsOfMerge<br/>pandas/core/reshape/merge.py"]
        ConcatManager["concatenate_managers()<br/>pandas/core/internals/concat.py"]
        Unstacker["class _Unstacker<br/>pandas/core/reshape/reshape.py"]
        LibJoin["pandas/_libs/join.pyx<br/>(Cython Engines)"]
    end

    merge_api --> MergeOp
    asof_api --> AsOfOp
    concat_api --> ConcatManager
    pivot_api --> Unstacker
    MergeOp --> LibJoin
    AsOfOp --> LibJoin
```

**Sources:** [pandas/core/reshape/merge.py:147](), [pandas/core/reshape/merge.py:938](), [pandas/core/reshape/merge.py:1631](), [pandas/core/internals/concat.py:61](), [pandas/core/reshape/reshape.py:74](), [pandas/core/reshape/pivot.py:59]()

## Merge Architecture

The `_MergeOperation` class manages the lifecycle of a merge. [pandas/core/reshape/merge.py:938-1038]()

### Join Types and Dispatch
Pandas supports several join types via the `how` parameter:
- **`inner`**: Intersection of keys.
- **`outer`**: Union of keys.
- **`left`**: Keys from the left object.
- **`right`**: Keys from the right object.
- **`cross`**: Cartesian product. [pandas/core/reshape/merge.py:402]()
- **`left_anti` / `right_anti`**: Keys in one object but not the other. [pandas/core/reshape/merge.py:1063-1066]()

### The _MergeOperation Pipeline
1. **Validation**: Checks if `left_on` and `right_on` lengths match. [pandas/core/reshape/merge.py:1330-1340]()
2. **Key Extraction**: Extracts arrays from columns or indices. [pandas/core/reshape/merge.py:1385]()
3. **Factorization**: Uses `_factorize_keys` to convert keys into integer codes for the join engine. [pandas/core/reshape/merge.py:1990]()
4. **Indexer Generation**: Calls Cython functions in `pandas._libs.join` (e.g., `inner_join`, `left_outer_join`) to find matching row positions. [pandas/core/reshape/merge.py:1490-1530]()
5. **Reindexing**: Uses the generated indexers to create the result DataFrame. [pandas/core/reshape/merge.py:1081]()

**Sources:** [pandas/core/reshape/merge.py:938-1530]()

## Concatenation Internals

The `concat` function combines objects along an axis. [pandas/core/reshape/concat.py:158]()

### BlockManager Concatenation
At the internal level, `concat` delegates to `concatenate_managers`. [pandas/core/internals/concat.py:61]()
- **Horizontal (axis=1)**: Managers are concatenated by aligning blocks side-by-side. [pandas/core/internals/concat.py:89]()
- **Vertical (axis=0)**: Blocks of the same dtype are merged into single larger blocks using `np.concatenate` or `concat_compat`. [pandas/core/internals/concat.py:133-136]()

### Fastpath Optimization
If all managers are homogeneous (single block, same dtype like `float64`), pandas uses `_concat_homogeneous_fastpath` to bypass complex join logic and perform a direct NumPy concatenation. [pandas/core/internals/concat.py:204-220]()

**Sources:** [pandas/core/reshape/concat.py:158-170](), [pandas/core/internals/concat.py:61-220]()

## Reshaping Operations

### Pivot and Unstack
`pivot_table` aggregates data and reshapes it. [pandas/core/reshape/pivot.py:59]() Internally, unstacking is handled by the `_Unstacker` class. [pandas/core/reshape/reshape.py:74]()

```mermaid
graph LR
    subgraph "Unstacking Logic"
        input["MultiIndex Series/DF"]
        indexer["_indexer_and_to_sort<br/>pandas/core/reshape/reshape.py:183"]
        selector["_make_selectors<br/>pandas/core/reshape/reshape.py:236"]
        result["Reshaped DataFrame"]
    end

    input --> indexer
    indexer --> selector
    selector --> result
```

- **`_indexer_and_to_sort`**: Computes the permutation needed to move levels from index to columns. [pandas/core/reshape/reshape.py:183-204]()
- **Performance Warning**: Pandas warns if the resulting product of levels exceeds `int32` limits, which can happen in sparse unstacking. [pandas/core/reshape/reshape.py:171-178]()

### Melt and Stack
- **`melt`**: Converts a "wide" DataFrame to "long" format by unpivoting columns into `variable` and `value`. [pandas/core/reshape/melt.py:45]()
- **`stack`**: Compresses a level in the DataFrame columns to the index. [pandas/tests/frame/test_stack_unstack.py:34-38]()

**Sources:** [pandas/core/reshape/reshape.py:74-236](), [pandas/core/reshape/pivot.py:59-72](), [pandas/core/reshape/melt.py:45-178]()

## Key Validation and Matching

### Validation Modes
The `validate` parameter in `merge` ensures relationship integrity: [pandas/core/reshape/merge.py:160]()
- **`1:1`**: Checks if join keys are unique in both left and right. [pandas/core/reshape/merge.py:1550]()
- **`1:m`**: Checks if join keys are unique in the left object. [pandas/core/reshape/merge.py:1555]()
- **`m:1`**: Checks if join keys are unique in the right object. [pandas/core/reshape/merge.py:1560]()

### Hash-Based Joins
Pandas uses specialized factorizers for different dtypes (e.g., `Int64Factorizer`, `ObjectFactorizer`) to map keys to integers. [pandas/core/reshape/merge.py:111-127]() These integer codes are then passed to Cython join routines that use hash tables for $O(N)$ performance. [pandas/_libs/algos.pyx:147-155]()

**Sources:** [pandas/core/reshape/merge.py:111-160](), [pandas/core/reshape/merge.py:1550-1560](), [pandas/_libs/algos.pyx:147-155]()

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/join_merge.py](asv_bench/benchmarks/join_merge.py)
- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [doc/source/whatsnew/v3.0.2.rst](doc/source/whatsnew/v3.0.2.rst)
- [pandas/_libs/hashtable.pxd](pandas/_libs/hashtable.pxd)
- [pandas/_libs/hashtable.pyi](pandas/_libs/hashtable.pyi)
- [pandas/_libs/hashtable.pyx](pandas/_libs/hashtable.pyx)
- [pandas/_libs/hashtable_class_helper.pxi.in](pandas/_libs/hashtable_class_helper.pxi.in)
- [pandas/_libs/hashtable_func_helper.pxi.in](pandas/_libs/hashtable_func_helper.pxi.in)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/array_algos/masked_reductions.py](pandas/core/array_algos/masked_reductions.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/col.py](pandas/core/col.py)
- [pandas/core/methods/selectn.py](pandas/core/methods/selectn.py)
- [pandas/core/nanops.py](pandas/core/nanops.py)
- [pandas/core/sorting.py](pandas/core/sorting.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/extension/base/dim2.py](pandas/tests/extension/base/dim2.py)
- [pandas/tests/extension/base/missing.py](pandas/tests/extension/base/missing.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/frame/methods/test_nlargest.py](pandas/tests/frame/methods/test_nlargest.py)
- [pandas/tests/frame/methods/test_sort_values.py](pandas/tests/frame/methods/test_sort_values.py)
- [pandas/tests/frame/methods/test_to_dict_of_blocks.py](pandas/tests/frame/methods/test_to_dict_of_blocks.py)
- [pandas/tests/frame/test_reductions.py](pandas/tests/frame/test_reductions.py)
- [pandas/tests/libs/test_hashtable.py](pandas/tests/libs/test_hashtable.py)
- [pandas/tests/reductions/test_reductions.py](pandas/tests/reductions/test_reductions.py)
- [pandas/tests/reductions/test_stat_reductions.py](pandas/tests/reductions/test_stat_reductions.py)
- [pandas/tests/series/methods/test_case_when.py](pandas/tests/series/methods/test_case_when.py)
- [pandas/tests/series/methods/test_nlargest.py](pandas/tests/series/methods/test_nlargest.py)
- [pandas/tests/series/test_reductions.py](pandas/tests/series/test_reductions.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)
- [pandas/tests/test_col.py](pandas/tests/test_col.py)
- [pandas/tests/test_expressions.py](pandas/tests/test_expressions.py)
- [pandas/tests/test_nanops.py](pandas/tests/test_nanops.py)
- [pandas/tests/window/test_rolling_functions.py](pandas/tests/window/test_rolling_functions.py)
- [pandas/tests/window/test_rolling_quantile.py](pandas/tests/window/test_rolling_quantile.py)
- [pandas/tests/window/test_rolling_skew_kurt.py](pandas/tests/window/test_rolling_skew_kurt.py)
- [pandas/util/_tester.py](pandas/util/_tester.py)
- [scripts/run_stubtest.py](scripts/run_stubtest.py)

</details>



## Purpose and Scope

This document covers the core algorithmic functions in pandas that provide fundamental data manipulation operations such as finding unique values, factorizing categorical data, counting values, and ranking. These algorithms form the computational backbone for many higher-level pandas operations including grouping, indexing, and statistical computations.

For information about GroupBy operations that use these algorithms, see [GroupBy Operations](#5.2). For indexing operations that leverage these algorithms, see [Indexing and Selection](#5.1). For data replacement operations, see [Core Algorithms](#5.4).

## Architecture Overview

The Core Algorithms system provides a two-tier dispatch mechanism: first to ExtensionArray methods (if applicable), then to optimized Cython hashtable implementations for standard NumPy arrays.

### Algorithm Dispatch Architecture

```mermaid
graph TB
    subgraph "Public API (pandas/core/algorithms.py)"
        UNIQUE["unique()"]
        FACTORIZE["factorize()"]
        ISIN["isin()"]
        VALUE_COUNTS["value_counts_internal()"]
        DUPLICATED["duplicated()"]
        MODE["mode()"]
        RANK["rank()"]
    end
    
    subgraph "Dispatch Layer"
        CHECK_TYPE["Check array type"]
        EA_PATH["ExtensionArray path"]
        NP_PATH["NumPy array path"]
    end
    
    subgraph "ExtensionArray Methods (pandas/core/arrays/base.py)"
        EA_UNIQUE["ExtensionArray.unique()"]
        EA_FACTORIZE["ExtensionArray.factorize()"]
        EA_ISIN["ExtensionArray.isin()"]
        EA_MODE["ExtensionArray._mode()"]
    end
    
    subgraph "Hashtable Path (Cython Layer)"
        ENSURE_DATA["_ensure_data()"]
        GET_HT["_get_hashtable_algo()"]
        HASHTABLE["HashTable instance"]
        HT_METHODS["unique() / factorize() / value_count()"]
        RECONSTRUCT["_reconstruct_data()"]
    end
    
    UNIQUE --> CHECK_TYPE
    FACTORIZE --> CHECK_TYPE
    ISIN --> CHECK_TYPE
    MODE --> CHECK_TYPE
    
    CHECK_TYPE -->|"ExtensionDtype"| EA_PATH
    CHECK_TYPE -->|"np.ndarray"| NP_PATH
    
    EA_PATH --> EA_UNIQUE
    EA_PATH --> EA_FACTORIZE
    EA_PATH --> EA_ISIN
    EA_PATH --> EA_MODE
    
    NP_PATH --> ENSURE_DATA
    ENSURE_DATA --> GET_HT
    GET_HT --> HASHTABLE
    HASHTABLE --> HT_METHODS
    HT_METHODS --> RECONSTRUCT
    
    VALUE_COUNTS --> ENSURE_DATA
    DUPLICATED --> ENSURE_DATA
    RANK --> ENSURE_DATA
```

**Key Dispatch Points:**

1. **ExtensionArray Dispatch**: Functions like `unique()` and `factorize()` check if the input is an `ABCExtensionArray` and delegate to the array's own implementation [pandas/core/algorithms.py:463-465]().
2. **Hashtable Dispatch**: For NumPy arrays, `_get_hashtable_algo()` selects the appropriate typed hashtable based on dtype [pandas/core/algorithms.py:274-291]().
3. **Type Reconstruction**: After Cython operations, `_reconstruct_data()` converts results back to the original dtype [pandas/core/algorithms.py:192-226]().

**Sources:** [pandas/core/algorithms.py:114-318](), [pandas/core/arrays/base.py:62-77]()

## Type Coercion and Data Preparation

### `_ensure_data()` Function

The `_ensure_data()` function converts input arrays into the proper format for low-level Cython routines. It handles various dtype conversions to ensure compatibility with hashtable implementations [pandas/core/algorithms.py:112-187]().

**Type Conversions:**

| Input Type | Output Type | Conversion Logic |
|------------|-------------|------------------|
| `int8/16/32` | `int64` | Standard integer promotion |
| `uint8/16/32` | `uint64` | Unsigned integer promotion |
| `bool` | `uint8` | Boolean to unsigned byte via `.view("uint8")` |
| `datetime64/timedelta64` | `int64` (i8) | View as int64 |
| `Categorical` | `int64` codes | Extract codes array [pandas/core/algorithms.py:150-154]() |
| `BaseMaskedArray` | Underlying data or `object` | Extract `._data` if no NAs, else object array [pandas/core/algorithms.py:141-148]() |
| `object` | `object` | Ensure object dtype via `ensure_object` |
| `float16/float128` | `float64` | Promote unsupported float types [pandas/core/algorithms.py:167-174]() |

**Sources:** [pandas/core/algorithms.py:112-187]()

### `_reconstruct_data()` Function

After processing, `_reconstruct_data()` reverses the type coercion to return results in the original dtype [pandas/core/algorithms.py:190-223]().

```mermaid
graph LR
    INPUT["Input:<br/>values, dtype, original"] --> CHECK_EA["Check if<br/>ExtensionArray"]
    CHECK_EA -->|"Yes, same dtype"| RETURN_AS_IS["Return as-is"]
    CHECK_EA -->|"No"| CHECK_DTYPE["Check if<br/>ExtensionDtype"]
    CHECK_DTYPE -->|"Yes"| CONSTRUCT["dtype.construct_array_type()<br/>._from_sequence()"]
    CHECK_DTYPE -->|"No"| ASTYPE["values.astype(dtype)"]
    CONSTRUCT --> OUTPUT["Output:<br/>Reconstructed Array"]
    ASTYPE --> OUTPUT
    RETURN_AS_IS --> OUTPUT
```

**Sources:** [pandas/core/algorithms.py:190-223]()

### Hashtable Selection

The `_get_hashtable_algo()` function selects the appropriate hashtable class from `pandas._libs.hashtable` based on dtype [pandas/core/algorithms.py:256-314]().

**Hashtable Mapping:**

| Dtype | HashTable Class |
|-------|----------------|
| `int8/16/32/64` | `Int{8,16,32,64}HashTable` |
| `uint8/16/32/64` | `UInt{8,16,32,64}HashTable` |
| `float32/64` | `Float{32,64}HashTable` |
| `complex64/128` | `Complex{64,128}HashTable` |
| `object` (strings) | `StringHashTable` |
| `object` (other) | `PyObjectHashTable` |

**Sources:** [pandas/core/algorithms.py:256-314]()

## Core Algorithm Functions

### `unique()` - Extract Unique Values

The `unique()` function returns unique values in order of appearance [pandas/core/algorithms.py:321-434]().

**Dispatch Logic:**

```mermaid
graph TB
    UNIQUE_START["unique(values)"]
    UNIQUE_START --> ENSURE_AL["_ensure_arraylike(values)"]
    
    ENSURE_AL --> CHECK_DTYPE["Check dtype"]
    
    CHECK_DTYPE -->|"ExtensionDtype"| EA_UNIQUE["values.unique()"]
    CHECK_DTYPE -->|"ABCIndex"| IDX_UNIQUE["values.unique()"]
    CHECK_DTYPE -->|"np.ndarray"| UNIQUE_WITH_MASK["unique_with_mask(values)"]
    
    UNIQUE_WITH_MASK --> GET_HT["_get_hashtable_algo(values)"]
    GET_HT --> CREATE_TABLE["table = hashtable(len(values))"]
    CREATE_TABLE --> COMPUTE["uniques = table.unique(values)"]
    COMPUTE --> RECONSTRUCT_U["_reconstruct_data(uniques, original.dtype)"]
    
    EA_UNIQUE --> RETURN["Return unique values"]
    IDX_UNIQUE --> RETURN
    RECONSTRUCT_U --> RETURN
```

**ExtensionArray Integration:**
- `Categorical.unique()` returns unique categories preserving categorical ordering [pandas/core/arrays/categorical.py:1411-1452]().
- `ExtensionArray.unique()` is an abstract method that subclasses must implement for efficiency [pandas/core/arrays/base.py:1115-1147]().

**Sources:** [pandas/core/algorithms.py:321-434](), [pandas/core/arrays/base.py:1115-1147](), [pandas/core/arrays/categorical.py:1411-1452]()

### `factorize()` - Encode as Categorical

The `factorize()` function encodes array values as an enumerated type with integer codes and unique values [pandas/core/algorithms.py:652-838]().

**Processing Flow:**

```mermaid
graph TB
    FACT_START["factorize(values, sort, use_na_sentinel)"]
    FACT_START --> CHECK_PANDAS["Check if Index/Series"]
    
    CHECK_PANDAS -->|"Yes"| DISPATCH["values.factorize(sort, use_na_sentinel)"]
    CHECK_PANDAS -->|"No"| ENSURE["_ensure_arraylike(values)"]
    
    ENSURE --> CHECK_DTA["Check if DateTime/Timedelta with freq"]
    CHECK_DTA -->|"Yes"| DTA_FAST["values.factorize(sort)<br/>(fast path)"]
    
    CHECK_DTA -->|"No"| CHECK_EA["Check if ExtensionArray"]
    CHECK_EA -->|"Yes"| EA_FACT["values.factorize(use_na_sentinel)"]
    CHECK_EA -->|"No"| NP_FACT["factorize_array(values, use_na_sentinel)"]
    
    NP_FACT --> GET_HT2["_get_hashtable_algo(values)"]
    GET_HT2 --> FACT_IMPL["table.factorize(values, na_sentinel=-1)"]
    FACT_IMPL --> CODES_UNIQUES["codes, uniques"]
    
    CODES_UNIQUES --> CHECK_SORT["sort == True?"]
    CHECK_SORT -->|"Yes"| SAFE_SORT["safe_sort(uniques, codes)"]
    CHECK_SORT -->|"No"| RECONSTRUCT_F["_reconstruct_data(uniques)"]
    SAFE_SORT --> RECONSTRUCT_F
```

**Key Parameters:**
- **`use_na_sentinel`**: When `True`, missing values are encoded as `-1`. When `False`, missing values get their own unique code and appear in uniques [pandas/core/algorithms.py:666-670]().
- **`sort`**: When `True`, uniques are sorted and codes are shuffled [pandas/core/algorithms.py:821-831]().

**Sources:** [pandas/core/algorithms.py:652-838](), [pandas/core/arrays/categorical.py:1368-1409](), [pandas/core/arrays/base.py:1263-1336]()

### `isin()` - Check Membership

The `isin()` function returns a boolean array indicating whether each element of `comps` is contained in `values` [pandas/core/algorithms.py:493-588]().

**Algorithm Selection:**
- For large arrays (`len(comps) > 1,000,000`) with small value sets (`len(values) <= 26`) and non-object dtype, NumPy's `isin()` is preferred [pandas/core/algorithms.py:565-579]().
- Otherwise, hashtable-based `ismember()` provides O(1) lookups [pandas/core/algorithms.py:582-587]().

**Sources:** [pandas/core/algorithms.py:493-588](), [pandas/core/arrays/interval.py:1417-1436](), [pandas/core/arrays/categorical.py:2352-2408]()

### `value_counts()` - Count Unique Values

The `value_counts_internal()` function returns a Series with counts of unique values, sorted by frequency [pandas/core/algorithms.py:860-989](). It dispatches to `value_counts_arraylike` which uses `hashtable.value_count` [pandas/core/algorithms.py:917-951]().

**Sources:** [pandas/core/algorithms.py:860-989]()

### `rank()` - Rank Values

The `rank()` function assigns ranks to array values with configurable tie-breaking methods [pandas/core/algorithms.py:1042-1099](). It dispatches to `algos.rank_1d` or `algos.rank_2d` from `pandas._libs.algos` [pandas/core/algorithms.py:1088-1097]().

**Sources:** [pandas/core/algorithms.py:1042-1099](), [pandas/core/arrays/base.py:963-1013]()

## NA-Aware Reductions (nanops)

The `pandas.core.nanops` module provides NA-aware reductions (sum, mean, var, etc.) that can handle missing values.

### Bottleneck Integration
Pandas integrates with the `bottleneck` library for accelerated reductions when available [pandas/core/nanops.py:57-70](). The `bottleneck_switch` decorator manages the dispatch between bottleneck and native pandas/numpy implementations [pandas/core/nanops.py:103-156]().

**Reduction Dispatch Logic:**
1. Check if `skipna` is True.
2. Check if bottleneck is installed and enabled via `compute.use_bottleneck` [pandas/core/nanops.py:62-69]().
3. Verify the dtype is supported by bottleneck (excludes datetime64, Period, and ExtensionArrays) [pandas/core/nanops.py:159-176]().
4. If all conditions met, call bottleneck; otherwise, use the internal `alt` function.

**Sources:** [pandas/core/nanops.py:1-156](), [pandas/core/nanops.py:159-176]()

## Deferred Column Operations (col/Expression API)

The `pandas.col` module (Expression API) allows for deferred column operations, enabling symbolic representation of column-based computations.

**Key Components:**
- **`Expression`**: Represents a deferred computation tree.
- **Dispatch**: Operations on `Expression` objects return new `Expression` trees rather than immediate results.

**Sources:** [pandas/core/col.py]() (referenced in purpose), [pandas/tests/test_col.py]()

## Performance Characteristics

| Operation | Implementation | Complexity |
|-----------|----------------|------------|
| `unique` | HashTable | O(n) |
| `factorize` | HashTable | O(n) |
| `isin` | HashTable / NumPy | O(n + m) |
| `rank` | Sorting | O(n log n) |
| `value_counts` | HashTable | O(n) |

**Sources:** [pandas/core/algorithms.py:1-1400](), [pandas/core/nanops.py:1-500]()

---

# Page: Replacement and Missing Data Operations

# Replacement and Missing Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_libs/missing.pxd](pandas/_libs/missing.pxd)
- [pandas/_libs/missing.pyi](pandas/_libs/missing.pyi)
- [pandas/_libs/missing.pyx](pandas/_libs/missing.pyx)
- [pandas/core/array_algos/replace.py](pandas/core/array_algos/replace.py)
- [pandas/core/dtypes/missing.py](pandas/core/dtypes/missing.py)
- [pandas/core/missing.py](pandas/core/missing.py)
- [pandas/tests/arrays/boolean/test_comparison.py](pandas/tests/arrays/boolean/test_comparison.py)
- [pandas/tests/arrays/boolean/test_reduction.py](pandas/tests/arrays/boolean/test_reduction.py)
- [pandas/tests/arrays/floating/conftest.py](pandas/tests/arrays/floating/conftest.py)
- [pandas/tests/arrays/integer/conftest.py](pandas/tests/arrays/integer/conftest.py)
- [pandas/tests/copy_view/test_interp_fillna.py](pandas/tests/copy_view/test_interp_fillna.py)
- [pandas/tests/dtypes/test_missing.py](pandas/tests/dtypes/test_missing.py)
- [pandas/tests/frame/methods/test_compare.py](pandas/tests/frame/methods/test_compare.py)
- [pandas/tests/frame/methods/test_fillna.py](pandas/tests/frame/methods/test_fillna.py)
- [pandas/tests/frame/methods/test_interpolate.py](pandas/tests/frame/methods/test_interpolate.py)
- [pandas/tests/frame/methods/test_replace.py](pandas/tests/frame/methods/test_replace.py)
- [pandas/tests/scalar/test_na_scalar.py](pandas/tests/scalar/test_na_scalar.py)
- [pandas/tests/series/methods/test_equals.py](pandas/tests/series/methods/test_equals.py)
- [pandas/tests/series/methods/test_fillna.py](pandas/tests/series/methods/test_fillna.py)
- [pandas/tests/series/methods/test_interpolate.py](pandas/tests/series/methods/test_interpolate.py)
- [pandas/tests/series/methods/test_replace.py](pandas/tests/series/methods/test_replace.py)

</details>



This page documents pandas' operations for replacing values and handling missing data in DataFrame and Series objects. It covers the `replace()`, `fillna()`, `interpolate()`, and conditional operations like `where()` and `mask()`, along with their internal implementations involving type coercion, the Block system, and Copy-on-Write (CoW) semantics.

## Overview of Missing Data and Replacement

Pandas uses several scalars to represent missing data depending on the context: `np.nan` for float, `None` or `pd.NA` for object/masked dtypes, and `NaT` for datetimelike data [pandas/core/dtypes/missing.py:100-105]().

```mermaid
flowchart TD
    subgraph "Detection (isna/notna)"
        A["Input Object"] --> B{"is_scalar?"}
        B -- "Yes" --> C["libmissing.checknull()"]
        B -- "No" --> D["_isna_array()"]
        D --> E{"Dtype?"}
        E -- "ExtensionArray" --> F["EA.isna()"]
        E -- "Numpy Float" --> G["np.isnan()"]
        E -- "Datetime/Timedelta" --> H["view('i8') == iNaT"]
    end

    subgraph "Action Methods"
        I["replace()"]
        J["fillna() / ffill() / bfill()"]
        K["interpolate()"]
    end

    C --> I
    F --> J
    G --> K
```
Sources: [pandas/core/dtypes/missing.py:180-220](), [pandas/core/dtypes/missing.py:223-257]().

## The Replacement Pipeline (`replace`)

The `replace()` method is the primary interface for value substitution. It dispatches from the high-level `NDFrame` methods down to specialized array algorithms.

### Logic Flow and Regex Handling
When `replace` is called, pandas determines if the operation should use regular expressions via `should_use_regex` [pandas/core/array_algos/replace.py:32-43](). If applicable, it dispatches to `compare_or_regex_search` to generate a boolean mask of matches [pandas/core/array_algos/replace.py:46-65]().

```mermaid
flowchart TB
    subgraph "Code Entity Space: Replacement Dispatch"
        direction TB
        M1["NDFrame.replace\n(pandas/core/generic.py)"]
        M2["BlockManager.replace\n(pandas/core/internals/managers.py)"]
        M3["Block.replace\n(pandas/core/internals/blocks.py)"]
        M4["compare_or_regex_search\n(pandas/core/array_algos/replace.py)"]
        M5["replace_regex\n(pandas/core/array_algos/replace.py)"]

        M1 --> M2
        M2 --> M3
        M3 --> M4
        M4 -- "regex=True" --> M5
    end
```
Sources: [pandas/core/array_algos/replace.py:46-113](), [pandas/core/array_algos/replace.py:116-160]().

## Missing Data Operations (`fillna` and `interpolate`)

### Filling Logic
`fillna` supports filling with a scalar `value` or a `method` ('ffill'/'bfill'). Internally, methods are normalized using `clean_fill_method` [pandas/core/missing.py:173-194]().

### Interpolation Dispatch
`interpolate` is more complex, dispatching to different backends based on the `method` parameter [pandas/core/missing.py:199-218]():
*   **NumPy Methods:** 'linear', 'time', 'index', 'values' (dispatched to `np.interp`).
*   **SciPy Methods:** 'nearest', 'spline', 'polynomial', etc. (dispatched via `_interpolate_scipy_wrapper`).

```mermaid
flowchart TD
    subgraph "Interpolation Dispatch Chain"
        A["Series/Frame.interpolate(method)"] --> B{"Method Type?"}
        B -- "NP_METHODS" --> C["numpy.interp path"]
        B -- "SP_METHODS" --> D["scipy.interpolate path"]
        C --> E["In-place or Copy"]
        D --> E
    end
```
Sources: [pandas/core/missing.py:199-237](), [pandas/tests/frame/methods/test_interpolate.py:15-50]().

## Interaction with Block System and CoW

Replacement and filling operations are heavily influenced by the `BlockManager` and Copy-on-Write (CoW) semantics introduced in pandas 3.0.

### Block Splitting and Type Coercion
If a replacement value cannot be held by the current Block's dtype (e.g., replacing an integer with a string in a numeric block), the block must be split or cast to `object` [pandas/tests/frame/methods/test_fillna.py:94-106]().

### Copy-on-Write (CoW) Semantics
Under CoW, operations like `fillna(inplace=True)` only modify the underlying array if there are no other references to that data [pandas/tests/copy_view/test_interp_fillna.py:187-197]().

| Operation | CoW Behavior | Implementation Detail |
| :--- | :--- | :--- |
| `fillna(inplace=True)` | Triggers copy if references exist | Uses `_mgr._has_no_reference(0)` check [pandas/tests/copy_view/test_interp_fillna.py:65-78]() |
| `replace(inplace=True)` | Triggers copy if references exist | Ensures `shares_memory` is False if a copy was needed [pandas/tests/copy_view/test_interp_fillna.py:206-214]() |
| `interpolate()` | Always returns a copy unless `inplace=True` | Non-inplace always creates new arrays [pandas/tests/copy_view/test_interp_fillna.py:18-30]() |

Sources: [pandas/tests/copy_view/test_interp_fillna.py:17-52](), [pandas/tests/copy_view/test_interp_fillna.py:162-185]().

## Low-level Missing Value Utilities

The core logic for missing value detection resides in `pandas/_libs/missing.pyx` and is exposed via `pandas/core/dtypes/missing.py`.

*   **`checknull(val)`**: Cythonized check for `None`, `NaN`, `NaT`, and `pd.NA` [pandas/_libs/missing.pyx:140-171]().
*   **`isnaobj(arr)`**: Optimized loop for checking nulls in object-dtype arrays [pandas/_libs/missing.pyx:183-220]().
*   **`mask_missing(arr, value)`**: Generates a boolean mask where `arr` equals `value`, handling dtype-specific NA logic (e.g., Arrow/Masked dtypes) [pandas/core/missing.py:78-120]().

### Masked Array Reductions
For `BaseMaskedArray` subclasses (like `IntegerArray`), reductions often skip NAs by default using the internal `_mask` attribute [pandas/core/missing.py:96-108]().

Sources: [pandas/_libs/missing.pyx:140-220](), [pandas/core/missing.py:78-154]().

---

# Page: Window and Rolling Operations

# Window and Rolling Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/whatsnew/v1.4.2.rst](doc/source/whatsnew/v1.4.2.rst)
- [pandas/_libs/algos.pxd](pandas/_libs/algos.pxd)
- [pandas/_libs/window/aggregations.pyx](pandas/_libs/window/aggregations.pyx)
- [pandas/_libs/window/indexers.pyi](pandas/_libs/window/indexers.pyi)
- [pandas/_libs/window/indexers.pyx](pandas/_libs/window/indexers.pyx)
- [pandas/_testing/compat.py](pandas/_testing/compat.py)
- [pandas/core/groupby/indexing.py](pandas/core/groupby/indexing.py)
- [pandas/core/indexers/objects.py](pandas/core/indexers/objects.py)
- [pandas/core/sample.py](pandas/core/sample.py)
- [pandas/core/window/ewm.py](pandas/core/window/ewm.py)
- [pandas/core/window/expanding.py](pandas/core/window/expanding.py)
- [pandas/core/window/rolling.py](pandas/core/window/rolling.py)
- [pandas/tests/frame/methods/test_sample.py](pandas/tests/frame/methods/test_sample.py)
- [pandas/tests/groupby/aggregate/test_numba.py](pandas/tests/groupby/aggregate/test_numba.py)
- [pandas/tests/groupby/conftest.py](pandas/tests/groupby/conftest.py)
- [pandas/tests/groupby/test_indexing.py](pandas/tests/groupby/test_indexing.py)
- [pandas/tests/groupby/test_numba.py](pandas/tests/groupby/test_numba.py)
- [pandas/tests/groupby/transform/test_numba.py](pandas/tests/groupby/transform/test_numba.py)
- [pandas/tests/resample/test_timedelta.py](pandas/tests/resample/test_timedelta.py)
- [pandas/tests/window/test_api.py](pandas/tests/window/test_api.py)
- [pandas/tests/window/test_base_indexer.py](pandas/tests/window/test_base_indexer.py)
- [pandas/tests/window/test_ewm.py](pandas/tests/window/test_ewm.py)
- [pandas/tests/window/test_expanding.py](pandas/tests/window/test_expanding.py)
- [pandas/tests/window/test_groupby.py](pandas/tests/window/test_groupby.py)
- [pandas/tests/window/test_numba.py](pandas/tests/window/test_numba.py)
- [pandas/tests/window/test_online.py](pandas/tests/window/test_online.py)
- [pandas/tests/window/test_pairwise.py](pandas/tests/window/test_pairwise.py)
- [pandas/tests/window/test_rolling.py](pandas/tests/window/test_rolling.py)
- [pandas/tests/window/test_timeseries_window.py](pandas/tests/window/test_timeseries_window.py)
- [pandas/tests/window/test_win_type.py](pandas/tests/window/test_win_type.py)

</details>



The window operations subsystem in pandas provides a generic infrastructure for performing rolling, expanding, and exponentially weighted moving (EWM) calculations. Similar to the `GroupBy` architecture, it follows a split-apply-combine pattern where data is partitioned into windows (fixed or variable) before applying aggregations.

## System Architecture and Class Hierarchy

Window operations are centered around the `BaseWindow` class, which provides the common utilities for managing the underlying data and windowing parameters.

### Key Classes
- **`BaseWindow`**: The base class for all windowing objects. It handles validation of parameters like `min_periods`, `center`, and `closed` [pandas/core/window/rolling.py:116-161]().
- **`Rolling`**: Supports moving window calculations. It can handle fixed integer offsets or variable time-based windows [pandas/core/window/rolling.py:609]().
- **`Expanding`**: A special case of rolling where the window starts at the beginning of the time series and encompasses all data up to the current point [pandas/core/expanding.py:43]().
- **`ExponentialMovingWindow` (EWM)**: Provides exponentially weighted calculations using decay factors like `span`, `com` (center of mass), `halflife`, or `alpha` [pandas/core/window/ewm.py:127]().

### Natural Language to Code Entity Map: Windowing Concepts

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Window Definition** | `BaseIndexer` | [pandas/core/indexers/objects.py:21]() |
| **Rolling Logic** | `Rolling` | [pandas/core/window/rolling.py:609]() |
| **Expanding Logic** | `Expanding` | [pandas/core/window/expanding.py:43]() |
| **Exponential Decay** | `ExponentialMovingWindow` | [pandas/core/window/ewm.py:127]() |
| **Aggregation Layer** | `pandas._libs.window.aggregations` | [pandas/_libs/window/aggregations.pyx:1]() |

Sources: [pandas/core/window/rolling.py:116-609](), [pandas/core/window/expanding.py:43-131](), [pandas/core/window/ewm.py:127-160]().

## Window Indexing and Bounds

Window boundaries are determined by `Indexer` objects. Every window operation calls `_get_window_indexer` to retrieve a strategy for calculating the start and end indices of each window.

### Indexer Types
- **`FixedWindowIndexer`**: Used when `window` is an integer. It creates windows of a constant number of observations [pandas/core/indexers/objects.py:108]().
- **`VariableWindowIndexer`**: Used for non-uniform data, typically time-series with a frequency offset [pandas/core/indexers/objects.py:158]().
- **`BaseIndexer`**: An abstract base class that users can subclass to implement custom windowing logic by overriding `get_window_bounds` [pandas/core/indexers/objects.py:21-83]().

### Data Flow: Bounds Calculation

```mermaid
graph TD
    A["Rolling/Expanding Object"] --> B["_get_window_indexer()"]
    B --> C["BaseIndexer Subclass"]
    C --> D["get_window_bounds()"]
    D --> E["start_indices (ndarray)"]
    D --> F["end_indices (ndarray)"]
    E & F --> G["Cython/Numba Aggregation Engine"]
```

Sources: [pandas/core/indexers/objects.py:21-168](), [pandas/core/window/rolling.py:205-219]().

## Aggregation Engines

Pandas supports multiple backends for window aggregations to balance performance and flexibility.

### 1. Cython Layer
Most standard aggregations (e.g., `sum`, `mean`, `var`) are implemented in Cython for high performance. These routines often use **Kahan summation** to minimize floating-point errors during rolling subtractions/additions [pandas/_libs/window/aggregations.pyx:102-142]().
- **`roll_sum`**: Implements a rolling sum using `add_sum` and `remove_sum` to update the window state in $O(1)$ per step if the window is monotonic [pandas/_libs/window/aggregations.pyx:143-195]().
- **`roll_mean`**: Calculates the mean while tracking observations (`nobs`) and potential negative values [pandas/_libs/window/aggregations.pyx:202-223]().

### 2. Numba JIT Engine
For User Defined Functions (UDFs) via `.apply()`, or when `engine='numba'` is specified, pandas uses Numba to compile Python functions into machine code.
- **`generate_numba_apply_func`**: Generates a JIT-compiled version of a Python function to iterate over windows [pandas/core/window/numba_.py:83]().
- **Table Method**: Numba allows for "table" mode, where the aggregation is performed over the entire DataFrame at once rather than column-by-column [pandas/core/window/rolling.py:197-198]().

### 3. Online Algorithms
The `EWM` class supports "online" calculations via `EWM.mean(method='table', engine='numba')`. This allows for updating the moving average as new data arrives without recomputing the entire history [pandas/core/window/online.py:40-43]().

Sources: [pandas/_libs/window/aggregations.pyx:83-223](), [pandas/core/window/rolling.py:197-204](), [pandas/core/window/ewm.py:40-43]().

## Integration with GroupBy

Window operations can be applied to grouped data using `df.groupby(...).rolling(...)`. This returns a `BaseWindowGroupby` object.

- **`GroupbyIndexer`**: This indexer ensures that windows do not cross group boundaries. It maps the original indices to group-specific slices [pandas/core/indexers/objects.py:284]().
- **Execution**: The operation effectively performs a rolling calculation per group and then concatenates the results, preserving the `MultiIndex` (Group Key + Original Index) [pandas/tests/window/test_groupby.py:104-113]().

### Code Entity Interaction: GroupBy Rolling

```mermaid
sequenceDiagram
    participant U as User Code
    participant G as GroupBy
    participant R as RollingGroupby
    participant I as GroupbyIndexer
    participant C as Cython Engine

    U->>G: df.groupby('A')
    G->>R: .rolling(window=2)
    R->>I: get_window_bounds()
    I-->>R: start/end bounds (group-aware)
    R->>C: roll_sum(values, start, end)
    C-->>U: MultiIndexed Result
```

Sources: [pandas/core/window/rolling.py:1000-1100](), [pandas/core/indexers/objects.py:284-320](), [pandas/tests/window/test_groupby.py:58-75]().

## Exponential Moving Windows (EWM)

EWM operations differ from standard rolling windows because they don't have a fixed size; instead, they apply weights that decay exponentially.

- **Decay Parameters**: The `get_center_of_mass` utility converts `span`, `halflife`, or `alpha` into a common `com` (center of mass) value used by the underlying algorithms [pandas/core/window/ewm.py:63-93]().
- **Adjustment**: The `adjust` parameter controls whether to divide by a decaying adjustment factor to account for the relative weighting in early periods [pandas/core/window/ewm.py:168-182]().
- **Time-aware EWM**: If `times` is provided, the decay is calculated based on the actual duration between observations rather than their integer position [pandas/core/window/ewm.py:96-123]().

Sources: [pandas/core/window/ewm.py:63-123](), [pandas/core/window/ewm.py:168-182]().

---

# Page: Apply, Map, and Expression Evaluation

# Apply, Map, and Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/core/apply.py](pandas/core/apply.py)
- [pandas/core/computation/align.py](pandas/core/computation/align.py)
- [pandas/core/computation/eval.py](pandas/core/computation/eval.py)
- [pandas/core/computation/expr.py](pandas/core/computation/expr.py)
- [pandas/core/computation/ops.py](pandas/core/computation/ops.py)
- [pandas/core/computation/pytables.py](pandas/core/computation/pytables.py)
- [pandas/core/computation/scope.py](pandas/core/computation/scope.py)
- [pandas/tests/apply/test_frame_apply.py](pandas/tests/apply/test_frame_apply.py)
- [pandas/tests/apply/test_frame_transform.py](pandas/tests/apply/test_frame_transform.py)
- [pandas/tests/apply/test_invalid_arg.py](pandas/tests/apply/test_invalid_arg.py)
- [pandas/tests/apply/test_series_apply.py](pandas/tests/apply/test_series_apply.py)
- [pandas/tests/computation/test_eval.py](pandas/tests/computation/test_eval.py)
- [pandas/tests/frame/test_query_eval.py](pandas/tests/frame/test_query_eval.py)
- [pandas/tests/series/methods/test_map.py](pandas/tests/series/methods/test_map.py)

</details>



This page documents the internal architecture of pandas' data transformation and expression evaluation systems. It covers the high-level dispatching for `apply` and `map` methods, Numba-accelerated execution paths, and the internal engine for evaluating string-based expressions via `eval` and `query`.

## 1. Apply and Map Infrastructure

The `apply` and `map` methods provide a unified interface for executing functions over pandas objects. While `map` is generally element-wise, `apply` can operate on either rows/columns (for DataFrames) or elements (for Series).

### 1.1 Dispatching Logic
When `DataFrame.apply` or `Series.apply` is called, pandas dispatches the operation to specialized classes defined in `pandas/core/apply.py`. These classes manage the iteration logic, result aggregation, and type inference.

*   **`FrameApply`**: Base class for DataFrame apply operations [pandas/core/apply.py:187-210]().
    *   **`FrameRowApply`**: Handles `axis=0` (applying a function to each column).
    *   **`FrameColumnApply`**: Handles `axis=1` (applying a function to each row).
*   **`SeriesApply`**: Handles `Series.apply`. It manages the `by_row` parameter which determines if the function is applied element-wise or to the Series as a whole [pandas/core/apply.py:730-745]().

### 1.2 Execution Engines
Pandas supports multiple backends for executing these operations:
1.  **Python Engine**: The default engine that iterates using standard Python loops or optimized Cython routines.
2.  **Numba Engine**: Provides JIT compilation for user-defined functions. It uses `generate_apply_looper` to create a compiled loop that avoids Python overhead [pandas/core/apply.py:41-47]().
3.  **BaseExecutionEngine**: An abstract base class that defines the interface for different execution backends [pandas/core/apply.py:83-184]().

### Data Flow: Apply Dispatch
The following diagram shows how a call to `apply` is routed through the internal dispatch classes.

```mermaid
graph TD
    subgraph "Public API"
        DF_APP["DataFrame.apply()"]
        SER_APP["Series.apply()"]
    end

    subgraph "Dispatch Layer (pandas/core/apply.py)"
        F_APP_FUNC["frame_apply()"]
        S_APP_CLASS["SeriesApply"]
        
        RECON["reconstruct_func()"]
    end

    subgraph "Execution Engines"
        PY_ENG["Python Engine (Default)"]
        NUMBA_ENG["Numba Engine (JIT)"]
    end

    DF_APP --> F_APP_FUNC
    SER_APP --> S_APP_CLASS
    F_APP_FUNC --> RECON
    F_APP_FUNC --> PY_ENG
    F_APP_FUNC --> NUMBA_ENG
    S_APP_CLASS --> PY_ENG
```
**Sources:** [pandas/core/apply.py:82-210](), [pandas/core/apply.py:730-750]()

---

## 2. Expression Evaluation Engine

The `pd.eval()` function and `DataFrame.query()` method allow for evaluating string expressions. This system parses strings into an Abstract Syntax Tree (AST), optimizes the tree, and executes it using either `numexpr` or a pure Python backend.

### 2.1 The Expression Tree (ops.py, expr.py)
The evaluation process begins by parsing the string into `Term` and `Op` objects:
*   **`Term`**: Represents a variable or a constant in the expression. It resolves names against the provided scope [pandas/core/computation/ops.py:80-127]().
*   **`Op`**: Represents an operator (arithmetic, comparison, or boolean). It holds references to its operands [pandas/core/computation/ops.py:215-237]().
*   **`BinOp` / `UnaryOp`**: Specialized operators for binary and unary actions [pandas/core/computation/ops.py:355-380]().

### 2.2 Scope and Resolution
The `Scope` class (defined in `pandas/core/computation/scope.py`) manages the environment where variables are resolved. It tracks local and global variables, as well as the `@` prefix for referring to variables in the calling context [pandas/core/computation/expr.py:99-122]().

### 2.3 Evaluation Pipeline
1.  **Tokenization**: The string is broken into tokens using `tokenize_string` [pandas/core/computation/parsing.py]().
2.  **Parsing**: `PandasExprVisitor` (or `PythonExprVisitor`) traverses the AST and converts it into a tree of `Op` and `Term` objects [pandas/core/computation/expr.py:750-800]().
3.  **Alignment**: Before execution, terms are aligned using `align_terms` to ensure DataFrames and Series have matching indices [pandas/core/computation/align.py:152-177]().
4.  **Execution**: The final tree is evaluated by an `Engine` [pandas/core/computation/engines.py]().

### Expression System Architecture
This diagram maps the natural language components of an expression to the code entities that process them.

```mermaid
graph LR
    subgraph "Input Space"
        EXPR_STR["'A + @B > 5'"]
    end

    subgraph "Parsing (expr.py)"
        PARSER["Expr()"]
        VISITOR["PandasExprVisitor"]
    end

    subgraph "Logical Entities (ops.py)"
        OP_GT["BinOp ('>')"]
        OP_ADD["BinOp ('+')"]
        TERM_A["Term ('A')"]
        TERM_B["Term ('B', is_local=True)"]
    end

    subgraph "Environment (scope.py)"
        SCOPE["Scope"]
        RESOLVE["Scope.resolve()"]
    end

    EXPR_STR --> PARSER
    PARSER --> VISITOR
    VISITOR --> OP_GT
    OP_GT --> OP_ADD
    OP_ADD --> TERM_A
    OP_ADD --> TERM_B
    TERM_A --> RESOLVE
    TERM_B --> RESOLVE
    RESOLVE --> SCOPE
```
**Sources:** [pandas/core/computation/expr.py:25-47](), [pandas/core/computation/ops.py:80-127](), [pandas/core/computation/eval.py:179-200]()

---

## 3. Specialized Evaluation Contexts

### 3.1 PyTables Querying
Pandas uses a modified version of the expression engine to generate queries for HDF5 files via PyTables.
*   **`PyTablesScope`**: Extends `Scope` to include "queryables" (columns available in the HDF5 table) [pandas/core/computation/pytables.py:54-69]().
*   **`PyTablesExprVisitor`**: Generates string conditions that PyTables can execute natively instead of pulling all data into memory [pandas/core/computation/pytables.py:560-580]().

### 3.2 The `pandas.col` Expression API
The `pandas.col` API allows for deferred column operations, often used in conjunction with future DataFrame interfaces. It utilizes the same `ops.py` infrastructure but delays execution until the expression is bound to a specific DataFrame.

---

## 4. Summary of Key Functions and Classes

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `eval` | `pandas/core/computation/eval.py` | Top-level entry point for string evaluation [pandas/core/computation/eval.py:179](). |
| `Term` | `pandas/core/computation/ops.py` | Represents a leaf node (variable/constant) in an expression tree [pandas/core/computation/ops.py:80](). |
| `BinOp` | `pandas/core/computation/ops.py` | Represents a binary operation between two nodes [pandas/core/computation/ops.py:355](). |
| `Scope` | `pandas/core/computation/scope.py` | Manages variable resolution and namespaces. |
| `align_terms` | `pandas/core/computation/align.py` | Ensures all pandas objects in an expression are aligned by index [pandas/core/computation/align.py:152](). |
| `frame_apply` | `pandas/core/apply.py` | Factory function for creating DataFrame apply handlers [pandas/core/apply.py:187](). |

**Sources:** [pandas/core/computation/eval.py:1-190](), [pandas/core/apply.py:1-210](), [pandas/core/computation/ops.py:1-300](), [pandas/core/computation/align.py:1-177]().

---

# Page: Input and Output

# Input and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/user_guide/io.rst](doc/source/user_guide/io.rst)
- [doc/source/whatsnew/v3.1.0.rst](doc/source/whatsnew/v3.1.0.rst)
- [pandas/io/_util.py](pandas/io/_util.py)
- [pandas/io/excel/_base.py](pandas/io/excel/_base.py)
- [pandas/io/feather_format.py](pandas/io/feather_format.py)
- [pandas/io/formats/excel.py](pandas/io/formats/excel.py)
- [pandas/io/orc.py](pandas/io/orc.py)
- [pandas/io/parquet.py](pandas/io/parquet.py)
- [pandas/io/parsers/arrow_parser_wrapper.py](pandas/io/parsers/arrow_parser_wrapper.py)
- [pandas/io/parsers/base_parser.py](pandas/io/parsers/base_parser.py)
- [pandas/io/parsers/c_parser_wrapper.py](pandas/io/parsers/c_parser_wrapper.py)
- [pandas/io/parsers/python_parser.py](pandas/io/parsers/python_parser.py)
- [pandas/io/parsers/readers.py](pandas/io/parsers/readers.py)
- [pandas/io/sas/sasreader.py](pandas/io/sas/sasreader.py)
- [pandas/io/spss.py](pandas/io/spss.py)
- [pandas/io/sql.py](pandas/io/sql.py)
- [pandas/tests/io/excel/test_readers.py](pandas/tests/io/excel/test_readers.py)
- [pandas/tests/io/excel/test_style.py](pandas/tests/io/excel/test_style.py)
- [pandas/tests/io/excel/test_writers.py](pandas/tests/io/excel/test_writers.py)
- [pandas/tests/io/parser/dtypes/test_dtypes_basic.py](pandas/tests/io/parser/dtypes/test_dtypes_basic.py)
- [pandas/tests/io/parser/test_parse_dates.py](pandas/tests/io/parser/test_parse_dates.py)
- [pandas/tests/io/parser/test_python_parser_only.py](pandas/tests/io/parser/test_python_parser_only.py)
- [pandas/tests/io/test_feather.py](pandas/tests/io/test_feather.py)
- [pandas/tests/io/test_orc.py](pandas/tests/io/test_orc.py)
- [pandas/tests/io/test_parquet.py](pandas/tests/io/test_parquet.py)
- [pandas/tests/io/test_spss.py](pandas/tests/io/test_spss.py)
- [pandas/tests/io/test_sql.py](pandas/tests/io/test_sql.py)

</details>



## Purpose and Scope

This document describes pandas' I/O (Input/Output) capabilities, with a focus on the parsing architecture used to read data from external sources into DataFrames and Series. The primary emphasis is on CSV and text file parsing, which represents the most commonly used and architecturally complex I/O operation in pandas.

For information about DataFrame/Series construction from in-memory Python objects, see [Core Data Structures](#2). For details about specific I/O formats and their features, see:
- [CSV and Text File Parsing](#6.1) — Document the read_csv and read_table functions, the three parser engines (C, Python, PyArrow), and features like dtype inference, date parsing, chunked reading, and fixed-width format (read_fwf).
- [Data Ingestion Architecture](#6.2) — Explain the common patterns for data ingestion across I/O functions, including type inference, sanitization, construction of BlockManager, and the dtype_backend parameter.
- [Binary and Columnar Formats](#6.3) — Document I/O support for binary and columnar formats: Parquet (via PyArrow/fastparquet), Feather, ORC, HDF5/PyTables, and Iceberg.
- [Excel, JSON, XML, and Web Formats](#6.4) — Document read_excel/to_excel with multiple engine backends (openpyxl, xlrd, odf, pyxlsb, calamine), read_json/to_json with UltraJSON, read_xml/to_xml, read_html, and the JSON Table Schema.
- [Database and Statistical Format I/O](#6.5) — Document SQL I/O (read_sql, to_sql via SQLAlchemy and ADBC), Stata (.dta), SAS (sas7bdat, xport), SPSS, and clipboard I/O.

**Sources:** [pandas/io/parsers/readers.py:1-5](), [doc/source/user_guide/io.rst:1-14]()

---

## Supported I/O Formats

Pandas provides top-level `reader` functions (e.g., `pd.read_csv()`) that return pandas objects, and corresponding `writer` methods (e.g., `DataFrame.to_csv()`) for exporting data. The following formats are supported:

| Format Type | Description | Reader Function | Writer Method |
|-------------|-------------|-----------------|---------------|
| **Text-based** |
| CSV | Comma-separated values | `read_csv()` | `to_csv()` |
| Fixed-width | Fixed-width text files | `read_fwf()` | N/A |
| JSON | JSON format | `read_json()` | `to_json()` |
| HTML | HTML tables | `read_html()` | `to_html()` |
| XML | XML format | `read_xml()` | `to_xml()` |
| Clipboard | System clipboard | `read_clipboard()` | `to_clipboard()` |
| **Binary** |
| Excel | Microsoft Excel | `read_excel()` | `to_excel()` |
| Parquet | Apache Parquet | `read_parquet()` | `to_parquet()` |
| Feather | Feather format | `read_feather()` | `to_feather()` |
| HDF5 | Hierarchical Data Format | `read_hdf()` | `to_hdf()` |
| ORC | Apache ORC | `read_orc()` | `to_orc()` |
| Iceberg | Apache Iceberg | `read_iceberg()` | `to_iceberg()` |
| Pickle | Python pickle | `read_pickle()` | `to_pickle()` |
| Stata | Stata format | `read_stata()` | `to_stata()` |
| SAS | SAS format | `read_sas()` | N/A |
| SPSS | SPSS format | `read_spss()` | N/A |
| **Database** |
| SQL | SQL databases | `read_sql()` | `to_sql()` |

**Sources:** [doc/source/user_guide/io.rst:16-39](), [doc/source/whatsnew/v3.1.0.rst:126-126]()

---

## CSV Parsing Architecture

### Overview

CSV parsing is the most commonly used I/O operation in pandas and has the most sophisticated architecture. The system supports three distinct parser engines, each optimized for different use cases. The high-level flow transitions from public API functions to the internal `_read` factory, which instantiates a `TextFileReader` to manage the lifecycle of the selected engine.

```mermaid
graph TB
    subgraph "Entry Points"
        read_csv["read_csv()"]
        read_table["read_table()"]
        read_fwf["read_fwf()"]
    end
    
    subgraph "Parser Factory"
        _read["_read()"]
        TextFileReader["TextFileReader"]
    end
    
    subgraph "Parser Engines"
        CParserWrapper["CParserWrapper<br/>(C Engine)"]
        PythonParser["PythonParser<br/>(Python Engine)"]
        ArrowParserWrapper["ArrowParserWrapper<br/>(PyArrow Engine)"]
    end
    
    subgraph "Base Infrastructure"
        ParserBase["ParserBase<br/>(Abstract Base)"]
    end
    
    subgraph "Output"
        DataFrame["DataFrame"]
        Iterator["TextFileReader<br/>(Iterator Mode)"]
    end
    
    read_csv --> _read
    read_table --> _read
    read_fwf --> _read
    
    _read --> TextFileReader
    TextFileReader --> CParserWrapper
    TextFileReader --> PythonParser
    TextFileReader --> ArrowParserWrapper
    
    CParserWrapper --> ParserBase
    PythonParser --> ParserBase
    ArrowParserWrapper --> ParserBase
    
    CParserWrapper --> DataFrame
    PythonParser --> DataFrame
    ArrowParserWrapper --> DataFrame
    
    TextFileReader --> Iterator
```

**Sources:** [pandas/io/parsers/readers.py:257-259](), [pandas/io/parsers/readers.py:1342-1350](), [pandas/io/parsers/base_parser.py:86-86]()

### Entry Point Functions

The `read_csv()` function serves as the primary entry point for reading CSV files. It validates input parameters before passing them to the internal `_read` logic.

```mermaid
graph LR
    subgraph "User API"
        user["User calls read_csv()"]
    end
    
    subgraph "readers.py"
        read_csv_fn["read_csv()<br/>lines 349-406"]
        _read_fn["_read()<br/>lines 257-307"]
    end
    
    subgraph "Validation & Setup"
        validate_params["validate_integer()<br/>validate_names()<br/>check_dtype_backend()"]
    end
    
    subgraph "Parser Creation"
        TextFileReader_class["TextFileReader<br/>lines 1342-1582"]
    end
    
    user --> read_csv_fn
    read_csv_fn --> _read_fn
    _read_fn --> validate_params
    validate_params --> TextFileReader_class
```

The `read_csv()` function accepts parameters organized into categories:
- **Basic**: `filepath_or_buffer`, `sep`, `delimiter`.
- **Column/Index**: `header`, `names`, `index_col`, `usecols`.
- **Parsing**: `dtype`, `engine`, `converters`, `true_values`, `false_values`.
- **NA handling**: `na_values`, `keep_default_na`, `na_filter`.
- **DateTime**: `parse_dates`, `date_format`, `dayfirst`, `cache_dates`.
- **Iteration**: `iterator`, `chunksize`.
- **Performance**: `low_memory`, `memory_map`, `float_precision`.
- **Type backend**: `dtype_backend` (controls nullable dtypes vs NumPy dtypes).

**Sources:** [pandas/io/parsers/readers.py:349-406](), [pandas/io/parsers/readers.py:95-141](), [pandas/io/parsers/readers.py:201-230]()

### Parser Engine Selection

The `TextFileReader` class selects the appropriate parser engine based on the `engine` parameter and feature requirements. If a feature (like `skipfooter`) is requested that the C engine doesn't support, pandas may fall back to the Python engine.

**Engine Capabilities and Constraints:**

| Feature | C Engine | Python Engine | PyArrow Engine |
|---------|----------|---------------|----------------|
| Speed | Fastest | Slowest | Fast (multithreaded) |
| `skipfooter` | ❌ | ✓ | ❌ |
| `float_precision` | ✓ | ❌ | ❌ |
| `low_memory` | ✓ | ❌ | ❌ |
| `converters` | ✓ | ✓ | ❌ |
| `comment` | ✓ | ✓ | ❌ |
| Regex separators | ❌ | ✓ | ❌ |

**Sources:** [pandas/io/parsers/readers.py:168-186](), [pandas/io/parsers/readers.py:1342-1582]()

---

## Excel and Specialized Formats

### Excel I/O
Pandas supports reading Excel files via `read_excel()`, which utilizes specialized engine adapters for different file extensions (`.xls`, `.xlsx`, `.xlsm`, `.xlsb`, `.ods`).

```mermaid
graph TD
    read_excel["read_excel()"]
    ExcelFile["ExcelFile Class"]
    
    subgraph "Engines"
        openpyxl["openpyxl (.xlsx)"]
        calamine["calamine (Fast, .xlsx/.xlsb)"]
        odf["odf (.ods)"]
        pyxlsb["pyxlsb (.xlsb)"]
        xlrd["xlrd (.xls)"]
    end
    
    read_excel --> ExcelFile
    ExcelFile --> openpyxl
    ExcelFile --> calamine
    ExcelFile --> odf
    ExcelFile --> pyxlsb
    ExcelFile --> xlrd
```

Note that `xlrd` and `pyxlsb` engines are deprecated in pandas 3.1.0 in favor of the `calamine` engine. For details, see [Excel, JSON, XML, and Web Formats](#6.4).

**Sources:** [pandas/io/excel/_base.py:168-201](), [doc/source/whatsnew/v3.1.0.rst:104-104]()

### SQL and Database I/O
Database I/O is handled via `read_sql`, which abstracts over different backends like SQLAlchemy and ADBC. It uses `pandasSQL_builder` to select the appropriate database interface.

```mermaid
graph LR
    read_sql["read_sql()"]
    builder["pandasSQL_builder()"]
    SQLAlchemy["SQLAlchemyEngine"]
    SQLite["SQLiteDatabase"]
    ADBC["ADBC Integration"]
    
    read_sql --> builder
    builder --> SQLAlchemy
    builder --> SQLite
    builder --> ADBC
```

For details, see [Database and Statistical Format I/O](#6.5).

**Sources:** [pandas/io/sql.py:44-53](), [pandas/io/sql.py:205-215](), [pandas/tests/io/test_sql.py:45-53]()

---

## Type Inference and dtype_backend

The `dtype_backend` parameter (introduced to support Arrow and Nullable types) significantly alters how I/O functions construct the final `DataFrame`.

- **`numpy` (default)**: Uses standard NumPy arrays (e.g., `float64` for columns with NaNs).
- **`numpy_nullable`**: Uses pandas' nullable extension arrays (e.g., `IntegerArray`, `BooleanArray`).
- **`pyarrow`**: Uses `ArrowExtensionArray` for all columns, allowing zero-copy or near-zero-copy integration with the Arrow ecosystem.

**Sources:** [pandas/io/parsers/readers.py:41-41](), [pandas/io/parsers/base_parser.py:50-56](), [pandas/io/sql.py:174-186]()

---

## Performance Improvements in 3.1.0

The 3.1.0 release includes several I/O performance optimizations:
- **C CSV Engine**: Improved performance when reading from binary file-like objects (e.g., PyArrow S3 handles) by avoiding unnecessary `TextIOWrapper` wrapping.
- **SAS**: Improved `read_sas` performance for compressed SAS7BDAT files by reusing decompression buffers.
- **HTML/Python CSV**: Fixed catastrophic regex backtracking in thousand-separator parsing.
- **Float Parsing**: Improved precision in `read_csv`.

**Sources:** [doc/source/whatsnew/v3.1.0.rst:34-34](), [doc/source/whatsnew/v3.1.0.rst:124-126]()

---

# Page: CSV and Text File Parsing

# CSV and Text File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [asv_bench/benchmarks/io/style.py](asv_bench/benchmarks/io/style.py)
- [doc/source/user_guide/io.rst](doc/source/user_guide/io.rst)
- [doc/source/whatsnew/v3.1.0.rst](doc/source/whatsnew/v3.1.0.rst)
- [meson.build](meson.build)
- [pandas/_libs/include/pandas/parser/pd_parser.h](pandas/_libs/include/pandas/parser/pd_parser.h)
- [pandas/_libs/include/pandas/parser/tokenizer.h](pandas/_libs/include/pandas/parser/tokenizer.h)
- [pandas/_libs/meson.build](pandas/_libs/meson.build)
- [pandas/_libs/parsers.pyx](pandas/_libs/parsers.pyx)
- [pandas/_libs/src/parser/fast_float_strtod.cpp](pandas/_libs/src/parser/fast_float_strtod.cpp)
- [pandas/_libs/src/parser/tokenizer.c](pandas/_libs/src/parser/tokenizer.c)
- [pandas/_libs/tslibs/meson.build](pandas/_libs/tslibs/meson.build)
- [pandas/_libs/window/meson.build](pandas/_libs/window/meson.build)
- [pandas/io/excel/_base.py](pandas/io/excel/_base.py)
- [pandas/io/formats/excel.py](pandas/io/formats/excel.py)
- [pandas/io/parsers/arrow_parser_wrapper.py](pandas/io/parsers/arrow_parser_wrapper.py)
- [pandas/io/parsers/base_parser.py](pandas/io/parsers/base_parser.py)
- [pandas/io/parsers/c_parser_wrapper.py](pandas/io/parsers/c_parser_wrapper.py)
- [pandas/io/parsers/python_parser.py](pandas/io/parsers/python_parser.py)
- [pandas/io/parsers/readers.py](pandas/io/parsers/readers.py)
- [pandas/meson.build](pandas/meson.build)
- [pandas/tests/groupby/methods/test_skew.py](pandas/tests/groupby/methods/test_skew.py)
- [pandas/tests/groupby/test_api.py](pandas/tests/groupby/test_api.py)
- [pandas/tests/groupby/test_cumulative.py](pandas/tests/groupby/test_cumulative.py)
- [pandas/tests/io/excel/test_readers.py](pandas/tests/io/excel/test_readers.py)
- [pandas/tests/io/excel/test_style.py](pandas/tests/io/excel/test_style.py)
- [pandas/tests/io/excel/test_writers.py](pandas/tests/io/excel/test_writers.py)
- [pandas/tests/io/parser/common/test_chunksize.py](pandas/tests/io/parser/common/test_chunksize.py)
- [pandas/tests/io/parser/common/test_common_basic.py](pandas/tests/io/parser/common/test_common_basic.py)
- [pandas/tests/io/parser/common/test_decimal.py](pandas/tests/io/parser/common/test_decimal.py)
- [pandas/tests/io/parser/common/test_file_buffer_url.py](pandas/tests/io/parser/common/test_file_buffer_url.py)
- [pandas/tests/io/parser/common/test_float.py](pandas/tests/io/parser/common/test_float.py)
- [pandas/tests/io/parser/common/test_index.py](pandas/tests/io/parser/common/test_index.py)
- [pandas/tests/io/parser/common/test_ints.py](pandas/tests/io/parser/common/test_ints.py)
- [pandas/tests/io/parser/common/test_iterator.py](pandas/tests/io/parser/common/test_iterator.py)
- [pandas/tests/io/parser/common/test_read_errors.py](pandas/tests/io/parser/common/test_read_errors.py)
- [pandas/tests/io/parser/conftest.py](pandas/tests/io/parser/conftest.py)
- [pandas/tests/io/parser/dtypes/test_categorical.py](pandas/tests/io/parser/dtypes/test_categorical.py)
- [pandas/tests/io/parser/dtypes/test_dtypes_basic.py](pandas/tests/io/parser/dtypes/test_dtypes_basic.py)
- [pandas/tests/io/parser/test_c_parser_only.py](pandas/tests/io/parser/test_c_parser_only.py)
- [pandas/tests/io/parser/test_comment.py](pandas/tests/io/parser/test_comment.py)
- [pandas/tests/io/parser/test_converters.py](pandas/tests/io/parser/test_converters.py)
- [pandas/tests/io/parser/test_header.py](pandas/tests/io/parser/test_header.py)
- [pandas/tests/io/parser/test_index_col.py](pandas/tests/io/parser/test_index_col.py)
- [pandas/tests/io/parser/test_mangle_dupes.py](pandas/tests/io/parser/test_mangle_dupes.py)
- [pandas/tests/io/parser/test_na_values.py](pandas/tests/io/parser/test_na_values.py)
- [pandas/tests/io/parser/test_parse_dates.py](pandas/tests/io/parser/test_parse_dates.py)
- [pandas/tests/io/parser/test_python_parser_only.py](pandas/tests/io/parser/test_python_parser_only.py)
- [pandas/tests/io/parser/test_read_fwf.py](pandas/tests/io/parser/test_read_fwf.py)
- [pandas/tests/io/parser/test_skiprows.py](pandas/tests/io/parser/test_skiprows.py)
- [pandas/tests/io/parser/test_unsupported.py](pandas/tests/io/parser/test_unsupported.py)
- [pandas/tests/io/parser/usecols/test_usecols_basic.py](pandas/tests/io/parser/usecols/test_usecols_basic.py)
- [pandas/tests/scalar/timedelta/methods/test_round.py](pandas/tests/scalar/timedelta/methods/test_round.py)
- [pandas/tests/scalar/timestamp/methods/test_round.py](pandas/tests/scalar/timestamp/methods/test_round.py)
- [pandas/tests/scalar/timestamp/methods/test_tz_localize.py](pandas/tests/scalar/timestamp/methods/test_tz_localize.py)

</details>



## Purpose and Scope

This page documents the CSV and text file parsing infrastructure in pandas, primarily centered around the `read_csv` and `read_table` functions. The system supports three distinct parsing engines: **C**, **Python**, and **PyArrow**. It handles complex features such as automatic type inference, date parsing, missing value (NA) detection, chunked reading via iterators, and fixed-width format parsing (`read_fwf`).

The architecture is designed to bridge high-level Python API calls to low-level, high-performance tokenizers and parsers while maintaining consistency across different engine implementations.

---

## Entry Points and Function Signatures

The primary entry points are defined in `pandas/io/parsers/readers.py`. Both `read_csv` and `read_table` are wrappers around a generic internal `_read` function.

### Main Functions

| Function | Default Separator | Source |
| :--- | :--- | :--- |
| `read_csv` | `,` (comma) | [pandas/io/parsers/readers.py:873-913]() |
| `read_table` | `\t` (tab) | [pandas/io/parsers/readers.py:916-956]() |
| `read_fwf` | N/A (Fixed-width) | [pandas/io/parsers/readers.py:976-1033]() |

The `_read` function [pandas/io/parsers/readers.py:257-306]() handles the initial validation of arguments like `parse_dates` and `date_format` before initializing a `TextFileReader`.

**Key Parameter Categories:**
- **Basic**: `filepath_or_buffer`, `sep`, `delimiter`.
- **Column/Index**: `header`, `names`, `index_col`, `usecols`.
- **Dtypes**: `dtype`, `engine`, `converters`, `dtype_backend`.
- **NA/Missing**: `na_values`, `keep_default_na`, `na_filter`.
- **Iteration**: `iterator`, `chunksize`.
- **Engine-Specific**: `low_memory` (C only), `skipfooter` (Python only).

Sources: [pandas/io/parsers/readers.py:95-140](), [pandas/io/parsers/readers.py:257-306]()

---

## Parser Engine Architecture

Pandas dispatches parsing to one of three engines based on the `engine` parameter or specific features requested.

### Engine Selection Logic

```mermaid
graph TD
    "read_csv()" --> "TextFileReader.__init__"
    "TextFileReader.__init__" --> "engine_selection"["_make_engine()"]
    
    "engine_selection" --> "check_pyarrow"{"engine == 'pyarrow'?"}
    "check_pyarrow" -- "Yes" --> "ArrowParserWrapper"
    "check_pyarrow" -- "No" --> "check_python"{"Requires Python?"}
    
    "check_python" -- "Regex sep / skipfooter" --> "PythonParser"
    "check_python" -- "Standard CSV" --> "CParserWrapper"
    
    "CParserWrapper" --> "lib.parsers.TextReader"["_libs.parsers.TextReader"]
    "PythonParser" --> "csv_reader"["Python csv.reader"]
    "ArrowParserWrapper" --> "pyarrow_csv"["pyarrow.csv.read_csv"]
```

**Selection Criteria:**
1. **C Engine**: The default and fastest engine. It is implemented in Cython and uses a custom C tokenizer [pandas/_libs/parsers.pyx]().
2. **Python Engine**: Used when features unsupported by the C engine are requested, such as multi-character/regex separators or `skipfooter` [pandas/io/parsers/readers.py:169]().
3. **PyArrow Engine**: A multithreaded engine that uses the Apache Arrow CSV parser. It is invoked by passing `engine="pyarrow"` [pandas/io/parsers/arrow_parser_wrapper.py:33-36]().

Sources: [pandas/io/parsers/readers.py:168-187](), [pandas/io/parsers/readers.py:1098-1129]()

---

## TextFileReader: The Orchestrator

The `TextFileReader` class [pandas/io/parsers/readers.py:1036-1234]() acts as a controller for the parsing process. It manages the lifecycle of the chosen parser engine and handles chunking.

- **Initialization**: It calls `_make_engine` to instantiate the appropriate wrapper (`CParserWrapper`, `PythonParser`, or `ArrowParserWrapper`) [pandas/io/parsers/readers.py:1098-1129]().
- **Chunked Reading**: If `chunksize` is provided, `read_csv` returns the `TextFileReader` instance itself, which acts as an iterator [pandas/io/parsers/readers.py:1213-1221]().
- **Context Management**: Supports the `with` statement to ensure file handles are closed [pandas/io/parsers/readers.py:1231-1234]().

Sources: [pandas/io/parsers/readers.py:1036-1234]()

---

## ParserBase and Engine Wrappers

All engines inherit from `ParserBase` [pandas/io/parsers/base_parser.py:86](), which provides shared logic for index construction, type inference, and date parsing.

### 1. CParserWrapper (The Fast Path)
The `CParserWrapper` [pandas/io/parsers/c_parser_wrapper.py:61]() interfaces with the `_libs.parsers.TextReader`.
- **Tokenization**: Uses a C-based state machine defined in `tokenizer.c` [pandas/_libs/src/parser/tokenizer.c:88-146]().
- **Low Memory**: If `low_memory=True`, it processes the file in chunks to reduce memory pressure, though this may lead to mixed-type inference [pandas/io/parsers/readers.py:148]().

### 2. PythonParser (The Flexible Path)
The `PythonParser` [pandas/io/parsers/python_parser.py:96]() uses the standard library `csv` module or regex to split lines.
- **Regex Support**: If the separator is longer than one character, it is treated as a regular expression [pandas/io/parsers/python_parser.py:206-234]().
- **Sniffing**: Can automatically detect delimiters if `sep=None` using `csv.Sniffer` [pandas/io/parsers/python_parser.py:234-245]().

### 3. ArrowParserWrapper (The Parallel Path)
The `ArrowParserWrapper` [pandas/io/parsers/arrow_parser_wrapper.py:33]() maps pandas parameters to PyArrow's `ConvertOptions`, `ParseOptions`, and `ReadOptions` [pandas/io/parsers/arrow_parser_wrapper.py:59-148]().
- **Conversion**: Uses `arrow_table_to_pandas` to convert the resulting Arrow Table into a pandas DataFrame [pandas/io/parsers/arrow_parser_wrapper.py:22]().

Sources: [pandas/io/parsers/base_parser.py:86-170](), [pandas/io/parsers/python_parser.py:96-185](), [pandas/io/parsers/arrow_parser_wrapper.py:33-148]()

---

## Type Inference and NA Handling

The parsing system performs type inference to convert string tokens into typed arrays.

### Inference Pipeline
1. **NA Detection**: Values are checked against `STR_NA_VALUES` [pandas/_libs/parsers.pyx:32]() or user-provided `na_values`.
2. **Boolean/Integer/Float**: Engines attempt to cast values in that order. The Python parser uses a regex `num` to identify numeric strings [pandas/io/parsers/python_parser.py:186-201]().
3. **Nullable Dtypes**: If `dtype_backend` is set (e.g., `"pyarrow"` or `"numpy_nullable"`), the parser uses ExtensionArrays like `IntegerArray` or `BooleanArray` [pandas/io/parsers/base_parser.py:50-56]().

### Mapping System Space to Code Entities

```mermaid
classDiagram
    class ParserBase {
        +names
        +index_col
        +parse_dates
        +_infer_types()
        +_make_index()
    }
    class CParserWrapper {
        -_reader: TextReader
        +read()
    }
    class PythonParser {
        -data: Iterator
        +read()
        -_infer_columns()
    }
    class ArrowParserWrapper {
        -src: ReadBuffer
        +read()
        -_get_pyarrow_options()
    }
    ParserBase <|-- CParserWrapper
    ParserBase <|-- PythonParser
    ParserBase <|-- ArrowParserWrapper
```

Sources: [pandas/io/parsers/base_parser.py:819-987](), [pandas/io/parsers/python_parser.py:873-944](), [pandas/_libs/parsers.pyx:32]()

---

## Date Parsing

Date parsing is integrated into the `ParserBase` lifecycle.

- **Trigger**: Enabled via the `parse_dates` parameter [pandas/io/parsers/base_parser.py:110-117]().
- **Logic**: The `_do_date_conversions` method [pandas/io/parsers/base_parser.py:1108]() coordinates conversion. It uses `tools.to_datetime` or `array_strptime` for optimized parsing if a `date_format` is provided [pandas/io/parsers/base_parser.py:1304-1389]().
- **Caching**: Parsed dates can be cached via `cache_dates=True` to speed up files with repetitive date strings [pandas/io/parsers/base_parser.py:133]().

Sources: [pandas/io/parsers/base_parser.py:1108-1212](), [pandas/io/parsers/base_parser.py:1304-1389]()

---

## Fixed-Width Format (read_fwf)

`read_fwf` [pandas/io/parsers/readers.py:976]() is a specialized reader for files where columns have fixed character widths. It uses the `FixedWidthFieldParser` (a subclass of `PythonParser`) [pandas/io/parsers/python_parser.py:68-70]().

- **Colspecs**: Users can provide `colspecs` (tuples of start/end positions) or let pandas infer them using `infer_nrows` [pandas/io/parsers/readers.py:161-167]().

Sources: [pandas/io/parsers/readers.py:976-1033](), [pandas/io/parsers/python_parser.py:1180-1250]()

---

## The C Tokenizer

The C engine relies on a low-level tokenizer defined in `tokenizer.h` and `tokenizer.c`.

**Tokenizer State Machine:**
The tokenizer tracks states such as `START_FIELD`, `IN_QUOTED_FIELD`, and `ESCAPE_IN_QUOTED_FIELD` [pandas/_libs/parsers.pyx:130-146]().

**Key Structures:**
- `parser_t`: Holds the parser state, including buffers for `words`, `line_start`, and `line_fields` [pandas/_libs/parsers.pyx:158-233]().
- `grow_buffer`: Dynamically resizes the token stream and word vectors [pandas/_libs/src/parser/tokenizer.c:57-81]().

Sources: [pandas/_libs/parsers.pyx:128-233](), [pandas/_libs/src/parser/tokenizer.c:83-113]()

---

# Page: Data Ingestion Architecture

# Data Ingestion Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/_testing/_io.py](pandas/_testing/_io.py)
- [pandas/core/construction.py](pandas/core/construction.py)
- [pandas/core/dtypes/cast.py](pandas/core/dtypes/cast.py)
- [pandas/core/internals/construction.py](pandas/core/internals/construction.py)
- [pandas/io/common.py](pandas/io/common.py)
- [pandas/io/stata.py](pandas/io/stata.py)
- [pandas/tests/arrays/test_array.py](pandas/tests/arrays/test_array.py)
- [pandas/tests/frame/constructors/test_from_records.py](pandas/tests/frame/constructors/test_from_records.py)
- [pandas/tests/frame/test_constructors.py](pandas/tests/frame/test_constructors.py)
- [pandas/tests/io/formats/test_to_csv.py](pandas/tests/io/formats/test_to_csv.py)
- [pandas/tests/io/parser/test_compression.py](pandas/tests/io/parser/test_compression.py)
- [pandas/tests/io/parser/test_encoding.py](pandas/tests/io/parser/test_encoding.py)
- [pandas/tests/io/test_common.py](pandas/tests/io/test_common.py)
- [pandas/tests/io/test_compression.py](pandas/tests/io/test_compression.py)
- [pandas/tests/io/test_fsspec.py](pandas/tests/io/test_fsspec.py)
- [pandas/tests/io/test_gcs.py](pandas/tests/io/test_gcs.py)
- [pandas/tests/io/test_http_headers.py](pandas/tests/io/test_http_headers.py)
- [pandas/tests/io/test_pickle.py](pandas/tests/io/test_pickle.py)
- [pandas/tests/io/test_stata.py](pandas/tests/io/test_stata.py)
- [pandas/tests/series/test_constructors.py](pandas/tests/series/test_constructors.py)

</details>



**Purpose**: This document explains the common patterns and infrastructure used across pandas I/O functions to ingest data into DataFrames. It covers type inference, data sanitization, internal storage construction, and the `dtype_backend` parameter that controls nullable and Arrow-backed dtype behavior.

For parsing-specific functionality like CSV engines and column selection, see **6.1 CSV and Text File Parsing**. For the internal storage system that results from ingestion, see **2.3 Internal Storage: BlockManager and Blocks**.

---

## Overview of the Ingestion Pipeline

Data ingestion in pandas follows a consistent pipeline across I/O functions (`read_csv`, `read_excel`, `read_stata`, etc.). The process transforms raw input data through several stages before constructing the final DataFrame.

### Ingestion Data Flow

```mermaid
graph TB
    RAW["Raw Input Data<br/>(File, Buffer, URL)"]
    COMMON["io/common.py<br/>get_handle() / IOHandles"]
    PARSE["Parser Layer<br/>(e.g., StataReader, CParserWrapper)"]
    INFER["Type Inference<br/>(lib.infer_dtype, maybe_promote)"]
    SANITIZE["Data Sanitization<br/>(sanitize_array, maybe_cast_to_datetime)"]
    CONVERT["Optional: convert_dtypes()<br/>dtype_backend parameter"]
    CONSTRUCT["BlockManager Construction<br/>(arrays_to_mgr, ndarray_to_mgr)"]
    DF["DataFrame"]
    
    RAW --> COMMON
    COMMON --> PARSE
    PARSE --> INFER
    INFER --> SANITIZE
    SANITIZE --> CONVERT
    CONVERT --> CONSTRUCT
    CONSTRUCT --> DF
```

**Sources**: [pandas/core/internals/construction.py:1-50](), [pandas/core/construction.py:1-7]()

---

## File Handling and fsspec Integration

Pandas uses `io/common.py` as a centralized utility for opening files, handling compression, and interacting with remote filesystems via `fsspec`.

### Key I/O Utilities

- **`get_handle()`**: The primary entry point for creating file handles. It returns an `IOHandles` object which manages the lifecycle of the underlying buffer [pandas/io/common.py:104-153]().
- **`stringify_path()`**: Coerces path-like objects (including `pathlib.Path` and objects implementing the `__fspath__` protocol) into strings while preserving file-like objects [pandas/io/common.py:240-262]().
- **`IOHandles`**: A dataclass used as a context manager to ensure all created buffers (including `TextIOWrapper` and compression streams) are closed correctly [pandas/io/common.py:104-140]().

**Sources**: [pandas/io/common.py:104-153](), [pandas/io/common.py:240-262]()

---

## Type Inference and Casting

Type inference determines the appropriate dtype for raw data when an explicit dtype is not provided. The system uses a combination of Cython routines and Python logic to handle numeric, temporal, and extension types.

### Type Inference Logic

| Function | Location | Purpose |
|----------|----------|---------|
| `maybe_promote()` | [pandas/core/dtypes/cast.py:35-36]() | Finds a common dtype that can hold both an existing array and a new value (e.g., promoting `int` to `float` to hold `NaN`). |
| `maybe_box_native()` | [pandas/core/dtypes/cast.py:166-189]() | Converts numpy scalars to native Python types (e.g., `np.int64` to `int`). |
| `maybe_cast_to_datetime()` | [pandas/core/dtypes/cast.py:33-33]() | Central utility for converting object-dtype arrays containing date-like strings or objects into `DatetimeArray`. |
| `maybe_downcast_to_dtype()` | [pandas/core/dtypes/cast.py:242-273]() | Attempts to shrink a dtype (e.g., `float64` to `int64`) if values are compatible. |

### Decision Flow for Ingestion

```mermaid
graph TD
    VAL["Raw Value/Array"]
    IS_EA{"Is EA Dtype?"}
    PD_ARRAY["pd.array() / sanitize_array()"]
    LIB_INFER["lib.infer_dtype()"]
    
    CAST_DT["maybe_cast_to_datetime()"]
    CAST_INT["maybe_cast_to_integer_array()"]
    
    VAL --> IS_EA
    IS_EA -->|Yes| PD_ARRAY
    IS_EA -->|No| LIB_INFER
    
    LIB_INFER -->|"datetime-like"| CAST_DT
    LIB_INFER -->|"integer-like"| CAST_INT
    
    CAST_DT --> RESULT["ExtensionArray / ndarray"]
    CAST_INT --> RESULT
```

**Sources**: [pandas/core/dtypes/cast.py:242-273](), [pandas/core/construction.py:28-36](), [pandas/core/internals/construction.py:22-27]()

---

## Data Sanitization Pipeline

The `sanitize_array()` function is the central point for cleaning data before it enters the `BlockManager`. It handles scalar broadcasting and ensures that inputs are converted to the expected `ArrayLike` format.

### Sanitization Responsibilities
1. **Scalar Expansion**: If a single value is passed with an index, `construct_1d_arraylike_from_scalar` is used to create a full-length array [pandas/core/construction.py:30-31]().
2. **Range Conversion**: Converts `range` objects to `ndarray` or `RangeIndex` to save memory [pandas/core/construction.py:55-56]().
3. **NA Handling**: Uses `ensure_dtype_can_hold_na` to promote dtypes if the data contains missing values (e.g., promoting `int64` to `Float64` or `object`) [pandas/core/construction.py:32-32]().

**Sources**: [pandas/core/construction.py:1-60](), [pandas/core/internals/construction.py:52-57]()

---

## BlockManager Construction

Once data is sanitized into a list of arrays, pandas organizes them into a `BlockManager`. This is the internal engine that powers DataFrame operations.

### Construction Entry Points

- **`arrays_to_mgr()`**: Segregates arrays by type and coerces them into blocks. It handles integrity verification and consolidation [pandas/core/internals/construction.py:96-152]().
- **`ndarray_to_mgr()`**: Specifically handles the conversion of 2D numpy arrays or Series into a manager, splitting 1D-only ExtensionArrays if necessary [pandas/core/internals/construction.py:193-245]().
- **`rec_array_to_mgr()`**: Extracts data from numpy record arrays (recarrays) or masked arrays, often used in database or Stata ingestion [pandas/core/internals/construction.py:155-186]().

### Construction Flow

```mermaid
graph TB
    IN["Input Arrays / ndarray"]
    MGR_PATH{"Path?"}
    
    ARR_MGR["arrays_to_mgr()"]
    ND_MGR["ndarray_to_mgr()"]
    REC_MGR["rec_array_to_mgr()"]
    
    HOMOGEN["_homogenize()<br/>Align lengths & types"]
    EXTRACT["extract_array()<br/>Remove Series/Index wrappers"]
    
    CREATE_BM["create_block_manager_from_column_arrays()"]
    BM["BlockManager"]
    
    IN --> MGR_PATH
    MGR_PATH -->|"List of Arrays"| ARR_MGR
    MGR_PATH -->|"Numpy ndarray"| ND_MGR
    MGR_PATH -->|"Recarray"| REC_MGR
    
    ARR_MGR --> HOMOGEN
    ND_MGR --> EXTRACT
    REC_MGR --> HOMOGEN
    
    HOMOGEN --> CREATE_BM
    EXTRACT --> CREATE_BM
    CREATE_BM --> BM
```

**Sources**: [pandas/core/internals/construction.py:96-186](), [pandas/core/internals/construction.py:193-245]()

---

## Format-Specific Ingestion: The Stata Example

Formats like Stata (.dta) demonstrate how specialized parsers interact with the ingestion architecture.

### Stata Ingestion Flow
1. **Handle Initialization**: `read_stata` calls `get_handle` to manage the file stream [pandas/io/stata.py:72-72]().
2. **Temporal Conversion**: Stata-specific date formats (e.g., `%tc`, `%td`) are converted using `_stata_elapsed_date_to_datetime_vec`, which maps Stata's epoch (1960-01-01) to pandas' `M8[s]` or `M8[ms]` [pandas/io/stata.py:111-192]().
3. **Type Mapping**: Stata types (byte, int, long) are mapped to corresponding numpy/pandas dtypes, with special handling for Stata's missing value codes.

**Sources**: [pandas/io/stata.py:104-110](), [pandas/io/stata.py:158-192]()

---

## Arrow Integration and `dtype_backend`

Pandas 3.0 emphasizes integration with PyArrow for high-performance ingestion.

### `dtype_backend` Parameter
When reading data (e.g., `read_csv`, `read_parquet`), the `dtype_backend` parameter dictates the resulting container:
- **`numpy_nullable`**: Uses pandas' nullable ExtensionArrays (e.g., `IntegerArray`, `BooleanArray`).
- **`pyarrow`**: Uses `ArrowDtype` and `ArrowExtensionArray`, allowing for zero-copy ingestion from formats like Parquet or Feather.

### Utility: `arrow_table_to_pandas`
For engines that produce Arrow Tables (like `read_parquet` or the `pyarrow` engine in `read_csv`), pandas uses internal utilities to map Arrow types to pandas-compatible Blocks, respecting the `dtype_backend` configuration [pandas/core/dtypes/cast.py:90-90]().

**Sources**: [pandas/core/dtypes/cast.py:68-76](), [pandas/core/dtypes/cast.py:90-91]()

---

# Page: Binary and Columnar Formats

# Binary and Columnar Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/development/community.rst](doc/source/development/community.rst)
- [doc/source/development/developer.rst](doc/source/development/developer.rst)
- [doc/source/development/extending.rst](doc/source/development/extending.rst)
- [doc/source/development/index.rst](doc/source/development/index.rst)
- [doc/source/user_guide/boolean.rst](doc/source/user_guide/boolean.rst)
- [doc/source/user_guide/gotchas.rst](doc/source/user_guide/gotchas.rst)
- [doc/source/user_guide/integer_na.rst](doc/source/user_guide/integer_na.rst)
- [doc/source/whatsnew/v1.0.2.rst](doc/source/whatsnew/v1.0.2.rst)
- [pandas/io/_util.py](pandas/io/_util.py)
- [pandas/io/feather_format.py](pandas/io/feather_format.py)
- [pandas/io/iceberg.py](pandas/io/iceberg.py)
- [pandas/io/orc.py](pandas/io/orc.py)
- [pandas/io/parquet.py](pandas/io/parquet.py)
- [pandas/io/pytables.py](pandas/io/pytables.py)
- [pandas/io/sas/sasreader.py](pandas/io/sas/sasreader.py)
- [pandas/io/spss.py](pandas/io/spss.py)
- [pandas/io/sql.py](pandas/io/sql.py)
- [pandas/tests/io/pytables/test_append.py](pandas/tests/io/pytables/test_append.py)
- [pandas/tests/io/pytables/test_categorical.py](pandas/tests/io/pytables/test_categorical.py)
- [pandas/tests/io/pytables/test_complex.py](pandas/tests/io/pytables/test_complex.py)
- [pandas/tests/io/pytables/test_errors.py](pandas/tests/io/pytables/test_errors.py)
- [pandas/tests/io/pytables/test_file_handling.py](pandas/tests/io/pytables/test_file_handling.py)
- [pandas/tests/io/pytables/test_keys.py](pandas/tests/io/pytables/test_keys.py)
- [pandas/tests/io/pytables/test_put.py](pandas/tests/io/pytables/test_put.py)
- [pandas/tests/io/pytables/test_read.py](pandas/tests/io/pytables/test_read.py)
- [pandas/tests/io/pytables/test_retain_attributes.py](pandas/tests/io/pytables/test_retain_attributes.py)
- [pandas/tests/io/pytables/test_round_trip.py](pandas/tests/io/pytables/test_round_trip.py)
- [pandas/tests/io/pytables/test_select.py](pandas/tests/io/pytables/test_select.py)
- [pandas/tests/io/pytables/test_store.py](pandas/tests/io/pytables/test_store.py)
- [pandas/tests/io/pytables/test_subclass.py](pandas/tests/io/pytables/test_subclass.py)
- [pandas/tests/io/pytables/test_timezones.py](pandas/tests/io/pytables/test_timezones.py)
- [pandas/tests/io/test_feather.py](pandas/tests/io/test_feather.py)
- [pandas/tests/io/test_iceberg.py](pandas/tests/io/test_iceberg.py)
- [pandas/tests/io/test_orc.py](pandas/tests/io/test_orc.py)
- [pandas/tests/io/test_parquet.py](pandas/tests/io/test_parquet.py)
- [pandas/tests/io/test_spss.py](pandas/tests/io/test_spss.py)
- [pandas/tests/io/test_sql.py](pandas/tests/io/test_sql.py)
- [web/pandas/community/ecosystem.md](web/pandas/community/ecosystem.md)

</details>



This page documents pandas' support for high-performance binary and columnar file formats. These formats are optimized for storage efficiency and I/O speed, often supporting features like compression, schema preservation, and partial reading (columnar projection).

## Parquet and Feather (Arrow-Based)

Pandas provides integration with the Apache Arrow ecosystem primarily through the `pyarrow` and `fastparquet` engines. Parquet is a nested columnar storage format, while Feather is a portable file format for storing Arrow tables or data frames (from languages like Python or R) that utilizes the Arrow IPC format.

### Implementation and Data Flow

The I/O operations for these formats are centralized in `pandas/io/parquet.py` and `pandas/io/feather_format.py`. Both formats rely heavily on the `arrow_table_to_pandas` utility to convert Arrow-native structures back into pandas DataFrames, respecting the `dtype_backend` (e.g., `numpy_nullable` or `pyarrow`).

**Key Functions:**
* `read_parquet`: Dispatches to `PyArrowImpl` or `FastParquetImpl` based on the `engine` argument [pandas/io/parquet.py:52-83]().
* `to_parquet`: Validates the DataFrame and writes using the selected engine [pandas/io/parquet.py:165-170]().
* `read_feather`: Uses `pyarrow.feather` to read tables and converts them to pandas [pandas/io/feather_format.py:81-181]().

### Parquet Engine Resolution
Title: Parquet Engine Dispatch Logic
```mermaid
graph TD
    A["read_parquet(path, engine='auto', ...)"] --> B{"engine == 'auto'?"}
    B -- "Yes" --> C["get_option('io.parquet.engine')"]
    C --> D{"Still 'auto'?"}
    D -- "Yes" --> E["Try PyArrowImpl"]
    E -- "Fail" --> F["Try FastParquetImpl"]
    E -- "Success" --> G["Return DataFrame"]
    F -- "Success" --> G
    F -- "Fail" --> H["ImportError"]
    B -- "No" --> I{"Selected Engine"}
    I -- "pyarrow" --> J["PyArrowImpl()"]
    I -- "fastparquet" --> K["FastParquetImpl()"]
```
Sources: [pandas/io/parquet.py:52-83](), [pandas/io/parquet.py:172-230]()

## HDF5 (PyTables)

Pandas interacts with HDF5 files through the `HDFStore` class, which wraps the `PyTables` library. HDF5 is a hierarchical data format suited for large-scale numerical data.

### Storage Formats
`HDFStore` supports two distinct storage formats [pandas/io/pytables.py:211]():
1.  **Fixed (`fixed`)**: Fast writing/reading but does not support searching or appending. Stores the object as a single serialized block.
2.  **Table (`table`)**: A PyTables `Table` structure. Slower than fixed but allows partial selection (queries) and appending [pandas/io/pytables.py:281-300]().

### Data Flow: DataFrame to HDF5
Title: HDFStore Write Path (Table Format)
```mermaid
sequenceDiagram
    participant User
    participant HDFStore
    participant Table as "PyTables Table"
    participant PyTablesExpr
    
    User->>HDFStore: append(key, df, format='table')
    HDFStore->>HDFStore: _create_storer(key)
    HDFStore->>Table: create_table() or open_table()
    HDFStore->>PyTablesExpr: maybe_expression(where)
    HDFStore->>Table: append(chunked_data)
    Note over HDFStore, Table: Handles complex dtypes via pickling if necessary
```
Sources: [pandas/io/pytables.py:263-300](), [pandas/io/pytables.py:972-1050](), [pandas/io/pytables.py:1330-1400]()

## ORC (Optimized Row Columnar)

ORC is a columnar format popular in the Apache Hadoop ecosystem. Pandas provides `read_orc` and `to_orc` using the `pyarrow.orc` module.

*   **Reading**: `read_orc` uses `pyarrow.orc.read_table` and passes the result through `arrow_table_to_pandas` [pandas/io/orc.py:119-136]().
*   **Writing**: `to_orc` converts the DataFrame to an Arrow Table before writing. It restricts certain pandas-specific types (like `category` or `sparse`) that do not have direct ORC equivalents [pandas/io/orc.py:139-181]().

Sources: [pandas/io/orc.py:40-136](), [pandas/io/orc.py:139-210]()

## Iceberg (Experimental)

Added in pandas 3.0, `read_iceberg` provides an entry point for reading Apache Iceberg tables. It currently relies on `pyiceberg` to load table metadata and data, converting the resulting data into a pandas DataFrame.

**Implementation Detail:**
*   `read_iceberg` takes a table identifier and a catalog.
*   It utilizes the `dtype_backend` parameter to allow users to load data directly into Arrow-backed or nullable-backed DataFrames.

Sources: [pandas/io/iceberg.py:15-60](), [pandas/tests/io/test_iceberg.py:10-50]()

## Summary of I/O Support

| Format | Function | Backend Engine | Supports Append | Partial Read |
| :--- | :--- | :--- | :--- | :--- |
| **Parquet** | `read_parquet` | `pyarrow`, `fastparquet` | No (via overwrite) | Yes (Columns) |
| **Feather** | `read_feather` | `pyarrow` | No | Yes (Columns) |
| **HDF5** | `HDFStore` | `PyTables` | Yes (Table format) | Yes (Where clause) |
| **ORC** | `read_orc` | `pyarrow` | No | Yes (Columns) |
| **Iceberg** | `read_iceberg` | `pyiceberg` | N/A (Read-only) | Yes |

### Implementation Mapping
Title: Binary I/O Class and Function Mapping
```mermaid
classDiagram
    class ParquetIO {
        +read_parquet()
        +to_parquet()
    }
    class PyArrowImpl {
        +read()
        +write()
    }
    class FastParquetImpl {
        +read()
        +write()
    }
    class HDFStore {
        +append()
        +put()
        +select()
        +get_storer()
    }
    class ORCIO {
        +read_orc()
        +to_orc()
    }

    ParquetIO ..> PyArrowImpl : uses
    ParquetIO ..> FastParquetImpl : uses
    HDFStore --|> PyTables : wraps
    ORCIO ..> PyArrowORC : uses
```
Sources: [pandas/io/parquet.py:52-172](), [pandas/io/pytables.py:581-650](), [pandas/io/orc.py:40-139]()

---

# Page: Excel, JSON, XML, and Web Formats

# Excel, JSON, XML, and Web Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/io/json.py](asv_bench/benchmarks/io/json.py)
- [doc/source/user_guide/io.rst](doc/source/user_guide/io.rst)
- [doc/source/whatsnew/v1.4.3.rst](doc/source/whatsnew/v1.4.3.rst)
- [doc/source/whatsnew/v3.1.0.rst](doc/source/whatsnew/v3.1.0.rst)
- [pandas/_libs/_ujson.pyi](pandas/_libs/_ujson.pyi)
- [pandas/io/excel/_base.py](pandas/io/excel/_base.py)
- [pandas/io/excel/_calamine.py](pandas/io/excel/_calamine.py)
- [pandas/io/excel/_odfreader.py](pandas/io/excel/_odfreader.py)
- [pandas/io/excel/_odswriter.py](pandas/io/excel/_odswriter.py)
- [pandas/io/excel/_openpyxl.py](pandas/io/excel/_openpyxl.py)
- [pandas/io/excel/_pyxlsb.py](pandas/io/excel/_pyxlsb.py)
- [pandas/io/excel/_util.py](pandas/io/excel/_util.py)
- [pandas/io/excel/_xlrd.py](pandas/io/excel/_xlrd.py)
- [pandas/io/excel/_xlsxwriter.py](pandas/io/excel/_xlsxwriter.py)
- [pandas/io/formats/excel.py](pandas/io/formats/excel.py)
- [pandas/io/html.py](pandas/io/html.py)
- [pandas/io/json/_json.py](pandas/io/json/_json.py)
- [pandas/io/json/_table_schema.py](pandas/io/json/_table_schema.py)
- [pandas/io/parsers/arrow_parser_wrapper.py](pandas/io/parsers/arrow_parser_wrapper.py)
- [pandas/io/parsers/base_parser.py](pandas/io/parsers/base_parser.py)
- [pandas/io/parsers/c_parser_wrapper.py](pandas/io/parsers/c_parser_wrapper.py)
- [pandas/io/parsers/python_parser.py](pandas/io/parsers/python_parser.py)
- [pandas/io/parsers/readers.py](pandas/io/parsers/readers.py)
- [pandas/io/xml.py](pandas/io/xml.py)
- [pandas/tests/frame/conftest.py](pandas/tests/frame/conftest.py)
- [pandas/tests/frame/constructors/test_from_dict.py](pandas/tests/frame/constructors/test_from_dict.py)
- [pandas/tests/io/__init__.py](pandas/tests/io/__init__.py)
- [pandas/tests/io/data/excel/test_cell_annotation.ods](pandas/tests/io/data/excel/test_cell_annotation.ods)
- [pandas/tests/io/excel/__init__.py](pandas/tests/io/excel/__init__.py)
- [pandas/tests/io/excel/test_odf.py](pandas/tests/io/excel/test_odf.py)
- [pandas/tests/io/excel/test_odswriter.py](pandas/tests/io/excel/test_odswriter.py)
- [pandas/tests/io/excel/test_openpyxl.py](pandas/tests/io/excel/test_openpyxl.py)
- [pandas/tests/io/excel/test_readers.py](pandas/tests/io/excel/test_readers.py)
- [pandas/tests/io/excel/test_style.py](pandas/tests/io/excel/test_style.py)
- [pandas/tests/io/excel/test_writers.py](pandas/tests/io/excel/test_writers.py)
- [pandas/tests/io/excel/test_xlrd.py](pandas/tests/io/excel/test_xlrd.py)
- [pandas/tests/io/excel/test_xlsxwriter.py](pandas/tests/io/excel/test_xlsxwriter.py)
- [pandas/tests/io/json/test_json_table_schema.py](pandas/tests/io/json/test_json_table_schema.py)
- [pandas/tests/io/json/test_json_table_schema_ext_dtype.py](pandas/tests/io/json/test_json_table_schema_ext_dtype.py)
- [pandas/tests/io/json/test_pandas.py](pandas/tests/io/json/test_pandas.py)
- [pandas/tests/io/json/test_readlines.py](pandas/tests/io/json/test_readlines.py)
- [pandas/tests/io/json/test_ujson.py](pandas/tests/io/json/test_ujson.py)
- [pandas/tests/io/parser/dtypes/test_dtypes_basic.py](pandas/tests/io/parser/dtypes/test_dtypes_basic.py)
- [pandas/tests/io/parser/test_parse_dates.py](pandas/tests/io/parser/test_parse_dates.py)
- [pandas/tests/io/parser/test_python_parser_only.py](pandas/tests/io/parser/test_python_parser_only.py)
- [pandas/tests/io/pytables/__init__.py](pandas/tests/io/pytables/__init__.py)
- [pandas/tests/io/test_html.py](pandas/tests/io/test_html.py)
- [pandas/tests/io/xml/test_xml.py](pandas/tests/io/xml/test_xml.py)

</details>



This page documents the pandas I/O subsystem for semi-structured and office formats, specifically Excel, JSON, XML, and HTML. These formats are handled via a pluggable engine architecture that adapts third-party libraries into pandas' internal `BlockManager` and `ExtensionArray` structures.

## Excel I/O Architecture

Pandas supports reading and writing Excel files (`.xls`, `.xlsx`, `.xlsm`, `.xlsb`, `.ods`) through the `read_excel` function and the `ExcelWriter` class. The system uses a dispatch mechanism to select the appropriate backend engine based on the file extension or explicit user request.

### Engine Dispatch and Adapters
The `read_excel` function acts as a high-level wrapper that identifies the file type and instantiates an engine-specific reader class (e.g., `_OpenpyxlReader`, `_XlrdReader`).

| Format | Extension | Default Read Engine | Default Write Engine |
| :--- | :--- | :--- | :--- |
| Excel 97-2003 | `.xls` | `xlrd` | `xlwt` (deprecated) |
| Excel 2007+ | `.xlsx` | `openpyxl` | `openpyxl` |
| Binary Excel | `.xlsb` | `pyxlsb` | N/A |
| OpenDocument | `.ods` | `odf` | `odf` |
| Fast Reading | All | `calamine` | N/A |

### Implementation Details
- **`ExcelFile`**: A class that wraps an Excel workbook, allowing for efficient reading of multiple sheets without re-opening the file [pandas/io/excel/_base.py:1483-1500]().
- **`ExcelWriter`**: An abstract base class for writing DataFrames to Excel sheets. Concrete implementations like `_OpenpyxlWriter` [pandas/io/excel/_openpyxl.py:18-40]() and `_XlsxWriter` [pandas/io/excel/_xlsxwriter.py:20-45]() handle the low-level XML or binary stream generation.
- **`read_excel`**: Handles the conversion of sheet data into DataFrames. It uses `TextParser` internally to handle type inference and index creation once the engine has extracted the raw cell grid [pandas/io/excel/_base.py:615-630]().

**Sources:** [pandas/io/excel/_base.py:168-201](), [pandas/io/excel/_util.py:64-70](), [pandas/io/excel/_base.py:905-920]().

### Excel Data Flow
The following diagram shows how `read_excel` transitions from a file-like object to a typed `DataFrame`.

**Diagram: Excel Ingestion Pipeline**
```mermaid
graph TD
    A["User Call: read_excel()"] --> B["ExcelFile(io, engine)"]
    B --> C["Engine Selection: get_default_engine()"]
    C --> D["Engine Adapter (e.g., _OpenpyxlReader)"]
    D --> E["Sheet Extraction: get_sheet_data()"]
    E --> F["Raw List of Lists"]
    F --> G["TextParser (Type Inference)"]
    G --> H["DataFrame Construction"]
```
**Sources:** [pandas/io/excel/_base.py:615-640](), [pandas/io/excel/_util.py:64-70]().

---

## JSON I/O and Table Schema

Pandas provides `read_json` and `to_json` for handling JSON data. The implementation relies heavily on the **UltraJSON (ujson)** library for high-performance serialization and deserialization.

### Orientation and Formats
JSON handling is governed by the `orient` parameter, which determines the structure of the resulting JSON:
- `split`: Dictionary containing `index`, `columns`, and `data`.
- `records`: List of record-style dictionaries.
- `index`: Dictionary of `{index -> {column -> value}}`.
- `columns`: Dictionary of `{column -> {index -> value}}`.
- `values`: Just the values array.
- `table`: Follows the **JSON Table Schema** specification, including field types and metadata [pandas/io/json/_table_schema.py:15-30]().

### Internal Components
- **`ujson_dumps` / `ujson_loads`**: Cython-wrapped UltraJSON functions used for the heavy lifting of string conversion [pandas/io/json/_json.py:26-29]().
- **`Parser` / `Writer` Classes**: Internal classes like `FrameWriter` and `SeriesWriter` manage the transformation of pandas objects into JSON-compatible structures before passing them to the encoder [pandas/io/json/_json.py:221-230]().
- **JSON Table Schema**: Implemented in `_table_schema.py`, this allows pandas to encode its rich type system (including Categoricals and Datetimes with timezones) into a standard JSON format [pandas/io/json/_table_schema.py:168-185]().

**Sources:** [pandas/io/json/_json.py:139-154](), [pandas/io/json/_table_schema.py:67-71]().

---

## XML and Web Formats

### XML Handling (`read_xml` / `to_xml`)
Pandas supports XML through two primary engines: `lxml` (default, requires installation) and `etree` (Standard Library).
- **`_XMLFrameParser`**: The base class for XML parsing [pandas/io/xml.py:59-154]().
- **XPath Support**: Users can provide `xpath` expressions to target specific nested nodes for extraction into a flat DataFrame structure [pandas/io/xml.py:159-160]().
- **Transformation**: `to_xml` supports XSLT stylesheets to transform the default pandas XML output into custom schemas [pandas/io/xml.py:100-102]().

### HTML Handling (`read_html`)
The `read_html` function searches for `<table>` tags within HTML strings, files, or URLs.
- **Engines**: Supports `lxml`, `html5lib`, and `BeautifulSoup4`.
- **Logic**: It returns a list of DataFrames, one for each table found in the document.
- **Performance**: Recent optimizations fixed catastrophic regex backtracking in the Python-based parser when handling large numbers with thousands separators [doc/source/whatsnew/v3.1.0.rst:125-126]().

**Sources:** [pandas/io/xml.py:190-205](), [doc/source/user_guide/io.rst:23-25]().

---

## Code Entity Map

The following diagram maps the high-level format names to the specific classes and files that implement their logic.

**Diagram: I/O Engine Entity Mapping**
```mermaid
graph LR
    subgraph "Excel Format"
        EX["read_excel"] -- "uses" --> EF["ExcelFile"]
        EF -- "dispatches" --> OPR["_OpenpyxlReader"]
        EF -- "dispatches" --> CR["_CalamineReader"]
        EW["ExcelWriter"] -- "dispatches" --> OPW["_OpenpyxlWriter"]
    end

    subgraph "JSON Format"
        RJ["read_json"] -- "calls" --> UL["ujson_loads"]
        TJ["to_json"] -- "calls" --> UD["ujson_dumps"]
        TJ -- "optional" --> JTS["build_table_schema"]
    end

    subgraph "XML/HTML"
        RX["read_xml"] -- "engine" --> LX["_LxmlFrameParser"]
        RX -- "engine" --> ET["_EtreeFrameParser"]
        RH["read_html"] -- "uses" --> BS4["BeautifulSoup"]
    end

    class OPR,CR,OPW,UL,UD,LX,ET,BS4 internal_code
```
**Sources:** [pandas/io/excel/_base.py:168-201](), [pandas/io/json/_json.py:26-29](), [pandas/io/xml.py:138-140](), [pandas/io/excel/_util.py:39-40]().

---

## Implementation Summary Table

| Feature | Implementation Class / Function | Primary Dependencies |
| :--- | :--- | :--- |
| **Excel Reading** | `read_excel` / `ExcelFile` | `openpyxl`, `calamine`, `xlrd` |
| **Excel Writing** | `to_excel` / `ExcelWriter` | `openpyxl`, `xlsxwriter`, `odf` |
| **JSON Core** | `read_json` / `to_json` | `ujson` |
| **JSON Schema** | `build_table_schema` | None (Internal) |
| **XML Parsing** | `_XMLFrameParser` | `lxml` or `xml.etree` |
| **HTML Parsing** | `read_html` | `lxml`, `bs4`, or `html5lib` |

**Sources:** [pandas/io/excel/_base.py:109-110](), [pandas/io/json/_json.py:26-29](), [pandas/io/xml.py:53-54](), [doc/source/user_guide/io.rst:16-38]().

---

# Page: Database and Statistical Format I/O

# Database and Statistical Format I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/io/sas.py](asv_bench/benchmarks/io/sas.py)
- [pandas/_libs/tslibs/conversion.pyi](pandas/_libs/tslibs/conversion.pyi)
- [pandas/_testing/_io.py](pandas/_testing/_io.py)
- [pandas/io/_util.py](pandas/io/_util.py)
- [pandas/io/common.py](pandas/io/common.py)
- [pandas/io/feather_format.py](pandas/io/feather_format.py)
- [pandas/io/orc.py](pandas/io/orc.py)
- [pandas/io/parquet.py](pandas/io/parquet.py)
- [pandas/io/sas/sas7bdat.py](pandas/io/sas/sas7bdat.py)
- [pandas/io/sas/sas_xport.py](pandas/io/sas/sas_xport.py)
- [pandas/io/sas/sasreader.py](pandas/io/sas/sasreader.py)
- [pandas/io/spss.py](pandas/io/spss.py)
- [pandas/io/sql.py](pandas/io/sql.py)
- [pandas/io/stata.py](pandas/io/stata.py)
- [pandas/tests/io/parser/test_encoding.py](pandas/tests/io/parser/test_encoding.py)
- [pandas/tests/io/sas/data/0x00controlbyte.sas7bdat.bz2](pandas/tests/io/sas/data/0x00controlbyte.sas7bdat.bz2)
- [pandas/tests/io/sas/test_sas7bdat.py](pandas/tests/io/sas/test_sas7bdat.py)
- [pandas/tests/io/test_common.py](pandas/tests/io/test_common.py)
- [pandas/tests/io/test_feather.py](pandas/tests/io/test_feather.py)
- [pandas/tests/io/test_orc.py](pandas/tests/io/test_orc.py)
- [pandas/tests/io/test_parquet.py](pandas/tests/io/test_parquet.py)
- [pandas/tests/io/test_pickle.py](pandas/tests/io/test_pickle.py)
- [pandas/tests/io/test_spss.py](pandas/tests/io/test_spss.py)
- [pandas/tests/io/test_sql.py](pandas/tests/io/test_sql.py)
- [pandas/tests/io/test_stata.py](pandas/tests/io/test_stata.py)

</details>



This page documents the technical implementation of pandas I/O operations for SQL databases, statistical software formats (Stata, SAS, SPSS), and the system clipboard. These interfaces bridge pandas `DataFrame` structures with external relational engines and domain-specific binary formats.

## SQL I/O

Pandas provides a unified interface for SQL databases through `read_sql`, `read_sql_table`, `read_sql_query`, and `to_sql`. The implementation supports two primary backends: **SQLAlchemy** (the default) and **ADBC** (Arrow Database Connectivity).

### Architecture and Data Flow

The SQL subsystem is centered around the `pandasSQL_builder` which dispatches to specialized classes based on the connection type.

1.  **SQLAlchemyEngine**: Handles connections via SQLAlchemy `Engine` or `Connection` objects [pandas/io/sql.py:46-46](). It uses SQLAlchemy's metadata system to reflect table structures.
2.  **SQLiteDatabase**: A specialized implementation for the standard library `sqlite3` module [pandas/io/sql.py:48-48](), optimized for lightweight operations without SQLAlchemy requirements.
3.  **ADBC Support**: Introduced to leverage Arrow-native data transfer, reducing serialization overhead for supported drivers (e.g., PostgreSQL, SQLite) [pandas/io/sql.py:218-218]().

### SQL System Component Map

The following diagram maps the high-level API to the internal class hierarchy and execution flow.

**SQL I/O Execution Path**
```mermaid
graph TD
    subgraph "Public API"
        RS["read_sql()"]
        RT["read_sql_table()"]
        RQ["read_sql_query()"]
        TS["to_sql()"]
    end

    subgraph "Builder Logic"
        Builder["pandasSQL_builder()"]
    end

    subgraph "Engines"
        SQLA["SQLAlchemyEngine"]
        SLD["SQLiteDatabase"]
        ADBC["ADBC Execution"]
    end

    subgraph "Internal Processing"
        Wrap["_wrap_result()"]
        Conv["_convert_arrays_to_dataframe()"]
    end

    RS --> Builder
    RT --> Builder
    RQ --> Builder
    TS --> Builder

    Builder --> SQLA
    Builder --> SLD
    
    SQLA --> Wrap
    SLD --> Wrap
    ADBC --> Wrap
    
    Wrap --> Conv
    Conv --> DF["DataFrame"]
```
Sources: [pandas/io/sql.py:44-53](), [pandas/io/sql.py:160-193](), [pandas/io/sql.py:203-216]()

### Key Classes and Functions
*   `read_sql`: Dispatches to either `read_sql_table` (if input is a table name) or `read_sql_query` (if input is a query string) [pandas/io/sql.py:596-608]().
*   `SQLTable`: Represents a SQL table mapping, handling the translation of pandas dtypes to SQL types during `to_sql` operations [pandas/io/sql.py:82-82]().
*   `_convert_arrays_to_dataframe`: The core routine that takes raw result sets (tuples) and uses `convert_object_array` to build pandas-native storage [pandas/io/sql.py:160-173]().

## Statistical Formats

### Stata (.dta)
The Stata implementation supports reading and writing `.dta` files across multiple versions (105, 108, 111-119) [pandas/io/stata.py:95-101]().

*   **Data Flow**: `StataReader` parses the file header to determine the byte order and version-specific metadata. It then iterates through the data section, converting Stata's Internal Format (SIF) dates to pandas `Timestamp` objects [pandas/io/stata.py:111-156]().
*   **Categoricals**: Stata "value labels" are mapped to pandas `Categorical` types [pandas/io/stata.py:57-60]().

### SAS (sas7bdat, xport)
SAS support is split between the modern `sas7bdat` format and the legacy `xport` format.

*   **SAS7BDAT Parser**: Uses a Cython-based parser (`pandas/_libs/sas.pyx`) for performance. The `SAS7BDATReader` handles complex subheader structures and compressed data blocks [pandas/io/sas/sas7bdat.py:148-181]().
*   **Date Handling**: SAS calculates dates as days or seconds from 1960-01-01. The implementation includes a `_sas_to_gregorian_correction` to account for SAS's omission of leap days in years divisible by 4000 [pandas/io/sas/sas7bdat.py:70-84]().

### SPSS (.sav)
SPSS support is provided via the `read_spss` function, which typically wraps the `pyreadstat` library to handle the binary `.sav` format [pandas/io/spss.py:39-40]().

## Columnar Binary Formats (Parquet, Feather, ORC)

These formats rely heavily on the **PyArrow** integration for high-performance I/O.

| Format | Function | Engine Backends | Notes |
| :--- | :--- | :--- | :--- |
| **Parquet** | `read_parquet` | `pyarrow`, `fastparquet` | Supports partitioned datasets and metadata preservation [pandas/io/parquet.py:52-83](). |
| **Feather** | `read_feather` | `pyarrow` | Optimized for interoperability with R; essentially the Arrow IPC file format [pandas/io/feather_format.py:81-87](). |
| **ORC** | `read_orc` | `pyarrow` | Optimized Row Columnar format, common in Hadoop ecosystems [pandas/io/orc.py:40-46](). |

### Entity Mapping: Natural Language to Code
This table maps common technical requirements to the specific internal code entities responsible for them.

| Requirement | Code Entity | File Path |
| :--- | :--- | :--- |
| **SQL Type Mapping** | `SQLTable._get_column_names_and_types` | [pandas/io/sql.py:82-82]() |
| **Arrow to Pandas Conv** | `arrow_table_to_pandas` | [pandas/io/_util.py:1-1]() |
| **Stata Date Conv** | `_stata_elapsed_date_to_datetime_vec` | [pandas/io/stata.py:111-111]() |
| **SAS Byte Swapping** | `read_double_with_byteswap` | [pandas/io/sas/sas7bdat.py:27-33]() |
| **Engine Selection** | `get_engine` | [pandas/io/parquet.py:52-52]() |

Sources: [pandas/io/sql.py:1-236](), [pandas/io/stata.py:1-224](), [pandas/io/parquet.py:1-215](), [pandas/io/sas/sas7bdat.py:1-215]()

## Common I/O Infrastructure

All I/O modules utilize a shared utility layer in `pandas/io/common.py` to handle file handles, compression, and remote storage.

### IOHandles and get_handle
The `get_handle` function is the primary entry point for opening files. It returns an `IOHandles` dataclass that manages the lifecycle of the file pointer [pandas/io/common.py:105-123]().

*   **Compression**: Automatically infers compression (gzip, bz2, zip, xz) from file extensions [pandas/io/common.py:18-26]().
*   **fsspec Integration**: Supports cloud storage (S3, GCS, Azure) by dispatching to `fsspec` when a URL pattern is detected [pandas/io/common.py:71-72]().

**File Handling Logic**
```mermaid
graph LR
    subgraph "Input Source"
        Path["str / Path"]
        Buffer["BytesIO / StringIO"]
        URL["s3://... / http://..."]
    end

    subgraph "pandas.io.common"
        GH["get_handle()"]
        Inf["infer_compression()"]
        FSS["fsspec / pyarrow.fs"]
    end

    subgraph "Result"
        IOH["IOHandles"]
        HND["handle (file-like)"]
    end

    Path --> GH
    Buffer --> GH
    URL --> FSS
    FSS --> GH
    GH --> Inf
    Inf --> IOH
    IOH --> HND
```
Sources: [pandas/io/common.py:91-153](), [pandas/io/common.py:240-266]()

## Clipboard I/O

Pandas provides `read_clipboard` and `to_clipboard` for quick data exchange with other applications (like Excel).

*   **Implementation**: It uses the `pyperclip` or `qtpy` libraries to access the system's clipboard buffer.
*   **Parsing**: `read_clipboard` captures the text content and passes it to `read_csv` with a tab separator (`sep='\t'`) by default, as most spreadsheet applications use tabs for clipboard data.

Sources: [pandas/io/common.py:1-266](), [pandas/io/sql.py:1-236](), [pandas/io/stata.py:1-224]()

---

# Page: Styling and Formatting

# Styling and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/categoricals.py](asv_bench/benchmarks/categoricals.py)
- [asv_bench/benchmarks/timeseries.py](asv_bench/benchmarks/timeseries.py)
- [doc/source/reference/style.rst](doc/source/reference/style.rst)
- [doc/source/user_guide/options.rst](doc/source/user_guide/options.rst)
- [doc/source/user_guide/style.ipynb](doc/source/user_guide/style.ipynb)
- [doc/source/whatsnew/v1.4.0.rst](doc/source/whatsnew/v1.4.0.rst)
- [pandas/core/config_init.py](pandas/core/config_init.py)
- [pandas/core/groupby/categorical.py](pandas/core/groupby/categorical.py)
- [pandas/io/formats/format.py](pandas/io/formats/format.py)
- [pandas/io/formats/style.py](pandas/io/formats/style.py)
- [pandas/io/formats/style_render.py](pandas/io/formats/style_render.py)
- [pandas/io/formats/templates/latex_longtable.tpl](pandas/io/formats/templates/latex_longtable.tpl)
- [pandas/io/formats/templates/latex_table.tpl](pandas/io/formats/templates/latex_table.tpl)
- [pandas/tests/arrays/categorical/test_missing.py](pandas/tests/arrays/categorical/test_missing.py)
- [pandas/tests/io/formats/style/test_format.py](pandas/tests/io/formats/style/test_format.py)
- [pandas/tests/io/formats/style/test_html.py](pandas/tests/io/formats/style/test_html.py)
- [pandas/tests/io/formats/style/test_matplotlib.py](pandas/tests/io/formats/style/test_matplotlib.py)
- [pandas/tests/io/formats/style/test_non_unique.py](pandas/tests/io/formats/style/test_non_unique.py)
- [pandas/tests/io/formats/style/test_style.py](pandas/tests/io/formats/style/test_style.py)
- [pandas/tests/io/formats/style/test_to_latex.py](pandas/tests/io/formats/style/test_to_latex.py)
- [pandas/tests/io/formats/test_format.py](pandas/tests/io/formats/test_format.py)
- [pandas/tests/io/formats/test_to_latex.py](pandas/tests/io/formats/test_to_latex.py)
- [pandas/util/_print_versions.py](pandas/util/_print_versions.py)

</details>



This page provides an overview of pandas' capabilities for styling DataFrames for visual presentation and controlling text representation. The system allows users to customize how DataFrames and Series are displayed when outputting to various formats (HTML, LaTeX, Excel, Typst, String) without modifying the underlying data.

The core of this system is the `Styler` class, which provides a programmatic interface for applying conditional formatting, styling, and custom display logic.

## System Overview

The styling system is built around the `Styler` class, which inherits from `StylerRenderer`. It serves as an interface between raw data and presentation templates.

### High-Level Architecture

**Styler System - Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DF["DataFrame / Series"]
        ST["Styler Object"]
        TPL["Jinja2 Templates"]
    end

    subgraph "Code Entity Space"
        NDF["pandas.core.generic.NDFrame"]
        STY["pandas.io.formats.style.Styler"]
        REND["pandas.io.formats.style_render.StylerRenderer"]
        OPTS["pandas._config.config.get_option"]
    end

    DF -.-> |"accessed via .style"| ST
    ST -.-> |"inherits from"| REND
    REND -.-> |"reads defaults"| OPTS
    REND -.-> |"populates"| TPL

    NDF -- "data source" --> STY
    STY -- "defines methods" --> REND
    REND -- "renders" --> HTML["html.tpl"]
    REND -- "renders" --> LATEX["latex.tpl"]
    REND -- "renders" --> TYPST["typst.tpl"]
```

Sources:
- [pandas/io/formats/style.py:82-142]()
- [pandas/io/formats/style_render.py:69-157]()
- [pandas/io/formats/style_render.py:73-83]()

### Output Format Dispatch

The `Styler` class dispatches to different rendering engines based on the desired output format.

**Styler Output Engines**

```mermaid
graph LR
    subgraph "User API"
        TO_H["Styler.to_html()"]
        TO_L["Styler.to_latex()"]
        TO_E["Styler.to_excel()"]
        TO_S["Styler.to_string()"]
    end

    subgraph "Internal Rendering"
        RENDER["StylerRenderer._render()"]
        COMPUTE["StylerRenderer._compute()"]
        TRANS["StylerRenderer._translate()"]
    end

    TO_H --> RENDER
    TO_L --> RENDER
    TO_E --> TRANS
    RENDER --> COMPUTE
    COMPUTE --> TRANS
```

Sources:
- [pandas/io/formats/style.py:622-685]()
- [pandas/io/formats/style_render.py:158-267]()

## Subsystems

The styling and formatting capabilities are divided into three major functional areas:

### 1. Styler System
The `Styler` class enables conditional formatting using HTML and CSS. It allows users to highlight data (e.g., `highlight_max`, `background_gradient`), format values (e.g., `format`, `format_index`), and hide structural elements (e.g., `hide`). It uses the Jinja2 templating engine to generate output.

For details, see [Styler System](#7.1).

Sources:
- [pandas/io/formats/style.py:1-81]()
- [doc/source/user_guide/style.ipynb:9-38]()

### 2. Output Formatting and Display
This subsystem handles the standard text representation (`__repr__`) and console output. It is governed by the `pandas.io.formats.format` module, which includes logic for truncating large DataFrames, scientific notation, and alignment. It also manages global display options like `display.max_rows` and `display.precision`.

For details, see [Output Formatting and Display](#7.2).

Sources:
- [pandas/io/formats/format.py:1-123]()
- [pandas/core/config_init.py:92-141]()

### 3. Plotting
Pandas provides a high-level plotting API via the `plot` accessor on Series and DataFrames. This system acts as a wrapper around various backends (primarily Matplotlib) to produce charts and visualizations directly from data structures.

For details, see [Plotting](#7.3).

Sources:
- [doc/source/user_guide/style.ipynb:9-11]()

## Configuration and Options

The styling system is highly configurable through the pandas options system. Default behaviors for precision, missing value representation, and rendering limits are stored in the `styler` and `display` namespaces.

| Category | Option Prefix | Purpose |
| :--- | :--- | :--- |
| **Formatting** | `styler.format.*` | Default precision, decimal separators, and NA representation. |
| **Rendering** | `styler.render.*` | Limits on elements/rows/columns to prevent browser crashes. |
| **Sparsification** | `styler.sparse.*` | Controls MultiIndex display behavior (row/col merging). |
| **Console** | `display.*` | Controls the standard text `repr` and terminal auto-detection. |

Sources:
- [pandas/core/config_init.py:560-733]()
- [pandas/io/formats/style_render.py:139-156]()

## Best Practices for Developers

1. **Separation of Concerns**: When adding new styling features, logic should be implemented in `StylerRenderer` if it is format-agnostic, and in specific templates if it is format-specific.
2. **Performance**: Large DataFrames should be "trimmed" before rendering. The `_get_trimming_maximums` utility helps manage this [pandas/io/formats/style_render.py:192-195]().
3. **Copy-on-Write**: Styling operations generally create a copy of the Styler object, but the underlying data is typically a reference to the original DataFrame [pandas/io/formats/style.py:7-15]().

Sources:
- [pandas/io/formats/style_render.py:158-172]()
- [pandas/tests/io/formats/style/test_style.py:180-196]()

---

# Page: Styler System

# Styler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/style.rst](doc/source/reference/style.rst)
- [doc/source/user_guide/options.rst](doc/source/user_guide/options.rst)
- [doc/source/user_guide/style.ipynb](doc/source/user_guide/style.ipynb)
- [doc/source/whatsnew/index.rst](doc/source/whatsnew/index.rst)
- [doc/source/whatsnew/v1.4.0.rst](doc/source/whatsnew/v1.4.0.rst)
- [doc/source/whatsnew/v1.5.1.rst](doc/source/whatsnew/v1.5.1.rst)
- [doc/source/whatsnew/v1.5.2.rst](doc/source/whatsnew/v1.5.2.rst)
- [doc/source/whatsnew/v1.5.3.rst](doc/source/whatsnew/v1.5.3.rst)
- [doc/source/whatsnew/v2.0.3.rst](doc/source/whatsnew/v2.0.3.rst)
- [doc/source/whatsnew/v2.1.1.rst](doc/source/whatsnew/v2.1.1.rst)
- [doc/source/whatsnew/v2.1.2.rst](doc/source/whatsnew/v2.1.2.rst)
- [doc/source/whatsnew/v3.0.1.rst](doc/source/whatsnew/v3.0.1.rst)
- [pandas/_libs/tslibs/ccalendar.pxd](pandas/_libs/tslibs/ccalendar.pxd)
- [pandas/_libs/tslibs/ccalendar.pyx](pandas/_libs/tslibs/ccalendar.pyx)
- [pandas/core/config_init.py](pandas/core/config_init.py)
- [pandas/io/formats/css.py](pandas/io/formats/css.py)
- [pandas/io/formats/style.py](pandas/io/formats/style.py)
- [pandas/io/formats/style_render.py](pandas/io/formats/style_render.py)
- [pandas/io/formats/templates/latex_longtable.tpl](pandas/io/formats/templates/latex_longtable.tpl)
- [pandas/io/formats/templates/latex_table.tpl](pandas/io/formats/templates/latex_table.tpl)
- [pandas/tests/io/formats/style/test_format.py](pandas/tests/io/formats/style/test_format.py)
- [pandas/tests/io/formats/style/test_html.py](pandas/tests/io/formats/style/test_html.py)
- [pandas/tests/io/formats/style/test_matplotlib.py](pandas/tests/io/formats/style/test_matplotlib.py)
- [pandas/tests/io/formats/style/test_non_unique.py](pandas/tests/io/formats/style/test_non_unique.py)
- [pandas/tests/io/formats/style/test_style.py](pandas/tests/io/formats/style/test_style.py)
- [pandas/tests/io/formats/style/test_to_latex.py](pandas/tests/io/formats/style/test_to_latex.py)
- [pandas/tests/io/formats/test_css.py](pandas/tests/io/formats/test_css.py)
- [pandas/tests/io/formats/test_to_excel.py](pandas/tests/io/formats/test_to_excel.py)

</details>



The `Styler` system in pandas provides a programmatic interface for conditional formatting and visual styling of DataFrames and Series. It separates data content from presentation by wrapping a `DataFrame` and maintaining a "todo" list of styling operations that are lazily executed during the rendering process. While primarily optimized for HTML output in Jupyter Notebooks, the system supports LaTeX, Typst, Excel, and String formats through a unified rendering engine.

## Overview of the Styling System

The Styler system works by applying formatting and CSS-based styles to a copy of the data. It distinguishes between the *actual* data value (used for calculations) and the *display* value (the string representation in the output).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserReq["'Highlight max values in red'"]
        FormatReq["'Show 2 decimal places'"]
    end

    subgraph "Code Entity Space: pandas.io.formats.style"
        DF["DataFrame"] -->|"df.style"| StylerObj["Styler Class"]
        StylerObj -->|"apply()"| Todo["_todo: list[Callable]"]
        StylerObj -->|"format()"| DispFuncs["_display_funcs: dict"]
        
        subgraph "Rendering Engine"
            Compute["_compute()"] -->|"executes"| Todo
            Translate["_translate()"] -->|"maps to"| Context["Render Context (JSON-like)"]
            Jinja["Jinja2 Templates"] -->|"renders"| Final["HTML / LaTeX / Typst"]
        end
    end

    UserReq --> StylerObj
    FormatReq --> StylerObj
    Todo --> Compute
    DispFuncs --> Translate
```

Sources: [pandas/io/formats/style.py:82-142](), [doc/source/user_guide/style.ipynb:9-39](), [pandas/io/formats/style_render.py:69-138]()

## Architecture and Class Relationships

The system is built on a hierarchy where `Styler` inherits from `StylerRenderer`. `StylerRenderer` handles the low-level data processing and Jinja2 environment management, while `Styler` provides the public API for users.

```mermaid
classDiagram
    class StylerRenderer {
        +data: DataFrame
        +ctx: DefaultDict
        +env: jinja2.Environment
        +template_html: Template
        +template_latex: Template
        +_compute()
        +_translate()
        +_render_html()
    }
    
    class Styler {
        +apply(func, axis, subset)
        +map(func, subset)
        +format(formatter, precision)
        +hide(subset, axis)
        +concat(other)
        +to_html()
        +to_latex()
        +to_excel()
    }
    
    StylerRenderer <|-- Styler
    
    class JinjaTemplates {
        <<resource>>
        html.tpl
        latex.tpl
        typst.tpl
        string.tpl
    }
    
    StylerRenderer ..> JinjaTemplates : uses
```

Sources: [pandas/io/formats/style.py:82-153](), [pandas/io/formats/style_render.py:69-84]()

## Core Styling Methods

### Data Formatting (`format` and `format_index`)
The `.format()` and `.format_index()` methods control how values are stringified. They support format specification strings, callables, and dictionaries for per-column/per-level control.

| Method | Target | Key Arguments |
| :--- | :--- | :--- |
| `format()` | Data cells | `precision`, `na_rep`, `escape`, `decimal`, `thousands` |
| `format_index()` | Index/Column labels | `axis`, `level`, `precision`, `escape` |
| `relabel_index()` | Index/Column labels | `labels`, `axis`, `level` |

Sources: [pandas/io/formats/style.py:734-930](), [doc/source/user_guide/style.ipynb:47-75]()

### Conditional Styling (`apply` and `map`)
Styling is performed by functions that return CSS strings (e.g., `"background-color: red"`).
- `apply()`: Pass a function that operates on an entire `Series` or `DataFrame` (column-wise or row-wise). Useful for highlighting relative values (e.g., `highlight_max`).
- `map()`: Pass a function that operates on a single element. Useful for threshold-based styling.

Sources: [pandas/io/formats/style.py:1514-1644](), [doc/source/user_guide/style.ipynb:198-250]()

### Visibility Control (`hide`)
The `.hide()` method (introduced in 1.4.0 to replace `hide_index` and `hide_columns`) allows suppressing the rendering of specific rows, columns, or index levels.

```python
# Hiding columns and the index names
styler.hide(["Column_A"], axis="columns").hide(names=True, axis="index")
```

Sources: [pandas/io/formats/style.py:2220-2342](), [doc/source/whatsnew/v1.4.0.rst:94-95]()

## Rendering Engine and Templates

The rendering process is a multi-stage pipeline that transforms a `DataFrame` into a styled string.

1.  **Computation (`_compute`)**: Iterates through the `_todo` list and executes styling functions. Results are stored in `self.ctx`, a mapping from `(row, col)` to a list of CSS `(attribute, value)` pairs. [pandas/io/formats/style_render.py:265-282]()
2.  **Translation (`_translate`)**: Converts the internal `ctx` and data into a large dictionary (the "render context") compatible with Jinja2 templates. This includes calculating `rowspan` and `colspan` for sparsified MultiIndexes. [pandas/io/formats/style_render.py:461-683]()
3.  **Templating**: Uses Jinja2 to inject the render context into format-specific templates (e.g., `html.tpl`). [pandas/io/formats/style_render.py:73-83]()

### Output Formats
- **HTML**: Generates a `<table>` with inline or internal `<style>` blocks. [pandas/io/formats/style.py:1270-1364]()
- **LaTeX**: Translates CSS properties into LaTeX commands (e.g., `\textbf`, `\color`). Supports `longtable` environments. [pandas/io/formats/style.py:1366-1512](), [doc/source/whatsnew/v1.4.0.rst:111-114]()
- **Excel**: Translates CSS into Excel styles via `ExcelFormatter`. [pandas/io/formats/style.py:666-685]()
- **Typst**: Modern typesetting support added via `template_typst`. [pandas/io/formats/style_render.py:82]()

## Configuration Options

Styler defaults are governed by the `pd.options.styler` system. These options allow global control over precision, missing value representation, and rendering limits.

| Option | Default | Description |
| :--- | :--- | :--- |
| `styler.format.precision` | `6` | Default float precision |
| `styler.render.max_elements` | `262144` | Maximum number of cells to render before trimming |
| `styler.render.max_rows` | `None` | Row limit for rendering |
| `styler.sparse.index` | `True` | Whether to sparsify MultiIndex rows |

Sources: [pandas/core/config_init.py:557-643](), [pandas/io/formats/style_render.py:139-144]()

## Advanced System Features

### Styler Concatenation
The `.concat()` method allows joining two `Styler` objects vertically. This is used to append summary rows (e.g., means or totals) that have different styling logic from the main body.

Sources: [pandas/io/formats/style.py:537-621](), [doc/source/user_guide/style.ipynb:171-196]()

### Tooltips
Styler can generate floating tooltips for HTML output. It stores tooltip data in a separate `Tooltips` object which is integrated into the render context during `_translate`.

Sources: [pandas/io/formats/style.py:430-511](), [pandas/io/formats/style_render.py:391-459]()

### CSS Translation for Excel
When exporting to Excel, Styler attempts to map CSS string properties to `openpyxl` or `xlsxwriter` style objects. This allows visual consistency across web and spreadsheet formats.

Sources: [pandas/io/formats/style.py:666-685](), [pandas/tests/io/formats/test_to_excel.py]()

---

# Page: Output Formatting and Display

# Output Formatting and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asv_bench/benchmarks/categoricals.py](asv_bench/benchmarks/categoricals.py)
- [asv_bench/benchmarks/timeseries.py](asv_bench/benchmarks/timeseries.py)
- [pandas/core/_numba/extensions.py](pandas/core/_numba/extensions.py)
- [pandas/core/groupby/categorical.py](pandas/core/groupby/categorical.py)
- [pandas/core/indexes/frozen.py](pandas/core/indexes/frozen.py)
- [pandas/io/formats/format.py](pandas/io/formats/format.py)
- [pandas/io/formats/html.py](pandas/io/formats/html.py)
- [pandas/io/formats/printing.py](pandas/io/formats/printing.py)
- [pandas/tests/apply/test_numba.py](pandas/tests/apply/test_numba.py)
- [pandas/tests/arrays/categorical/test_missing.py](pandas/tests/arrays/categorical/test_missing.py)
- [pandas/tests/frame/methods/test_between_time.py](pandas/tests/frame/methods/test_between_time.py)
- [pandas/tests/frame/methods/test_info.py](pandas/tests/frame/methods/test_info.py)
- [pandas/tests/frame/test_repr.py](pandas/tests/frame/test_repr.py)
- [pandas/tests/io/formats/test_eng_formatting.py](pandas/tests/io/formats/test_eng_formatting.py)
- [pandas/tests/io/formats/test_format.py](pandas/tests/io/formats/test_format.py)
- [pandas/tests/io/formats/test_printing.py](pandas/tests/io/formats/test_printing.py)
- [pandas/tests/io/formats/test_to_html.py](pandas/tests/io/formats/test_to_html.py)
- [pandas/tests/io/formats/test_to_latex.py](pandas/tests/io/formats/test_to_latex.py)
- [pandas/tests/io/formats/test_to_markdown.py](pandas/tests/io/formats/test_to_markdown.py)
- [pandas/tests/io/formats/test_to_string.py](pandas/tests/io/formats/test_to_string.py)
- [pandas/tests/scalar/timedelta/test_formats.py](pandas/tests/scalar/timedelta/test_formats.py)
- [pandas/tests/series/methods/test_info.py](pandas/tests/series/methods/test_info.py)
- [pandas/tests/series/test_formats.py](pandas/tests/series/test_formats.py)
- [pandas/util/_print_versions.py](pandas/util/_print_versions.py)

</details>



This page documents the internal infrastructure used by pandas to generate text and rich-media representations of its core data structures. The system spans from low-level string manipulation and Unicode handling to high-level rendering of HTML tables, LaTeX documents, and Markdown.

## System Architecture and Data Flow

The formatting pipeline transforms internal data (Series, DataFrames, or Indexes) into string-based outputs. The central logic resides in `pandas/io/formats/format.py`, which utilizes `printing.py` for terminal-aware adjustments and specific formatter classes for different output targets.

### Formatting Pipeline Overview

The following diagram illustrates the flow from a `PandasObject` to its final string representation:

**Representation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User requests repr(df)"] 
    B["User calls df.to_html()"]
    end

    subgraph "Code Entity Space"
    C["NDFrame.__repr__"] --> D["DataFrameFormatter"]
    E["DataFrame.to_html"] --> F["HTMLFormatter"]
    D --> G["format_array"]
    F --> H["HTMLFormatter.render"]
    G --> I["printing.pprint_thing"]
    I --> J["_EastAsianTextAdjustment"]
    end

    A --> C
    B --> E
```
Sources: `[pandas/io/formats/format.py:1-4]()`, `[pandas/io/formats/html.py:39-47]()`, `[pandas/io/formats/printing.py:191-200]()`

## Core Formatter Classes

Pandas uses dedicated formatter classes to manage the state and logic of output generation.

### SeriesFormatter
`SeriesFormatter` implements the logic for `Series.to_string` and `Series.__repr__` `[pandas/io/formats/format.py:124-128]()`.
- **Truncation**: Handles vertical truncation based on `max_rows` and `min_rows` `[pandas/io/formats/format.py:162-191]()`.
- **Footer**: Generates metadata strings including Name, Length, Freq, and dtype `[pandas/io/formats/format.py:193-233]()`.

### DataFrameFormatter
`DataFrameFormatter` is the primary engine for tabular data. It coordinates column-wise formatting and handles complex display options like `max_cols` and `show_dimensions`.

### HTMLFormatter
Located in `pandas/io/formats/html.py`, this class consumes a `DataFrameFormatter` to produce HTML markup `[pandas/io/formats/html.py:39-58]()`. It supports:
- **Column Spacing**: Applies `min-width` styles based on the `col_space` parameter `[pandas/io/formats/html.py:172-178]()`.
- **Escaping**: Optional HTML entity escaping for cell contents `[pandas/io/formats/html.py:191-197]()`.
- **Link Rendering**: Automatically wraps URLs in `<a>` tags if `render_links=True` `[pandas/io/formats/html.py:201-207]()`.

Sources: `[pandas/io/formats/format.py:124-143]()`, `[pandas/io/formats/html.py:39-87]()`

## Printing Utilities (`printing.py`)

The `printing.py` module provides low-level tools for "pretty-printing" that are aware of terminal constraints and Unicode widths.

| Function | Purpose |
| :--- | :--- |
| `pprint_thing` | The sanctioned way to convert any object to a string, handling nested sequences and escaping `[pandas/io/formats/printing.py:191-221]()`. |
| `adjoin` | Glues sets of strings together with specified spacing, used for aligning columns `[pandas/io/formats/printing.py:46-75]()`. |
| `get_adjustment` | Returns an adjustment object (e.g., `_EastAsianTextAdjustment`) based on display options like `display.unicode.east_asian_width` `[pandas/io/formats/format.py:158-159]()`. |

### Unicode and Alignment
Pandas uses `east_asian_width` to calculate the visual width of characters. This ensures that columns remain aligned even when containing full-width characters (e.g., CJK) `[pandas/io/formats/printing.py:20-22]()`.

Sources: `[pandas/io/formats/printing.py:46-75]()`, `[pandas/io/formats/printing.py:191-221]()`

## Specialized Output Formats

### LaTeX (`to_latex`)
The LaTeX engine supports both standard `tabular` and `longtable` environments `[pandas/tests/io/formats/test_to_latex.py:186-208]()`. It handles:
- **Multi-row/Multi-column**: Proper merging for MultiIndex headers.
- **Rules**: Integration of `booktabs` (toprule, midrule, bottomrule) `[pandas/tests/io/formats/test_to_latex.py:54-66]()`.

### Markdown (`to_markdown`)
Leverages the `tabulate` library (if available) to generate GitHub-flavored Markdown tables.

### Engineering Notation
Formatting for floating-point numbers can be adjusted to use engineering notation or specific precision via the `display.float_format` option `[pandas/io/formats/format.py:154-156]()`.

## Display Options and Configuration

The formatting behavior is heavily influenced by the global `pandas.options` system.

| Option | Code Reference | Description |
| :--- | :--- | :--- |
| `display.max_rows` | `[pandas/io/formats/format.py:166-169]()` | Maximum rows before truncation. |
| `display.max_columns` | `[pandas/io/formats/format.py:134-136]()` | Maximum columns before horizontal truncation. |
| `display.precision` | `[pandas/io/formats/printing.py:147-148]()` | Number of decimal places for floating point. |
| `display.float_format` | `[pandas/io/formats/format.py:155-156]()` | Callable to format floats. |
| `display.chop_threshold`| `[pandas/tests/io/formats/test_format.py:153-166]()`| Threshold below which floats are displayed as 0. |

## The `info()` Method

The `info()` method provides a concise summary of a DataFrame, including:
1. Class type.
2. Index range and column count.
3. Non-null counts per column.
4. Dtypes of each column.
5. Memory usage.

The implementation is split between `DataFrame.info` and internal summary functions that calculate memory usage based on the `BlockManager` `[pandas/tests/io/formats/test_format.py:33-52]()`.

**Object Inspection and Metadata Flow**
```mermaid
graph LR
    subgraph "Code Entities"
    DF["DataFrame.info()"] --> INF["InfoBuilder"]
    INF --> MEM["DataFrame.memory_usage()"]
    INF --> DISP["DataFrameFormatter"]
    end

    subgraph "Output Components"
    MEM --> O1["Memory Usage String"]
    DISP --> O2["Column Summary Table"]
    end
```
Sources: `[pandas/tests/io/formats/test_format.py:33-52]()`, `[pandas/io/formats/format.py:1-10]()`

## Version Information

`pandas.show_versions()` is a utility function that gathers system and dependency metadata for debugging `[pandas/util/_print_versions.py:90-131]()`.
- **System Info**: Captures OS, Python version, and machine architecture `[pandas/util/_print_versions.py:35-54]()`.
- **Dependency Info**: Iterates through `VERSIONS` in `compat._optional` to report installed versions of NumPy, PyArrow, etc `[pandas/util/_print_versions.py:57-86]()`.

Sources: `[pandas/util/_print_versions.py:35-86]()`, `[pandas/util/_print_versions.py:90-131]()`

---

# Page: Plotting

# Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandas/plotting/_core.py](pandas/plotting/_core.py)
- [pandas/plotting/_matplotlib/boxplot.py](pandas/plotting/_matplotlib/boxplot.py)
- [pandas/plotting/_matplotlib/converter.py](pandas/plotting/_matplotlib/converter.py)
- [pandas/plotting/_matplotlib/core.py](pandas/plotting/_matplotlib/core.py)
- [pandas/plotting/_matplotlib/groupby.py](pandas/plotting/_matplotlib/groupby.py)
- [pandas/plotting/_matplotlib/hist.py](pandas/plotting/_matplotlib/hist.py)
- [pandas/plotting/_matplotlib/style.py](pandas/plotting/_matplotlib/style.py)
- [pandas/plotting/_matplotlib/timeseries.py](pandas/plotting/_matplotlib/timeseries.py)
- [pandas/plotting/_matplotlib/tools.py](pandas/plotting/_matplotlib/tools.py)
- [pandas/plotting/_misc.py](pandas/plotting/_misc.py)
- [pandas/tests/plotting/common.py](pandas/tests/plotting/common.py)
- [pandas/tests/plotting/conftest.py](pandas/tests/plotting/conftest.py)
- [pandas/tests/plotting/frame/test_frame.py](pandas/tests/plotting/frame/test_frame.py)
- [pandas/tests/plotting/frame/test_frame_color.py](pandas/tests/plotting/frame/test_frame_color.py)
- [pandas/tests/plotting/frame/test_frame_groupby.py](pandas/tests/plotting/frame/test_frame_groupby.py)
- [pandas/tests/plotting/frame/test_frame_legend.py](pandas/tests/plotting/frame/test_frame_legend.py)
- [pandas/tests/plotting/frame/test_frame_subplots.py](pandas/tests/plotting/frame/test_frame_subplots.py)
- [pandas/tests/plotting/frame/test_hist_box_by.py](pandas/tests/plotting/frame/test_hist_box_by.py)
- [pandas/tests/plotting/test_backend.py](pandas/tests/plotting/test_backend.py)
- [pandas/tests/plotting/test_boxplot_method.py](pandas/tests/plotting/test_boxplot_method.py)
- [pandas/tests/plotting/test_converter.py](pandas/tests/plotting/test_converter.py)
- [pandas/tests/plotting/test_datetimelike.py](pandas/tests/plotting/test_datetimelike.py)
- [pandas/tests/plotting/test_groupby.py](pandas/tests/plotting/test_groupby.py)
- [pandas/tests/plotting/test_hist_method.py](pandas/tests/plotting/test_hist_method.py)
- [pandas/tests/plotting/test_misc.py](pandas/tests/plotting/test_misc.py)
- [pandas/tests/plotting/test_series.py](pandas/tests/plotting/test_series.py)
- [pyright_reportGeneralTypeIssues.json](pyright_reportGeneralTypeIssues.json)

</details>



The pandas plotting subsystem provides a high-level API for data visualization, primarily built on top of **matplotlib**. It enables users to generate complex visualizations directly from `DataFrame` and `Series` objects while handling index alignment, categorical data, and time-series frequencies automatically.

## System Architecture

Pandas' plotting is organized into a core dispatching layer and a backend implementation layer. While matplotlib is the default and most mature backend, the system is designed to be pluggable.

### Plotting Entry Points
The primary interface for plotting is the `PlotAccessor`, which is exposed via the `.plot` attribute on `Series` and `DataFrame` objects [pandas/plotting/_core.py:1002-1015]().

### Natural Language to Code Entity Mapping

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **The `.plot` attribute** | `PlotAccessor` | A proxy object that dispatches calls like `.line()` or `.bar()` to the active backend [pandas/plotting/_core.py:1002](). |
| **Default Backend** | `pandas.plotting._matplotlib` | The standard implementation using Matplotlib [pandas/plotting/_core.py:1821](). |
| **Plot Base Class** | `MPLPlot` | Abstract base class for all matplotlib-based plot types [pandas/plotting/_matplotlib/core.py:116](). |
| **Backend Selector** | `_get_plot_backend` | Function that resolves which library (matplotlib, plotly, etc.) to use [pandas/plotting/_core.py:1821](). |

### Data Flow Diagram: From DataFrame to Figure

The following diagram illustrates how a call to `df.plot()` traverses the pandas internal layers to produce a Matplotlib artist.

```mermaid
graph TD
    subgraph "Public API Space"
        DF["DataFrame.plot()"]
        SER["Series.plot()"]
    end

    subgraph "Dispatch Layer (pandas/plotting/_core.py)"
        PA["PlotAccessor.__call__"]
        GPB["_get_plot_backend()"]
    end

    subgraph "Matplotlib Backend (pandas/plotting/_matplotlib/)"
        PL["Plane Plot (LinePlot, BarPlot, etc)"]
        MPL["MPLPlot Base Class"]
        CONV["Converter Registration"]
    end

    subgraph "External"
        MPLIB["matplotlib.axes.Axes"]
    end

    DF --> PA
    SER --> PA
    PA --> GPB
    GPB -- "returns module" --> PL
    PL -- "inherits" --> MPL
    MPL -- "uses" --> CONV
    MPL -- "renders to" --> MPLIB
```
Sources: [pandas/plotting/_core.py:1002-1015](), [pandas/plotting/_core.py:1821-1845](), [pandas/plotting/_matplotlib/core.py:116-141]()

---

## The Matplotlib Backend

The matplotlib backend is implemented as a hierarchy of classes specialized for different chart types. The root of this hierarchy is `MPLPlot` [pandas/plotting/_matplotlib/core.py:116]().

### Core Class Hierarchy

- **`MPLPlot`**: Handles figure/axes creation, legend generation, and color cycling [pandas/plotting/_matplotlib/core.py:116]().
- **`LinePlot`**: The default plot type; handles standard x-y plotting [pandas/plotting/_matplotlib/core.py:848]().
- **`BarPlot` / `BarhPlot`**: Specialized for vertical and horizontal bar charts.
- **`HistPlot`**: Handles binning logic and frequency distribution [pandas/plotting/_matplotlib/hist.py:56]().
- **`BoxPlot`**: Implements whisker and outlier logic [pandas/plotting/_matplotlib/boxplot.py:67]().

### Key Plotting Functions

| Function | Implementation Class | Description |
| :--- | :--- | :--- |
| `line` | `LinePlot` | Standard line chart [pandas/plotting/_matplotlib/core.py:848](). |
| `bar` / `barh` | `BarPlot` | Categorical bar charts [pandas/plotting/_matplotlib/core.py:1033](). |
| `hist` | `HistPlot` | Distribution histograms [pandas/plotting/_matplotlib/hist.py:56](). |
| `box` | `BoxPlot` | Statistical box-and-whisker plots [pandas/plotting/_matplotlib/boxplot.py:67](). |
| `scatter` | `ScatterPlot` | Point-based relationship plots. |
| `hexbin` | `HexBinPlot` | Hexagonal binning for dense data. |

Sources: [pandas/plotting/_matplotlib/core.py:848](), [pandas/plotting/_matplotlib/hist.py:56](), [pandas/plotting/_matplotlib/boxplot.py:67]()

---

## Time-Series and Datetime Awareness

One of pandas' most significant features is its ability to handle temporal data during plotting. This is achieved through a custom registration system that informs matplotlib how to interpret pandas `Timestamp`, `Period`, and `DatetimeIndex` objects.

### Converter Registration
Pandas registers custom converters and formatters with `matplotlib.units.registry` [pandas/plotting/_matplotlib/converter.py:119-127](). This allows matplotlib to handle:
- `pd.Timestamp`
- `pd.Period`
- `np.datetime64`
- Frequencies (e.g., 'D', 'M', 'W')

### Frequency Conversion Logic
When plotting time-series, pandas checks if the data has a frequency (`freq`). If multiple series are plotted on the same axes, pandas attempts to resample or upsample data to ensure a consistent x-axis [pandas/plotting/_matplotlib/timeseries.py:62-99]().

```mermaid
graph LR
    subgraph "Time Series Processing"
        GFA["_get_freq(ax, series)"]
        MR["maybe_resample()"]
        DCA["decorate_axes()"]
    end

    series_data --> GFA
    GFA --> MR
    MR -- "Resampled Series" --> DCA
    DCA -- "Set ax.freq" --> MPL_Plot
```
Sources: [pandas/plotting/_matplotlib/converter.py:72-81](), [pandas/plotting/_matplotlib/timeseries.py:62-99](), [pandas/plotting/_matplotlib/timeseries.py:169-180]()

---

## Pluggable Backend System

Pandas supports alternative plotting backends (e.g., `plotly`, `hvplot`, `bokeh`). The backend is selected via:
1. The `plotting.backend` option: `pd.options.plotting.backend`.
2. The `backend` keyword argument in `.plot()`.

### Backend Discovery
The `_get_plot_backend` function dynamically imports the requested module [pandas/plotting/_core.py:1821](). If a string like `"plotly"` is provided, pandas looks for an entry point or a module named `plotly`.

### Backend Requirements
A valid backend must implement a set of top-level functions that match the pandas plotting API, such as `plot(data, kind, **kwargs)` [pandas/plotting/_core.py:1836-1845]().

Sources: [pandas/plotting/_core.py:1821-1845]()

---

## Specialized Plotting Utilities

Beyond the standard `.plot()` accessor, pandas provides several high-level plotting functions in the `pandas.plotting` namespace for specific statistical tasks.

- **`scatter_matrix`**: Creates a grid of scatter plots for all numeric columns in a DataFrame, with histograms or KDEs on the diagonal [pandas/plotting/_misc.py:178-190]().
- **`autocorrelation_plot`**: Used for time-series analysis to check for randomness [pandas/plotting/_misc.py:586]().
- **`lag_plot`**: Plots a time series against a lagged version of itself [pandas/plotting/_misc.py:541]().
- **`parallel_coordinates` / `andrews_curves`**: Visualizations for multi-dimensional data [pandas/plotting/_misc.py:246](), [pandas/plotting/_misc.py:339]().
- **`table`**: Converts a DataFrame or Series into a Matplotlib table artist that can be added to an existing plot [pandas/plotting/_misc.py:32-82]().

Sources: [pandas/plotting/_misc.py:32](), [pandas/plotting/_misc.py:178](), [pandas/plotting/_misc.py:541]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cache-cleanup-daily.yml](.github/workflows/cache-cleanup-daily.yml)
- [.github/workflows/cache-cleanup.yml](.github/workflows/cache-cleanup.yml)
- [.github/workflows/code-checks.yml](.github/workflows/code-checks.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/comment-commands.yml](.github/workflows/comment-commands.yml)
- [.github/workflows/deprecation-tracking-bot.yml](.github/workflows/deprecation-tracking-bot.yml)
- [.github/workflows/docbuild-and-upload.yml](.github/workflows/docbuild-and-upload.yml)
- [.github/workflows/package-checks.yml](.github/workflows/package-checks.yml)
- [.github/workflows/stale-pr.yml](.github/workflows/stale-pr.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/deps/actions-311.yaml](ci/deps/actions-311.yaml)
- [environment.yml](environment.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This document provides an overview of the development infrastructure supporting the pandas codebase, including the build system, dependency management, testing framework, code quality enforcement, and CI/CD pipelines. It serves as a high-level guide to the tools and configurations that enable building, testing, and extending pandas.

For detailed information on specific areas, see the following child pages:
- **[Build System and Dependencies](#8.1)**: Details on the Meson-based build system, Cython compilation, and optional dependency management.
- **[Testing and Code Quality](#8.2)**: Deep dive into the `pytest` infrastructure, linting with `ruff`, type checking with `mypy`, and GitHub Actions workflows.
- **[Extending Pandas with Custom Types](#8.3)**: Guide for implementing `ExtensionArray` and `ExtensionDtype` subclasses.

---

## Infrastructure Architecture

The pandas development infrastructure is centered around a modern PEP 517/518 compliant configuration using `pyproject.toml` [pyproject.toml:1-15](). It integrates high-performance build tools (Meson, Cython) with rigorous quality enforcement (Ruff, Mypy, Pre-commit).

### Development Lifecycle and Tooling

```mermaid
graph TB
    subgraph "Configuration & Dependencies"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>[project.optional-dependencies]"]
        ENV_YML["environment.yml<br/>Conda/Mamba Env"]
        REQ_DEV["requirements-dev.txt<br/>Pip Dev Env"]
    end
    
    subgraph "Build System (8.1)"
        MESON["Meson Build System<br/>meson.build"]
        CYTHON["Cython<br/>*.pyx -> *.c/*.cpp"]
        VERSIONEER["Versioneer<br/>_version.py"]
        WHEELS["cibuildwheel<br/>Cross-platform Wheels"]
    end
    
    subgraph "Quality & Testing (8.2)"
        PRECOMMIT[".pre-commit-config.yaml<br/>Hooks & Linters"]
        RUFF["Ruff<br/>Linter & Formatter"]
        MYPY["Mypy & Pyright<br/>Static Typing"]
        PYTEST["Pytest<br/>_testing & conftest.py"]
        ASV["ASV<br/>Benchmarks"]
    end
    
    subgraph "CI/CD Pipelines"
        GHA[".github/workflows/<br/>unit-tests.yml<br/>code-checks.yml"]
        WHEEL_GHA["wheels.yml<br/>Build & Upload"]
    end

    PYPROJECT --> MESON
    ENV_YML --> REQ_DEV
    MESON --> CYTHON
    CYTHON --> PYTEST
    PRECOMMIT --> RUFF
    PRECOMMIT --> MYPY
    PYTEST --> GHA
    WHEELS --> WHEEL_GHA
```
**Sources:** [pyproject.toml:1-144](), [.pre-commit-config.yaml:1-200](), [environment.yml:1-82](), [.github/workflows/unit-tests.yml:1-50]()

---

## Build System and Dependency Management

Pandas uses `meson-python` as its build backend [pyproject.toml:15](). This system manages the compilation of performance-critical Cython extensions (e.g., in `pandas/_libs/`) and handles versioning via `versioneer` [pyproject.toml:149-155]().

### Core Build Requirements
The build system requires several key components to compile the C/Cython extensions:
- **Meson & Ninja**: Orchestrate the build process [pyproject.toml:5-6]().
- **Cython**: Compiles `.pyx` files to C/C++ [pyproject.toml:8]().
- **NumPy**: Required at build-time for C-API compatibility [pyproject.toml:11]().

### Optional Dependencies
Pandas categorizes its vast ecosystem of integrations into "extras" in `pyproject.toml`. These allow users to install only what they need (e.g., `pip install "pandas[parquet,excel]"`).

| Group | Key Packages | Purpose |
|:---|:---|:---|
| `performance` | `bottleneck`, `numba`, `numexpr` | High-speed computation [pyproject.toml:87]() |
| `excel` | `openpyxl`, `xlrd`, `pyxlsb`, `calamine` | Excel file I/O [pyproject.toml:92]() |
| `parquet` | `pyarrow` | Columnar storage [pyproject.toml:93]() |
| `sql-other` | `SQLAlchemy`, `adbc-driver-sqlite` | Database connectivity [pyproject.toml:100]() |
| `test` | `pytest`, `hypothesis`, `pytest-xdist` | Internal testing suite [pyproject.toml:85]() |

For details on the build process and how optional dependencies are guarded at runtime, see **[Build System and Dependencies](#8.1)**.

**Sources:** [pyproject.toml:1-144](), [environment.yml:9-14]()

---

## Testing and Code Quality

Pandas maintains a rigorous testing and linting regime enforced through GitHub Actions and local pre-commit hooks.

### Testing Framework
The primary testing tool is `pytest` [pyproject.toml:85](). The suite is partitioned using markers to manage execution time and environment requirements:
- **Markers**: `slow`, `network`, `db`, `single_cpu`, and `clipboard` [pyproject.toml:167-168]().
- **CI Matrices**: Tests run across Ubuntu (x86 and ARM), Windows, macOS, and Pyodide [.github/workflows/unit-tests.yml:23-112]().
- **Benchmarks**: Performance regressions are tracked using `asv` (Airspeed Velocity) [environment.yml:72](), [.github/workflows/code-checks.yml:85-117]().

### Code Quality Tools
- **Ruff**: Handles both linting and formatting, replacing several older tools [pyproject.toml:200-262](), [.pre-commit-config.yaml:21-35]().
- **Mypy & Pyright**: Perform static type analysis [pyproject.toml:652-876](), [.pre-commit-config.yaml:113-139]().
- **Pre-commit**: Orchestrates these checks locally before every commit [.pre-commit-config.yaml:1-20]().

For details on writing tests, using the `_testing` module, and CI configurations, see **[Testing and Code Quality](#8.2)**.

**Sources:** [.github/workflows/unit-tests.yml:1-183](), [.pre-commit-config.yaml:21-149](), [pyproject.toml:160-171]()

---

## Extending Pandas

Pandas provides a formal infrastructure for third-party libraries to extend its functionality without modifying the core codebase.

### Extension Points
1. **Custom Types**: By subclassing `ExtensionDtype` and `ExtensionArray`, developers can create new data types (e.g., Cyber IP addresses, Geometry shapes) that behave like native pandas types.
2. **Plotting Backends**: Libraries like `hvplot` or `plotly` can register as backends via entry points [pyproject.toml:81-82]().
3. **Interchange Protocol**: Support for the `DataFrame` Interchange Protocol allows zero-copy data exchange between different DataFrame libraries.

For a guide on implementing these interfaces, see **[Extending Pandas with Custom Types](#8.3)**.

**Sources:** [pyproject.toml:81-82](), [.pre-commit-config.yaml:150-155]()

---

## CI/CD Pipeline Flow

The following diagram maps the CI/CD lifecycle from a Pull Request to a released Wheel.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant CIBW as cibuildwheel
    participant PyPI as PyPI/Anaconda

    Dev->>GHA: Submit PR
    activate GHA
    GHA->>GHA: Run Code Checks (Ruff, Mypy)
    GHA->>GHA: Run Unit Tests (Pytest)
    GHA->>GHA: Run Doc Build
    GHA-->>Dev: Feedback / Status
    deactivate GHA

    Note over GHA: On Merge to Main or Release Tag
    
    GHA->>CIBW: Trigger Wheel Build
    activate CIBW
    CIBW->>CIBW: Compile Cython (Meson)
    CIBW->>CIBW: Bundle Shared Libs (delvewheel/auditwheel)
    CIBW->>GHA: Upload Artifacts
    deactivate CIBW
    
    GHA->>PyPI: Publish sdist & wheels
```
**Sources:** [.github/workflows/wheels.yml:1-180](), [.github/workflows/unit-tests.yml:1-100](), [.github/workflows/code-checks.yml:1-84]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [ci/deps/actions-311.yaml](ci/deps/actions-311.yaml)
- [doc/source/getting_started/install.rst](doc/source/getting_started/install.rst)
- [environment.yml](environment.yml)
- [meson.build](meson.build)
- [pandas/_libs/include/pandas/parser/pd_parser.h](pandas/_libs/include/pandas/parser/pd_parser.h)
- [pandas/_libs/include/pandas/parser/tokenizer.h](pandas/_libs/include/pandas/parser/tokenizer.h)
- [pandas/_libs/meson.build](pandas/_libs/meson.build)
- [pandas/_libs/parsers.pyx](pandas/_libs/parsers.pyx)
- [pandas/_libs/src/parser/fast_float_strtod.cpp](pandas/_libs/src/parser/fast_float_strtod.cpp)
- [pandas/_libs/src/parser/tokenizer.c](pandas/_libs/src/parser/tokenizer.c)
- [pandas/_libs/tslibs/meson.build](pandas/_libs/tslibs/meson.build)
- [pandas/_libs/window/meson.build](pandas/_libs/window/meson.build)
- [pandas/compat/_optional.py](pandas/compat/_optional.py)
- [pandas/meson.build](pandas/meson.build)
- [pandas/tests/io/parser/test_c_parser_only.py](pandas/tests/io/parser/test_c_parser_only.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This document describes pandas' build system, dependency management, and distribution infrastructure. It covers:

- **Meson-based build system** for compiling Cython extensions and C/C++ code.
- **Dependency management** including required, optional, and development dependencies.
- **cibuildwheel** for creating cross-platform binary wheels.
- **Code quality tools** (ruff, mypy, pre-commit hooks).
- **Runtime optional dependency system** for feature detection and version enforcement.

For information about testing infrastructure, see [Testing and Code Quality](#8.2). For guidance on extending pandas with custom types, see [Extending Pandas with Custom Types](#8.3).

---

## Build System Architecture

### Meson Build Configuration

Pandas uses **Meson** (via `meson-python`) as its modern build backend. This provides faster builds, better dependency tracking, and improved cross-platform support compared to legacy setuptools.

**Build System Specification**

The build system is declared in `pyproject.toml`:

[pyproject.toml:1-15]()

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| `meson-python` | 0.19.0 | PEP 517 build backend |
| `meson` | 1.10.1 | Core build system |
| `Cython` | >3.1.0 | Cython-to-C compiler |
| `numpy` | >=2.0.0 | Build-time headers (ABI compatibility) |
| `versioneer[toml]` | - | Git-based version management |

**Key Design Decisions:**

- **NumPy 2.0+ at build time**: Ensures wheels are compatible with both NumPy 1 and 2 at runtime [pyproject.toml:9-11]().
- **Cython version cap**: Prevents breakage from major Cython updates [pyproject.toml:8]().
- **Meson args for Windows**: The `--vsenv` flag is used to activate the Visual Studio environment during setup [pyproject.toml:157-158]().
- **Shared Utilities**: Uses `--shared=pandas._libs._cyutility` for Cython 3.1.0+ to reduce wheel sizes [pandas/_libs/meson.build:159-161]().

### Build Process Flow

The following diagram maps the build system components to the code entities that configure them.

**Build Configuration to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPRO["pyproject.toml<br/>[build-system]"]
        MESON_ROOT["meson.build<br/>(Root)"]
        MESON_LIBS["pandas/_libs/meson.build<br/>(Extension Modules)"]
    end
    
    subgraph "Build Tools"
        MESONPY["meson-python<br/>build-backend"]
        MESON_BIN["meson executable"]
        CYTHON["Cython compiler"]
        TEMPITA["tempita.py<br/>(Template processor)"]
    end
    
    subgraph "Source Processing"
        PYX["Cython .pyx"]
        PXI_IN["Template .pxi.in"]
        C_SRC["C/C++ Source"]
    end
    
    PYPRO --> MESONPY
    MESON_ROOT --> MESON_BIN
    MESON_LIBS --> TEMPITA
    
    TEMPITA -->|processes| PXI_IN
    MESON_BIN --> CYTHON
    
    CYTHON -->|compiles| PYX
    MESON_BIN -->|links| C_SRC
    
    subgraph "Extension Modules"
        LIB_PYX["'lib': lib.pyx"]
        PARSERS_PYX["'parsers': parsers.pyx"]
        UJSON["'_ujson': ujson.c"]
    end
    
    CYTHON -.-> LIB_PYX
    CYTHON -.-> PARSERS_PYX
    MESON_BIN -.-> UJSON
```

Sources: [pyproject.toml:1-15](), [pandas/_libs/meson.build:1-146](), [pandas/_libs/meson.build:159-161]()

---

## Dependency Management System

### Dependency Categories

Pandas organizes dependencies into distinct categories to support minimal installations while enabling rich functionality through optional extras.

**Required Dependencies**

These are the minimal dependencies needed for pandas to function:

[pyproject.toml:48-56]()

| Package | Minimum Version | Platform/Python Restrictions |
|---------|----------------|----------------------|
| `numpy` | 1.26.0 | Python < 3.14 |
| `numpy` | 2.3.3 | Python >= 3.14 |
| `python-dateutil` | 2.8.2 | All |
| `tzdata` | - | Windows, Emscripten only |

**Optional Dependency Extras**

Optional dependencies are grouped into pip extras defined in `[project.optional-dependencies]`:

[pyproject.toml:84-144]()

| Extra | Key Packages | Use Case |
|-------|--------------|----------|
| `performance` | `bottleneck`, `numba`, `numexpr` | Accelerated operations |
| `pyarrow` | `pyarrow>=13.0.0` | Arrow integration, string storage |
| `excel` | `openpyxl`, `python-calamine`, `xlrd` | Excel I/O [pyproject.toml:92]() |
| `parquet` / `feather` | `pyarrow>=13.0.0` | Columnar binary I/O |
| `hdf5` | `tables>=3.10.1` | HDF5 storage [pyproject.toml:96]() |
| `sql-other` / `postgresql` | `SQLAlchemy`, `adbc-driver-postgresql` | Database connectivity |
| `plot` | `matplotlib>=3.9.3` | Plotting functionality |
| `all` | (All above + others) | Full feature set [pyproject.toml:108-144]() |

Sources: [pyproject.toml:48-56](), [pyproject.toml:84-144](), [doc/source/getting_started/install.rst:141-190]()

---

## Runtime Optional Dependency System

### Version Checking and Import Logic

Pandas implements a centralized system in `pandas/compat/_optional.py` for managing optional dependencies at runtime.

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "pandas.compat._optional"
        VERSIONS["VERSIONS dict<br/>(Min versions)"]
        MAPPING["INSTALL_MAPPING dict<br/>(Import -> PyPI name)"]
        IMPORT_FUNC["import_optional_dependency()"]
        GET_VER["get_version()"]
    end

    subgraph "External Callers"
        IO_PARQUET["pandas.io.parquet"]
        CORE_STR["pandas.core.arrays.string_arrow"]
    end

    IO_PARQUET -->|calls| IMPORT_FUNC
    CORE_STR -->|calls| IMPORT_FUNC
    
    IMPORT_FUNC -->|looks up| VERSIONS
    IMPORT_FUNC -->|looks up| MAPPING
    IMPORT_FUNC -->|uses| GET_VER
    
    IMPORT_FUNC -->|raises| IMP_ERR["ImportError"]
```

**Key Implementation Details**

- **`VERSIONS`**: A dictionary mapping module names to their minimum supported versions in pandas [pandas/compat/_optional.py:22-59]().
- **`INSTALL_MAPPING`**: Maps internal import names to the actual package name required for installation (e.g., `tables` -> `pytables`) [pandas/compat/_optional.py:64-73]().
- **`import_optional_dependency`**: The main entry point. It handles `ImportError` by providing a helpful message and validates that the installed version meets the minimum requirement [pandas/compat/_optional.py:107-191]().
- **Error Handling**: Supports three modes: `raise` (default), `warn`, and `ignore` [pandas/compat/_optional.py:112-135]().

Sources: [pandas/compat/_optional.py:22-59](), [pandas/compat/_optional.py:64-73](), [pandas/compat/_optional.py:107-191]()

---

## Cross-Platform Wheel Building

### cibuildwheel Configuration

Pandas uses **cibuildwheel** to automate the creation of binary wheels for Linux, macOS, and Windows.

**Configuration Highlights** [pyproject.toml:160-202]()

- **Skip Architectures**: Skips `i686`, `ppc64le`, and `s390x` [pyproject.toml:161]().
- **Free-threading**: Explicitly enables `cpython-freethreading` builds [pyproject.toml:170]().
- **Stripping**: Uses `LDFLAGS="-Wl,--strip-all"` to reduce wheel size on Linux, but disables stripping on macOS due to linker limitations [pyproject.toml:163, 194-198]().
- **Windows Repair**: Uses `delvewheel` to bundle external DLLs into the wheel [pyproject.toml:174, 179]().
- **Test Command**: Runs a filtered subset of the test suite (excluding `network`, `db`, `slow`, and `clipboard` tests) to ensure wheel integrity [pyproject.toml:165-169]().

Sources: [pyproject.toml:160-202]()

---

## Development Infrastructure

### Environment and Code Quality

**Development Environments**
- **Conda**: Defined in `environment.yml`, including build, test, and documentation dependencies [environment.yml:1-131]().
- **Pip**: Auto-generated `requirements-dev.txt` for pip-based workflows [requirements-dev.txt:1-88]().

**Pre-Commit Hooks** [.pre-commit-config.yaml:1-318]()
Pandas enforces code quality via numerous hooks:
- **Ruff**: Primary linter and formatter [pyproject.toml:204-392]().
- **Cython-lint**: Specific linting for `.pyx` and `.pxd` files [.pre-commit-config.yaml:48-52]().
- **Clang-format**: Formats C/C++ code in `pandas/_libs/src` and `include` [.pre-commit-config.yaml:94-100]().
- **Meson-fmt**: Ensures consistent formatting of `meson.build` files [.pre-commit-config.yaml:101-105]().
- **Custom Scripts**: Includes checks for inconsistent namespace usage and unwanted patterns [.pre-commit-config.yaml:150-183]().

### Versioning with Versioneer

Pandas uses `versioneer` for Git-based versioning. Configuration is stored in `pyproject.toml` [pyproject.toml:149-155](). It dynamically generates `pandas/_version.py` based on Git tags (prefixed with `v`).

Sources: [environment.yml:1-131](), [requirements-dev.txt:1-88](), [.pre-commit-config.yaml:1-318](), [pyproject.toml:149-155]()

---

# Page: Testing and Code Quality

# Testing and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cache-cleanup-daily.yml](.github/workflows/cache-cleanup-daily.yml)
- [.github/workflows/cache-cleanup.yml](.github/workflows/cache-cleanup.yml)
- [.github/workflows/code-checks.yml](.github/workflows/code-checks.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/comment-commands.yml](.github/workflows/comment-commands.yml)
- [.github/workflows/deprecation-tracking-bot.yml](.github/workflows/deprecation-tracking-bot.yml)
- [.github/workflows/docbuild-and-upload.yml](.github/workflows/docbuild-and-upload.yml)
- [.github/workflows/package-checks.yml](.github/workflows/package-checks.yml)
- [.github/workflows/stale-pr.yml](.github/workflows/stale-pr.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [asv_bench/benchmarks/algorithms.py](asv_bench/benchmarks/algorithms.py)
- [asv_bench/benchmarks/ctors.py](asv_bench/benchmarks/ctors.py)
- [asv_bench/benchmarks/dtypes.py](asv_bench/benchmarks/dtypes.py)
- [asv_bench/benchmarks/frame_ctor.py](asv_bench/benchmarks/frame_ctor.py)
- [asv_bench/benchmarks/frame_methods.py](asv_bench/benchmarks/frame_methods.py)
- [asv_bench/benchmarks/gil.py](asv_bench/benchmarks/gil.py)
- [asv_bench/benchmarks/groupby.py](asv_bench/benchmarks/groupby.py)
- [asv_bench/benchmarks/index_object.py](asv_bench/benchmarks/index_object.py)
- [asv_bench/benchmarks/io/csv.py](asv_bench/benchmarks/io/csv.py)
- [asv_bench/benchmarks/io/excel.py](asv_bench/benchmarks/io/excel.py)
- [asv_bench/benchmarks/libs.py](asv_bench/benchmarks/libs.py)
- [asv_bench/benchmarks/replace.py](asv_bench/benchmarks/replace.py)
- [asv_bench/benchmarks/reshape.py](asv_bench/benchmarks/reshape.py)
- [asv_bench/benchmarks/series_methods.py](asv_bench/benchmarks/series_methods.py)
- [asv_bench/benchmarks/tslibs/timedelta.py](asv_bench/benchmarks/tslibs/timedelta.py)
- [doc/source/reference/testing.rst](doc/source/reference/testing.rst)
- [pandas/_config/config.py](pandas/_config/config.py)
- [pandas/_libs/testing.pyx](pandas/_libs/testing.pyx)
- [pandas/_testing/__init__.py](pandas/_testing/__init__.py)
- [pandas/_testing/_warnings.py](pandas/_testing/_warnings.py)
- [pandas/_testing/asserters.py](pandas/_testing/asserters.py)
- [pandas/_testing/contexts.py](pandas/_testing/contexts.py)
- [pandas/conftest.py](pandas/conftest.py)
- [pandas/errors/__init__.py](pandas/errors/__init__.py)
- [pandas/io/formats/csvs.py](pandas/io/formats/csvs.py)
- [pandas/tests/config/test_config.py](pandas/tests/config/test_config.py)
- [pandas/tests/frame/methods/test_to_csv.py](pandas/tests/frame/methods/test_to_csv.py)
- [pandas/tests/frame/methods/test_value_counts.py](pandas/tests/frame/methods/test_value_counts.py)
- [pandas/tests/frame/test_block_internals.py](pandas/tests/frame/test_block_internals.py)
- [pandas/tests/indexing/multiindex/test_chaining_and_caching.py](pandas/tests/indexing/multiindex/test_chaining_and_caching.py)
- [pandas/tests/indexing/multiindex/test_setitem.py](pandas/tests/indexing/multiindex/test_setitem.py)
- [pandas/tests/indexing/test_chaining_and_caching.py](pandas/tests/indexing/test_chaining_and_caching.py)
- [pandas/tests/test_errors.py](pandas/tests/test_errors.py)
- [pandas/tests/util/test_assert_almost_equal.py](pandas/tests/util/test_assert_almost_equal.py)
- [pandas/tests/util/test_assert_frame_equal.py](pandas/tests/util/test_assert_frame_equal.py)
- [pandas/tests/util/test_assert_index_equal.py](pandas/tests/util/test_assert_index_equal.py)
- [pandas/tests/util/test_assert_interval_array_equal.py](pandas/tests/util/test_assert_interval_array_equal.py)
- [pandas/tests/util/test_assert_produces_warning.py](pandas/tests/util/test_assert_produces_warning.py)
- [pandas/tests/util/test_assert_series_equal.py](pandas/tests/util/test_assert_series_equal.py)
- [pandas/tests/util/test_rewrite_warning.py](pandas/tests/util/test_rewrite_warning.py)
- [pandas/util/_exceptions.py](pandas/util/_exceptions.py)
- [pandas/util/_test_decorators.py](pandas/util/_test_decorators.py)
- [scripts/check_for_inconsistent_pandas_namespace.py](scripts/check_for_inconsistent_pandas_namespace.py)
- [scripts/check_test_naming.py](scripts/check_test_naming.py)
- [scripts/pandas_errors_documented.py](scripts/pandas_errors_documented.py)
- [scripts/sort_whatsnew_note.py](scripts/sort_whatsnew_note.py)
- [scripts/tests/test_check_test_naming.py](scripts/tests/test_check_test_naming.py)
- [scripts/tests/test_inconsistent_namespace_check.py](scripts/tests/test_inconsistent_namespace_check.py)
- [scripts/tests/test_sort_whatsnew_note.py](scripts/tests/test_sort_whatsnew_note.py)
- [scripts/tests/test_validate_exception_location.py](scripts/tests/test_validate_exception_location.py)
- [scripts/tests/test_validate_min_versions_in_sync.py](scripts/tests/test_validate_min_versions_in_sync.py)
- [scripts/tests/test_validate_unwanted_patterns.py](scripts/tests/test_validate_unwanted_patterns.py)
- [scripts/validate_exception_location.py](scripts/validate_exception_location.py)
- [scripts/validate_unwanted_patterns.py](scripts/validate_unwanted_patterns.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure, code quality tools, and validation mechanisms used in pandas development. It covers the `pytest` test suite, linting and type checking tools (Ruff, mypy), CI/CD workflows (GitHub Actions), and validation mechanisms. It also details internal testing utilities, the `_testing` module, and the ASV benchmark suite.

---

## Testing Infrastructure

### pytest and conftest.py

Pandas uses `pytest` as its primary testing framework. The root configuration is managed in `pandas/conftest.py`, which handles fixture definition, global settings, and doctest modifications.

**Key Infrastructure Components:**

| Component | File Path | Role |
|-----------|-----------|------|
| **Root Config** | [pandas/conftest.py:1-19]() | Defines sections for fixtures (Series, DataFrames, Indices), time zones, and dtypes. |
| **Option Parsing** | [pandas/conftest.py:104-109]() | Adds custom command line options like `--no-strict-data-files`. |
| **Doctest Hack** | [pandas/conftest.py:112-131]() | Modifies `doctest.DocTestFinder` to ensure methods with modified `__module__` attributes are still tested. |
| **Warning Filters** | [pandas/conftest.py:152-208]() | Implements `pytest_collection_modifyitems` to filter specific warnings from doctests (e.g., deprecations, divide by zero). |
| **Hypothesis Profiles** | [pandas/conftest.py:211-220]() | Registers the `pandas_ci` profile for property-based testing with reduced example counts for speed. |

### The _testing Module

Pandas provides a robust internal testing module, `pandas._testing` (aliased as `tm` in most tests), which contains specialized assertion functions and data generators.

**Assertion Helpers** [pandas/_testing/asserters.py:73-550]():
- `assert_almost_equal`: Checks approximate equality for numbers, Series, and DataFrames [pandas/_testing/asserters.py:73-154]().
- `assert_index_equal`: Validates Index objects, including `exact` type checking and name validation [pandas/_testing/asserters.py:189-236]().
- `assert_series_equal` / `assert_frame_equal`: Deep comparison of data structures, including dtypes, attributes, and data alignment.
- `assert_produces_warning`: Context manager to ensure specific warnings (or no warnings) are raised [pandas/_testing/_warnings.py:1-50]().

**Data Generation and Constants** [pandas/_testing/__init__.py:94-185]():
- **Dtype Groups**: Collections like `ALL_INT_DTYPES`, `FLOAT_EA_DTYPES`, and `DATETIME64_DTYPES` used for parameterized testing [pandas/_testing/__init__.py:100-113]().
- **Null Objects**: A standard list of NA-like objects (`None`, `np.nan`, `pd.NA`, `pd.NaT`) for missing value tests [pandas/_testing/__init__.py:166]().

### Test Decorators

The `pandas.util._test_decorators` module (often imported as `td`) provides markers to skip tests based on environment or dependency availability.

```python
import pandas.util._test_decorators as td

@td.skip_if_no("pyarrow")
def test_arrow_feature():
    ...
```

Sources: [pandas/conftest.py:1-220](), [pandas/_testing/asserters.py:73-236](), [pandas/_testing/__init__.py:94-185](), [pandas/util/_test_decorators.py:1-50]()

---

## Testing Infrastructure Diagram

This diagram bridges the natural language requirements of a test suite to the specific code entities in the `pandas` testing stack.

```mermaid
graph TD
    subgraph "Test Entry Points"
        RUN["pytest CLI"]
        PD_TEST["pd.test()"]
    end

    subgraph "Configuration Layer"
        CONF["pandas/conftest.py"]
        PYPROJ["pyproject.toml"]
        DECO["pandas/util/_test_decorators.py"]
    end

    subgraph "Execution & Validation"
        TM["pandas._testing"]
        ASSERTS["_testing/asserters.py"]
        WARNS["_testing/_warnings.py"]
        CTX["_testing/contexts.py"]
    end

    subgraph "Data Entities"
        SERIES["pd.Series"]
        FRAME["pd.DataFrame"]
        INDEX["pd.Index"]
    end

    RUN --> CONF
    PD_TEST --> RUN
    CONF --> DECO
    
    RUN --> ASSERTS
    ASSERTS --> SERIES
    ASSERTS --> FRAME
    ASSERTS --> INDEX
    
    TM --> ASSERTS
    TM --> WARNS
    TM --> CTX
```

Sources: [pandas/conftest.py:1-50](), [pandas/_testing/asserters.py:73-131](), [pandas/_testing/__init__.py:1-66]()

---

## Code Quality and Linting

Pandas enforces code quality through a combination of static analysis tools and custom validation scripts.

### Ruff and Mypy
- **Ruff**: Used for extremely fast linting and formatting. It replaces several previous tools (flake8, isort). Configuration is centralized in `pyproject.toml`.
- **mypy**: Performs static type checking. Pandas is in the process of increasing type coverage, with strictness settings managed per-module in `pyproject.toml`.

### Pre-commit Hooks
The `.pre-commit-config.yaml` file orchestrates several checks before code is committed:
1. **Standard Linters**: Ruff, codespell (spelling), and cython-lint.
2. **Custom Validators**: Located in `scripts/`, these catch pandas-specific anti-patterns.
   - `validate_unwanted_patterns.py`: Uses `ast` and `tokenize` to find complex patterns like private function usage across modules [scripts/validate_unwanted_patterns.py:97-144]() or incorrectly placed whitespace in concatenated strings [scripts/validate_unwanted_patterns.py:176-245]().

### Unwanted Pattern Detection
The `validate_unwanted_patterns.py` script maintains a list of `PRIVATE_IMPORTS_TO_IGNORE` [scripts/validate_unwanted_patterns.py:28-58]() and `PRIVATE_FUNCTIONS_ALLOWED` [scripts/validate_unwanted_patterns.py:94]() to balance strictness with practical necessity.

Sources: [scripts/validate_unwanted_patterns.py:1-245](), [.pre-commit-config.yaml:1-100]()

---

## CI/CD Workflows

Pandas utilizes GitHub Actions for its primary CI/CD pipeline, spanning unit tests, wheel builds, and documentation generation.

### Unit Tests Workflow
The `unit-tests.yml` workflow executes the test suite across a matrix of platforms (Ubuntu, ARM) and environments (Python 3.11-3.14) [.github/workflows/unit-tests.yml:23-35]().

**Key Features:**
- **Services**: Spins up `mysql`, `postgres`, and `moto` (S3 mock) containers for integration tests [.github/workflows/unit-tests.yml:102-135]().
- **Parallelization**: Uses `pytest-xdist` with `numprocesses: 'auto'` for standard tests, while isolating `single_cpu` tests [.github/workflows/unit-tests.yml:170-195]().
- **Specialized Jobs**: Includes "Downstream Compat", "Minimum Versions", "Freethreading", and "Numpy Nightly" to ensure stability against the ecosystem [.github/workflows/unit-tests.yml:36-91]().

### Wheel Builder
The `wheels.yml` workflow uses `cibuildwheel` to build and test wheels for multiple architectures and Python versions [.github/workflows/wheels.yml:80-107]().
- **Build Strategy**: Builds a source distribution (`sdist`) first, then builds wheels from that `sdist` to ensure consistency [.github/workflows/wheels.yml:36-81]().
- **Platforms**: Supports `manylinux`, `musllinux`, `macosx` (Intel/ARM), and `windows` (AMD64/ARM64) [.github/workflows/wheels.yml:98-106]().

### Code Checks and Benchmarks
The `code-checks.yml` workflow runs:
- **Doctests**: Verified via `ci/code_checks.sh doctests` [.github/workflows/code-checks.yml:52-54]().
- **ASV Benchmarks**: Runs the Airspeed Velocity suite in a "quick" mode to catch performance regressions [.github/workflows/code-checks.yml:112-116]().

Sources: [.github/workflows/unit-tests.yml:1-195](), [.github/workflows/wheels.yml:1-175](), [.github/workflows/code-checks.yml:1-116]()

---

## Validation Mechanisms Diagram

This diagram shows how a code change flows through various validation gates before being merged.

```mermaid
graph LR
    subgraph "Local Validation"
        PRE["Pre-commit Hooks"]
        VAL_PATT["validate_unwanted_patterns.py"]
        RUFF["Ruff Lint"]
    end

    subgraph "CI Pipeline (GitHub Actions)"
        UT["unit-tests.yml"]
        WHEEL["wheels.yml"]
        CHECK["code-checks.yml"]
    end

    subgraph "Performance Gate"
        ASV["ASV Benchmarks"]
    end

    CODE[("Code Change")] --> PRE
    PRE --> VAL_PATT
    PRE --> RUFF
    
    VAL_PATT --> UT
    RUFF --> UT
    
    UT --> CHECK
    CHECK --> ASV
    UT --> WHEEL
```

Sources: [.github/workflows/unit-tests.yml:1-50](), [.github/workflows/code-checks.yml:1-116](), [scripts/validate_unwanted_patterns.py:1-50]()

---

## Performance Benchmarking (ASV)

Pandas uses `asv` (Airspeed Velocity) to track performance over time. Benchmarks are located in the `asv_bench/benchmarks/` directory.

**Benchmark Categories:**
- **GroupBy**: Tests aggregations, transformations, and apply operations. Includes a `method_blocklist` for types that don't support specific reductions [asv_bench/benchmarks/groupby.py:20-56]().
- **Numba Acceleration**: Tracks performance of Numba-jitted kernels vs. standard Cython paths [asv_bench/benchmarks/groupby.py:59-90]().
- **I/O**: Benchmarks for `read_csv`, `to_csv`, and other formats [asv_bench/benchmarks/io/csv.py:1-50]().

**Execution in CI** [asv_bench/benchmarks/groupby.py:112-116]():
The benchmarks are run with `--quick --dry-run` to ensure they are functional without consuming excessive CI resources.

Sources: [asv_bench/benchmarks/groupby.py:1-260](), [.github/workflows/code-checks.yml:112-116]()

---

# Page: Extending Pandas with Custom Types

# Extending Pandas with Custom Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [doc/_templates/sidebar-nav-bs.html](doc/_templates/sidebar-nav-bs.html)
- [doc/source/conf.py](doc/source/conf.py)
- [doc/source/development/contributing.rst](doc/source/development/contributing.rst)
- [doc/source/development/contributing_codebase.rst](doc/source/development/contributing_codebase.rst)
- [doc/source/development/contributing_documentation.rst](doc/source/development/contributing_documentation.rst)
- [doc/source/development/contributing_environment.rst](doc/source/development/contributing_environment.rst)
- [doc/source/development/debugging_extensions.rst](doc/source/development/debugging_extensions.rst)
- [doc/source/development/maintaining.rst](doc/source/development/maintaining.rst)
- [doc/source/getting_started/overview.rst](doc/source/getting_started/overview.rst)
- [doc/source/reference/aliases.rst](doc/source/reference/aliases.rst)
- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [doc/source/whatsnew/v2.0.1.rst](doc/source/whatsnew/v2.0.1.rst)
- [doc/source/whatsnew/v2.0.2.rst](doc/source/whatsnew/v2.0.2.rst)
- [doc/source/whatsnew/v2.2.1.rst](doc/source/whatsnew/v2.2.1.rst)
- [pandas/__init__.py](pandas/__init__.py)
- [pandas/api/typing/__init__.py](pandas/api/typing/__init__.py)
- [pandas/api/typing/aliases.py](pandas/api/typing/aliases.py)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/interchange/buffer.py](pandas/core/interchange/buffer.py)
- [pandas/core/interchange/column.py](pandas/core/interchange/column.py)
- [pandas/core/interchange/dataframe.py](pandas/core/interchange/dataframe.py)
- [pandas/core/interchange/dataframe_protocol.py](pandas/core/interchange/dataframe_protocol.py)
- [pandas/core/interchange/from_dataframe.py](pandas/core/interchange/from_dataframe.py)
- [pandas/core/interchange/utils.py](pandas/core/interchange/utils.py)
- [pandas/tests/api/test_api.py](pandas/tests/api/test_api.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/frame/methods/test_convert_dtypes.py](pandas/tests/frame/methods/test_convert_dtypes.py)
- [pandas/tests/interchange/test_impl.py](pandas/tests/interchange/test_impl.py)
- [pandas/tests/interchange/test_spec_conformance.py](pandas/tests/interchange/test_spec_conformance.py)
- [pandas/tests/interchange/test_utils.py](pandas/tests/interchange/test_utils.py)
- [pandas/tests/io/parser/usecols/test_strings.py](pandas/tests/io/parser/usecols/test_strings.py)
- [pandas/tests/series/methods/test_convert_dtypes.py](pandas/tests/series/methods/test_convert_dtypes.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)
- [pandas/tests/test_downstream.py](pandas/tests/test_downstream.py)
- [web/pandas/community/benchmarks.md](web/pandas/community/benchmarks.md)
- [web/pandas/versions.json](web/pandas/versions.json)

</details>



## Purpose and Scope

This page documents the extension array interface that allows third-party developers to create custom data types that integrate seamlessly with pandas. It covers the `ExtensionArray` and `ExtensionDtype` base classes, required and optional methods, common implementation patterns, and registration mechanisms.

For information about pandas' built-in extension types (Categorical, Sparse, etc.), see **3.4 Specialized Array Implementations**. For details about the PyArrow integration, see **3.3 PyArrow Integration and String Handling**.

---

## Overview of the Extension System

The pandas extension system enables custom array types to function as first-class citizens within DataFrames and Series. Extension arrays are stored directly without coercion to NumPy object dtype, providing better performance and type safety for domain-specific data.

### Architecture

Title: Extension Array System Architecture
```mermaid
graph TB
    subgraph "User-Facing API"
        DF["DataFrame"]
        SER["Series"]
        IDX["Index"]
    end
    
    subgraph "Extension Interface"
        EA["ExtensionArray<br/>(base class)"]
        EDT["ExtensionDtype<br/>(base class)"]
    end
    
    subgraph "Built-in Implementations"
        CAT["Categorical"]
        ARR["ArrowExtensionArray"]
        MASKED["BaseMaskedArray"]
        SPARSE["SparseArray"]
        INTERVAL["IntervalArray"]
    end
    
    subgraph "Custom Implementations"
        CUSTOM_EA["YourCustomArray"]
        CUSTOM_DT["YourCustomDtype"]
    end
    
    DF --> EA
    SER --> EA
    IDX --> EA
    
    EA --> EDT
    
    EA --> CAT
    EA --> ARR
    EA --> MASKED
    EA --> SPARSE
    EA --> INTERVAL
    
    EA --> CUSTOM_EA
    EDT --> CUSTOM_DT
    CUSTOM_EA --> CUSTOM_DT
    
    CAT --> EDT
    ARR --> EDT
    MASKED --> EDT
```

Sources: [pandas/core/arrays/base.py:115-260](), [pandas/core/arrays/categorical.py:50-55](), [pandas/core/arrays/masked.py:127-132](), [pandas/core/arrays/sparse/array.py:79-80](), [pandas/core/arrays/interval.py:122-123]()

---

## ExtensionDtype: Defining Custom Data Types

Every `ExtensionArray` must be paired with an `ExtensionDtype` that describes the data type. The dtype provides metadata about the array's type system and enables pandas to construct arrays from various inputs.

### Core Dtype Interface

Title: ExtensionDtype Interface
```mermaid
graph LR
    subgraph "ExtensionDtype Contract"
        NAME["name: str<br/>Unique identifier"]
        TYPE["type: type<br/>Scalar type"]
        CONSTRUCT["construct_array_type()<br/>Returns array class"]
    end
    
    subgraph "Optional Attributes"
        NA_VALUE["na_value<br/>Missing value sentinel"]
        STORAGE["_metadata<br/>Hashable attributes"]
    end
    
    subgraph "Registration"
        REGISTER["@register_extension_dtype<br/>Decorator"]
        REGISTRY["pandas.api.types.pandas_dtype()<br/>Lookup function"]
    end
    
    NAME --> CONSTRUCT
    CONSTRUCT --> REGISTER
    REGISTER --> REGISTRY
```

### Required Properties and Methods

| Property/Method | Purpose | Example |
|-----------------|---------|---------|
| `name` | Unique string identifier for the dtype | `"category"`, `"Sparse[int]"`, `"interval"` |
| `type` | The scalar type for elements | `CategoricalDtypeType`, `np.int64`, `Interval` |
| `construct_array_type()` | Returns the array class associated with this dtype | Returns `Categorical` class |

Sources: [pandas/core/dtypes/dtypes.py:54-55](), [pandas/core/arrays/categorical.py:50-55](), [pandas/core/arrays/sparse/array.py:59-62](), [pandas/core/arrays/interval.py:62-65]()

---

## ExtensionArray: Implementing Custom Arrays

The `ExtensionArray` base class defines the interface for custom 1-dimensional array types. Implementations must provide specific methods while optionally overriding others for performance.

### Class Hierarchy

Title: ExtensionArray Class Hierarchy
```mermaid
graph TB
    EA["ExtensionArray<br/>(abstract base)"]
    
    subgraph "Direct Subclasses"
        NDAB["NDArrayBackedExtensionArray<br/>(helper mixin)"]
        MASKED["BaseMaskedArray<br/>(nullable arrays)"]
        CAT["Categorical"]
        SPARSE["SparseArray"]
        ARROW["ArrowExtensionArray"]
    end
    
    subgraph "NDArrayBacked Implementations"
        DTA["DatetimeArray"]
        TDA["TimedeltaArray"]
        PA["PeriodArray"]
        INTERVAL["IntervalArray"]
    end
    
    subgraph "Masked Implementations"
        INT["IntegerArray"]
        FLOAT["FloatingArray"]
        BOOL["BooleanArray"]
    end
    
    EA --> NDAB
    EA --> MASKED
    EA --> CAT
    EA --> SPARSE
    EA --> ARROW
    
    NDAB --> DTA
    NDAB --> TDA
    NDAB --> PA
    NDAB --> INTERVAL
    
    MASKED --> INT
    MASKED --> FLOAT
    MASKED --> BOOL
```

Sources: [pandas/core/arrays/base.py:115-130](), [pandas/core/arrays/_mixins.py:92-95](), [pandas/core/arrays/masked.py:127-132](), [pandas/core/arrays/categorical.py:78-83](), [pandas/core/arrays/sparse/array.py:79-80](), [pandas/core/arrays/interval.py:122-123]()

---

## Required Methods

The following methods **must** be implemented by all `ExtensionArray` subclasses. Failure to implement these will raise `AbstractMethodError`.

### Construction Methods

Title: Construction Method Usage
```mermaid
graph TD
    subgraph "Construction Interface"
        FROM_SEQ["_from_sequence(scalars, dtype, copy)<br/>Construct from sequence"]
        FROM_FACT["_from_factorized(values, original)<br/>Reconstruct after factorize"]
        FROM_STR["_from_sequence_of_strings(strings, dtype, copy)<br/>Parse from strings"]
    end
    
    subgraph "Usage Context"
        ARRAY["pd.array()"]
        IO["read_csv(), read_json()"]
        FACT["factorize()"]
    end
    
    ARRAY --> FROM_SEQ
    IO --> FROM_STR
    FACT --> FROM_FACT
```

#### `_from_sequence`

Constructs a new array from a sequence of scalars. This is the primary constructor called by `pd.array()`.

```python
@classmethod
def _from_sequence(cls, scalars, *, dtype=None, copy: bool = False) -> Self:
    # Example from BaseMaskedArray
    values, mask = cls._coerce_to_array(scalars, dtype=dtype, copy=copy)
    return cls(values, mask)
```

Sources: [pandas/core/arrays/base.py:180-181](), [pandas/core/arrays/masked.py:165-167]()

#### `_from_factorized`

Reconstructs the array after `factorize()` has been called. Must handle the integer codes returned by factorization.

```python
@classmethod
def _from_factorized(cls, values, original):
    # Example from NDArrayBackedExtensionArray
    assert values.dtype == original._ndarray.dtype
    return original._from_backing_data(values)
```

Sources: [pandas/core/arrays/base.py:158-159](), [pandas/core/arrays/_mixins.py:189-191]()

### Data Access Methods

Title: Required Data Access Interface
```mermaid
graph LR
    subgraph "Required Access Methods"
        GETITEM["__getitem__(key)<br/>Get elements by position"]
        LEN["__len__()<br/>Return array length"]
        EQ["__eq__(other)<br/>Element-wise equality"]
    end
    
    subgraph "Attributes"
        DTYPE["dtype: ExtensionDtype<br/>The dtype instance"]
        NBYTES["nbytes: int<br/>Memory usage"]
    end
    
    GETITEM --> DTYPE
    LEN --> DTYPE
```

#### `__getitem__`

Supports both scalar and array-like indexing. Must return a scalar for scalar indices and a new array for array-like indices.

```python
def __getitem__(self, item: PositionalIndexer) -> Self | Any:
    # Example from BaseMaskedArray
    item = check_array_indexer(self, item)
    newmask = self._mask[item]
    if is_bool(newmask):
        if newmask:
            return self.dtype.na_value
        return self._data[item]
    return self._simple_new(self._data[item], newmask)
```

Sources: [pandas/core/arrays/base.py:182](), [pandas/core/arrays/masked.py:219-232]()

### Data Manipulation Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `isna()` | Return boolean array indicating missing values | `ndarray[bool]` |
| `take(indices, allow_fill, fill_value)` | Take elements by position with optional fill | `ExtensionArray` |
| `copy()` | Return a deep copy of the array | `ExtensionArray` |
| `_concat_same_type(to_concat)` | Concatenate multiple arrays of this type | `ExtensionArray` |

#### Key Implementation: `take`

The `take` method is critical for indexing operations and must handle both standard indexing and "fill" semantics for missing indices.

```python
def take(self, indices: TakeIndexer, *, allow_fill: bool = False, fill_value: Any = None, axis: AxisInt = 0) -> Self:
    # Example from NDArrayBackedExtensionArray
    if allow_fill:
        fill_value = self._validate_scalar(fill_value)
    new_data = take(self._ndarray, indices, allow_fill=allow_fill, fill_value=fill_value, axis=axis)
    return self._from_backing_data(new_data)
```

Sources: [pandas/core/arrays/base.py:188](), [pandas/core/arrays/_mixins.py:159-177]()

---

## Optional Methods for Better Performance

While the required methods enable basic functionality, overriding optional methods can significantly improve performance and provide better integration with pandas operations.

### Recommended Overrides

Title: Optional Performance Methods
```mermaid
graph TB
    subgraph "Performance Critical"
        FILLNA["fillna()<br/>Fill missing values"]
        DROPNA["dropna()<br/>Remove missing values"]
        UNIQUE["unique()<br/>Get unique values"]
        FACTORIZE["factorize()<br/>Encode as integers"]
    end
    
    subgraph "Sorting and Searching"
        ARGSORT["argsort()<br/>Return sorting indices"]
        SEARCHSORTED["searchsorted()<br/>Find insertion points"]
        VALS_ARGSORT["_values_for_argsort()<br/>Transform for sorting"]
    end
    
    subgraph "Reductions"
        REDUCE["_reduce(name, skipna, **kwargs)<br/>Reduction operations"]
        ACCUMULATE["_accumulate(name, skipna, **kwargs)<br/>Cumulative operations"]
    end
    
    FILLNA --> REDUCE
    ARGSORT --> VALS_ARGSORT
    FACTORIZE --> UNIQUE
```

### Reduction Operations

The `_reduce` method handles aggregations like `sum`, `mean`, etc.

```python
def _reduce(self, name: str, *, skipna: bool = True, **kwargs):
    # Base implementation raises AbstractMethodError
    raise AbstractMethodError(self)
```

Sources: [pandas/core/arrays/base.py:165](), [pandas/core/arrays/masked.py:31]()

---

## Common Implementation Patterns

### Pattern 1: NDArrayBackedExtensionArray

Use this pattern when your data is backed by a single NumPy array.

Title: NDArrayBacked Pattern
```mermaid
graph TB
    subgraph "NDArrayBackedExtensionArray Pattern"
        NDAB["NDArrayBackedExtensionArray"]
        NDARRAY["self._ndarray: np.ndarray<br/>Backing storage"]
        DTYPE["self._dtype: ExtensionDtype<br/>Type information"]
    end
    
    subgraph "Provided Functionality"
        SHAPE["shape, ndim, size properties"]
        RESHAPE["reshape, ravel methods"]
        ITER["__iter__, __array__ protocols"]
    end
    
    NDAB --> NDARRAY
    NDAB --> DTYPE
    NDAB --> SHAPE
    NDAB --> RESHAPE
    NDAB --> ITER
```

Sources: [pandas/core/arrays/_mixins.py:92-110]()

### Pattern 2: BaseMaskedArray

Use this pattern for nullable arrays where missing values are tracked with a boolean mask.

Title: BaseMaskedArray Pattern
```mermaid
graph TB
    subgraph "BaseMaskedArray Pattern"
        BMA["BaseMaskedArray"]
        DATA["self._data: np.ndarray<br/>Actual values"]
        MASK["self._mask: np.ndarray[bool]<br/>Missing value mask"]
    end
    
    subgraph "Mask Semantics"
        TRUE["mask[i] = True<br/>→ Missing value"]
        FALSE["mask[i] = False<br/>→ Valid value"]
    end
    
    subgraph "Automatic Handling"
        REDUCE_MASK["Masked reductions"]
        ACCUM_MASK["Masked accumulations"]
        ARITH_MASK["Masked arithmetic"]
    end
    
    BMA --> DATA
    BMA --> MASK
    MASK --> TRUE
    MASK --> FALSE
    BMA --> REDUCE_MASK
    BMA --> ACCUM_MASK
    BMA --> ARITH_MASK
```

Sources: [pandas/core/arrays/masked.py:127-143](), [pandas/core/array_algos/masked_reductions.py:1-20]()

---

## Registration and Integration

### Registering Your Dtype

To allow pandas to recognize your custom dtype by string name, it should be registered. This is typically done in the `pandas.core.dtypes.dtypes` module or via third-party registration.

Sources: [pandas/core/dtypes/dtypes.py:1-100]()

### Integration with Algorithms

Many core algorithms like `factorize`, `unique`, and `isin` dispatch directly to `ExtensionArray` methods if present.

```python
def factorize(values, sort: bool = False, use_na_sentinel: bool = True, size_hint: int | None = None):
    # Dispatches to ExtensionArray.factorize if applicable
    ...
```

Sources: [pandas/core/algorithms.py:650-700](), [pandas/core/arrays/base.py:209-210]()

### DataFrame Interchange Protocol

Pandas supports the DataFrame Interchange Protocol, which allows for zero-copy (where possible) data exchange between different DataFrame libraries. Custom types should ensure they are compatible with this protocol if they intend to be shared across libraries.

Sources: [pandas/core/interchange/dataframe_protocol.py:1-50](), [pandas/api/interchange/__init__.py:1-10]()

---

## Implementation Checklist

### Minimum Requirements

✅ **ExtensionDtype**
- `name` property [pandas/core/dtypes/base.py]()
- `type` property [pandas/core/dtypes/base.py]()
- `construct_array_type()` classmethod [pandas/core/dtypes/base.py]()

✅ **ExtensionArray**
- `_from_sequence()` classmethod [pandas/core/arrays/base.py:180]()
- `_from_factorized()` classmethod [pandas/core/arrays/base.py:158]()
- `__getitem__()` method [pandas/core/arrays/base.py:182]()
- `__len__()` method [pandas/core/arrays/base.py:183]()
- `__eq__()` method [pandas/core/arrays/base.py:184]()
- `dtype` property [pandas/core/arrays/base.py:185]()
- `nbytes` property [pandas/core/arrays/base.py:186]()
- `isna()` method [pandas/core/arrays/base.py:187]()
- `take()` method [pandas/core/arrays/base.py:188]()
- `copy()` method [pandas/core/arrays/base.py:189]()
- `_concat_same_type()` classmethod [pandas/core/arrays/base.py:190]()

Sources: [pandas/core/arrays/base.py:115-260]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/code_checks.sh](ci/code_checks.sh)
- [ci/deps/actions-311.yaml](ci/deps/actions-311.yaml)
- [doc/source/reference/extensions.rst](doc/source/reference/extensions.rst)
- [doc/source/reference/offset_frequency.rst](doc/source/reference/offset_frequency.rst)
- [doc/source/user_guide/timeseries.rst](doc/source/user_guide/timeseries.rst)
- [doc/source/whatsnew/v1.5.0.rst](doc/source/whatsnew/v1.5.0.rst)
- [doc/source/whatsnew/v2.0.0.rst](doc/source/whatsnew/v2.0.0.rst)
- [doc/source/whatsnew/v2.1.0.rst](doc/source/whatsnew/v2.1.0.rst)
- [doc/source/whatsnew/v2.2.0.rst](doc/source/whatsnew/v2.2.0.rst)
- [doc/source/whatsnew/v3.0.0.rst](doc/source/whatsnew/v3.0.0.rst)
- [environment.yml](environment.yml)
- [pandas/_libs/groupby.pyi](pandas/_libs/groupby.pyi)
- [pandas/_libs/groupby.pyx](pandas/_libs/groupby.pyx)
- [pandas/_libs/lib.pyi](pandas/_libs/lib.pyi)
- [pandas/_libs/lib.pyx](pandas/_libs/lib.pyx)
- [pandas/_libs/tslibs/offsets.pyi](pandas/_libs/tslibs/offsets.pyi)
- [pandas/_libs/tslibs/offsets.pyx](pandas/_libs/tslibs/offsets.pyx)
- [pandas/core/algorithms.py](pandas/core/algorithms.py)
- [pandas/core/arrays/_mixins.py](pandas/core/arrays/_mixins.py)
- [pandas/core/arrays/arrow/array.py](pandas/core/arrays/arrow/array.py)
- [pandas/core/arrays/base.py](pandas/core/arrays/base.py)
- [pandas/core/arrays/categorical.py](pandas/core/arrays/categorical.py)
- [pandas/core/arrays/interval.py](pandas/core/arrays/interval.py)
- [pandas/core/arrays/masked.py](pandas/core/arrays/masked.py)
- [pandas/core/arrays/sparse/array.py](pandas/core/arrays/sparse/array.py)
- [pandas/core/arrays/string_.py](pandas/core/arrays/string_.py)
- [pandas/core/arrays/string_arrow.py](pandas/core/arrays/string_arrow.py)
- [pandas/core/base.py](pandas/core/base.py)
- [pandas/core/dtypes/astype.py](pandas/core/dtypes/astype.py)
- [pandas/core/dtypes/base.py](pandas/core/dtypes/base.py)
- [pandas/core/dtypes/common.py](pandas/core/dtypes/common.py)
- [pandas/core/dtypes/dtypes.py](pandas/core/dtypes/dtypes.py)
- [pandas/core/frame.py](pandas/core/frame.py)
- [pandas/core/generic.py](pandas/core/generic.py)
- [pandas/core/groupby/generic.py](pandas/core/groupby/generic.py)
- [pandas/core/groupby/groupby.py](pandas/core/groupby/groupby.py)
- [pandas/core/groupby/grouper.py](pandas/core/groupby/grouper.py)
- [pandas/core/groupby/ops.py](pandas/core/groupby/ops.py)
- [pandas/core/indexes/base.py](pandas/core/indexes/base.py)
- [pandas/core/indexes/multi.py](pandas/core/indexes/multi.py)
- [pandas/core/internals/blocks.py](pandas/core/internals/blocks.py)
- [pandas/core/internals/managers.py](pandas/core/internals/managers.py)
- [pandas/core/series.py](pandas/core/series.py)
- [pandas/tests/arrays/categorical/test_replace.py](pandas/tests/arrays/categorical/test_replace.py)
- [pandas/tests/arrays/string_/test_string.py](pandas/tests/arrays/string_/test_string.py)
- [pandas/tests/arrays/string_/test_string_arrow.py](pandas/tests/arrays/string_/test_string_arrow.py)
- [pandas/tests/base/test_conversion.py](pandas/tests/base/test_conversion.py)
- [pandas/tests/base/test_value_counts.py](pandas/tests/base/test_value_counts.py)
- [pandas/tests/copy_view/__init__.py](pandas/tests/copy_view/__init__.py)
- [pandas/tests/copy_view/test_chained_assignment_deprecation.py](pandas/tests/copy_view/test_chained_assignment_deprecation.py)
- [pandas/tests/copy_view/test_clip.py](pandas/tests/copy_view/test_clip.py)
- [pandas/tests/copy_view/test_methods.py](pandas/tests/copy_view/test_methods.py)
- [pandas/tests/copy_view/test_replace.py](pandas/tests/copy_view/test_replace.py)
- [pandas/tests/copy_view/test_util.py](pandas/tests/copy_view/test_util.py)
- [pandas/tests/copy_view/util.py](pandas/tests/copy_view/util.py)
- [pandas/tests/dtypes/test_common.py](pandas/tests/dtypes/test_common.py)
- [pandas/tests/dtypes/test_dtypes.py](pandas/tests/dtypes/test_dtypes.py)
- [pandas/tests/dtypes/test_inference.py](pandas/tests/dtypes/test_inference.py)
- [pandas/tests/extension/test_arrow.py](pandas/tests/extension/test_arrow.py)
- [pandas/tests/extension/test_string.py](pandas/tests/extension/test_string.py)
- [pandas/tests/frame/methods/test_astype.py](pandas/tests/frame/methods/test_astype.py)
- [pandas/tests/frame/methods/test_combine_first.py](pandas/tests/frame/methods/test_combine_first.py)
- [pandas/tests/groupby/aggregate/test_aggregate.py](pandas/tests/groupby/aggregate/test_aggregate.py)
- [pandas/tests/groupby/test_apply.py](pandas/tests/groupby/test_apply.py)
- [pandas/tests/groupby/test_categorical.py](pandas/tests/groupby/test_categorical.py)
- [pandas/tests/groupby/test_groupby.py](pandas/tests/groupby/test_groupby.py)
- [pandas/tests/groupby/test_groupby_dropna.py](pandas/tests/groupby/test_groupby_dropna.py)
- [pandas/tests/groupby/test_grouping.py](pandas/tests/groupby/test_grouping.py)
- [pandas/tests/groupby/test_raises.py](pandas/tests/groupby/test_raises.py)
- [pandas/tests/groupby/test_reductions.py](pandas/tests/groupby/test_reductions.py)
- [pandas/tests/groupby/test_timegrouper.py](pandas/tests/groupby/test_timegrouper.py)
- [pandas/tests/groupby/transform/test_transform.py](pandas/tests/groupby/transform/test_transform.py)
- [pandas/tests/internals/test_internals.py](pandas/tests/internals/test_internals.py)
- [pandas/tests/series/methods/test_astype.py](pandas/tests/series/methods/test_astype.py)
- [pandas/tests/test_algos.py](pandas/tests/test_algos.py)
- [pandas/tests/tseries/frequencies/test_inference.py](pandas/tests/tseries/frequencies/test_inference.py)
- [pandas/tests/tseries/offsets/test_offsets.py](pandas/tests/tseries/offsets/test_offsets.py)
- [pandas/tseries/frequencies.py](pandas/tseries/frequencies.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/validate_rst_title_capitalization.py](scripts/validate_rst_title_capitalization.py)

</details>



This page provides definitions and technical details for codebase-specific terminology, jargon, and domain concepts used within the pandas repository. It serves as a reference for onboarding engineers to understand the mapping between natural language concepts and their implementation in code.

## Core Data Structures

### NDFrame
The abstract base class for `Series` and `DataFrame`. It provides the foundational logic for axis manipulation, metadata handling, and the link to the internal `BlockManager`.
*   **Implementation**: Defined in [pandas/core/generic.py:208-234]().
*   **Key Attribute**: `_mgr`, which holds the `Manager` (usually a `BlockManager`) responsible for data storage [pandas/core/generic.py:221-231]().

### BlockManager
The internal engine that manages data storage for pandas objects. It organizes data into "Blocks" of homogeneous types to optimize memory and performance.
*   **Implementation**: [pandas/core/internals/managers.py]().
*   **Data Flow**: When a `DataFrame` is created, the constructor dispatches to functions like `dict_to_mgr` or `arrays_to_mgr` to organize the input into a `BlockManager` [pandas/core/frame.py:162-173]().

### Block
A container for a 2D (for `DataFrame`) or 1D (for `Series`) array of a single dtype. `BlockManager` typically contains multiple blocks.
*   **Implementation**: [pandas/core/internals/blocks.py]().

## Type System Jargon

### ExtensionArray (EA)
A protocol and base class that allows pandas to support data types beyond standard NumPy dtypes (e.g., Categorical, Nullable Integers, Arrow-backed types).
*   **Implementation**: [pandas/core/arrays/base.py:76-79]().
*   **Interface**: Requires methods like `__getitem__`, `__len__`, `dtype`, and `take` [pandas/core/arrays/base.py]().

### ExtensionDtype
The corresponding descriptor for an `ExtensionArray`.
*   **Implementation**: [pandas/core/dtypes/dtypes.py:1071-1074]().

### ArrowDtype
A specific `ExtensionDtype` that wraps a `pyarrow.DataType`, enabling pandas to use Apache Arrow for memory storage and compute.
*   **Implementation**: [pandas/core/dtypes/dtypes.py:1451-1454]().
*   **Backing**: Backed by `ArrowExtensionArray` [pandas/core/arrays/arrow/array.py:61-63]().

### Dedicated String Dtype
Introduced in pandas 3.0, this is the default type for string data, replacing the NumPy `object` dtype. It is typically backed by PyArrow.
*   **Code Pointer**: `StringDtype` in [pandas/core/arrays/string_.py:137-140]().
*   **Behavior**: Inferred by default in constructors [doc/source/whatsnew/v3.0.0.rst:35-39]().

## System Mapping: From Concept to Code

The following diagram bridges the gap between high-level pandas concepts and the specific classes/files that implement them.

### Data Storage Architecture
Title: "Conceptual Storage to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        DF["DataFrame"]
        COL["Column Data"]
        IDX["Labels/Index"]
    end

    subgraph "Code Entity Space"
        DF -->|"inherits"| NDF["NDFrame (pandas/core/generic.py)"]
        NDF -->|"contains"| BM["BlockManager (pandas/core/internals/managers.py)"]
        BM -->|"manages"| BLK["Block (pandas/core/internals/blocks.py)"]
        BLK -->|"wraps"| ARR["numpy.ndarray OR ExtensionArray"]
        IDX -->|"implemented by"| IDX_C["Index (pandas/core/indexes/base.py)"]
    end
```
Sources: [pandas/core/frame.py:270-278](), [pandas/core/generic.py:208-231](), [pandas/core/internals/managers.py](), [pandas/core/indexes/base.py:223-225]()

## Operations and Infrastructure

### Copy-on-Write (CoW)
A mechanism where data is shared between objects until one is modified. It ensures that indexing operations behave like copies while maintaining the performance of views.
*   **Mechanism**: Uses `BlockValuesRefs` to track references to the underlying data [pandas/core/indexes/base.py:37-38]().
*   **Implementation**: Managed within the `BlockManager` and triggered during `setitem` or inplace operations [doc/source/whatsnew/v3.0.0.rst:81-117]().

### Split-Apply-Combine
The fundamental paradigm for `GroupBy` operations.
1.  **Split**: Data is partitioned into groups based on keys via `get_grouper` [pandas/core/groupby/grouper.py]().
2.  **Apply**: A function is applied to each group (e.g., `aggregate`, `transform`, `filter`).
3.  **Combine**: Results are concatenated back into a single pandas object.
*   **Core Class**: `GroupBy` in [pandas/core/groupby/groupby.py:191-209]().

### Expression (pd.col)
A new syntax in pandas 3.0 for creating deferred expressions on columns, often used in `.assign()` or `.loc[]`.
*   **Code Pointer**: `pandas.col` [doc/source/whatsnew/v3.0.0.rst:132-143]().

### Split-Apply-Combine Data Flow
Title: "GroupBy Operation Pipeline"
```mermaid
graph LR
    subgraph "User API"
        G_CALL["df.groupby('A')"]
    end

    subgraph "Internal Logic"
        G_CALL --> GRP["get_grouper() (pandas/core/groupby/grouper.py)"]
        GRP --> OPS["BaseGrouper (pandas/core/groupby/ops.py)"]
        OPS -->|"Split"| BGRP["BinGrouper"]
        BGRP -->|"Apply"| AGG["WrappedCythonOp / SeriesApply"]
        AGG -->|"Combine"| RES["reconstruct_and_relabel_result"]
    end
```
Sources: [pandas/core/groupby/groupby.py:119-120](), [pandas/core/groupby/ops.py](), [pandas/core/apply.py:126-127]()

## Development Infrastructure Jargon

### Meson
The build system used for compiling pandas, particularly Cython extensions.
*   **Configuration**: [pyproject.toml:1-15]() and `meson.build` files.

### cibuildwheel
The tool used in CI to build and test wheels across different platforms (Linux, macOS, Windows).
*   **Configuration**: [pyproject.toml:160-171]().

### code_checks.sh
The primary shell script for running linting, import checks, and doctests in CI.
*   **File**: [ci/code_checks.sh]()

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **NaT** | "Not a Time" - the null sentinel for datetime-like data. | [pandas/_libs/tslibs/nattype.pyx]() |
| **MaskedArray** | An array that uses a separate boolean mask to track null values (used in nullable types). | [pandas/core/arrays/masked.py]() |
| **Sanitization** | The process of cleaning input data (inference, coercion) during object construction. | `sanitize_array` in [pandas/core/construction.py:140-142]() |
| **Chained Assignment** | The practice of indexing twice (e.g., `df[a][b] = 1`), which is explicitly discouraged/blocked under CoW. | [pandas/errors/cow.py:50-58]() |

Sources: [pandas/core/frame.py](), [pandas/core/generic.py](), [pandas/core/internals/managers.py](), [doc/source/whatsnew/v3.0.0.rst](), [pyproject.toml](), [ci/code_checks.sh]()