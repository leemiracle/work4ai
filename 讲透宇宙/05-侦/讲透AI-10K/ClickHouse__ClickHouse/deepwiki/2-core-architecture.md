<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/jobs/scripts/fuzzer/run-fuzzer.sh](ci/jobs/scripts/fuzzer/run-fuzzer.sh)
- [docker/server/entrypoint.sh](docker/server/entrypoint.sh)
- [docs/ar/reference/settings/session-settings/load-balancing.mdx](docs/ar/reference/settings/session-settings/load-balancing.mdx)
- [docs/es/reference/settings/session-settings/load-balancing.mdx](docs/es/reference/settings/session-settings/load-balancing.mdx)
- [docs/fr/reference/settings/session-settings/load-balancing.mdx](docs/fr/reference/settings/session-settings/load-balancing.mdx)
- [docs/ja/reference/settings/session-settings/load-balancing.mdx](docs/ja/reference/settings/session-settings/load-balancing.mdx)
- [docs/ko/reference/settings/session-settings/load-balancing.mdx](docs/ko/reference/settings/session-settings/load-balancing.mdx)
- [docs/ko/reference/settings/session-settings/other.mdx](docs/ko/reference/settings/session-settings/other.mdx)
- [docs/pt-BR/reference/settings/session-settings/load-balancing.mdx](docs/pt-BR/reference/settings/session-settings/load-balancing.mdx)
- [docs/reference/settings/session-settings/load-balancing.mdx](docs/reference/settings/session-settings/load-balancing.mdx)
- [docs/reference/settings/session-settings/other.mdx](docs/reference/settings/session-settings/other.mdx)
- [docs/ru/reference/settings/session-settings/load-balancing.mdx](docs/ru/reference/settings/session-settings/load-balancing.mdx)
- [docs/zh/reference/settings/session-settings/load-balancing.mdx](docs/zh/reference/settings/session-settings/load-balancing.mdx)
- [docs/zh/reference/settings/session-settings/other.mdx](docs/zh/reference/settings/session-settings/other.mdx)
- [programs/benchmark/clickhouse-benchmark.cpp](programs/benchmark/clickhouse-benchmark.cpp)
- [programs/check-marks/check-marks.cpp](programs/check-marks/check-marks.cpp)
- [programs/client/clickhouse-client.cpp](programs/client/clickhouse-client.cpp)
- [programs/compressor/Compressor.cpp](programs/compressor/Compressor.cpp)
- [programs/compressor/clickhouse-compressor.cpp](programs/compressor/clickhouse-compressor.cpp)
- [programs/disks/CommandPackedIO.cpp](programs/disks/CommandPackedIO.cpp)
- [programs/docker-init/docker-init.cpp](programs/docker-init/docker-init.cpp)
- [programs/extract-from-config/ExtractFromConfig.cpp](programs/extract-from-config/ExtractFromConfig.cpp)
- [programs/extract-from-config/clickhouse-extract-from-config.cpp](programs/extract-from-config/clickhouse-extract-from-config.cpp)
- [programs/format/clickhouse-format.cpp](programs/format/clickhouse-format.cpp)
- [programs/install/Install.cpp](programs/install/Install.cpp)
- [programs/keeper-bench/KeeperBench.cpp](programs/keeper-bench/KeeperBench.cpp)
- [programs/keeper-bench/keeper-bench.cpp](programs/keeper-bench/keeper-bench.cpp)
- [programs/keeper-converter/clickhouse-keeper-converter.cpp](programs/keeper-converter/clickhouse-keeper-converter.cpp)
- [programs/keeper-data-dumper/KeeperDataDumper.cpp](programs/keeper-data-dumper/KeeperDataDumper.cpp)
- [programs/keeper-data-dumper/keeper-data-dumper.cpp](programs/keeper-data-dumper/keeper-data-dumper.cpp)
- [programs/keeper-utils/keeper-utils.cpp](programs/keeper-utils/keeper-utils.cpp)
- [programs/keeper/Keeper.cpp](programs/keeper/Keeper.cpp)
- [programs/local/LocalServer.cpp](programs/local/LocalServer.cpp)
- [programs/local/clickhouse-local.cpp](programs/local/clickhouse-local.cpp)
- [programs/obfuscator/Obfuscator.cpp](programs/obfuscator/Obfuscator.cpp)
- [programs/obfuscator/clickhouse-obfuscator.cpp](programs/obfuscator/clickhouse-obfuscator.cpp)
- [programs/packed-io/PackedIO.cpp](programs/packed-io/PackedIO.cpp)
- [programs/packed-io/packed-io.cpp](programs/packed-io/packed-io.cpp)
- [programs/server/Server.cpp](programs/server/Server.cpp)
- [programs/server/clickhouse-server.cpp](programs/server/clickhouse-server.cpp)
- [programs/su/clickhouse-su.cpp](programs/su/clickhouse-su.cpp)
- [programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp](programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp)
- [programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp](programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp)
- [programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp](programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp)
- [programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp](programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp)
- [src/Access/AccessControl.cpp](src/Access/AccessControl.cpp)
- [src/Access/AccessControl.h](src/Access/AccessControl.h)
- [src/Access/UsersConfigAccessStorage.cpp](src/Access/UsersConfigAccessStorage.cpp)
- [src/Access/UsersConfigAccessStorage.h](src/Access/UsersConfigAccessStorage.h)
- [src/Access/UsersConfigParser.h](src/Access/UsersConfigParser.h)
- [src/Compression/CompressionCodecLZ4.cpp](src/Compression/CompressionCodecLZ4.cpp)
- [src/Compression/CompressionCodecMultiple.cpp](src/Compression/CompressionCodecMultiple.cpp)
- [src/Compression/CompressionCodecMultiple.h](src/Compression/CompressionCodecMultiple.h)
- [src/Compression/CompressionCodecNone.cpp](src/Compression/CompressionCodecNone.cpp)
- [src/Compression/CompressionCodecNone.h](src/Compression/CompressionCodecNone.h)
- [src/Compression/CompressionCodecZSTD.cpp](src/Compression/CompressionCodecZSTD.cpp)
- [src/Compression/CompressionCodecZSTD.h](src/Compression/CompressionCodecZSTD.h)
- [src/Compression/CompressionCodecZXC.cpp](src/Compression/CompressionCodecZXC.cpp)
- [src/Compression/CompressionCodecZXC.h](src/Compression/CompressionCodecZXC.h)
- [src/Compression/ICompressionCodec.cpp](src/Compression/ICompressionCodec.cpp)
- [src/Compression/ICompressionCodec.h](src/Compression/ICompressionCodec.h)
- [src/Compression/getCompressionCodecForFile.cpp](src/Compression/getCompressionCodecForFile.cpp)
- [src/Compression/getCompressionCodecForFile.h](src/Compression/getCompressionCodecForFile.h)
- [src/Compression/registerCompressionCodecs.h](src/Compression/registerCompressionCodecs.h)
- [src/Core/Settings.cpp](src/Core/Settings.cpp)
- [tests/docker_scripts/stress_tests.lib](tests/docker_scripts/stress_tests.lib)

