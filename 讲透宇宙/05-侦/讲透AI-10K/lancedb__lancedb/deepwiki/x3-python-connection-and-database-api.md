<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · extra page Python Connection and Database API · fetched 2026-11-19 -->

# Python Connection and Database API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/background_loop.py](python/python/lancedb/background_loop.py)
- [python/python/lancedb/common.py](python/python/lancedb/common.py)
- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)

</details>



This document covers the Python API for establishing connections to LanceDB databases and performing database-level operations. It describes the `connect()` factory function, the `DBConnection` interface, and its various implementations for local, remote, and namespace-based databases.

For information about table-level operations after establishing a connection, see [Table Operations](#5). For details on the PyO3 FFI layer that bridges Python to Rust, see [Python FFI Layer](#3.1.1).

## Overview

The Python SDK provides a unified connection interface that supports multiple deployment modes:

- **Local/OSS**: Direct filesystem or object storage access via `LanceDBConnection`.
- **Remote Cloud**: LanceDB Cloud API access via `RemoteDBConnection`.
- **Namespace-based**: Custom namespace implementations via `LanceNamespaceDBConnection`.

All connection types implement the `DBConnection` abstract interface, providing consistent methods for table management, namespace operations, and database administration.

Sources: [python/python/lancedb/db.py:79-80](), [python/python/lancedb/db.py:514-515](), [python/python/lancedb/remote/db.py:102-103](), [python/python/lancedb/namespace.py:212-213]()

## Connection Factory Functions

### Synchronous Connection

The `connect()` function is the primary entry point for establishing database connections. It automatically selects the appropriate connection implementation based on the URI scheme or the presence of namespace parameters:

Title: Connection Factory Flow
```mermaid
graph TB
    User["User Application"]
    ConnectFn["lancedb.connect()"]
    NamespaceCheck{"Namespace Parameters?"}
    URICheck{"URI Scheme?"}
    
    LocalConn["LanceDBConnection"]
    RemoteConn["RemoteDBConnection"]
    NSConn["LanceNamespaceDBConnection"]
    
    RustConnect["_lancedb.connect<br/>(Rust FFI)"]
    RemoteAPI["Remote REST API"]
    
    ListingDB["ListingDatabase<br/>(Rust)"]
    RemoteDB["RemoteDatabase<br/>(Rust)"]
    
    User -->|"connect(uri, ...)"| ConnectFn
    ConnectFn --> NamespaceCheck
    NamespaceCheck -->|"namespace_client_impl"| NSConn
    NamespaceCheck -->|"None"| URICheck
    
    URICheck -->|"db://"| RemoteConn
    URICheck -->|"file://, s3://, etc."| LocalConn
    
    LocalConn --> RustConnect
    RustConnect --> ListingDB
    
    RemoteConn --> RemoteAPI
    RemoteAPI --> RemoteDB
    
    ListingDB -.->|"returns"| LocalConn
    RemoteDB -.->|"returns"| RemoteConn
    
    LocalConn -.->|"DBConnection"| User
    RemoteConn -.->|"DBConnection"| User
    NSConn -.->|"DBConnection"| User
```

The `connect()` function performs routing to select the appropriate connection type. If `namespace_client_impl` is provided, it delegates to `connect_namespace()`. Otherwise, local URIs result in `LanceDBConnection` instances, while `db://` URIs create `RemoteDBConnection` instances.

Sources: [python/python/lancedb/db.py:514-611](), [python/python/lancedb/remote/db.py:105-180](), [python/python/lancedb/namespace.py:212-250]()

### Async Connection

The `connect_async()` function provides an asynchronous interface that returns an `AsyncConnection` wrapping the Rust connection:

| Function | Return Type | Use Case |
|----------|-------------|----------|
| `connect()` | `DBConnection` | Synchronous operations with automatic async bridging |
| `connect_async()` | `AsyncConnection` | Native async/await operations |

Both functions accept the same parameters but `connect_async()` returns a coroutine that must be awaited.

Sources: [python/python/lancedb/db.py:1061-1095]()

## Connection Parameters

### URI Schemes

The connection URI determines the storage backend and connection type:

| URI Pattern | Connection Type | Storage Backend |
|-------------|----------------|-----------------|
| `/local/path` or `file:///path` | `LanceDBConnection` | Local filesystem |
| `s3://bucket/path` | `LanceDBConnection` | AWS S3 |
| `gs://bucket/path` | `LanceDBConnection` | Google Cloud Storage |
| `az://container/path` | `LanceDBConnection` | Azure Blob Storage |
| `db://database_name` | `RemoteDBConnection` | LanceDB Cloud |

Sources: [python/python/lancedb/db.py:554-611](), [python/python/lancedb/remote/db.py:155-164]()

### Configuration Options

The `connect()` function accepts various parameters to configure the connection:

- **`read_consistency_interval`**: Controls how frequently the system checks for updates from other processes. `None` (default) means no consistency checks; `timedelta(seconds=0)` provides strong consistency. [python/python/lancedb/db.py:532-536]()
- **`storage_options`**: Dictionary of backend-specific configuration options. These are inherited by all tables but can be overridden per-table. [python/python/lancedb/db.py:541-543]()
- **`client_config`**: Used primarily for `RemoteDBConnection` to configure HTTP retries, timeouts, and headers. [python/python/lancedb/remote/db.py:112-122]()

Sources: [python/python/lancedb/db.py:514-552](), [python/python/lancedb/remote/db.py:105-165]()

## Connection Implementations

### Class Hierarchy

Title: Connection Class Relationships
```mermaid
classDiagram
    class DBConnection {
        <<abstract>>
        +table_names() Iterable~str~
        +list_tables() ListTablesResponse
        +create_table() Table
        +open_table() Table
        +drop_table()
        +list_namespaces() ListNamespacesResponse
        +create_namespace() CreateNamespaceResponse
        +drop_namespace() DropNamespaceResponse
        +describe_namespace() DescribeNamespaceResponse
    }
    
    class LanceDBConnection {
        -_conn: AsyncConnection
        -storage_options: Dict
        +__init__(uri, read_consistency_interval, storage_options, session)
        +uri: str
        +drop_database()
    }
    
    class RemoteDBConnection {
        -_conn: AsyncConnection
        -db_name: str
        -client_config: ClientConfig
        +__init__(db_url, api_key, region, host_override, ...)
    }
    
    class LanceNamespaceDBConnection {
        -_ns: LanceNamespace
        -storage_options: Dict
        +__init__(namespace, read_consistency_interval, storage_options, session)
    }
    
    class AsyncConnection {
        -_inner: Connection~Rust~
        +is_open() bool
        +close()
        +table_names() List~str~
        +create_table() NativeTable
        +open_table() NativeTable
        +drop_table()
    }
    
    DBConnection <|-- LanceDBConnection
    DBConnection <|-- RemoteDBConnection
    DBConnection <|-- LanceNamespaceDBConnection
    
    LanceDBConnection --> AsyncConnection
    RemoteDBConnection --> AsyncConnection
```

The abstract `DBConnection` class defines the standard interface. `LanceDBConnection` handles local and object storage connections, `RemoteDBConnection` manages LanceDB Cloud connections, and `LanceNamespaceDBConnection` delegates to custom namespace implementations. All synchronous implementations wrap `AsyncConnection` which bridges to Rust.

Sources: [python/python/lancedb/db.py:79-1058](), [python/python/lancedb/remote/db.py:102-560](), [python/python/lancedb/namespace.py:212-615]()

### LanceDBConnection

The `LanceDBConnection` class provides local and object storage database access:

**Initialization Flow:**
1. URI normalization and local path resolution. [python/python/lancedb/db.py:567-586]()
2. Directory creation for local paths. [python/python/lancedb/db.py:586]()
3. Async connection via `lancedb_connect()` Rust FFI. [python/python/lancedb/db.py:593-603]()
4. Wrapping in `AsyncConnection` with background event loop bridging. [python/python/lancedb/db.py:611]()

Sources: [python/python/lancedb/db.py:514-1058]()

### RemoteDBConnection

The `RemoteDBConnection` class provides LanceDB Cloud access:

**Initialization:**
- Validates `db://` URI scheme. [python/python/lancedb/remote/db.py:156-157]()
- Configures HTTP client with retry/timeout settings via `ClientConfig`. [python/python/lancedb/remote/db.py:119-153]()
- Establishes async connection to cloud API using `LOOP.run`. [python/python/lancedb/remote/db.py:170-180]()

Sources: [python/python/lancedb/remote/db.py:105-180]()

### LanceNamespaceDBConnection

The `LanceNamespaceDBConnection` class delegates to custom `LanceNamespace` implementations:

Title: Namespace Connection Flow
```mermaid
graph TB
    LanceNSConn["LanceNamespaceDBConnection"]
    NSImpl["LanceNamespace<br/>(DirectoryNamespace,<br/>RestNamespace, Custom)"]
    
    DescTable["describe_table()"]
    CreateEmpty["create_empty_table()"]
    
    TempConn["Temporary<br/>LanceDBConnection"]
    LanceTable["LanceTable"]
    
    StorageProvider["LanceNamespaceStorageOptionsProvider"]
    
    LanceNSConn -->|"delegates to"| NSImpl
    
    LanceNSConn -->|"1. get location"| DescTable
    DescTable -->|"location + storage_options"| LanceNSConn
    
    LanceNSConn -->|"or reserve new"| CreateEmpty
    CreateEmpty -->|"location + storage_options"| LanceNSConn
    
    LanceNSConn -->|"2. create with location"| TempConn
    TempConn -->|"3. create table"| LanceTable
    
    LanceNSConn -->|"4. attach"| StorageProvider
    StorageProvider -.->|"credential refresh"| NSImpl
```

The namespace connection resolves table locations through the namespace service, creates temporary `LanceDBConnection` instances for table operations, and attaches storage options providers for automatic credential refresh.

Sources: [python/python/lancedb/namespace.py:212-615](), [python/python/lancedb/namespace.py:46-49]()

## Database Operations

### Table Management

Core table operations delegate to Rust implementations through the FFI layer. 

#### create_table

Creates a new table with data or schema. It supports various data formats including pandas DataFrames, Arrow Tables, and Pydantic models.

**Modes:**
- `"create"`: Fails if table exists. [python/src/connection.rs:77]()
- `"overwrite"`: Replaces existing table. [python/src/connection.rs:78]()
- `"exist_ok"`: Opens existing table if present. [python/src/connection.rs:79]()

Sources: [python/python/lancedb/db.py:226-397](), [python/src/connection.rs:144-188]()

#### list_tables

Provides paginated table listing with proper response objects:

**Response Structure:**
- `tables`: List of table names.
- `page_token`: Token for retrieving next page.

Sources: [python/python/lancedb/db.py:228-256](), [python/src/connection.rs:124-140]()

### Namespace Operations

Namespaces provide hierarchical organization. Support varies by connection type (Local OSS vs. Cloud/Remote).

**Namespace Methods:**

- `list_namespaces`: List immediate child namespaces. [python/python/lancedb/db.py:82-108]()
- `create_namespace`: Create a new namespace. [python/python/lancedb/db.py:110-135]()
- `drop_namespace`: Drop an existing namespace. [python/python/lancedb/db.py:137-162]()

Sources: [python/python/lancedb/db.py:82-162](), [python/python/lancedb/remote/db.py:200-264]()

## Rust FFI Bridge

### Background Event Loop

LanceDB uses a background event loop to bridge synchronous Python calls with the asynchronous Rust core.

- **`BackgroundEventLoop` [python/python/lancedb/background_loop.py:11-38]()**: Initializes a new `asyncio` loop in a daemon thread.
- **`LOOP.run()` [python/python/lancedb/background_loop.py:30-36]()**: Schedules a coroutine on the background loop and waits for the result using `asyncio.run_coroutine_threadsafe`.

### Connection FFI

The connection creation flows from Python through the FFI layer into Rust:

- **`lancedb_connect()` [python/src/connection.rs:452-490]()**: PyO3 function that bridges Python parameters to the Rust `ConnectBuilder`.
- **`Connection` struct [python/src/connection.rs:35-49]()**: PyO3 class that holds the underlying Rust `LanceConnection`.

Sources: [python/src/connection.rs:35-490](), [python/python/lancedb/background_loop.py:11-39]()

## Code Entity Map

Title: Python to Rust Code Entity Mapping
```mermaid
graph TB
    subgraph "Python Module: lancedb"
        ConnectFn["connect()<br/>lancedb/db.py:514"]
        ConnectAsync["connect_async()<br/>lancedb/db.py:1061"]
    end
    
    subgraph "Python Classes: lancedb.db"
        DBConn["DBConnection<br/>db.py:79"]
        LanceConn["LanceDBConnection<br/>db.py:514"]
        AsyncConn["AsyncConnection<br/>db.py:1061"]
    end
    
    subgraph "Python Classes: lancedb.remote.db"
        RemoteConn["RemoteDBConnection<br/>remote/db.py:102"]
    end
    
    subgraph "Rust FFI: python/src/connection.rs"
        RustConnect["connect()<br/>connection.rs:452"]
        RustConnection["Connection struct<br/>connection.rs:35"]
        CreateTableFFI["Connection.create_table()<br/>connection.rs:144"]
    end
    
    subgraph "Rust Core: lancedb crate"
        RustConnCore["Connection<br/>lancedb::connection::Connection"]
        Database["Database trait<br/>lancedb::database::Database"]
    end
    
    ConnectFn -.->|"creates"| LanceConn
    ConnectFn -.->|"or creates"| RemoteConn
    ConnectAsync -.->|"creates"| AsyncConn
    
    LanceConn -->|"wraps"| AsyncConn
    RemoteConn -->|"wraps"| AsyncConn
    AsyncConn -->|"delegates to"| RustConnection
    
    RustConnection -->|"contains"| RustConnCore
    CreateTableFFI -->|"calls"| Database
```

This diagram maps the user-facing Python functions and classes to their underlying FFI and Rust implementations. The `connect()` function routes to different connection types, all of which delegate through the PyO3 FFI layer to the Rust core.

Sources: [python/python/lancedb/db.py:79-1095](), [python/python/lancedb/remote/db.py:102-180](), [python/src/connection.rs:35-490]()

---

