<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 4 Storage and Transaction Management · fetched 2026-11-28 -->

# Storage and Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/backup/tae_copy_connection_test.go](pkg/backup/tae_copy_connection_test.go)
- [pkg/fileservice/cache.go](pkg/fileservice/cache.go)
- [pkg/fileservice/caching_file_service_test.go](pkg/fileservice/caching_file_service_test.go)
- [pkg/fileservice/disk_cache.go](pkg/fileservice/disk_cache.go)
- [pkg/fileservice/disk_cache_test.go](pkg/fileservice/disk_cache_test.go)
- [pkg/fileservice/example_test.go](pkg/fileservice/example_test.go)
- [pkg/fileservice/file_service.go](pkg/fileservice/file_service.go)
- [pkg/fileservice/file_service_bench_test.go](pkg/fileservice/file_service_bench_test.go)
- [pkg/fileservice/file_service_test.go](pkg/fileservice/file_service_test.go)
- [pkg/fileservice/file_services.go](pkg/fileservice/file_services.go)
- [pkg/fileservice/get.go](pkg/fileservice/get.go)
- [pkg/fileservice/get_test.go](pkg/fileservice/get_test.go)
- [pkg/fileservice/io_entry.go](pkg/fileservice/io_entry.go)
- [pkg/fileservice/local_etl_fs.go](pkg/fileservice/local_etl_fs.go)
- [pkg/fileservice/local_etl_fs_test.go](pkg/fileservice/local_etl_fs_test.go)
- [pkg/fileservice/local_fs.go](pkg/fileservice/local_fs.go)
- [pkg/fileservice/local_fs_test.go](pkg/fileservice/local_fs_test.go)
- [pkg/fileservice/mem_cache.go](pkg/fileservice/mem_cache.go)
- [pkg/fileservice/mem_cache_test.go](pkg/fileservice/mem_cache_test.go)
- [pkg/fileservice/memory_fs.go](pkg/fileservice/memory_fs.go)
- [pkg/fileservice/memory_fs_test.go](pkg/fileservice/memory_fs_test.go)
- [pkg/fileservice/path.go](pkg/fileservice/path.go)
- [pkg/fileservice/path_test.go](pkg/fileservice/path_test.go)
- [pkg/fileservice/s3_fs.go](pkg/fileservice/s3_fs.go)
- [pkg/fileservice/s3_fs_test.go](pkg/fileservice/s3_fs_test.go)
- [pkg/fileservice/sub_path.go](pkg/fileservice/sub_path.go)
- [pkg/frontend/test/engine_mock.go](pkg/frontend/test/engine_mock.go)
- [pkg/txn/client/timestamp_waiter.go](pkg/txn/client/timestamp_waiter.go)
- [pkg/txn/client/timestamp_waiter_test.go](pkg/txn/client/timestamp_waiter_test.go)
- [pkg/util/status/logtail_client.go](pkg/util/status/logtail_client.go)
- [pkg/vm/engine/disttae/db.go](pkg/vm/engine/disttae/db.go)
- [pkg/vm/engine/disttae/engine.go](pkg/vm/engine/disttae/engine.go)
- [pkg/vm/engine/disttae/logtail.go](pkg/vm/engine/disttae/logtail.go)
- [pkg/vm/engine/disttae/logtail_consumer.go](pkg/vm/engine/disttae/logtail_consumer.go)
- [pkg/vm/engine/disttae/logtail_consumer_test.go](pkg/vm/engine/disttae/logtail_consumer_test.go)
- [pkg/vm/engine/disttae/logtailreplay/partition.go](pkg/vm/engine/disttae/logtailreplay/partition.go)
- [pkg/vm/engine/disttae/tools.go](pkg/vm/engine/disttae/tools.go)
- [pkg/vm/engine/disttae/txn.go](pkg/vm/engine/disttae/txn.go)
- [pkg/vm/engine/disttae/txn_database.go](pkg/vm/engine/disttae/txn_database.go)
- [pkg/vm/engine/disttae/txn_table.go](pkg/vm/engine/disttae/txn_table.go)
- [pkg/vm/engine/disttae/types.go](pkg/vm/engine/disttae/types.go)
- [pkg/vm/engine/disttae/util.go](pkg/vm/engine/disttae/util.go)
- [pkg/vm/engine/disttae/util_test.go](pkg/vm/engine/disttae/util_test.go)
- [pkg/vm/engine/tae/db/checkpoint/entry.go](pkg/vm/engine/tae/db/checkpoint/entry.go)
- [pkg/vm/engine/tae/db/checkpoint/info.go](pkg/vm/engine/tae/db/checkpoint/info.go)
- [pkg/vm/engine/tae/db/checkpoint/replay.go](pkg/vm/engine/tae/db/checkpoint/replay.go)
- [pkg/vm/engine/tae/db/checkpoint/runner.go](pkg/vm/engine/tae/db/checkpoint/runner.go)
- [pkg/vm/engine/tae/db/checkpoint/runner_test.go](pkg/vm/engine/tae/db/checkpoint/runner_test.go)
- [pkg/vm/engine/tae/db/checkpoint/store.go](pkg/vm/engine/tae/db/checkpoint/store.go)
- [pkg/vm/engine/tae/db/checkpoint/testutils.go](pkg/vm/engine/tae/db/checkpoint/testutils.go)
- [pkg/vm/engine/tae/db/checkpoint/types.go](pkg/vm/engine/tae/db/checkpoint/types.go)
- [pkg/vm/engine/tae/db/db.go](pkg/vm/engine/tae/db/db.go)
- [pkg/vm/engine/tae/db/gc/v3/deleter.go](pkg/vm/engine/tae/db/gc/v3/deleter.go)
- [pkg/vm/engine/tae/db/open.go](pkg/vm/engine/tae/db/open.go)
- [pkg/vm/engine/tae/db/test/catalog_test.go](pkg/vm/engine/tae/db/test/catalog_test.go)
- [pkg/vm/engine/tae/db/test/db_test.go](pkg/vm/engine/tae/db/test/db_test.go)
- [pkg/vm/engine/tae/db/test/replay_test.go](pkg/vm/engine/tae/db/test/replay_test.go)
- [pkg/vm/engine/tae/db/testutil/engine.go](pkg/vm/engine/tae/db/testutil/engine.go)
- [pkg/vm/engine/tae/db/testutil/funcs.go](pkg/vm/engine/tae/db/testutil/funcs.go)
- [pkg/vm/engine/tae/logtail/handle.go](pkg/vm/engine/tae/logtail/handle.go)
- [pkg/vm/engine/tae/logtail/txn_handle.go](pkg/vm/engine/tae/logtail/txn_handle.go)
- [pkg/vm/engine/tae/logtail/utils.go](pkg/vm/engine/tae/logtail/utils.go)
- [pkg/vm/engine/tae/txn/txnimpl/table_space.go](pkg/vm/engine/tae/txn/txnimpl/table_space.go)
- [pkg/vm/engine/types.go](pkg/vm/engine/types.go)

