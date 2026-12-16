<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 7 Persistence and Replication · fetched 2026-11-19 -->

# Persistence and Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aof.c](src/aof.c)
- [src/db.c](src/db.c)
- [src/debug.c](src/debug.c)
- [src/module.c](src/module.c)
- [src/networking.c](src/networking.c)
- [src/object.c](src/object.c)
- [src/rdb.c](src/rdb.c)
- [src/rdb.h](src/rdb.h)
- [src/redis-check-rdb.c](src/redis-check-rdb.c)
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)

</details>



## Purpose and Scope

This document provides a high-level technical overview of how Redis ensures data durability through persistence and high availability through replication. It describes the integration between the in-memory data store and disk-based storage, as well as the synchronization protocols used between master and replica instances.

For detailed implementation specifics, refer to the child pages:
- **[RDB Persistence](#7.1)**: Details on binary serialization, `fork()` child processes, and the RDB file format `src/rdb.c` [src/rdb.c:101-125]().
- **[AOF Persistence](#7.2)**: Details on the Append-Only File manifest system (`aofManifest`), rewriting logic (`rewriteAppendOnlyFile`), and `fsync` policies. Covers the Redis 8.10 `BACKUP` command suite [src/aof.c:43-72]().
- **[Replication](#7.3)**: Details on master-replica synchronization, the `PSYNC2` protocol, replication backlog management, and diskless replication [src/replication.c:16-27]().

Sources: [src/rdb.c:101-125](), [src/aof.c:43-72](), [src/replication.c:16-27]()

---

## Overview

Redis persistence and replication are orchestrated globally through `struct redisServer server` defined in [src/server.c:86](). The system combines memory management via `kvstore` [src/server.h:56]() with persistent disk representations and asynchronous network stream replication.

### Persistence and Replication Architecture
```mermaid
graph TD
    subgraph "Core Server State [src/server.c]"
        SERVER["struct redisServer server"]
    end

    subgraph "RDB Subsystem [src/rdb.c]"
        RDB_SAVE["rdbSave()"]
        RIO["rio abstraction [src/rio.h]"]
    end

    subgraph "AOF Subsystem [src/aof.c]"
        MANIFEST["struct aofManifest"]
        AOF_BUF["server.aof_buf"]
        REWRITE["rewriteAppendOnlyFile()"]
    end

    SERVER --> RDB_SAVE
    SERVER --> MANIFEST
    SERVER --> AOF_BUF
    RDB_SAVE --> RIO
    MANIFEST --> REWRITE
```
Sources: [src/server.c:86](), [src/server.h:21](), [src/rdb.c:99-105](), [src/aof.c:31-72]()

---

## Persistence Mechanisms

### RDB (Snapshots)
RDB persistence is implemented in `src/rdb.c` and creates point-in-time binary snapshots of the dataset [src/rdb.c:101-125](). To avoid blocking the main server loop during snapshot generation, Redis executes a `BGSAVE` command which forks a child process to write the serialized data to disk. 

For details, see **[RDB Persistence](#7.1)**.

### AOF (Log)
AOF persistence records every write command received by the server into an append-only log file. Redis 8.x employs a Multi-Part AOF (MP-AOF) system managed by `aofManifest` structures [src/aof.c:48-72]() that separate base snapshots from incremental write logs.

For details, see **[AOF Persistence](#7.2)**.

Sources: [src/rdb.c:101-125](), [src/aof.c:33-72]()

---

## Replication Mechanism

Replication allows multiple Redis replica nodes to maintain an exact copy of a master instance's data state [src/replication.c:16-27](). Write operations are propagated across network connections using replication buffer blocks (`server.repl_buffer_blocks`) and tracked via replication backlogs.

### Replication Data Flow
```mermaid
graph LR
    subgraph "Master Node [src/replication.c]"
        FEED["feedReplicationBuffer()"]
        RBUF["server.repl_buffer_blocks"]
        BACKLOG["server.repl_backlog"]
    end

    subgraph "Network Layer [src/connection.h]"
        CONN["connection *conn"]
    end

    subgraph "Replica Node [src/replication.c]"
        RDB_CHAN["rdbChannelFullSyncWithMaster()"]
        SYNC_STATE["server.repl_state"]
    end

    FEED --> RBUF
    RBUF --> BACKLOG
    RBUF --> CONN
    CONN --> RDB_CHAN
    RDB_CHAN --> SYNC_STATE
```
Sources: [src/replication.c:44-55](), [src/connection.h](), [src/server.h]()

For details, see **[Replication](#7.3)**.

---

## Persistence and Replication Configuration

Configuration parameters governing persistence and replication are managed through `src/config.c`.

| Feature | Configuration Directive | Default / Options |
| :--- | :--- | :--- |
| **RDB** | `save` | `save 900 1`, `save 300 10` [redis.conf:420-440]() |
| **AOF** | `appendonly` | `yes` / `no` [redis.conf:1050]() |
| **AOF Sync** | `appendfsync` | `always`, `everysec`, `no` [src/config.c:83-88]() |
| **Replication** | `replicaof` | `<masterip> <masterport>` [redis.conf:720]() |
| **Diskless Load**| `repl-diskless-load` | `disabled`, `on-empty-db`, `swapdb`, `flushdb` [src/config.c:108-114]() |
| **Repl Backlog**| `repl-backlog-size` | Default: `16k` minimum [src/server.h:153]() |

Sources: [src/config.c:83-114](), [redis.conf:420-1050](), [src/server.h:153]()

---

