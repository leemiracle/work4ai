<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 5 Distributed Coordination · fetched 2026-11-28 -->

# Distributed Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/cnservice/server.go](pkg/cnservice/server.go)
- [pkg/cnservice/server_heartbeat.go](pkg/cnservice/server_heartbeat.go)
- [pkg/cnservice/server_task.go](pkg/cnservice/server_task.go)
- [pkg/cnservice/types.go](pkg/cnservice/types.go)
- [pkg/frontend/test/txn_mock.go](pkg/frontend/test/txn_mock.go)
- [pkg/hakeeper/rsm.go](pkg/hakeeper/rsm.go)
- [pkg/hakeeper/rsm_test.go](pkg/hakeeper/rsm_test.go)
- [pkg/logservice/client.go](pkg/logservice/client.go)
- [pkg/logservice/client_test.go](pkg/logservice/client_test.go)
- [pkg/logservice/config.go](pkg/logservice/config.go)
- [pkg/logservice/config_test.go](pkg/logservice/config_test.go)
- [pkg/logservice/hakeeper_client.go](pkg/logservice/hakeeper_client.go)
- [pkg/logservice/hakeeper_client_test.go](pkg/logservice/hakeeper_client_test.go)
- [pkg/logservice/service.go](pkg/logservice/service.go)
- [pkg/logservice/service_bootstrap.go](pkg/logservice/service_bootstrap.go)
- [pkg/logservice/service_bootstrap_test.go](pkg/logservice/service_bootstrap_test.go)
- [pkg/logservice/service_commands.go](pkg/logservice/service_commands.go)
- [pkg/logservice/service_commands_test.go](pkg/logservice/service_commands_test.go)
- [pkg/logservice/service_test.go](pkg/logservice/service_test.go)
- [pkg/logservice/shardinfo.go](pkg/logservice/shardinfo.go)
- [pkg/logservice/shardinfo_test.go](pkg/logservice/shardinfo_test.go)
- [pkg/logservice/store.go](pkg/logservice/store.go)
- [pkg/logservice/store_hakeeper_check.go](pkg/logservice/store_hakeeper_check.go)
- [pkg/logservice/store_hakeeper_check_test.go](pkg/logservice/store_hakeeper_check_test.go)
- [pkg/logservice/store_test.go](pkg/logservice/store_test.go)
- [pkg/logservice/testclient.go](pkg/logservice/testclient.go)
- [pkg/logservice/zombie_repro_test.go](pkg/logservice/zombie_repro_test.go)
- [pkg/pb/logservice/logservice.go](pkg/pb/logservice/logservice.go)
- [pkg/pb/logservice/logservice.pb.go](pkg/pb/logservice/logservice.pb.go)
- [pkg/pb/logservice/logservice_test.go](pkg/pb/logservice/logservice_test.go)
- [pkg/proxy/bootstrap.go](pkg/proxy/bootstrap.go)
- [pkg/proxy/bootstrap_test.go](pkg/proxy/bootstrap_test.go)
- [pkg/proxy/server.go](pkg/proxy/server.go)
- [pkg/sql/compile/compileService.go](pkg/sql/compile/compileService.go)
- [pkg/sql/compile/reuse.go](pkg/sql/compile/reuse.go)
- [pkg/txn/client/client.go](pkg/txn/client/client.go)
- [pkg/txn/client/client_test.go](pkg/txn/client/client_test.go)
- [pkg/txn/client/operator.go](pkg/txn/client/operator.go)
- [pkg/txn/client/operator_test.go](pkg/txn/client/operator_test.go)
- [pkg/txn/client/types.go](pkg/txn/client/types.go)
- [pkg/util/metric/v2/logservice.go](pkg/util/metric/v2/logservice.go)
- [pkg/vm/engine/entire_engine.go](pkg/vm/engine/entire_engine.go)
- [pkg/vm/engine/entire_engine_test.go](pkg/vm/engine/entire_engine_test.go)
- [proto/logservice.proto](proto/logservice.proto)

</details>



## Purpose and Scope

