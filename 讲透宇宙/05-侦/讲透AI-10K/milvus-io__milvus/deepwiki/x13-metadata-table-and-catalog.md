<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Metadata Table and Catalog · fetched 2026-11-19 -->

# Metadata Table and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [internal/kv/etcd/embed_etcd_config_test.go](internal/kv/etcd/embed_etcd_config_test.go)
- [internal/kv/etcd/embed_etcd_kv.go](internal/kv/etcd/embed_etcd_kv.go)
- [internal/kv/etcd/embed_etcd_kv_test.go](internal/kv/etcd/embed_etcd_kv_test.go)
- [internal/kv/etcd/embed_etcd_restart_test.go](internal/kv/etcd/embed_etcd_restart_test.go)
- [internal/kv/etcd/etcd_kv.go](internal/kv/etcd/etcd_kv.go)
- [internal/kv/etcd/etcd_kv_test.go](internal/kv/etcd/etcd_kv_test.go)
- [internal/kv/mem/mem_kv.go](internal/kv/mem/mem_kv.go)
- [internal/kv/tikv/main_test.go](internal/kv/tikv/main_test.go)
- [internal/kv/tikv/txn_tikv.go](internal/kv/tikv/txn_tikv.go)
- [internal/kv/tikv/txn_tikv_hardening_test.go](internal/kv/tikv/txn_tikv_hardening_test.go)
- [internal/kv/tikv/txn_tikv_test.go](internal/kv/tikv/txn_tikv_test.go)
- [internal/metastore/kv/datacoord/constant.go](internal/metastore/kv/datacoord/constant.go)
- [internal/metastore/kv/rootcoord/kv_catalog.go](internal/metastore/kv/rootcoord/kv_catalog.go)
- [internal/metastore/kv/rootcoord/kv_catalog_test.go](internal/metastore/kv/rootcoord/kv_catalog_test.go)
- [internal/metastore/mocks/mock_datacoord_catalog.go](internal/metastore/mocks/mock_datacoord_catalog.go)
- [internal/metastore/mocks/mock_rootcoord_catalog.go](internal/metastore/mocks/mock_rootcoord_catalog.go)
- [internal/rootcoord/broker.go](internal/rootcoord/broker.go)
- [internal/rootcoord/broker_test.go](internal/rootcoord/broker_test.go)
- [internal/rootcoord/meta_table.go](internal/rootcoord/meta_table.go)
- [internal/rootcoord/meta_table_test.go](internal/rootcoord/meta_table_test.go)
- [internal/rootcoord/mock_test.go](internal/rootcoord/mock_test.go)
- [internal/rootcoord/mocks/meta_table.go](internal/rootcoord/mocks/meta_table.go)
- [internal/rootcoord/root_coord.go](internal/rootcoord/root_coord.go)
- [internal/rootcoord/root_coord_test.go](internal/rootcoord/root_coord_test.go)
- [pkg/kv/reliable_write_meta_kv.go](pkg/kv/reliable_write_meta_kv.go)
- [pkg/kv/reliable_write_meta_kv_test.go](pkg/kv/reliable_write_meta_kv_test.go)
- [pkg/kv/rocksdb/rocksdb_kv.go](pkg/kv/rocksdb/rocksdb_kv.go)

</details>



## Purpose and Scope

This document details the metadata management system within RootCoord, comprising `MetaTable` (the in-memory cache and validation layer) and `RootCoordCatalog` (the persistent key-value abstraction). These components manage cluster state for databases, collections, partitions, fields, aliases, and RBAC credentials.

Sources: [internal/rootcoord/root_coord.go:138-143](), [internal/rootcoord/meta_table.go:76-150]()

---

## Architecture Overview

The metadata subsystem employs a two-tier design: a synchronized in-memory representation (`MetaTable`) backed by transactional KV storage (`Catalog`) over Etcd or TiKV.

Title: "Metadata Architecture and Code Entities"
```mermaid
graph TB
    subgraph "RootCoord Process"
        Core["Core (internal/rootcoord/root_coord.go)"]
        MT["MetaTable (internal/rootcoord/meta_table.go)"]
        
        subgraph "In-Memory State Maps"
            DBMAP["dbName2Meta map[string]*model.Database"]
            COLLMAP["collID2Meta map[int64]*model.Collection"]
            NAMES["names *nameDb"]
            ALIASES["aliases *nameDb"]
        end
    end
    
    subgraph "Catalog Abstraction Layer"
        CAT_IF["IMetaTable / RootCoordCatalog"]
        CAT_IMPL["Catalog (internal/metastore/kv/rootcoord/kv_catalog.go)"]
        TXN["TxnKV (kv.TxnKV)"]
    end
    
    subgraph "Storage Backends"
        ETCD["etcdKV (internal/kv/etcd/etcd_kv.go)"]
        TIKV["txnTiKV (internal/kv/tikv/txn_tikv.go)"]
    end
    
    Core --> MT
    MT --> CAT_IF
    CAT_IF --> CAT_IMPL
    CAT_IMPL --> TXN
    TXN --> ETCD
    TXN --> TIKV
    
    MT -.contains.-> DBMAP
    MT -.contains.-> COLLMAP
    MT -.contains.-> NAMES
    MT -.contains.-> ALIASES
```
Sources: [internal/rootcoord/meta_table.go:154-172](), [internal/metastore/kv/rootcoord/kv_catalog.go:44-53](), [internal/rootcoord/root_coord.go:132-180]()

