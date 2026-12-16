<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 6 Storage Layer · fetched 2026-11-19 -->

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/rest/configure_api.go](adapters/handlers/rest/configure_api.go)
- [adapters/repos/db/index.go](adapters/repos/db/index.go)
- [adapters/repos/db/init.go](adapters/repos/db/init.go)
- [adapters/repos/db/lsmkv/bucket.go](adapters/repos/db/lsmkv/bucket.go)
- [adapters/repos/db/lsmkv/bucket_options.go](adapters/repos/db/lsmkv/bucket_options.go)
- [adapters/repos/db/lsmkv/cursor_segment_collection.go](adapters/repos/db/lsmkv/cursor_segment_collection.go)
- [adapters/repos/db/lsmkv/cursor_segment_collection_reusable.go](adapters/repos/db/lsmkv/cursor_segment_collection_reusable.go)
- [adapters/repos/db/lsmkv/cursor_segment_inverted_reusable.go](adapters/repos/db/lsmkv/cursor_segment_inverted_reusable.go)
- [adapters/repos/db/lsmkv/cursor_segment_map.go](adapters/repos/db/lsmkv/cursor_segment_map.go)
- [adapters/repos/db/lsmkv/cursor_segment_replace.go](adapters/repos/db/lsmkv/cursor_segment_replace.go)
- [adapters/repos/db/lsmkv/lazy_segment.go](adapters/repos/db/lsmkv/lazy_segment.go)
- [adapters/repos/db/lsmkv/segment.go](adapters/repos/db/lsmkv/segment.go)
- [adapters/repos/db/lsmkv/segment_collection_strategy.go](adapters/repos/db/lsmkv/segment_collection_strategy.go)
- [adapters/repos/db/lsmkv/segment_fakes_test.go](adapters/repos/db/lsmkv/segment_fakes_test.go)
- [adapters/repos/db/lsmkv/segment_group.go](adapters/repos/db/lsmkv/segment_group.go)
- [adapters/repos/db/lsmkv/segment_group_cleanup.go](adapters/repos/db/lsmkv/segment_group_cleanup.go)
- [adapters/repos/db/lsmkv/segment_group_compaction.go](adapters/repos/db/lsmkv/segment_group_compaction.go)
- [adapters/repos/db/lsmkv/segment_replace_strategy.go](adapters/repos/db/lsmkv/segment_replace_strategy.go)
- [adapters/repos/db/lsmkv/segment_roaring_set_strategy.go](adapters/repos/db/lsmkv/segment_roaring_set_strategy.go)
- [adapters/repos/db/lsmkv/segment_serialization.go](adapters/repos/db/lsmkv/segment_serialization.go)
- [adapters/repos/db/migrator.go](adapters/repos/db/migrator.go)
- [adapters/repos/db/mock_shard_like.go](adapters/repos/db/mock_shard_like.go)
- [adapters/repos/db/replication.go](adapters/repos/db/replication.go)
- [adapters/repos/db/repo.go](adapters/repos/db/repo.go)
- [adapters/repos/db/shard.go](adapters/repos/db/shard.go)
- [adapters/repos/db/shard_accessors.go](adapters/repos/db/shard_accessors.go)
- [adapters/repos/db/shard_accessors_test.go](adapters/repos/db/shard_accessors_test.go)
- [adapters/repos/db/shard_lazyloader.go](adapters/repos/db/shard_lazyloader.go)
- [tools/dev/config.runtime-overrides.yaml](tools/dev/config.runtime-overrides.yaml)
- [usecases/config/config_handler.go](usecases/config/config_handler.go)
- [usecases/config/environment.go](usecases/config/environment.go)
- [usecases/config/environment_test.go](usecases/config/environment_test.go)
- [usecases/config/runtime/manager.go](usecases/config/runtime/manager.go)
- [usecases/config/runtime/manager_test.go](usecases/config/runtime/manager_test.go)
- [usecases/config/runtime/values.go](usecases/config/runtime/values.go)
- [usecases/config/runtime/values_test.go](usecases/config/runtime/values_test.go)
- [usecases/config/runtimeconfig.go](usecases/config/runtimeconfig.go)
- [usecases/config/runtimeconfig_test.go](usecases/config/runtimeconfig_test.go)
- [usecases/config/usage_limits_test.go](usecases/config/usage_limits_test.go)

