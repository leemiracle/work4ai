<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 4 Connection and Database Management · fetched 2026-11-19 -->

# Connection and Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)

</details>



This page documents how to establish connections to LanceDB and manage database instances across different deployment modes. LanceDB provides three primary database implementations to support various use cases: local filesystem databases (`ListingDatabase`), cloud-hosted databases (`RemoteDatabase`), and namespace-managed databases (`LanceNamespaceDatabase`). Each implementation provides the same table management interface while optimizing for different deployment scenarios.

## Page Organization

This page covers the connection and database layer. For information on working with tables once connected, see:

- **[Table Operations (5)](#)** - Creating, opening, and managing individual tables
- **[Query and Search (6)](#)** - Vector search, full-text search, and hybrid queries
- **[Indexing System (7)](#)** - Index types, creation, and optimization strategies

## Connection Architecture

LanceDB uses a factory pattern for connection establishment. The `connect()` function (or `connect_async()` in Python) analyzes the provided URI and creates the appropriate database implementation. All language bindings expose the same connection API surface.

**Diagram: Connection Factory Pattern**
```mermaid
graph TB
    subgraph "Connection Entry Points"
        PyConnect["lancedb.connect(uri)"]
        PyAsyncConnect["lancedb.connect_async(uri)"]
        JsConnect["connect(uri)"]
        RustConnect["lancedb::connect(uri)"]
    end
    
    subgraph "Connection Builder"
        ConnectBuilder["ConnectBuilder<br/>[connection.rs]"]
        ConnectRequest["ConnectRequest<br/>[connection.rs]"]
    end
    
    subgraph "Database Implementations"
        ListingDB["ListingDatabase<br/>[database/listing.rs]"]
        RemoteDB["RemoteDatabase<br/>[remote/db.rs]"]
        NamespaceDB["LanceNamespaceDatabase<br/>[database/namespace.rs]"]
    end
    
    subgraph "URI Patterns"
        LocalURI["/path/to/db<br/>file:///path/to/db"]
        CloudURI["s3://bucket/path<br/>gs://bucket/path<br/>az://container/path"]
        RemoteURI["db://dbname"]
        NamespaceURI["namespace://impl"]
    end
    
    PyConnect --> ConnectBuilder
    PyAsyncConnect --> ConnectBuilder
    JsConnect --> ConnectBuilder
    RustConnect --> ConnectBuilder
    
    ConnectBuilder --> ConnectRequest
    
    LocalURI --> ListingDB
    CloudURI --> ListingDB
    RemoteURI --> RemoteDB
    NamespaceURI --> NamespaceDB
    
    ConnectRequest --> ListingDB
    ConnectRequest --> RemoteDB
    ConnectRequest --> NamespaceDB
```

The connection establishment logic is primarily handled in `rust/lancedb/src/connection.rs`. In Python, the `connect` function serves as the primary entry point, delegating to either `lancedb_connect` (local/cloud) or `connect_namespace` [python/python/lancedb/db.py:47-51]().

| Parameter | Purpose | Applies To |
|-----------|---------|------------|
| `api_key` | Set LanceDB Cloud API key | Remote only |
| `region` | Set LanceDB Cloud region | Remote only |
| `host_override` | Override LanceDB Cloud host | Remote only |
| `storage_options` | Set object store options (S3, GCS, etc.) | Listing, Namespace |
| `read_consistency_interval` | Set consistency checking interval | Listing, Namespace |
| `client_config` | Configure HTTP client (timeouts, retries) | Remote only |

Sources: [rust/lancedb/src/connection.rs:21-35](), [python/python/lancedb/db.py:47-51](), [rust/lancedb/src/remote/db.rs:98-115]()

## Database Trait and Implementations

All database implementations in LanceDB implement the `Database` trait, providing a consistent interface for table management regardless of deployment mode.

**Diagram: Database Trait Implementation**
```mermaid
graph TB
    subgraph "Core Trait"
        DatabaseTrait["Database trait<br/>[database.rs]"]
    end
    
    subgraph "Implementations"
        ListingDatabase["ListingDatabase<br/>[database/listing.rs]"]
        RemoteDatabase["RemoteDatabase<br/>[remote/db.rs]"]
        NamespaceDatabase["LanceNamespaceDatabase<br/>[database/namespace.rs]"]
    end
    
    subgraph "Core Operations"
        table_names["table_names(request)"]
        create_table["create_table(request)"]
        open_table["open_table(request)"]
        drop_table["drop_table(name)"]
        list_namespaces["list_namespaces(request)"]
    end
    
    DatabaseTrait --> ListingDatabase
    DatabaseTrait --> RemoteDatabase
    DatabaseTrait --> NamespaceDatabase
    
    DatabaseTrait --> table_names
    DatabaseTrait --> create_table
    DatabaseTrait --> open_table
    DatabaseTrait --> drop_table
    DatabaseTrait --> list_namespaces
```

Sources: [rust/lancedb/src/database.rs:39-41](), [rust/lancedb/src/database/listing.rs:24-27](), [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/database/namespace.rs:63-85]()

## Database Implementations

### ListingDatabase

`ListingDatabase` is the default implementation for local and object storage deployments. It stores tables as folders in a directory and identifies them by the presence of Lance data [rust/lancedb/src/database/listing.rs:4-9]().

**Key Features:**
- **Direct Storage Access**: Tables are accessed directly from storage without intermediary services.
- **New Table Config**: Controls default behavior for newly created tables via `NewTableConfig` [rust/lancedb/src/database/listing.rs:49-66](), including `data_storage_version`, `enable_v2_manifest_paths`, and `enable_stable_row_ids`.
- **Read Consistency**: Supports different consistency levels via `ReadConsistency` [rust/lancedb/src/database/listing.rs:23]().

**Configuration Options** ([rust/lancedb/src/database/listing.rs:69-80]()):

| Option | Type | Purpose |
|--------|------|---------|
| `data_storage_version` | `LanceFileVersion` | Lance file format version for new tables |
| `enable_v2_manifest_paths` | `bool` | Use efficient manifest paths for object stores |
| `enable_stable_row_ids` | `bool` | Enable stable row IDs across compaction |
| `storage_options` | `HashMap` | Object store credentials and configuration |

Sources: [rust/lancedb/src/database/listing.rs:49-80](), [rust/lancedb/src/database/listing.rs:86-128]()

### RemoteDatabase

`RemoteDatabase` connects to LanceDB Cloud or LanceDB Enterprise via REST API. All operations are proxied through the remote service.

**Key Features:**
- **Client Configuration**: Control over timeouts and retries via `ClientConfig` [rust/lancedb/src/remote/db.rs:32-34]().
- **Table Caching**: Uses a `moka::future::Cache` to cache `RemoteTable` instances [rust/lancedb/src/remote/db.rs:203]().
- **Server Version Detection**: Supports feature flags like `support_multivector` or `support_blobs` based on server version [rust/lancedb/src/remote/db.rs:54-89]().

**Authentication:**
- API key, region, and optional host override are required for connection [rust/lancedb/src/remote/db.rs:98-115]().

Sources: [rust/lancedb/src/remote/db.rs:54-115](), [rust/lancedb/src/remote/db.rs:201-210]()

### LanceNamespaceDatabase

`LanceNamespaceDatabase` delegates table management to a pluggable namespace implementation from the `lance-namespace` crate [rust/lancedb/src/database/namespace.rs:4-10]().

**Key Features:**
- **Pluggable Backends**: Can connect to different namespace implementations (e.g., "dir", "rest") [rust/lancedb/src/database/namespace.rs:75-76]().
- **Managed Versioning**: Supports namespace-managed commits [rust/lancedb/src/database.rs:72-75]().
- **Server-Side Pushdown**: Can push down operations like `QueryTable` or `CreateTable` to the namespace server [rust/lancedb/src/database/namespace.rs:27-27]().

Sources: [rust/lancedb/src/database/namespace.rs:63-85](), [rust/lancedb/src/database.rs:60-75]()

## Namespace System

Namespaces provide hierarchical organization for tables. In the Python SDK, `DBConnection` provides the interface for namespace management [python/python/lancedb/db.py:79-196]().

**Namespace Operations:**

| Operation | Python Method | Purpose |
|-----------|---------------|---------|
| **List Namespaces** | `list_namespaces()` | List immediate child namespaces |
| **Create Namespace** | `create_namespace()` | Create a new namespace path |
| **Drop Namespace** | `drop_namespace()` | Delete a namespace |
| **Describe Namespace** | `describe_namespace()` | Get namespace properties |

**Namespace Identifier Format:**
Namespaces are represented as a list of strings (e.g., `["org", "project"]`). An empty list `[]` represents the root namespace [python/python/lancedb/db.py:107-108]().

Sources: [python/python/lancedb/db.py:79-196](), [rust/lancedb/src/database/namespace.rs:12-21]()

## Storage Configuration

Storage configuration controls how LanceDB accesses backends like S3, GCS, or Azure. These are passed as `storage_options` maps.

**Common Storage Options:**
- `aws_access_key_id` / `aws_secret_access_key`
- `azure_storage_account_name`
- `gcs_service_account_path`

**Storage Options Provider:**
For dynamic credential management (e.g., from a namespace service), LanceDB uses `StorageOptionsProvider` [rust/lancedb/src/connection.rs:64-73](). This allows injecting short-lived credentials into table operations dynamically.

Sources: [rust/lancedb/src/connection.rs:44-62](), [rust/lancedb/src/connection.rs:64-73](), [rust/lancedb/src/database/listing.rs:73-80]()

## Connection Configuration Examples

### Local and Object Storage
```python
import lancedb

# Local path
db = lancedb.connect("./data")

# S3 with options
db = lancedb.connect(
    "s3://my-bucket/db",
    storage_options={"aws_region": "us-west-2"}
)
```

### Remote (Cloud/Enterprise)
```python
db = lancedb.connect(
    "db://my_database",
    api_key="sk_...",
    region="us-east-1"
)
```

### Namespace-backed
```python
db = lancedb.connect_namespace(
    "dir", 
    {"root": "/tmp/ns"}
)
```

Sources: [python/python/lancedb/db.py:252-273](), [python/python/lancedb/remote/db.py:105-117](), [python/python/lancedb/namespace.py:46-49]()

---

