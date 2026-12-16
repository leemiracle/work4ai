<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · extra page HNSW Vector Index · fetched 2026-11-19 -->

# HNSW Vector Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/repos/db/aggregator/unfiltered_type_specific.go](adapters/repos/db/aggregator/unfiltered_type_specific.go)
- [adapters/repos/db/batch_addbatch_integration_test.go](adapters/repos/db/batch_addbatch_integration_test.go)
- [adapters/repos/db/queue/add_batch_integration_test.go](adapters/repos/db/queue/add_batch_integration_test.go)
- [adapters/repos/db/vector/cache/cache.go](adapters/repos/db/vector/cache/cache.go)
- [adapters/repos/db/vector/cache/sharded_lock_cache.go](adapters/repos/db/vector/cache/sharded_lock_cache.go)
- [adapters/repos/db/vector/cache/sharded_lock_cache_test.go](adapters/repos/db/vector/cache/sharded_lock_cache_test.go)
- [adapters/repos/db/vector/compressionhelpers/compression.go](adapters/repos/db/vector/compressionhelpers/compression.go)
- [adapters/repos/db/vector/compressionhelpers/compression_distance_bag.go](adapters/repos/db/vector/compressionhelpers/compression_distance_bag.go)
- [adapters/repos/db/vector/compressionhelpers/compression_distance_bag_test.go](adapters/repos/db/vector/compressionhelpers/compression_distance_bag_test.go)
- [adapters/repos/db/vector/compressionhelpers/compression_test.go](adapters/repos/db/vector/compressionhelpers/compression_test.go)
- [adapters/repos/db/vector/hnsw/add_batch_test.go](adapters/repos/db/vector/hnsw/add_batch_test.go)
- [adapters/repos/db/vector/hnsw/backup.go](adapters/repos/db/vector/hnsw/backup.go)
- [adapters/repos/db/vector/hnsw/backup_integration_test.go](adapters/repos/db/vector/hnsw/backup_integration_test.go)
- [adapters/repos/db/vector/hnsw/backup_test.go](adapters/repos/db/vector/hnsw/backup_test.go)
- [adapters/repos/db/vector/hnsw/commit_logger.go](adapters/repos/db/vector/hnsw/commit_logger.go)
- [adapters/repos/db/vector/hnsw/commit_logger_noop.go](adapters/repos/db/vector/hnsw/commit_logger_noop.go)
- [adapters/repos/db/vector/hnsw/commitlog/logger.go](adapters/repos/db/vector/hnsw/commitlog/logger.go)
- [adapters/repos/db/vector/hnsw/compress.go](adapters/repos/db/vector/hnsw/compress.go)
- [adapters/repos/db/vector/hnsw/compress_deletes_test.go](adapters/repos/db/vector/hnsw/compress_deletes_test.go)
- [adapters/repos/db/vector/hnsw/compress_recall_test.go](adapters/repos/db/vector/hnsw/compress_recall_test.go)
- [adapters/repos/db/vector/hnsw/compress_test.go](adapters/repos/db/vector/hnsw/compress_test.go)
- [adapters/repos/db/vector/hnsw/compression_tests/fixtures/restart-from-zero-segments/1234567](adapters/repos/db/vector/hnsw/compression_tests/fixtures/restart-from-zero-segments/1234567)
- [adapters/repos/db/vector/hnsw/config.go](adapters/repos/db/vector/hnsw/config.go)
- [adapters/repos/db/vector/hnsw/config_test.go](adapters/repos/db/vector/hnsw/config_test.go)
- [adapters/repos/db/vector/hnsw/config_update.go](adapters/repos/db/vector/hnsw/config_update.go)
- [adapters/repos/db/vector/hnsw/config_update_test.go](adapters/repos/db/vector/hnsw/config_update_test.go)
- [adapters/repos/db/vector/hnsw/debug.go](adapters/repos/db/vector/hnsw/debug.go)
- [adapters/repos/db/vector/hnsw/delete.go](adapters/repos/db/vector/hnsw/delete.go)
- [adapters/repos/db/vector/hnsw/delete_test.go](adapters/repos/db/vector/hnsw/delete_test.go)
- [adapters/repos/db/vector/hnsw/entrypoint_repair_test.go](adapters/repos/db/vector/hnsw/entrypoint_repair_test.go)
- [adapters/repos/db/vector/hnsw/flat_search.go](adapters/repos/db/vector/hnsw/flat_search.go)
- [adapters/repos/db/vector/hnsw/flat_search_test.go](adapters/repos/db/vector/hnsw/flat_search_test.go)
- [adapters/repos/db/vector/hnsw/graph_integrity_integration_test.go](adapters/repos/db/vector/hnsw/graph_integrity_integration_test.go)
- [adapters/repos/db/vector/hnsw/heuristic.go](adapters/repos/db/vector/hnsw/heuristic.go)
- [adapters/repos/db/vector/hnsw/index.go](adapters/repos/db/vector/hnsw/index.go)
- [adapters/repos/db/vector/hnsw/index_corrupt_commitlogs_integration_test.go](adapters/repos/db/vector/hnsw/index_corrupt_commitlogs_integration_test.go)
- [adapters/repos/db/vector/hnsw/index_test.go](adapters/repos/db/vector/hnsw/index_test.go)
- [adapters/repos/db/vector/hnsw/index_too_many_links_bug_integration_test.go](adapters/repos/db/vector/hnsw/index_too_many_links_bug_integration_test.go)
- [adapters/repos/db/vector/hnsw/insert.go](adapters/repos/db/vector/hnsw/insert.go)
- [adapters/repos/db/vector/hnsw/metrics_test.go](adapters/repos/db/vector/hnsw/metrics_test.go)
- [adapters/repos/db/vector/hnsw/neighbor_connections.go](adapters/repos/db/vector/hnsw/neighbor_connections.go)
- [adapters/repos/db/vector/hnsw/periodic_tombstone_removal_test.go](adapters/repos/db/vector/hnsw/periodic_tombstone_removal_test.go)
- [adapters/repos/db/vector/hnsw/persistence_integration_test.go](adapters/repos/db/vector/hnsw/persistence_integration_test.go)
- [adapters/repos/db/vector/hnsw/pools.go](adapters/repos/db/vector/hnsw/pools.go)
- [adapters/repos/db/vector/hnsw/recall_geo_spatial_test.go](adapters/repos/db/vector/hnsw/recall_geo_spatial_test.go)
- [adapters/repos/db/vector/hnsw/restore_integration_test.go](adapters/repos/db/vector/hnsw/restore_integration_test.go)
- [adapters/repos/db/vector/hnsw/restore_test.go](adapters/repos/db/vector/hnsw/restore_test.go)
- [adapters/repos/db/vector/hnsw/search.go](adapters/repos/db/vector/hnsw/search.go)
- [adapters/repos/db/vector/hnsw/search_test.go](adapters/repos/db/vector/hnsw/search_test.go)
- [adapters/repos/db/vector/hnsw/search_with_max_dist.go](adapters/repos/db/vector/hnsw/search_with_max_dist.go)
- [adapters/repos/db/vector/hnsw/startup.go](adapters/repos/db/vector/hnsw/startup.go)
- [adapters/repos/db/vector/hnsw/unreachability_integration_test.go](adapters/repos/db/vector/hnsw/unreachability_integration_test.go)
- [adapters/repos/db/vector/hnsw/vector_cache_prefiller.go](adapters/repos/db/vector/hnsw/vector_cache_prefiller.go)
- [adapters/repos/db/vector/hnsw/vector_cache_prefiller_test.go](adapters/repos/db/vector/hnsw/vector_cache_prefiller_test.go)
- [adapters/repos/db/vector/hnsw/vertex.go](adapters/repos/db/vector/hnsw/vertex.go)
- [adapters/repos/db/vector/hnsw/vertex_test.go](adapters/repos/db/vector/hnsw/vertex_test.go)
- [entities/interval/backoff.go](entities/interval/backoff.go)
- [entities/interval/backoff_test.go](entities/interval/backoff_test.go)
- [entities/vectorindex/hnsw/bq_config.go](entities/vectorindex/hnsw/bq_config.go)
- [entities/vectorindex/hnsw/config.go](entities/vectorindex/hnsw/config.go)
- [entities/vectorindex/hnsw/config_test.go](entities/vectorindex/hnsw/config_test.go)
- [entities/vectorindex/hnsw/pq_config.go](entities/vectorindex/hnsw/pq_config.go)
- [entities/vectorindex/hnsw/rq_config.go](entities/vectorindex/hnsw/rq_config.go)
- [entities/vectorindex/hnsw/rq_config_test.go](entities/vectorindex/hnsw/rq_config_test.go)
- [test/acceptance/schema/get_schema_without_client_test.go](test/acceptance/schema/get_schema_without_client_test.go)
- [usecases/objects/validation/phone_numbers_test.go](usecases/objects/validation/phone_numbers_test.go)

