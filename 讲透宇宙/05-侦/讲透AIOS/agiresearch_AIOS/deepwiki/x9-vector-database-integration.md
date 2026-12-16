<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Vector Database Integration · fetched 2026-11-16 -->

# Vector Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/memory/base.py](aios/memory/base.py)
- [aios/memory/providers/in_house.py](aios/memory/providers/in_house.py)
- [aios/memory/retrievers.py](aios/memory/retrievers.py)
- [tests/modules/test_qdrant_integration.py](tests/modules/test_qdrant_integration.py)

</details>



## Purpose and Scope

This page documents AIOS's integration with vector databases for semantic retrieval. The primary focus is the `ChromaRetriever` and `QdrantRetriever` classes in `aios/memory/retrievers.py`, which back the Memory Manager. The same backends are also used by the Storage Manager's LSFS for file content indexing. For memory CRUD operations that use these retrievers, see page 3.2.2. For LSFS file indexing details, see page 3.3.1.

AIOS supports two vector database backends: **ChromaDB** (default, local-only) and **QdrantDB** (supports remote servers). Both provide identical functionality through a common interface, enabling seamless backend switching via configuration.

---

## System Architecture

### Vector Database Usage Across Modules

**Figure: Backend selection and consumer relationships**

```mermaid
graph TB
    subgraph "aios/config/config_manager.py"
        EnvVar["VECTOR_DB_BACKEND"]
        ConfigMgr["global_config.get_storage_config()"]
    end

    subgraph "aios/memory/base.py"
        BaseMemoryManager["BaseMemoryManager.__init__"]
    end

    subgraph "aios/memory/retrievers.py"
        ChromaRetriever["ChromaRetriever\ncollection='memories'"]
        QdrantRetriever["QdrantRetriever\ncollection='memories'"]
    end

    subgraph "aios/storage/filesystem/vector_db.py"
        get_vector_db["get_vector_db(mount_dir)"]
        ChromaDB["ChromaDB\ncollection=agent_name"]
        QdrantDB["QdrantDB\ncollection=agent_name"]
    end

    subgraph "aios/storage/filesystem/lsfs.py"
        LSFS["LSFS.__init__"]
    end

    EnvVar --> ConfigMgr
    ConfigMgr --> BaseMemoryManager
    ConfigMgr --> get_vector_db

    BaseMemoryManager -->|"backend==chroma"| ChromaRetriever
    BaseMemoryManager -->|"backend==qdrant"| QdrantRetriever

    LSFS --> get_vector_db
    get_vector_db -->|"backend==chroma"| ChromaDB
    get_vector_db -->|"backend==qdrant"| QdrantDB
```

Sources: [aios/memory/base.py:33-46](), [aios/storage/filesystem/vector_db.py:291-296](), [aios/memory/retrievers.py:68-132](), [aios/memory/retrievers.py:134-215]()

---

## Backend Selection and Configuration

### Selection Mechanism

The vector database backend is selected at runtime via the `get_vector_db()` factory function (storage) or direct retriever instantiation (memory).

**Selection Logic**:
1. Read `storage_config.vector_db_backend` from `global_config.get_storage_config()`.
2. Fall back to `VECTOR_DB_BACKEND` environment variable.
3. Default to `"chroma"` if neither is set.

Sources: [aios/memory/base.py:40-45](), [aios/memory/providers/in_house.py:51-60](), [aios/storage/filesystem/vector_db.py:291-296]()

### Configuration Parameters

#### ChromaDB Configuration
ChromaDB requires minimal configuration. In the memory module, it uses an in-memory client.
- **Memory** (`ChromaRetriever`): Uses `chromadb.Client(Settings(allow_reset=True))`.

Sources: [aios/memory/retrievers.py:76-77]()

#### QdrantDB Configuration
QdrantDB parameters are fetched from `global_config.get_storage_config()` or environment variables:

| Parameter | Environment Variable | Config Key | Default |
|-----------|---------------------|------------|---------|
| Host | `QDRANT_HOST` | `qdrant_host` | `localhost` |
| Port | `QDRANT_PORT` | `qdrant_port` | `6333` |
| API Key | `QDRANT_API_KEY` | `qdrant_api_key` | `None` |
| Embedding Model | `QDRANT_EMBEDDING_MODEL` | `qdrant_model_name` | `sentence-transformers/all-MiniLM-L6-v2` |

Sources: [aios/memory/retrievers.py:143-150](), [aios/storage/filesystem/vector_db.py:188-193]()

---

## Memory Management Integration

### Retriever Classes

