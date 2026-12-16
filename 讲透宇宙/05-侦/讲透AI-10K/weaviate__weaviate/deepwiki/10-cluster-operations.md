<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 10 Cluster Operations · fetched 2026-11-19 -->

# Cluster Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/rest/clusterapi/grpc/generated/protocol/file_replication_grpc.pb.go](adapters/handlers/rest/clusterapi/grpc/generated/protocol/file_replication_grpc.pb.go)
- [adapters/repos/db/delete_index_unloaded_test.go](adapters/repos/db/delete_index_unloaded_test.go)
- [cluster/fsm/snapshot.go](cluster/fsm/snapshot.go)
- [cluster/proto/api/message.pb.go](cluster/proto/api/message.pb.go)
- [cluster/proto/api/message.proto](cluster/proto/api/message.proto)
- [cluster/proto/api/message_grpc.pb.go](cluster/proto/api/message_grpc.pb.go)
- [cluster/raft_apply_endpoints.go](cluster/raft_apply_endpoints.go)
- [cluster/raft_query_endpoints.go](cluster/raft_query_endpoints.go)
- [cluster/raft_snapshot_test.go](cluster/raft_snapshot_test.go)
- [cluster/raft_test.go](cluster/raft_test.go)
- [cluster/schema/manager.go](cluster/schema/manager.go)
- [cluster/schema/manager_query.go](cluster/schema/manager_query.go)
- [cluster/schema/manager_query_test.go](cluster/schema/manager_query_test.go)
- [cluster/schema/manager_test.go](cluster/schema/manager_test.go)
- [cluster/schema/meta_class.go](cluster/schema/meta_class.go)
- [cluster/schema/orphan_class_drop_test.go](cluster/schema/orphan_class_drop_test.go)
- [cluster/schema/reader.go](cluster/schema/reader.go)
- [cluster/schema/reader_test.go](cluster/schema/reader_test.go)
- [cluster/schema/reader_with_version.go](cluster/schema/reader_with_version.go)
- [cluster/schema/reload_test.go](cluster/schema/reload_test.go)
- [cluster/schema/schema.go](cluster/schema/schema.go)
- [cluster/schema/schema_test.go](cluster/schema/schema_test.go)
- [cluster/schema/schema_thread_safety_test.go](cluster/schema/schema_thread_safety_test.go)
- [cluster/schema/snapshot.go](cluster/schema/snapshot.go)
- [cluster/schema/versioned_reader.go](cluster/schema/versioned_reader.go)
- [cluster/store.go](cluster/store.go)
- [cluster/store_apply.go](cluster/store_apply.go)
- [cluster/store_query.go](cluster/store_query.go)
- [cluster/store_snapshot.go](cluster/store_snapshot.go)
- [cluster/store_snapshot_test.go](cluster/store_snapshot_test.go)
- [cluster/store_test.go](cluster/store_test.go)
- [test/acceptance/schema/namespace_collection_limit_test.go](test/acceptance/schema/namespace_collection_limit_test.go)
- [usecases/schema/namespace_create_test.go](usecases/schema/namespace_create_test.go)

</details>



Weaviate is a distributed system built to operate reliably across multiple nodes in a cluster. Its cluster operations layer manages the consistency of cluster metadata, routing of data requests, handling of distributed tasks, and coordinating lifecycle operations such as backups, restores, data exports, and usage reporting. This high-level layer ensures strong consistency where needed (via Raft consensus) while enabling scalable distributed reads and writes.

---

## Raft Consensus and Cluster State

At the core of Weaviate's cluster management is the Raft consensus algorithm, implemented using the `hashicorp/raft` library. Raft ensures that cluster-wide metadata — including schema definitions, sharding state, tenant lifecycle, and RBAC permissions — are replicated consistently and sequentially across all nodes.

The `cluster.Store` serves as the Raft Finite State Machine (FSM), applying committed Raft log entries representing state changes. Incoming change requests (like adding a class or updating tenants) are submitted as `ApplyRequest` protobuf messages and executed via the `Store.Execute` method, which serializes the request, validates it, applies coordinator filters, and processes it through Raft for consensus [cluster/store.go:149-180](), [cluster/store_apply.go:30-88]().

