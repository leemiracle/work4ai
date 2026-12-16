<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [00-RELEASENOTES](00-RELEASENOTES)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile.noble](docker/Dockerfile.noble)
- [modules/MODULES.md](modules/MODULES.md)
- [modules/Makefile](modules/Makefile)
- [modules/README.md](modules/README.md)
- [modules/common.mk](modules/common.mk)
- [modules/docker-install-bundled-module-deps.sh](modules/docker-install-bundled-module-deps.sh)
- [modules/modules.yaml](modules/modules.yaml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/run.sh](scripts/run.sh)
- [scripts/test.sh](scripts/test.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [src/aof.c](src/aof.c)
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
- [src/version.h](src/version.h)

</details>



## Purpose and Scope

This page introduces the Redis codebase, providing a technical summary of its architecture, core components, and the internal mechanisms that enable it to function as a high-performance in-memory data structure store. It covers foundational systems—as well as advanced features introduced in Redis 8.x and 8.10, including Vector Sets, GCRA rate limiting, I/O threading optimizations, the Array data type, compact hashes (`HIMPORT`), `LMOVEM`/`BLMOVEM`, set cardinality commands (`SDIFFCARD`, `SUNIONCARD`), the node-side `BACKUP` system, and extended stream controls (`MAXCOUNT`, `MAXSIZE`, `XNACK`).

Sources: [src/server.h:15-68](), [src/networking.c:121-160](), [src/db.c:35-47](), [src/aof.c:43-72](), [src/rdb.c:86](), [src/debug.c:126-134](), [src/server.h:25]()

---

## What is Redis?

Redis is an in-memory data structure server. All data is stored in RAM for sub-millisecond access latency, with optional durability provided through RDB point-in-time snapshots and an Append-Only File (AOF). While historically single-threaded for command execution, modern Redis utilizes multi-threaded I/O and memory prefetching to maximize throughput.

**Core Capabilities and 8.x/8.10 Enhancements:**

| Capability | Implementation / New in 8.x & 8.10 |
|---|---|
| **Vector Sets** | Similarity search using HNSW (Hierarchical Navigable Small World) graphs, supporting FP32/Q8/BIN quantization. |
| **Array Data Type** | Sparse array implemented in `sparsearray.c` [src/server.h:25]() with a 64-bit index space. Supports aggregate operations (`AROP`) and regex search (`ARGREP`). |
| **Compact Hashes (8.10)** | Hash Template Registry (`OBJ_ENCODING_TMPL_LP`) and `HIMPORT` for bulk insertion into memory-efficient compact hashes [src/rdb.c:86](). |
| **List & Set Extensions (8.10)** | `LMOVEM` / `BLMOVEM` for advanced list movements, and set cardinality checks (`SDIFFCARD`, `SUNIONCARD`). |
| **Rate Limiting** | Native GCRA (Generic Cell Rate Algorithm) implementation for sophisticated traffic shaping [src/debug.c:126-134](). |
| **Streams (8.10)** | New `MAXCOUNT` and `MAXSIZE` arguments for `XREAD` and `XREADGROUP` to cap cumulative reply entries and size, alongside the `XNACK` command. |
| **Persistence (8.10)** | New `BACKUP` command system for node-side backup based on multi-part AOF [src/aof.c:43-72](). |
| **Data Structures** | Strings, Lists, Sets, Sorted Sets, Hashes, Streams, HyperLogLog, Bitmaps, and Geospatial indices [src/server.h:15-68](). |
| **I/O Threading** | Independent `IOThreads` handle reading queries and writing replies independently from the main thread [src/networking.c:140-142](). |

Sources: [src/server.h:15-68](), [src/networking.c:121-160](), [src/db.c:35-47](), [src/aof.c:43-72](), [src/rdb.c:86](), [src/debug.c:126-134](), [src/server.h:25]()

---

## High-Level Architecture

The server entry point is `main()` in [src/server.c](), which initializes the global `struct redisServer server` [src/server.c:85](), loads configuration via `config.c`, and starts the event loop.

Diagram: Overall System Architecture and Code Entities
```mermaid
graph TB
    subgraph "Networking_&_I_O_Space"
        ANET["anet.c<br/>Socket_Helpers"]
        CONN["connection.c<br/>TLS/TCP_Abstraction"]
        NET["networking.c<br/>Client_Management"]
        IOT["iothread.c<br/>Multi-threaded_I/O"]
    end
    
    subgraph "Execution_&_Logic_Space"
        AE["ae.c<br/>Event_Loop"]
        CMD["server.c<br/>processCommand()"]
        ACL["acl.c<br/>Access_Control"]
        PRE["memory_prefetch.c<br/>Execution_Optimization"]
    end
    
    subgraph "Data_Storage_Space"
        DB["db.c<br/>Database_Engine"]
        KVS["kvstore.c<br/>Slot-based_Storage"]
        DICT["dict.c<br/>Hash_Table"]
        OBJ["object.c<br/>robj/kvobj_Management"]
    end
    
    subgraph "8.x_and_8.10_Advanced_Features"
        VEC["vector.c<br/>Vector_Sets_&_HNSW"]
        GCRA["debug.c<br/>Rate_Limiting_GCRA"]
        AOFM["aof.c<br/>AOF_Manifest_System"]
        ARRAY["sparsearray.c<br/>Array_Data_Type"]
        HTMPL["rdb.c<br/>Hash_Template_Registry"]
    end

    AE -->|"File/Time_Events"| NET
    NET --> IOT
    NET --> CMD
    CMD --> ACL
    CMD --> PRE
    CMD --> DB
    DB --> KVS
    KVS --> DICT
    DICT --> OBJ
    DB --> VEC
    DB --> GCRA
    DB --> ARRAY
    DB --> HTMPL
    AOFM --> DB
```

Sources: [src/server.c:81-90](), [src/server.h:50-70](), [src/networking.c:121-150](), [src/db.c:15-30](), [src/aof.c:43-55](), [src/server.h:25](), [src/rdb.c:86]()

---

## Key Runtime Structures

Redis state is encapsulated in a few primary structures. The most critical is the global `server` variable of type `struct redisServer` [src/server.c:85]().

Diagram: Core Data Model and Code Associations
```mermaid
classDiagram
    class redisServer {
        +aeEventLoop *el
        +redisDb *db
        +dict *commands
        +list *clients
        +int io_threads_num
        +long long next_client_id
    }
    class redisDb {
        +kvstore *keys
        +int id
    }
    class client {
        +connection *conn
        +redisDb *db
        +sds querybuf
        +robj **argv
        +int argc
        +uint64_t flags
        +int tid
    }
    class kvobj {
        +unsigned type
        +unsigned encoding
        +void *ptr
        +uint32_t metabits
        +int iskvobj
    }
    class redisCommand {
        +char *fullname
        +redisCommandProc *proc
        +uint64_t flags
        +dict *subcommands_dict
    }
    class sparsearray {
        +uint64_t len
        +uint64_t count
        +void *root
    }

    redisServer --> redisDb : "server.db"
    redisServer --> client : "server.clients"
    redisServer --> redisCommand : "server.commands"
    redisDb --> kvstore : "db.keys"
    client --> redisDb : "client.db"
    client --> redisCommand : "client.cmd"
    kvstore --> kvobj : "dictGetKV()"
    kvobj --> sparsearray : "ptr (if OBJ_ARRAY)"
```

The `redisServer` struct holds the entire state of the instance. The `redisDb` struct manages individual databases, utilizing `kvstore` for efficient slot-based key management [src/server.h:56](). The `client` struct [src/networking.c:122-123]() tracks connection state, query buffers, and parsed arguments. Data is stored as `kvobj` (a specialized `robj`), which supports embedded keys and metadata bits for expiration and other attributes [src/object.c:66-110](). The Array data type is represented by a `sparsearray` struct, pointed to by the `ptr` field of a `kvobj` when its type is `OBJ_ARRAY` [src/server.h:25](), [src/redismodule.h:92]().

Sources: [src/server.h:15-100](), [src/server.c:85](), [src/networking.c:122-140](), [src/object.c:66-110](), [src/server.h:25](), [src/redismodule.h:92]()

---

## Command Request Lifecycle

Commands undergo a structured pipeline from the network socket to the data store.

1. **Ingress**: The `ae.c` event loop detects data on a socket [src/server.h:50]().
2. **Read**: `readQueryFromClient()` in [src/networking.c:133]() reads data into the query buffer.
3. **Parsing**: Protocol data is parsed into `argv` and `argc` within the client structure [src/networking.c:169-172]().
4. **Lookup**: `lookupCommand()` finds the `redisCommand` implementation. The `isCommandReusable` function [src/server.c:111-118]() optimizes this by checking if the previous command can be reused.
5. **Validation**: `processCommand()` performs ACL checks, memory limits, and cluster redirection.
6. **Prefetching**: For batched operations, `memory_prefetch.h` is used to load data into CPU cache before execution [src/server.h:70]().
7. **Execution**: The command's `proc` function is called.
8. **Egress**: Results are buffered via `addReply()` and sent to the client, potentially using `IOThreads` [src/networking.c:141-143]().

Sources: [src/networking.c:122-150](), [src/server.c:111-118](), [src/server.h:50-70]()

---

## Key Source Files Reference

| Component | Files | Role |
|---|---|---|
| **Server Core** | `server.c`, `server.h` | Global state, initialization, and main command dispatcher. |
| **Event Loop** | `ae.c`, `ae.h` | High-performance asynchronous event notification library. |
| **Networking** | `networking.c`, `anet.c`, `connection.c` | Client management, RESP parsing, and transport abstraction. |
| **Storage Engine** | `db.c`, `kvstore.c`, `dict.c` | Key-value store logic, sharding, and hash table implementation. |
| **Persistence** | `rdb.c`, `aof.c` | Disk serialization (RDB) and write-ahead logging (AOF). Includes 8.10 `BACKUP` system and compact hashes [src/rdb.c:86](), [src/aof.c:43-72](). |
| **Data Types** | `object.c`, `t_string.c`, `t_hash.c`, `sparsearray.c` | Object management and core data structure implementations, including the new Array type. |
| **8.x Modules** | `module.c`, `redismodule.h` | Extension system for RediSearch, RedisJSON, etc. |

Sources: [src/server.c:1-35](), [src/networking.c:1-25](), [src/db.c:1-25](), [src/rdb.c:1-100](), [src/aof.c:43-72](), [src/module.c:1-80](), [src/server.h:25]()

---

