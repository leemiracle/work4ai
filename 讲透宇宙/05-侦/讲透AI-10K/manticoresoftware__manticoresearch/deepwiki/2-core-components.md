<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



This document describes the fundamental building blocks of Manticore Search: the **searchd daemon**, the **CSphIndex interface and its implementations** (plain, real-time, and percolate indexes), **threading and concurrency primitives**, and **network communication infrastructure**. These components form the foundation upon which all search and indexing operations are built.

## System Architecture Overview

The following diagram illustrates how the core components interact within the Manticore Search system, bridging high-level concepts to their primary code entities.

```mermaid
graph TB
    subgraph "searchd Daemon Process [src/searchd.cpp]"
        Main["main()<br/>Entry Point"]
        
        subgraph "Index Management"
            LocalHash["g_pLocalIndexes<br/>ReadOnlyServedHash_c<br/>Local Index Registry"]
            DistrHash["g_pDistIndexes<br/>ReadOnlyDistrHash_c<br/>Distributed Index Registry"]
        end
        
        subgraph "Network Layer"
            Listeners["g_dListeners<br/>CSphVector&lt;Listener_t&gt;"]
            NetLoops["g_dNetLoops<br/>CSphNetLoop*"]
            WorkPool["GlobalWorkPool()<br/>Task Dispatcher"]
        end
        
        subgraph "Index Implementations"
            VLN["CSphIndex_VLN<br/>Plain Disk Index<br/>src/sphinx.cpp"]
            RT["RtIndex_c<br/>Real-time Index<br/>src/sphinxrt.cpp"]
            PQ["PercolateIndex_c<br/>Percolate Index<br/>src/sphinxpq.cpp"]
        end
    end
    
    Main --> Listeners
    Main --> LocalHash
    Main --> DistrHash
    Listeners --> NetLoops
    NetLoops --> WorkPool
    LocalHash --> VLN
    LocalHash --> RT
    LocalHash --> PQ
    DistrHash --> VLN
```

**Sources:** [src/searchd.cpp:133](), [src/searchd.cpp:150](), [src/sphinx.h:47-48](), [src/sphinxrt.cpp:14](), [src/searchdaemon.h:188-198]()

---

## The searchd Daemon

The `searchd` daemon is the main server process that manages all search operations. It coordinates index management, query processing, and client connections. It maintains global settings such as timeouts and packet limits.

### Key Global State

| Variable | Type | Purpose | File Reference |
|----------|------|---------|----------------|
| `g_dListeners` | `CSphVector<Listener_t>` | Network listener sockets | [src/searchd.cpp:133]() |
| `g_iReadTimeoutS` | `int` | Global network read timeout | [src/searchd.cpp:109]() |
| `g_iMaxPacketSize` | `int` | Max allowed packet size (default 128MB) | [src/searchd.cpp:142]() |
| `g_iDistThreads` | `int` | Number of threads for distributed search | [src/searchd.cpp:150]() |

The daemon initialization sequence includes signal handler setup (SIGHUP, SIGUSR1, SIGUSR2), configuration loading, and listener management. 

