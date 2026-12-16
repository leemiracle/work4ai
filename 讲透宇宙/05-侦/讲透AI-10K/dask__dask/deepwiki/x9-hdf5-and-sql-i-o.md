<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page HDF5 and SQL I/O · fetched 2026-11-19 -->

# HDF5 and SQL I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_compatibility.py](dask/_compatibility.py)
- [dask/_pandas_compat.py](dask/_pandas_compat.py)
- [dask/array/tests/test_xarray.py](dask/array/tests/test_xarray.py)
- [dask/dataframe/_pyarrow.py](dask/dataframe/_pyarrow.py)
- [dask/dataframe/dask_expr/io/bag.py](dask/dataframe/dask_expr/io/bag.py)
- [dask/dataframe/dask_expr/tests/test_datetime.py](dask/dataframe/dask_expr/tests/test_datetime.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/json.py](dask/dataframe/io/json.py)
- [dask/dataframe/io/orc/core.py](dask/dataframe/io/orc/core.py)
- [dask/dataframe/io/sql.py](dask/dataframe/io/sql.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)
- [dask/dataframe/io/tests/test_json.py](dask/dataframe/io/tests/test_json.py)
- [dask/dataframe/io/tests/test_orc.py](dask/dataframe/io/tests/test_orc.py)
- [dask/dataframe/io/tests/test_sql.py](dask/dataframe/io/tests/test_sql.py)
- [dask/sizeof.py](dask/sizeof.py)
- [dask/tests/test_sizeof.py](dask/tests/test_sizeof.py)

</details>



This document describes the HDF5 and SQL I/O subsystems in Dask DataFrame, which enable reading from and writing to HDF5 files and SQL databases. These I/O operations provide parallel data access while maintaining compatibility with pandas I/O interfaces. This page also covers other structured formats such as ORC and JSON.

For CSV and text-based I/O operations, see [3.1.6.2 CSV and Text I/O](). For Parquet I/O, see [3.1.6.1 Parquet I/O](). For general DataFrame I/O concepts, see [3.1.6 DataFrame I/O Operations]().

## Overview

Both HDF5 and SQL I/O systems in Dask extend pandas functionality to enable parallel reading and writing across multiple partitions. The key challenge is managing concurrent access to shared resources (files or database connections) while maintaining data consistency.

**Sources:** [dask/dataframe/io/sql.py:17-29](), [dask/dataframe/io/hdf.py:37-49]()

## HDF5 I/O Architecture

### Core Components

The HDF5 subsystem provides parallel access to HDF5 files through the `PyTables` library. The implementation wraps pandas' HDF operations with parallelization and locking mechanisms.

```mermaid
graph TB
    subgraph "Public API [hdf.py]"
        read_hdf["read_hdf()"]
        to_hdf["to_hdf()"]
    end
    
    subgraph "Read Implementation"
        build_parts["_build_parts()<br/>Build partition list"]
        get_keys["_get_keys_stops_divisions()<br/>Expand wildcards"]
        read_part["_read_hdf()<br/>Read single partition"]
        one_path["_one_path_one_key()<br/>Chunk single file"]
    end
    
    subgraph "Write Implementation"
        pd_to_hdf_wrap["_pd_to_hdf()<br/>Wrapper with locking"]
        link_fn["_link()<br/>Sequential dependency"]
    end
    
    subgraph "External/Storage"
        pd_hdf["pd.HDFStore<br/>PyTables backend"]
        files["HDF5 Files<br/>*.h5"]
    end
    
    read_hdf --> build_parts
    build_parts --> get_keys
    build_parts --> one_path
    get_keys --> pd_hdf
    read_part --> pd_hdf
    
    to_hdf --> pd_to_hdf_wrap
    pd_to_hdf_wrap --> link_fn
    pd_to_hdf_wrap --> pd_hdf
    pd_hdf --> files
```

**Sources:** [dask/dataframe/io/hdf.py:25-34](), [dask/dataframe/io/hdf.py:37-135](), [dask/dataframe/io/hdf.py:308-438](), [dask/dataframe/io/hdf.py:479-493]()

### Reading HDF5 Files

The `read_hdf()` function supports several access patterns, including single file/key access, multiple files with globbing, and multiple keys with wildcards [dask/dataframe/io/hdf.py:308-438]().

The function performs the following steps:
1. **Metadata Inference**: Reads metadata from the first file/key to determine schema.
2. **Key Expansion**: Expands wildcards in keys using `_expand_key()` [dask/dataframe/io/hdf.py:496-512]().
3. **Partition Building**: Creates partition specifications via `_build_parts()` [dask/dataframe/io/hdf.py:457-476]().
4. **Division Calculation**: Optionally computes divisions for sorted indexes.

**Sources:** [dask/dataframe/io/hdf.py:308-438](), [dask/dataframe/io/hdf.py:457-476](), [dask/dataframe/io/hdf.py:496-512]()