Once a command is committed by Raft, the FSM's `Apply` method dispatches the update to appropriate handlers in the system, such as the `SchemaManager` for schema changes or RBAC managers for permissions updates, ensuring local in-memory and persistent state stay synchronized [cluster/store_apply.go:88-121](), [cluster/schema/manager.go:92-110]().

### Raft Flow: From Natural Language to Code Entities

```mermaid
graph TD
    Client["Client Request (e.g. add class)"]
    Execute["Store.Execute(*api.ApplyRequest)"]
    Filter["SchemaManager.PreApplyFilter()"]
    Propose["raft.Raft.Apply(cmdBytes, timeout)"]
    Consensus["Consensus: majority commit"]
    Apply["Store.Apply(*raft.Log)"]
    Dispatch["ApplyRequest.Type Dispatch"]

    subgraph FSM_Apply [FSM Application (cluster/store_apply.go)]
        AddClass["SchemaManager.addClass()"]
        RBAC["rbac.Manager.UpsertRole()"]
        TenantProc["SchemaManager.updateTenantsProcess()"]
    end

    Client --> Execute --> Filter --> Propose --> Consensus --> Apply --> Dispatch
    Dispatch -- "TYPE_ADD_CLASS" --> AddClass --> Indexer["schema.Indexer.AddClass()"]
    Dispatch -- "TYPE_UPSERT_ROLES_PERMISSIONS" --> RBAC
    Dispatch -- "TYPE_TENANT_PROCESS" --> TenantProc
```

