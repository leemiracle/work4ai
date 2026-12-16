<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 12 Data Import and Export · fetched 2026-11-19 -->

# Data Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/json/json_functions/read_single_json_file.cpp](extension/json/json_functions/read_single_json_file.cpp)
- [extension/parquet/column_reader.cpp](extension/parquet/column_reader.cpp)
- [extension/parquet/column_writer.cpp](extension/parquet/column_writer.cpp)
- [extension/parquet/include/column_reader.hpp](extension/parquet/include/column_reader.hpp)
- [extension/parquet/include/column_writer.hpp](extension/parquet/include/column_writer.hpp)
- [extension/parquet/include/parquet_multi_file_info.hpp](extension/parquet/include/parquet_multi_file_info.hpp)
- [extension/parquet/include/parquet_reader.hpp](extension/parquet/include/parquet_reader.hpp)
- [extension/parquet/include/parquet_statistics.hpp](extension/parquet/include/parquet_statistics.hpp)
- [extension/parquet/include/parquet_timestamp.hpp](extension/parquet/include/parquet_timestamp.hpp)
- [extension/parquet/include/parquet_writer.hpp](extension/parquet/include/parquet_writer.hpp)
- [extension/parquet/include/thrift_tools.hpp](extension/parquet/include/thrift_tools.hpp)
- [extension/parquet/parquet_extension.cpp](extension/parquet/parquet_extension.cpp)
- [extension/parquet/parquet_metadata.cpp](extension/parquet/parquet_metadata.cpp)
- [extension/parquet/parquet_multi_file_info.cpp](extension/parquet/parquet_multi_file_info.cpp)
- [extension/parquet/parquet_reader.cpp](extension/parquet/parquet_reader.cpp)
- [extension/parquet/parquet_statistics.cpp](extension/parquet/parquet_statistics.cpp)
- [extension/parquet/parquet_timestamp.cpp](extension/parquet/parquet_timestamp.cpp)
- [extension/parquet/parquet_writer.cpp](extension/parquet/parquet_writer.cpp)
- [extension/parquet/read_single_parquet_file.cpp](extension/parquet/read_single_parquet_file.cpp)
- [src/common/multi_file/base_file_reader.cpp](src/common/multi_file/base_file_reader.cpp)
- [src/common/multi_file/multi_file_function.cpp](src/common/multi_file/multi_file_function.cpp)
- [src/common/multi_file/table_function_multi_file.cpp](src/common/multi_file/table_function_multi_file.cpp)
- [src/execution/operator/csv_scanner/table_function/read_single_csv_file.cpp](src/execution/operator/csv_scanner/table_function/read_single_csv_file.cpp)
- [src/function/table/glob.cpp](src/function/table/glob.cpp)
- [src/include/duckdb/common/multi_file/base_file_reader.hpp](src/include/duckdb/common/multi_file/base_file_reader.hpp)
- [src/include/duckdb/common/multi_file/multi_file_function.hpp](src/include/duckdb/common/multi_file/multi_file_function.hpp)
- [src/include/duckdb/common/multi_file/multi_file_states.hpp](src/include/duckdb/common/multi_file/multi_file_states.hpp)
- [src/include/duckdb/common/multi_file/table_function_multi_file.hpp](src/include/duckdb/common/multi_file/table_function_multi_file.hpp)
- [src/include/duckdb/main/http/http_transport_manager.hpp](src/include/duckdb/main/http/http_transport_manager.hpp)
- [src/include/duckdb/parallel/scan_read_ahead.hpp](src/include/duckdb/parallel/scan_read_ahead.hpp)
- [src/main/http/http_transport_manager.cpp](src/main/http/http_transport_manager.cpp)
- [src/parallel/scan_read_ahead.cpp](src/parallel/scan_read_ahead.cpp)
- [test/api/test_multi_file_lazy_initialization.cpp](test/api/test_multi_file_lazy_initialization.cpp)
- [test/api/test_read_ahead_progress.cpp](test/api/test_read_ahead_progress.cpp)
- [test/sql/copy/csv/rejects/csv_rejects_file_indexes.test](test/sql/copy/csv/rejects/csv_rejects_file_indexes.test)
- [test/sql/copy/parquet/bloom_filter_fallback.test](test/sql/copy/parquet/bloom_filter_fallback.test)
- [test/sql/copy/parquet/bloom_filter_fallback_options.test](test/sql/copy/parquet/bloom_filter_fallback_options.test)
- [test/sql/copy/parquet/bloom_filter_fallback_types.test](test/sql/copy/parquet/bloom_filter_fallback_types.test)
- [test/sql/copy/parquet/bloom_filters.test](test/sql/copy/parquet/bloom_filters.test)
- [test/sql/copy/parquet/int96_as.test](test/sql/copy/parquet/int96_as.test)
- [test/sql/copy/parquet/read_ahead/readahead_file_descriptor_limit_threads.test](test/sql/copy/parquet/read_ahead/readahead_file_descriptor_limit_threads.test)
- [test/sql/copy/parquet/read_ahead/readahead_file_descriptor_limit_threads.test_slow](test/sql/copy/parquet/read_ahead/readahead_file_descriptor_limit_threads.test_slow)

</details>



## Purpose and Scope

This page introduces DuckDB’s file-format import and export surface and shows how format-specific readers and writers relate to shared multi-file and `COPY` infrastructure. It is an overview; follow the child pages for implementation details. [extension/parquet/parquet_extension.cpp:27-47]()

