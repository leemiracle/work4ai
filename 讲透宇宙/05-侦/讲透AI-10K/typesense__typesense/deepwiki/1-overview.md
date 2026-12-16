<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [SHOWCASE.md](SHOWCASE.md)
- [assets/typesense_books_demo.gif](assets/typesense_books_demo.gif)
- [assets/typesense_logo.svg](assets/typesense_logo.svg)
- [assets/typesense_logo_dark.svg](assets/typesense_logo_dark.svg)
- [assets/typesense_medium.png](assets/typesense_medium.png)
- [cmake/Jemalloc.cmake](cmake/Jemalloc.cmake)
- [include/collection.h](include/collection.h)
- [include/cvt.h](include/cvt.h)
- [include/index.h](include/index.h)
- [src/collection.cpp](src/collection.cpp)
- [src/cvt.cpp](src/cvt.cpp)
- [src/index.cpp](src/index.cpp)
- [test/cvt_test.cpp](test/cvt_test.cpp)

</details>





This document provides a comprehensive introduction to Typesense, covering its purpose, core design principles, and high-level architecture. It serves as the entry point for understanding how Typesense works as a search engine system.

For detailed information about specific subsystems, see [Core Architecture](#2), [API and Request Handling](#3), [Search and Query Features](#4), [Data Structures and Storage](#5), and [System Components](#6).

## What is Typesense

Typesense is a fast, typo-tolerant search engine designed for building delightful search experiences. It provides an open-source alternative to proprietary search services like Algolia and ElasticSearch, with a focus on simplicity and developer experience.

**Key Characteristics:**
- **Fast**: Built in C++ and architected for low-latency (<50ms) instant searches [README.md:73-77]().
- **Typo-tolerant**: Handles typographical errors elegantly out-of-the-box using fuzzy search [README.md:75-75]().
- **Simple**: Designed with smart defaults that "just work" without extensive configuration [DESIGN.md:7-8]().
- **Feature-rich**: Supports text search, filtering, faceting, vector search, geo search, and more [README.md:73-97]().
- **RESTful**: Exposed through a clean RESTful API for direct consumption by web applications [DESIGN.md:43-43]().

Sources: [README.md:1-97](), [DESIGN.md:3-22]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        WebApps["Web Applications"]
        APIClients["API Client Libraries"]
        DirectHTTP["Direct HTTP Clients"]
    end
    
    subgraph "Typesense Server Core"
        HttpServer["HttpServer"]
        
        subgraph "API Layer"
            CoreAPI["core_api.cpp Handlers"]
            AuthManager["AuthManager"]
        end
        
        subgraph "Collection Management"
            CollectionManager["CollectionManager"]
            CollectionEntity["Collection Class (src/collection.cpp)"]
        end
        
        subgraph "Search Engine Core"
            IndexEntity["Index Class (src/index.cpp)"]
            ART["art_tree (String Index)"]
            NumIndex["NumericTrie (Range)"]
            VectorIndex["hnsw_index_t (Vector)"]
            FacetIndex["facet_index_t (Aggs)"]
        end
        
        subgraph "Storage & Persistence"
            StoreEntity["Store Class"]
            RocksDB[("RocksDB Engine")]
        end
    end
    
    subgraph "Distributed System"
        RaftServer["RaftServer"]
        BatchedIndexer["BatchedIndexer"]
    end
    
    WebApps --> HttpServer
    APIClients --> HttpServer
    DirectHTTP --> HttpServer
    
    HttpServer --> CoreAPI
    CoreAPI --> AuthManager
    CoreAPI --> CollectionManager
    
    CollectionManager --> CollectionEntity
    CollectionEntity --> IndexEntity
    
    IndexEntity --> ART
    IndexEntity --> NumIndex
    IndexEntity --> VectorIndex
    IndexEntity --> FacetIndex
    
    CollectionEntity --> StoreEntity
    StoreEntity --> RocksDB
    
    RaftServer --> BatchedIndexer
    BatchedIndexer --> CollectionEntity
```

**Core System Flow:**
1. **Request Processing**: HTTP requests arrive at the server and are routed through handlers with authentication via `AuthManager`.
2. **Collection Management**: `CollectionManager` coordinates access to individual `Collection` instances [src/collection.cpp:14-14]().
3. **Indexing & Search**: Each `Collection` uses an `Index` instance [include/collection.h:14-14]() that orchestrates multiple specialized index structures like `art_tree` for strings [include/index.h:9-9]() and `NumericTrie` for ranges [include/index.h:35-35]().
4. **Persistence**: All data flows through the `Store` abstraction layer [include/index.h:12-12]() to RocksDB for durability.
5. **Distribution**: Optional Raft consensus provides high availability through replication.

Sources: [README.md:73-97](), [src/collection.cpp:61-107](), [src/index.cpp:54-152](), [include/index.h:1-38]()

## Core Design Principles

Typesense's architecture is guided by several key design principles that shape its implementation:

```mermaid
graph LR
    subgraph "Design Philosophy"
        Simplicity["Simplicity<br/>(Smart defaults)"]
        TypoTolerance["Typo Tolerance<br/>(Built-in fuzzy)"]
        InMemory["In-Memory Focus<br/>(Primary data in RAM)"]
        ReadOptimized["Read Optimized<br/>(Search-centric)"]
        Availability["Availability over Consistency<br/>(HA priority)"]
    end
    
    subgraph "Code Implementation"
        ART_Trees["art.h / art.cpp"]
        JSONInput["nlohmann::json (Document)"]
        RocksDB_Storage["RocksDB (Persistence)"]
        RESTful_API["HTTP Handlers"]
        CollectionClass["Collection (src/collection.cpp)"]
        IndexClass["Index (src/index.cpp)"]
    end
    
    Simplicity --> JSONInput
    TypoTolerance --> ART_Trees
    InMemory --> ART_Trees
    ReadOptimized --> RocksDB_Storage
    Availability --> RESTful_API
    CollectionClass --> InMemory
    IndexClass --> TypoTolerance
```

**Key Technical Decisions:**

| Principle | Implementation | Rationale |
|-----------|----------------|-----------|
| **Typo Tolerance** | Adaptive Radix Tree (`art_tree`) [include/index.h:9-9]() | Memory-efficient trie enabling fast prefix and fuzzy matching [DESIGN.md:25-27](). |
| **Simplicity** | Schema-based JSON document indexing | Explicit field configuration with sensible defaults [DESIGN.md:28-29](). |
| **Performance** | In-memory primary structures + disk persistence | Fast reads with RocksDB for durability [DESIGN.md:12-13](). |
| **Search Focus** | RESTful API with search-specific operations | Direct consumption by web apps without complex query languages [DESIGN.md:43-43](). |
| **Availability** | Raft-based clustering [README.md:94-94]() | Eventual consistency preferred over strong consistency during partitions [DESIGN.md:20-21](). |

Sources: [DESIGN.md:3-46](), [include/index.h:54-152]()

## Document Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant HttpServer
    participant Collection
    participant Index
    participant Store
    
    Note over Client,Store: Document Indexing Process
    
    Client->>HttpServer: POST /collections/{name}/documents
    HttpServer->>Collection: add_document()
    
    par Parallel Index Updates
        Collection->>Index: index string (art_tree)
        Collection->>Index: index numeric (NumericTrie)
        Collection->>Index: index vector (hnsw_index_t)
        Collection->>Index: index facet (facet_index_t)
    end
    
    Collection->>Store: persist to RocksDB
    Store-->>Collection: confirmation
    Collection-->>Client: 201 Created
    
    Note over Client,Store: Search Query Process
    
    Client->>HttpServer: GET /search?q=...
    HttpServer->>Collection: search(search_args)
    
    Collection->>Index: run_search()
    
    par Multi-Index Search
        Index->>Index: art_search (fuzzy/prefix)
        Index->>Index: apply filters (filter_tree)
        Index->>Index: calculate facets
    end
    
    Index-->>Collection: ranked IDs
    Collection->>Store: fetch full document JSON
    Collection-->>Client: search response
```

This sequence shows how documents flow through the system. The `Index` class orchestrates specialized data structures like `art_tree` [include/index.h:76-78]() and `hnsw_index_t` [src/index.cpp:70-72]() to ensure low-latency responses.

Sources: [DESIGN.md:23-46](), [src/index.cpp:54-152](), [include/index.h:137-210]()

## Storage and Persistence Architecture

The storage layer provides a clean abstraction between the search engine and the underlying persistence mechanisms.

**Storage Responsibilities:**
- **Document Storage**: Raw JSON documents persisted for retrieval [DESIGN.md:30-30]().
- **Metadata Storage**: Collection schemas and settings [src/collection.cpp:61-94]().
- **Sequence Management**: Sequential document IDs (`next_seq_id`) for ordering and replication [src/collection.cpp:80-81]().
- **Replication Support**: Write-ahead logs for distributed synchronization via Raft [README.md:94-94]().

Sources: [src/collection.cpp:61-107](), [DESIGN.md:23-46](), [include/index.h:54-60]()

## System Deployment Patterns

Typesense supports multiple deployment configurations:

- **Single Node Deployment**: All components run in a single process. Suitable for development and smaller production workloads [README.md:96-96]().
- **High Availability Cluster**: Raft-based clustering with automatic failover for read operations [README.md:94-94]().
- **Managed Cloud Service**: Typesense Cloud provides managed hosting and scaling [README.md:22-22]().

For setup and configuration details, see [Getting Started](#1.1).

Sources: [README.md:1-100](), [DESIGN.md:44-46]()

---