For full details, see [Raft Consensus and Cluster State](#10.1).

---

## Shard Routing and Remote Index Operations

Weaviate partitions its data into shards. Sharding metadata—namely which shards exist, their tenant partitions, and replica node distribution—is tracked in-memory by the `metaClass` and the `sharding.State` structures [cluster/schema/meta_class.go:30-38]().

Request routing depends on determining the "owner" node for a given shard. The `metaClass.ShardOwner(shard string)` method returns a node selected from replica candidates, often randomized to balance load. It also exposes replicas for a shard through `ShardReplicas` [cluster/schema/meta_class.go:90-133]().

Routing and source-of-truth shard metadata is continually synchronized cluster-wide via Raft and the cluster APIs, enabling robust remote index operations and forwarding of queries or writes to the right nodes.

| Key Code Entities | Description |
|-------------------|-------------|
| `sharding.State` | Tracks physical shards and their node ownerships |
| `metaClass.ShardOwner()` | Resolves node owner with randomization for load balance |
| `metaClass.ShardReplicas()` | Lists all replicas for a shard |

For details, see [Shard Routing and Remote Index Operations](#10.2).

---

## Distributed Tasks

Weaviate supports long-running, cluster-wide background operations such as tenant freezing/unfreezing, schema reindexing, migrations, and export coordination through a distributed task framework.

This framework includes:

- A central `Manager` to track task definitions and states.
- A `Scheduler` to schedule and dispatch units of work across nodes.
- A pluggable `Provider` pattern for different task types.
- Fine-grained unit progress tracking along with failure and retry semantics.

Raft log entries with types like `TYPE_DISTRIBUTED_TASK_ADD`, `TYPE_DISTRIBUTED_TASK_UPDATE_UNIT_PROGRESS`, and `TYPE_DISTRIBUTED_TASK_MARK_FINALIZED` coordinate task lifecycle in a consistent cluster-wide manner [cluster/proto/api/message.pb.go:86-96]().

For details, see [Distributed Tasks](#10.3).

---

## Backup and Restore

The backup system enables consistent snapshots of data either at the class (collection) level or cluster-wide.

Key components include:

- A coordinator that orchestrates backup scheduling and execution.
- Backupper and restorer modules implementing backup and restore logic.
- Deduplication to optimize storage.
- Backend provider abstractions for storage destinations (e.g., local filesystem, S3, GCS).

During complex operations like tenant offloading, backup also interacts with shard lifecycle and status updates maintained via Raft to guarantee consistent data accessibility [cluster/schema/schema.go:105-135]().

For details, see [Backup and Restore](#10.4).

---

## Data Export

The export subsystem allows exporting Weaviate data to analytical data formats like Parquet and uploading to remote backends.

It implements a distributed two-phase-commit-like protocol:

- The Scheduler acts as coordinator to initiate exports.
- Participant nodes execute export chunks by reading local shards.
- Parquet output modules handle data serialization.
- Support for cloud backends such as S3 and GCS for storage.

Export tasks integrate with the distributed task framework for scheduling, recovery, and monitoring [cluster/proto/api/message.pb.go:86-96]().

For details, see [Data Export](#10.5).

---

## Usage Reporting and Limits

Weaviate collects cluster usage statistics and enforces user-configured limits on objects, shards, backups, tenants, etc.

Before committing tenant additions or other resource expansions, the `SchemaManager` checks these limits and blocks commands if exceeded, returning the standardized `LimitExceededError`. Usage data is reported and aggregated via usage modules for GCS, S3, and local storage backends.

This subsystem ensures cluster resource utilization remains controlled and predictable while providing visibility into overall usage patterns [cluster/store_apply.go:39-42]().

For details, see [Usage Reporting and Limits](#10.6).

---

## Cluster Operations High-Level Component Interaction

```mermaid
graph LR
    subgraph ControlPlane["Control Plane (Raft Consensus)"]
        Store["cluster.Store\n(Raft FSM & Node Lifecycle)"]
        SM["schema.SchemaManager\n(Schema & Tenant Metadata)"]
        FSM["cluster.Service\n(Raft API Endpoints)"]
    end

    subgraph DataPlane["Data Plane (Sharding & Data Nodes)"]
        State["cluster.NodeSelector\n(Decides shard owner nodes)"]
        Indexer["schema.Indexer (DB)\n(Persistent object storage)"]
        Meta["schema.metaClass\n(In-memory shard & tenant mapping)"]
    end

    subgraph ClusterServices["Cluster Services"]
        DTM["distributedtask.Manager\n(Distributed background jobs)"]
        AuthZ["authorization.Controller\n(RBAC management)"]
        Repl["replication.ShardReplicationEngine\n(Data replication and syncing)"]
    end

    Store --> Repl
    Store --> SM
    SM --> Indexer
    Store --> DTM
    Store --> AuthZ
    State -- "Node selection" --> Store
    SM -- "Tracks schema classes & shards" --> Meta
```

---

## Summary of Cluster Message Types

| Category         | Proto Message Type                      | Purpose                                             |
|------------------|---------------------------------------|-----------------------------------------------------|
| **Schema**       | `TYPE_ADD_CLASS`                      | Create new classes / collections                     |
|                  | `TYPE_UPDATE_CLASS`                   | Modify class metadata                                |
|                  | `TYPE_DELETE_CLASS`                   | Remove classes                                      |
| **Tenants**      | `TYPE_ADD_TENANT`                     | Register new tenants (multi-tenancy)                 |
|                  | `TYPE_UPDATE_TENANT`                  | Change tenant status or mapping                      |
| **Replication**  | `TYPE_REPLICATION_REPLICATE`          | Coordinate shard replication and synchronization     |
|                  | `TYPE_REPLICATION_REPLICATE_CANCEL`   | Cancel replication tasks                             |
| **Distributed Tasks** | `TYPE_DISTRIBUTED_TASK_ADD`         | Add new distributed background task                  |
|                  | `TYPE_DISTRIBUTED_TASK_UPDATE_UNIT_PROGRESS` | Track task progress                               |
|                  | `TYPE_DISTRIBUTED_TASK_MARK_FINALIZED`| Mark task completion                                 |
| **Security**     | `TYPE_UPSERT_USER`                    | Manage user API keys and permissions                  |
| **Aliases**      | `TYPE_CREATE_ALIAS`                   | Manage alternative collection names                   |

---

For further technical deep-dives, reference the dedicated child pages linked below:

- [Raft Consensus and Cluster State](#10.1)  
- [Shard Routing and Remote Index Operations](#10.2)  
- [Distributed Tasks](#10.3)  
- [Backup and Restore](#10.4)  
- [Data Export](#10.5)  
- [Usage Reporting and Limits](#10.6)  

---

**Sources:**  
[cluster/store.go:149-180](), [cluster/store_apply.go:30-88](), [cluster/schema/manager.go:90-110](), [cluster/schema/meta_class.go:30-133](), [cluster/proto/api/message.pb.go:25-100](), [cluster/raft_query_endpoints.go:33-195]()

---