This page provides an overview of MatrixOne's distributed coordination mechanisms, which enable multiple CN (Compute Node), TN (Transaction Node), and LOG service nodes to operate as a coherent cluster. The coordination system maintains cluster state, provides globally consistent timestamps, detects node failures, schedules remedial actions, and ensures high availability.

Key coordination components covered:
- **Log Service**: Raft-based replicated log storage (detailed in [Log Service and HAKeeper](#5.1))
- **HAKeeper**: Replicated state machine for cluster management (detailed in [Log Service and HAKeeper](#5.1))
- **Timestamp Oracle (TSO)**: Provides monotonically increasing timestamps (detailed in [Log Service and HAKeeper](#5.1))
- **CN Service Orchestration**: Task management and heartbeat mechanisms (detailed in [CN Service Orchestration](#5.2))
- **RPC Framework (morpc)**: The communication layer for all inter-service coordination (detailed in [RPC Framework (morpc)](#5.3))

For details on transaction processing and storage engine coordination, see page 4 (Storage and Transaction Management).

Sources: [pkg/logservice/service.go:62-95](), [pkg/cnservice/server.go:76-88]()

## Architecture Overview

MatrixOne uses a centralized coordination architecture where the Log Service acts as the coordination hub. The coordination system is built on:

1. **Log Service** - Raft-based replicated log storage and RPC endpoint.
2. **HAKeeper** - Replicated state machine running in a special Raft shard (ShardID=0).
3. **Timestamp Oracle (TSO)** - Global timestamp allocation within HAKeeper.
4. **Heartbeat Protocol** - Periodic health checks and command distribution via `CNStoreHeartbeat`, `TNStoreHeartbeat`, and `LogStoreHeartbeat`.
5. **Task Service** - Background job scheduling and execution managed by `taskservice.TaskService`.

### Service Types and Coordination

MatrixOne deploys three service types from a single binary, configured via the `mo-service` entry point.

| Service Type | Primary Role | Key Coordination Tasks |
|--------------|--------------|------------------------|
| **LOG** | Coordination hub, WAL storage | Runs HAKeeper, TSO, manages Raft shards via `dragonboat.NodeHost` |
| **TN** | Transaction processing, storage | Sends heartbeats, executes schedule commands, writes WAL to Log Service |
| **CN** | Query execution, frontend | Sends heartbeats, runs `TaskRunner`, requests timestamps from TSO |

### Coordination Architecture Diagram
This diagram bridges the conceptual coordination flow to the specific code entities responsible for cluster state.

```mermaid
graph TB
    subgraph "CN Service Node"
        CN["cnservice.Service"]
        CNHB["heartbeat worker<br/>(server_heartbeat.go)"]
        CNClient["CNHAKeeperClient"]
        CNTask["taskservice.TaskRunner"]
    end
    
    subgraph "Log Service Cluster (Raft)"
        LogSvc["logservice.Service"]
        LogStore["logservice.store"]
        NH["dragonboat.NodeHost"]
        
        subgraph "HAKeeper Shard (ID: 0)"
            RSM["hakeeper.stateMachine"]
            TSO["allocateID (TSO)"]
            Coord["checkers.Coordinator"]
            Sched["task.Scheduler"]
        end
        
        LogSvc --> LogStore
        LogStore --> NH
        NH --> RSM
        RSM --> TSO
        RSM --> Coord
        RSM --> Sched
    end
    
    subgraph "TN Service Node"
        TN["tnservice.Service"]
        TNClient["TNHAKeeperClient"]
    end

    CNHB --> CNClient
    CNClient -.->|"Heartbeat + Command Request"| LogSvc
    TNClient -.->|"Heartbeat + Command Request"| LogSvc
    LogSvc -.->|"CommandBatch"| CNClient
    LogSvc -.->|"CommandBatch"| TNClient
    
    CNTask -.->|"Fetch Tasks"| Sched
```
Sources: [pkg/logservice/service.go:67-95](), [pkg/logservice/store.go:132-164](), [pkg/cnservice/server.go:153-180](), [pkg/hakeeper/rsm.go:66-85]()

## Coordination Components

### Log Service and HAKeeper
The Log Service runs on dedicated LOG nodes and serves as the coordination hub. It uses `dragonboat` for Raft consensus [pkg/logservice/store.go:70-117](). The HAKeeper state machine maintains the source of truth for the cluster topology, including the health status of all nodes and the mapping of shards to replicas.

For details, see [Log Service and HAKeeper](#5.1).

### Timestamp Oracle (TSO)
The TSO is embedded within the HAKeeper state machine. It provides monotonically increasing timestamps by managing a persistent high-water mark in the Raft log. Clients request timestamps via the `TsoUpdateRequest` method [pkg/pb/logservice/logservice.proto:92-124]().

### CN Service Orchestration
CN nodes are dynamic and stateless. They coordinate via a heartbeat mechanism [pkg/cnservice/server_heartbeat.go:1-50]() that reports their current workload and health to HAKeeper. In return, HAKeeper sends `CommandBatch` instructions, such as starting or stopping background tasks managed by the `TaskService` [pkg/cnservice/types.go:79-92]().

For details, see [CN Service Orchestration](#5.2).

### RPC Framework (morpc)
MatrixOne uses a custom RPC framework called `morpc` for all inter-service communication. It supports message multiplexing, stream-based communication, and pluggable codecs [pkg/common/morpc/types.go:1-100](). The `txn/rpc` layer builds upon `morpc` to provide transaction-specific communication between CN and TN nodes.

For details, see [RPC Framework (morpc)](#5.3).

## Heartbeat and Failure Recovery

The heartbeat protocol is the primary mechanism for failure detection.

### Heartbeat Flow
1. **Reporting**: Nodes send periodic heartbeats containing their `UUID`, `Tick` count, and current state (e.g., `metadata.CNStore`).
2. **Processing**: The Log Service proposes these heartbeats to the HAKeeper Raft shard.
3. **Analysis**: The HAKeeper `Coordinator` [pkg/logservice/store.go:186-190]() compares the node's last tick against the global tick.
4. **Action**: If a node exceeds the `LogStoreTimeout` or `CNStoreTimeout` [pkg/logservice/config.go:145-160](), it is marked as dead, and HAKeeper generates commands to migrate its replicas or tasks.

### Code Entity Space: Heartbeat Components
```mermaid
classDiagram
    class CNHAKeeperClient {
        <<interface>>
        SendCNHeartbeat(ctx, hb)
    }
    class LogStore {
        -nh *dragonboat.NodeHost
        -checker hakeeper.Coordinator
        -alloc hakeeper.IDAllocator
    }
    class stateMachine {
        -ClusterState
        -TsoID
        handleCNHeartbeat()
        handleTNHeartbeat()
    }
    class RPCRequest {
        +Method MethodType
        +CNHeartbeat CNStoreHeartbeat
    }

    CNHAKeeperClient ..> RPCRequest : wraps
    RPCRequest --> LogStore : received by
    LogStore --> stateMachine : proposed to
```
Sources: [pkg/logservice/hakeeper_client.go:185-200](), [pkg/logservice/store.go:132-164](), [pkg/hakeeper/rsm.go:200-250]()

## Cluster Bootstrap and Upgrade
The cluster bootstrap process initializes the HAKeeper and the system catalog. One Log Service node is designated to start the initial HAKeeper replica [pkg/logservice/service_bootstrap.go:1-50](). Once the HAKeeper is running, it coordinates the creation of the first TN shards and the initialization of system tables via the `bootstrap.Service` [pkg/cnservice/types.go:87-87]().

For details, see [Bootstrap and Schema Upgrade](#5.4).

## Configuration Summary
Coordination behavior is tuned via `HAKeeperClientConfig` and Log Service `Config`.

| Parameter | Default | File Reference |
|-----------|---------|----------------|
| `HeartbeatInterval` | 1s | [pkg/logservice/config.go:140]() |
| `CNStoreTimeout` | 30s | [pkg/logservice/config.go:158]() |
| `TNStoreTimeout` | 30s | [pkg/logservice/config.go:157]() |
| `LogStoreTimeout` | 30s | [pkg/logservice/config.go:156]() |

Sources: [pkg/logservice/config.go:140-160](), [pkg/logservice/hakeeper_client.go:38-60]()

---

