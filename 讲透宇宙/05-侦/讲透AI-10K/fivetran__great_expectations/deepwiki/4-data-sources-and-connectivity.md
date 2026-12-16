<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 4 Data Sources and Connectivity · fetched 2026-11-19 -->

# Data Sources and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/datasource/__init__.py](great_expectations/datasource/__init__.py)
- [great_expectations/datasource/fluent/__init__.py](great_expectations/datasource/fluent/__init__.py)
- [great_expectations/datasource/fluent/fabric_datasource.py](great_expectations/datasource/fluent/fabric_datasource.py)
- [great_expectations/datasource/fluent/interfaces.py](great_expectations/datasource/fluent/interfaces.py)
- [great_expectations/datasource/fluent/pandas_datasource.py](great_expectations/datasource/fluent/pandas_datasource.py)
- [great_expectations/datasource/fluent/pandas_datasource.pyi](great_expectations/datasource/fluent/pandas_datasource.pyi)
- [great_expectations/datasource/fluent/schemas/Datasource.json](great_expectations/datasource/fluent/schemas/Datasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource.json](great_expectations/datasource/fluent/schemas/FabricDatasource.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/QueryAsset.json)
- [great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json](great_expectations/datasource/fluent/schemas/FabricDatasource/TableAsset.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource.json](great_expectations/datasource/fluent/schemas/PandasDatasource.json)
- [great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/PandasDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/schemas/SQLServerDatasource.json](great_expectations/datasource/fluent/schemas/SQLServerDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource.json](great_expectations/datasource/fluent/schemas/SparkDatasource.json)
- [great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json](great_expectations/datasource/fluent/schemas/SparkDatasource/DataFrameAsset.json)
- [great_expectations/datasource/fluent/sources.pyi](great_expectations/datasource/fluent/sources.pyi)
- [great_expectations/datasource/fluent/spark_datasource.py](great_expectations/datasource/fluent/spark_datasource.py)
- [great_expectations/datasource/fluent/sql_server_datasource.py](great_expectations/datasource/fluent/sql_server_datasource.py)
- [tests/datasource/fluent/data_asset/test_data_asset.py](tests/datasource/fluent/data_asset/test_data_asset.py)
- [tests/datasource/fluent/test_fabric_datasource.py](tests/datasource/fluent/test_fabric_datasource.py)
- [tests/datasource/fluent/test_pandas_datasource.py](tests/datasource/fluent/test_pandas_datasource.py)
- [tests/datasource/fluent/test_pandas_filesystem_datasource.py](tests/datasource/fluent/test_pandas_filesystem_datasource.py)
- [tests/datasource/fluent/test_spark_datasource.py](tests/datasource/fluent/test_spark_datasource.py)
- [tests/datasource/fluent/test_sql_server_datasource.py](tests/datasource/fluent/test_sql_server_datasource.py)

</details>



This page provides a high-level overview of the Fluent Datasource API, the modern interface for connecting Great Expectations (GX) to external data systems. The Fluent API utilizes a hierarchical structure to navigate from a broad connection down to specific slices of data ready for validation.

## The Fluent Hierarchy

GX organizes connectivity through a four-tier hierarchy. This structure allows for clear separation between connection management, asset definition, and data partitioning.

1.  **`Datasource`**: Represents a connection to a data system (e.g., a PostgreSQL database, an S3 bucket, or a local filesystem). It manages the `ExecutionEngine` required to interact with that system [great_expectations/datasource/fluent/interfaces.py:615-625]().
2.  **`DataAsset`**: A logical collection of data within a Datasource (e.g., a specific SQL table, a set of CSV files matching a regex, or a Spark DataFrame) [great_expectations/datasource/fluent/interfaces.py:174-180]().
3.  **`BatchDefinition`**: A configuration that describes how to slice or partition a `DataAsset` into discrete `Batches` [great_expectations/core/batch_definition.py:22-30]().
4.  **`Batch`**: The actual data object (and its associated metadata) that is passed to a `Validator` for checking against Expectations [great_expectations/datasource/fluent/interfaces.py:75-90]().

