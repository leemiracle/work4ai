<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 2 Client-Server Interaction · fetched 2026-11-19 -->

# Client-Server Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/src/fdb/generated.go](bindings/go/src/fdb/generated.go)
- [documentation/sphinx/source/api-c.rst](documentation/sphinx/source/api-c.rst)
- [documentation/sphinx/source/api-common.rst.inc](documentation/sphinx/source/api-common.rst.inc)
- [documentation/sphinx/source/api-python.rst](documentation/sphinx/source/api-python.rst)
- [documentation/sphinx/source/api-ruby.rst](documentation/sphinx/source/api-ruby.rst)
- [documentation/sphinx/source/data-modeling.rst](documentation/sphinx/source/data-modeling.rst)
- [documentation/sphinx/source/developer-guide.rst](documentation/sphinx/source/developer-guide.rst)
- [fdbclient/DatabaseContext.cpp](fdbclient/DatabaseContext.cpp)
- [fdbclient/FDBTypes.cpp](fdbclient/FDBTypes.cpp)
- [fdbclient/NativeAPI.actor.cpp](fdbclient/NativeAPI.actor.cpp)
- [fdbclient/ReadYourWrites.actor.cpp](fdbclient/ReadYourWrites.actor.cpp)
- [fdbclient/include/fdbclient/DatabaseContext.h](fdbclient/include/fdbclient/DatabaseContext.h)
- [fdbclient/include/fdbclient/FDBTypes.h](fdbclient/include/fdbclient/FDBTypes.h)
- [fdbclient/include/fdbclient/IClientApi.h](fdbclient/include/fdbclient/IClientApi.h)
- [fdbclient/include/fdbclient/MultiVersionTransaction.h](fdbclient/include/fdbclient/MultiVersionTransaction.h)
- [fdbclient/include/fdbclient/NativeAPI.actor.h](fdbclient/include/fdbclient/NativeAPI.actor.h)
- [fdbclient/include/fdbclient/StorageServerInterface.h](fdbclient/include/fdbclient/StorageServerInterface.h)
- [fdbclient/include/fdbclient/ThreadSafeTransaction.h](fdbclient/include/fdbclient/ThreadSafeTransaction.h)
- [fdbclient/vexillographer/fdb.options](fdbclient/vexillographer/fdb.options)

</details>



