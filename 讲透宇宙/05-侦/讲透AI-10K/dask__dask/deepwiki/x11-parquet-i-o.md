<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page Parquet I/O · fetched 2026-11-19 -->

# Parquet I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/dataframe/dask_expr/_reductions.py](dask/dataframe/dask_expr/_reductions.py)
- [dask/dataframe/dask_expr/diagnostics/_analyze.py](dask/dataframe/dask_expr/diagnostics/_analyze.py)
- [dask/dataframe/dask_expr/io/_delayed.py](dask/dataframe/dask_expr/io/_delayed.py)
- [dask/dataframe/dask_expr/io/io.py](dask/dataframe/dask_expr/io/io.py)
- [dask/dataframe/dask_expr/io/parquet.py](dask/dataframe/dask_expr/io/parquet.py)
- [dask/dataframe/dask_expr/io/tests/test_distributed.py](dask/dataframe/dask_expr/io/tests/test_distributed.py)
- [dask/dataframe/dask_expr/io/tests/test_io.py](dask/dataframe/dask_expr/io/tests/test_io.py)
- [dask/dataframe/dask_expr/io/tests/test_parquet.py](dask/dataframe/dask_expr/io/tests/test_parquet.py)
- [dask/dataframe/dask_expr/tests/test_core.py](dask/dataframe/dask_expr/tests/test_core.py)
- [dask/dataframe/io/parquet/arrow.py](dask/dataframe/io/parquet/arrow.py)
- [dask/dataframe/io/parquet/core.py](dask/dataframe/io/parquet/core.py)
- [dask/dataframe/io/parquet/utils.py](dask/dataframe/io/parquet/utils.py)
- [dask/dataframe/io/tests/test_parquet.py](dask/dataframe/io/tests/test_parquet.py)
- [dask/dataframe/io/utils.py](dask/dataframe/io/utils.py)

</details>



This page documents Dask's capabilities for reading and writing Parquet files with Dask DataFrame collections. Parquet is a columnar storage format that provides efficient data compression and encoding schemes with enhanced performance for analytics workloads.

## Overview

Dask's Parquet I/O system allows users to work with Parquet files that are larger than memory by reading and writing them in parallel chunks. The implementation leverages PyArrow as the default backend engine, providing optimized performance and compatibility with other systems like Apache Spark and Apache Arrow.

```mermaid
flowchart TB
    subgraph "Dask DataFrame Space"
        read_parquet["dd.read_parquet()"]
        to_parquet["ddf.to_parquet()"]
        read_parquet --> ParquetFunctionWrapper
        to_parquet --> ToParquetFunctionWrapper
    end

    subgraph "Engine Space"
        Engine["Engine (Abstract Base Class)"]
        ArrowDatasetEngine["ArrowDatasetEngine"]
        get_engine["get_engine()"]
        
        Engine <-- "implements" --- ArrowDatasetEngine
        get_engine --> ArrowDatasetEngine
    end

    subgraph "Execution Space"
        read_partition["read_partition()"]
        write_partition["write_partition()"]
        metadata_management["Metadata Management"]
    end

    subgraph "Storage Space"
        LocalFS["Local FileSystem"]
        S3["S3"]
        FSSpec["FSSpec"]
    end

    ParquetFunctionWrapper --> get_engine
    ToParquetFunctionWrapper --> get_engine
    ArrowDatasetEngine --> read_partition
    ArrowDatasetEngine --> write_partition
    ArrowDatasetEngine --> metadata_management
    metadata_management --> FSSpec
    read_partition --> FSSpec
    write_partition --> FSSpec
    FSSpec --> LocalFS
    FSSpec --> S3
```

Sources:
- [dask/dataframe/io/parquet/core.py:24-167]()
- [dask/dataframe/io/parquet/arrow.py:440-512]()
- [dask/dataframe/io/parquet/utils.py:15-110]()

## Engine System

Dask's Parquet I/O is built around an engine abstraction that defines the interface for reading and writing. The system uses `get_engine()` to select between implementations, with `ArrowDatasetEngine` being the primary PyArrow-based implementation.

```mermaid
classDiagram
    class Engine {
        <<Abstract>>
        +extract_filesystem()
        +read_partition()
        +write_partition()
        +initialize_write()
        +write_metadata()
        +collect_file_metadata()
        +aggregate_metadata()
    }
    
    class ArrowDatasetEngine {
        +extract_filesystem()
        +read_partition()
        +write_partition()
        +initialize_write()
        +write_metadata()
        +_collect_dataset_info()
        +_read_table()
    }
    
    class ParquetFunctionWrapper {
        -engine
        -fs
        -meta
        +project_columns()
        +__call__()
    }
    
    class ToParquetFunctionWrapper {
        -engine
        -path
        -fs
        +__call__()
    }
    
    Engine <|-- ArrowDatasetEngine
    ParquetFunctionWrapper o-- Engine
    ToParquetFunctionWrapper o-- Engine
```

Sources:
- [dask/dataframe/io/parquet/utils.py:15-110]()
- [dask/dataframe/io/parquet/arrow.py:440-512]()
- [dask/dataframe/io/parquet/core.py:24-167]()

### Engine Base Class
The `Engine` class [dask/dataframe/io/parquet/utils.py:15-293]() defines the interface:
- **`extract_filesystem()`**: Extracts filesystem objects from URL paths and storage options [dask/dataframe/io/parquet/utils.py:19-105]().
- **`read_partition()`**: Reads a single piece (row group or file) into a pandas DataFrame [dask/dataframe/io/parquet/utils.py:112-146]().
- **`write_partition()`**: Writes a single DataFrame partition to disk [dask/dataframe/io/parquet/utils.py:191-205]().

