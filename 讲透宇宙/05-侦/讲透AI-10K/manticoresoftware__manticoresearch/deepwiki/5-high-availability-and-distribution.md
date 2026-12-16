<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 5 High Availability and Distribution · fetched 2026-11-19 -->

# High Availability and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/daemon/minimize_aggr_result.cpp](src/daemon/minimize_aggr_result.cpp)
- [src/mini_timer.cpp](src/mini_timer.cpp)
- [src/mini_timer.h](src/mini_timer.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdfields.cpp](src/searchdfields.cpp)
- [src/searchdha.cpp](src/searchdha.cpp)
- [src/searchdha.h](src/searchdha.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdtask.cpp](src/searchdtask.cpp)
- [src/searchdtask.h](src/searchdtask.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



This page provides a high-level overview of the mechanisms Manticore Search uses for clustering, replication, distributed search, and fault tolerance. Manticore employs a multi-master replication architecture powered by the Galera library, alongside a sophisticated distributed search system for horizontal scaling.

## Architecture Overview

Manticore Search high availability is built on two primary pillars:
1.  **Synchronous Replication**: Using the Galera library to ensure data consistency across multiple nodes in a cluster.
2.  **Distributed Search**: Using "agents" to parallelize queries across multiple physical servers or local shards.

### Component Interaction Diagram

The following diagram illustrates how the replication logic (`ReplicationCluster_t`) interacts with the networking layer and the underlying Galera provider.

```mermaid
graph TD
    subgraph "searchd process"
        API["SQL/HTTP/Binary Handlers"]
        Dist["MultiAgentDesc_c (Distributed)"]
        Repl["ReplicationCluster_t"]
        Binlog["ClusterBinlogData_c"]
        Monitor["CommitMonitor_c"]
    end

    subgraph "External/Library"
        Galera["Wsrep::Provider_i (Galera)"]
        Remote["Remote Agents/Nodes"]
    end

    API --> Dist
    API --> Repl
    Repl --> Galera
    Repl --> Binlog
    Repl --> Monitor
    Dist --> Remote
    Galera <--> Remote
```

Sources:
- [src/searchdreplication.cpp:67-75]()
- [src/searchdha.h:68-74]()
- [src/searchdaemon.h:188-198]()

## Replication with Galera

Manticore uses virtually synchronous replication. Every write operation (INSERT, REPLACE, DELETE, UPDATE) is replicated to all nodes in the cluster before being committed locally.

*   **Writeset Replication**: Changes are bundled into "writesets" and broadcast via the `Wsrep::Provider_i` interface [src/searchdreplication.cpp:71-72]().
*   **State Machine**: The `ReplicationCluster_t` class manages node states such as `SYNCED` and `DONOR` [src/searchdreplication.cpp:58-61]() and provides methods to wait for specific cluster states [src/searchdreplication.cpp:118-120]().
*   **State Snapshot Transfer (SST)**: When a new node joins, it receives a full data copy from a donor node via the `DonateSST` callback [src/searchdreplication.cpp:210-210]().

For details, see [Replication with Galera](#5.1).

## Cluster Management

Clusters in Manticore are dynamic entities defined by a name and a set of participating nodes.

*   **Configuration**: Clusters and their member tables are tracked in `ClusterDesc_t` [src/searchdreplication.cpp:102-112]().
*   **Node Discovery**: Nodes communicate using a `gcomm://` prefix to establish group communication [src/searchdreplication.cpp:51-51]().
*   **Dynamic Operations**: The system handles user requests for joining clusters and updates group views via `ChangeView` [src/searchdreplication.cpp:205-205]().

For details, see [Cluster Management](#5.2).

## Distributed Search and Agent Selection

Distributed search allows a single query to be executed across multiple "agents" (remote nodes or local tables).

*   **HA Strategies**: When multiple mirrors of a shard exist, Manticore uses strategies like `HA_RANDOM`, `HA_ROUNDROBIN`, `HA_AVOIDDEAD`, and `HA_AVOIDERRORS` to select the best agent [src/searchdha.h:102-110]().
*   **Health Tracking**: `HostDashboard_t` maintains real-time metrics on agent performance, such as query timeouts, connection failures, and network errors [src/searchdha.h:78-90]().
*   **Connection Pooling**: To reduce latency, `PersistentConnectionsPool_c` manages a pool of reusable sockets for remote agents [src/searchdha.cpp:155-160]().

For details, see [Distributed Search and Agent Selection](#5.3).

## Table Sharding

Manticore supports horizontal data partitioning across multiple nodes or local tables.

*   **Shard Table Type**: Tables can be defined with `type = shard` to enable automatic distribution [src/searchdaemon.cpp:275-275]().
*   **Remote Fetching**: The system utilizes `SEARCHD_COMMAND_GETFIELD` to retrieve specific document data from remote shards during query finalization [src/searchdfields.cpp:192-202]().

For details, see [Table Sharding](#5.4).

## Backup and Recovery

Fault tolerance is complemented by mechanisms to protect against data loss and facilitate recovery.

*   **Replication Binlog**: The `ClusterBinlogData_c` structure helps track replication progress and recovery points [src/searchdreplication.cpp:67-67]().
*   **SST Monitoring**: During cluster synchronization, the `SstProgress_i` interface tracks the status of data transfers [src/searchdreplication.cpp:95-95]().
*   **Error Reporting**: The cluster logic captures and reports errors during replication operations through a thread-safe `m_sError` builder [src/searchdreplication.cpp:92-93]().

For details, see [Backup and Recovery](#5.5).

## Code Entity Mapping

This diagram maps high-level HA concepts to the specific C++ classes and files that implement them.

```mermaid
classDiagram
    class "Replication Logic" {
        ReplicationCluster_t
        searchdreplication.cpp
    }
    class "Distributed HA" {
        HostDashboard_t
        PersistentConnectionsPool_c
        searchdha.cpp
    }
    class "Remote Data Fetching" {
        RemoteFieldsAnswer_t
        GetFieldRequestBuilder_t
        searchdfields.cpp
    }
    class "Network Loop" {
        CSphNetLoop
        networking_daemon.cpp
    }

    "Replication Logic" -- "Network Loop" : uses for I/O
    "Distributed HA" -- "Network Loop" : registers actions
    "Remote Data Fetching" -- "Distributed HA" : provides metrics to
```

Sources:
- [src/searchdreplication.cpp:67-112]()
- [src/searchdha.cpp:80-90]()
- [src/searchdfields.cpp:51-66]()
- [src/networking_daemon.cpp:108-111]()

---

