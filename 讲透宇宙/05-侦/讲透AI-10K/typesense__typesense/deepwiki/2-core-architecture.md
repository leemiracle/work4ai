<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/collection.h](include/collection.h)
- [include/collection_manager.h](include/collection_manager.h)
- [include/http_data.h](include/http_data.h)
- [include/http_server.h](include/http_server.h)
- [include/index.h](include/index.h)
- [include/raft_server.h](include/raft_server.h)
- [src/collection.cpp](src/collection.cpp)
- [src/collection_manager.cpp](src/collection_manager.cpp)
- [src/http_server.cpp](src/http_server.cpp)
- [src/index.cpp](src/index.cpp)
- [src/raft_server.cpp](src/raft_server.cpp)
- [src/typesense_server_utils.cpp](src/typesense_server_utils.cpp)
- [test/collection_manager_test.cpp](test/collection_manager_test.cpp)

</details>



This document provides an overview of Typesense's core architectural components and how they work together to deliver fast, typo-tolerant search capabilities. It covers the primary classes and subsystems that form the foundation of the search engine, including the collection management layer, indexing system, and data flow patterns.

## System Overview

Typesense follows a layered architecture where the `CollectionManager` acts as the central orchestrator, managing multiple `Collection` instances. Each collection contains an `Index` that houses specialized data structures for different field types. The system is designed for high-performance in-memory search with persistent storage through RocksDB.

```mermaid
graph TB
    subgraph "Collection Management Layer"
        CM["CollectionManager::get_instance()"]
        Collections["collections<br/>Map<string, shared_ptr<Collection>>"]
    end
    
    subgraph "Document & Schema Layer"
        Coll1["Collection<br/>- search_schema<br/>- fields<br/>- metadata"]
        Coll2["Collection<br/>- search_schema<br/>- fields<br/>- metadata"]
    end
    
    subgraph "Index Layer"
        Idx1["Index<br/>- search_index (ART)<br/>- numerical_index<br/>- vector_index (HNSW)"]
        Idx2["Index<br/>- search_index (ART)<br/>- numerical_index<br/>- vector_index (HNSW)"]
    end
    
    subgraph "Storage Layer"
        Store["Store<br/>(RocksDB Wrapper)"]
        RocksDB[("RocksDB<br/>Persistent Storage")]
    end
    
    subgraph "Distributed Layer"
        Raft["ReplicationState<br/>(braft::Node)"]
        HTTP["HttpServer<br/>(h2o)"]
    end
    
    CM --> Collections
    Collections --> Coll1
    Collections --> Coll2
    
    Coll1 --> Idx1
    Coll2 --> Idx2
    
    CM --> Store
    Coll1 --> Store
    Store --> RocksDB
    
    HTTP --> Raft
    Raft --> CM
```

Sources: [include/collection_manager.h:24-47](), [include/collection.h:92-106](), [include/index.h:54-60](), [src/raft_server.cpp:35-151]()

## Core Components

### Collection Manager
The `CollectionManager` is a singleton class that serves as the central coordinator for all collections. It manages the collection lifecycle, including creation, loading from disk, and deletion. It also holds references to the `AuthManager` for API key validation and the global `ThreadPool`. The `CollectionManager` is responsible for persisting collection metadata and handling symlinks/aliases.

