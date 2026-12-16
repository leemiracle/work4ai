<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 7 System Configuration · fetched 2026-11-19 -->

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/KnobValue.cpp](fdbclient/KnobValue.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/FailureMonitor.cpp](fdbrpc/FailureMonitor.cpp)
- [fdbrpc/HealthMonitor.cpp](fdbrpc/HealthMonitor.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [flow/FileTraceLogWriter.cpp](flow/FileTraceLogWriter.cpp)
- [flow/FileTraceLogWriter.h](flow/FileTraceLogWriter.h)
- [flow/JsonTraceLogFormatter.cpp](flow/JsonTraceLogFormatter.cpp)
- [flow/JsonTraceLogFormatter.h](flow/JsonTraceLogFormatter.h)
- [flow/Knobs.cpp](flow/Knobs.cpp)
- [flow/ThreadHelper.cpp](flow/ThreadHelper.cpp)
- [flow/Trace.cpp](flow/Trace.cpp)
- [flow/WipedString.cpp](flow/WipedString.cpp)
- [flow/XmlTraceLogFormatter.cpp](flow/XmlTraceLogFormatter.cpp)
- [flow/XmlTraceLogFormatter.h](flow/XmlTraceLogFormatter.h)
- [flow/include/flow/Knobs.h](flow/include/flow/Knobs.h)
- [flow/include/flow/Trace.h](flow/include/flow/Trace.h)

</details>



This document describes the configuration system in FoundationDB, focusing on the knobs mechanism that controls various behaviors of the database system. It covers how to configure FoundationDB settings, understand their impact, and tune them for different workloads and environments. For information about database cluster configuration, see [Core Architecture](#1.1).

## Overview of Configuration System

FoundationDB uses a "knobs" system for configuration parameters that control various aspects of the database's behavior. These knobs are defined and organized in C++ classes, with two main categories:

- **ServerKnobs**: Control server-side behaviors (storage, transaction processing, data distribution)
- **ClientKnobs**: Control client-side behaviors (transaction retries, timeouts, caching)

The knobs system provides operational flexibility without requiring code changes. Most knobs have carefully tuned default values that work well for common use cases, but they can be adjusted for specific workloads or troubleshooting.

### Configuration Flow Diagram

```mermaid
flowchart TB
    subgraph "Knobs System"
        SK["ServerKnobs"]
        CK["ClientKnobs"]
        FK["FlowKnobs"]
    end
    
    subgraph "Configuration Sources"
        DF["Default Values"]
        CF["Configuration Files"]
        CL["Command Line"]
        DC["Dynamic Config"]
    end
    
    subgraph "Components Using Knobs"
        SS["StorageServer"]
        TL["TLogServer"]
        RK["Ratekeeper"]
        DD["DataDistributor"]
        CP["CommitProxy"]
        BW["BlobWorker"]
        Client["FDB Client"]
        Flow["Flow Library"]
    end
    
    DF --> SK
    DF --> CK
    DF --> FK
    CF --> SK
    CF --> CK
    CF --> FK
    CL --> SK
    CL --> CK
    CL --> FK
    DC --> SK
    DC --> CK
    DC --> FK
    
    SK --> SS
    SK --> TL
    SK --> RK
    SK --> DD
    SK --> CP
    SK --> BW
    CK --> Client
    FK --> Flow
    FK --> Client
    FK --> SS
    FK --> TL
    FK --> RK
    FK --> DD
    FK --> CP
    FK --> BW
```

Sources: [fdbclient/include/fdbclient/Knobs.h](), [fdbclient/ClientKnobs.cpp](), [flow/Knobs.cpp]()

## Knob Structure and Organization

Knobs are organized into categories based on the components they affect. The knobs are defined as member variables in their respective classes (`FlowKnobs`, `ClientKnobs`, and `ServerKnobs`).

### Flow Knobs

`FlowKnobs` contain parameters related to the core `flow` library, which provides asynchronous programming primitives and utilities used throughout FoundationDB. These knobs affect fundamental behaviors like networking, tracing, and memory management.

```mermaid
classDiagram
    class FlowKnobs {
        +int AUTOMATIC_TRACE_DUMP
        +double PREVENT_FAST_SPIN_DELAY
        +bool ENABLE_COORDINATOR_DNS_CACHE
        +double TRACING_SAMPLE_RATE
        +std::string METRICS_DATA_MODEL
        +double CONNECTION_MONITOR_LOOP_TIME
        +double CONNECTION_ID_TIMEOUT
        +bool AUDIT_LOGGING_ENABLED
        +int64_t PAGE_CACHE_4K
        +initialize(Randomize, IsSimulated)
    }
```

Sources: [flow/include/flow/Knobs.h:98-239]()

### Client Knobs

The `ClientKnobs` class contains configuration parameters primarily affecting the FoundationDB client library. These include settings for transaction retries, timeouts, caching, and interactions with proxies.

```mermaid
classDiagram
    class ClientKnobs {
        +int TOO_MANY
        +double SYSTEM_MONITOR_INTERVAL
        +double FAILURE_MAX_DELAY
        +double COORDINATOR_RECONNECTION_DELAY
        +int MAX_COMMIT_PROXY_CONNECTIONS
        +double WRONG_SHARD_SERVER_DELAY
        +int TRANSACTION_SIZE_LIMIT
        +int KRM_GET_RANGE_LIMIT
        +int DEFAULT_MAX_OUTSTANDING_WATCHES
        +int64_t VERSIONS_PER_SECOND
        +int BACKUP_LOCAL_FILE_WRITE_BLOCK
        +initialize(Randomize, IsSimulated)
    }
```

Sources: [fdbclient/include/fdbclient/Knobs.h:38-200]()

### Server Knobs

The `ServerKnobs` class contains hundreds of configuration parameters organized by functional area, affecting server-side components like storage servers, transaction logs, and data distribution.

```mermaid
classDiagram
    class ServerKnobs {
        +bool ALLOW_DANGEROUS_KNOBS
        +int64_t VERSIONS_PER_SECOND
        +int64_t MAX_VERSIONS_IN_FLIGHT
        +double TLOG_TIMEOUT
        +int DESIRED_TOTAL_BYTES
        +double HEALTH_POLL_TIME
        +int ROCKSDB_BACKGROUND_PARALLELISM
        +int STORAGE_SERVER_REBOOT_ON_IO_TIMEOUT
        +init(...)
        +initialize(Randomize, ClientKnobs*, IsSimulated)
    }
```

Sources: [fdbclient/include/fdbclient/ServerKnobs.h]()

### Key Knob Categories

ServerKnobs are organized into the following primary categories:

| Category | Purpose | Example Knobs |
|----------|---------|---------------|
| Versioning | Controls version management and transaction lifetimes | `VERSIONS_PER_SECOND`, `MAX_VERSIONS_IN_FLIGHT` |
| TLogs | Configuration for Transaction Logs | `TLOG_TIMEOUT`, `TARGET_BYTES_PER_TLOG` |
| Storage | Parameters for storage servers and engines | `STORAGE_SERVER_REBOOT_ON_IO_TIMEOUT`, `TARGET_BYTES_PER_STORAGE_SERVER` |
| Data Distribution | Controls shard management and data movement | `SHARD_BYTES_PER_SQRT_BYTES`, `DD_MOVE_KEYS_PARALLELISM` |
| RocksDB | Specific settings for the RocksDB storage engine | `ROCKSDB_BACKGROUND_PARALLELISM`, `ROCKSDB_MEMTABLE_BYTES` |
| Ratekeeper | Performance limiting and throttling | `TARGET_BYTES_PER_STORAGE_SERVER`, `SPRING_BYTES_STORAGE_SERVER` |
| Backup & Restore | Controls for backup and restore operations | `BACKUP_TASKS_PER_AGENT`, `RESTORE_WRITE_CONCURRENCY` |

Here's an example of some version management knobs:

```
VERSIONS_PER_SECOND                 1e6
MAX_VERSIONS_IN_FLIGHT              100 * VERSIONS_PER_SECOND
MAX_READ_TRANSACTION_LIFE_VERSIONS  5 * VERSIONS_PER_SECOND
MAX_WRITE_TRANSACTION_LIFE_VERSIONS 5 * VERSIONS_PER_SECOND
```

Sources: [fdbclient/ServerKnobs.cpp](), [fdbserver/Ratekeeper.actor.cpp]()

## Configuration Initialization

Knobs are initialized with default values when the system starts. The initialization process can be customized based on:

1.  **Environment**: Different values for production vs. simulation
2.  **Randomization**: Values can be randomized for testing (BUGGIFY)
3.  **Dependencies**: Some knobs derive their values from other knobs

### Knob Initialization Sequence

```mermaid
sequenceDiagram
    participant Process as "FDB Process"
    participant FK as "FlowKnobs"
    participant CK as "ClientKnobs"
    participant SK as "ServerKnobs"
    participant Random as "Randomization (BUGGIFY)"
    
    Process->>FK: Create FlowKnobs
    FK->>FK: initialize(randomize, isSimulated)
    FK->>Random: Randomize if enabled
    Random-->>FK: Randomized values
    FK-->>Process: Initialized FlowKnobs
    
    Process->>CK: Create ClientKnobs
    CK->>CK: initialize(randomize, isSimulated)
    CK->>Random: Randomize if enabled
    Random-->>CK: Randomized values
    CK-->>Process: Initialized ClientKnobs
    
    Process->>SK: Create ServerKnobs
    SK->>SK: initialize(randomize, clientKnobs, isSimulated)
    SK->>Random: Randomize if enabled
    Random-->>SK: Randomized values
    SK->>CK: Get dependent values
    CK-->>SK: Client knob values
    SK->>SK: Compute derived values
    SK-->>Process: Initialized ServerKnobs
```

The initialization process includes setting default values, applying any command-line overrides, and computing derived values. For testing purposes, the BUGGIFY system can randomize certain knobs to stress-test edge cases. The `INIT_KNOB` macro is used to initialize knobs and register them with the `Knobs` base class for runtime access and modification [flow/include/flow/Knobs.h:35]().

Sources: [fdbclient/ClientKnobs.cpp:39-40](), [fdbclient/ServerKnobs.cpp](), [flow/Knobs.cpp:34-35](), [flow/include/flow/Knobs.h:35]()

## Key Configuration Areas

### Storage Engine Configuration

FoundationDB supports multiple storage engines, with RocksDB being the primary one. RocksDB configuration includes:

1.  **Memory Management**: Cache sizes, memtable limits
2.  **Disk I/O**: Compression, file sizes, block settings
3.  **Performance**: Background threads, compaction settings
4.  **Throttling**: Write rate limiters, stall conditions

#### RocksDB Configuration Knobs

| Knob | Default Value | Purpose |
|------|---------------|---------|
| `ROCKSDB_BACKGROUND_PARALLELISM` | 2 | Number of background threads for compaction |
| `ROCKSDB_PREFIX_LEN` | 6 | Prefix length for prefix-based seeks |
| `ROCKSDB_MEMTABLE_BYTES` | 64MB | Size of in-memory write buffer |
| `ROCKSDB_BLOCK_CACHE_SIZE` | 256MB | Size of block cache for read operations |

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp](), [fdbserver/KeyValueStoreShardedRocksDB.actor.cpp]()

### Data Distribution Configuration

Data distribution knobs control how data is distributed across storage servers:

1.  **Shard Management**: Size limits, splitting/merging criteria
2.  **Team Formation**: Team size, redundancy
3.  **Load Balancing**: How data is moved based on server load
4.  **Physical Shard Movement**: Controls for moving physical data

### Data Distribution Flow

```mermaid
flowchart LR
    subgraph "Data Distribution Knobs"
        SHARD_BYTES["SHARD_BYTES_PER_SQRT_BYTES"]
        MIN_SHARD["MIN_SHARD_BYTES"]
        MAX_SHARD["MAX_SHARD_BYTES"]
        TEAMS["DESIRED_TEAMS_PER_SERVER"]
        MOVE_KEYS["DD_MOVE_KEYS_PARALLELISM"]
    end
    
    subgraph "DataDistributor"
        SPLIT["ShardTracker::split"]
        MERGE["ShardTracker::merge"]
        MOVE["MoveKeys"]
        TEAMS_FORM["TeamCollection::addTeam"]
    end
    
    SHARD_BYTES --> SPLIT
    MIN_SHARD --> MERGE
    MAX_SHARD --> SPLIT
    TEAMS --> TEAMS_FORM
    MOVE_KEYS --> MOVE
```

Sources: [fdbclient/ServerKnobs.cpp](), [fdbserver/DataDistribution.actor.cpp]()

### Performance Tuning and Rate Limiting

The Ratekeeper component uses knobs to control system performance:

1.  **Transaction Rate Limiting**: Controls how many transactions are allowed
2.  **Storage Queue Limits**: Prevents storage servers from being overwhelmed
3.  **Priority Management**: Controls resource allocation between operations

#### Ratekeeper Configuration

| Knob | Purpose | Impact |
|------|---------|--------|
| `TARGET_BYTES_PER_STORAGE_SERVER` | Target queue size for storage servers | Controls when to throttle transactions |
| `SPRING_BYTES_STORAGE_SERVER` | Buffer below target before throttling stops | Prevents oscillation in throttling |
| `TARGET_BYTES_PER_TLOG` | Target queue size for transaction logs | Controls when to throttle transactions |
| `MAX_TL_SS_VERSION_DIFFERENCE` | Maximum version lag between TLogs and storage | Prevents storage from falling too far behind |

Sources: [fdbserver/Ratekeeper.actor.cpp:508-524]()

### Checkpoint and Restore Configuration

Controls for backup, checkpoint, and restore operations:

1.  **Checkpoint Format**: Controls how checkpoints are created/stored
2.  **Restore Scheduling**: Controls parallelism during restores
3.  **Backup Containers**: Settings for backup storage

The `BackupContainer` and `BackupContainerFileSystem` classes manage how backup data is stored and accessed, with various knobs controlling aspects like write chunk sizes and concurrency. For details, see [Backup and Restore](#5.5).

Sources: [fdbserver/RocksDBCheckpointUtils.actor.cpp](), [fdbserver/RestoreWorker.actor.cpp](), [fdbclient/BackupContainer.h:47-65](), [fdbclient/BackupContainer.cpp:51-58](), [fdbclient/include/fdbclient/BackupContainerFileSystem.h:69-70]()

## Configuration Tunables for Common Scenarios

### Memory-Constrained Environments

For systems with limited memory:
- Reduce `ROCKSDB_BLOCK_CACHE_SIZE`
- Lower `ROCKSDB_MEMTABLE_BYTES`
- Reduce `MAX_OUTSTANDING_WATCHES` if not heavily using watches

### High-Performance Workloads

For high-throughput systems:
- Increase `ROCKSDB_BACKGROUND_PARALLELISM`
- Consider increasing `MAX_WRITE_BUFFER_NUMBER`
- Adjust `VERSIONS_PER_SECOND` for high transaction rates

### Large Datasets

For extremely large databases:
- Adjust `SHARD_BYTES_PER_SQRT_BYTES` to control shard sizes
- Increase `MAX_DATA_DISTRIBUTION_TEAM_SIZE` for better balancing
- Consider `PERPETUAL_WIGGLE_DELAY` settings for ongoing maintenance

## Testing and Simulation

The knobs system has special features for testing and simulation:

1.  **BUGGIFY**: Randomize values to find edge case bugs. This is often enabled when `randomize` is true during knob initialization [flow/Knobs.cpp:56]().
2.  **IsSimulated**: Different defaults for simulation vs. production. Many knobs have conditional initializations based on `isSimulated` [flow/Knobs.cpp:109]().
3.  **Deterministic randomization**: For reproducible tests.

```
if (randomize && BUGGIFY) MAX_READ_TRANSACTION_LIFE_VERSIONS = VERSIONS_PER_SECOND;
```

Sources: [fdbclient/ServerKnobs.cpp:46-47](), [flow/Knobs.cpp:56](), [flow/Knobs.cpp:109]()

## Platform-Specific Considerations

Some configuration settings are platform-specific:

1.  **Linux-specific**: Direct I/O settings, file system configurations
2.  **Windows-specific**: Memory management, I/O completion ports
3.  **macOS-specific**: File system differences

For example, some RocksDB settings are configured differently based on platform:

```
options.use_direct_reads = SERVER_KNOBS->ROCKSDB_USE_DIRECT_READS; // Linux-specific
```

Sources: [fdbserver/KeyValueStoreRocksDB.actor.cpp:276]()

## Runtime Configuration Changes

While most knobs are set at startup, some can be changed at runtime:

1.  **Configuration Database**: Some settings can be changed via special keys.
2.  **Hot Reloadable**: Some settings can be changed without restart.
3.  **Requires Restart**: Some fundamental settings require process restart.

The `Knobs` base class provides methods like `setKnob` and `parseKnobValue` to facilitate runtime modification of configuration parameters [flow/include/flow/Knobs.h:67-84]().

Sources: [fdbserver/Ratekeeper.actor.cpp:80-90](), [flow/include/flow/Knobs.h:67-84]()

## Best Practices

1.  **Minimal Changes**: Only modify knobs when necessary and understand their impact.
2.  **Testing**: Test configuration changes in non-production environments first.
3.  **Documentation**: Document all non-default settings for operational clarity.
4.  **Monitoring**: Monitor system behavior after configuration changes.
5.  **Incremental Changes**: Make incremental rather than sweeping changes.

## Conclusion

The FoundationDB knobs system provides extensive configuration options that allow tuning for different workloads and environments. While the default values work well for most use cases, understanding these configuration options is essential for optimizing performance, troubleshooting issues, and adapting to specific operational requirements.

For most users, the default configuration is sufficient and optimal. Always consult with FoundationDB experts before making significant configuration changes to production environments.

For detailed information on specific configuration aspects, refer to the following child pages:
- [Knobs System](#7.1)
- [Performance Tuning](#7.2)
- [Platform-specific Configuration](#7.3)
- [Tracing and Monitoring](#7.4)

---

