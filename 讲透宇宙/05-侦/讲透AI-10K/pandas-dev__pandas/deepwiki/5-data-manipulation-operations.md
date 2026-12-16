<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 5 Data Manipulation Operations · fetched 2026-11-19 -->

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

