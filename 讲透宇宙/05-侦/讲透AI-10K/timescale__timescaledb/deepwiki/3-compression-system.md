<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 3 Compression System · fetched 2026-11-19 -->

# Compression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/guc.c](src/guc.c)
- [src/guc.h](src/guc.h)
- [src/process_utility.c](src/process_utility.c)
- [tsl/src/compression/api.c](tsl/src/compression/api.c)
- [tsl/src/compression/api.h](tsl/src/compression/api.h)
- [tsl/src/compression/compression.c](tsl/src/compression/compression.c)
- [tsl/src/compression/compression.h](tsl/src/compression/compression.h)
- [tsl/src/compression/create.c](tsl/src/compression/create.c)
- [tsl/src/compression/create.h](tsl/src/compression/create.h)
- [tsl/src/compression/recompress.c](tsl/src/compression/recompress.c)
- [tsl/test/expected/compression.out](tsl/test/expected/compression.out)
- [tsl/test/expected/compression_ddl.out](tsl/test/expected/compression_ddl.out)
- [tsl/test/expected/compression_errors.out](tsl/test/expected/compression_errors.out)
- [tsl/test/sql/CMakeLists.txt](tsl/test/sql/CMakeLists.txt)
- [tsl/test/sql/compression.sql](tsl/test/sql/compression.sql)
- [tsl/test/sql/compression_ddl.sql](tsl/test/sql/compression_ddl.sql)
- [tsl/test/sql/compression_errors.sql](tsl/test/sql/compression_errors.sql)
- [tsl/test/sql/include/compression_alter.sql](tsl/test/sql/include/compression_alter.sql)

</details>



The Compression System in TimescaleDB provides columnar compression for time-series data, significantly reducing storage requirements while maintaining query performance. This system operates at the chunk level, converting row-oriented chunks into a compressed columnar format optimized for time-series workloads.

