<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · extra page Flat Vector Index · fetched 2026-11-19 -->

# Flat Vector Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/repos/db/vector/dynamic/backup_test.go](adapters/repos/db/vector/dynamic/backup_test.go)
- [adapters/repos/db/vector/dynamic/config.go](adapters/repos/db/vector/dynamic/config.go)
- [adapters/repos/db/vector/dynamic/config_update_race_test.go](adapters/repos/db/vector/dynamic/config_update_race_test.go)
- [adapters/repos/db/vector/dynamic/drop_target_vector_test.go](adapters/repos/db/vector/dynamic/drop_target_vector_test.go)
- [adapters/repos/db/vector/dynamic/index.go](adapters/repos/db/vector/dynamic/index.go)
- [adapters/repos/db/vector/dynamic/index_test.go](adapters/repos/db/vector/dynamic/index_test.go)
- [adapters/repos/db/vector/dynamic/restore_integration_test.go](adapters/repos/db/vector/dynamic/restore_integration_test.go)
- [adapters/repos/db/vector/dynamic/restore_legacy_integration_test.go](adapters/repos/db/vector/dynamic/restore_legacy_integration_test.go)
- [adapters/repos/db/vector/flat/config.go](adapters/repos/db/vector/flat/config.go)
- [adapters/repos/db/vector/flat/config_update_test.go](adapters/repos/db/vector/flat/config_update_test.go)
- [adapters/repos/db/vector/flat/index.go](adapters/repos/db/vector/flat/index.go)
- [adapters/repos/db/vector/flat/index_test.go](adapters/repos/db/vector/flat/index_test.go)
- [adapters/repos/db/vector/flat/metadata.go](adapters/repos/db/vector/flat/metadata.go)
- [adapters/repos/db/vector/flat/metadata_test.go](adapters/repos/db/vector/flat/metadata_test.go)
- [adapters/repos/db/vector/flat/pools.go](adapters/repos/db/vector/flat/pools.go)
- [adapters/repos/db/vector/hnsw/accessors.go](adapters/repos/db/vector/hnsw/accessors.go)
- [adapters/repos/db/vector/noop/index.go](adapters/repos/db/vector/noop/index.go)
- [adapters/repos/db/vector_index.go](adapters/repos/db/vector_index.go)
- [entities/vectorindex/flat/config.go](entities/vectorindex/flat/config.go)
- [entities/vectorindex/flat/config_test.go](entities/vectorindex/flat/config_test.go)

</details>



The Flat Vector Index in Weaviate is a brute-force vector similarity search implementation that provides exact nearest neighbor search with 100% recall. It exhaustively compares a query vector to all vectors in the index, making it ideal for small or medium-sized datasets when precise results are required. This index operates as the foundational search structure before an optional upgrade to the more complex HNSW index used in Weaviate’s Dynamic Vector Index.

This page documents the Flat Vector Index’s internal mechanism, including caching, compression techniques (Binary Quantization, Rotational Quantization variants), and its metadata persistence strategy. It is a leaf documentation page specific to the Flat index implementation.

