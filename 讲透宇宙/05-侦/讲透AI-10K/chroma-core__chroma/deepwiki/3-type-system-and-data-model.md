<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 3 Type System and Data Model · fetched 2026-11-19 -->

# Type System and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/db/impl/grpc/client.py](chromadb/db/impl/grpc/client.py)
- [chromadb/db/impl/grpc/server.py](chromadb/db/impl/grpc/server.py)
- [chromadb/db/mixins/sysdb.py](chromadb/db/mixins/sysdb.py)
- [chromadb/db/system.py](chromadb/db/system.py)
- [chromadb/proto/convert.py](chromadb/proto/convert.py)
- [chromadb/test/api/test_schema.py](chromadb/test/api/test_schema.py)
- [chromadb/test/api/test_schema_e2e.py](chromadb/test/api/test_schema_e2e.py)
- [chromadb/types.py](chromadb/types.py)
- [clients/new-js/packages/chromadb/src/api/sdk.gen.ts](clients/new-js/packages/chromadb/src/api/sdk.gen.ts)
- [clients/new-js/packages/chromadb/src/api/types.gen.ts](clients/new-js/packages/chromadb/src/api/types.gen.ts)
- [rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql](rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql)
- [rust/sqlite/src/helpers.rs](rust/sqlite/src/helpers.rs)
- [rust/sqlite/src/lib.rs](rust/sqlite/src/lib.rs)
- [rust/sqlite/src/table.rs](rust/sqlite/src/table.rs)
- [rust/types/src/collection_schema.rs](rust/types/src/collection_schema.rs)
- [rust/types/src/record.rs](rust/types/src/record.rs)
- [rust/types/src/segment_scope.rs](rust/types/src/segment_scope.rs)
- [rust/types/src/validators.rs](rust/types/src/validators.rs)

</details>



## Purpose and Scope

This document describes ChromaDB's type system and data model, which define how data is structured, validated, and stored throughout the system. It covers the fundamental types (IDs, embeddings, metadata), the tenant/database/collection hierarchy, the schema configuration system, and how records flow through operations.