This document describes how client applications communicate with the FoundationDB cluster, detailing the client-side components, network protocols, and transaction flow from client to server. For information about storage subsystems and internal server components, see [Storage Subsystems](#5) and [Cluster Management](#3).

## Overview of Client-Server Architecture

FoundationDB uses a multi-layered architecture for client-server interaction. Client applications communicate with the cluster through a client stack that translates application API calls into network requests to appropriate server components.

```mermaid
flowchart TD
    subgraph "Client Application"
        App["Application Code"]
        ClientAPI["Client API Layer"]
        MVCC["MultiVersionTransaction"]
        RYW["ReadYourWritesTransaction"]
        SKS["SpecialKeySpace"]
        NativeAPI["DatabaseContext"]
        FlowTrans["FlowTransport"]
    end

    subgraph "Server Components"
        GRVProxy["GRV Proxy"]
        Master["MasterServer"]
        CP["Commit Proxy"]
        Resolver["Resolver"]
        TLog["TLogServer"]
        SS["StorageServer"]
    end

    App --> ClientAPI
    ClientAPI --> MVCC
    MVCC --> RYW
    RYW --> SKS
    SKS --> NativeAPI
    NativeAPI --> FlowTrans
    
    FlowTrans --> GRVProxy
    FlowTrans --> Master
    FlowTrans --> CP
    FlowTrans --> SS
    
    GRVProxy --> Master
    CP --> Resolver
    CP --> TLog
    TLog --> SS
```

Sources: [fdbclient/NativeAPI.actor.cpp:21-113](), [fdbclient/ReadYourWrites.actor.cpp:21-50](), [fdbclient/include/fdbclient/DatabaseContext.h:174-210]().

## Client Stack Components

The client stack consists of several layers that provide different functionality:

| Layer | Responsibility | Key Classes |
|-------|----------------|-------------|
| Client API | Entry point for applications | `Database`, `Transaction` |
| MultiVersion | Manages different versions of client libraries | `MultiVersionDatabase`, `MultiVersionTransaction` |
| ThreadSafe | Provides thread safety for client operations | `ThreadSafeDatabase`, `ThreadSafeTransaction` |
| ReadYourWrites | Provides transaction isolation and consistency | `ReadYourWritesTransaction` |
| SpecialKeySpace | Manages system metadata keys | `SpecialKeySpace` |
| NativeAPI | Core client implementation | `DatabaseContext`, `Transaction` |

The client stack processes requests as follows:

1. Application code creates and uses `Transaction` objects through the API.
2. Transactions are processed through the stack layers.
3. Network requests are sent to appropriate server components.
4. Responses are returned through the stack to the application.

```mermaid
flowchart TD
    subgraph "Client API Layers"
        direction TB
        C_API["C API (fdb_c.h)"]
        Bindings["Language Bindings (Go, Python, etc.)"]
        IClientAPI["IClientAPI Interface"]
        ThreadSafe["ThreadSafeTransaction"]
        MultiVersion["MultiVersionTransaction"]
    end

    subgraph "Transaction Processing"
        direction TB
        RYW["ReadYourWritesTransaction"]
        SpecialKeys["SpecialKeySpace"]
        DatabaseContext["DatabaseContext"]
    end

    C_API --> IClientAPI
    Bindings --> IClientAPI
    IClientAPI --> MultiVersion
    MultiVersion --> ThreadSafe
    ThreadSafe --> RYW
    RYW --> SpecialKeys
    RYW --> DatabaseContext
    SpecialKeys --> DatabaseContext
```

Sources: [fdbclient/NativeAPI.actor.cpp:21-113](), [fdbclient/ReadYourWrites.actor.cpp:21-50](), [fdbclient/include/fdbclient/DatabaseContext.h:36-47](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]().

## DatabaseContext and Connection Establishment

The `DatabaseContext` class is the central client-side representation of the database connection. It maintains the client's view of the cluster state and handles communication with server components.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "Client API"
    participant DBContext as "DatabaseContext"
    participant Monitor as "MonitorLeader"
    participant Cluster as "Cluster Controller"
    
    Client->>API: createDatabase(connectionString)
    API->>DBContext: Database::createDatabase()
    DBContext->>Monitor: MonitorLeader(clientInfo)
    Monitor->>Cluster: Connect to coordinators
    Cluster-->>Monitor: Return ClientDBInfo
    Monitor-->>DBContext: Update client info
    DBContext-->>API: Return Database object
    API-->>Client: Return Database reference
```

The `DatabaseContext` stores:
1. Client connection information and cluster file [fdbclient/include/fdbclient/DatabaseContext.h:195-197]().
2. Location cache (`locationCache`) for key-to-server mapping [fdbclient/include/fdbclient/DatabaseContext.h:215-220]().
3. Server interfaces in `server_interf` map [fdbclient/include/fdbclient/DatabaseContext.h:232-233]().

For details, see [Native API](#2.1).

Sources: [fdbclient/NativeAPI.actor.cpp:150-191](), [fdbclient/include/fdbclient/DatabaseContext.h:174-250](), [fdbclient/include/fdbclient/NativeAPI.actor.h:93-132]().

## Read Path and Read-Your-Writes (RYW)

FoundationDB provides Read-Your-Writes semantics by default. This is implemented in the `ReadYourWritesTransaction` class, which manages a local `writeMap` and `readCache`.

```mermaid
flowchart TD
    subgraph "RYW Implementation [ReadYourWrites.actor.cpp]"
        RYW_Read["RYWImpl::read"]
        Cache["SnapshotCache"]
        WMap["WriteMap"]
    end

    subgraph "Native API [NativeAPI.actor.cpp]"
        DB_Get["DatabaseContext::getValue"]
        LocCache["locationCache"]
    end

    RYW_Read -->|"1. Check Local Writes"| WMap
    RYW_Read -->|"2. Check Local Cache"| Cache
    RYW_Read -->|"3. Fetch from Server"| DB_Get
    DB_Get -->|"4. Resolve SS"| LocCache
```

The `ReadYourWritesTransaction` layer:
- Tracks mutations locally before commit [fdbclient/ReadYourWrites.actor.cpp:96-110]().
- Merges results from storage servers with local uncommitted writes [fdbclient/ReadYourWrites.actor.cpp:113-138]().
- Manages `SnapshotCache` to avoid redundant network calls [fdbclient/ReadYourWrites.actor.cpp:118-124]().

For details, see [Read-Your-Writes Transactions](#2.2).

Sources: [fdbclient/ReadYourWrites.actor.cpp:32-161](), [fdbclient/NativeAPI.actor.cpp:150-160]().

## Special Key Space

The Special Key Space (SKS) provides a way for clients to interact with cluster metadata and management functions using standard K-V operations. These keys are prefixed with `\xff\xff/` or `\xff/`.

Key modules available in SKS:
- `\xff\xff/status/json`: Cluster status in JSON format.
- `\xff\xff/management/`: Management operations like exclusion.
- `\xff\xff/worker_interfaces/`: Information about active workers.

For details, see [Special Key Space](#2.3).

Sources: [fdbclient/ReadYourWrites.actor.cpp:25](), [fdbclient/include/fdbclient/FDBTypes.h:53-54]().

## C API and Language Bindings

FoundationDB provides a low-level C API (`fdb_c.h`) that serves as the foundation for all other language bindings (Python, Go, Java, etc.).

```mermaid
flowchart LR
    App["App Code"]
    Go["Go Binding"]
    Python["Python Binding"]
    C_API["C API (libfdb_c)"]
    TS["ThreadSafeTransaction"]
    Native["NativeAPI"]

    App --> Go
    App --> Python
    Go --> C_API
    Python --> C_API
    C_API --> TS
    TS --> Native
```

- **C API**: Defined in `api-c.rst` and implemented as a shim over the native C++ library [documentation/sphinx/source/api-c.rst:101-115]().
- **Multi-version Client**: Allows a single application to connect to different FDB cluster versions simultaneously [fdbclient/vexillographer/fdb.options:109-110]().
- **Language Bindings**: Provide idiomatic wrappers for Python [documentation/sphinx/source/api-python.rst:58-60](), Go [bindings/go/src/fdb/generated.go:30-34](), and others.

For details, see [C API and Bindings](#2.4) and [Language Bindings](#2.5).

Sources: [documentation/sphinx/source/api-c.rst:98-136](), [documentation/sphinx/source/api-python.rst:58-112](), [bindings/go/src/fdb/generated.go:21-40]().

## Transaction Options

Clients can configure transaction behavior using `TransactionOptions`. These are defined in `fdb.options` and translated into specific language binding methods.

| Option | Code | Description |
| :--- | :--- | :--- |
| `READ_YOUR_WRITES_DISABLE` | 10 | Disables RYW semantics. |
| `ACCESS_SYSTEM_KEYS` | 20 | Allows access to the `\xff` keyspace. |
| `RETRY_LIMIT` | 501 | Sets maximum retries for a transaction. |
| `TIMEOUT` | 500 | Sets a timeout in milliseconds. |

Sources: [fdbclient/vexillographer/fdb.options:232-260](), [fdbclient/include/fdbclient/NativeAPI.actor.h:158-183]().

---