</details>



This document provides a high-level overview of the foundational systems that support all ClickHouse operations. These systems underpin the runtime environment, enabling configuration management, server lifecycle, client communication, and observability. Together, they form the essential infrastructure required for query processing, data storage, and operational monitoring.

This page serves as a parent guide linking to detailed child pages covering these components comprehensively.

---

## Configuration and Settings System

ClickHouse employs a layered and strongly typed settings framework governing server-wide, session-level, and query-specific behaviors. This system includes:

- **Settings Class Hierarchy**:  
  - `Settings`: Query/session-level settings controlling user-configurable query behavior [src/Core/Settings.h:111-125]().  
  - `ServerSettings`: Global server configuration parameters [src/Core/ServerSettings.h:91]().  
  - `FormatSettings`: Parameters defining input/output data formats [src/Formats/FormatSettings.h:1]().  
  - `MergeTreeSettings`: Table-specific settings for the MergeTree storage engine family [src/Storages/MergeTree/MergeTreeSettings.h:58-90]().

These classes follow a uniform interface model via a `BaseSettings` template pattern [src/Core/BaseSettings.h:5-15](). They support tracking changes with backward compatibility strategies through an embedded history.

- **Version Compatibility and Settings History**:  
  The `SettingsChangesHistory` mechanism maintains a versioned record of setting changes, enabling the `compatibility` parameter to emulate older ClickHouse versions by retroactively applying previous default values [src/Core/SettingsChangesHistory.cpp:28-70]().