---

## MetaTable Structure and Implementation

The `MetaTable` type manages cluster state definitions. It implements `IMetaTable` [internal/rootcoord/meta_table.go:88-126]() and enforces unique constraints across database namespaces.

### Data Structures

| Field | Type | Purpose |
|-------|------|---------|
| `dbName2Meta` | `map[string]*model.Database` | Maps database names to metadata records [internal/rootcoord/meta_table.go:114-116](). |
| `collID2Meta` | `map[int64]*model.Collection` | Maps unique collection IDs to collection models [internal/rootcoord/meta_table.go:64-70](). |
| `names` | `*nameDb` | Maps database and collection name pairs to IDs [internal/rootcoord/meta_table.go:112](). |
| `aliases` | `*nameDb` | Maps database and alias name pairs to collection IDs [internal/rootcoord/meta_table.go:113](). |
| `ddLock` | `sync.RWMutex` | Synchronizes DDL operations across partitions and collections [internal/rootcoord/meta_table.go:80-88](). |
| `catalog` | `metastore.RootCoordCatalog` | Persistence handle for KV writes [internal/metastore/kv/rootcoord/kv_catalog.go:44-48](). |

### Collection Creation Data Flow

Title: "Collection Persistence Flow in MetaTable and Catalog"
```mermaid
sequenceDiagram
    participant Core as Core (root_coord.go)
    participant MT as MetaTable (meta_table.go)
    participant CAT as Catalog (kv_catalog.go)
    participant KV as etcdKV / txnTiKV

    Core->>MT: AddCollection(ctx, coll)
    MT->>MT: Acquire ddLock.Lock()
    MT->>CAT: CreateCollection(ctx, coll, ts)
    CAT->>KV: Txn.Save (CollectionInfo, PartitionInfo, FieldSchema)
    KV-->>CAT: Commit Success
    CAT-->>MT: Return nil
    MT->>MT: Update collID2Meta & names
    MT->>MT: Release ddLock.Unlock()
    MT-->>Core: Success
```
Sources: [internal/rootcoord/meta_table.go:98-106](), [internal/metastore/kv/rootcoord/kv_catalog.go:179-215]()

---

## RootCoordCatalog and Storage Schema

The `Catalog` implementation in `internal/metastore/kv/rootcoord/kv_catalog.go` translates high-level models into prefixed keys within `kv.TxnKV`.

### Storage Key Patterns

| Entity | Key Construction Function | Key Pattern Prefix |
|--------|---------------------------|--------------------|
| Database | `BuildDatabaseKey(dbID)` | `rootcoord/database/{dbID}` [internal/metastore/kv/rootcoord/kv_catalog.go:132-138]() |
| Collection | `BuildCollectionKey(dbID, collID)` | `rootcoord/collection/{collID}` [internal/metastore/kv/rootcoord/kv_catalog.go:55-60]() |
| Partition | `BuildPartitionKey(collectionID, partitionID)` | `rootcoord/partitions/{collectionID}/{partitionID}` [internal/metastore/kv/rootcoord/kv_catalog.go:66-68]() |
| Field | `BuildFieldKey(collectionID, fieldID)` | `rootcoord/fields/{collectionID}/{fieldID}` [internal/metastore/kv/rootcoord/kv_catalog.go:74-76]() |
| Alias | `BuildAliasKeyWithDB(dbID, aliasName)` | `rootcoord/database/aliases/{dbID}/{aliasName}` [internal/metastore/kv/rootcoord/kv_catalog.go:102-108]() |

### Time-Travel Query Support
`MetaTable` methods such as `GetCollectionByName` [internal/rootcoord/meta_table.go:105]() and `GetDatabaseByName` [internal/rootcoord/meta_table.go:92]() accept a `Timestamp` parameter to support point-in-time schema inspection during long-running streaming and compaction operations.

Sources: [internal/metastore/kv/rootcoord/kv_catalog.go:44-108](), [internal/rootcoord/meta_table.go:91-106]()

---

## Initialization and Recovery

Upon boot, RootCoord populates the in-memory `MetaTable` by scanning persistent keyspaces using `Catalog.ListDatabases` and `Catalog.ListCollections`.

### Reload Process
1. `Core.init()` triggers metadata loading via `MetaTable` bootstrap routines [internal/rootcoord/root_coord.go:193-203]().
2. `Catalog.ListDatabases` loads database definitions [internal/metastore/kv/rootcoord/kv_catalog.go:156-177]().
3. `Catalog.ListCollections` concurrently retrieves partition lists, schemas, and fields via `conc.Pool` execution [internal/metastore/kv/rootcoord/kv_catalog.go:50-53]().

Sources: [internal/rootcoord/root_coord.go:132-180](), [internal/metastore/kv/rootcoord/kv_catalog.go:367-427]()

---

## RBAC and Credential Metadata

RBAC and user credential records are managed inside `MetaTable` using an independent `permissionLock` to prevent contention with collection DDL operations. 

Sources: [internal/rootcoord/meta_table.go:114-135]()

---

