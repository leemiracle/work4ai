<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 4 Data Distribution · fetched 2026-11-19 -->

# Data Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/data-distributor-internals.md](design/data-distributor-internals.md)
- [design/shard-encode-location-metadata.md](design/shard-encode-location-metadata.md)
- [fdbcli/AdvanceVersionCommand.cpp](fdbcli/AdvanceVersionCommand.cpp)
- [fdbcli/AuditStorageCommand.cpp](fdbcli/AuditStorageCommand.cpp)
- [fdbcli/CheckMetadataEncodingCommand.cpp](fdbcli/CheckMetadataEncodingCommand.cpp)
- [fdbcli/DataDistributionCommand.cpp](fdbcli/DataDistributionCommand.cpp)
- [fdbcli/DebugCommands.cpp](fdbcli/DebugCommands.cpp)
- [fdbcli/ExcludeCommand.cpp](fdbcli/ExcludeCommand.cpp)
- [fdbcli/ExpensiveDataCheckCommand.cpp](fdbcli/ExpensiveDataCheckCommand.cpp)
- [fdbcli/GetAuditStatusCommand.cpp](fdbcli/GetAuditStatusCommand.cpp)
- [fdbcli/LocationMetadataCommand.cpp](fdbcli/LocationMetadataCommand.cpp)
- [fdbcli/RangeConfigCommand.cpp](fdbcli/RangeConfigCommand.cpp)
- [fdbcli/SetClassCommand.cpp](fdbcli/SetClassCommand.cpp)
- [fdbcli/Util.cpp](fdbcli/Util.cpp)
- [fdbserver/core/MoveKeys.cpp](fdbserver/core/MoveKeys.cpp)
- [fdbserver/core/ServerKnobs.cpp](fdbserver/core/ServerKnobs.cpp)
- [fdbserver/core/include/fdbserver/core/Knobs.h](fdbserver/core/include/fdbserver/core/Knobs.h)
- [fdbserver/core/include/fdbserver/core/QuietDatabase.h](fdbserver/core/include/fdbserver/core/QuietDatabase.h)
- [fdbserver/datadistributor/DDRelocationQueue.actor.cpp](fdbserver/datadistributor/DDRelocationQueue.actor.cpp)
- [fdbserver/datadistributor/DDRelocationQueue.h](fdbserver/datadistributor/DDRelocationQueue.h)
- [fdbserver/datadistributor/DDTeamCollection.actor.cpp](fdbserver/datadistributor/DDTeamCollection.actor.cpp)
- [fdbserver/datadistributor/DDTxnProcessor.cpp](fdbserver/datadistributor/DDTxnProcessor.cpp)
- [fdbserver/datadistributor/DataDistribution.cpp](fdbserver/datadistributor/DataDistribution.cpp)
- [fdbserver/datadistributor/ExclusionTracker.h](fdbserver/datadistributor/ExclusionTracker.h)
- [fdbserver/datadistributor/MockGlobalState.cpp](fdbserver/datadistributor/MockGlobalState.cpp)
- [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h](fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h)

</details>



Data Distribution (DD) is the subsystem responsible for distributing data across storage servers in FoundationDB. It ensures that data is properly balanced, maintains replication requirements, and handles storage server failures by moving data to maintain redundancy. This system manages the lifetime of storage servers and decides which server is responsible for which key range.

