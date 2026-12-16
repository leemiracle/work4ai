<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 8 Snapshots and Recovery · fetched 2026-11-19 -->

# Snapshots and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/snapshots.rs](lib/collection/src/collection/snapshots.rs)
- [lib/collection/src/operations/snapshot_ops.rs](lib/collection/src/operations/snapshot_ops.rs)
- [lib/storage/src/content_manager/snapshots/mod.rs](lib/storage/src/content_manager/snapshots/mod.rs)

</details>



This page documents the snapshot creation, restoration, distributed versus local mode behaviors, and data consistency verification mechanisms in Qdrant. Snapshots capture the complete state of a shard, collection, or full storage instance at a point in time, enabling data durability, backups, and shard transfers.

As a parent page, this section provides a high-level architectural overview. For detailed technical mechanisms, see the child pages:
- [Snapshot Creation and Storage](#8.1) — Explain how collection and shard snapshots are created, stored locally or in S3, and managed via the snapshot API
- [Snapshot Recovery and Compatibility](#8.2) — Document snapshot restoration process, tar download/unpack, partial snapshots, and version migration

---

## Snapshot Architecture Overview

Qdrant implements a hierarchical snapshot system where higher-level snapshots aggregate lower-level components. The system coordinates operations across the `TableOfContent`, `Collection`, and `ShardReplicaSet` components.

### System Entity Mapping

The following diagram bridges the natural language concepts of snapshots to the specific code entities that manage them.

**Snapshot System-to-Code Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FullSnapshot["FullStorageSnapshot"]
        CollectionSnapshot["CollectionSnapshot"]
        ShardSnapshot["ShardSnapshot"]
        PartialSnapshot["PartialSnapshotDelta"]
    end

    subgraph "CodeEntitySpace"
        TOC["TableOfContent<br/>lib/storage/src/content_manager/toc.rs"]
        Coll["Collection<br/>lib/collection/src/collection/mod.rs"]
        RS["ShardReplicaSet<br/>lib/collection/src/shards/replica_set/mod.rs"]
        LShard["LocalShard<br/>lib/collection/src/shards/local_shard/mod.rs"]
        SnapManager["SnapshotStorageManager<br/>lib/collection/src/common/snapshots_manager.rs"]
    end

    FullSnapshot -- "do_create_full_snapshot" --> TOC
    CollectionSnapshot -- "create_snapshot" --> Coll
    ShardSnapshot -- "create_shard_snapshot" --> Coll
    PartialSnapshot -- "stream_shard_snapshot" --> Coll
    
    TOC -- "Uses" --> SnapManager
    Coll -- "Uses" --> SnapManager
    RS -- "Delegates to" --> LShard
    LShard -- "Writes to" --> Tar["common::tar_ext::BuilderExt"]
```

Sources: [lib/collection/src/collection/snapshots.rs:34-36](), [lib/storage/src/content_manager/snapshots/mod.rs:100-114](), [lib/collection/src/shards/replica_set/snapshots.rs:35-42]()

---

## Snapshot Creation and Storage

Snapshots can be created at the full-instance, collection, or individual shard level. Each level packages underlying data structures, configurations, and write-ahead logs (WAL) into an immutable `.snapshot` archive format.

Storage backends support saving these archives to local directories or remote object storage such as AWS S3 using the universal storage abstractions. Management APIs provide listing, deletion, and streaming capabilities.

For full details on creation pipelines, temporary staging, and storage management, see [Snapshot Creation and Storage](#8.1).

Sources: [lib/collection/src/collection/snapshots.rs:56-165](), [lib/storage/src/content_manager/snapshots/mod.rs:100-193]()

---

## Snapshot Recovery and Compatibility

Restoring a snapshot involves downloading the archive (if remote), verifying its checksum, unpacking the tar contents, and registering collections and shards back into the cluster state via consensus or local initialization.

When restoring in a distributed environment, the `SnapshotPriority` controls conflict resolution between incoming snapshot data and existing cluster replicas:
- **`Snapshot`**: Prefers snapshot data as the source of truth, overwriting current local state [lib/collection/src/operations/snapshot_ops.rs:23-31]().
- **`Replica`**: Prefers existing cluster replicas, using the snapshot only when no state is present [lib/collection/src/operations/snapshot_ops.rs:23-31]().
- **`NoSync`**: Restores locally without triggering cluster-wide synchronization [lib/collection/src/operations/snapshot_ops.rs:23-31]().

For full details on download strategies, tar unpacking, partial recoveries, and storage version migrations, see [Snapshot Recovery and Compatibility](#8.2).

Sources: [lib/collection/src/operations/snapshot_ops.rs:23-31](), [lib/storage/src/content_manager/snapshots/recover.rs:1-58]()

---

## Data Consistency Verification

To ensure data integrity during backups and migrations, Qdrant relies on cryptographic verification. Checksums (typically SHA256 hashes) are computed and stored in companion `.checksum` files alongside snapshot archives [lib/collection/src/operations/snapshot_ops.rs:149-158](). During recovery operations, the system validates the downloaded or local file against the provided checksum before unpacking or applying state changes [lib/storage/src/content_manager/snapshots/recover.rs:123-147]().

Sources: [lib/collection/src/operations/snapshot_ops.rs:149-158](), [lib/storage/src/content_manager/snapshots/recover.rs:123-147]()

---

