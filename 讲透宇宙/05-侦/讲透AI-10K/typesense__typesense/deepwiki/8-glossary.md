<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/art.h](include/art.h)
- [include/collection.h](include/collection.h)
- [include/field.h](include/field.h)
- [include/filter.h](include/filter.h)
- [include/filter_result_iterator.h](include/filter_result_iterator.h)
- [include/index.h](include/index.h)
- [src/art.cpp](src/art.cpp)
- [src/collection.cpp](src/collection.cpp)
- [src/field.cpp](src/field.cpp)
- [src/filter.cpp](src/filter.cpp)
- [src/filter_result_iterator.cpp](src/filter_result_iterator.cpp)
- [src/index.cpp](src/index.cpp)
- [test/art_test.cpp](test/art_test.cpp)
- [test/collection_all_fields_test.cpp](test/collection_all_fields_test.cpp)
- [test/collection_filtering_test.cpp](test/collection_filtering_test.cpp)
- [test/collection_nested_fields_test.cpp](test/collection_nested_fields_test.cpp)
- [test/collection_sorting_test.cpp](test/collection_sorting_test.cpp)
- [test/collection_specific_test.cpp](test/collection_specific_test.cpp)
- [test/filter_test.cpp](test/filter_test.cpp)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Typesense engine. It serves as a technical reference for engineers to map natural language concepts to their specific implementations in the C++ source code.

## Core System Entities

### Collection
The top-level organizational unit in Typesense, analogous to a table in a relational database. A `Collection` contains a schema, metadata, and an `Index` instance that manages the actual document data.
*   **Implementation**: Defined in `Collection` class [include/collection.h:61-145]().
*   **Data Flow**: When a document is added via `Collection::add` [src/collection.cpp:106-121](), it is validated, assigned a `seq_id`, and then passed to the internal `Index` for structural indexing.
*   **Key Files**: `src/collection.cpp`(), `include/collection.h`().

### Index
The engine that manages the in-memory data structures for a specific collection. It coordinates multiple specialized sub-indexes (ART, HNSW, Numeric Tries) to provide search, filter, and sort capabilities.
*   **Implementation**: `Index` class [include/index.h:54-152]().
*   **Role**: Acts as the primary orchestrator for search execution through the `Index::search` method [src/index.cpp:1-24]().
*   **Key Files**: `src/index.cpp`(), `include/index.h`().

### CollectionManager
A singleton orchestrator responsible for the lifecycle of all collections in the system. It handles collection creation, loading from disk, and schema updates.
*   **Implementation**: `CollectionManager` class [src/collection_manager.cpp:22-30]().
*   **Key Functions**: `init_collection` [src/collection_manager.cpp:26-30]() (initializes a collection from metadata) and `create_collection` [src/collection_manager.cpp:174-175]().
*   **Key Files**: `src/collection_manager.cpp`(), `include/collection_manager.h`().

## Indexing & Search Terms

### ART (Adaptive Radix Tree)
The primary data structure used for indexing string fields to support prefix search and typo tolerance.
*   **Implementation**: `art_tree` [include/art.h:9-10]().
*   **Usage**: Initialized for every string field in `Index::Index` [src/index.cpp:75-78]().
*   **Key Files**: `src/art.cpp`(), `include/art.h`().

### HNSW (Hierarchical Navigable Small World)
The graph-based index used for high-performance vector (nearest neighbor) searches.
*   **Implementation**: `hnsw_index_t` [src/index.cpp:70-71]().
*   **Usage**: Managed within the `vector_index` map in the `Index` class [include/index.h:32]().
*   **Key Files**: `src/index.cpp`(), `include/vector_query_ops.h`().

### Posting List
A list of document identifiers (specifically `seq_id`s) associated with a particular token or term. Typesense uses an optimized `posting_list_t` that supports compression and efficient merging.
*   **Implementation**: `posting_list_t` [include/posting_list.h:22]().
*   **Data Structure**: Uses `id_list_t` for storing the actual sequence IDs [include/id_list.h:28]().
*   **Key Files**: `src/posting_list.cpp`(), `include/posting_list.h`().

### seq_id (Sequence ID)
An internal, monotonically increasing `uint32_t` assigned to every document within a collection. All internal indexes (ART, Numeric Tries, etc.) store `seq_id`s rather than the user-provided string `id`.
*   **Reference**: Managed by `next_seq_id` in `Collection` [src/collection.cpp:61-81]().

