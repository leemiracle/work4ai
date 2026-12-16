<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 7 Data Operations · fetched 2026-11-19 -->

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/repos/db/batch.go](adapters/repos/db/batch.go)
- [adapters/repos/db/batch_delete_limit_integration_test.go](adapters/repos/db/batch_delete_limit_integration_test.go)
- [adapters/repos/db/shard_read.go](adapters/repos/db/shard_read.go)
- [adapters/repos/db/shard_status.go](adapters/repos/db/shard_status.go)
- [adapters/repos/db/shard_write_batch_delete.go](adapters/repos/db/shard_write_batch_delete.go)
- [adapters/repos/db/shard_write_batch_objects.go](adapters/repos/db/shard_write_batch_objects.go)
- [adapters/repos/db/shard_write_batch_references.go](adapters/repos/db/shard_write_batch_references.go)
- [adapters/repos/db/shard_write_delete.go](adapters/repos/db/shard_write_delete.go)
- [adapters/repos/db/shard_write_merge.go](adapters/repos/db/shard_write_merge.go)
- [adapters/repos/db/shard_write_put.go](adapters/repos/db/shard_write_put.go)
- [test/acceptance/multi_tenancy/batch_add_tenant_references_test.go](test/acceptance/multi_tenancy/batch_add_tenant_references_test.go)
- [test/acceptance/namespace/references_test.go](test/acceptance/namespace/references_test.go)
- [test/acceptance/objects/crefs_test.go](test/acceptance/objects/crefs_test.go)
- [usecases/objects/add.go](usecases/objects/add.go)
- [usecases/objects/add_test.go](usecases/objects/add_test.go)
- [usecases/objects/authorization_test.go](usecases/objects/authorization_test.go)
- [usecases/objects/auto_schema.go](usecases/objects/auto_schema.go)
- [usecases/objects/auto_schema_test.go](usecases/objects/auto_schema_test.go)
- [usecases/objects/batch_add.go](usecases/objects/batch_add.go)
- [usecases/objects/batch_add_test.go](usecases/objects/batch_add_test.go)
- [usecases/objects/batch_delete.go](usecases/objects/batch_delete.go)
- [usecases/objects/batch_delete_test.go](usecases/objects/batch_delete_test.go)
- [usecases/objects/batch_manager.go](usecases/objects/batch_manager.go)
- [usecases/objects/batch_references_add.go](usecases/objects/batch_references_add.go)
- [usecases/objects/delete.go](usecases/objects/delete.go)
- [usecases/objects/delete_test.go](usecases/objects/delete_test.go)
- [usecases/objects/errors.go](usecases/objects/errors.go)
- [usecases/objects/fakes_for_test.go](usecases/objects/fakes_for_test.go)
- [usecases/objects/get.go](usecases/objects/get.go)
- [usecases/objects/get_test.go](usecases/objects/get_test.go)
- [usecases/objects/head.go](usecases/objects/head.go)
- [usecases/objects/manager.go](usecases/objects/manager.go)
- [usecases/objects/merge.go](usecases/objects/merge.go)
- [usecases/objects/query.go](usecases/objects/query.go)
- [usecases/objects/references.go](usecases/objects/references.go)
- [usecases/objects/references_add.go](usecases/objects/references_add.go)
- [usecases/objects/references_delete.go](usecases/objects/references_delete.go)
- [usecases/objects/references_namespace_test.go](usecases/objects/references_namespace_test.go)
- [usecases/objects/references_test.go](usecases/objects/references_test.go)
- [usecases/objects/references_update.go](usecases/objects/references_update.go)
- [usecases/objects/repo_error_test.go](usecases/objects/repo_error_test.go)
- [usecases/objects/update.go](usecases/objects/update.go)
- [usecases/objects/update_test.go](usecases/objects/update_test.go)
- [usecases/objects/validate.go](usecases/objects/validate.go)
- [usecases/objects/vector.go](usecases/objects/vector.go)

</details>



## Purpose and Scope

This document explains the complete lifecycle of data operations in Weaviate, spanning from API requests to persistent storage. It covers:

