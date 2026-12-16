<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 5 Built-in Data Sources · fetched 2026-11-13 -->

# Built-in Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/components/Sidebar.astro](docs/src/components/Sidebar.astro)
- [docs/src/content/docs/common_resources/id_generation.mdx](docs/src/content/docs/common_resources/id_generation.mdx)
- [docs/src/content/docs/connectors/localfs.mdx](docs/src/content/docs/connectors/localfs.mdx)
- [docs/src/content/docs/connectors/oci_object_storage.mdx](docs/src/content/docs/connectors/oci_object_storage.mdx)
- [docs/src/content/docs/getting_started/overview.mdx](docs/src/content/docs/getting_started/overview.mdx)
- [docs/src/content/docs/ops/entity_resolution.mdx](docs/src/content/docs/ops/entity_resolution.mdx)
- [python/cocoindex/connectorkits/__init__.py](python/cocoindex/connectorkits/__init__.py)
- [python/cocoindex/connectors/localfs/_common.py](python/cocoindex/connectors/localfs/_common.py)
- [python/cocoindex/connectors/localfs/_source.py](python/cocoindex/connectors/localfs/_source.py)
- [python/tests/connectors/test_file_path.py](python/tests/connectors/test_file_path.py)
- [python/tests/connectors/test_localfs_live.py](python/tests/connectors/test_localfs_live.py)
- [python/tests/connectors/test_localfs_source.py](python/tests/connectors/test_localfs_source.py)
- [python/tests/connectors/test_localfs_target.py](python/tests/connectors/test_localfs_target.py)

</details>



This page documents CocoIndex's built-in source connectors that ingest data from various storage systems. Source connectors implement standardized interfaces for reading files from filesystems, cloud storage, and databases. They provide features like pattern-based filtering, incremental updates via metadata tracking, and real-time change notifications.

