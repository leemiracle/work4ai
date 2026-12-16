<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 5 Storage Subsystems · fetched 2026-11-19 -->

# Storage Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/file-level-encryption-backup.md](design/file-level-encryption-backup.md)
- [fdbclient/BackupContainer.cpp](fdbclient/BackupContainer.cpp)
- [fdbclient/BackupContainerBlobStore.cpp](fdbclient/BackupContainerBlobStore.cpp)
- [fdbclient/BackupContainerBlobStore.h](fdbclient/BackupContainerBlobStore.h)
- [fdbclient/BackupContainerFileSystem.cpp](fdbclient/BackupContainerFileSystem.cpp)
- [fdbclient/ClientKnobs.cpp](fdbclient/ClientKnobs.cpp)
- [fdbclient/include/fdbclient/BackupContainer.h](fdbclient/include/fdbclient/BackupContainer.h)
- [fdbclient/include/fdbclient/BackupContainerFileSystem.h](fdbclient/include/fdbclient/BackupContainerFileSystem.h)
- [fdbclient/include/fdbclient/Knobs.h](fdbclient/include/fdbclient/Knobs.h)
- [fdbrpc/AsyncFileCached.cpp](fdbrpc/AsyncFileCached.cpp)
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbrpc/include/fdbrpc/fdbrpc.h](fdbrpc/include/fdbrpc/fdbrpc.h)
- [fdbserver/datadistributor/DDShardTracker.cpp](fdbserver/datadistributor/DDShardTracker.cpp)
- [fdbserver/kvstore/DiskQueue.cpp](fdbserver/kvstore/DiskQueue.cpp)
- [fdbserver/kvstore/VersionedBTree.actor.cpp](fdbserver/kvstore/VersionedBTree.actor.cpp)
- [fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h](fdbserver/storageserver/include/fdbserver/storageserver/StorageServer.h)
- [fdbserver/storageserver/storageserver.actor.cpp](fdbserver/storageserver/storageserver.actor.cpp)
- [fdbserver/tlog/TLogServer.cpp](fdbserver/tlog/TLogServer.cpp)
- [fdbserver/worker/worker.actor.cpp](fdbserver/worker/worker.actor.cpp)
- [fdbserver/workloads/MachineAttrition.cpp](fdbserver/workloads/MachineAttrition.cpp)
- [flow/include/flow/Buggify.h](flow/include/flow/Buggify.h)

</details>