</details>



## Purpose and Scope

The Storage Layer in Weaviate handles the entire persistent data management, including storage of objects, vector embeddings for similarity search, and inverted indexes used for filtering and keyword search. This page provides a high-level overview of the main storage subsystems and their interrelations. Detailed technical specifics for each component can be found in the linked child pages.

This layer forms the foundation under the API layer for query and write operations and organizes data efficiently for multi-tenant, distributed deployment environments.

For data organization concepts like Classes, Indexes, and Shards, see [Data Organization: Classes, Indexes, and Shards](#2.2). For API interfaces, see [API Layer](#3). Schema management details are in [Schema Management](#5).

---

## Architecture Overview

The storage layer is hierarchically structured into three key abstraction levels:

- **DB Repository:** The root entity that manages all per-class indexes, job scheduling, and orchestrates cluster-wide consistency.
- **Index:** A per-Class container responsible for managing shards, concurrency, and exposing read/write APIs at Class level.
- **Shard:** The atomic storage unit containing an LSM Key-Value store, vector indexes, and inverted indexes for fast lookup.

This layout enables scalable and efficient multi-tenant handling with fine-grained concurrency control at shard level.

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Repository["Database Repository"]
        ClassIndex["Class-level Index"]
        DataShard["Data Shard"]
        KVStore["LSM Key-Value Store"]
        VectorIdx["Vector Similarity Index"]
        InvertedIdx["Inverted Index"]
    end

    subgraph "Code Entity Space (package adapters/repos/db/...)"
        DBStruct["DB struct<br/>(repo.go)"]
        IndexStruct["Index struct<br/>(index.go)"]
        ShardStruct["Shard struct<br/>(shard.go)"]
        StoreStruct["lsmkv.Store (Bucket)<br/>(lsmkv/bucket.go)"]
        VectorInterface["VectorIndex interface<br/>(entities/vectorindex/common/interface.go)"]
        InvertedIdxStruct["Inverted Index Implementation<br/>(inverted)"]
    end

    Repository --- DBStruct
    ClassIndex --- IndexStruct
    DataShard --- ShardStruct
    KVStore --- StoreStruct
    VectorIdx --- VectorInterface
    InvertedIdx --- InvertedIdxStruct
```

Sources: [adapters/repos/db/repo.go:60-169](), [adapters/repos/db/index.go:87-180](), [adapters/repos/db/shard.go:87-130](), [adapters/repos/db/lsmkv/bucket.go:85-188]()

---

## DB Repository and Index Management

At the apex of the storage stack is the `DB` struct defined in `adapters/repos/db/repo.go`. It maintains a thread-safe map of all per-class indexes (`map[string]*Index`) and is responsible for lifecycle management such as initialization, shutdown, and schema version coordination.

The `DB` also manages global resources including job queues (`queue.Scheduler`), concurrency control (`LoadLimiter`), metrics collection, and async replication scheduling. This central repo acts as the gateway for all data access and mutation requests within the node.

For more on repository responsibilities including job queueing and batch operation coordination, see [DB Repository and Index Management](#6.1).

Sources: [adapters/repos/db/repo.go:60-169](), [adapters/repos/db/queue/queue.go:1-100]() (not shown)

---

## Shard Architecture and Lifecycle

A **Shard** is the foundational storage block that physically holds objects and their indexes. Each `Shard` manages:

- An LSM Key-Value Store (`lsmkv.Store`) for persisted object data.
- Multiple vector indexes for each vector property.
- Inverted and property-specific indexes for efficient filtering and keyword search.

Shards expose a rich API for reading, writing, batch operations, and lifecycle events such as marking read-only, backup, or deletion.

Weaviate supports **lazy loading** of shards to reduce resource usage in large multi-tenant scenarios. The `LazyLoadShard` defers full shard loading until needed, optimizing memory and I/O [adapters/repos/db/shard_lazyloader.go]. Shards maintain internal mutex pools (`IdLockPoolSize = 1024`) to allow concurrent writes by document ID while avoiding race conditions.

For detailed shard structure, initialization, lazy loading, shutdown, backup, and drop operations, see [Shard Architecture and Lifecycle](#6.2).

Sources: [adapters/repos/db/shard.go:87-130](), [adapters/repos/db/shard_lazyloader.go:58-139]()

---

## LSM-KV Storage Engine

The core low-level storage engine is a custom **Log-Structured Merge Tree (LSM)** designed for high write throughput and efficient compactions.

### Buckets: Primary Storage Units

Data is organized into **Buckets** represented by the `lsmkv.Bucket` struct. Each bucket handles writes via two in-memory memtables (active and flushing) and persists data to on-disk immutable segments managed by a `SegmentGroup`.

Multiple bucket strategies exist:

- **Replace:** Regular key-value replacement used primarily for object storage.
- **Map:** Stores map collections serialized within a single key to allow efficient overlaying for inverted indexes.
- **RoaringSet:** Uses Roaring Bitmap sets for efficiently storing sets of document IDs and ranges.

### Write and Compaction Cycle

Writes go to the active memtable, which once full, flushes to disk as new segments. Background compactions merge smaller segments in order to reduce read amplification and clean up tombstones.

```mermaid
graph LR
    subgraph "Bucket (lsmkv/bucket.go)"
        ActiveMT["active_memtable"]
        FlushingMT["flushing_memtable"]
        DiskSegs["SegmentGroup (segments on disk)"]
        Compact["Compactor"]
    end

    WriteOp --> ActiveMT
    ActiveMT -- "Threshold reached" --> FlushingMT
    FlushingMT -- "Flush to disk" --> DiskSegs
    DiskSegs -- "Compaction merge" --> Compact
    Compact --> DiskSegs
```

This architecture balances in-memory speed for writes with optimized on-disk storage for reads. It also supports snapshotting, lazy segment loading, and runtime configuration of flush thresholds.

For a deep technical dive into the LSM-KV engine’s buckets, segments, memtables, compaction strategies, and optimization, see [LSM-KV Storage Engine](#6.3).

Sources: [adapters/repos/db/lsmkv/bucket.go:85-188](), [adapters/repos/db/lsmkv/segment_group.go:49-184](), [adapters/repos/db/lsmkv/segment_group_compaction.go:39-152]()

---

## Vector Indexes

Weaviate supports a pluggable vector indexing system, essential for AI-native similarity search on embeddings. The main vector index types are:

- **HNSW (Hierarchical Navigable Small World):** Default and most performant index for scalable Approximate Nearest Neighbor (ANN) search.
- **Flat Index:** Brute-force index useful for smaller datasets or scenarios requiring exact search.
- **Dynamic Index:** Adaptive index that auto-transitions from Flat to HNSW when data grows past thresholds.
- **HFresh:** Specialized vector index designed for high-throughput insertion and update workloads.

The `Migrator` coordinates creation, configuration, and migrations of vector indexes across classes and shards, ensuring vector index consistency after schema changes [adapters/repos/db/migrator.go].

```mermaid
graph TD
    Migrator["Migrator (migrator.go)"]
    HNSW["HNSW Vector Index (vector/hnsw)"]
    Flat["Flat Vector Index (vector/flat)"]
    Dynamic["Dynamic Vector Index (vector/dynamic)"]
    HFresh["HFresh Vector Index (vector/hfresh)"]

    Migrator --> HNSW
    Migrator --> Flat
    Migrator --> Dynamic
    Migrator --> HFresh
```

Each vector index implements the `VectorIndex` interface defined in `entities/vectorindex/common` ensuring standard indexing and search capabilities.

For full coverage of vector indexes including their interfaces and specialized child pages, see [Vector Indexes](#6.4).

Sources: [adapters/repos/db/migrator.go:26-90, 150-180]()

---

## Inverted Index and BM25 Search

Keyword search and filtering in Weaviate rely on an **inverted index** stored within the LSM-KV engine using map and roaring set strategies.

The BM25 ranking algorithm is implemented for relevance scoring of keyword queries, while Weaviate introduces the **BlockMaxWAND** optimization to accelerate query execution by pruning non-competitive posting blocks.

BlockMaxWAND is enabled by default through the `USE_INVERTED_SEARCHABLE` environment variable [usecases/config/config_handler.go:61](). This enhances performance for large and complex keyword queries by minimizing unnecessary document score computations.

For comprehensive explanations of the inverted index data structures, BM25 algorithm, scoring, and optimizations, see [Inverted Index and BM25 Search](#6.5).

Sources: [usecases/config/config_handler.go:61]()

---

## Filtering, Roaring Sets, and Property-Specific Indexes

Besides the primary inverted indexes, Weaviate implements filtering using roaring bitmap sets, range indexes, and property-specific caches (e.g., geo, references) to support nested and complex filter criteria efficiently.

A dedicated filter searcher subsystem orchestrates these index lookups, allowing efficient intersection and union operations on property-value pairs.

For all details on filters, roaring sets, and property-specific index structures, see [Filtering, Roaring Sets, and Property-Specific Indexes](#6.6).

---

## Reindexing and Index Migrations

Weaviate supports runtime reindexing and index migrations for evolving schemas without downtime. This subsystem manages tasks such as inverted index refreshes, migrating old inverted index formats to BlockMaxWAND, overlays for tokenization, and orchestrating the drop/rebuild of vector indexes.

Cancellation, cleanup, and state tracking are integral to this system to maintain cluster stability during reindex operations.

For full details, see [Reindexing and Index Migrations](#6.7).

---

## Summary of Subsystem Relationships

To summarize how the subsystems collaborate:

```mermaid
graph TD
    DB["DB Repository (repo.go)"]
    Index["Index (index.go)"]
    Shard["Shard (shard.go)"]
    LSMKV["LSM-KV Store (lsmkv/bucket.go)"]
    VecIdx["Vector Indexes (migrator.go & vector/*)"]
    InvIdx["Inverted Indexes (inverted package)"]

    DB --> Index
    Index --> Shard
    Shard --> LSMKV
    Shard --> VecIdx
    Shard --> InvIdx
```

This represents the flow from high-level database repo through class indexes to shards, each shard hosting storage engines for vector search, keyword lookup, and object data.

---

# Links to Child Pages

- [DB Repository and Index Management](#6.1) — Managing multiple Class indexes, job queues, and batch ops
- [Shard Architecture and Lifecycle](#6.2) — Shard structure, lazy loading, shutdown, backup, etc.
- [LSM-KV Storage Engine](#6.3) — Buckets, segments, memtables, compaction, and storage strategies
- [Vector Indexes](#6.4) — VectorIndex interface and implementation overview
- [Inverted Index and BM25 Search](#6.5) — Inverted index structure, BM25 scoring, BlockMaxWAND optimization
- [Filtering, Roaring Sets, and Property-Specific Indexes](#6.6) — Filter searchers, roaring sets, geo/ref caches
- [Reindexing and Index Migrations](#6.7) — Runtime reindex tasks, migrations, overlays, and cleanup

---

# Sources

- [adapters/repos/db/repo.go:60-169]()
- [adapters/repos/db/index.go:87-180]()
- [adapters/repos/db/shard.go:87-130]()
- [adapters/repos/db/shard_lazyloader.go:58-139]()
- [adapters/repos/db/lsmkv/bucket.go:85-188]()
- [adapters/repos/db/lsmkv/segment_group.go:49-184]()
- [adapters/repos/db/lsmkv/segment_group_compaction.go:39-152]()
- [adapters/repos/db/migrator.go:26-90,150-180]()
- [usecases/config/config_handler.go:61]()

---

