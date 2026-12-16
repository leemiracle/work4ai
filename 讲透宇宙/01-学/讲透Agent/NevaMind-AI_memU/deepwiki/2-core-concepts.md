<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This document explains the fundamental concepts and design patterns that power memU's memory system. It provides a high-level overview of the system's architecture, memory organization, and operational modes.

For detailed API documentation and usage examples, see [Python SDK Reference](#4). For system architecture details, see [System Architecture](#8).

---

## Overview: Memory as a File System

memU treats memory using a **file system metaphor**, making complex memory operations intuitive through familiar hierarchical structures.

| File System Concept | memU Memory Equivalent | Implementation |
|---------------------|------------------------|----------------|
| 📁 **Folders** | 🏷️ **Categories** | `MemoryCategory` - auto-organized topic containers with summaries |
| 📄 **Files** | 🧠 **Memory Items** | `MemoryItem` - extracted facts, preferences, and skills |
| 🔗 **Symlinks** | 🔄 **Cross-references** | `[ref:ITEM_ID]` citations linking related memories |
| 📂 **Mount Points** | 📥 **Resources** | `Resource` - original conversations, documents, images, and videos |

This metaphor enables:
- **Hierarchical navigation**: Browse from broad categories to specific facts to original sources. [README.md:54-55]()
- **Instant mounting**: New interactions and documents become queryable memory immediately. [README.md:56]()
- **Cross-linking**: Memories reference each other, building a connected knowledge graph. [README.md:57]()
- **Portability**: Export, backup, and transfer memory like files. [README.md:58]()

**Sources:** [README.md:43-74]()

---

## Core Memory Model

### Memory Entity Hierarchy

The following diagram bridges the Natural Language concepts to the specific Code Entities used in the `MemoryService` [src/memu/app/service.py:49-96]().

```mermaid
graph TB
    subgraph "MemoryService - Central Orchestrator [src/memu/app/service.py]"
        MS["MemoryService"]
    end
    
    subgraph "Code Entity Space - Data Models [src/memu/database/models.py]"
        RES["Resource<br/>(Original Content)"]
        CAT["MemoryCategory<br/>(Topic Folders)"]
        ITEM["MemoryItem<br/>(Extracted Facts)"]
        CATITEM["CategoryItem<br/>(Relationship Linker)"]
    end
    
    subgraph "System Operations"
        MEMO["memorize()<br/>[src/memu/app/memorize.py]"]
        RETR["retrieve()<br/>[src/memu/app/retrieve.py]"]
        CRUD["CRUDMixin<br/>[src/memu/app/crud.py]"]
    end
    
    subgraph "Storage Implementation [src/memu/database/factory.py]"
        POSTGRES["PostgresStore<br/>[src/memu/database/postgres/postgres.py]"]
        SQLITE["SQLiteStore"]
        INMEM["InMemoryStore<br/>[src/memu/database/inmemory/repo.py]"]
    end
    
    MS --> MEMO
    MS --> RETR
    MS --> CRUD
    
    MEMO --> RES
    MEMO --> ITEM
    MEMO --> CAT
    
    RETR --> CAT
    RETR --> ITEM
    
    ITEM --> CATITEM
    CAT --> CATITEM
    
    RES -.->|"persisted via"| POSTGRES
    ITEM -.->|"persisted via"| INMEM
    CAT -.->|"persisted via"| SQLITE
```

**Sources:** [src/memu/app/service.py:49-96](), [src/memu/database/factory.py:24-25](), [src/memu/database/inmemory/repo.py:7-22]()

### Memory Entity Attributes

| Entity | Key Attributes | Purpose |
|--------|---------------|---------|
| **Resource** | `url`, `modality`, `content_hash` | Stores original inputs (conversations, documents, media). |
| **MemoryItem** | `memory_type`, `summary`, `embedding`, `salience_score` | Extracted facts with semantic search and importance tracking. |
| **MemoryCategory** | `name`, `summary`, `description` | Auto-organized topic containers with LLM-generated summaries. |
| **CategoryItem** | `category_id`, `item_id` | Many-to-many relationship allowing items to belong to multiple categories. |

---

## Three-Layer Memory Architecture

memU organizes memory in three hierarchical layers, each serving both **reactive** (user-initiated queries) and **proactive** (system-initiated) purposes. For detailed information, see [Three-Layer Memory Architecture](#2.1).

1.  **Category Layer**: High-level organization providing topic summaries and structural navigation.
2.  **Item Layer**: Granular facts, preferences, and skills extracted from interactions.
3.  **Resource Layer**: The raw source material (text, audio, video) for deep-dive context.

### Default Category Structure

The system initializes with 10 default categories defined in `CategoryConfig` [src/memu/app/settings.py:74-89]():
- `personal_info`, `preferences`, `relationships`, `activities`, `goals`, `experiences`, `knowledge`, `opinions`, `habits`, `work_life`.

**Sources:** [src/memu/app/settings.py:74-89](), [src/memu/app/service.py:71-73]()

---

## Proactive Memory Lifecycle

memU is built for **24/7 proactive agents** [README.md:23](). Unlike traditional RAG systems that only react to queries, memU continuously monitors interactions to anticipate user needs. For details, see [Proactive Memory Lifecycle](#2.2).

### Lifecycle Phases

```mermaid
sequenceDiagram
    participant Agent as Main Agent
    participant MemU as MemoryService
    participant DB as Database (Postgres/SQLite)
    
    Note over MemU: Phase 1: MONITOR
    Agent->>MemU: memorize(resource_url, modality)
    
    Note over MemU: Phase 2: MEMORIZE
    MemU->>MemU: extract_items() [WorkflowStep]
    MemU->>DB: persist_items()
    
    Note over MemU: Phase 3: PREDICT INTENT
    MemU->>MemU: route_intention() [Retrieve Step]
    
    Note over MemU: Phase 4: RUN PROACTIVE TASKS
    MemU->>Agent: Inject Context / Next Steps
```

**Sources:** [README.md:108-156](), [src/memu/app/service.py:91-95]()

---

## Dual-Mode Retrieval System

memU provides two retrieval strategies optimized for different performance and reasoning requirements. For detailed comparison, see [Dual Retrieval Methods](#2.3).

| Aspect | RAG Mode (`method="rag"`) | LLM Mode (`method="llm"`) |
|--------|---------------|----------------|
| **Speed** | High (Vector Search) | Moderate (LLM Reasoning) |
| **Reasoning** | Keyword/Semantic Similarity | Deep Intent Understanding |
| **Cost** | Low (Embedding tokens only) | Higher (Reasoning tokens) |
| **Usage** | Standard context fetching | Complex query evolution & intent prediction |

**Sources:** [tests/test_inmemory.py:53-81](), [src/memu/app/settings.py:176-180]()

---

## Multi-modal Memory Processing

memU handles various input types through specialized preprocessing pipelines. For implementation details, see [Multi-modal Memory Processing](#2.4).

- **Conversations**: Segmented speaker turns. [tests/test_inmemory.py:40]()
- **Documents**: Text extraction and summarization.
- **Images/Video**: Vision-based captioning and frame extraction.
- **Audio**: Speech-to-text transcription.

**Sources:** [src/memu/app/service.py:92](), [README.md:409-424]()

---

## Memory Types and Salience

Facts are classified into specific types to improve retrieval accuracy. Importance is determined by a **salience-aware ranking** system. For detailed explanation, see [Memory Types and Salience](#2.5).

### Memory Types
The system uses `DEFAULT_MEMORY_TYPES` [src/memu/app/settings.py:14]() including:
- `profile`, `event`, `skill`, `tool`, `behavior`, `knowledge`.

### Salience Scoring
The `salience_score` is influenced by:
- **Similarity**: Cosine distance to the query.
- **Reinforcement**: Frequency of the fact appearing in interactions.
- **Recency**: A decay factor defined by `recency_decay_days` [src/memu/app/settings.py:164]().

**Sources:** [src/memu/app/settings.py:151-167](), [src/memu/app/settings.py:12-18]()

---

## Summary

The core concepts of memU center around:
1.  **File System Metaphor**: Intuitive organization of intelligence.
2.  **Proactive Lifecycle**: Continuous learning and intent prediction.
3.  **Tiered Retrieval**: Balancing speed (RAG) and depth (LLM).
4.  **Salience-Awareness**: Prioritizing important and recent information.

For implementation details on each concept, see the respective child pages ([Three-Layer Memory Architecture](#2.1) through [Memory Types and Salience](#2.5)). For API usage, see [Python SDK Reference](#4).

---