For information about specific collection configuration options and index types, see [Collection Types and Schema Configuration](#3.1). For details on metadata structures and validation, see [Record and Metadata Types](#3.2). For query filtering and ranking expressions, see [Query Expression System](#3.3).

## Multi-Tenant Hierarchy

ChromaDB organizes data in a three-level hierarchy: **Tenant → Database → Collection**. This structure enables multi-tenancy with isolation boundaries at each level.

```mermaid
graph TB
    subgraph "Multi-Tenant Hierarchy"
        Tenant["Tenant<br/>(name: str)"]
        Database["Database<br/>(id: UUID, name: str, tenant: str)"]
        Collection["Collection<br/>(id: UUID, name: str,<br/>tenant: str, database: str)"]
    end
    
    Tenant -->|"owns many"| Database
    Database -->|"contains many"| Collection
    
    subgraph "Collection Contents"
        Records["Records<br/>(id, embedding, metadata,<br/>document, uri)"]
        Segments["Segments<br/>(vector, metadata, record)"]
    end
    
    Collection -->|"stores"| Records
    Collection -->|"backed by"| Segments
```

**Sources:** [chromadb/types.py:41-52](), [chromadb/types.py:202-211]()

### Tenant

A `Tenant` represents the top-level isolation boundary.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Unique tenant identifier |

**Sources:** [chromadb/types.py:208-210]()

### Database

A `Database` belongs to a tenant and groups collections:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique database identifier |
| `name` | `str` | Database name |
| `tenant` | `str` | Parent tenant name |

**Sources:** [chromadb/types.py:202-206]()

### Collection

A `Collection` is the primary container for records. Each collection has a unique configuration defining its indexes and schema.

**Sources:** [chromadb/types.py:70-115]()

## Collection Data Model

The `Collection` class is the central model for transport, serialization, and storage.

```mermaid
graph LR
    subgraph "Collection Structure [chromadb/types.py]"
        CollectionModel["Collection Class"]
        
        subgraph "Identity Fields"
            ID["id: UUID"]
            Name["name: str"]
            Tenant["tenant: str"]
            Database["database: str"]
        end
        
        subgraph "Configuration Fields"
            Schema["serialized_schema:<br/>Optional[Dict[str, Any]]"]
            ConfigJSON["configuration_json:<br/>Dict[str, Any]"]
            Metadata["metadata:<br/>Optional[Dict[str, Any]]"]
            Dimension["dimension:<br/>Optional[int]"]
            Version["version: int"]
        end
        
        subgraph "Internal Fields"
            LogPosition["log_position: int"]
        end
    end
    
    CollectionModel --> ID
    CollectionModel --> Name
    CollectionModel --> Tenant
    CollectionModel --> Database
    CollectionModel --> Schema
    CollectionModel --> ConfigJSON
    CollectionModel --> Metadata
    CollectionModel --> Dimension
    CollectionModel --> Version
    CollectionModel --> LogPosition
```

**Sources:** [chromadb/types.py:70-90]()

### Collection Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique collection identifier |
| `name` | `str` | Collection name |
| `tenant` | `str` | Parent tenant |
| `database` | `str` | Parent database |
| `serialized_schema` | `Optional[Dict]` | The new Schema configuration [rust/types/src/collection_schema.rs:131-157]() |
| `configuration_json` | `Dict[str, Any]` | Serialized `CollectionConfiguration` (HNSW/SPANN/EF) |
| `metadata` | `Optional[Metadata]` | User-provided metadata |
| `dimension` | `Optional[int]` | Vector dimensionality |
| `version` | `int` | Collection version for optimistic concurrency |
| `log_position` | `int` | Write-ahead log sequence position |

**Sources:** [chromadb/types.py:76-89]()

## Fundamental Data Types

ChromaDB uses a consistent set of types across Python and Rust implementations for representing records and their components.

### Core Type Mappings

```mermaid
graph TB
    subgraph "Natural Language / Client Space"
        InputID["ID: string"]
        InputEmb["Embedding: float[]"]
        InputMeta["Metadata: object"]
        InputDoc["Document: string"]
        InputURI["URI: string"]
    end

    subgraph "Code Entity Space (Python/JS)"
        PyID["ID (str)"]
        PyEmb["Vector (np.ndarray)"]
        PyMeta["Metadata (Dict)"]
        PyDoc["Document (str)"]
        PyURI["URI (str)"]
    end

    subgraph "System Representation (Rust/Protobuf)"
        RustID["String"]
        RustVec["chroma_proto::Vector"]
        RustMeta["UpdateMetadata (HashMap)"]
        RustDoc["String (via metadata)"]
        RustURI["String (via metadata)"]
    end

    InputID --> PyID --> RustID
    InputEmb --> PyEmb --> RustVec
    InputMeta --> PyMeta --> RustMeta
    InputDoc --> PyDoc --> RustDoc
    InputURI --> PyURI --> RustURI
```

**Sources:** [chromadb/base_types.py:24-37](), [chromadb/proto/convert.py:53-68](), [rust/types/src/metadata.rs:15-60](), [rust/types/src/record.rs:18-21]()

### Type Definitions Table

| Type Name | Python Type | Rust Type | Description |
|-----------|-------------|-----------|-------------|
| `ID` | `str` | `String` | Unique record identifier |
| `Vector` | `np.ndarray` | `Vec<f32>` | Dense vector embedding |
| `Metadata` | `Dict[str, Any]` | `HashMap<String, MetadataValue>` | Key-value metadata |
| `Document` | `str` | `String` | Text document content, stored as a special metadata key |
| `URI` | `str` | `String` | URI associated with the record, stored as a special metadata key |
| `Operation` | `Enum` | `chroma_proto::Operation` | ADD, UPDATE, UPSERT, DELETE |

**Sources:** [chromadb/base_types.py:24-37](), [chromadb/proto/convert.py:89-100](), [rust/types/src/record.rs:18-21]()

## Metadata Type System

Metadata supports primitive types and specialized structures like sparse vectors. Keys are validated to prevent collision with system-reserved keys.

### Metadata Constraints and Validation
- **Reserved Prefixes**: Metadata keys cannot start with `#` or `$` as these are reserved for system use [rust/types/src/validators.rs:94-104]().
- **Special Keys**: `#document` and `#embedding` are used internally for indexing [rust/types/src/collection_schema.rs:154-155]().
- **Value Types**: Supported types include `string`, `int`, `float`, `bool`, and `sparse_vector` [rust/types/src/collection_schema.rs:137-142]().

**Sources:** [rust/types/src/validators.rs:94-119](), [rust/types/src/collection_schema.rs:131-157]()

## Schema System

Collections use a `Schema` to define field types and index configurations. This enables advanced indexing like Full-Text Search (FTS) and hybrid dense/sparse search.

```mermaid
graph TB
    subgraph "Schema Structure [rust/types/src/collection_schema.rs]"
        SchemaObj["Schema Class"]
        
        subgraph "Defaults"
            DefStr["StringValueType"]
            DefInt["IntValueType"]
            DefFloat["FloatValueType"]
            DefBool["BoolValueType"]
            DefVec["FloatListValueType"]
            DefSparseVec["SparseVectorValueType"]
        end
        
        subgraph "Key Overrides"
            DocKey["#document: StringValueType<br/>(FTS Enabled)"]
            EmbKey["#embedding: FloatListValueType<br/>(Vector Index Enabled)"]
        end
    end
    
    SchemaObj --> DefStr
    SchemaObj --> DefInt
    SchemaObj --> DefFloat
    SchemaObj --> DefBool
    SchemaObj --> DefVec
    SchemaObj --> DefSparseVec
    SchemaObj --> Key Overrides
```

**Sources:** [rust/types/src/collection_schema.rs:131-157](), [chromadb/test/api/test_schema.py:79-151]()

### Index Configuration Types
ChromaDB supports multiple index types, configurable through the schema:
- **VectorIndex**: Supports `HNSW` and `SPANN` [rust/types/src/collection_schema.rs:10-14]().
- **FTSIndex**: Enabled on the `#document` key for full-text search [rust/types/src/collection_schema.rs:154]().
- **InvertedIndex**: Available for `string`, `int`, `float`, and `bool` metadata types [rust/types/src/collection_schema.rs:148-151]().
- **SparseVectorIndex**: Configurable for specific keys to enable sparse vector search [rust/types/src/collection_schema.rs:147]().

**Sources:** [rust/types/src/collection_schema.rs:144-151](), [rust/types/src/spann_configuration.rs:100-146]()

## Record Operations and Payloads

Data is submitted to the API via specific payload structures that group IDs, embeddings, and metadata.

### AddCollectionRecordsPayload
Used for adding records in batches. All arrays must have the same length [clients/new-js/packages/chromadb/src/api/types.gen.ts:19-31]().

| Field | Type | Description |
|-------|------|-------------|
| `ids` | `Array<string>` | Unique identifiers |
| `embeddings` | `EmbeddingsPayload` | Raw f32 arrays or base64 strings |
| `metadatas` | `Array<HashMap>` | Associated metadata |
| `documents` | `Array<string>` | Text content |
| `uris` | `Array<string>` | URIs associated with the records |

**Sources:** [clients/new-js/packages/chromadb/src/api/types.gen.ts:19-31]()

### Conditional Transaction Operations
Chroma supports atomic operations through `ConditionalTransactionOperationPayload`, allowing `add`, `update`, `upsert`, and `delete` within a single transaction [clients/new-js/packages/chromadb/src/api/types.gen.ts:196-208]().

**Sources:** [clients/new-js/packages/chromadb/src/api/types.gen.ts:196-208]()

---

For information about specific collection configuration options and index types, see [Collection Types and Schema Configuration](#3.1). For details on metadata structures and validation, see [Record and Metadata Types](#3.2). For query filtering and ranking expressions, see [Query Expression System](#3.3).

---