For query execution context, see [Query Execution](#8); for persistent database storage, see [Storage Engine](#7).

For detailed documentation, see:
- [Parquet Integration](#12.1)
- [Parquet Schema Management](#12.2)
- [CSV Reading and Writing](#12.3)
- [JSON Extension](#12.4)
- [Multi-File Reader and COPY Framework](#12.5)

Sources: [extension/parquet/parquet_extension.cpp:27-47]()

## Architecture Overview

File import and export connects SQL-facing table functions and `COPY` functions to format-specific implementations. The Parquet extension registers format functionality and depends on shared multi-file and copy interfaces; `MultiFileFunction` provides a common table-function integration point for multi-file scans. [extension/parquet/parquet_extension.cpp:27-47]()[src/include/duckdb/common/multi_file/multi_file_function.hpp:100-117]()

**Diagram: SQL-facing format interfaces and implementation entities**

```mermaid
graph LR
    SQL["SQL file scans and COPY"] --> MF["MultiFileFunction"]
    MF --> MFR["MultiFileReader"]
    MFR --> PINFO["ParquetMultiFileInfo"]
    PINFO --> PR["ParquetReader"]
    SQL --> CF["CopyFunction"]
    CF --> PE["ParquetExtension"]
    PE --> PW["ParquetWriter"]
```

Sources: [src/include/duckdb/common/multi_file/multi_file_function.hpp:100-117]()[extension/parquet/parquet_extension.cpp:27-47]()[extension/parquet/parquet_multi_file_info.cpp:92-101]()[extension/parquet/include/parquet_reader.hpp:80-100]()[extension/parquet/include/parquet_writer.hpp:25-35]()

Parquet illustrates the reader/writer split: `ParquetReader` and `ColumnReader` handle scan-side work, while `ParquetWriter` and `ColumnWriter` provide write-side components. The reader interface includes operations for reading, filtering, skipping, and registering prefetch ranges; the writer supports Parquet type mapping and codec-based page compression. [extension/parquet/include/parquet_reader.hpp:80-100]()[extension/parquet/include/column_reader.hpp:100-124]()[extension/parquet/parquet_writer.cpp:134-223]()[extension/parquet/column_writer.cpp:187-206]()

**Diagram: Parquet data path mapped to code entities**

```mermaid
graph LR
    FILE["Parquet file"] --> META["Thrift metadata"]
    META --> PR["ParquetReader"]
    PR --> CR["ColumnReader"]
    CR --> V["Vector"]
    V --> CW["ColumnWriter"]
    CW --> PW["ParquetWriter"]
    PW --> OUT["Parquet file output"]
```

Sources: [extension/parquet/parquet_reader.cpp:13-27]()[extension/parquet/include/parquet_reader.hpp:80-100]()[extension/parquet/include/column_reader.hpp:100-124]()[extension/parquet/column_writer.cpp:139-164]()[extension/parquet/parquet_writer.cpp:71-92]()

## CSV Reading and Writing

CSV is one of the file-format topics covered by this page’s child documentation. For its scanner, detection, parallel reading, error handling, and `COPY` interface, see [CSV Reading and Writing](#12.3).

Sources: [src/execution/operator/csv_scanner/table_function/read_single_csv_file.cpp]()

## Parquet Integration

The Parquet extension includes reader and writer components, column-level readers and writers, and shared format metadata handling. The reader includes support structures for Parquet prefetch strategies; the writer has configurable codec, row-group, page-index, Bloom-filter, and encryption settings. [extension/parquet/include/parquet_reader.hpp:102-127]()[extension/parquet/parquet_extension.cpp:90-140]()

For column readers, decoding, metadata, and write-path details, see [Parquet Integration](#12.1). For schema mapping, projection, multi-file schema combination, and Variant handling, see [Parquet Schema Management](#12.2).

Sources: [extension/parquet/include/parquet_reader.hpp:102-127]()[extension/parquet/parquet_extension.cpp:90-140]()[extension/parquet/include/parquet_writer.hpp:173-200]()

## JSON Extension

JSON is covered as a format-specific extension and import/export topic in this documentation. For its scan functions, schema inference, transformations, and writing interface, see [JSON Extension](#12.4).

Sources: [extension/json/json_functions/read_single_json_file.cpp]()

## Multi-File Reader and COPY Framework

### Multi-File Infrastructure

`MultiFileReaderInterface` defines format-specific hooks for options, binding, schema combination, reader creation, and scan state. `MultiFileFunction<OP>` connects a format implementation to table-function scan callbacks and adds common multi-file parameters. [src/include/duckdb/common/multi_file/multi_file_function.hpp:27-98]()[src/include/duckdb/common/multi_file/multi_file_function.hpp:100-117]()

Parquet uses this shared path: `ParquetMultiFileInfo::BindReader` delegates reader binding through `multi_file_reader`, and `ParquetReadBindData` retains file options and projection expressions. For the shared infrastructure and its options, see [Multi-File Reader and COPY Framework](#12.5). [extension/parquet/parquet_multi_file_info.cpp:56-100]()

Sources: [src/include/duckdb/common/multi_file/multi_file_function.hpp:27-98]()[src/include/duckdb/common/multi_file/multi_file_function.hpp:100-117]()[extension/parquet/parquet_multi_file_info.cpp:56-100]()

### COPY Framework and PhysicalCopyToFile

Format extensions connect writing to DuckDB’s shared `CopyFunction` interface. The Parquet extension includes the copy-function API and Parquet writer components; its write bind data carries format options such as compression, row-group sizing, and encryption configuration. [extension/parquet/parquet_extension.cpp:15-20]()[extension/parquet/parquet_extension.cpp:38-47]()[extension/parquet/parquet_extension.cpp:90-140]()

For `CopyFunction`, physical file output, partitioned writes, and batching, see [Multi-File Reader and COPY Framework](#12.5).

Sources: [extension/parquet/parquet_extension.cpp:15-20]()[extension/parquet/parquet_extension.cpp:38-47]()[extension/parquet/parquet_extension.cpp:90-140]()

---

