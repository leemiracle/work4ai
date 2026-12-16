<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aof.c](src/aof.c)
- [src/cluster.c](src/cluster.c)
- [src/cluster.h](src/cluster.h)
- [src/cluster_legacy.c](src/cluster_legacy.c)
- [src/cluster_legacy.h](src/cluster_legacy.h)
- [src/cluster_slot_stats.c](src/cluster_slot_stats.c)
- [src/db.c](src/db.c)
- [src/debug.c](src/debug.c)
- [src/module.c](src/module.c)
- [src/networking.c](src/networking.c)
- [src/object.c](src/object.c)
- [src/rdb.c](src/rdb.c)
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)
- [src/sort.c](src/sort.c)
- [src/t_hash.c](src/t_hash.c)
- [src/t_list.c](src/t_list.c)
- [src/t_set.c](src/t_set.c)
- [src/t_zset.c](src/t_zset.c)
- [tests/unit/cluster/slot-stats.tcl](tests/unit/cluster/slot-stats.tcl)
- [tests/unit/sort.tcl](tests/unit/sort.tcl)
- [tests/unit/type/hash-field-expire.tcl](tests/unit/type/hash-field-expire.tcl)
- [tests/unit/type/hash.tcl](tests/unit/type/hash.tcl)
- [tests/unit/type/list.tcl](tests/unit/type/list.tcl)
- [tests/unit/type/set.tcl](tests/unit/type/set.tcl)
- [tests/unit/type/zset.tcl](tests/unit/type/zset.tcl)

</details>



This page provides definitions for codebase-specific terminology, internal data structures, and domain concepts used within the Redis 8.x and 8.10 codebase. It serves as a comprehensive technical reference for navigating the architectural abstractions, data encodings, cluster protocols, and command execution pipelines found in the source files.

---

## Core Data Structures and Encodings

Redis utilizes a variety of internal memory encodings and high-level containers to optimize storage efficiency based on data size and access patterns.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SDS** | Simple Dynamic Strings. A string library prefixing buffers with metadata (length, free space, flags) to ensure $O(1)$ length retrieval and binary safety. | [src/server.h:51-51]() |
| **Dict** | The fundamental hash table implementation backing the main keyspace and auxiliary lookups, supporting incremental rehashing. | [src/server.h:54-54]() |
| **Listpack** | A serialized, memory-efficient contiguous list of strings or integers, replacing legacy `ziplist` structures across data types. | [src/t_zset.c:16-22]() |
| **Quicklist** | A doubly linked list of `listpack` nodes used to implement the `List` data type. | [src/server.h:64-65]() |
| **Intset** | A compact integer-only set representation stored in a sorted array structure. | [src/rdb.c:22-22]() |
| **Rax** | A Radix Tree implementation powering Streams, cluster slot routing, and command index lookups. | [src/server.h:66-66]() |
| **Ebuckets** | An efficient internal data structure used for tracking expiration timers on keys and hash fields. | [src/server.h:53-53]() |
| **KVStore** | A slot-aware multi-dictionary container that organizes database keys by Redis Cluster hash slots. | [src/server.h:55-55]() |
| **Compact Hash / Hash Template Registry** | A memory-efficient encoding for hashes using a template registry (`OBJ_ENCODING_TMPL_LP`) to avoid storing redundant field names across objects sharing schemas. | [src/t_hash.c:16-22]() |
| **Array Data Type** | A sparse array structure with a 64-bit index space implemented via a two-level directory and slice design (`sparsearray.c`). | [src/server.h:25-25]() |

### Natural Language to Code Entity Mapping: Data Types
The following diagram maps high-level data types to their corresponding internal C structures and source files.

Title: Data Type to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["String_Type"]
        B["Hash_Type"]
        C["Stream_Type"]
        D["Vector_Set"]
        E["Array_Type"]
    end

    subgraph "CodeEntitySpace"
        A --> F["robj_OBJ_STRING"]
        F --> G["sds.h"]
        
        B --> H["robj_OBJ_HASH"]
        H --> I["t_hash.c"]
        H --> J["dict.c/listpack.c"]
        H --> K1["OBJ_ENCODING_TMPL_LP"]
        
        C --> K["robj_OBJ_STREAM"]
        K --> L["t_stream.c"]
        K --> M["rax.c_Radix_Tree"]
        
        D --> N["robj_OBJ_VSET"]
        N --> O["vset.c_HNSW_Graph"]

        E --> P["robj_OBJ_ARRAY"]
        P --> Q["sparsearray.c"]
    end
