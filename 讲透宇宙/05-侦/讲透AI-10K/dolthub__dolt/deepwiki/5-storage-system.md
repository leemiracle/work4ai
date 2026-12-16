<!-- source: DeepWiki mcp.deepwiki.com · repo dolthub/dolt · page 5 Storage System · fetched 2026-11-19 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/libraries/doltcore/remotestorage/chunk_store.go](go/libraries/doltcore/remotestorage/chunk_store.go)
- [go/store/chunks/chunk_store.go](go/store/chunks/chunk_store.go)
- [go/store/chunks/chunk_store_common_test.go](go/store/chunks/chunk_store_common_test.go)
- [go/store/chunks/memory_store.go](go/store/chunks/memory_store.go)
- [go/store/chunks/test_utils.go](go/store/chunks/test_utils.go)
- [go/store/datas/commit_closure.go](go/store/datas/commit_closure.go)
- [go/store/nbs/benchmarks/block_store_benchmarks.go](go/store/nbs/benchmarks/block_store_benchmarks.go)
- [go/store/nbs/benchmarks/file_block_store.go](go/store/nbs/benchmarks/file_block_store.go)
- [go/store/nbs/benchmarks/null_block_store.go](go/store/nbs/benchmarks/null_block_store.go)
- [go/store/nbs/generational_chunk_store.go](go/store/nbs/generational_chunk_store.go)
- [go/store/nbs/nbs_metrics_wrapper.go](go/store/nbs/nbs_metrics_wrapper.go)
- [go/store/nbs/store.go](go/store/nbs/store.go)
- [go/store/nbs/store_test.go](go/store/nbs/store_test.go)
- [go/store/prolly/address_map.go](go/store/prolly/address_map.go)
- [go/store/prolly/artifact_map.go](go/store/prolly/artifact_map.go)
- [go/store/prolly/commit_closure.go](go/store/prolly/commit_closure.go)
- [go/store/prolly/tree/chunker.go](go/store/prolly/tree/chunker.go)
- [go/store/prolly/tree/chunker_test.go](go/store/prolly/tree/chunker_test.go)
- [go/store/prolly/tree/diff.go](go/store/prolly/tree/diff.go)
- [go/store/prolly/tree/map.go](go/store/prolly/tree/map.go)
- [go/store/prolly/tree/merge.go](go/store/prolly/tree/merge.go)
- [go/store/prolly/tree/mutator.go](go/store/prolly/tree/mutator.go)
- [go/store/prolly/tree/node_cursor.go](go/store/prolly/tree/node_cursor.go)
- [go/store/prolly/tree/node_cursor_test.go](go/store/prolly/tree/node_cursor_test.go)
- [go/store/prolly/tuple_map.go](go/store/prolly/tuple_map.go)
- [go/store/prolly/tuple_range.go](go/store/prolly/tuple_range.go)
- [go/store/types/value_store.go](go/store/types/value_store.go)

</details>



## Purpose and Scope

The Storage System implements Dolt's content-addressed storage layer, which persists and retrieves data as immutable chunks. This document covers the chunk storage architecture, the NomsBlockStore (NBS) implementation, table file formats, manifest management, and remote storage capabilities.

