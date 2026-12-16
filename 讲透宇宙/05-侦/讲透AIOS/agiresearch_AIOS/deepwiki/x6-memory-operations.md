<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Memory Operations · fetched 2026-11-16 -->

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/memory.py](aios/hooks/modules/memory.py)
- [aios/hooks/types/memory.py](aios/hooks/types/memory.py)
- [aios/memory/base.py](aios/memory/base.py)
- [aios/memory/note.py](aios/memory/note.py)
- [aios/memory/providers/__init__.py](aios/memory/providers/__init__.py)
- [aios/memory/providers/factory.py](aios/memory/providers/factory.py)
- [aios/memory/retrievers.py](aios/memory/retrievers.py)
- [tests/modules/test_qdrant_integration.py](tests/modules/test_qdrant_integration.py)

</details>



This page documents the memory CRUD operations exposed by `BaseMemoryManager`, the `MemoryNote` data structure, and semantic retrieval via `MemoryQuery`. It covers the in-process memory store and how each operation interacts with the backing vector database.

For information on the vector database backends (ChromaDB and Qdrant) that power semantic retrieval, see [Vector Database Integration](#3.2.1). For an overview of the memory subsystem and how `MemoryManager` fits into the kernel's resource management layer, see [Memory Management](#3.2).

---

## The `MemoryNote` Data Structure

Each unit of stored memory is represented by a `MemoryNote` instance, defined in [aios/memory/note.py:10-72](). It encapsulates core content, temporal data, and semantic metadata used for organization and retrieval.

| Field | Type | Default | Description |
|---|---|---|---|
| `content` | `str` | *(required)* | The primary text body of the memory |
| `id` | `Optional[str]` | `uuid.uuid4()` | Unique identifier; auto-generated if not supplied |
| `keywords` | `Optional[List[str]]` | `[]` | Key terms extracted from or associated with the content |
| `tags` | `Optional[List[str]]` | `[]` | Additional classification labels |
| `category` | `Optional[str]` | `"Uncategorized"` | Top-level classification bucket |
| `context` | `Optional[str]` | `"General"` | Broader domain or situational context |
| `timestamp` | `Optional[str]` | current time | Creation time, format `YYYYMMDDHHMM` |
| `last_accessed` | `Optional[str]` | current time | Last retrieval time, format `YYYYMMDDHHMM` |
| `links` | `Optional[Dict]` | `[]` | References to related memory IDs |
| `retrieval_count` | `Optional[int]` | `0` | How many times this note has been fetched |
| `evolution_history` | `Optional[List]` | `[]` | Record of prior versions or change events |
| `metadata` | `Optional[Dict]` | `{}` | Cross-agent metadata (owner, sharing policy, etc.) |

The method `return_params()` [aios/memory/note.py:74-88]() serializes all fields into a plain `dict`, used when returning memory contents to callers.

Sources: [aios/memory/note.py:1-89]()

---

## Internal Storage Architecture

`BaseMemoryManager` [aios/memory/base.py:17-46]() maintains two parallel stores:

- **`self.memories`** — a plain Python `dict` mapping `memory_id → MemoryNote`. Used for direct ID-based lookups and updates.
- **`self.retriever`** — either a `ChromaRetriever` or `QdrantRetriever` instance, used for embedding-based semantic similarity search.

The vector database backend is selected at initialization time based on the `vector_db_backend` key in the storage configuration (or the `VECTOR_DB_BACKEND` environment variable), defaulting to `"chroma"` [aios/memory/base.py:40-45]().

**MemoryManager and BaseMemoryManager Relationship**

```mermaid
classDiagram
    class MemoryManager {
        +memory_manager: BaseMemoryManager
        +address_request(agent_request)
    }
    class BaseMemoryManager {
        +memories: Dict
        +retriever: ChromaRetriever | QdrantRetriever
        +address_request(memory_syscall)
        +add_memory(memory_note)
        +remove_memory(memory_id)
        +update_memory(memory_note)
        +get_memory(memory_id)
        +retrieve_memory(memory_query)
        +_retrieve_memory_raw(memory_query)
        +_analyze_query_to_memory(query)
    }
    class MemoryNote {
        +content: str
        +id: str
        +keywords: List
        +tags: List
        +category: str
        +context: str
        +timestamp: str
        +last_accessed: str
        +links: Dict
        +retrieval_count: int
        +evolution_history: List
        +return_params()
    }
    class ChromaRetriever {
        +add_document()
        +delete_document()
        +search()
    }
    class QdrantRetriever {
        +add_document()
        +delete_document()
        +search()
    }
    MemoryManager --> BaseMemoryManager : "delegates to"
    BaseMemoryManager --> MemoryNote : "stores"
    BaseMemoryManager --> ChromaRetriever : "vector search (chroma)"
    BaseMemoryManager --> QdrantRetriever : "vector search (qdrant)"
```

Sources: [aios/memory/base.py:33-46](), [aios/memory/manager.py:1-44](), [aios/memory/note.py:10-72]()

---

## Operation Dispatch: `address_request`

All memory syscalls enter through `address_request` [aios/memory/base.py:90-122](), which inspects the `operation_type` field of the incoming `MemoryQuery` and routes to the appropriate method.

**Syscall Dispatch Flow**

```mermaid
flowchart TD
    SC["MemorySyscall"] --> AR["BaseMemoryManager\n.address_request()"]
    AR --> OT{"query.operation_type"}
    OT -->|"add_memory"| AM["add_memory(memory_note)"]
    OT -->|"remove_memory"| RM["remove_memory(memory_id)"]
    OT -->|"update_memory"| UM["update_memory(memory_note)"]
    OT -->|"get_memory"| GM["get_memory(memory_id)"]
    OT -->|"retrieve_memory"| REM["retrieve_memory(memory_query)"]
    OT -->|"retrieve_memory_raw"| RAW["_retrieve_memory_raw(memory_query)"]
    OT -->|"other"| ERR["raises ValueError"]
```

For `add_memory` and `update_memory`, the query is first converted to a `MemoryNote` via `_analyze_query_to_memory` [aios/memory/base.py:48-88](). For `remove_memory` and `get_memory`, only `memory_id` is extracted directly from `query.params`.

Sources: [aios/memory/base.py:90-122]()

---

## `MemoryQuery` Parameters

`MemoryQuery` is defined in the Cerebrum SDK (`cerebrum.memory.apis`). Its two key fields consumed by `BaseMemoryManager` are:

| Field | Usage |
|---|---|
| `operation_type` | Selects the CRUD method to invoke |
| `params` | Dict of operation-specific arguments (see per-operation tables below) |

The `_analyze_query_to_memory` method [aios/memory/base.py:48-88]() extracts a `MemoryNote` from `params`. Valid keys it recognizes: `content`, `id`, `keywords`, `links`, `retrieval_count`, `timestamp`, `last_accessed`, `context`, `evolution_history`, `category`, `tags`. It also handles nested `metadata` dictionaries [aios/memory/base.py:65-85]().

---

## CRUD Operations

### `add_memory`

[aios/memory/base.py:124-150]()

Stores a new `MemoryNote` in both `self.memories` and the vector database.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `content` | `str` | Text body to store and embed |

**Returns:** `MemoryResponse(success=True, memory_id=<id>)` [aios/memory/base.py:150]()

The metadata written to the vector DB includes `context`, `keywords`, `tags`, `category`, and `timestamp`. Lists are serialized to comma-separated strings to comply with ChromaDB metadata constraints [aios/memory/retrievers.py:87-93]().

---

### `remove_memory`

[aios/memory/base.py:152-171]()

Deletes a memory note by its ID from both `self.memories` and the vector database.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `memory_id` | `str` | ID of the note to delete |

**Returns:**
- `MemoryResponse(success=True, memory_id=<id>)` if found and deleted [aios/memory/base.py:170]()
- `MemoryResponse(success=False, error="Memory not found")` if ID was not present [aios/memory/base.py:171]()

---

### `update_memory`

[aios/memory/base.py:173-232]()

Partially updates an existing memory note. Fields not present in the incoming `MemoryNote` are preserved from the stored copy. Internally, the update performs a delete-then-re-add in the vector database to replace the embedding [aios/memory/base.py:228-229]().

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `id` or `memory_id` | `str` | ID of the note to update |
| `content` | `str` | New text content (applied if not `None`) |

---

### `get_memory`

[aios/memory/base.py:234-253]()

Retrieves a single memory note by its exact ID from `self.memories` (no vector search).

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `memory_id` | `str` | ID of the note to fetch |

**Returns:**
- `MemoryResponse(success=True, content=<content>, metadata={...})` [aios/memory/base.py:248-251]()
- `MemoryResponse(success=False, error="Memory not found")` [aios/memory/base.py:253]()

---

### `retrieve_memory` (Semantic Search)

[aios/memory/base.py:289-328]()

Performs embedding-based similarity search. Returns the top-`k` most semantically similar notes to the query string.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `content` | `str` | Query text to search against stored embeddings |
| `k` | `int` | Maximum number of results to return |

The IDs from search results are resolved against `self.memories` to reconstitute the full `MemoryNote` objects before serialization [aios/memory/base.py:308-316]().

---

## Data Flow for `add_memory` and `retrieve_memory`

**Adding and Retrieving Memory Notes**

```mermaid
sequenceDiagram
    participant Agent as "Agent (via MemorySyscall)"
    participant BMM as "BaseMemoryManager"
    participant Dict as "self.memories (Dict)"
    participant VDB as "ChromaRetriever / QdrantRetriever"

    Note over Agent,VDB: add_memory
    Agent->>BMM: "address_request(syscall) [add_memory]"
    BMM->>BMM: "_analyze_query_to_memory(query)"
    BMM->>VDB: "retriever.add_document(content, metadata, id)"
    BMM->>Dict: "memories[id] = memory_note"
    BMM-->>Agent: "MemoryResponse(success=True, memory_id)"

    Note over Agent,VDB: retrieve_memory
    Agent->>BMM: "address_request(syscall) [retrieve_memory]"
    BMM->>VDB: "retriever.search(content, k)"
    VDB-->>BMM: "{ids, metadatas, documents}"
    BMM->>Dict: "memories.get(doc_id) for each id"
    Dict-->>BMM: "List[MemoryNote]"
    BMM-->>Agent: "MemoryResponse(success=True, search_results)"
```

Sources: [aios/memory/base.py:124-150](), [aios/memory/base.py:289-328]()

---

## Operation Summary Table

| `operation_type` | Method | Input | Output |
|---|---|---|---|
| `"add_memory"` | `add_memory(memory_note)` | `MemoryNote` | `MemoryResponse(success, memory_id)` |
| `"remove_memory"` | `remove_memory(memory_id)` | `str` | `MemoryResponse(success, memory_id)` |
| `"update_memory"` | `update_memory(memory_note)` | `MemoryNote` | `MemoryResponse(success, memory_id)` |
| `"get_memory"` | `get_memory(memory_id)` | `str` | `MemoryResponse(success, content, metadata)` |
| `"retrieve_memory"` | `retrieve_memory(memory_query)` | `MemoryQuery` | `MemoryResponse(success, search_results)` |
| `"retrieve_memory_raw"` | `_retrieve_memory_raw(memory_query)` | `MemoryQuery` | `List[MemoryNote]` |

Sources: [aios/memory/base.py:90-328]()

---

