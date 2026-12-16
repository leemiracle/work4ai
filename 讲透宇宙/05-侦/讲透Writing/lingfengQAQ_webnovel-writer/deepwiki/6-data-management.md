<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 6 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



## Purpose and Scope

This document provides a high-level overview of how the webnovel-writer system stores, indexes, and retrieves data across its multi-tier storage architecture. Introduced in v5.1, the system utilizes a hybrid model that combines lightweight JSON state files for runtime tracking with SQLite databases for structured indexing and vector embeddings.

**Related child pages:**
- [state.json Schema](#6.1) — Detailed field-level documentation of the runtime state file.
- [index.db Schema (v5.1)](#6.2) — Documentation of the SQLite tables for entities, relationships, and metrics.
- [vectors.db and RAG System](#6.3) — Explanation of scene embeddings and the hybrid retrieval pipeline.
- [File System Structure](#6.4) — Layout of the project directory and markdown content files.
- [Projection Writers and Event Routing](#6.5) — Documentation of the event-driven data synchronization mechanism.

---

## Storage Architecture Overview

The system employs a **four-tier storage model** to balance human readability, AI context window limits (token efficiency), and query performance.

### Data Flow and Component Interaction

The following diagram illustrates how core application modules interact with different storage backends.

```mermaid
graph TB
    subgraph "Application Layer (Code Entity Space)"
        SM["StateManager<br/>(state_manager.py)"]
        IM["IndexManager<br/>(index_manager.py)"]
        RAG["RAGAdapter<br/>(rag_adapter.py)"]
        CPB["ContextPackBuilder<br/>(context_pack_builder.py)"]
        EPR["EventProjectionRouter<br/>(event_projection_router.py)"]
    end
    
    subgraph "Storage Layer (Data Space)"
        subgraph "Tier 1: Runtime State"
            STATE["state.json<br/>(Progress, Protagonist,<br/>Plot Threads)"]
        end
        
        subgraph "Tier 2: Structured Index"
            INDEX["index.db (SQLite)<br/>(Entities, Aliases,<br/>Relationships, Metrics)"]
        end
        
        subgraph "Tier 3: Vector Store"
            VECTORS["vectors.db (SQLite)<br/>(Scene Embeddings,<br/>BM25 Index)"]
        end
        
        subgraph "Tier 4: Markdown Content"
            DOCS["正文/ & 大纲/<br/>(Chapter Content,<br/>Outlines)"]
        end

        subgraph "Tier 5: Long-Term Memory"
            MEMORY["memory_scratchpad.json<br/>(Memory Items)"]
        end
    end
    
    SM -->|"Lock-Merge-Write"| STATE
    SM -->|"Sync via SQLStateManager"| INDEX
    IM -->|"SQL Queries"| INDEX
    RAG -->|"Vector Search"| VECTORS
    CPB -->|"Read-only Assembly"| STATE
    CPB -->|"Entity Lookup"| INDEX
    CPB -->|"File Scan"| DOCS
    EPR -->|"Route Events"| STATE
    EPR -->|"Route Events"| INDEX
    EPR -->|"Route Events"| VECTORS
    EPR -->|"Route Events"| MEMORY
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:80-130](), [webnovel-writer/scripts/data_modules/index_manager.py:231-237](), [webnovel-writer/scripts/data_modules/event_projection_router.py:1-10]()

### Storage Tier Comparison

| Tier | Primary File | Role | Access Pattern |
| :--- | :--- | :--- | :--- |
| **Runtime State** | `state.json` | Progress, protagonist snapshot, active threads. | Frequent field-level updates via `StateManager`. |
| **Structured Index** | `index.db` | Entity catalog, aliases, state changes, review metrics. | Relational queries via `IndexManager` mixins. |
| **Vector Store** | `vectors.db` | Scene-level embeddings and metadata. | Similarity search and RAG retrieval. |
| **Markdown** | `正文/*.md` | Source of truth for chapter content. | Sequential read/write, Git-tracked. |
| **Long-Term Memory** | `memory_scratchpad.json` | Extracted writing patterns and story facts. | Managed by `MemoryOrchestrator` and `ScratchpadManager`. |

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:165-210](), [webnovel-writer/scripts/data_modules/index_manager.py:245-340]()

---

## Component Summaries

### 6.1 state.json (Runtime State)
The `state.json` file is designed to be "slim" (v5.1+), containing only the high-frequency metadata required for the AI context. Large datasets like full entity descriptions are moved to SQLite. Key sections include `progress`, `protagonist_state`, `plot_threads`, `strand_tracker` for pacing, `chapter_meta` for hook/pattern tracking, and `project_memory`. The `StateManager` ([webnovel-writer/scripts/data_modules/state_manager.py:106-1124]()) is responsible for managing this file, ensuring schema integrity and handling atomic writes.

For details, see [state.json Schema](#6.1).
**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:165-210](), [webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py:28-44]()

### 6.2 index.db (Structured Data)
The SQLite-based `index.db` serves as the system's long-term memory and structured data store. It was introduced in v5.1 to offload large datasets from `state.json`. The `IndexManager` ([webnovel-writer/scripts/data_modules/index_manager.py:231-1900]()) uses a mixin architecture (`IndexChapterMixin`, `IndexEntityMixin`, `IndexDebtMixin`, `IndexReadingMixin`, `IndexObservabilityMixin`) to manage various tables including:
- `entities`: Stores detailed entity metadata, replacing `entities_v3` from `state.json`.
- `aliases`: Maps various names to canonical entity IDs.
- `state_changes`: Records historical changes to entity attributes.
- `relationships`: Stores structured relationships between entities.
- `scenes`: Indexes scenes within chapters.
- `chapter_index`: Metadata for each chapter.
- `foreshadowing_index` (v5.1): Tracks foreshadowing elements.
- `chase_debt`, `debt_events`, `chapter_reading_power` (v5.3): Manages pacing and reader engagement metrics.
- `override_contracts` (v5.3): Records deviations from soft constraints.
- `invalid_facts`, `tool_call_stats`, `review_metrics` (v5.4): For observability and quality tracking.

For details, see [index.db Schema (v5.1)](#6.2).
**Sources:** [webnovel-writer/scripts/data_modules/index_manager.py:34-237](), [webnovel-writer/scripts/data_modules/index_manager.py:245-340]()

### 6.3 vectors.db and RAG System
The RAG (Retrieval-Augmented Generation) system uses `vectors.db` to store scene embeddings. It supports a hybrid retrieval pipeline combining vector similarity with BM25 keyword search and RRF fusion. This allows the Context Agent to pull relevant historical scenes even when they aren't in the immediate previous chapters. The schema for `vectors.db` typically includes `chunk_id`, `chapter`, `scene_index`, `content`, `embedding`, `parent_chunk_id`, and `chunk_type`. The `RAG_SCHEMA_VERSION` ensures compatibility, and search results are encapsulated in a `SearchResult` dataclass.

For details, see [vectors.db and RAG System](#6.3).
**Sources:** [webnovel-writer/scripts/data_modules/rag_adapter.py:1-30]()

### 6.4 File System Structure
The project directory follows a strict layout. The `.webnovel/` directory acts as the system's "brain" (storing JSON/DB files like `state.json`, `index.db`, `vectors.db`, `summaries/`, `observability/`), while the root contains human-readable directories like `正文/` (Chapters), `设定集/` (Settings), and `大纲/` (Outlines). Chapter files adhere to a `第0001章-标题.md` naming convention. The system also distinguishes between a volume layout and a flat layout for chapters and uses a workspace pointer file to locate the current project.

For details, see [File System Structure](#6.4).
**Sources:** [README.md:102-109](), [webnovel-writer/scripts/chapter_outline_loader.py:77-87]()

### 6.5 Projection Writers and Event Routing
The system uses a projection writer subsystem to ensure data consistency across different storage tiers after a `CHAPTER_COMMIT` event. The `EventProjectionRouter` ([webnovel-writer/scripts/data_modules/event_projection_router.py:1-10]()) routes events to specialized writers: `StateProjectionWriter`, `IndexProjectionWriter`, `VectorProjectionWriter`, `MemoryProjectionWriter`, and `SummaryProjectionWriter`. Each writer processes a commit payload and records its outcome (accepted/rejected) in `projection_log.jsonl`. CLI commands are available for retrying or replaying projections.

For details, see [Projection Writers and Event Routing](#6.5).
**Sources:** [README.md:66-67](), [webnovel-writer/scripts/data_modules/event_projection_router.py:1-10]()

---

## Data Consistency: The Lock-Merge-Write Pattern

To prevent data loss during concurrent AI agent operations, the `StateManager` ([webnovel-writer/scripts/data_modules/state_manager.py:80-1124]()) implements a "Pending Patch" system. This ensures that multiple updates to `state.json` are safely merged.

### Concurrency Control Logic

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant SM as StateManager
    participant Disk as state.json
    
    Agent->>SM: update_entity(id, updates)
    Note right of SM: Change stored in _pending_entity_patches<br/>[webnovel-writer/scripts/data_modules/state_manager.py:140]()
    Agent->>SM: save_state()
    SM->>Disk: Acquire FileLock<br/>[webnovel-writer/scripts/data_modules/state_manager.py:300]()
    SM->>Disk: Re-read latest disk content<br/>[webnovel-writer/scripts/data_modules/state_manager.py:301]()
    SM->>SM: Merge pending patches into disk content<br/>[webnovel-writer/scripts/data_modules/state_manager.py:302]()
    SM->>Disk: Atomic write (temp file + rename)<br/>[webnovel-writer/scripts/data_modules/state_manager.py:303]()
    SM->>Disk: Release FileLock<br/>[webnovel-writer/scripts/data_modules/state_manager.py:304]()
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:196-339](), [webnovel-writer/scripts/data_modules/state_manager.py:69-78]()

---