The memory subsystem uses `ChromaRetriever` and `QdrantRetriever` from `aios/memory/retrievers.py`. Both implement a standard interface: `add_document`, `delete_document`, and `search`.

**Figure: Retriever Method Implementation**

```mermaid
graph LR
    subgraph "aios/memory/retrievers.py"
        subgraph "ChromaRetriever"
            CR_add["add_document(document, metadata, doc_id)"]
            CR_del["delete_document(doc_id)"]
            CR_srch["search(query, k=5)"]
        end
        subgraph "QdrantRetriever"
            QR_add["add_document(document, metadata, doc_id)"]
            QR_del["delete_document(doc_id)"]
            QR_srch["search(query, k=5)"]
        end
    end

    BMM["BaseMemoryManager\n(aios/memory/base.py)"] -->|"self.retriever"| CR_add
    BMM -->|"self.retriever"| QR_add
```

Sources: [aios/memory/retrievers.py:79-131](), [aios/memory/retrievers.py:162-215](), [aios/memory/base.py:148-174]()

#### `add_document(document, metadata, doc_id)`
Adds text content and associated metadata to the vector store.
- **Chroma**: Converts list metadata (keywords/tags) into comma-separated strings to comply with ChromaDB requirements.
- **Qdrant**: Generates a UUIDv5 from the `doc_id` for Qdrant's point ID and stores the original ID in the payload.

Sources: [aios/memory/retrievers.py:88-99](), [aios/memory/retrievers.py:170-185]()

#### `delete_document(doc_id)`
Removes a document from the collection.
- **Chroma**: Uses `self.collection.delete(ids=[doc_id])`.
- **Qdrant**: Derives the same UUIDv5 and calls `self.client.delete`.

Sources: [aios/memory/retrievers.py:101-107](), [aios/memory/retrievers.py:187-193]()

#### `search(query, k=5)`
Performs semantic search.
- **Chroma**: Returns a dictionary containing `ids`, `metadatas`, and `documents`. It splits comma-separated strings back into lists for `keywords` and `tags`.
- **Qdrant**: Uses `self.client.query_points`. It maps the results to a structure similar to Chroma's for compatibility.

Sources: [aios/memory/retrievers.py:109-131](), [aios/memory/retrievers.py:195-215]()

---

## Data Flow: Memory Operations

When an agent submits a `MemorySyscall`, the `BaseMemoryManager` (or `InHouseProvider`) dispatches the request to the configured retriever.

**Figure: Memory Retrieval Flow**

```mermaid
sequenceDiagram
    participant Agent as "Agent/SyscallExecutor"
    participant BMM as "BaseMemoryManager"
    participant Ret as "Retriever (Chroma/Qdrant)"
    participant VDB as "Vector Database Engine"

    Agent->>BMM: address_request(retrieve_memory)
    BMM->>Ret: search(query_content, k)
    Ret->>VDB: Similarity Search (Embedding)
    VDB-->>Ret: Top K Results (IDs + Metadata)
    Ret-->>BMM: Results Dictionary
    BMM->>BMM: Lookup MemoryNotes in self.memories[id]
    BMM-->>Agent: MemoryResponse(success=True, search_results)
```

Sources: [aios/memory/base.py:90-122](), [aios/memory/base.py:289-328](), [aios/memory/providers/in_house.py:195-230]()

---

## Integration with Storage (LSFS)

The `Local Semantic File System (LSFS)` uses the same backend switch but through the `get_vector_db` factory in `aios/storage/filesystem/vector_db.py`.

- **ChromaDB (Storage)**: Uses `chromadb.PersistentClient` to ensure file indices persist on disk within the `mount_dir`.
- **QdrantDB (Storage)**: Connects to the same Qdrant server used by memory but creates unique collections based on the agent name.

Sources: [aios/storage/filesystem/vector_db.py:10-17](), [aios/storage/filesystem/vector_db.py:184-193](), [aios/storage/filesystem/lsfs.py:35-40]()

---

## Testing Integration

Integration tests verify the functionality of the Qdrant backend specifically, ensuring that the retriever and the storage-level vector DB work correctly with a live Qdrant instance.

- **Retriever Basic Operations**: Tests `add_document`, `search`, and `delete_document` using `QdrantRetriever`.
- **Cross-Module Data Flow**: Verifies that documents added via the storage `vector_db` are searchable by the `retriever` if they share a collection.

Sources: [tests/modules/test_qdrant_integration.py:44-63](), [tests/modules/test_qdrant_integration.py:85-101]()

---

