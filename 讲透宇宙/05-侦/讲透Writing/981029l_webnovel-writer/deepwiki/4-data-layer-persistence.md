<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 4 Data Layer & Persistence · fetched 2026-11-12 -->

# Data Layer & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py
- .claude/scripts/data_modules/index_manager.py
- .claude/scripts/data_modules/sql_state_manager.py
- .claude/scripts/data_modules/state_manager.py

</details>



The Webnovel Writer system employs a v5.1 hybrid storage architecture designed to balance human-readability with high-performance querying and large-scale data persistence. This layer manages the "Outline as Law" and "Setting as Physics" principles by ensuring every character, location, and plot thread is tracked across millions of words.

### Hybrid Storage Architecture

The persistence layer is divided into three distinct components, each optimized for a specific data access pattern. The `StateManager` serves as the primary coordinator, synchronizing data between the legacy JSON format and the modern SQLite index.

| Component | File | Primary Role | Implementation Class |
| :--- | :--- | :--- | :--- |
| **State Store** | `state.json` | High-level project status, pacing, and active plot threads. | `StateManager` |
| **Entity Index** | `index.db` | Structured entity data, aliases, state history, and relationships. | `IndexManager` / `SQLStateManager` |
| **Vector Store** | `vectors.db` | Semantic embeddings for RAG-based context retrieval. | `RAGAdapter` |

#### Data Flow and Synchronization
The system uses a "JSON-first, SQLite-backed" approach. Small, frequently accessed project metadata remains in `state.json`, while "heavy" data (like entity lists and state changes) is migrated to `index.db` to prevent performance degradation as the novel grows [.claude/scripts/data_modules/state_manager.py:11-14]().

**Storage Interaction Diagram**
```mermaid
graph TD
    subgraph "Data_Layer_Interface"
        SM["StateManager"]
        SSM["SQLStateManager"]
        RA["RAGAdapter"]
    end

    subgraph "Physical_Storage"
        SJ[("state.json")]
        IDB[("index.db")]
        VDB[("vectors.db")]
    end

    SM -- "Atomic Writes (filelock)" --> SJ
    SM -- "Syncs Heavy Data" --> SSM
    SSM -- "CRUD Operations" --> IDB
    RA -- "Semantic Search" --> VDB
    
    SM -- "Retrieves Global Progress" --> SJ
    SSM -- "Queries Entity Details" --> IDB
```
Sources: [.claude/scripts/data_modules/state_manager.py:81-128](), [.claude/scripts/data_modules/sql_state_manager.py:44-90]()

---

### 4.1 State Management (state.json)
The `StateManager` class manages the `state.json` file, which acts as the "Source of Truth" for the project's current status. It handles the `protagonist_state`, `strand_tracker` (pacing), and `plot_threads` [.claude/scripts/data_modules/state_manager.py:133-166](). To prevent data corruption during parallel agent execution, it implements a file-locking concurrency model with atomic writes via `security_utils` [.claude/scripts/data_modules/state_manager.py:196-205]().

For details, see [State Management (state.json & StateManager)](#4.1).

### 4.2 Entity Index (index.db)
The `IndexManager` maintains a SQLite database (`index.db`) containing relational data that is too bulky for JSON. This includes the `entities`, `aliases`, `appearances`, and `relationships` tables [.claude/scripts/index_manager.py:100-210](). The `SQLStateManager` provides a high-level API for the Data Agent to record incremental changes and for the Context Agent to perform complex entity resolution [.claude/scripts/data_modules/sql_state_manager.py:101-137]().

For details, see [Entity Index (index.db & IndexManager)](#4.2).

### 4.3 RAG System (vectors.db)
Semantic persistence is handled by the RAG (Retrieval-Augmented Generation) system. It uses a `vectors.db` (typically FAISS or similar via `rag_adapter`) to store embeddings of every scene. The `EmbeddingAPIClient` interacts with external providers (OpenAI or Modal) to generate these embeddings [.claude/scripts/data_modules/api_client.py:38-43](). Retrieval utilizes a hybrid RRF (Reciprocal Rank Fusion) approach combining BM25 keyword matching with vector similarity [.claude/scripts/data_modules/config.py:146-149]().

For details, see [RAG System (vectors.db & Embedding/Rerank APIs)](#4.3).

### 4.4 Entity Linking & Reporting
This component bridges the raw data in the databases to actionable insights for the agents. The `EntityLinker` disambiguates mentions in new text against the `aliases` table in `index.db` [.claude/scripts/data_modules/sql_state_manager.py:176-182](). The `ArchiveManager` and `StatusReporter` use the stored data to generate health reports, such as character "heatmaps" and foreshadowing urgency scores based on the `foreshadowing_urgency_threshold_show` configuration [.claude/scripts/data_modules/config.py:178-190]().

For details, see [Entity Linking, Archiving & Status Reporting](#4.4).

---

### Code Entity Mapping
The following diagram maps high-level storage concepts to the specific Python classes and database schemas used in the implementation.

**Natural Language to Code Entity Space**
```mermaid
classDiagram
    class StateManager {
        +save_state()
        +load_state()
        -_pending_entity_patches
        -_lock_path
    }
    class SQLStateManager {
        +upsert_entity(EntityData)
        +record_state_change()
        +get_core_entities()
    }
    class IndexManager {
        +_init_db()
        +register_alias()
        +get_entities_by_type()
    }
    class EmbeddingAPIClient {
        +embed(texts)
        +embed_batch()
    }

    StateManager ..> SQLStateManager : "v5.1 delegation"
    SQLStateManager --> IndexManager : "SQL execution"
    IndexManager --|> SQLite_Tables : "chapters, entities, aliases"
    EmbeddingAPIClient --|> Vector_Store : "vectors.db"
```
Sources: [.claude/scripts/data_modules/state_manager.py:80-118](), [.claude/scripts/data_modules/sql_state_manager.py:44-98](), [.claude/scripts/data_modules/index_manager.py:93-100](), [.claude/scripts/data_modules/api_client.py:38-50]()

---

