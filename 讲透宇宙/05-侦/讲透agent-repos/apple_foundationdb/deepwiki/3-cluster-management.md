<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 3 Cluster Management · fetched 2026-11-19 -->

# Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/cluster_health_metric.md](design/cluster_health_metric.md)
- [documentation/sphinx/source/mr-status-json-schemas.rst.inc](documentation/sphinx/source/mr-status-json-schemas.rst.inc)
- [documentation/sphinx/source/mr-status.rst](documentation/sphinx/source/mr-status.rst)
- [fdbclient/DatabaseConfiguration.cpp](fdbclient/DatabaseConfiguration.cpp)
- [fdbclient/Schemas.cpp](fdbclient/Schemas.cpp)
- [fdbclient/include/fdbclient/DatabaseConfiguration.h](fdbclient/include/fdbclient/DatabaseConfiguration.h)
- [fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h](fdbserver/backupworker/include/fdbserver/backupworker/BackupWorkerRangePartitioned.h)
- [fdbserver/clustercontroller/ClusterController.actor.cpp](fdbserver/clustercontroller/ClusterController.actor.cpp)
- [fdbserver/clustercontroller/ClusterController.h](fdbserver/clustercontroller/ClusterController.h)
- [fdbserver/clustercontroller/ClusterHealthIFactor.cpp](fdbserver/clustercontroller/ClusterHealthIFactor.cpp)
- [fdbserver/clustercontroller/ClusterHealthIFactor.h](fdbserver/clustercontroller/ClusterHealthIFactor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitor.cpp](fdbserver/clustercontroller/ClusterHealthMonitor.cpp)
- [fdbserver/clustercontroller/ClusterHealthMonitor.h](fdbserver/clustercontroller/ClusterHealthMonitor.h)
- [fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp](fdbserver/clustercontroller/ClusterHealthMonitorTesting.cpp)
- [fdbserver/core/LogSystemConfig.cpp](fdbserver/core/LogSystemConfig.cpp)
- [fdbserver/core/include/fdbserver/core/DBCoreState.h](fdbserver/core/include/fdbserver/core/DBCoreState.h)
- [fdbserver/core/include/fdbserver/core/LogSystemConfig.h](fdbserver/core/include/fdbserver/core/LogSystemConfig.h)

</details>



This page describes how FoundationDB manages its cluster, including coordination mechanisms, process registration, role assignment, and health monitoring. This document focuses on the cluster management layer rather than the specific server roles.

## Cluster Management Overview

FoundationDB's cluster management layer is designed to provide high availability and reliability through automated coordination, fault detection, and recovery. The system dynamically assigns roles to processes, monitors health, and handles component failures transparently.

Cluster Management Architecture

```mermaid
graph TD
    subgraph "Cluster_Management"
        CC["ClusterControllerData"]
        DB["ServerDBInfo"]
        CHM["cluster_health::Monitor"]
    end
    
    subgraph "Worker_Processes"
        W1["WorkerInterface"]
        W2["WorkerInterface"]
        W3["WorkerInterface"]
    end
    
    subgraph "Server_Roles"
        M["MasterServer"]
        DD["DataDistributor"]
        RK["Ratekeeper"]
        TL["TLogServer"]
        SS["StorageServer"]
        CP["CommitProxy"]
        GRV["GrvProxy"]
        R["Resolver"]
        CS["ConsistencyScan"]
    end
    
    CC -->|"coordinates"| DB
    CC -->|"runs"| CHM
    CC -->|"monitors"| W1
    CC -->|"monitors"| W2
    CC -->|"monitors"| W3
    
    W1 -->|"can_host"| M
    W1 -->|"can_host"| DD
    W2 -->|"can_host"| TL
    W2 -->|"can_host"| SS
    W3 -->|"can_host"| CP
    W3 -->|"can_host"| GRV
    W3 -->|"can_host"| R
    W3 -->|"can_host"| RK
    W3 -->|"can_host"| CS
```

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:79-113](), [fdbserver/clustercontroller/ClusterController.h:124-147]()

## Cluster Controller

The Cluster Controller (CC) is the central coordination point for the FoundationDB cluster. It is implemented primarily via the `ClusterControllerData` class [fdbserver/clustercontroller/ClusterController.actor.cpp:79-113]().

The CC performs several critical functions:
1. **Worker management**: Tracks all worker processes via the `id_worker` map [fdbserver/clustercontroller/ClusterController.actor.cpp:118-121]().
2. **Role assignment**: Assigns server roles to workers based on their capabilities and `ProcessClass` [fdbserver/clustercontroller/ClusterController.h:38-65]().
3. **Failure detection**: Monitors worker health and initiates recovery when failures occur.
4. **Health Monitoring**: Periodically evaluates cluster factors using the `cluster_health::Monitor` [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:93-105]().

