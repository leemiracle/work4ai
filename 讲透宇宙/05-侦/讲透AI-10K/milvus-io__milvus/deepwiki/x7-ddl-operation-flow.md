<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page DDL Operation Flow · fetched 2026-11-19 -->

# DDL Operation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/common/Common.cpp](internal/core/src/common/Common.cpp)
- [internal/core/src/common/Common.h](internal/core/src/common/Common.h)
- [internal/core/src/common/Consts.h](internal/core/src/common/Consts.h)
- [internal/core/src/common/init_c.cpp](internal/core/src/common/init_c.cpp)
- [internal/core/src/common/init_c.h](internal/core/src/common/init_c.h)
- [internal/metastore/kv/datacoord/constant.go](internal/metastore/kv/datacoord/constant.go)
- [internal/metastore/kv/rootcoord/kv_catalog.go](internal/metastore/kv/rootcoord/kv_catalog.go)
- [internal/metastore/kv/rootcoord/kv_catalog_test.go](internal/metastore/kv/rootcoord/kv_catalog_test.go)
- [internal/metastore/mocks/mock_datacoord_catalog.go](internal/metastore/mocks/mock_datacoord_catalog.go)
- [internal/metastore/mocks/mock_rootcoord_catalog.go](internal/metastore/mocks/mock_rootcoord_catalog.go)
- [internal/rootcoord/broker.go](internal/rootcoord/broker.go)
- [internal/rootcoord/broker_test.go](internal/rootcoord/broker_test.go)
- [internal/rootcoord/create_collection_task.go](internal/rootcoord/create_collection_task.go)
- [internal/rootcoord/create_collection_task_test.go](internal/rootcoord/create_collection_task_test.go)
- [internal/rootcoord/meta_table.go](internal/rootcoord/meta_table.go)
- [internal/rootcoord/meta_table_test.go](internal/rootcoord/meta_table_test.go)
- [internal/rootcoord/mock_test.go](internal/rootcoord/mock_test.go)
- [internal/rootcoord/mocks/meta_table.go](internal/rootcoord/mocks/meta_table.go)
- [internal/rootcoord/root_coord.go](internal/rootcoord/root_coord.go)
- [internal/rootcoord/root_coord_test.go](internal/rootcoord/root_coord_test.go)
- [internal/util/initcore/util.go](internal/util/initcore/util.go)
- [pkg/common/common.go](pkg/common/common.go)
- [pkg/common/common_test.go](pkg/common/common_test.go)

</details>



## Purpose and Scope

This document explains the technical implementation of Data Definition Language (DDL) operations within the Milvus `RootCoord` component. It details DDL task scheduling, execution via Write-Ahead Log (WAL) broadcasting, schema evolution callbacks (such as adding/dropping fields and altering collections), and the coordination mechanisms interfacing `RootCoord` with `DataCoord`, `QueryCoord`, and `Proxy`.

For details on the metadata schema storage abstractions, see [Metadata Table and Catalog](2.2.1). For security checks, see [RBAC and Authentication](2.2.2).

## Overview

DDL operations in Milvus follow a coordinated multi-phase flow that guarantees cluster-wide schema consistency. Orchestrated by `rootcoord.Core`, requests are validated, assigned sequential identifiers, broadcasted across message streams via `streamingcoord`, persisted through `rootcoord.Catalog`, and acknowledged via global callback registries.

### High-Level DDL Flow