- **Settings Propagation**:  
  The `Context` class manages hierarchical settings distribution: global context initialized at server startup, per-connection session contexts, and ephemeral per-query contexts with overrides [src/Interpreters/Context.cpp:418-500]().

For complete details, see the child page: [Configuration and Settings System](#2.1).

**Settings System Architecture**

```mermaid
graph TB
    subgraph "Settings System Entities"
        S["Settings (src/Core/Settings.h)"]
        SS["ServerSettings (src/Core/ServerSettings.h)"]
        FS["FormatSettings (src/Formats/FormatSettings.h)"]
        MTS["MergeTreeSettings (src/Storages/MergeTree/MergeTreeSettings.h)"]
        SCH["SettingsChangesHistory (src/Core/SettingsChangesHistory.cpp)"]
        CTX["Context (src/Interpreters/Context.h)"]
        COMP["compatibility setting"]
    end

    subgraph "Natural Language Concepts"
        UserConf["User Configuration Preferences"]
        BackCompat["Backward Compatibility with Older Versions"]
        Hierarchy["Settings Hierarchy: Global → Session → Query"]
    end

    COMP -- "triggers application of" --> SCH
    SCH -- "records changes for" --> S & SS & FS & MTS
    CTX -- "maintains and propagates" --> S & SS & FS & MTS
    UserConf -. "expressed via" .-> S
    BackCompat -. "enabled by" .-> COMP
    Hierarchy -. "embodied by" .-> CTX
```

Sources: [src/Core/Settings.h:111-125](), [src/Core/Settings.cpp:104-129](), [src/Core/SettingsChangesHistory.cpp:28-70](), [src/Interpreters/Context.cpp:418-500](), [src/Core/ServerSettings.h:91](), [src/Storages/MergeTree/MergeTreeSettings.h:58-90]()

---

## Server Initialization and Context Management

ClickHouse server startup proceeds through distinct phases to set up the runtime environment:

- **Global Context Creation**:  
  Via `Context::createGlobal()`, a singleton global context is created that holds shared resources like caches (`MarkCache`, `PrimaryIndexCache`), thread pools, and global settings [src/Interpreters/Context.cpp:450-500]().

- **Resource and Component Initialization**:  
  System components such as thread pools (`max_thread_pool_size`), caches, background executors, and system logs (`query_log`, `trace_log`, etc.) are initialized at this stage [programs/server/Server.cpp:76-102]().

- **Access Control Initialization and Metadata Loading**:  
  Role-Based Access Control (RBAC) systems are set up via `AccessControl` [src/Access/AccessControl.cpp:1-176](), followed by loading databases and tables metadata into `DatabaseCatalog` [programs/server/Server.cpp:88-92]().

- **Protocol Listeners Startup**:  
  Native TCP, HTTP, and other protocol listeners begin accepting connections [programs/server/Server.cpp:118-143]().

For a detailed stepwise workflow, refer to [Server Initialization and Context Management](#2.2).

**Server Startup and Resource Allocation**

```mermaid
graph TB
    subgraph "Server Startup Sequence"
        Start["Server::main() (programs/server/Server.cpp)"]
        LoadConf["ConfigProcessor::loadConfig()"]
        CreateGlobalCtx["Context::createGlobal() (src/Interpreters/Context.cpp)"]
        InitRes["Initialize thread pools, caches, executors"]
        InitAccess["AccessControl::init() (src/Access/AccessControl.cpp)"]
        LoadMetadata["DatabaseCatalog::loadMetadata() (src/Interpreters/loadMetadata.h)"]
        StartListeners["Start protocol listeners (TCP, HTTP, gRPC, etc.)"]
    end

    Start --> LoadConf --> CreateGlobalCtx --> InitRes --> InitAccess --> LoadMetadata --> StartListeners

    subgraph "Global Resources (src/Interpreters/Context.h)"
        MarkCache["MarkCache"]
        PrimaryIndexCache["PrimaryIndexCache"]
        ThreadPool["Thread pools (max_thread_pool_size, max_io_thread_pool_size)"]
        SystemLogs["SystemLogs (query_log, part_log, etc.)"]
    end

    InitRes --> MarkCache
    InitRes --> PrimaryIndexCache
    InitRes --> ThreadPool
    CreateGlobalCtx --> SystemLogs
```

Sources: [programs/server/Server.cpp:1-202](), [src/Interpreters/Context.cpp:1-173](), [src/Core/ServerSettings.cpp:120-160](), [src/Interpreters/Context.h:98-158]()

---

## Client-Server Communication

ClickHouse supports multiple client communication protocols to balance performance and compatibility:

- **Native TCP Protocol**:  
  The primary interface for client drivers, internal cluster communication, and tools like `clickhouse-client` [src/Server/TCPHandlerFactory.h:1](). Protocol handshake includes authentication and capability negotiation.

- **HTTP Interface**:  
  Serves APIs and SQL queries via HTTP POST and GET [src/Server/HTTPHandler.cpp:1]().

- **Auxiliary Protocols**:  
  Support for MySQL and PostgreSQL compatible protocols, SSH, gRPC, and Arrow Flight [programs/server/Server.cpp:137-143]().

- **Client Applications**:  
  - `clickhouse-client`: Interactive command-line client [programs/client/clickhouse-client.cpp:1]().  
  - `clickhouse-local`: Runs queries on local files without starting a full server [programs/local/clickhouse-local.cpp:1]().

Queries are parsed and executed via the `executeQuery` mechanism, which coordinates query lifecycle and response packet exchanges [src/Interpreters/executeQuery.cpp:1-150]().

For detailed protocol descriptions and client commands, see [Client-Server Communication](#2.3).

Sources: [src/Interpreters/executeQuery.cpp:130-150](), [programs/server/Server.cpp:109-143](), [src/Server/HTTPHandler.cpp:1](), [src/Server/TCPHandlerFactory.cpp:1]()

---

## System Logging and Monitoring

ClickHouse offers extensive observability features critical for understanding performance and troubleshooting:

- **ProfileEvents**:  
  High-frequency counters that track various operations such as query executions, IO operations, and buffer usage [src/Common/ProfileEvents.cpp:23-77]().

- **CurrentMetrics**:  
  Gauges representing instantaneous state, e.g., thread pool sizes or memory usage [src/Common/CurrentMetrics.cpp:1]().

- **SystemLogs**:  
  Various system tables storing historical records of queries (`query_log`), table parts (`part_log`), and metrics (`metric_log`), using MergeTree tables [src/Interpreters/Context.h:128-158]().

- **Logging Infrastructure**:   
  Built upon `OwnSplitChannel` and formatter abstractions, supporting asynchronous flush and structured JSON output [src/Common/ProfileEvents.cpp:1-12]().

For comprehensive explanations and integration with monitoring tools, see [System Logging and Monitoring](#2.4).

Sources: [src/Common/ProfileEvents.cpp:23-77](), [src/Interpreters/Context.h:128-158](), [src/Core/ServerSettings.cpp:67-75](), [src/Common/CurrentMetrics.cpp:1]()

---

## Access Control and Security

ClickHouse implements a robust Role-Based Access Control (RBAC) framework with multiple authentication methods.

- **RBAC Components**:  
  Users, roles, row policies, and quotas managed via `AccessControl` [src/Access/AccessControl.h:1]() and associated with contexts via `ContextAccess` [src/Access/ContextAccess.h:1]().

- **Authentication Methods**:  
  Support for password-based, JWT, LDAP, and Kerberos authentication mechanisms [src/Access/ExternalAuthenticators.h:1]().

- **AccessControl Manager**:  
  The `AccessControl` component validates and enforces permission checks while `ContextAccess` associates these rights with query execution contexts [src/Interpreters/Context.h:93-96]().

**Security and Access Management**

```mermaid
graph TB
    subgraph "Access Control Components"
        AC["AccessControl (src/Access/AccessControl.h)"]
        MAS["MultipleAccessStorage"]
        RAS["ReplicatedAccessStorage"]
        UCAS["UsersConfigAccessStorage (src/Access/UsersConfigAccessStorage.cpp)"]
        CA["ContextAccess (src/Access/ContextAccess.h)"]
    end

    subgraph "Auth Sources and Storage"
        UsersXML["users.xml"]
        LDAP["LDAP (src/Access/ExternalAuthenticators.h)"]
        ZooKeeper["ZooKeeper"]
    end

    AC --> MAS
    MAS --> UCAS
    MAS --> RAS
    UCAS --> UsersXML
    RAS --> ZooKeeper
    AC --> CA
    CA --> QueryContext["Query Context (src/Interpreters/Context.h)"]
```

For detailed documentation, see [Access Control and Security](#2.5).

Sources: [src/Interpreters/Context.h:93-96](), [src/Access/AccessControl.cpp:1-176](), [src/Access/UsersConfigAccessStorage.cpp:5-20](), [src/Access/ExternalAuthenticators.h:1]()

---

# Summary Diagram: Core Architecture Overview

**ClickHouse Core System Interconnect**

```mermaid
graph TB
    subgraph "Runtime Context System"
        Context["Context class (src/Interpreters/Context.h)"]
        GlobalCtx["Context::createGlobal() (src/Interpreters/Context.cpp)"]
        SessionCtx["Session Context"]
        QueryCtx["Query Context"]
    end

    subgraph "Settings System"
        Settings["Settings (src/Core/Settings.h)"]
        ServerSettings["ServerSettings (src/Core/ServerSettings.h)"]
        SettingsHistory["SettingsChangesHistory (src/Core/SettingsChangesHistory.cpp)"]
    end

    subgraph "Server Initialization"
        ServerMain["Server::main() (programs/server/Server.cpp)"]
        ResourceMgmt["Thread pools, caches, executors"]
        AccessCtrlInit["AccessControl::init()"]
        MetadataLoad["DatabaseCatalog::loadMetadata()"]
        Listeners["TCP, HTTP, gRPC listeners"]
    end

    subgraph "Client-Server Comm"
        ClickhouseClient["clickhouse-client"]
        ClickhouseLocal["clickhouse-local"]
        NativeTCP["TCP Protocol Handler"]
        HTTPAPI["HTTP API Handler"]
        ExecuteQuery["executeQuery (src/Interpreters/executeQuery.cpp)"]
    end

    subgraph "Logging and Metrics"
        ProfileEvents["ProfileEvents (src/Common/ProfileEvents.cpp)"]
        CurrentMetrics["CurrentMetrics (src/Common/CurrentMetrics.cpp)"]
        SystemLogs["SystemLogs (src/Interpreters/Context.h)"]
    end

    subgraph "Access and Security"
        AccessControl["AccessControl manager"]
        ContextAccess["ContextAccess (src/Access/ContextAccess.h)"]
        AuthMethods["Password, LDAP, Kerberos"]
    end

    ServerMain --> GlobalCtx --> ResourceMgmt --> AccessCtrlInit --> MetadataLoad --> Listeners
    GlobalCtx --> Context
    Context --> SessionCtx --> QueryCtx

    Settings --> Context
    ServerSettings --> Context
    SettingsHistory --> Settings

    ClickhouseClient --> NativeTCP --> ExecuteQuery
    ClickhouseLocal --> ExecuteQuery

    ExecuteQuery --> QueryCtx
    ExecuteQuery --> AccessControl
    AccessControl --> ContextAccess

    ProfileEvents --> SystemLogs
    CurrentMetrics --> SystemLogs

    AccessControl --> AuthMethods
```

Sources: [src/Interpreters/Context.cpp:1-500](), [programs/server/Server.cpp:1-202](), [src/Core/Settings.h:111-125](), [src/Core/SettingsChangesHistory.cpp:28-70](), [src/Interpreters/executeQuery.cpp:1-150](), [src/Common/ProfileEvents.cpp:23-77](), [src/Interpreters/Context.h:93-158]()

---

For further, in-depth exploration of each area, please consult the child pages:

- [Configuration and Settings System](#2.1)  
- [Server Initialization and Context Management](#2.2)  
- [Client-Server Communication](#2.3)  
- [System Logging and Monitoring](#2.4)  
- [Access Control and Security](#2.5)

---