For details, see [Cluster Controller](#3.1).

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:79-154](), [fdbserver/clustercontroller/ClusterHealthMonitor.h:93-105]()

## Worker Processes

Workers are processes that can take on various server roles. When a worker starts, it registers with the CC via a `RegisterWorkerRequest`. The CC tracks these in the `id_worker` map and maintains `WorkerDetails` for each [fdbserver/clustercontroller/ClusterController.h:38-65]().

The CC uses these workers to recruit functional roles. For example, it sets the Ratekeeper and Data Distributor interfaces in the `ServerDBInfo` once they are recruited [fdbserver/clustercontroller/ClusterController.h:161-175]().

For details, see [Worker Processes](#3.2).

Sources: [fdbserver/clustercontroller/ClusterController.h:38-84](), [fdbserver/clustercontroller/ClusterController.h:161-183]()

## Transaction Logs

The Transaction Log (TLog) subsystem ensures mutation durability. The CC monitors TLog health through the `TLogSpaceFactor`, which checks the `QueueDiskBytesAvailable` against `QueueDiskBytesTotal` reported in `TLogMetrics` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129]().

The cluster configuration, managed by `DatabaseConfiguration`, defines parameters like `tLogReplicationFactor` and `tLogPolicy` which dictate how these logs are recruited and distributed [fdbclient/include/fdbclient/DatabaseConfiguration.h:185-194]().

For details, see [Transaction Logs](#3.3).

Sources: [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129](), [fdbclient/include/fdbclient/DatabaseConfiguration.h:185-194]()

## Recovery Process

The recovery process restores the cluster to a functional state after a failure. The CC tracks the progress of recovery via the `RecoveryState` enum, ranging from `INITIALIZING` to `FULLY_RECOVERED` [design/cluster_health_metric.md:103-105]().

The `RecoveryState` factor in the health monitor marks the cluster as having an `OUTAGE` if the state is below `ACCEPTING_COMMITS` [design/cluster_health_metric.md:103-105](). The CC updates these inputs in `updateClusterHealthMonitorInputs()` [fdbserver/clustercontroller/ClusterController.actor.cpp:115-153]().

For details, see [Recovery Process](#3.4).

Sources: [fdbserver/clustercontroller/ClusterController.actor.cpp:115-153](), [design/cluster_health_metric.md:94-106]()

## Configuration Database

Cluster-wide settings are managed through the `DatabaseConfiguration` class [fdbclient/include/fdbclient/DatabaseConfiguration.h:103-220](). This configuration includes counts for proxies, resolvers, and logs, as well as replication policies [fdbclient/DatabaseConfiguration.cpp:35-59]().

The CC uses this configuration to determine if a storage team having only one replica left should be treated as a critical health event [fdbserver/clustercontroller/ClusterController.actor.cpp:75-77]().

For details, see [Configuration Database](#3.5).

Sources: [fdbclient/include/fdbclient/DatabaseConfiguration.h:103-220](), [fdbclient/DatabaseConfiguration.cpp:35-59](), [fdbserver/clustercontroller/ClusterController.actor.cpp:75-77]()

## Cluster Health Monitoring

The `cluster_health::Monitor` periodically evaluates a fixed set of health factors [design/cluster_health_metric.md:1-5]().

| Factor | Description | Source Code |
| :--- | :--- | :--- |
| `StorageSpace` | Monitors `KvstoreBytesAvailable` ratio | `StorageSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-106]() |
| `TLogSpace` | Monitors `QueueDiskBytesAvailable` ratio | `TLogSpaceFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:108-129]() |
| `StorageReplication` | Checks for teams with 0 or 1 replicas left | `StorageReplicationFactor` [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:131-174]() |
| `RkThrottling` | Monitors `TPSLimit / ReleasedTPS` ratio | `RkThrottling` [design/cluster_health_metric.md:120-141]() |

The monitor assigns health levels ranging from `HEALTHY` (100) to `OUTAGE` (0) [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:105-122]().

Sources: [fdbserver/clustercontroller/ClusterHealthMonitor.cpp:105-122](), [fdbserver/clustercontroller/ClusterHealthIFactor.cpp:85-174](), [design/cluster_health_metric.md:19-40]()

## Status and Metrics

FoundationDB provides a machine-readable status in JSON format, typically accessed via the `\xff\xff/status/json` special key [documentation/sphinx/source/mr-status.rst:23-27](). The schema for this status is defined in `fdbclient/Schemas.cpp` and includes detailed information about processes, roles, and cluster-wide metrics like the storage wiggler state [fdbclient/Schemas.cpp:24-65]().

Sources: [documentation/sphinx/source/mr-status.rst:23-27](), [fdbclient/Schemas.cpp:24-142]()

---