For information about how sources integrate into flow definitions, see [App and Processing Components](#3.1). For processing the ingested data, see [Built-in Processing Functions](#6).

## Overview

CocoIndex provides built-in source connectors for file systems, cloud storage, and streaming platforms. These connectors bridge external data into the CocoIndex "Target = F(Source)" model.

| Category | Source Connector | Purpose | Change Detection |
| :--- | :--- | :--- | :--- |
| **Storage** | `LocalFile` | Read files from local filesystem [python/cocoindex/connectors/localfs/_source.py:72-82]() | `os.stat` / `watchdog` |
| **Storage** | `AmazonS3` | Read objects from AWS S3 / MinIO | ETag / LastModified |
| **Storage** | `GoogleDrive` | Read files from Google Drive | Polling via Drive API |
| **Storage** | `OCIObjectStorage` | Read objects from Oracle Cloud Infrastructure | Polling / Events via Streaming |
| **Database** | `Postgres` | Read rows from PostgreSQL tables | Query-based fetching |
| **Streaming**| `Kafka` | Consume messages from Kafka topics | Native stream/map feeds |

### System Integration Diagram

The following diagram maps high-level source concepts to the internal Python structures that manage data ingestion across file systems and cloud storage.

```mermaid
graph TB
    subgraph "Natural Language Space"
        FS["Local Filesystem"]
        S3["Cloud Storage S3"]
        OCI["OCI Object Storage"]
        DB["Relational DB Postgres"]
        Stream["Streaming Kafka"]
    end

    subgraph "Code Entity Space Python SDK"
        DirWalker["localfs.DirWalker"]
        S3Walker["amazon_s3.S3Walker"]
        OCIWalker["oci_object_storage.OCIWalker"]
        PgTableSource["postgres.PgTableSource"]
        KafkaSource["kafka.KafkaSource"]
        
        FileLike["resources.file.FileLike"]
        RowFetcher["postgres.RowFetcher"]
        LiveMapFeed["kafka.LiveMapFeed"]
    end

    FS --> DirWalker
    S3 --> S3Walker
    OCI --> OCIWalker
    DB --> PgTableSource
    Stream --> KafkaSource

    DirWalker --> FileLike
    S3Walker --> FileLike
    OCIWalker --> FileLike
    PgTableSource --> RowFetcher
    KafkaSource --> LiveMapFeed
```

**Sources:** [python/cocoindex/connectors/localfs/_source.py:72-82](), [docs/src/content/docs/connectors/oci_object_storage.mdx:49-61]()

## File System and Cloud Storage Sources

These sources are designed to handle unstructured or semi-structured data stored as files. They support recursive directory traversal, pattern matching, and file metadata tracking (size, mtime, ETag).

### Key Components
- **`LocalFile`**: Uses `DirWalker` for local filesystem scanning [python/cocoindex/connectors/localfs/_source.py:72-82](). It supports `walk_dir` and provides `File` objects that implement async reading via thread pools to avoid blocking the event loop [python/cocoindex/connectors/localfs/_source.py:35-40](). It uses `FilePath` to maintain stable memoization keys across project moves [python/cocoindex/connectors/localfs/_common.py:12-32]().
- **`AmazonS3`**: Uses `list_objects` and `get_object` via `aiobotocore`. It interprets S3 URIs and supports `S3FilePath` memoization keys that incorporate bucket names for stability.
- **`GoogleDrive`**: Implements `GoogleDriveSource` using service account credentials. It handles the mapping of Google Drive file IDs to stable paths.
- **`OCIObjectStorage`**: Uses `list_objects` via an `ObjectStorageClient` wrapper to iterate over buckets with prefix filtering and optional live event streaming [docs/src/content/docs/connectors/oci_object_storage.mdx:33-73]().

For details, see [File System and Cloud Storage Sources](#5.1).

**Sources:** [python/cocoindex/connectors/localfs/_source.py:35-82](), [python/cocoindex/connectors/localfs/_common.py:12-32](), [docs/src/content/docs/connectors/oci_object_storage.mdx:33-73]()

## Database and Streaming Sources

These sources handle structured data or continuous event streams. They are often used as the "root" of a pipeline that feeds into vector databases or knowledge graphs.

### Key Components
- **`Postgres`**: Uses `PgTableSource` and a `RowFetcher` to pull data from relational tables. It supports custom `row_type` (dataclasses or Pydantic models) to provide structured access to records [python/cocoindex/connectors/postgres/_source.py:79-103]() (see child page for implementation details).
- **`Kafka`**: A high-performance streaming source. It can expose a topic as a `LiveStream` (raw messages) or a `LiveMapFeed` (keyed change events).
- **`Iggy`**: High-throughput message streaming integration with async adapters.

```mermaid
graph LR
    subgraph "Code Entity Space Postgres Connector"
        PgTableSource["PgTableSource"]
        RowFetcher["RowFetcher"]
        RowFactory["_create_row_factory()"]
        RecordType["RecordType"]
    end

    subgraph "Natural Language Space"
        Table["Postgres Table"]
        Schema["SQL Schema"]
        Mapping["Type Mapping"]
    end

    Table --> PgTableSource
    Schema --> RecordType
    PgTableSource --> RowFetcher
    RowFetcher --> RowFactory
    RowFactory --> Mapping
```

For details, see [Database and Streaming Sources](#5.2).

**Sources:** [docs/src/content/docs/getting_started/overview.mdx:8-12]()

## Common Features

### Pattern Matching and Filtering
Most file-based sources utilize a `FilePathMatcher` (like `PatternFilePathMatcher`) to include or exclude files based on glob patterns (e.g., `**/*.md`) [python/cocoindex/resources/file.py:17-19](). This is used extensively in `DirWalker` [python/cocoindex/connectors/localfs/_source.py:132-138]() and cloud object walkers.

### Stability and Memoization
CocoIndex ensures that data from sources is uniquely identified using `StableKey`. For instance, `FilePath` implements `__coco_memo_key__` to ensure that even if the absolute path changes, the object is recognized as the same entity across runs based on its base directory context key and relative path [python/cocoindex/connectors/localfs/_common.py:12-32]().

### Live Mode Integration
Sources integrate with the `LiveComponent` protocol. Streaming sources provide ready awaitable handles to the engine, allowing CocoIndex to track when a specific message has been fully processed before committing offsets [python/cocoindex/connectorkits/__init__.py:10-40](). Local filesystem sources use `watchdog` observers to provide real-time updates when `live=True`.

**Sources:** [python/cocoindex/connectors/localfs/_source.py:132-138](), [python/cocoindex/connectors/localfs/_common.py:12-32](), [python/cocoindex/connectorkits/__init__.py:10-40]()

---