For information about compression policies that automate compression, see page [Policy Types and Configuration](#5.1).

## Core Architecture

The compression system transforms regular chunks into compressed chunks using specialized compression algorithms. The core data flow involves the `RowCompressor` for compression and `RowDecompressor` for decompression, with compression settings stored in `_timescaledb_catalog.compression_settings`.

### High-Level Compression Architecture

```mermaid
graph TD
    subgraph "User_Interface"
        ALTER_TABLE["ALTER TABLE SET<br/>(timescaledb.compress)"]
        COMPRESS_CHUNK["compress_chunk()"]
        DECOMPRESS_CHUNK["decompress_chunk()"]
        DML["INSERT/UPDATE/DELETE"]
    end

    subgraph "Compression_Configuration"
        SETTINGS["CompressionSettings<br/>(compression_settings.h)"]
        VALIDATE["validate_hypertable_<br/>for_compression()"]
        BUILD_COLS["build_columndefs()"]
    end

    subgraph "Compression_Execution"
        ROW_COMPRESSOR["RowCompressor<br/>(compression.h:235-282)"]
        COMPRESSOR["Compressor<br/>(compression.h:65-72)"]
        ALGORITHMS["CompressionAlgorithmDefinition[]<br/>(compression.c:66-74)"]
        METADATA_BUILDER["BatchMetadataBuilder<br/>(batch_metadata_builder.h)"]
    end

    subgraph "Decompression_Execution"
        ROW_DECOMPRESSOR["RowDecompressor<br/>(compression.h:134-157)"]
        DECOMPRESSION_ITERATOR["DecompressionIterator<br/>(compression.h:76-83)"]
        VECTOR_QUALS["VectorQuals<br/>(vector_quals.h)"]
    end

    subgraph "Storage_Layer"
        COMPRESSED_HYPERTABLE["Internal Compressed<br/>Hypertable"]
        COMPRESSED_CHUNKS["Compressed Chunks<br/>(compress_hyper_X_Y_chunk)"]
        CHUNK_SIZE_CATALOG["compression_chunk_size<br/>catalog table"]
    end

    subgraph "Query_Execution"
        COLUMNAR_SCAN["ColumnarScan<br/>(columnar_scan.c)"]
        DECOMPRESS_NODE["DecompressChunk Node<br/>(decompress_chunk.c)"]
    end

    ALTER_TABLE --> VALIDATE
    VALIDATE --> SETTINGS
    SETTINGS --> BUILD_COLS
    
    COMPRESS_CHUNK --> ROW_COMPRESSOR
    ROW_COMPRESSOR --> COMPRESSOR
    COMPRESSOR --> ALGORITHMS
    ROW_COMPRESSOR --> METADATA_BUILDER
    ALGORITHMS --> COMPRESSED_CHUNKS
    METADATA_BUILDER --> COMPRESSED_CHUNKS
    COMPRESSED_CHUNKS --> COMPRESSED_HYPERTABLE
    COMPRESSED_CHUNKS --> CHUNK_SIZE_CATALOG
    
    DML --> ROW_DECOMPRESSOR
    ROW_DECOMPRESSOR --> DECOMPRESSION_ITERATOR
    DECOMPRESSION_ITERATOR --> COMPRESSED_CHUNKS
    
    COLUMNAR_SCAN --> VECTOR_QUALS
    VECTOR_QUALS --> COMPRESSED_CHUNKS
    COLUMNAR_SCAN --> DECOMPRESS_NODE
    DECOMPRESS_NODE --> ROW_DECOMPRESSOR
    
    DECOMPRESS_CHUNK --> ROW_DECOMPRESSOR
```

Sources: [tsl/src/compression/compression.h:63-282](), [tsl/src/compression/compression.c:66-74](), [tsl/src/compression/create.c:91-104](), [tsl/src/compression/api.c:63-68]().

## Compression Settings and Configuration

Before compressing chunks, you must configure a hypertable for compression by specifying:

1.  **Segment By Columns**: Columns used to divide data into logical groups, stored uncompressed.
2.  **Order By Columns**: Columns used to order rows within each segment, enabling efficient range queries.

For details, see [Enabling and Configuring Compression](#3.1).

```mermaid
graph LR
    subgraph "Compression Configuration"
        HT["Hypertable"]
        CS["CompressionSettings"]
        SEGMENTBY["segmentby columns"]
        ORDERBY["orderby columns"]
    end

    HT -->|"ALTER TABLE ... SET"| CS
    CS -->|"stores"| SEGMENTBY
    CS -->|"stores"| ORDERBY
    SEGMENTBY -->|"influences"| DATA_PARTITIONING["Data Partitioning"]
    ORDERBY -->|"enables"| METADATA_FILTERING["Metadata-based Filtering"]
```

### Compression Settings Table Structure

The catalog table `_timescaledb_catalog.compression_settings` stores the configuration for each hypertable.

| Column | Type | Description |
| :--- | :--- | :--- |
| `relid` | `regclass` | Hypertable OID |
| `compress_relid` | `regclass` | Compressed hypertable OID |
| `segmentby` | `name[]` | Array of segmentby column names |
| `orderby` | `name[]` | Array of orderby column names |
| `orderby_desc` | `bool[]` | If orderby columns are descending |
| `orderby_nullsfirst` | `bool[]` | Null ordering for orderby cols |

Sources: [tsl/src/compression/create.c:92-145](), [tsl/src/compression/compression.h:22-23]().

## Compression Algorithms

TimescaleDB uses specialized compression algorithms based on data type. Each algorithm is defined in a `CompressionAlgorithmDefinition` struct [tsl/src/compression/compression.c:66-74]() that provides function pointers for compression, decompression, and serialization.

For details, see [Compression Algorithms and Columnar Storage](#3.2).

### Algorithm Selection and Implementation

```mermaid
graph TD
    subgraph "CompressionAlgorithm_Enum"
        ARRAY_ALG["COMPRESSION_ALGORITHM_ARRAY<br/>(1)"]
        DICTIONARY_ALG["COMPRESSION_ALGORITHM_DICTIONARY<br/>(2)"]
        GORILLA_ALG["COMPRESSION_ALGORITHM_GORILLA<br/>(3)"]
        DELTADELTA_ALG["COMPRESSION_ALGORITHM_DELTADELTA<br/>(4)"]
        BOOL_ALG["COMPRESSION_ALGORITHM_BOOL<br/>(5)"]
        NULL_ALG["COMPRESSION_ALGORITHM_NULL<br/>(6)"]
        UUID_ALG["COMPRESSION_ALGORITHM_UUID<br/>(7)"]
    end

    subgraph "Algorithm_Definitions"
        ARRAY_DEF["ARRAY_ALGORITHM_DEFINITION<br/>algorithms/array.h"]
        DICTIONARY_DEF["DICTIONARY_ALGORITHM_DEFINITION<br/>algorithms/dictionary.h"]
        GORILLA_DEF["GORILLA_ALGORITHM_DEFINITION<br/>algorithms/gorilla.h"]
        DELTADELTA_DEF["DELTA_DELTA_ALGORITHM_DEFINITION<br/>algorithms/deltadelta.h"]
        BOOL_DEF["BOOL_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/bool_compress.h"]
        NULL_DEF["NULL_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/null.h"]
        UUID_DEF["UUID_COMPRESS_ALGORITHM_DEFINITION<br/>algorithms/uuid_compress.h"]
    end

    subgraph "Type_Selection"
        INTEGER_TYPES["Integer Types<br/>(INT2, INT4, INT8)"]
        FLOAT_TYPES["Float Types<br/>(FLOAT4, FLOAT8)"]
        TEXT_TYPE["Text Type<br/>(TEXT, VARCHAR)"]
        BOOL_TYPE["Boolean Type"]
        UUID_TYPE["UUID Type"]
        NULL_ONLY["All NULL Columns"]
    end

    ARRAY_ALG --> ARRAY_DEF
    DICTIONARY_ALG --> DICTIONARY_DEF
    GORILLA_ALG --> GORILLA_DEF
    DELTADELTA_ALG --> DELTADELTA_DEF
    BOOL_ALG --> BOOL_DEF
    NULL_ALG --> NULL_DEF
    UUID_ALG --> UUID_DEF
    
    INTEGER_TYPES -->|"compressor_for_type()"| DELTADELTA_ALG
    FLOAT_TYPES --> GORILLA_ALG
    TEXT_TYPE --> DICTIONARY_ALG
    BOOL_TYPE --> BOOL_ALG
    UUID_TYPE --> UUID_ALG
    NULL_ONLY --> NULL_ALG
```

Sources: [tsl/src/compression/compression.c:66-85](), [tsl/src/compression/compression.h:212-230](), [tsl/src/compression/compression.c:93-103]().

## Compression Process

The `compress_chunk()` function orchestrates the compression workflow. It uses a `RowCompressor` [tsl/src/compression/compression.h:235-282]() to group rows into batches and apply the appropriate `Compressor` [tsl/src/compression/compression.h:64-70]() to each column.

### Compression Workflow

```mermaid
flowchart TD
    START["compress_chunk()<br/>(compression.c:274)"] --> LOCK["Acquire ExclusiveLock<br/>on uncompressed chunk"]
    LOCK --> FIND_INDEX["ts_guc_enable_compression_indexscan:<br/>find matching BTREE index"]
    FIND_INDEX -->|"Index found"| INDEX_SCAN["Index scan"]
    FIND_INDEX -->|"No index"| TUPLESORT["compress_chunk_sort_relation()"]
    
    INDEX_SCAN --> INIT_COMPRESSOR["row_compressor_init()"]
    TUPLESORT --> INIT_COMPRESSOR
    
    INIT_COMPRESSOR --> PROCESS_ROWS["row_compressor_process_ordered_slot()"]
    
    PROCESS_ROWS --> CHECK_GROUP["row_compressor_new_row_is_in_new_group()"]
    CHECK_GROUP -->|"Same group"| CHECK_FULL["row_compressor_is_full()"]
    CHECK_FULL -->|"Not full"| APPEND["row_compressor_append_row()"]
    CHECK_FULL -->|"Full"| FLUSH["row_compressor_flush()"]
    CHECK_GROUP -->|"New group"| FLUSH
    
    APPEND --> COMPRESSOR_APPEND["Compressor->append_val()"]
    
    FLUSH --> BUILD_TUPLE["Build compressed tuple"]
    BUILD_TUPLE --> METADATA["BatchMetadataBuilder"]
    METADATA --> INSERT["BulkWriter->insert()"]
    
    PROCESS_ROWS -->|"All rows processed"| FINAL_FLUSH["Final row_compressor_flush()"]
    FINAL_FLUSH --> CLEANUP["truncate_relation()"]
    CLEANUP --> UPDATE_CATALOG["compression_chunk_size_catalog_insert()"]
```

### Batch Size Control

The compression system uses `TARGET_COMPRESSED_BATCH_SIZE` (default 1000) at [tsl/src/compression/compression.h:178]() as a heuristic. The GUC `ts_guc_compression_batch_size_limit` [src/guc.c:125]() allows users to tune this behavior.

Sources: [tsl/src/compression/compression.c:274-597](), [tsl/src/compression/compression.h:178](), [src/guc.c:125]().

## Storage Format

Compressed chunks use an internal columnar format with metadata columns for efficient filtering. The schema is built by `build_columndefs()` at [tsl/src/compression/create.c:92]().

### Metadata Column Layout

Compressed batches include metadata columns like `_ts_meta_count` and min/max columns for `orderby` attributes. Version 2 metadata uses a naming scheme [tsl/src/compression/create.c:167-216]() that incorporates MD5 hashes for long column names to ensure they fit within `NAMEDATALEN`.

| Metadata Type | Naming Function | Pattern |
| :--- | :--- | :--- |
| Min (v1) | `column_segment_min_name` | `_ts_meta_min_<attnum>` |
| Max (v1) | `column_segment_max_name` | `_ts_meta_max_<attnum>` |
| Bloom (v2) | `compressed_column_metadata_name_v2` | `_ts_meta_v2_bloom1_<colname>` |

Sources: [tsl/src/compression/create.c:105-121](), [tsl/src/compression/create.c:167-216]().

## Decompression and Query Execution

Decompression can be explicit via `decompress_chunk()` or transparent during query execution. The `ColumnarScan` and `DecompressChunk` nodes handle the retrieval of data from compressed chunks.

For details, see [Decompression and Query Execution](#3.4).

### Transparent Decompression

Transparent decompression allows standard SQL queries to run against compressed chunks. The system utilizes:
- **Vectorized Operations**: Applying predicates to batches before decompression using `ts_guc_enable_vectorized_aggregation` [src/guc.c:111]().
- **Batch Sorted Merge**: Merging batches in order using `ts_guc_enable_decompression_sorted_merge` [src/guc.c:109]().

Sources: [src/guc.c:109-111](), [tsl/src/compression/compression.h:158-182]().

## DML Operations on Compressed Chunks

While compressed chunks are optimized for read-heavy workloads, TimescaleDB supports `INSERT`, `UPDATE`, and `DELETE` on compressed data.

For details, see [DML Operations on Compressed Chunks](#3.3).

- **Inserts**: Can be directed to uncompressed chunks or handled via `ts_guc_enable_direct_compress_insert` [src/guc.c:72]().
- **Deletes**: Optimized batch deletes are enabled via `ts_guc_enable_compressed_direct_batch_delete` [src/guc.c:102]().
- **Updates**: Involve selective decompression of batches, modified rows are typically moved to uncompressed storage.

Sources: [src/guc.c:72-107]().

## Statistics and Monitoring

The `compression_chunk_size` catalog table [tsl/src/compression/api.c:82-127]() tracks the space savings achieved.

| Metric | Source Field |
| :--- | :--- |
| Uncompressed Size | `uncompressed_heap_size`, `uncompressed_index_size` |
| Compressed Size | `compressed_heap_size`, `compressed_index_size` |
| Row Counts | `numrows_pre_compression`, `numrows_post_compression` |

Sources: [tsl/src/compression/api.c:82-127](), [tsl/test/expected/compression.out:127-152]().

---