## Mapping: Natural Language to Code Entities

The following diagram bridges high-level search concepts to the specific classes and functions that implement them.

**Search Execution Pipeline**
```mermaid
graph TD
    subgraph "API Layer"
        A["HTTP Request"] --> B["HttpServer::on_accept"]
        B --> C["core_api::handle_search"]
    end

    subgraph "Orchestration"
        C --> D["Collection::search"]
        D --> E["search_args (Struct)"]
    end

    subgraph "Index Execution"
        E --> F["Index::search"]
        F --> G["art_search (Text)"]
        F --> H["NumericTrie::find (Filters)"]
        F --> I["hnswlib::searchKnn (Vectors)"]
    end

    subgraph "Result Processing"
        G & H & I --> J["Topster::insert (Ranking)"]
        J --> K["Collection::get_documents_json"]
    end
```
Sources: [src/http_server.cpp:49-62](), [include/index.h:137-210](), [src/index.cpp:64-97](), [src/collection.cpp:106-121]()

## Data Structures & Domain Concepts

### Field & Schema
The `field` struct defines the properties of a document attribute, such as its type, whether it is faceted, or if it should be indexed for infix search.
*   **Implementation**: `field` struct [include/field.h:116-174]().
*   **Field Types**: Supported types include `STRING`, `INT32`, `FLOAT`, `GEOPOINT`, and their array counterparts [include/field.h:19-39]().
*   **Key Files**: `src/field.cpp`(), `include/field.h`().

### Filter Tree
A recursive structure used to represent complex boolean filter expressions (e.g., `(a AND b) OR c`).
*   **Implementation**: `filter_node_t` [include/filter.h:157]().
*   **Execution**: Evaluated using the `filter_result_iterator_t` to lazily or eagerly fetch matching `seq_id`s [src/filter_result_iterator.cpp:1-18]().
*   **Key Files**: `src/filter.cpp`(), `src/filter_result_iterator.cpp`().

### Facet Index
Specialized structures used to compute counts for field values during search. Typesense uses a combination of `facet_index_t` and `facet_map_t`.
*   **Implementation**: `facet_index_t` [include/facet_index.h:62]().
*   **Initialization**: Triggered if a field has `facet: true` in the schema [src/index.cpp:109-112]().
*   **Key Files**: `src/facet_index.cpp`(), `include/facet_index.h`().

### Store
The persistence abstraction layer, primarily wrapping RocksDB, used to store the raw document JSON and Raft logs.
*   **Implementation**: `Store` class [include/store.h:12]().
*   **Usage**: Injected into `Collection` and `Index` during initialization [src/collection.cpp:81]().

## System Components

**Collection & Index Initialization**
```mermaid
graph LR
    subgraph "System Startup"
        Start["run_server"] --> CM["CollectionManager::load"]
    end

    subgraph "Object Graph"
        CM --> COLL["Collection Object (Collection)"]
        COLL --> IDX["Index Object (Index)"]
        IDX --> ART["art_tree (Text Index)"]
        IDX --> NT["NumericTrie (Range Index)"]
        IDX --> HNSW["hnsw_index_t (Vector Index)"]
        COLL --> ST["Store (RocksDB)"]
    end
```
Sources: [src/collection_manager.cpp:26-30](), [src/index.cpp:54-97](), [src/collection.cpp:61-94]()

### Raft Server
The component handling distributed consensus and replication across multiple Typesense nodes.
*   **Implementation**: `RaftServer` class [src/raft_server.cpp:11]().
*   **Role**: Ensures that collection metadata and document writes are consistent across the cluster.
*   **Key Files**: `src/raft_server.cpp`(), `include/raft_server.h`().

### HTTP Server
The H2O-based server that handles incoming REST API requests.
*   **Implementation**: `HttpServer` class [src/http_server.cpp:17-47]().
*   **Handler**: Uses `catch_all_handler` to route requests to the `core_api` layer [src/http_server.cpp:28]().
*   **Key Files**: `src/http_server.cpp`(), `include/http_server.h`().

### Topster
A template class used for maintaining the "Top K" results during search, handling the ranking and sorting logic.
*   **Implementation**: `Topster<KV>` [include/topster.h:179]().
*   **Usage**: Used in `search_args` to collect hits from different index lookups [include/index.h:179-180]().