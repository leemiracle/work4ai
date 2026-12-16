<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Meta Cache and ID Management · fetched 2026-11-19 -->

# Meta Cache and ID Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/proxy/authentication_interceptor.go](internal/proxy/authentication_interceptor.go)
- [internal/proxy/authentication_interceptor_test.go](internal/proxy/authentication_interceptor_test.go)
- [internal/proxy/hook_interceptor.go](internal/proxy/hook_interceptor.go)
- [internal/proxy/hook_interceptor_test.go](internal/proxy/hook_interceptor_test.go)
- [internal/proxy/impl.go](internal/proxy/impl.go)
- [internal/proxy/impl_test.go](internal/proxy/impl_test.go)
- [internal/proxy/meta_cache.go](internal/proxy/meta_cache.go)
- [internal/proxy/meta_cache_test.go](internal/proxy/meta_cache_test.go)
- [internal/proxy/mock_cache.go](internal/proxy/mock_cache.go)
- [internal/proxy/privilege_interceptor.go](internal/proxy/privilege_interceptor.go)
- [internal/proxy/privilege_interceptor_test.go](internal/proxy/privilege_interceptor_test.go)
- [internal/proxy/proxy_test.go](internal/proxy/proxy_test.go)
- [internal/proxy/search_pipeline.go](internal/proxy/search_pipeline.go)
- [internal/proxy/search_pipeline_test.go](internal/proxy/search_pipeline_test.go)
- [internal/proxy/search_util.go](internal/proxy/search_util.go)
- [internal/proxy/task.go](internal/proxy/task.go)
- [internal/proxy/task_delete.go](internal/proxy/task_delete.go)
- [internal/proxy/task_delete_test.go](internal/proxy/task_delete_test.go)
- [internal/proxy/task_index.go](internal/proxy/task_index.go)
- [internal/proxy/task_index_test.go](internal/proxy/task_index_test.go)
- [internal/proxy/task_insert.go](internal/proxy/task_insert.go)
- [internal/proxy/task_insert_test.go](internal/proxy/task_insert_test.go)
- [internal/proxy/task_query.go](internal/proxy/task_query.go)
- [internal/proxy/task_query_namespace_test.go](internal/proxy/task_query_namespace_test.go)
- [internal/proxy/task_query_test.go](internal/proxy/task_query_test.go)
- [internal/proxy/task_search.go](internal/proxy/task_search.go)
- [internal/proxy/task_search_namespace_test.go](internal/proxy/task_search_namespace_test.go)
- [internal/proxy/task_search_test.go](internal/proxy/task_search_test.go)
- [internal/proxy/task_statistic.go](internal/proxy/task_statistic.go)
- [internal/proxy/task_statistic_test.go](internal/proxy/task_statistic_test.go)
- [internal/proxy/task_test.go](internal/proxy/task_test.go)
- [internal/proxy/task_upsert.go](internal/proxy/task_upsert.go)
- [internal/proxy/task_upsert_test.go](internal/proxy/task_upsert_test.go)
- [internal/proxy/util.go](internal/proxy/util.go)
- [internal/proxy/util_test.go](internal/proxy/util_test.go)
- [internal/util/hookutil/constant.go](internal/util/hookutil/constant.go)
- [internal/util/hookutil/default.go](internal/util/hookutil/default.go)
- [internal/util/hookutil/hook.go](internal/util/hookutil/hook.go)
- [internal/util/hookutil/hook_test.go](internal/util/hookutil/hook_test.go)
- [pkg/util/constant.go](pkg/util/constant.go)
- [pkg/util/funcutil/policy.go](pkg/util/funcutil/policy.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



## Purpose and Scope

This document describes the metadata caching system, ID allocation mechanism, privilege cache initialization, and shard client management in the Milvus Proxy service. The `MetaCache` (`[internal/proxy/meta_cache.go:36]()`) provides an in-memory cache for collection schemas, partition information, database metadata, and shard client topologies to avoid expensive RPC calls to coordinators for frequently accessed data. It also handles temporary ID allocation for operations that need to skip timestamp allocation and manages user privilege caching for access control.

For information about how the Proxy handles request validation and task execution, see [2.1.1]() and [2.1.2](). For details about timestamp allocation and task lifecycle, see [2.1.1]().

---

## MetaCache Architecture

The `MetaCache` is the central component for caching metadata in the Proxy. It implements the `Cache` interface (`[internal/proxy/meta_cache.go:33]()`) and is initialized as a global singleton via `initMetaCache` (`[internal/proxy/meta_cache.go:64]()`).

### Component Association

| System Name | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Meta Cache Interface** | `Cache` | [internal/proxy/meta_cache.go:33-33]() |
| **Meta Cache Implementation** | `MetaCache` | [internal/proxy/meta_cache.go:36-36]() |
| **Collection Metadata** | `collectionInfo` | [internal/proxy/meta_cache.go:37-37]() |
| **Schema Wrapper** | `schemaInfo` | [internal/proxy/meta_cache.go:39-39]() |
| **Database Metadata** | `databaseInfo` | [internal/proxy/meta_cache.go:38-38]() |
| **Privilege Cache** | `privilege.InitPrivilegeCache` | [internal/proxy/meta_cache.go:70-74]() |

### Architecture Diagram

Title: "Proxy MetaCache Architecture and External Dependencies"

```mermaid
graph TB
    subgraph "Proxy Components"
        Tasks["Request Tasks<br/>(searchTask, queryTask, insertTask)"]
        GlobalCache["globalMetaCache<br/>(MetaCache singleton)"]
    end
    
    subgraph "MetaCache Structure"
        MetaCache["MetaCache"]
        CollInfo["collInfo map<br/>database → collectionName → *collectionInfo"]
        DBInfo["dbInfo map<br/>database → *databaseInfo"]
        SFGlobal["sfGlobal<br/>(Singleflight[*collectionInfo])"]
        SFDB["sfDB<br/>(Singleflight[*databaseInfo])"]
        IDFields["IDStart, IDCount, IDIndex<br/>(ID Allocation)"]
        VersionMap["collectionCacheVersion<br/>collectionID → version"]
    end
    
    subgraph "Cached Data Structures"
        CollectionInfo["collectionInfo<br/>- collID<br/>- schema (*schemaInfo)<br/>- partInfo (*partitionInfos)<br/>- consistencyLevel<br/>- vChannels, pChannels"]
        SchemaInfo["schemaInfo<br/>- CollectionSchema<br/>- fieldMap<br/>- pkField<br/>- schemaHelper"]
        PartitionInfos["partitionInfos<br/>- partitionInfos []*partitionInfo<br/>- name2Info map<br/>- name2ID map"]
    end
    
    subgraph "External Dependencies"
        MixCoord["MixCoordClient<br/>(RootCoord + DataCoord + QueryCoord)"]
    end
    
    Tasks --> GlobalCache
    GlobalCache --> MetaCache
    MetaCache --> CollInfo
    MetaCache --> DBInfo
    MetaCache --> SFGlobal
    MetaCache --> SFDB
    MetaCache --> IDFields
    MetaCache --> VersionMap
    
    CollInfo --> CollectionInfo
    CollectionInfo --> SchemaInfo
    CollectionInfo --> PartitionInfos
    
    MetaCache --> MixCoord
```

Sources:
- [internal/proxy/meta_cache.go:30-46]()
- [internal/proxy/meta_cache.go:64-80]()

---

## Cache Interface and Data Structures

### Cache Interface

The `Cache` interface defines the contract for metadata operations:

Title: "Cache Interface Class Diagram"

```mermaid
classDiagram
    class Cache {
        <<interface>>
        +GetCollectionID(ctx, database, collectionName) (UniqueID, error)
        +GetCollectionName(ctx, database, collectionID) (string, error)
        +GetCollectionInfo(ctx, database, collectionName, collectionID) (*collectionInfo, error)
        +GetPartitionID(ctx, database, collectionName, partitionName) (UniqueID, error)
        +GetPartitions(ctx, database, collectionName) (map[string]UniqueID, error)
        +GetPartitionInfo(ctx, database, collectionName, partitionName) (*partitionInfo, error)
        +GetCollectionSchema(ctx, database, collectionName) (*schemaInfo, error)
        +RemoveCollection(ctx, database, collectionName, version)
        +RemoveCollectionsByID(ctx, collectionID, version, removeVersion) []string
        +RemoveDatabase(ctx, database)
        +HasDatabase(ctx, database) bool
        +GetDatabaseInfo(ctx, database) (*databaseInfo, error)
        +AllocID(ctx) (int64, error)
    }
    
    class MetaCache {
        -mixCoord MixCoordClient
        -dbInfo map[string]*databaseInfo
        -collInfo map[string]map[string]*collectionInfo
        -mu sync.RWMutex
        -sfGlobal conc.Singleflight[*collectionInfo]
        -sfDB conc.Singleflight[*databaseInfo]
        -IDStart int64
        -IDCount int64
        -IDIndex int64
        -IDLock sync.RWMutex
        -collectionCacheVersion map[UniqueID]uint64
        +getCollection(database, collectionName, collectionID) (*collectionInfo, bool)
        +update(ctx, database, collectionName, collectionID) (*collectionInfo, error)
        +UpdateByName(ctx, database, collectionName) (*collectionInfo, error)
        +UpdateByID(ctx, database, collectionID) (*collectionInfo, error)
    }
    
    Cache <|.. MetaCache : implements
```

Sources:
- [internal/proxy/meta_cache.go:30-46]()

### Collection Information

The `collectionInfo` structure holds all cached metadata for a collection:

| Field | Type | Description |
|-------|------|-------------|
| `collID` | `typeutil.UniqueID` | Collection's unique identifier |
| `schema` | `*schemaInfo` | Schema information wrapper |
| `partInfo` | `*partitionInfos` | Partition information |
| `createdTimestamp` | `uint64` | Creation timestamp |
| `consistencyLevel` | `commonpb.ConsistencyLevel` | Collection's consistency level |
| `partitionKeyIsolation` | `bool` | Whether partition key isolation is enabled |
| `queryMode` | `string` | Query mode (e.g., LargeTopK) |
| `updateTimestamp` | `uint64` | Last update timestamp |
| `vChannels` | `[]string` | Virtual channel names |
| `pChannels` | `[]string` | Physical channel names |
| `shardsNum` | `int32` | Number of shards |
| `aliases` | `[]string` | Collection aliases |

Sources:
- [internal/proxy/meta_cache.go:36-42]()

---

## Singleflight Pattern for Deduplication

The `MetaCache` uses the singleflight pattern (`conc.Singleflight`) to deduplicate concurrent requests for the same metadata, preventing multiple goroutines from simultaneously issuing expensive RPC calls for the same collection or database.

Title: "Singleflight Sequence for Concurrent Metadata Fetches"

```mermaid
sequenceDiagram
    participant G1 as "Goroutine 1"
    participant G2 as "Goroutine 2"
    participant SF as "Singleflight"
    participant Cache as "update()"
    participant RC as "MixCoord RPC"
    
    G1->>SF: "Do(db-coll, update)"
    activate SF
    SF->>Cache: "Call update()"
    Cache->>RC: "DescribeCollection()"
    
    G2->>SF: "Do(db-coll, update)"
    Note over SF,G2: "G2 waits for G1"
    
    RC-->>Cache: "Collection metadata"
    Cache-->>SF: "*collectionInfo"
    deactivate SF
    
    SF-->>G1: "*collectionInfo"
    SF-->>G2: "*collectionInfo (shared)"
```

Sources:
- [internal/proxy/meta_cache.go:44-46]()

---

## Privilege Cache and Shard Client Management

### Privilege Cache
The proxy maintains an in-memory privilege cache initialized during `initMetaCache` (`[internal/proxy/meta_cache.go:70-74]()`) via `privilege.InitPrivilegeCache`. This cache maps users, roles, and object-level permissions, allowing interceptors (`[internal/proxy/privilege_interceptor.go]`) to perform authorization checks locally without querying etcd or rootcoord on every client request.

### Shard Client Management
Query execution and DML routing require communicating with specific QueryNodes and DataNodes via shard clients (`[internal/proxy/shardclient/]`). The shard client manager (`ShardClientMgr`) abstracts shard routing, maintaining connection handles and load-balancing policies (`LBPolicy`) across physical (`pChan`) and virtual (`vChan`) channels.

Sources:
- [internal/proxy/meta_cache.go:70-74]()
- [internal/proxy/task_search.go:98-99]()

---

## ID Allocation

The `MetaCache` provides a lightweight ID allocation mechanism via `AllocID` for operations that need to skip timestamp allocation (e.g., internal row IDs). It requests IDs in large batches from `MixCoord` to minimize network overhead.

Title: "Batch ID Allocation Flow"

```mermaid
flowchart TD
    Start["AllocID(ctx)"] --> Lock["Acquire IDLock"]
    Lock --> CheckRemaining{"IDIndex < IDCount?"}
    CheckRemaining -->|Yes| UseExisting["id = IDStart + IDIndex<br/>IDIndex++"]
    UseExisting --> ReturnExisting["Return id"]
    
    CheckRemaining -->|No| NeedNew["Need new ID range"]
    NeedNew --> RPC["mixCoord.AllocID(count=200000)"]
    RPC --> UpdateRange["IDStart = response.ID<br/>IDCount = response.Count<br/>IDIndex = 0"]
    UpdateRange --> UseNew["id = IDStart<br/>IDIndex = 1"]
    UseNew --> ReturnNew["Return id"]
```

Sources:
- [internal/proxy/meta_cache.go:44-46]()

---

## Cache Usage in Request Tasks

Tasks throughout the Proxy use the global cache to retrieve metadata and routing info without making RPC calls on every request.

### Search and Query Tasks
In `searchTask.PreExecute` (`[internal/proxy/task_search.go:161-186]()`) and `queryTask`, the cache provides collection IDs, schemas, and consistency levels required to validate expressions, build query plans, and select shard clients.

### Insert and Upsert Tasks
In `insertTask` and `upsertTask` (`[internal/proxy/task_upsert.go:151-162]()`), the cache supplies the collection ID, routing channels, and partition keys necessary for data serialization and partition routing.

Sources:
- [internal/proxy/task_search.go:143-157]()
- [internal/proxy/task_upsert.go:151-162]()

---

