<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 11 Vector Indexing · fetched 2026-11-19 -->

# Vector Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/key.rs](rust/blockstore/src/key.rs)
- [rust/blockstore/src/memory/provider.rs](rust/blockstore/src/memory/provider.rs)
- [rust/blockstore/src/provider.rs](rust/blockstore/src/provider.rs)
- [rust/index/Cargo.toml](rust/index/Cargo.toml)
- [rust/index/benches/dataset_utilities.rs](rust/index/benches/dataset_utilities.rs)
- [rust/index/benches/full_text.rs](rust/index/benches/full_text.rs)
- [rust/index/src/fulltext/README.md](rust/index/src/fulltext/README.md)
- [rust/index/src/fulltext/bitmap_index.rs](rust/index/src/fulltext/bitmap_index.rs)
- [rust/index/src/fulltext/mod.rs](rust/index/src/fulltext/mod.rs)
- [rust/index/src/fulltext/tokenizer.rs](rust/index/src/fulltext/tokenizer.rs)
- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/lib.rs](rust/index/src/lib.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)

</details>



Vector indexing in ChromaDB is responsible for organizing high-dimensional embeddings to enable efficient K-Nearest Neighbor (KNN) searches. The system supports multiple indexing strategies tailored for different performance and scale requirements, primarily centered around **HNSW** for low-latency in-memory search and **SPANN** for large-scale distributed search.

The indexing layer is integrated with the `chroma-blockstore` for persistence and uses the `chroma-storage` abstraction to interact with backends like S3 or local disk.

### Indexing Architecture

Indexing is managed through providers that handle the lifecycle of index instances, including creation, caching, and persistence. The system bridges the gap between raw vector operations and distributed segment management.

#### Code Entity Map: Indexing to Storage
The following diagram illustrates how vector index implementations interact with the underlying storage and blockfile layers.

```mermaid
graph TD
    subgraph "Indexing Layer [rust/index/src/lib.rs]"
        HNSW["HnswIndex [rust/index/src/hnsw.rs]"]
        SPANN["SpannIndexWriter [rust/index/src/spann/types.rs]"]
        FTS["BitmapIndex [rust/index/src/fulltext/bitmap_index.rs]"]
    end

    subgraph "Provider Layer"
        HNSW_P["HnswIndexProvider [rust/index/src/hnsw_provider.rs]"]
        SPANN_P["SpannSegmentWriterShard [rust/segment/src/distributed_spann.rs]"]
    end

    subgraph "Storage & Persistence"
        BF_P["ArrowBlockfileProvider [rust/blockstore/src/provider.rs]"]
        AC_S3["AdmissionControlledS3Storage [rust/storage/src/admissioncontrolleds3.rs]"]
        LOCAL["LocalStorage [rust/storage/src/local.rs]"]
    end

    HNSW_P --> HNSW
    HNSW_P --> AC_S3
    SPANN_P --> SPANN
    SPANN_P --> BF_P
    BF_P --> AC_S3
    BF_P --> LOCAL
```
**Sources:** [rust/index/src/hnsw_provider.rs:52-56](), [rust/segment/src/distributed_spann.rs:102-112](), [rust/blockstore/src/provider.rs:30-33](), [rust/index/src/lib.rs:1-11]()

---

## HNSW Index
The Hierarchical Navigable Small World (HNSW) index is the default dense vector index in Chroma. It is implemented as a wrapper around `hnswlib` [rust/index/src/hnsw.rs:81-81]() and provides extremely low-latency searches by maintaining a multi-layered graph of vectors.

- **Persistence**: HNSW indexes are persisted as a set of four binary files: `header.bin`, `data_level0.bin`, `length.bin`, and `link_lists.bin` [rust/index/src/hnsw_provider.rs:29-34]().
- **Caching**: The `HnswIndexProvider` maintains an LRU cache of `HnswIndexRef` objects to avoid redundant loads from storage [rust/index/src/hnsw_provider.rs:145-158]().
- **Forking**: Supports efficient collection forking by copying the underlying index files to a new `IndexUuid` [rust/index/src/hnsw_provider.rs:168-176]().
- **Local Segment**: In single-node deployments, `LocalHnswSegmentReader` manages the HNSW index alongside a SQLite database for sequence ID tracking [rust/segment/src/local_hnsw.rs:29-31](), [rust/segment/src/local_hnsw.rs:163-169]().

