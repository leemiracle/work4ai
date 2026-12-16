<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · extra page Dynamic Vector Index · fetched 2026-11-19 -->

# Dynamic Vector Index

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



## Purpose and Scope

The Dynamic Vector Index in Weaviate is an adaptive vector indexing mechanism that automatically transitions from a **Flat** index to an **HNSW** index when the number of indexed objects reaches a defined threshold. This design provides fast initial ingestion through the Flat index and high-performance approximate nearest neighbor search by upgrading to HNSW at scale.

It acts as a transparent wrapper implementing the `VectorIndex` interface, delegating all vector operations to the underlying concrete index (Flat or HNSW). The purpose is to optimize resource utilization and query speed dynamically as data volume grows.

For detailed information on the underlying indexes, see:
- Flat Vector Index: [6.4.2]()
- HNSW Vector Index: [6.4.1]()

---

## Architecture Overview

The dynamic index is embodied by the `dynamic` struct, which encapsulates an instance of either a `flat` index or an `hnsw` index. It also holds an atomic `status` indicating whether the index is upgrading or upgraded, and persists this state in a BoltDB-backed `StateOps` namespace called `"dynamic"`.

This adaptive strategy allows Weaviate to start with an efficient Flat index for small datasets, and then asynchronously upgrade to HNSW for better search performance once a configured threshold is met.

### Code Entity Map: Dynamic Index Components

```mermaid
graph TB
    subgraph "DynamicVectorIndex [adapters/repos/db/vector/dynamic/index.go]"
        D["dynamic struct"]
        V["VectorIndex interface"]
        S["status (atomic pointer string)"]
    end

    subgraph "IndexerImplementations"
        F["flat struct [adapters/repos/db/vector/flat/index.go]"]
        H["hnsw struct index [adapters/repos/db/vector/hnsw/index.go]"]
    end

    subgraph "StatePersistence"
        B["bbolt.DB (StateOps interface)"]
        DYN_BUCKET["dynamicBucket []byte"]
    end

    D -->|implements| V
    D -->|has-a| S
    D -->|wraps pre-upgrade| F
    D -->|wraps post-upgrade| H
    D -->|persists upgrade state| B
    B --> DYN_BUCKET
```

Sources: [adapters/repos/db/vector/dynamic/index.go:58-185](), [adapters/repos/db/vector/dynamic/index.go:100-143]()

---

## Lifecycle and Initialization

### Initialization Logic

Upon creation, the dynamic index checks a stored state key `"upgraded"` within the `"dynamic"` namespace in BoltDB to determine whether it should start as a Flat index or load an existing HNSW index.

If no upgrade is detected, it initializes a Flat index. If the upgrade flag is present, it initializes HNSW directly.

```mermaid
sequenceDiagram
    participant Shard
    participant Dynamic as dynamic.New()
    participant StateDB as bbolt.DB
    participant Flat as flat.New()
    participant HNSW as hnsw.New()

    Shard->>Dynamic: Request new Dynamic Index
    Dynamic->>StateDB: Get("upgraded" key in "dynamic" bucket)
    alt Value == "upgraded"
        Dynamic->>HNSW: Initialize HNSW index
        Dynamic-->>Shard: Return dynamic wrapping HNSW
    else
        Dynamic->>Flat: Initialize Flat index
        Dynamic-->>Shard: Return dynamic wrapping Flat
    end
```

The `upgraded` flag can be scoped to a target vector name for named vectors to isolate upgrade states per vector.

Sources: [adapters/repos/db/vector/dynamic/index.go:180-245](), [adapters/repos/db/vector/dynamic/index.go:225-245]()

### Validation: Async Indexing Required

The `Config` validation explicitly requires that asynchronous indexing is enabled (`AsyncIndexingEnabled == true`). If false, construction fails because the upgrade process relies on asynchronously building the HNSW structure.

Sources: [adapters/repos/db/vector/dynamic/index.go:210-215](), [adapters/repos/db/vector/dynamic/config.go:31-82]()

---

## Upgrade Process