### ArrowDatasetEngine Implementation
`ArrowDatasetEngine` [dask/dataframe/io/parquet/arrow.py:440-1300]() is the default engine. It uses the PyArrow Dataset API for high-performance discovery and reading.
- **Dataset Discovery**: `_collect_dataset_info()` [dask/dataframe/io/parquet/arrow.py:901-1300]() discovers files and extracts metadata.
- **Filtering**: `_filters_to_expression()` [dask/dataframe/io/parquet/arrow.py:364-433]() converts Dask filters into PyArrow expressions for predicate pushdown.

### Function Wrappers
- **`ParquetFunctionWrapper`**: Handles partition-level reading. It supports column projection via `project_columns()` [dask/dataframe/io/parquet/core.py:61-76]().
- **`ToParquetFunctionWrapper`**: Handles partition-level writing. It uses `block_index` to generate unique filenames like `part.i.parquet` [dask/dataframe/io/parquet/core.py:148-166]().

Sources:
- [dask/dataframe/io/parquet/core.py:24-167]()
- [dask/dataframe/io/parquet/arrow.py:440-1300]()
- [dask/dataframe/io/parquet/utils.py:15-293]()

## Query Planning and Optimization

With the `dask-expr` backend, Parquet I/O benefits from logical query planning, including column projection and predicate pushdown.

### Predicate Pushdown
Filters are moved from the execution layer into the `read_parquet` call. The `apply_filters()` function [dask/dataframe/io/parquet/core.py:448-565]() uses row group statistics (min/max) to skip irrelevant data chunks.

### Column Projection
`ParquetFunctionWrapper.project_columns()` [dask/dataframe/io/parquet/core.py:61-76]() allows Dask to update the read task to only fetch required columns, reducing I/O and memory usage.

### IO Fusion
Dask-expr can fuse Parquet I/O with subsequent operations. `FusedParquetIO` [dask/dataframe/dask_expr/io/io.py:178-230]() represents a fused operation where multiple files or row groups are read and processed in a single task to reduce overhead.

Sources:
- [dask/dataframe/dask_expr/io/parquet.py:52-60]()
- [dask/dataframe/dask_expr/io/io.py:178-230]()
- [dask/dataframe/io/parquet/core.py:61-76]()
- [dask/dataframe/io/parquet/core.py:448-565]()

## Metadata Handling

Metadata is managed to facilitate fast dataset discovery and division calculation.

### Metadata Collection
Dask can read from a global `_metadata` file if present, which significantly speeds up initialization for large datasets [dask/dataframe/io/parquet/arrow.py:944-952](). If missing, Dask can aggregate metadata using `create_metadata_file()` [dask/dataframe/io/parquet/core.py:226-355]().

### Division Calculation
`sorted_columns()` [dask/dataframe/io/parquet/core.py:402-445]() identifies columns with global sorting information in the metadata to set DataFrame divisions, enabling optimized joins and indexing.

Sources:
- [dask/dataframe/io/parquet/core.py:226-355]()
- [dask/dataframe/io/parquet/core.py:402-445]()
- [dask/dataframe/io/parquet/arrow.py:944-952]()

## Partitioning and Row Groups

Parquet files are divided into Row Groups. Dask maps these to partitions based on `blocksize` and `split_row_groups` settings.

### Split Row Groups Strategy
The behavior is determined by a decision matrix in `ArrowDatasetEngine` [dask/dataframe/io/parquet/arrow.py:1005-1027]():
- **`split_row_groups=True`**: Maps each row group to a separate Dask partition.
- **`split_row_groups="adaptive"`**: Groups multiple row groups into a single partition until a `blocksize` threshold is reached [dask/dataframe/io/parquet/utils.py:754-762]().

### Hive Partitioning
Dask supports Hive-style directory structures (e.g., `year=2023/month=01/`).
- **Reading**: `PartitionObj` [dask/dataframe/io/parquet/arrow.py:176-192]() tracks partition columns discovered from directory names.
- **Writing**: `_write_partitioned()` [dask/dataframe/io/parquet/arrow.py:91-160]() handles the creation of subdirectories based on `partition_on` columns.

Sources:
- [dask/dataframe/io/parquet/arrow.py:91-160]()
- [dask/dataframe/io/parquet/arrow.py:176-192]()
- [dask/dataframe/io/parquet/arrow.py:1005-1027]()
- [dask/dataframe/io/parquet/utils.py:754-762]()

## Schema Management

Dask ensures schema consistency across partitions and provides mechanisms for type mapping.

### Type Mapping
`_get_pyarrow_dtypes()` [dask/dataframe/io/utils.py:39-90]() converts PyArrow schemas to pandas dtypes. When `dtype_backend="numpy_nullable"` is used, it applies `PYARROW_NULLABLE_DTYPE_MAPPING` [dask/dataframe/io/parquet/arrow.py:42-55]().

### Schema Consistency
When appending to a dataset, `initialize_write()` [dask/dataframe/io/parquet/arrow.py:639-763]() validates that the new data's schema matches the existing dataset to prevent corruption. `_append_row_groups()` [dask/dataframe/io/parquet/arrow.py:73-88]() raises a `RuntimeError` if schemas are inconsistent.

Sources:
- [dask/dataframe/io/parquet/arrow.py:42-55]()
- [dask/dataframe/io/parquet/arrow.py:73-88]()
- [dask/dataframe/io/parquet/arrow.py:639-763]()
- [dask/dataframe/io/utils.py:39-90]()

---

