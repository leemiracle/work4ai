<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 5 Storage Backends · fetched 2026-11-13 -->

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mem0/configs/prompts.py](mem0/configs/prompts.py)
- [mem0/configs/vector_stores/baidu.py](mem0/configs/vector_stores/baidu.py)
- [mem0/configs/vector_stores/chroma.py](mem0/configs/vector_stores/chroma.py)
- [mem0/configs/vector_stores/databricks.py](mem0/configs/vector_stores/databricks.py)
- [mem0/configs/vector_stores/faiss.py](mem0/configs/vector_stores/faiss.py)
- [mem0/configs/vector_stores/langchain.py](mem0/configs/vector_stores/langchain.py)
- [mem0/configs/vector_stores/qdrant.py](mem0/configs/vector_stores/qdrant.py)
- [mem0/configs/vector_stores/redis.py](mem0/configs/vector_stores/redis.py)
- [mem0/vector_stores/base.py](mem0/vector_stores/base.py)
- [mem0/vector_stores/chroma.py](mem0/vector_stores/chroma.py)
- [mem0/vector_stores/faiss.py](mem0/vector_stores/faiss.py)
- [mem0/vector_stores/qdrant.py](mem0/vector_stores/qdrant.py)
- [tests/configs/test_prompts.py](tests/configs/test_prompts.py)
- [tests/vector_stores/test_chroma.py](tests/vector_stores/test_chroma.py)
- [tests/vector_stores/test_faiss.py](tests/vector_stores/test_faiss.py)
- [tests/vector_stores/test_qdrant.py](tests/vector_stores/test_qdrant.py)

</details>



Storage backends provide the persistent storage layer for Mem0's memory system. These backends store memory embeddings, metadata, and raw content, enabling semantic similarity search and hybrid retrieval. The architecture separates vector-based storage from relational history tracking and graph-based relational storage (covered in [Entity Linking and Graph Memory](#4)).

