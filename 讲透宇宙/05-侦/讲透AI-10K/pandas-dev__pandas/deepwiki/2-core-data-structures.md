<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 2 Core Data Structures · fetched 2026-11-19 -->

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

