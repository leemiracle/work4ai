<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · extra page DataFrame I/O Operations · fetched 2026-11-19 -->

# DataFrame I/O Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dask/_compatibility.py](dask/_compatibility.py)
- [dask/dataframe/_pyarrow.py](dask/dataframe/_pyarrow.py)
- [dask/dataframe/dask_expr/io/bag.py](dask/dataframe/dask_expr/io/bag.py)
- [dask/dataframe/dask_expr/tests/test_datasets.py](dask/dataframe/dask_expr/tests/test_datasets.py)
- [dask/dataframe/io/csv.py](dask/dataframe/io/csv.py)
- [dask/dataframe/io/demo.py](dask/dataframe/io/demo.py)
- [dask/dataframe/io/hdf.py](dask/dataframe/io/hdf.py)
- [dask/dataframe/io/io.py](dask/dataframe/io/io.py)
- [dask/dataframe/io/orc/core.py](dask/dataframe/io/orc/core.py)
- [dask/dataframe/io/sql.py](dask/dataframe/io/sql.py)
- [dask/dataframe/io/tests/test_csv.py](dask/dataframe/io/tests/test_csv.py)
- [dask/dataframe/io/tests/test_demo.py](dask/dataframe/io/tests/test_demo.py)
- [dask/dataframe/io/tests/test_hdf.py](dask/dataframe/io/tests/test_hdf.py)
- [dask/dataframe/io/tests/test_io.py](dask/dataframe/io/tests/test_io.py)
- [dask/dataframe/io/tests/test_orc.py](dask/dataframe/io/tests/test_orc.py)
- [dask/dataframe/io/tests/test_sql.py](dask/dataframe/io/tests/test_sql.py)
- [dask/datasets.py](dask/datasets.py)
- [dask/sizeof.py](dask/sizeof.py)
- [dask/tests/test_datasets.py](dask/tests/test_datasets.py)
- [dask/tests/test_sizeof.py](dask/tests/test_sizeof.py)

</details>



This page provides an overview of how Dask DataFrames can be read from and written to various storage formats. Dask provides a familiar API similar to pandas for I/O operations but with added capabilities for parallel and distributed computing.

## Overview of DataFrame I/O in Dask

Dask DataFrame provides I/O functions for reading from and writing to various file formats, including CSV, Parquet, HDF, JSON, ORC, and SQL databases. These functions operate similarly to their pandas counterparts but work in a distributed manner, allowing you to efficiently process datasets that are larger than memory.

```mermaid
graph TD
    subgraph "DataFrame I/O Operations"
        Read["Read Operations"]
        Write["Write Operations"]
    end

    subgraph "File Formats"
        CSV["CSV Files"]
        Parquet["Parquet Files"]
        HDF["HDF5 Files"]
        JSON["JSON Files"]
        SQL["SQL Database"]
        ORC["ORC Files"]
    end

    subgraph "Storage Backends"
        Local["Local File System"]
        S3["Amazon S3"]
        GCS["Google Cloud Storage"]
        HDFS["Hadoop Distributed File System"]
        Azure["Azure Blob Storage"]
    end

    Read --> |"read_csv()\nread_table()\nread_fwf()"| CSV
    Read --> |"read_parquet()"| Parquet
    Read --> |"read_hdf()"| HDF
    Read --> |"read_json()"| JSON
    Read --> |"read_sql_table()\nread_sql_query()"| SQL
    Read --> |"read_orc()"| ORC

    Write --> |"to_csv()"| CSV
    Write --> |"to_parquet()"| Parquet
    Write --> |"to_hdf()"| HDF
    Write --> |"to_json()"| JSON
    Write --> |"to_sql()"| SQL
    Write --> |"to_orc()"| ORC

    CSV --> Local
    CSV --> S3
    CSV --> GCS
    CSV --> HDFS
    CSV --> Azure
    
    Parquet --> Local
    Parquet --> S3
    Parquet --> GCS
    Parquet --> HDFS
    Parquet --> Azure
    
    HDF --> Local
    
    JSON --> Local
    JSON --> S3
    JSON --> GCS
    JSON --> HDFS
    JSON --> Azure
    
    ORC --> Local
    ORC --> S3
    ORC --> GCS
    ORC --> HDFS
    ORC --> Azure
```

Sources:
- [dask/dataframe/io/csv.py:39-49]()
- [dask/dataframe/io/sql.py:17-29]()
- [dask/dataframe/io/hdf.py:37-49]()

## I/O Processing Flow

When reading or writing data with Dask DataFrames, the operations follow a general flow that maintains Dask's lazy computation model. Files are processed in partitions, with each partition becoming a task in the Dask task graph. For instance, reading text data involves converting raw bytes into pandas DataFrames via `pandas_read_text` [dask/dataframe/io/csv.py:39-88]().