This page covers the high-level storage architecture, common interfaces, and the provider ecosystem. For detailed indexing strategies, see [Vector Stores Overview](#5.1). For provider-specific guides, see [Vector Store Providers](#5.2). For configuration parameters, see [Vector Store Configuration](#5.3). For audit logging and temporal queries, see [History and Audit Trails](#5.4).

## Architecture Overview

The storage layer is built on a provider-agnostic factory pattern implemented in `VectorStoreFactory` [mem0/utils/factory.py:66-67](). This allows Mem0 to support over 20 vector database implementations through a unified interface. The core `Memory` class orchestrates these backends to perform CRUD operations on facts [mem0/memory/main.py:27-27]().

### Storage System Component Relationships

```mermaid
graph TB
    subgraph "Core Memory System"
        ["Memory"] -- "uses" --> ["VectorStoreFactory"]
        ["Memory"] -- "uses" --> ["SQLiteManager"]
    end
    
    subgraph "Factory Layer"
        ["VectorStoreFactory"] -- "instantiates" --> ["VectorStoreBase"]
    end
    
    subgraph "Provider Implementations"
        ["VectorStoreBase"] <|-- ["FAISS"]
        ["VectorStoreBase"] <|-- ["Qdrant"]
        ["VectorStoreBase"] <|-- ["ChromaDB"]
    end

    style ["Memory"] stroke-width:2px
    style ["VectorStoreFactory"] stroke-width:2px
    style ["VectorStoreBase"] stroke-dasharray: 5 5
```

Sources: [mem0/utils/factory.py:66-67](), [mem0/vector_stores/base.py:4-4](), [mem0/vector_stores/faiss.py:127-127](), [mem0/vector_stores/qdrant.py:29-29](), [mem0/vector_stores/chroma.py:23-23]()

### Common Interface

All vector store providers inherit from `VectorStoreBase` [mem0/vector_stores/base.py:4-4](), ensuring consistent behavior across different database engines. For details on common operations, filter grammar, and normalized scoring, see [Vector Stores Overview](#5.1).

```mermaid
classDiagram
    class VectorStoreBase {
        <<abstract>>
        +create_col(name, vector_size, distance) None
        +insert(vectors, payloads, ids) None
        +search(query, vectors, top_k, filters) List
        +update(vector_id, vector, payload) None
        +delete(vector_id) None
        +get(vector_id) Any
        +list(filters, top_k) List
        +keyword_search(query, top_k, filters) List
        +search_batch(queries, vectors_list, top_k, filters) List
    }
    
    class FAISS {
        -index: faiss.Index
        -docstore: dict
        +create_col(name, distance) None
        +_load(index_path, docstore_path) None
    }

    class Qdrant {
        -client: QdrantClient
        -collection_name: str
        +create_col(vector_size, on_disk, distance) None
        +_encode_bm25(text) SparseVector
    }
    
    class VectorStoreFactory {
        +create(type, config) VectorStoreBase
    }
    
    VectorStoreBase <|-- FAISS
    VectorStoreBase <|-- Qdrant
    VectorStoreFactory ..> VectorStoreBase : creates
```

Sources: [mem0/vector_stores/base.py:1-100](), [mem0/vector_stores/faiss.py:127-160](), [mem0/vector_stores/qdrant.py:29-92](), [mem0/utils/factory.py:66-67]()

## Vector Stores Overview and Providers

Mem0 abstracts vector database engines behind `VectorStoreBase`, allowing seamless integration with local files, cloud services, and enterprise platforms. 

*   **Vector Store Abstraction:** Defines core methods such as `insert`, `search`, `update`, `delete`, and `keyword_search` [mem0/vector_stores/base.py:11-68](). It also enforces normalized scoring where distance metrics are converted to similarity scores in the range `[0, 1]` [mem0/vector_stores/base.py:19-24]().
*   **Provider Ecosystem:** Supports 24+ vector store implementations, including FAISS (`FAISSConfig`) [mem0/configs/vector_stores/faiss.py:6-15](), Qdrant (`QdrantConfig`) [mem0/configs/vector_stores/qdrant.py:6-24](), ChromaDB (`ChromaDbConfig`) [mem0/configs/vector_stores/chroma.py:6-21](), and Redis (`RedisDBConfig`) [mem0/configs/vector_stores/redis.py:4-9]().

For comprehensive details on all implementations, see [Vector Store Providers](#5.2).

Sources: [mem0/vector_stores/base.py:11-68](), [mem0/configs/vector_stores/faiss.py:6-15](), [mem0/configs/vector_stores/qdrant.py:6-24](), [mem0/configs/vector_stores/chroma.py:6-21](), [mem0/configs/vector_stores/redis.py:4-9]()

## Vector Store Configuration and Security

Vector stores are configured using Pydantic models that enforce parameter validation, dimension auto-detection, and connection validation.

*   **Configuration Models:** Each provider supplies a dedicated configuration schema (e.g., `FAISSConfig` [mem0/configs/vector_stores/faiss.py:6-15](), `QdrantConfig` [mem0/configs/vector_stores/qdrant.py:6-24](), `ChromaDbConfig` [mem0/configs/vector_stores/chroma.py:6-21]()). These validate distance strategies, connection endpoints, and extra fields.
*   **Security & Deserialization:** Local file stores implement security mitigations, such as FAISS utilizing `SafeUnpickler` to restrict deserialization to basic Python types (dict, list, str, int, float, bool, tuple, None) and prevent arbitrary code execution [mem0/vector_stores/faiss.py:34-60]().

For detailed configuration parameters, connection validation, and migration guides, see [Vector Store Configuration](#5.3).

Sources: [mem0/configs/vector_stores/faiss.py:6-15](), [mem0/configs/vector_stores/qdrant.py:6-24](), [mem0/configs/vector_stores/chroma.py:6-21](), [mem0/vector_stores/faiss.py:34-60]()

## History and Audit Trails

While vector stores handle semantic retrieval, the system manages relational tracking and versioning through dedicated history and audit components.

*   **History Tracking:** Records modifications (ADD, UPDATE, DELETE) across memory lifecycles to maintain complete audit trails.
*   **Message Buffers & Relational Managers:** SQLite and other relational managers handle thread-safe local persistence and migrations.

For complete documentation on `SQLiteManager`, Supabase history managers, migration systems, and message buffers, see [History and Audit Trails](#5.4).

Sources: [mem0/vector_stores/base.py:1-100]()

## Next Steps

- **[Vector Stores Overview](#5.1)** — Deep dive into the `VectorStoreBase` abstraction, common operations, filter grammar, and normalized scoring.
- **[Vector Store Providers](#5.2)** — Comprehensive guide to the 24+ vector store implementations in Python and TypeScript.
- **[Vector Store Configuration](#5.3)** — Details on `VectorStoreConfig`, provider-specific settings, connection validation, dimension auto-detection, and migration.
- **[History and Audit Trails](#5.4)** — Explanation of SQLiteManager, history managers, migration system, and message buffers.

---