For details on the specific mechanisms, see the child pages:
- [Team Collection](#4.1) — Organization of storage servers into redundancy units.
- [Shard Management](#4.2) — Tracking and splitting/merging of key ranges.
- [Data Movement](#4.3) — Orchestration of data relocation between servers.

## Core Architecture

The Data Distribution system consists of several key components working together to maintain data balance and availability:

Title: Data Distribution Component Interaction
```mermaid
graph TD
    DataDistributor["DataDistributor (fdbserver/datadistributor/DataDistributor.h)"]
    TeamCollection["DDTeamCollection (fdbserver/datadistributor/DDTeamCollection.actor.cpp)"]
    ShardTracker["DDShardTracker (fdbserver/datadistributor/DDShardTracker.actor.cpp)"]
    RelocationQueue["DDRelocationQueue (fdbserver/datadistributor/DDRelocationQueue.actor.cpp)"]
    MoveKeys["MoveKeys (fdbserver/core/MoveKeys.cpp)"]
    DDTxnProcessor["DDTxnProcessor (fdbserver/datadistributor/DDTxnProcessor.cpp)"]
    
    DataDistributor --> TeamCollection
    DataDistributor --> ShardTracker
    DataDistributor --> RelocationQueue
    RelocationQueue --> MoveKeys
    MoveKeys --> DDTxnProcessor
    DDTxnProcessor --> SystemKeys["System Keyspace (\xff/keyServers, \xff/serverKeys)"]

    StorageServers["Storage Servers"]
    MoveKeys -.-> StorageServers
```

**DataDistributor** is the central coordinator that monitors cluster health and orchestrates data movement [fdbserver/datadistributor/DataDistributor.h:38-45]().

**DDTeamCollection** manages the formation and selection of teams of storage servers that host data redundantly [fdbserver/datadistributor/DDTeamCollection.actor.cpp:96-100]().

**DDShardTracker** monitors shard metrics to determine when shards need to be split, merged, or relocated [design/data-distributor-internals.md:19-21]().

**DDRelocationQueue** prioritizes shard movement operations using the `RelocateShard` structure [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-96]().

**MoveKeys** performs the actual data movement and updates the system metadata [fdbserver/core/MoveKeys.cpp:34-37]().

**DDTxnProcessor** provides an abstraction for the Data Distributor to interact with the database, handling system key reads and metadata updates [fdbserver/datadistributor/DDTxnProcessor.cpp:46-50]().

Sources: [fdbserver/datadistributor/DataDistributor.h:38-45](), [fdbserver/datadistributor/DDTeamCollection.actor.cpp:96-100](), [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:77-96](), [fdbserver/core/MoveKeys.cpp:34-37](), [design/data-distributor-internals.md:5-35]()

## Team Management

Teams are groups of storage servers that together form a redundancy unit. FoundationDB maintains both server teams and machine teams to ensure proper fault tolerance across different failure domains.

Title: Team Management Entities
```mermaid
graph TD
    subgraph "Team Management (fdbserver/datadistributor/DDTeamCollection.h)"
        TeamCollection["DDTeamCollection"]
        ServerTeams["TCTeamInfo (Server Teams)"]
        MachineTeams["TCMachineTeamInfo (Machine Teams)"]
        Servers["TCServerInfo (Storage Servers)"]
        Machines["TCMachineInfo (Machine/Rack)"]
        ServerStatusMap["ServerStatusMap"]
        
        TeamCollection --> ServerTeams
        TeamCollection --> MachineTeams
        TeamCollection --> ServerStatusMap
        ServerTeams --> Servers
        MachineTeams --> Machines
        Servers --> Machines
    end
```

### Server Teams
A server team (`TCTeamInfo`) is a group of $k$ servers (where $k$ is the replication factor) that host the same key ranges [design/data-distributor-internals.md:13-14](). A team is healthy if all members are healthy and satisfy the replication policy [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:155-156]().

### Machine Teams
A machine team (`TCMachineTeamInfo`) is a group of $k$ machines. Each server team must reside on a machine team, ensuring that no two servers in a team share the same machine (failure domain) [design/data-distributor-internals.md:15-16]().

For details, see [Team Collection](#4.1).

Sources: [design/data-distributor-internals.md:9-18](), [fdbserver/datadistributor/include/fdbserver/datadistributor/DDTeamCollection.h:140-171]()

## Shard Management and Tracking

A shard is a key range maintained by a server team. The `DDShardTracker` monitors these ranges to ensure they remain within size and traffic limits [design/data-distributor-internals.md:19-20]().

- **Shard Metrics**: The system tracks bytes, read/write bandwidth, and IOPS per shard to detect "hot" shards [fdbserver/core/include/fdbserver/core/Knobs.h:150-160]().
- **Dynamic Bounds**: Shard size boundaries are dynamically calculated based on total database size, governed by knobs like `MIN_SHARD_BYTES` and `MAX_SHARD_BYTES` [fdbserver/core/include/fdbserver/core/Knobs.h:152-165]().

For details, see [Shard Management](#4.2).

Sources: [design/data-distributor-internals.md:19-20](), [fdbserver/core/include/fdbserver/core/Knobs.h:150-165]()

## Data Movement Process

When the system determines a shard must move (due to failure, over-utilization, or maintenance), it enters the `DDRelocationQueue`.

Title: Data Movement Logic Flow
```mermaid
sequenceDiagram
    participant Queue as DDRelocationQueue
    participant Processor as DDTxnProcessor
    participant MK as MoveKeys (fdbserver/core/MoveKeys.cpp)
    participant SK as SystemKeys (\xff/keyServers)

    Queue->>Processor: getSourceServersForRange()
    Processor-->>Queue: Source Server IDs
    Queue->>MK: moveKeys()
    MK->>SK: Update \xff/keyServers (Src/Dest)
    MK->>SK: Update \xff/serverKeys (Assign to Dest)
    Note over MK, SK: Data is copied between SS
    MK->>SK: Update \xff/keyServers (Finalize)
```

### Relocation Priorities
Movement is prioritized by the `DataMovementReason` [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-64]():
1. **TEAM_FAILED**: Highest priority to restore redundancy [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:82-92]().
2. **REBALANCE**: Lower priority movement for disk or read balancing [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-60]().

### MoveKeys Lock
To prevent race conditions between multiple Data Distributors, all metadata changes require holding the `moveKeysLock` (`\xff/moveKeysLock/Owner`) [design/data-distributor-internals.md:31-33]().

For details, see [Data Movement](#4.3).

Sources: [fdbserver/datadistributor/DDRelocationQueue.actor.cpp:51-96](), [fdbserver/core/MoveKeys.cpp:75-81](), [design/data-distributor-internals.md:25-33](), [fdbserver/datadistributor/DDTxnProcessor.cpp:69-72]()

## System Metadata

Data distribution relies on specific system keys to track state:

| Sub-space | Purpose | Code Reference |
|:---|:---|:---|
| `\xff/keyServers/` | Maps key ranges to source and destination server teams. | [design/data-distributor-internals.md:29]() |
| `\xff/serverKeys/` | Records all shards a specific server is responsible for. | [design/data-distributor-internals.md:27]() |
| `\xff/moveKeysLock/` | Distributed lock ensuring only one DD moves data at a time. | [design/data-distributor-internals.md:31]() |
| `\xff/serverList/` | List of all storage servers in the cluster. | [fdbserver/datadistributor/DDTxnProcessor.cpp:105-109]() |

Sources: [design/data-distributor-internals.md:25-35](), [fdbserver/datadistributor/DDTxnProcessor.cpp:105-112]()

---