```mermaid
sequenceDiagram
    participant Client
    participant Proxy
    participant RootCoord as "rootcoord.Core"
    participant Catalog as "rootcoord.Catalog"
    participant Broadcaster as "broadcaster.BroadcastAPI"
    participant MQ as "Message Queue<br/>(Control Channel)"
    participant Observers as "Other Coordinators<br/>(DataCoord, QueryCoord)"

    Client->>Proxy: "DDL Request<br/>(CreateCollection)"
    Proxy->>RootCoord: "Validated Request"
    
    Note over RootCoord: "1. Validation Phase<br/>(createCollectionTask.validate)"
    RootCoord->>RootCoord: "Check preconditions<br/>Allocate IDs/timestamps"
    
    Note over RootCoord: "2. Broadcast Phase"
    RootCoord->>Broadcaster: "Prepare broadcast message"
    Broadcaster->>MQ: "Publish to control channel(s)"
    MQ-->>Observers: "Consume DDL message"
    
    Note over Observers: "Process message<br/>Update local state"
    Observers->>MQ: "Acknowledge"
    MQ-->>Broadcaster: "Collect acks"
    Broadcaster-->>RootCoord: "Broadcast result"
    
    Note over RootCoord: "3. Persistence Phase"
    RootCoord->>Catalog: "Persist metadata changes<br/>(batchMultiSaveAndRemove)"
    Catalog-->>RootCoord: "Success"
    
    RootCoord-->>Proxy: "Success response"
    Proxy-->>Client: "Operation complete"
```

**Sources:** [internal/rootcoord/root_coord.go:132-180](), [internal/rootcoord/meta_table.go:76-123](), [internal/metastore/kv/rootcoord/kv_catalog.go:44-53]()

## DDL Operation Types and Interfaces

`RootCoord` handles database, collection, partition, and alias operations through the `IMetaTable` interface [internal/rootcoord/meta_table.go:88-126]() implemented by `MetaTable`.

### Database Operations

| Operation | Entry Point | Broadcast Required | Code Reference |
|-----------|-------------|-------------------|----------------|
| `CreateDatabase` | `IMetaTable.CreateDatabase` | Yes | [internal/rootcoord/meta_table.go:93]() |
| `DropDatabase` | `IMetaTable.DropDatabase` | Yes | [internal/rootcoord/meta_table.go:94]() |
| `AlterDatabase` | `IMetaTable.AlterDatabase` | Yes | [internal/rootcoord/meta_table.go:96]() |
| `ListDatabases` | `IMetaTable.ListDatabases` | No (read-only) | [internal/rootcoord/meta_table.go:95]() |

### Collection and Schema Operations

| Operation | Entry Point | Broadcast Required | Code Reference |
|-----------|-------------|-------------------|----------------|
| `CreateCollection` | `IMetaTable.AddCollection` | Yes | [internal/rootcoord/meta_table.go:98]() |
| `DropCollection` | `IMetaTable.DropCollection` | Yes | [internal/rootcoord/meta_table.go:99]() |
| `AlterCollection` | `IMetaTable.AlterCollection` | Yes | [internal/rootcoord/meta_table.go:122]() |
| `RenameCollection` | `RenameCollection` | Yes | [internal/rootcoord/mock_test.go:86]() |

**Sources:** [internal/rootcoord/meta_table.go:88-126](), [internal/rootcoord/mock_test.go:61-90]()

## Operation Flow Phases

### Phase 1: Validation and Preparation

Before committing or broadcasting changes, DDL tasks execute validation logic. For instance, `createCollectionTask` implements `validate()` to check shard limits, collection quotas, and DB capacities [internal/rootcoord/create_collection_task.go:70-112]().

```mermaid
graph TB
    Req["milvuspb.CreateCollectionRequest"] --> Task["createCollectionTask.validate"]
    
    subgraph "Validation Pipeline"
        Task --> ShardCheck["Check Shard Num<br/>(DmlChannelNum)"]
        ShardCheck --> CapacityCheck["GetAvailableCollectionCount"]
        CapacityCheck --> QuotaCheck["Check Max Collection Num"]
    end
    
    QuotaCheck --> ReleaseCheck["releaseFileResources<br/>(if validation fails)"]
```

**Sources:** [internal/rootcoord/create_collection_task.go:63-112]()

### Phase 2: WAL Broadcast and Atomic Execution

Milvus 2.4+ uses a distributed atomic broadcast mechanism via `streamingcoord` (`broadcaster.BroadcastAPI`) to push DDL updates to message streams (`ControlChannel` and collection `VChannels`) before writing to metadata [internal/rootcoord/root_coord_test.go:153-162]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Task["createCollectionTask"] --> BuildMsg["message.NewCreateCollectionMessageBuilderV2"]
        BuildMsg --> Broadcaster["broadcaster.Broadcast"]
        Broadcaster --> ControlChannel["WAL Control Channel"]
    end