- **CRUD Operations**: Single object creation, reading, updating, and deletion flows.
- **Batch Processing**: High-throughput batch operations with parallel worker pools and asynchronous indexing.
- **Replication**: Synchronous and asynchronous replication mechanisms supporting consistency.
- **Write Path**: The full flow from REST/gRPC API through authorization, vectorization, indexing, and storage.
- **Object TTL**: Time-to-live based automated data expiry and cleanup.

This page provides a high-level overview and links to detailed child pages covering each topic extensively. For storage internals, see [Storage Architecture Overview](#2.3). For search query execution, see [Search and Query](#8).

---

## Storage Layer Hierarchy and Data Flow

Data operations flow through a clear hierarchy starting at the `DB` repository, down through per-class `Index`, and finally to individual `Shard` instances. Each shard contains the persistent key-value store and all indexing data. Writes are dispatched by class to the appropriate shard.

```mermaid
graph TB
    %% Layer: DB Repository
    DB["DB(adapters/repos/db/db.go)"]
    DBPutObject["DB.PutObject()"]
    DBGetIndex["DB.GetIndex(className)"]

    %% Layer: Index
    Index["Index(adapters/repos/db/index.go)"]
    IndexShards["Index.shards (shardMap)"]
    IndexPutObject["Index.putObject()"]

    %% Layer: Shard
    Shard["Shard(adapters/repos/db/shard.go)"]
    ShardPutObject["Shard.PutObject()"]
    ShardStore["Shard.store: *lsmkv.Store"]
    ShardVectorIdx["Shard.vectorIndexes map[string]VectorIndex"]

    %% Storage components
    ObjectsBucket["ObjectsBucketLSM(adapters/repos/db/helpers/buckets.go)"]
    VectorIndex["VectorIndex(adapters/repos/db/vector/hnsw/index.go)"]

    %% Relations
    DB -->|routes to| Index
    Index -->|manages| Shard

    Shard -->|manages| ObjectsBucket
    Shard -->|manages| VectorIndex

    DBPutObject -.method.-> DB
    DBGetIndex -.method.-> DB
    IndexPutObject -.method.-> Index
    IndexShards -.field.-> Index
    ShardPutObject -.method.-> Shard
    ShardStore -.field.-> Shard
    ShardVectorIdx -.field.-> Shard
```

This layered design ensures modularity: the `DB` repository orchestrates, the `Index` partitions data by class, and `Shard` handles actual storage and indexing.

**Sources:** [adapters/repos/db/crud.go:35-55](), [adapters/repos/db/db.go:1-50]()

---

## Single Object CRUD Operations

The core single-object CRUD operations are managed by the `objects.Manager` in the usecase layer. This component handles authorization, validation, vectorization, and finally storage.

### Object Creation and Updates

When creating or updating an object, the process includes:

- Namespace resolution
- Authorization checks for create/update permissions
- Auto-schema management to create new classes or properties if enabled
- Vectorization via modules to produce object vectors
- Writing the object through the `DB` repository to the correct storage shard

```mermaid
sequenceDiagram
    participant Client
    participant Manager["objects.Manager (usecases/objects/add.go)"]
    participant AutoSchema["AutoSchemaManager (usecases/objects/auto_schema.go)"]
    participant Vectorizer["ModulesProvider (vector update)"]
    participant DB["DB (adapters/repos/db/crud.go)"]
    participant Shard["Shard (adapters/repos/db/shard_write_put.go)"]

    Client->>Manager: AddObject(ctx, object)
    Manager->>Manager: Authorize(CREATE)
    Manager->>AutoSchema: autoSchema(ctx, object)
    Note over AutoSchema: Create new class or props if necessary
    Manager->>Vectorizer: UpdateVector(ctx, object)
    Manager->>DB: PutObject(ctx, object, vectors, ...)
    DB->>Shard: PutObject(ctx, object)
    Shard->>Shard: putObjectLSM(ctx, object, uuid)
    Shard-->>Manager: Success
    Manager-->>Client: Created Object
```

- **Validation and normalization** occur before storage to ensure schema conformance.
- The `AutoSchemaManager` can dynamically create classes and properties during the process.
- Vector indexes are updated asynchronously or synchronously depending on configuration.

**Sources:** [usecases/objects/add.go:36-84](), [usecases/objects/auto_schema.go:90-152](), [adapters/repos/db/shard_write_put.go:33-97]()

### Object Merging and Partial Updates

The `MergeObject` method supports partial updates, merging assigned properties with existing ones without full replacement. It performs vector index validations and storage updates. 

This is useful for patches or incremental object updates.

**Sources:** [adapters/repos/db/shard_write_merge.go:28-140]()

### Object Deletion

Deletion tombstones the object in storage, cleans up inverted and vector indices, and appends deletion events to the cluster change log.

Deletion respects vector drops and uses locking on docIDs to avoid race conditions.

```mermaid
sequenceDiagram
    participant Client
    participant Manager["objects.Manager"]
    participant DB["DB"]
    participant Index["Index"]
    participant Shard["Shard (adapters/repos/db/shard_write_delete.go)"]

    Client->>Manager: DeleteObject(ctx, ID)
    Manager->>DB: DeleteObject(ctx, ID)
    DB->>Index: DeleteObject(ctx, ID)
    Index->>Shard: DeleteObject(ctx, ID)
    Shard->>Shard: DeleteObject => tombstone object, clean indices
    Shard-->>Index: Success
    Index-->>DB: Success
    DB-->>Manager: Success
    Manager-->>Client: Deleted
```

**Sources:** [adapters/repos/db/shard_write_delete.go:28-161](), [adapters/repos/db/crud.go:58-76]()

For comprehensive step-by-step flows, see [Object CRUD Operations](#7.1).

---

## Batch Operations and Job Queueing

For large-scale data ingestion, Weaviate supports batch processing with parallelism and optimized indexing.

### Batch Add Objects

The `BatchManager` orchestrates validation, authorization, vectorization, and storage of object's batch requests:

- Validates each object and resolves namespaces.
- Checks authorization across shards and tenants.
- Auto-schema and auto-tenant features are triggered if enabled.
- Calls `DB.BatchPutObjects` to dispatch objects grouped by class to their appropriate shard.

```mermaid
sequenceDiagram
    participant Client
    participant BatchManager["objects.BatchManager (usecases/objects/batch_add.go)"]
    participant AutoSchema["AutoSchemaManager"]
    participant VectorRepo["DB (adapters/repos/db/batch.go)"]
    participant Index["Index"]
    participant Shard["Shard"]

    Client->>BatchManager: AddObjects(ctx, []*Object)
    BatchManager->>AutoSchema: autoSchema/autoTenants
    BatchManager->>VectorRepo: BatchPutObjects(ctx, BatchObjects)
    VectorRepo->>Index: putObjectBatch()
    Index->>Shard: putBatch()
    Shard-->>Index: BatchResult
    Index-->>VectorRepo: BatchResult
    VectorRepo-->>BatchManager: BatchResult
    BatchManager-->>Client: BatchResult
```

- Async indexing can be enabled to decouple indexing latency.
- A worker pool manages concurrent processing of batch objects.
- Errors are reported per object, maintaining input order.

### Batch Add References

Similarly, batch addition of references between objects is handled concurrently with multi-tenancy validation and authorization enforced on from/to shards.

**Sources:** [usecases/objects/batch_add.go:36-148](), [adapters/repos/db/batch.go:36-125](), [usecases/objects/batch_references_add.go:36-105]()

For detailed description, see [Batch Operations and Job Queueing](#7.2).

---

## Replication and Consistency

Weaviate employs synchronous and asynchronous replication for reliability and data consistency across clustered nodes.

- **Synchronous replication** occurs during write operations and waits for acknowledgments from replica nodes.
- The system ensures the local schema is up-to-date before accepting writes to maintain consistency.
- Replication uses a hashtree-based synchronization mechanism to detect and repair inconsistencies.
- Cluster replication FSM supervises replication states and reconciliation.

**Sources:** [usecases/objects/add.go:74-76](), [adapters/repos/db/shard_write_put.go:33-97](), [adapters/repos/db/shard_read.go:47-75]()

For an in-depth treatment, see [Replication and Consistency](#7.3).

---

## Object TTL and Expiry

Weaviate supports automatic expiry and removal of stale data based on class-level TTL configuration:

- TTL is configured per schema class.
- The distributed coordinator periodically identifies expired objects across shards.
- Expired objects are deleted in batches with replication events propagated cluster-wide.
- Background deletion tasks handle cleanup transparently without user intervention.

```mermaid
sequenceDiagram
    participant TTLCoordinator["TTL Coordinator"]
    participant DB["DB"]
    participant Index["Index"]
    participant Shard["Shard"]

    TTLCoordinator->>DB: DeleteExpiredObjects(ctx, className, threshold)
    DB->>Index: DeleteExpiredObjects(...)
    Index->>Shard: DeleteExpiredObjects(...)
    Shard->>Shard: Scan expired, DeleteObjectBatch(...)
    Shard-->>Index: DeletedCount
    Index-->>DB: DeletedCount
    DB-->>TTLCoordinator: DeletedCount
```

This mechanism ensures efficient data lifecycle management, especially for use cases requiring data retention limits.

**Sources:** [adapters/repos/db/crud.go:78-105]()

For full details, see [Object TTL and Expiry](#7.5).

---

## Related Child Pages

- [Object CRUD Operations](#7.1) — Detailed single object creation, retrieval, update, and deletion flows.
- [Batch Operations and Job Queueing](#7.2) — Explanation of batch insert/update/delete, job queues, and worker pools.
- [Replication and Consistency](#7.3) — Documentation of synchronous/asynchronous replication, cluster FSM, and consistency.
- [Write Path: From API to Storage](#7.4) — Full trace of write from REST/gRPC API through authz, vectorization, indexing, and storage layers.
- [Object TTL and Expiry](#7.5) — The distributed TTL system, coordinator, background deletion, and cluster propagation.

---

# Summary Diagram: Concept to Code Entity Mapping

```mermaid
graph TB
    %% User concept space
    UserClient["Client (REST/gRPC)"]
    ObjectCRUD["Single Object CRUD"]
    BatchOps["Batch Add / Delete"]
    Replication["Replication & Consistency"]
    TTLExpiry["TTL & Expiry"]

    %% Code entities
    Manager["objects.Manager (usecases/objects/manager.go)"]
    AutoSchema["AutoSchemaManager (usecases/objects/auto_schema.go)"]
    Vectorizer["ModulesProvider (vector updates)"]
    RepoDB["DB (adapters/repos/db/db.go)"]
    IndexLayer["Index (adapters/repos/db/index.go)"]
    ShardLayer["Shard (adapters/repos/db/shard_write_*.go)"]

    BatchManager["objects.BatchManager (usecases/objects/batch_add.go)"]
    ReplicationFSM["Cluster Replication FSM (cluster/state_machine.go)"]
    TTLCoordinator["TTL Coordinator (cluster/ttl_coordinator.go)"]

    UserClient --> ObjectCRUD
    UserClient --> BatchOps
    UserClient --> TTLExpiry

    ObjectCRUD --> Manager --> AutoSchema
    Manager --> Vectorizer
    Manager --> RepoDB
    RepoDB --> IndexLayer
    IndexLayer --> ShardLayer

    BatchOps --> BatchManager --> RepoDB
    RepoDB --> IndexLayer --> ShardLayer

    TTLExpiry --> TTLCoordinator --> RepoDB

    Replication --> ReplicationFSM --> RepoDB
```

---

**Sources:**  
- [adapters/repos/db/shard_write_put.go](), [adapters/repos/db/shard_write_delete.go](), [adapters/repos/db/shard_write_merge.go](),  
- [usecases/objects/add.go](), [usecases/objects/batch_add.go](), [usecases/objects/batch_references_add.go](),  
- [adapters/repos/db/batch.go](), [usecases/objects/auto_schema.go](), [adapters/repos/db/crud.go]()

---

