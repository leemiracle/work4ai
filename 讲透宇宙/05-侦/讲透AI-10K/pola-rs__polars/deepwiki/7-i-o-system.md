<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 7 I/O System · fetched 2026-11-19 -->

# I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-core/src/frame/horizontal.rs](crates/polars-core/src/frame/horizontal.rs)
- [crates/polars-core/src/functions.rs](crates/polars-core/src/functions.rs)
- [crates/polars-mem-engine/src/executors/hconcat.rs](crates/polars-mem-engine/src/executors/hconcat.rs)
- [crates/polars-ops/src/chunked_array/strings/concat.rs](crates/polars-ops/src/chunked_array/strings/concat.rs)
- [crates/polars-stream/src/nodes/streaming_slice.rs](crates/polars-stream/src/nodes/streaming_slice.rs)
- [crates/polars-stream/src/nodes/zip.rs](crates/polars-stream/src/nodes/zip.rs)
- [docs/source/src/python/user-guide/transformations/concatenation.py](docs/source/src/python/user-guide/transformations/concatenation.py)
- [docs/source/src/rust/user-guide/transformations/concatenation.rs](docs/source/src/rust/user-guide/transformations/concatenation.rs)
- [py-polars/docs/source/reference/io.rst](py-polars/docs/source/reference/io.rst)
- [py-polars/src/polars/__init__.py](py-polars/src/polars/__init__.py)
- [py-polars/src/polars/_utils/reduce_balanced.py](py-polars/src/polars/_utils/reduce_balanced.py)
- [py-polars/src/polars/exceptions.py](py-polars/src/polars/exceptions.py)
- [py-polars/src/polars/functions/__init__.py](py-polars/src/polars/functions/__init__.py)
- [py-polars/src/polars/functions/eager.py](py-polars/src/polars/functions/eager.py)
- [py-polars/src/polars/io/__init__.py](py-polars/src/polars/io/__init__.py)
- [py-polars/src/polars/io/csv/__init__.py](py-polars/src/polars/io/csv/__init__.py)
- [py-polars/tests/unit/functions/test_concat.py](py-polars/tests/unit/functions/test_concat.py)
- [py-polars/tests/unit/functions/test_union.py](py-polars/tests/unit/functions/test_union.py)
- [py-polars/tests/unit/utils/test_utils.py](py-polars/tests/unit/utils/test_utils.py)

</details>



## Purpose and Scope

The I/O System provides high-performance interfaces for data ingestion and export across a wide range of file formats, databases, and cloud storage providers [py-polars/docs/source/reference/io.rst:1-164](). It connects external storage with Polars' in-memory structures (`DataFrame`, `Series`, `ChunkedArray`), offering both **eager** loading (`read_*`) and **lazy** scanning (`scan_*`) execution models [py-polars/src/polars/io/__init__.py:1-60]().