The core feature of the Dynamic Vector Index is its ability to asynchronously upgrade from Flat to HNSW when the object count crosses a configured `threshold`.

### Upgrade Trigger

`ShouldUpgrade()` checks whether the current number of indexed objects (via `AlreadyIndexed()`) exceeds the threshold configured in `UserConfig`. If so and the index isn't already upgraded, the upgrade can be started.

```go
func (i *dynamic) ShouldUpgrade() (bool, int) {
	i.RLock()
	defer i.RUnlock()

	should := i.status.IsUpgraded() == false && i.index.AlreadyIndexed() >= i.uc.Threshold
	return should, int(i.index.AlreadyIndexed())
}
```

Sources: [adapters/repos/db/vector/dynamic/index.go:490-497]()

### Upgrade Execution (`doUpgrade` method)

The upgrade sequence involves:

1. Acquire a **read lock** to allow concurrent operations on the existing index.
2. Initialize a new HNSW index instance.
3. Iterate over all existing vectors in the Flat index’s LSM-KV store using a cursor.
4. Add vectors to the new HNSW index in batches (`batchSize=500`), periodically logging and honoring context cancellation.
5. After successful migration, release the read lock and acquire a **write lock** for an atomic swap.
6. Replace the `index` pointer with the new HNSW index.
7. Persist the upgrade state `"upgraded"` to BoltDB.
8. Drop the Flat index and its LSM-KV buckets to reclaim resources.
9. Release the write lock and notify completion callbacks.

```mermaid
graph TD
    Start["doUpgrade()"]
    RLock["Acquire RLock()"]
    InitHNSW["Initialize hnsw.New()"]
    Cursor["Open LSM-KV cursor for bucket"]
    BatchAdd["Batch add vectors to HNSW (batch=500)"]
    CheckCancel["Check context cancellation"]
    ReleaseR["Release RLock()"]
    WLock["Acquire Lock()"]
    SwapIndex["Swap dynamic.index to HNSW"]
    PersistUpgraded["Persist 'upgraded' state to BoltDB"]
    DropFlatIndex["Drop Flat index LSM buckets"]
    ReleaseW["Release Lock()"]
    NotifyCallback["Invoke upgrade completion callback"]

    Start --> RLock
    RLock --> InitHNSW
    InitHNSW --> Cursor
    Cursor --> BatchAdd
    BatchAdd --> CheckCancel
    CheckCancel -->|not canceled| BatchAdd
    CheckCancel -->|canceled| ReleaseR
    BatchAdd --> ReleaseR
    ReleaseR --> WLock
    WLock --> SwapIndex
    SwapIndex --> PersistUpgraded
    PersistUpgraded --> DropFlatIndex
    DropFlatIndex --> ReleaseW
    ReleaseW --> NotifyCallback
```

Key details:

- The read lock during migration avoids blocking concurrent `Add` and `Search` calls on the old Flat index.
- Migration batches maintain memory and processing stability.
- State persistence guarantees upgrade durability across restarts.
- Resource cleanup removes legacy Flat data after upgrade.

Sources: [adapters/repos/db/vector/dynamic/index.go:529-641](), [adapters/repos/db/vector/dynamic/index.go:646-698]()

---

## Operation Delegation

The `dynamic` struct exposes all vector operations (`Add`, `Delete`, `SearchByVector`, etc.) by acquiring a read lock, forwarding calls to the current underlying index (`flat` or `hnsw`), and releasing the lock.

This locking strategy ensures operations are correctly synchronized with the upgrade process, which requires a write lock during the final swap phase.

Example delegation for Search:

```go
func (i *dynamic) SearchByVector(ctx context.Context, vector []float32, k int, allow helpers.AllowList) ([]uint64, []float32, error) {
	i.RLock()
	defer i.RUnlock()
	return i.index.SearchByVector(ctx, vector, k, allow)
}
```

Similarly, additions and deletes are forwarded with the same lock protection.

Sources: [adapters/repos/db/vector/dynamic/index.go:349-377]()

---

## Configuration and Validation

The Dynamic index configuration includes:

