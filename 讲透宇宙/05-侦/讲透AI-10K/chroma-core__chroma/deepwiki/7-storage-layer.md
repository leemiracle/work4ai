<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 7 Storage Layer · fetched 2026-11-19 -->

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/Cargo.toml](rust/blockstore/Cargo.toml)
- [rust/blockstore/src/arrow/block/types.rs](rust/blockstore/src/arrow/block/types.rs)
- [rust/blockstore/src/arrow/blockfile.rs](rust/blockstore/src/arrow/blockfile.rs)
- [rust/blockstore/src/arrow/provider.rs](rust/blockstore/src/arrow/provider.rs)
- [rust/blockstore/src/arrow/root.rs](rust/blockstore/src/arrow/root.rs)
- [rust/blockstore/src/arrow/sparse_index.rs](rust/blockstore/src/arrow/sparse_index.rs)
- [rust/blockstore/src/memory/reader_writer.rs](rust/blockstore/src/memory/reader_writer.rs)
- [rust/blockstore/src/types/reader.rs](rust/blockstore/src/types/reader.rs)
- [rust/blockstore/tests/blockfile_writer_test.rs](rust/blockstore/tests/blockfile_writer_test.rs)
- [rust/index/src/fulltext/types.rs](rust/index/src/fulltext/types.rs)
- [rust/index/src/metadata/types.rs](rust/index/src/metadata/types.rs)
- [rust/index/tests/maxscore/ms_20_arrow_block_split.rs](rust/index/tests/maxscore/ms_20_arrow_block_split.rs)
- [rust/storage/Cargo.toml](rust/storage/Cargo.toml)
- [rust/storage/src/admissioncontrolleds3.rs](rust/storage/src/admissioncontrolleds3.rs)
- [rust/storage/src/config.rs](rust/storage/src/config.rs)
- [rust/storage/src/lib.rs](rust/storage/src/lib.rs)
- [rust/storage/src/local.rs](rust/storage/src/local.rs)
- [rust/storage/src/s3.rs](rust/storage/src/s3.rs)
- [rust/types/src/regex/hir.rs](rust/types/src/regex/hir.rs)
- [rust/types/src/regex/literal_expr.rs](rust/types/src/regex/literal_expr.rs)
- [rust/types/src/regex/mod.rs](rust/types/src/regex/mod.rs)
- [rust/types/src/where_parsing.rs](rust/types/src/where_parsing.rs)
- [rust/worker/benches/regex.rs](rust/worker/benches/regex.rs)

</details>



## Purpose and Scope

The Storage Layer provides a unified abstraction over different storage backends for persisting ChromaDB's data structures. This layer handles all interactions with durable storage, including blockfiles (Arrow-formatted data blocks), sparse indexes (roots), and HNSW index files. The storage layer supports multiple backend implementations (S3, GCS, local filesystem) and provides advanced features like request coalescing, rate limiting, and caching.

