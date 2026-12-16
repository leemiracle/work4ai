<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 9 Glossary · fetched 2026-11-19 -->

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