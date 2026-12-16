<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 6 I/O System · fetched 2026-11-19 -->

# I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py)
- [modin/core/io/column_stores/feather_dispatcher.py](modin/core/io/column_stores/feather_dispatcher.py)
- [modin/core/io/column_stores/parquet_dispatcher.py](modin/core/io/column_stores/parquet_dispatcher.py)
- [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)
- [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)
- [modin/core/io/text/excel_dispatcher.py](modin/core/io/text/excel_dispatcher.py)
- [modin/core/io/text/json_dispatcher.py](modin/core/io/text/json_dispatcher.py)
- [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py)
- [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)
- [modin/core/storage_formats/pandas/utils.py](modin/core/storage_formats/pandas/utils.py)
- [modin/db_conn.py](modin/db_conn.py)

</details>



The I/O System in Modin is responsible for reading and writing data from various formats, providing efficient, parallelized data ingestion and storage capabilities. This system allows Modin to load data much faster than pandas by distributing the work across multiple cores or machines, while maintaining a pandas-compatible API.

## Overview of the I/O Architecture

Modin's I/O system employs a layered architecture that handles data ingestion and storage through a series of specialized components:

```mermaid
flowchart TD
    User["User Code"] -->|"read_csv(), read_parquet(), etc."| APILayer["Pandas API Layer"]
    APILayer --> FactoryDispatcher["FactoryDispatcher"]
    FactoryDispatcher --> ExecutionFactories["Execution-Specific Factories"]
    ExecutionFactories --> IOClasses["Execution-Specific IO Classes"]
    
    subgraph "Format-Specific Dispatchers"
        IOClasses --> TextFileDisp["TextFileDispatcher"]
        IOClasses --> ColumnStoreDisp["ColumnStoreDispatcher"]
        IOClasses --> SQLDisp["SQLDispatcher"]
    end
    
    TextFileDisp --> CSVDisp["CSVDispatcher"]
    TextFileDisp --> JSONDisp["JSONDispatcher"]
    TextFileDisp --> ExcelDisp["ExcelDispatcher"]
    ColumnStoreDisp --> ParquetDisp["ParquetDispatcher"]
    ColumnStoreDisp --> FeatherDisp["FeatherDispatcher"]
    
    subgraph "Parsers"
        CSVDisp --> CSVParser["PandasCSVParser"]
        JSONDisp --> JSONParser["PandasJSONParser"]
        ExcelDisp --> ExcelParser["PandasExcelParser"]
        ParquetDisp --> ParquetParser["PandasParquetParser"]
    end
    
    Parsers --> Workers["Worker Tasks"]
    Workers --> QueryCompiler["Query Compiler"]
    QueryCompiler --> DataFrame["Modin DataFrame"]
```

Sources: [modin/pandas/io.py](modin/pandas/io.py), [modin/core/execution/dispatching/factories/dispatcher.py](modin/core/execution/dispatching/factories/dispatcher.py), [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py)

## Key Components

### Factory Dispatcher System

The Factory Dispatcher pattern is central to Modin's I/O system, enabling it to route I/O operations to the appropriate execution engine (Ray, Dask, Unidist) while maintaining a consistent API.

```mermaid
classDiagram
    class FactoryDispatcher {
        +get_factory()
        +read_csv()
        +read_parquet()
        +read_json()
        +read_sql()
        +to_csv()
        +to_parquet()
    }
    
    class BaseFactory {
        +_read_csv()
        +_read_parquet()
        +_read_json()
        +_read_sql()
        +_to_csv()
        +_to_parquet()
    }
    
    class PandasOnRayFactory {
        +io_cls: PandasOnRayIO
        +prepare()
    }
    
    class PandasOnDaskFactory {
        +io_cls: PandasOnDaskIO
        +prepare()
    }
    
    class PandasOnUnidistFactory {
        +io_cls: PandasOnUnidistIO
        +prepare()
    }
    
    FactoryDispatcher --> BaseFactory
    BaseFactory <|-- PandasOnRayFactory
    BaseFactory <|-- PandasOnDaskFactory
    BaseFactory <|-- PandasOnUnidistFactory
```