### Writing HDF5 Files

The `to_hdf()` function supports parallel writes. However, HDF5 write operations require careful lock management to prevent corruption. Dask only supports the pandas `'table'` format, not the `'fixed'` format [dask/dataframe/io/hdf.py:64-65]().

When writing to a single file or dataset, tasks must execute sequentially to avoid conflicts. This is achieved using the `_link()` function [dask/dataframe/io/io.py:228-234](), which creates a sequential dependency between tasks in the graph [dask/dataframe/io/hdf.py:224-267]().

**Sources:** [dask/dataframe/io/hdf.py:37-135](), [dask/dataframe/io/hdf.py:169-170](), [dask/dataframe/io/io.py:228-234]()

## SQL I/O Architecture

The SQL subsystem provides parallel reading from SQL databases using SQLAlchemy.

### Reading from SQL

Dask provides two primary ways to read from SQL: `read_sql_table` and `read_sql_query`.

*   **`read_sql_table`**: Reads an entire table. It requires an `index_col` to partition the data [dask/dataframe/io/sql.py:195-207]().
*   **`read_sql_query`**: Executes a custom query. If `divisions` or `npartitions` are not provided, Dask determines the memory footprint of the first few rows to estimate partition sizes [dask/dataframe/io/sql.py:17-35]().

```mermaid
graph TB
    subgraph "Public API [sql.py]"
        r_table["read_sql_table()"]
        r_query["read_sql_query()"]
    end
    
    subgraph "Execution Flow"
        infer["Metadata Inference<br/>(head_rows)"]
        calc_div["Division Calculation<br/>(np.linspace)"]
        chunk_read["_read_sql_chunk()"]
    end
    
    subgraph "Backend"
        sa_engine["sqlalchemy.engine"]
        pd_sql["pd.read_sql()"]
    end
    
    r_table --> infer
    r_query --> infer
    infer --> calc_div
    calc_div --> chunk_read
    chunk_read --> sa_engine
    sa_engine --> pd_sql
```

**Sources:** [dask/dataframe/io/sql.py:17-84](), [dask/dataframe/io/sql.py:122-140](), [dask/dataframe/io/sql.py:154-177](), [dask/dataframe/io/sql.py:195-212]()

### SQL Partitioning Logic

Parallelism in SQL is achieved by appending `WHERE` clauses to the SQL query for each partition. Dask calculates these boundaries using the index column:
1.  **Numeric/Datetime**: Uses `np.linspace` or `pd.date_range` to split the min/max range of the index column [dask/dataframe/io/sql.py:160-172]().
2.  **Manual Divisions**: Users can provide explicit `divisions` for non-numeric types [dask/dataframe/io/sql.py:49-55]().

**Sources:** [dask/dataframe/io/sql.py:49-55](), [dask/dataframe/io/sql.py:160-177]()

## Other I/O Formats

### ORC (Optimized Row Columnar)
Dask supports reading ORC files via `read_orc`. This typically uses the `pyarrow` engine to read stripes or files in parallel.

**Sources:** [dask/dataframe/io/orc/core.py:1-20]() (referenced), [dask/dataframe/io/tests/test_orc.py:1-10]()

### JSON
Dask can read line-delimited JSON files using `read_json`. It partitions files by byte offsets, similar to the CSV implementation, to allow parallel processing of large JSON files.

**Sources:** [dask/dataframe/io/json.py:1-15]() (referenced), [dask/dataframe/io/tests/test_json.py:1-10]()

## Memory Management and Size Estimation

Dask employs a specialized `sizeof` dispatcher to estimate the memory footprint of objects, which is critical for I/O operations that rely on `bytes_per_chunk` logic.

| Object Type | Logic |
| :--- | :--- |
| **NumPy Array** | Returns `nbytes` [dask/sizeof.py:136-140]() |
| **Pandas DataFrame** | Sums memory usage of columns and index, including deep inspection for object dtypes [dask/sizeof.py:177-197]() |
| **Python Dict** | Sums size of keys and values [dask/sizeof.py:91-98]() |

**Sources:** [dask/sizeof.py:14-21](), [dask/sizeof.py:91-98](), [dask/sizeof.py:136-140](), [dask/sizeof.py:177-197]()

## Locking Strategy

Because many I/O backends (like HDF5 or certain SQL drivers) are not thread-safe or process-safe for concurrent writes, Dask uses a locking mechanism:
*   **Threading**: Uses `threading.Lock`.
*   **Multiprocessing**: Uses `multiprocessing.Lock`.
*   **Distributed**: Uses `SerializableLock`.

Lock selection is handled automatically by `get_scheduler_lock` based on the active scheduler [dask/dataframe/io/hdf.py:20-22]().

**Sources:** [dask/dataframe/io/hdf.py:25-34](), [dask/dataframe/io/hdf.py:82-87](), [dask/dataframe/io/hdf.py:208-222]()

---

