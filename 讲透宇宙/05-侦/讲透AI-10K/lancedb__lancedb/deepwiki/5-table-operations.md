<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 5 Table Operations · fetched 2026-11-19 -->

# Table Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Table.md](docs/src/js/classes/Table.md)
- [nodejs/__test__/table.test.ts](nodejs/__test__/table.test.ts)
- [nodejs/lancedb/table.ts](nodejs/lancedb/table.ts)
- [nodejs/src/table.rs](nodejs/src/table.rs)
- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)

</details>



## Purpose and Scope

This document covers the comprehensive set of operations available for working with LanceDB tables. Table operations include creating and opening tables, modifying data (add, update, delete, merge), managing schemas, version control, and optimization. This page focuses on the core table abstractions and operations available across all language bindings.

For specific implementation details of the query and search system, see [Query and Search System](#6). For indexing operations, see [Indexing System](#7). For information about establishing database connections, see [Connection and Database Management](#4).

---

## Table Architecture

LanceDB provides a unified table abstraction that works consistently across local datasets, remote cloud tables, and namespace-managed tables. The architecture centers on the `BaseTable` trait (Rust) or abstract class (Python/Node.js) with concrete implementations for different deployment modes.

### Core Abstraction Layer

```mermaid
graph TB
    subgraph "Table API Layer"
        Table["Table<br/>(User-Facing Wrapper)"]
        BaseTable["BaseTable Trait<br/>(Core Interface)"]
    end
    
    subgraph "Implementations"
        NativeTable["NativeTable<br/>(Lance Dataset)"]
        RemoteTable["RemoteTable<br/>(LanceDB Cloud)"]
        NamespaceTable["Table via<br/>LanceNamespaceDatabase"]
    end
    
    subgraph "Supporting Components"
        DatasetWrapper["DatasetConsistencyWrapper<br/>(lance::Dataset wrapper)"]
        EmbeddingRegistry["EmbeddingRegistry<br/>(Vector generation)"]
        Database["Database trait<br/>(Connection context)"]
    end
    
    Table --> BaseTable
    Table --> EmbeddingRegistry
    Table --> Database
    
    BaseTable --> NativeTable
    BaseTable --> RemoteTable
    BaseTable --> NamespaceTable
    
    NativeTable --> DatasetWrapper
    RemoteTable --> RestClient["RestfulLanceDbClient"]
    NamespaceTable --> LanceNamespace["LanceNamespace trait"]
    
    DatasetWrapper --> LanceDataset["lance::Dataset"]
```

**Sources:** [rust/lancedb/src/table.rs:510-624](), [rust/lancedb/src/table.rs:626-734](), [python/python/lancedb/table.py:557-807]()

### BaseTable Trait Definition

The `BaseTable` trait defines the core operations that all table implementations must support. It is the primary interface for polymorphism between local and remote storage backends.

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| **Metadata** | `name()`, `namespace()`, `id()`, `schema()` | Table identification and schema access |
| **Query Operations** | `create_plan()`, `query()`, `count_rows()` | Data retrieval and query execution |
| **Data Modification** | `add()`, `update()`, `delete()`, `merge_insert()` | Data manipulation operations |
| **Schema Management** | `add_columns()`, `alter_columns()`, `drop_columns()` | Schema evolution |
| **Index Operations** | `create_index()`, `list_indices()`, `drop_index()` | Index management |
| **Version Control** | `version()`, `checkout()`, `restore()`, `list_versions()` | Time travel and versioning |
| **Optimization** | `optimize()`, `tags()` | Table maintenance |

**Sources:** [rust/lancedb/src/table.rs:514-624](), [python/python/lancedb/_lancedb.pyi:158-214]()

### Table Wrapper Struct

The `Table` struct wraps a `BaseTable` implementation and provides additional functionality like embedding management. In Python, this is surfaced as `LanceTable`.

```mermaid
graph LR
    subgraph "Table Composition"
        Table["Table"]
        inner["inner: Arc&lt;dyn BaseTable&gt;"]
        database["database: Arc&lt;dyn Database&gt;"]
        embedding_registry["embedding_registry: Arc&lt;EmbeddingRegistry&gt;"]
    end
    
    Table --> inner
    Table --> database
    Table --> embedding_registry
    
    inner --> NativeOrRemote["NativeTable or RemoteTable"]
    database --> ConnContext["Connection context"]
    embedding_registry --> VectorGen["Automatic vector generation"]
```

**Sources:** [rust/lancedb/src/table.rs:626-634](), [rust/lancedb/src/table.rs:702-733](), [python/python/lancedb/table.py:23-24]()

---

## Table Lifecycle Operations

### Creating Tables

Tables are created through the database connection using `create_table()` or `create_empty_table()`. The process involves `TableDefinition` which tracks column kinds (Physical vs Embedding).

**Creation Modes (`CreateTableMode`):**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `Create` | Fails if table exists | Default, prevents accidental overwrites |
| `Overwrite` | Replaces existing table | Full table replacement |
| `ExistOk` | Opens existing or creates new | Idempotent table creation |

```mermaid
sequenceDiagram
    participant User
    participant Connection
    participant Database
    participant TableImpl as "NativeTable/RemoteTable"
    participant Storage
    
    User->>Connection: create_table(name, data, schema, mode)
    Connection->>Connection: sanitize_data(data, schema)
    Connection->>Connection: validate_schema()
    Connection->>Database: create_table_with_mode()
    
    alt mode == Create
        Database->>Storage: check_exists()
        alt exists
            Storage-->>Database: exists
            Database-->>User: Error: TableAlreadyExists
        else
            Storage-->>Database: not exists
        end
    else mode == Overwrite
        Database->>Storage: drop_table_if_exists()
    end
    
    Database->>Storage: write_initial_data()
    Database->>Storage: write_manifest()
    Database->>TableImpl: construct table instance
    TableImpl-->>User: Table
```

For details, see [Creating and Opening Tables](#5.2).

**Sources:** [rust/lancedb/src/table.rs:97-117](), [python/python/lancedb/table.py:161-196](), [python/python/lancedb/_lancedb.pyi:106-123]()

### Opening Tables

Opening an existing table loads metadata and establishes access. LanceDB supports `open_from_namespace` which uses `DescribeTableRequest` to resolve table locations.

**Key parameters:**
- `index_cache_size`: Size of in-memory index cache.
- `storage_options`: Backend-specific configuration (S3, Azure, etc.).

**Sources:** [rust/lancedb/src/table.rs:34-40](), [python/python/lancedb/_lancedb.pyi:124-131]()

### Closing Tables

Tables can be explicitly closed. In the Python FFI layer, `Table.close()` invalidates the internal `LanceDbTable` reference. In Node.js, `Table.close()` performs a similar operation by taking the inner table reference.

**Sources:** [python/src/table.rs:264-274](), [python/python/lancedb/table.py:126-130](), [nodejs/src/table.rs:63-65]()

---

## Data Operations

### Add Operation

The add operation appends data using the `AddDataBuilder`. It handles `NaNVectorBehavior` and `AddDataMode`.

```mermaid
graph TB
    AddStart["table.add(data)"]
    
    AddStart --> Builder["Create AddDataBuilder"]
    Builder --> Options["Set options<br/>- mode: append/overwrite<br/>- NaN handling"]
    
    Options --> Convert["Convert data to Arrow"]
    Convert --> EmbedCheck["Check for embedding columns"]
    
    EmbedCheck -->|Has embeddings| GenEmbeddings["Generate embeddings"]
    EmbedCheck -->|No embeddings| ValidateSchema["Validate schema"]
    
    GenEmbeddings --> ValidateSchema
    ValidateSchema --> SanitizeVectors["Handle bad vectors<br/>(error/drop/fill)"]
    
    SanitizeVectors --> WriteData["Write data to storage"]
    WriteData --> UpdateManifest["Atomic manifest update"]
    UpdateManifest --> Result["Return AddResult<br/>(version number)"]
```

For details, see [Data Operations](#5.3).

**Sources:** [rust/lancedb/src/table.rs:83-84](), [rust/lancedb/src/table.rs:170-184](), [python/src/table.rs:93-110]()

### Update Operation

The update operation modifies existing rows using SQL expressions through the `UpdateBuilder`.

**UpdateResult structure:**
```rust
pub struct UpdateResult {
    pub rows_updated: u64,
    pub version: u64,
}
```

**Sources:** [rust/lancedb/src/table.rs:95](), [python/src/table.rs:65-89]()

### Delete Operation

The delete operation removes rows matching a predicate. It returns a `DeleteResult` containing the number of rows deleted and the new version.

**Sources:** [rust/lancedb/src/table.rs:85](), [python/src/table.rs:112-136]()

### Merge Insert Operation

Merge insert provides UPSERT functionality through the `MergeInsertBuilder`. It supports complex clauses like `when_matched_update_all` and `when_not_matched_insert_all`. For LSM-style writes, `LsmWriteSpec` can be used to configure sharding and MemWAL behavior.

**Sources:** [rust/lancedb/src/table.rs:68](), [python/src/table.rs:138-172](), [python/python/lancedb/merge.py:62-63](), [nodejs/lancedb/table.ts:184-209]()

---

## Schema Operations

### Schema Evolution

LanceDB supports evolving the table schema through `add_columns`, `alter_columns`, and `drop_columns`. These operations return results indicating the new table version.

| Operation | Result Type |
|-----------|-------------|
| Add Columns | `AddColumnsResult` |
| Alter Columns | `AlterColumnsResult` |
| Drop Columns | `DropColumnsResult` |

For details, see [Schema Management](#5.4).

**Sources:** [rust/lancedb/src/table.rs:93](), [python/src/table.rs:174-235]()

---

## Version Control and Tags

### Time Travel and Tags

LanceDB implements a versioning system where every write creates a new `Version`. Users can `checkout` historical versions or `restore` the table to a previous state.

```mermaid
graph LR
    subgraph "Version Timeline"
        V1["Version 1"]
        V2["Version 2"]
        V3["Version 3"]
        Latest["Latest"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> Latest
    
    Tag1["Tag: 'prod'"] -.->|Reference| V2
    Tag2["Tag: 'test'"] -.->|Reference| V3
```

The `Tags` subsystem allows managing named references to versions. The `RemoteTable` implementation uses `RemoteTags` to interact with the cloud backend, ensuring consistency across distributed clients using freshness headers like `x-lancedb-min-version`.

For details, see [Version Control and Tags](#5.5).

**Sources:** [rust/lancedb/src/table.rs:18](), [rust/lancedb/src/table.rs:87](), [rust/lancedb/src/remote/table.rs:72-110](), [python/python/lancedb/_lancedb.pyi:194-198]()

---

## Optimization

The `optimize` operation performs maintenance tasks like compaction and pruning old versions.

**Optimization Actions:**
- `Compact`: Consolidates small files into larger ones.
- `Prune`: Removes old versions and unreferenced data files.
- `Cleanup`: Removes unverified data files.

**Sources:** [rust/lancedb/src/table.rs:91-92](), [python/src/table.rs:31-63](), [python/python/lancedb/_lancedb.pyi:208-213]()

---