For information about the logical data model (RootValue, Table, Index structures), see [Data Model](#5.1). For details on storage format differences (Noms vs Prolly), see [Prolly Trees and Storage Formats](#5.3). For garbage collection operations, see [Garbage Collection](#5.4).

---

## Content-Addressed Storage Overview

Dolt's storage system is built on content-addressed storage principles, where every piece of data is identified by a cryptographic hash of its contents. This provides several key properties:

| Property | Description |
|----------|-------------|
| **Immutability** | Once written, chunks cannot be modified; updates create new chunks |
| **Deduplication** | Identical content produces identical hashes, storing data only once |
| **Integrity** | Hash verification ensures data has not been corrupted |
| **Efficient Sharing** | Multiple structures can reference the same chunks |

### Chunk Representation

A chunk is the fundamental unit of storage in Dolt. The `chunks.Chunk` type encapsulates both the hash and data:

```go
type Chunk struct {
    hash hash.Hash  // 20-byte SHA-512/256 hash
    data []byte     // Raw chunk data
}
```

**Chunk Lifecycle:**

```mermaid
graph LR
    RawData["Raw Data[]byte"] --> |"chunks.NewChunk()"| Chunk["chunks.Chunk"]
    Chunk --> |"Hash()"| H["hash.Hash"]
    Store["ChunkStore"]
    Chunk --> |"Store.Put()"| Store
    Store --> |"Store.Get()"| Retrieved["chunks.Chunk"]
    
    Chunk --> |"snappy.Encode()"| Compressed["CompressedChunk"]
    Compressed --> |"append CRC32"| Persisted["Table File"]
```

**CompressedChunk Structure:**

When chunks are persisted to table files, they are compressed using Snappy and include a CRC32 checksum.

Sources: [go/store/chunks/chunk_store.go:74-139](), [go/store/nbs/store.go:169-174]()

---

## NomsBlockStore Architecture

The `NomsBlockStore` is Dolt's primary `ChunkStore` implementation for local and cloud storage. It manages an in-memory write buffer (`memTable`), a collection of table files (`tableSet`), and a manifest that tracks the current state.

### Code-to-System Mapping

```mermaid
graph TB
    subgraph "NomsBlockStore (go/store/nbs/store.go)"
        memTable["memTable (go/store/nbs/mem_table.go)<br/>In-memory write buffer"]
        tables["tableSet (go/store/nbs/table_set.go)<br/>{novel, upstream}"]
        manifest["manifest (go/store/nbs/manifest.go)<br/>State coordination"]
        persister["tablePersister<br/>Write table files"]
        conjoiner["conjoinStrategy<br/>Table merging"]
        hasCache["hasCache (lru.TwoQueueCache)<br/>LRU presence cache"]
    end
    
    subgraph "Storage Layer"
        novel["Novel Tables<br/>Recently written"]
        upstream["Upstream Tables<br/>From manifest"]
    end
    
    subgraph "Manifest System"
        manifestFile["manifest file<br/>Current state"]
        lockFile["lock file<br/>CAS coordination"]
    end
    
    memTable --> |"flush when full"| novel
    tables --> novel
    tables --> upstream
    manifest --> manifestFile
    manifest --> lockFile
    persister --> novel
    conjoiner --> |"merge small tables"| upstream
```

**NomsBlockStore Structure:**

The `NomsBlockStore` struct contains the following key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `memtable` | `*memTable` | In-memory buffer for new chunks before flush [go/store/nbs/store.go:112]() |
| `tables` | `*tableSet` | Novel and upstream table files [go/store/nbs/store.go:98]() |
| `manifest` | `manifest` | Coordinates manifest updates with optimistic locking [go/store/nbs/store.go:99]() |
| `persister` | `tablePersister` | Interface for writing table files to storage [go/store/nbs/store.go:100]() |
| `conjoiner` | `conjoinStrategy` | Determines when to merge table files [go/store/nbs/store.go:102]() |
| `hasCache` | `*lru.TwoQueueCache` | LRU cache (100k entries) for chunk presence [go/store/nbs/store.go:116]() |
| `gcInProgress` | `bool` | Whether GC is currently running [go/store/nbs/store.go:134]() |
| `mu` | `sync.RWMutex` | Protects concurrent access to NBS state [go/store/nbs/store.go:131]() |

Sources: [go/store/nbs/store.go:97-154]()

---

## Write Path and MemTable

The `memTable` is an in-memory buffer that accumulates chunks before flushing to persistent storage. It uses a hash map for deduplication and tracks pending references for integrity checking.

```mermaid
graph TD
    Put["NomsBlockStore.Put()"] --> checkRefs["Check references<br/>via getAddrs"]
    checkRefs --> |"refs ok"| addToMem["Add to memTable.chunks"]
    addToMem --> checkSize{"memTable size<br/>> threshold?"}
    checkSize --> |yes| Flush["Flush to table file"]
    checkSize --> |no| Done["Done"]
    Flush --> newNovel["Create novel table"]
    newNovel --> clearMem["Clear memTable"]
```

When the `memTable` reaches its size threshold (default 128MB), it is flushed to a new table file. [go/store/nbs/store.go:71]()

Sources: [go/store/nbs/store.go:67-77](), [go/store/nbs/store_test.go:138-166]()

---

## Read Path and Lookup Hierarchy

Reads follow a hierarchical lookup pattern to minimize expensive storage I/O:

```mermaid
graph TD
    Get["NomsBlockStore.Get(hash)"] --> Cache["Check hasCache<br/>(LRU)"]
    Cache --> |miss| MemTable["Check memTable"]
    MemTable --> |not found| Novel["Check novel tables"]
    Novel --> |not found| Upstream["Check upstream tables"]
    Upstream --> |not found| NotFound["Return EmptyChunk"]
```

### Generational Storage

Dolt uses a `GenerationalNBS` to separate data into "old" and "new" generations, which is critical for efficient Garbage Collection and shallow clones.

| Generation | Code Entity | Role |
|------------|-------------|------|
| **Old Gen** | `oldGen *NomsBlockStore` | Stable, persisted data [go/store/nbs/generational_chunk_store.go:42]() |
| **New Gen** | `newGen *NomsBlockStore` | Active writes, recently added data [go/store/nbs/generational_chunk_store.go:43]() |
| **Ghost Gen** | `ghostGen *GhostBlockStore` | Metadata for missing chunks in shallow clones [go/store/nbs/generational_chunk_store.go:44]() |

Sources: [go/store/nbs/generational_chunk_store.go:41-73](), [go/store/nbs/store.go:217-234]()

---

## Remote Storage (DoltChunkStore)

The `DoltChunkStore` implements remote chunk access for push/pull operations with DoltHub or DoltLab. It uses a gRPC metadata API (`csClient`) and HTTP for bulk data transfer.

```mermaid
graph TB
    subgraph "DoltChunkStore (go/libraries/doltcore/remotestorage/chunk_store.go)"
        csClient["remotesapi.ChunkStoreServiceClient<br/>gRPC API"]
        httpFetcher["HTTPFetcher<br/>Bulk data transfer"]
        wb["WriteBuffer<br/>Local upload buffer"]
        cache["ChunkCache<br/>Local read cache"]
    end
    
    subgraph "Remote Infrastructure"
        gRPC["gRPC Metadata Service"]
        Blob["Object Storage (S3/GCS)"]
    end
    
    csClient --> |"GetRepoMetadata"| gRPC
    httpFetcher --> |"GET/PUT Chunks"| Blob
```

Sources: [go/libraries/doltcore/remotestorage/chunk_store.go:120-206]()

---

## Storage Sub-components

For detailed technical information, refer to the following child pages:

### [Data Model](#5.1)
Explains the `RootValue`, `Table`, and `Index` representations that sit on top of the storage layer. Durable indexes in Dolt are typically represented as Prolly Maps [go/store/prolly/tuple_map.go:32]().

### [Chunk Storage (NBS)](#5.2)
Details the `NomsBlockStore` architecture, table file formats, and the `ChunkJournal` [go/store/nbs/store.go:198]() used for fast local commits.

### [Prolly Trees and Storage Formats](#5.3)
Describes the `ProllyTree` data structure [go/store/prolly/tree/merge.go](), `NomsBinFormat` [go/store/types/value_store.go:78](), and how they enable structural sharing and efficient diffing [go/store/prolly/tuple_map.go:116]().

### [Garbage Collection](#5.4)
Details the `ChunkStoreGarbageCollector` interface [go/store/chunks/chunk_store.go:161]() and the process of identifying and removing unreferenced chunks from the store.

Sources: [go/store/nbs/store.go:160-162](), [go/store/types/value_store.go:75-87]()

---