```
Sources: [src/server.h:25-72](), [src/t_hash.c:16-22](), [src/t_zset.c:16-22]()

---

## Persistence, Replication, and Backup

Mechanisms governing data durability, node replication, snapshotting, and point-in-time recovery.

*   **RDB (Redis Database):** A binary point-in-time snapshot format representing the entire dataset. [src/rdb.c:1-20]()
*   **AOF (Append Only File):** A transaction log recording every write command received by the server. [src/server.h:129-131]()
*   **MP-AOF:** Multi-Part AOF architecture dividing persistence files into a base RDB snapshot file and incremental AOF logs managed by `aofManifest`. [src/aof.c:47-76]()
*   **PSYNC2:** The replication protocol version supporting partial resynchronization across node restarts and failovers via replication IDs and offsets. [src/replication.c:19-27]()
*   **Replication Backlog:** A circular memory buffer on the master preserving recent write commands to satisfy partial resync requests from disconnected replicas. [src/server.h:134-134]()
*   **Diskless Replication:** A synchronization mode where masters stream RDB snapshots directly over network sockets to replicas without writing intermediate files to disk. [src/replication.c:63-68]()
*   **RDB Channel:** A dedicated auxiliary connection used during full synchronization to stream RDB payloads asynchronously. [src/replication.c:26-27]()
*   **BACKUP:** The Redis 8.10 node-side backup command subsystem (`BACKUP START/SEAL/STATUS/LIST/ABORT/CLEANUP`) built on top of MP-AOF infrastructure. [src/aof.c:1-8]()

### Natural Language to Code Entity Mapping: Persistence & Backup
The following diagram connects persistence concepts to their underlying engine components and source implementations.

Title: Persistence and Backup Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PS["RDB_Snapshot"]
        AL["AOF_Manifest"]
        BK["Backup_Subsystem"]
        RC["RDB_Channel"]
    end

    subgraph "CodeEntitySpace"
        PS --> RDB["rdb.c_rdbSaveObject"]
        AL --> AOF["aof.c_aofManifest"]
        BK --> MP["aof.c_rewriteAppendOnlyFile"]
        RC --> REP["replication.c_rdbChannelFullSyncWithMaster"]
    end
```
Sources: [src/rdb.c:1-20](), [src/aof.c:47-76](), [src/replication.c:26-54]()

---

## Networking and Threading

Core infrastructure handling connection multiplexing, socket communication, and multi-threaded I/O dispatch.

*   **AE (Async Event):** The core event loop library (`ae.c`) abstracting polling mechanisms (epoll, kqueue, select) for file descriptors and timers. [src/server.h:50-50]()
*   **IOThread:** Background worker threads designed to offload client query parsing and response formatting from the main event thread. [src/networking.c:141-143]()
*   **Connection Abstraction:** An abstraction layer in `connection.c` unifying TCP sockets, Unix domain sockets, and TLS connections behind a uniform function pointer table (`ConnectionType`). [src/server.h:67-67]()
*   **Query Buffer (`querybuf`):** The dynamic input buffer where raw socket data received from a client accumulates before command parsing. [src/networking.c:165-167]()
*   **Client Output Buffers:** Dynamic buffers managing pending replies destined for client connections, governed by hard and soft memory limits. [src/config.c:171-176]()

### Request Processing Flow
This diagram illustrates the flow of a command from socket ingestion to command execution and reply generation.

Title: Command Lifecycle Mapping
```mermaid
graph LR
    subgraph "NetworkLayer"
        conn["connection.c"]
        read["readQueryFromClient"]
    end

    subgraph "IOThreading"
        parse["processInputBuffer"]
    end

    subgraph "MainThreadExecution"
        lookup["lookupCommand"]
        acl["ACLCheckAllPerms"]
        exec["call"]
    end

    conn --> read
    read --> parse
    parse --> lookup
    lookup --> acl
    acl --> exec
```
Sources: [src/networking.c:122-195](), [src/server.c:101-112]()