For details, see [Search Daemon (searchd)](#2.1).

**Sources:** [src/searchd.cpp:109-150](), [src/searchdaemon.h:111-113]()

---

## CSphIndex: The Index Interface

`CSphIndex` is the abstract base class that defines the interface for all index types in Manticore. It provides a uniform API for querying, updating, and managing data.

### Index Type Hierarchy

```mermaid
graph TD
    CSphIndex["CSphIndex<br/>Abstract Base Interface<br/>src/sphinx.h"]
    
    VLN["CSphIndex_VLN<br/>Plain Disk Index<br/>Read-only, Built by indexer<br/>src/sphinx.cpp"]
    
    RtIndex["RtIndex_c<br/>Real-time Index<br/>RAM + Disk Chunks<br/>src/sphinxrt.cpp"]
    
    PercolateIndex["PercolateIndex_c<br/>Percolate Query Index<br/>src/sphinxpq.cpp"]
    
    CSphIndex --> VLN
    CSphIndex --> RtIndex
    CSphIndex --> PercolateIndex
    
    subgraph "RtIndex_c Components"
        RtSegment["RtSegment_t<br/>RAM Segment<br/>src/sphinxrt.cpp"]
        DiskChunk["DiskChunk_c<br/>Disk Chunk<br/>src/sphinxrt.cpp"]
        RtIndex --> RtSegment
        RtIndex --> DiskChunk
    end
```

The `CSphIndex` interface defines essential operations that all index implementations must support, including querying (`Query`), maintenance, and schema management via `CSphSchema`.

For details, see [CSphIndex: Index Interface and Implementations](#2.2).

**Sources:** [src/sphinx.h:47-48](), [src/sphinxrt.cpp:14](), [src/sphinx.cpp:13-23]()

---

## Real-Time Index Architecture

The `RtIndex_c` maintains a hybrid architecture with RAM segments for fast writes and disk chunks for capacity. It uses a Write-Ahead Log (Binlog) for crash recovery.

### Configuration Parameters

| Parameter | Default | Purpose | File Reference |
|-----------|---------|---------|----------------|
| `MAX_SEGMENTS` | 32 | Maximum number of segments | [src/sphinxrt.cpp:84]() |
| `SIMULTANEOUS_SAVE_LIMIT` | 2 | Concurrent RAM-to-disk flushes | [src/sphinxrt.cpp:90]() |
| `AutoOptimizeCutoff` | CPU*2 | Threshold for background merging | [src/sphinxrt.cpp:200-204]() |

### RtSegment_t Internal Structure

Each RAM segment (`RtSegment_t`) contains document lists, hit positions, and row-wise attribute storage. When `rt_mem_limit` is reached, segments are flushed to disk as `DiskChunk_c` instances.

**Sources:** [src/sphinxrt.cpp:84-94](), [src/sphinxrt.cpp:200-210](), [src/sphinxint.h:52]()

---

## Threading and Concurrency Model

Manticore uses a multi-threaded architecture with specialized roles and coroutines for concurrent query processing.

### Concurrency Primitives

- **ThreadRole**: Defines execution context via `std/threadrole.h` (e.g., `MainThread`, `HandlerThread`). [src/searchd.cpp:180-181]()
- **Coroutines**: Managed via `Coro::CurrentScheduler()` for non-blocking task execution. [src/sphinxrt.cpp:119]()
- **Task Dispatcher**: The `GlobalWorkPool()` manages background jobs and parallel processing. [src/sphinxrt.cpp:189-192]()

Manticore employs lock-free structures where possible and uses specialized background tasks like `taskmalloctrim` and `taskflushbinlog` to manage system resources.

For details, see [Thread Management and Concurrency](#2.3).

**Sources:** [src/searchd.cpp:63-70](), [src/searchd.cpp:180-181](), [src/sphinxrt.cpp:189-192]()

---

## Network Communication Infrastructure

The daemon serves client requests through multiple protocol handlers, supporting MySQL (SphinxQL), HTTP (JSON), and the legacy Binary API (SphinxAPI).

### Network Abstractions

- **Listeners**: Encapsulated in `Listener_t`, tracking protocol (`Proto_e`) and VIP status. [src/searchd.cpp:133](), [src/searchdaemon.h:188-198]()
- **Socket Wrappers**: Cross-platform abstractions like `sphSockRecv` and `sphSockSend`. [src/searchdaemon.h:86-88]()
- **Protocol Versions**: Versioning for search (`VER_COMMAND_SEARCH`), status, and cluster commands. [src/searchdaemon.h:145-164]()

### Protocol Ports

| Protocol | Default Port | File Reference |
|----------|--------------|----------------|
| SphinxAPI (Binary) | 9312 | [src/searchdaemon.h:105]() |
| SphinxQL (MySQL) | 9306 | [src/searchdaemon.h:106]() |

For details, see [Network Communication and Protocol Handlers](#2.4).

**Sources:** [src/searchdaemon.h:86-106](), [src/searchdaemon.h:145-164](), [src/searchdaemon.h:188-198]()

---

## Summary of Core Components

| Component | Location | Primary Responsibility |
|-----------|----------|------------------------|
| **searchd daemon** | [src/searchd.cpp]() | Process lifecycle, signal handling, listener management |
| **CSphIndex** | [src/sphinx.h]() | Abstract index interface and base logic |
| **RtIndex_c** | [src/sphinxrt.cpp]() | Real-time index management (RAM/Disk) |
| **indexer** | [src/indexer.cpp]() | Tool for building plain disk indexes |
| **Task Dispatcher** | [src/task_dispatcher.h]() | Parallel task execution and scheduling |

**Sources:** [src/searchd.cpp:13-60](), [src/sphinx.h:47-48](), [src/sphinxrt.cpp:13-50](), [src/indexer.cpp:13-30]()

---