```

**Sources:** [internal/rootcoord/root_coord_test.go:153-162](), [internal/rootcoord/create_collection_task.go:49-60]()

### Phase 3: Acknowledgment and Callbacks

Once WAL appends are confirmed, registered callbacks (`registry.RegisterCreateIndexV2AckCallback`, etc.) execute the post-broadcast actions [internal/rootcoord/root_coord_test.go:138-151]().

```mermaid
graph TB
    subgraph "Callback Execution Space"
        Ack["Broadcast Ack Received"] --> CallAck["registry.CallMessageAckCallback"]
        CallAck --> IndexCallback["CreateIndexV2AckCallback"]
        CallAck --> DropCallback["DropIndexV2AckCallback"]
        CallAck --> AliasCallback["AlterAliasAckCallback"]
    end
```

**Sources:** [internal/rootcoord/root_coord_test.go:135-151]()

### Phase 4: Metadata Persistence (Catalog)

The `rootcoord.Catalog` structure handles low-level storage serialization via Etcd or TiKV using transactions (`kv.TxnKV`) [internal/metastore/kv/rootcoord/kv_catalog.go:44-53]().

```mermaid
graph TB
    subgraph "Persistence Entity Space"
        Catalog["rootcoord.Catalog"] --> Txn["kv.TxnKV"]
        Txn --> BatchSave["batchMultiSaveAndRemove"]
        BatchSave --> KeyBuilder["BuildCollectionKey / BuildFieldKey"]
    end
```

**Sources:** [internal/metastore/kv/rootcoord/kv_catalog.go:44-129]()

## Coordination with Other Components

`RootCoord` interacts with other cluster components via `Broker` (`ServerBroker`) [internal/rootcoord/broker.go:45-68]():
- **QueryCoord**: Invokes `broker.ReleaseCollection` or `broker.ReleasePartitions` to stop serving dropped schemas [internal/rootcoord/broker.go:70-111]().
- **DataCoord**: Invokes `broker.WatchChannels` to configure `vChannels` and schemas for new collections [internal/rootcoord/broker.go:165-186]().
- **Proxy**: Invokes `broker.BroadcastAlteredCollection` to clear client and proxy caches [internal/rootcoord/broker.go:58]().

**Sources:** [internal/rootcoord/broker.go:45-186]()

## Idempotency and Error Handling

DDL tasks handle repeated requests gracefully by defining explicit ignored errors in `meta_table.go`:
- `errIgnoredCreateCollection`: Collection or schema already created [internal/rootcoord/meta_table.go:66]().
- `errIgnoredDropCollection`: Target not found during drop [internal/rootcoord/meta_table.go:68]().
- `errIgnoredAlterAlias`: Alias points to the requested collection already [internal/rootcoord/meta_table.go:63]().

**Sources:** [internal/rootcoord/meta_table.go:62-72]()

## Summary of Key Entities

| Entity / Class | Code Location | Role |
|----------------|---------------|------|
| `rootcoord.Core` | [internal/rootcoord/root_coord.go:132]() | Entry point for coordinator services and state management. |
| `rootcoord.MetaTable` | [internal/rootcoord/meta_table.go:88]() | In-memory validation and metadata routing interface (`IMetaTable`). |
| `rootcoord.Catalog` | [internal/metastore/kv/rootcoord/kv_catalog.go:44]() | KV-backed persistence layer for collection and database metadata. |
| `ServerBroker` | [internal/rootcoord/broker.go:62]() | Cross-component RPC client for interacting with QueryCoord/DataCoord. |

**Sources:** [internal/rootcoord/root_coord.go:132-180](), [internal/rootcoord/meta_table.go:88-126](), [internal/metastore/kv/rootcoord/kv_catalog.go:44-53](), [internal/rootcoord/broker.go:62-68]()

---