```mermaid
flowchart TD
    subgraph "Reading Data"
        Read["read_xxx() function call"] --> FileInspection["Inspect file structure & metadata"]
        FileInspection --> Partitioning["Determine partitioning strategy"]
        Partitioning --> TaskGraph["Create task graph for reading"]
        TaskGraph --> LazyDF["Return lazy Dask DataFrame"]
        LazyDF --> Compute["Compute() called"]
        Compute --> Execution["Execute task graph"]
        Execution --> Result["Return pandas DataFrame"]
    end

    subgraph "Writing Data"
        WriteFunc["to_xxx() function call"] --> Optimize["Optimize DataFrame"]
        Optimize --> WritePartitioning["Determine output partitioning"]
        WritePartitioning --> WriteTaskGraph["Create task graph for writing"]
        WriteTaskGraph --> WriteExecution["Execute task graph"]
        WriteExecution --> Written["Write partitions to storage"]
    end
```

Sources:
- [dask/dataframe/io/csv.py:180-217]()
- [dask/dataframe/io/hdf.py:37-135]()
- [dask/dataframe/io/sql.py:17-192]()

## Creation from Existing Objects

Beyond file-based I/O, Dask provides methods to create DataFrames from in-memory objects or other Dask collections.

### From Pandas and Arrays
- `from_pandas`: Converts a pandas DataFrame into a Dask DataFrame by splitting it into `npartitions` [dask/dataframe/io/tests/test_io.py:117-129]().
- `from_dask_array`: Converts a Dask Array into a Dask DataFrame or Series. It maps array chunks to DataFrame partitions and handles index creation based on whether array shapes are known [dask/dataframe/io/io.py:102-192]().

### From Delayed and Bags
- `from_delayed`: Creates a DataFrame from a list of `dask.delayed` objects, where each delayed object represents a single partition.
- `from_bag`: Converts a Dask Bag (often used for unstructured data) into a Dask DataFrame.

Sources:
- [dask/dataframe/io/io.py:102-145]()
- [dask/dataframe/io/tests/test_io.py:117-140]()

## Parquet I/O Operations

Parquet is a columnar storage format that is highly efficient for analytics workloads. Dask provides robust support for reading and writing Parquet files through the `read_parquet()` and `to_parquet()` functions.

Key features include:
- Support for partitioned datasets (Hive partitioning).
- Column projection and predicate pushdown.
- Metadata handling via specialized engines (e.g., Arrow).

For details, see [Parquet I/O](#3.1.6.1).

Sources:
- [dask/dataframe/io/tests/test_io.py:1-20]()

## CSV and Text I/O Operations

Dask provides `read_csv()`, `read_table()`, and `read_fwf()` for working with text-based tabular formats. The implementation relies on `read_bytes` to split files into chunks of a specific `blocksize` [dask/dataframe/io/csv.py:31](), which are then parsed by `pandas_read_text` [dask/dataframe/io/csv.py:39]().

Key features:
- **Byte-based partitioning**: Large files are split by bytes rather than lines to allow parallel access.
- **Dtype Inference**: Dask samples the beginning of files to infer types, which can be overridden via the `dtype` keyword [dask/dataframe/io/csv.py:148-154]().

For details, see [CSV and Text I/O](#3.1.6.2).

Sources:
- [dask/dataframe/io/csv.py:39-88]()
- [dask/dataframe/io/csv.py:180-217]()

## HDF5 and SQL I/O Operations

### HDF5
Dask supports HDF5 through `read_hdf()` and `to_hdf()`. Unlike CSV, HDF5 operations often require a `lock` to prevent concurrency issues when writing to the same file [dask/dataframe/io/hdf.py:25-35](). It supports the `table` format for parallel access [dask/dataframe/io/hdf.py:64-65]().

### SQL
`read_sql_table` and `read_sql_query` allow reading from databases using SQLAlchemy. Partitioning is typically handled by an `index_col`, where Dask splits the range of values in that column across partitions [dask/dataframe/io/sql.py:43-59]().

For details, see [HDF5 and SQL I/O](#3.1.6.3).

Sources:
- [dask/dataframe/io/hdf.py:37-135]()
- [dask/dataframe/io/sql.py:17-84]()

## Memory Management and Size Inference

Dask uses a specialized `sizeof` dispatcher to estimate the memory footprint of objects in the task graph [dask/sizeof.py:14](). This is critical for the scheduler to manage memory limits. It includes specific logic for:
- **Pandas Objects**: Estimates size by accounting for index, columns, and deep memory usage of object dtypes [dask/sizeof.py:177-217]().
- **NumPy/PyArrow**: Uses `.nbytes` or buffer sizes for accurate estimation [dask/sizeof.py:135-140]().

Sources:
- [dask/sizeof.py:14-22]()
- [dask/sizeof.py:177-217]()

## Generating Demo Data

Dask includes utilities for generating synthetic datasets for testing and benchmarking.
- `make_timeseries`: Creates a Dask DataFrame with a `DatetimeIndex` and random data [dask/dataframe/io/demo.py:19]().
- `DatasetSpec`: A dataclass used to define the schema, number of records, and partitioning for synthetic data generation [dask/dataframe/io/demo.py:124-144]().

Sources:
- [dask/dataframe/io/demo.py:19-25]()
- [dask/dataframe/io/demo.py:124-144]()

---

