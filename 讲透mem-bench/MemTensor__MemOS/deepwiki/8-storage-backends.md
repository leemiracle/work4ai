<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 8 Storage Backends · fetched 2026-11-18 -->

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_modules/neo4j_example.py](examples/basic_modules/neo4j_example.py)
- [src/memos/api/config.py](src/memos/api/config.py)
- [src/memos/configs/graph_db.py](src/memos/configs/graph_db.py)
- [src/memos/graph_dbs/base.py](src/memos/graph_dbs/base.py)
- [src/memos/graph_dbs/factory.py](src/memos/graph_dbs/factory.py)
- [src/memos/graph_dbs/neo4j.py](src/memos/graph_dbs/neo4j.py)
- [src/memos/graph_dbs/neo4j_community.py](src/memos/graph_dbs/neo4j_community.py)
- [src/memos/graph_dbs/polardb.py](src/memos/graph_dbs/polardb.py)
- [src/memos/memories/textual/preference.py](src/memos/memories/textual/preference.py)
- [src/memos/memories/textual/simple_preference.py](src/memos/memories/textual/simple_preference.py)
- [src/memos/vec_dbs/milvus.py](src/memos/vec_dbs/milvus.py)
- [tests/graph_dbs/graph_dbs.py](tests/graph_dbs/graph_dbs.py)

</details>



This page documents the storage layer in MemOS, which provides persistence for textual memories, graph relationships, and vector embeddings. Storage backends implement a unified interface (`BaseGraphDB`) with multiple production-ready implementations including Neo4j, PolarDB, and PostgreSQL.