### Conceptual to Code Mapping

The following diagram maps natural language data concepts to the specific Fluent API classes used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database / Storage System"]
        B["Table / File Collection"]
        C["Partitioning Logic"]
        D["Data Slice"]
    end

    subgraph "Code Entity Space"
        A1["Datasource"]
        B1["DataAsset"]
        C1["BatchDefinition"]
        D1["Batch"]
    end

    A -- "implements" --> A1
    B -- "implements" --> B1
    C -- "implements" --> C1
    D -- "implements" --> D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
    
    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
**Sources:** [great_expectations/datasource/fluent/interfaces.py:174-650](), [great_expectations/core/batch_definition.py:22-50]()

---

## Supported Backends

Fluent Datasources are categorized by their execution environment and how they access data.

| Category | Key Implementations | Execution Engine |
| :--- | :--- | :--- |
| **SQL** | `PostgresDatasource`, `SnowflakeDatasource`, `SqliteDatasource`, `BigQueryDatasource`, `SQLServerDatasource` | `SqlAlchemyExecutionEngine` |
| **File-based** | `PandasFilesystemDatasource`, `SparkFilesystemDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |
| **Cloud Storage** | `PandasS3Datasource`, `SparkAzureBlobStorageDatasource`, `PandasGoogleCloudStorageDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |
| **In-Memory** | `PandasDatasource`, `SparkDatasource` | `PandasExecutionEngine` / `SparkDFExecutionEngine` |

**Sources:** [great_expectations/datasource/fluent/sources.pyi:26-47](), [great_expectations/datasource/fluent/__init__.py:43-112]()

---

## The Batch Retrieval Pipeline

Retrieving data in the Fluent API involves a coordinated flow where the `DataAsset` interacts with a `DataConnector` and the `ExecutionEngine`.

```mermaid
sequenceDiagram
    participant User
    participant BD as BatchDefinition
    participant DA as DataAsset
    participant DC as DataConnector
    participant EE as ExecutionEngine

    User->>BD: get_batch(batch_parameters)
    BD->>DA: get_batch(batch_request)
    DA->>DC: get_batch_data(batch_spec)
    DC->>EE: get_batch_data_and_markers(batch_spec)
    EE-->>DA: BatchData + Markers
    DA-->>User: Batch Object
```
**Sources:** [great_expectations/datasource/fluent/interfaces.py:530-550](), [great_expectations/datasource/fluent/pandas_datasource.py:133-172]()

---

## Detailed Implementation Guides

For deep dives into specific datasource types and the underlying retrieval mechanics, refer to the following child pages:

### [Fluent Datasource Interfaces and Batch Retrieval](#4.1)
Covers the base abstractions including `MetaDatasource` registration, `FluentBaseModel`, and the roles of `Partitioner` and `Sorter` in the batch retrieval pipeline.
*See [Fluent Datasource Interfaces and Batch Retrieval](#4.1) for details.*

### [SQL Datasources](#4.2)
Details SQL-specific assets like `TableAsset` and `QueryAsset`, connection string handling via Pydantic (e.g., `SqlServerDsn`), and dialect-specific implementations for Snowflake, BigQuery, and others.
*See [SQL Datasources](#4.2) for details.*

### [Pandas and Spark Datasources](#4.3)
Explains how GX handles file-based data (Filesystem, S3, GCS) and in-memory DataFrames. Covers dynamic asset generation for `PandasDatasource` using `_generate_pandas_data_asset_models`.
*See [Pandas and Spark Datasources](#4.3) for details.*

**Sources:** [great_expectations/datasource/fluent/interfaces.py:1-50](), [great_expectations/datasource/fluent/sql_datasource.py:1-40](), [great_expectations/datasource/fluent/pandas_datasource.py:44-55]()

---