For details, see [Collection Manager](#2.2).

Sources: [include/collection_manager.h:24-57](), [src/collection_manager.cpp:127-167]()

### Collection and Index System
The `Collection` class represents a dataset and its associated schema. It acts as a bridge between the document ingestion pipeline and the underlying `Index`. The `Index` class manages the in-memory data structures, including Adaptive Radix Trees (ART) for text, HNSW graphs for vectors, and NumericTries for range indexing.

For details, see [Collection and Index System](#2.1).

Sources: [src/collection.cpp:73-119](), [src/index.cpp:54-152]()

### Schema Definition and Field Management
Typesense uses a strict but flexible schema system. Fields are defined with types (e.g., `string`, `int32`, `float[]`) and indexing options (e.g., `facet`, `index`, `infix`). The `field` struct and `search_schema` (a `tsl::htrie_map`) manage these definitions. The system supports dynamic fields and nested objects.

For details, see [Schema Definition and Field Management](#2.3).

Sources: [src/collection.cpp:43-52](), [src/collection.cpp:136-148](), [src/collection_manager.cpp:137-167]()

### Server Initialization and Distributed System
The server is built on the `h2o` HTTP library. High availability is achieved via a Raft consensus implementation (`ReplicationState`) using the `braft` library. This ensures that collection metadata and document writes are consistent across a cluster. The `HttpServer` handles incoming requests and routes them to the appropriate `core_api` handlers.

For details, see [Server Initialization and Distributed System](#2.4).

Sources: [src/http_server.cpp:18-47](), [src/raft_server.cpp:35-151](), [src/typesense_server_utils.cpp:81-132]()

## Data Flow Architecture

### Request Processing Flow
This diagram bridges the network layer to the internal search logic.

```mermaid
graph TD
    Client["Client Request"] -- "HTTP" --> H2O["HttpServer::on_accept()"]
    H2O -- "Routing" --> CoreAPI["core_api_handler"]
    CoreAPI -- "Write Op" --> Raft["ReplicationState::apply()"]
    CoreAPI -- "Read Op" --> CM["CollectionManager::get_collection()"]
    
    Raft -- "Commit" --> FSM["ReplicationState::on_apply()"]
    FSM -- "Update" --> Coll["Collection::add()"]
    
    CM --> CollSearch["Collection::search()"]
    CollSearch --> IdxSearch["Index::run_search()"]
```

Sources: [src/http_server.cpp:50-63](), [src/raft_server.cpp:148-151](), [src/collection.cpp:1869-1900]()

### Document Ingestion Flow
This diagram shows how a JSON document is transformed into searchable index entries.

```mermaid
sequenceDiagram
    participant API as Core API
    participant Coll as Collection
    participant Idx as Index
    participant Store as RocksDB
    
    API->>Coll: add_document(json)
    Coll->>Coll: validate_and_flatten()
    Coll->>Store: put(seq_id, json_string)
    Coll->>Idx: index_field_in_memory()
    Idx->>Idx: ART::insert() (Text)
    Idx->>Idx: HNSW::addPoint() (Vector)
    Idx->>Idx: NumericTrie::insert() (Range)
```

Sources: [src/collection.cpp:513-632](), [src/index.cpp:575-698](), [src/index.cpp:89-97]()

## Threading and Concurrency

Typesense uses a shared-nothing architecture for many search operations but relies on specific locks for metadata and sequence ID generation:

| Entity | Lock Type | File |
| :--- | :--- | :--- |
| `CollectionManager` | `std::shared_mutex mutex` | [include/collection_manager.h:28]() |
| `Collection` | `std::shared_mutex mutex` | [include/collection.h:355]() |
| `Index` | `std::shared_mutex mutex` | [include/index.h:6]() |

The `ThreadPool` initialized in `HttpServer` is used to handle concurrent search queries and parallel background indexing tasks. [src/http_server.cpp:25]()

Sources: [src/http_server.cpp:25](), [include/collection_manager.h:28](), [include/collection.h:355](), [include/index.h:6]()

## Storage and Persistence

Typesense uses RocksDB as its persistent backing store. While search is performed in-memory, every write is persisted.

- **Metadata**: Collection schemas and system state are stored with specific key prefixes like `CollectionManager::NEXT_COLLECTION_ID_KEY` (`$CI`) or `Collection::COLLECTION_META_KEY` (e.g., `$CM_collection1`). [include/collection_manager.h:90](), [src/collection.cpp:138-139]()
- **Documents**: Stored as serialized JSON strings indexed by a `sequence_id`. [src/collection.cpp:1745-1800]()
- **Raft Log**: The replication log is persisted to disk to allow for recovery and follower synchronization. [src/raft_server.cpp:108-112]()

Sources: [include/collection_manager.h:90-93](), [src/raft_server.cpp:108-112](), [src/collection.cpp:1745-1800]()

---