For information about higher-level memory operations and retrieval, see [Tree Text Memory](#6.5). For configuration details, see [Configuration System](#7).

---

## Backend Architecture Overview

MemOS abstracts storage behind the `BaseGraphDB` interface, allowing runtime selection of different database backends through configuration. All backends support graph operations (nodes/edges), vector similarity search, metadata filtering, and multi-tenancy.

**Storage Backend Selection Architecture**

```mermaid
graph TB
    subgraph "Memory Layer (Code Space)"
        TreeTextMemory["BaseTextMemory<br/>(textual/base.py)"]
        PreferenceMemory["PreferenceTextMemory<br/>(textual/preference.py)"]
    end
    
    subgraph "Factory Pattern"
        GraphStoreFactory["GraphStoreFactory<br/>(graph_dbs/factory.py)"]
        VecDBFactory["VecDBFactory<br/>(vec_dbs/factory.py)"]
    end
    
    subgraph "BaseGraphDB Interface<br/>(graph_dbs/base.py)"
        AddNode["add_node()<br/>add_nodes_batch()"]
        SearchEmbed["search_by_embedding()"]
        GetNode["get_node()<br/>get_nodes()"]
        AddEdge["add_edge()<br/>edge_exists()"]
    end
    
    subgraph "Backend Implementations"
        Neo4jEnterprise["Neo4jGraphDB<br/>(neo4j.py)<br/>Native vector index"]
        Neo4jCommunity["Neo4jCommunityGraphDB<br/>(neo4j_community.py)<br/>External VecDB"]
        PolarDB["PolarDBGraphDB<br/>(polardb.py)<br/>PostgreSQL + Apache AGE"]
        Postgres["PostgresGraphDB<br/>(postgres.py)<br/>Standard PG + pgvector"]
    end
    
    subgraph "External Vector Stores"
        Milvus["MilvusVecDB<br/>(vec_dbs/milvus.py)"]
        Qdrant["QdrantVecDB<br/>(vec_dbs/qdrant.py)"]
    end
    
    PreferenceMemory --> VecDBFactory
    VecDBFactory --> Milvus
    VecDBFactory --> Qdrant
    
    AddNode --> Neo4jEnterprise
    AddNode --> Neo4jCommunity
    AddNode --> PolarDB
    AddNode --> Postgres
    
    Neo4jCommunity --> Milvus
    Neo4jCommunity --> Qdrant
```

**Sources:** [src/memos/graph_dbs/base.py:11-210](), [src/memos/graph_dbs/factory.py:11-27](), [src/memos/graph_dbs/neo4j.py:99-114](), [src/memos/graph_dbs/polardb.py:125-134](), [src/memos/vec_dbs/factory.py:15-23]()

---

## BaseGraphDB Interface

The `BaseGraphDB` abstract class defines the contract all storage backends must implement. It provides methods for node management, edge operations, search/retrieval, and graph utilities. For details, see [Graph Database Architecture](#8.1).

**Core Interface Methods**

| Category | Methods | Purpose |
|----------|---------|---------|
| Node Management | `add_node()`, `add_nodes_batch()`, `update_node()`, `delete_node()` | Create, modify, and remove memory nodes [src/memos/graph_dbs/base.py:34-61]() |
| Node Retrieval | `get_node()`, `get_nodes()` | Fetch individual or bulk nodes [src/memos/graph_dbs/base.py:96-119]() |
| Edge Management | `add_edge()`, `delete_edge()`, `edge_exists()` | Manage relationships between memories [src/memos/graph_dbs/base.py:63-94]() |
| Graph Traversal | `get_neighbors()`, `get_path()`, `get_subgraph()` | Navigate memory graph structure [src/memos/graph_dbs/base.py:121-167]() |
| Search Operations | `search_by_embedding()`, `get_by_metadata()` | Vector similarity and metadata queries [src/memos/graph_dbs/base.py:169-204]() |

**Sources:** [src/memos/graph_dbs/base.py:34-210]()

---

## Multi-Tenancy and Isolation

All storage backends support two multi-tenancy isolation strategies, controlled by the `use_multi_db` configuration parameter in `BaseGraphDBConfig` subclasses.

### Multi-DB Mode (Physical Isolation)
Each tenant receives a dedicated database instance. This is typically used for strong isolation where `db_name` corresponds to a specific tenant or cube. In this mode, `user_name` is optional [src/memos/graph_dbs/neo4j.py:113-118](), [src/memos/configs/graph_db.py:25-40]().

### Shared-DB Mode (Logical Isolation)
All tenants share a single database with `user_name` metadata filtering. In this mode, `user_name` is required to isolate each tenant's data at the node level, and queries automatically enforce this in `WHERE` conditions [src/memos/graph_dbs/polardb.py:146-152](), [src/memos/configs/graph_db.py:41-45]().

**Sources:** [src/memos/graph_dbs/neo4j.py:113-127](), [src/memos/graph_dbs/polardb.py:138-152](), [src/memos/configs/graph_db.py:17-81]()

---

## Neo4j Backend

MemOS provides two Neo4j implementations. For details, see [Neo4j Backend](#8.2).

- **`Neo4jGraphDB`**: Designed for Enterprise Edition, utilizing native vector indexes (e.g., `vector.similarity.cosine()`) and multi-database features [src/memos/graph_dbs/neo4j.py:99-103]().
- **`Neo4jCommunityGraphDB`**: Designed for Community Edition. It avoids enterprise-only features by delegating vector operations to an external vector database (like Milvus or Qdrant) while keeping the graph structure in Neo4j [src/memos/graph_dbs/neo4j_community.py:22-37]().

**Sources:** [src/memos/graph_dbs/neo4j.py:99-141](), [src/memos/graph_dbs/neo4j_community.py:22-39]()

---

## PolarDB and PostgreSQL Backends

The SQL-based backends provide graph storage using extensions or standard relational schemas. For details, see [PolarDB and PostgreSQL Backends](#8.3).

- **PolarDB**: Uses the **Apache AGE** extension for graph operations and supports native vector types for similarity search [src/memos/graph_dbs/polardb.py:125-128](). It includes advanced connection pooling via `psycopg2.pool.ThreadedConnectionPool` [src/memos/graph_dbs/polardb.py:193]().
- **PostgreSQL**: A standard implementation using `pgvector` for vector operations and relational tables for nodes and edges [src/memos/configs/graph_db.py:190-200]().

**Sources:** [src/memos/graph_dbs/polardb.py:125-186](), [src/memos/configs/graph_db.py:190-205]()

---

## Vector Search Implementation

MemOS supports multiple vector search strategies depending on the backend. For details, see [Vector Search Implementation](#8.4).

**Vector Search Flow (Code Entities)**

```mermaid
graph LR
    Query["Query String"] --> Embedder["EmbedderFactory<br/>(embedders/factory.py)"]
    Embedder --> Vector["[float, float, ...]"]
    
    subgraph "Retrieval Strategies"
        Vector --> Native["search_by_embedding()<br/>(neo4j.py / polardb.py)"]
        Vector --> External["VecDBFactory.add()<br/>(vec_dbs/factory.py)"]
        Vector --> Hybrid["_hybrid_search()<br/>(vec_dbs/milvus.py)"]
    end
    
    Native --> DB1[("Neo4j / PolarDB")]
    External --> DB2[("Milvus / Qdrant")]
    Hybrid --> DB3[("Milvus (Dense + BM25)")]
```

- **Native Search**: `Neo4jGraphDB` and `PolarDBGraphDB` use built-in vector indexes and similarity functions [src/memos/graph_dbs/neo4j.py:142-156]().
- **External Search**: `Neo4jCommunityGraphDB` delegates to `BaseVecDB` implementations via `VecDBFactory` [src/memos/graph_dbs/neo4j_community.py:37]().
- **Hybrid Search**: `MilvusVecDB` supports both dense (FLOAT_VECTOR) and sparse (BM25) search for improved retrieval performance, combining them via `RRFRanker` or `WeightedRanker` [src/memos/vec_dbs/milvus.py:58-65](), [src/memos/vec_dbs/milvus.py:166-210]().

**Sources:** [src/memos/vec_dbs/milvus.py:35-81](), [src/memos/graph_dbs/neo4j_community.py:33-37](), [src/memos/vec_dbs/milvus.py:166-210]()

---

## Query Patterns and Optimization

Efficient retrieval is achieved through optimized query patterns and lifecycle management. For details, see [Query Patterns and Optimization](#8.5).

- **Batch Operations**: `add_nodes_batch` in both Neo4j and PolarDB implementations significantly reduces overhead when ingesting large memory sets [src/memos/graph_dbs/neo4j_community.py:119-200]().
- **Metadata Normalization**: Backends include utility functions like `_prepare_node_metadata` and `_sanitize_neo4j_metadata` to ensure data consistency [src/memos/graph_dbs/neo4j.py:23-47](), [src/memos/graph_dbs/neo4j.py:94-97]().
- **Warm-up and Health Checks**: `PolarDBGraphDBConfig` allows for `warm_up_on_startup_by_full` to reduce first-query latency by pre-planning SQL execution [src/memos/configs/graph_db.py:167-180]().

**Sources:** [src/memos/graph_dbs/polardb.py:165-186](), [src/memos/graph_dbs/neo4j_community.py:119-200](), [src/memos/graph_dbs/neo4j.py:23-47](), [src/memos/configs/graph_db.py:167-180]()

---