---

## Redis 8.x and 8.10 Specific Commands and Features

New domain concepts, internal optimizations, and specialized commands introduced across the Redis 8 release cycle.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **IDMP** | Idempotency. A stream protection mechanism preventing duplicate ingestion of retried messages. | [src/server.h:167-172]() |
| **HFE** | Hash Field Expiration. The capability to attach individual TTLs to specific fields within a Hash object. | [src/server.h:52-53]() |
| **Vector Sets** | A data structure supporting high-dimensional vector storage and similarity searches using HNSW graph indexes. | [src/db.c:16-17]() |
| **GCRA** | Generic Cell Rate Algorithm. A leaky-bucket rate-limiting algorithm implemented for built-in rate control. | [src/debug.c:126-134]() |
| **ASM** | Atomic Slot Migration. A Redis Cluster 8.x protocol mechanism ensuring consistency during inter-node slot transfers. | [src/server.c:31-31]() |
| **CHK** | Cuckoo Heavy Keeper. An approximation algorithm utilized for hotkey and frequency tracking. | [src/server.c:34-34]() |
| **Memory Prefetch** | An optimization injecting CPU cache prefetch instructions prior to accessing batched data structures during command execution. | [src/server.h:69-69]() |
| **XNACK** | A stream command (`XNACK`) used within consumer groups to release claimed messages back to the Pending Entry List (PEL). | [src/t_stream.c:39-39]() |
| **INCREX** | A string command (`INCREX`) that atomically increments a numeric value and applies an expiration time. | [src/server.c:1-10]() |
| **SUNIONCARD** | A set command computing the cardinality of the union across multiple sets without transmitting full member lists. | [src/t_set.c:1-10]() |
| **SDIFFCARD** | A Redis 8.10 set command computing the cardinality of the difference between multiple sets. | [src/t_set.c:1-10]() |
| **DIGEST** | A debugging command (`DIGEST`) computing cryptographic digests of values. | [src/debug.c:78-89]() |
| **HIMPORT** | A Redis 8.10 command providing optimized bulk field importing into Hash objects. | [src/t_hash.c:1-10]() |
| **LMOVEM / BLMOVEM** | Redis 8.10 commands enabling atomic movement of multiple elements between lists. | [src/t_list.c:1-10]() |
| **XREAD MAXCOUNT/MAXSIZE** | Redis 8.10 arguments for limiting stream reading output by total entry count or byte size thresholds. | [src/t_stream.c:40-40]() |

Sources: [src/server.h:25-172](), [src/server.c:1-37](), [src/db.c:16-17](), [src/debug.c:78-134](), [src/aof.c:1-8]()

---

## Internal Implementation Terms

*   **`robj` (Redis Object):** The polymorphic header structure wrapping all value objects in Redis, storing type, encoding, reference count, and LRU/LFU eviction metadata. [src/server.h:71-72]()
*   **`kvobj`:** A specialized variant of the object structure optimized for integration within `kvstore` containers. [src/db.c:49-50]()
*   **SDS Zmalloc Size:** A diagnostic helper function querying the exact memory footprint allocated by an SDS string including internal allocator fragmentation. [src/networking.c:50-53]()
*   **Incremental Rehashing:** The background migration process moving entries incrementally from an over-capacity hash table bucket array to a newly allocated destination table. [src/server.h:146-146]()
*   **Shared Objects:** Pre-allocated singleton objects (such as integers from 0 to 9999) reused across the server instance to minimize allocation overhead. [src/server.c:72-74]()
*   **Keysizes Histogram:** A base-2 logarithmic histogram tracking key length distributions per data type per database, accessible via `INFO`. [src/db.c:70-87]()
*   **Module Meta Bits:** Internal bitmasks allocated inside objects to support custom metadata persistence and retrieval by loadable Redis Modules. [src/cluster.c:98-99]()

Sources: [src/server.h:71-146](), [src/server.c:72-74](), [src/networking.c:50-53](), [src/db.c:49-87](), [src/cluster.c:98-99]()