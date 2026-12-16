<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 13 Restore System · fetched 2026-11-19 -->

# Restore System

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
- [fdbrpc/AsyncFileEncrypted.cpp](fdbrpc/AsyncFileEncrypted.cpp)
- [fdbrpc/include/fdbrpc/AsyncFileEncrypted.h](fdbrpc/include/fdbrpc/AsyncFileEncrypted.h)
- [fdbserver/backupworker/BackupWorker.cpp](fdbserver/backupworker/BackupWorker.cpp)
- [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp](fdbserver/backupworker/BackupWorkerRangePartitioned.cpp)
- [fdbserver/core/BackupPartitionMap.cpp](fdbserver/core/BackupPartitionMap.cpp)
- [fdbserver/core/BackupProgress.cpp](fdbserver/core/BackupProgress.cpp)
- [fdbserver/core/include/fdbserver/core/BackupPartitionMap.h](fdbserver/core/include/fdbserver/core/BackupPartitionMap.h)
- [fdbserver/core/include/fdbserver/core/BackupProgress.h](fdbserver/core/include/fdbserver/core/BackupProgress.h)
- [fdbserver/core/include/fdbserver/core/BackupProgressTypes.h](fdbserver/core/include/fdbserver/core/BackupProgressTypes.h)
- [fdbserver/core/include/fdbserver/core/DataDistributorInterface.h](fdbserver/core/include/fdbserver/core/DataDistributorInterface.h)
- [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h](fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h)

</details>



## Purpose and Scope

The Restore System is FoundationDB's mechanism for recovering a database from backup files. This system reads backup data from external storage (such as S3 or local file systems) and applies mutations to restore the database to a specific point in time. The system is designed to handle large-scale restores efficiently by distributing the work across multiple roles and processing data in parallel version batches.

For information about creating backups that can be restored with this system, see the Backup and Restore functionality under [Backup and Restore](#5.5).

## Architecture Overview

The Restore System follows a distributed architecture with specialized roles that work together to restore database state. It relies on the `IBackupContainer` abstraction to interface with different storage backends, including local directories and blob stores [fdbclient/include/fdbclient/BackupContainer.h:46-65]().

```mermaid
graph TB
    subgraph "External Storage"
        BlobStore["Backup Container<br/>(S3/Local Files)"]
    end
    
    subgraph "Restore System"
        Controller["RestoreController<br/>(Leader)"]
        Loader1["RestoreLoader<br/>#1"]
        Loader2["RestoreLoader<br/>#2"]
        LoaderN["RestoreLoader<br/>#N"]
        Applier1["RestoreApplier<br/>#1"]
        Applier2["RestoreApplier<br/>#2"]
        ApplierM["RestoreApplier<br/>#M"]
    end
    
    subgraph "Target Database"
        DB["FoundationDB<br/>Database"]
    end
    
    BlobStore --> Loader1
    BlobStore --> Loader2
    BlobStore --> LoaderN
    
    Controller --> Loader1
    Controller --> Loader2
    Controller --> LoaderN
    Controller --> Applier1
    Controller --> Applier2
    Controller --> ApplierM
    
    Loader1 --> Applier1
    Loader1 --> Applier2
    Loader2 --> Applier1
    LoaderN --> ApplierM
    
    Applier1 --> DB
    Applier2 --> DB
    ApplierM --> DB
```

Sources: [fdbserver/RestoreWorker.actor.cpp:202-229](), [fdbserver/RestoreLoader.actor.cpp:242-322](), [fdbserver/RestoreApplier.actor.cpp:47-110]()

## Restore Roles

The system uses `WorkerInterface` to recruit and initialize various roles, including `backup` and `rangeBackup` workers which prepare the data for the restore system [fdbserver/core/include/fdbserver/core/WorkerInterface.actor.h:45-61]().

### RestoreController

The `RestoreController` serves as the orchestrator for the entire restore process. It manages version batches, coordinates between loaders and appliers, and tracks overall progress. The controller is implemented as part of the leader worker process.

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreWorker.actor.cpp:202-229](), [fdbserver/RestoreWorker.actor.cpp:310-355]()