For information about how the storage layer integrates with the blockfile system, see [Blockstore and Arrow Provider](#7.3). For caching strategies that sit on top of storage, see [Caching Strategy](#7.4). For configuration details, see [Storage Abstraction](#7.1).

---

## Storage Abstraction and Interface

### The Storage Enum

The storage layer is unified under a single `Storage` enum that delegates to different backend implementations:

```mermaid
graph TB
    Storage["Storage enum<br/>(rust/storage/src/lib.rs)"]
    
    Storage --> S3["S3(S3Storage)<br/>AWS S3"]
    Storage --> Object["Object(ObjectStorage)<br/>GCS/Generic"]
    Storage --> Local["Local(LocalStorage)<br/>Filesystem"]
    Storage --> AC["AdmissionControlledS3<br/>S3 with advanced features"]
    
    S3 --> AWSSDK["aws-sdk-s3<br/>AWS Rust SDK"]
    Object --> ObjectStore["object_store crate<br/>Generic interface"]
    Local --> StdFS["std::fs<br/>File operations"]
    AC --> ACProvider["ACStorageProvider<br/>Wraps S3 or Object"]
```

**Unified Storage API**

The `Storage` enum provides a consistent interface across all backends defined in [rust/storage/src/lib.rs:238-469]():

| Method | Description | Returns |
|--------|-------------|---------|
| `get(key, options)` | Read object from storage | `Arc<Vec<u8>>` |
| `get_with_e_tag(key, options)` | Read with ETag for validation | `(Arc<Vec<u8>>, Option<ETag>)` |
| `fetch(key, options, fn)` | Read and transform in single operation | `(FetchReturn, Option<ETag>)` |
| `fetch_batch(keys, options, fn)` | Batch read with transformation | `(FetchReturn, Vec<Option<ETag>>)` |
| `put_bytes(key, bytes, options)` | Write bytes to storage | `Option<ETag>` |
| `put_file(key, path, options)` | Upload file to storage | `Option<ETag>` |
| `delete(key, options)` | Delete single object | `()` |
| `delete_many(keys)` | Batch delete objects | `DeletedObjects` |
| `rename(src, dst)` | Move object (copy + delete) | `()` |
| `copy(src, dst)` | Duplicate object | `()` |
| `list_prefix(prefix, options)` | List objects by prefix | `Vec<String>` |
| `confirm_same(key, etag)` | Verify object hasn't changed | `bool` |

**Options Structures**

The storage layer uses typed options for operation configuration defined in [rust/storage/src/lib.rs:506-582]():

- **`GetOptions`**: Includes priority (`P0`/`P1`), strong consistency flag, and request parallelism flag.
- **`PutOptions`**: Includes mode (`Upsert`, `IfNotExist`, `IfMatch(ETag)`), priority, and optional CMEK.
- **`DeleteOptions`**: Includes priority.

Sources: [rust/storage/src/lib.rs:209-469](), [rust/storage/src/lib.rs:506-582]()

---

## S3Storage Implementation

### Core S3 Client

The `S3Storage` struct wraps the AWS Rust SDK and provides basic S3 operations defined in [rust/storage/src/s3.rs:69-91]():

```mermaid
graph TB
    S3Storage["S3Storage<br/>(rust/storage/src/s3.rs:69)"]
    
    S3Storage --> Client["aws_sdk_s3::Client<br/>AWS SDK client"]
    S3Storage --> Config["S3StorageConfig<br/>bucket, timeouts, part sizes"]
    S3Storage --> Metrics["StorageMetrics<br/>s3_get_count, s3_put_latency_ms"]
    
    S3Storage --> Get["get(key, options)<br/>Single-part download"]
    S3Storage --> GetParallel["get_parallel(key)<br/>Multi-part range download"]
    S3Storage --> Put["put_bytes/put_file<br/>Oneshot or multipart upload"]
    S3Storage --> Delete["delete/delete_many<br/>Single or batch delete"]
    S3Storage --> Copy["copy/rename<br/>Server-side operations"]
    
    Get --> HeadObject["head_object()<br/>Get metadata"]
    GetParallel --> Ranges["get_key_ranges()<br/>Calculate byte ranges"]
    Put --> OneshotCheck["is_oneshot_upload()<br/>< upload_part_size_bytes"]
    
    OneshotCheck -->|Yes| Oneshot["oneshot_upload()<br/>Single PutObject"]
    OneshotCheck -->|No| Multipart["multipart_upload()<br/>CreateMultipartUpload + UploadPart + CompleteMultipartUpload"]
```

### Multipart Upload Strategy

For large objects (>= `upload_part_size_bytes`, default 5MB), S3Storage uses multipart uploads to improve reliability and enable resumption [rust/storage/src/s3.rs:198-230]():

1.  **Preparation**: Calculate part count and initialize upload ID via `prepare_multipart_upload()`.
2.  **Part Upload**: Upload parts via `upload_part()`.
3.  **Completion**: Finalize via `finish_multipart_upload()` with part ETags.

### Parallel Download Strategy

S3Storage supports parallel range requests to speed up large downloads [rust/storage/src/s3.rs:253-303]():

1.  **HEAD Request**: Determine object size and calculate byte ranges based on `download_part_size_bytes` (default 8MB).
2.  **Concurrent GETs**: Issue range requests concurrently using `buffer_unordered()`.
3.  **Buffer Assembly**: Write each range directly to pre-allocated buffer slice.

### Error Handling and Retry

The S3 client is configured with comprehensive error handling [rust/storage/src/s3.rs:133-186]():

-   **Retry Configuration**: Configurable retry count (default 3 attempts) with exponential backoff [rust/storage/src/config.rs:127-133]().
-   **Timeout Configuration**: Separate connect timeout (5s) and request timeout (60s) [rust/storage/src/config.rs:118-129]().
-   **Error Translation**: Converts AWS SDK errors to `StorageError` enum with context (e.g., mapping `NoSuchKey` to `StorageError::NotFound`) [rust/storage/src/s3.rs:142-147]().

Sources: [rust/storage/src/s3.rs:69-303](), [rust/storage/src/config.rs:80-162]()

---

## Admission Controlled S3 Storage

### Architecture Overview

`AdmissionControlledS3Storage` wraps either `S3Storage` or `ObjectStorage` with advanced proxy features for production workloads [rust/storage/src/admissioncontrolleds3.rs:332-343]():

```mermaid
graph TB
    subgraph "AdmissionControlledS3Storage"
        AC["AdmissionControlledS3Storage<br/>(admissioncontrolleds3.rs:332)"]
        
        AC --> Provider["ACStorageProvider<br/>S3 or Object backend"]
        AC --> Requests["outstanding_read_requests<br/>HashMap<String, InflightRequest>"]
        AC --> RateLimit["rate_limiter<br/>RateLimitPolicy"]
        AC --> Metrics["AdmissionControlledS3StorageMetrics<br/>Dedup, wait times"]
    end
    
    Provider --> S3Backend["S3Storage"]
    Provider --> ObjectBackend["ObjectStorage"]
    
    RateLimit --> CountPolicy["CountBasedPolicy<br/>Semaphore-based limiting"]
    
    Requests --> InflightReq["InflightRequest<br/>priority_holder, senders[]"]
    InflightReq --> PriorityHolder["PriorityHolder<br/>P0/P1 counters"]
```

### Request Coalescing (Deduplication)

The admission controller deduplicates concurrent read requests for the same key [rust/storage/src/admissioncontrolleds3.rs:826-1025]():

1.  **Lock and Check**: Acquire lock on `outstanding_read_requests` HashMap.
2.  **Existing Request**: If key exists, add a new sender channel to existing `InflightRequest` and await on receiver.
3.  **New Request**: Create new `InflightRequest` with first sender, spawn fetch task, and notify all waiters on completion.

### Priority Queue System

The storage layer implements a two-tier priority system for bandwidth allocation [rust/storage/src/admissioncontrolleds3.rs:607-622]():

| Priority | Use Case | Bandwidth Allocation |
|----------|----------|----------------------|
| `P0` | Synchronous user queries, critical operations | 70% (default) |
| `P1` | Background tasks (compaction, prefetch) | 30% (default) |

Sources: [rust/storage/src/admissioncontrolleds3.rs:1-1025](), [rust/storage/src/config.rs:179-204]()

---

## Blockstore and Arrow Provider

### BlockManager

The `BlockManager` handles all `Block` (data block) storage operations and caching [rust/blockstore/src/arrow/provider.rs:88-97]():

```mermaid
graph TB
    subgraph "BlockManager (provider.rs:88)"
        BM["BlockManager"]
        
        BM --> BlockCache["block_cache<br/>PersistentCache<Uuid, Block>"]
        BM --> Storage["storage: Storage<br/>Durable backend"]
    end
    
    BM --> Get["get(prefix_path, id, priority)<br/>Read block"]
    BM --> Prefetch["prefetch(prefix_path, id, priority)<br/>Disk-only cache"]
    BM --> Flush["flush(block, prefix_path, cmek)<br/>Write to storage"]
```

**Key Format** [rust/index/src/fulltext/types.rs:54-59]():
- Legacy collections: `hnsw/{uuid}/{file}`
- Modern collections: `{prefix_path}/hnsw/{uuid}/{file}`

### RootManager

The `RootManager` handles sparse index (root) storage and caching [rust/blockstore/src/arrow/provider.rs:95](). It is responsible for mapping keys to specific block IDs within a blockfile [rust/blockstore/src/arrow/sparse_index.rs:112-129]().

Sources: [rust/blockstore/src/arrow/provider.rs:58-127](), [rust/blockstore/src/arrow/sparse_index.rs:1-212]()

---

## Caching Strategy

ChromaDB employs a multi-tier caching strategy to minimize storage latency:

1.  **Memory Cache**: Uses `PersistentCache` to store deserialized `Block` and `RootReader` objects in memory [rust/blockstore/src/arrow/provider.rs:82-83]().
2.  **Disk Cache**: The `prefetch` mechanism writes blocks directly to the local disk cache to warm background tasks without polluting memory [rust/blockstore/src/arrow/provider.rs:143-153]().
3.  **HNSW Cache**: A specialized cache for HNSW index segments, restricted to one index per collection [rust/index/src/metadata/types.rs:54-59]().

For details, see [Caching Strategy](#7.4).

Sources: [rust/blockstore/src/arrow/provider.rs:80-176](), [rust/index/src/metadata/types.rs:54-59]()

---

## Configuration

The storage layer is configured via the `StorageConfig` enum, supporting `S3`, `Object`, `Local`, and `AdmissionControlledS3` [rust/storage/src/config.rs:14-24]().

**Example S3 Configuration Defaults** [rust/storage/src/config.rs:114-162]():
-   **Bucket**: `chroma-storage`
-   **Part Size**: 5MB (Upload), 8MB (Download)
-   **Retry Count**: 3

Sources: [rust/storage/src/config.rs:1-306]()

---

