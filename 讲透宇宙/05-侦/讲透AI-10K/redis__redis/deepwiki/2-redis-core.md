<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 2 Redis Core · fetched 2026-11-19 -->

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