- `Threshold` (uint64): The minimum object count triggering upgrade.
- Embedded Flat index user config (`FlatUC`).
- Embedded HNSW user config (`HnswUC`).

Validation ensures:

- Required fields like `DistanceProvider` and `StateOps` exist.
- `AsyncIndexingEnabled` is true.
- Immutable fields (e.g., distance metric) are not changed during evolution.

#### Config Struct Fields

| Field                | Description                                               |
|----------------------|-----------------------------------------------------------|
| ID                   | Physical identifier for index files and buckets           |
| RootPath             | Filesystem root path for shard/index storage              |
| ShardName            | Name of shard the index belongs to                         |
| ClassName            | Class name owning the index                                |
| Threshold            | Upgrade trigger threshold (object count)                   |
| DistanceProvider     | Distance metric provider (e.g., cosine, L2)                 |
| VectorForIDThunk     | Function to retrieve vectors by ID for migration           |
| MakeCommitLoggerThunk| Factory for HNSW commit logger                             |
| State                | Metadata state persistence interface                        |
| AsyncIndexingEnabled | Enables async index building required for upgrade         |

Sources: [adapters/repos/db/vector/dynamic/index.go:164-185](), [adapters/repos/db/vector/dynamic/config.go:31-82]()

---

## Summary: State Comparison Table

| Feature                 | Flat Phase (Before Upgrade)                         | HNSW Phase (After Upgrade)                       |
| ----------------------- | -------------------------------------------------- | ------------------------------------------------|
| Storage                 | LSM-KV store with embedded vector buckets          | In-memory graph + commit log + snapshots         |
| Search                  | Brute-force exact vector search                     | Approximate nearest neighbor graph traversal     |
| Upgrade Trigger         | Object count < configured threshold                  | Object count ≥ configured threshold               |
| Index Type              | `common.IndexTypeFlat`                              | `common.IndexTypeHNSW`                            |
| Persistence files       | LSM segments + metadata                             | `.hnsw.symbols` files + commit logs               |
| Index memory footprint  | Low on startup, grows with data                      | Higher memory allocation for graph representation|

Sources: [adapters/repos/db/vector/dynamic/index.go:732-744](), [adapters/repos/db/vector/flat/index.go:87-132]()

---

## Diagrams Bridging Natural and Code Concepts

### Natural Language to Code: Upgrade State Persistence

```mermaid
graph LR
    NaturalLang["Upgrade State: 'flat' or 'upgraded'"]
    PersistLayer["Shard State Namespace 'dynamic' (StateOps)"]
    BoltDB["bbolt.DB underlying storage"]
    StatusVar["dynamic.status (atomic pointer)"]
    DynamicIndex["dynamic struct"]

    NaturalLang --> PersistLayer
    PersistLayer -->|stores key 'upgraded'| BoltDB
    DynamicIndex --> StatusVar
    StatusVar --> PersistLayer
```

### Natural Language to Code: Index Delegation Pattern

```mermaid
graph LR
    Caller["Vector Operations (Add, Search, Delete)"]
    DynamicIndex["dynamic struct"]
    UnderlyingIndex["Current Index (flat or hnsw)"]

    Caller -->|calls| DynamicIndex
    DynamicIndex -->|locks & forwards| UnderlyingIndex
```

---

# References

- `dynamic` struct and interfaces: [adapters/repos/db/vector/dynamic/index.go:12-185, 349-377, 490-698]()
- Upgrade state and persistence: [adapters/repos/db/vector/dynamic/index.go:40-60, 180-245]()
- Flat index base: [adapters/repos/db/vector/flat/index.go:1-132]()
- Configuration and validation: [adapters/repos/db/vector/dynamic/config.go:31-82]()
- Upgrade status atomic type: [adapters/repos/db/vector/dynamic/index.go:100-143]()
- Tests demonstrating upgrade: [adapters/repos/db/vector/dynamic/index_test.go](brief review)

This page fully documents the dynamic vector index adaptive upgrade path and its internal working as implemented in the Weaviate codebase.

---