This page documents the storage engine architecture in FoundationDB, including the available storage engines, checkpoint mechanisms, and how data is persisted and accessed. For information about data distribution and shard management, see [Data Distribution](#4).

## Overview

FoundationDB's storage subsystems are responsible for durably storing key-value pairs on disk and providing efficient access to that data. The storage layer implements a versioned key-value store interface that supports FoundationDB's multi-version concurrency control (MVCC) model. Multiple storage engine implementations are available to address different workload requirements and hardware configurations.

```mermaid
graph TD
    subgraph "Storage Server Process [storageserver.actor.cpp]"
        SS["StorageServer Actor"]
        KVS["IKeyValueStore Interface"]
        SS --> KVS
        
        subgraph "Storage Engines [IKeyValueStore.h]"
            VBT["VersionedBTree (Redwood)"]
            RDB["KeyValueStoreRocksDB"]
            SRDB["ShardedRocksDB"]
        end
        
        KVS --> VBT
        KVS --> RDB
        KVS --> SRDB
        
        CP["Checkpoint System"]
        VBT --> CP
        RDB --> CP
        SRDB --> CP
    end

    subgraph "External Components"
        DD["Data Distributor"]
        TL["Transaction Log [TLogServer.cpp]"]
        BW["Backup Worker [worker.actor.cpp]"]
        
        DD --> SS
        TL --> SS
        SS --> BW
    end
```

Sources: [fdbserver/storageserver/storageserver.actor.cpp:99-115](), [fdbserver/kvstore/IKeyValueStore.h:1-50](), [fdbserver/worker/worker.actor.cpp:61-75](), [fdbserver/tlog/TLogServer.cpp:38-50]()

## Key-Value Store Interface

All storage engines implement the `IKeyValueStore` interface, which defines a standard set of operations for interacting with stored data. This interface supports MVCC by allowing reads at specific versions and atomic commits of batched operations.

Key operations in the interface include:

- **Read Operations**: Reading values by key or key ranges at specific versions.
- **Write Operations**: Setting key-value pairs, clearing keys or ranges.
- **Transaction Commits**: Atomically committing batches of operations via `commit()`.
- **Checkpoint Operations**: Creating durable snapshots of data for backups or data movement.

For details, see [Storage Server](#5.1).

Sources: [fdbserver/kvstore/IKeyValueStore.h:20-100](), [fdbserver/storageserver/storageserver.actor.cpp:46-50]()

## Storage Engines

FoundationDB provides multiple storage engine implementations. The choice of engine is typically made at cluster configuration time.

### VersionedBTree (Redwood)

The Versioned B-Tree, often referred to as **Redwood**, is a custom storage engine designed specifically for FoundationDB. It provides native support for versioning and prefix compression.

Key features:
- **Lazy Clear**: Efficiently clears large ranges of keys.
- **Versioning**: Pages are versioned, allowing for efficient historical reads.
- **DiskQueue**: Uses a `DiskQueue` for its write-ahead log (WAL) to ensure durability.

For details, see [Versioned BTree](#5.2).

Sources: [fdbserver/kvstore/VersionedBTree.actor.cpp:218-240](), [fdbserver/kvstore/VersionedBTree.actor.cpp:269-300]()

### RocksDB Integration

FoundationDB integrates RocksDB as a high-performance LSM-tree based storage engine option.

Key features:
- **LSM-Tree Design**: Optimized for high write throughput.
- **Configurable**: Leverages RocksDB's extensive tuning parameters via FDB Knobs.
- **ShardedRocksDB**: A variant that uses multiple RocksDB instances per storage server to improve parallelism.

For details, see [RocksDB Integration](#5.3).

Sources: [fdbclient/ClientKnobs.cpp:179-200](), [fdbclient/include/fdbclient/Knobs.h:133-140]()

## Blob Storage

FoundationDB supports tiered storage through a blob storage subsystem. This allows data to be moved from expensive SSD-backed storage servers to cheaper object storage (like S3).

Key components:
- **BlobStore**: Abstract interface for blob storage providers.
- **S3BlobStore**: Implementation for Amazon S3 and compatible APIs.
- **BlobManager/BlobWorker**: Roles responsible for managing the lifecycle of blob data.

For details, see [Blob Storage](#5.4).

Sources: [fdbclient/include/fdbclient/BackupContainer.h:39-45](), [fdbclient/BackupContainer.cpp:71-74]()

## Backup and Restore

The backup system provides a way to create a consistent, point-in-time copy of the entire database or specific key ranges.

Key components:
- **FileBackupAgent**: Orchestrates the backup process.
- **BackupContainer**: An abstraction for the destination of backup data (e.g., `BackupContainerFileSystem`, `BackupContainerBlobStore`).
- **Mutation Logs**: Backups include both a baseline snapshot and a continuous stream of mutations.

```mermaid
graph LR
    subgraph "FoundationDB Cluster"
        SS["Storage Server"]
        BW["Backup Worker"]
    end
    
    subgraph "Backup Destination [BackupContainer.h]"
        BC["BackupContainer"]
        SF["Snapshot Files (.range)"]
        ML["Mutation Logs (.log)"]
    end
    
    SS -- "Snapshot" --> SF
    BW -- "Mutations" --> ML
    SF --> BC
    ML --> BC
```

For details, see [Backup and Restore](#5.5).

Sources: [fdbclient/include/fdbclient/BackupContainer.h:46-65](), [fdbclient/include/fdbclient/BackupContainer.h:184-190](), [fdbclient/BackupContainer.cpp:83-93]()

## Checkpoint System

Checkpoints are point-in-time snapshots of the storage engine state. They are essential for physical data movement (moving a shard between servers without re-reading all keys) and for the backup system.

The `storageserver` actor manages checkpoints through specialized keys in the `\xff\xff` system prefix.

```mermaid
graph TD
    subgraph "System Keyspace [storageserver.actor.cpp]"
        PV["persistVersion [\xff\xffVersion]"]
        PSA["persistShardAssigned [\xff\xffShardAssigned/]"]
        PID["persistID [\xff\xffID]"]
    end
    
    subgraph "Checkpoint Logic"
        CP["checkpoint() function"]
        REST["restore() function"]
    end
    
    PV --> CP
    PSA --> CP
    CP --> DISK["Physical Storage"]
```

Sources: [fdbserver/storageserver/storageserver.actor.cpp:182-205](), [fdbserver/storageserver/storageserver.actor.cpp:189-192]()

## Summary of Storage Knobs

The behavior of these subsystems is heavily influenced by "Knobs," which are configuration parameters defined in the codebase.

| Knob | Subsystem | Description |
|------|-----------|-------------|
| `BACKUP_MANIFEST_WRITE_CHUNK_SIZE` | Backup | Max size of a single write to a backup manifest [fdbclient/include/fdbclient/Knobs.h:161](). |
| `ROCKSDB_MEMTABLE_BYTES` | RocksDB | Size of the RocksDB memtable. |
| `CORE_VERSIONSPERSECOND` | Storage | Global constant defining version advancement rate [fdbclient/include/fdbclient/Knobs.h:137](). |

Sources: [fdbclient/ClientKnobs.cpp:143-160](), [fdbclient/include/fdbclient/Knobs.h:133-138](), [fdbclient/include/fdbclient/Knobs.h:160-165]()

---