The `FactoryDispatcher` class routes I/O operations to the appropriate factory implementation based on the current execution engine (Ray, Dask, Unidist). Each factory then delegates to its corresponding I/O class for execution-specific implementation.

Sources: [modin/core/execution/dispatching/factories/dispatcher.py](modin/core/execution/dispatching/factories/dispatcher.py), [modin/core/execution/dispatching/factories/factories.py](modin/core/execution/dispatching/factories/factories.py)

### Dispatcher Hierarchy

Modin uses a hierarchy of dispatchers to handle different file formats:

```mermaid
classDiagram
    class FileDispatcher {
        +read()
        +deploy()
        +parse()
        +materialize()
        +build_query_compiler()
    }
    
    class TextFileDispatcher {
        +get_path_or_buffer()
        +build_partition()
        +partitioned_file()
        +offset()
        +rows_skipper_builder()
    }
    
    class ColumnStoreDispatcher {
        +build_columns()
        +build_query_compiler()
    }
    
    class SQLDispatcher {
        +read_sql_table()
        +read_sql_query()
    }
    
    class CSVDispatcher {
        +_read()
        +_validate_kwargs()
    }
    
    class ParquetDispatcher {
        +_read()
        +_determine_partitioning()
        +call_deploy()
        +get_dataset()
    }
    
    FileDispatcher <|-- TextFileDispatcher
    FileDispatcher <|-- ColumnStoreDispatcher
    FileDispatcher <|-- SQLDispatcher
    
    TextFileDispatcher <|-- CSVDispatcher
    TextFileDispatcher <|-- JSONDispatcher
    TextFileDispatcher <|-- ExcelDispatcher
    
    ColumnStoreDispatcher <|-- ParquetDispatcher
    ColumnStoreDispatcher <|-- FeatherDispatcher
    
    class JSONDispatcher
    class ExcelDispatcher
    class FeatherDispatcher
```

Sources: [modin/core/io/file_dispatcher.py](modin/core/io/file_dispatcher.py), [modin/core/io/text/text_file_dispatcher.py](modin/core/io/text/text_file_dispatcher.py), [modin/core/io/column_stores/column_store_dispatcher.py](modin/core/io/column_stores/column_store_dispatcher.py), [modin/core/io/sql/sql_dispatcher.py](modin/core/io/sql/sql_dispatcher.py)

### Parser System

Parsers are responsible for the actual parsing of data on worker nodes:

```mermaid
classDiagram
    class PandasParser {
        +generic_parse()
        +get_dtypes()
        +single_worker_read()
    }
    
    class PandasCSVParser {
        +parse()
        +read_callback()
    }
    
    class PandasJSONParser {
        +parse()
    }
    
    class PandasParquetParser {
        +parse()
        +_read_row_group_chunk()
    }
    
    class PandasExcelParser {
        +parse()
        +get_sheet_data()
    }
    
    PandasParser <|-- PandasCSVParser
    PandasParser <|-- PandasJSONParser
    PandasParser <|-- PandasParquetParser
    PandasParser <|-- PandasExcelParser
```

Sources: [modin/core/storage_formats/pandas/parsers.py](modin/core/storage_formats/pandas/parsers.py)

## Parallelized Reading Process

Modin's I/O system parallelizes data loading by splitting files into chunks that can be processed independently. The specifics vary by file format:

### Text Files (CSV, JSON, etc.)

For text-based formats, files are split by byte offsets:

```mermaid
sequenceDiagram
    participant User
    participant API as "Pandas API Layer"
    participant Dispatcher as "TextFileDispatcher"
    participant Parser as "Parser"
    participant Workers as "Worker Nodes"
    participant QC as "Query Compiler"
    
    User->>API: read_csv(file)
    API->>Dispatcher: _read(file, **kwargs)
    Dispatcher->>Dispatcher: partitioned_file(file)
    Note over Dispatcher: Calculates byte ranges for each partition
    
    loop For each partition
        Dispatcher->>Workers: deploy(parse, start, end, **kwargs)
    end
    
    loop In parallel on each worker
        Workers->>Parser: parse(file, start, end, **kwargs)
        Parser->>Parser: Read bytes from start to end
        Parser->>Parser: Parse into DataFrame
        Parser-->>Workers: Return DataFrame partition
    end
    
    Workers-->>Dispatcher: Return partition results
    Dispatcher->>QC: build_query_compiler(partitions)
    QC-->>API: Return query compiler
    API-->>User: Return DataFrame
```