As a parent page, this document outlines the high-level organization of Polars' I/O subsystems. Detailed technical documentation is available in the respective child pages:
- **[I/O Architecture](#7.1)** — `ScanSources` abstraction, scan option plumbing, cloud storage and credential providers, async runtime, file utils, sinks and multiscan.
- **[CSV and NDJSON I/O](#7.2)** — CSV/NDJSON/JSON reading and writing, schema inference, parallel parsing, streaming line sources.
- **[Parquet I/O and Hive Partitioning](#7.3)** — Parquet reading/writing, row group decode, predicate pushdown, statistics, Hive partitions.
- **[SQL Interface](#7.4)** — `SQLContext`, SQL execution, table registration, SQL functions, subqueries, SQL-to-Expr conversion.
- **[Other Formats and Database I/O](#7.5)** — Spreadsheets, IPC/Arrow, Delta Lake, Iceberg, database connectors, PyArrow datasets.

Sources: [py-polars/docs/source/reference/io.rst:1-164](), [py-polars/src/polars/io/__init__.py:1-60]()

---

## 7.1 I/O Architecture

The I/O architecture is built around the `polars-io` and `polars-plan` crates, which decouple format-specific parsing from physical path resolution and cloud transport [py-polars/src/polars/io/__init__.py:1-60](). Data sources are abstracted uniformly via `ScanSources`, which can represent file paths, file handles, or in-memory byte buffers [crates/polars-plan/src/dsl/scan_sources.rs:33-54](). Cloud object storage is integrated using the `object_store` ecosystem, wrapped by `PolarsObjectStore` and configured via `CloudOptions` [crates/polars-io/src/cloud/options.rs:58-76]().

```mermaid
graph TB
    subgraph "Python API Layer"
        ReadAPI["read_csv()<br/>read_parquet()"]
        ScanAPI["scan_csv()<br/>scan_parquet()"]
    end
    
    subgraph "polars-plan"
        DSLToIR["dsl_to_ir()"]
        ScanSources["ScanSources<br/>(Paths, Files, Buffers)"]
    end
    
    subgraph "polars-io"
        FormatReaders["CsvReader<br/>ParquetReader<br/>IpcReader"]
        CloudStore["PolarsObjectStore<br/>CloudOptions"]
    end
    
    ReadAPI --> FormatReaders
    ScanAPI --> DSLToIR
    DSLToIR --> ScanSources
    ScanSources --> FormatReaders
    FormatReaders --> CloudStore
```
**Diagram: I/O Architecture and Code Entities**

For detailed information on scan option plumbing, credential providers (`CredentialProviderAWS`, `CredentialProviderAzure`, `CredentialProviderGCP`), path utilities, and multi-file scanning pipelines, see **[I/O Architecture](#7.1)** [py-polars/docs/source/reference/io.rst:145-164]().

Sources: [py-polars/src/polars/io/__init__.py:1-60](), [crates/polars-plan/src/dsl/scan_sources.rs:33-54](), [py-polars/docs/source/reference/io.rst:145-164]()

---

## 7.2 CSV and NDJSON I/O

Polars provides heavily optimized parsers for text-based formats such as CSV, Newline-Delimited JSON (NDJSON), and standard JSON [py-polars/src/polars/io/__init__.py:1-15](). These formats support both eager materialization (`read_csv`, `read_ndjson`) and lazy scanning (`scan_csv`, `scan_ndjson`), leveraging multithreaded chunked parsing and automated schema inference [py-polars/src/polars/io/__init__.py:1-15]().

```mermaid
graph LR
    subgraph "Text I/O Subsystem"
        ReadCSV["read_csv() / scan_csv()"]
        ReadJSON["read_ndjson() / scan_ndjson()"]
        CsvReader["CsvReader / CsvReadOptions"]
        JsonReader["JsonReader / NdJsonReader"]
    end
    
    ReadCSV --> CsvReader
    ReadJSON --> JsonReader
```
**Diagram: CSV and NDJSON Code Entities**

For comprehensive details on parallel line splitting, streaming chunk allocation, custom type casting during text parsing, and sink operations (`LazyFrame.sink_csv`), see **[CSV and NDJSON I/O](#7.2)** [py-polars/docs/source/reference/io.rst:22-31]().

Sources: [py-polars/src/polars/io/__init__.py:1-15](), [py-polars/docs/source/reference/io.rst:22-31]()

---

## 7.3 Parquet I/O and Hive Partitioning

Parquet is a core columnar format in Polars, supported via `read_parquet` and `scan_parquet` [py-polars/src/polars/io/__init__.py:14-19](). The Parquet reader decodes individual row groups selectively, applying predicate pushdown (filtering rows at the storage layer) and projection pushdown (reading only required columns) [py-polars/docs/source/reference/io.rst:123-134]().

```mermaid
graph TB
    subgraph "Parquet Subsystem"
        ScanParquet["scan_parquet()"]
        ParquetReader["ParquetReader"]
        RowGroup["Row Group Decode"]
        Hive["Hive Partition Resolver"]
    end
    
    ScanParquet --> Hive
    Hive --> ParquetReader
    ParquetReader --> RowGroup
```
**Diagram: Parquet and Hive Partitioning Code Entities**

Polars also supports native **Hive partitioning**, automatically discovering partition keys from directory structures (e.g., `column=value`) during scans [py-polars/docs/source/reference/io.rst:105-134](). For details on statistics utilization, dictionary encoding, and row group filtering, see **[Parquet I/O and Hive Partitioning](#7.3)** [py-polars/docs/source/reference/io.rst:123-134]().

Sources: [py-polars/src/polars/io/__init__.py:14-19](), [py-polars/docs/source/reference/io.rst:123-134]()

---

## 7.4 SQL Interface

Polars features an embedded SQL interface anchored by `SQLContext`, which registers `DataFrame` and `LazyFrame` instances as virtual tables and executes standard SQL queries against them [py-polars/src/polars/__init__.py:272-272](). 

```mermaid
graph LR
    subgraph "SQL Subsystem"
        SQLContext["SQLContext"]
        Register["register / execute()"]
        ExprConverter["SQL-to-Expr Conversion"]
        LazyFrame["LazyFrame Engine"]
    end
    
    SQLContext --> Register
    Register --> ExprConverter
    ExprConverter --> LazyFrame
```
**Diagram: SQL Interface Code Entities**

The SQL engine translates SQL ASTs into Polars expressions (`Expr`) and logical plans (`IR`), enabling full query optimization including pushdowns across joins and aggregations [py-polars/src/polars/__init__.py:272-272](). For information on supported SQL functions, table catalogs, subqueries, and error handling (`SQLInterfaceError`), see **[SQL Interface](#7.4)** [py-polars/src/polars/exceptions.py:108-112]().

Sources: [py-polars/src/polars/__init__.py:272-272](), [py-polars/src/polars/exceptions.py:108-112]()

---

## 7.5 Other Formats and Database I/O

In addition to CSV and Parquet, Polars supports a rich ecosystem of file formats and external databases [py-polars/docs/source/reference/io.rst:1-164](). This includes spreadsheet formats (Excel via `read_excel`, ODS via `read_ods`), Apache Arrow IPC/Feather streams (`read_ipc`, `scan_ipc`), modern table formats like Delta Lake (`read_delta`, `scan_delta`) and Apache Iceberg (`scan_iceberg`), as well as database connectors (`read_database`) and PyArrow datasets (`scan_pyarrow_dataset`) [py-polars/src/polars/io/__init__.py:1-27]().

```mermaid
graph TB
    subgraph "Extended I/O Subsystem"
        Spreadsheet["read_excel() / read_ods()"]
        IPC["read_ipc() / scan_ipc()"]
        DeltaIceberg["scan_delta() / scan_iceberg()"]
        Database["read_database()"]
        ArrowDataset["scan_pyarrow_dataset()"]
    end
```
**Diagram: Other Formats and Database I/O Entities**

For deep dives into Arrow C-stream integration, spreadsheet sheet parsing, database cursor streaming, and table format metadata handling, see **[Other Formats and Database I/O](#7.5)** [py-polars/src/polars/io/__init__.py:1-27]().

Sources: [py-polars/src/polars/io/__init__.py:1-27](), [py-polars/docs/source/reference/io.rst:1-164]()

---