</details>



This document covers the storage architecture and transaction processing mechanisms in MatrixOne, focusing on the separation between compute nodes (CN) and transaction nodes (TN), the distributed transaction engine (disttae), local TAE storage, and the logtail-based state synchronization mechanism.

For information about query execution and operators, see [Query Compilation and Execution](#3.3). For details about distributed coordination and cluster management, see [Distributed Coordination](#5).

---

## Architecture Overview

MatrixOne employs a disaggregated storage and compute architecture where CN (Compute Nodes) handle query processing with cached state, while TN (Transaction Nodes) manage durable storage and transaction coordination.

### High-Level Storage Architecture

```mermaid
graph TB
    subgraph "CN (Compute Node)"
        TxnWorkspace["Transaction Workspace<br/>txn.writes[]<br/>In-Memory Batches"]
        DistEngine["Distributed Engine<br/>disttae.Engine"]
        PartitionState["Partition State<br/>logtailreplay.PartitionState<br/>In-Memory Indexes"]
        LogtailConsumer["Logtail Consumer<br/>PushClient"]
    end
    
    subgraph "TN (Transaction Node)"
        LocalTAE["Local TAE<br/>tae.DB"]
        TxnManager["Transaction Manager<br/>txnimpl.txnStore"]
        Checkpoint["Checkpoint Runner<br/>checkpoint.runner"]
        LogtailMgr["Logtail Manager<br/>logtail.Manager"]
        WAL["Write-Ahead Log"]
    end
    
    subgraph "Storage Layer"
        S3["S3 Object Storage<br/>s3_fs.S3FS"]
        LocalFS["Local File System<br/>local_fs.LocalFS"]
        MemCache["Memory Cache"]
        DiskCache["Disk Cache"]
    end
    
    TxnWorkspace -->|"Dump when threshold<br/>exceeded"| S3
    DistEngine --> PartitionState
    LogtailConsumer -->|"Subscribe"| LogtailMgr
    LogtailMgr -->|"Push Updates"| LogtailConsumer
    LogtailConsumer -->|"Apply"| PartitionState
    
    TxnManager --> WAL
    TxnManager --> LocalTAE
    Checkpoint --> S3
    WAL --> LocalFS
    
    DistEngine --> MemCache
    MemCache --> DiskCache
    DiskCache --> S3
    
    LocalTAE --> S3
```

Sources: [pkg/vm/engine/disttae/types.go:140-160](), [pkg/vm/engine/disttae/engine.go:88-133](), [pkg/vm/engine/tae/db/test/db_test.go:57-82]()

---

## CN-Side: Distributed Transaction Engine (disttae)

The CN-side engine (`disttae`) maintains transaction workspaces in memory and coordinates with TN for commits. For details, see [Distributed Transaction Engine (disttae)](#4.1).

### Transaction Workspace Structure

Each transaction maintains a workspace that buffers writes before commit:

```mermaid
graph LR
    Transaction["Transaction<br/>pkg/vm/engine/disttae/types.go"]
    
    subgraph "Workspace Components"
        Writes["writes: []Entry<br/>Ordered write log"]
        WorkspaceSize["workspaceSize: uint64<br/>Total memory size"]
        ApproxIns["approximateInMemInsertSize<br/>In-mem insert accounting"]
    end
    
    subgraph "Write Entry Types"
        InsertEntry["INSERT Entry<br/>typ=INSERT<br/>bat=*batch.Batch"]
        DeleteEntry["DELETE Entry<br/>typ=DELETE<br/>bat=*batch.Batch"]
        AlterEntry["ALTER Entry<br/>typ=ALTER"]
    end
    
    Transaction --> Writes
    Transaction --> WorkspaceSize
    Transaction --> ApproxIns
    
    Writes --> InsertEntry
    Writes --> DeleteEntry
    Writes --> AlterEntry
```

**Key Accounting Helpers in `Transaction`:**
- `accountWorkspaceEntryLocked()`: Updates `workspaceSize` and insert/delete counts when adding data to the workspace. [pkg/vm/engine/disttae/txn.go:82-103]()
- `unaccountWorkspaceEntryLocked()`: Safely decrements workspace accounting when entries are flushed or rolled back. [pkg/vm/engine/disttae/txn.go:105-137]()
- `checkWorkspaceAccountingLocked()`: Diagnostic tool to ensure in-memory accounting matches actual batch sizes. [pkg/vm/engine/disttae/txn.go:201-240]()

Sources: [pkg/vm/engine/disttae/types.go:15-164](), [pkg/vm/engine/disttae/txn.go:82-240]()

### Workspace Thresholds and Dumping

The engine uses several thresholds to manage memory usage within a transaction:
- `WriteWorkspaceThreshold`: 5MB. Triggers dumping of uncommitted data to S3 during a transaction. [pkg/vm/engine/disttae/types.go:154-154]()
- `CommitWorkspaceThreshold`: 1MB. Triggers dumping at commit time. [pkg/vm/engine/disttae/types.go:153-153]()
- `ExtraWorkspaceThreshold`: 500MB. Cap for extra memory quota acquired from the `rscthrottler.MemThrottler`. [pkg/vm/engine/disttae/types.go:155-155]()

Sources: [pkg/vm/engine/disttae/types.go:152-160](), [pkg/vm/engine/disttae/engine.go:169-193]()

---

## TN-Side: Local TAE Storage Engine

The TN-side storage engine (TAE) manages persistent storage, MVCC, and checkpoint generation. For details, see [Local TAE and Checkpointing](#4.2) and [Transaction Processing and MVCC](#4.3).

### TAE and Checkpointing

TAE generates logtails and checkpoints to persist data and allow CN nodes to catch up.
- **Checkpoint Runner**: Periodically flushes in-memory state to S3. [pkg/vm/engine/tae/db/test/db_test.go:58-58]()
- **WAL Management**: Local Write-Ahead Log ensures durability before S3 flush. [pkg/vm/engine/tae/db/test/db_test.go:66-66]()

Sources: [pkg/vm/engine/tae/db/test/db_test.go:57-78]()

---

## Logtail Replay and Partition State

The logtail mechanism keeps CN partition state synchronized with TN storage changes. For details, see [Logtail Replay and Partition State](#4.4).

### Partition State Structure

The `PartitionState` on CN maintains an in-memory representation of table data:

```mermaid
graph TB
    PartitionState["PartitionState<br/>pkg/vm/engine/disttae/logtailreplay/partition.go"]
    
    subgraph "Data Structures"
        Rows["rows: btree.BTreeG[*RowEntry]<br/>In-memory row data"]
        PKIdx["rowPrimaryKeyIndex<br/>btree.BTreeG[*PrimaryIndexEntry]<br/>For dedup"]
        DataObjIdx["dataObjectsNameIndex<br/>By object name"]
    end
    
    PartitionState --> Rows
    PartitionState --> PKIdx
    PartitionState --> DataObjIdx
```

Sources: [pkg/vm/engine/disttae/types.go:54-54](), [pkg/vm/engine/disttae/txn_table.go:56-56]()

---

## File Service and Storage Abstraction

The file service provides a unified interface for accessing data across different storage backends with multi-tier caching. For details, see [File Service and Storage Abstraction](#4.5).

### File Service Architecture

MatrixOne uses a multi-tiered cache hierarchy within the `FileService` implementation:
- **Memory Cache**: Fast in-memory storage. [pkg/fileservice/s3_fs.go:50-50]()
- **Disk Cache**: Local persistent storage on SSDs. [pkg/fileservice/s3_fs.go:51-51]()
- **Remote Cache**: Shared cache across nodes. [pkg/fileservice/s3_fs.go:52-52]()

```mermaid
graph TB
    subgraph "File Service Interface"
        FS["FileService<br/>pkg/fileservice/file_service.go"]
    end
    
    subgraph "Implementations"
        S3FS["S3FS<br/>pkg/fileservice/s3_fs.go"]
        LocalFS["LocalFS<br/>pkg/fileservice/local_fs.go"]
    end
    
    subgraph "Storage Backends"
        S3["Object Storage (S3/Minio/Aliyun/QCloud)"]
        LocalDisk["Local File System"]
    end
    
    FS --> S3FS
    FS --> LocalFS
    S3FS --> S3
    LocalFS --> LocalDisk
```

**Object Storage Providers**:
`S3FS` supports multiple backends including HDFS, MinIO, AWS S3, Aliyun OSS, and Tencent Cloud COS. [pkg/fileservice/s3_fs.go:88-134]()

Sources: [pkg/fileservice/s3_fs.go:44-164](), [pkg/fileservice/local_fs.go:49-166]()

---

## Snapshot, PITR, and Backup

MatrixOne supports point-in-time recovery and snapshot management through the `SnapshotManager` initialized in the engine. For details, see [Snapshot, PITR, and Backup](#4.6).

**Key Components:**
- `snapshotMgr`: Manages cluster-wide snapshots. [pkg/vm/engine/disttae/engine.go:135-136]()
- `ccprTxnCache`: Cache for Point-In-Time Recovery (PITR) transactions. [pkg/vm/engine/disttae/engine.go:196-196]()

Sources: [pkg/vm/engine/disttae/engine.go:134-143](), [pkg/vm/engine/disttae/engine.go:195-197]()

---