Sources: [modin/core/io/text/text_file_dispatcher.py:147-348](modin/core/io/text/text_file_dispatcher.py), [modin/core/storage_formats/pandas/parsers.py:165-231](modin/core/storage_formats/pandas/parsers.py)

### Columnar Stores (Parquet, Feather)

For columnar stores like Parquet, parallelization often happens at the row group level:

```mermaid
sequenceDiagram
    participant User
    participant API as "Pandas API Layer"
    participant Dispatcher as "ParquetDispatcher"
    participant Parser as "PandasParquetParser"
    participant Workers as "Worker Nodes"
    participant QC as "Query Compiler"
    
    User->>API: read_parquet(file)
    API->>Dispatcher: _read(file, **kwargs)
    Dispatcher->>Dispatcher: get_dataset(file)
    Note over Dispatcher: Creates appropriate Dataset object
    
    Dispatcher->>Dispatcher: _determine_partitioning()
    Note over Dispatcher: Divides row groups among partitions
    
    Dispatcher->>Dispatcher: build_columns()
    Note over Dispatcher: Divides columns into column partitions
    
    loop For each (row partition, column partition)
        Dispatcher->>Workers: deploy(parse, files_for_parser, columns, **kwargs)
    end
    
    loop In parallel on each worker
        Workers->>Parser: parse(files_for_parser, columns, **kwargs)
        Parser->>Parser: Read specified row groups and columns
        Parser->>Parser: Parse into DataFrame
        Parser-->>Workers: Return DataFrame partition
    end
    
    Workers-->>Dispatcher: Return partition results
    Dispatcher->>Dispatcher: build_index()
    Dispatcher->>QC: build_query_compiler(partitions)
    QC-->>API: Return query compiler
    API-->>User: Return DataFrame
```

Sources: [modin/core/io/column_stores/parquet_dispatcher.py:348-801](modin/core/io/column_stores/parquet_dispatcher.py), [modin/core/storage_formats/pandas/parsers.py:700-956](modin/core/storage_formats/pandas/parsers.py)

## Supported I/O Functions

Modin supports a wide range of I/O functions with varying degrees of optimization:

| Function | Optimized? | Notes |
|----------|------------|-------|
| `read_csv` | Yes | Fully parallelized |
| `read_parquet` | Yes | Fully parallelized |
| `read_json` | Yes | Fully parallelized |
| `read_excel` | Yes | Mostly parallelized |
| `read_hdf` | No | Defaults to pandas |
| `read_feather` | Yes | Fully parallelized |
| `read_sql` | Yes | Fully parallelized |
| `read_fwf` | Yes | Fully parallelized |
| `read_stata` | Yes | Fully parallelized |
| `read_sas` | Yes | Parallelized |
| `read_pickle` | Yes | Parallelized |
| `read_html` | No | Defaults to pandas |
| `read_xml` | No | Defaults to pandas |
| `to_csv` | Yes | Parallelized on some engines |
| `to_parquet` | Yes | Parallelized |
| `to_sql` | Yes | Parallelized |

Sources: [modin/pandas/io.py:134-803](modin/pandas/io.py), [docs/supported_apis/io_supported.rst](docs/supported_apis/io_supported.rst)

## Experimental I/O Features

Modin includes experimental I/O features that extend pandas functionality:

