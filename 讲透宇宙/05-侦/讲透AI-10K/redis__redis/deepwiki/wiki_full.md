# Page: Overview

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

# Page: Redis Core

# Redis Core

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
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)

</details>



This page provides an overview of the core server architecture in Redis, covering the main entry point, initialization sequence, event-driven I/O loop, client connection management, command processing pipeline, configuration system, access control lists, and client-side caching. 

As a PARENT page, this document outlines the high-level design and relationships between components. For deep implementation details, refer to the child pages linked below.

- [Server Architecture and Lifecycle](#2.1) — Explain the `main()` entry point, server initialization (`initServer`), the global server state structure, and server lifecycle management.
- [Event Loop](#2.2) — Document the `ae.c` event loop implementation, how it handles I/O events, timers, and integrates with `beforeSleep`/`afterSleep` handlers.
- [Client Connection Management](#2.3) — Explain client structure, client creation/destruction, I/O threading model (`iothread.c`), and client state management in `networking.c`, including the multi-threaded I/O architecture.
- [Networking and Connection Abstraction](#2.4) — Document the `anet.c` networking layer, socket operations, connection types (TCP/Unix/TLS), and the connection abstraction in `connection.c`/`tls.c`.
- [Command Processing Pipeline](#2.5) — Explain how commands flow from client input through parsing, lookup, ACL checks, execution, and reply generation. Covers memory prefetching, the `commands/` JSON table and `commands.def` generation.
- [Configuration Management](#2.6) — Document the configuration system in `config.c`, `redis.conf` parsing, runtime `CONFIG GET/SET`, and configuration rewriting.
- [Access Control Lists (ACL)](#2.7) — Explain the ACL system including users, selectors, command permissions, key patterns, and ACL rule evaluation.
- [Client-Side Caching and Tracking](#2.8) — Document the client-side caching protocol, tracking invalidation messages, and the `BCAST`/`OPTIN`/`OPTOUT` modes.

---

## Key Source Files

| File | Primary Responsibility |
|---|---|
| `src/server.h` | Central header defining `redisServer`, `client`, `redisDb`, shared constants, and configuration macros. [src/server.h:15-258]() |
| `src/server.c` | Server entry point `main()`, `initServer()`, periodic cron functions, and global `server` state. [src/server.c:1-210]() |
| `src/networking.c` | Client connection lifecycle, input buffer parsing, query handling, and reply buffer management. [src/networking.c:1-194]() |
| `src/ae.c` | Event loop engine (`aeEventLoop`), file events, time events, and event dispatching. [src/server.h:50]() |
| `src/connection.c` | Unified `ConnectionType` network abstraction layer supporting TCP, Unix sockets, and TLS. [src/networking.c:24]() |
| `src/config.c` | Configuration registry, `redis.conf` parsing, and runtime parameter management via `CONFIG SET/GET`. [src/config.c:1-220]() |
| `src/db.c` | Database operations, key lookups, expiration checks, and key-size histograms. [src/db.c:1-189]() |
| `src/object.c` | Redis object (`robj`, `kvobj`) allocation, embedding optimizations, reference counting, and metadata management. [src/object.c:50-122]() |

Sources: [src/server.h:15-258](), [src/server.c:1-210](), [src/networking.c:1-194](), [src/ae.c:1-50](), [src/connection.c:1-50](), [src/config.c:1-220](), [src/db.c:1-189](), [src/object.c:50-122]()

---

## Architecture Overview

Redis runs primarily as a single-threaded event-driven server, supplemented by background threads for disk I/O, lazy freeing, and optional multi-threaded network I/O. The root of all server state is the global `struct redisServer server` instance [src/server.c:85](). The core event loop (`aeEventLoop` in `server.el`) drives execution by multiplexing file events (network I/O) and time events (periodic maintenance).

Clients connect via TCP, Unix sockets, or TLS, managed through an abstract connection layer. Incoming requests are parsed, checked against Access Control Lists (ACL), and executed against key-value stores (`kvstore`) organized across logical databases (`redisDb`) [src/server.h:55-56]().

Diagram: Core Subsystems Mapped to Code Entities
```mermaid
flowchart TB
    main["main() src/server.c"]
    init["initServer() src/server.c"]
    aemain["aeMain(server.el) src/ae.c"]
    
    subgraph "Event Loop ae.c"
        aepoll["aeProcessEvents()"]
        beforeSleep["beforeSleep()"]
        afterSleep["afterSleep()"]
    end
    
    subgraph "Networking networking.c"
        accept["acceptTcpHandler()"]
        createclient["createClient()"]
        readquery["readQueryFromClient()"]
        processCmd["processCommand()"]
        sendreply["sendReplyToClient()"]
    end
    
    subgraph "Command Execution server.c"
        call["call()"]
        cmdproc["cmd->proc()"]
        propagate["propagateNow()"]
    end
    
    subgraph "Core State Structures"
        serverStruct["struct redisServer server.el server.db server.commands"]
        dbStruct["struct redisDb db->keys kvstore db->expires estore"]
        clientStruct["struct client c->querybuf c->argv c->reply"]
    end
    
    main --> init
    init --> serverStruct
    init --> aemain
    aemain --> beforeSleep
    beforeSleep --> aepoll
    aepoll --> accept
    aepoll --> readquery
    aepoll --> sendreply
    aepoll --> afterSleep
    
    accept --> createclient
    createclient --> clientStruct
    readquery --> processCmd
    processCmd --> call
    call --> cmdproc
    cmdproc --> propagate
    
    call --> dbStruct
    serverStruct --> dbStruct
```
Sources: [src/server.c:82-90](), [src/server.h:50-70](), [src/networking.c:122-150](), [src/db.c:15-30]()

---

## Global Server State

The `redisServer` struct holds runtime configurations, statistics, replication state, cluster data, and client lists [src/server.h:85](). Key components within `server` include:
- `server.el`: The main event loop pointer [src/server.h:50]().
- `server.db`: An array of logical database structures (`redisDb`) [src/server.h:55]().
- `server.clients`: A linked list tracking all active connected clients [src/networking.c:92-98]().
- `server.commands`: A dictionary mapping command names to their descriptors [src/server.h:23]().

Each database (`redisDb`) maintains its keys using `kvstore.c` (slot-based hash tables) and its expirations using `estore.c` [src/server.h:55-57]().

Sources: [src/server.h:23-70](), [src/server.c:85-86](), [src/networking.c:92-99](), [src/db.c:121-147]()

---

## Core Subsystems

### Server Architecture and Lifecycle
The server lifecycle begins in `main()`, which parses command-line arguments, initializes global structures, loads configuration files, and calls `initServer()` to set up sockets, data structures, and the event loop. Shutdown procedures handle graceful draining, persistence saving, and resource cleanup.

For details, see [Server Architecture and Lifecycle](#2.1).
Sources: [src/server.c:1-210]()

### Event Loop
Redis relies on `ae.c` for event-driven programming. The event loop dispatches file events for readable/writable sockets and time events for periodic tasks such as `serverCron()`. It integrates pre-sleep and post-sleep hooks (`beforeSleep`/`afterSleep`) to flush pending writes and process unblocked clients.

For details, see [Event Loop](#2.2).
Sources: [src/server.h:50](), [src/server.c:88-91]()

### Client Connection Management
Clients are represented by the `client` structure [src/server.h:134](), which tracks query buffers, parsed arguments, reply queues, authentication status, and transactional state. Multi-threaded I/O (`iothread.c`) can offload parsing and writing for client connections to worker threads to maximize throughput.

For details, see [Client Connection Management](#2.3).
Sources: [src/networking.c:122-194](), [src/server.h:134-160]()

### Networking and Connection Abstraction
The networking layer uses `anet.c` for low-level socket creation, non-blocking configuration, and TCP keep-alive settings. The connection abstraction layer (`connection.c`, `connection.h`) provides a polymorphic interface supporting TCP sockets, Unix domain sockets, and TLS connections transparently.

For details, see [Networking and Connection Abstraction](#2.4).
Sources: [src/networking.c:24](), [src/server.h:60]()

### Command Processing Pipeline
Commands flow from client input buffers through RESP parsing, command lookup, ACL validation, and execution via `call()`. Redis 8 features memory prefetching mechanisms to optimize key lookups and cache efficiency. Commands are defined via structured declarations (`commands.def` and JSON command tables).

For details, see [Command Processing Pipeline](#2.5).
Sources: [src/server.h:23](), [src/networking.c:111-120]()

### Configuration Management
Configuration handling in `config.c` parses `redis.conf` directives at startup and exposes dynamic configuration changes at runtime through `CONFIG GET` and `CONFIG SET`. It validates parameters and handles configuration rewriting.

For details, see [Configuration Management](#2.6).
Sources: [src/config.c:1-220]()

### Access Control Lists (ACL)
The ACL subsystem manages user accounts, password hashes, selectors, and granular permissions. It enforces command execution rules and key-pattern access restrictions on a per-client basis.

For details, see [Access Control Lists (ACL)](#2.7).
Sources: [src/networking.c:103-120]()

### Client-Side Caching and Tracking
Client-side caching allows clients to store key values locally while Redis tracks keys accessed in tracking mode. When tracked keys are modified, Redis dispatches invalidation messages to maintain consistency using BCAST, OPTIN, or OPTOUT modes.

For details, see [Client-Side Caching and Tracking](#2.8).
Sources: [src/server.h:15-70]()

---

# Page: Server Architecture and Lifecycle

# Server Architecture and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aof.c](src/aof.c)
- [src/childinfo.c](src/childinfo.c)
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

</details>



This document explains the Redis server's entry point (`main()`), initialization sequence (`initServer()`), the global server state structure (`struct redisServer`), and server lifecycle management. It covers how the server starts up, initializes its subsystems, and manages its runtime state until shutdown.

---

## Overview

The Redis server is a single-process, event-driven system built around a global state structure (`struct redisServer`) that holds all runtime configuration and operational data. The server lifecycle follows a well-defined sequence: entry through `main()`, initialization via `initServer()`, event loop execution, and graceful shutdown through coordinated cleanup routines.

Sources: [src/server.c:85-85](), [src/server.h:1165-1989]()

---

## Global Server State

### The redisServer Structure

All server state is centralized in a single global variable `server` of type `struct redisServer`, defined at [src/server.c:85-85]():

```c
struct redisServer server; /* Server global state */
```

This structure contains fields organized into logical groups managing databases, networking, persistence, replication, the event loop, memory policies, statistics, configuration, cluster state, and modules.

Sources: [src/server.c:85-85](), [src/server.h:1165-1989]()

### Server State Initialization Diagram

This diagram bridges natural language concepts to code entities by mapping high-level initialization stages to the specific functions and global variables responsible for populating `struct redisServer`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        MAIN["main()"]
        INIT_CONFIG["initServerConfig()"]
        LOAD_CONFIG["loadServerConfig()"]
        INIT_SERVER["initServer()"]
        GLOBAL["struct redisServer server"]
        CREATE_EL["aeCreateEventLoop()"]
        CREATE_DBS["kvstoreCreate()"]
        LISTEN_SOCKETS["listenToPort()"]
    end

    subgraph "System Initialization Flow"
        MAIN --> INIT_CONFIG
        INIT_CONFIG --> GLOBAL
        LOAD_CONFIG --> GLOBAL
        INIT_CONFIG --> LOAD_CONFIG
        LOAD_CONFIG --> INIT_SERVER
        INIT_SERVER --> GLOBAL
        
        INIT_SERVER -.-> CREATE_EL
        INIT_SERVER -.-> CREATE_DBS
        INIT_SERVER -.-> LISTEN_SOCKETS
    end
```

Sources: [src/server.c:85-85](), [src/server.h:1165-1989]()

---

## Server Entry Point and Initialization

### The main() Function

The Redis server begins execution in the `main()` function [src/server.c:85-112](), which orchestrates configuration parsing, daemonization, and subsystem startup.

```mermaid
graph TD
    START["main(argc, argv)"]
    
    SENTINEL_CHECK{"Sentinel mode?"}
    INIT_CONFIG["initServerConfig()"]
    ACL_INIT["ACLInit()"]
    
    PARSE_OPTS["Parse command line options"]
    LOAD_CONFIG["loadServerConfig()"]
    
    DAEMONIZE{"daemonize enabled?"}
    DAEMON["daemonize()"]
    
    INIT_SERVER["initServer()"]
    LOAD_DATA["loadDataFromDisk()"]
    
    EVENT_LOOP["aeMain(server.el)"]
    
    START --> SENTINEL_CHECK
    SENTINEL_CHECK -->|No| INIT_CONFIG
    SENTINEL_CHECK -->|Yes| INIT_CONFIG
    
    INIT_CONFIG --> ACL_INIT
    ACL_INIT --> PARSE_OPTS
    PARSE_OPTS --> LOAD_CONFIG
    
    LOAD_CONFIG --> DAEMONIZE
    DAEMONIZE -->|Yes| DAEMON
    DAEMONIZE -->|No| INIT_SERVER
    DAEMON --> INIT_SERVER
    
    INIT_SERVER --> LOAD_DATA
    LOAD_DATA --> EVENT_LOOP
```

Sources: [src/server.c:85-112](), [src/server.h:49-49]()

### Initialization Sequence

- **Default Configuration (`initServerConfig`)**: Sets default values for `server` structure fields, such as `server.hz`, `server.port`, `server.bindaddr`, and `server.next_client_id` [src/server.h:136-136](), [src/networking.c:138-139]().
- **Core Server Initialization (`initServer`)**: Installs signal handlers via `setupSignalHandlers()`, creates the event loop via `aeCreateEventLoop()`, initializes databases via `kvstoreCreate()`, binds sockets via `listenToPort()`, initializes background I/O via `bioInit()`, and schedules `serverCron` [src/server.c:74-74](), [src/db.c:121-123](), [src/bio.c:1-1]().

Sources: [src/server.h:136-136](), [src/networking.c:138-139](), [src/db.c:121-123](), [src/bio.c:1-1]()

---

## Database Initialization

Each Redis database is represented by a `redisDb` structure containing primary key stores (`kvstore *keys`), expiration stores (`estore *expires`), hash field expiration buckets (`ebuckets *hexpires`), and tracking structures for blocking and transaction watches [src/server.h:800-850](), [src/server.h:53-53]().

Sources: [src/server.h:800-850](), [src/server.h:53-53](), [src/db.c:121-123]()

---

## Server Lifecycle Management

### Shutdown Process

Shutdown is coordinated through atomic flags. The server checks if a shutdown is pending via `shouldShutdownAsap()` [src/server.c:127-131](), which evaluates `server.shutdown_asap`. Helper functions include `isShutdownInitiated()` [src/server.c:94-94](), `isReadyToShutdown()` [src/server.c:96-96](), and `finishShutdown()` [src/server.c:97-97]().

Sources: [src/server.c:94-131]()

---

## Child Process Management

Background operations like RDB snapshots and AOF rewriting use child processes. The server sets up parent-child communication pipes using `openChildInfoPipe()` [src/childinfo.c:25-33]() and reports metrics via `sendChildInfoGeneric()` [src/childinfo.c:49-99](). Replication-triggered RDB saves are tracked via `RDBGeneratedByReplication` [src/replication.c:59-59]().

Sources: [src/childinfo.c:25-99](), [src/replication.c:59-59](), [src/rdb.c:55-97]()

---

## Summary of Key Structures and Functions

### Critical Global State

| Symbol | Type | Location | Purpose |
|--------|------|----------|---------|
| `server` | `struct redisServer` | [src/server.c:85-85]() | Single global instance holding all server state |
| `shared` | `struct sharedObjectsStruct` | [src/server.c:74-74]() | Pre-allocated commonly used objects |

### Core Initialization and Lifecycle

| Function | Location | Purpose |
|----------|----------|---------|
| `initServer()` | [src/server.c]() | Initializes all subsystems and memory structures |
| `createClient()` | [src/networking.c:122-183]() | Creates a new client state, assigning a unique `id` |
| `linkClient()` | [src/networking.c:91-99]() | Links client to `server.clients` and `server.clients_index` |
| `shouldShutdownAsap()` | [src/server.c:127-131]() | Atomic check for pending shutdown signal |

Sources: [src/server.c:74-85](), [src/networking.c:91-183](), [src/server.h:1165-1989]()

---

# Page: Event Loop

# Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ae.c](src/ae.c)
- [src/ae.h](src/ae.h)
- [src/ae_epoll.c](src/ae_epoll.c)
- [src/ae_evport.c](src/ae_evport.c)
- [src/ae_kqueue.c](src/ae_kqueue.c)
- [src/ae_select.c](src/ae_select.c)
- [src/bio.c](src/bio.c)
- [src/bio.h](src/bio.h)
- [src/monotonic.c](src/monotonic.c)
- [src/monotonic.h](src/monotonic.h)
- [src/redisassert.c](src/redisassert.c)

</details>



## Purpose and Scope

This document describes the Redis event-driven architecture implemented in the `ae.c` library (Asynchronous Event library). The event loop is the core mechanism that enables Redis to handle thousands of concurrent client connections efficiently using a primarily single-threaded model with non-blocking I/O, integrated with multi-threaded I/O for networking.

This page covers the `ae.c` implementation, how it manages file and time events, and its integration with the `beforeSleep` and `afterSleep` handlers within the server lifecycle.

Sources: [src/ae.c:1-11](), [src/ae.h:1-11]()

---

## Event Loop Architecture

### Core Components

The Redis event loop is built on the `ae.c` library, which provides an abstraction over platform-specific I/O multiplexing mechanisms. The event loop manages two primary types of events:

1.  **File Events**: I/O operations on sockets (client connections, replication, cluster bus) using the `aeFileEvent` structure [src/ae.h:52-57]().
2.  **Time Events**: Periodic tasks executed at scheduled intervals using the `aeTimeEvent` structure [src/ae.h:60-70]().

### Code Entity Space Mapping

The following diagram bridges high-level event loop concepts to specific structures and functions in the codebase.

**Diagram: Event Loop Code Entities**

```mermaid
graph TB
    subgraph "Event_Loop_Core"
        EL_struct_aeEventLoop["aeEventLoop"]
        FE_struct_aeFileEvent["aeFileEvent"]
        TE_struct_aeTimeEvent["aeTimeEvent"]
        FI_struct_aeFiredEvent["aeFiredEvent"]
    end
    
    subgraph "Platform_Backends"
        ae_epoll_c["ae_epoll.c"]
        ae_kqueue_c["ae_kqueue.c"]
        ae_select_c["ae_select.c"]
        ae_evport_c["ae_evport.c"]
    end
    
    subgraph "Server_Integration"
        main_func["main()"]
        initServer_func["initServer()"]
        aeMain_func["aeMain()"]
        beforeSleep_func["aeBeforeSleepProc"]
        afterSleep_func["aeBeforeSleepProc"]
    end
    
    EL_struct_aeEventLoop --> FE_struct_aeFileEvent
    EL_struct_aeEventLoop --> TE_struct_aeTimeEvent
    EL_struct_aeEventLoop --> FI_struct_aeFiredEvent
    
    FE_struct_aeFileEvent -.-> ae_epoll_c
    FE_struct_aeFileEvent -.-> ae_kqueue_c
    FE_struct_aeFileEvent -.-> ae_select_c
    FE_struct_aeFileEvent -.-> ae_evport_c
    
    main_func --> initServer_func
    initServer_func --> EL_struct_aeEventLoop
    initServer_func --> TE_struct_aeTimeEvent
    main_func --> aeMain_func
    aeMain_func --> beforeSleep_func
    aeMain_func --> FI_struct_aeFiredEvent
    aeMain_func --> afterSleep_func
```

Sources: [src/ae.h:52-70](), [src/ae.c:47-81](), [src/ae.h:96-117]()

---

## Event Loop Data Structures

### aeEventLoop Structure

The central event loop state is maintained in the `aeEventLoop` structure [src/ae.h:78-93]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `maxfd` | `int` | Highest file descriptor currently registered [src/ae.h:80-80](). |
| `setsize` | `int` | Max number of file descriptors tracked [src/ae.h:81-81](). |
| `timeEventNextId` | `long long` | Next available time event ID [src/ae.h:82-82](). |
| `nevents` | `int` | Size of the `events` and `fired` arrays [src/ae.h:83-83](). |
| `events` | `aeFileEvent *` | Array of registered file events [src/ae.h:84-84](). |
| `fired` | `aeFiredEvent *` | Array of events that were triggered during the last poll [src/ae.h:85-85](). |
| `timeEventHead` | `aeTimeEvent *` | Head of the linked list of registered time events [src/ae.h:86-86](). |
| `stop` | `int` | Flag to stop the event loop [src/ae.h:87-87](). |
| `apidata` | `void *` | This is used for polling API specific data [src/ae.h:88-88](). |
| `beforesleep` | `aeBeforeSleepProc *` | Function called before polling for I/O [src/ae.h:89-89](). |
| `aftersleep` | `aeBeforeSleepProc *` | Function called after polling for I/O [src/ae.h:90-90](). |
| `flags` | `int` | Event loop flags, e.g., `AE_DONT_WAIT` [src/ae.h:91-91](). |
| `privdata` | `void *[3]` | Private data for internal use [src/ae.h:92-92](). |

Sources: [src/ae.h:78-93]()

---

## Event Loop Lifecycle

### Initialization and Execution

The event loop is initialized by `aeCreateEventLoop()` [src/ae.c:47-81]() and driven by `aeMain()` [src/ae.h:110-110](). The loop continues until `eventLoop->stop` is set to 1 [src/ae.c:141-143]().

**Diagram: Event Loop Execution Flow**

```mermaid
sequenceDiagram
    participant S as "main()"
    participant I as "initServer()"
    participant AE as "aeMain()"
    participant P as "aeProcessEvents()"
    participant BS as "beforesleep"
    participant AS as "aftersleep"
    
    S->>I: "Initialize Server"
    I->>AE: "aeCreateEventLoop(setsize)"
    I->>AE: "aeCreateTimeEvent(...)"
    S->>AE: "aeMain(eventLoop)"
    loop "While !eventLoop->stop"
        AE->>AE: "Get current time"
        AE->>AE: "Find nearest time event"
        alt "AE_CALL_BEFORE_SLEEP flag set"
            AE->>BS: "eventLoop->beforesleep()"
        end
        AE->>P: "aeProcessEvents(AE_ALL_EVENTS)"
        P->>P: "Calculate timeout for aeApiPoll"
        P->>P: "aeApiPoll(timeout)"
        P->>P: "Process Fired File Events"
        P->>P: "Process Expired Time Events"
        alt "AE_CALL_AFTER_SLEEP flag set"
            AE->>AS: "eventLoop->aftersleep()"
        end
    end
    AE->>S: "Event loop stopped"
```

Sources: [src/ae.c:47-81](), [src/ae.c:141-143](), [src/ae.h:34-36](), [src/ae.h:110-110]()

---

## File Events

File events map file descriptors to handler functions [src/ae.h:52-57](). Redis primarily uses masks defined in `ae.h`:
*   `AE_READABLE`: Triggered when the descriptor is readable [src/ae.h:22-22]().
*   `AE_WRITABLE`: Triggered when the descriptor is writable [src/ae.h:23-23]().
*   `AE_BARRIER`: Used with `AE_WRITABLE` to prevent the event from firing if `AE_READABLE` already fired in the same iteration [src/ae.h:24-28]().

File events are created using `aeCreateFileEvent()` [src/ae.c:145-179]() and deleted using `aeDeleteFileEvent()` [src/ae.c:181-201]().

### Common Handlers

| Handler | File | Purpose |
| :--- | :--- | :--- |
| `acceptTcpHandler` | `networking.c` | Handles new TCP connections on the listening socket. |
| `readQueryFromClient` | `networking.c` | Reads and parses incoming commands from a client socket. |
| `sendReplyToClient` | `networking.c` | Writes buffered output back to the client. |

Sources: [src/ae.h:22-28](), [src/ae.c:145-201]()

---

## Time Events

Time events are stored in a linked list (`timeEventHead` in `aeEventLoop`) [src/ae.h:86-86](). The event loop checks this list during every iteration. If a time event's scheduled time (`when`) is reached, its `timeProc` is executed [src/ae.h:60-70](). Time events are created with `aeCreateTimeEvent()` [src/ae.h:104-106]() and deleted with `aeDeleteTimeEvent()` [src/ae.h:107-107]().

### serverCron

The most important time event is `serverCron`. It performs periodic maintenance tasks:
*   **Active Expiration**: Deleting keys that have reached their TTL.
*   **Rehashing**: Incrementally resizing hash tables.
*   **Stats Updates**: Updating instantaneous metrics.
*   **Replication Cron**: Managing master-replica timeouts and ACKs.

Sources: [src/ae.h:60-70](), [src/ae.h:86-86](), [src/ae.h:104-107]()

---

## beforeSleep and afterSleep Handlers

These handlers allow the server to perform logic outside the strict event-callback model, optimizing batch operations and coordinating with I/O threads. They are set using `aeSetBeforeSleepProc()` and `aeSetAfterSleepProc()` respectively [src/ae.h:112-113]().

### beforeSleep() Operations

`beforeSleep` is called every time the event loop is about to enter the blocking poll [src/ae.h:89-89](). Its primary tasks include:
1.  **AOF Flushing**: Writing the AOF buffer to disk.
2.  **Cluster Tasks**: Cluster state updates and failover checks.
3.  **Unblocking Clients**: Processing clients that were blocked on keys or modules.
4.  **I/O Thread Coordination**: Handing off client sockets to I/O threads for parallel processing.

### afterSleep() Operations

`afterSleep` is called immediately after the poll returns [src/ae.h:90-90](). It is typically used for updating the server's cached time and collecting metrics immediately after waking up from the I/O multiplexing call.

Sources: [src/ae.h:89-90](), [src/ae.h:112-113]()

---

## Platform-Specific Backends

Redis abstracts the underlying I/O multiplexing via a common API defined in `ae.c`. The implementation is chosen at compile time based on system headers [src/ae.c:30-44]().

| File | OS | Mechanism |
| :--- | :--- | :--- |
| `ae_epoll.c` | Linux | `epoll` [src/ae_epoll.c:1-119]() |
| `ae_kqueue.c` | BSD / macOS | `kqueue` [src/ae_kqueue.c:1-183]() |
| `ae_evport.c` | Solaris | `event ports` [src/ae_evport.c:1-189]() |
| `ae_select.c` | Any | `select` (fallback) [src/ae_select.c:1-91]() |

Each backend implements the `aeApiCreate`, `aeApiResize`, `aeApiFree`, `aeApiAddEvent`, `aeApiDelEvent`, and `aeApiPoll` functions.

Sources: [src/ae.c:30-44](), [src/ae_epoll.c:1-119](), [src/ae_kqueue.c:1-183](), [src/ae_evport.c:1-189](), [src/ae_select.c:1-91]()

---

# Page: Client Connection Management

# Client Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [redis.conf](redis.conf)
- [src/aof.c](src/aof.c)
- [src/config.c](src/config.c)
- [src/db.c](src/db.c)
- [src/debug.c](src/debug.c)
- [src/iothread.c](src/iothread.c)
- [src/memory_prefetch.c](src/memory_prefetch.c)
- [src/memory_prefetch.h](src/memory_prefetch.h)
- [src/module.c](src/module.c)
- [src/networking.c](src/networking.c)
- [src/object.c](src/object.c)
- [src/rdb.c](src/rdb.c)
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)
- [tests/integration/replication-iothreads.tcl](tests/integration/replication-iothreads.tcl)
- [tests/unit/introspection.tcl](tests/unit/introspection.tcl)
- [tests/unit/networking.tcl](tests/unit/networking.tcl)

</details>



This page covers how Redis creates, tracks, reads from, and writes to client connections. It explains the `client` data structure, the lifecycle of a connection from acceptance to teardown, query buffer management, output buffer management, and periodic maintenance. It specifically details the multi-threaded I/O architecture where background I/O threads handle socket operations independently from the main thread.

---

## The `client` Structure

Every connected peer—regular client, replica, Lua pseudo-client, or module pseudo-client—is represented by a `client` struct defined in `src/server.h`.

| Field | Type | Purpose |
|---|---|---|
| `id` | `uint64_t` | Monotonically increasing, globally unique client ID [src/server.h:713]() |
| `conn` | `connection *` | Transport abstraction (TCP / TLS / Unix socket) [src/server.h:724]() |
| `flags` | `uint64_t` | Bitmask of `CLIENT_*` flags [src/server.h:762]() |
| `io_flags` | `uint64_t` | Bitmask of `CLIENT_IO_*` flags for IO thread state [src/server.h:763]() |
| `querybuf` | `sds` | Raw inbound bytes; `NULL` when reusable buffer is in use [src/server.h:740]() |
| `qb_pos` | `size_t` | Consumed position within `querybuf` [src/server.h:739]() |
| `buf` | `char *` | Fixed output buffer [src/server.h:728]() |
| `bufpos` | `int` | Bytes occupied in `buf` [src/server.h:729]() |
| `reply` | `list *` | Overflow `clientReplyBlock` chain [src/server.h:751]() |
| `tid` | `int` | IO thread ID this client is assigned to [src/server.h:714]() |
| `running_tid` | `int` | Thread currently executing operations for this client [src/server.h:715]() |
| `pending_read` | `atomic int` | Flag indicating IO thread has data for main thread [src/server.h:716]() |

Sources: [src/server.h:710-922](), [src/networking.c:122-256]()

---

## Connection Lifecycle

### Accepting Connections

When the server starts, `initServer()` creates listening sockets and registers them with the event loop. When a peer connects, the event loop triggers handlers like `acceptTcpHandler()`. These handlers wrap the raw file descriptor in a `connection` object and call `createClient(conn)` defined in `src/networking.c`.

Diagrammatic mapping of connection acceptance from natural language concepts to concrete code entities:

Title: "Connection Acceptance Flow and Code Entities"
```mermaid
sequenceDiagram
    participant EL as "aeMain() (ae.c)"
    participant AH as "acceptTcpHandler() (networking.c)"
    participant AN as "anetTcpAccept() (anet.c)"
    participant CA as "connCreateAcceptedSocket() (connection.c)"
    participant CC as "createClient() (networking.c)"
    participant LC as "linkClient() (networking.c)"
    participant RS as "connSetReadHandler() (connection.c)"

    EL->>AH: "readable event on listen fd"
    AH->>AN: "anetTcpAccept() -> client fd"
    AN-->>AH: "cfd"
    AH->>CA: "wrap fd in connection"
    CA-->>AH: "conn"
    AH->>CC: "createClient(conn)"
    CC->>CC: "zmalloc(sizeof(client))"
    CC->>CC: "c->id = atomicGetIncr(server.next_client_id)"
    CC->>RS: "connSetReadHandler(conn, readQueryFromClient)"
    CC->>LC: "linkClient(c)"
    LC->>LC: "raxInsert(server.clients_index, id, c)"
```
Sources: [src/networking.c:91-99](), [src/networking.c:122-160](), [src/server.c:2600-2750]()

### Client Creation — `createClient`

`createClient` in `src/networking.c` initializes a new client structure.

1.  **ID Assignment**: Assigns a unique ID using `atomicGetIncr` on `server.next_client_id` [src/networking.c:139-140]().
2.  **Thread Assignment**: Sets `c->tid` and `c->running_tid` to `IOTHREAD_MAIN_THREAD_ID` (0) initially [src/networking.c:141-142]().
3.  **IO Flags**: Sets `c->io_flags` to `CLIENT_IO_READ_ENABLED | CLIENT_IO_WRITE_ENABLED` [src/server.h:474-475]().
4.  **Read Handler**: If a connection exists, registers `readQueryFromClient` as the read callback [src/networking.c:133]().
5.  **Authentication**: Calls `clientSetDefaultAuth(c)` to associate the client with `DefaultUser` [src/networking.c:103-109]().

Sources: [src/networking.c:122-260](), [src/networking.c:103-109](), [src/server.h:474-475]()

---

## Multi-Threaded I/O Architecture

Redis 8.x utilizes a multi-threaded I/O model to offload socket read/write and protocol parsing from the main thread.

### IO Thread Model (`iothread.c`)

The system uses `server.io_threads_num` background threads managed via `iothread.c`.
-   **Main Thread**: Responsible for command execution and coordinating I/O threads.
-   **I/O Threads**: Responsible for reading from sockets, parsing RESP into `argv`, and writing output buffers to sockets.

Title: "Multi-Threaded I/O Architecture and Coordination"
```mermaid
flowchart TD
    subgraph MainThread ["Main Thread (tid=0) (server.c)"]
        A["aeMain() Event Loop (ae.c)"]
        B["handleClientsWithPendingReads() (networking.c)"]
        C["executeCommand() (server.c)"]
        D["handleClientsWithPendingWrites() (networking.c)"]
    end

    subgraph IOThreads ["IO Threads (tid > 0) (iothread.c)"]
        E["ioThreadMain() (iothread.c)"]
        F["readQueryFromClient() (networking.c)"]
        G["writeToClient() (networking.c)"]
    end

    A --> B
    B -->|Assign Clients| E
    E --> F
    F -->|Set CLIENT_IO_PENDING_COMMAND| MainThread
    MainThread --> C
    C -->|Populate Output Buffers| D
    D -->|Assign Clients| E
    E --> G
```
Sources: [src/networking.c:42-45](), [src/replication.c:121-175](), [src/server.h:150-165]()

### Reusable Query Buffer

To minimize memory fragmentation and allocation overhead, I/O threads utilize thread-local reusable query buffers.
-   `thread_reusable_qb`: A thread-local SDS buffer used by the I/O thread to read data from multiple clients [src/networking.c:43]().
-   `CLIENT_IO_REUSABLE_QUERYBUFFER`: A flag indicating the client is currently borrowing the thread-local buffer instead of owning a private `querybuf` [src/server.h:477]().

Sources: [src/networking.c:43](), [src/server.h:477]()

### Client Distribution

Clients are assigned to I/O threads via round-robin distribution. `server.io_threads_clients_num[tid]` tracks the load per thread [src/networking.c:143](). Replicas are specifically handled to ensure they are returned to I/O threads if they have pending data via `putReplicasInPendingClientsToIOThreads()` [src/replication.c:132-175]().

Sources: [src/networking.c:143](), [src/replication.c:132-175]()

---

## Reading and Writing

### Input Processing

1.  **`readQueryFromClient`**: Called by an I/O thread (or main thread if I/O threads are disabled). It reads data into `c->querybuf` or the reusable buffer [src/networking.c:133]().
2.  **`processInputBuffer`**: Parses raw bytes into RESP commands. If a complete command is parsed, it sets `CLIENT_IO_PENDING_COMMAND` [src/server.h:476]().
3.  **Execution**: The main thread detects the pending command and executes it via the command processing pipeline.

Sources: [src/networking.c:133-134](), [src/server.h:476]()

### Output Processing

1.  **`addReply`**: Command execution appends data to `c->buf` or the `c->reply` list.
2.  **`putClientInPendingWriteQueue`**: Clients with data to send are added to `server.clients_pending_write`.
3.  **`handleClientsWithPendingWrites`**: In `beforeSleep()`, the main thread distributes these clients to I/O threads for socket writing.

Sources: [src/replication.c:132-175]()

---

## Client State Management

Clients transition through states represented by bitflags in `c->flags` and `c->io_flags`.

| IO Flag | Description |
|---|---|
| `CLIENT_IO_READ_ENABLED` | Client is allowed to read from socket [src/server.h:474]() |
| `CLIENT_IO_WRITE_ENABLED` | Client is allowed to write to socket [src/server.h:475]() |
| `CLIENT_IO_PENDING_COMMAND` | A command is fully parsed and ready for the main thread [src/server.h:476]() |
| `CLIENT_IO_PROCESSING` | I/O thread is currently working on this client [src/server.h:478]() |

Sources: [src/server.h:474-478]()

### Periodic Maintenance (`clientsCron`)

`clientsCron` in `src/server.c` performs background cleanup:
-   **Query Buffer Trimming**: Shrinks large, idle query buffers.
-   **Output Buffer Trimming**: `clientsCronResizeOutputBuffer()` adjusts `c->buf` size based on recent peaks [src/networking.c:156]().
-   **Timeout Handling**: Closes clients that have exceeded `server.maxidletime`.

Sources: [src/networking.c:50-88](), [src/networking.c:156]()

---

# Page: Networking and Connection Abstraction

# Networking and Connection Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/anet.c](src/anet.c)
- [src/anet.h](src/anet.h)
- [src/connection.c](src/connection.c)
- [src/connection.h](src/connection.h)
- [src/crc16.c](src/crc16.c)
- [src/socket.c](src/socket.c)
- [src/syncio.c](src/syncio.c)
- [src/tls.c](src/tls.c)
- [src/unix.c](src/unix.c)

</details>



## Purpose and Scope

This page describes the two networking layers in Redis:

1.  **`anet.c`** — a thin wrapper over POSIX socket system calls; handles socket creation, binding, accepting, option configuration, and hostname resolution [src/anet.c:1-35]().
2.  **Connection abstraction** (`connection.h`, `connection.c`, `socket.c`, `unix.c`, `tls.c`) — a vtable-based polymorphism layer that exposes a uniform `connection` interface over TCP, Unix domain sockets, and TLS transports [src/connection.c:1-25](), [src/connection.h:11-25]().

For information on how the event loop drives I/O readiness notifications, see [Event Loop](2.2). For how the server allocates `client` structs and manages per-client read/write buffers, see [Client Connection Management](2.3).

Sources: [src/anet.c:1-35](), [src/connection.c:1-25](), [src/connection.h:11-25]()

---

## Architecture Overview

Redis uses a two-layer networking design. The outer layer (the `ConnectionType` abstraction) is transport-agnostic. The inner layer (`anet.c`) handles raw POSIX socket I/O [src/connection.h:47-102](), [src/anet.c:1-35]().

Title: "Networking Architecture and Code Entities"
```mermaid
graph TB
    callers["Callers: networking.c / cluster.c / replication.c"]

    subgraph abstraction["Connection Abstraction (connection.h + connection.c)"]
        inlines["connRead / connWrite / connAccept / connConnect\nconnSetReadHandler / connSetWriteHandler"]
        registry["connTypes[] — global ConnectionType* array\nCONN_TYPE_MAX = 8 slots"]
    end

    subgraph impls["ConnectionType Implementations"]
        CT_Socket["CT_Socket — socket.c\nCONN_TYPE_SOCKET = tcp"]
        CT_Unix["CT_Unix — unix.c\nCONN_TYPE_UNIX = unix"]
        CT_TLS["CT_TLS — tls.c\nCONN_TYPE_TLS = tls"]
    end

    subgraph anetlayer["anet.c — Low-level socket utilities"]
        anetfns["anetTcpServer / anetUnixServer / anetTcpAccept\nanetNonBlock / anetKeepAlive / anetResolve"]
    end

    ae["ae.c — aeCreateFileEvent / aeDeleteFileEvent / aeWait"]

    callers --> inlines
    inlines --> registry
    registry --> CT_Socket
    registry --> CT_Unix
    registry --> CT_TLS
    CT_Socket --> anetlayer
    CT_Unix --> anetlayer
    CT_TLS --> anetlayer
    CT_Socket --> ae
    CT_Unix --> ae
    CT_TLS --> ae
```

Sources: [src/connection.h:25-113](), [src/connection.c:30-59](), [src/anet.c:1-50](), [src/tls.c:13-45]()

---

## `anet.c` — Low-Level Socket Layer

`src/anet.c` provides thin wrappers around POSIX socket APIs. All functions write error descriptions into a caller-supplied `char *err` buffer (length `ANET_ERR_LEN` = 256) and return `ANET_OK` (0) or `ANET_ERR` (-1) [src/anet.h:16-18](), [src/anet.c:35-43]().

### Socket Creation and Listening

| Function | Description |
| :--- | :--- |
| `anetTcpServer` | IPv4 TCP listening socket via `socket` + `bind` + `listen` [src/anet.h:38](). |
| `anetTcp6Server` | IPv6 TCP listening socket; sets `IPV6_V6ONLY` [src/anet.h:39](). |
| `anetUnixServer` | Unix domain listening socket; applies file permission via `chmod` [src/anet.h:40](). |

Sources: [src/anet.h:38-40](), [src/anet.c:45-52]()

### Connection Establishment

| Function | Description |
| :--- | :--- |
| `anetTcpNonBlockConnect` | Non-blocking TCP connect [src/anet.h:34](). |
| `anetTcpNonBlockBestEffortBindConnect` | Non-blocking TCP connect with optional source address binding [src/anet.h:35](). |

Sources: [src/anet.h:34-35]()

### Accept

| Function | Description |
| :--- | :--- |
| `anetTcpAccept` | Accepts a TCP connection; fills peer IP string and port [src/anet.h:41](). |
| `anetUnixAccept` | Accepts a Unix socket connection [src/anet.h:42](). |

Sources: [src/anet.h:41-42]()

### Socket Options

| Function | Effect |
| :--- | :--- |
| `anetNonBlock` | Sets `O_NONBLOCK` via `fcntl(F_SETFL)` [src/anet.c:82-84](). |
| `anetBlock` | Clears `O_NONBLOCK` [src/anet.c:86-88](). |
| `anetCloexec` | Sets `FD_CLOEXEC` via `fcntl(F_SETFD)` [src/anet.c:93-111](). |
| `anetKeepAlive` | Enables `SO_KEEPALIVE` + configures idle/interval/count [src/anet.c:115-138](). |
| `anetEnableTcpNoDelay` | Sets `TCP_NODELAY` = 1 (disables Nagle algorithm) [src/anet.h:46](). |

Sources: [src/anet.c:82-138](), [src/anet.h:43-51]()

### Hostname Resolution

`anetResolve(err, host, ipbuf, ipbuf_len, flags)` calls `getaddrinfo` and writes the resolved IP address string into `ipbuf` [src/anet.h:37]().

| Flag | Effect |
| :--- | :--- |
| `ANET_IP_ONLY` | Only accepts numeric IP strings [src/anet.h:22](). |
| `ANET_PREFER_IPV4` | Prefers IPv4; falls back to IPv6 on failure [src/anet.h:23](). |
| `ANET_PREFER_IPV6` | Prefers IPv6; falls back to IPv4 on failure [src/anet.h:24](). |

Sources: [src/anet.h:21-25](), [src/anet.h:37]()

---

## Connection Abstraction Layer

### The `ConnectionType` Vtable

`ConnectionType` is a struct of function pointers defined in `src/connection.h`. Every transport (TCP, Unix, TLS) provides a static instance of this struct [src/connection.h:47-102]().

Methods by category:

| Category | Methods |
| :--- | :--- |
| **Type identity** | `get_type` [src/connection.h:49]() |
| **Lifecycle** | `init`, `cleanup`, `configure` [src/connection.h:52-54]() |
| **Listening** | `listen`, `accept_handler`, `ae_handler`, `addr`, `is_local` [src/connection.h:57-61]() |
| **Connection management** | `conn_create`, `conn_create_accepted`, `shutdown`, `close` [src/connection.h:64-67]() |
| **Connection establishment** | `connect`, `blocking_connect`, `accept` [src/connection.h:70-72]() |
| **Async I/O** | `read`, `write`, `writev`, `set_read_handler`, `set_write_handler` [src/connection.h:75-79]() |
| **Synchronous I/O** | `sync_write`, `sync_read`, `sync_readline` [src/connection.h:81-83]() |
| **Event loop** | `unbind_event_loop`, `rebind_event_loop` [src/connection.h:86-87]() |
| **Buffered data** | `has_pending_data`, `process_pending_data` [src/connection.h:90-91]() |
| **TLS specific** | `get_peer_cert`, `set_verify_name` [src/connection.h:94-101]() |
| **Authentication** | `get_peer_username` [src/connection.h:97]() |

Sources: [src/connection.h:47-102]()

### The `connection` Struct

Every live connection is a heap-allocated `connection` struct [src/connection.h:104-117]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `type` | `ConnectionType *` | Vtable pointer; determines all dispatch [src/connection.h:105](). |
| `state` | `ConnectionState` | Current lifecycle state (NONE, CONNECTING, etc) [src/connection.h:106](). |
| `fd` | `int` | OS file descriptor; `-1` before socket is created [src/connection.h:108](). |
| `flags` | `short` | `CONN_FLAG_CLOSE_SCHEDULED`, `CONN_FLAG_WRITE_BARRIER` [src/connection.h:109](). |
| `refs` | `short` | Reference count to defer free when inside a handler [src/connection.h:110](). |
| `el` | `aeEventLoop *` | Event loop this connection is registered with [src/connection.h:113](). |
| `private_data` | `void *` | Reserved for transport-specific extensions (e.g., `SSL *`) [src/connection.h:112](). |

Sources: [src/connection.h:104-117]()

### Connection State Machine

Title: "Connection State Transitions"
```mermaid
stateDiagram-v2
    [*] --> CONN_STATE_NONE : "connCreateSocket()"
    CONN_STATE_NONE --> CONN_STATE_CONNECTING : "connConnect()"
    CONN_STATE_NONE --> CONN_STATE_ACCEPTING : "connCreateAcceptedSocket()"
    CONN_STATE_CONNECTING --> CONN_STATE_CONNECTED : "AE_WRITABLE, error=0"
    CONN_STATE_CONNECTING --> CONN_STATE_ERROR : "Connect failed"
    CONN_STATE_ACCEPTING --> CONN_STATE_CONNECTED : "connAccept() success"
    CONN_STATE_CONNECTED --> CONN_STATE_CLOSED : "read() returns 0"
    CONN_STATE_CONNECTED --> CONN_STATE_ERROR : "I/O error"
    CONN_STATE_CLOSED --> [*]
    CONN_STATE_ERROR --> [*]
```

Sources: [src/connection.h:28-35](), [src/socket.c:57-191]()

### Inline API Wrappers

`connection.h` exposes `static inline` functions that dispatch through `conn->type->*` [src/connection.h:150-350]().

| Wrapper | Dispatches to |
| :--- | :--- |
| `connRead` | `type->read` [src/connection.h:207]() |
| `connWrite` | `type->write` [src/connection.h:181]() |
| `connAccept` | `type->accept` [src/connection.h:150]() |
| `connConnect` | `type->connect` [src/connection.h:172]() |
| `connClose` | `type->close` [src/connection.h:258]() |

Sources: [src/connection.h:150-350]()

---

## Type Registry (`connection.c`)

### Registration

`connection.c` maintains a module-level array `connTypes` of size `CONN_TYPE_MAX` (8) [src/connection.c:30-32]().

`connTypeInitialize()` registers built-in types:
1. `RedisRegisterConnectionTypeSocket` (TCP) [src/connection.c:63]()
2. `RedisRegisterConnectionTypeTLS` (TLS, if enabled) [src/connection.c:66]()
3. `RedisRegisterConnectionTypeUnix` (Unix) [src/connection.c:70]()

Sources: [src/connection.c:30-73]()

### Type Lookup

| Accessor | Returns |
| :--- | :--- |
| `connectionTypeTcp()` | Cached `CT_Socket *` [src/connection.c:93]() |
| `connectionTypeUnix()` | Cached `CT_Unix *` [src/connection.c:121]() |
| `connectionTypeTls()` | Cached `CT_TLS *` [src/connection.c:106]() |

Sources: [src/connection.c:93-129]()

---

## TLS Implementation (`tls.c`)

TLS support uses OpenSSL. It provides the `CT_TLS` implementation and manages global OpenSSL initialization [src/tls.c:19-30](), [src/tls.c:158-182]().

* **Contexts**: Maintains `redis_tls_ctx` (server) and `redis_tls_client_ctx` (client) [src/tls.c:68-69]().
* **Lifecycle**: `tlsInit` handles OpenSSL seeding and locking callbacks for versions < 1.1.0 [src/tls.c:147-171]().
* **Configuration**: `parseProtocolsConfig` handles string-to-flag conversion for `tls-protocols` (e.g., "tlsv1.2 tlsv1.3") [src/tls.c:71-104]().

Sources: [src/tls.c:19-182]()

---

## Implementation Summary

Title: "Connection Type Implementation Mapping"
```mermaid
graph LR
    CT["ConnectionType\nconnection.h:47-102"]

    subgraph socketimpl["socket.c — CT_Socket"]
        S1["connSocketRead / connSocketWrite / connSocketWritev"]
        S2["connSocketEventHandler"]
        S3["connSocketAcceptHandler"]
        S4["anetTcpNonBlockBestEffortBindConnect\nanetTcpAccept"]
    end

    subgraph uniximpl["unix.c — CT_Unix"]
        U1["connUnixListen -> anetUnixServer"]
        U2["connUnixAcceptHandler -> anetUnixAccept"]
        U3["I/O delegates to connectionTypeTcp()"]
    end

    subgraph tlsimpl["tls.c — CT_TLS"]
        T1["tlsInit / tlsCleanup"]
        T2["redis_tls_ctx / redis_tls_client_ctx"]
        T3["parseProtocolsConfig"]
    end

    CT --> socketimpl
    CT --> uniximpl
    CT --> tlsimpl
```

Sources: [src/connection.h:47-102](), [src/socket.c:1-191](), [src/unix.c:1-182](), [src/tls.c:19-202]()

---

# Page: Command Processing Pipeline

# Command Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [redis.conf](redis.conf)
- [src/commands.c](src/commands.c)
- [src/commands.def](src/commands.def)
- [src/commands/lcs.json](src/commands/lcs.json)
- [src/commands/pfdebug.json](src/commands/pfdebug.json)
- [src/commands/renamenx.json](src/commands/renamenx.json)
- [src/commands/restore-asking.json](src/commands/restore-asking.json)
- [src/commands/watch.json](src/commands/watch.json)
- [src/config.c](src/config.c)
- [src/iothread.c](src/iothread.c)
- [src/memory_prefetch.c](src/memory_prefetch.c)
- [src/memory_prefetch.h](src/memory_prefetch.h)
- [src/timeout.c](src/timeout.c)
- [tests/integration/replication-iothreads.tcl](tests/integration/replication-iothreads.tcl)
- [tests/unit/introspection.tcl](tests/unit/introspection.tcl)
- [utils/generate-command-code.py](utils/generate-command-code.py)
- [utils/generate-commands-json.py](utils/generate-commands-json.py)

</details>



This page describes how Redis transforms raw network bytes into executed commands and buffered replies. It covers RESP protocol parsing, command table lookup and code generation (`commands.def` and `commands/` JSON tables), pre-execution validation, ACL permission enforcement, command dispatch, reply buffering, and the memory prefetching optimization used in Redis 8.x for batched command execution.

---

## Overview & Architecture Flow

The command processing pipeline is a sequential set of stages executed during an event loop iteration. Every client request flows from socket reads through parser state machines, lookup tables, guard checks, memory prefetching, execution, and reply generation.

**Command Processing Pipeline — Code Entity Map**

```mermaid
flowchart TD
    A["Socket readable event\nae.c / aeCreateFileEvent"] --> B["readQueryFromClient\nsrc/networking.c"]
    B --> C["Append to client->querybuf"]
    C --> D["processInputBuffer\nsrc/networking.c"]
    D --> E{"client->reqtype"}
    E -->|"PROTO_REQ_INLINE"| F["processInlineBuffer\nsrc/networking.c"]
    E -->|"PROTO_REQ_MULTIBULK"| G["processMultibulkBuffer\nsrc/networking.c"]
    F --> H["Populate client->argv / client->argc"]
    G --> H
    H --> I["processCommand\nsrc/server.c"]
    I --> J["Command lookup\nlookupCommand"]
    J --> K["Pre-execution checks\nauthRequired / ACL / arity"]
    K --> L["call\nsrc/server.c"]
    L --> M["cmd->proc(c)"]
    M --> N["addReply*\nsrc/networking.c"]
    N --> O["handleClientsWithPendingWrites\nsrc/networking.c"]
    O --> P["writeToClient / sendReplyToClient\nsrc/networking.c"]
```

Sources: `[src/server.c:85-85]`, `[src/server.h:50-50]`, `[src/networking.c:122-135]`

---

## Stage 1 — Reading Input from the Socket

`readQueryFromClient` in `src/networking.c` is the registered `aeFileEvent` read handler invoked when a client socket has readable data `[src/networking.c:133-133]`. It reads raw bytes directly into the client query buffer.

Clients utilize either a private SDS buffer (`client->querybuf`) or a thread-local reusable buffer (`thread_reusable_qb`) when `client->querybuf == NULL` to minimize memory allocation overhead during high-throughput ingest `[src/networking.c:43-46]`. Once data is appended, `processInputBuffer` is invoked `[src/networking.c:129-135]`.

Sources: `[src/networking.c:43-46]`, `[src/networking.c:129-135]`, `[src/networking.c:164-167]`

---

## Stage 2 — RESP Protocol Parsing

`processInputBuffer` in `src/networking.c` drives a parsing state machine consuming `client->querybuf` starting at `client->qb_pos` `[src/networking.c:165-165]`. Two primary wire protocols are supported:

| Mode | Constant | Trigger Condition |
|------|----------|-------------------|
| Inline | `PROTO_REQ_INLINE` (1) | First byte is not `*` |
| Multi-bulk (RESP) | `PROTO_REQ_MULTIBULK` (2) | First byte is `*` |

### Inline Protocol
`processInlineBuffer` parses space-separated command tokens terminated by a newline (`\n`), serving human-readable diagnostic connections.

### RESP Multi-Bulk Protocol
`processMultibulkBuffer` parses standard RESP arrays. State is maintained across incremental network reads using client fields:
- `client->multibulklen` — number of remaining bulk arguments in the current array `[src/networking.c:185-185]`.
- `client->bulklen` — byte length of the current string argument being accumulated `[src/networking.c:186-186]`.

When all arguments are read, `client->argc` and `client->argv` (`robj**`) are populated `[src/networking.c:169-170]`, and execution proceeds to `processCommand`.

Sources: `[src/networking.c:168-175]`, `[src/networking.c:185-186]`

---

## Stage 3 — Command Table Lookup & Generation

`processCommand` resolves `client->argv[0]` to a `redisCommand` structure using the command table.

### Command Table and Registry Generation
Command metadata is authored in JSON files under `src/commands/` (e.g., `src/commands/renamenx.json`) `[src/commands/renamenx.json:1-86]`. The build script `utils/generate-command-code.py` transforms these JSON manifests into `src/commands.def`, which defines command argument tables, key specifications (`keySpec`), flags, and access control categories `[src/commands.def:1-32]`. `src/commands.c` includes `commands.def` to construct the global `redisCommand` table `[src/commands.c:1-14]`.

### Caching Lookup Optimization
To avoid dictionary lookup overhead on repetitive commands from the same client, `isCommandReusable` in `src/server.c` checks if the current command matches the previously executed single-word command structure `[src/server.c:110-117]`.

Sources: `[src/server.c:110-117]`, `[src/commands.def:1-32]`, `[src/commands.c:1-14]`, `[utils/generate-command-code.py:1-40]`

---

## Stage 4 — Pre-Execution Guard Checks

Before invoking command procedures, `processCommand` enforces validation checks:

1. **Authentication:** `authRequired` checks `client->authenticated` `[src/networking.c:111-120]`. Unauthenticated clients are rejected unless the default user has `USER_FLAG_NOPASS` `[src/networking.c:107-108]`.
2. **Arity:** `cmd->arity` validates argument count constraints.
3. **ACL Permissions:** User access rules are verified against command bits, key patterns, and Pub/Sub channels.
4. **Cluster Routing:** When `server.cluster_enabled` is active, keys are checked against slot ownership, potentially triggering `MOVED` or `ASK` redirects.

Sources: `[src/networking.c:103-120]`, `[src/server.h:114-117]`

---

## Stage 5 — Memory Prefetching Optimization

Redis 8.x introduces software pipelined memory prefetching (`src/memory_prefetch.c` and `src/memory_prefetch.h`) to amortize cache-miss latency during batched command execution (pipelines and `MULTI/EXEC`) `[src/memory_prefetch.c:1-16]`.

When multiple commands are queued in `client->pending_cmds`, `dictPrefetcher` advances lookups through a finite state machine (FSM), issuing CPU prefetch instructions (`redis_prefetch_read`) for upcoming hash buckets and dictionary entries before actual key lookup execution `[src/memory_prefetch.c:48-96]`.

**Dict Prefetch State Machine — Code Entity Map**

```mermaid
flowchart TD
    A["start"] --> B["PREFETCH_BUCKET\ndictPrefetchBucket"]
    B -->|"bucket found"| C["PREFETCH_ENTRY"]
    C -->|"entry found"| D["PREFETCH_ENTRY_KEY"]
    D --> E["PREFETCH_ENTRY_VALUE"]
    E --> F["PREFETCH_DONE\ndictPrefetchMarkDone"]
    B -->|"no more tables"| F
```

Sources: `[src/memory_prefetch.c:28-91]`, `[src/memory_prefetch.h:1-20]`

---

## Stage 6 — Command Execution (`call`)

The `call` function in `src/server.c` handles command execution:
1. Binds `server.current_client` to the active client `[src/server.c:121-121]`.
2. Executes `cmd->proc(c)`, invoking the specific command implementation.
3. Handles slowlog recording, latency monitoring, and replication/AOF propagation if data mutations occurred.

Sources: `[src/server.c:120-121]`, `[src/server.h:23-23]`

---

## Stage 7 — Reply Buffering and Flushing

Command procedures format responses using `addReply` families, appending output to `client->buf` (fixed 16KB buffer) or `client->reply` (linked list of `clientReplyBlock`) `[src/networking.c:136-154]`.

Replies are flushed during the event loop idle phase (`beforeSleep`) via `handleClientsWithPendingWrites`. If socket buffers fill up, `sendReplyToClient` is registered as a writable `aeFileEvent` handler `[src/networking.c:154-162]`.

Sources: `[src/networking.c:78-87]`, `[src/networking.c:136-162]`, `[src/networking.c:188-189]`

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [redis.conf](redis.conf)
- [src/config.c](src/config.c)
- [src/iothread.c](src/iothread.c)
- [src/memory_prefetch.c](src/memory_prefetch.c)
- [src/memory_prefetch.h](src/memory_prefetch.h)
- [tests/integration/replication-iothreads.tcl](tests/integration/replication-iothreads.tcl)
- [tests/unit/introspection.tcl](tests/unit/introspection.tcl)

</details>



## Purpose and Scope

The configuration system in `[src/config.c:1-14]()` manages the complete lifecycle of server parameters, ranging from the initial parsing of `redis.conf` at startup to runtime modification via `CONFIG SET` and persistent synchronization via `CONFIG REWRITE`. It bridges human-readable configuration directives to the internal `server` global state defined in `[src/server.h:84-85]()`. The system supports multiple data types (numeric, boolean, enum, SDS), validation callbacks, and side-effect application logic.

Sources: `[src/config.c:1-14]()`, `[src/server.h:84-85]()`

---

## Configuration Registry and Type System

All configuration parameters are managed through a central registry of configuration structures. These structures define how each directive is stored, validated, and updated.

### Configuration Data Structures

The configuration system utilizes specialized data structures to manage distinct value types:

| Type | Data Structure | Description |
| :--- | :--- | :--- |
| **Boolean** | `boolConfigData` | Maps "yes/no" values to an integer pointer (`int *config`), with an optional validation function `[src/config.c:201-205]()`. |
| **String** | `stringConfigData` | Manages heap-allocated C strings (`char **config`), supporting default values and empty-to-null conversions `[src/config.c:207-212]()`. |
| **Enum** | `configEnum` | Maps string representations to integer constants via lookup tables `[src/config.c:39-182]()`. |
| **Numeric** | `numericType` | Handles various integer types with bounds checking and scaling capabilities `[src/config.c:218-249]()`. |

### Configuration Enumerations

Enums map textual configuration settings to internal constants. Examples include:
*   `maxmemory_policy_enum`: Maps eviction policies such as `volatile-lru` or `allkeys-lfu` to constants like `MAXMEMORY_VOLATILE_LRU` `[src/config.c:39-51]()`.
*   `loglevel_enum`: Maps logging levels (`debug`, `verbose`, `notice`, `warning`) to internal constants like `LL_DEBUG` `[src/config.c:66-73]()`.
*   `aof_fsync_enum`: Maps AOF persistence fsync policies (`everysec`, `always`, `no`) `[src/config.c:83-88]()`.
*   `cluster_slot_stats_enum`: Manages slot-based statistics collection options (`no`, `yes`, `cpu`, `net`, `mem`) `[src/config.c:99-106]()`.

**Diagram: Configuration Code Entities**

This diagram maps natural language configuration concepts to the specific C structures and global variables used in `[src/config.c:1-250]()` and `[src/server.h:84-180]()`.

```mermaid
classDiagram
    class redisServer {
        +long_long maxmemory
        +int verbosity
        +char* logfile
        +int tcpkeepalive
        +int aof_state
    }
    class standardConfig {
        +char* name
        +configType type
        +typeData data
    }
    class typeData {
        +numericConfigData numeric
        +boolConfigData bool
        +stringConfigData s_string
        +enumConfigData enum_data
    }
    class numericConfigData {
        +void* config
        +long_long lower_bound
        +long_long upper_bound
    }

    standardConfig "1" --> "1" typeData : "contains"
    typeData "1" --> "1" numericConfigData : "as_member"
    numericConfigData ..> redisServer : "references_field_in"
```
Sources: `[src/config.c:39-250]`, `[src/server.h:84-180]()`

---

## Configuration Loading and Parsing

### Startup Pipeline

When the server starts up, it establishes compiled-in defaults before parsing configuration files:

1.  **Defaults**: Static defaults are initialized in functions like `initServerConfig()` in `[src/server.c:85]()`.
2.  **`loadServerConfig()`**: The primary entry point for file-based configuration. It opens the configuration file path supplied via command-line arguments.
3.  **Parsing**: The parser processes configuration lines sequentially, dispatching special directives such as `include` `[redis.conf:20-45]()` and `loadmodule` `[redis.conf:47-55]()` to dedicated handlers.

**Diagram: Configuration Data Flow**

This diagram illustrates the control flow from file-based or command-line configuration input to the internal server state update via `[src/config.c]()`.

```mermaid
flowchart TD
    A["redis-server redis.conf"] --> B["main()"]
    B --> C["initServerConfig()"]
    C --> D["Set compiled-in defaults"]
    B --> E["loadServerConfig()"]
    E --> F["Read redis.conf into buffer"]
    F --> G["loadServerConfigFromString()"]
    G --> H{"Line Dispatcher"}
    H -->|"include"| I["Recursive loadServerConfig()"]
    H -->|"loadmodule"| J["queueLoadModule()"]
    H -->|"generic directive"| K["lookupConfig()"]
    K --> L["typeInterface.set()"]
    L --> M["Update redisServer global struct"]
```
Sources: `[src/config.c:1-28]()`, `[src/server.c:85]`, `[src/server.h:136-158]`, `[redis.conf:20-55]()`

---

## Runtime Configuration Management

### CONFIG SET and CONFIG GET

The `CONFIG SET` command allows administrators to modify parameters at runtime without restarting the server. It performs validation using type-specific validation callbacks and immediately propagates changes to affected subsystems (e.g., updating memory limits or eviction policies). `CONFIG GET` reads the current value directly from the `server` state structure or subsystem getters.

### CONFIG REWRITE

`CONFIG REWRITE` synchronizes the on-disk `redis.conf` file with current in-memory configurations. It reads the existing configuration file to preserve structure, comments, and unmanaged lines, while updating modified configuration directives. To ensure atomicity, it writes to a temporary file in the same directory and performs an atomic `rename()` operation. Note that `include` directives are explicitly excluded from rewriting to prevent overwriting modular configuration fragments `[redis.conf:27-30]()`.

Sources: `[src/config.c:1-14]`, `[src/db.c:53-66]`, `[redis.conf:27-30]()`

---

## Subsystem Impact & Server State Mapping

Configuration directives directly update fields in the global `server` struct, altering runtime behaviors across various server subsystems:

| Config Directive | Server Field | Subsystem Impact |
| :--- | :--- | :--- |
| `maxmemory` | `server.maxmemory` | Enforced by eviction and memory tracking routines in `[src/db.c:63-66]()`. |
| `loglevel` | `server.verbosity` | Filters log emission severity in `[src/server.c:144]()`. |
| `tcp-keepalive` | `server.tcpkeepalive` | Configures socket keepalive parameters in `[src/networking.c:131-135]()`. |
| `appendonly` | `server.aof_state` | Toggles AOF persistence state and manifest management in `[src/aof.c:48-72]()`. |
| `repl-compression` | `server.repl_compression` | Adjusts synchronization compression levels in `[src/replication.c:68-80]()`. |

Sources: `[src/server.h:85]`, `[src/networking.c:131-135]`, `[src/server.c:144]`, `[src/db.c:63-66]`, `[src/aof.c:48-72]`, `[src/replication.c:68-80]()`

---

# Page: Access Control Lists (ACL)

# Access Control Lists (ACL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/acl.c](src/acl.c)
- [src/commands/georadius.json](src/commands/georadius.json)
- [src/commands/georadiusbymember.json](src/commands/georadiusbymember.json)
- [src/commands/xread.json](src/commands/xread.json)
- [src/commands/xreadgroup.json](src/commands/xreadgroup.json)
- [tests/assets/user.acl](tests/assets/user.acl)
- [tests/unit/acl-v2.tcl](tests/unit/acl-v2.tcl)
- [tests/unit/acl.tcl](tests/unit/acl.tcl)
- [tests/unit/auth.tcl](tests/unit/auth.tcl)

</details>



This page documents the ACL subsystem in Redis, implemented primarily in `src/acl.c`: how users are represented in memory, how command permissions and key/channel patterns are stored, how passwords are hashed and authenticated, and how the security log (`ACLLog`) operates.

For how ACL checks fit into command dispatch, see [Command Processing Pipeline](). For configuration directives such as `aclfile`, `acllog-max-len`, and `acl-pubsub-default`, see [Configuration Management]().

---

## Global State

All global state for the ACL subsystem is housed in `src/acl.c`:

| Variable | Type | Purpose |
|---|---|---|
| `Users` | `rax *` | Radix tree mapping usernames to `user *` structures [src/acl.c:23](). |
| `DefaultUser` | `user *` | Global reference to the default user assigned to every new connection before `AUTH` or `HELLO` [src/acl.c:25-28](). |
| `UsersToLoad` | `list *` | List of user definitions parsed from the configuration file, deferred until module initialization completes [src/acl.c:30-36](). |
| `ACLLog` | `list *` | Ring buffer storing recent permission-denial records [src/acl.c:37-38](). |
| `ACLLogEntryCount` | `long long` | Running counter of total ACL log entries created [src/acl.c:40](). |
| `commandId` | `rax *` (static) | Radix tree mapping command name strings to numeric command IDs used in permission bitmaps [src/acl.c:42](). |
| `nextid` | `unsigned long` (static) | Counter for the next unassigned command ID [src/acl.c:44](). |

Sources: [src/acl.c:23-44]()

---

## Data Structures and Core Types

### The `user` Struct

Each user entry points to a `user` struct allocated via `ACLCreateUser` [src/acl.c:423-444]().

| Field | Type | Description |
|---|---|---|
| `name` | `sds` | Username string. |
| `flags` | `uint64_t` (atomic) | `USER_FLAG_*` bitfield (enabled/disabled, `nopass`, payload sanitization). |
| `passwords` | `list *` | List of SHA-256 hexadecimal password hashes (`sds`). |
| `selectors` | `list *` | Ordered list of `aclSelector *` structures; the first is always the root selector. |
| `acl_string` | `robj *` | Cached string form of the ACL configuration. |

**User Flags** ([src/acl.c:128-139]()):
* `USER_FLAG_ENABLED` (`on`): User may authenticate.
* `USER_FLAG_DISABLED` (`off`): User is blocked from authenticating.
* `USER_FLAG_NOPASS` (`nopass`): Password check is bypassed.
* `USER_FLAG_SANITIZE_PAYLOAD` (`sanitize-payload`): RDB payload sanitization enabled.
* `USER_FLAG_SANITIZE_PAYLOAD_SKIP` (`skip-sanitize-payload`): RDB payload sanitization disabled.

### The `aclSelector` Struct

Selectors define isolated rule contexts. All command, key, and channel permissions reside inside selectors rather than directly on the user struct.

```c
typedef struct {
    uint32_t  flags;                                 /* SELECTOR_FLAG_* */
    uint64_t  allowed_commands[USER_COMMAND_BITS_COUNT/64]; 
    sds     **allowed_firstargs;                     /* argv[1] restrictions per command ID */
    list     *patterns;                              /* list of keyPattern* */
    list     *channels;                              /* list of SDS channel glob patterns */
    sds       command_rules;                         /* ordered textual rule log */
} aclSelector;
```
*(Defined in [src/acl.c:153-176]())*

**Selector Flags** ([src/acl.c:141-150]()):
* `SELECTOR_FLAG_ALLKEYS` (`allkeys`): Access to every key without pattern matching.
* `SELECTOR_FLAG_ALLCHANNELS` (`allchannels`): Access to every Pub/Sub channel.
* `SELECTOR_FLAG_ALLCOMMANDS` (`allcommands`): Access to all commands.

### The `keyPattern` Struct

Key permissions are governed by `keyPattern` items stored in a selector's `patterns` list [src/acl.c:295-306]():

```c
typedef struct {
    int  flags;    /* ACL_ALL_PERMISSION | ACL_READ_PERMISSION | ACL_WRITE_PERMISSION */
    sds  pattern;  /* glob pattern matched against key names */
} keyPattern;
```

Sources: [src/acl.c:128-176](), [src/acl.c:295-306](), [src/acl.c:423-444]()

---

## Architecture and Entity Relationships

The following diagram bridges the natural language conceptual model of the ACL system to the underlying code entities in `src/acl.c` and `server.h`:

Title: "ACL System Code Entity Relationships"
```mermaid
graph TD
    subgraph CodeSpace ["Code Entity Space (src/acl.c / server.h)"]
        G1["rax* Users"] -->|maps name to| U["struct user"]
        G2["user* DefaultUser"] --> U
        U --> US["list* selectors"]
        U --> UP["list* passwords"]
        US --> S1["aclSelector* (Root)"]
        US --> S2["aclSelector* (Selectors)"]
        S1 --> AC["uint64_t allowed_commands[]"]
        S1 --> AF["sds** allowed_firstargs"]
        S1 --> PAT["list* patterns"]
        PAT --> KP["struct keyPattern {flags, pattern}"]
        S1 --> CHAN["list* channels"]
        S1 --> CR["sds command_rules"]
    end

    subgraph NaturalSpace ["Natural Language Space"]
        NS1["User Accounts"] --> G1
        NS2["Default Connection User"] --> G2
        NS3["Command Permission Bitmaps"] --> AC
        NS4["Key Patterns (~glob, %R~glob)"] --> KP
    end

    NS1 -.-> G1
    NS2 -.-> G2
    NS3 -.-> AC
    NS4 -.-> KP
```
Sources: [src/acl.c:23-44](), [src/acl.c:128-176](), [src/acl.c:295-306]()

---

## Command Categories

Commands are categorized into functional groups stored as bitflags in `redisCommand->acl_categories` and evaluated via `ACLCommandCategories` [src/acl.c:48-109](). Up to 64 categories are supported (`ACL_MAX_CATEGORIES`), with module-added categories occupying higher bits [src/acl.c:96-102]().

| Category Group | Rule Token | Representative Commands |
|---|---|---|
| Keyspace | `+@keyspace` | `DEL`, `EXISTS`, `TYPE`, `KEYS` |
| Read / Write | `+@read` / `+@write` | `GET`, `SET`, `INCR` |
| Data Types | `+@string`, `+@hash`, `+@list`, `+@set`, `+@sortedset`, `+@stream`, `+@array` | `APPEND`, `HSET`, `LPUSH`, `SADD`, `ZADD`, `XADD`, `AR.CREATE` |
| Pub/Sub | `+@pubsub` | `PUBLISH`, `SUBSCRIBE`, `SPUBLISH` |
| Admin & Dangerous | `+@admin`, `+@dangerous` | `CONFIG`, `DEBUG`, `FLUSHALL` |
| Connection & Scripting | `+@connection`, `+@scripting` | `AUTH`, `CLIENT`, `EVAL`, `FUNCTION` |

Categories are queried via `ACLGetCommandCategoryFlagByName` [src/acl.c:260-267]().

Sources: [src/acl.c:48-109](), [src/acl.c:260-267]()

---

## Rule Parsing and Evaluation Flow

When modifying users via `ACL SETUSER` or loading configuration files, `ACLSetUser` processes rule tokens sequentially. The rule evaluation and execution path can be mapped directly to core C functions in `src/acl.c`:

Title: "ACL Execution and Rule Processing Flow"
```mermaid
flowchart TD
    subgraph RuleExecution ["Rule Processing (src/acl.c)"]
        RC["Client Command Input"] --> AC["ACLCheckAllPerm()"]
        AC --> IT["Iterate selectors: user->selectors"]
        IT --> SC{"SELECTOR_FLAG_ALLCOMMANDS\nor reserved bit?"}
        SC -->|Yes| KC["Skip command bitmap check"]
        SC -->|No| CB["ACLGetSelectorCommandBit() on allowed_commands"]
        CB -->|Bit clear| FA["Check allowed_firstargs[id] for argv[1] match"]
        FA -->|No match| NXT["Try next selector"]
        CB -->|Bit set| KC
        FA -->|Match| KC
        KC --> KP{"SELECTOR_FLAG_ALLKEYS?"}
        KP -->|Yes| CHK["Check Pub/Sub channels"]
        KP -->|No| KPM["Match key arguments against keyPattern list"]
        KPM -->|Denied| NXT
        KPM -->|Allowed| CHK
        CHK -->|Pass| OK["ALLOW — Execute Command"]
        CHK -->|Fail| NXT
        NXT -->|More selectors| IT
        NXT -->|No more selectors| DENY["DENY — Reply -NOPERM & Log to ACLLog"]
    end
```
Sources: [src/acl.c:542-553](), [src/acl.c:620-717](), [src/acl.c:908-914]()

---

## Password Hashing and Authentication

Passwords are never stored in plaintext:
1. `ACLHashPassword(cleartext, len)` computes a SHA-256 digest, converting it to a 64-character lowercase hex string [src/acl.c:196-209]().
2. The hex string is appended to `user->passwords`.
3. During `AUTH`, provided passwords are hashed and compared in constant time via `time_independent_strcmp` [src/acl.c:215-223]().
4. Pre-hashed passwords can be added directly using `#<64-hex>` and validated via `ACLCheckPasswordHash` [src/acl.c:225-240]().

Sources: [src/acl.c:196-240]()

---

## Security Log (`ACLLog`)

Permission rejections generate security audit entries stored in `ACLLog` [src/acl.c:37-40](). Each entry records:
* Denial reason (`CMD`, `KEY`, `CHANNEL`, `AUTH`).
* Connection context and username.
* The denied target entity name.
* Repetition count.

Log capacity is bounded by `acllog-max-len`, dropping oldest entries when overflow occurs.

Sources: [src/acl.c:37-40]()

---

## Module Integration

Extensions and modules integrate with the ACL subsystem via:
1. **Dynamic Categories**: `ACLAddCommandCategory` registers custom categories for module commands [src/acl.c:96-102]().
2. **Bitmap Recomputation**: `ACLRecomputeCommandBitsFromCommandRulesAllUsers` rebuilds permission bitmaps when modules register new commands [src/acl.c:673-706]().
3. **Deferred Loading**: Users parsed during early startup are queued in `UsersToLoad` until modules finish loading [src/acl.c:30-36]().

Sources: [src/acl.c:30-36](), [src/acl.c:96-102](), [src/acl.c:673-706]()

---

# Page: Client-Side Caching and Tracking

# Client-Side Caching and Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tracking.c](src/tracking.c)
- [tests/README.md](tests/README.md)
- [tests/support/cluster.tcl](tests/support/cluster.tcl)
- [tests/support/redis.tcl](tests/support/redis.tcl)
- [tests/support/response_transformers.tcl](tests/support/response_transformers.tcl)
- [tests/unit/protocol.tcl](tests/unit/protocol.tcl)
- [tests/unit/tracking.tcl](tests/unit/tracking.tcl)
- [tests/unit/type/incr.tcl](tests/unit/type/incr.tcl)

</details>



## Purpose and Scope

Client-side caching allows Redis clients to cache query results locally and receive invalidation notifications when cached keys are modified on the server. The tracking subsystem monitors which keys each client has accessed and sends invalidation notifications, enabling clients to maintain consistent local caches without polling.

This document covers the tracking protocol, tracking modes (`OPTIN`/`OPTOUT`/`BCAST`), invalidation message flow, and the internal implementation using radix trees for key and prefix management.

Sources: [src/tracking.c:1-23]()

---

## Overview

Client-side caching in Redis works by having the server track which keys each client has read, then proactively notify clients when those keys are modified. This eliminates the need for clients to implement Time-To-Live (TTL) based cache expiration or periodic polling.

The tracking system supports three primary modes:
- **OPTIN**: Clients explicitly opt-in to track specific keys using `CLIENT CACHING YES`.
- **OPTOUT**: All keys are tracked unless the client opts out with `CLIENT CACHING NO`.
- **BCAST (Broadcast)**: Clients subscribe to key prefixes and receive all invalidations matching those prefixes, regardless of whether they recently fetched the key.

Sources: [src/tracking.c:13-23]()

---

## Tracking Modes and Client Flags

### Client Tracking Flags

The tracking state for each client is maintained through flags in the `client` structure defined in `server.h`:

| Flag | Constant | Description |
|------|----------|-------------|
| Tracking Enabled | `CLIENT_TRACKING` | Client has enabled key tracking. |
| Broadcast Mode | `CLIENT_TRACKING_BCAST` | Client is using broadcast mode with prefix matching. |
| Opt-in Mode | `CLIENT_TRACKING_OPTIN` | Client must explicitly mark keys to track with `CACHING YES`. |
| Opt-out Mode | `CLIENT_TRACKING_OPTOUT` | All keys are tracked unless explicitly excluded with `CACHING NO`. |
| Caching Directive | `CLIENT_TRACKING_CACHING` | The `CACHING YES/NO` directive was given for the next command. |
| No Loop | `CLIENT_TRACKING_NOLOOP` | Don't send invalidations for keys this client modifies itself. |
| Broken Redirect | `CLIENT_TRACKING_BROKEN_REDIR` | Redirection target client is invalid or closed. |

Sources: [src/tracking.c:75-81]()

### Tracking Mode Behavior

Title: Tracking Modes Execution Flow
```mermaid
graph TB
    subgraph "OPTIN_Mode"
        ClientSendsTrackingOnOptin["ClientSendsTrackingOnOptin"] -- "CLIENT TRACKING ON OPTIN" --> ClientSendsCachingYes["ClientSendsCachingYes"]
        ClientSendsCachingYes -- "CACHING YES" --> TrackSpecificKey["TrackSpecificKey"]
    end

    subgraph "OPTOUT_Mode"
        ClientSendsTrackingOn["ClientSendsTrackingOn"] -- "CLIENT TRACKING ON" --> TrackAllAccessedKeys["TrackAllAccessedKeys"]
        TrackAllAccessedKeys -- "CACHING NO" --> SkipSpecificKey["SkipSpecificKey"]
    end

    subgraph "BCAST_Mode"
        ClientSendsTrackingBcast["ClientSendsTrackingBcast"] -- "CLIENT TRACKING ON BCAST PREFIX" --> ServerTracksPrefixTable["ServerTracksPrefixTable"]
        ServerTracksPrefixTable -- "PrefixTable lookup" --> BroadcastModifications["BroadcastModifications"]
    end
```

Sources: [src/tracking.c:13-23](), [src/tracking.c:137-156]()

---

## Architecture and Data Structures

### Global Tracking Tables

Redis uses two primary global structures in `tracking.c` to manage invalidations:

1.  **`TrackingTable`**: A radix tree (`rax`) where keys point to another radix tree containing client IDs. This is used for standard (non-broadcast) tracking. [src/tracking.c:24-24]()
2.  **`PrefixTable`**: A radix tree mapping prefixes to a `bcastState` structure. This structure tracks which clients are interested in a prefix and which keys were modified during the current event loop cycle. [src/tracking.c:25-39]()

### Code Entity Mapping: Client and Tracking

This diagram bridges the high-level client state with the specific data structures used in `src/tracking.c` and defined in `src/server.h`.

Title: Client and Tracking Data Structures
```mermaid
graph LR
    subgraph "ClientStructure"
        client["client"] -- "flags & CLIENT_TRACKING" --> client_tracking_prefixes["client_tracking_prefixes"]
    end

    subgraph "TrackingCodeEntities"
        TrackingTable["TrackingTable"] -- "rax*" --> PrefixTable["PrefixTable"]
        PrefixTable -- "rax*" --> bcastState["bcastState"]
        bcastState -- "keys & clients" --> raxStruct["rax*"]
    end

    client_tracking_prefixes -- "enableBcastTrackingForPrefix" --> PrefixTable
    TrackingTable -- "tracks keys per client ID" --> TrackingTableTotalItems["TrackingTableTotalItems"]
```

Sources: [src/tracking.c:24-39](), [src/tracking.c:50-72](), [src/tracking.c:137-157]()

---

## Implementation Details

### Enabling and Disabling Tracking

Tracking is enabled via tracking commands that configure the client flags. When a client disables tracking or disconnects, `disableTracking` is called. For `BCAST` mode, it iterates through `c->client_tracking_prefixes` and removes the client from the `PrefixTable`. For standard mode, cleanup is lazy: the client ID remains in the `TrackingTable` until an invalidation event occurs or the entry is evicted. [src/tracking.c:41-82]()

Sources: [src/tracking.c:41-82]()

### The Tracking Table (`TrackingTable`)

In standard mode, when a key is accessed, the client ID is added to the `TrackingTable`. To prevent unbounded memory growth, the server limits the total number of tracked keys via `server.tracking_table_max_keys`. [tests/unit/tracking.tcl:35-35]()

- **Key Addition**: Handled during command execution if tracking is active for the client.
- **Lazy Cleanup**: As noted, `disableTracking` does not immediately scrub the `TrackingTable` to avoid $O(N)$ costs during disconnection. [src/tracking.c:41-47]()

Sources: [src/tracking.c:41-47](), [tests/unit/tracking.tcl:35-35]()

### Broadcast Mode (`BCAST`)

Broadcast mode avoids per-key tracking by using the `PrefixTable`.
- **Collision Detection**: The function `checkPrefixCollisionsOrReply` ensures that a single client does not register overlapping prefixes (e.g., "abc" and "abcd") to avoid redundant notifications. [src/tracking.c:94-133]()
- **Notification Batching**: Modifications are tracked in `bcastState->keys` and flushed at the end of the event loop to group multiple changes to the same prefix into fewer messages. [src/tracking.c:35-39]()

Sources: [src/tracking.c:35-133](), [tests/unit/tracking.tcl:35-35]()

---

## Invalidation Flow

### Key Modification Logic

When a key is modified (e.g., `SET`, `DEL`, `EXPIRE`), the server must notify interested clients. This logic is typically triggered via modification events.

Title: Invalidation Message Flow
```mermaid
sequenceDiagram
    participant S as "ServerCore (signalModifiedKey)"
    participant T as "tracking.c (TrackingTable / PrefixTable)"
    participant C as "client (Target Connection)"

    S->>T: "Check tracking_clients > 0"
    T->>T: "Lookup key in TrackingTable or PrefixTable"
    T->>T: "Check CLIENT_TRACKING_NOLOOP & CLIENT_TRACKING_BROKEN_REDIR"
    alt Redirect Active
        T->>C: "Send Invalidation via redirection ID"
    else Direct
        T->>C: "Send Invalidation to client directly"
    end
```

Sources: [src/tracking.c:17-23](), [src/tracking.c:41-81](), [src/tracking.c:158-164]()

### Redirection

Invalidation messages can be redirected to a different client ID. This is common for RESP2 clients that cannot receive out-of-band "push" messages on the main connection. They instead use a second connection in Pub/Sub mode to receive invalidations on the `__redis__:invalidate` channel. [tests/unit/tracking.tcl:5-9]()

Sources: [tests/unit/tracking.tcl:5-9]()

---

## Memory Management and Limits

The server tracks the total number of items in the tracking table using `TrackingTableTotalItems`. [src/tracking.c:26-29]()

- **Max Keys**: Configurable via `tracking-table-max-keys`. When the limit is reached, Redis evicts existing tracking entries (sending invalidations) to make room for new ones. [tests/unit/tracking.tcl:35-35]()
- **Prefix Management**: Prefixes are stored in the `PrefixTable` using `bcastState`. When the last client unsubscribes from a prefix, the `bcastState` and the prefix entry are freed. [src/tracking.c:61-67]()

Sources: [src/tracking.c:26-67](), [tests/unit/tracking.tcl:35-35]()

---

## Testing Tracking Behavior

The Redis test suite includes comprehensive tracking tests in `tests/unit/tracking.tcl`. These tests verify:
- **Redirection**: Ensuring messages reach the correct sub-client. [tests/unit/tracking.tcl:39-41]()
- **BCAST Prefixes**: Verifying that only keys matching the prefix trigger invalidations. [tests/unit/tracking.tcl:71-88]()
- **NOLOOP**: Confirming that a client does not receive an invalidation for its own write. [tests/unit/tracking.tcl:97-110]()
- **Expiration**: Ensuring that both active and lazy expiration trigger invalidation messages. [tests/unit/tracking.tcl:126-150]()
- **RESP3 Invalidation**: Validating that RESP3 clients receive invalidations as push messages. [tests/unit/tracking.tcl:174-181]()

Sources: [tests/unit/tracking.tcl:1-191]()

---

# Page: Data Storage and Management

# Data Storage and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/defrag.c](src/defrag.c)
- [src/dict.c](src/dict.c)
- [src/dict.h](src/dict.h)
- [src/kvstore.c](src/kvstore.c)
- [src/kvstore.h](src/kvstore.h)
- [src/sort.c](src/sort.c)
- [src/t_hash.c](src/t_hash.c)
- [src/t_list.c](src/t_list.c)
- [src/t_set.c](src/t_set.c)
- [src/t_zset.c](src/t_zset.c)
- [tests/unit/client-eviction.tcl](tests/unit/client-eviction.tcl)
- [tests/unit/maxmemory.tcl](tests/unit/maxmemory.tcl)
- [tests/unit/memefficiency.tcl](tests/unit/memefficiency.tcl)
- [tests/unit/replybufsize.tcl](tests/unit/replybufsize.tcl)
- [tests/unit/sort.tcl](tests/unit/sort.tcl)
- [tests/unit/type/hash-field-expire.tcl](tests/unit/type/hash-field-expire.tcl)
- [tests/unit/type/hash.tcl](tests/unit/type/hash.tcl)
- [tests/unit/type/list.tcl](tests/unit/type/list.tcl)
- [tests/unit/type/set.tcl](tests/unit/type/set.tcl)
- [tests/unit/type/zset.tcl](tests/unit/type/zset.tcl)

</details>



## Purpose and Scope

This document provides a high-level overview of how Redis stores and manages data, bridging high-level data types down to low-level memory encodings. It outlines the foundational container structures (`kvstore` and `dict`), memory-efficient compact representations, and links to specialized child pages for deep technical details.

For detailed implementations of standard types, see [Core Data Types Implementation](#3.1). For streaming structures, see [Streams and Consumer Groups](#3.2). For hash table internals, see [Dictionary and Key-Value Store](#3.3). For compact encodings, see [Compact Data Structures](#3.4). For geospatial indexing, see [Geospatial Data](#3.5). For cardinality estimation and bitfields, see [HyperLogLog and Bitfield](#3.6). For similarity search, see [Vector Sets](#3.7). For sparse array structures, see [Array Data Type](#3.8).

---

## Storage Architecture Overview

Redis organizes data in a hierarchical storage stack. High-level commands interact with typed Redis objects (`robj`), which dynamically select internal encodings based on data size and type configuration. These objects are housed within multi-dictionary containers (`kvstore`) that partition keyspaces by database and cluster hash slots.

### Diagram: Storage Hierarchy to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        NL_KEYS["Key-Value Database"]
        NL_HASH["Hash Datastructure"]
        NL_SET["Set Datastructure"]
        NL_ZSET["Sorted Set Datastructure"]
    end

    subgraph CodeSpace["Code Entity Space"]
        DB["redisDb (server.h)"]
        KVSTORE["kvstore (kvstore.h)"]
        DICT["dict (dict.h)"]
        ROBJ["robj / kvobj (server.h)"]
        ENTRY_HASH["entryHashDictType (t_hash.c)"]
        OPS_SET["setTypeOps (t_set.c)"]
        ZSL["zskiplist (t_zset.c)"]
    end

    NL_KEYS --> DB
    DB --> KVSTORE
    KVSTORE --> DICT
    DICT --> ROBJ
    
    NL_HASH --> ENTRY_HASH
    NL_SET --> OPS_SET
    NL_ZSET --> ZSL
```
**Sources:** [src/server.h:51-68](), [src/dict.h:68-70](), [src/kvstore.h:1-30]()

---

## Dictionary and Key-Value Store

The foundational building block of Redis storage is the hash table implementation defined in `dict.c` and managed across keyspaces via `kvstore.c`.

### Hash Tables (`dict.c`)
The `dict` structure uses chained hash tables supporting incremental rehashing to avoid latency spikes during expansion or shrinking [src/dict.h:1-200](). To optimize memory for sets and hashes (where values are embedded or omitted), `dict` utilizes pointer tagging (`ENTRY_PTR_IS_ODD_KEY`, `ENTRY_PTR_IS_EVEN_KEY`) to store keys directly in bucket slots without allocating a separate `dictEntry` [src/dict.h:15-39]().

### Multi-Dictionary Containers (`kvstore.c`)
`kvstore` wraps multiple dictionaries to facilitate keyspace isolation, database partitioning, and Redis Cluster slot sharding [src/db.c:70-159](). It also tracks memory allocation and key-size histograms (`keysizes_hist`) for introspection via the `INFO` command.

For deep implementation details, see [Dictionary and Key-Value Store](#3.3).

**Sources:** [src/dict.h:15-39](), [src/dict.c:49-65](), [src/db.c:70-131]()

---

## Encoding Strategies and Compact Structures

To minimize memory overhead, Redis employs compact encodings for small objects, automatically converting them to larger pointer-based structures when thresholds are exceeded.

### Diagram: Encoding Selection and Conversion

```mermaid
graph TB
    subgraph Input["Object Input"]
        CMD["Client Command"]
    end

    subgraph ObjectLayer["Redis Object (robj)"]
        ROBJ["robj->encoding"]
    end

    subgraph Encodings["Low-Level Encodings"]
        INTSET["intset.c<br/>(OBJ_ENCODING_INTSET)"]
        LISTPACK["listpack.c<br/>(OBJ_ENCODING_LISTPACK)"]
        QUICKLIST["quicklist.c<br/>(OBJ_ENCODING_QUICKLIST)"]
        SKIPLIST["t_zset.c<br/>(OBJ_ENCODING_SKIPLIST)"]
        HT["dict.c<br/>(OBJ_ENCODING_HT)"]
    end

    CMD --> ROBJ
    ROBJ -->|Small Integers| INTSET
    ROBJ -->|Compact Sequential| LISTPACK
    ROBJ -->|Exceeds Limits| QUICKLIST
    ROBJ -->|Sorted Set B+Tree/Skip| SKIPLIST
    ROBJ -->|Large / Hashed| HT
```
**Sources:** [src/server.h:83-93](), [src/object.c:50-75]()

### Key Compact Data Structures
- **Listpack (`listpack.c`)**: A contiguous memory structure replacing legacy ziplists, used for small hashes, sets, sorted sets, and stream nodes.
- **Intset (`intset.c`)**: A memory-efficient integer array used exclusively for small integer sets [src/rdb.c:22]().
- **Quicklist (`quicklist.c`)**: A doubly-linked list of `listpack` nodes, balancing memory locality with efficient node insertion/deletion [src/server.h:64-65]().
- **Sparse Array (`sparsearray.c`)**: A two-level directory and slice-based structure providing a 64-bit sparse array space for the Array data type [src/server.h:25]().

For details, see [Compact Data Structures](#3.4) and [Array Data Type](#3.8).

**Sources:** [src/server.h:25](), [src/server.h:64-65](), [src/rdb.c:22]()

---

## Data Types Summary

Redis provides a rich set of high-level data types, each backed by specific encoding strategies:

| Data Type | Primary Encodings | Child Page Reference |
|-----------|-------------------|----------------------|
| **Strings** | `RAW`, `EMBSTR`, `INT` | [Core Data Types Implementation](#3.1) |
| **Hashes** | `LISTPACK`, `TMPL_LP`, `HT` | [Core Data Types Implementation](#3.1) |
| **Lists** | `LISTPACK`, `QUICKLIST` | [Core Data Types Implementation](#3.1) |
| **Sets** | `INTSET`, `LISTPACK`, `HT` | [Core Data Types Implementation](#3.1) |
| **Sorted Sets**| `LISTPACK`, `SKIPLIST` | [Core Data Types Implementation](#3.1) |
| **Streams** | `STREAM` (Radix tree + listpack) | [Streams and Consumer Groups](#3.2) |
| **Geospatial** | Sorted Sets (`ZSET`) + Geohash | [Geospatial Data](#3.5) |
| **HyperLogLog**| Raw string / Dense / Sparse representation | [HyperLogLog and Bitfield](#3.6) |
| **Vector Sets**| HNSW Graph (`OBJ_ENCODING_VECTOR`) | [Vector Sets](#3.7) |
| **Array** | `OBJ_ENCODING_SPARSEARRAY` | [Array Data Type](#3.8) |

**Sources:** [src/server.h:83-93](), [src/db.c:16]()

---

# Page: Core Data Types Implementation

# Core Data Types Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/blmovem.json](src/commands/blmovem.json)
- [src/commands/lmovem.json](src/commands/lmovem.json)
- [src/sort.c](src/sort.c)
- [src/t_hash.c](src/t_hash.c)
- [src/t_list.c](src/t_list.c)
- [src/t_set.c](src/t_set.c)
- [src/t_string.c](src/t_string.c)
- [src/t_zset.c](src/t_zset.c)
- [tests/modules/blockonkeys.c](tests/modules/blockonkeys.c)
- [tests/modules/getkeys.c](tests/modules/getkeys.c)
- [tests/modules/hash.c](tests/modules/hash.c)
- [tests/modules/keyspace_events.c](tests/modules/keyspace_events.c)
- [tests/modules/keyspecs.c](tests/modules/keyspecs.c)
- [tests/modules/postnotifications.c](tests/modules/postnotifications.c)
- [tests/modules/subcommands.c](tests/modules/subcommands.c)
- [tests/unit/introspection-2.tcl](tests/unit/introspection-2.tcl)
- [tests/unit/moduleapi/async_rm_call.tcl](tests/unit/moduleapi/async_rm_call.tcl)
- [tests/unit/moduleapi/blockonkeys.tcl](tests/unit/moduleapi/blockonkeys.tcl)
- [tests/unit/moduleapi/cmdintrospection.tcl](tests/unit/moduleapi/cmdintrospection.tcl)
- [tests/unit/moduleapi/getkeys.tcl](tests/unit/moduleapi/getkeys.tcl)
- [tests/unit/moduleapi/hash.tcl](tests/unit/moduleapi/hash.tcl)
- [tests/unit/moduleapi/keyspace_events.tcl](tests/unit/moduleapi/keyspace_events.tcl)
- [tests/unit/moduleapi/keyspecs.tcl](tests/unit/moduleapi/keyspecs.tcl)
- [tests/unit/moduleapi/postnotifications.tcl](tests/unit/moduleapi/postnotifications.tcl)
- [tests/unit/moduleapi/subcommands.tcl](tests/unit/moduleapi/subcommands.tcl)
- [tests/unit/sort.tcl](tests/unit/sort.tcl)
- [tests/unit/type/hash-field-expire.tcl](tests/unit/type/hash-field-expire.tcl)
- [tests/unit/type/hash-templates.tcl](tests/unit/type/hash-templates.tcl)
- [tests/unit/type/hash.tcl](tests/unit/type/hash.tcl)
- [tests/unit/type/list-4.tcl](tests/unit/type/list-4.tcl)
- [tests/unit/type/list.tcl](tests/unit/type/list.tcl)
- [tests/unit/type/set.tcl](tests/unit/type/set.tcl)
- [tests/unit/type/string.tcl](tests/unit/type/string.tcl)
- [tests/unit/type/zset.tcl](tests/unit/type/zset.tcl)

</details>



## Purpose and Scope

This document covers the implementation of the core data types in the Redis codebase: strings, hashes, lists, sets, and sorted sets. It details internal representations, encoding strategies, and operations implemented across the `src/t_*.c` source files. This includes coverage of Redis 8.x and 8.10 features such as Hash Field Expiration (HFE), compact hash encoding via the Hash Template Registry (`OBJ_ENCODING_TMPL_LP`), bulk hash import (`HIMPORT`), conditional string operations, and atomic multi-list movements (`LMOVEM` / `BLMOVEM`).

## Overview

Redis implements each data type using multiple internal encodings to optimize memory usage and performance based on data size and access patterns.

### Data Type to File Mapping

| Data Type | Implementation File | Primary Encodings |
|-----------|-------------------|-------------------|
| String | `src/t_string.c` | `OBJ_ENCODING_RAW`, `OBJ_ENCODING_EMBSTR`, `OBJ_ENCODING_INT` |
| Hash | `src/t_hash.c` | `OBJ_ENCODING_LISTPACK`, `OBJ_ENCODING_HT`, `OBJ_ENCODING_TMPL_LP` |
| List | `src/t_list.c` | `OBJ_ENCODING_LISTPACK`, `OBJ_ENCODING_QUICKLIST` |
| Set | `src/t_set.c` | `OBJ_ENCODING_INTSET`, `OBJ_ENCODING_LISTPACK`, `OBJ_ENCODING_HT` |
| Sorted Set | `src/t_zset.c` | `OBJ_ENCODING_LISTPACK`, `OBJ_ENCODING_SKIPLIST` |

**Sources:** [src/t_string.c:22-24](), [src/t_hash.c:77-86](), [src/t_list.c:13-15](), [src/t_set.c:19-21](), [src/t_zset.c:1-4]()

### Encoding Selection Architecture

The following diagram maps high-level user operations to the internal code entities and conversion routines responsible for encoding decisions.

**Diagram: Data Type Encoding Flow**
```mermaid
graph TB
    subgraph "UserOperations"
        SET_OP["SET/HSET/LPUSH/SADD/ZADD"]
    end
    
    subgraph "TypeLayer"
        STRING["String Type<br/>src/t_string.c"]
        HASH["Hash Type<br/>src/t_hash.c"]
        LIST["List Type<br/>src/t_list.c"]
        SET_TYPE["Set Type<br/>src/t_set.c"]
        ZSET["Sorted Set Type<br/>src/t_zset.c"]
    end
    
    subgraph "ConversionFunctions"
        TRY_ENC["tryObjectEncoding"]
        H_CONV["hashTypeConvertTmplToListpackOrHT"]
        L_CONV["listTypeTryConversionRaw"]
        S_CONV["setTypeMaybeConvert"]
        Z_CONV["zsetConvertAndExpand"]
    end
    
    subgraph "CompactEncodings"
        EMBSTR["OBJ_ENCODING_EMBSTR"]
        INT["OBJ_ENCODING_INT"]
        LISTPACK["OBJ_ENCODING_LISTPACK"]
        TMPL_LP["OBJ_ENCODING_TMPL_LP"]
        INTSET["OBJ_ENCODING_INTSET"]
    end
    
    subgraph "FullEncodings"
        RAW["OBJ_ENCODING_RAW"]
        HT["OBJ_ENCODING_HT"]
        QUICKLIST["OBJ_ENCODING_QUICKLIST"]
        SKIPLIST["OBJ_ENCODING_SKIPLIST"]
    end
    
    SET_OP --> STRING
    SET_OP --> HASH
    SET_OP --> LIST
    SET_OP --> SET_TYPE
    SET_OP --> ZSET
    
    STRING --> TRY_ENC
    HASH --> H_CONV
    LIST --> L_CONV
    SET_TYPE --> S_CONV
    ZSET --> Z_CONV
    
    TRY_ENC --> EMBSTR
    TRY_ENC --> RAW
    TRY_ENC --> INT
    S_CONV --> INTSET
    H_CONV --> LISTPACK
    H_CONV --> HT
    H_CONV --> TMPL_LP
    L_CONV --> QUICKLIST
    Z_CONV --> SKIPLIST
```

**Sources:** [src/t_string.c:87-148](), [src/t_hash.c:73-76](), [src/t_list.c:113-126](), [src/t_set.c:61-67](), [src/t_zset.c:72]()

## String Implementation

Strings use three distinct internal encodings managed in `src/t_string.c`. Redis 8.x introduces advanced conditional operations and digest checks.

### String Encodings
- **`OBJ_ENCODING_INT`**: Used for string objects representing integer values that fit within a machine `long`.
- **`OBJ_ENCODING_EMBSTR`**: Used for small strings (up to 44 bytes), allocating the Redis object (`robj`) and the Simple Dynamic String (`sds`) in a single contiguous memory block.
- **`OBJ_ENCODING_RAW`**: Used for larger strings, maintaining separate allocations for `robj` and `sds`.

### Redis 8.x Enhanced String Commands
The `setGenericCommand` function [src/t_string.c:87-151]() implements `SET` and its variants, supporting:
- **Conditional Flags**: `OBJ_SET_IFEQ`, `OBJ_SET_IFNE`, `OBJ_SET_IFDEQ` (digest equal), and `OBJ_SET_IFDNE` (digest not equal) [src/t_string.c:70-73]().
- **Digest Validation**: `stringDigest` computes a 64-bit XXH3 hash formatted into a 16-character hexadecimal string [src/t_string.c:16-17](), [src/t_string.c:139]().
- **Extended Options**: Support for `DELEX`, `MSETEX`, and `INCREX`.

### Key Functions
- `checkStringLength`: Validates requested string sizes against `server.proto_max_bulk_len` [src/t_string.c:26-38]().
- `stringDigest`: Generates an XXH3 digest for string comparison [src/t_string.c:139]().
- `validateHexDigest`: Verifies hex digest format during conditional execution [src/t_string.c:136-137]().

**Sources:** [src/t_string.c:16-151]()

## Hash Implementation

Hashes map field names to values and are implemented in `src/t_hash.c`. Redis 8.x and 8.10 introduce **Hash Field Expiration (HFE)** and **Compact Hash Encodings**.

### Hash Field Expiration (HFE)
HFE permits individual fields within a hash to maintain independent TTLs.
- **Global Tracking**: Hashes with active field expirations are registered in a global `ebuckets` instance (`db->subexpires`) [src/t_hash.c:114-123]().
- **Local Storage**: Each hash maintains a private `ebuckets` instance (`hashFieldExpireBucketsType`) for field-level expirations [src/t_hash.c:128-132]().
- **Dictionary Types**: Standard hashes use `entryHashDictType` [src/t_hash.c:87-97](). Upon setting field expirations, the dictionary type converts to `entryHashDictTypeWithHFE` [src/t_hash.c:99-111]().

### Compact Hash Encoding (Hash Template Registry & OBJ_ENCODING_TMPL_LP)
- **`OBJ_ENCODING_TMPL_LP`**: Introduced in Redis 8.10, the Hash Template Registry allows multiple hashes sharing identical sets of field names to store only their values in a listpack (`lp`), referencing a shared template for field names to drastically reduce memory overhead [src/t_hash.c:73-76]().

### New Hash Commands
- **`HGETDEL`**: Retrieves a field value and deletes the field atomically [src/t_hash.c:38-45]().
- **`HGETEX`**: Retrieves a field value and updates its expiration.
- **`HSETEX`**: Sets a field value along with an explicit expiration [src/t_hash.c:64-65]().
- **`HIMPORT`**: A high-throughput bulk import command optimized for template-encoded hashes.

**Sources:** [src/t_hash.c:38-150]()

## List Implementation

Lists are implemented in `src/t_list.c` using the **quicklist** data structure—a doubly linked list of packed listpack nodes.

### Encoding and Conversion
- **Growing**: `listTypeTryConvertListpack` converts a listpack to a quicklist when capacity or size thresholds are exceeded [src/t_list.c:23-56]().
- **Shrinking**: `listTypeTryConvertQuicklist` converts a quicklist back to a listpack if a single packed node falls below half the structural limits [src/t_list.c:67-96]().

### Redis 8.10 List Movements (`LMOVEM` / `BLMOVEM`)
- **`LMOVEM` / `BLMOVEM`**: Extensions of `LMOVE` defined in `src/commands/lmovem.json` and `src/commands/blmovem.json`. They enable moving multiple elements between lists atomically, with blocking variants (`BLMOVEM`) that wait until elements become available.

**Sources:** [src/t_list.c:23-126](), [src/commands/lmovem.json](), [src/commands/blmovem.json]()

## Set Implementation

Sets store unique members using three encodings: `OBJ_ENCODING_INTSET`, `OBJ_ENCODING_LISTPACK`, and `OBJ_ENCODING_HT` (`dict`) [src/t_set.c:46-57]().

### New Set Commands
- **`SUNIONCARD`**: Computes the cardinality of the union of multiple sets, optionally leveraging HyperLogLog estimation with a specified `LIMIT` [src/t_set.c:27-35]().
- **`SDIFFCARD`**: Computes the cardinality of the difference between a primary set and subsequent sets [src/t_set.c:27-35]().

**Sources:** [src/t_set.c:27-67](), [src/t_set.c:111-173]()

## Sorted Set Implementation

Sorted sets (`src/t_zset.c`) maintain elements ordered by score using a dual index structure in `OBJ_ENCODING_SKIPLIST` (while small sorted sets use `OBJ_ENCODING_LISTPACK`).

### Skip List and B+ Tree Architecture
- **`dict`**: Maps members to scores for $O(1)$ lookups [src/t_zset.c:54-64]().
- **`zskiplist`**: Maintains score-ordered traversal for $O(\log N)$ range queries [src/t_zset.c:20-42]().

The `zskiplistNode` embeds the `sds` string allocation directly within the node structure using an offset stored in `level[0].span` [src/t_zset.c:103-114]().

**Diagram: Skiplist Node Structure**
```mermaid
graph LR
    subgraph "zskiplistNode"
        SCORE["double score"]
        BACK["backward pointer"]
        subgraph "level[0]"
            INFO["span / zskiplistNodeInfo"]
            FORWARD0["forward pointer"]
        end
        subgraph "level[1...N]"
            SPAN_N["span"]
            FORWARD_N["forward pointer"]
        end
    end
    
    subgraph "zskiplistNodeInfo"
        LEVELS["uint8_t levels"]
        OFFSET["uint16_t sdsoffset"]
    end
    
    INFO -->|interpretedAs| zskiplistNodeInfo
    OFFSET -->|memoryOffsetTo| SDS["EmbeddedSDSString"]
```

**Sources:** [src/t_zset.c:20-42](), [src/t_zset.c:103-114](), [src/t_zset.c:169-180]()

---

# Page: Streams and Consumer Groups

# Streams and Consumer Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blocked.c](src/blocked.c)
- [src/stream.h](src/stream.h)
- [src/t_stream.c](src/t_stream.c)
- [tests/unit/type/stream-cgroups.tcl](tests/unit/type/stream-cgroups.tcl)
- [tests/unit/type/stream.tcl](tests/unit/type/stream.tcl)

</details>



## Purpose and Scope

This document explains the Redis Streams data type implementation, focusing on its radix tree storage architecture, consumer groups, pending entry lists (PEL), blocking operations, and idempotency features. Streams enable append-only log data structures with consumer group semantics for distributed message processing. This page also documents new Redis 8.x features including atomic acknowledge-and-delete (`XACKDEL`), conditional deletes (`XDELEX`), and the Idempotent Message Processing (IDMP) subsystem, along with Redis 8.10 additions for capping read operations via `MAXCOUNT` and `MAXSIZE`.

Sources: [src/stream.h:1-128](), [src/t_stream.c:1-150]()

## Stream Data Structure

### Stream IDs

A stream ID is a 128-bit number composed of two 64-bit components: a millisecond timestamp and a sequence number [src/stream.h:13-16](). 

```c
typedef struct streamID {
    uint64_t ms;        /* Unix time in milliseconds. */
    uint64_t seq;       /* Sequence number. */
} streamID;
```

Stream IDs are monotonically increasing. When entries are added with the same millisecond timestamp, the sequence number increments.

**Diagram: Stream ID Generation and Comparison (`streamID`, `streamNew`)**

```mermaid
graph TB
    ["XADD Command"] --> ["streamNew / streamAppendItem<br/>Check ID validity"]
    ["streamAppendItem<br/>Check ID validity"] -->|["ID='*'"]| ["streamNextID<br/>Generate next ID"]
    ["streamAppendItem<br/>Check ID validity"] -->|["ID specified"]| ["streamCompareID<br/>Ensure ID > last_id"]
    ["streamNextID<br/>Generate next ID"] --> ["streamCompareID<br/>Ensure ID > last_id"]
    ["streamCompareID<br/>Ensure ID > last_id"] -->|["Valid"]| ["streamEncodeID<br/>Encode as big-endian"]
    ["streamCompareID<br/>Ensure ID > last_id"] -->|["Invalid"]| ["Error EDOM"]
    ["streamEncodeID<br/>Encode as big-endian"] --> ["Insert into rax tree"]
```
Sources: [src/stream.h:13-16](), [src/t_stream.c:73-98]()

### Radix Tree and Listpack Storage

The stream data structure (`stream`) uses a radix tree (`rax`) where each node contains a listpack with multiple stream entries [src/t_stream.c:69-77](). This provides efficient range queries and memory efficiency.

```c
typedef struct stream {
    rax *rax;               /* The radix tree holding the stream. */
    uint64_t length;        /* Current number of elements inside this stream. */
    streamID last_id;       /* Zero if there are yet no items. */
    streamID first_id;      /* The first non-tombstone entry, zero if empty. */
    streamID max_deleted_entry_id;  /* The maximal ID that was deleted. */
    uint64_t entries_added; /* All time count of elements added. */
    size_t alloc_size;      /* Total allocated memory (in bytes) by this stream. */
    rax *cgroups;           /* Consumer groups dictionary: name -> streamCG */
    rax *cgroups_ref;       /* Index mapping message IDs to their consumer groups. */
    streamID min_cgroup_last_id;  /* The minimum ID of consume group. */
    unsigned int min_cgroup_last_id_valid: 1;
    uint64_t idmp_duration; /* IDMP duration in seconds. */
    uint64_t idmp_max_entries; /* Max number of IID for tracking. */
    rax *idmp_producers;   /* IDMP producers radix tree: pid -> idmpProducer */
    uint64_t iids_added;   /* All time count of entries with IID added. */
    uint64_t iids_duplicates; /* All time count of duplicate IIDs detected. */
} stream;
```

**Diagram: Stream Code Entity Architecture (`stream`, `rax`, `listpack`)**

```mermaid
graph TB
    subgraph "Code Entity Space: stream"
    ["stream"] --> ["rax* rax"]
    ["stream"] --> ["rax* cgroups"]
    ["stream"] --> ["rax* cgroups_ref"]
    ["stream"] --> ["rax* idmp_producers"]
    end
    
    ["rax* rax"] --> ["Listpack Node 1"]
    ["rax* rax"] --> ["Listpack Node 2"]
    
    subgraph "Listpack Internal Encoding"
    ["Listpack Node 1"] --> ["Master Entry:<br/>count|deleted|num-fields|field1...fieldN|0"]
    ["Listpack Node 1"] --> ["Stream Entry:<br/>flags|ms-delta|seq-delta|[fields]|values|lp-count"]
    end
```
Sources: [src/stream.h:40-59](), [src/t_stream.c:73-98]()

### Master Entry Compression

Each listpack begins with a "master entry" containing field names. Subsequent entries can reference these fields using the `STREAM_ITEM_FLAG_SAMEFIELDS` flag, saving memory when entries share the same field structure [src/t_stream.c:16-22]().

**Master Entry Format:**
```
[count][deleted][num-fields][field_1]...[field_N][0]
```

**Entry Format (when SAMEFIELDS flag is set):**
```
[flags][ms-delta][seq-delta][value-1]...[value-N][lp-count]
```

**Entry Format (when SAMEFIELDS flag is NOT set):**
```
[flags][ms-delta][seq-delta][num-fields][field-1][value-1]...[field-N][value-N][lp-count]
```

Sources: [src/t_stream.c:16-37]()

## Consumer Groups

### Consumer Group Structure

Consumer groups enable multiple consumers to process stream entries in parallel [src/stream.h:98-127]().

```c
typedef struct streamCG {
    streamID last_id;       /* Last delivered (not acknowledged) ID for this group. */
    long long entries_read; /* Total number of group reads. */
    rax *pel;               /* Pending entries list radix tree: ID -> streamNACK */
    streamNACK *pel_time_head; /* Head of time-ordered doubly-linked list of pending entries */
    streamNACK *pel_time_tail; /* Tail of time-ordered doubly-linked list of pending entries */
    streamNACK *pel_nack_tail; /* Tail of the NACK zone at the head of the PEL list */
    rax *consumers;         /* Consumers radix tree: name -> streamConsumer */
} streamCG;
```

**Diagram: Consumer Group Entity Relationship (`streamCG`, `streamNACK`)**

```mermaid
graph LR
    ["streamCG"] -- "manages" --> ["rax* pel"]
    ["streamCG"] -- "manages" --> ["rax* consumers"]
    ["rax* consumers"] -- "contains" --> ["streamConsumer"]
    ["rax* pel"] -- "values are" --> ["streamNACK"]
    ["streamNACK"] -- "time list" --> ["pel_time_head / pel_time_tail"]
```
Sources: [src/stream.h:98-127]()

### Pending Entries List (PEL)

When a consumer reads messages using `XREADGROUP`, those messages enter the PEL until acknowledged with `XACK` [src/stream.h:108-113](). 

```c
typedef struct streamNACK {
    mstime_t delivery_time;     /* Last time this message was delivered. */
    uint64_t delivery_count;    /* Number of times this message was delivered.*/
    streamConsumer *consumer;   /* The consumer this message was delivered to */
    listNode *cgroup_ref_node; /* Reference to this NACK in the cgroups_ref list. */
    streamID id;                /* Stream ID for this pending entry. */
    struct streamNACK *pel_prev; /* Previous NACK in time-ordered doubly-linked list. */
    struct streamNACK *pel_next; /* Next NACK in time-ordered doubly-linked list. */
} streamNACK;
```

**Time-Ordered PEL List**: Each consumer group maintains a time-ordered doubly-linked list of pending entries through `pel_time_head` and `pel_time_tail` pointers [src/stream.h:114-119](). This enables efficient `XCLAIM` operations with idle time filtering by providing O(1) access to the oldest pending entries.

Sources: [src/stream.h:95-127](), [src/t_stream.c:38-42]()

## Idempotency (IDMP) Subsystem

### Overview

The IDMP feature enables exactly-once semantics for stream producers by deduplicating entries based on producer ID (PID) and idempotent ID (IID). When a producer retries an `XADD` command with the same IID, Redis returns the original stream ID without creating a duplicate entry [src/t_stream.c:86-98]().

**Diagram: IDMP Internal Structures (`idmpProducer`, `idmpEntry`)**

```mermaid
graph TB
    ["stream"] --> ["rax* idmp_producers"]
    ["rax* idmp_producers"] --> ["idmpProducer"]
    ["idmpProducer"] --> ["dict* idmp_dict"]
    ["idmpProducer"] --> ["idmpEntry* idmp_head"]
    ["idmpEntry"] --> ["streamID id"]
    ["idmpEntry"] --> ["char iid[]"]
```
Sources: [src/stream.h:18-32](), [src/t_stream.c:86-98]()

### IDMP Data Structures

**idmpEntry**: Stores the mapping from an IID to its stream ID [src/stream.h:19-24]().

```c
typedef struct idmpEntry {
    struct idmpEntry *next;  /* Pointer to next entry in insertion order (linked list) */
    streamID id;             /* Associated stream ID */
    size_t iid_len;          /* Length of the IID */
    char iid[];              /* Flexible array member for inline IID storage */
} idmpEntry;
```

**idmpProducer**: Manages deduplication state for a single producer [src/stream.h:26-31]().

```c
typedef struct idmpProducer {
    dict *idmp_dict;       /* IDMP IID tracking tree. */
    idmpEntry *idmp_head;  /* Head of the IDMP entries linked list. */
    idmpEntry *idmp_tail;  /* Tail of the IDMP entries linked list. */
} idmpProducer;
```

Sources: [src/stream.h:18-31]()

## New Redis 8.x Stream Commands & Read Caps

### Atomic Operations

* `XACKDEL`: Atomically acknowledges one or more messages in a consumer group and deletes them from the stream.
* `XDELEX`: Performs a conditional delete of a stream entry based on reference counts (`streamEntryIsReferenced`) [src/t_stream.c:44]().
* `XNACK`: Releases claimed messages back to the Pending Entry List (PEL) or moves them to the NACK zone of a consumer group [src/stream.h:120-123]().
* `XCFGSET`: Sets runtime configuration parameters for IDMP (`idmp_duration`, `idmp_max_entries`) [src/t_stream.c:91-92]().
* `XIDMPRECORD`: Inspects IDMP tracking records.

### Redis 8.10 Read Caps

`XREAD` and `XREADGROUP` support `MAXCOUNT` and `MAXSIZE` arguments, allowing operators to cap the cumulative number of entries or byte size returned across all streams in a single command, preventing buffer bloat.

Sources: [src/t_stream.c:44-58](), [src/stream.h:90-94]()

## Blocking Operations Infrastructure

### Ready Keys Mechanism

When a client blocks on a stream (e.g., `XREAD BLOCK`), it is added to `db->blocking_keys`. When an `XADD` occurs, the key is signaled as ready via `signalKeyAsReady()`, putting the client into the unblocked queue processed during `beforeSleep()` [src/blocked.c:115-155]().

**Diagram: Blocking and Unblocking Flow (`blockClient`, `processUnblockedClients`)**

```mermaid
sequenceDiagram
    participant Client
    participant Command as "Command Processing"
    participant Block as "blockClient()"
    participant DB as "redisDb"
    participant Signal as "signalKeyAsReady()"
    
    Client->>Command: XREAD BLOCK 0 STREAMS mystream $
    Command->>Block: blockClient(c, BLOCKED_STREAM)
    Block->>DB: Add to db->blocking_keys
    Block-->>Client: Client marked as BLOCKED
    
    Client->>Command: XADD mystream * field value
    Command->>Signal: signalKeyAsReady(db, mystream, OBJ_STREAM)
    Signal->>Block: processUnblockedClients()
    Block-->>Client: Return stream entries
```
Sources: [src/blocked.c:74-87](), [src/blocked.c:115-155]()

Sources: [src/blocked.c:1-158](), [src/t_stream.c:3800-4177]()

---

# Page: Dictionary and Key-Value Store

# Dictionary and Key-Value Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/defrag.c](src/defrag.c)
- [src/dict.c](src/dict.c)
- [src/dict.h](src/dict.h)
- [src/kvstore.c](src/kvstore.c)
- [src/kvstore.h](src/kvstore.h)
- [tests/unit/client-eviction.tcl](tests/unit/client-eviction.tcl)
- [tests/unit/maxmemory.tcl](tests/unit/maxmemory.tcl)
- [tests/unit/memefficiency.tcl](tests/unit/memefficiency.tcl)
- [tests/unit/replybufsize.tcl](tests/unit/replybufsize.tcl)
- [tests/unit/scan.tcl](tests/unit/scan.tcl)

</details>



This document covers the core dictionary (hash table) implementation in `src/dict.c` and the key-value store layer in `src/kvstore.c` that manages collections of dictionaries. The dictionary serves as the fundamental data structure for storing key-value pairs in Redis, while the `kvstore` provides higher-level abstractions for managing multiple dictionaries, particularly for slot-based sharding in cluster configurations.

The implementation includes incremental rehashing, memory-efficient entry storage optimizations using pointer tagging, and integrated support for expiration and metadata.

## Dictionary Architecture

Redis implements hash tables through the `dict` structure. The core design uses separate chaining for collision resolution with power-of-two sized hash tables that support incremental rehashing to avoid blocking the main thread.

### Core Dictionary Structure

The `dict` structure maintains two hash tables to facilitate incremental rehashing:

**Diagram: Dictionary Entity Mapping (`src/dict.h` and `src/dict.c`)**
```mermaid
graph TB
    subgraph "src/dict.h"
        dict["dict"]
    end
    
    subgraph "src/dict.c"
        dict --> type["dictType *type"]
        dict --> ht_table["dictEntry **ht_table[2]"]
        dict --> ht_used["unsigned long ht_used[2]"]
        dict --> ht_size_exp["signed char ht_size_exp[2]"]
        dict --> rehashidx["long rehashidx"]
        dict --> pauserehash["unsigned pauserehash"]
    end
    
    subgraph "Hash Table 0 - Primary"
        ht_table --> ht0["ht_table[0]"]
        ht0 --> bucket0["Bucket 0"]
        ht0 --> bucket1["Bucket 1"]
        bucket0 --> entry1["dictEntry [src/dict.c:49-58]"]
        entry1 --> entry2["dictEntry (next)"]
    end
    
    subgraph "Hash Table 1 - Rehashing Target"
        ht_table --> ht1["ht_table[1]"]
        ht1 --> newbucket0["New Bucket 0"]
    end
```

The dictionary uses power-of-two sizes calculated as `1 << ht_size_exp[i]`. During normal operation, only `ht_table[0]` is used. When resizing is needed, `ht_table[1]` is allocated and `rehashidx` is set to `0`, triggering the migration process `_dictExpandIfNeeded` `[src/dict.c:70]()`, `[src/dict.c:238-303]()`.

Sources: `[src/dict.h:143-159]()`, `[src/dict.c:49-58]()`, `[src/dict.c:70]`, `[src/dict.c:238-303]()`

### Dictionary Type Configuration

The `dictType` structure provides polymorphic behavior through callbacks and flags:

| Callback/Flag | Purpose |
|--------------|---------|
| `hashFunction` | Generates 64-bit hash from key `[src/dict.h:93]()` |
| `keyCompare` | Compares two keys for equality `[src/dict.h:96]()` |
| `no_value` | Optimization flag: Dict acts as a Set (no values stored) `[src/dict.h:121]()` |
| `keys_are_odd` | Optimization flag: Keys are always at odd memory addresses `[src/dict.h:124]()` |
| `keyFromStoredKey` | Callback to extract lookup key from a packed stored-key `[src/dict.h:134]()` |
| `rehashingStarted` | Invoked at the start of rehashing `[src/dict.h:101]()` |
| `rehashingCompleted` | Invoked at the end of rehashing `[src/dict.h:104]()` |

Sources: `[src/dict.h:91-138]()`

---

## Memory Optimizations and Pointer Tagging

Redis employs aggressive memory optimizations in the dictionary layer, specifically for sets or cases where values are not needed.

### Pointer Tagging Scheme

Because `zmalloc` returns 8-byte aligned pointers, the 3 least significant bits of a pointer are always zero. Redis uses these bits to "tag" the pointer in a hash table bucket to avoid allocating a `dictEntry` structure for single-item buckets `[src/dict.h:15-25]()`.

| Tag Bit Pattern | Constant | Meaning |
|-----------------|----------|---------|
| `000` | `ENTRY_PTR_NORMAL` | Pointer to a standard `dictEntry` `[src/dict.c:130]()` |
| `XX1` | `ENTRY_PTR_IS_ODD_KEY` | Direct pointer to an odd-address key `[src/dict.c:131]()` |
| `010` | `ENTRY_PTR_IS_EVEN_KEY` | Encoded pointer to an even-address key `[src/dict.c:132]()` |

**Diagram: Entry Detection Logic (`src/dict.c`)**
```mermaid
graph TB
    subgraph "src/dict.c"
        ptr["Bucket Pointer (dictEntry *)"]
        ptr --> check["entryIsKey(de) [src/dict.c:138-140]"]
        check --> bits["Check (ptr & 0x7) [src/dict.c:139]"]
        bits -->|000| normal["ENTRY_PTR_NORMAL<br/>Points to dictEntry struct [src/dict.c:144-146]"]
        bits -->|XX1| oddkey["ENTRY_PTR_IS_ODD_KEY<br/>Direct SDS pointer [src/dict.c:131]"]
        bits -->|010| evenkey["ENTRY_PTR_IS_EVEN_KEY<br/>Tagged Even Key [src/dict.c:132]"]
    end
```

Sources: `[src/dict.c:124-179]()`, `[src/dict.h:15-39]()`

### dictEntry and dictEntryNoValue

For dictionaries that do not store values (indicated by `dictType.no_value`), Redis uses `dictEntryNoValue` which omits the value union, saving 8-16 bytes per entry `[src/dict.c:60-63]()`.

| Field | `dictEntry` `[src/dict.c:49-58]()` | `dictEntryNoValue` `[src/dict.c:60-63]()` |
|-------|---------------------------------|---------------------------------------|
| `next` | `struct dictEntry *` | `dictEntry *` |
| `key` | `void *` | `void *` |
| `v` | `union {void *val; ...}` | *Not Present* |

Sources: `[src/dict.c:49-63]()`

---

## KVStore: The Multi-Dictionary Container

The `kvstore` is a container that manages an array of dictionaries. This is primarily used to implement Redis DBs and Cluster Slots, allowing operations to target specific slots efficiently `[src/kvstore.h:14-22]()`.

### KVStore Structure and Features

The `kvstore` maintains cumulative statistics using a Fenwick tree (`fenwickTree`) for fair sampling and coordinates rehashing across its constituent dictionaries `[src/kvstore.c:28-44]()`.

**Diagram: KVStore Architecture (`src/kvstore.c`)**
```mermaid
graph TB
    subgraph "src/kvstore.c"
        kvs["struct _kvstore"]
        kvs --> dicts["dict **dicts [src/kvstore.c:32]"]
        kvs --> fwTree["fenwickTree *dict_sizes [src/kvstore.c:41]"]
        kvs --> rehashing["list *rehashing [src/kvstore.c:35]"]
        kvs --> num_dicts["long long num_dicts [src/kvstore.c:33]"]
    end
    
    dicts --> d0["dict (Slot 0) [src/kvstore.c:51-53]"]
    dicts --> d1["dict (Slot 1) [src/kvstore.c:51-53]"]
    dicts --> dN["dict (Slot N) [src/kvstore.c:51-53]"]
```

### Key Functions

*   **Fair Sampling**: `kvstoreGetFairRandomDictIndex` uses the Fenwick tree to select a dictionary with a probability proportional to its number of keys in $O(\log N)$ time `[src/kvstore.h:99-100]()`.
*   **Incremental Rehashing**: `kvstoreIncrementallyRehash` allows the server to spend a specific amount of time rehashing dictionaries in the store `[src/kvstore.h:122]()`.
*   **On-Demand Allocation**: If `KVSTORE_ALLOCATE_DICTS_ON_DEMAND` is set, dictionaries are only created when the first key is inserted `[src/kvstore.c:102-109]()`, `[src/kvstore.h:87]()`.

Sources: `[src/kvstore.c:28-44]()`, `[src/kvstore.c:102-109]()`, `[src/kvstore.h:14-22]`, `[src/kvstore.h:87]`, `[src/kvstore.h:99-100]`, `[src/kvstore.h:122]()`

---

## Rehashing Logic

Rehashing is triggered when the load factor of the hash table becomes too high. To avoid performance spikes, Redis moves buckets from `ht_table[0]` to `ht_table[1]` incrementally.

1.  **Trigger**: `_dictExpandIfNeeded` checks if the number of entries exceeds the number of buckets `[src/dict.c:70]()`. If `dict_can_resize` is `DICT_RESIZE_ENABLE`, it expands if the load factor $\ge 1$ `[src/dict.c:45-46]()`. If `DICT_RESIZE_AVOID`, it forces expansion only if the load factor $\ge$ `dict_force_resize_ratio` (default 4) `[src/dict.c:45-46]()`.
2.  **Step**: `dictRehash` moves $n$ buckets. If it encounters a long string of empty buckets, it limits the search to $n \times 10$ to maintain bounded latency `[src/dict.c:405-433]()`.
3.  **Completion**: Once `ht_used[0]` reaches 0, the tables are swapped, and `ht_table[1]` is freed `[src/dict.c:425-432]()`.
4.  **Pausing**: Rehashing can be paused during iteration using `dictPauseRehash` to prevent entry duplication or omission `[src/dict.c:1037-1039]()`.

Sources: `[src/dict.c:45-46]`, `[src/dict.c:70]`, `[src/dict.c:405-433]`, `[src/dict.c:1037-1039]()`

---

## Defragmentation

Active defragmentation in `src/defrag.c` scans the `kvstore` to identify allocations that should be moved to reduce external fragmentation `[src/defrag.c:3-7]()`.

**Diagram: Defragmentation Stage Logic (`src/defrag.c`)**
```mermaid
graph TD
    subgraph "src/defrag.c"
        Scan["Scan via kvstoreIterState [src/defrag.c:85-90]"]
        Hint["je_get_defrag_hint(ptr) [src/defrag.c:147]"]
        Alloc["zmalloc_no_tcache / activeDefragAllocWithoutFree [src/defrag.c:154-162]"]
        Copy["memcpy(newptr, ptr, size)"]
        Free["zfree_no_tcache"]
        
        Scan --> Hint
        Hint -->|Frag Detected| Alloc
        Alloc --> Copy
        Copy --> Free
    end
```

The `defragStageKvstoreHelper` function in `src/defrag.c` iterates over `kvstore` instances (main DB keys, subexpires, pubsub). It uses `kvstoreIterState` to track progress across dictionaries and slots `[src/defrag.c:85-90]`. The `activeDefragAllocWithoutFree` function uses `je_get_defrag_hint` to determine if moving an allocation will help reduce fragmentation before performing a non-thread-cached reallocation `[src/defrag.c:151-166]()`.

Sources: `[src/defrag.c:3-7]`, `[src/defrag.c:85-90]`, `[src/defrag.c:144-179]()`

---

# Page: Compact Data Structures

# Compact Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adlist.c](src/adlist.c)
- [src/adlist.h](src/adlist.h)
- [src/ebuckets.c](src/ebuckets.c)
- [src/ebuckets.h](src/ebuckets.h)
- [src/intset.c](src/intset.c)
- [src/intset.h](src/intset.h)
- [src/listpack.c](src/listpack.c)
- [src/listpack.h](src/listpack.h)
- [src/quicklist.c](src/quicklist.c)
- [src/quicklist.h](src/quicklist.h)
- [src/rax.c](src/rax.c)
- [src/rax.h](src/rax.h)
- [src/ziplist.c](src/ziplist.c)
- [src/ziplist.h](src/ziplist.h)
- [src/zipmap.c](src/zipmap.c)
- [src/zipmap.h](src/zipmap.h)
- [tests/integration/corrupt-dump-fuzzer.tcl](tests/integration/corrupt-dump-fuzzer.tcl)
- [tests/integration/corrupt-dump.tcl](tests/integration/corrupt-dump.tcl)
- [tests/unit/type/list-2.tcl](tests/unit/type/list-2.tcl)
- [tests/unit/type/list-3.tcl](tests/unit/type/list-3.tcl)

</details>



This page covers the memory-efficient encoding structures that Redis uses as internal representations for small collections: `listpack`, `ziplist`, `intset`, `zipmap`, `quicklist`, `rax`, `ebuckets`, and `adlist`. These structures trade CPU time for memory density and are automatically selected when a collection is small enough to benefit from contiguous storage or specialized tree layouts.

For how these structures are selected and when Redis promotes a collection to a full hash-table or skiplist encoding, see [Core Data Types Implementation](3.1). For the hash-table itself, see [Dictionary and Key-Value Store](3.3).

---

## Overview: Which Structure Is Used Where

| Redis Type | Compact Encoding | Full Encoding |
|---|---|---|
| List | `OBJ_ENCODING_LISTPACK` or `OBJ_ENCODING_QUICKLIST` [src/quicklist.h:148-149]() | `OBJ_ENCODING_QUICKLIST` |
| Hash | `OBJ_ENCODING_LISTPACK` or `OBJ_ENCODING_TMPL_LP` | `OBJ_ENCODING_HT` |
| Set (integers only) | `OBJ_ENCODING_INTSET` [src/intset.c:39-43]() | `OBJ_ENCODING_HT` |
| Set (mixed) | `OBJ_ENCODING_LISTPACK` [src/listpack.c:1-13]() | `OBJ_ENCODING_HT` |
| Sorted Set | `OBJ_ENCODING_LISTPACK` [src/listpack.c:1-13]() | `OBJ_ENCODING_SKIPLIST` |
| Stream | `OBJ_ENCODING_STREAM` (rax of listpacks) | — |

`ziplist` and `zipmap` are legacy structures retained for RDB compatibility with older Redis versions [src/ziplist.c:1-7](), [src/zipmap.c:1-12](). Current code uses `listpack` in their place [src/listpack.c:1-13](). Redis introduces template-based compact hashes (`OBJ_ENCODING_TMPL_LP`) as well [tests/integration/corrupt-dump-fuzzer.tcl:100-112]().

### Encoding Selection and Initialization Functions

The following diagram bridges natural language concepts of compact collections to their concrete C constructors and allocation functions across the codebase.

Title: "Natural Language Concepts to C Allocation Functions"

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LS["Small List / Hash / Zset"]
        IS["Integer Set"]
        QL["Quicklist Container"]
        RX["Radix Tree / Stream Index"]
        DL["Doubly Linked List"]
    end

    subgraph CodeSpace["Code Entity Space"]
        LP["lpNew(capacity)\n[src/listpack.h:37]()"]
        IN["intsetNew()\n[src/intset.c:98-103]()"]
        QC["quicklistCreate()\n[src/quicklist.c:134-147]()"]
        RN["raxNewNode(rax, children, datafield)\n[src/rax.c:161-174]()"]
        LC["listCreate()\n[src/adlist.c:22-34]()"]
    end

    LS --> LP
    IS --> IN
    QL --> QC
    RX --> RN
    DL --> LC
```

Sources: [src/listpack.h:37](), [src/intset.c:98-103](), [src/quicklist.c:134-147](), [src/rax.c:161-174](), [src/adlist.c:22-34]().

**Relevant configuration keys** that control promotion thresholds:

| Config Key | Default | Controls |
|---|---|---|
| `hash-max-listpack-entries` | 128 | Hash → listpack threshold [tests/integration/corrupt-dump-fuzzer.tcl:54]() |
| `set-max-listpack-entries` | 128 | Set → listpack threshold [tests/integration/corrupt-dump-fuzzer.tcl:55]() |
| `set-max-intset-entries` | 512 | Set → intset threshold |
| `zset-max-ziplist-entries` | 128 | Sorted set → listpack threshold [tests/integration/corrupt-dump-fuzzer.tcl:56]() |
| `list-max-ziplist-size` | -2 | quicklist node size [tests/integration/corrupt-dump-fuzzer.tcl:53]() |

Sources: `src/ziplist.c`, `src/listpack.c`, `src/intset.c`, `src/quicklist.c`, `tests/integration/corrupt-dump-fuzzer.tcl`.

---

## listpack

`listpack` is the primary compact structure in current Redis. It is a single contiguous allocation that stores a sequence of string or integer elements, supporting O(n) forward and backward traversal without external pointers.

**Source files:** [src/listpack.c:1-25](), [src/listpack.h:1-16]()

### Memory Layout

**Listpack memory layout diagram**

```mermaid
block-beta
  columns 8
  A["total_bytes\n(uint32, 4B)\nLP_HDR_SIZE"]:2
  B["num_elements\n(uint16, 2B)\nLP_HDR_NUMELE_UNKNOWN if > UINT16_MAX"]:2
  C["entry[0]\nencoding+data+backlen"]:1
  D["entry[1]\nencoding+data+backlen"]:1
  E["..."]:1
  F["LP_EOF\n0xFF (1B)"]:1
```

The 6-byte header is defined by `LP_HDR_SIZE` [src/listpack.c:27](). Macros `lpGetTotalBytes` and `lpGetNumElements` read directly from the header bytes [src/listpack.c:85-91]().

When the element count exceeds `UINT16_MAX`, the `num_elements` field is set to `LP_HDR_NUMELE_UNKNOWN` (65535) and a full scan is required to count entries [src/listpack.c:28]().

The EOF marker `LP_EOF` (`0xFF`) terminates the listpack [src/listpack.c:76]().

### Entry Format

Each entry consists of three parts: an **encoding byte** (which may also contain the value for small integers), the **element data**, and a **backlen** field that encodes the total byte length of the (encoding + data) portion.

**Listpack entry format diagram**

```mermaid
block-beta
  columns 5
  A["encoding\nbyte(s)"]:2
  B["data\nbytes"]:2
  C["backlen\n(1–5B)"]:1
```

The backlen is stored in a variable-length encoding written **after** the data, allowing backward traversal without a doubly-linked list. `lpPrev` uses it to step backward [src/listpack.h:72]().

### Integer and String Encodings

| Encoding Type | Prefix / Range | Description |
|---|---|---|
| Integer | `LP_ENCODING_7BIT_UINT` | 0–127 stored in 2 total bytes (1B enc + 1B backlen) [src/listpack.c:34-37]() |
| Integer | `LP_ENCODING_13BIT_INT` | −4096–4095 stored in 3 bytes [src/listpack.c:43-46]() |
| Integer | `LP_ENCODING_16_24_32_64` | Encoded from 16-bit up to full 64-bit integers [src/listpack.c:52-70]() |
| String | `LP_ENCODING_6BIT_STR` | Strings up to 63 bytes (1B header) [src/listpack.c:39-41]() |
| String | `LP_ENCODING_12BIT_STR` | Strings up to 4095 bytes (2B header) [src/listpack.c:48-50]() |
| String | `LP_ENCODING_32BIT_STR` | Strings up to $2^{32}-1$ bytes (5B header) [src/listpack.c:72-74]() |

### Key API

| Function | Location | Description |
|---|---|---|
| `lpNew(capacity)` | [src/listpack.h:37]() | Allocate a new empty listpack |
| `lpAppend(lp, s, slen)` | [src/listpack.h:47]() | Append a string element |
| `lpAppendInteger(lp, lval)` | [src/listpack.h:48]() | Append an integer element |
| `lpDelete(lp, p, newp)` | [src/listpack.h:51]() | Delete entry at pointer `p` |
| `lpFirst(lp)` | [src/listpack.h:67]() | Pointer to first entry |
| `lpNext(lp, p)` | [src/listpack.h:69]() | Advance forward |
| `lpPrev(lp, p)` | [src/listpack.h:72]() | Step backward via backlen |
| `lpSafeToAdd(lp, add)` | [src/listpack.c:127-132]() | Check if safe to add bytes (1GB limit) |

Sources: [src/listpack.c:1-138](), [src/listpack.h:1-101]().

---

## ziplist (Legacy)

`ziplist` is an older format with a similar purpose to `listpack`. It stores strings and integers as a dually linked list in a single block [src/ziplist.c:1-7](). It is retained for RDB compatibility.

### Memory Layout

**Ziplist memory layout diagram**

```mermaid
block-beta
  columns 7
  A["zlbytes\n(uint32)"]:1
  B["zltail\n(uint32)"]:1
  C["zllen\n(uint16)"]:1
  D["entry[0]"]:1
  E["..."]:1
  F["entry[n-1]"]:1
  G["0xFF\n(zlend)"]:1
```

- `zlbytes`: total size in bytes including the header [src/ziplist.c:20-23]()
- `zltail`: byte offset of the last entry, enabling O(1) tail access [src/ziplist.c:25-27]()
- `zllen`: entry count (capped at `UINT16_MAX`; above that requires a full scan) [src/ziplist.c:29-31]()

### Entry Format

```
<prevlen> <encoding> <entry-data>
```

- **prevlen**: 1 byte if the previous entry is < 254 bytes; otherwise `0xFE` followed by 4 bytes [src/ziplist.c:55-60]()
- **encoding**: determines type and length of `entry-data`. Integer encodings range from 16-bit to 64-bit, plus immediate 4-bit integers [src/ziplist.c:71-106]().

Sources: [src/ziplist.c:1-142]().

---

## intset

`intset` stores a set of unique integers as a sorted array. It uses different encoding widths (16, 32, or 64 bits) based on the largest value stored [src/intset.c:39-43]().

### Memory Layout

**Intset struct diagram**

```mermaid
block-beta
  columns 4
  A["encoding\n(uint32)"]:1
  B["length\n(uint32)"]:1
  C["contents[0..n-1]\n(int16/32/64 array)"]:2
```

The `intset` struct stores integers in a sorted `contents` array to allow binary search lookup in O(log n) via `intsetSearch` [src/intset.c:123-162]().

### Encoding Upgrade

When a value is added that cannot be represented by the current encoding, `intsetUpgradeAndAdd` [src/intset.c:165-188]() upgrades the entire set to a larger width. This operation is O(n) as all elements must be moved and re-encoded back-to-front.

Sources: [src/intset.c:39-188](), [src/intset.h]().

---

## quicklist

`quicklist` is a doubly linked list of `listpacks` [src/quicklist.c:1](). It is the default encoding for Redis Lists.

### Structure Relationships

**Quicklist structure diagram**

```mermaid
graph LR
  ql["quicklist\n(quicklist.h)"]
  ql --> h["quicklistNode\n(head)"]
  ql --> t["quicklistNode\n(tail)"]
  h --> lp1["listpack\n(PACKED)"]
  t --> lp2["listpack\n(PACKED)"]
  h -.-> n2["quicklistNode\n(interior)"]
  n2 --> lzf["quicklistLZF\n(Compressed)"]
```

### quicklistNode Fields

Defined in [src/quicklist.h:47-59]():

| Field | Type | Meaning |
|---|---|---|
| `entry` | `unsigned char *` | Pointer to listpack or `quicklistLZF` |
| `sz` | `size_t` | Entry size in bytes |
| `encoding` | 2-bit | RAW (1) or LZF (2) |
| `container` | 2-bit | PLAIN (1) or PACKED (2) |

### LZF Compression

Quicklist supports LZF compression of interior nodes. The `compress` depth field in the `quicklist` struct [src/quicklist.h:114]() specifies how many nodes at the head and tail should remain uncompressed.

Sources: [src/quicklist.c:1-160](), [src/quicklist.h:1-158]().

---

## zipmap (Legacy)

`zipmap` is a memory-efficient string-to-string map [src/zipmap.c:1-4](). It is an O(n) lookup structure designed for legacy hashes with few fields.

### Memory Layout

```
<zmlen> <len> key <len> <free> val ... 0xFF
```

- `zmlen` (1 byte): number of entries if < 254 [src/zipmap.c:27-29]().
- `len`: length of the key or value string [src/zipmap.c:31-36]().
- `free`: 1 byte indicating unused space after a value [src/zipmap.c:38-43]().

Sources: [src/zipmap.c:1-186]().

---

## rax (Radix Tree) and ebuckets

`rax` is a Radix Tree (or compact trie) implementation used for efficient storage and retrieval of strings, particularly in Streams for storing message IDs and in `ebuckets` for managing expiration times.

**Source files:** [src/rax.c:1-24](), `src/rax.h`, [src/ebuckets.c:1-57]()

### Memory Layout

A `raxNode` can be either a "normal" node or a "compressed" node.
- **Normal Node**: Stores a small number of child pointers directly.
- **Compressed Node**: Stores a common prefix string and a single child pointer.

**raxNode structure diagram**

```mermaid
block-beta
  columns 4
  A["iskey\n(1 bit)"]:1
  B["isnull\n(1 bit)"]:1
  C["iscompr\n(1 bit)"]:1
  D["size\n(variable)"]:1
  E["data\n(char array)"]:2
  F["padding\n(variable)"]:1
  G["child_pointers\n(raxNode** array)"]:1
  H["value\n(void* if iskey && !isnull)"]:1
```

- `iskey`: 1 if this node represents the end of a key.
- `isnull`: 1 if `iskey` is true but the associated value is `NULL`.
- `iscompr`: 1 if this is a compressed node.
- `size`: Number of characters in `data` for normal nodes, or length of the compressed string for compressed nodes.

The total length of a node is calculated by `raxNodeCurrentLength` [src/rax.c:150-155](). Child pointers are accessed via `raxNodeFirstChildPtr` and `raxNodeLastChildPtr` macros [src/rax.c:134-146]().

### raxStack

The `raxStack` is a utility used during tree traversal to keep track of parent nodes, enabling upward navigation. It starts with a stack-allocated array and can switch to heap allocation if more space is needed [src/rax.c:67-72]().

- `raxStackInit`: Initializes the stack [src/rax.c:67-72]()
- `raxStackPush`: Adds an item, handling reallocation [src/rax.c:75-99]()
- `raxStackPop`: Removes and returns the top item [src/rax.c:102-107]()
- `raxStackPeek`: Returns the top item without removing it [src/rax.c:110-115]()
- `raxStackFree`: Frees heap memory if used [src/rax.c:118-120]()

### Usage in ebuckets

The `ebuckets` module uses `rax` to manage expiration times for keys. Each node in the `rax` tree represents a time bucket, and its value points to a linked list of `eItem`s [src/ebuckets.c:48-83](). The `rax` key is derived from the expiration time using `bucketKey2RaxKey` [src/ebuckets.c:157-162]().

Sources: [src/rax.c:1-185](), `src/rax.h`, [src/ebuckets.c:1-164]().

---

## adlist (Doubly Linked List)

`adlist` is a generic doubly linked list implementation. It is used across Redis where dynamic insertion/deletion and O(1) head/tail access are required.

**Source files:** [src/adlist.c:1-15](), `src/adlist.h`

### Memory Layout and Relationships

Title: "adlist Structure and Traversal Flow"

```mermaid
graph LR
  list["list\n(adlist.h)"]
  list --> head["listNode\n(head)"]
  list --> tail["listNode\n(tail)"]
  head -- "next" --> node1["listNode"]
  node1 -- "next" --> node2["listNode"]
  node2 -- "next" --> tail
  tail -- "prev" --> node2
  node2 -- "prev" --> node1
  node1 -- "prev" --> head
  node1 --> value1["void* value"]
  node2 --> value2["void* value"]
```

- `list`: Main container holding pointers to head/tail nodes and list length [src/adlist.c:22-34]().
- `listNode`: Links previous and next nodes alongside a `void* value` pointer [src/adlist.c:78-85]().

### Key API

| Function | Location | Description |
|---|---|---|
| `listCreate()` | [src/adlist.c:22-34]() | Creates a new empty list |
| `listAddNodeHead(list, value)` | [src/adlist.c:76-85]() | Adds a new node to the head |
| `listAddNodeTail(list, value)` | [src/adlist.c:109-118]() | Adds a new node to the tail |
| `listDelNode(list, node)` | [src/adlist.c:169-174]() | Removes and frees a node |
| `listNext(iter)` | [src/adlist.c:233-244]() | Advances iterator |
| `listRelease(list)` | [src/adlist.c:57-63]() | Frees the entire list |

Sources: [src/adlist.c:1-246](), `src/adlist.h`.

---

# Page: Geospatial Data

# Geospatial Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/hiredis/async_private.h](deps/hiredis/async_private.h)
- [src/debugmacro.h](src/debugmacro.h)
- [src/geo.c](src/geo.c)
- [src/geohash.c](src/geohash.c)
- [src/geohash.h](src/geohash.h)
- [src/geohash_helper.c](src/geohash_helper.c)
- [src/geohash_helper.h](src/geohash_helper.h)
- [src/testhelp.h](src/testhelp.h)
- [tests/unit/geo.tcl](tests/unit/geo.tcl)

</details>



## Purpose and Scope

This page documents the implementation of geospatial indexing in Redis. Redis provides geospatial capabilities by layering geographic coordinate encoding over the **Sorted Set** data structure. By converting 2D coordinates (latitude and longitude) into a 1-dimensional 52-bit integer known as a **Geohash**, Redis leverages the logarithmic search and range query capabilities of skip lists to perform spatial lookups [src/geo.c:31-48]().

**Key Topics Covered:**
- Geohash encoding and decoding mechanisms using bit interleaving [src/geohash.c:52-110]().
- Implementation of `GEOADD`, `GEORADIUS`, and `GEORADIUSBYMEMBER` commands [src/geo.c:42-48]().
- Internal data structures: `geoArray`, `geoPoint`, and their integration with sorted sets [src/geo.c:54-88]().
- Distance calculation algorithms and WGS-84 ellipsoid constant mappings [src/geohash_helper.c:42-63]().

Sources: [src/geo.c:31-48](), [src/geohash.c:52-110](), [src/geohash_helper.c:42-63]()

---

## Architectural Overview

Geospatial commands are implemented in `src/geo.c`, utilizing geohash algorithms defined in `src/geohash.c` and `src/geohash_helper.c`. Because geospatial data is stored persistently as a Sorted Set, the implementation interacts closely with sorted set introspection utilities [src/geo.c:37-41]().

### Natural Language to Code Entity Space

The following diagram maps high-level geospatial operations to specific code entities and files in the Redis source repository.

**Geospatial System Mapping**

```mermaid
graph TB
    subgraph "Client_Interface_[src/geo.c]"
        geoaddCommand["geoaddCommand()"]
        georadiusCommand["georadiusCommand()"]
        geosearchCommand["geosearchCommand()"]
    end
    
    subgraph "Encoding_Logic_[src/geohash.c_&_src/geohash_helper.c]"
        geohashEncodeWGS84["geohashEncodeWGS84()"]
        geohashDecodeToLongLatWGS84["geohashDecodeToLongLatWGS84()"]
        geohashEstimateStepsByRadius["geohashEstimateStepsByRadius()"]
        geohashCalculateAreasByShapeWGS84["geohashCalculateAreasByShapeWGS84()"]
        geohashGetDistance["geohashGetDistance()"]
    end
    
    subgraph "Internal_Storage_Structures_[src/geo.h_&_src/server.h]"
        geoArray["struct geoArray"]
        geoPoint["struct geoPoint"]
    end

    subgraph "Data_Store_[src/t_zset.c]"
        zsetAdd["zsetAdd()"]
        zzlFirstInRange["zzlFirstInRange() / zslValueLteMax()"]
    end
    
    geoaddCommand --> geohashEncodeWGS84
    geohashEncodeWGS84 --> zsetAdd
    
    georadiusCommand --> geohashEstimateStepsByRadius
    geohashEstimateStepsByRadius --> geohashCalculateAreasByShapeWGS84
    geohashCalculateAreasByShapeWGS84 --> zzlFirstInRange
    zzlFirstInRange --> geoArray
    geoArray --> geohashGetDistance
    geohashGetDistance --> geohashDecodeToLongLatWGS84
```

Sources: [src/geo.c:37-48](), [src/geohash.h:115-130](), [src/geohash_helper.h:44-63]()

---

## Geohash Encoding

Redis uses a 52-bit Geohash to represent coordinates. This bit depth fits into the mantissa of an IEEE 754 double precision float, allowing the hash to serve directly as a Sorted Set score without precision loss [src/geohash.h:46-46]().

### The Encoding Process
1. **Normalization**: Latitude and longitude are scaled into a fixed-point integer range based on the precision `step` parameter [src/geohash.c:141-150]().
2. **Interleaving**: The bits of the normalized latitude and longitude are interleaved using `interleave64`. Even positions store longitude bits, and odd positions store latitude bits [src/geohash.c:52-77]().
3. **Constraints**: Coordinate inputs are bounded by WGS-84 specifications [src/geohash.h:48-52]():
   - **Longitude**: `-180` to `180` [src/geohash.h:51-52]()
   - **Latitude**: `-85.05112878` to `85.05112878` [src/geohash.h:49-50]()

Sources: [src/geohash.c:52-151](), [src/geohash.h:46-52]()

---

## Geospatial Commands Implementation

### GEOADD Execution Path

The `GEOADD` command processes longitude, latitude, and member arguments before inserting them into the underlying sorted set.

**GEOADD Command Data Flow**

```mermaid
graph TB
    subgraph "Command_Entry_[src/geo.c]"
        geoaddCmd["geoaddCommand()"]
        extractArgs["extractLongLatOrReply()"]
    end
    
    subgraph "Geohash_Module_[src/geohash.c]"
        encodeWGS["geohashEncodeWGS84()"]
        interleave["interleave64()"]
    end
    
    subgraph "Storage_Engine_[src/t_zset.c]"
        zAdd["zsetAdd()"]
    end

    geoaddCmd --> extractArgs
    extractArgs --> encodeWGS
    encodeWGS --> interleave
    interleave --> zAdd
```

1. Input parameters are parsed and validated via `extractLongLatOrReply` [src/geo.c:101-116]().
2. Coordinates are converted to a 52-bit integer via `geohashEncodeWGS84` [src/geohash.c:159-162]().
3. The member and its geohash score are added to the sorted set via `zsetAdd` [src/geo.c:37-41]().

Sources: [src/geo.c:101-116](), [src/geohash.c:159-162]()

---

## Internal Data Structures

### geoArray and geoPoint

During range queries, candidate members are collected, filtered, and sorted in a dynamic `geoArray` container [src/geo.c:54-88]().

| Structure | Role / Purpose | Key Fields |
|-----------|----------------|------------|
| `geoPoint` | Represents a single spatial match result [src/geo.c:65-80]() | `longitude`, `latitude`, `dist`, `score`, `member` [src/geo.c:73-77]() |
| `geoArray` | Dynamically resized array container for `geoPoint` structs [src/geo.c:54-62]() | `array`, `buckets`, `used` [src/geo.c:58-60]() |

**Memory Management Functions:**
- `geoArrayCreate()`: Allocates and initializes an empty `geoArray` [src/geo.c:54-62]().
- `geoArrayAppend()`: Appends a `geoPoint`, doubling the allocation capacity (`buckets`) when exhausted [src/geo.c:64-80]().
- `geoArrayFree()`: Frees allocated member SDS strings and the underlying array buffer [src/geo.c:82-88]().

Sources: [src/geo.c:54-88]()

---

## Data Flow: GEORADIUS Execution

The following sequence diagram illustrates the execution flow of a radius-based spatial query.

**GEORADIUS Internal Logic**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "geo.c [georadiusGeneric]"
    participant H as "geohash_helper.c [SearchLogic]"
    participant Z as "t_zset.c [Sorted Set Storage]"

    C->>G: "GEORADIUS key 15.0 37.5 200 km"
    G->>G: "extractLongLatOrReply()"
    G->>H: "geohashCalculateAreasByShapeWGS84()"
    H->>H: "geohashNeighbors()"
    H-->>G: "Return 9 GeoHashRanges"
    loop "For each Range"
        G->>Z: "zzlFirstInRange() / zslValueLteMax()"
        Z-->>G: "Return candidate members"
    end
    G->>H: "geohashGetDistanceIfInRadiusWGS84()"
    H-->>G: "Filtered matches with distances"
    G->>G: "pqsort()"
    G->>C: "Array of results"
```

1. **Shape Initialization**: A `GeoShape` structure is constructed with search parameters [src/geohash.h:94-109]().
2. **Step Estimation**: `geohashEstimateStepsByRadius` calculates the precision step matching the radius [src/geohash_helper.c:62-83]().
3. **Neighborhood Calculation**: `geohashCalculateAreasByShapeWGS84` computes the center geohash cell and its 8 neighboring cells [src/geohash_helper.c:121-151]().
4. **Sorted Set Range Scan**: For each grid partition, range boundaries are scanned via `zzlFirstInRange` [src/geo.c:39-39]().
5. **Distance Verification**: Candidate scores are decoded and filtered using `geohashGetDistanceIfInRadiusWGS84` [src/geohash_helper.h:59-61]().

Sources: [src/geo.c:37-41](), [src/geohash_helper.c:62-151](), [src/geohash.h:94-109]()

---

## Distance and Units

Redis supports conversion between multiple distance units, parsed via `extractUnitOrReply` [src/geo.c:135-151]().

| Unit | Conversion Factor (Meters per Unit) |
|------|-------------------------------------|
| `m`  | `1` [src/geo.c:138-139]() |
| `km` | `1000` [src/geo.c:140-141]() |
| `ft` | `0.3048` [src/geo.c:142-143]() |
| `mi` | `1609.34` [src/geo.c:144-145]() |

Sources: [src/geo.c:135-151]()

---

# Page: HyperLogLog and Bitfield

# HyperLogLog and Bitfield

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bitops.c](src/bitops.c)
- [src/commands/pfmerge.json](src/commands/pfmerge.json)
- [src/config.h](src/config.h)
- [src/hyperloglog.c](src/hyperloglog.c)
- [src/zmalloc.c](src/zmalloc.c)
- [src/zmalloc.h](src/zmalloc.h)
- [tests/unit/bitfield.tcl](tests/unit/bitfield.tcl)
- [tests/unit/bitops.tcl](tests/unit/bitops.tcl)
- [tests/unit/hyperloglog.tcl](tests/unit/hyperloglog.tcl)
- [utils/hyperloglog/hll-err.rb](utils/hyperloglog/hll-err.rb)
- [utils/hyperloglog/hll-gnuplot-graph.rb](utils/hyperloglog/hll-gnuplot-graph.rb)

</details>



This document describes Redis's implementation of bitmap operations, bitfield manipulation, and cardinality estimation using HyperLogLog, including SIMD hardware acceleration and roaring bitmap integration via `bitroar.h`.

**Scope**: This page covers bitmap operations (`SETBIT`, `GETBIT`, `BITCOUNT`, `BITPOS`, `BITOP`), roaring bitmap integrations, bitfield operations (`BITFIELD` and `BITFIELD_RO`), and HyperLogLog cardinality estimation. For general string operations, see [3.1](). For memory management, see [4.2]().

## Overview

Redis provides three primary bit-manipulation and probabilistic subsystems implemented on top of the Redis string data type, treated as raw bit arrays in network byte order (big-endian).

| Feature | Purpose | Key Operations | Implementation File |
|---------|---------|----------------|---------------------|
| **Bitmaps & Roaring** | Efficient bit-level operations and compressed sets | `SETBIT`, `GETBIT`, `BITCOUNT`, `BITPOS`, `BITOP` | [src/bitops.c:1-9]() |
| **Bitfields** | Arbitrary-width integer fields within strings | `BITFIELD`, `BITFIELD_RO` | [src/bitops.c:479-498]() |
| **HyperLogLog** | Probabilistic cardinality estimation | `PFADD`, `PFCOUNT`, `PFMERGE` | [src/hyperloglog.c:1-15]() |

Sources: [src/bitops.c:1-9](), [src/bitops.c:479-498](), [src/hyperloglog.c:1-15]()

## HyperLogLog Implementation

The Redis HyperLogLog (HLL) implementation provides a probabilistic cardinality estimator using a 64-bit hash function as proposed by Heule et al. [src/hyperloglog.c:37-47](). It utilizes 16,384 6-bit registers, requiring approximately 12KB per key [src/hyperloglog.c:41-43]().

### HLL Header and Representations

Both dense and sparse representations share a 16-byte header (`hllhdr`) [src/hyperloglog.c:68-76]():

```mermaid
classDiagram
    class hllhdr {
        +char magic[4] "HYLL"
        +uint8_t encoding "HLL_DENSE or HLL_SPARSE"
        +uint8_t notused[3]
        +uint8_t card[8] "Cached cardinality (LE)"
    }
    class pfaddCommand {
        +objectEncoding()
        +HLLDenseAdd()
        +HLLSparseAdd()
    }
    pfaddCommand --> hllhdr : updates
```
Title: Hllhdr Code Structure and PFADD Data Flow

Sources: [src/hyperloglog.c:65-129]()

1. **Dense Representation**: Every 6-bit register is stored contiguously, encoded from LSB to MSB across bytes [src/hyperloglog.c:91-98]().
2. **Sparse Representation**: Uses run-length encoding (RLE) with three opcodes (`ZERO`, `XZERO`, `VAL`) optimized for low cardinalities [src/hyperloglog.c:103-124]().

When sparse storage exceeds `server.hll_sparse_max_bytes` or a register value exceeds 32, the structure is automatically promoted to the dense representation [src/hyperloglog.c:125-129]().

Sources: [src/hyperloglog.c:56-148]()

### Cardinality Caching

The `card` field in the header stores the latest computed cardinality in little-endian format [src/hyperloglog.c:78-82](). If the most significant bit of the MSB of `card` is set, the data structure has been modified since the last computation and must be recomputed [src/hyperloglog.c:84-86]().

Sources: [src/hyperloglog.c:68-86]()

## Bitmap Architecture and Roaring Integration

### Bit Indexing Convention

Redis uses big-endian bit ordering within bytes, where bit 0 is the most significant bit (MSB) of the first byte [src/bitops.c:479-498]().

```mermaid
graph LR
    subgraph "SDS String"
        Byte0["Byte 0 (0x01)"]
    end
    
    subgraph "Bit Positions"
        B0["Bit 0 (MSB)"]
        B7["Bit 7 (LSB)"]
    end
    
    Byte0 --> B0
    Byte0 --> B7
```
Title: Bitmap Big-Endian Indexing

Sources: [src/bitops.c:479-498]()

### Roaring Bitmap Integration

Redis integrates roaring bitmap support via `src/bitroar.h` [src/bitops.c:12](), allowing high-performance compressed bitmap operations alongside standard string bitmaps.

Sources: [src/bitops.c:12]()

## Bitfield Operations

Bitfield operations manipulate arbitrary-width signed (1 to 64 bits) and unsigned (1 to 63 bits) integers at arbitrary bit offsets [src/bitops.c:479-498]().

### Overflow Handling

The `BITFIELD` command supports three overflow behaviors for `INCRBY` operations via `bitfieldCommand()`:
- **WRAP**: Standard two's complement wrap-around [src/bitops.c:615-620]().
- **SAT**: Saturate to the minimum or maximum representable value [src/bitops.c:604-613]().
- **FAIL**: Return a null reply and abort the operation [src/bitops.c:602-603]().

Sources: [src/bitops.c:575-669]()

## SIMD Optimizations

### Population Count (`redisPopcount`)

Redis dynamically selects optimized population count routines based on compiled CPU features [src/bitops.c:71-81]().

```mermaid
graph TB
    subgraph "Execution Entry"
        RPC["redisPopcount()"]
    end
    
    subgraph "CPU Feature Routing"
        AVX512Check{"__builtin_cpu_supports('avx512f')"}
        POPCNTCheck{"__builtin_cpu_supports('popcnt')"}
        NEONCheck["HAVE_AARCH64_NEON"]
    end
    
    subgraph "Code Entities"
        R512["bitopCommandAVX512() / redisPopCountAvx512()"]
        RP1["redisPopcount() (POPCNT unrolled 32B)"]
        RNEON["redisPopCountAarch64()"]
        RGEN["bitsinbyte[256] Loop"]
    end
    
    RPC --> AVX512Check
    AVX512Check -->|Yes| R512
    AVX512Check -->|No| POPCNTCheck
    POPCNTCheck -->|Yes| RP1
    POPCNTCheck -->|No| NEONCheck
    NEONCheck -->|Active| RNEON
    NEONCheck -->|Fallback| RGEN
```
Title: Population Count Dispatch and Execution Flow

Sources: [src/bitops.c:68-268](), [src/config.h:131-137]()

### Bitwise Operations (`BITOP`)

`BITOP` commands (`AND`, `OR`, `XOR`, `NOT`) leverage AVX-2 and AVX-512 vector instructions when processing large byte arrays (`minlen >= 10000` and `numkeys >= 8`), using `_mm512_loadu_si512` and `_mm512_storeu_si512` [src/bitops.c:1078-1115]().

Sources: [src/bitops.c:922-1165]()

## Command Implementation Details

### `BITPOS` Implementation

`redisBitpos` scans bitmaps for the first occurrence of a bit set to 0 or 1 [src/bitops.c:392-477](). It aligns pointers to word boundaries [src/bitops.c:403-412](), scans whole `unsigned long` words [src/bitops.c:415-430](), and finishes with bitmask checks [src/bitops.c:451-463]().

Sources: [src/bitops.c:392-477]()

### String Growth for Bitmaps

When `SETBIT` or `BITFIELD` write beyond the current string length, `lookupStringForBitCommand()` invokes `sdsgrowzero` to pad the string with zero bytes up to the required offset [src/bitops.c:784-809]().

Sources: [src/bitops.c:784-809]()

---

# Page: Vector Sets

# Vector Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/vector-sets/README.md](modules/vector-sets/README.md)
- [modules/vector-sets/commands.json](modules/vector-sets/commands.json)
- [modules/vector-sets/hnsw.c](modules/vector-sets/hnsw.c)
- [modules/vector-sets/hnsw.h](modules/vector-sets/hnsw.h)
- [modules/vector-sets/mixer.h](modules/vector-sets/mixer.h)
- [modules/vector-sets/test.py](modules/vector-sets/test.py)
- [modules/vector-sets/tests/bin_vectorization.py](modules/vector-sets/tests/bin_vectorization.py)
- [modules/vector-sets/tests/concurrent_vsim_and_vrem.py](modules/vector-sets/tests/concurrent_vsim_and_vrem.py)
- [modules/vector-sets/tests/dimension_validation.py](modules/vector-sets/tests/dimension_validation.py)
- [modules/vector-sets/tests/epsilon.py](modules/vector-sets/tests/epsilon.py)
- [modules/vector-sets/tests/persistence.py](modules/vector-sets/tests/persistence.py)
- [modules/vector-sets/tests/rdb_max_links_cap.py](modules/vector-sets/tests/rdb_max_links_cap.py)
- [modules/vector-sets/tests/rdb_params_count_cap.py](modules/vector-sets/tests/rdb_params_count_cap.py)
- [modules/vector-sets/tests/rdb_utils.py](modules/vector-sets/tests/rdb_utils.py)
- [modules/vector-sets/tests/vadd_cas_setattr.py](modules/vector-sets/tests/vadd_cas_setattr.py)
- [modules/vector-sets/tests/vismember.py](modules/vector-sets/tests/vismember.py)
- [modules/vector-sets/tests/vrand-ping-pong.py](modules/vector-sets/tests/vrand-ping-pong.py)
- [modules/vector-sets/tests/vrandmember.py](modules/vector-sets/tests/vrandmember.py)
- [modules/vector-sets/tests/vrange.py](modules/vector-sets/tests/vrange.py)
- [modules/vector-sets/tests/with.py](modules/vector-sets/tests/with.py)
- [modules/vector-sets/vset.c](modules/vector-sets/vset.c)
- [modules/vector-sets/w2v.c](modules/vector-sets/w2v.c)
- [src/logreqres.c](src/logreqres.c)
- [tests/vectorset/vectorset.tcl](tests/vectorset/vectorset.tcl)
- [utils/req-res-log-validator.py](utils/req-res-log-validator.py)

</details>



Vector Sets are a native data type introduced in **Redis 8.0** that combine the interface of sorted sets with high-dimensional floating-point vector storage and similarity search capabilities [modules/vector-sets/README.md:1-8](). Built on top of an optimized **HNSW (Hierarchical Navigable Small World)** graph index, Vector Sets support nearest-neighbor searches, scalar attribute filtering, quantization, and dimensionality reduction [modules/vector-sets/README.md:3-11]().

---

## 1. Overview and Internal Data Structures

Vector Sets maintain a dual representation for every key:
1. **HNSW Graph Index (`HNSW`)**: Manages the proximity graph structure for fast approximate nearest neighbor (ANN) searches [modules/vector-sets/vset.c:148](), [modules/vector-sets/hnsw.h:97-124]().
2. **Element-to-Node Mapping (`RedisModuleDict`)**: Maps string identifiers ($O(1)$ lookup) to their corresponding graph nodes (`hnswNode`) [modules/vector-sets/vset.c:149](), [modules/vector-sets/hnsw.h:56-82]().

The core structure governing the HNSW index is defined in `hnsw.h` and manipulated via `vset.c`.

**Diagram: Code Entity Space for Vector Insertion and Search Pipeline**
```mermaid
graph TD
    ClientReq["Client Request"] --> VAddCmd["vaddCommand() [modules/vector-sets/vset.c:2000-2001]()"]
    ClientReq --> VSimCmd["vsimCommand() [modules/vector-sets/vset.c:2500-2501]()"]
    
    VAddCmd --> CreateCheck{"Key Exists?"}
    CreateCheck -- "No" --> VSetCreate["vectorSetCreate() [modules/vector-sets/vset.c:1500-1501]()"]
    VSetCreate --> HnswNew["hnsw_new() [modules/vector-sets/hnsw.h:139]()"]
    
    CreateCheck -- "Yes" --> DictGet["RedisModule_DictGet() [modules/vector-sets/vset.c:2040]()"]
    DictGet --> HnswInsert["hnsw_insert() [modules/vector-sets/hnsw.h:143]()"]
    HnswNew --> HnswInsert
    
    VSimCmd --> ThreadCheck{"CAS / NOTHREAD?"}
    ThreadCheck -- "Default (Threaded)" --> VSimThread["VSIM_thread() [modules/vector-sets/vset.c:2100]()"]
    ThreadCheck -- "NOTHREAD" --> HnswSearch["hnsw_search() [modules/vector-sets/hnsw.h:145]()"]
    VSimThread --> HnswSearch
    HnswSearch --> PQueue["pqueue *pq_new() [modules/vector-sets/hnsw.h:182]()"]
```
Sources: [modules/vector-sets/vset.c:148-149](), [modules/vector-sets/vset.c:1500-1501](), [modules/vector-sets/vset.c:2040](), [modules/vector-sets/hnsw.h:139-145](), [modules/vector-sets/hnsw.h:182]().

---

## 2. HNSW Graph Index and Quantization

The HNSW engine implemented in `hnsw.c` and `hnsw.h` features several performance and memory optimizations:

* **Bi-directional Links**: Strictly enforces bidirectional edges, enabling complete element deletion and relinking of orphaned nodes without relying on "tombstone" markers [modules/vector-sets/hnsw.c:11-26]().
* **Normalization on Insert**: Vectors are normalized during insertion, making cosine similarity and dot product mathematically equivalent and simplifying distance checks [modules/vector-sets/hnsw.c:15-18]().
* **SIMD Acceleration**: Explicit compilation targets (`HAVE_AVX2`, `HAVE_AVX512`, `HAVE_POPCNT`) allow optimized vector dot products and binary Hamming distance calculations [modules/vector-sets/hnsw.c:50-89]().

### Quantization Formats
Vector Sets support three storage formats to balance memory consumption and search recall:

| Quantization Type | Macro / Flag | Implementation Details |
| :--- | :--- | :--- |
| **FP32** | `HNSW_QUANT_NONE` | Unquantized 32-bit floating-point representation [modules/vector-sets/hnsw.h:36]() |
| **Q8** | `HNSW_QUANT_Q8` | Per-vector 8-bit signed integer quantization storing a scaling `quants_range` factor [modules/vector-sets/hnsw.c:20-22](), [modules/vector-sets/hnsw.h:37]() |
| **BIN** | `HNSW_QUANT_BIN` | Binary quantization using normalized Hamming distance (`hamming_bits * 2 / dim`) [modules/vector-sets/README.md:57-59](), [modules/vector-sets/hnsw.h:38]() |

Sources: [modules/vector-sets/hnsw.c:11-89](), [modules/vector-sets/hnsw.h:36-38](), [modules/vector-sets/README.md:57-59]().

---

## 3. Filtered Similarity Search

The `VSIM` command supports filtered similarity search by combining vector distance traversal with scalar expression evaluation [modules/vector-sets/README.md:10-11]().

* **Expression Evaluator**: Scalar filters are parsed and evaluated via an embedded expression compiler (`expr.c`) [modules/vector-sets/vset.c:122-124]().
* **Filtered Traversal**: During graph exploration in `hnsw_search_with_filter()`, candidate nodes whose associated attribute maps fail the expression evaluation are pruned prior to queue insertion [modules/vector-sets/hnsw.h:148](), [modules/vector-sets/README.md:10-11]().
* **Attribute Storage**: Metadata attributes are attached to elements via `VSETATTR` or the `SETATTR` parameter in `VADD` [modules/vector-sets/README.md:63-65]().

Sources: [modules/vector-sets/vset.c:122-124](), [modules/vector-sets/hnsw.h:148](), [modules/vector-sets/README.md:10-11]().

---

## 4. Dimensionality Reduction and Validation

Vector Sets allow incoming high-dimensional vectors to be projected down to a smaller dimension using **Random Projection**:
* **Projection Matrix**: Generated at creation when `REDUCE <dim>` is supplied, and persisted alongside the vector set index [modules/vector-sets/README.md:47-49]().
* **Dimension Bounds**: Input dimensions are strictly checked against the configured projection or index dimensionality. The maximum allowed input vector dimension is restricted to $2^{16}$ ($65,536$) (`VSET_MAX_VECTOR_DIM`) [modules/vector-sets/vset.c:139](), [modules/vector-sets/tests/dimension_validation.py:27-48]().

Sources: [modules/vector-sets/vset.c:139](), [modules/vector-sets/README.md:47-49](), [modules/vector-sets/tests/dimension_validation.py:27-48]().

---

## 5. Threading, Concurrency, and Locking

To prevent long-running computations from blocking the main Redis event loop, Vector Sets implement background threading for specific operations [modules/vector-sets/vset.c:12-21]().

* **`VSIM` Background Search**: By default, similarity searches execute graph traversal in a worker thread [modules/vector-sets/vset.c:15]().
* **`VADD` CAS Mode**: When the `CAS` option is specified, candidate neighbor collection runs asynchronously. The actual structural insertion is completed via a reply callback (`VADD_CASReply()`) executed in the main Redis thread [modules/vector-sets/vset.c:16-21]().
* **Read-Write Locking**: Each Vector Set object is protected by an `in_use` read-write lock. Background readers acquire the lock in read mode, while destructive or structural updates (e.g., `DEL`, `VREM`, `VSETATTR`) acquire the lock in write mode via `vectorSetWaitAllBackgroundClients()` [modules/vector-sets/vset.c:36-54]().

**Diagram: Thread Synchronization and Execution Flow**
```mermaid
graph TD
    MainThread["Main Redis Thread"] --> CheckCAS{"VADD with CAS?"}
    CheckCAS -- "Yes" --> SpawnThread["Spawn Worker Thread"]
    SpawnThread --> WorkerTask["VADD_thread() [modules/vector-sets/vset.c:2300]()"]
    WorkerTask --> HnswSearchAsync["hnsw_search() [modules/vector-sets/hnsw.h:145]()"]
    HnswSearchAsync --> SignalMain["Signal Main Thread Completion"]
    SignalMain --> CASReply["VADD_CASReply() [modules/vector-sets/vset.c:2200]()"]
    CASReply --> MainInsert["hnsw_insert() [modules/vector-sets/hnsw.h:143]()"]
    
    CheckCAS -- "No (Sync)" --> MainInsert
    
    DestroyKey["DEL / VREM / VSETATTR"] --> WaitClients["vectorSetWaitAllBackgroundClients() [modules/vector-sets/vset.c:39]()"]
    WaitClients --> AcquireWriteLock["Acquire in_use rwlock (Write Mode)"]
```
Sources: [modules/vector-sets/vset.c:12-54](), [modules/vector-sets/hnsw.h:143-145]().

---

## 6. Persistence, Serialization, and Bounds

Vector Sets serialize completely into RDB streams. To protect against malformed or malicious payloads during `RESTORE`, safety limits are enforced on graph parameters [modules/vector-sets/tests/rdb_params_count_cap.py:5-10](), [modules/vector-sets/tests/rdb_max_links_cap.py:49-60]().

* **`HNSW_MAX_SERIALIZED_NODE_PARAMS`**: Upper bound restricting the number of `uint64_t` parameters a serialized node can contain, preventing memory exhaustion attacks [modules/vector-sets/hnsw.h:32-33]().
* **`HNSW_MAX_M`**: Absolute sanity limit bounding max link degrees ($M \le 4096$) [modules/vector-sets/hnsw.h:22]().

Sources: [modules/vector-sets/hnsw.h:22](), [modules/vector-sets/hnsw.h:32-33](), [modules/vector-sets/tests/rdb_params_count_cap.py:5-10](), [modules/vector-sets/tests/rdb_max_links_cap.py:49-60]().

---

## 7. Command Reference Summary

| Command | Description | Complexity |
| :--- | :--- | :--- |
| `VADD` | Adds or updates an element and its vector. Supports `CAS` and `REDUCE` [modules/vector-sets/commands.json:2-101]() | $O(\log N)$ [modules/vector-sets/commands.json:4]() |
| `VSIM` | Performs nearest-neighbor vector similarity search. Supports `FILTER` [modules/vector-sets/commands.json:124-217]() | $O(\log N)$ [modules/vector-sets/commands.json:125]() |
| `VREM` | Removes an element and its vector from the set [modules/vector-sets/commands.json:102-122]() | $O(\log N)$ [modules/vector-sets/commands.json:104]() |
| `VCARD` | Returns the number of elements in the vector set [modules/vector-sets/commands.json:237-254]() | $O(1)$ [modules/vector-sets/commands.json:239]() |
| `VDIM` | Returns the dimensionality of vectors in the set [modules/vector-sets/commands.json:219-236]() | $O(1)$ [modules/vector-sets/commands.json:221]() |
| `VEMB` | Retrieves the raw or formatted vector for an element [modules/vector-sets/commands.json:255-281]() | $O(1)$ [modules/vector-sets/commands.json:257]() |
| `VGETATTR` | Retrieves scalar metadata attributes for an element [modules/vector-sets/README.md:63]() | $O(1)$ [modules/vector-sets/commands.json:339]() |
| `VSETATTR` | Sets or updates scalar metadata attributes for an element [modules/vector-sets/README.md:63]() | $O(1)$ [modules/vector-sets/commands.json:315]() |
| `VISMEMBER`| Checks if a string element exists in the vector set [modules/vector-sets/README.md:34]() | $O(1)$ [modules/vector-sets/commands.json:359]() |

Sources: [modules/vector-sets/commands.json:1-400](), [modules/vector-sets/README.md:34-110]().

---

# Page: Array Data Type

# Array Data Type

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
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



The Array data type provides a sparse array with a 64-bit index space. This data type is designed to handle massive, sparsely populated address spaces efficiently while providing a rich set of operations including aggregate functions, regex searching, and ring-buffer capabilities.

## Implementation Details

The Array data type is implemented in `sparsearray.c` and `sparsearray.h` (included in the server header). It utilizes a two-level directory structure to manage data, allowing it to scale from small, dense collections to large, sparse datasets without significant memory overhead.

### Sparse Array Structure

The core of the Array data type is the `sparsearray` structure. It maintains the global state of the array, including its metadata and the collection of slices that store the actual data.

- `num_elements`: The total number of elements currently stored in the array.
- `max_index`: The maximum index ever set in the array.
- `slices`: A dictionary (`dict`) mapping slice IDs to `sparsearraySlice` objects.
- `ring_buffer_mode`: A flag indicating if the array is operating in ring buffer mode.
- `ring_buffer_head`: The starting index for ring buffer mode.
- `ring_buffer_capacity`: The maximum capacity in ring buffer mode.

**Code Entity Mapping: Sparse Array Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space (sparsearray.h)"
        SA["struct sparsearray"]
        SL["dict *slices"]
        RB["Ring Buffer State"]
    end

    subgraph "Data Storage"
        SLICE1["sparsearraySlice (ID: 0)"]
        SLICE2["sparsearraySlice (ID: N)"]
    end

    SA --> SL
    SA --> RB
    SL --> SLICE1
    SL --> SLICE2
```
Sources: [src/server.h:25-25]()

### Slices and Encodings

The `sparsearray` is partitioned into `sparsearraySlice` objects. Each slice covers a contiguous range of the 64-bit index space. Redis dynamically chooses between two encodings for these slices based on the density of the data.

- **Dense Slices (`SPARSEARRAY_SLICE_TYPE_DENSE`)**: These store elements contiguously in a `listpack`. This is the preferred encoding for slices where most indices are populated, providing high memory efficiency.
- **Sparse Slices (`SPARSEARRAY_SLICE_TYPE_SPARSE`)**: These use a `dict` to map relative indices to values. This is used when indices within a slice range are scattered, preventing the allocation of large empty spaces.

**Code Entity Mapping: Slice Encodings**

```mermaid
graph LR
    subgraph "sparsearraySlice struct"
        TYPE["type (Dense vs Sparse)"]
        RANGE["start_idx to end_idx"]
        DATA["void *data"]
    end

    TYPE -- "SPARSEARRAY_SLICE_TYPE_DENSE" --> LP["listpack"]
    TYPE -- "SPARSEARRAY_SLICE_TYPE_SPARSE" --> DI["dict.c"]
```
Sources: [src/server.h:25-25](), [src/server.h:55-56]()

### Value Encoding (Tagged Pointers)

To avoid excessive memory allocations, values are stored using the `sparsearrayValue` union. Redis uses tagged pointers to embed small values (like integers or doubles) directly within the pointer or listpack entry when possible.

```c
typedef union sparsearrayValue {
    long long ll;
    double d;
    sds s;
    void *ptr;
} sparsearrayValue;
```
Sources: [src/server.h:25-25]()

## Data Flow and Command Execution

When a client issues an Array command, the command processor identifies the array type and routes the request to the sparse array implementation.

**Data Flow: Command Execution Path**

```mermaid
graph TD
    A["Client Request (e.g., ARSET)"] --> B["processCommand() (server.c)"]
    B --> C["call() (server.c)"]
    C --> D["arsetCommand() (sparsearray.c)"]
    D --> E["sparsearraySet()"]
    E --> F{"Slice Exists?"}
    F -- "No" --> G["sparsearrayCreateSlice()"]
    F -- "Yes" --> H["Update Slice Data"]
    H --> I["Check Density Thresholds"]
    I -- "Too Sparse" --> J["Convert to dict"]
    I -- "Dense Enough" --> K["Convert to listpack"]
```
Sources: [src/server.c:111-118](), [src/server.h:25-25]()

## Array Commands

The Array data type supports a comprehensive set of commands for manipulation, querying, and aggregation.

### Basic Manipulation
- `ARSET key index value [NX|XX]`: Sets a value at a 64-bit index. Supports conditional updates.
- `ARGET key index`: Retrieves a single value.
- `ARDEL key index [index ...]`: Removes one or more elements.
- `ARINSERT key index value [value ...]`: Shifts existing elements to insert new values at a specific index.

### Range and Bulk Operations
- `ARGETRANGE key start end`: Returns all elements in a specified index range.
- `ARDELRANGE key start end`: Efficiently deletes a continuous range of indices.
- `ARMGET key index [index ...]`: Bulk retrieval of non-contiguous indices.
- `ARMSET key index value [index value ...]`: Bulk setting of multiple indices.

### Aggregation and Search (`AROP` and `ARGREP`)
The `AROP` command provides high-performance server-side aggregation:
- `SUM`, `MIN`, `MAX`: Arithmetic and extreme value calculation.
- `AND`, `OR`, `XOR`: Bitwise operations for integer-encoded values.
- `MATCH`: Counts elements matching a specific value.
- `USED`: Returns the number of indices actually populated in a range.

`ARGREP` allows searching through the array values:
- Supports **Regex**, **Glob**, and **Exact** matching.
- Can be restricted to a specific index range with `[start end]`.
- Supports pagination via `COUNT`.

### Ring Buffer Mode (`ARRING`)
The `ARRING` command converts a standard Array into a fixed-capacity circular buffer. In this mode, `ARINSERT` or `ARSET` operations that exceed the `capacity` will overwrite the oldest elements, managed by `ring_buffer_head`.

### Iteration and Introspection
- `ARSCAN key cursor [MATCH pattern] [COUNT count]`: Cursor-based iteration over the populated indices.
- `ARNEXT key index [COUNT count]`: Returns the next N elements starting from a specific index.
- `ARSEEK key index`: Moves the internal iterator to a specific position.
- `ARLEN key`: Returns the total number of elements (`num_elements`).
- `ARINFO key`: Provides technical metadata including memory encoding and ring buffer configuration.

Sources: [src/server.h:25-25](), [src/redismodule.h:92-92]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bitops.c](src/bitops.c)
- [src/commands/pfmerge.json](src/commands/pfmerge.json)
- [src/config.h](src/config.h)
- [src/evict.c](src/evict.c)
- [src/expire.c](src/expire.c)
- [src/hyperloglog.c](src/hyperloglog.c)
- [src/redis-check-aof.c](src/redis-check-aof.c)
- [src/zmalloc.c](src/zmalloc.c)
- [src/zmalloc.h](src/zmalloc.h)
- [tests/integration/aof-multi-part.tcl](tests/integration/aof-multi-part.tcl)
- [tests/integration/aof-race.tcl](tests/integration/aof-race.tcl)
- [tests/integration/aof.tcl](tests/integration/aof.tcl)
- [tests/support/aofmanifest.tcl](tests/support/aofmanifest.tcl)
- [tests/unit/bitfield.tcl](tests/unit/bitfield.tcl)
- [tests/unit/bitops.tcl](tests/unit/bitops.tcl)
- [tests/unit/expire.tcl](tests/unit/expire.tcl)
- [tests/unit/hyperloglog.tcl](tests/unit/hyperloglog.tcl)
- [tests/unit/other.tcl](tests/unit/other.tcl)

</details>



This page provides an orientation to the Redis memory management subsystem. It covers the custom allocator wrapper (`zmalloc`), active defragmentation, key eviction, key expiration, and lazy freeing. It serves as the parent overview for three subsystem pages:

- For eviction algorithms (LRU/LFU), active/passive key expiration, hash field expiration (HFE), and maxmemory policies, see [Eviction and Expiration Policies](#4.1).
- For allocator internals, memory tracking, and defragmentation details, see [Memory Allocators and Defragmentation](#4.2).
- For the SDS string library, see [SDS String Library](#4.3).

---

## Subsystem Overview

Redis manages memory through several cooperating mechanisms. Every allocation goes through `zmalloc`, a thin wrapper that tracks usage and abstracts the backend allocator. Long-running servers accumulate heap fragmentation; the active defragmenter periodically relocates allocations to return pages to the OS. When the heap exceeds `maxmemory`, the eviction subsystem selects and removes keys. Separately, keys with TTLs are expired both lazily (on access) and actively (in cron jobs). Finally, large deletions are offloaded to background threads via lazy freeing to avoid latency spikes.

**Component diagram: memory management subsystems and their source files**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        REQ["ClientRequest"]
        CRON["BackgroundCron"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        SERVER["server.c"]
        ZMALLOC["zmalloc.c"]
        EXPIRE["expire.c"]
        EVICT["evict.c"]
        LAZY["lazyfree.c"]
        DEFRAG["defrag.c"]
        DICT["dict.c"]
        JEMALLOC["jemalloc"]
    end

    REQ --> SERVER
    CRON --> SERVER
    SERVER --> ZMALLOC
    SERVER --> EXPIRE["activeExpireCycle"]
    SERVER --> EVICT["performEvictions"]
    SERVER --> LAZY["lazyfree.c"]
    ZMALLOC --> JEMALLOC
    DEFRAG["activeDefragAlloc"] --> ZMALLOC
    EVICT --> DICT
    EXPIRE --> DICT
    LAZY --> ZMALLOC
```

Sources: [src/dict.c:28-28](), [src/expire.c:13-16](), [src/evict.c:13-16](), [src/defrag.c:21-24]()

---

## Allocator Selection

Redis supports multiple allocator backends, chosen at compile time. On Linux, `jemalloc` is the default because it offers superior fragmentation behavior and provides extensions required for active defragmentation, such as `je_get_defrag_hint` [src/defrag.c:144-144](). The `je_malloc_conf` settings in `zmalloc.c` override jemalloc defaults for specific tuning, such as `tcache_nslots_small_max` and `lg_tcache_nslots_mul` [tests/unit/other.tcl:37-40]().

| Feature | Requirement | Source Reference |
|---|---|---|
| Active Defrag | `HAVE_DEFRAG` (jemalloc) | [src/zmalloc.h:82-84]() |
| Memory Tracking | `zmalloc` wrapper | [src/zmalloc.c:106-117]() |
| Pointer Tagging | 8-byte alignment | [src/config.h:38-44]() |

Sources: [src/zmalloc.c:59-93](), [src/zmalloc.h:79-85](), [tests/unit/other.tcl:37-40]()

---

## The `zmalloc` Wrapper

Every Redis allocation flows through the `zmalloc` wrapper [src/zmalloc.c:98-114](). This layer tracks memory usage to enforce `maxmemory` limits and provide statistics for the `INFO memory` command using per-thread accounting slots (`used_memory`) [src/zmalloc.c:95-110]().

### Core Allocation Logic

Redis uses `zmalloc` for general allocations and specialized versions like `zmalloc_no_tcache` for defragmentation to ensure that pointers are truly moved rather than recycled from a thread-local cache [src/zmalloc.h:141-144]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        ALLOC["MemoryAllocation"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        ZMALLOC["zmalloc.c"]
        JE["je_malloc"]
        STATS["update_used_memory_entry"]
        CRON["serverCron"]
    end

    ALLOC --> ZMALLOC
    ZMALLOC --> JE
    JE --> STATS
    STATS --> CRON
```

Sources: [src/zmalloc.c:95-177](), [src/zmalloc.h:98-110]()

---

## Active Defragmentation

Active defragmentation incrementally relocates live allocations to compact heap regions. It identifies fragmented slabs by asking the allocator for hints via `je_get_defrag_hint` [src/defrag.c:144-144](). The `defrag.c` module implements the core logic, scanning the keyspace across multiple stages (e.g., `defragStageDbKeys`) [src/defrag.c:117-117](). The defragmentation process is controlled by configuration parameters like `active-defrag-threshold-lower` and `active-defrag-threshold-upper` [src/config.h:1-50]().

For details, see [Memory Allocators and Defragmentation](#4.2).

Sources: [src/defrag.c:1-120](), [src/zmalloc.h:79-85]()

---

## Key Eviction and Expiration

Redis maintains memory limits by removing keys when `maxmemory` is reached or when their Time-To-Live (TTL) expires.

### Maxmemory Eviction
When usage exceeds `server.maxmemory`, Redis executes the eviction policy. It uses an eviction pool (`EvictionPoolLRU`) of size 16 to store candidates ordered by idle time or frequency [src/evict.c:36-46]().
- **LRU/LFU**: Approximated via sampling `server.maxmemory_samples` keys [src/evict.c:134-141]().
- **TTL**: Evicts keys closest to expiration [src/evict.c:163-165]().

### Key Expiration
Expiration is managed via two main paths:
1. **Passive**: Checked during key lookup (lazy expiration).
2. **Active**: `activeExpireCycle` runs in the background, sampling keys from the `expires` dict [src/expire.c:96-128](). The `activeExpireCycleTryExpire` function attempts to expire a key and propagates the `DEL` command if successful [src/expire.c:40-54]().

**Hash Field Expiration (HFE):** Individual fields in a hash can expire independently, managed by the `activeSubexpires` callback which interacts with the `subexpires` ebuckets [src/expire.c:148-170]().

For details, see [Eviction and Expiration Policies](#4.1).

Sources: [src/evict.c:36-168](), [src/expire.c:40-170](), [tests/unit/expire.tcl:184-198]()

---

## Simple Dynamic Strings (SDS)

SDS is the string library used throughout Redis. It is binary-safe and optimizes memory by using different header types based on string length. In dictionary implementations, SDS strings are treated efficiently for key storage and lookup optimizations [src/config.h:38-44]().

For details, see [SDS String Library](#4.3).

Sources: [src/config.h:38-44](), [src/zmalloc.c:1-50]()

---

## Lazy Freeing

To prevent the main thread from blocking on large object deletions, Redis can offload freeing to background threads. This is monitored via metrics like `lazyfree_pending_objects`. The `deleteExpiredKeyAndPropagate` function, called during active expiration, handles the actual deletion and propagation, which can involve lazy freeing [src/expire.c:46-46]().

Sources: [src/expire.c:40-54](), [src/zmalloc.c:31-33]()

---

# Page: Eviction and Expiration Policies

# Eviction and Expiration Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/hexpire.json](src/commands/hexpire.json)
- [src/commands/hexpireat.json](src/commands/hexpireat.json)
- [src/commands/hexpiretime.json](src/commands/hexpiretime.json)
- [src/commands/hpersist.json](src/commands/hpersist.json)
- [src/commands/hpexpire.json](src/commands/hpexpire.json)
- [src/commands/hpexpireat.json](src/commands/hpexpireat.json)
- [src/commands/hpexpiretime.json](src/commands/hpexpiretime.json)
- [src/commands/hpttl.json](src/commands/hpttl.json)
- [src/commands/httl.json](src/commands/httl.json)
- [src/evict.c](src/evict.c)
- [src/expire.c](src/expire.c)
- [src/redis-check-aof.c](src/redis-check-aof.c)
- [tests/integration/aof-multi-part.tcl](tests/integration/aof-multi-part.tcl)
- [tests/integration/aof-race.tcl](tests/integration/aof-race.tcl)
- [tests/integration/aof.tcl](tests/integration/aof.tcl)
- [tests/support/aofmanifest.tcl](tests/support/aofmanifest.tcl)
- [tests/unit/expire.tcl](tests/unit/expire.tcl)
- [tests/unit/other.tcl](tests/unit/other.tcl)

</details>



## Purpose and Scope

This document explains the memory management strategies in the Redis codebase for removing keys and hash fields when they are no longer needed. It covers three distinct but related mechanisms:

1.  **Key Expiration**: Automatic removal of keys based on time-to-live (TTL) settings.
2.  **Key Eviction**: Removal of keys to free memory when the `maxmemory` limit is reached.
3.  **Hash Field Expiration (HFE)**: Fine-grained expiration for individual fields within hash data structures, introduced in Redis 8.0.

For information about memory allocators and defragmentation, see [Memory Allocators and Defragmentation](). For persistence mechanisms (RDB/AOF), see [Persistence and Replication]().

---

## Conceptual Overview

Redis employs two complementary approaches to manage key lifecycle:

| Mechanism | Trigger | Purpose | Proactive/Reactive |
| :--- | :--- | :--- | :--- |
| **Expiration** | Time-based (TTL) | Remove keys that have exceeded their configured lifetime. | Both (active + passive) |
| **Eviction** | Memory pressure (`maxmemory`) | Free memory by removing keys based on policy (LRU, LFU, etc.). | Reactive |

**Key Distinction**: Expiration is deterministic and time-based, while eviction is opportunistic and memory-pressure-based.

### System Flow to Code Entity Mapping

The following diagram maps high-level memory management concepts to the specific functions and structures in the Redis codebase.

**Diagram: Memory Management Control Flow**
```mermaid
graph TB
    subgraph "Memory_Control_Logic"
        maxmemory_config["maxmemory_config"]
        server_hz["server.hz"]
    end

    subgraph "Code_Entry_Points"
        serverCron["serverCron()"]
        beforeSleep["beforeSleep()"]
        processCommand["processCommand()"]
        lookupKey["lookupKey*()"]
    end

    subgraph "Core_Implementation"
        ACTIVE["activeExpireCycle()<br/>(src/expire.c)"]
        PASSIVE["expireIfNeeded()<br/>(src/db.c)"]
        EVICT["performEvictions()<br/>(src/evict.c)"]
    end

    subgraph "Data_Storage"
        DICT["db->dict_(kvstore)"]
        EXP["db->expires_(kvstore)"]
        SUBEXP["db->subexpires_(ebuckets)"]
    end

    serverCron -->|"Slow_Cycle"| ACTIVE
    beforeSleep -->|"Fast_Cycle"| ACTIVE
    processCommand -->|"Check_Maxmemory"| EVICT
    lookupKey --> PASSIVE
    
    ACTIVE -->|"Sample"| EXP
    ACTIVE -->|"Scan_Sub-expires"| SUBEXP
    PASSIVE -->|"Check_Key"| EXP
    EVICT -->|"Sample_Candidates"| DICT
```

Sources: [src/expire.c:56-94](), [src/evict.c:134-175](), [src/expire.c:148-170]()

---

## Key Expiration

Redis implements a **hybrid expiration strategy** combining active and passive approaches to efficiently remove expired keys without blocking operations.

### Expiration Tracking

Keys with TTLs are tracked in the `expires` dictionary within the `redisDb` structure. In Redis 8.0, this is managed via the `kvstore` abstraction. The expiration time is stored as an absolute Unix timestamp in milliseconds [src/expire.c:40-42]().

### Active Expiration

The `activeExpireCycle()` function runs periodically to proactively expire keys. It supports two modes: `ACTIVE_EXPIRE_CYCLE_FAST` and `ACTIVE_EXPIRE_CYCLE_SLOW` [src/expire.c:78-84]().

**Algorithm Flow**:
1.  **Time Budgeting**: Calculates a CPU time limit based on `server.hz` and `ACTIVE_EXPIRE_CYCLE_SLOW_TIME_PERC` (default 25%) [src/expire.c:98-100]().
2.  **Sampling**: Iterates through databases. For each DB, it samples `ACTIVE_EXPIRE_CYCLE_KEYS_PER_LOOP` (default 20) keys using `expireScanCallback` [src/expire.c:96-100](), [src/expire.c:114-128]().
3.  **Deletion**: Calls `activeExpireCycleTryExpire()` which deletes the key and propagates the deletion if the TTL has passed [src/expire.c:40-54]().
4.  **Adaptive Termination**: If the percentage of expired keys in a sample exceeds `ACTIVE_EXPIRE_CYCLE_ACCEPTABLE_STALE` (10%), it continues sampling to aggressively reclaim memory [src/expire.c:99-100]().

Sources: [src/expire.c:95-128](), [src/expire.c:40-54]()

### Passive (Lazy) Expiration

Keys are also checked for expiration whenever they are accessed via `expireIfNeeded()`. This ensures that expired keys are never returned to clients, even if the active cycle hasn't reached them yet.

### Expiration Propagation

When a key is expired (either actively or passively), the deletion is propagated:
*   **AOF**: A `DEL` command is appended to the AOF [src/expire.c:51-53]().
*   **Replicas**: The deletion is sent to all connected replicas to maintain consistency [src/expire.c:47-50]().

Sources: [src/expire.c:40-54]()

---

## Key Eviction

When `used_memory` exceeds the configured `maxmemory` limit, Redis executes `performEvictions()` to reclaim space.

### Eviction Policies

Redis supports several policies determined by `server.maxmemory_policy`:
*   **LRU (Least Recently Used)**: Approximated using a 24-bit clock in `robj->lru` [src/evict.c:55-71]().
*   **LFU (Least Frequently Used)**: Uses a logarithmic counter (0-255) and a decay period via `LFUDecrAndReturn()` [src/evict.c:162-163]().
*   **Volatile-TTL**: Evicts keys with the shortest remaining TTL [src/evict.c:163-166]().
*   **Random**: Evicts keys randomly from the keyspace or the expires dict.

### LRU Approximation and the Eviction Pool

Redis does not maintain a perfect LRU list. Instead, it uses an **eviction pool** to improve the quality of its approximation [src/evict.c:25-35]().

**Diagram: Eviction Candidate Selection**
```mermaid
graph LR
    subgraph "Eviction_Pool_(EvictionPoolLRU)"
        E1["Entry_1_(idle:_100ms)"]
        E2["Entry_2_(idle:_500ms)"]
        E3["Entry_3_(idle:_1200ms)"]
        NULL["..."]
        E16["Entry_16_(idle:_9999ms)"]
    end

    subgraph "Sampling_Logic"
        SAMPLE["kvstoreDictGetSomeKeys()"]
        CALC["estimateObjectIdleTime()"]
    end

    DB["redisDb_(kvstore)"] --> SAMPLE
    SAMPLE --> CALC
    CALC -->|"Insert_if_idle_>_pool.min"| E1
```

**Implementation Details**:
1.  **Pool Allocation**: `evictionPoolAlloc()` creates a pool of `EVPOOL_SIZE` (16) entries [src/evict.c:112-124]().
2.  **Populating**: `evictionPoolPopulate()` samples `server.maxmemory_samples` keys from a random slot via `kvstoreGetFairRandomDictIndex` [src/evict.c:134-141](). It calculates "idle time" (or inverse frequency for LFU) and inserts them into the pool in ascending order of idleness [src/evict.c:142-175]().
3.  **Victim Selection**: `performEvictions()` selects the entry at the end of the pool (highest idle time/lowest frequency) for deletion.

Sources: [src/evict.c:38-44](), [src/evict.c:112-124](), [src/evict.c:134-175]()

---

## Hash Field Expiration (HFE)

Introduced in Redis 8.0, HFE allows individual fields within a Hash to have their own TTLs.

### HFE Architecture

HFE uses a two-level tracking system:
1.  **Global Level**: `db->subexpires` tracks which Hash keys contain at least one expiring field [src/expire.c:148-152](). This uses the `ebuckets` data structure.
2.  **Local Level**: For hashes, internal structures manage field-level TTLs. Each hash instance with HFE maintains a private `ebuckets` instance.

### Active Sub-expiration

Active expiration of hash fields is integrated into the main `activeExpireCycle()`:
1.  It calls `activeSubexpires()`, which iterates over the `db->subexpires` global store [src/expire.c:148-170]().
2.  For each hash identified as having expired fields, `activeSubexpiresCb()` is triggered [src/expire.c:170-185]().
3.  The callback deletes expired fields (via `onFieldExpire`) and updates the next minimum expiration time for the hash in the global `subexpires` store [src/expire.c:170-175]().

Sources: [src/expire.c:148-185]()

### HFE Commands

Redis provides specific commands to manage hash field expiration:
*   `HEXPIRE <key> <field> <seconds>`: Sets a TTL for a hash field in seconds.
*   `HPEXPIRE <key> <field> <milliseconds>`: Sets a TTL for a hash field in milliseconds.
*   `HEXPIREAT <key> <field> <timestamp>`: Sets an absolute expiration timestamp for a hash field in seconds.
*   `HPEXPIREAT <key> <field> <milliseconds-timestamp>`: Sets an absolute expiration timestamp for a hash field in milliseconds.
*   `HTTL <key> <field>`: Returns the remaining TTL of a hash field in seconds [src/commands/httl.json:1-87]().
*   `HPTTL <key> <field>`: Returns the remaining TTL of a hash field in milliseconds [src/commands/hpttl.json:1-87]().
*   `HEXPIRETIME <key> <field>`: Returns the absolute expiration timestamp of a hash field in seconds [src/commands/hexpiretime.json:1-84]().
*   `HPEXPIRETIME <key> <field>`: Returns the absolute expiration timestamp of a hash field in milliseconds [src/commands/hpexpiretime.json:1-84]().
*   `HPERSIST <key> <field>`: Removes the expiration from a hash field.

Sources: [src/commands/httl.json:1-87](), [src/commands/hpttl.json:1-87](), [src/commands/hexpiretime.json:1-84](), [src/commands/hpexpiretime.json:1-84]()

---

## Data Flow: Eviction vs Expiration

**Diagram: Eviction and Expiration Data Flow**
```mermaid
graph TD
    subgraph "Redis_Server"
        A["Client Command"] --> B{"Key Access?"}
        B -- "Yes" --> C["lookupKey*()"]
        C --> D{"Key Expired?"}
        D -- "Yes" --> E["expireIfNeeded()"]
        E --> F["Delete Key"]
        D -- "No" --> G["Return Key Value"]

        H["serverCron()"] --> I["activeExpireCycle()"]
        I --> J{"Sample Keys"}
        J --> K["activeExpireCycleTryExpire()"]
        K --> F

        L["Memory Usage Exceeds maxmemory"] --> M["performEvictions()"]
        M --> N{"Sample Keys for Eviction"}
        N --> O["evictionPoolPopulate()"]
        O --> P{"Select Victim from EvictionPoolLRU"}
        P --> F

        I --> Q["activeSubexpires()"]
        Q --> R{"Iterate db->subexpires"}
        R --> S["activeSubexpiresCb()"]
        S --> T["Delete Expired Hash Fields"]
        S --> U["Update Hash Expiration in db->subexpires"]
    end

    subgraph "Key_Deletion"
        F --> V["Propagate DEL (AOF/Replicas)"]
        F --> W["Free Memory"]
    end

    subgraph "Data_Structures"
        db_dict["db->dict (kvstore)"]
        db_expires["db->expires (kvstore)"]
        db_subexpires["db->subexpires"]
        eviction_pool["EvictionPoolLRU"]

        C --> db_dict
        E --> db_expires
        K --> db_expires
        N --> db_dict
        O --> db_dict
        P --> db_dict
        Q --> db_subexpires
        R --> db_subexpires
        S --> db_dict
        S --> db_subexpires
    end
```

| Feature | Code File | Primary Structure | Key Function |
| :--- | :--- | :--- | :--- |
| **Active Expire** | `src/expire.c` | `db->expires` | `activeExpireCycle()` |
| **Passive Expire** | `src/db.c` | `db->expires` | `expireIfNeeded()` |
| **Eviction** | `src/evict.c` | `EvictionPoolLRU` | `performEvictions()` |
| **Hash Field Expire**| `src/expire.c` | `db->subexpires` | `activeSubexpires()` |

Sources: [src/expire.c:1-100](), [src/evict.c:1-124](), [src/expire.c:148-170]()

---

# Page: Memory Allocators and Defragmentation

# Memory Allocators and Defragmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/jemalloc/include/jemalloc/internal/jemalloc_internal_externs.h](deps/jemalloc/include/jemalloc/internal/jemalloc_internal_externs.h)
- [deps/jemalloc/include/jemalloc/internal/jemalloc_internal_inlines_c.h](deps/jemalloc/include/jemalloc/internal/jemalloc_internal_inlines_c.h)
- [deps/jemalloc/include/jemalloc/jemalloc_macros.h.in](deps/jemalloc/include/jemalloc/jemalloc_macros.h.in)
- [deps/jemalloc/src/jemalloc.c](deps/jemalloc/src/jemalloc.c)
- [deps/jemalloc/src/jemalloc_cpp.cpp](deps/jemalloc/src/jemalloc_cpp.cpp)
- [src/bitops.c](src/bitops.c)
- [src/commands/pfmerge.json](src/commands/pfmerge.json)
- [src/config.h](src/config.h)
- [src/defrag.c](src/defrag.c)
- [src/dict.c](src/dict.c)
- [src/dict.h](src/dict.h)
- [src/hyperloglog.c](src/hyperloglog.c)
- [src/kvstore.c](src/kvstore.c)
- [src/kvstore.h](src/kvstore.h)
- [src/lazyfree.c](src/lazyfree.c)
- [src/zmalloc.c](src/zmalloc.c)
- [src/zmalloc.h](src/zmalloc.h)
- [tests/unit/bitfield.tcl](tests/unit/bitfield.tcl)
- [tests/unit/bitops.tcl](tests/unit/bitops.tcl)
- [tests/unit/client-eviction.tcl](tests/unit/client-eviction.tcl)
- [tests/unit/hyperloglog.tcl](tests/unit/hyperloglog.tcl)
- [tests/unit/lazyfree.tcl](tests/unit/lazyfree.tcl)
- [tests/unit/maxmemory.tcl](tests/unit/maxmemory.tcl)
- [tests/unit/memefficiency.tcl](tests/unit/memefficiency.tcl)
- [tests/unit/replybufsize.tcl](tests/unit/replybufsize.tcl)

</details>



This page covers the `zmalloc` allocator abstraction layer (`[src/zmalloc.h]()`), per-thread memory usage tracking (`[src/zmalloc.c]()`), active (online) defragmentation (`[src/defrag.c]()`), lazy freeing of large objects via background threads (`[src/lazyfree.c]()`), and dictionary pointer tagging optimizations (`[src/dict.h]()`). For eviction policies, see **Eviction and Expiration Policies (4.1)**. For SDS strings, see **SDS String Library (4.3)**.

Sources: `[src/zmalloc.h:1-175]`, `[src/zmalloc.c:1-1309]`, `[src/defrag.c:1-2358]`, `[src/lazyfree.c:1-404]`, `[src/dict.h:1-329]`

---

## The zmalloc Layer

All Redis heap allocations go through a thin wrapper defined in `[src/zmalloc.h:14-171]()` and implemented in `[src/zmalloc.c:1-556]()`. The wrapper selects the underlying allocator at compile time, tracks allocated bytes in per-thread counters for lockless accuracy, and exposes a uniform API.

### Allocator Backends

The backend is chosen via preprocessor macros, typically during the build process `[src/zmalloc.c:59-93]()`:

| Preprocessor Symbol | Allocator Backend | Default Platform |
|:---|:---|:---|
| `USE_JEMALLOC` | jemalloc (bundled) | Linux `[src/zmalloc.h:31-39]()` |
| `USE_TCMALLOC` | tcmalloc | — `[src/zmalloc.h:21-29]()` |
| *(none)* | standard libc malloc | macOS, BSD `[src/zmalloc.h:55-77]()` |

Defragmentation capability (`HAVE_DEFRAG`) is enabled only when the jemalloc build exposes the `JEMALLOC_FRAG_HINT` symbol `[src/zmalloc.h:79-84]()`. Redis includes compile-time jemalloc tuning to raise `tcache` limits for small bins to reduce arena spill-over (e.g., `lg_tcache_nslots_mul:3`) `[src/zmalloc.c:84-92]()`.

`HAVE_ALLOC_WITH_USIZE` is defined when jemalloc exposes `JEMALLOC_ALLOC_WITH_USIZE`, enabling zero-overhead usable-size reporting at allocation time `[src/zmalloc.h:89-91]()`.

Sources: `[src/zmalloc.h:21-93]`, `[src/zmalloc.c:59-93]`

### Core API

| Function | Behaviour on failure |
|:---|:---|
| `zmalloc(size)` | Calls OOM handler (abort by default) `[src/zmalloc.c:152-157]()` |
| `ztrymalloc(size)` | Returns `NULL` `[src/zmalloc.c:170-192]()` |
| `zcalloc(size)` | Panics; zero-initialises `[src/zmalloc.c:204-223]()` |
| `zrealloc(ptr, size)` | Panics `[src/zmalloc.c:236-267]()` |
| `ztryrealloc(ptr, size)` | Returns `NULL` `[src/zmalloc.c:236-267]()` |
| `zfree(ptr)` | Standard free `[src/zmalloc.c:270-281]()` |
| `zmalloc_usable(size, *usable)` | Panics; sets `*usable` to actual block size `[src/zmalloc.c:194-202]()` |
| `zmalloc_no_tcache(size)` | Panics; bypasses jemalloc thread cache `[src/zmalloc.c:283-290]()` |
| `zfree_no_tcache(ptr)` | Bypasses jemalloc thread cache `[src/zmalloc.c:292-297]()` |

`zmalloc_no_tcache` and `zfree_no_tcache` use jemalloc's `MALLOCX_TCACHE_NONE` flag (via `mallocx()` and `dallocx()`) and are only available when `USE_JEMALLOC` and `HAVE_DEFRAG` are both defined `[src/zmalloc.h:141-144]()`. These are used by the defragmenter so that freed memory returns to the arena bins rather than the thread-local cache, ensuring fragmented regions are truly released `[src/zmalloc.c:283-297]()`.

Sources: `[src/zmalloc.h:98-148]`, `[src/zmalloc.c:170-297]`

### Per-Thread Memory Statistics

To avoid contention on a single global counter, `zmalloc` maintains an array of `used_memory_entry` structs `[src/zmalloc.c:106-112]()`. The first `DEDICATED_ENTRIES` (8) threads (main and IO threads) each get a private slot and can use cheap single-writer atomic operations (plain load+store) `[src/zmalloc.c:97-100]()`. 

IO threads and other reserved threads must call `zmalloc_register_reserved_slot()` at startup to claim a dedicated slot `[src/zmalloc.c:151-166]()`. Threads beyond the dedicated limit share a pool and use atomic RMW operations `[src/zmalloc.c:125-127]()`.

Diagram: zmalloc thread-local accounting
```mermaid
graph TD
    subgraph "Thread_Context"
        T1["Main Thread Slot 0"]
        T2["IO Thread Slot 1 to 7"]
        TN["Overflow Thread Shared Pool"]
    end

    subgraph "zmalloc_accounting"
        U1["used_memory[0] Dedicated"]
        U2["used_memory[1..7] Dedicated"]
        UN["used_memory[8..15] Atomic RMW"]
    end

    T1 -- "atomicIncrGetSingleWriter" --> U1
    T2 -- "atomicIncrGetSingleWriter" --> U2
    TN -- "atomicIncrGet" --> UN

    U1 & U2 & UN -- "zmalloc_used_memory()" --> SUM["Global Sum Atomic"]
    SUM -- "CAS Loop" --> PEAK["zmalloc_peak"]
```
Sources: `[src/zmalloc.c:97-180]`, `[src/zmalloc.c:106-112]`, `[src/zmalloc.c:151-166]`

---

## Active Defragmentation

External memory fragmentation occurs when the allocator holds many small free regions that are not contiguous enough to satisfy large requests. Active defragmentation moves live allocations to compact the heap without stopping the server.

### Pointer Evacuation Logic

`je_get_defrag_hint(ptr)` asks jemalloc whether the memory region containing `ptr` would benefit from evacuation `[src/defrag.c:144]()`. If yes, the memory is copied to a new allocation obtained via `zmalloc_no_tcache()` `[src/defrag.c:161-166]()`.

```c
void* activeDefragAllocWithoutFree(void *ptr) {
    if(!je_get_defrag_hint(ptr)) {
        server.stat_active_defrag_misses++;
        return NULL;
    }
    size = zmalloc_usable_size(ptr);
    newptr = zmalloc_no_tcache(size);
    memcpy(newptr, ptr, size);
    server.stat_active_defrag_hits++;
    return newptr;
}
```
Sources: `[src/defrag.c:144]`, `[src/defrag.c:151-166]`

### Stage-Based Execution

Defragmentation is split into stages bounded to `DEFRAG_CYCLE_US` (500 µs) to ensure low latency `[src/defrag.c:27-48]()`. The `DefragContext` tracks the lifecycle across `serverCron` cycles `[src/defrag.c:60-74]()`. Large items found during key scanning are queued in `defrag_later` to prevent blocking the event loop `[src/defrag.c:110-118]()`.

Diagram: Defrag Stage Data Flow
```mermaid
flowchart LR
    subgraph "Defrag_Context_Entity"
        DC["struct DefragContext"]
        RS["remaining_stages list"]
    end

    subgraph "Stage_Execution"
        SD["StageDescriptor"]
        SF["stage_fn defragStageFn"]
        CTX["ctx void pointer"]
    end

    RS --> SD
    SD --> SF
    SF -- "DEFRAG_NOT_DONE" --> SF
    SF -- "DEFRAG_DONE" --> NEXT["Next Stage"]
    
    SF -- "kvstore iteration" --> KV["kvstoreIterState"]
    KV -- "defrag_later" --> LATER["Large Item Queue"]
```
Sources: `[src/defrag.c:27-74]`, `[src/defrag.c:85-118]`

### Key Defragmentation Helpers

| Function | Scope | Logic |
|:---|:---|:---|
| `activeDefragSds` | Strings | Moves SDS header and buffer `[src/defrag.c:231-240]()` |
| `activeDefragStringOb` | robj | Defragments `robj` and its internal `ptr` `[src/defrag.c:334-336]()` |
| `dictDefragTables` | dict.c | Moves the hash table bucket arrays (`ht_table`) `[src/defrag.c:365-383]()` |
| `activeDefragQuickListNodes` | Lists | Iterates and moves quicklist nodes and their listpacks `[src/defrag.c:542-548]()` |
| `activeDefragZsetNode` | Sorted Sets | Moves skiplist nodes and updates all level pointers `[src/defrag.c:402-436]()` |

Sources: `[src/defrag.c:231-240]`, `[src/defrag.c:334-336]`, `[src/defrag.c:365-383]`, `[src/defrag.c:542-548]`, `[src/defrag.c:402-436]`

---

## Lazy Freeing

Freeing large objects (e.g., a Set with millions of members) is an $O(N)$ operation that can block the event loop. Redis offloads these to background BIO threads.

### Threshold and Effort

The "effort" required to free an object is calculated in `lazyfreeGetFreeEffort()` `[src/lazyfree.c:171-220]()`. If the effort exceeds `LAZYFREE_THRESHOLD` (64), the object is queued for background deletion `[src/lazyfree.c:227-238]`.

| Object Type | Effort Calculation |
|:---|:---|
| `OBJ_LIST` | Number of quicklist nodes `[src/lazyfree.c:172-174]()` |
| `OBJ_SET/HASH` | Number of dictionary entries `[src/lazyfree.c:175-177]`, `[src/lazyfree.c:181-183]()` |
| `OBJ_ZSET` | Number of skiplist nodes `[src/lazyfree.c:178-180]()` |
| `OBJ_STREAM` | RAX nodes + consumer groups + PEL entries `[src/lazyfree.c:187-205]()` |

Sources: `[src/lazyfree.c:171-220]`, `[src/lazyfree.c:227-238]`

### BIO Background Jobs

The main thread calls `bioCreateLazyFreeJob()` which offloads the task to a background thread `[src/lazyfree.c:238]()`. Background threads can also handle database-level releases via `lazyfreeFreeKvs` `[src/lazyfree.c:24-53]()`.

Diagram: Lazy Free System Interaction
```mermaid
sequenceDiagram
    participant MT as "Main Thread"
    participant LF as "lazyfree.c"
    participant BIO as "BIO Thread BIO_LAZY_FREE"
    participant JE as "jemalloc"

    MT->>LF: "freeObjAsync(key, obj, dbid)"
    LF->>LF: "lazyfreeGetFreeEffort(obj)"
    Note over LF: If effort > 64
    LF->>BIO: "bioCreateLazyFreeJob(lazyfreeFreeObject, obj)"
    BIO->>LF: "lazyfreeFreeObject(args)"
    LF->>MT: "decrRefCount(o) Atomic"
    BIO->>JE: "je_mallctl(thread.tcache.flush)"
    BIO->>JE: "jemalloc_purge()"
```
Sources: `[src/lazyfree.c:14-53]`, `[src/lazyfree.c:131-238]`

---

## Dictionary Memory Optimizations

The `dict.c` implementation uses pointer tagging to save memory, particularly when a dictionary is used as a Set (`no_value=1`) `[src/dict.h:15-39]()`.

### Pointer Tagging Scheme

Since `zmalloc` guarantees 8-byte alignment, the 3 least significant bits of a `dictEntry` pointer are used as metadata `[src/dict.c:126-134]()`:

*   `ENTRY_PTR_NORMAL (000)`: Pointer to a full `dictEntry` struct `[src/dict.c:130]()`.
*   `ENTRY_PTR_IS_ODD_KEY (XX1)`: Direct pointer to an odd-address key (e.g., SDS) `[src/dict.c:131]()`.
*   `ENTRY_PTR_IS_EVEN_KEY (010)`: Direct pointer to an even-address key (tagged to distinguish from struct) `[src/dict.c:132]()`.

This allows storing a key directly in the hash table bucket without allocating a `dictEntry` wrapper if it is the only element in that bucket `[src/dict.h:116-120]()`.

Sources: `[src/dict.c:126-175]`, `[src/dict.h:15-39]`

---

## Memory Tracking and Stats

Redis enhances memory tracking via per-thread counters and allocator-specific diagnostics.

### Key Statistics Functions

| Function | Description |
|:---|:---|
| `zmalloc_used_memory()` | Returns global atomic sum of thread-local counters `[src/zmalloc.c:421-432]()` |
| `zmalloc_get_rss()` | Reads Resident Set Size from `/proc/self/stat` or OS-specific APIs `[src/zmalloc.c:451-508]()` |
| `zmalloc_get_allocator_info()` | Fetches detailed stats (active, resident, fragmentation) from jemalloc `[src/zmalloc.c:343-398]()` |
| `lazyfreeGetPendingObjectsCount()` | Returns the count of objects currently queued for background deletion `[src/lazyfree.c:109-120]()` |

Diagram: Memory Entity Space Mapping
```mermaid
graph LR
    subgraph "Logic_Layer"
        MEM["Memory Usage Stats"]
        HT_SIZE["Hashtable Overhead"]
        FRAG["Fragmentation Tracking"]
    end

    subgraph "Code_Entity_Space"
        ZUM["zmalloc_used_memory()"]
        KVS["struct _kvstore"]
        D_HT["dictEntry"]
        JE_HINT["je_get_defrag_hint"]
    end

    MEM --- ZUM
    HT_SIZE --- D_HT
    FRAG --- JE_HINT
    FRAG --- KVS
```
Sources: `[src/zmalloc.c:343-508]`, `[src/lazyfree.c:109-120]`, `[src/dict.h:68-89]`, `[src/defrag.c:144]`

---

# Page: SDS String Library

# SDS String Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/hiredis/sds.c](deps/hiredis/sds.c)
- [deps/hiredis/sds.h](deps/hiredis/sds.h)
- [deps/hiredis/sdsalloc.h](deps/hiredis/sdsalloc.h)
- [deps/hiredis/sdscompat.h](deps/hiredis/sdscompat.h)
- [src/sds.c](src/sds.c)
- [src/sds.h](src/sds.h)
- [src/sdsalloc.h](src/sdsalloc.h)

</details>



## Purpose and Scope

This document describes the SDS (Simple Dynamic Strings) library, Redis's foundational string abstraction that replaces standard C strings throughout the codebase. SDS provides binary-safe, length-prefixed strings with efficient memory management and $O(1)$ length queries.

For information about how strings are stored as Redis data types and their encoding strategies, see [Core Data Types Implementation](#3.1). For memory allocation patterns, see [Memory Allocators and Defragmentation](#4.2).

Sources: [src/sds.c:1-25](), [src/sds.h:1-25]()

---

## Overview and Design Rationale

SDS is a custom string library that addresses fundamental limitations of C strings:

- **Length Queries**: C strings require an $O(N)$ scan for a null terminator. SDS stores length in the header for $O(1)$ access [src/sds.h:98-111]().
- **Binary Safety**: C strings stop at the first null byte. SDS strings are binary-safe because length is tracked explicitly rather than inferred from a null terminator [src/sds.c:90-97]().
- **Buffer Safety**: C strings are prone to buffer overflows. SDS tracks both used length (`len`) and allocated capacity (`alloc`) [src/sds.h:32-55]().
- **Memory Optimization**: Multiple header sizes are optimized for different string lengths [src/sds.c:33-43]().
- **Pre-allocation**: Efficient space management relies on pre-allocation strategies to minimize reallocation overhead [src/sds.h:17]().

Sources: [src/sds.c:1-97](), [src/sds.h:1-111]()

---

## Memory Layout and String Types

SDS strings consist of a compact header immediately followed by the string data and an implicit null terminator.

### SDS Type System

The library defines five header types (`SDS_TYPE_5` through `SDS_TYPE_64`) to minimize memory overhead based on string length [src/sds.h:57-61]().

| Type | Max Length | Header Structure | Fields |
| :--- | :--- | :--- | :--- |
| `SDS_TYPE_5` | 31 bytes | `struct sdshdr5` | `flags` (3 bits type, 5 bits len) [src/sds.h:28-31]() |
| `SDS_TYPE_8` | 255 bytes | `struct sdshdr8` | `len`, `alloc`, `flags` (all 8-bit) [src/sds.h:32-37]() |
| `SDS_TYPE_16` | 64 KB | `struct sdshdr16` | `len`, `alloc` (16-bit), `flags` (8-bit) [src/sds.h:38-43]() |
| `SDS_TYPE_32` | 4 GB | `struct sdshdr32` | `len`, `alloc` (32-bit), `flags` (8-bit) [src/sds.h:44-49]() |
| `SDS_TYPE_64` | $2^{64}$ bytes | `struct sdshdr64` | `len`, `alloc` (64-bit), `flags` (8-bit) [src/sds.h:50-55]() |

**Header Fields and Layout:**
- `len`: Current string length, excluding header and null terminator [src/sds.h:33]().
- `alloc`: Total allocated buffer capacity, excluding header and null terminator [src/sds.h:34]().
- `flags`: Least significant 3 bits indicate the SDS type [src/sds.h:62](). For types 8 and above, the upper 5 bits store auxiliary user data bits via `sdsSetAuxBit` and `sdsGetAuxBit` [src/sds.h:75-96]().
- `buf`: Contiguous buffer holding string data, terminated by `\0` [src/sds.h:36]().

The function `sdsReqType` determines the smallest type accommodating a given string size [src/sds.c:33-43](). `adjustTypeIfNeeded` handles cases where allocators like jemalloc return a buffer larger than requested, upgrading the SDS type if the usable space permits [src/sds.c:75-83]().

Sources: [src/sds.h:28-96](), [src/sds.c:33-83]()

---

## Core API and Operations

### Creation and Initialization

Creation entails calculating the required header size, allocating memory via `zmalloc` wrappers, and initializing header fields.

Title: SDS Creation and Initialization Flow
```mermaid
graph LR
    subgraph API_Entry_Points
        sdsnew["sdsnew"]
        sdsnewlen["sdsnewlen"]
        sdsempty["sdsempty"]
        sdstrynewlen["sdstrynewlen"]
    end

    subgraph Internal_Logic
        _sdsnewlen["_sdsnewlen"]
        sdsReqType["sdsReqType"]
        sdsHdrSize["sdsHdrSize"]
        s_malloc_usable["s_malloc_usable"]
        s_trymalloc_usable["s_trymalloc_usable"]
        adjustTypeIfNeeded["adjustTypeIfNeeded"]
        sdsnewplacement["sdsnewplacement"]
    end

    sdsnew --> sdsnewlen
    sdsempty --> sdsnewlen
    sdsnewlen --> _sdsnewlen
    sdstrynewlen --> _sdsnewlen
    
    _sdsnewlen --> sdsReqType
    _sdsnewlen --> sdsHdrSize
    _sdsnewlen --> s_malloc_usable
    _sdsnewlen --> s_trymalloc_usable
    _sdsnewlen --> adjustTypeIfNeeded
    _sdsnewlen --> sdsnewplacement
```
Sources: [src/sds.c:98-123](), [src/sds.c:139-193]()

**Key Creation Functions:**

| Function | Description | Source |
| :--- | :--- | :--- |
| `_sdsnewlen` | Internal constructor handling allocation, sizing, and type adjustment. | [src/sds.c:98-123]() |
| `sdsnewplacement` | Initializes an SDS within a pre-allocated buffer (placement-new pattern). | [src/sds.c:139-193]() |
| `sdsnewlen` | Creates an SDS from a buffer pointer and length. | [src/sds.c:194-197]() |
| `sdstrynewlen` | Creates an SDS with `trymalloc`, returning `NULL` on allocation failure. | [src/sds.c:199-202]() |
| `sdsnew` | Creates an SDS from a null-terminated C string. | [src/sds.c:210-213]() |
| `sdsempty` | Creates a zero-length SDS string. | [src/sds.c:205-207]() |

Sources: [src/sds.c:98-213]()

---

### Modification and Growth

SDS handles buffer enlargement automatically during concatenation and growth operations.

Title: SDS Growth and Reallocation Logic
```mermaid
graph TD
    subgraph Modification_Callers
        sdscatlen["sdscatlen"]
        sdscatsds["sdscatsds"]
        sdsgrowzero["sdsgrowzero"]
        sdsMakeRoomFor["sdsMakeRoomFor"]
    end

    subgraph Capacity_Management
        sdsavail["sdsavail"]
        sdsalloc["sdsalloc"]
        s_realloc_usable["s_realloc_usable"]
        s_tryrealloc_usable["s_tryrealloc_usable"]
        sdsReqType["sdsReqType"]
        sdsHdrSize["sdsHdrSize"]
        adjustTypeIfNeeded["adjustTypeIfNeeded"]
    end

    sdscatlen --> sdsMakeRoomFor
    sdscatsds --> sdsMakeRoomFor
    sdsgrowzero --> sdsMakeRoomFor
    
    sdsMakeRoomFor --> sdsavail
    sdsMakeRoomFor --> sdsalloc
    sdsMakeRoomFor --> s_realloc_usable
    sdsMakeRoomFor --> s_tryrealloc_usable
    sdsMakeRoomFor --> sdsReqType
    sdsMakeRoomFor --> sdsHdrSize
    sdsMakeRoomFor --> adjustTypeIfNeeded
```
Sources: [src/sds.h:113-136](), [src/sds.h:209-223]()

**Pre-allocation Policy:**
To minimize reallocation frequency, `sdsMakeRoomFor` applies the following growth strategy:
1. If the new length is below `SDS_MAX_PREALLOC` (1MB), the buffer capacity is doubled [src/sds.h:17]().
2. If the new length reaches or exceeds 1MB, capacity is increased by 1MB increments.

Allocations are routed through `sdsalloc.h` to Redis's `zmalloc` wrapper functions [src/sdsalloc.h:24-35]().

Sources: [src/sds.h:17](), [src/sds.h:113-136](), [src/sdsalloc.h:21-37]()

---

### Utility and Inspection

Inline inspection helpers access metadata directly preceding the string pointer:

| Function | Description | Source |
| :--- | :--- | :--- |
| `sdslen` | Returns current string length. | [src/sds.h:98-111]() |
| `sdsavail` | Returns available free space in buffer. | [src/sds.h:113-136]() |
| `sdsAllocSize` | Returns total memory consumed by header, data, and null terminator. | [src/sds.h:192-206]() |
| `sdsGetAuxBit` / `sdsSetAuxBit` | Inspects or modifies user bits stored in the flags byte. | [src/sds.h:75-96]() |
| `sdssetlen` / `sdsinclen` | Updates or increments string length metadata. | [src/sds.h:138-183]() |
| `sdsalloc` / `sdssetalloc` | Retrieves or sets allocated buffer capacity. | [src/sds.h:209-240]() |

Sources: [src/sds.h:68-240]()

---

## Usage Patterns in Redis

SDS is the foundational string primitive across Redis components:

1. **Client Command Arguments**: The `client` structure's `argv` array holds pointers to Redis objects whose underlying string storage is implemented as an SDS string [src/sds.h:24]().
2. **Global Key-Value Store**: Keys in `dict.c` hash tables are stored as SDS strings to maintain binary safety.
3. **Network Buffers**: Client connection input buffers (`querybuf`) utilize SDS strings that expand dynamically as raw socket data is received.
4. **Memory Accounting**: All SDS allocations integrate with `zmalloc` to track memory overhead globally [src/sdsalloc.h:24-35]().

Sources: [src/sds.h:1-25](), [src/sdsalloc.h:21-37]()

---

# Page: Scripting and Extensions

# Scripting and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aof.c](src/aof.c)
- [src/db.c](src/db.c)
- [src/debug.c](src/debug.c)
- [src/eval.c](src/eval.c)
- [src/function_lua.c](src/function_lua.c)
- [src/functions.c](src/functions.c)
- [src/functions.h](src/functions.h)
- [src/module.c](src/module.c)
- [src/networking.c](src/networking.c)
- [src/object.c](src/object.c)
- [src/rdb.c](src/rdb.c)
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/script.c](src/script.c)
- [src/script.h](src/script.h)
- [src/script_lua.c](src/script_lua.c)
- [src/script_lua.h](src/script_lua.h)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)
- [tests/unit/functions.tcl](tests/unit/functions.tcl)
- [tests/unit/scripting.tcl](tests/unit/scripting.tcl)

</details>



## Purpose and Scope

This document provides an overview of Redis's extensibility mechanisms, which allow custom logic execution within the server. Redis provides three primary extension systems:

1.  **Lua Scripting and Redis Functions** — High-level scripting using the Lua engine for atomic operations and persistent server-side logic. For details, see [Lua Scripting and Redis Functions](#5.1).
2.  **Redis Module API** — A low-level C API for extending Redis with new commands, data types, and core capabilities. For details, see [Redis Module API](#5.2).
3.  **Bundled Modules** — Standard extensions included with Redis 8.x for specialized workloads like search, JSON, and time-series. For details, see [Bundled Modules](#5.3).

For details on how these systems integrate with the general command flow, see [Command Processing Pipeline](#2.5).

---

## Architecture Overview

Redis's scripting and extension systems provide multiple entry points into the core execution engine. The following diagram bridges the "Natural Language Space" of client requests to the "Code Entity Space" of internal execution structures.

### Execution Engine Dispatch
```mermaid
graph TB
    subgraph "Client Request Space"
        CLIENT["Client Command"]
    end
    
    subgraph "Code Entity Space: Dispatch"
        LOOKUP["lookupCommand [src/server.c]"]
        CALL["call [src/server.c]"]
    end
    
    subgraph "Code Entity Space: Engines"
        EVAL["evalGenericCommand [src/eval.c]"]
        FCALL["fcallCommand [src/functions.c]"]
        MODULE_EXEC["RedisModuleCommandProc [src/module.c]"]
    end
    
    subgraph "Internal State Space"
        SCRIPT_CTX["scriptRunCtx [src/script.h]"]
        LUA_STATE["lua_State [src/script_lua.h]"]
        MOD_CTX["RedisModuleCtx [src/redismodule.h]"]
    end
    
    CLIENT --> LOOKUP
    LOOKUP --> CALL
    
    CALL -->|EVAL/EVALSHA| EVAL
    CALL -->|FCALL| FCALL
    CALL -->|Custom Module Command| MODULE_EXEC
    
    EVAL --> SCRIPT_CTX
    FCALL --> SCRIPT_CTX
    SCRIPT_CTX --> LUA_STATE
    
    MODULE_EXEC --> MOD_CTX
```
Sources: [src/script.h:32-32](), [src/script_lua.h:15-15](), [src/redismodule.h:1952]()

---

## Lua Scripting and Redis Functions

Redis supports Lua 5.1 scripting to provide atomicity and performance by running logic close to the data. This is implemented via two primary interfaces:

*   **EVAL/EVALSHA**: Used for ephemeral scripts. Scripts are typically cached by their SHA1 hash to avoid re-parsing overhead [src/eval.c:47-56]().
*   **Redis Functions (Functions API)**: Provides a managed approach to scripting where functions are grouped into libraries. These are persistent, surviving server restarts and replication [src/functions.c:37-41]().

### Scripting Engine Architecture
The scripting engine uses a "fake client" to execute Redis commands from within Lua, bypassing networking overhead while maintaining ACL and command consistency [src/eval.c:60-65]().

| Component | Entity Name | Description |
|:---|:---|:---|
| **Interpreter** | `lua_State` | The global Lua VM instance [src/eval.c:60-60](). |
| **Execution Context** | `scriptRunCtx` | Tracks timeout, flags, and the calling client [src/script.h:32-32](). |
| **Internal Client** | `lctx.lua_client` | The "fake client" used by Lua scripts to call Redis commands [src/eval.c:61-61](). |

For details on EVAL, script caching, and the Function API, see [Lua Scripting and Redis Functions](#5.1).

Sources: [src/eval.c:47-56](), [src/eval.c:60-65](), [src/functions.c:37-41](), [src/script.h:32-32]()

---

## Redis Module API

The Redis Module system allows developers to extend Redis using C or other low-level languages. Modules are loaded as shared libraries (`.so` files) via the `loadmodule` directive in `redis.conf` [src/redismodule.h:1-1]().

### Module System Integration
```mermaid
graph TB
    subgraph "Module Lifecycle Space"
        LOAD["MODULE LOAD"]
        INIT["RedisModule_OnLoad"]
    end
    
    subgraph "Code Entity Space: API"
        RM_INIT["RedisModule_Init [src/redismodule.h]"]
        RM_CREATE_CMD["RedisModule_CreateCommand [src/redismodule.h]"]
        RM_OPEN_KEY["RedisModule_OpenKey [src/redismodule.h]"]
    end
    
    subgraph "Code Entity Space: Types"
        MOD_STR["RedisModuleString [src/redismodule.h]"]
        MOD_KEY["RedisModuleKey [src/redismodule.h]"]
        MOD_ID["RedisModuleStreamID [src/redismodule.h]"]
    end
    
    LOAD --> INIT
    INIT --> RM_INIT
    INIT --> RM_CREATE_CMD
    RM_OPEN_KEY --> MOD_KEY
    RM_CREATE_CMD --> MOD_STR
```
Sources: [src/redismodule.h:1-1](), [src/redismodule.h:12-12]()

Modules can register:
*   **Custom Commands**: Native C functions that appear as standard Redis commands [src/redismodule.h:1952]().
*   **Custom Data Types**: New structures with specialized RDB/AOF serialization logic [src/redismodule.h:84-92]().
*   **Key Metadata**: Modules can associate metadata with keys [src/redismodule.h:12-12]().
*   **Module Configurations**: Modules can register their own configuration parameters [src/redismodule.h:135-145]().
*   **ACL Categories**: Modules can add new ACL categories [src/acl.c:96-102]().

For details on the Module API and custom data types, see [Redis Module API](#5.2).

Sources: [src/redismodule.h:12-12](), [src/redismodule.h:84-92](), [src/redismodule.h:135-145](), [src/redismodule.h:1952](), [src/acl.c:96-102]()

---

## Bundled Modules

Redis 8.x includes a set of high-performance modules bundled with the source code for specialized data models.

### Bundled Extensions Overview

| Module | Purpose |
|:---|:---|
| **RediSearch** | Full-text search, secondary indexing, and vector similarity search. |
| **RedisJSON** | Native JSON data type support with JSONPath. |
| **RedisTimeSeries** | High-volume time-series data management. |
| **RedisBloom** | Probabilistic structures (Bloom, Cuckoo, Count-Min Sketch, Top-K). |

The build system for these modules is managed via a dedicated `tests/modules/Makefile` and a `modules.yaml` manifest. The workflow includes `make modules-update` and `make modules-build` to handle external dependencies and compilation.

For details on bundled modules and the build system, see [Bundled Modules](#5.3).

Sources: [tests/modules/Makefile:44-92]()

---

## Shared Infrastructure

Both Scripting and Modules rely on a shared set of internal utilities to ensure safety and performance:

*   **Access Control**: Both Lua scripts and Module commands are subject to the Redis ACL system [src/acl.c:1-1]().
*   **Shared Objects**: Both systems utilize the `shared` object structure for common replies (like `shared.ok`, `shared.err`).
*   **Persistence Integration**: Extensions integrate with RDB and AOF persistence. For instance, modules define callbacks for RDB saving [src/redismodule.h:1952](), and AOF loading uses a specific context.
*   **Client Abstraction**: Scripts and modules often use a `client` structure to interact with the core, allowing them to reuse the standard command processing pipeline [src/script.c:128-131]().

Sources: [src/acl.c:1-1](), [src/redismodule.h:1952](), [src/script.c:128-131]()

---

# Page: Lua Scripting and Redis Functions

# Lua Scripting and Redis Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps/lua/src/Makefile](deps/lua/src/Makefile)
- [deps/lua/src/fpconv.c](deps/lua/src/fpconv.c)
- [deps/lua/src/fpconv.h](deps/lua/src/fpconv.h)
- [deps/lua/src/lua_bit.c](deps/lua/src/lua_bit.c)
- [deps/lua/src/lua_cjson.c](deps/lua/src/lua_cjson.c)
- [deps/lua/src/lua_cmsgpack.c](deps/lua/src/lua_cmsgpack.c)
- [deps/lua/src/lua_struct.c](deps/lua/src/lua_struct.c)
- [deps/lua/src/strbuf.c](deps/lua/src/strbuf.c)
- [deps/lua/src/strbuf.h](deps/lua/src/strbuf.h)
- [src/commands/eval.json](src/commands/eval.json)
- [src/commands/eval_ro.json](src/commands/eval_ro.json)
- [src/commands/evalsha.json](src/commands/evalsha.json)
- [src/commands/evalsha_ro.json](src/commands/evalsha_ro.json)
- [src/commands/fcall.json](src/commands/fcall.json)
- [src/commands/fcall_ro.json](src/commands/fcall_ro.json)
- [src/commands/script-load.json](src/commands/script-load.json)
- [src/eval.c](src/eval.c)
- [src/function_lua.c](src/function_lua.c)
- [src/functions.c](src/functions.c)
- [src/functions.h](src/functions.h)
- [src/script.c](src/script.c)
- [src/script.h](src/script.h)
- [src/script_lua.c](src/script_lua.c)
- [src/script_lua.h](src/script_lua.h)
- [tests/unit/functions.tcl](tests/unit/functions.tcl)
- [tests/unit/scripting.tcl](tests/unit/scripting.tcl)

</details>



This page documents Redis's Lua scripting and function execution architecture. Redis supports two primary mechanisms for running user-defined server-side code: the legacy **EVAL/EVALSHA** command infrastructure and the modern **FUNCTION** API. Both paradigms share a common underlying execution engine, memory allocator integration, sandboxing layer, and Redis API bridge.

---

## 1. Overview and Dual Architecture

Redis provides two complementary scripting APIs:

1. **EVAL/EVALSHA** (Legacy): Scripts are submitted inline by clients on each invocation (or cached by SHA1 via `EVALSHA`). The server maintains an in-memory script cache (`lua_scripts`) within `struct luaCtx` [src/eval.c:59-65]().
2. **FUNCTION** API (Modern): Introduced to provide a first-class programmatic model where functions are organized into named libraries (`struct functionsLibInfo`), support explicit declarative flags (such as `no-writes`), and are persisted directly into RDB and AOF files [src/functions.c:36-41]().

Both mechanisms execute code inside a shared or isolated Lua interpreter instance (`lua_State`), relying on unified execution wrappers defined in `src/script.c` [src/script.c:1-15]() and `src/script_lua.c` [src/script_lua.c:1-30]().

### Dual Scripting Architecture and Code Entities
The following diagram maps high-level user entry points to concrete source files, structs, and functions in the codebase.

```mermaid
graph TB
    subgraph "Client_Command_Layer"
        EVAL_CMD["EVAL / EVALSHA<br/>src/eval.c"]
        FCALL_CMD["FCALL / FCALL_RO<br/>src/functions.c"]
    end
    
    subgraph "Registry_And_Cache_Structures"
        LCTX["struct luaCtx<br/>lua_scripts (dict)<br/>src/eval.c:59"]
        LIBCTX["struct functionsLibCtx<br/>libraries (dict)<br/>src/functions.c:36"]
    end
    
    subgraph "Unified_Execution_Context"
        RUNCTX["struct scriptRunCtx<br/>src/script.h:50"]
        PREPARE["scriptPrepareForRun()<br/>src/script.c"]
        INTERRUPT["scriptInterrupt()<br/>src/script.c:141"]
    end
    
    subgraph "Lua_Engine_Bridge"
        FUNCLUA["function_lua.c<br/>luaEngineCreate / luaEngineCall"]
        SCRIPTLUA["script_lua.c<br/>luaCallFunction()"]
        LUASTATE["lua_State<br/>deps/lua"]
    end
    
    EVAL_CMD --> LCTX
    FCALL_CMD --> LIBCTX
    
    LCTX --> PREPARE
    LIBCTX --> FUNCLUA
    FUNCLUA --> PREPARE
    
    PREPARE --> RUNCTX
    RUNCTX --> SCRIPTLUA
    SCRIPTLUA --> LUASTATE
    LUASTATE --> INTERRUPT
```
Sources: [src/eval.c:59-65](), [src/functions.c:36-41](), [src/script.h:50-59](), [src/script.c:141-170](), [src/function_lua.c:147-170]()

---

## 2. Core Execution Infrastructure (`scriptRunCtx`)

All script and function executions are managed through `scriptRunCtx`, defined in `src/script.h` [src/script.h:50-59](). This structure holds the runtime state for a single execution thread, including fake client proxies and timeouts.

### Structure Fields

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `funcname` | `const char*` | Identifier of the running script or function [src/script.h:51]() |
| `c` | `client*` | Fake client instance used to issue `redis.call()` commands [src/script.h:52]() |
| `original_client` | `client*` | The actual client connection that invoked the script [src/script.h:53]() |
| `flags` | `int` | Bitmask tracking execution flags (`SCRIPT_TIMEDOUT`, `SCRIPT_WRITE_DIRTY`, etc.) [src/script.h:54]() |
| `start_time` | `monotime` | Monotonic timestamp recording when execution started [src/script.h:56]() |

Sources: [src/script.h:50-59](), [src/script.c:128-136]()

### Execution Flow and Command Processing
When a script executes Redis commands via `redis.call()`, the commands are processed through the fake client without network I/O overhead.

```mermaid
sequenceDiagram
    participant CLI as client
    participant EVAL as eval.c / functions.c
    participant SCRIPT as script.c / script_lua.c
    participant VM as lua_State (Lua VM)
    
    CLI->>EVAL: "EVAL" or "FCALL"
    EVAL->>SCRIPT: scriptPrepareForRun()
    SCRIPT->>VM: luaCallFunction()
    
    loop Lua Script Execution
        VM->>SCRIPT: redis.call() / redis.pcall()
        SCRIPT->>SCRIPT: processCommand() via Fake Client
        SCRIPT-->>VM: RESP Protocol Reply converted to Lua Type
    end
    
    VM-->>SCRIPT: Execution Complete / Return Value
    SCRIPT->>CLI: luaReplyToRedisReply()
    SCRIPT->>SCRIPT: scriptResetRun()
```
Sources: [src/script.c:192-212](), [src/script_lua.c:138-142](), [src/function_lua.c:147-170]()

---

## 3. EVAL and Script Caching System

The legacy scripting system revolves around `struct luaCtx` in `src/eval.c` [src/eval.c:59-65](). 

### Script Cache and LRU Eviction
- **Dictionary (`lua_scripts`)**: Maps 40-character SHA1 hex strings to `luaScript` structures containing the compiled Lua chunk and reference counts [src/eval.c:48-56]().
- **LRU List (`lua_scripts_lru_list`)**: Tracks script usage order to enforce memory limits and evict stale scripts when necessary [src/eval.c:63]().
- **SHA1 Computation**: `sha1hex()` computes digests using `SHA1_CTX` hashing routines [src/eval.c:99-114]().

Sources: [src/eval.c:34-66](), [src/eval.c:99-114]()

---

## 4. Redis Functions API and Library Management

The `FUNCTION` API (implemented in `src/functions.c` and `src/function_lua.c`) organizes code into named libraries.

### Key Data Structures
- `functionsLibCtx`: Container holding global library dictionaries, function indexes, and engine statistics [src/functions.c:36-41]().
- `functionLibInfo`: Represents a loaded library, holding its source code blob, metadata, and associated engine [src/functions.h:74-82]().
- `functionInfo`: Represents an individual callable function within a library, referencing its execution callback and flags [src/functions.h:61-72]().

### Compilation and Loading
When `FUNCTION LOAD` is executed:
1. `luaEngineCreate()` configures temporary library globals [src/function_lua.c:88-100]().
2. The Lua code blob is compiled using `luaL_loadbuffer()` [src/function_lua.c:102-106]().
3. A strict execution hook (`luaEngineLoadHook`) enforces a 500ms compilation timeout (`LOAD_TIMEOUT_MS`) [src/functions.c:16](), [src/function_lua.c:68-79]().
4. Registered functions are stored in the Lua registry (`lua_function_ref`) for subsequent `FCALL` dispatches [src/function_lua.c:45-50]().

Sources: [src/functions.c:36-41](), [src/function_lua.c:45-125]()

---

## 5. Shared Lua VM Infrastructure and Sandboxing

Both `EVAL` and `FUNCTION` share the Lua environment configuration located in `src/script_lua.c`.

### RESP to Lua Type Conversions
Redis responses generated by fake client command execution are automatically converted into native Lua types:
- **Integers & Doubles** -> Lua Numbers (`redisProtocolToLuaType_Int`, `redisProtocolToLuaType_Double`) [src/script_lua.c:123](), [src/script_lua.c:134]()
- **Bulk & Status Strings** -> Lua Strings (`redisProtocolToLuaType_BulkString`, `redisProtocolToLuaType_Status`) [src/script_lua.c:124](), [src/script_lua.c:127]()
- **Arrays, Maps, Sets** -> Lua Tables with appropriate metatables (`redisProtocolToLuaType_Array`, `redisProtocolToLuaType_Map`) [src/script_lua.c:129-130]()
- **Errors** -> Tables with an `err` field (`redisProtocolToLuaType_Error`) [src/script_lua.c:128]()

Sources: [src/script_lua.c:123-137](), [src/script_lua.c:181-197]()

### Sandboxing Controls
To prevent scripts from executing dangerous operations or modifying host system state:
- **Globals Allow-list**: Only approved libraries (`string`, `cjson`, `bit`, `cmsgpack`, `math`, `table`, `struct`, `os`) and built-ins are exposed [src/script_lua.c:31-78]().
- **Forbidden Functions**: Functions like `dofile`, `loadfile`, and `print` are stripped or blocked [src/script_lua.c:114-119]().
- **Read-Only Enforcement**: Read-only entry points (`EVAL_RO`, `FCALL_RO`) set the `SCRIPT_READ_ONLY` flag in `scriptRunCtx`, causing write commands to be rejected [src/script.h:44]().

Sources: [src/script_lua.c:31-78](), [src/script_lua.c:114-119](), [src/script.h:41-47]()

---

## 6. Memory Management and Jemalloc Integration

When compiled with `USE_JEMALLOC`, Lua memory usage is isolated and tracked precisely.

- **Private TCache**: `createLuaState()` allocates a private thread-local cache via `je_mallctl("tcache.create", ...)` to minimize lock contention during heavy script allocations [src/script.c:83-95]().
- **Dedicated Arena**: A separate jemalloc arena is created for Lua (`server.lua_arena`) to prevent script allocations from fragmenting the primary server heap or interfering with active defragmentation [src/script.c:99-108]().
- **Garbage Collection**: Redis periodically invokes `luaGC()` across executions, governed by `gc_count` thresholds, to free unreferenced Lua tables [src/function_lua.c:38](), [src/script_lua.c:66]().

Sources: [src/script.c:67-108](), [src/function_lua.c:38](), [src/script_lua.c:66]()

---

## 7. Script Timeouts and Interrupt Handling

To prevent infinite loops from locking the single-threaded event loop, Redis monitors running scripts:
- **`scriptInterrupt()`**: Called periodically during execution [src/script.c:141-170]().
- **`busy-reply-threshold`**: If execution time exceeds this threshold (default 5000ms), the script enters `SCRIPT_TIMEDOUT` mode [src/script.c:149-159]().
- **`SCRIPT KILL` / `FUNCTION KILL`**: While timed out, Redis enters an event processing loop (`processEventsWhileBlocked()`) allowing administrative clients to issue kill commands [src/script.c:145](), [src/script.c:156](), [src/script.c:167]().

Sources: [src/script.c:35-65](), [src/script.c:141-170](), [src/script.h:37-38]()

---

# Page: Redis Module API

# Redis Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/keymeta.c](src/keymeta.c)
- [src/keymeta.h](src/keymeta.h)
- [src/modules/Makefile](src/modules/Makefile)
- [src/modules/helloacl.c](src/modules/helloacl.c)
- [src/modules/helloblock.c](src/modules/helloblock.c)
- [src/modules/hellocluster.c](src/modules/hellocluster.c)
- [src/modules/hellodict.c](src/modules/hellodict.c)
- [src/modules/hellohook.c](src/modules/hellohook.c)
- [src/modules/hellotimer.c](src/modules/hellotimer.c)
- [src/modules/hellotype.c](src/modules/hellotype.c)
- [src/modules/helloworld.c](src/modules/helloworld.c)
- [tests/helpers/fake_redis_node.tcl](tests/helpers/fake_redis_node.tcl)
- [tests/modules/aclcheck.c](tests/modules/aclcheck.c)
- [tests/modules/blockedclient.c](tests/modules/blockedclient.c)
- [tests/modules/blockonbackground.c](tests/modules/blockonbackground.c)
- [tests/modules/commandfilter.c](tests/modules/commandfilter.c)
- [tests/modules/datatype.c](tests/modules/datatype.c)
- [tests/modules/defragtest.c](tests/modules/defragtest.c)
- [tests/modules/eventloop.c](tests/modules/eventloop.c)
- [tests/modules/hooks.c](tests/modules/hooks.c)
- [tests/modules/misc.c](tests/modules/misc.c)
- [tests/modules/moduleconfigs.c](tests/modules/moduleconfigs.c)
- [tests/modules/reply.c](tests/modules/reply.c)
- [tests/modules/test_keymeta.c](tests/modules/test_keymeta.c)
- [tests/modules/testrdb.c](tests/modules/testrdb.c)
- [tests/modules/usercall.c](tests/modules/usercall.c)
- [tests/unit/moduleapi/aclcheck.tcl](tests/unit/moduleapi/aclcheck.tcl)
- [tests/unit/moduleapi/blockedclient.tcl](tests/unit/moduleapi/blockedclient.tcl)
- [tests/unit/moduleapi/blockonbackground.tcl](tests/unit/moduleapi/blockonbackground.tcl)
- [tests/unit/moduleapi/commandfilter.tcl](tests/unit/moduleapi/commandfilter.tcl)
- [tests/unit/moduleapi/datatype.tcl](tests/unit/moduleapi/datatype.tcl)
- [tests/unit/moduleapi/defrag.tcl](tests/unit/moduleapi/defrag.tcl)
- [tests/unit/moduleapi/hooks.tcl](tests/unit/moduleapi/hooks.tcl)
- [tests/unit/moduleapi/keymeta.tcl](tests/unit/moduleapi/keymeta.tcl)
- [tests/unit/moduleapi/misc.tcl](tests/unit/moduleapi/misc.tcl)
- [tests/unit/moduleapi/moduleconfigs.tcl](tests/unit/moduleapi/moduleconfigs.tcl)
- [tests/unit/moduleapi/reply.tcl](tests/unit/moduleapi/reply.tcl)
- [tests/unit/moduleapi/testrdb.tcl](tests/unit/moduleapi/testrdb.tcl)
- [tests/unit/moduleapi/usercall.tcl](tests/unit/moduleapi/usercall.tcl)

</details>



This page documents the Redis Module API, a stable ABI that allows external shared libraries (`.so` files) to extend Redis functionality. Modules can implement new data structures, commands, and background tasks while maintaining performance comparable to native Redis code.

---

## Overview

The module system provides a way to extend Redis without modifying the core source code. Modules interact with Redis through a function-pointer table resolved at load time. This abstraction ensures that modules compiled for one version of Redis remain compatible with future versions, provided the API version is supported.

**Key Components:**
* **`RedisModuleCtx`**: An opaque structure representing the execution context for commands, including references to the module, calling client, and memory management state. It enables controlled access to Redis internals and safe interaction with the server environment.  
* **`RedisModule_OnLoad`**: The mandatory entry point for every module, called when the module is loaded via the `MODULE LOAD` command or `loadmodule` configuration directive. This function initializes the module, registers commands, data types, hooks, and other module features.  
* **API Versioning**: Modules must initialize by calling `RedisModule_Init`, specifying the API version. Redis verifies compatibility and provides the module with a function table to interact with server internals.  

### Module Lifecycle

Modules are loaded at runtime by the Redis core via dynamic loading (`dlopen`). The Redis core locates the module’s initialization function and invokes it in a controlled environment.

```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant Redis as "RedisServer"
    participant Module as "ModuleLibrary"

    Redis->>OS: "dlopen(\"module.so\")"
    OS-->>Redis: "moduleHandle"
    Redis->>OS: "dlsym(handle, \"RedisModule_OnLoad\")"
    OS-->>Redis: "functionPointer"
    Redis->>Module: "RedisModule_OnLoad(ctx, argv, argc)"
    Note over Module: "Calls RedisModule_Init"
    Module->>Redis: "Registers commands and types"
    Module-->>Redis: "REDISMODULE_OK"
    Redis->>Redis: "Add to server.module_registry"
```

Sources: [src/module.c:81-81](), [src/redismodule.h:1-50](), [src/modules/helloworld.c:256-270](), [src/module.c:49-54]()

---

## Module Context and Memory Management

All module commands execute in the context of a `RedisModuleCtx` object, which tracks resources allocated during the command's execution. This design allows Redis to automatically free resources after the command completes, preventing leaks and simplifying module development.

`RedisModuleCtx` manages:
- The currently executing client.
- The module instance.
- Memory allocations associated with the command.
- Client reply buffers.

### Auto-Memory Management

When a module calls `RedisModule_AutoMemory(ctx)`, the Redis core records allocated objects such as `RedisModuleString*`, `RedisModuleKey*`, and `RedisModuleCallReply*`. These resources are automatically freed when the command callback returns, enabling more concise and less error-prone code.

Internally this uses an auto-memory queue (`amqueue`) inside the `RedisModuleCtx`, which records pointers for automatic cleanup [src/redismodule.h:35-36](), [src/module.c:113-160]().

Modules relying on custom memory management can opt out of `AutoMemory` and manage allocations with `RedisModule_Alloc` and `RedisModule_Free`, wrappers around Redis’s internal allocator (`zmalloc`) [src/modules/hellotype.c:43-49]().

Sources: [src/redismodule.h:35-36](), [src/module.c:113-160](), [src/modules/hellotype.c:43-49]()

---

## Command Registration

Modules register new commands using `RedisModule_CreateCommand`, defining their behavior and attributes.

### Command Function Signature

A module command must follow this prototype:

```c
int MyCommand(RedisModuleCtx *ctx, RedisModuleString **argv, int argc);
```

Here:
- `ctx` is the command execution context.
- `argv` are the command arguments (including the command name).
- `argc` is the argument count.

### Command Registration Data Flow

```mermaid
graph LR
    subgraph "Redis Core Space"
        CMD_STRUCT["struct redisCommand"]
        CMD_DICT["server.commands"]
    end

    subgraph "Module API Space"
        RM_CREATE_CMD["RedisModule_CreateCommand"]
        RM_CTX["RedisModuleCtx"]
        USER_CB["UserModuleCallback"]
    end

    RM_CREATE_CMD --> CMD_STRUCT
    CMD_STRUCT --> CMD_DICT
    CMD_STRUCT --> USER_CB
    USER_CB --> RM_CTX
```

Sources: [src/modules/helloworld.c:28-53](), [src/module.c:134-160](), [src/server.h:23]()

---

## Key and Data Access

Modules interact with Redis keys via `RedisModule_OpenKey`, which provides a handle (`RedisModuleKey *`) for key value manipulation [src/modules/helloworld.c:41-53](). Keys can be opened with flags such as `REDISMODULE_READ` and `REDISMODULE_WRITE` [src/modules/helloworld.c:45-46]().

Sources: [src/redismodule.h:54-93](), [src/modules/helloworld.c:41-53]()

---

## Custom Data Types

Modules can introduce new native data types integrated tightly with Redis persistence, replication, and command propagation. A module-native data type is registered by providing a `RedisModuleTypeMethods` structure specifying callbacks for RDB loading, saving, AOF rewriting, and freeing memory [src/modules/hellotype.c:236-260]().

### Custom Data Type Persistence Flow

```mermaid
graph TD
    subgraph "Redis Core"
        RDB_SAVE["rdbSaveObject"]
        MOD_SAVE["moduleTypeSave"]
        MODULE_CB["rdb_save_callback"]
    end

    subgraph "Output Stream"
        RIO["rio_abstraction"]
    end

    RDB_SAVE --> MOD_SAVE
    MOD_SAVE --> MODULE_CB
    MODULE_CB --> RIO
```

Sources: [src/modules/hellotype.c:236-260](), [src/rdb.c:111-113](), [src/redismodule.h:45-51]()

---

## Hooks and Event Notifications

Modules can register to various Redis server events (such as client connection/disconnection, persistence start/end, cron loops, and keyspace changes) using `RedisModule_SubscribeToServerEvent` [tests/modules/hooks.c](), [src/keymeta.c]().

Sources: [tests/modules/hooks.c](), [src/keymeta.c](), [src/keymeta.h]()

---

## Blocking Commands and Thread Safety

Modules can implement commands that block clients without stalling the main server loop by blocking clients with `RedisModule_BlockClient`, spawning worker threads, acquiring the Global Interpreter Lock (GIL) via `RedisModule_ThreadSafeContextLock`, and unblocking via `RedisModule_UnblockClient` [src/modules/helloblock.c:41-109]().

### Thread-Safe Context State Diagram

```mermaid
flowchart TD
    subgraph "Main Thread"
        E["EventLoop"]
        B["RedisModule_BlockClient"]
    end

    subgraph "Worker Thread"
        T["BackgroundWork"]
        L["RedisModule_ThreadSafeContextLock"]
        O["CallRedisAPIs"]
        U["RedisModule_ThreadSafeContextUnlock"]
    end

    E --> B
    B --> T
    T --> L
    L --> O
    O --> U
    U --> E
```

Sources: [src/modules/helloblock.c:41-109](), [src/module.c:134-160](), [src/modules/helloblock.c:118-154]()

---

## Example Modules and Test Harness

Redis includes several bundled test modules under `src/modules/` (e.g., `helloworld.c`, `hellotype.c`, `helloblock.c`) and comprehensive Tcl-based test suites under `tests/unit/moduleapi/` (e.g., `misc.tcl`, `blockedclient.tcl`, `hooks.tcl`, `reply.tcl`) [src/modules/Makefile](). These test harnesses load the `.so` binaries and exercise the complete range of RM APIs.

Sources: [src/modules/Makefile](), [tests/unit/moduleapi/misc.tcl](), [tests/unit/moduleapi/blockedclient.tcl]()

---

# Summary Diagram: Redis Module API Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["ModuleLifecycle"]
        NL2["CommandRegistration"]
        NL3["KeyAccess"]
        NL4["CustomTypes"]
        NL5["BlockingCommands"]
        NL6["HooksAndEvents"]
    end

    subgraph "CodeEntitySpace"
        CE1["RedisModule_OnLoad"]
        CE2["RedisModule_CreateCommand"]
        CE3["RedisModule_OpenKey"]
        CE4["RedisModuleTypeMethods"]
        CE5["RedisModule_BlockClient"]
        CE6["RedisModule_SubscribeToServerEvent"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
```

Sources: [src/redismodule.h:1-173](), [src/module.c:40-160](), [src/modules/helloworld.c:17-86]()

---

# Page: Bundled Modules

# Bundled Modules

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
- [src/version.h](src/version.h)

</details>



Redis 8.x bundles a suite of external modules to provide advanced data modeling and querying capabilities directly within the Redis ecosystem. These modules—RediSearch, RedisJSON, RedisTimeSeries, and RedisBloom—are managed through a unified build and manifest system located in the `modules/` directory of the Redis source tree.

## Included Modules

The following modules are integrated into the Redis 8.x distribution:

| Module | Purpose | Upstream Repository |
| :--- | :--- | :--- |
| **RediSearch** | Full-text search, secondary indexing, and vector search [modules/README.md:17]() | [redisearch/redisearch](https://github.com/redisearch/redisearch) |
| **RedisJSON** | Native JSON data type and JSONPath queries [modules/README.md:18]() | [redisjson/redisjson](https://github.com/redisjson/redisjson) |
| **RedisTimeSeries** | Time-series data type with downsampling and aggregation [modules/README.md:19]() | [redistimeseries/redistimeseries](https://github.com/redistimeseries/redistimeseries) |
| **RedisBloom** | Probabilistic data structures (Bloom, Cuckoo, Top-K, etc.) [modules/README.md:16]() | [redisbloom/redisbloom](https://github.com/redisbloom/redisbloom) |

The bundled modules in Redis 8.x are synchronized to specific versions defined in the release manifest `modules/modules.yaml` [modules/modules.yaml:64-85](). Note that `vector-sets` is an in-tree module and is not managed by the external cloning system [modules/modules.yaml:60-61]().

Sources: [modules/README.md:12-20](), [modules/modules.yaml:64-85](), [00-RELEASENOTES:16]()

---

## Manifest and Configuration

The `modules/modules.yaml` file serves as the **single source of truth** for all external modules [modules/modules.yaml:3](). It defines:
- `name`: The directory name under `modules/` [modules/modules.yaml:32]().
- `repo`: The upstream Git URL [modules/modules.yaml:33]().
- `ref`: The specific tag, branch, or commit SHA the module is pinned to [modules/modules.yaml:34]().
- `target_module`: The build artifact path relative to the module's output directory `src/bin/<os>-<arch>-release/` [modules/modules.yaml:35-37]().
- `loadmodule`: The path used for auto-generating configuration [modules/modules.yaml:40-44]().
- `build_env`: Optional environment variables (e.g., `LTO=1`) exported before the module build [modules/modules.yaml:45-57]().

Sources: [modules/modules.yaml:1-85]()

---

## Build System Architecture

The build process for bundled modules is orchestrated by a manifest-driven system that manages source retrieval, environment preparation, and compilation across `modules/Makefile` [modules/Makefile:1-95](), `modules/common.mk` [modules/common.mk:1-119](), and `scripts/build.sh` [scripts/build.sh:1-108]().

### Build Orchestration Logic
1. **Top-Level Entry**: `make build` invokes `scripts/build.sh` [scripts/build.sh:4]() which first builds the Redis core (`src/`) [scripts/build.sh:34-40]().
2. **Module Dispatch**: `scripts/build.sh` iterates through selected modules and invokes `make -C modules/<name> -f common.mk` [scripts/build.sh:71-73]().
3. **Common Rules**: `modules/common.mk` resolves repository state, clones sources if missing (`$(SRC_DIR)/.prepared`) [modules/common.mk:83-103](), exports any `build_env` variables [modules/common.mk:68-73](), and compiles via the module's internal Makefile [modules/common.mk:77-81]().

### Diagram: Build Pipeline and Code Entities

```mermaid
graph TD
    subgraph "Manifest_Layer"
        YAML["modules/modules.yaml"]
        M_MK["modules/manifest.mk / scripts/lib/manifest.sh"]
    end

    subgraph "Script_Orchestrator"
        BUILD_SH["scripts/build.sh"]
        BOOT_SH["scripts/bootstrap.sh"]
    end

    subgraph "Module_Build_Logic"
        C_MK["modules/common.mk"]
        M_MAKE["modules/Makefile"]
    end

    subgraph "Artifact_Generation"
        SRC_DIR["modules/<name>/src/"]
        SO_ARTIFACT["<module_name>.so"]
    end

    YAML -- "defines module metadata" --> M_MK
    M_MK -- "provides module list" --> M_MAKE
    M_MAKE -- "orchestrates module builds" --> C_MK
    BUILD_SH -- "invokes core build then module builds" --> M_MAKE
    BOOT_SH -- "installs module prerequisites" --> M_MAKE
    C_MK -- "clones/updates source" --> SRC_DIR
    C_MK -- "builds module" --> SO_ARTIFACT
    SRC_DIR -- "contains module source" --> SO_ARTIFACT
```
Sources: [modules/modules.yaml:1-62](), [modules/Makefile:1-95](), [modules/common.mk:1-119](), [scripts/build.sh:1-108]()

---

## Toolchain and Environment Setup

Bundled modules often require specific toolchains, particularly Rust for RedisJSON and RediSearch.

### Rust Toolchain Management
The `modules/Makefile` includes self-contained logic to provision Rust version `1.94.0` [modules/Makefile:51-53]().
- **Detection**: It identifies the CPU architecture (`x86_64`, `aarch64`) and libc type (`gnu`, `musl`) [modules/Makefile:54-75]().
- **Installation**: Downloads the standalone installer and verifies it via SHA256 checksum validation [modules/Makefile:76-81]().
- **Opt-in**: Triggered via `INSTALL_RUST_TOOLCHAIN=yes` during `make build` or `make bootstrap` [scripts/build.sh:47-53]().

Sources: [modules/Makefile:51-93](), [scripts/build.sh:47-53]()

---

## Operations, Lifecycle, Testing, and Execution

### Managing Source Code and Deployment
- **`make modules-update`**: Clones or refreshes modules under `modules/<name>/src/` based on pins in `modules.yaml` [modules/MODULES.md:87-95]().
- **`scripts/deploy.sh`**: Builds (via `scripts/build.sh`) and copies core binaries (`redis-server`, `redis-cli`, `redis-benchmark`) to `$PREFIX/bin` and compiled `.so` modules to `$PREFIX/lib/redis/modules` [scripts/deploy.sh:1-143]().

### Runtime Execution via `scripts/run.sh`
`scripts/run.sh` starts `src/redis-server` with selected modules automatically loaded via `--loadmodule` flags [scripts/run.sh:1-87](). It resolves the built `.so` file path dynamically across different host operating systems and build variants (`macos` or `linux`, `-release`) [scripts/run.sh:42-78]().

### Testing via `scripts/test.sh`
Testing is integrated into the Makefile system:
- `make test all`: Iterates through all cloned modules and runs their individual test suites [scripts/test.sh:41-68]().
- `make test <module>`: Executes tests for a specific module [scripts/test.sh:69-102]().
- Test names containing colons (`:`) are passed via `TEST=<name>` to avoid shell and Make syntax conflicts [scripts/test.sh:9-11]().

### Diagram: Code Entity Association for Module Loading and Execution

```mermaid
graph LR
    subgraph "Manifest_Entities"
        NAME_redisjson["name: redisjson"]
        REF_v8_11_90["ref: v8.11.90"]
        TM_rejson_so["target_module: rejson.so"]
    end

    subgraph "FileSystem_Entities"
        DIR_SRC_redisjson["modules/redisjson/src/"]
        SO_OUT_rejson["modules/redisjson/rejson.so"]
        CONF_redis_full_conf["redis-full.conf"]
    end

    subgraph "Logic_Entities"
        MAKE_modules_update["make modules-update"]
        SCRIPTS_run_sh["scripts/run.sh"]
        REDIS_SERVER_loadmodule["redis-server --loadmodule"]
    end

    NAME_redisjson & REF_v8_11_90 --> MAKE_modules_update
    MAKE_modules_update --> DIR_SRC_redisjson
    DIR_SRC_redisjson -- "builds" --> SO_OUT_rejson
    TM_rejson_so -- "defines artifact name" --> SO_OUT_rejson
    SO_OUT_rejson --> SCRIPTS_run_sh
    SCRIPTS_run_sh --> REDIS_SERVER_loadmodule
```
Sources: [scripts/deploy.sh:1-143](), [scripts/run.sh:1-87](), [scripts/test.sh:1-103](), [modules/modules.yaml:76-80]()

---

# Page: High Availability and Distribution

# High Availability and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sentinel.conf](sentinel.conf)
- [src/cluster.c](src/cluster.c)
- [src/cluster.h](src/cluster.h)
- [src/cluster_legacy.c](src/cluster_legacy.c)
- [src/cluster_legacy.h](src/cluster_legacy.h)
- [src/cluster_slot_stats.c](src/cluster_slot_stats.c)
- [src/sentinel.c](src/sentinel.c)
- [tests/sentinel/tests/00-base.tcl](tests/sentinel/tests/00-base.tcl)
- [tests/sentinel/tests/01-conf-update.tcl](tests/sentinel/tests/01-conf-update.tcl)
- [tests/sentinel/tests/02-slaves-reconf.tcl](tests/sentinel/tests/02-slaves-reconf.tcl)
- [tests/sentinel/tests/05-manual.tcl](tests/sentinel/tests/05-manual.tcl)
- [tests/sentinel/tests/06-ckquorum.tcl](tests/sentinel/tests/06-ckquorum.tcl)
- [tests/sentinel/tests/07-down-conditions.tcl](tests/sentinel/tests/07-down-conditions.tcl)
- [tests/sentinel/tests/09-acl-support.tcl](tests/sentinel/tests/09-acl-support.tcl)
- [tests/sentinel/tests/10-replica-priority.tcl](tests/sentinel/tests/10-replica-priority.tcl)
- [tests/sentinel/tests/11-port-0.tcl](tests/sentinel/tests/11-port-0.tcl)
- [tests/unit/cluster/slot-stats.tcl](tests/unit/cluster/slot-stats.tcl)

</details>



## Purpose and Scope

This document covers Redis's mechanisms for achieving high availability and horizontal scalability. Redis provides two complementary systems:

- **Redis Cluster**: A distributed implementation that partitions data across multiple master nodes using hash slots, enabling horizontal scaling and automatic failover within the cluster topology.
- **Redis Sentinel**: A monitoring and failover system for traditional master-replica deployments, providing high availability without data partitioning.

For details on how these subsystems interface with code entities, see the sections below. For information about master-replica replication mechanics, see [Persistence and Replication](#7). For data storage internals, see [Data Storage and Management](#3).

Sources: `[src/cluster.c:15-19]()`, `[src/sentinel.c:34-160]()`, `[src/cluster.h:22-41]()`

---

## Architecture Overview

Redis supports two distinct deployment patterns for high availability and distribution, each mapping to specific source files and core data structures in the codebase:

```mermaid
graph TB
    subgraph "ClusterModeCodeSpace"
        CLUSTER_C["src/cluster.c"]
        CLUSTER_STATE["clusterState struct"]
        CLUSTER_NODE["clusterNode struct"]
        CLUSTER_C --> CLUSTER_STATE
        CLUSTER_STATE --> CLUSTER_NODE
    end

    subgraph "SentinelModeCodeSpace"
        SENTINEL_C["src/sentinel.c"]
        SENTINEL_STATE["sentinelRedisInstance struct"]
        INSTANCE_LINK["instanceLink struct"]
        SENTINEL_C --> SENTINEL_STATE
        SENTINEL_STATE --> INSTANCE_LINK
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping High-Availability Modes to Code Entities*

Sources: `[src/cluster.c:15-28]`, `[src/sentinel.c:38-160]()`

---

## Redis Cluster

### Core Architecture

Redis Cluster implements a distributed, sharded data store where data is partitioned across multiple master nodes. The cluster is initialized through `clusterInit`, `clusterCommonInit`, and `clusterInitLast` functions `[src/cluster.h:82-84]()`.

```mermaid
graph TB
    subgraph "ClusterStateEntitySpace"
        SERVER_SERVER["redisServer struct"]
        CLUSTER_STATE_STRUCT["clusterState struct<br/>[src/cluster_legacy.c]"]
        MYSELF_NODE["clusterNode *myself<br/>[src/cluster_legacy.c]"]
        NODES_DICT["dict *nodes<br/>[src/cluster_legacy.c]"]
        SLOTS_ARRAY["clusterNode *slots[16384]<br/>[src/cluster_legacy.h]"]
        
        SERVER_SERVER --> CLUSTER_STATE_STRUCT
        CLUSTER_STATE_STRUCT --> MYSELF_NODE
        CLUSTER_STATE_STRUCT --> NODES_DICT
        CLUSTER_STATE_STRUCT --> SLOTS_ARRAY
        
        NODES_DICT --> CLUSTER_NODE_STRUCT["clusterNode struct"]
        CLUSTER_NODE_STRUCT --> CLUSTER_LINK_STRUCT["clusterLink *link<br/>[src/cluster_legacy.h]"]
        CLUSTER_LINK_STRUCT --> CONNECTION_STRUCT["connection *conn<br/>[src/connection.h]"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Redis Cluster State and Node Code Architecture*

Nodes communicate using a binary protocol on a separate cluster bus port (`server.port + CLUSTER_PORT_INCR`, where `CLUSTER_PORT_INCR` is `10000`) `[src/cluster_legacy.h:18-18]()`. The local view is maintained via `clusterState` `[src/cluster_legacy.c:117-120]()`, and `myself` tracks the current instance `[src/cluster_legacy.c:40-40]()`.

For full technical details on hash slot sharding, cluster bus messages, redirection handling, and commands, see [Redis Cluster](#6.1).

Sources: `[src/cluster.c:15-28]()`, `[src/cluster.h:22-41]()`, `[src/cluster_legacy.h:18-48]()`, `[src/cluster_legacy.c:37-41]()`

### Hash Slot Partitioning and Slot Stats

The key space is partitioned into 16,384 hash slots (`CLUSTER_SLOTS`) `[src/cluster.h:23-23]()`. Keys are mapped to slots via CRC16 (`keyHashSlot`), supporting hash tags (`{...}`) to force specific keys into the same slot `[src/cluster.h:60-79]()`. 

Redis 8.x extends this with `CLUSTER SLOT-STATS` (`src/cluster_slot_stats.c`), tracking per-slot metrics such as CPU usage (`cpu-usec`), memory size (`memory-bytes`), key count, and network traffic (`network-bytes-in`/`out`).

Sources: `[src/cluster.h:23-79]()`, `[src/cluster_slot_stats.c:49-138]()`

### Atomic Slot Migration (ASM) and Redis 8.x Commands

Redis 8.x features enhanced Atomic Slot Migration (ASM) implemented via `cluster_asm.h` and helper routines in `src/cluster.c`. This allows live movement of hash slots between cluster nodes without stopping client traffic.

For details, see [Redis Cluster](#6.1).

Sources: `[src/cluster.c:22-25]()`, `[src/cluster.h:109-110]()`

---

## Redis Sentinel

### Architecture and Components

Sentinel provides high availability for non-clustered Redis deployments by monitoring instances and automating failovers. Core data structures include `sentinelAddr` for addressing `[src/sentinel.c:41-45]()`, `sentinelRedisInstance` representing monitored nodes `[src/sentinel.c:48-64]()`, and `instanceLink` managing asynchronous `hiredis` connections (`cc` for commands, `pc` for Pub/Sub) `[src/sentinel.c:141-152]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:38-160]()`

### Monitoring and Failure Detection

Sentinels interact with monitored instances using periodic `PING`, `INFO`, and Pub/Sub messages over the `__sentinel__:hello` channel `[src/sentinel.c:63-83]()`. Instances transition into Subjectively Down (`SRI_S_DOWN`) or Objectively Down (`SRI_O_DOWN`) states based on quorum agreements `[src/sentinel.c:51-52]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:47-83]()`

### Failover State Machine

When a master enters `SRI_O_DOWN`, Sentinels run an election protocol and execute a multi-state failover machine (`SENTINEL_FAILOVER_STATE_*`) ranging from replica selection to configuration propagation `[src/sentinel.c:92-102]()`. Testing features like `SENTINEL SIMULATE-FAILURE` allow injecting faults (e.g., `crash-after-election`) during automated test suites `[src/sentinel.c:122-126]()`, `[tests/sentinel/tests/05-manual.tcl:65-94]()`.

For details, see [Redis Sentinel](#6.2).

Sources: `[src/sentinel.c:89-126]`, `[tests/sentinel/tests/05-manual.tcl:65-94]()`

---

## Comparison: Cluster vs Sentinel

| Feature | Redis Cluster | Redis Sentinel |
| :--- | :--- | :--- |
| **Sharding** | Native (16,384 slots) `[src/cluster.h:23]()` | None (Single Master) |
| **High Availability** | Built-in `[src/cluster.c:15]()` | External (Sentinel processes) `[src/sentinel.c:1]()` |
| **Scaling** | Horizontal (add/remove nodes) | Vertical (larger master) |
| **Client Interaction** | Handles `MOVED`/`ASK` redirects `[src/cluster.h:31-36]()` | Queries Sentinel for master `[sentinel.conf:75-92]()` |
| **Primary Use Case** | Large datasets, high throughput | HA for smaller, single-master sets |

Sources: `[src/cluster.c:15-19]()`, `[src/sentinel.c:1-10]()`, `[src/cluster.h:23-36]()`, `[sentinel.conf:75-92]()`

---

# Page: Redis Cluster

# Redis Cluster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cluster.c](src/cluster.c)
- [src/cluster.h](src/cluster.h)
- [src/cluster_asm.c](src/cluster_asm.c)
- [src/cluster_asm.h](src/cluster_asm.h)
- [src/cluster_legacy.c](src/cluster_legacy.c)
- [src/cluster_legacy.h](src/cluster_legacy.h)
- [src/cluster_slot_stats.c](src/cluster_slot_stats.c)
- [tests/modules/atomicslotmigration.c](tests/modules/atomicslotmigration.c)
- [tests/support/cluster_util.tcl](tests/support/cluster_util.tcl)
- [tests/unit/cluster/atomic-slot-migration.tcl](tests/unit/cluster/atomic-slot-migration.tcl)
- [tests/unit/cluster/cluster-shards.tcl](tests/unit/cluster/cluster-shards.tcl)
- [tests/unit/cluster/cluster-slots.tcl](tests/unit/cluster/cluster-slots.tcl)
- [tests/unit/cluster/cluster-topology-change.tcl](tests/unit/cluster/cluster-topology-change.tcl)
- [tests/unit/cluster/hostnames.tcl](tests/unit/cluster/hostnames.tcl)
- [tests/unit/cluster/human-announced-nodename.tcl](tests/unit/cluster/human-announced-nodename.tcl)
- [tests/unit/cluster/manual-takeover.tcl](tests/unit/cluster/manual-takeover.tcl)
- [tests/unit/cluster/packet-validation.tcl](tests/unit/cluster/packet-validation.tcl)
- [tests/unit/cluster/resharding.tcl](tests/unit/cluster/resharding.tcl)
- [tests/unit/cluster/slot-stats.tcl](tests/unit/cluster/slot-stats.tcl)

</details>



## Purpose and Scope

This document describes Redis Cluster, a distributed implementation of Redis that provides horizontal scaling through data sharding, atomic slot migration, and automatic failover capabilities. Redis Cluster partitions data across multiple Redis master and replica instances using a 16,384 hash slot allocation scheme and node communication via a binary cluster bus.

This page covers cluster architecture, hash slot sharding and pattern evaluation, the cluster bus protocol, client request routing (`MOVED`, `ASK`, and retry redirects), Atomic Slot Migration (ASM) tasks and background/active slot trimming, slot-level statistics (`CLUSTER SLOT-STATS`), and Redis 8.x cluster commands and node hostname configurations.

---

## Architecture Overview and Core Data Structures

Redis Cluster uses a shared-nothing architecture where the entire key space is divided into `16384` hash slots (`CLUSTER_SLOTS`). Each master node owns a subset of these slots, and each master can have multiple replica nodes for high availability and failover support.

The global cluster state is encapsulated in structures defined across `[src/cluster.h]()` and `[src/cluster_legacy.h]()`. The server maintains a pointer to its own node representation (`myself`), a dictionary of known nodes (`server.cluster->nodes`), the authoritative slot-to-node mapping array (`server.cluster->slots`), and shard mapping tables (`server.cluster->shards`).

### System Architecture to Code Entity Mapping

The following diagram maps the high-level cluster topology to internal code entities and C structures.

Title: "ClusterTopologyAndInternalStateMapping"
```mermaid
graph TB
    subgraph "ClusterTopology"
        M1["MasterNode<br/>Slots:0-5460"]
        M2["MasterNode<br/>Slots:5461-10922"]
        M3["MasterNode<br/>Slots:10923-16383"]
        R1["ReplicaNode"]
    end
    
    subgraph "CodeEntitySpace(src/cluster_legacy.c)"
        MYSELF_PTR["myself: clusterNode*"]
        CS["server.cluster: struct clusterState"]
        NODES["nodes: dict* (clusterNodesDictType)"]
        SLOTS["slots[CLUSTER_SLOTS]: clusterNode*"]
        SHARDS["shards: dict* (clusterSdsToListType)"]
    end
    
    M1 --> R1
    M1 -.clusterbus.-> M2
    
    CS --> MYSELF_PTR
    CS --> NODES
    CS --> SLOTS
    CS --> SHARDS
```

**Sources**: [src/cluster.h:22-29](), [src/cluster_legacy.c:38-40](), [src/cluster_legacy.c:126-158]()

### Core Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `CLUSTER_SLOTS` | 16,384 | Total number of hash slots |
| `CLUSTER_SLOT_MASK_BITS` | 14 | Number of bits used for slot ID extraction |
| `CLUSTER_NAMELEN` | 40 | Length of node ID (SHA1 hex) |

**Sources**: [src/cluster.h:22-29]()

---

## Hash Slot Sharding and Key Placement

Every Redis key is mapped to a hash slot by taking the CRC16 of the key bytes modulo `16384`. Redis supports hash tags using `{...}` syntax, allowing related keys to be forced into the same hash slot.

### Slot Calculation and Pattern Matching

The inline function `keyHashSlot()` extracts the hash tag between `{` and `}` if present, or hashes the entire key if no braces are found `[src/cluster.h:60-79]()`.

```mermaid
graph LR
    KEY["Key: 'user:{1000}:profile'"]
    TAG["ExtractTag: '1000'"]
    HASH["crc16('1000') & 0x3FFF"]
    SLOT["SlotID"]
    OWNER["server.cluster->slots[SLOT]"]
    
    KEY --> TAG
    TAG --> HASH
    HASH --> SLOT
    SLOT --> OWNER
```

**Sources**: [src/cluster.h:60-79]()

Redis also implements `patternHashSlot()` in `[src/cluster.c:36-61]()` to analyze glob-style patterns (e.g., in commands or cluster slot queries):
- If wildcards (`*`, `?`, `[`) appear outside of hash tags, slot inference is not possible, returning `-1` `[src/cluster.c:40-42]()`.
- If an empty tag `{}` is present, braces are ignored and the entire pattern is hashed `[src/cluster.c:50-52]()`.
- If a non-empty tag `{...}` is present, only the content between braces is passed to `crc16()` `[src/cluster.c:53-56]()`.

**Sources**: [src/cluster.c:36-61]()

---

## Cluster Bus Protocol and Node Communication

Nodes communicate across the cluster bus using a dedicated connection type resolved by `connTypeOfCluster()` (which supports TLS if `server.tls_cluster` is enabled) `[src/cluster.c:75-85]()`. 

Every peer maintains a `clusterLink` structure encapsulating the socket/TLS connection `connection *conn`, outbound message queue `list *send_msg_queue`, and reception buffer `char *rcvbuf` `[src/cluster_legacy.h:45-56]()`.

Nodes periodically exchange gossip messages (`CLUSTERMSG_TYPE_PING`, `CLUSTERMSG_TYPE_PONG`, `CLUSTERMSG_TYPE_MEET`) containing cluster state headers and node records (`clusterMsgDataGossip`) `[src/cluster_legacy.h:87-121]()`.

**Sources**: [src/cluster.c:75-85](), [src/cluster_legacy.h:45-56]()

---

## Client Request Routing and Redirection

When a client sends a command to a node, Redis evaluates whether the node currently owns the key's hash slot. If not, or if the slot is undergoing migration, the query handler returns a redirection error.

### Redirection Error Codes

| Error Macro | Value | Meaning |
|-------------|-------|---------|
| `CLUSTER_REDIR_NONE` | 0 | Node can serve the request directly |
| `CLUSTER_REDIR_CROSS_SLOT` | 1 | `-CROSSSLOT` request encountered |
| `CLUSTER_REDIR_UNSTABLE` | 2 | `-TRYAGAIN` redirection required |
| `CLUSTER_REDIR_ASK` | 3 | `-ASK` redirection required (migrating slot) |
| `CLUSTER_REDIR_MOVED` | 4 | `-MOVED` redirection required (slot owned elsewhere) |
| `CLUSTER_REDIR_DOWN_STATE` | 5 | `-CLUSTERDOWN`, global cluster state error |
| `CLUSTER_REDIR_TRIMMING` | 8 | `-TRYAGAIN`, slot is currently being trimmed |

**Sources**: [src/cluster.h:31-41]()

- **MOVED**: Permanent ownership transfer. The client updates its local slot cache and retries against the new primary node `[src/cluster.h:36]`.
- **ASK**: Temporary redirection during slot migration. The client must send an `ASKING` command to the destination node before executing the command against the migrating slot `[src/cluster.h:35]`.

**Sources**: [src/cluster.h:31-41]()

---

## Atomic Slot Migration (ASM)

Redis 8.x introduces Atomic Slot Migration (ASM) (`[src/cluster_asm.c]()`), which coordinates slot ownership transfers between a source node (sending data) and a destination node (receiving data) with high reliability and minimal downtime.

### ASM Task Lifecycle and Code Flow

The migration state machine is tracked via `asmTask` structures managed by the `asmManager` singleton `[src/cluster_asm.c:69-130]`.

Title: "ASMTaskStateMachineAndExecutionFlow"
```mermaid
stateDiagram-v2
    [*] --> ASM_CONNECTING : "asmCreateTask"
    ASM_CONNECTING --> ASM_AUTH_REPLY : "Import Side"
    ASM_AUTH_REPLY --> ASM_ACCUMULATE_BUF : "Buffer writes"
    ASM_ACCUMULATE_BUF --> ASM_READY_TO_STREAM : "Process RDB"
    ASM_READY_TO_STREAM --> ASM_STREAMING_BUF : "Final Sync"
    ASM_STREAMING_BUF --> ASM_TAKEOVER : "Update Slots"
    ASM_TAKEOVER --> ASM_COMPLETED : "asmSlotSnapshotSucceed"
    
    ASM_AUTH_REPLY --> ASM_WAIT_RDBCHANNEL : "Migrate Side"
    ASM_WAIT_RDBCHANNEL --> ASM_SEND_BULK_AND_STREAM : "fork() RDB"
    ASM_SEND_BULK_AND_STREAM --> ASM_HANDOFF : "asmStepHandoff"
    ASM_HANDOFF --> ASM_COMPLETED : "Clear Slots"
    ASM_COMPLETED --> [*]
```

**Sources**: [src/cluster_asm.c:19-44](), [src/cluster_asm.c:69-100]()

### Migration Components & Trimming

- **Main Channel Connection (`main_channel_conn`)**: Handles control flow and incremental command propagation `[src/cluster_asm.c:77]`.
- **RDB Channel Connection (`rdb_channel_conn`)**: Dedicated connection for transferring bulk data snapshots (`RESTORE` payloads) `[src/cluster_asm.c:78]`.
- **Sync Buffer (`sync_buffer`)**: Buffers incoming writes on the destination while the bulk snapshot is applied `[src/cluster_asm.c:87]`.
- **Slot Trimming**: After migration completes, the source node cleans up migrated keys using either background trimming (`ASM_DEBUG_TRIM_BG`, handed off to BIO threads) or active trimming (`ASM_DEBUG_TRIM_ACTIVE`, executed in main thread cron) `[src/cluster_asm.c:56-61]`.

**Sources**: [src/cluster_asm.c:19-130](), [src/cluster_asm.h:18-21]()

---

## Slot Statistics and Monitoring

Redis 8.x adds comprehensive slot-level metrics via the `CLUSTER SLOT-STATS` command (`[src/cluster_slot_stats.c]()`). This feature tracks resource consumption per hash slot for shards owned by the local node (`canTrackSlotStats`) `[src/cluster_slot_stats.c:53-59]`.

Each slot's metadata is stored in `kvstoreDictMetadata` attached to the keyspace database dictionaries (`getSlotMeta`) `[src/cluster_slot_stats.c:49-51]`.

### Tracked Metrics

- `key-count`: Number of keys currently in the slot `[src/cluster_slot_stats.c:64]`
- `memory-bytes`: Total memory allocated by keys in the slot (`meta->alloc_size`, when `server.memory_tracking_enabled` is active) `[src/cluster_slot_stats.c:66]`
- `cpu-usec`: Accumulated CPU microseconds spent processing commands in the slot (`meta->cpu_usec`) `[src/cluster_slot_stats.c:65]`
- `network-bytes-in` / `network-bytes-out`: Ingress and egress network traffic attributed to the slot `[src/cluster_slot_stats.c:67-68]`

**Sources**: [src/cluster_slot_stats.c:18-138]()

---

## Redis 8.x Cluster Commands and Management

Redis 8.x introduces several administrative and management commands for cluster operations:

- **`CLUSTER MIGRATION`**: Manages atomic slot migration tasks (e.g., `CLUSTER MIGRATION IMPORT`, `CLUSTER MIGRATION STATUS`, `CLUSTER MIGRATION CANCEL`) `[src/cluster_asm.h:41-48]`.
- **`TRIMSLOTS` / `SFLUSH`**: Granularly remove or flush keys within specific hash slot ranges without requiring full node flushes `[src/cluster_legacy.c:80]`, `[src/cluster_asm.h:60]`.
- **Hostnames and Endpoint Configuration**: Nodes can announce hostnames (`cluster-announce-hostname`) in addition to IP addresses, and clients can configure `cluster-preferred-endpoint-type` (e.g., `ip`, `hostname`, `unknown-endpoint`) to govern redirection behavior `[tests/unit/cluster/hostnames.tcl:52-157]`.

**Sources**: [src/cluster_asm.h:41-48](), [src/cluster_legacy.c:80](), [tests/unit/cluster/hostnames.tcl:52-157]()

---

# Page: Redis Sentinel

# Redis Sentinel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sentinel.conf](sentinel.conf)
- [src/commands/sentinel-config.json](src/commands/sentinel-config.json)
- [src/sentinel.c](src/sentinel.c)
- [tests/sentinel/tests/00-base.tcl](tests/sentinel/tests/00-base.tcl)
- [tests/sentinel/tests/01-conf-update.tcl](tests/sentinel/tests/01-conf-update.tcl)
- [tests/sentinel/tests/02-slaves-reconf.tcl](tests/sentinel/tests/02-slaves-reconf.tcl)
- [tests/sentinel/tests/03-runtime-reconf.tcl](tests/sentinel/tests/03-runtime-reconf.tcl)
- [tests/sentinel/tests/05-manual.tcl](tests/sentinel/tests/05-manual.tcl)
- [tests/sentinel/tests/06-ckquorum.tcl](tests/sentinel/tests/06-ckquorum.tcl)
- [tests/sentinel/tests/07-down-conditions.tcl](tests/sentinel/tests/07-down-conditions.tcl)
- [tests/sentinel/tests/08-hostname-conf.tcl](tests/sentinel/tests/08-hostname-conf.tcl)
- [tests/sentinel/tests/09-acl-support.tcl](tests/sentinel/tests/09-acl-support.tcl)
- [tests/sentinel/tests/10-replica-priority.tcl](tests/sentinel/tests/10-replica-priority.tcl)
- [tests/sentinel/tests/11-port-0.tcl](tests/sentinel/tests/11-port-0.tcl)
- [tests/sentinel/tests/15-config-set-config-get.tcl](tests/sentinel/tests/15-config-set-config-get.tcl)
- [tests/sentinel/tests/helpers/check_leaked_fds.tcl](tests/sentinel/tests/helpers/check_leaked_fds.tcl)
- [tests/sentinel/tests/includes/init-tests.tcl](tests/sentinel/tests/includes/init-tests.tcl)
- [tests/sentinel/tests/includes/utils.tcl](tests/sentinel/tests/includes/utils.tcl)

</details>



Redis Sentinel is the high-availability management system for Redis. It runs as a separate process that monitors one or more Redis master/replica topologies, detects failures, and performs automatic failover. This page covers the implementation in `src/sentinel.c` and the configuration in `sentinel.conf`.

For information on horizontal scaling via hash-slot sharding, see [Redis Cluster](#6.1). For information on the underlying replication protocol that Sentinel orchestrates, see [Replication](#7.3).

---

## Role and Scope

A Sentinel process does not store user data. It runs on the default port `26379` [src/sentinel.c:36]() and performs four functions:

1. **Monitoring** — Continuously checks whether master and replica instances are reachable.
2. **Notification** — Publishes events to Pub/Sub channels and can call user-defined scripts.
3. **Automatic failover** — When a master is confirmed unreachable by a quorum, Sentinel elects a leader, promotes a replica, and reconfigures remaining replicas.
4. **Configuration provider** — Clients query Sentinel to discover the current master address.

Multiple Sentinel processes form a quorum group. They communicate with each other through a Pub/Sub channel on the monitored master (`__sentinel__:hello`) [src/sentinel.c:83]() and through direct `SENTINEL IS-MASTER-DOWN-BY-ADDR` commands.

Sources: [src/sentinel.c:36-83](), [sentinel.conf:1-125]()

---

## Core Data Structures

**Overall structure diagram showing code entity relationships:**

```mermaid
erDiagram
    sentinelState ||--o{ sentinelRedisInstance : "masters_dict"
    sentinelRedisInstance ||--o{ sentinelRedisInstance : "slaves_dict"
    sentinelRedisInstance ||--o{ sentinelRedisInstance : "sentinels_dict"
    sentinelRedisInstance }o--|| instanceLink : "link_shared_for_Sentinels"
    instanceLink ||--|| redisAsyncContext : "cc_commands"
    instanceLink ||--|| redisAsyncContext : "pc_pubsub"
    sentinelRedisInstance ||--|| sentinelAddr : "addr"
    sentinelState ||--o{ sentinelScriptJob : "scripts_queue"
```

Sources: [src/sentinel.c:38-271]()

### `sentinelState`

The global singleton `sentinel` (type `sentinelState`) holds all top-level Sentinel state.

[src/sentinel.c:235-258]()

| Field | Type | Purpose |
|---|---|---|
| `myid` | `char[41]` | Persistent unique ID for this Sentinel |
| `current_epoch` | `uint64_t` | Monotonically increasing epoch for leader elections |
| `masters` | `dict*` | Map of master name → `sentinelRedisInstance*` |
| `tilt` | `int` | Non-zero when in TILT mode |
| `scripts_queue` | `list*` | Pending `sentinelScriptJob` entries |
| `announce_ip` / `announce_port` | `char*` / `int` | Override address gossiped in hello messages |
| `resolve_hostnames` | `int` | Allow DNS names in monitor directives |
| `sentinel_auth_pass` / `sentinel_auth_user` | `char*` | Credentials for inter-Sentinel authentication |

Sources: [src/sentinel.c:235-258]()

### `sentinelRedisInstance`

One instance of this struct exists for each monitored entity (master, replica, or other Sentinel). The `flags` field determines the entity type and its current state.

[src/sentinel.c:48-64]()

| Flag | Value | Meaning |
|---|---|---|
| `SRI_MASTER` | `1<<0` | This instance is a master |
| `SRI_SLAVE` | `1<<1` | This instance is a replica |
| `SRI_SENTINEL` | `1<<2` | This instance is another Sentinel |
| `SRI_S_DOWN` | `1<<3` | Subjectively Down (local verdict) |
| `SRI_O_DOWN` | `1<<4` | Objectively Down (quorum agrees) |
| `SRI_MASTER_DOWN` | `1<<5` | A Sentinel with this flag set thinks that its master is down. |
| `SRI_FAILOVER_IN_PROGRESS` | `1<<6` | Failover is in progress for this master. |
| `SRI_PROMOTED` | `1<<7` | Slave selected for promotion. |
| `SRI_RECONF_SENT` | `1<<8` | `SLAVEOF <newmaster>` sent. |
| `SRI_RECONF_INPROG` | `1<<9` | Slave synchronization in progress. |
| `SRI_RECONF_DONE` | `1<<10` | Slave synchronized with new master. |
| `SRI_FORCE_FAILOVER` | `1<<11` | Force failover with master up. |
| `SRI_SCRIPT_KILL_SENT` | `1<<12` | `SCRIPT KILL` already sent on -BUSY |
| `SRI_MASTER_REBOOT` | `1<<13` | Master was detected as rebooting |

Master-specific fields in the struct include `sentinels` (dict of other Sentinels watching this master), `slaves` (dict of replicas), `quorum`, `parallel_syncs`, `auth_pass`, and `auth_user`.

Sources: [src/sentinel.c:48-64]()

### `instanceLink`

All connections to Redis or Sentinel instances go through an `instanceLink`. Each link holds two hiredis async contexts: `cc` for regular commands, and `pc` for the Pub/Sub subscription.

[src/sentinel.c:141-152]()

Sentinel-to-Sentinel links are **reference-counted** (`refcount` field). If five Sentinels all monitor one hundred masters, they share five `instanceLink` objects rather than creating five hundred connections. Master and replica links always have `refcount = 1` [src/sentinel.c:133-140]().

Key timing fields on `instanceLink`:

| Field | Purpose |
|---|---|
| `act_ping_time` | Time at which the last pending ping (no pong received after it) was sent. [src/sentinel.c:152-153]() |
| `last_avail_time` | Last time the instance replied to ping with a reply we consider valid. [src/sentinel.c:150-151]() |

Sources: [src/sentinel.c:133-160]()

### `sentinelAddr`

[src/sentinel.c:41-45]()

Stores both `hostname` (as provided in configuration) and `ip` (always a resolved address). The function `createSentinelAddr()` performs DNS resolution at creation time if `resolve_hostnames` is enabled.

Sources: [src/sentinel.c:41-45]()

---

## Initialization

**Initialization call chain:**

```mermaid
flowchart TD
    main["main()"] --> initSentinelConfig["initSentinelConfig()"]
    initSentinelConfig --> setPort["server.port = 26379\nprotected_mode = 0"]
    main --> initSentinel["initSentinel()"]
    initSentinel --> dictCreate["dictCreate() for sentinel.masters"]
    initSentinel --> listCreate["listCreate() for sentinel.scripts_queue"]
    main --> loadServerConfig["loadServerConfig()"]
    loadServerConfig --> parseMonitor["parse sentinel monitor directives\n→ sentinelRedisInstance per master"]
    main --> sentinelIsRunning["sentinelIsRunning()"]
    sentinelIsRunning --> genId["getRandomHexChars() for sentinel.myid\nif no ID persisted"]
    sentinelIsRunning --> sentinelFlushConfig["sentinelFlushConfig()"]
    sentinelIsRunning --> sentinelEvents["sentinelGenerateInitialMonitorEvents()"]
```

Sources: [src/sentinel.c:463-531]()

`initSentinelConfig()` overrides normal Redis defaults (port, protected mode). `initSentinel()` allocates global state. After configuration is loaded, `sentinelIsRunning()` assigns a persistent random `myid` if none exists, persists the config, and fires `+monitor` events for all configured masters.

The Sentinel requires a writable config file on disk; `sentinelCheckConfigFile()` enforces this at startup and exits if the condition is not met.

Sources: [src/sentinel.c:463-531]()

---

## Monitoring

### Periodic Communication

Sentinel runs its monitoring logic from a time event handler (registered with the `ae` event loop, described in [Event Loop](#2.2)). The handler calls into each monitored instance periodically:

| Operation | Default Period | Constant |
|---|---|---|
| PING to masters/replicas/Sentinels | 1 000 ms | `sentinel_ping_period` [src/sentinel.c:70]() |
| INFO from masters and replicas | 10 000 ms | `sentinel_info_period` [src/sentinel.c:69]() |
| Pub/Sub hello publish | 2 000 ms | `sentinel_publish_period` [src/sentinel.c:72]() |
| ASK-period for is-master-down queries | 1 000 ms | `sentinel_ask_period` [src/sentinel.c:71]() |

Sources: [src/sentinel.c:69-72]()

### Hello Messages

Every `sentinel_publish_period` ms, each Sentinel publishes a hello message to the `__sentinel__:hello` channel on every master it monitors. The message contains the Sentinel's IP, port, run ID, the current epoch, the master name, IP, port, and configuration epoch. All Sentinels subscribed to the same master receive each other's hello messages via `sentinelReceiveHelloMessages()`, which is how Sentinels auto-discover each other without explicit configuration.

Sources: [src/sentinel.c:83](), [src/sentinel.c:372]()

---

## Failure Detection

### Subjective Down (S_DOWN)

A Sentinel marks an instance `SRI_S_DOWN` (sets the flag and records `s_down_since_time`) when `act_ping_time` on the instance's `instanceLink` shows that no valid response has been received for longer than `down_after_period` milliseconds. The default is `sentinel_default_down_after` = 30 000 ms [src/sentinel.c:73](), configurable per master via `sentinel down-after-milliseconds` [sentinel.conf:133]().

Valid responses to PING are `+PONG`, `-LOADING`, or `-MASTERDOWN`. A response of `-BUSY` does not prevent S_DOWN but triggers a `SCRIPT KILL` attempt [src/sentinel.c:62]().

Sources: [src/sentinel.c:51-62](), [src/sentinel.c:73](), [sentinel.conf:125-133]()

### Objective Down (O_DOWN)

```mermaid
sequenceDiagram
    participant SentinelA as SA
    participant SentinelB as SB
    participant SentinelC as SC
    participant Master as M

    SA->>M: "PING"
    Note over M: "no response > down_after_period"
    SA->>SA: "Set SRI_S_DOWN"
    SA->>SB: "SENTINEL IS-MASTER-DOWN-BY-ADDR"
    SA->>SC: "SENTINEL IS-MASTER-DOWN-BY-ADDR"
    SB-->>SA: "1 (down)"
    SC-->>SA: "1 (down)"
    Note over SA: "votes >= quorum → Set SRI_O_DOWN"
```

Sources: [src/sentinel.c:48-59](), [sentinel.conf:75-83]()

After marking a master S_DOWN, Sentinel A sends `SENTINEL IS-MASTER-DOWN-BY-ADDR` to every other known Sentinel watching the same master. Each reply includes whether that Sentinel also considers the master down. When the count of agreeing Sentinels (including itself) reaches the configured `quorum`, the master is marked `SRI_O_DOWN`.

Sources: [src/sentinel.c:48-59](), [sentinel.conf:75-83]()

### Master Reboot Detection

If a master is detected as rebooting (e.g., via `SRI_MASTER_REBOOT` flag), Sentinel handles the transition by monitoring the `down-after` period specifically for reboots.

Sources: [src/sentinel.c:63]()

---

## Leader Election

Sentinel uses an epoch-based voting algorithm similar to Raft. When a Sentinel decides to start a failover, it broadcasts a vote request with its `runid` and the current `failover_epoch`. Each Sentinel votes for at most one candidate per epoch (first-ask-wins).

Key functions:

- `sentinelVoteLeader()` — processes an incoming vote request and returns the ID of whichever candidate this Sentinel voted for.
- `sentinelGetSubjectiveLeader()` — computes which candidate this Sentinel would vote for based on `config_epoch`.
- `sentinelGetObjectiveLeader()` — tallies votes from all peers to determine if a candidate has a majority.

The election timeout is `sentinel_election_timeout` = 10 000 ms [src/sentinel.c:78]().

Sources: [src/sentinel.c:78](), [src/sentinel.c:374-385]()

---

## Failover State Machine

Once a Sentinel wins the election, it drives a multi-step failover. The current step is stored in `sentinelRedisInstance.failover_state`.

**Failover state machine:**

```mermaid
stateDiagram-v2
    [*] --> NONE : "no failover"
    NONE --> WAIT_START : "SRI_O_DOWN detected,\nleader elected"
    WAIT_START --> SELECT_SLAVE : "failover_start_time elapsed"
    SELECT_SLAVE --> SEND_SLAVEOF_NOONE : "sentinelSelectSlave() picks candidate"
    SEND_SLAVEOF_NOONE --> WAIT_PROMOTION : "SLAVEOF NO ONE sent to promoted replica"
    WAIT_PROMOTION --> RECONF_SLAVES : "promoted replica reports role=master"
    RECONF_SLAVES --> UPDATE_CONFIG : "all replicas reconfigured\n(up to parallel_syncs at a time)"
    UPDATE_CONFIG --> NONE : "sentinel.masters updated,\nconfig flushed"
    WAIT_START --> NONE : "failover_timeout exceeded\nor aborted"
    WAIT_PROMOTION --> NONE : "failover_timeout exceeded"
```

Sources: [src/sentinel.c:95-103]()

| State Constant | Value | Description |
|---|---|---|
| `SENTINEL_FAILOVER_STATE_NONE` | 0 | No failover active |
| `SENTINEL_FAILOVER_STATE_WAIT_START` | 1 | Waiting for `failover_start_time` |
| `SENTINEL_FAILOVER_STATE_SELECT_SLAVE` | 2 | Choosing a replica to promote |
| `SENTINEL_FAILOVER_STATE_SEND_SLAVEOF_NOONE` | 3 | Sending `SLAVEOF NO ONE` to candidate |
| `SENTINEL_FAILOVER_STATE_WAIT_PROMOTION` | 4 | Waiting for candidate to acknowledge role change |
| `SENTINEL_FAILOVER_STATE_RECONF_SLAVES` | 5 | Sending `SLAVEOF <newmaster>` to remaining replicas |
| `SENTINEL_FAILOVER_STATE_UPDATE_CONFIG` | 6 | Updating internal config to monitor new master |

Sources: [src/sentinel.c:95-103]()

### Replica Selection

`sentinelSelectSlave()` evaluates all replicas of the failed master and picks the best candidate according to these ordered criteria:

1. Replica must not have `SRI_S_DOWN`, `SRI_O_DOWN`, or a disconnected link.
2. `replica-priority` must not be zero (zero = never promote).
3. `replica-announced` must be set to `yes` for the replica to be considered.
4. Lowest `slave_priority` wins.
5. Tie-break: highest replication offset (`slave_repl_offset`).
6. Final tie-break: lexicographically smaller `runid`.

Sources: [src/sentinel.c:380](), [tests/sentinel/tests/10-replica-priority.tcl:1-30]()

### Replica Reconfiguration

After promotion, the leader Sentinel sends `SLAVEOF <new_master_ip> <new_master_port>` to each remaining replica, honoring `parallel_syncs` [sentinel.conf:85]() to avoid all replicas becoming unavailable simultaneously. Progress is tracked through the `SRI_RECONF_SENT` → `SRI_RECONF_INPROG` → `SRI_RECONF_DONE` flag progression [src/sentinel.c:58-60]().

Sources: [src/sentinel.c:58-60](), [sentinel.conf:85]()

---

## Event Notifications

`sentinelEvent()` is the central function for all Sentinel event output.

For each event it:
1. Logs to the server log at the given level.
2. Publishes a message to a Pub/Sub channel named after the event type (e.g. `+sdown`, `-sdown`, `+odown`).
3. If the level is `LL_WARNING` and a `notification_script` is configured, schedules it for execution via `sentinelScheduleScriptExecution()`.

Common event types published to Pub/Sub:

| Channel | Trigger |
|---|---|
| `+monitor` | Sentinel starts monitoring a master |
| `+sdown` / `-sdown` | Master enters/exits subjective down |
| `+odown` / `-odown` | Master enters/exits objective down |
| `+failover-triggered` | Failover begins |
| `+elected-leader` | A Sentinel is elected leader |
| `+promoted-slave` | A replica is promoted |
| `+slave-reconf-sent` | `SLAVEOF` sent to a replica |
| `+failover-end` | Failover completed successfully |

Sources: [src/sentinel.c:651-706]()

---

## Script Execution

Sentinel supports two types of user scripts, configured per master:

- `notification_script` — called for any `LL_WARNING` event.
- `client_reconfig_script` — called after a successful failover.

Scripts are managed through the `sentinelScriptJob` struct and the `sentinel.scripts_queue` list.

| Limit | Value |
|---|---|
| Max queue depth | 256 (`SENTINEL_SCRIPT_MAX_QUEUE`) [src/sentinel.c:118]() |
| Max concurrently running | 16 (`SENTINEL_SCRIPT_MAX_RUNNING`) [src/sentinel.c:119]() |
| Max retries per script | 10 (`SENTINEL_SCRIPT_MAX_RETRY`) [src/sentinel.c:120]() |
| Max execution time | 60 000 ms (`sentinel_script_max_runtime`) [src/sentinel.c:79]() |
| Retry base delay | 30 000 ms (`sentinel_script_retry_delay`) [src/sentinel.c:80]() |

Sources: [src/sentinel.c:79-120]()

---

## TILT Mode

When Sentinel detects that its clock jumped backward or that a single time-event iteration took more than `sentinel_tilt_trigger` (2 000 ms) [src/sentinel.c:74](), it enters **TILT mode**. In TILT mode Sentinel continues collecting information but stops performing any actions (no failovers, no S_DOWN verdicts). TILT mode lasts for `sentinel_tilt_period` (30 000 ms) [src/sentinel.c:75]() since the last triggering event.

Sources: [src/sentinel.c:74-75]()

---

## Configuration Reference

Configuration is read from a `sentinel.conf` file. The file **must** be writable because Sentinel rewrites it when topology changes.

Key directives from `sentinel.conf`:

| Directive | Example | Description |
|---|---|---|
| `sentinel monitor` | `sentinel monitor mymaster 127.0.0.1 6379 2` | Register a master; quorum = minimum agreeing Sentinels for O_DOWN [sentinel.conf:75-92]() |
| `sentinel down-after-milliseconds` | `sentinel down-after-milliseconds mymaster 30000` | Time without response before S_DOWN [sentinel.conf:125-133]() |
| `sentinel auth-pass` | `sentinel auth-pass mymaster secret` | Password for master and replicas [sentinel.conf:94-110]() |
| `sentinel auth-user` | `sentinel auth-user mymaster sentinel-user` | ACL username for master/replica auth [sentinel.conf:113-124]() |
| `sentinel announce-ip` | `sentinel announce-ip 1.2.3.4` | Override gossiped IP [sentinel.conf:46-66]() |

Sources: [sentinel.conf:1-165]()

---

## Inter-Sentinel Communication Architecture

```mermaid
flowchart LR
    subgraph SentinelQuorum
        SA["SentinelA\nsentinelRedisInstance\n(SRI_SENTINEL)"]
        SB["SentinelB\nsentinelRedisInstance\n(SRI_SENTINEL)"]
        SC["SentinelC\nsentinelRedisInstance\n(SRI_SENTINEL)"]
    end

    subgraph MonitoredTopology
        M["Master\nsentinelRedisInstance\n(SRI_MASTER)"]
        R1["Replica1\nsentinelRedisInstance\n(SRI_SLAVE)"]
        R2["Replica2\nsentinelRedisInstance\n(SRI_SLAVE)"]
    end

    SA -->|"PING_INFO\ninstanceLink_cc"| M
    SA -->|"SUB_sentinel_hello\ninstanceLink_pc"| M
    SB -->|"PING_INFO\ninstanceLink_cc"| M
    SB -->|"SUB_sentinel_hello\ninstanceLink_pc"| M

    SA -->|"PING_INFO\ninstanceLink_cc"| R1
    SA -->|"PING_INFO\ninstanceLink_cc"| R2

    SA <-->|"SENTINEL_IS_MASTER_DOWN_BY_ADDR\nshared_instanceLink_refcount_gt_1"| SB
    SA <-->|"SENTINEL_IS_MASTER_DOWN_BY_ADDR\nshared_instanceLink_refcount_gt_1"| SC
```

Sources: [src/sentinel.c:121-160](), [src/sentinel.c:83]()

---

## Runtime Commands

Selected commands available in Sentinel mode:

| Command | Description |
|---|---|
| `SENTINEL MASTERS` | List all monitored masters [tests/sentinel/tests/00-base.tcl:59]() |
| `SENTINEL REPLICAS <name>` | List replicas of a master [tests/sentinel/tests/00-base.tcl:68]() |
| `SENTINEL GET-MASTER-ADDR-BY-NAME <name>` | Returns `[ip, port]` of the current master [tests/sentinel/tests/05-manual.tcl:13]() |
| `SENTINEL CKQUORUM <name>` | Check if quorum and majority are reachable [tests/sentinel/tests/06-ckquorum.tcl:8]() |
| `SENTINEL FAILOVER <name>` | Force a failover (no O_DOWN required) [tests/sentinel/tests/05-manual.tcl:20]() |
| `SENTINEL MYID` | Return this Sentinel's persistent ID [tests/sentinel/tests/00-base.tcl:38]() |
| `SENTINEL SIMULATE-FAILURE <flag>` | Inject failure scenarios for testing [tests/sentinel/tests/05-manual.tcl:70]() |
| `SENTINEL CONFIG GET <param>` | Retrieve runtime configuration [tests/sentinel/tests/01-conf-update.tcl:42]() |
| `SENTINEL CONFIG SET <param> <val>` | Update runtime configuration [tests/sentinel/tests/01-conf-update.tcl:46]() |
| `SENTINEL RESET <name>` | Reset the master state, removing all discovered replicas and sentinels [tests/sentinel/tests/00-base.tcl:201]() |
| `SENTINEL INFO-CACHE <name>` | Returns the cached INFO output from the master [tests/sentinel/tests/00-base.tcl:43]() |
| `SENTINEL PENDING-SCRIPTS` | Returns information about currently pending scripts [tests/sentinel/tests/00-base.tcl:54]() |

Sources: [src/sentinel.c:116-120](), [tests/sentinel/tests/00-base.tcl:15-76](), [tests/sentinel/tests/01-conf-update.tcl:41-50]()

---

# Page: Persistence and Replication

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

# Page: RDB Persistence

# RDB Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crc64.c](src/crc64.c)
- [src/crc64.h](src/crc64.h)
- [src/rdb.h](src/rdb.h)
- [src/redis-check-rdb.c](src/redis-check-rdb.c)
- [src/rio.c](src/rio.c)
- [src/rio.h](src/rio.h)
- [tests/unit/dump.tcl](tests/unit/dump.tcl)

</details>



## Purpose and Scope

This page documents the RDB (Redis Database) persistence mechanism in the Redis codebase. It covers the binary snapshot format (`RDB_VERSION` 17), the implementation of synchronous (`SAVE`) and background (`BGSAVE`) operations, the use of child process forking for Copy-on-Write (COW) efficiency, the `rio` abstraction layer, `DUMP`/`RESTORE` semantics, and RDB loading and verification (`redis-check-rdb.c`).

RDB provides a compact, point-in-time binary representation of the dataset. It is primarily used for persistence, as well as for full synchronization between masters and replicas in `replication.c` [src/replication.c:22-27]().

---

## File Format Overview

An RDB file consists of a header, a data section containing key-value pairs and metadata opcodes, and a footer.

1. **File header**: 9 ASCII bytes: the magic string `"REDIS"` followed by a 4-digit version number (e.g., `"0017"`). [src/redis-check-rdb.c:210-217]()
2. **Data region**: A sequence of opcodes and serialized objects.
3. **Footer**: The `RDB_OPCODE_EOF` byte followed by an 8-byte CRC64 checksum. [src/rdb.h:118]()

The current format version is defined as `RDB_VERSION 17` in `rdb.h`. [src/rdb.h:21]()

### Opcodes and Control Bytes
Opcodes are used to signal state changes in the RDB stream, such as switching databases or attaching metadata to the subsequent key.

| Constant | Value | Purpose |
|----------|-------|---------|
| `RDB_OPCODE_KEY_NOEVICT` | 241 | Per-key attribute: bless NO-EVICT. No payload; presence flags the key. [src/rdb.h:104]() |
| `RDB_OPCODE_HASH_TEMPLATE` | 242 | One hash template record. [src/rdb.h:105]() |
| `RDB_OPCODE_KEY_META` | 243 | Key metadata (module metadata classes). [src/rdb.h:106]() |
| `RDB_OPCODE_SLOT_INFO` | 244 | Individual slot info, such as slot id and size (cluster mode only). [src/rdb.h:107]() |
| `RDB_OPCODE_FUNCTION2` | 245 | Function library data. [src/rdb.h:108]() |
| `RDB_OPCODE_FUNCTION_PRE_GA` | 246 | Old function library data for 7.0 rc1 and rc2. [src/rdb.h:109]() |
| `RDB_OPCODE_MODULE_AUX` | 247 | Module auxiliary data. [src/rdb.h:110]() |
| `RDB_OPCODE_IDLE` | 248 | LRU idle time. [src/rdb.h:111]() |
| `RDB_OPCODE_FREQ` | 249 | LFU frequency. [src/rdb.h:112]() |
| `RDB_OPCODE_AUX` | 250 | RDB aux field. [src/rdb.h:113]() |
| `RDB_OPCODE_RESIZEDB` | 251 | Hash table resize hint. [src/rdb.h:114]() |
| `RDB_OPCODE_EXPIRETIME_MS` | 252 | Expire time in milliseconds. [src/rdb.h:115]() |
| `RDB_OPCODE_EXPIRETIME` | 253 | Old expire time in seconds. [src/rdb.h:116]() |
| `RDB_OPCODE_SELECTDB` | 254 | DB number of the following keys. [src/rdb.h:117]() |
| `RDB_OPCODE_EOF` | 255 | End of the RDB file. [src/rdb.h:118]() |

Sources: [src/rdb.h:21](), [src/rdb.h:104-118](), [src/redis-check-rdb.c:210-217]()

---

## I/O Abstraction: The `rio` Object

The `rio` (Redis I/O) structure provides an abstraction for writing to and reading from different targets (files, memory buffers, or sockets) while automatically handling checksums and chunked processing [src/rio.h:38-115]().

| Function | Role |
|----------|------|
| `rioWrite()` | Writes data to the stream and updates `cksum`. [src/rio.h:123-137]() |
| `rioRead()` | Reads data from the stream and updates `cksum`. [src/rio.h:139-153]() |
| `rioInitWithFile()` | Configures `rio` for standard file I/O with optional autosync and caching parameters. [src/rio.c:185-191]() |
| `rioInitWithBuffer()` | Configures `rio` for SDS-based memory buffers. [src/rio.c:88-92]() |

**Diagram: RDB Persistence Code Entities**
```mermaid
graph LR
    subgraph Core_Data_Structures
        redisDb["redisDb"]
        robj["robj"]
    end

    subgraph IO_Abstraction_Layer
        rio_obj["rio"]
        rio_c["rio.c"]
        crc64_func["crc64"]
    end

    subgraph Persistence_Logic
        rdbSave_func["rdbSave"]
        rdbLoad_func["rdbLoad"]
        rdbSaveRio_func["rdbSaveRio"]
        rdbLoadObject_func["rdbLoadObject"]
        rdbLoadType_func["rdbLoadType"]
    end

    rdbSave_func --> rdbSaveRio_func
    rdbSaveRio_func -->|"iterates_over"| redisDb
    redisDb -->|"contains"| robj
    rdbSaveRio_func -->|"writes_via"| rio_obj
    rdbLoad_func -->|"reads_via"| rio_obj
    rio_obj -- "uses" --> rio_c
    rio_obj -- "updates" --> crc64_func
    rdbLoad_func --> rdbLoadType_func
    rdbLoadType_func --> rdbLoadObject_func
    rdbLoadObject_func -->|"creates"| robj
```
Sources: [src/rdb.h:13-194](), [src/rio.h:38-115](), [src/rio.c:88-92](), [src/rio.c:185-191](), [src/crc64.h:6-7]()

---

## Save Implementation

### Synchronous Save (`SAVE`)
The `rdbSave()` function blocks the server to write the snapshot. It invokes helper routines to iterate through all databases, writing metadata opcodes and serialized objects to the target file.

### Background Save (`BGSAVE`)
`rdbSaveBackground()` triggers a non-blocking save by forking the process.

1. **Forking**: The server calls `redisFork(CHILD_TYPE_RDB)`.
2. **Child Process**: The child calls `rdbSave()`. Upon completion, it exits with `SERVER_CHILD_NOERROR_RETVAL` (255) if successful.
3. **Parent Process**: The parent continues serving clients. It monitors the child via `checkChildrenDone()` called from `serverCron`.

**Diagram: BGSAVE Lifecycle and Forking**
```mermaid
sequenceDiagram
    participant M as "MainThread(server.c)"
    participant OS as "OperatingSystem"
    participant C as "ChildProcess(rdb.c)"

    M->>M: "rdbSaveBackground()"
    M->>OS: "redisFork(CHILD_TYPE_RDB)"
    OS-->>M: "ReturnPID(Parent)"
    OS-->>C: "Return0(Child)"
    
    rect rgba(128, 128, 128, 0.1)
    Note over C: "Child context (Copy-on-Write)"
    C->>C: "rdbSave()"
    C->>OS: "exit(SERVER_CHILD_NOERROR_RETVAL)"
    end

    M->>M: "serverCron()"
    M->>OS: "wait3()/waitpid()"
    OS-->>M: "ChildStatus"
    M->>M: "backgroundSaveDoneHandler()"
```
Sources: [src/rdb.c:1-195](), [src/server.c:1-200]()

---

## Loading Implementation

At startup, Redis calls `rdbLoad()` to restore the dataset.

1. **Verification**: It reads the header and verifies the signature and version using `rioRead`. [src/redis-check-rdb.c:210-217]()
2. **Dispatch Loop**: It enters a loop, reading a single byte "type" using `rdbLoadType()`.
    * If the byte is an **opcode** (e.g., `RDB_OPCODE_EXPIRETIME_MS`), it reads the associated metadata.
    * If the byte is an **object type** (e.g., `RDB_TYPE_STRING`), it calls `rdbLoadObject()` to reconstruct the data structure.
3. **Checksum**: Finally, it reads the 8-byte CRC64 and compares it against the calculated value in the `rio` object.

### Handling Expiration
During loading, Redis checks if a key has expired by comparing the loaded expire time with the current time. 

### RDB Checking Utility
The `redis-check-rdb` utility (`src/redis-check-rdb.c`) verifies the integrity of an RDB file using signal-handled crash detection and detailed offset logging [src/redis-check-rdb.c:116-190]().

**Diagram: RDB Loading Process**
```mermaid
graph TD
    A[RedisServerStartup] --> B{Call rdbLoad};
    B --> C{Open RDB file and init rio};
    C --> D{Read REDIS signature and version};
    D --> E{Loop: Read RDB Type Byte};

    E -- "Is Opcode?" --> F{Handle Opcode};
    F --> E;

    E -- "Is Object Type?" --> G{Call rdbLoadObject};
    G --> H{Reconstruct Redis Object};
    H --> E;

    E -- "RDB_OPCODE_EOF" --> I{Read and Verify CRC64 Checksum};
    I -- "Checksum OK" --> J[RDB Loaded Successfully];
    I -- "Checksum Mismatch" --> K[RDB Loading Error];

    subgraph Error Handling (redis-check-rdb.c)
        L[rdbCheckSetupSignals] --> M[rdbCheckHandleCrash];
        M --> N[Log detailed error and exit];
    end
    K --> N;
```
Sources: [src/rdb.h:1-194](), [src/redis-check-rdb.c:116-217]()

---

## Object Encodings on Disk

RDB uses specific type codes to identify how a value is encoded. These are fixed for disk stability and include support for modern data types and features.

| Constant | Value | Description |
|----------|-------|-------------|
| `RDB_TYPE_STRING` | 0 | SDS String. [src/rdb.h:55]() |
| `RDB_TYPE_LIST` | 1 | Linked list. [src/rdb.h:56]() |
| `RDB_TYPE_SET` | 2 | Hash table backed set. [src/rdb.h:57]() |
| `RDB_TYPE_ZSET` | 3 | Sorted set (version 1). [src/rdb.h:58]() |
| `RDB_TYPE_HASH` | 4 | Hash table backed hash. [src/rdb.h:59]() |
| `RDB_TYPE_ZSET_2` | 5 | Sorted set version 2 with doubles stored in binary. [src/rdb.h:60]() |
| `RDB_TYPE_MODULE_PRE_GA` | 6 | Module value (pre-GA). [src/rdb.h:61]() |
| `RDB_TYPE_MODULE_2` | 7 | Module value with annotations. [src/rdb.h:62]() |
| `RDB_TYPE_HASH_ZIPMAP` | 9 | Zipmap-encoded hash (legacy). [src/rdb.h:64]() |
| `RDB_TYPE_LIST_ZIPLIST` | 10 | Ziplist-encoded list (legacy). [src/rdb.h:65]() |
| `RDB_TYPE_SET_INTSET` | 11 | Intset-encoded set. [src/rdb.h:66]() |
| `RDB_TYPE_ZSET_ZIPLIST` | 12 | Ziplist-encoded sorted set (legacy). [src/rdb.h:67]() |
| `RDB_TYPE_HASH_ZIPLIST` | 13 | Ziplist-encoded hash (legacy). [src/rdb.h:68]() |
| `RDB_TYPE_LIST_QUICKLIST` | 14 | Quicklist-encoded list. [src/rdb.h:69]() |
| `RDB_TYPE_STREAM_LISTPACKS` | 15 | Stream (version 1). [src/rdb.h:70]() |
| `RDB_TYPE_HASH_LISTPACK` | 16 | Listpack-encoded hash. [src/rdb.h:71]() |
| `RDB_TYPE_ZSET_LISTPACK` | 17 | Listpack-encoded sorted set. [src/rdb.h:72]() |
| `RDB_TYPE_LIST_QUICKLIST_2` | 18 | Quicklist with listpack nodes. [src/rdb.h:73]() |
| `RDB_TYPE_STREAM_LISTPACKS_2` | 19 | Stream (version 2). [src/rdb.h:74]() |
| `RDB_TYPE_SET_LISTPACK` | 20 | Listpack-encoded set. [src/rdb.h:75]() |
| `RDB_TYPE_STREAM_LISTPACKS_3` | 21 | Stream (version 3). [src/rdb.h:76]() |
| `RDB_TYPE_HASH_METADATA_PRE_GA` | 22 | Hash with HFEs (pre-GA). [src/rdb.h:77]() |
| `RDB_TYPE_HASH_LISTPACK_EX_PRE_GA` | 23 | Hash LP with HFEs (pre-GA). [src/rdb.h:78]() |
| `RDB_TYPE_HASH_METADATA` | 24 | Hash with HFEs. [src/rdb.h:79]() |
| `RDB_TYPE_HASH_LISTPACK_EX` | 25 | Hash LP with HFEs. [src/rdb.h:80]() |
| `RDB_TYPE_STREAM_LISTPACKS_4` | 26 | Stream with IDMP support. [src/rdb.h:81]() |
| `RDB_TYPE_STREAM_LISTPACKS_5` | 27 | Stream with XNACK support. [src/rdb.h:82]() |
| `RDB_TYPE_ARRAY` | 28 | Array data type. [src/rdb.h:83]() |
| `RDB_TYPE_HASH_TMPL_LP` | 29 | Compact Hash using templates (self-contained). [src/rdb.h:84]() |
| `RDB_TYPE_HASH_TMPL_LP_REF` | 30 | Compact Hash using templates (template reference). [src/rdb.h:85]() |
| `RDB_TYPE_HASH_TMPL_ARRAY` | 31 | Compact Hash using templates (self-contained array). [src/rdb.h:86]() |
| `RDB_TYPE_HASH_TMPL_ARRAY_REF` | 32 | Compact Hash using templates (template reference array). [src/rdb.h:87]() |
| `RDB_TYPE_BITMAP` | 33 | Bitmap using CRoaring64 portable blob. [src/rdb.h:88]() |
| `RDB_TYPE_SET_LISTPACK_EX` | 34 | Set LP with member expirations. [src/rdb.h:89]() |
| `RDB_TYPE_SET_METADATA` | 35 | Set with member expirations. [src/rdb.h:90]() |
| `RDB_TYPE_GCRA` | 36 | GCRA rate-limiting object (`ENABLE_GCRA`). [src/rdb.h:91-93]() |

Sources: [src/rdb.h:55-94]()

---

# Page: AOF Persistence

# AOF Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evict.c](src/evict.c)
- [src/expire.c](src/expire.c)
- [src/redis-check-aof.c](src/redis-check-aof.c)
- [tests/integration/aof-multi-part.tcl](tests/integration/aof-multi-part.tcl)
- [tests/integration/aof-race.tcl](tests/integration/aof-race.tcl)
- [tests/integration/aof.tcl](tests/integration/aof.tcl)
- [tests/support/aofmanifest.tcl](tests/support/aofmanifest.tcl)
- [tests/unit/aofrw.tcl](tests/unit/aofrw.tcl)
- [tests/unit/expire.tcl](tests/unit/expire.tcl)
- [tests/unit/keyspace.tcl](tests/unit/keyspace.tcl)
- [tests/unit/other.tcl](tests/unit/other.tcl)

</details>



## Purpose and Scope

This page documents the Append-Only File (AOF) persistence mechanism in Redis. AOF provides durability by logging every write command received by the server to a persistent log. This page covers the Multi-Part AOF (MP-AOF) architecture introduced in Redis 7.0, the `fsync` durability policies, the background rewrite process, and the Redis 8.10 `BACKUP` command system which leverages the manifest system for node-side backup and restore.

The primary implementation resides in `src/aof.c` and `src/redis-check-aof.c`.

Sources: [src/aof.c:1-35](), [src/redis-check-aof.c:31-48]()

---

## AOF State Machine

The server tracks the AOF activation state in `server.aof_state`. The lifecycle is governed by constants defined in `src/server.h`:

| Constant | Value | Meaning |
|---|---|---|
| `AOF_OFF` | 0 | AOF is disabled. |
| `AOF_ON` | 1 | AOF is active; write commands are logged to the current INCR file. |
| `AOF_WAIT_REWRITE` | 2 | AOF is enabled but waiting for an ongoing rewrite to complete before switching to the new file set. |

The macro `isAOFLoadingContext()` checks if the current command execution context is a replay of an AOF file by checking if the `current_client` ID is `CLIENT_ID_AOF`.

**Diagram: AOF State Transition & Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Disabled State] -->|CONFIG SET appendonly yes| B[Active State]
        B -->|Background Rewrite Triggered| C[Wait Rewrite State]
        C -->|Rewrite Completed| B
    end

    subgraph "Code Entity Space"
        D[("server.aof_state = AOF_OFF")] -->|changeAofState| E[("server.aof_state = AOF_ON")]
        E -->|startAppendOnlyRewrite| F[("server.aof_state = AOF_WAIT_REWRITE")]
        F -->|backgroundRewriteDoneHandler| E
    end

    A --- D
    B --- E
    C --- F
```

Sources: [src/server.h:640-643](), [src/server.c:120-121](), [src/aof.c:30-45]()

---

## Multi-Part AOF Architecture

AOF is composed of multiple files managed via a **manifest** file (`.manifest`). This design allows for atomic transitions during rewrites and efficient management of history files.

### File Types
Component files are categorized into three types as defined in `src/aof.c`:

*   **BASE**: A snapshot of the dataset at the time of the last rewrite. It can be in RDB or AOF format.
*   **INCR**: Incremental files containing write commands executed since the last BASE file was created.
*   **HISTORY**: Files that were previously BASE or INCR but are no longer part of the current active set. These are eventually cleaned up.

### Manifest System
The manifest file tracks all components. Each entry in the manifest is serialized via `aofInfoFormat` and contains the filename, sequence number, and type.

```text
file appendonly.aof.1.base.aof seq 1 type b
file appendonly.aof.1.incr.aof seq 1 type i
file appendonly.aof.2.incr.aof seq 2 type i
```

### Data Structures

**`aofInfo`** — Represents a single AOF component file (`src/server.h`).
*   `file_name`: The name of the file on disk.
*   `file_seq`: A monotonically increasing sequence number.
*   `file_type`: `b` (BASE), `i` (INCR), or `h` (HISTORY).
*   `start_offset` / `end_offset`: Used by the `BACKUP` system to track the replication offset range covered by this file.

**`aofManifest`** — The global structure managing the AOF file set (`src/server.h`).
*   `base_aof_info`: Pointer to the current BASE file metadata.
*   `incr_aof_list`: A list of active INCR files.
*   `history_aof_list`: A list of files pending deletion.

**Diagram: AOF Manifest Entity Mapping**

```mermaid
classDiagram
    class "redisServer" {
        +int aof_state
        +sds aof_buf
        +int aof_fd
        +aofManifest *aof_manifest
    }
    class "aofManifest" {
        +aofInfo *base_aof_info
        +list *incr_aof_list
        +list *history_aof_list
        +aofManifestCreate()
        +aofManifestFree()
    }
    class "aofInfo" {
        +sds file_name
        +longlong file_seq
        +int file_type
        +longlong start_offset
        +longlong end_offset
        +aofInfoCreate()
    }
    "redisServer" o-- "aofManifest" : "server.aof_manifest"
    "aofManifest" *-- "aofInfo" : "base_aof_info"
    "aofManifest" o-- "aofInfo" : "lists (incr/history)"
```
Sources: [src/aof.c:49-114](), [src/aof.c:155-172](), [src/server.h:1340-1380]()

---

## Command Logging Pipeline

The logging process involves serializing commands into the AOF buffer and flushing that buffer to disk based on the configured policy.

1.  **Serialization**: When a write command is executed, `feedAppendOnlyFile` converts the command into RESP format.
2.  **Buffering**: The serialized data is appended to `server.aof_buf`.
3.  **Flushing**: The function `flushAppendOnlyFile` is called (typically before the event loop sleeps) to write `server.aof_buf` to the file descriptor `server.aof_fd`.

### fsync Policies
The `appendfsync` configuration (stored in `server.aof_fsync`) determines when `fsync(2)` is called:

| Policy | Enum Constant | Description |
|---|---|---|
| `no` | `AOF_FSYNC_NO` | No explicit fsync; let the OS handle it. |
| `always` | `AOF_FSYNC_ALWAYS` | `fsync` after every write. High durability, low performance. |
| `everysec` | `AOF_FSYNC_EVERYSEC` | `fsync` is performed in a background BIO thread every second. |

**Diagram: AOF Write and Fsync Data Flow**

```mermaid
sequenceDiagram
    participant MT as "Main Thread (server.c)"
    participant AB as "server.aof_buf (SDS)"
    participant FD as "server.aof_fd (OS File)"
    participant BIO as "BIO Thread (bio.c)"

    MT->>AB: "feedAppendOnlyFile(): sdscat RESP"
    Note over MT: "beforeSleep()"
    MT->>FD: "flushAppendOnlyFile(): write(2)"
    alt "AOF_FSYNC_EVERYSEC"
        MT->>BIO: "bioCreateBackgroundJob(BIO_AOF_FSYNC)"
        BIO->>FD: "fsync(2) synchronous"
    else "AOF_FSYNC_ALWAYS"
        MT->>FD: "fsync(2) synchronous"
    end
```
Sources: [src/aof.c:1-41](), [src/config.c:83-88](), [src/bio.c:19-25](), [src/server.c:87-90]()

---

## AOF Rewrite (Compaction)

As the AOF grows, it is compacted via a background rewrite process.

1.  **Fork**: The server forks a child process (`CHILD_TYPE_AOF`) via `rewriteAppendOnlyFileBackground`.
2.  **Child Process**: Executes `rewriteAppendOnlyFile`, which iterates through all databases and writes the current state of the keys to a new temporary BASE file.
3.  **Parent Process**: Continues to serve clients, appending new writes to a new temporary INCR file.
4.  **Completion**: Once the child finishes, the parent updates the manifest using `aofManifestFreeAndUpdate` to include the new BASE file and the new INCR file, while moving old files to the history list.

**Diagram: Rewrite & Manifest Update Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Trigger Background Rewrite] --> B[Child Process Writes BASE]
        B --> C[Parent Accumulates INCR Writes]
        C --> D[Rewrite Completed Notification]
        D --> E[Manifest Update & File Swap]
    end

    subgraph "Code Entity Space"
        F["rewriteAppendOnlyFileBackground()"] --> G["rewriteAppendOnlyFile()"]
        G --> H["server.aof_child_pid"]
        H --> I["backgroundRewriteDoneHandler()"]
        I --> J["aofManifestFreeAndUpdate()"]
    end

    A --- F
    B --- G
    C --- H
    D --- I
    E --- J
```

Sources: [src/aof.c:30-41](), [src/server.h:171-172](), [src/aof.c:300-450]()

---

## Redis 8.10 BACKUP System

Redis 8.10 introduces the `BACKUP` command system, which provides a native way to manage point-in-time backups on the node. This system utilizes the Multi-Part AOF infrastructure to ensure consistency.

### Command Operations
*   **`BACKUP START`**: Initiates a backup by triggering an AOF rewrite. It records the starting offset to establish a baseline.
*   **`BACKUP SEAL`**: Marks a backup as complete up to a specific replication offset.
*   **`BACKUP STATUS`**: Provides progress and state information.
*   **`BACKUP LIST`**: Queries the manifest for available backup sets.
*   **`BACKUP ABORT`**: Stops an active backup process.
*   **`BACKUP CLEANUP`**: Deletes files associated with old or aborted backups.

### Implementation Details
The backup system relies on the `start_offset` and `end_offset` fields in `aofInfo`. When a backup is "sealed," the manifest ensures that the set of BASE and INCR files covers a contiguous range of replication offsets.

**Diagram: BACKUP Command Flow**

```mermaid
graph TD
    A["Client"] -->|BACKUP START| B["Server: Trigger AOF Rewrite"]
    B --> C["Server: Parent continues serving, writes to new INCR"]
    B --> D["Server: Child creates new BASE file"]
    D --> E{Child finishes}
    E --> F["Server: Parent updates manifest, moves old files to HISTORY"]
    F -->|BACKUP SEAL| G["Server: Mark backup as complete, record end_offset"]
    A -->|BACKUP STATUS| H["Server: Report backup state"]
    A -->|BACKUP LIST| I["Server: List available backup sets from manifest"]
    A -->|BACKUP ABORT| J["Server: Stop ongoing backup, clean temp files"]
    A -->|BACKUP CLEANUP| K["Server: Delete HISTORY files"]
```
Sources: [src/aof.c:41-42](), [src/aof.c:86-87](), [src/aof.c:129-136](), [tests/integration/backup.tcl:54-102]()

---

## Loading and Recovery

On startup, Redis checks for the existence of an AOF manifest.

1.  **Manifest Loading**: `aofLoadManifestFromFile` reads the `.manifest` file and populates the `aofManifest` structure.
2.  **File Replay**: The server creates a "fake client" (with ID `CLIENT_ID_AOF`) to execute the commands stored in the files via `loadAppendOnlyFiles`.
3.  **Order of Execution**: The BASE file is loaded first, followed by all INCR files in the order defined by their sequence numbers in the manifest.
4.  **Error Handling**: The `redis-check-aof` utility can be used to verify and fix corrupted AOF files, including those with truncated commands or unfinished `MULTI` blocks. It can also truncate AOF files to a specific timestamp.
    *   If `aof-load-truncated` is `yes`, the server will attempt to load as much data as possible from a truncated AOF.
    *   If `aof-load-truncated` is `no`, the server will exit on encountering an unexpected end of file or bad format.

Sources: [src/aof.c:32-33](), [src/networking.c:122-140](), [src/server.c:120-121](), [src/redis-check-aof.c:38-42](), [src/redis-check-aof.c:138-165](), [src/redis-check-aof.c:176-200](), [tests/integration/aof.tcl:20-28](), [tests/integration/aof.tcl:30-37](), [tests/integration/aof.tcl:70-78](), [tests/integration/aof.tcl:83-92](), [tests/integration/aof.tcl:107-113](), [tests/integration/aof.tcl:127-135]()

---

# Page: Replication

# Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client_comp.c](src/client_comp.c)
- [src/client_comp.h](src/client_comp.h)
- [tests/helpers/bg_block_op.tcl](tests/helpers/bg_block_op.tcl)
- [tests/helpers/bg_complex_data.tcl](tests/helpers/bg_complex_data.tcl)
- [tests/integration/block-repl.tcl](tests/integration/block-repl.tcl)
- [tests/integration/iothread-client-types.tcl](tests/integration/iothread-client-types.tcl)
- [tests/integration/psync2-pingoff.tcl](tests/integration/psync2-pingoff.tcl)
- [tests/integration/psync2-reg.tcl](tests/integration/psync2-reg.tcl)
- [tests/integration/psync2.tcl](tests/integration/psync2.tcl)
- [tests/integration/replication-2.tcl](tests/integration/replication-2.tcl)
- [tests/integration/replication-3.tcl](tests/integration/replication-3.tcl)
- [tests/integration/replication-4.tcl](tests/integration/replication-4.tcl)
- [tests/integration/replication-buffer.tcl](tests/integration/replication-buffer.tcl)
- [tests/integration/replication-compression-reg.tcl](tests/integration/replication-compression-reg.tcl)
- [tests/integration/replication-psync.tcl](tests/integration/replication-psync.tcl)
- [tests/integration/replication-rdbchannel.tcl](tests/integration/replication-rdbchannel.tcl)
- [tests/unit/pause.tcl](tests/unit/pause.tcl)
- [tests/unit/wait.tcl](tests/unit/wait.tcl)

</details>



## Purpose and Scope

This document describes the asynchronous replication system in Redis 8.x, which enables data synchronization between master and replica instances. Replication provides high availability and read scalability by maintaining multiple copies of the dataset across different Redis instances.

Key features covered include the **PSYNC2** protocol, replication backlog management via the **Replication Buffer**, **Full vs. Partial Resynchronization**, **Diskless Replication**, and the **RDB Channel** for parallel synchronization.

Sources: [src/replication.c:17-27]()

---

## Architecture Overview

Redis replication follows a master-replica (primary-secondary) model:

- **Master**: The primary instance that accepts writes and propagates changes to replicas via `feedReplicationBuffer()`. [src/replication.c:547-606]()
- **Replica**: A secondary instance that receives and applies changes. It maintains a state machine tracked in `server.repl_state`. [src/server.h:1840-1840]()
- **Replication Stream**: The continuous flow of write commands formatted in RESP protocol. [src/replication.c:560-575]()
- **Replication Backlog**: A global circular-like buffer on the master storing recent data to enable partial resynchronization (PSYNC). [src/server.h:1506-1513]()

### System Entity Map

This diagram associates high-level replication concepts with their specific C structures and global variables within the `redisServer` and `client` entities.

```mermaid
graph TB
    subgraph "MasterGlobalState[struct redisServer]"
        MasterOffset["server.master_repl_offset<br/>(Global Offset Counter)"]
        ReplID["server.replid<br/>(Primary Run ID)"]
        ReplID2["server.replid2<br/>(Secondary/Failover ID)"]
        Backlog["server.repl_backlog<br/>(struct replBacklog)"]
        BufList["server.repl_buffer_blocks<br/>(list of replBufBlock)"]
    end
    
    subgraph "ReplicaClientState[struct client]"
        C_State["client.replstate<br/>(SLAVE_STATE_*)"]
        C_Off["client.reploff<br/>(Applied Offset)"]
        C_BufNode["client.ref_repl_buf_node<br/>(Pointer to Buffer Block)"]
        C_Capa["client.slave_capa<br/>(Capabilities: EOF, PSYNC2)"]
    end
    
    MasterOffset -->|"Propagated to"| C_Off
    BufList -->|"Referenced by"| C_BufNode
    Backlog -->|"Manages"| BufList
    ReplID -->|"Validated in"| PSYNC_Logic["masterTryPartialResynchronization()"]
```

Sources: [src/server.h:1492-1943](), [src/replication.c:1152-1152]()

---

## Replication Buffer and Backlog

### Replication Buffer Implementation

The replication buffer is shared among all replicas and the backlog. It is implemented as a linked list of `replBufBlock` structures. This design allows multiple replicas at different offsets to reference the same memory blocks, minimizing memory overhead. [src/server.h:1492-1500]()

- **Refcounting**: Each `replBufBlock` has a `refcount`. A block is only freed when both the backlog and all replicas have moved past it. [src/server.h:1492-1500]()
- **Indexing**: A `rax` tree (`blocks_index`) in the `replBacklog` structure maps replication offsets to specific buffer blocks for $O(\log N)$ lookups during PSYNC requests. [src/server.h:1509-1509]()

| Structure | Key Members | Role |
| :--- | :--- | :--- |
| `replBufBlock` | `refcount`, `repl_offset`, `size`, `used`, `buf[]` | Stores actual command data bytes. |
| `replBacklog` | `ref_repl_buf_node`, `blocks_index`, `histlen`, `offset` | Tracks the "window" of data available for partial sync. |

The replication buffer memory usage is tracked by `mem_total_replication_buffers`. When there are no replicas, the buffer will shrink. [tests/integration/replication-buffer.tcl:108-125]()

### Data Flow: Command Propagation

When a write command is executed, it is "fed" into the replication buffer via `feedReplicationBuffer()`. This function converts the command into the replication stream format and appends it to the global buffer.

```mermaid
sequenceDiagram
    participant S as "server.c (call)"
    participant R as "replication.c (feedReplicationBuffer)"
    participant B as "repl_buffer_blocks"
    participant L as "server.slaves (List)"

    S->>R: feedReplicationBuffer(argv, argc)
    R->>R: Format command into RESP protocol
    alt No space in tail block
        R->>B: Allocate new replBufBlock
    end
    R->>B: Append data to block->buf
    R->>R: Increment server.master_repl_offset
    loop For each replica in server.slaves
        R->>L: Update client.ref_repl_buf_node (if online)
        R->>L: Set CLIENT_PENDING_WRITE flag
    end
```

Sources: [src/replication.c:547-606](), [src/server.h:1492-1513]()

---

## PSYNC2 Protocol

The PSYNC2 protocol allows for partial resynchronization even after a replica is promoted to master or after a restart by using two replication IDs (`replid` and `replid2`).

### Key Logic: `masterTryPartialResynchronization`
This function evaluates whether a replica's request can be satisfied without a full RDB transfer. [src/replication.c:1152-1300]()

1. **ID Validation**: The replica's `replid` must match the master's `server.replid` OR `server.replid2`. In the case of `replid2`, the requested offset must be within the `server.second_replid_offset` range. [src/replication.c:1181-1204]()
2. **Backlog Check**: The requested `offset` must be present in the `server.repl_backlog`. If the offset is too old (already trimmed from the circular buffer) or too new, a full sync is triggered. [src/replication.c:1222-1244]()
3. **Response**: 
    - `+CONTINUE`: Partial sync granted. The master starts streaming from the requested offset. [src/replication.c:1270-1280]()
    - `+FULLRESYNC <runid> <offset>`: Partial sync denied. Full RDB transfer begins. [src/replication.c:1290-1299]()

The `repl-ping-replica-period` configuration can influence the replication stream by sending PINGs, which can affect the `master_repl_offset` and thus PSYNC behavior, especially in scenarios involving replica promotion or disconnections. [tests/integration/psync2-pingoff.tcl:17-17](), [tests/integration/psync2.tcl:121-121]()

Sources: [src/replication.c:1152-1300](), [src/replication.c:3214-3284]()

---

## Full Resynchronization and Diskless Replication

When a full resync is required, the master generates an RDB file. Redis 8.x supports two primary methods:

### 1. Disk-based Replication
The master saves the RDB to a file on disk using a background child process and then streams that file to replicas.
- **Function**: `rdbSaveBackground()` is called to fork a child. [src/rdb.c:1964-1964]()

### 2. Diskless Replication
The master child process writes the RDB directly to the replica sockets without touching the disk. [src/replication.c:892-971]()
- **Wait Delay**: `repl-diskless-sync-delay` allows the master to wait for more replicas to connect so it can perform one fork for multiple recipients. [src/replication.c:892-971]()
- **Implementation**: Uses `rdbSaveToSlavesSockets()` which iterates over replicas in `SLAVE_STATE_WAIT_BGSAVE_START`. [src/rdb.c:1741-1961]()
- **`repl-diskless-load`**: This replica configuration determines how the replica handles the RDB file received during diskless replication. Options include `disabled`, `swapdb`, and `flushdb`. `swapdb` attempts to load the RDB into a temporary database and then swap it with the main database, ensuring the main database is not affected if the load fails. [tests/integration/replication-psync.tcl:40-40]()

### RDB Channel for Full Sync
A specialized feature where the replica opens a second connection ("RDB Channel") specifically for the bulk transfer, while the "Main Channel" continues to receive the command stream. [src/replication.c:3540-3650]()

```mermaid
graph LR
    subgraph "Master[struct redisServer]"
        M_Main["Main Connection<br/>(Command Stream)"]
        M_RDB["RDB Channel Connection<br/>(Bulk Transfer)"]
    end
    
    subgraph "Replica[struct client]"
        R_Main["client.main_ch_client_id"]
        R_RDB["CLIENT_REPL_RDB_CHANNEL"]
    end
    
    M_Main <--> R_Main
    M_RDB <--> R_RDB
    
    R_RDB -->|"Signals Completion"| R_Main
    R_Main -->|"Applies Buffered Data"| DB[("kvstore (Local Store)")]
```

Sources: [src/replication.c:3540-3650](), [src/rdb.c:1741-1961]()

---

## Replica State Machine

The replica's lifecycle is managed in `syncWithMaster()`, which transitions through several states during the handshake with the master instance. [src/replication.c:3702-3871]()

| State | Constant | Description |
| :--- | :--- | :--- |
| **Connecting** | `REPL_STATE_CONNECTING` | Establishing TCP/TLS connection to master. |
| **Receive PING** | `REPL_STATE_RECEIVE_PING_REPLY` | Waiting for master to respond to initial PING. |
| **Send AUTH** | `REPL_STATE_RECEIVE_AUTH_REPLY` | Authenticating using `masterauth` password. |
| **Send Port/IP** | `REPL_STATE_RECEIVE_PORT_REPLY` | Informing master of the replica's listening port. |
| **Send PSYNC** | `REPL_STATE_SEND_PSYNC` | Requesting PSYNC with current ID and offset. |
| **Transfer** | `REPL_STATE_TRANSFER` | Receiving RDB bulk data from master. |
| **Connected** | `REPL_STATE_CONNECTED` | Handshake complete; replica is online. |

**Handshake Failure**: If any step fails, `cancelReplicationHandshake()` is called to clean up and potentially trigger a reconnection. [src/replication.c:3951-3979]()

The `min-slaves-to-write` and `min-slaves-max-lag` configurations on the master can make the master read-only if the number of connected and up-to-date replicas falls below a threshold. This ensures data consistency by preventing writes that might not be replicated. [tests/integration/replication-2.tcl:24-29](), [tests/integration/replication-4.tcl:73-85]()

Sources: [src/replication.c:3702-3871](), [src/server.h:557-621]()

---

## I/O Threading and Background Operations

In Redis 8.x, replication leverages both I/O threads for networking and BIO (Background I/O) for file operations.

### I/O Threading
Replicas can be handled by I/O threads to offload the overhead of sending the replication stream.
- **Main Thread**: Feeds the replication buffer and manages the backlog.
- **IO Threads**: Replicas with pending data are moved to I/O threads via `putReplicasInPendingClientsToIOThreads()`. [src/replication.c:112-154]()
- **Synchronization**: Atomic variables like `c->pending_read` and `c->pending_write` coordinate state between the main thread and I/O threads. [src/networking.c:138-140]()

### Background I/O (BIO)
The `bio.c` subsystem handles asynchronous tasks that might otherwise block the main thread during replication, such as closing RDB files or AOF fsyncs. [src/bio.c:4-13]()

- **BIO_CLOSE_FILE**: Used for deferred `close(2)` calls on RDB files after transfer. [src/bio.h:25-25]()
- **BIO_AOF_FSYNC**: Handles AOF synchronization to ensure persistence on the master does not block command propagation. [src/bio.h:26-26]()

```mermaid
graph TD
    subgraph "BIOSystem[bio.c]"
        Worker1["BIO_WORKER_CLOSE_FILE"]
        Worker2["BIO_WORKER_AOF_FSYNC"]
        Worker3["BIO_WORKER_LAZY_FREE"]
    end

    Main["Main Thread"] -->|"bioCreateCloseJob"| Worker1
    Main -->|"bioCreateFsyncJob"| Worker2
    Main -->|"bioCreateLazyFreeJob"| Worker3

    Worker1 -->|"Executes"| sys_close["close(fd)"]
    Worker2 -->|"Executes"| sys_fsync["fsync(fd)"]
```

Sources: [src/bio.c:47-80](), [src/bio.h:16-33](), [src/networking.c:1-150]()

---

# Page: Client Tools

# Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TLS.md](TLS.md)
- [src/Makefile](src/Makefile)
- [src/cli_common.c](src/cli_common.c)
- [src/cli_common.h](src/cli_common.h)
- [src/redis-benchmark.c](src/redis-benchmark.c)
- [src/redis-cli.c](src/redis-cli.c)
- [tests/integration/redis-benchmark.tcl](tests/integration/redis-benchmark.tcl)
- [tests/integration/redis-cli.tcl](tests/integration/redis-cli.tcl)
- [tests/unit/cluster/tls-peer-impersonation.tcl](tests/unit/cluster/tls-peer-impersonation.tcl)
- [tests/unit/tls.tcl](tests/unit/tls.tcl)
- [utils/gen-test-certs.sh](utils/gen-test-certs.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the command-line client tools shipped with Redis. Redis includes two primary C-based utilities for interacting with servers, managing clusters, and running performance benchmarks:

*   **`redis-cli`** — The standard command-line interface supporting interactive REPL sessions, batch execution, piping, and cluster management [`src/redis-cli.c:1-79`]().
*   **`redis-benchmark`** — A multi-threaded performance testing and load generation utility [`src/redis-benchmark.c:1-9`]().

Detailed technical documentation is structured into the following child pages:
*   For details on interactive modes, connection handling, dependencies like `linenoise` and `hiredis`, and latency tracking via `hdr_histogram`, see [Redis CLI and Benchmark Tools](#8.1).
*   For details on cluster creation, resharding, slot migration, and management utilities, see [Cluster Management Tools](#8.2).

Sources: `[src/redis-cli.c:1-79]()`, `[src/redis-benchmark.c:1-9]()`

## Tool Overview and Build Architecture

Redis client tools are compiled as part of the standard build workflow defined in `src/Makefile` [`src/Makefile:1-152`](). They rely heavily on bundled dependencies such as `hiredis`, `linenoise`, and `hdr_histogram` [`src/Makefile:40`]().

| Tool / Subcommand | Source File | Core Role | Key Dependencies & Subsystems |
| :--- | :--- | :--- | :--- |
| `redis-cli` | `[src/redis-cli.c]()` | Interactive REPL and scripting | `hiredis`, `linenoise`, `cli_common.c` [`[src/redis-cli.c:30-48]()`] |
| `redis-cli --cluster` | `[src/redis-cli.c]()` | Cluster administration & migration | `clusterManagerCommand`, Redis Cluster bus protocol [`[src/redis-cli.c:176-194]()`] |
| `redis-benchmark` | `[src/redis-benchmark.c]()` | Load testing and latency profiling | `aeEventLoop`, `hdr_histogram`, `pthread` [`[src/redis-benchmark.c:23-41]()`] |

Sources: `[src/redis-cli.c:30-48]()`, `[src/redis-benchmark.c:23-41]()`, `[src/Makefile:1-152]()`

## Client Tools Architecture

The following diagram bridges natural language descriptions of the client tool suite to specific code entities and source files within the codebase.

Title: Client Tools Code Entity Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["Interactive CLI"]
        BENCH["Benchmark Utility"]
        COMMON["Shared Utilities"]
    end

    subgraph "CodeEntitySpace"
        RCLI["redis-cli.c\n(redis-cli)"]
        RBENCH["redis-benchmark.c\n(redis-benchmark)"]
        CLI_COMMON["cli_common.c / cli_common.h\n(cliConnInfo, cliSSLconfig)"]
        HIREDIS["hiredis\n(redisContext, redisCommand)"]
        LINENOISE["linenoise.h\n(linenoise)"]
        HDRHIST["hdr_histogram.h\n(hdr_histogram)"]
    end

    CLI --> RCLI
    BENCH --> RBENCH
    RCLI --> CLI_COMMON
    RBENCH --> CLI_COMMON
    CLI_COMMON --> HIREDIS
    RCLI --> LINENOISE
    RCLI --> HDRHIST
    RBENCH --> HDRHIST
```

Sources: `[src/redis-cli.c:30-48]()`, `[src/redis-benchmark.c:23-41]()`, `[src/cli_common.h:1-104]()`

## Shared Infrastructure (`cli_common`)

Both `redis-cli` and `redis-benchmark` delegate connection setup, URI parsing, and TLS configuration to the common library implemented in `src/cli_common.c` and `src/cli_common.h` [`[src/cli_common.h:1-104]()`].

Title: CLI Common Data Structures and Functions

```mermaid
graph LR
    subgraph "DataStructures"
        INFO["cliConnInfo\n(hostip, hostport, input_dbnum, auth, user)"]
        SSL["cliSSLconfig\n(sni, cacert, cert, key, expected_peer_name)"]
    end

    subgraph "CodeFunctions"
        PARSE["parseRedisUri()\n(src/cli_common.h)"]
        SECURE["cliSecureConnection()\n(src/cli_common.c)"]
        WRITE["cliWriteConn()\n(src/cli_common.c)"]
    end

    PARSE -->|"Populates"| INFO
    SSL -->|"Configures"| SECURE
    INFO -->|"Supplies target"| WRITE
```

Key features provided by `cli_common`:
*   **URI Parsing**: `parseRedisUri()` parses standard connection strings into `cliConnInfo` structs [`[src/cli_common.h:93()`]].
*   **TLS Transport**: `cliSecureConnection()` configures OpenSSL contexts (`SSL_CTX`), client certificates, and peer verification parameters [`[src/cli_common.c:132-171()`]].

For complete details on child tool mechanics, see [Redis CLI and Benchmark Tools](#8.1).

Sources: `[src/cli_common.h:36-74]()`, `[src/cli_common.c:132-171]()`

## Summary of Child Pages

*   **Redis CLI and Benchmark Tools (#8.1)**: Covers `redis-cli` interactive REPL loop, line editing via `linenoise`, pipe/slave modes, `redis-benchmark` multi-threading model, and HdrHistogram latency tracking.
*   **Cluster Management Tools (#8.2)**: Covers `redis-cli --cluster` commands (create, check, fix, rebalance, reshard), atomic slot migration (ASM), and cluster setup helpers.

Sources: `[src/redis-cli.c:1-79]()`, `[src/redis-benchmark.c:1-9]()`

---

# Page: Redis CLI and Benchmark Tools

# Redis CLI and Benchmark Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TLS.md](TLS.md)
- [deps/hiredis/.travis.yml](deps/hiredis/.travis.yml)
- [deps/hiredis/Makefile](deps/hiredis/Makefile)
- [deps/hiredis/README.md](deps/hiredis/README.md)
- [deps/hiredis/async.c](deps/hiredis/async.c)
- [deps/hiredis/async.h](deps/hiredis/async.h)
- [deps/hiredis/fmacros.h](deps/hiredis/fmacros.h)
- [deps/hiredis/hiredis.c](deps/hiredis/hiredis.c)
- [deps/hiredis/hiredis.h](deps/hiredis/hiredis.h)
- [deps/hiredis/net.c](deps/hiredis/net.c)
- [deps/hiredis/net.h](deps/hiredis/net.h)
- [deps/hiredis/read.c](deps/hiredis/read.c)
- [deps/hiredis/read.h](deps/hiredis/read.h)
- [deps/hiredis/test.c](deps/hiredis/test.c)
- [deps/linenoise/.gitignore](deps/linenoise/.gitignore)
- [deps/linenoise/Makefile](deps/linenoise/Makefile)
- [deps/linenoise/README.markdown](deps/linenoise/README.markdown)
- [deps/linenoise/example.c](deps/linenoise/example.c)
- [deps/linenoise/linenoise.c](deps/linenoise/linenoise.c)
- [deps/linenoise/linenoise.h](deps/linenoise/linenoise.h)
- [src/Makefile](src/Makefile)
- [src/cli_common.c](src/cli_common.c)
- [src/cli_common.h](src/cli_common.h)
- [src/fmacros.h](src/fmacros.h)
- [src/redis-benchmark.c](src/redis-benchmark.c)
- [src/redis-cli.c](src/redis-cli.c)
- [tests/integration/redis-benchmark.tcl](tests/integration/redis-benchmark.tcl)
- [tests/integration/redis-cli.tcl](tests/integration/redis-cli.tcl)
- [tests/unit/cluster/tls-peer-impersonation.tcl](tests/unit/cluster/tls-peer-impersonation.tcl)
- [tests/unit/tls.tcl](tests/unit/tls.tcl)
- [utils/gen-test-certs.sh](utils/gen-test-certs.sh)

</details>



This document describes the Redis command-line interface (`redis-cli`) and performance benchmarking tool (`redis-benchmark`). These client tools provide interactive and automated ways to interact with Redis servers for administration, debugging, and performance testing.

---

## Overview

Redis provides two primary client tools:
- **redis-cli**: A versatile command-line interface implemented in `src/redis-cli.c` for executing Redis commands, supporting interactive REPL, scripting, monitoring, and data transfer. It relies on `hiredis` for protocol parsing and `linenoise` (`deps/linenoise/linenoise.c`) for interactive line editing [src/redis-cli.c:30-41]().
- **redis-benchmark**: A performance testing utility implemented in `src/redis-benchmark.c` for measuring server throughput and latency. It supports multi-threading (`benchmarkThread` [src/redis-benchmark.c:134-138]()), pipelining, and HdrHistogram-based latency tracking [src/redis-benchmark.c:99]().

Both tools share common connection and TLS infrastructure through `src/cli_common.c` and `src/cli_common.h` [src/redis-cli.c:45](), [src/redis-benchmark.c:40]().

Sources: [src/redis-cli.c:30-47](), [src/redis-benchmark.c:99](), [src/cli_common.c:1](), [src/cli_common.h:1]()

---

## Redis CLI Architecture

### Main Structure and Configuration

The `redis-cli` tool manages its operational state via global configuration structs and parses command-line arguments. Connection parameters, authentication, and database selection are encapsulated in structures shared or managed within `src/redis-cli.c`.

Title: "Redis CLI System Architecture"
```mermaid
graph TB
    subgraph "Entry Point"
        main["main() src/redis-cli.c"]
    end
    
    subgraph "Configuration & State"
        config["config structure src/redis-cli.c:61-108"]
        connInfo["cliConnInfo src/cli_common.h:66-72"]
        sslConfig["cliSSLconfig src/cli_common.h:36-62"]
    end
    
    subgraph "Operating Modes"
        interactive["Interactive REPL repl() src/redis-cli.c"]
        pipe["Pipe Mode pipeMode() src/redis-cli.c"]
        slave["Slave Mode slaveMode() src/redis-cli.c"]
    end
    
    subgraph "Connection & TLS"
        connect["cliConnect() src/redis-cli.c"]
        secure["cliSecureConnection() src/cli_common.c:132"]
        hiredis["redisContext deps/hiredis/hiredis.h"]
    end
    
    main --> config
    config --> connInfo
    config --> sslConfig
    config --> interactive
    config --> pipe
    config --> slave
    
    interactive --> connect
    pipe --> connect
    slave --> connect
    
    connect --> secure
    secure --> hiredis
```

Sources: [src/redis-cli.c:61-108](), [src/cli_common.h:36-72](), [src/cli_common.c:132-171]()

### Operating Modes

#### Interactive Mode

Interactive mode provides a Read-Eval-Print Loop (REPL) equipped with history, command hints, and tab completion. It uses `linenoise` (`deps/linenoise/linenoise.c`) for terminal input processing [src/redis-cli.c:41](). The `linenoiseState` struct [deps/linenoise/linenoise.c:155-167]() maintains the active line buffer, cursor position, and terminal dimensions.

Title: "Interactive REPL Data Flow"
```mermaid
graph LR
    subgraph "REPL Loop"
        prompt["cliRefreshPrompt() src/redis-cli.c"]
        read["linenoise() deps/linenoise/linenoise.c"]
        parse["cliParseCommand() src/redis-cli.c"]
        send["cliSendCommand() src/redis-cli.c"]
        reply["cliReadReply() src/redis-cli.c"]
    end
    
    subgraph "Line Editing & Features"
        linenoise_state["linenoiseState deps/linenoise/linenoise.c:155-167"]
        search["reverse-i-search deps/linenoise/linenoise.c:142-147"]
    end
    
    prompt --> read
    read --> parse
    parse --> send
    send --> reply
    reply --> prompt
    read --> linenoise_state
    read --> search
```

Sources: [deps/linenoise/linenoise.c:121-170](), [tests/integration/redis-cli.tcl:182-191]()

#### Pipe and Slave Modes

- **Pipe Mode (`--pipe`)**: Optimized for bulk data ingestion, pipe mode sends raw Redis protocol commands in non-blocking streams and periodically reads responses to ensure pipeline synchronization without stalling on individual replies [src/redis-cli.c:215]().
- **Slave Mode (`--replica` / `--slave`)**: Connects to a master instance, executes the replication handshake (`AUTH`, `REPLCONF`, `PSYNC`), and consumes the replication stream to monitor operations [src/redis-cli.c:214]().

Sources: [src/redis-cli.c:214-215]()

---

## Redis Benchmark Architecture

### Core Data Structures and Threading Model

The benchmarking tool (`src/redis-benchmark.c`) coordinates benchmarking workloads across multiple concurrent worker threads [src/redis-benchmark.c:93-94](). Each thread instantiates a `benchmarkThread` struct [src/redis-benchmark.c:134-138]() containing an independent `aeEventLoop` [src/redis-benchmark.c:137]() driving non-blocking network I/O through `hiredis` asynchronous contexts.

Title: "redis-benchmark Threading Architecture"
```mermaid
graph TB
    subgraph "Main Process"
        main["main() src/redis-benchmark.c"]
        config["struct config src/redis-benchmark.c:61-108"]
        spawn["createBenchmarkThread() src/redis-benchmark.c:169"]
    end
    
    subgraph "Worker Thread"
        thread["benchmarkThread struct src/redis-benchmark.c:134-138"]
        exec["execBenchmarkThread() src/redis-benchmark.c:172"]
        el["aeEventLoop src/redis-benchmark.c:137"]
    end
    
    subgraph "Metrics & Tracking"
        hist["latency_histogram hdr_histogram src/redis-benchmark.c:99"]
        counter["requests_finished atomic var src/redis-benchmark.c:71"]
    end
    
    main --> config
    config --> spawn
    spawn --> thread
    thread --> exec
    exec --> el
    el --> hist
    el --> counter
```

Sources: [src/redis-benchmark.c:61-138](), [src/redis-benchmark.c:169-172]()

### Latency Tracking and Histograms

`redis-benchmark` records request round-trip times with microsecond precision using `hdr_histogram` [src/redis-benchmark.c:49-50](). The global configuration tracks both an aggregate latency histogram (`config.latency_histogram`) and an interval histogram (`config.current_sec_latency_histogram`) [src/redis-benchmark.c:99-100]() to compute percentile distributions and report real-time throughput via `showThroughput()` [src/redis-benchmark.c:181-182]().

Sources: [src/redis-benchmark.c:49-52](), [src/redis-benchmark.c:99-100](), [src/redis-benchmark.c:181-182]()

---

## Common Utilities (`cli_common.c`)

Shared client helper functions are implemented in `src/cli_common.c` and declared in `src/cli_common.h` [src/cli_common.c:1](), [src/cli_common.h:1](). These utilities handle TLS security context initialization, peer name validation, and argument parsing.

- `cliSecureConnection()`: Configures `SSL_CTX` [src/cli_common.c:134](), loads CA certificates [src/cli_common.c:145](), client certificates [src/cli_common.c:157](), and validates expected peer names [src/cli_common.c:48]().
- `parseRedisUri()`: Parses connection URIs for both `redis-cli` and `redis-benchmark` [src/cli_common.h:93]().
- `readArgFromStdin()`: Reads input streams for `-x` or `-X` options into SDS buffers [src/cli_common.h:87]().

Title: "Common CLI Utility Integration"
```mermaid
graph LR
    subgraph "cli_common.c / cli_common.h"
        secure["cliSecureConnection() src/cli_common.c:132"]
        validate["cliValidateExpectedPeerNames() src/cli_common.c:48"]
        uri["parseRedisUri() src/cli_common.h:93"]
        stdin["readArgFromStdin() src/cli_common.h:87"]
    end
    
    cli["redis-cli.c"]
    bench["redis-benchmark.c"]
    
    cli --> secure
    cli --> validate
    cli --> uri
    cli --> stdin
    bench --> secure
    bench --> uri
```

Sources: [src/cli_common.c:48-171](), [src/cli_common.h:36-104]()

---

## Testing Infrastructure

- **redis-cli.tcl**: Located in `tests/integration/redis-cli.tcl`, this test suite uses Tcl to exercise interactive CLI features under simulated TTY conditions (`FAKETTY`) [tests/integration/redis-cli.tcl:106](), validating history search (`CTRL+R`) and command completion [tests/integration/redis-cli.tcl:182-191]().
- **redis-benchmark.tcl**: Located in `tests/integration/redis-benchmark.tcl`, this suite verifies benchmark execution modes, pipelining, multi-threading, and output formatting (ensuring no `NaN` or `Inf` values occur during fast execution) [tests/integration/redis-benchmark.tcl:137-144]().

Sources: [tests/integration/redis-cli.tcl:1-191](), [tests/integration/redis-benchmark.tcl:1-144]()

---

# Page: Cluster Management Tools

# Cluster Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/redis-trib.rb](src/redis-trib.rb)
- [tests/unit/cluster/cluster-bus-port-protected-mode.tcl](tests/unit/cluster/cluster-bus-port-protected-mode.tcl)
- [tests/unit/cluster/cluster-bus-tls.tcl](tests/unit/cluster/cluster-bus-tls.tcl)
- [utils/create-cluster/README](utils/create-cluster/README)
- [utils/create-cluster/create-cluster](utils/create-cluster/create-cluster)
- [utils/install_server.sh](utils/install_server.sh)
- [utils/redis_init_script.tpl](utils/redis_init_script.tpl)

</details>



## Purpose and Scope

This document describes the technical implementation and usage of tools for managing Redis Cluster deployments and single-node server instances. It focuses on the `redis-cli --cluster` interface, which provides high-level orchestration for cluster creation, resharding, and node management, the transition from the legacy `redis-trib.rb` migration path, the `create-cluster` development helper, and the `install_server.sh` production service installer script.

Sources: [src/redis-trib.rb:1-129](), [utils/install_server.sh:1-49](), [utils/create-cluster/README:1-27]()

---

## Historical Context: redis-trib.rb to redis-cli Migration

### The Deprecated redis-trib.rb Tool

Prior to Redis 5.0, cluster management was handled by a Ruby script called `redis-trib.rb`. This script implemented complex orchestration logic for multi-node cluster coordination.

**Legacy Commands and Configuration**
The script recognized a fixed set of administrative operations:
`create`, `check`, `info`, `fix`, `reshard`, `rebalance`, `add-node`, `del-node`, `set-timeout`, `call`, `import`, and `help` [src/redis-trib.rb:32-33](). It enforced strict parameter checking via `ALLOWED_OPTIONS`, mapping commands to required flags such as `--replicas` for `create` or `--from`/`--to` for `reshard` [src/redis-trib.rb:35-42]().

### Migration to redis-cli --cluster

In modern Redis versions, all logic from `redis-trib.rb` has been rewritten in C and integrated directly into `redis-cli`. Invoking `redis-trib.rb` displays a deprecation warning and prints the equivalent `redis-cli --cluster` command invocation [src/redis-trib.rb:107-116]().

```ruby
# Example deprecation output shim in src/redis-trib.rb
puts "WARNING: redis-trib.rb is not longer available!".yellow
puts "You should use #{'redis-cli'.bold} instead."
```
[src/redis-trib.rb:107-108]()

The subcommand namespace maps directly:
- `redis-trib.rb create` $\rightarrow$ `redis-cli --cluster create`
- `redis-trib.rb reshard` $\rightarrow$ `redis-cli --cluster reshard`

Sources: [src/redis-trib.rb:1-129]()

---

## Implementation of Cluster Manager in redis-cli

The cluster management logic within `redis-cli` relies on the `clusterManagerCommand` data structure and network helper APIs.

### Data Structures and Configuration

The CLI manages state through `clusterManagerCommand`, tracking slot ranges, replica counts, timeout thresholds, and execution flags [src/redis-cli.c:176-196](). Key constants define operational boundaries:
- `CLUSTER_MANAGER_SLOTS`: `16384` total hash slots [src/redis-cli.c:66]().
- `CLUSTER_MANAGER_MIGRATE_TIMEOUT`: `60000` ms migration timeout [src/redis-cli.c:68]().
- `CLUSTER_MANAGER_MIGRATE_PIPELINE`: `10` keys per pipeline batch [src/redis-cli.c:70]().
- `CLUSTER_MANAGER_ASM_MIGRATE_TIMEOUT`: `3600000` ms (60 minutes) for Atomic Slot Migration [src/redis-cli.c:69]().
- `CLUSTER_MANAGER_ASM_MIN_VERSION`: `"8.4.0"` minimum server version required for ASM [src/redis-cli.c:73]().

Execution flags like `CLUSTER_MANAGER_CMD_FLAG_FIX`, `CLUSTER_MANAGER_CMD_FLAG_SLAVE`, and `CLUSTER_MANAGER_CMD_FLAG_YES` dictate error-handling and interactive confirmation behaviors [src/redis-cli.c:109-123]().

### Node Interaction and Orchestration

The CLI wraps network calls using the `CLUSTER_MANAGER_COMMAND` macro over `redisContext` structures [src/redis-cli.c:81-82](). Logging is centralized through `clusterManagerLog`, supporting severities such as `INFO`, `WARN`, `ERR`, and `SUCCESS` [src/redis-cli.c:90-101]().

Title: CLI Cluster Management Architecture
```mermaid
graph TD
    subgraph "CLI_Orchestrator_src/redis-cli.c"
        CMC["clusterManagerCommand"]
        CREATE_CMD["createClusterManagerCommand()"]
        LOG_FUNC["clusterManagerLog()"]
        CM_FLAGS["CLUSTER_MANAGER_CMD_FLAG_*"]
    end

    subgraph "Node_Communication_src/cli_common.c"
        RC["redisContext"]
        CM_CALL["CLUSTER_MANAGER_COMMAND()"]
        SEC_CON["cliSecureConnection()"]
    end

    CREATE_CMD --> CMC
    CMC --> CM_FLAGS
    CMC --> CM_CALL
    SEC_CON --> RC
    CM_CALL -->|"Send Command"| RC
    RC -->|"Return Reply"| LOG_FUNC
```
Sources: [src/redis-cli.c:66-198](), [src/cli_common.h:23-42](), [src/cli_common.c:39-117]()

---

## Development and Deployment Automation Tools

### The create-cluster Script

The `utils/create-cluster/create-cluster` Bash script automates the creation and management of multi-node local test clusters [utils/create-cluster/create-cluster:1-143]().

| Command | Action | Implementation File Reference |
| :--- | :--- | :--- |
| `start` | Launches instances with `--cluster-enabled yes`. | [utils/create-cluster/create-cluster:26-34]() |
| `create` | Invokes `redis-cli --cluster create`. | [utils/create-cluster/create-cluster:36-49]() |
| `stop` | Sends `shutdown nosave` to all nodes. | [utils/create-cluster/create-cluster:51-59]() |
| `restart` | Restops and restarts cluster nodes. | [utils/create-cluster/create-cluster:61-76]() |
| `watch` | Loops over `CLUSTER NODES` inspection. | [utils/create-cluster/create-cluster:78-88]() |
| `clean` | Deletes data files, logs, and config nodes. | [utils/create-cluster/create-cluster:113-124]() |

To support loopback testing without authentication, `create-cluster` sets `cluster-bus-port-protected-mode no` [utils/create-cluster/create-cluster:15](), [utils/create-cluster/create-cluster:34]().

Sources: [utils/create-cluster/create-cluster:1-146](), [utils/create-cluster/README:1-27]()

### The install_server.sh Service Installer

For production or persistent single-node host deployments, `utils/install_server.sh` provides an interactive or environment-driven installation utility for Debian and Ubuntu environments lacking systemd integration [utils/install_server.sh:28-48]().

**Workflow of `install_server.sh`:**
1. **Environment Validation**: Validates root privileges (`id -u == 0`) and ensures systemd is not the primary PID 1 process [utils/install_server.sh:70-83]().
2. **Parameter Gathering**: Prompts for or reads environment overrides (`REDIS_PORT`, `REDIS_CONFIG_FILE`, `REDIS_LOG_FILE`, `REDIS_DATA_DIR`, `REDIS_EXECUTABLE`) [utils/install_server.sh:86-142]().
3. **Directory Provisioning**: Creates target paths for configs, logs, and data directories [utils/install_server.sh:163-165]().
4. **Configuration Generation**: Derives an instance configuration file from `redis.conf` using `sed` substitution [utils/install_server.sh:167-190]().
5. **Init Script Deployment**: Generates an `/etc/init.d/redis_<port>` control script using the template `utils/redis_init_script.tpl` [utils/install_server.sh:170-171]().

Title: Service Initialization Deployment Flow
```mermaid
graph TD
    subgraph "Installer_Script_utils/install_server.sh"
        CHECK["Check Root & PID 1"]
        PROMPT["Read Environment Variables / Prompts"]
        GEN_CONF["Generate Conf via sed (redis.conf)"]
        GEN_INIT["Render /etc/init.d Script (redis_init_script.tpl)"]
    end

    subgraph "Generated Artifacts"
        CONF_FILE["/etc/redis/PORT.conf"]
        INIT_SCRIPT["/etc/init.d/redis_PORT"]
        DATA_DIR["/var/lib/redis/PORT"]
    end

    CHECK --> PROMPT
    PROMPT --> GEN_CONF
    PROMPT --> GEN_INIT
    GEN_CONF --> CONF_FILE
    GEN_CONF --> DATA_DIR
    GEN_INIT --> INIT_SCRIPT
```
Sources: [utils/install_server.sh:1-192](), [utils/redis_init_script.tpl:1-44]()

---

## Cluster Resharding and Slot Migration Mechanics

Resharding distributes slot ownership between master nodes via the `MIGRATE` command or atomic migration primitives [src/redis-cli.c:72-73]().

Title: Slot Migration Process
```mermaid
graph LR
    subgraph "Source_Node"
        SN["redis-server_MIGRATING"]
    end

    subgraph "Destination_Node"
        DN["redis-server_IMPORTING"]
    end

    subgraph "CLI_Logic_src/redis-cli.c"
        MIG_OP["clusterManagerMigrateSlots()"]
        CMD_FLAGS["CLUSTER_MANAGER_CMD_FLAG_COPY/REPLACE"]
    end

    MIG_OP -->|"1. CLUSTER SETSLOT MIGRATING"| SN
    MIG_OP -->|"2. CLUSTER SETSLOT IMPORTING"| DN
    MIG_OP -->|"3. MIGRATE Keys"| SN
    SN -- "DUMP / RESTORE" --> DN
    MIG_OP -->|"4. CLUSTER SETSLOT NODE"| SN
    MIG_OP -->|"5. CLUSTER SETSLOT NODE"| DN
```

Migration operations incorporate flags such as `CLUSTER_MANAGER_CMD_FLAG_REPLACE` and `CLUSTER_MANAGER_CMD_FLAG_COPY` to manage key conflicts during cross-node transport [src/redis-cli.c:115-116]().

Sources: [src/redis-cli.c:66-130](), [tests/unit/cluster/cli.tcl:58-62]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile.noble](docker/Dockerfile.noble)
- [modules/MODULES.md](modules/MODULES.md)
- [modules/Makefile](modules/Makefile)
- [modules/README.md](modules/README.md)
- [modules/common.mk](modules/common.mk)
- [modules/docker-install-bundled-module-deps.sh](modules/docker-install-bundled-module-deps.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/run.sh](scripts/run.sh)
- [scripts/test.sh](scripts/test.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [tests/assets/default.conf](tests/assets/default.conf)
- [tests/instances.tcl](tests/instances.tcl)
- [tests/integration/rdb.tcl](tests/integration/rdb.tcl)
- [tests/integration/replication.tcl](tests/integration/replication.tcl)
- [tests/sentinel/run.tcl](tests/sentinel/run.tcl)
- [tests/support/server.tcl](tests/support/server.tcl)
- [tests/support/test.tcl](tests/support/test.tcl)
- [tests/support/util.tcl](tests/support/util.tcl)
- [tests/test_helper.tcl](tests/test_helper.tcl)

</details>



This page provides an orientation to the Redis build system, testing infrastructure, and internal utility libraries. It covers how Redis is compiled, how its test suite is structured and executed, and what general-purpose utilities are available to the rest of the codebase.

For details on specific subsystems, see the child pages:
- [Build System and Dependencies](#9.1) — Explain the Makefile hierarchy, deps/ (lua, hiredis, jemalloc, croaring, fpconv, hdr_histogram, tre, xxhash), compilation flags, feature detection in config.h, modules/ build system, scripts/ helpers, Docker, CI workflows, and release tooling.
- [Testing Framework](#9.2) — Document the Tcl-based test framework, `tests/test_helper.tcl` client-server model, test organization, module test harness, and integration/unit test patterns.
- [Utility Functions](#9.3) — Explain `util.c` helpers, latency monitoring (`latency.c`, `sparkline.c`), slow log, hotkeys tracking (`CHK`/`CuckooHeavyKeeper`), `INFO`/keysizes introspection, `logreqres`, `memtest`/`LZF`, localtime, and the `LOLWUT` easter egg.

---

## Build System

Redis uses a multi-level `make` structure. The root `Makefile` delegates targets to `src/Makefile` and orchestrates bundled modules via `modules/manifest.mk` [Makefile:1-26](). Build execution is largely delegated to shell helper scripts under `scripts/` (such as `scripts/build.sh`, `scripts/deploy.sh`, and `scripts/run.sh`) to maintain clean separation between makefile orchestration and build logic [Makefile:113-147]().

Bundled dependencies in `deps/` (including `lua`, `hiredis`, `jemalloc`, and `hdr_histogram`) are compiled statically or linked directly to ensure reproducibility and optimal performance across different host environments.

For complete details on compilation flags, configuration header detection, and module packaging, see [Build System and Dependencies](#9.1).

Title: Redis Build Orchestration
```mermaid
graph TD
    subgraph "Make Entry Points (Makefile)"
        RootMake["Makefile"]
        SrcMake["src/Makefile"]
        ModMake["modules/manifest.mk"]
    end

    subgraph "Build Scripts (scripts/)"
        BuildSh["scripts/build.sh"]
        DeploySh["scripts/deploy.sh"]
        RunSh["scripts/run.sh"]
    end

    subgraph "Target Binaries"
        RedisServer["redis-server"]
        RedisCLI["redis-cli"]
        ModuleSO["module.so"]
    end

    RootMake -->|"make build"| BuildSh
    BuildSh -->|"compiles core"| SrcMake
    BuildSh -->|"compiles modules"| ModMake
    SrcMake --> RedisServer
    SrcMake --> RedisCLI
    ModMake --> ModuleSO

    RootMake -->|"make deploy"| DeploySh
    DeploySh --> RedisServer
    DeploySh --> ModuleSO

    RootMake -->|"make run"| RunSh
    RunSh --> RedisServer
```
Sources: [Makefile:1-148](), [modules/Makefile:1-95](), [scripts/build.sh:1-108]()

---

## Testing Framework

Redis features an extensive integration test suite written in Tcl. The infrastructure coordinates multiple background `redis-server` instances and executes test scripts in parallel using a client-server worker model defined in `tests/test_helper.tcl` [tests/test_helper.tcl:95-113]().

- **Orchestration**: `tests/test_helper.tcl` discovers test files across `tests/unit/`, `tests/integration/`, and `tests/cluster/` [tests/test_helper.tcl:30-44]().
- **Server Lifecycle**: `tests/support/server.tcl` implements `start_server` and `kill_server` to manage isolated server instances per test block [tests/support/server.tcl:59-153]().
- **Assertions**: `tests/support/test.tcl` provides validation primitives like `assert_equal`, `assert_match`, and `wait_for_condition` [tests/support/test.tcl:13-146]().

For details on test harnesses, module testing, and debugging flaky tests, see [Testing Framework](#9.2).

Title: Test Framework Interaction
```mermaid
sequenceDiagram
    participant Helper as "tests/test_helper.tcl"
    participant SrvSupport as "tests/support/server.tcl"
    participant RS as "redis-server"
    participant TestScript as "tests/integration/replication.tcl"

    Helper->>SrvSupport: "start_server"
    SrvSupport->>RS: "exec redis-server config.conf"
    SrvSupport->>RS: "ping_server_with_timeout"
    RS-->>SrvSupport: "PONG"
    Helper->>TestScript: "execute_test_file"
    TestScript->>RS: "SLAVEOF master_host master_port"
    TestScript->>RS: "wait_for_condition {status == up}"
    RS-->>TestScript: "OK"
    TestScript->>Helper: "send_data_packet done"
    Helper->>SrvSupport: "kill_server"
    SrvSupport->>RS: "kill -SIGTERM"
```
Sources: [tests/test_helper.tcl:1-124](), [tests/support/server.tcl:1-210](), [tests/support/test.tcl:1-150](), [tests/integration/replication.tcl:1-50]()

---

## Utility Functions

The Redis codebase incorporates a robust set of internal utility libraries and helper modules to support monitoring, memory tracking, and data processing:
- **String and Memory Helpers (`util.c`, `zmalloc.c`)**: Low-level safe string conversions, formatting, and jemalloc wrapper metrics.
- **Latency Monitoring (`latency.c`, `sparkline.c`)**: Tracks command execution latency spikes and renders terminal sparkline graphs.
- **Diagnostics**: Slow logs, hotkeys tracking (`CuckooHeavyKeeper`), and `INFO` keyspace introspection.

For details on these diagnostic and utility systems, see [Utility Functions](#9.3).

Sources: [tests/support/util.tcl:1-100]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/external.yml](.github/workflows/external.yml)
- [.github/workflows/post-release-automation.yml](.github/workflows/post-release-automation.yml)
- [.github/workflows/reply-schemas-linter.yml](.github/workflows/reply-schemas-linter.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [REDISCONTRIBUTIONS.txt](REDISCONTRIBUTIONS.txt)
- [SECURITY.md](SECURITY.md)
- [codecov.yml](codecov.yml)
- [deps/Makefile](deps/Makefile)
- [deps/README.md](deps/README.md)
- [deps/hdr_histogram/LICENSE.txt](deps/hdr_histogram/LICENSE.txt)
- [deps/hdr_histogram/Makefile](deps/hdr_histogram/Makefile)
- [deps/hdr_histogram/README.md](deps/hdr_histogram/README.md)
- [deps/hdr_histogram/hdr_histogram.c](deps/hdr_histogram/hdr_histogram.c)
- [deps/hdr_histogram/hdr_histogram.h](deps/hdr_histogram/hdr_histogram.h)
- [deps/jemalloc/ChangeLog](deps/jemalloc/ChangeLog)
- [deps/jemalloc/Makefile.in](deps/jemalloc/Makefile.in)
- [deps/jemalloc/VERSION](deps/jemalloc/VERSION)
- [deps/jemalloc/configure](deps/jemalloc/configure)
- [deps/jemalloc/doc/jemalloc.xml.in](deps/jemalloc/doc/jemalloc.xml.in)
- [deps/jemalloc/test/integration/cpp/basic.cpp](deps/jemalloc/test/integration/cpp/basic.cpp)
- [docker/Dockerfile.noble](docker/Dockerfile.noble)
- [modules/MODULES.md](modules/MODULES.md)
- [modules/Makefile](modules/Makefile)
- [modules/README.md](modules/README.md)
- [modules/common.mk](modules/common.mk)
- [modules/docker-install-bundled-module-deps.sh](modules/docker-install-bundled-module-deps.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/run.sh](scripts/run.sh)
- [scripts/test.sh](scripts/test.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [src/asciilogo.h](src/asciilogo.h)
- [src/commands/README.md](src/commands/README.md)
- [src/commands/hotkeys-help.json](src/commands/hotkeys-help.json)
- [tests/modules/infotest.c](tests/modules/infotest.c)
- [tests/unit/moduleapi/infotest.tcl](tests/unit/moduleapi/infotest.tcl)
- [utils/releasetools/01_create_tarball.sh](utils/releasetools/01_create_tarball.sh)
- [utils/releasetools/02_upload_tarball.sh](utils/releasetools/02_upload_tarball.sh)
- [utils/releasetools/03_test_release.sh](utils/releasetools/03_test_release.sh)
- [utils/releasetools/04_release_hash.sh](utils/releasetools/04_release_hash.sh)
- [utils/whatisdoing.sh](utils/whatisdoing.sh)

</details>



This page details the compilation pipeline of Redis: the multi-level `Makefile` hierarchy, compile-time flags and feature detection mechanisms, embedded third-party dependency libraries vendored in `deps/`, the bundled extensions build system in `modules/`, automation scripts in `scripts/`, containerization setups, CI workflows, and release tooling.

---

## Makefile Hierarchy

Redis uses a multi-level `make` orchestration structure where the top-level `Makefile` delegates build, clean, test, and deployment goals to specialized sub-makefiles and helper scripts [Makefile:1-148](). 

The top-level `Makefile` includes `modules/manifest.mk` [Makefile:26]() to parse bundled modules defined in `modules/modules.yaml` [modules/Makefile:2-6](). Recursive sub-makes or script wrappers ensure consistent environment variables like `$(MAKE)` are propagated [Makefile:3-10]().

### Makefile Dispatch and Code Entities

```mermaid
graph TD
    Top["Top-Level Makefile <br/>[Makefile:1-148]()"] -->|make build| BuildScript["scripts/build.sh <br/>[Makefile:114-115]()"]
    Top -->|make clean| CleanScript["scripts/clean.sh <br/>[Makefile:104-105]()"]
    Top -->|make deploy| DeployScript["scripts/deploy.sh <br/>[Makefile:128-131]()"]
    BuildScript --> CoreMakefile["Redis Core Makefile <br/>[src/Makefile:1-150]()"]
    BuildScript --> ModMakefile["Modules Makefile <br/>[modules/Makefile:1-95]()"]
    CoreMakefile --> DepMakefile["Dependency Makefile <br/>[deps/Makefile:1-165]()"]
    ModMakefile --> CommonMk["Common Module MK <br/>[modules/common.mk]()"]
    DepMakefile --> LuaDep["deps/lua/ <br/>[deps/Makefile:147-151]()"]
    DepMakefile --> JemallocDep["deps/jemalloc/ <br/>[deps/Makefile:160-165]()"]
    DepMakefile --> HiredisDep["deps/hiredis/ <br/>[deps/Makefile:75-78]()"]
```

Sources: [Makefile:1-148](), [src/Makefile:1-150](), [modules/Makefile:1-95](), [deps/Makefile:1-165]()

---

## Embedded Dependency Libraries (`deps/`)

All third-party libraries required by Redis and its companion tools are vendored under `deps/` [deps/README.md:1-2](). They are built via `deps/Makefile` [deps/Makefile:1-165]() to guarantee version locking and specific compilation patches.

| Library | Directory | Purpose & Modifications |
|---|---|---|
| `hiredis` | `deps/hiredis/` | Official C client library used by `redis-cli`, `redis-benchmark`, and Sentinel. Prefixes SDS identifiers with `hi` to prevent collisions [deps/README.md:5-6,67](). |
| `linenoise` | `deps/linenoise/` | Self-contained command-line editing and history library for `redis-cli` [deps/README.md:6](). |
| `lua` | `deps/lua/` | Lua 5.1 engine with embedded libraries (`cjson`, `struct`, `cmsgpack`, `bit`) and security hardening (bytecode execution disabled via `ldo.c` modification) [deps/README.md:7,83-99](). |
| `hdr_histogram` | `deps/hdr_histogram/` | High Dynamic Range Histogram for per-command latency tracking [deps/README.md:8,101-105](). |
| `jemalloc` | `deps/jemalloc/` | Default memory allocator on Linux. Configured with quantum 3 (`--with-lg-quantum=3`) for optimized Redis data structure sizing and modified with `JEMALLOC_FRAG_HINT` for active defragmentation [deps/README.md:4,19-34](). |
| `croaring` | `deps/croaring/` | C implementation of Roaring Bitmaps used by native Redis bitmap encodings [deps/README.md:9-11](). |
| `fpconv` | `deps/fpconv/` | Fast double-to-string conversion utility [deps/Makefile:93-97](). |
| `tre` | `deps/tre/` | Lightweight POSIX-compliant regular expression library [deps/Makefile:99-103](). |
| `xxhash` | `deps/xxhash/` | Extremely fast non-cryptographic hash algorithm [deps/README.md](). |

Sources: [deps/Makefile:1-165](), [deps/README.md:1-131]()

---

## Compilation Flags and Feature Detection

The build system inspects the host environment and user-supplied parameters to construct `FINAL_CFLAGS` and `FINAL_LDFLAGS` [src/Makefile:1-150]().

### Allocator and Sanitizer Configuration
- **`MALLOC`**: Defaults to `jemalloc` on Linux [src/README] (`MALLOC=jemalloc`), but can be overridden to `libc` or `tcmalloc` [src/Makefile:82-103]().
- **`SANITIZER`**: Supports LLVM/GCC instrumentation flags:
  - `address` (ASan): Detects memory corruption; automatically forces `MALLOC=libc` [src/Makefile:111]().
  - `memory` (MSan): Detects uninitialized memory reads (requires `CC=clang`) [deps/Makefile:23-29]().
  - `thread` (TSan): Detects data races [src/Makefile:120]().

### Feature Detection and `config.h`
The build system tests for C11 `_Atomic` support, setting `-std=gnu11` or falling back to `-std=c99` (which disables Vector Sets via `SKIP_VEC_SETS=yes`) [src/Makefile:66-69](). Results are written into `src/config.h`, which configures platform feature macros such as `HAVE_EPOLL`, `HAVE_BACKTRACE`, and TLS support.

### System-to-Code Entity Mapping

```mermaid
graph TD
    BuildFlags["User Flags: MALLOC=jemalloc, SANITIZER=address <br/>[src/Makefile:80-120]()"] --> CompileCore["src/redis-server <br/>[src/Makefile:1-150]()"]
    CompileCore --> ConfigHeader["src/config.h <br/>[Feature Macros: HAVE_EPOLL]"]
    CompileCore --> JemallocLib["deps/jemalloc/lib/libjemalloc.a <br/>[deps/Makefile:160-165]()"]
    CompileCore --> LuaEngine["deps/lua/src/liblua.a <br/>[deps/Makefile:147-151]()"]
```

Sources: [src/Makefile:1-150](), [deps/Makefile:23-165]()

---

## Bundled Modules Build System (`modules/`)

Redis bundles major database extensions (RediSearch, RedisJSON, RedisTimeSeries, and RedisBloom) inside the source tree.

### Manifest and Orchestration
- **`modules/modules.yaml`**: The single source of truth defining repository URLs, versions, and target paths for bundled modules [modules/Makefile:2-6]().
- **`make modules-update`**: Clones or updates module sources based on the manifest [.gitignore:47-52]().
- **`make bootstrap`**: Installs build prerequisites including the Rust toolchain [modules/Makefile:32,46]().

### Standalone Rust Toolchain Installer
Several modules (e.g., RedisJSON) require Rust. `modules/Makefile` implements an automated standalone installer that inspects the host architecture (`x86_64` or `aarch64`) and libc type (`gnu` or `musl`) to download, verify SHA256 checksums, and install the correct pinned Rust toolchain (`1.94.0`) [modules/Makefile:51-82]().

Sources: [modules/Makefile:1-95](), [.gitignore:47-55]()

---

## Build and Utility Scripts (`scripts/`)

The `scripts/` directory provides orchestration primitives invoked by the top-level `Makefile`:

- **`scripts/build.sh`**: Compiles Redis core binaries and iterates through enabled modules [Makefile:114-115]().
- **`scripts/deploy.sh`**: Installs binaries to `$(PREFIX)/bin` and module shared libraries to `$(PREFIX)/lib/redis/modules`, rewriting `loadmodule` directives in `redis-full.conf` [Makefile:128-131]().
- **`scripts/uninstall.sh`**: Removes installed binaries and module `.so` files [Makefile:140-143]().
- **`scripts/run.sh`**: Launches local server instances with specified flags [Makefile:146-147]().
- **`scripts/clean.sh`**: Purges intermediate object files across core and modules [Makefile:104-105]().

Sources: [Makefile:104-147](), [scripts/build.sh](), [scripts/deploy.sh](), [scripts/uninstall.sh](), [scripts/run.sh](), [scripts/clean.sh]()

---

## Containerization and Docker Support

Redis provides container build configurations:
- **`docker/Dockerfile.noble`**: Builds Redis and bundled modules on a Debian Noble container base.
- **`modules/docker-install-bundled-module-deps.sh`**: Installs system dependencies required for compiling Rust and C modules inside containers.
- **`.dockerignore`**: Excludes build caches, object files, and local test logs from the Docker build context [.dockerignore:1-10]().

Sources: [docker/Dockerfile.noble](), [modules/docker-install-bundled-module-deps.sh](), [.dockerignore:1-10]()

---

## CI Workflows

Continuous integration is driven by GitHub Actions workflows located in `.github/workflows/`:

- **`ci.yml`**: Triggers on every push and pull request [.github/workflows/ci.yml:3](). Executes jobs such as `test-ubuntu-latest` (compiling with `-Werror` and `BUILD_TLS=yes`), `test-sanitizer-address` (`SANITIZER=address`), and cross-environment compilation jobs (`build-debian-old`, `build-32bit`, `build-libc-malloc`, `build-centos-jemalloc`) [.github/workflows/ci.yml:11-105]().
- **`daily.yml`**: Scheduled cron workflow testing Valgrind, sanitizers, TLS, FreeBSD, macOS, Alpine, 32-bit, and ARM targets [.github/workflows/daily.yml:1-158]().
- **`external.yml`**: Executes external server testing suites against standalone, cluster, and no-debug server instances [.github/workflows/external.yml:1-89]().
- **`codecov.yml`**: Uploads test coverage reports to Codecov [.github/workflows/codecov.yml:1-36]().

Sources: [.github/workflows/ci.yml:1-105](), [.github/workflows/daily.yml:1-158](), [.github/workflows/external.yml:1-89](), [.github/workflows/codecov.yml:1-36]()

---

## Release Tooling

Release automation scripts reside in `utils/releasetools/` and `.github/workflows/post-release-automation.yml`:
- **`01_create_tarball.sh`**: Generates full source distribution tarballs including bundled modules.
- **`02_upload_tarball.sh`**: Uploads tarballs to distribution endpoints.
- **`03_test_release.sh`**: Performs clean-room compilation and testing of release tarballs.
- **`04_release_hash.sh`**: Computes SHA256 hashes and updates release hash registries.
- **`post-release-automation.yml`**: GitHub Actions workflow triggered on GitHub release publication (`release: [published]`) that extracts tag info, builds tarballs, verifies size bounds, computes SHA256 checksums, and uploads release assets [.github/workflows/post-release-automation.yml:1-172]().

Sources: [.github/workflows/post-release-automation.yml:1-172](), [utils/releasetools/01_create_tarball.sh](), [utils/releasetools/02_upload_tarball.sh](), [utils/releasetools/03_test_release.sh](), [utils/releasetools/04_release_hash.sh]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtest](runtest)
- [runtest-moduleapi](runtest-moduleapi)
- [runtest-sentinel](runtest-sentinel)
- [src/call_reply.c](src/call_reply.c)
- [src/call_reply.h](src/call_reply.h)
- [src/commands/append.json](src/commands/append.json)
- [src/threads_mngr.c](src/threads_mngr.c)
- [src/threads_mngr.h](src/threads_mngr.h)
- [tests/assets/default.conf](tests/assets/default.conf)
- [tests/instances.tcl](tests/instances.tcl)
- [tests/integration/logging.tcl](tests/integration/logging.tcl)
- [tests/integration/rdb.tcl](tests/integration/rdb.tcl)
- [tests/integration/replication.tcl](tests/integration/replication.tcl)
- [tests/modules/Makefile](tests/modules/Makefile)
- [tests/modules/basics.c](tests/modules/basics.c)
- [tests/modules/crash.c](tests/modules/crash.c)
- [tests/modules/fork.c](tests/modules/fork.c)
- [tests/sentinel/run.tcl](tests/sentinel/run.tcl)
- [tests/support/server.tcl](tests/support/server.tcl)
- [tests/support/test.tcl](tests/support/test.tcl)
- [tests/support/util.tcl](tests/support/util.tcl)
- [tests/test_helper.tcl](tests/test_helper.tcl)
- [tests/unit/cluster/cli.tcl](tests/unit/cluster/cli.tcl)
- [tests/unit/moduleapi/basics.tcl](tests/unit/moduleapi/basics.tcl)
- [tests/unit/moduleapi/cluster.tcl](tests/unit/moduleapi/cluster.tcl)
- [tests/unit/moduleapi/crash.tcl](tests/unit/moduleapi/crash.tcl)
- [tests/unit/moduleapi/fork.tcl](tests/unit/moduleapi/fork.tcl)

</details>



This page documents the Tcl-based testing infrastructure used to validate Redis behavior: how tests are discovered, how `tests/test_helper.tcl` orchestrates parallel clients via a client-server model, how Redis server instances are managed, the module test harness (`runtest-moduleapi`), and integration/unit test patterns.

For information about CI/CD pipelines, see [9.1 Build System and Dependencies](). For general C utilities (`util.c`), see [9.3 Utility Functions]().

---

## 1. Test Organization and Discovery

All tests reside under the `tests/` directory and are written in Tcl. The orchestrator scans specific directories to build the test suite queue [tests/test_helper.tcl:30-44]().

**Test directories scanned:** [tests/test_helper.tcl:30-44]()
- `unit/`: Single-instance command behavior and general functionality.
- `unit/type/`: Per-type encoding and command tests (Strings, Hashes, Lists, Sets, Sorted Sets, etc.).
- `unit/moduleapi/`: Redis module API validation using compiled test modules (`tests/modules/`).
- `unit/cluster/`: Cluster-mode unit tests.
- `integration/`: Multi-server integration tests (replication, persistence, logging, failovers).

Sources: [tests/test_helper.tcl:30-44]()

---

## 2. `test_helper.tcl` Client-Server Orchestration Model

The test runner operates using a server-client process model where an orchestrator process distributes test files across multiple parallel client worker processes [tests/test_helper.tcl:94-112]().

### Orchestrator (`test_server_main`)
- Opens a local TCP listening socket [tests/test_helper.tcl:284-285]().
- Forks worker processes executing `exec tclsh test_helper.tcl --client 1` [tests/test_helper.tcl:291-295]().
- Manages test dispatch via `signal_idle_client` and processes incoming messages via `read_from_test_client` [tests/test_helper.tcl:355-498]().
- Enforces global progress timeouts (`$::timeout`, default 1200 seconds) [tests/test_helper.tcl:75-83]().

### Client Workers (`test_client_main`)
- Connect back to the orchestrator socket [tests/test_helper.tcl:528]().
- Wait for `run` (file path) or `run_code` (inline Tcl) commands [tests/test_helper.tcl:532-540]().
- Invoke `execute_test_file` or `execute_test_code` and report completion (`done`) back to the orchestrator [tests/test_helper.tcl:118-134]().

```mermaid
sequenceDiagram
    participant O as "test_server_main<br/>[tests/test_helper.tcl:277]"
    participant C1 as "test_client_main<br/>[tests/test_helper.tcl:525]"

    O->>C1: "spawn via exec tclsh --client 1"
    C1-->>O: "send_data_packet ready PID"
    Note over O: "signal_idle_client<br/>assigns work"
    O->>C1: "send_data_packet run unit/expire"
    C1->>C1: "execute_test_file tests/unit/expire.tcl"
    C1-->>O: "send_data_packet testing testname"
    C1-->>O: "send_data_packet ok testname elapsed"
    C1-->>O: "send_data_packet done unit/expire"
```
Sources: [tests/test_helper.tcl:106-134](), [tests/test_helper.tcl:277-316](), [tests/test_helper.tcl:464-498](), [tests/test_helper.tcl:525-542]()

---

## 3. Server Lifecycle Management (`start_server` and `kill_server`)

Managed primarily via `tests/support/server.tcl`, test blocks instantiate ephemeral Redis server instances.

### `start_server` Execution Flow
1. Checks tags using `tags_acceptable`; skips and sends an ignore packet if tags do not match [tests/support/server.tcl:314-340](), [tests/support/server.tcl:575-582]().
2. Generates a server configuration file via `create_server_config_file` using defaults from `tests/assets/default.conf` [tests/support/server.tcl:412-422](), [tests/assets/default.conf:1-42]().
3. Spawns `redis-server` via `spawn_server` [tests/support/server.tcl:424-456]().
4. Waits for server startup (`wait_server_started`) and validates responsiveness via `server_is_up` (TCP ping loop) [tests/support/server.tcl:301-312](), [tests/support/server.tcl:459-478]().
5. Pushes server state (pid, host, port, client connection, stdout/stderr paths) onto the global `$::servers` stack [tests/test_helper.tcl:139-150](), [tests/support/server.tcl:712-721]().
6. Executes the test script block via `uplevel` and guarantees cleanup via `kill_server` [tests/support/server.tcl:726-730]().

```mermaid
flowchart TD
    A["start_server<br/>[tests/support/server.tcl:569]"] --> B{"tags_acceptable<br/>[tests/support/server.tcl:314]"}
    B -- "no" --> C["skip / ignore packet"]
    B -- "yes" --> D["create_server_config_file<br/>[tests/support/server.tcl:412]"]
    D --> E["spawn_server<br/>[tests/support/server.tcl:424]"]
    E --> F["wait_server_started<br/>[tests/support/server.tcl:459]"]
    F --> G["server_is_up<br/>[tests/support/server.tcl:301]"]
    G --> H["push to ::servers stack<br/>[tests/support/server.tcl:712]"]
    H --> I["uplevel 1 body"]
    I --> J["kill_server<br/>[tests/support/server.tcl:59]"]
```
Sources: [tests/support/server.tcl:301-340](), [tests/support/server.tcl:412-478](), [tests/support/server.tcl:569-730](), [tests/assets/default.conf:1-42]()

### `kill_server`
- Closes the active Tcl client connection [tests/support/server.tcl:64-66]().
- Sends `SIGCONT` followed by `SIGTERM` to the Redis PID [tests/support/server.tcl:114-115]().
- Polls process liveness (`is_alive`), falling back to `SIGSEGV` or `SIGKILL` if shutdown hangs [tests/support/server.tcl:121-134]().
- Checks Valgrind and Sanitizer error logs (`check_valgrind_errors`, `check_sanitizer_errors`) [tests/support/server.tcl:137-141]().

Sources: [tests/support/server.tcl:59-145]()

---

## 4. Test Authoring, Assertions, and Helpers

Test suites define test cases using the `test` procedure defined in `tests/support/test.tcl` [tests/support/test.tcl:229-280]().

- **`test {name} {code}`**: Evaluates test blocks, catching assertion errors (`assertion:...`) raised by `fail` or `assert` [tests/support/test.tcl:9-11](), [tests/support/test.tcl:229-280]().
- **Assertion Helpers**: Procs such as `assert`, `assert_equal`, `assert_match`, `assert_error`, `assert_encoding`, and `wait_for_condition` provide rich validation primitives [tests/support/test.tcl:13-107](), [tests/support/test.tcl:128-155]().
- **Server Accessors**: `srv`, `r` (`[srv 0 client]`), `R`, and `reconnect` allow seamless interaction with nested server instances [tests/test_helper.tcl:139-206]().

Sources: [tests/support/test.tcl:9-155](), [tests/test_helper.tcl:139-206]()

---

## 5. Module Test Harness and Integration Patterns

### Module Test Harness
Redis modules tested under `tests/unit/moduleapi/` are compiled via `tests/modules/Makefile`, which builds shared libraries (`.so`) from sources like `tests/modules/basics.c` [tests/modules/Makefile:50-101]().
The `runtest-moduleapi` script checks Tcl availability, compiles test modules, and invokes `test_helper.tcl` with the appropriate single test arguments [runtest-moduleapi:1-72]().

```mermaid
flowchart TD
    A["runtest-moduleapi<br/>[runtest-moduleapi:1]"] --> B["make -C tests/modules<br/>[tests/modules/Makefile:101]"]
    B --> C["compile basics.so / datatype.so<br/>[tests/modules/Makefile:109]"]
    C --> D["tclsh tests/test_helper.tcl<br/>--single unit/moduleapi/*<br/>[runtest-moduleapi:22]"]
    D --> E["execute_test_file<br/>[tests/test_helper.tcl:118]"]
```
Sources: [runtest-moduleapi:1-72](), [tests/modules/Makefile:50-111](), [tests/test_helper.tcl:118-123]()

### Integration Test Patterns
Integration tests (e.g., `tests/integration/replication.tcl`, `tests/integration/rdb.tcl`, `tests/integration/logging.tcl`) frequently nest `start_server` blocks to test multi-node interactions like master-replica synchronization, crash reporting, and persistence recovery [tests/integration/replication.tcl:22-77](), [tests/integration/rdb.tcl:3-25](), [tests/integration/logging.tcl:52-61]().

Sources: [tests/integration/replication.tcl:22-77](), [tests/integration/rdb.tcl:3-25](), [tests/integration/logging.tcl:52-61]()

---

## 6. Multi-Instance Framework (`tests/instances.tcl`)

For Redis Cluster and Sentinel topologies requiring independent orchestration beyond simple nested `start_server` calls, `tests/instances.tcl` provides process management helpers (`spawn_instance`, `exec_instance`, `log_crashes`) to spawn and supervise clusters of Redis and Sentinel nodes [tests/instances.tcl:1-197]().

Sources: [tests/instances.tcl:1-197]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chk.c](src/chk.c)
- [src/chk.h](src/chk.h)
- [src/commands/hotkeys-get.json](src/commands/hotkeys-get.json)
- [src/commands/hotkeys-reset.json](src/commands/hotkeys-reset.json)
- [src/commands/hotkeys-start.json](src/commands/hotkeys-start.json)
- [src/commands/hotkeys-stop.json](src/commands/hotkeys-stop.json)
- [src/commands/hotkeys.json](src/commands/hotkeys.json)
- [src/commands/slowlog-get.json](src/commands/slowlog-get.json)
- [src/hotkeys.c](src/hotkeys.c)
- [src/latency.c](src/latency.c)
- [src/latency.h](src/latency.h)
- [src/localtime.c](src/localtime.c)
- [src/lolwut.c](src/lolwut.c)
- [src/lolwut.h](src/lolwut.h)
- [src/lolwut5.c](src/lolwut5.c)
- [src/lolwut6.c](src/lolwut6.c)
- [src/lolwut8.c](src/lolwut8.c)
- [src/lzf.h](src/lzf.h)
- [src/lzfP.h](src/lzfP.h)
- [src/lzf_c.c](src/lzf_c.c)
- [src/lzf_d.c](src/lzf_d.c)
- [src/lzf_d_2.c](src/lzf_d_2.c)
- [src/memtest.c](src/memtest.c)
- [src/setproctitle.c](src/setproctitle.c)
- [src/slowlog.c](src/slowlog.c)
- [src/slowlog.h](src/slowlog.h)
- [src/sparkline.c](src/sparkline.c)
- [src/sparkline.h](src/sparkline.h)
- [src/util.c](src/util.c)
- [src/util.h](src/util.h)
- [tests/modules/auth.c](tests/modules/auth.c)
- [tests/modules/propagate.c](tests/modules/propagate.c)
- [tests/unit/hotkeys.tcl](tests/unit/hotkeys.tcl)
- [tests/unit/info-keysizes.tcl](tests/unit/info-keysizes.tcl)
- [tests/unit/info.tcl](tests/unit/info.tcl)
- [tests/unit/latency-monitor.tcl](tests/unit/latency-monitor.tcl)
- [tests/unit/moduleapi/auth.tcl](tests/unit/moduleapi/auth.tcl)
- [tests/unit/moduleapi/moduleauth.tcl](tests/unit/moduleapi/moduleauth.tcl)
- [tests/unit/moduleapi/propagate.tcl](tests/unit/moduleapi/propagate.tcl)
- [tests/unit/obuf-limits.tcl](tests/unit/obuf-limits.tcl)
- [tests/unit/oom-score-adj.tcl](tests/unit/oom-score-adj.tcl)
- [tests/unit/slowlog.tcl](tests/unit/slowlog.tcl)

</details>



This page documents the general-purpose utility library found in `src/util.c` and declared in `src/util.h` [src/util.h:1-140](). These functions are used across the entire Redis codebase for string pattern matching, numeric conversions, memory size interpretation, file system operations, and async-signal-safe I/O. 

Additionally, this section covers specialized monitoring, testing, and diagnostic utilities: latency monitoring (`latency.c`, `sparkline.c`), the command slow log (`slowlog.c`), hotkey tracking using the CuckooHeavyKeeper algorithm (`hotkeys.c`, `chk.c`), memory testing (`memtest.c`), LZF compression, time helpers (`localtime.c`), and the `LOLWUT` easter egg (`lolwut.c`).

---

## 1. General Utility Helpers (`src/util.c` and `src/util.h`)

The core utility library provides foundational routines for string processing, parsing, and system interaction.

**Functional overview of `src/util.c`**

```mermaid
graph TD
    util["src/util.c"]

    util --> PatternMatch["Pattern Matching"]
    util --> NumConv["Number Conversion"]
    util --> MemSize["Memory Size Parsing"]
    util --> MemBuf["Memory Buffer Ops"]
    util --> FileDir["File & Directory Ops"]
    util --> AsyncIO["Async-Signal-Safe I/O"]

    PatternMatch --> stringmatchlen_impl["stringmatchlen_impl()"]
    PatternMatch --> stringmatch["stringmatch()"]
    PatternMatch --> prefixmatch["prefixmatch()"]

    NumConv --> string2ll["string2ll()"]
    NumConv --> string2l["string2l()"]
    NumConv --> ll2string["ll2string()"]
    NumConv --> d2string["d2string()"]
    NumConv --> ld2string["ld2string()"]

    MemSize --> memtoull["memtoull()"]

    MemBuf --> mempbrk["mempbrk()"]
    MemBuf --> memmapchars["memmapchars()"]

    FileDir --> getAbsolutePath["getAbsolutePath()"]
    FileDir --> dirCreateIfMissing["dirCreateIfMissing()"]
    FileDir --> fsyncFileDir["fsyncFileDir()"]

    AsyncIO --> fgets_async_signal_safe["fgets_async_signal_safe()"]
    AsyncIO --> snprintf_async_signal_safe["snprintf_async_signal_safe()"]
```

Sources: [src/util.h:1-102](), [src/util.c:1-63]()

### Pattern Matching

Redis uses glob-style pattern matching in key searches (`KEYS`, `SCAN`), ACL rules, and Pub/Sub channel matching. The core implementation is the private function `stringmatchlen_impl` [src/util.c:65-101]().

| Function | Signature | Description |
|---|---|---|
| `stringmatch` | `(pattern, string, nocase) → int` | Null-terminated wrapper around `stringmatchlen` [src/util.c:242-245]() |
| `stringmatchlen` | `(pattern, plen, string, slen, nocase) → int` | Length-explicit match; returns 1 on match [src/util.c:237-240]() |
| `prefixmatch` | `(pattern, plen, prefix, prefixLen, nocase) → int` | Returns 1 if the pattern fully covers the prefix **and** ends with an unescaped `*` [src/util.c:208-235]() |

Sources: [src/util.c:64-246](), [src/util.h:40-44]()

### Number Conversion

These functions convert between integers, floating-point values, and their string representations with strict validation (disallowing leading spaces or extra trailing characters).

| Function | Direction | Notes |
|---|---|---|
| `string2ll` | `str → long long` | Strict: no `+`, no leading zeros, overflow-safe [src/util.c:475-555]() |
| `string2l` | `str → long` | Delegates to `string2ll`, then range-checks [src/util.c:571-578]() |
| `ll2string` | `long long → str` | Returns character count; 0 on buffer overflow [src/util.c:425-431]() |
| `d2string` | `double → str` | Handles `nan`, `inf`, `-0`; uses `fpconv_dtoa` [src/util.c:718-749]() |

Sources: [src/util.c:356-831](), [src/util.h:48-62]()

---

## 2. Latency Monitoring and Visualization (`latency.c`, `sparkline.c`)

The latency monitor (`latency.c`) allows observing sources of latency such as disk I/O, command execution, and fork calls using the `LATENCY` command. Visualizations are generated using ASCII/Unicode sparklines implemented in `sparkline.c`.

### Data Structures

Latency events are stored in a dictionary within the global `server` object. Each entry is a `latencyTimeSeries` containing a circular buffer of samples.

```mermaid
classDiagram
    class server {
        +dict latency_events
        +long_long latency_monitor_threshold
    }
    class latencyTimeSeries {
        +int idx
        +uint32_t max
        +latencySample samples[160]
    }
    class latencySample {
        +int32_t time
        +uint32_t latency
    }
    server "1" --> "*" latencyTimeSeries : "dictFetchValue"
    latencyTimeSeries "1" --> "160" latencySample : "samples"
```

### Key Functions
- `latencyMonitorInit`: Initializes the `server.latency_events` dictionary [src/latency.c:55-57]().
- `latencyAddSample`: Adds a new sample to a named event time series. If a sample for the same second already exists, it is updated only if the new latency is higher [src/latency.c:63-93]().
- `analyzeLatencyForEvent`: Computes statistics (Avg, Min, Max, Mean Absolute Deviation) for an event [src/latency.c:125-179]().

Sources: [src/latency.c:1-180](), [src/latency.h:1-88](), [src/sparkline.c]()

---

## 3. Slow Log (`slowlog.c`)

The slow log records commands that exceed a configured execution time threshold (`slowlog-log-slower-than`).

### Implementation Details
- **Storage**: Entries are stored in a linked list (`server.slowlog`) [src/slowlog.c:95-96]().
- **Entry Creation**: `slowlogCreateEntry` captures command arguments, client peer ID, and execution duration. It caps the number of logged arguments at `server.slowlog_max_argc` and trims long strings [src/slowlog.c:28-75]().
- **Eviction**: When the log exceeds `server.slowlog_max_len`, old entries are removed from the tail [src/slowlog.c:112-113]().
- **Redaction**: Automatically redacts sensitive fields in commands like `ACL SETUSER` or `CONFIG SET masterauth` [tests/unit/slowlog.tcl:84-93]().

Sources: [src/slowlog.c:1-117](), [src/slowlog.h:1-29](), [tests/unit/slowlog.tcl:84-93]()

---

## 4. Hotkey Tracking (`hotkeys.c`, `chk.c`)

Hotkey tracking utilizes the **CuckooHeavyKeeper (CHK)** probabilistic algorithm (`chk.c`) to identify the "Top-K" most frequently accessed keys by CPU time or network bytes.

### Architecture and Data Flow

```mermaid
sequenceDiagram
    participant c as "client"
    participant h as "hotkeys.c"
    participant chk as "chk.c"

    c->>h: hotkeyStatsPreCurrentCmd(hotkeys, c)
    Note over h: Extract keys via getKeysFromCommandWithSpecs
    c->>h: hotkeyStatsUpdateCurrentCmd(hotkeys, metrics)
    h->>chk: chkTopKUpdate(topk, key, len, increment)
    Note over chk: Update CuckooHeavyKeeper buckets
    c->>h: hotkeyStatsPostCurrentCmd(hotkeys)
    Note over h: Cleanup keys_result
```

### Key Functions
- `hotkeyStatsCreate`: Initializes tracking structures for CPU and network metrics [src/hotkeys.c:25-58]().
- `hotkeyStatsPreCurrentCmd`: Extracts command keys and evaluates sampling probability [src/hotkeys.c:79-103]().
- `hotkeyStatsUpdateCurrentCmd`: Updates Top-K structures and global usage metrics [src/hotkeys.c:107-167]().

Sources: [src/hotkeys.c:1-179](), [src/chk.h:1-20]()

---

## 5. INFO and Keysizes Introspection

The `INFO KEYSIZES` command iterates over all keys in the database, evaluating their data types (Strings, Lists, Sets, Zsets, Hashes, Streams) and grouping their sizes into power-of-2 buckets. This builds a memory distribution histogram used for database introspection [tests/unit/info-keysizes.tcl:89-151]().

Sources: [tests/unit/info-keysizes.tcl:89-151]()

---

## 6. Memory Testing and LZF Compression (`memtest.c`, `lzf.h`)

- **Memory Testing (`memtest.c`)**: Provides low-level diagnostics for memory hardware or subsystem issues. Key routines include `memtest_addressing` [src/memtest.c:73-101](), `memtest_fill_random` [src/memtest.c:118-139](), and `memtest_compare` [src/memtest.c:174-196]().
- **LZF Compression (`lzf_c.c`, `lzf_d.c`)**: Provides fast, lightweight compression and decompression routines used for internal serialization and RDB storage.

Sources: [src/memtest.c:1-203](), [src/lzf.h]()

---

## 7. Localtime Utilities (`localtime.c`)

`src/localtime.c` provides optimized, thread-safe local time resolution routines to avoid the performance overhead of repeated standard library `localtime_r` or timezone lookup calls during high-throughput logging and event processing.

Sources: [src/localtime.c]()

---

## 8. LOLWUT Easter Egg (`lolwut.c`)

The `LOLWUT` command is a version-specific computer art generator implemented in `lolwut.c` and version handlers (`lolwut5.c`, `lolwut6.c`, `lolwut8.c`).

### Key Functions
- `lwCreateCanvas`: Allocates a pixel drawing buffer [src/lolwut.c:77-84]().
- `lwDrawLine`: Implements the Bresenham line-drawing algorithm [src/lolwut.c:110-130]().
- `lwDrawSquare`: Draws rotated shapes using trigonometric parameterization [src/lolwut.c:151-172]().
- `lolwutCommand`: Dispatches commands based on the Redis version string [src/lolwut.c:35-69]().

Sources: [src/lolwut.c:1-172](), [src/lolwut.h:1-30]()

---

# Page: Pub/Sub and Transactions

# Pub/Sub and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/multi.c](src/multi.c)
- [src/pubsub.c](src/pubsub.c)
- [tests/unit/multi.tcl](tests/unit/multi.tcl)

</details>



This section covers Redis's implementation of asynchronous messaging via the Pub/Sub paradigm and atomic execution of command sequences through Transactions. While Pub/Sub allows for decoupled communication between clients, Transactions ensure that a sequence of commands is executed as a single, isolated unit.

Sources: [src/multi.c:13-196](), [src/pubsub.c:19-29]()

## Pub/Sub Messaging

Redis Pub/Sub implements a messaging system where senders (publishers) do not programmatically target specific receivers (subscribers). Instead, published messages are characterized into channels, without knowledge of what (if any) subscribers there may be.

The implementation is centered around the `pubsubtype` abstraction [src/pubsub.c:21-29](), which unifies the logic for global channels and shard-level channels. Global subscriptions are managed via `server.pubsub_channels`, while shard-level subscriptions (optimized for Cluster mode) are managed via `server.pubsubshard_channels` [src/pubsub.c:25](). The system also supports pattern-based subscriptions via `PSUBSCRIBE` and keyspace notifications via `notify.c`.

### Messaging Architecture

The following diagram maps the logical Pub/Sub entities to their internal C structures and storage mechanisms, including the provenance tracking for ACLs introduced in recent versions.

**Pub/Sub Entity Mapping**
```mermaid
graph TD
    subgraph "Client_Space [client struct]"
        C["client"]
        C_CHANNELS["pubsub_channels (dict*)"]
        C_PATTERNS["pubsub_patterns (dict*)"]
        C_SHARD["pubsubshard_channels (dict*)"]
    end

    subgraph "Server_Global_Space [redisServer]"
        S_CHANNELS["pubsub_channels (kvstore*)"]
        S_PATTERNS["pubsub_patterns (dict*)"]
        S_SHARD["pubsubshard_channels (kvstore*)"]
    end

    subgraph "Internal_Abstraction [pubsubtype]"
        PST["pubsubtype struct"]
        PST_SHARD["shard (int flag)"]
        PST_CB["clientPubSubChannels (callback)"]
    end

    C --> C_CHANNELS
    C --> C_PATTERNS
    C --> C_SHARD
    
    PST --> PST_SHARD
    PST --> PST_CB
    
    C_CHANNELS -.-> S_CHANNELS
    C_PATTERNS -.-> S_PATTERNS
    C_SHARD -.-> S_SHARD
```
Sources: [src/pubsub.c:21-29](), [src/pubsub.c:91-107](), [src/pubsub.c:139-142]()

For details, see [Pub/Sub Messaging](#10.1).

## Transactions (MULTI/EXEC)

Redis transactions allow the execution of a group of commands in a single step. The core guarantee is that commands are executed in order and as a single atomic operation; no request from another client will be served in the middle of the execution of a Redis transaction.

The transaction lifecycle involves:
1.  **MULTI**: Switches the client to "multi" mode by setting the `CLIENT_MULTI` flag [src/multi.c:91-99]().
2.  **Queuing**: Subsequent commands are not executed immediately but moved from the client's `pending_cmds` into the `client->mstate` queue via `queueMultiCommand()` [src/multi.c:35-75]().
3.  **EXEC**: Triggers the execution of all queued commands in a loop within `execCommand()`, checking ACLs and command flags at execution time [src/multi.c:127-196]().
4.  **WATCH**: Provides optimistic locking by monitoring keys for changes; if a watched key is modified or expires, the transaction is aborted [src/multi.c:140-142]().

### Transaction Execution Flow

This diagram illustrates how a client's state transitions from normal command processing to a queued transaction state within the `multi.c` implementation.

**Transaction State Machine**
```mermaid
stateDiagram-v2
    [*] --> NORMAL
    NORMAL --> MULTI_STATE : "multiCommand()"
    MULTI_STATE --> QUEUED : "queueMultiCommand()"
    QUEUED --> QUEUED : "Command_Queuing"
    QUEUED --> EXECUTION : "execCommand()"
    EXECUTION --> NORMAL : "Finalize_EXEC"
    QUEUED --> NORMAL : "discardTransaction()"
    
    note right of MULTI_STATE
        "c->flags |= CLIENT_MULTI"
    end note
    
    note right of QUEUED
        "pcmd = popPendingCommandFromHead(&c->pending_cmds)"
        "c->mstate.commands[c->mstate.count] = pcmd"
    end note
```
Sources: [src/multi.c:16-24](), [src/multi.c:35-41](), [src/multi.c:56-59](), [src/multi.c:77-82](), [src/multi.c:91-99]()

### Error Handling and Aborts
Transactions can fail in two primary ways:
*   **Queuing errors**: If a command is syntactically incorrect or fails ACL checks during queuing, the transaction is flagged with `CLIENT_DIRTY_EXEC` via `flagTransaction()` [src/multi.c:86-89]().
*   **WATCH failures**: If a watched key is modified by another client (or expires) before `EXEC`, the transaction is flagged with `CLIENT_DIRTY_CAS` [src/multi.c:140-142]().

In both cases, `execCommand` will discard the transaction using `discardTransaction()` and return an error or a null reply [src/multi.c:150-159]().

For details, see [Transactions (MULTI/EXEC)](#10.2).

## Relationship Between Subsystems

While Pub/Sub and Transactions are distinct, they interact within the Redis event loop and share common client infrastructure:
*   **Atomicity**: Commands executed within a `MULTI/EXEC` block that trigger `PUBLISH` will result in messages being sent only when the transaction is successfully committed during the `EXEC` loop [src/multi.c:186-191]().
*   **Client State**: Both systems rely on the `client` structure to maintain state: subscriptions for Pub/Sub [src/pubsub.c:91-92]() and command queues for Transactions in `c->mstate` [src/multi.c:16-24]().
*   **Blocking**: Redis prohibits blocking commands (like `BLMOVEM` or `XREAD`) inside a transaction block by setting `CLIENT_DENY_BLOCKING` during `EXEC` [src/multi.c:164-165]().

| Feature | Scope | Persistence | Mechanism |
| :--- | :--- | :--- | :--- |
| **Pub/Sub** | Transient | No | `kvstore` of channels to client lists [src/pubsub.c:21-29]() |
| **Transactions** | Connection-local | Yes (via AOF/RDB) | `multiState` command queue [src/multi.c:16-24]() |
| **WATCH** | Key-based | No | `watchedKey` checks via `isWatchedKeyExpired` [src/multi.c:140-142]() |

Sources: [src/multi.c:16-24](), [src/multi.c:140-142](), [src/pubsub.c:21-29]()

---

# Page: Pub/Sub Messaging

# Pub/Sub Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/notify.c](src/notify.c)
- [src/pubsub.c](src/pubsub.c)
- [tests/modules/hash.c](tests/modules/hash.c)
- [tests/modules/keyspace_events.c](tests/modules/keyspace_events.c)
- [tests/modules/postnotifications.c](tests/modules/postnotifications.c)
- [tests/unit/moduleapi/async_rm_call.tcl](tests/unit/moduleapi/async_rm_call.tcl)
- [tests/unit/moduleapi/hash.tcl](tests/unit/moduleapi/hash.tcl)
- [tests/unit/moduleapi/keyspace_events.tcl](tests/unit/moduleapi/keyspace_events.tcl)
- [tests/unit/moduleapi/postnotifications.tcl](tests/unit/moduleapi/postnotifications.tcl)
- [tests/unit/pubsub.tcl](tests/unit/pubsub.tcl)
- [tests/unit/type/hash-templates.tcl](tests/unit/type/hash-templates.tcl)

</details>



Pub/Sub messaging in Redis provides a high-performance, asynchronous communication mechanism where senders (publishers) do not program specifically for recipients (subscribers). Instead, published messages are characterized into channels without knowledge of what, if any, subscribers there may be. Redis supports global Pub/Sub, pattern-based subscriptions, Shard Pub/Sub for optimized performance in clustered environments, and keyspace notifications.

## Overview and Architecture

The Pub/Sub implementation is primarily contained within `src/pubsub.c`. It manages the relationship between clients and channels using a decoupled architecture where the server tracks subscriptions in global dictionaries and per-client structures [src/pubsub.c:19-30]().

### The `pubsubtype` Abstraction
To unify the logic between global Pub/Sub and Shard Pub/Sub, Redis uses a `pubsubtype` structure. This abstraction allows the same core functions to handle different channel scopes by providing functional pointers and references to the appropriate server state [src/pubsub.c:21-29]().

| Field | Description |
| :--- | :--- |
| `shard` | Boolean flag indicating if the type is shard-aware [src/pubsub.c:22](). |
| `clientPubSubChannels` | Function to retrieve the client's subscription dictionary [src/pubsub.c:23](). |
| `subscriptionCount` | Function to get the client's total subscription count for that type [src/pubsub.c:24](). |
| `serverPubSubChannels` | Pointer to the server's global channel-to-client map (`kvstore`) [src/pubsub.c:25](). |
| `subscribeMsg` / `unsubscribeMsg` | Shared objects for protocol response prefixes [src/pubsub.c:26-27](). |
| `messageBulk` | Shared object for the message type prefix [src/pubsub.c:28](). |

The server defines instances of this type: global channels utilize `pubSubType` and shard-level channels utilize `pubSubShardType`. Additionally, Redis implements robust ACL tracking for subscriptions via provenance stamping (`pubsubEntryOwner`, `pubsubClientHasStampedOwner`, and `pubsubACLLoadValidateClient`) to ensure that security constraints are continuously validated even when client identities or ACL rules change [src/pubsub.c:58-168]().

Sources: [src/pubsub.c:21-168]()

## Data Flow: Subscription and Publishing

The following diagrams illustrate the relationship between the `client` structure and the `server` state when a subscription occurs, as well as the execution pathways.

### Entity Relationship: Pub/Sub Subscriptions
```mermaid
graph TD
    subgraph "serverState (server.h)"
        S_CHANNELS["server.pubsub_channels (kvstore*)"]
        S_PATTERNS["server.pubsub_patterns (dict*)"]
        S_SHARD["server.pubsubshard_channels (kvstore*)"]
    end

    subgraph "client (server.h)"
        C_CHANNELS["client.pubsub_channels (dict*)"]
        C_PATTERNS["client.pubsub_patterns (dict*)"]
        C_SHARD["client.pubsubshard_channels (dict*)"]
    end

    C_CHANNELS -- "Registered in" --> S_CHANNELS
    C_PATTERNS -- "Matches against" --> S_PATTERNS
    C_SHARD -- "Scoped via Slot to" --> S_SHARD
    
    fn_sub["pubsubSubscribeChannel()"] --> C_CHANNELS
    fn_sub --> S_CHANNELS
    fn_psub["pubsubSubscribePattern()"] --> C_PATTERNS
    fn_psub --> S_PATTERNS
```
Sources: [src/pubsub.c:91-105](), [src/pubsub.c:321-328](), [src/pubsub.c:355-377]()

### The SUBSCRIBE Process
When a client issues a `SUBSCRIBE` command, the following steps occur:
1.  **Client-Side Update**: The channel is added to the client's `pubsub_channels` dictionary via `pubsubSubscribeChannel` [src/pubsub.c:324-328]().
2.  **Server-Side Update**: The client is added to the list of subscribers for that channel in `server.pubsub_channels`. Redis uses a `kvstore` to map channel names to lists of clients [src/pubsub.c:330-342]().
3.  **ACL Stamping**: If the client is authenticated, the subscription is stamped with the current user via `pubsubStampCurrentUser` so that permissions remain auditable [src/pubsub.c:58-81]().
4.  **Reply**: A confirmation message is sent using `addReplyPubsubSubscribed` [src/pubsub.c:215-226]().

### The PUBLISH Process
When `PUBLISH <channel> <message>` is invoked:
1.  **Direct Match**: The server looks up the channel in `server.pubsub_channels` using `pubsubPublishMessage`, iterating through the list of subscribed clients to deliver the payload [src/pubsub.c:514-529]().
2.  **Pattern Match**: The server iterates through `server.pubsub_patterns`. If the channel name matches a pattern (evaluated via `stringmatchlen`), the message is dispatched to the pattern-subscribed clients [src/pubsub.c:531-542]().

Sources: [src/pubsub.c:215-226](), [src/pubsub.c:312-342](), [src/pubsub.c:514-542]()

## Shard Pub/Sub

Shard Pub/Sub (`SSUBSCRIBE`, `SPUBLISH`, `SUNSUBSCRIBE`) optimizes Pub/Sub in Redis Cluster. Unlike global Pub/Sub, which broadcasts messages to all cluster nodes, Shard Pub/Sub routes messages exclusively to the specific node responsible for the hash slot associated with the channel name.

### Shard Implementation Logic
```mermaid
sequenceDiagram
    participant C as client
    participant S as server
    participant KV as server.pubsubshard_channels

    C->>S: SSUBSCRIBE {mychannel}
    Note over S: Calls ssubscribeCommand()
    S->>S: Get slot for "{mychannel}"
    Note over S: Uses pubSubShardType abstraction
    S->>KV: kvstoreDictAdd(KV, slot, channel, client)
    S-->>C: ssubscribe confirmation (addReplyPubsubSubscribed)
    
    C->>S: SPUBLISH {mychannel} "hello"
    Note over S: Calls spublishCommand()
    S->>KV: pubsubPublishMessageInternal()
    KV-->>C: Send "smessage" (addReplyPubsubMessage)
```
Sources: [src/pubsub.c:129-131](), [src/pubsub.c:326-342]()

## Keyspace Notifications

Keyspace notifications allow clients to receive events affecting the Redis data set via the standard Pub/Sub infrastructure. This subsystem is implemented in `src/notify.c`.

### Event Types and Configuration
Events are categorized by flags such as `NOTIFY_GENERIC`, `NOTIFY_STRING`, `NOTIFY_EXPIRED`, etc. [src/notify.c:20-51](). These are enabled via the `notify-keyspace-events` server configuration string. Redis 8.x extends these flags to include `NOTIFY_RATE_LIMIT` (`r`) for GCRA events [src/notify.c:45](), `NOTIFY_ARRAY` (`a`) for Array type events [src/notify.c:40](), and granular subkey flags (`S`, `T`, `I`, `V`) for fine-grained subkey/field tracking [src/notify.c:47-50]().

### Implementation: Triggering Events
The core dispatcher `notifyKeyspaceEventImpl` controls notification delivery [src/notify.c:142-144]().
1.  **Module Notification**: Invokes `moduleNotifyKeyspaceEvent` to notify registered modules, bypassing standard configuration blocks while letting the module engine filter by type [src/notify.c:155]().
2.  **Channel Construction**:
    *   **Keyspace**: Notifications about mutations to a specific key (e.g., `__keyspace@<db>__:<key>`).
    *   **Keyevent**: Notifications about a specific operation across any key (e.g., `__keyevent@<db>__:<event>`).
3.  **Subkey Notifications**: Supports granular notifications for elements inside container types using `notifyKeyspaceEventWithSubkeys` [src/notify.c:121-135](). This relies on `catSubkeysPayload` to serialize subkeys into a length-prefixed payload format [src/notify.c:100-114]().

| Event Type | Channel Example | Payload |
| :--- | :--- | :--- |
| Keyspace | `__keyspace@0__:mykey` | `del` |
| Keyevent | `__keyevent@0__:del` | `mykey` |
| Subkeyspace | `__subkeyspace@0__:myhash` | `hset\|1:f1` |
| Subkeyevent | `__subkeyevent@0__:hset` | `6:myhash\|1:f1` |

Sources: [src/notify.c:20-55](), [src/notify.c:100-141](), [src/notify.c:142-210]()

## Command Implementation Details

### Unsubscribing
The `UNSUBSCRIBE` and `PUNSUBSCRIBE` commands allow clients to leave channels. If called without arguments, the client is unsubscribed from all currently held channels or patterns [src/pubsub.c:379-401](). These operations are handled by `pubsubUnsubscribeAllChannels` and `pubsubUnsubscribeAllPatterns` [src/pubsub.c:408-444]().

### Monitoring Pub/Sub
The `PUBSUB` introspection command provides several administrative subcommands:
*   **CHANNELS**: Lists active global channels matching an optional pattern.
*   **NUMSUB**: Returns subscriber counts for specified channels.
*   **NUMPAT**: Returns the global count of pattern subscriptions.
*   **SHARDCHANNELS**: Lists active shard-level channels.
*   **SHARDNUMSUB**: Returns subscriber counts for specified shard channels.

Sources: [src/pubsub.c:379-444]()

---

# Page: Transactions (MULTI/EXEC)

# Transactions (MULTI/EXEC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/multi.c](src/multi.c)
- [tests/unit/multi.tcl](tests/unit/multi.tcl)

</details>



This page documents the Redis transaction system, which allows the execution of a group of commands in a single step. The system is built around the `MULTI`, `EXEC`, `DISCARD`, and `WATCH` commands. It ensures atomicity (all commands are executed or none are, in the face of serialization) and isolation (no other client's request will be served in the middle of the execution).

## Transaction Lifecycle and State Management

A Redis transaction is managed through the client state. When a client issues `MULTI`, the server flags the client as being in a transaction mode. Subsequent commands are not executed immediately but are instead queued in a dedicated data structure within the `client` object.

### Command Queueing
The `multiState` structure inside the `client` struct [src/server.h:1120-1129]() tracks the queued commands. The function `queueMultiCommand` [src/multi.c:35-75]() is responsible for moving a parsed command from the client's temporary buffers into this queue. It efficiently manages memory by doubling the allocation size of the command array when needed [src/multi.c:48-51]().

| Entity | Role |
| :--- | :--- |
| `MULTI` | Sets the `CLIENT_MULTI` flag in `c->flags` [src/multi.c:96-96](). |
| `multiState` | A struct containing an array of `pendingCommand` pointers and metadata like command count [src/server.h:1120-1129](). |
| `CLIENT_DIRTY_EXEC` | A flag set if a command fails to queue (e.g., syntax error), causing `EXEC` to fail later [src/multi.c:86-89](). |
| `CLIENT_DIRTY_CAS` | A flag set if a `WATCH`ed key is modified, causing `EXEC` to return a null reply [src/multi.c:141-142](). |

### Data Flow: Command Queueing
The following diagram illustrates how commands transition from the network layer into the transaction queue.

**Transaction Command Queueing Flow**
```mermaid
graph TD
    A["NetworkingLayer"] --> B["processCommand()"]
    B --> C{{"c->flags & CLIENT_MULTI"}}
    C -- "No" --> D["call(c, CMD_CALL_FULL)"]
    C -- "Yes" --> E{{"IsCommandMULTI/EXEC/DISCARD/WATCH"}}
    E -- "Yes" --> F["call(c, CMD_CALL_FULL)"]
    E -- "No" --> G["queueMultiCommand(c, cmd_flags)"]
    G --> H["popPendingCommandFromHead(&c->pending_cmds)"]
    H --> I["Store in c->mstate.commands"]
    I --> J["Reply 'QUEUED'"]
```
Sources: [src/multi.c:35-75](), [src/server.c:4040-4060](), [src/multi.c:56-59]()

## The WATCH Mechanism (Optimistic Locking)

`WATCH` provides a check-and-set (CAS) behavior. It allows a transaction to be conditional on the fact that no watched keys have been modified.

- **Implementation**: Keys are watched using a per-database dictionary `db->watched_keys` [src/server.h:848-848](), where keys map to a list of clients watching them.
- **Triggering**: Whenever a key is modified (e.g., via `SET`, `DEL`, or `EXPIRE`), the function `signalModifiedKey` [src/db.c:661-663]() calls `touchWatchedKey` [src/multi.c:338-352]().
- **Invalidation**: `touchWatchedKey` iterates through the list of clients watching that key and sets the `CLIENT_DIRTY_CAS` flag on each [src/multi.c:346-346]().
- **Expiration Check**: `isWatchedKeyExpired` [src/multi.c:286-302]() is used during `EXEC` to check if a watched key has expired, which also triggers `CLIENT_DIRTY_CAS` [src/multi.c:140-142]().

**Code Entity Association: WATCH Implementation**
```mermaid
graph LR
    subgraph "GlobalState"
        S["redisServer"] --> DB["redisDb"]
        DB --> WK["dict*watched_keys"]
    end
    subgraph "ClientState"
        C["client"] --> F["c->flags"]
        C --> WL["list*watched_keys"]
    end
    WK -- "KeyMapsTo" --> C
    WL -- "PointsTo" --> DB
    F -- "Contains" --> CAS["CLIENT_DIRTY_CAS"]
    F -- "Contains" --> MULTI["CLIENT_MULTI"]
```
Sources: [src/server.h:848-848](), [src/server.h:1079-1079](), [src/multi.c:338-352](), [src/multi.c:286-302]()

## Execution and Error Handling

When `EXEC` is called, the server performs several checks before executing the queued commands [src/multi.c:127-160]():

1. **Transaction Validity**: If `CLIENT_DIRTY_EXEC` is set (due to queue-time errors like OOM or unknown commands), `EXEC` returns an `EXECABORT` error [src/multi.c:151-152]().
2. **CAS Validity**: If `CLIENT_DIRTY_CAS` is set (watched key modified or expired), `EXEC` returns a Null Array [src/multi.c:154-155]().
3. **Execution**: If valid, the server iterates through `c->mstate.count`, restores the command context (argv, argc) for each queued command, and invokes `call()` [src/multi.c:186-218]().

### Internal Constraints
- **Nesting**: Nested `MULTI` calls are not allowed and return an error [src/multi.c:92-95]().
- **Blocking Commands**: Commands that usually block (like `BLPOP`) are treated as non-blocking or return errors when inside a transaction to prevent the entire server from stalling. This is enforced by the `CLIENT_DENY_BLOCKING` flag [src/multi.c:163-164]().
- **Atomicity**: Redis transactions do not support rollbacks. If a command fails during `EXEC` (e.g., operating on the wrong data type), the rest of the commands in the queue are still executed [src/multi.c:218-220]().
- **Resource Management**: `freeClientMultiState` [src/multi.c:27-32]() ensures all memory for queued arguments is released by iterating through the `commands` array and calling `freePendingCommand` [src/multi.c:28-30]().

Sources: [src/multi.c:127-230](), [src/multi.c:27-32](), [tests/unit/multi.tcl:59-68]()

## Cluster Mode and Scripting Interactions

### Redis Cluster
In Redis Cluster, transactions are restricted to keys that belong to the same hash slot.
- During command queueing, Redis does not strictly block cross-slot commands but `EXEC` will fail if keys are distributed across multiple nodes.
- If a command in the transaction refers to a key in a different slot, the client may receive a `MOVED` redirection during the execution loop in `execCommand` [src/multi.c:198-210]().
- In Redis 8.x, cluster-aware operations enhance slot management but do not change the atomicity requirement that all keys in a `MULTI/EXEC` block must map to the same slot for successful execution.

### Lua Scripting vs. Transactions
While both provide atomicity, they differ in implementation:
- **Transactions**: Commands are queued and executed sequentially. The server can process other clients between the time a client sends `WATCH` and `EXEC`.
- **Scripts**: A Lua script is executed as a single unit. Redis ensures no other script or command runs while a script is executing, effectively acting like a "programmable transaction". Scripts are generally preferred over MULTI/EXEC for complex logic due to reduced network round-trips.

Sources: [src/multi.c:198-210](), [src/cluster.h]()

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `multiCommand` | [src/multi.c:91]() | Handles the `MULTI` command, initializing transaction state. |
| `queueMultiCommand` | [src/multi.c:35]() | Appends a command to the client's `mstate`. |
| `execCommand` | [src/multi.c:127]() | Validates flags and executes the queued command sequence. |
| `discardTransaction` | [src/multi.c:77]() | Resets the client's transaction state and unwatches keys. |
| `watchCommand` | [src/multi.c:317]() | Adds keys to the client's watched keys list. |
| `touchWatchedKey` | [src/multi.c:338]() | Flags clients as dirty when a watched key is modified. |
| `initClientMultiState` | [src/multi.c:16]() | Initializes the `multiState` structure for a new client. |
| `freeClientMultiState` | [src/multi.c:27]() | Cleans up resources allocated for queued commands. |
| `isWatchedKeyExpired` | [src/multi.c:286]() | Checks if a watched key has reached its TTL. |

Sources: [src/multi.c:1-400](), [src/server.h:1120-1129](), [src/db.c:661-663]()

---

# Page: Glossary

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