</details>





**Purpose and Scope**: This document covers the Hierarchical Navigable Small World (HNSW) vector index implementation in Weaviate. HNSW is a graph-based approximate nearest neighbor (ANN) algorithm that provides fast similarity search for high-dimensional vectors. This page details the internal architecture, data structures, insertion/search algorithms, durability mechanisms, and compression support.

For information about other vector index types (Flat, Dynamic), see [Vector Indexes](#6.4). For storage layer integration, see [Shard Architecture and Lifecycle](#6.2).

---

## Architecture Overview

The HNSW index is implemented as the `hnsw` struct in [adapters/repos/db/vector/hnsw/index.go:45-201](). It maintains a hierarchical graph structure where nodes (vectors) are connected at multiple levels, enabling efficient search through layer-by-layer traversal.

### System Components to Code Entities
The following diagram maps high-level HNSW components to their specific implementation structs and classes in the codebase.

```mermaid
graph TB
    subgraph "Core HNSW Structure [index.go]"
        HNSW["hnsw struct"]
        NODES["nodes []*vertex"]
        ENTRYPOINT["entryPointID uint64<br/>currentMaximumLayer int"]
        TOMBSTONES["tombstones map[uint64]struct{}"]
    end
    
    subgraph "Durability Layer [commit_logger.go]"
        COMMITLOG["hnswCommitLogger struct"]
        WAL["walWriter *compact.WALWriter"]
        COMPACTOR["compactor *compact.Compactor"]
    end
    
    subgraph "Storage & Caching [cache/]"
        CACHE["cache Cache[float32]"]
        COMPRESSOR["compressor VectorCompressor"]
        STORE["store *lsmkv.Store"]
    end
    
    subgraph "Distance Calculation [distancer/]"
        DISTANCER["distancerProvider distancer.Provider"]
        VECTORFORID["vectorForID common.VectorForID"]
    end
    
    subgraph "Locking & Concurrency"
        GLOBALLOCK["sync.RWMutex (global)"]
        SHARDEDLOCKS["shardedNodeLocks *common.ShardedRWLocks"]
        DELETELOCK["deleteLock *sync.Mutex"]
        DELVSIN["deleteVsInsertLock sync.RWMutex"]
    end
    
    HNSW --> NODES
    HNSW --> ENTRYPOINT
    HNSW --> TOMBSTONES
    HNSW --> COMMITLOG
    HNSW --> CACHE
    HNSW --> COMPRESSOR
    HNSW --> DISTANCER
    HNSW --> SHARDEDLOCKS
    HNSW --> DELETELOCK
    HNSW --> DELVSIN
    
    COMMITLOG --> WAL
    COMMITLOG --> COMPACTOR
    COMPRESSOR -.optional.-> STORE
    CACHE --> VECTORFORID
```

**Key Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `nodes` | `[]*vertex` | Array of graph vertices indexed by document ID [index.go:110]() |
| `entryPointID` | `uint64` | Entry node for search, always on the highest layer [index.go:91]() |
| `currentMaximumLayer` | `int` | Current maximum layer in the graph [index.go:86]() |
| `maximumConnections` | `int` | Max edges per node at layers 1+ [index.go:77]() |
| `maximumConnectionsLayerZero` | `int` | Max edges per node at layer 0 [index.go:81]() |
| `efConstruction` | `int` | Search width during insertion [index.go:94]() |
| `ef` | `int64` | Search width during queries [index.go:97]() |
| `commitLog` | `CommitLogger` | Write-ahead log for durability [index.go:128]() |
| `cache` / `compressor` | Interface | Vector storage (uncompressed or compressed) [index.go:123-184]() |
| `tombstones` | `map[uint64]struct{}` | Soft-deleted nodes awaiting cleanup [index.go:134]() |
| `shardedNodeLocks` | `*common.ShardedRWLocks` | Fine-grained locks for node access [index.go:214]() |

**Sources**: [adapters/repos/db/vector/hnsw/index.go:45-214]()

---

## Graph Structure and Vertex Representation

### Vertex and Connections

Each node in the HNSW graph is represented by a `vertex` struct. The vertex maintains its hierarchical connections using `packedconn.Connections`, a memory-efficient packed representation of adjacency lists.

```mermaid
graph LR
    subgraph "Vertex Structure [vertex.go]"
        VERTEX["vertex struct"]
        ID["id uint64"]
        LEVEL["level int"]
        CONNECTIONS["connections *packedconn.Connections"]
    end
    
    subgraph "Packed Connections [packedconn/]"
        LAYERS["Multiple Layers (0 to level)"]
        LAYER0["Layer 0: []uint64 neighbors"]
        LAYER1["Layer 1: []uint64 neighbors"]
        LAYERN["Layer N: []uint64 neighbors"]
    end
    
    VERTEX --> ID
    VERTEX --> LEVEL
    VERTEX --> CONNECTIONS
    
    CONNECTIONS --> LAYERS
    LAYERS --> LAYER0
    LAYERS --> LAYER1
    LAYERS --> LAYERN
```

**Level Assignment**: Each vertex is assigned a level probabilistically during insertion using an exponentially decaying distribution. Higher levels have exponentially fewer nodes, creating the hierarchical structure.

**Connections at Each Level**: 
- **Layer 0** (bottom): Contains all nodes; max connections = `maximumConnectionsLayerZero` [index.go:81]().
- **Layers 1+**: Progressively fewer nodes; max connections = `maximumConnections` [index.go:77]().

**Sources**: [adapters/repos/db/vector/hnsw/index.go:73-86](), [entities/vectorindex/hnsw/packedconn/]()

---

## Insertion Algorithm

The insertion process adds a new vector to the HNSW graph by finding appropriate neighbors at each layer and establishing bidirectional connections.

### Insertion Data Flow
This diagram traces a vector insertion from the batch entry point down to the connection finder.

```mermaid
sequenceDiagram
    participant Client
    participant HNSW as AddBatch() [insert.go]
    participant Index as growIndexToAccomodateNodeUnderCompressLock()
    participant Comp as checkAndCompress()
    participant Finder as findAndConnectNeighbors() [neighbor_connections.go]
    participant CommitLog as hnswCommitLogger [commit_logger.go]
    
    Client->>HNSW: AddBatch(ids, vectors)
    HNSW->>Index: growIndexToAccomodateNodeUnderCompressLock()
    HNSW->>Comp: checkAndCompress()
    
    loop For each ID in batch
        HNSW->>Finder: findAndConnectNeighbors()
        Note over Finder: Traverses layers top-down
        Finder->>CommitLog: AddLinkAtLevel()
        Finder->>CommitLog: ReplaceLinksAtLevel()
    end
```

### Key Functions

**`AddBatch()`** [adapters/repos/db/vector/hnsw/insert.go:188-257]()
- Entry point for batch insertion.
- Validates vector dimensions via `ValidateBeforeInsert` [insert.go:37-59]().
- Automatically checks if RQ compression should be initialized via `checkAndCompress()` [insert.go:108-161]().
- Calls `growIndexToAccomodateNodeUnderCompressLock()` to ensure capacity [insert.go:168-185]().

**`findAndConnectNeighbors()`** [adapters/repos/db/vector/hnsw/neighbor_connections.go:30-38]()
- Iterates through layers from top to target level.
- Uses `neighborFinderConnector` to manage state during connection phase [neighbor_connections.go:50-66]().
- For each layer:
  1. Searches for nearest neighbors using `searchLayerByVector()`.
  2. Establishes bidirectional links with neighbors.
  3. Logs changes to commit log.

**Sources**: [adapters/repos/db/vector/hnsw/insert.go:37-257](), [adapters/repos/db/vector/hnsw/neighbor_connections.go:30-85]()

---

## Search Algorithm

HNSW search performs approximate nearest neighbor (ANN) search by traversing the hierarchical graph from the top layer down to layer 0.

### Search Flow

```mermaid
graph TD
    START["SearchByVector(queryVec, k, allowList) [search.go]"]
    NORMALIZE["Normalize query vector"]
    CHECKFLAT{"allowList.Len() < flatSearchCutoff?"}
    FLATSEARCH["flatSearch() - Brute force"]
    KNNSEARCH["knnSearchByVector()"]
    
    ENTRYPOINT["Get entryPointID, currentMaximumLayer"]
    TOPDOWN["Loop: layer = maxLayer down to 1"]
    SEARCHLAYER["searchLayerByVector(layer, ef=1)"]
    UPDATEENTRY["Update entrypoint to closest result"]
    
    LAYER0["Search layer 0 with ef parameter"]
    STRATEGY{"Determine filter strategy"}
    SWEEPING["SWEEPING: Standard search"]
    ACORN["ACORN: Filter-aware expansion"]
    
    RESCORE{"shouldRescore()?"}
    RESCOREOP["rescore() with uncompressed vectors"]
    PRUNE["Prune results to k"]
    RETURN["Return ids, distances"]
    
    START --> NORMALIZE
    NORMALIZE --> CHECKFLAT
    CHECKFLAT -->|Yes| FLATSEARCH
    CHECKFLAT -->|No| KNNSEARCH
    FLATSEARCH --> RETURN
    
    KNNSEARCH --> ENTRYPOINT
    ENTRYPOINT --> TOPDOWN
    TOPDOWN --> SEARCHLAYER
    SEARCHLAYER --> UPDATEENTRY
    UPDATEENTRY --> LAYER0
    
    LAYER0 --> STRATEGY
    STRATEGY --> SWEEPING
    STRATEGY --> ACORN
    
    SWEEPING --> RESCORE
    ACORN --> RESCORE
    
    RESCORE -->|Yes| RESCOREOP
    RESCORE -->|No| PRUNE
    RESCOREOP --> PRUNE
    PRUNE --> RETURN
```

### Key Search Functions

**`SearchByVector()`** [adapters/repos/db/vector/hnsw/search.go:80-94]()
- Entry point for search queries.
- Normalizes query vector if needed.
- Decides between flat search (brute force) or HNSW search based on `flatSearchCutoff` [search.go:87-90]().

**`knnSearchByVector()`**
- **Phase 1**: Traverse layers from `currentMaximumLayer` down to layer 1.
- **Phase 2**: Search layer 0 with full `ef` parameter.
- **Phase 3**: Optional rescoring with uncompressed vectors if compressed [search.go:187-194]().

**`autoEfFromK()`** [adapters/repos/db/vector/hnsw/search.go:62-78]()
- Calculates search width `ef` dynamically based on `k` and `efFactor` if `ef` is set to -1.

### Filter Strategies

HNSW supports filtering strategies for queries with `allowLists`:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| **SWEEPING** | Apply filter at layer 0 during traversal | Default; good for small filters |
| **ACORN** | Expand graph exploration to find filtered nodes | Large filters (>acornFilterRatio threshold) [search.go:206-215]() |

**Sources**: [adapters/repos/db/vector/hnsw/search.go:38-215]()

---

## Deletion and Tombstone Cleanup

HNSW uses a two-phase deletion process: immediate soft deletion (tombstoning) followed by periodic background cleanup.

### Deletion Logic

**`Delete()`** [adapters/repos/db/vector/hnsw/delete.go:49-108]()
- Attaches a tombstone to an item so it can be periodically cleaned up.
- Uses `deleteVsInsertLock.Lock()` to ensure no concurrent inserts occur during marking [delete.go:53-55]().
- If the deleted node is the entrypoint, it triggers `deleteEntrypoint()` or `resetIfOnlyNode()` [delete.go:81-101]().

**`DeleteMulti()`** [adapters/repos/db/vector/hnsw/delete.go:107-138]()
- Specialized for multi-vector indexes, removing all vector IDs associated with a document ID.

**`resetUnlocked()`** [adapters/repos/db/vector/hnsw/delete.go:195-209]()
- Resets the graph to an empty state, clearing nodes, tombstones, and the commit log.

### Tombstone Handling

- Tombstones are soft deletions tracked in a `map[uint64]struct{}`.
- Periodic cleanup removes edges to tombstoned nodes and deletes the nodes.
- Cleanup avoids running concurrently with index reset via `resetLock` and monitors memory pressure.

**Sources**: [adapters/repos/db/vector/hnsw/delete.go:49-211]()

---

## Durability: Commit Logging

The `hnswCommitLogger` provides persistence by logging graph changes to disk before they are applied in-memory.

### Initialization and File Management

**`NewCommitLogger()`** [adapters/repos/db/vector/hnsw/commit_logger.go:63-116]()
- On startup, creates a fresh raw commit log file in a dedicated directory.
- Prunes empty raw files from previous runs to avoid accumulating garbage files.
- Wraps file writer into a WALWriter for efficient write-ahead logging.

### Maintenance

- Registers maintenance cycles (`switch_logs` and `maintain_logs`) with `cyclemanager`.
- Uses `compact.Compactor` to merge and optimize on-disk log files.
- Ensures that no writes corrupt compacted or snapshot files by always appending to fresh raw logs.

**Sources**: [adapters/repos/db/vector/hnsw/commit_logger.go:63-127]()

---

## Vector Compression

HNSW supports multiple compression techniques to reduce memory footprint, managed by the `VectorCompressor` interface [compressionhelpers/compression.go:74-102]().

### Supported Compression Types

- **Product Quantization (PQ)** [compress.go:92-113]()
- **Scalar Quantization (SQ)** [compress.go:114-129]()
- **Binary Quantization (BQ)** [compress.go:130-143]()
- **Rotational Quantization (RQ)** [compress.go:144-161]()

### Compression Workflow

1. **Sampling**: Uses Sparse Fisher-Yates iterator to select representative vectors from the cache for training [compress.go:48-75]().
2. **Training**: Trains compressors on sampled data. For RQ centering, verifies single-vector compatibility [compress.go:79-94]().
3. **Preloading**: Encodes existing vectors and preloads compressed representations into the compressor cache [compressionhelpers/compression.go:180-191]().
4. **Persistence**: Compression metadata and encoders are persisted in the commit log [compress.go:170]().

### Upgrade and Config Update

- Compression can be upgraded asynchronously via `Upgrade()` [config_update.go:168-191]().
- Immutable parameters like `pqSegments`, `rqBits`, and `rqCentering` are guarded during config updates [config_update.go:25-86]().

**Sources**: [adapters/repos/db/vector/hnsw/compress.go:25-174](), [adapters/repos/db/vector/compressionhelpers/compression.go:70-200](), [adapters/repos/db/vector/hnsw/config_update.go:25-106]()

---

## Initialization and Recovery

**`init()`** [adapters/repos/db/vector/hnsw/startup.go:32-57]()
- Initializes internal pools for visited lists and search results.
- Calls `restoreFromDisk()` to recover state from commit logs and snapshots.

**`restoreFromDisk()`** [adapters/repos/db/vector/hnsw/startup.go:63-111]()
- Loads HNSW state from commit log files using the compact loader.
- Handles corrupted/truncated WAL files by logging but proceeds.
- Applies deserialized nodes, levels, entrypoints, tombstones, and compression state [startup.go:114-258]().

```mermaid
graph LR
    subgraph "Initialization and Recovery [startup.go]"
        HNSW["hnsw struct - init()"]
        RESTORE["restoreFromDisk()"]
        LOADER["compact.Loader"]
        STATE["DeserializationResult (nodes, entrypoint, tombstones, compression)"]
    end

    HNSW --> RESTORE
    RESTORE --> LOADER
    LOADER --> STATE
    STATE --> HNSW
```

**Sources**: [adapters/repos/db/vector/hnsw/startup.go:32-258]()

---

# Summary

The HNSW index in Weaviate is a sophisticated, highly concurrent, and durable implementation of the hierarchical navigable small world graph for approximate nearest neighbors. It integrates tightly with Weaviate’s storage and caching systems, features advanced filtering strategies, and supports vector compression to optimize footprint. With commit logging and recovery mechanisms, the index ensures durability and crash resilience. The architecture balances insertion speed, search efficiency, and incremental maintenance via tombstone cleanup and compression upgrades.

This document covered primary data structures (`hnsw`, `vertex`), insertion and search flows, deletion with tombstone management, durability via commit logs, compression strategies, and index initialization from persisted state.

**Sources**:
- [adapters/repos/db/vector/hnsw/index.go:1-201]()
- [adapters/repos/db/vector/hnsw/vertex.go:1-80 (implied)]()
- [adapters/repos/db/vector/hnsw/insert.go:1-236]()
- [adapters/repos/db/vector/hnsw/neighbor_connections.go:1-87]()
- [adapters/repos/db/vector/hnsw/search.go:1-215]()
- [adapters/repos/db/vector/hnsw/delete.go:1-211]()
- [adapters/repos/db/vector/hnsw/commit_logger.go:1-127]()
- [adapters/repos/db/vector/hnsw/compress.go:1-174]()
- [adapters/repos/db/vector/compressionhelpers/compression.go:1-200]()
- [adapters/repos/db/vector/hnsw/config_update.go:1-106]()
- [adapters/repos/db/vector/hnsw/startup.go:1-258]()

---