For details, see [HNSW Index](#11.1).

**Sources:** [rust/index/src/hnsw.rs:80-84](), [rust/index/src/hnsw_provider.rs:52-56](), [rust/segment/src/local_hnsw.rs:104-117]()

---

## SPANN Index
SPANN (Space-Partitioned ANN) is designed for large-scale datasets that exceed the memory capacity of a single node. It combines a centroid-based HNSW index (the "Head" index) with inverted posting lists stored in blockfiles.

- **Distributed Nature**: SPANN segments are partitioned into shards. The `SpannSegmentWriterShard` manages the interaction between the HNSW head index and the `BlockfileProvider` for posting lists [rust/segment/src/distributed_spann.rs:102-112]().
- **Garbage Collection**: Includes a `GarbageCollectionContext` to manage the removal of stale vectors from both the HNSW heads and the posting lists [rust/index/src/spann/types.rs:49-52]().
- **Posting Lists**: Posting lists are managed as `SpannPostingList` types and stored using the Arrow-backed blockstore [rust/index/src/spann/types.rs:9-13](), [rust/index/src/spann/types.rs:19-19]().

For details, see [SPANN Index](#11.2).

**Sources:** [rust/index/src/spann/types.rs:54-70](), [rust/segment/src/distributed_spann.rs:33-37](), [rust/segment/src/distributed_spann.rs:148-158]()

---

## Full-Text and Sparse Indexes
Beyond dense vectors, Chroma provides specialized indexing for keyword search and sparse embeddings.

- **Full-Text Search (FTS)**: Uses a `BitmapIndex` and tokenizers to support boolean and proximity queries on text documents [rust/index/src/fulltext/bitmap_index.rs:1-10](). It utilizes `tantivy` for certain text processing capabilities [rust/index/Cargo.toml:25-25]().
- **Sparse Vector Index**: Implements algorithms to handle high-dimensional sparse vectors (e.g., SPLADE). These indexes are integrated into the query pipeline to support hybrid search scenarios [rust/index/src/lib.rs:10-10]().

For details, see [Full-Text and Sparse Indexes](#11.3).

**Sources:** [rust/index/src/fulltext/mod.rs:1-4](), [rust/index/Cargo.toml:25-28](), [rust/index/src/lib.rs:4-4]()

---

## Integration with Storage Layer
Vector indexes do not talk to S3 or disk directly. Instead, they use the `Storage` abstraction, which provides a unified interface for data movement.

#### Code Entity Map: Storage Interface
```mermaid
graph LR
    subgraph "Index Implementation"
        WRITER["HnswIndexFlusher [rust/index/src/hnsw_provider.rs]"]
        SPANN_FLUSH["SpannIndexFlusher [rust/index/src/spann/types.rs]"]
    end

    subgraph "Storage Abstraction [rust/storage/src/lib.rs]"
        S_ENUM["Storage Enum"]
        AC_S3_IMPL["AdmissionControlledS3"]
        LOCAL_IMPL["LocalStorage"]
    end

    WRITER --> S_ENUM
    SPANN_FLUSH --> S_ENUM
    S_ENUM --> AC_S3_IMPL
    S_ENUM --> LOCAL_IMPL
```

The `HnswIndexProvider` interacts with `Storage` to fetch and persist index files [rust/index/src/hnsw_provider.rs:54-54](). Similarly, the `BlockfileProvider` used by SPANN and Sparse indexes wraps the `Storage` layer to manage block-level I/O [rust/blockstore/src/provider.rs:72-77]().

**Sources:** [rust/index/src/hnsw_provider.rs:58-64](), [rust/index/src/spann/types.rs:12-12](), [rust/blockstore/src/provider.rs:165-170]()

---