### RestoreLoader

The `RestoreLoader` role is responsible for reading backup files from external storage, parsing them into mutations, and distributing those mutations to appliers. Multiple loaders can work in parallel to process different files. It interacts with the `IBackupContainer` to list and read files like `RangeFile` and `LogFile` [fdbclient/include/fdbclient/BackupContainer.h:84-133]().

Key responsibilities:
- Load backup files from `BackupContainer`
- Parse log files and range files into mutations
- Filter mutations by key range and version
- Send mutations to appropriate appliers

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreLoader.actor.cpp:242-322](), [fdbserver/RestoreLoader.actor.cpp:96-240](), [fdbclient/include/fdbclient/BackupContainer.h:84-133]()

### RestoreApplier

The `RestoreApplier` role receives mutations from loaders and applies them to the target database. Appliers precompute mutation results and batch writes for efficiency.

Key responsibilities:
- Receive mutations from loaders
- Stage mutations and resolve conflicts
- Apply mutations to the database in transactions

For details, see [Restore Roles](#13.1).

Sources: [fdbserver/RestoreApplier.actor.cpp:47-110](), [fdbserver/RestoreApplier.actor.cpp:118-203]()

## Restore Process Flow

The restore process operates in discrete version batches. The flow involves selecting the appropriate versions from the backup metadata. `BackupDescription` provides the necessary version ranges like `minRestorableVersion` and `maxRestorableVersion` [fdbclient/BackupContainer.cpp:185-188]().

```mermaid
sequenceDiagram
    participant C as RestoreController
    participant L as RestoreLoader
    participant A as RestoreApplier
    participant DB as Database
    participant BS as BackupContainer
    
    C->>L: RestoreLoadFileRequest
    C->>A: RestoreVersionBatchRequest (init)
    
    L->>BS: Read backup files
    BS-->>L: File data
    L->>L: Parse mutations
    
    C->>L: RestoreSendMutationsRequest
    L->>A: RestoreSendVersionedMutationsRequest
    A->>A: Stage mutations
    
    C->>A: RestoreVersionBatchRequest (apply)
    A->>A: Precompute results
    A->>DB: Apply mutations
    DB-->>A: Transaction results
    A-->>C: Batch complete
```

For details, see [Restore Process Flow](#13.2).

Sources: [fdbserver/RestoreLoader.actor.cpp:633-716](), [fdbserver/RestoreApplier.actor.cpp:725-794](), [fdbclient/BackupContainer.cpp:112-133]()

## File Processing

The system processes different types of backup files, including traditional log files and range-partitioned log files generated by the `BackupWorker` [fdbserver/backupworker/BackupWorkerRangePartitioned.cpp:58-65]().

### Log File Processing

Log files contain transaction mutations. The system handles multiple log versions, including `BACKUP_AGENT_MLOG_VERSION` (2001), `PARTITIONED_MLOG_VERSION` (4110), and `RANGE_PARTITIONED_MLOG_VERSION` (5001) [fdbclient/include/fdbclient/BackupContainer.h:70-76]().

### Range File Processing

Range files contain key-value snapshots. These are processed to create set mutations. The system uses `KeyspaceSnapshotFile` metadata to track version ranges and file types (e.g., "rangefile" or "bulkdump") [fdbclient/include/fdbclient/BackupContainer.h:135-161]().

## Security and Encryption

Restore operations support encrypted backup data. The `AsyncFileEncrypted` class provides transparent decryption during the restore process, using an Initialization Vector (IV) derived from the filename to ensure security [fdbrpc/AsyncFileEncrypted.cpp:30-45]().

Sources: [fdbrpc/AsyncFileEncrypted.cpp:26-57](), [fdbclient/include/fdbclient/BackupContainer.h:81-82]()

---