For related indexes and the upgrade path, see the sibling pages for the [HNSW Vector Index](#6.4.1) and the [Dynamic Vector Index](#6.4.3).

---

## Architecture Overview

The Flat index organizes vector data primarily within an LSM-KV store via named buckets while persisting metadata in a BoltDB file. It offers optional vector compression to reduce storage and memory costs using one of the supported methods (BQ, RQ1, or RQ8) and an optional in-memory cache that accelerates vector retrieval during search.

Internally, the index manages concurrent access, synchronization locks, and memory pools for efficient vector and key operations.

```mermaid
graph TB
    subgraph "FlatIndex [flat struct]"
        FLAT[flat struct<br/>(vector/flat/index.go:48-78)]
        CONFIG[Config<br/>ID, RootPath, Logging, AllocChecker]
        USERCONFIG[UserConfig<br/>Distance, Compression (BQ/RQ), Cache]
        STORE[lsmkv.Store<br/>Vector buckets]
        METADATA[BoltDB Metadata<br/>(meta.db)]
        POOLS[pools struct<br/>Memory pools for keys and slices]
        PQPOOL[pqResults<br/>Priority queue result pool]
        CACHE[Cache (optional)<br/>Compressed vector cache]
        QUANTIZER[Quantizer interface<br/>Compression quantizer instance]
    end

    FLAT --> CONFIG
    FLAT --> USERCONFIG
    FLAT --> STORE
    FLAT --> METADATA
    FLAT --> POOLS
    FLAT --> PQPOOL
    FLAT --> CACHE
    FLAT --> QUANTIZER

    subgraph "Storage"
        STORE --> BUCKET_VECTORS[Main vectors bucket<br/>helpers.VectorsBucketLSM]
        STORE --> BUCKET_COMPRESSED[Compressed vectors bucket<br/>helpers.GetCompressedBucketName()]
    end
    
    subgraph "Metadata Persistence"
        METADATA --> VECTOR_METADATA_BUCKET[vectorMetadataBucket<br/>Bolt bucket]
        VECTOR_METADATA_BUCKET --> DIMENSIONS[Dimensions (int32)]
        VECTOR_METADATA_BUCKET --> RQDATA[RQ quantization data (msgpack)]
    end
```

*Diagram: Core Components of the Flat Vector Index and Storage*

Sources: [adapters/repos/db/vector/flat/index.go:48-78](), [adapters/repos/db/vector/flat/metadata.go:30-68](), [entities/vectorindex/flat/config.go:43-52]()

---

## Core Data Structure

The core `flat` struct defined in `adapters/repos/db/vector/flat/index.go` maintains the main state and operational handles:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Physical identifier naming the index (e.g. `"main"`, or `"vectors_<name>"`) |
| `rootPath` | string | Filesystem path base for index files |
| `dims` | int32 (atomic) | Dimensionality of vectors indexed |
| `metadata` | *bolt.DB | BoltDB handle persisting metadata (dimensions, quantizer data) |
| `metadataLock` | *sync.RWMutex | Synchronizes access to `metadata` |
| `store` | *lsmkv.Store | LSM-KV store managing vector buckets |
| `logger` | logrus.FieldLogger | Logger instance for observations |
| `distancerProvider` | distancer.Provider | Distance metric implementation (Cosine, DotProduct, L2 etc.) |
| `compressed` | atomic.Bool | Flag whether vector compression is enabled |
| `compressionType` | CompressionType | Compression method (BQ, RQ1, RQ8, or None) |
| `quantizer` | Quantizer | Compression quantizer instance for quantizing vectors |
| `cache` | *Cache | Optional in-memory compressed vector cache |
| `cachePrefilled` | atomic.Bool | Flag indicating whether cache contains all indexed vectors |
| `pqResults` | *common.PqMaxPool | Pool used in top-k search priority queue |
| `pool` | *pools | Internal memory pools for keys and byte slices |
| `count` | uint64 (atomic) | Number of indexed vectors |
| `concurrentCacheReads` | int | Number of concurrent workers for cache rescoring |

Sources: [adapters/repos/db/vector/flat/index.go:48-78]()

---

## Initialization and Configuration

### Index Creation

The Flat Vector Index instance is created via the exported `New()` function accepting a configuration struct, user config, and an LSM-KV store.

```mermaid
graph LR
    NEW["New(cfg, uc, store)"]
    VALIDATE["cfg.Validate()"]
    INIT_STRUCT["Create flat struct with initial fields"]
    INIT_BUCKETS["initBuckets() - create LSM-KV buckets"]
    RESTORE_META["restoreMetadata() - load persisted dims & RQ data"]
    CREATE_QUANTIZER["Create quantizer (BQ immediate, RQ deferred)"]
    CREATE_CACHE["Create in-memory vector cache (optional)"]
    RETURN["Return initialized index instance"]
    
    NEW --> VALIDATE
    VALIDATE --> INIT_STRUCT
    INIT_STRUCT --> INIT_BUCKETS
    INIT_BUCKETS --> RESTORE_META
    RESTORE_META --> CREATE_QUANTIZER
    CREATE_QUANTIZER --> CREATE_CACHE
    CREATE_CACHE --> RETURN
```

Key steps in initialization:
- **Config Validation**: Checks mandatory fields such as `ID`, `RootPath`, and distance provider presence.  
- **Bucket Initialization**: Creates two LSM-KV buckets: the main vector bucket and the compressed vector bucket.  
- **Metadata Restoration**: Opens the Bolt metadata database (`meta.db`) and restores dimensions and quantization metadata if available.  
- **Quantizer Setup**: If Binary Quantization (BQ) is enabled, the quantizer is created immediately. If using Rotational Quantization (RQ), restoration or creation is deferred until vectors are loaded.  
- **Cache Creation**: If enabled via user config, an in-memory cache wraps compressed vectors to speed up search rescoring.

Sources: [adapters/repos/db/vector/flat/index.go:81-132](), [adapters/repos/db/vector/flat/metadata.go:164-193]()

### User Configuration Parameters

User-configurable fields for the Flat index are defined in `entities/vectorindex/flat/config.go`. These include:

| Parameter                    | Type                  | Default | Description                                        |
| ---------------------------- | --------------------- | ------- | ------------------------------------------------ |
| `Distance`                   | string                | "cosine" | Distance metric to use (cosine, dot, l2-squared) |
| `VectorCacheMaxObjects`      | int                   | 1e12    | Maximum object count for in-memory vector cache  |
| `BQ.Enabled`                 | bool                  | false   | Enable Binary Quantization compression            |
| `BQ.RescoreLimit`            | int                   | -1      | Number of candidates to fully rescore after BQ    |
| `BQ.Cache`                   | bool                  | false   | Enable caching of compressed vectors               |
| `RQ.Enabled`                 | bool                  | false   | Enable Rotational Quantization compression         |
| `RQ.Bits`                   | int                   | 8       | Bits per dimension for RQ (1 or 8)                  |
| `RQ.RescoreLimit`            | int                   | -1      | Rescore limit number for RQ                          |
| `RQ.Cache`                   | bool                  | false   | Enable caching for RQ compressed vectors            |

Only one compression method (BQ, RQ, or none) can be enabled at a time.

Sources: [entities/vectorindex/flat/config.go:43-52](), [entities/vectorindex/flat/config.go:69-84]()

---

## Vector Storage and Management

### Storage Layout

Vectors are stored in two LSM-KV buckets managed by the `lsmkv.Store`:

- **Main vectors bucket** (e.g. `vectors`) stores raw vectors serialized in little-endian float32 bytes, keyed by 8-byte BigEndian vector ID.
- **Compressed vectors bucket** (e.g. `vectors_compressed`) stores compressed vectors keyed similarly, format depending on compression:
  - BQ and RQ1: stored as slices of `uint64` (bit-packed)
  - RQ8: stored as a byte slice
- **Metadata file** (`meta.db`) using BoltDB holds:
  - Vector dimensionality
  - Serialized quantization metadata for RQ methods

```mermaid
graph TB
    subgraph "LSM-KV Store Buckets"
        MAIN_BUCKET["Main Vectors Bucket<br/>helpers.VectorsBucketLSM"]
        COMPRESSED_BUCKET["Compressed Vectors Bucket<br/>helpers.GetCompressedBucketName()"]
    end

    subgraph "Main Bucket Contents"
        KEY_MAIN["Key: vector ID (uint64, BigEndian)"]
        VAL_MAIN["Value: []float32 (little endian)"]
    end

    subgraph "Compressed Bucket Contents"
        KEY_COMP["Key: vector ID (uint64, BigEndian)"]
        VAL_BQ_RQ1["Value (BQ/RQ1): []uint64 (bit-packed)"]
        VAL_RQ8["Value (RQ8): []byte"]
    end

    subgraph "Metadata File (BoltDB)"
        META_BUCKET["bucket: vectorMetadataBucket"]
        DIMENSIONS["stored int32 dimensions"]
        RQ_METADATA["RQ quantization metadata (msgpack)"]
    end

    MAIN_BUCKET --> KEY_MAIN
    MAIN_BUCKET --> VAL_MAIN

    COMPRESSED_BUCKET --> KEY_COMP
    COMPRESSED_BUCKET --> VAL_BQ_RQ1
    COMPRESSED_BUCKET --> VAL_RQ8

    META_BUCKET --> DIMENSIONS
    META_BUCKET --> RQ_METADATA
```

Sources: [adapters/repos/db/vector/flat/index.go:232-237](), [adapters/repos/db/vector/flat/metadata.go:30-68]()

### Adding Vectors

Adding vectors involves converting the float32 slice to a byte slice and storing it in the main bucket, optionally quantizing and caching the compressed version.

Key operations during `Add()` ([index.go:367-395] and related):
- **Dimension checking**: On the first inserted vector, dimensions are set. Subsequent inserts must match dimensionality.  
- **Normalization**: For cosine or dot product distance, vectors are normalized before indexing (unit length).  
- **Storage**: Vector bytes are stored into the LSM-KV main bucket keyed by ID.  
- **Compression & caching**: If compression enabled, vector is quantized, and compressed vector stored in compressed bucket; if caching enabled, the compressed vector is stored in cache (see [index.go:849-870] for the preloading details).  
- **Vector count** is incremented atomically.

Sources: [adapters/repos/db/vector/flat/index.go:367-395](), [adapters/repos/db/vector/flat/index.go:828-847](), [adapters/repos/db/vector/flat/index.go:849-870]()

### Deleting Vectors

Deleting a vector removes it from:
- The optional in-memory vector cache  
- The main vectors bucket  
- The compressed vectors bucket (if compression is enabled)

This is performed via the `Delete()` method in [index.go:397-416]().

Sources: [adapters/repos/db/vector/flat/index.go:397-416]()

---

## Vector Compression

Vector compression reduces storage and memory usage during search. The Flat index supports three methods:

| Compression Type | Bits per Dimension | Typical Compression Ratio | Description                          |
|------------------|--------------------|---------------------------|------------------------------------|
| **BQ** (Binary Quantization) | 1 bit             | ~32x (compared to float32) | High compression with quantization using hyperplane binarization |
| **RQ1** (1-bit Rotational Quantization) | 1 bit         | ~32x                          | 1-bit quantization after rotation matrices |
| **RQ8** (8-bit Rotational Quantization) | 8 bits         | ~4x                           | 8-bit quantization after rotation matrices for better accuracy |

The actual compressed data is stored in the compressed bucket. RQ quantization uses rotation matrices, swaps, and signs stored as metadata in BoltDB for reconstructing and decompressing vectors during search.

Sources: [adapters/repos/db/vector/flat/index.go:164-177](), [adapters/repos/db/vector/flat/metadata.go:39-68]()

### Metadata Persistence of Compression Data

Metadata supporting compression includes:

- The vector dimensionality (int32), stored in the BoltDB vector metadata bucket.  
- Serialized RQ structures: rotation swaps, signs, rounding parameters packed in `RQDataContainer` structs using `msgpack` for safe persistence.  
- Data versioning for RQ quantization format to maintain backward compatibility.

This guarantees that compression state can be restored correctly on index reload.

Sources: [adapters/repos/db/vector/flat/metadata.go:44-68](), [adapters/repos/db/vector/flat/metadata.go:195-213]()

---

## Search Operations

### Uncompressed Search

Search with uncompressed vectors executes an exhaustive linear scan:

- The index iterates over all keys and vector values in the main LSM-KV bucket.  
- A priority queue retains the top-k vectors with lowest distance to the query vector.  
- The `SearchByVector()` method encapsulates this logic, internally leveraging a cursor on the bucket for forward iteration.

This approach guarantees exact results but is linear in the number of indexed vectors.

Sources: [adapters/repos/db/vector/flat/index.go:437-453](), [adapters/repos/db/vector/flat/index.go:583-624](), [adapters/repos/db/vector/flat/index.go:670-679]()

### Compressed Search with Rescoring

When compression is enabled, the search performs two stages:

1. **Approximate Top-k Retrieval**: Search is performed on compressed vectors stored in the compressed bucket using `searchByVectorQuantized()`. This yields a candidate set limited by the configured rescore limit.  
2. **Exact Rescoring**: For candidates, the comparable uncompressed vectors are retrieved from main storage or cache, and their exact distance values are recalculated to re-rank results accurately.

The rescoring uses worker goroutines governed by `concurrentCacheReads` for parallelism.

Sources: [adapters/repos/db/vector/flat/index.go:465-537](), [adapters/repos/db/vector/flat/index.go:103]()

---

## Lifecycle Operations

### Flushing, Shutdown, and Dropping

- **Flush** is a no-op for Flat index as LSM-KV persists asynchronously.  
- **Shutdown** closes the metadata BoltDB database handle to release file resources.  
- **Drop** deletes the persisted metadata file on disk unless instructed to keep it.

These operations are essential for lifecycle management, safe shutdowns, and cleanup.

Sources: [adapters/repos/db/vector/flat/index.go:783-800](), [adapters/repos/db/vector/flat/metadata.go:73-93]()

### Backup and Restore

- **File lists for backup** include the metadata file (`meta.db`).  
- **Restore on startup** reads the persisted metadata (dimensions, quantizer data), enabling seamless resumption of operations with the same index state.

Backup makes use of atomic, torn-free copies of the BoltDB metadata file.

Sources: [adapters/repos/db/vector/flat/index.go:806-822](), [adapters/repos/db/vector/flat/metadata.go:95-142]()

---

## Bridging Natural Language and Code Entities: Flat Vector Index

```mermaid
graph TD
    NL_VECTORS["User Vectors (float32 slices)"]
    FLAT_INDEX["flat struct<br/>(adapters/repos/db/vector/flat/index.go)"]
    CONFIG["Config struct"]
    USER_CONFIG["UserConfig (compression, cache)"]
    LSMKV_STORE["lsmkv.Store (vector data buckets)"]
    BUCKET_VECTORS["Vectors Bucket (helpers.VectorsBucketLSM)"]
    BUCKET_COMPRESSED["Compressed Vectors Bucket"]
    BOLTDB_META["BoltDB metadata (meta.db)"]
    QUANTIZER["Quantizer interface<br/>Compress & decompress vectors"]
    CACHE["Cache struct<br/>Compressed vector cache"]

    NL_VECTORS --> FLAT_INDEX
    CONFIG --> FLAT_INDEX
    USER_CONFIG --> FLAT_INDEX
    FLAT_INDEX --> LSMKV_STORE
    LSMKV_STORE --> BUCKET_VECTORS
    LSMKV_STORE --> BUCKET_COMPRESSED
    FLAT_INDEX --> BOLTDB_META
    FLAT_INDEX --> QUANTIZER
    FLAT_INDEX --> CACHE
```

*Diagram: Relation Between User Vector Data and Flat Index Code Entities*

```mermaid
graph TD
    ADD_METHOD["flat.Add(vectorID, vector)"]
    STORE ["store *lsmkv.Store"]
    BUCKETS["buckets: vectors & compressed"]
    METADATA["metadata *bolt.DB"]
    QUANTIZE_FN["quantizer.Quantize()"]
    CACHE_GET_SET["cache.Store()/cache.Get()"]
    SEARCH_FN["SearchByVector(), SearchByVectorDistance()"]
    PRIORITY_QUEUE["pqResults *common.PqMaxPool"]

    ADD_METHOD --> STORE
    STORE --> BUCKETS
    ADD_METHOD --> QUANTIZE_FN
    ADD_METHOD --> CACHE_GET_SET
    SEARCH_FN --> BUCKETS
    SEARCH_FN --> CACHE_GET_SET
    SEARCH_FN --> PRIORITY_QUEUE
    METADATA -->|dimensions, RQ data| ADD_METHOD
```

*Diagram: Key Code Entities Involved in Add and Search Operations*

---

# Summary

The Flat Vector Index in Weaviate is a robust, brute-force exact vector search implementation. It provides flexible vector compression support with three quantization methods, optional caching of compressed vectors for speed, and persistence of critical metadata in a BoltDB file for correct restoration. Though straightforward in design, it carefully manages concurrency, caching, and compression to deliver efficient and exact similarity search across Weaviate's vector data. It serves as the base vector index before optionally upgrading to the HNSW index supporting approximate but faster search on large datasets.

---

Sources:

- [adapters/repos/db/vector/flat/index.go:1-207]()
- [adapters/repos/db/vector/flat/metadata.go:1-213]()
- [entities/vectorindex/flat/config.go:1-236]()
- [adapters/repos/db/vector/flat/index_test.go:1-233]()
- [adapters/repos/db/vector_index.go:1-57]()

---