```mermaid
flowchart LR
    subgraph "Experimental I/O Functions"
        read_csv_glob["read_csv_glob()"]
        read_parquet_glob["read_parquet_glob()"]
        read_json_glob["read_json_glob()"]
        read_pickle_glob["read_pickle_glob()"]
        read_xml_glob["read_xml_glob()"]
        read_sql_distributed["read_sql_distributed()"]
        read_custom_text["read_custom_text()"]
    end
    
    subgraph "Experimental Writing Functions"
        to_pickle_glob["to_pickle_glob()"]
        to_parquet_glob["to_parquet_glob()"]
        to_json_glob["to_json_glob()"]
        to_xml_glob["to_xml_glob()"]
    end
    
    Modin["modin.experimental.pandas"] --> read_csv_glob
    Modin --> read_parquet_glob
    Modin --> read_json_glob
    Modin --> read_pickle_glob
    Modin --> read_xml_glob
    Modin --> read_sql_distributed
    Modin --> read_custom_text
    
    DataFrame["DataFrame.modin"] --> to_pickle_glob
    DataFrame --> to_parquet_glob
    DataFrame --> to_json_glob
    DataFrame --> to_xml_glob
```

These features provide additional capabilities like:
- Reading multiple files using glob patterns
- Distributed SQL queries with partitioning options
- Custom text file reading with user-defined parser functions

Sources: [modin/experimental/pandas/__init__.py](modin/experimental/pandas/__init__.py), [modin/experimental/pandas/io.py](modin/experimental/pandas/io.py), [modin/pandas/accessor.py:207-365](modin/pandas/accessor.py), [docs/usage_guide/advanced_usage/index.rst:36-62](docs/usage_guide/advanced_usage/index.rst)

## Execution Engine Integration

The I/O system integrates with different execution engines through engine-specific I/O classes:

```mermaid
classDiagram
    class BaseIO {
        +read_csv()
        +read_parquet()
        +read_json()
        +from_pandas()
        +to_csv()
        +to_parquet()
    }
    
    class PandasOnRayIO {
        +frame_cls: PandasOnRayDataframe
        +frame_partition_cls: PandasOnRayDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
        +from_ray()
        +to_ray()
    }
    
    class PandasOnDaskIO {
        +frame_cls: PandasOnDaskDataframe
        +frame_partition_cls: PandasOnDaskDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
        +from_dask()
        +to_dask()
    }
    
    class PandasOnUnidistIO {
        +frame_cls: PandasOnUnidistDataframe
        +frame_partition_cls: PandasOnUnidistDataframePartition
        +query_compiler_cls: PandasQueryCompiler
        +read_csv()
    }
    
    BaseIO <|-- PandasOnRayIO
    BaseIO <|-- PandasOnDaskIO
    BaseIO <|-- PandasOnUnidistIO
```

Each execution engine provides its own implementation for reading and writing data, with engine-specific optimizations.

Sources: [modin/core/io/io.py](modin/core/io/io.py), [modin/core/execution/ray/implementations/pandas_on_ray/io/io.py](modin/core/execution/ray/implementations/pandas_on_ray/io/io.py), [modin/core/execution/dask/implementations/pandas_on_dask/io/io.py](modin/core/execution/dask/implementations/pandas_on_dask/io/io.py), [modin/core/execution/unidist/implementations/pandas_on_unidist/io/io.py](modin/core/execution/unidist/implementations/pandas_on_unidist/io/io.py)

## Using the I/O System

### Basic Usage

The I/O system provides a pandas-compatible API that automatically leverages parallel execution:

```python
# Import modin.pandas instead of pandas
import modin.pandas as pd

# Read data using familiar pandas API
df = pd.read_csv("large_file.csv")

# Write data
df.to_parquet("output.parquet")
```

### Experimental Features

Experimental features can be accessed through the `modin.experimental.pandas` module:

```python
import modin.experimental.pandas as pd

# Read all CSV files in a directory
df = pd.read_csv_glob("data/*.csv")

# Distributed SQL query with partitioning
df = pd.read_sql(
    "SELECT * FROM large_table",
    connection,
    partition_column="id",
    lower_bound=0,
    upper_bound=1000000,
    max_sessions=4
)
```

Sources: [modin/experimental/pandas/io.py:33-120](modin/experimental/pandas/io.py), [docs/usage_guide/advanced_usage/index.rst:36-62](docs/usage_guide/advanced_usage/index.rst)

## Conclusion

Modin's I/O system provides a powerful framework for parallel data ingestion and storage, allowing users to efficiently work with large datasets using a familiar pandas API. The system's layered architecture and support for multiple execution engines enable flexibility and performance across different environments.

---

