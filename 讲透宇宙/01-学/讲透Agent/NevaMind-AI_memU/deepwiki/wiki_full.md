# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [assets/memorize.png](assets/memorize.png)
- [assets/retrieve.png](assets/retrieve.png)
- [assets/structure.png](assets/structure.png)
- [pyproject.toml](pyproject.toml)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to memU, a proactive memory framework designed for **24/7 AI agents**. It covers the system's purpose, core capabilities, architectural components, and how to get started.

For detailed architectural internals, see [System Architecture](#8). For step-by-step setup instructions, see [Getting Started](#3). For complete API documentation, see [Python SDK Reference](#4).

---

## What is memU?

memU is a Python-based memory framework built for long-running AI agents. It enables agents to continuously capture and understand user intent, extract discrete memory items, and organize them into a hierarchical structure that serves both reactive queries and proactive context loading [README.md:23-25]().

**Core Design Philosophy:** "Memory as File System" — memU treats memory like a structured, hierarchical file system where Categories are folders (🏷️ auto-organized topics), Memory Items are files (🧠 extracted facts/preferences), Cross-references are symlinks (🔄 related memories linked), and Resources are mount points (📥 original conversations/documents) [README.md:43-58]().

**Deployment Options:**
- **Cloud**: Hosted service at [memu.bot](https://memu.bot) with continuous sync and visual dashboard [README.md:33-39]().
- **Self-Hosted**: Direct SDK integration with pluggable storage backends (PostgreSQL+pgvector for production, SQLite for local development, in-memory for testing) [pyproject.toml:70-72]().

**Sources:** [README.md:1-58](), [pyproject.toml:1-72]()

---

## Core Capabilities

| Capability | Description |
|------------|-------------|
| 🤖 **24/7 Proactive Agent** | Always-on memory agent that works continuously in the background—never sleeps, never forgets [README.md:90-92](). |
| 🎯 **User Intention Capture** | Automatically understands and remembers user goals, preferences, and context across sessions [README.md:91-91](). |
| 💰 **Cost Efficient** | Reduces long-running token costs by caching insights and avoiding redundant LLM calls [README.md:92-92](). |
| 🗃️ **Hierarchical Storage** | Resource → Item → Category architecture for structured, searchable intelligence [README.md:74-76](). |
| 🔄 **Dual Retrieval** | Supports both RAG-based (fast) and LLM-based (deep reasoning) retrieval methods [tests/test_inmemory.py:53-71](). |

**Sources:** [README.md:88-92](), [tests/test_inmemory.py:53-71]()

---

## System Architecture Overview

### High-Level Component Interaction

This diagram bridges the Natural Language concepts (User, Agent) with specific Code Entities (MemoryService, LLMClient, Repositories).

**Diagram 1: System Component Map**
```mermaid
graph TB
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        USER["User Interaction"]
        INTENT["User Intent & Goals"]
    end
    
    subgraph "Code_Entity_Space" ["Code Entity Space"]
        MS["MemoryService<br/>(memu.app.MemoryService)"]
        
        subgraph "Logic_Pipelines" ["Logic Pipelines"]
            MEMO_WF["memorize workflow"]
            RETR_WF["retrieve workflow"]
        end
        
        subgraph "LLM_Infra" ["LLM Infrastructure"]
            LLM_WRAPPER["LLMClientWrapper"]
            BACKEND["LLM Backends<br/>(OpenAI, Grok, OpenRouter)"]
        end
        
        subgraph "Storage_Layer" ["Storage Layer"]
            REPO["Repository Interfaces"]
            DB["Database Backend<br/>(PostgreSQL, SQLite, InMemory)"]
        end
    end
    
    USER --> MS
    MS --> MEMO_WF
    MS --> RETR_WF
    
    MEMO_WF --> LLM_WRAPPER
    RETR_WF --> LLM_WRAPPER
    LLM_WRAPPER --> BACKEND
    
    MEMO_WF --> REPO
    RETR_WF --> REPO
    REPO --> DB
    
    INTENT -. captured_by .-> MS
```

**MemoryService Orchestration:** The `MemoryService` class acts as the central orchestrator [tests/test_inmemory.py:17-36](). It manages the ingestion of data via `memorize()` and the retrieval of context via `retrieve()` [tests/test_inmemory.py:40-56]().

**LLM Client Abstraction:** All LLM calls are routed through an abstraction layer that supports multiple providers, including OpenAI, Grok (xAI), and OpenRouter [CHANGELOG.md:67-68]().

**Storage Flexibility:** memU supports multiple database providers defined in `DatabaseConfig`, allowing developers to switch between `inmemory`, `sqlite`, and `postgres` based on environment needs [tests/test_inmemory.py:32-34]().

**Sources:** [tests/test_inmemory.py:17-56](), [CHANGELOG.md:67-68](), [pyproject.toml:70-72]()

---

## Proactive Memory Lifecycle

The proactive lifecycle describes how memU continuously evolves memory in the background while the main agent interacts with the user.

**Diagram 2: Proactive Memory Lifecycle**
```mermaid
sequenceDiagram
    participant User
    participant Agent as "Main Agent"
    participant MemU as "memU (MemoryService)"
    participant DB as "Storage (Postgres/SQLite)"
    
    User->>Agent: "User Input/Query"
    Agent->>MemU: "monitor() / memorize()"
    
    rect rgb(240, 240, 240)
        Note over MemU: "1. MONITOR & EXTRACT"
        MemU->>MemU: "Extract facts, skills, preferences"
        MemU->>DB: "Store MemoryItems"
    end
    
    rect rgb(240, 240, 240)
        Note over MemU: "2. PREDICT INTENT"
        MemU->>MemU: "Analyze conversation flow"
        MemU->>MemU: "Anticipate next steps"
    end
    
    rect rgb(240, 240, 240)
        Note over MemU: "3. PROACTIVE TASKS"
        MemU->>DB: "Pre-fetch relevant context"
        MemU->>Agent: "Inject proactive suggestions"
    end
    
    Agent->>User: "Response with memory context"
```

**Phase 1 - Monitor & Memorize:** The system continuously captures interactions. Even without a direct command, `memorize()` extracts insights from resources like conversation logs [README.md:25-25]().

**Phase 2 - Predict Intent:** By analyzing the flow, memU anticipates upcoming needs [README.md:135-139]().

**Phase 3 - Run Proactive Tasks:** The system pre-fetches context or updates autonomous lists (like a todo list) to assist the user proactively [README.md:141-145]().

**Sources:** [README.md:108-147](), [tests/test_inmemory.py:40-42]()

---

## Three-Layer Memory Architecture

memU organizes data into a hierarchical structure to balance speed and reasoning depth.

| Layer | Code Entity | Description |
|-------|-------------|-------------|
| **Resources** | `Resource` | Original data sources (conversations, documents, media) [README.md:52-52](). |
| **Items** | `MemoryItem` | Extracted discrete facts, preferences, or skills [README.md:50-50](). |
| **Categories** | `MemoryCategory` | Auto-organized topics that group related items [README.md:49-49](). |

**Salience-Aware Ranking:** Memory items are not just stored; they are ranked by salience, which considers reinforcement tracking (how often a fact is mentioned) and recency [CHANGELOG.md:37-37]().

**Sources:** [README.md:43-58](), [CHANGELOG.md:37-37]()

---

## Quick Start Reference

### Installation
memU requires **Python 3.13+** [pyproject.toml:10-10]().

```bash
pip install memu-py
```

### Basic Initialization
```python
from memu.app import MemoryService

service = MemoryService(
    llm_profiles={"default": {"api_key": "your-key"}},
    database_config={"metadata_store": {"provider": "inmemory"}},
    retrieve_config={"method": "rag"}
)
```

### Core Operations
1. **Memorize**: Extract memory from a file or conversation [tests/test_inmemory.py:40-40]().
2. **Retrieve**: Search for context using RAG or LLM reasoning [tests/test_inmemory.py:56-71]().

**Sources:** [pyproject.toml:1-31](), [tests/test_inmemory.py:17-71]()

---

## Next Steps

- **[Core Concepts](#2)**: Deep dive into the three-layer architecture and proactive lifecycle.
- **[Getting Started](#3)**: Detailed installation and configuration guides.
- **[Python SDK Reference](#4)**: Full documentation for the `MemoryService` API.
- **[Advanced Topics](#7)**: Information on embedding, vector search, and custom pipelines.

---

# Page: Core Concepts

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

# Page: Three-Layer Memory Architecture

# Three-Layer Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)
- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)
- [uv.lock](uv.lock)

</details>



MemU implements a hierarchical three-layer memory architecture that transforms raw multimodal inputs into structured, queryable memory. The system operates through three progressive abstraction layers:

1.  **Resource Layer** (📂 Mount Points): Stores raw conversations, documents, images, videos, and audio.
2.  **Item Layer** (📄 Files): Extracts structured facts (`MemoryItem`) with embeddings and salience scores.
3.  **Category Layer** (📁 Folders): Aggregates items into auto-organized topic summaries (`MemoryCategory`).

This architecture enables both **reactive queries** (user-initiated retrieval) and **proactive context loading** (anticipatory information assembly), supporting memU's core value proposition as a "24/7 always-on proactive memory framework."

**Sources**: [README.md:43-76](), [README.md:88-95]()

---

## Architecture Overview

The three-layer system enables dual-mode operation by mapping natural language concepts to specific code entities.

### Natural Language to Code Entity Mapping

| Layer | Concept | Code Entity | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Resource** | Raw Data | `Resource` | Provenance, raw content storage, modality handling |
| **Item** | Extracted Fact | `MemoryItem` | Atomic insights, salience tracking, deduplication |
| **Category** | Topic Folder | `MemoryCategory` | Aggregation, high-level summaries, hierarchical indexing |
| **Relation** | File in Folder | `CategoryItem` | Linking items to their respective semantic categories |

### System Entity Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT["User Interactions<br/>(Chats, Docs, Images)"]
        FACTS["Extracted Facts<br/>(Preferences, Events)"]
        TOPICS["Organized Topics<br/>(Personal, Work)"]
    end

    subgraph "Code Entity Space"
        RES["Resource Class<br/>(src/memu/database/models.py)"]
        ITEM["MemoryItem Class<br/>(src/memu/database/models.py)"]
        CAT["MemoryCategory Class<br/>(src/memu/database/models.py)"]
        REL["CategoryItem Class<br/>(src/memu/database/models.py)"]
    end

    subgraph "Storage Layer"
        PG["PostgresMemoryItemRepo"]
        SQLITE["SQLiteMemoryItemRepo"]
        INMEM["InMemoryMemoryItemRepository"]
    end

    INPUT -.->|"ingest"| RES
    FACTS -.->|"model"| ITEM
    TOPICS -.->|"summarize"| CAT

    RES --> ITEM
    ITEM --> REL
    REL --> CAT

    ITEM --> PG
    ITEM --> SQLITE
    ITEM --> INMEM
```

**Sources**: [src/memu/database/models.py:68-106](), [src/memu/database/sqlite/repositories/memory_item_repo.py:23-52](), [src/memu/database/postgres/repositories/memory_item_repo.py:14-30]()

---

## Layer 1: Resource Layer

The Resource Layer acts as the "mount point" for raw data, storing original conversations, documents, images, videos, and audio with full provenance tracking.

### Resource Data Model
The `Resource` class [src/memu/database/models.py:68-74]() tracks the origin of all memories:
*   `url`: Source identifier.
*   `modality`: Input type (e.g., `conversation`, `image`).
*   `local_path`: Reference to blob storage.
*   `embedding`: Vector for the raw resource (often based on captions).

**Sources**: [src/memu/database/models.py:68-74]()

---

## Layer 2: MemoryItem Layer

The MemoryItem Layer stores discrete, structured facts. Each item is a "file" in the memory filesystem metaphor.

### MemoryItem Structure and Salience
The `MemoryItem` [src/memu/database/models.py:76-94]() includes an `extra` field used for reinforcement and deduplication.

| Field | Purpose | Code Reference |
| :--- | :--- | :--- |
| `memory_type` | Categorizes the item (profile, event, skill, etc.) | [src/memu/database/models.py:12-12]() |
| `summary` | The actual extracted textual fact | [src/memu/database/models.py:79-79]() |
| `content_hash` | MD5/SHA256 hash used for deduplication | [src/memu/database/models.py:15-32]() |
| `reinforcement_count` | Tracks how many times a fact was repeated | [src/memu/database/inmemory/repositories/memory_item_repo.py:139-144]() |

### Tool Memory Specialization
A specific `memory_type` is `"tool"`, which uses the `ToolCallResult` model [src/memu/database/models.py:43-66]() to track execution success, time cost, and input/output hashes.

**Sources**: [src/memu/database/models.py:76-94](), [src/memu/database/models.py:15-32](), [src/memu/database/inmemory/repositories/memory_item_repo.py:122-167]()

---

## Layer 3: MemoryCategory Layer

The MemoryCategory Layer provides "folder-like" aggregation. It uses the `MemoryCategory` model [src/memu/database/models.py:96-101]() to store high-level summaries of grouped items.

### Category-Item Relations
The `CategoryItem` model [src/memu/database/models.py:103-106]() functions as the link between the Item and Category layers, enabling a many-to-many relationship where one fact can reside in multiple semantic "folders."

### Implementation Flow: Memorize to Persist

```mermaid
sequenceDiagram
    participant Pipeline as WorkflowRunner
    participant Repo as MemoryItemRepo
    participant DB as SQLModel/Database

    Pipeline->>Repo: create_item(summary, type, user_data)
    Note over Repo: compute_content_hash(summary, type)
    Repo->>DB: select existing where content_hash
    alt Duplicate Found
        Repo->>DB: update reinforcement_count += 1
    else New Item
        Repo->>DB: insert new MemoryItem
    end
    Repo-->>Pipeline: Return MemoryItem
```

**Sources**: [src/memu/database/models.py:103-106](), [src/memu/database/inmemory/repositories/memory_item_repo.py:62-167](), [src/memu/database/sqlite/repositories/memory_item_repo.py:119-162]()

---

## Storage and Repositories

MemU abstracts the three-layer architecture behind a repository pattern, allowing pluggable backends.

### Repository Implementations
*   **SQLite**: `SQLiteMemoryItemRepo` [src/memu/database/sqlite/repositories/memory_item_repo.py:23-24]() uses `json_extract` to query the `extra` field for `ref_id` or `content_hash`.
*   **PostgreSQL**: `PostgresMemoryItemRepo` [src/memu/database/postgres/repositories/memory_item_repo.py:14-14]() leverages native JSONB and `pgvector`.
*   **InMemory**: `InMemoryMemoryItemRepository` [src/memu/database/inmemory/repositories/memory_item_repo.py:16-16]() provides fast, non-persistent storage for testing.

### Scoped Models
To support multi-tenancy (e.g., `user_id`, `agent_id`), memU uses `merge_scope_model` [src/memu/database/models.py:108-121]() and `build_scoped_models` [src/memu/database/models.py:124-134](). This dynamically creates Pydantic and SQLModel classes that combine core memory fields with user-defined scope fields.

**Sources**: [src/memu/database/sqlite/repositories/memory_item_repo.py:134-145](), [src/memu/database/postgres/repositories/memory_item_repo.py:173-182](), [src/memu/database/models.py:108-134]()

---

# Page: Proactive Memory Lifecycle

# Proactive Memory Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/proactive/memory/config.py](examples/proactive/memory/config.py)
- [examples/proactive/memory/local/__init__.py](examples/proactive/memory/local/__init__.py)
- [examples/proactive/memory/local/common.py](examples/proactive/memory/local/common.py)
- [examples/proactive/memory/local/memorize.py](examples/proactive/memory/local/memorize.py)
- [examples/proactive/memory/local/tools.py](examples/proactive/memory/local/tools.py)
- [examples/proactive/memory/platform/__init__.py](examples/proactive/memory/platform/__init__.py)
- [examples/proactive/memory/platform/memorize.py](examples/proactive/memory/platform/memorize.py)
- [examples/proactive/memory/platform/tools.py](examples/proactive/memory/platform/tools.py)
- [examples/proactive/proactive.py](examples/proactive/proactive.py)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)

</details>



## Purpose and Scope

This document describes the **Proactive Memory Lifecycle**, the operational pattern that enables memU to function as a 24/7 always-on memory system that continuously learns from agent interactions without explicit user commands. The lifecycle consists of four phases: **Monitor**, **Memorize & Extract**, **Predict Intent**, and **Run Proactive Tasks**, operating in parallel with a Main Agent's execution loop [readme/README_en.md:106-156]().

This page focuses on the conceptual model and implementation patterns. For details on the underlying memory pipeline, see **7.1. Memory Processing Pipeline**. For retrieval mechanisms, see **7.2. Retrieval Pipeline** and **2.3. Dual Retrieval Methods**.

**Sources:** [readme/README_en.md:106-156](), [examples/proactive/proactive.py:1-199]()

---

## Architecture Overview

The Proactive Memory Lifecycle involves two parallel agents operating through a continuous synchronization loop:

**Lifecycle Interaction Model**
```mermaid
graph TB
    subgraph "Main Agent Execution [proactive.py]"
        MA1["1. RECEIVE USER INPUT<br/>get_user_input()"]
        MA2["2. PLAN & EXECUTE<br/>ClaudeSDKClient.query()"]
        MA3["3. RESPOND TO USER<br/>process_response()"]
        MA4["4. LOOP<br/>run_conversation_loop()"]
        
        MA1 --> MA2
        MA2 --> MA3
        MA3 --> MA4
        MA4 --> MA1
    end
    
    subgraph "MemU Bot Proactive Loop [MemoryService]"
        MB1["1. MONITOR INPUT/OUTPUT<br/>check_and_memorize()"]
        MB2["2. MEMORIZE & EXTRACT<br/>MemoryService.memorize()"]
        MB3["3. PREDICT USER INTENT<br/>_get_todos()"]
        MB4["4. RUN PROACTIVE TASKS<br/>get_next_input() injection"]
        
        MB1 --> MB2
        MB2 --> MB3
        MB3 --> MB4
        MB4 --> MB1
    end
    
    subgraph "Continuous Sync"
        SYNC["Continuous Sync Loop<br/>Agent ⟷ MemU Bot ⟷ DB"]
    end
    
    USER["User Query"] --> MA1
    MA1 -.observe.-> MB1
    MA2 <-.inject memory.-> MB4
    MB2 -.store.-> SYNC
    MB4 -.retrieve.-> SYNC
```

The Main Agent handles user interactions directly, while the MemU Bot operates asynchronously in the background, monitoring interactions and preparing proactive intelligence [examples/proactive/proactive.py:125-153]().

**Sources:** [readme/README_en.md:106-156](), [examples/proactive/proactive.py:125-153]()

---

## Phase 1: Monitor Input/Output

### Observation Pattern

The MemU Bot continuously observes interactions between the user and the Main Agent, tracking conversation flow without interrupting execution. The monitoring phase determines when to trigger memorization based on configurable thresholds [examples/proactive/proactive.py:97-123]().

**Monitoring Sequence**
```mermaid
sequenceDiagram
    participant User
    participant MainAgent as "Main Agent"
    participant Monitor as "Monitoring Logic<br/>check_and_memorize()"
    participant Task as "Background Task<br/>RUNNING_MEMORIZATION"
    
    User->>MainAgent: "Create a FastAPI example"
    MainAgent->>User: "I'll create that for you..."
    
    Note over Monitor: Track conversation_messages
    Monitor->>Monitor: len(messages) < N_MESSAGES_MEMORIZE?
    
    User->>MainAgent: "Add error handling"
    MainAgent->>User: "Adding error handling..."
    
    Monitor->>Monitor: Reached threshold (2)
    Monitor->>Task: trigger_memorize(messages.copy())
    Note over Task: asyncio.create_task(memorize(...))
```

**Key Implementation Details:**

| Component | Description | Location |
|-----------|-------------|----------|
| `check_and_memorize()` | Checks message count and triggers memorization | [examples/proactive/proactive.py:97-124]() |
| `trigger_memorize()` | Creates background task for memorization | [examples/proactive/proactive.py:20-34]() |
| `RUNNING_MEMORIZATION` | Global task tracker to prevent duplicate tasks | [examples/proactive/proactive.py:17]() |
| `N_MESSAGES_MEMORIZE` | Threshold for triggering memorization (default: 2) | [examples/proactive/proactive.py:16]() |

### Threshold-Based Triggering

The system uses a configurable message threshold to balance between real-time learning and LLM call efficiency. When the threshold is reached, memorization occurs asynchronously [examples/proactive/proactive.py:104-123]():

```python
# From examples/proactive/proactive.py:104-123
if len(conversation_messages) < N_MESSAGES_MEMORIZE:
    return

# Check if there's a running memorization task
if RUNNING_MEMORIZATION is not None:
    if not RUNNING_MEMORIZATION.done():
        print("\n[Info] Have running memorization, skipping...")
        return
```

**Sources:** [examples/proactive/proactive.py:16-34](), [examples/proactive/proactive.py:97-124]()

---

## Phase 2: Memorize & Extract

### Asynchronous Memorization

Once triggered, the memorization process runs in a background task, allowing the Main Agent to continue servicing user requests without blocking [examples/proactive/proactive.py:27-28]().

**Background Pipeline Flow**
```mermaid
graph LR
    subgraph "Main Thread"
        MT1["Continue conversation"]
        MT2["Process user input"]
    end
    
    subgraph "Background Task"
        BT1["dump_conversation_resource()"]
        BT2["MemoryService.memorize()"]
        BT3["Extraction Steps"]
        
        BT1 --> BT2
        BT2 --> BT3
    end
    
    TRIGGER["trigger_memorize()"] --> BT1
    TRIGGER -.non-blocking.-> MT1
```

**Memorization Pipeline Steps:**

| Step | Function | Purpose | Location |
|------|----------|---------|----------|
| 1. Resource Dump | `dump_conversation_resource()` | Serialize conversation to JSON file | [examples/proactive/memory/local/memorize.py:13-31]() |
| 2. Memorize | `MemoryService.memorize()` | Trigger 7-step memorize pipeline | [examples/proactive/memory/local/memorize.py:34-38]() |
| 3. Extraction | `memorize_config` | Use custom prompts to extract "records" | [examples/proactive/memory/config.py:1-24]() |

### Resource Serialization

Conversations are serialized to JSON files with timestamps for traceability [examples/proactive/memory/local/memorize.py:26-31]():

```python
# From examples/proactive/memory/local/memorize.py:26-31
time_string = pendulum.now().format("YYYYMMDD_HHmmss")
resource_url = Path(__file__).parent / "data" / f"conv_{time_string}.json"
resource_url.parent.mkdir(parents=True, exist_ok=True)
with open(resource_url, "w") as f:
    json.dump(resource_data, f, indent=4, ensure_ascii=False)
```

**Sources:** [examples/proactive/memory/local/memorize.py:13-38](), [examples/proactive/proactive.py:20-34]()

---

## Phase 3: Predict User Intent

### Pattern Analysis for Intent Prediction

The MemU Bot analyzes stored memories to predict what the user will need next. This is implemented through category-level retrieval, particularly monitoring the `todo` category for planned tasks [examples/proactive/memory/local/tools.py:22-32]().

**Intent Prediction Flow**
```mermaid
graph TD
    A["get_next_input(iteration)"] --> B{"iteration == 0?"}
    B -->|Yes| C["await get_user_input()"]
    B -->|No| D["await _get_todos()"]
    D --> E["MemoryService.list_memory_categories()"]
    E --> F{"'[todo]' in summary?"}
    F -->|Yes| G["Return todo-based input"]
    F -->|No| H["await get_user_input()"]
```

**Key Implementation:**
The `_get_todos()` function retrieves the "todo" category summary, which acts as a continuously updated task list [examples/proactive/memory/local/tools.py:22-32]():

```python
# From examples/proactive/memory/local/tools.py:22-32
async def _get_todos() -> str:
    memory_service = get_memory_service()
    result = await memory_service.list_memory_categories(where={"user_id": USER_ID})
    categories = result["categories"]
    # ... find "todo" category summary
```

**Sources:** [examples/proactive/proactive.py:37-58](), [examples/proactive/memory/local/tools.py:22-32]()

---

## Phase 4: Run Proactive Tasks

### Context Pre-fetching

The MemU Bot proactively fetches relevant context and injects it into the Main Agent's execution loop [examples/proactive/proactive.py:54-55]().

**Autonomous Continuation Pattern:**
```python
# From examples/proactive/proactive.py:54-55
if todos and "[todo]" in todos.lower():
    return f"Please continue with the following todos:\n{todos}", False
```

### MCP Tool Integration

The MemU Bot exposes memory retrieval as MCP (Model Context Protocol) tools, allowing the Main Agent to explicitly request memory when needed [examples/proactive/memory/local/tools.py:42]():

| Tool Name | Function | Purpose | Location |
|-----------|----------|---------|----------|
| `memu_memory` | `get_memory()` | Retrieve memory by query | [examples/proactive/memory/local/tools.py:10-19]() |
| `memu_todos` | `get_todos()` | Retrieve current todo list | [examples/proactive/memory/local/tools.py:35-39]() |

**Sources:** [examples/proactive/proactive.py:37-58](), [examples/proactive/memory/local/tools.py:10-42]()

---

## Continuous Sync Loop

### Task Lifecycle Management

The system carefully manages background memorization tasks to prevent resource leaks and ensure graceful shutdown [examples/proactive/proactive.py:171-193]():

```python
# From examples/proactive/proactive.py:171-180
if RUNNING_MEMORIZATION is not None and not RUNNING_MEMORIZATION.done():
    print("\n[Info] Waiting for running memorization task to complete...")
    try:
        await RUNNING_MEMORIZATION
        print("\n[Memory] Running memorization completed successfully.")
```

**Sync Points:**

| Phase | Sync Operation | Direction |
|-------|----------------|-----------|
| **Monitor → Memorize** | `trigger_memorize()` copies messages | Agent → MemU Bot |
| **Memorize → Storage** | `MemoryService.memorize()` persists | MemU Bot → DB |
| **Storage → Intent** | `list_memory_categories()` reads | DB → MemU Bot |
| **Intent → Execute** | `get_next_input()` injects context | MemU Bot → Agent |

**Sources:** [examples/proactive/proactive.py:125-195](), [examples/proactive/memory/local/memorize.py:34-38]()

---

## Implementation: Local vs Platform

### Local Deployment

The local implementation uses a shared `MemoryService` instance initialized with custom configurations [examples/proactive/memory/local/common.py:21-30]().

**Local Component Bridge**
```mermaid
graph TD
    APP["proactive.py<br/>Main Application"]
    COMMON["memory/local/common.py<br/>get_memory_service()"]
    SERVICE["MemoryService instance"]
    CONFIG["memory/config.py<br/>memorize_config"]
    
    APP --> COMMON
    COMMON --> SERVICE
    SERVICE --> CONFIG
```

### Configuration for Proactive Behavior

The proactive example defines a custom `record` memory type and `todo` category to track tasks [examples/proactive/memory/config.py:1-50]():

| Configuration | Purpose | Location |
|---------------|---------|----------|
| `memory_types: ["record"]` | Extract action-oriented records | [examples/proactive/memory/config.py:2-4]() |
| `todo` category | Dedicated category for task tracking | [examples/proactive/memory/config.py:25-49]() |
| `retrieve_config` | RAG-based retrieval for speed | [examples/proactive/memory/config.py:52-66]() |

**Sources:** [examples/proactive/memory/local/common.py:11-31](), [examples/proactive/memory/config.py:1-67]()

---

# Page: Dual Retrieval Methods

# Dual Retrieval Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/prompts/retrieve/llm_category_ranker.py](src/memu/prompts/retrieve/llm_category_ranker.py)
- [src/memu/prompts/retrieve/llm_item_ranker.py](src/memu/prompts/retrieve/llm_item_ranker.py)
- [src/memu/prompts/retrieve/llm_resource_ranker.py](src/memu/prompts/retrieve/llm_resource_ranker.py)
- [src/memu/prompts/retrieve/pre_retrieval_decision.py](src/memu/prompts/retrieve/pre_retrieval_decision.py)
- [src/memu/prompts/retrieve/query_rewriter_judger.py](src/memu/prompts/retrieve/query_rewriter_judger.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page explains memU's dual retrieval strategy: **RAG-based (fast)** and **LLM-based (deep reasoning)** methods. Unlike traditional RAG systems that rely solely on vector search, memU supports a tiered approach that can leverage LLM comprehension to navigate its three-layer memory hierarchy. This page details the implementation of both workflows, the sufficiency check logic, and the transition from Natural Language queries to Code Entity retrieval.

Key implementation logic resides in the `RetrieveMixin` [[src/memu/app/retrieve.py:27-40]]() and the `MemoryService` [[src/memu/app/service.py:114-125]]().

## Overview of Retrieval Methods

memU allows switching between two primary retrieval pipelines via `RetrieveConfig.method` [[src/memu/app/settings.py:102-105]]().

| Method | Mechanism | Speed | Reasoning Depth | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **RAG** | Vector similarity (Cosine) | High | Low | Large-scale memory, low-latency needs |
| **LLM** | Direct LLM Ranking/Selection | Low | High | Complex intent, nuanced cross-referencing |

Sources: [[src/memu/app/retrieve.py:63-66]](), [[src/memu/app/settings.py:102-105]]()

## Retrieval Architecture

The retrieval system is implemented as a set of `WorkflowStep` objects managed by a `WorkflowRunner` [[src/memu/workflow/step.py:36-37]](). The system bridges the user's natural language query into specific database entities (`MemoryCategory`, `MemoryItem`, `Resource`).

### Diagram: Natural Language to Code Entity Mapping
This diagram shows how the `RetrieveMixin` methods transform a query into specific data models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query String"]
        Rewriter["_rag_route_intention"]
    end

    subgraph "Processing Logic (RetrieveMixin)"
        Step1["_rag_route_category"]
        Step2["_rag_recall_items"]
        Step3["_rag_recall_resources"]
    end

    subgraph "Code Entity Space (Database Models)"
        Cat["MemoryCategory"]
        Item["MemoryItem"]
        Res["Resource"]
    end

    UserQuery --> Rewriter
    Rewriter -- "active_query" --> Step1
    Step1 -- "category_hits" --> Cat
    Step1 --> Step2
    Step2 -- "item_hits" --> Item
    Step2 --> Step3
    Step3 -- "resource_hits" --> Res

    style UserQuery fill:none,stroke-dasharray: 5 5
    style Cat stroke-width:2px
    style Item stroke-width:2px
    style Res stroke-width:2px
```
Sources: [[src/memu/app/retrieve.py:106-165]](), [[src/memu/database/models.py:15-18]]()

---

## 1. RAG-Based Retrieval (Fast)

The RAG workflow (`retrieve_rag`) uses vector embeddings to perform similarity searches across the hierarchical layers. It is defined in `_build_rag_retrieve_workflow` [[src/memu/app/retrieve.py:106-107]]().

### Key Stages:
1.  **Intent Routing**: Uses `_rag_route_intention` to decide if retrieval is needed and rewrites the query [[src/memu/app/retrieve.py:108-116]]().
2.  **Category Discovery**: `_rag_route_category` performs a vector search against `MemoryCategory` summaries [[src/memu/app/retrieve.py:118-125]]().
3.  **Item Recall**: `_rag_recall_items` searches `MemoryItem` records filtered by the discovered categories [[src/memu/app/retrieve.py:148-163]]().

### Vector Search Implementation
The system uses `cosine_topk` for in-memory similarity calculation [[src/memu/database/inmemory/vector.py:11-12]]().

Sources: [[src/memu/app/retrieve.py:106-165]](), [[src/memu/database/inmemory/vector.py:11-12]]()

---

## 2. LLM-Based Retrieval (Deep Reasoning)

The LLM workflow (`retrieve_llm`) replaces vector similarity with LLM-based ranking. This is useful when the relationship between the query and memory is semantic rather than keyword-based.

### Tiered Ranking Prompts
The LLM method uses specialized prompts for each layer of the hierarchy:
*   **Category Ranking**: Uses `LLM_CATEGORY_RANKER_PROMPT` to select relevant categories [[src/memu/prompts/retrieve/llm_category_ranker.py:1-35]]().
*   **Item Ranking**: Uses `LLM_ITEM_RANKER_PROMPT` to select items within those categories [[src/memu/prompts/retrieve/llm_item_ranker.py:1-40]]().
*   **Resource Ranking**: Uses `LLM_RESOURCE_RANKER_PROMPT` for the final raw data layer [[src/memu/prompts/retrieve/llm_resource_ranker.py:1-40]]().

### Diagram: LLM Retrieval Data Flow
This diagram illustrates the flow from `RetrieveMixin` handlers to the LLM ranking logic.

```mermaid
graph LR
    subgraph "RetrieveMixin Handlers"
        H1["_llm_route_category"]
        H2["_llm_recall_items"]
    end

    subgraph "LLM Prompts"
        P1["llm_category_ranker.py"]
        P2["llm_item_ranker.py"]
    end

    subgraph "LLM Client"
        C1["OpenAISDKClient.chat"]
    end

    H1 --> P1
    P1 --> C1
    C1 -- "JSON [category_ids]" --> H1
    H1 --> H2
    H2 --> P2
    P2 --> C1
    C1 -- "JSON [item_ids]" --> H2
```
Sources: [[src/memu/app/retrieve.py:195-210]](), [[src/memu/llm/openai_sdk.py:39-46]](), [[src/memu/prompts/retrieve/llm_category_ranker.py:22-27]]()

---

## 3. Sufficiency Checks and Tiered Retrieval

To optimize token usage and performance, memU employs a **Progressive Sufficiency Check**. Instead of retrieving everything, the system checks if the current layer's information is enough to answer the user's query.

### Sufficiency Logic
The system uses `PRE_RETRIEVAL_SYSTEM_PROMPT` and `PRE_RETRIEVAL_USER_PROMPT` to judge the state of information [[src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40]]().

*   **Decision Points**:
    *   **After Category Discovery**: If the category summary itself answers the query, the workflow emits the response immediately [[src/memu/app/retrieve.py:127-146]]().
    *   **After Item Recall**: If specific facts (Memory Items) are sufficient, resource-level retrieval is skipped [[src/memu/app/retrieve.py:165-184]]().

### Query Rewriting
During the sufficiency check, the LLM also acts as a `query_rewriter`, incorporating conversation history to make subsequent searches more precise [[src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]]().

Sources: [[src/memu/app/retrieve.py:127-184]](), [[src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40]](), [[src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]]()

## Summary Table: When to Use Which Method

| Scenario | Recommended Method | Config Setting |
| :--- | :--- | :--- |
| **Real-time Chat** | RAG | `method="rag"` [[tests/test_inmemory.py:55]]() |
| **Complex Reasoning** | LLM | `method="llm"` [[tests/test_inmemory.py:70]]() |
| **High Precision** | LLM + Sufficiency | `sufficiency_check=True` [[src/memu/app/retrieve.py:61]]() |
| **Large Database** | RAG | `method="rag"` |

Sources: [[tests/test_inmemory.py:53-81]](), [[src/memu/app/retrieve.py:61-66]]()

---

# Page: Multi-modal Memory Processing

# Multi-modal Memory Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resources/conversations/conv1.json](examples/resources/conversations/conv1.json)
- [examples/resources/conversations/conv2.json](examples/resources/conversations/conv2.json)
- [examples/resources/conversations/conv3.json](examples/resources/conversations/conv3.json)
- [examples/resources/docs/doc1.txt](examples/resources/docs/doc1.txt)
- [examples/resources/docs/doc2.txt](examples/resources/docs/doc2.txt)
- [examples/resources/images/image1.png](examples/resources/images/image1.png)
- [examples/resources/logs/log1.txt](examples/resources/logs/log1.txt)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/utils/conversation.py](src/memu/utils/conversation.py)
- [src/memu/utils/video.py](src/memu/utils/video.py)

</details>



This page describes how memU processes different input types (conversations, documents, images, videos, audio) into a unified memory representation. Multi-modal processing enables memU to extract structured memories from diverse data sources while maintaining consistency across modalities.

For information about how extracted memories are organized into layers, see **2.1. Three-Layer Memory Architecture**. For details on memory extraction and categorization that occurs after preprocessing, see **7.1. Memory Processing Pipeline**.

---

## Overview

memU's multi-modal processing system transforms heterogeneous input data into standardized text and caption pairs that can be processed by the memory extraction pipeline. Each modality follows a tailored preprocessing path before converging into a unified format.

| Modality | Processing Approach | Output |
|----------|-------------------|--------|
| **conversation** | Segmentation + condensation | Indexed turns with optional segment captions |
| **document** | Text condensation | Condensed text summary |
| **image** | Vision API captioning | Image caption + metadata |
| **video** | Frame extraction + vision captioning | Per-frame captions + temporal context |
| **audio** | Transcription + text processing | Transcribed text + optional summary |

All modalities produce a list of preprocessed resources, each containing `text` and `caption` fields that feed into the memory extraction step.

**Sources:** [src/memu/app/memorize.py:689-794](), [src/memu/prompts/preprocess.py:1-40]()

---

## Processing Pipeline Architecture

Multi-modal processing occurs in the second step of the `memorize` workflow, immediately after resource ingestion.

### Workflow Step Integration

```mermaid
graph TB
    subgraph "Step 1: Ingest"
        INGEST["WorkflowStep(step_id='ingest_resource')"]
        FETCH["LocalFS.fetch"]
        INGEST --> FETCH
    end
    
    subgraph "Step 2: Preprocess (Multi-modal)"
        PREPROCESS["WorkflowStep(step_id='preprocess_multimodal')"]
        DISPATCHER["MemorizeMixin._preprocess_resource_url"]
        
        PREPROCESS --> DISPATCHER
        
        DISPATCHER --> CHECK_MODALITY{Modality type?}
        
        CHECK_MODALITY -->|conversation| CONV["_preprocess_conversation"]
        CHECK_MODALITY -->|document| DOC["_preprocess_document"]
        CHECK_MODALITY -->|image| IMG["_preprocess_image"]
        CHECK_MODALITY -->|video| VID["_preprocess_video"]
        CHECK_MODALITY -->|audio| AUD["_prepare_audio_text + _preprocess_audio"]
        
        CONV --> FORMAT[Format to preprocessed_resources]
        DOC --> FORMAT
        IMG --> FORMAT
        VID --> FORMAT
        AUD --> FORMAT
    end
    
    subgraph "Step 3: Extract"
        EXTRACT["WorkflowStep(step_id='extract_items')"]
        FORMAT --> EXTRACT
    end
    
    INPUT["Resource Input (URL + Modality)"] --> INGEST
    FETCH --> PREPROCESS
    EXTRACT --> OUTPUT["Structured MemoryItems"]
```

**Sources:** [src/memu/app/memorize.py:97-166](), [src/memu/app/memorize.py:186-197]()

---

## Modality Dispatcher

The `_preprocess_resource_url` method acts as the central dispatcher that routes each modality to its specific handler. It performs three key functions:

1.  **Prompt Resolution**: Retrieves modality-specific preprocessing prompts from `MemorizeConfig.multimodal_preprocess_prompts` or falls back to defaults in `PREPROCESS_PROMPTS`.
2.  **Audio Transcription**: Special handling for audio modality using `_prepare_audio_text` to obtain text before dispatching.
3.  **Handler Dispatch**: Routes to `_dispatch_preprocessor` with the appropriate handler function.

**Sources:** [src/memu/app/memorize.py:689-794](), [src/memu/prompts/preprocess.py:1-35]()

---

## Conversation Processing

Conversations receive sophisticated preprocessing to handle multi-turn dialogue structure.

### Processing Steps

1.  **Format Conversion**: Raw conversation JSON is converted to an indexed format via `format_conversation_for_preprocess` in `src/memu/utils/conversation.py`.
2.  **LLM Processing**: The formatted conversation is sent to an LLM with a condensation/segmentation prompt.
3.  **Segment Parsing**: The response is parsed using `defusedxml` to extract segments defined by `<segment start="..." end="..." />` tags.
4.  **Caption Generation**: Each segment optionally receives a caption via the LLM to provide high-level context.

### Indexed Conversation Format

```python
# Input: JSON conversation from examples/resources/conversations/conv1.json
[
  {"role": "user", "content": "Hi! I'm Alex."},
  {"role": "assistant", "content": "Nice to meet you, Alex!"}
]

# Output: Indexed format produced by format_conversation_for_preprocess
[0] [user]: Hi! I'm Alex.
[1] [assistant]: Nice to meet you, Alex!
```

**Sources:** [src/memu/app/memorize.py:796-837](), [src/memu/utils/conversation.py:7-36](), [src/memu/utils/conversation.py:60-69]()

---

## Image and Video Processing

memU utilizes vision-capable LLM APIs and local utilities to process visual media.

### Image Processing
Images are processed using `OpenAISDKClient.vision` (or equivalent). The image is read from the `local_path`, encoded as base64, and sent to the vision model with a description prompt. The resulting caption is stored in the `caption` field while `text` remains `None`.

### Video Frame Extraction
Videos undergo frame extraction using the `VideoFrameExtractor` utility, which relies on `ffmpeg` and `ffprobe`.

```mermaid
flowchart TD
    START["_preprocess_video"] --> EXTRACT["VideoFrameExtractor.extract_multiple_frames"]
    EXTRACT --> PROBE["ffprobe: Get Duration"]
    PROBE --> CALC["Calculate N timestamps"]
    CALC --> FFMPEG["ffmpeg: Extract JPEGs"]
    
    FFMPEG --> VISION["LLMClient.vision (Parallel)"]
    VISION --> MERGE["Merge per-frame captions"]
    MERGE --> OUTPUT["[{text: None, caption: merged_text}]"]
```

**Key Video Utilities:**
*   `VideoFrameExtractor.is_ffmpeg_available()`: Checks for system binaries.
*   `VideoFrameExtractor.extract_middle_frame()`: Simple extraction for single-frame analysis.
*   `VideoFrameExtractor.extract_multiple_frames()`: Evenly samples frames across the video duration (defaulting to 3 frames in many workflows).

**Sources:** [src/memu/app/memorize.py:882-945](), [src/memu/utils/video.py:15-28](), [src/memu/utils/video.py:121-140](), [src/memu/llm/openai_sdk.py:89-108]()

---

## Audio Processing

Audio files require transcription before text-based preprocessing can occur.

### Two-Phase Processing

1.  **Preparation**: `_prepare_audio_text` identifies the file type. If it is a supported audio format (e.g., `.mp3`, `.wav`, `.m4a`), it calls `llm_client.transcribe`.
2.  **Transcription**: The `OpenAISDKClient.transcribe` method uses the Whisper API (or `gpt-4o-mini-transcribe`) to convert audio to text.
3.  **Summarization**: The transcript is then passed to `_preprocess_audio`, which uses an LLM to condense the transcript into a manageable summary for memory extraction.

**Sources:** [src/memu/app/memorize.py:737-770](), [src/memu/app/memorize.py:947-955](), [src/memu/llm/openai_sdk.py:172-191]()

---

## Unified Output Format

All modality handlers produce a standardized list of dictionaries, which are stored in the `preprocessed_resources` key of the `WorkflowState`.

### Preprocessed Resource Schema

```python
# Structure of an item in state["preprocessed_resources"]
{
    "text": str | None,      # Text content (Transcript, Condensed Doc, Indexed Conv)
    "caption": str | None    # Descriptive metadata (Image/Video caption, Conv segment summary)
}
```

### Data Flow to Persistence

```mermaid
sequenceDiagram
    participant P as _preprocess_multimodal
    participant E as _memorize_extract_items
    participant C as _memorize_categorize_items
    participant D as Database (SQL/Vector)

    P->>E: preprocessed_resources
    Note over E: LLM extracts MemoryItems<br/>from text/caption
    E->>C: resource_plans
    Note over C: Generate Embeddings<br/>using embed_llm_profile
    C->>D: Resource, MemoryItem, CategoryItem
```

**Sources:** [src/memu/app/memorize.py:117-130](), [src/memu/app/memorize.py:140-147](), [src/memu/app/memorize.py:186-197]()

---

## LLM Interception and Observability

During multi-modal processing, every LLM call (vision, transcription, summarization) is wrapped by the `LLMClientWrapper`. This allows for:
*   **Context Tracking**: Capturing `step_id` (e.g., `preprocess_multimodal`) and `operation` (e.g., `vision`).
*   **Interceptors**: Running `before`, `after`, or `on_error` hooks for logging and cost tracking.
*   **Metadata**: Attaching modality information to the `LLMCallMetadata`.

**Sources:** [src/memu/llm/wrapper.py:17-27](), [src/memu/llm/wrapper.py:89-96](), [src/memu/llm/wrapper.py:141-150]()

---

# Page: Memory Types and Salience

# Memory Types and Salience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [tests/test_salience.py](tests/test_salience.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)

</details>



This page explains memU's memory type system and salience-aware ranking mechanism. Memory types categorize extracted facts into semantic classes (profile, event, skill, tool, knowledge, behavior), each with specialized extraction prompts. Salience ranking combines vector similarity with reinforcement count and recency decay to prioritize frequently accessed, recently used memories.

For information about how memories are extracted from resources, see [Memory Processing Pipeline](#7.1). For retrieval mechanics, see [Retrieval Pipeline](#7.2).

---

## Memory Type System

memU supports six memory types defined as a union type in [src/memu/database/models.py:12]():

| Memory Type | Purpose | Example Use Case |
|-------------|---------|------------------|
| `profile` | Facts about entities (people, organizations, preferences) | "User prefers dark mode", "Alice works at Google" |
| `event` | Temporal occurrences with time context | "Met with team on Jan 15th", "Deployed v2.0 last week" |
| `skill` | Technical competencies and abilities | "Expert in Python async programming", "Can debug Kubernetes issues" |
| `tool` | Tool usage patterns and execution results | "file_reader works for JSON configs", "API timeout after 30s" |
| `knowledge` | General facts and conceptual information | "React uses virtual DOM", "TCP ensures reliable delivery" |
| `behavior` | Patterns and habits | "User codes in the morning", "Team meets every Monday" |

### Code Entity Space: Memory Data Structures
The following diagram bridges the natural language concepts to the specific Pydantic and SQLModel entities used in the codebase.

```mermaid
graph TB
    subgraph "Memory Type System [src/memu/database/models.py]"
        MT["MemoryType<br/>Literal Union"]
        
        PROFILE["profile"]
        EVENT["event"]
        SKILL["skill"]
        TOOL["tool"]
        KNOWLEDGE["knowledge"]
        BEHAVIOR["behavior"]
        
        MT --> PROFILE
        MT --> EVENT
        MT --> SKILL
        MT --> TOOL
        MT --> KNOWLEDGE
        MT --> BEHAVIOR
    end
    
    subgraph "Storage Model [src/memu/database/models.py]"
        ITEM["MemoryItem Class"]
        EXTRA["extra: dict[str, Any]"]
        
        PROFILE --> ITEM
        EVENT --> ITEM
        SKILL --> ITEM
        TOOL --> ITEM
        KNOWLEDGE --> ITEM
        BEHAVIOR --> ITEM
        
        ITEM -->|contains| EXTRA
        
        subgraph "Salience Fields (in extra)"
            HASH["content_hash: str"]
            COUNT["reinforcement_count: int"]
            LAST["last_reinforced_at: str"]
        end
        
        subgraph "Tool Fields (in extra)"
            W2U["when_to_use: str"]
            META["metadata: dict"]
            CALLS["tool_calls: list[dict]"]
        end
        
        EXTRA --> HASH
        EXTRA --> COUNT
        EXTRA --> LAST
        EXTRA --> W2U
        EXTRA --> META
        EXTRA --> CALLS
    end
```

**Sources:** [src/memu/database/models.py:12](), [src/memu/database/models.py:76-94]()

---

## Default Memory Types and Configuration

The system uses a subset of memory types by default, defined in [src/memu/prompts/memory_type/__init__.py:4]():

```python
DEFAULT_MEMORY_TYPES: list[str] = ["profile", "event"]
```

This minimizes extraction overhead. Additional types can be enabled via `MemorizeConfig`. Each memory type has dedicated extraction prompts stored in [src/memu/prompts/memory_type/]() using a standardized block structure [src/memu/prompts/memory_type/__init__.py:30-38]().

| Prompt Block | Purpose | File Reference (Tool Example) |
|--------------|---------|-------------------------------|
| `objective` | Task definition and role | [src/memu/prompts/memory_type/tool.py:1-5]() |
| `workflow` | Step-by-step process | [src/memu/prompts/memory_type/tool.py:6-17]() |
| `rules` | Extraction constraints | [src/memu/prompts/memory_type/tool.py:19-43]() |
| `category` | Category injection point | [src/memu/prompts/memory_type/tool.py:45-48]() |
| `output` | XML format specification | [src/memu/prompts/memory_type/tool.py:50-62]() |
| `examples` | Few-shot learning examples | [src/memu/prompts/memory_type/tool.py:64-93]() |
| `input` | Resource content injection | [src/memu/prompts/memory_type/tool.py:95-100]() |

**Sources:** [src/memu/prompts/memory_type/__init__.py:1-46](), [src/memu/prompts/memory_type/tool.py:1-121]()

---

## Salience-Aware Ranking

Salience ranking extends vector similarity by incorporating frequency and temporal signals. The scoring formula combines similarity, reinforcement count, and exponential recency decay.

### Salience Logic Flow
This diagram illustrates the implementation of `salience_score` and `cosine_topk_salience`.

```mermaid
graph LR
    QUERY["Query Vector"] --> SIM["_cosine() [tests/test_salience.py:42]"]
    
    subgraph "Salience Calculation [tests/test_salience.py:23]"
        REINF["reinforcement_count"] --> LOG["math.log(count + 1)"]
        TIME["last_reinforced_at"] --> DECAY["math.exp(-0.693 * days / half_life)"]
        
        LOG --> FORMULA["salience_score()"]
        DECAY --> FORMULA
        SIM --> FORMULA
    end
    
    FORMULA --> RANK["cosine_topk_salience()"]
    RANK --> RESULTS["Sorted List[Tuple[id, score]]"]
```

### Salience Formula Implementation

The logic is tested and implemented as follows [tests/test_salience.py:23-39]():

```python
def salience_score(
    similarity: float,
    reinforcement_count: int,
    last_reinforced_at: datetime | None,
    recency_decay_days: float = 30.0,
) -> float:
    reinforcement_factor = math.log(reinforcement_count + 1)
    # Recency decay: exp(-0.693 * days / half_life) where 0.693 is ln(2)
    # This creates a half-life of recency_decay_days
    days_ago = (now - last_reinforced_at).total_seconds() / 86400
    recency_factor = math.exp(-0.693 * days_ago / recency_decay_days)
    
    return similarity * reinforcement_factor * recency_factor
```

**Sources:** [tests/test_salience.py:23-39](), [src/memu/database/inmemory/repositories/memory_item_repo.py:180-192]()

---

## Deduplication and Reinforcement

When `reinforce=True` is used, the system performs content-based deduplication to prevent redundant memory entries.

### Create-or-Reinforce Lifecycle
This sequence describes the behavior in `InMemoryMemoryItemRepository.create_item_reinforce` and its SQL equivalents.

```mermaid
sequenceDiagram
    participant MS as "MemoryService"
    participant Repo as "MemoryItemRepo"
    participant Hash as "compute_content_hash()"
    participant DB as "Database (SQLite/Postgres)"
    
    MS->>Repo: create_item(reinforce=True)
    Repo->>Hash: compute_content_hash(summary, type)
    Hash-->>Repo: content_hash (16-char hex)
    
    Repo->>DB: _find_by_hash(content_hash, user_data)
    
    alt Match Found (Deduplication)
        DB-->>Repo: existing MemoryItem
        Repo->>Repo: Increment reinforcement_count
        Repo->>Repo: Update last_reinforced_at
        Repo->>DB: Save updated extra fields
    else No Match
        Repo->>DB: Insert new MemoryItem with initial salience fields
    end
    Repo-->>MS: MemoryItem
```

### Content Hash Computation

The hash normalizes content (lowercase, collapse whitespace) to ensure semantic duplicates result in the same hash [src/memu/database/models.py:15-32]():

```python
def compute_content_hash(summary: str, memory_type: str) -> str:
    normalized = " ".join(summary.lower().split())
    content = f"{memory_type}:{normalized}"
    return hashlib.sha256(content.encode()).hexdigest()[:16]
```

**Sources:** [src/memu/database/models.py:15-32](), [src/memu/database/inmemory/repositories/memory_item_repo.py:122-167](), [src/memu/database/postgres/repositories/memory_item_repo.py:162-212]()

---

## Tool Memory: Special Memory Type

The `tool` memory type is specialized for tracking agent tool usage and outcomes. It utilizes `ToolCallResult` to store execution history.

### Tool Data Models

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `ToolCallResult` | Individual execution record | `success`, `time_cost`, `token_cost`, `call_hash` |
| `MemoryItem` (tool) | Aggregate usage pattern | `extra["when_to_use"]`, `extra["tool_calls"]` |

### Tool Performance Metrics

The utility function `get_tool_statistics` in [src/memu/utils/tool.py:55-102]() computes rolling metrics for the most recent `N` calls:

*   **success_rate**: Percentage of successful calls.
*   **avg_time_cost**: Mean execution time in seconds.
*   **avg_token_cost**: Mean LLM tokens consumed.
*   **avg_score**: Mean quality score (0.0 to 1.0).

### Call Deduplication
`ToolCallResult.generate_hash()` creates an MD5 hash of `tool_name`, `input`, and `output` to identify duplicate executions [src/memu/database/models.py:56-60]().

**Sources:** [src/memu/database/models.py:43-66](), [src/memu/utils/tool.py:1-103](), [tests/test_tool_memory.py:51-126]()

---

## Repository Implementation Details

All repository implementations (SQLite, Postgres, In-Memory) adhere to the `MemoryItemRepo` protocol [src/memu/database/repositories/memory_item.py:10-52]().

*   **SQLite**: Uses `json_extract` to filter by `ref_id` or `content_hash` within the JSON `extra` column [src/memu/database/sqlite/repositories/memory_item_repo.py:134-145]().
*   **Postgres**: Uses JSONB operators (e.g., `extra->>'content_hash'`) for high-performance deduplication checks [src/memu/database/postgres/repositories/memory_item_repo.py:178-182]().
*   **In-Memory**: Uses the `matches_where` utility to filter the dictionary-based state [src/memu/database/inmemory/repositories/memory_item_repo.py:62-77]().

**Sources:** [src/memu/database/repositories/memory_item.py:10-52](), [src/memu/database/sqlite/repositories/memory_item_repo.py:23-52](), [src/memu/database/postgres/repositories/memory_item_repo.py:14-30](), [src/memu/database/inmemory/repositories/memory_item_repo.py:16-21]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This page guides you through installing MemU, setting up your first `MemoryService` instance, and running basic memory operations. By the end, you will have processed your first resource and retrieved relevant memories.

For detailed API documentation, see [Python SDK Reference](#4). For production deployment guidance, see [Server Deployment](#6).

---

## Prerequisites

Before starting, ensure you have:

| Requirement | Details |
|------------|---------|
| **Python Version** | Python 3.13 or higher [pyproject.toml:10-10]() |
| **API Key** | OpenAI API key (or compatible LLM provider) |
| **Optional: Database** | PostgreSQL with pgvector extension (for production) [pyproject.toml:70-70]() |

---

## Installation

MemU is distributed via PyPI as `memu-py`. It uses the `maturin` build system to integrate high-performance Rust components. For detailed installation instructions, see [Installation](#3.1).

**Quick Install:**

```bash
pip install memu-py
```

**Development Install:**

```bash
git clone https://github.com/NevaMind-AI/memU
cd memU
pip install -e .
```

Sources: [README.md:9-11](), [pyproject.toml:1-40]()

---

## Your First Memory Operation

This example demonstrates the complete MemU workflow: initialize the service, memorize a conversation, and retrieve relevant information.

### Step 1: Initialize MemoryService

The `MemoryService` class [src/memu/app/service.py:38]() is the primary interface for all MemU operations. It requires configuration objects that define LLM backends, storage, and processing behavior.

**Minimal Configuration (In-Memory):**

```python
from memu.app import MemoryService
import os

service = MemoryService(
    llm_profiles={"default": {"api_key": os.environ["OPENAI_API_KEY"]}},
    database_config={
        "metadata_store": {"provider": "inmemory"},
    },
)
```

This creates a service with:
- **In-memory storage**: No database required; data exists only during runtime.
- **Default LLM profile**: Uses OpenAI's API with the specified key.
- **Default configurations**: All other settings use built-in defaults defined in `LLMProfilesConfig` [src/memu/llm/config.py:73]() and `DatabaseConfig` [src/memu/database/config.py:64]().

```mermaid
graph TB
    ENV["Environment<br/>OPENAI_API_KEY"]
    
    INIT["MemoryService.__init__<br/>src/memu/app/service.py:53"]
    
    LLM["llm_profiles<br/>LLMProfilesConfig"]
    DB["database_config<br/>DatabaseConfig"]
    
    METADATA["metadata_store:<br/>InMemoryMetadataStore"]
    VECTOR["vector_index:<br/>BruteForceVectorIndex"]
    
    SERVICE["MemoryService<br/>instance"]
    
    ENV --> INIT
    LLM --> INIT
    DB --> INIT
    
    DB --> METADATA
    DB --> VECTOR
    
    INIT --> SERVICE
    
    SERVICE -.contains.-> METADATA
    SERVICE -.contains.-> VECTOR
```

**Diagram: MemoryService Initialization with In-Memory Backend**

Sources: [tests/test_inmemory.py:17-36](), [src/memu/app/service.py:53-110]()

### Step 2: Memorize a Resource

The `memorize()` method [src/memu/app/service.py:130]() processes a resource (conversation, document, image, etc.) and extracts structured memory items organized into categories.

```python
result = await service.memorize(
    resource_url="./conversations/chat_001.json",
    modality="conversation",
    user={"user_id": "alice"}
)

print(f"Extracted {len(result['items'])} memory items")
for category in result['categories']:
    print(f"  {category['name']}: {category['summary'][:80]}...")
```

**Parameters:**
- `resource_url`: File path or URL to the resource.
- `modality`: Resource type - `"conversation"`, `"document"`, `"image"`, `"video"`, or `"audio"`.
- `user`: Optional user scope for multi-tenancy.

**Returns:**
- `resource`: Stored `Resource` model [src/memu/database/models.py:101]().
- `items`: List of extracted `MemoryItem` models [src/memu/database/models.py:133]().
- `categories`: Updated `MemoryCategory` summaries [src/memu/database/models.py:178]().

```mermaid
graph LR
    INPUT["resource_url<br/>+ modality"]
    
    MEMORIZE["service.memorize()<br/>src/memu/app/service.py:130"]
    
    PIPELINE["Memorize Pipeline<br/>src/memu/workflow/pipeline_manager.py:46"]
    
    RESOURCE["Resource<br/>Layer 1"]
    ITEMS["Memory Items<br/>Layer 2"]
    CATEGORIES["Categories<br/>Layer 3"]
    
    INPUT --> MEMORIZE
    MEMORIZE --> PIPELINE
    
    PIPELINE --> RESOURCE
    PIPELINE --> ITEMS
    PIPELINE --> CATEGORIES
    
    RESOURCE -.Layer 1.-> STORE[("Storage<br/>DatabaseProtocol")]
    ITEMS -.Layer 2.-> STORE
    CATEGORIES -.Layer 3.-> STORE
```

**Diagram: Memorize Operation Flow**

Sources: [tests/test_inmemory.py:39-42](), [src/memu/app/service.py:130-167](), [README.md:43-76]()

### Step 3: Retrieve Relevant Memories

The `retrieve()` method [src/memu/app/service.py:169]() queries the memory system using natural language. It supports conversation context for intent prediction and query rewriting.

```python
queries = [
    {"role": "user", "content": {"text": "Tell me about preferences"}},
    {"role": "assistant", "content": {"text": "Sure, I'll tell you about their preferences"}},
    {"role": "user", "content": {"text": "What are they"}}
]

result = await service.retrieve(
    queries=queries,
    where={"user_id": "alice"}
)
```

**Key Features:**
- **Query Rewriting**: The last query ("What are they") is evolved using conversation context.
- **Tiered Retrieval**: Searches across categories → items → resources.
- **Scope Filtering**: `where={"user_id": "alice"}` filters by the `UserConfig` [src/memu/database/config.py:34]() scope.

**Dual Retrieval Methods:**

| Method | Speed | Semantic Depth | Use Case |
|--------|-------|----------------|----------|
| `"rag"` (default) | Fast | Medium | Standard RAG-based search |
| `"llm"` | Slower | Deep | Complex queries requiring LLM reasoning |

To switch methods:

```python
service.retrieve_config.method = "llm"  # Defined in RetrieveConfig
result = await service.retrieve(queries=queries, where={"user_id": "alice"})
```

Sources: [tests/test_inmemory.py:54-81](), [src/memu/app/service.py:169-214](), [README.md:147-175]()

---

## Complete Example

The following sequence illustrates the interaction between components during a standard lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant MemoryService as MemoryService (src/memu/app/service.py)
    participant MemorizePipeline as Memorize Pipeline (src/memu/workflow/pipeline_manager.py)
    participant Storage as Storage (src/memu/database/repository/)
    
    User->>MemoryService: memorize(resource_url, modality, user)
    MemoryService->>MemorizePipeline: execute workflow
    MemorizePipeline->>Storage: store Resource
    MemorizePipeline->>Storage: store MemoryItems
    MemorizePipeline->>Storage: update Categories
    MemorizePipeline-->>User: {resource, items, categories}
    
    User->>MemoryService: retrieve(queries, where)
    MemoryService->>Storage: vector search / LLM ranking
    MemoryService-->>User: {categories, items, resources}
```

**Diagram: Complete Memorize and Retrieve Sequence**

To run the in-memory test:

```bash
export OPENAI_API_KEY=your_api_key
python tests/test_inmemory.py
```

Sources: [tests/test_inmemory.py:1-89](), [README.md:108-145]()

---

## Storage Backends

MemU supports multiple backends via `database_config` [src/memu/database/config.py:64]():

### In-Memory Backend
Perfect for development and ephemeral agents. Uses `InMemoryMetadataStore` and `BruteForceVectorIndex`.

```python
database_config={"metadata_store": {"provider": "inmemory"}}
```

### PostgreSQL Backend
Production-grade persistence using `pgvector`. Requires the `postgres` extra [pyproject.toml:70]().

```python
database_config={
    "metadata_store": {
        "provider": "postgres",
        "dsn": "postgresql://user:pass@localhost:5432/memu"
    }
}
```

Sources: [tests/test_inmemory.py:32-34](), [pyproject.toml:70-70]()

---

## Configuration System Overview

MemU uses Pydantic-based configuration models to control system behavior. For details, see [Configuration Basics](#3.3).

| Config Object | Purpose |
|--------------|---------|
| `LLMProfilesConfig` | Manages multiple LLM backends (OpenAI, Grok, etc.) [src/memu/llm/config.py:73]() |
| `DatabaseConfig` | Configures metadata and vector storage providers [src/memu/database/config.py:64]() |
| `MemorizeConfig` | Defines extraction behavior and category thresholds [src/memu/app/config.py:30]() |
| `RetrieveConfig` | Controls retrieval methods and ranking [src/memu/app/config.py:107]() |

---

## Next Steps

Explore the detailed guides to customize your setup:

- [Installation](#3.1) — Dependency management and Python 3.13 setup.
- [Quick Start Guide](#3.2) — Practical code patterns and service initialization.
- [Configuration Basics](#3.3) — Deep dive into backends and LLM providers.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation process for memU, including system requirements, package installation, dependency management with `uv`, and optional dependencies for extended functionality.

---

## Overview

memU is a Python-Rust hybrid framework distributed as the `memu-py` package. It utilizes the **maturin** build system to integrate a high-performance Rust core (`memu._core`) with a Python-based orchestration layer. 

### Core Requirements
*   **Python 3.13+**: memU leverages the latest Python features and performance improvements. [pyproject.toml:10-10](), [.python-version:1-1]()
*   **Rust Toolchain**: Only required if building from source; otherwise, pre-compiled wheels are provided for major platforms. [pyproject.toml:33-35]()

---

## Dependency Management with `uv`

The memU project officially recommends and uses [uv](https://github.com/astral-sh/uv) for extremely fast dependency resolution and virtual environment management.

### Installation via `uv`
To install the latest stable version from PyPI:
```bash
uv pip install memu-py
```

### Development Setup
For contributors, `uv` manages the entire development lifecycle through the provided `Makefile`. [CONTRIBUTING.md:34-42](), [Makefile:1-6]()

```bash
# Clone and enter repository
git clone https://github.com/NevaMind-AI/memU.git
cd memU

# Sync dependencies and install pre-commit hooks
make install
```

The `make install` command executes `uv sync`, which reads `pyproject.toml` and creates a locked, reproducible virtual environment. [Makefile:2-5](), [pyproject.toml:42-67]()

**Sources:** [pyproject.toml:10-10](), [CONTRIBUTING.md:20-42](), [Makefile:1-6]()

---

## The Maturin Build System

memU uses `maturin` as its build backend to bridge Python and Rust. This architecture allows the system to perform heavy-duty vector operations and memory processing in Rust while maintaining a developer-friendly Python SDK.

### Build Configuration
The `pyproject.toml` defines how the hybrid package is structured:
*   **Module Name**: The Rust binary is exposed as `memu._core`. [pyproject.toml:38-38]()
*   **Source Layout**: Python code resides in `src/memu`, while Rust code is compiled into the package root. [pyproject.toml:39-40]()

### Build Artifacts Flow
The following diagram illustrates how `maturin` assembles the final package during the CI/CD process.

**Diagram: Maturin Build & Assembly Flow**
```mermaid
graph TD
    subgraph "Source Space"
        PY["Python Source<br/>src/memu/*.py"]
        RS["Rust Source<br/>src/*.rs"]
        TOML["pyproject.toml<br/>build-backend = 'maturin'"]
    end

    subgraph "Maturin Build Process"
        M_BUILD["maturin build --release"]
        RS_COMP["Rust Compiler<br/>cargo build"]
        WHEEL_GEN["Wheel Generation<br/>.whl"]
    end

    subgraph "Installed Entity Space"
        MOD_CORE["memu._core<br/>(Compiled Binary)"]
        MOD_PY["memu.*<br/>(Python Modules)"]
        CLI_BIN["memu-server<br/>(CLI Entrypoint)"]
    end

    TOML --> M_BUILD
    RS --> RS_COMP
    RS_COMP --> M_BUILD
    PY --> M_BUILD
    M_BUILD --> WHEEL_GEN
    WHEEL_GEN --> MOD_CORE
    WHEEL_GEN --> MOD_PY
    WHEEL_GEN --> CLI_BIN
```
**Sources:** [pyproject.toml:33-40](), [.github/workflows/release-please.yml:82-83]()

---

## Dependencies and Extras

memU maintains a lean core with optional "extras" to minimize footprint for simple use cases.

### Core Dependencies
Installed automatically with `pip install memu-py`:
*   **LLM Clients**: `openai`, `lazyllm`, `httpx`. [pyproject.toml:22-30]()
*   **Data/Storage**: `numpy`, `pydantic`, `sqlmodel`, `alembic`. [pyproject.toml:23-27]()
*   **Utilities**: `defusedxml`, `pendulum`, `langchain-core`. [pyproject.toml:21-29]()

### Optional Extras
Use the bracket syntax to install support for specific backends or integrations. [pyproject.toml:69-72]()

| Extra | Command | Description |
| :--- | :--- | :--- |
| **PostgreSQL** | `pip install memu-py[postgres]` | Adds `pgvector` and `psycopg-binary` for production vector storage. |
| **LangGraph** | `pip install memu-py[langgraph]` | Adds `langgraph` and `langchain-core` for agentic workflows. |
| **Claude** | `pip install memu-py[claude]` | Adds `claude-agent-sdk` for Anthropic-specific agent features. |

**Sources:** [pyproject.toml:20-31](), [pyproject.toml:69-72]()

---

## Installation Verification

After installation, verify the environment and the Python-Rust bridge.

### CLI Verification
The `memu-server` command is registered via the `[project.scripts]` table. [pyproject.toml:79-80]()
```bash
memu-server --help
```

### Library Verification
Ensure the Rust core can be imported and the Python SDK is functional:
```python
import memu
import memu._core

print(f"memU Version: {memu.__version__}")
# Test the Rust bridge
print(memu._core.__doc__) 
```

### System Component Association
The following diagram maps the installation artifacts to their corresponding code locations and system roles.

**Diagram: Installation Artifact Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI_SRC["memu.server.cli:main"]
        CORE_STUB["src/memu/_core.pyi"]
        APP_ROOT["src/memu/app/"]
    end

    subgraph "System Role Space"
        SRV["memu-server CLI"]
        R_BRIDGE["Rust-Python Interface"]
        SDK["MemoryService SDK"]
    end

    CLI_SRC -- "implements" --> SRV
    CORE_STUB -- "defines types for" --> R_BRIDGE
    APP_ROOT -- "provides" --> SDK

    SRV -- "defined in" --> TOML_SCRIPTS["pyproject.toml: [project.scripts]"]
    SDK -- "managed by" --> TOML_PROJ["pyproject.toml: [project]"]
```
**Sources:** [pyproject.toml:79-80](), [pyproject.toml:38-40](), [CONTRIBUTING.md:44-50]()

---

## Troubleshooting

### Python 3.13 Requirement
If installation fails with a version error, ensure your environment is running Python 3.13. [pyproject.toml:10-10]()
```bash
python --version
# Expected: Python 3.13.x
```

### Missing Rust Compiler
If you are installing from a git clone and not using a pre-built wheel, you must have `rustc` and `cargo` installed.
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### PostgreSQL Connection
If using `[postgres]`, ensure the `pgvector` extension is installed on your database server before running migrations. [pyproject.toml:70-70]()

**Sources:** [pyproject.toml:10-10](), [pyproject.toml:70-70](), [CONTRIBUTING.md:20-25]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/langgraph_integration.md](docs/langgraph_integration.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [examples/getting_started_robust.py](examples/getting_started_robust.py)
- [examples/langgraph_demo.py](examples/langgraph_demo.py)
- [src/memu/integrations/__init__.py](src/memu/integrations/__init__.py)
- [src/memu/integrations/langgraph.py](src/memu/integrations/langgraph.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)
- [tests/integrations/test_langgraph.py](tests/integrations/test_langgraph.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



**Purpose**: This guide provides minimal working examples to start using memU's core operations: `memorize()` for storing memories and `retrieve()` for querying them. It demonstrates the `getting_started_robust.py` pattern and basic service initialization. [docs/tutorials/getting_started.md:1-4]()

**Scope**: Covers basic service initialization, memory ingestion, and retrieval patterns. For detailed installation instructions, see **3.1 Installation**. For comprehensive configuration options, see **3.3 Configuration Basics**.

---

## Service Initialization

The `MemoryService` class is the primary interface for all memory operations. It uses a composition pattern, inheriting from various mixins to provide a unified API. [src/memu/app/service.py:16-47]()

### Minimal Configuration (In-Memory)

By default, memU uses in-memory storage, which is ideal for testing and transient agent sessions. [tests/test_inmemory.py:7-17]()

```python
import os
from memu.app import MemoryService

# Initialize service with OpenAI (default provider)
service = MemoryService(
    llm_profiles={
        "default": {
            "api_key": os.environ.get("OPENAI_API_KEY"),
            "chat_model": "gpt-4o-mini",
        }
    },
    # Optional: explicit in-memory config
    database_config={
        "metadata_store": {"provider": "inmemory"},
    }
)
```

**Sources**: [src/memu/app/service.py:49-60](), [tests/test_inmemory.py:17-36](), [docs/tutorials/getting_started.md:86-107]()

---

## Natural Language to Code Entity Space

The following diagrams bridge the gap between high-level memory concepts and the specific classes and functions implemented in the codebase.

### Memory Ingestion Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        INPUT["'The user likes coffee'"]
        FILE["conversation.json"]
    end

    subgraph "Code Entity Space (memu.app.service)"
        SVC["MemoryService.memorize()"]
        WRUN["WorkflowRunner.run_steps()"]
        EXTRACT["extract_items step"]
        PROMPT["PROMPT_BLOCK_OBJECTIVE"]
    end

    subgraph "Storage Space (memu.database)"
        ITEM["MemoryItem model"]
        REPO["ItemRepository"]
        DB["InMemoryStore / SQLiteStore"]
    end

    FILE --> SVC
    INPUT --> SVC
    SVC --> WRUN
    WRUN --> EXTRACT
    EXTRACT -->|uses| PROMPT
    EXTRACT -->|creates| ITEM
    ITEM --> REPO
    REPO --> DB
```
**Sources**: [src/memu/app/service.py:112-140](), [src/memu/prompts/category_summary/category.py:146-150](), [src/memu/integrations/langgraph.py:73-111]()

### Retrieval Logic Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        QUERY["'What does the user like?'"]
    end

    subgraph "Code Entity Space (memu.app.service)"
        RET["MemoryService.retrieve()"]
        RAG["retrieve_rag workflow"]
        LLM_RET["retrieve_llm workflow"]
        REWRITE["query_rewriter step"]
    end

    subgraph "Retrieval Engine (memu.app.retrieve)"
        SUFF["Sufficiency Check"]
        RANK["Salience Ranker"]
    end

    QUERY --> RET
    RET -->|method='rag'| RAG
    RET -->|method='llm'| LLM_RET
    LLM_RET --> REWRITE
    RAG --> SUFF
    SUFF --> RANK
```
**Sources**: [src/memu/app/service.py:142-170](), [src/memu/integrations/langgraph.py:113-163](), [tests/test_inmemory.py:54-81]()

---

## Memorize Operation

The `memorize()` method is the entry point for the proactive memory pipeline. It ingests resources (files, strings, or URLs) and extracts structured items. [src/memu/app/service.py:112-140]()

### Basic Usage (Robust Pattern)

This pattern demonstrates processing a file with a specific modality. [examples/example_1_conversation_memory.py:88-103]()

```python
# Memorize a conversation file
result = await service.memorize(
    resource_url="examples/resources/conversations/conv1.json",
    modality="conversation",
    user={"user_id": "user_123"} # Scoping memory to a specific user
)

# Access extracted items
for item in result.get("items", []):
    print(f"Extracted: {item.get('summary')}")
```

### Multimodal Memorization

MemU supports documents, images, and videos. For multimodal content, define custom categories to guide the extraction. [examples/example_3_multimodal_memory.py:77-117]()

```python
service = MemoryService(
    llm_profiles={"default": {"api_key": api_key}},
    memorize_config={
        "memory_categories": [
            {"name": "visual_diagrams", "description": "Diagrams and charts from images"}
        ]
    }
)

# Process an image
await service.memorize(resource_url="image.png", modality="image")
```

**Sources**: [examples/example_1_conversation_memory.py:72-103](), [examples/example_3_multimodal_memory.py:89-117](), [src/memu/app/service.py:112-140]()

---

## Retrieve Operation

The `retrieve()` method queries the memory system. It supports two primary methods: `rag` (fast vector search) and `llm` (deep reasoning). [tests/test_inmemory.py:53-81]()

### RAG vs. LLM Retrieval

| Feature | RAG Method | LLM Method |
| :--- | :--- | :--- |
| **Speed** | High (Vector Search) | Moderate (LLM Reasoning) |
| **Context** | Similarity-based | Semantic & Intent-based |
| **Usage** | Standard lookup | Complex intent prediction |
| **Code** | `method="rag"` | `method="llm"` |

**Sources**: [tests/test_inmemory.py:53-81](), [src/memu/integrations/langgraph.py:113-163]()

### Retrieval Example

```python
queries = [{"role": "user", "content": "What are the user's technical skills?"}]

# Fast RAG retrieval
result = await service.retrieve(
    queries=queries,
    where={"user_id": "user_123"},
    method="rag"
)

# The result contains categories, items, and original resources
items = result.get("items", [])
```

**Sources**: [tests/test_inmemory.py:54-67](), [docs/tutorials/getting_started.md:124-141]()

---

## Integration: LangGraph Tools

MemU provides a `MemULangGraphTools` adapter to expose memory operations as standard LangChain tools. [src/memu/integrations/langgraph.py:53-58]()

```python
from memu.integrations.langgraph import MemULangGraphTools

# Initialize adapter
memu_tools = MemULangGraphTools(service)

# Get tools for your agent
tools = memu_tools.tools() 
# Returns [save_memory_tool, search_memory_tool]
```

The `save_memory` tool internally creates a temporary file to leverage the standard `memorize` pipeline. [src/memu/integrations/langgraph.py:73-103]()

**Sources**: [src/memu/integrations/langgraph.py:53-71](), [docs/langgraph_integration.md:21-44]()

---

## Getting Started Robust Script (`getting_started_robust.py`)

This pattern is the recommended way to initialize a production-ready service with error handling and logging. [docs/tutorials/getting_started.md:38-57]()

```python
import asyncio
import logging
from memu.app import MemoryService

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # 1. Initialization with Profile
    service = MemoryService(
        llm_profiles={
            "default": {"api_key": "sk-...", "chat_model": "gpt-4o-mini"}
        }
    )

    # 2. Injection (Explicit Memory Creation)
    # Bypasses extraction pipeline for direct fact insertion
    await service.create_memory_item(
        memory_type="profile",
        memory_content="User is a Python expert.",
        memory_categories=["User Facts"]
    )

    # 3. Natural Language Retrieval
    res = await service.retrieve(queries=[{"role": "user", "content": "What is the user's expertise?"}])
    print(res["items"][0]["summary"])

if __name__ == "__main__":
    asyncio.run(main())
```

**Sources**: [docs/tutorials/getting_started.md:71-151](), [src/memu/app/service.py:49-95]()

---

# Page: Configuration Basics

# Configuration Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sqlite.md](docs/sqlite.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/__init__.py](src/memu/database/__init__.py)
- [src/memu/database/factory.py](src/memu/database/factory.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/database/sqlite/__init__.py](src/memu/database/sqlite/__init__.py)
- [src/memu/database/sqlite/models.py](src/memu/database/sqlite/models.py)
- [src/memu/database/sqlite/repositories/__init__.py](src/memu/database/sqlite/repositories/__init__.py)
- [src/memu/database/sqlite/repositories/base.py](src/memu/database/sqlite/repositories/base.py)
- [src/memu/database/sqlite/repositories/category_item_repo.py](src/memu/database/sqlite/repositories/category_item_repo.py)

</details>



This page introduces the core configuration models used to initialize and customize a `MemoryService` instance. It covers the primary configuration patterns for LLM providers, database backends, and retrieval strategies that control memU's behavior.

For detailed API reference of all configuration fields, see [Configuration Models](#4.2). For information about customizing memory extraction prompts and categories, see [Custom Memory Types and Categories](#10.5).

---

## Configuration System Overview

memU uses **Pydantic models** for type-safe, validating configuration. All configuration is passed to the `MemoryService` constructor at initialization time, either as dictionaries or as instantiated Pydantic models [src/memu/app/service.py:50-69]().

**Core Configuration Models:**

| Configuration Model | Purpose | Required |
|---------------------|---------|----------|
| `LLMProfilesConfig` | Define LLM providers for chat and embeddings | Yes (auto-defaults) |
| `DatabaseConfig` | Configure metadata store and vector index | Yes (auto-defaults) |
| `RetrieveConfig` | Control retrieval method and layer behavior | No (has defaults) |
| `MemorizeConfig` | Customize memory types, categories, prompts | No (has defaults) |
| `BlobConfig` | Configure local file storage | No (has defaults) |
| `UserConfig` | Define custom user scope model for multi-tenancy | No (has defaults) |

**Sources:** [src/memu/app/settings.py:102-322](), [src/memu/app/service.py:50-69]()

---

## Configuration Flow Diagram

This diagram shows how user-provided configuration flows into the system and initializes the internal components.

**Title: Configuration to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space (Input)"
        USER_DICT["User Dictionary<br/>{llm_profiles: {...}, database_config: {...}}"]
        USER_PYDANTIC["User Pydantic Models<br/>LLMProfilesConfig(), DatabaseConfig()"]
    end
    
    subgraph "Code Entity Space (Initialization)"
        VALIDATE["MemoryService._validate_config()<br/>Convert dict → Pydantic"]
        MS_INIT["MemoryService.__init__()"]
    end
    
    subgraph "Internal Configuration State"
        LLM_PROFILES["self.llm_profiles: LLMProfilesConfig"]
        DB_CONFIG["self.database_config: DatabaseConfig"]
        RETR_CONFIG["self.retrieve_config: RetrieveConfig"]
        MEMO_CONFIG["self.memorize_config: MemorizeConfig"]
        BLOB_CONFIG["self.blob_config: BlobConfig"]
        USER_CONFIG["self.user_config: UserConfig"]
    end
    
    subgraph "Downstream Service Components"
        LLM_CLIENTS["MemoryService._llm_clients cache<br/>Lazy-initialized per profile"]
        DATABASE["self.database: Database<br/>build_database()"]
        PIPELINES["self._pipelines: PipelineManager<br/>8 registered pipelines"]
        FS["self.fs: LocalFS<br/>Resource storage"]
    end
    
    USER_DICT --> VALIDATE
    USER_PYDANTIC --> VALIDATE
    VALIDATE --> MS_INIT
    
    MS_INIT --> LLM_PROFILES
    MS_INIT --> DB_CONFIG
    MS_INIT --> RETR_CONFIG
    MS_INIT --> MEMO_CONFIG
    MS_INIT --> BLOB_CONFIG
    MS_INIT --> USER_CONFIG
    
    LLM_PROFILES --> LLM_CLIENTS
    DB_CONFIG --> DATABASE
    RETR_CONFIG --> PIPELINES
    MEMO_CONFIG --> PIPELINES
    BLOB_CONFIG --> FS
```

**Sources:** [src/memu/app/service.py:49-95](), [src/memu/app/settings.py:102-322]()

---

## LLM Configuration

### LLMProfilesConfig Structure

`LLMProfilesConfig` is a **root dictionary model** mapping profile names to `LLMConfig` instances [src/memu/app/settings.py:263-297](). It automatically creates a `"default"` profile if not provided.

**Title: LLM Configuration Mapping**
```mermaid
graph LR
    PROFILES["LLMProfilesConfig<br/>.root: dict[str, LLMConfig]"]
    DEFAULT["'default' profile<br/>LLMConfig"]
    EMBED["'embedding' profile<br/>LLMConfig"]
    
    PROFILES --> DEFAULT
    PROFILES --> EMBED
    
    subgraph "LLMConfig Fields"
        PROVIDER["provider: str<br/>'openai' | 'grok'"]
        BASE_URL["base_url: str"]
        API_KEY["api_key: str"]
        CHAT_MODEL["chat_model: str"]
        EMBED_MODEL["embed_model: str"]
        BACKEND["client_backend: str<br/>'sdk' | 'httpx' | 'lazyllm_backend'"]
    end
    
    DEFAULT --> PROVIDER
    DEFAULT --> BASE_URL
    DEFAULT --> API_KEY
    DEFAULT --> CHAT_MODEL
    DEFAULT --> EMBED_MODEL
    DEFAULT --> BACKEND
```

**Sources:** [src/memu/app/settings.py:102-139](), [src/memu/app/settings.py:263-297]()

### LLMConfig Fields

The `LLMConfig` model defines settings for a single LLM profile [src/memu/app/settings.py:102-139]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `str` | `"openai"` | Provider identifier (e.g., `"openai"`, `"grok"`) |
| `base_url` | `str` | `"https://api.openai.com/v1"` | API base URL |
| `api_key` | `str` | `"OPENAI_API_KEY"` | API key (can be env var name or actual key) |
| `chat_model` | `str` | `"gpt-4o-mini"` | Model name for chat completions |
| `embed_model` | `str` | `"text-embedding-3-small"` | Model name for embeddings |
| `client_backend` | `str` | `"sdk"` | Client implementation: `"sdk"`, `"httpx"`, or `"lazyllm_backend"` |
| `lazyllm_source` | `LazyLLMSource` | `LazyLLMSource()` | Source configuration for `lazyllm_backend` |

**Provider-specific defaults:** When `provider="grok"` is set, the model validator automatically updates `base_url` to `"https://api.x.ai/v1"`, `api_key` to `"XAI_API_KEY"`, and `chat_model` to `"grok-2-latest"` if they still have default values [src/memu/app/settings.py:129-138]().

**Sources:** [src/memu/app/settings.py:102-139](), [src/memu/app/service.py:97-135]()

---

## Database Configuration

### Database Backends

memU supports three primary database backends initialized via `build_database()` [src/memu/database/factory.py:15-44]().

| Provider | Implementation Class | Vector Search | Persistence |
|----------|----------------------|---------------|-------------|
| `inmemory` | `InMemoryStore` | Brute-force | No |
| `sqlite` | `SQLiteStore` | Brute-force | File-based |
| `postgres` | `PostgresStore` | `pgvector` | Server-based |

### SQLite Configuration

SQLite is the recommended backend for local development and portable applications [docs/sqlite.md:1-9]().

```python
from memu.app import MemoryService

service = MemoryService(
    database_config={
        "metadata_store": {
            "provider": "sqlite",
            "dsn": "sqlite:///./my_memory.db"
        }
    }
)
```

**Note:** SQLite stores embeddings as JSON-serialized text in the `embedding_json` column of tables like `sqlite_memory_items` [src/memu/database/sqlite/models.py:85-106]().

### DatabaseConfig Auto-Configuration

The `DatabaseConfig` model implements automatic vector index selection [src/memu/app/settings.py:314-322]():

1. If `metadata_store.provider == "postgres"`, it auto-configures `vector_index` to use `pgvector` with the same DSN.
2. For other providers, it defaults to `bruteforce` vector search.

**Sources:** [src/memu/app/settings.py:299-322](), [src/memu/database/factory.py:15-44](), [docs/sqlite.md:72-87]()

---

## Retrieval Configuration

### RetrieveConfig Structure

`RetrieveConfig` controls the behavior of the `MemoryService.retrieve()` method [src/memu/app/settings.py:175-202]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `method` | `Literal["rag", "llm"]` | `"rag"` | `"rag"`: vector search; `"llm"`: LLM-based deep reasoning |
| `route_intention` | `bool` | `True` | Judge if retrieval is needed and rewrite the query |
| `sufficiency_check` | `bool` | `True` | Check if context is enough after each layer |

### Layer-Specific Settings

Each retrieval layer has its own sub-config [src/memu/app/settings.py:146-173]():

- **Category (`RetrieveCategoryConfig`)**: `top_k` (default 5).
- **Item (`RetrieveItemConfig`)**: `top_k` (default 5), `ranking` (`"similarity"` or `"salience"`), `use_category_references` (default `False`).
- **Resource (`RetrieveResourceConfig`)**: `top_k` (default 5).

**Sources:** [src/memu/app/settings.py:146-202](), [src/memu/app/service.py:57-68]()

---

## Memorization and Categories

### MemorizeConfig

Controls the extraction and categorization pipeline [src/memu/app/settings.py:204-243]().

- **Memory Types**: Defaults to `profile`, `event`, `skill`, `tool`, `behavior`, `knowledge` [src/memu/prompts/memory_type.py:14]().
- **Default Categories**: Includes 10 standard categories like `personal_info`, `preferences`, `work_life`, etc [src/memu/app/settings.py:74-90]().

### Custom Categories Example

```python
service = MemoryService(
    memorize_config={
        "memory_categories": [
            {"name": "coding_style", "description": "Preferred coding patterns"},
            {"name": "project_goals", "description": "High-level project objectives"}
        ]
    }
)
```

**Sources:** [src/memu/app/settings.py:67-90](), [src/memu/app/settings.py:204-243]()

---

## Configuration Validation

All configuration is validated via `MemoryService._validate_config()` [src/memu/app/service.py:379-388](). This method:
1. Returns the config if it's already a Pydantic model.
2. Instantiates the model with defaults if the input is `None`.
3. Performs `model_validate()` if the input is a dictionary.

**Sources:** [src/memu/app/service.py:379-388](), [src/memu/app/settings.py:1-322]()

---

# Page: Python SDK Reference

# Python SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)

</details>



This document provides comprehensive API documentation for the memU Python SDK. It covers the `MemoryService` class—the primary interface for interacting with memU's memory system—along with its configuration models, data structures, and extension mechanisms.

**Scope:** This page documents the public API surface for Python applications. For REST API usage, see [REST API Reference](#5). For deployment configuration via environment variables, see [Server Deployment](#6).

---

## MemoryService Class

The `MemoryService` class ([src/memu/app/service.py:49-427]()) is the central entry point for all memory operations. It orchestrates the memorize and retrieve pipelines, manages LLM client connections, and provides CRUD operations for memory management.

### Class Architecture

```mermaid
graph TB
    MS["MemoryService"]
    
    subgraph "Mixin Composition"
        MEMO["MemorizeMixin"]
        RETR["RetrieveMixin"]
        CRUD["CRUDMixin"]
    end
    
    subgraph "Core Dependencies"
        DB["Database<br/>(build_database factory)"]
        FS["LocalFS<br/>(blob_config.resources_dir)"]
        WFR["WorkflowRunner<br/>(resolve_workflow_runner)"]
        PM["PipelineManager<br/>(_pipelines)"]
    end
    
    subgraph "LLM Infrastructure"
        LLC["_llm_clients<br/>(lazy cache dict)"]
        LLI["LLMInterceptorRegistry<br/>(_llm_interceptors)"]
        WFI["WorkflowInterceptorRegistry<br/>(_workflow_interceptors)"]
    end
    
    subgraph "Configuration State"
        LLP["llm_profiles: LLMProfilesConfig"]
        DBC["database_config: DatabaseConfig"]
        MEC["memorize_config: MemorizeConfig"]
        REC["retrieve_config: RetrieveConfig"]
        BLC["blob_config: BlobConfig"]
        USC["user_config: UserConfig"]
    end
    
    MS --> MEMO
    MS --> RETR
    MS --> CRUD
    
    MS --> DB
    MS --> FS
    MS --> WFR
    MS --> PM
    
    MS --> LLC
    MS --> LLI
    MS --> WFI
    
    MS --> LLP
    MS --> DBC
    MS --> MEC
    MS --> REC
    MS --> BLC
    MS --> USC
```

**Sources:** [src/memu/app/service.py:49-95]()

### Initialization

The constructor accepts configuration dictionaries or Pydantic model instances for all subsystems:

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_profiles` | `LLMProfilesConfig \| dict \| None` | LLM provider configurations (default, embedding profiles) |
| `blob_config` | `BlobConfig \| dict \| None` | Local file storage settings |
| `database_config` | `DatabaseConfig \| dict \| None` | Metadata store and vector index configuration |
| `memorize_config` | `MemorizeConfig \| dict \| None` | Memory extraction and categorization settings |
| `retrieve_config` | `RetrieveConfig \| dict \| None` | Retrieval method and filtering configuration |
| `workflow_runner` | `WorkflowRunner \| str \| None` | Workflow execution backend ("local", "langgraph", or custom) |
| `user_config` | `UserConfig \| dict \| None` | Custom user scope model for multi-tenancy |

**Configuration validation:** All configuration parameters are validated via `_validate_config` ([src/memu/app/service.py:380-388]()), which accepts either Pydantic model instances or dictionaries that will be validated against the model schema.

**Sources:** [src/memu/app/service.py:50-95]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant MS["MemoryService.__init__"]
    participant VLD["_validate_config"]
    participant DBF["build_database"]
    participant PM["PipelineManager"]
    
    Client->>MS: __init__(configs)
    
    MS->>VLD: Validate llm_profiles
    VLD-->>MS: LLMProfilesConfig
    
    MS->>VLD: Validate database_config
    VLD-->>MS: DatabaseConfig
    
    MS->>VLD: Validate memorize_config
    VLD-->>MS: MemorizeConfig
    
    MS->>VLD: Validate retrieve_config
    VLD-->>MS: RetrieveConfig
    
    MS->>VLD: Validate blob_config
    VLD-->>MS: BlobConfig
    
    MS->>VLD: Validate user_config
    VLD-->>MS: UserConfig
    
    Note over MS: Initialize LocalFS(blob_config.resources_dir)
    
    MS->>DBF: build_database(database_config, user_model)
    DBF-->>MS: Database instance
    
    Note over MS: Initialize empty _llm_clients cache
    Note over MS: Initialize LLMInterceptorRegistry
    Note over MS: Initialize WorkflowInterceptorRegistry
    
    MS->>PM: PipelineManager(capabilities, llm_profiles)
    PM-->>MS: PipelineManager instance
    
    MS->>MS: _register_pipelines()
    Note over MS: Registers 8 pipelines:<br/>memorize, retrieve_rag, retrieve_llm,<br/>patch_create, patch_update, patch_delete,<br/>crud_list_memory_items,<br/>crud_list_memory_categories,<br/>crud_clear_memory
    
    MS-->>Client: MemoryService instance
```

**Sources:** [src/memu/app/service.py:50-95](), [src/memu/app/service.py:315-348]()

---

## Core API Methods

### memorize()

Processes input resources and extracts structured memory items through a 7-step pipeline. See [Memory Processing Pipeline](#7.1) for detailed workflow documentation.

**Method signature:**
```python
async def memorize(
    self,
    *,
    resource_url: str,
    modality: str,
    user: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `resource_url` | `str` | Yes | File path or URL to the resource to memorize |
| `modality` | `str` | Yes | Type of content: "conversation", "document", "image", "video", or "audio" |
| `user` | `dict[str, Any]` | No | User scope filter (e.g., `{"user_id": "123"}`) for multi-tenancy |

**Return value:** Dictionary containing:
- `resource`: Resource metadata (type, url, timestamps)
- `items`: List of extracted memory items (profile/event/skill/tool)
- `categories`: List of updated category summaries

**Sources:** [src/memu/app/memorize.py:65-95]()

### retrieve()

Queries memory using either RAG-based (embedding similarity) or LLM-based (semantic ranking) retrieval. See [Retrieval Pipeline](#7.2) for detailed workflow documentation.

**Method signature:**
```python
async def retrieve(
    self,
    queries: list[dict[str, Any]],
    where: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `queries` | `list[dict]` | Yes | List of conversational turns with `{"role": "user/assistant", "content": "..."}` |
| `where` | `dict[str, Any]` | No | Scope filter (e.g., `{"user_id": "123"}`, `{"agent_id__in": ["a1", "a2"]}`) |

**Return value:** Dictionary containing:
- `categories`: List of relevant category summaries
- `items`: List of relevant memory items
- `resources`: List of relevant source resources
- `next_step_query`: LLM-predicted follow-up context (LLM mode only)

**Sources:** [src/memu/app/retrieve.py:42-85]()

---

## Configuration System

All configuration in memU uses Pydantic models for validation and type safety. Configuration can be provided as dictionaries during initialization, which are automatically validated.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "MemoryService.__init__ Parameters"
        LLP["llm_profiles: LLMProfilesConfig"]
        DBC["database_config: DatabaseConfig"]
        MEC["memorize_config: MemorizeConfig"]
        REC["retrieve_config: RetrieveConfig"]
        BLC["blob_config: BlobConfig"]
        USC["user_config: UserConfig"]
    end
    
    subgraph "LLMProfilesConfig (Root Model)"
        DEF_PROF["default: LLMConfig<br/>(chat operations)"]
        EMB_PROF["embedding: LLMConfig<br/>(vectorization)"]
        CUSTOM_PROF["custom profiles...<br/>(user-defined)"]
    end
    
    subgraph "LLMConfig Fields"
        PROV["provider: str<br/>(openai/grok/openrouter)"]
        BASE["base_url: str"]
        KEY["api_key: str"]
        CHAT["chat_model: str"]
        EMBED["embed_model: str"]
        BACKEND["client_backend: str<br/>(sdk/httpx/lazyllm_backend)"]
    end
    
    subgraph "DatabaseConfig Fields"
        META_STORE["metadata_store: MetadataStoreConfig<br/>(provider, ddl_mode, dsn)"]
        VEC_IDX["vector_index: VectorIndexConfig<br/>(provider, dsn)"]
    end
    
    subgraph "MemorizeConfig Fields"
        MEM_TYPES["memory_types: list[str]<br/>(profile/event/skill/tool)"]
        MEM_CATS["memory_categories: list[CategoryConfig]<br/>(10 default categories)"]
        MEM_PROMPTS["memory_type_prompts: dict<br/>(extraction prompts)"]
        CAT_SUMMARY["default_category_summary_prompt: str"]
        ENABLE_REFS["enable_item_references: bool"]
        ENABLE_REINF["enable_item_reinforcement: bool"]
    end
    
    subgraph "RetrieveConfig Fields"
        METHOD["method: Literal['rag', 'llm']"]
        CAT_CFG["category: RetrieveCategoryConfig<br/>(enabled, top_k)"]
        ITEM_CFG["item: RetrieveItemConfig<br/>(enabled, top_k, ranking)"]
        RES_CFG["resource: RetrieveResourceConfig<br/>(enabled, top_k)"]
        SUFF["sufficiency_check: bool"]
    end
    
    LLP --> DEF_PROF
    LLP --> EMB_PROF
    LLP --> CUSTOM_PROF
    
    DEF_PROF --> PROV
    DEF_PROF --> BASE
    DEF_PROF --> KEY
    DEF_PROF --> CHAT
    DEF_PROF --> EMBED
    DEF_PROF --> BACKEND
    
    DBC --> META_STORE
    DBC --> VEC_IDX
    
    MEC --> MEM_TYPES
    MEC --> MEM_CATS
    MEC --> MEM_PROMPTS
    MEC --> CAT_SUMMARY
    MEC --> ENABLE_REFS
    MEC --> ENABLE_REINF
    
    REC --> METHOD
    REC --> CAT_CFG
    REC --> ITEM_CFG
    REC --> RES_CFG
    REC --> SUFF
```

**Sources:** [src/memu/app/settings.py:1-322]()

### LLMProfilesConfig

A `RootModel[dict[str, LLMConfig]]` that manages multiple LLM provider configurations. The `default` profile is used for chat operations, and the `embedding` profile (defaults to `default` if not specified) is used for vectorization.

**Key fields:**
- `root`: Dictionary mapping profile names to `LLMConfig` instances
- `profiles`: Property accessor for the root dictionary
- `default`: Property returning the default profile configuration

**Sources:** [src/memu/app/settings.py:263-297]()

### LLMConfig

Defines a single LLM provider configuration with client backend selection.

**Key fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `str` | `"openai"` | Provider identifier (openai, grok, openrouter, doubao) |
| `base_url` | `str` | `"https://api.openai.com/v1"` | API base URL |
| `api_key` | `str` | `"OPENAI_API_KEY"` | API key (can be environment variable name) |
| `chat_model` | `str` | `"gpt-4o-mini"` | Model for chat completions |
| `embed_model` | `str` | `"text-embedding-3-small"` | Model for embeddings |
| `client_backend` | `str` | `"sdk"` | Backend type: "sdk", "httpx", or "lazyllm_backend" |
| `lazyllm_source` | `LazyLLMSource` | `LazyLLMSource()` | LazyLLM-specific configuration |

**Sources:** [src/memu/app/settings.py:102-139]()

### DatabaseConfig

Configures the metadata store and vector index backends.

**Key fields:**

| Field | Type | Description |
|-------|------|-------------|
| `metadata_store` | `MetadataStoreConfig` | Metadata storage configuration |
| `vector_index` | `VectorIndexConfig \| None` | Vector similarity search configuration |

**MetadataStoreConfig fields:**
- `provider`: `"inmemory"`, `"postgres"`, or `"sqlite"`
- `ddl_mode`: `"create"` (auto-create tables) or `"validate"` (verify schema)
- `dsn`: Database connection string (required for postgres/sqlite)

**Sources:** [src/memu/app/settings.py:299-322]()

---

## LLM Client Management

MemoryService lazily initializes and caches LLM clients per profile to avoid eager network setup.

### Client Initialization Pattern

```mermaid
sequenceDiagram
    participant Caller
    participant MS["MemoryService"]
    participant Cache["_llm_clients: dict"]
    participant Init["_init_llm_client"]
    participant Wrap["_wrap_llm_client"]
    
    Caller->>MS: _get_llm_client(profile="embedding")
    MS->>MS: _get_llm_base_client(profile)
    MS->>Cache: Check cache[profile]
    
    alt Cache miss
        Cache-->>MS: None
        MS->>MS: Get LLMConfig for profile
        MS->>Init: _init_llm_client(config)
        
        alt client_backend == "sdk"
            Init->>Init: Import OpenAISDKClient
            Init-->>MS: OpenAISDKClient instance
        else client_backend == "httpx"
            Init->>Init: Create HTTPLLMClient
            Init-->>MS: HTTPLLMClient instance
        else client_backend == "lazyllm_backend"
            Init->>Init: Import LazyLLMClient
            Init-->>MS: LazyLLMClient instance
        end
        
        MS->>Cache: Store client in cache
    else Cache hit
        Cache-->>MS: Cached client
    end
    
    MS->>Wrap: _wrap_llm_client(client, profile, step_context)
    Wrap->>Wrap: Extract metadata from step_context
    Wrap->>Wrap: Create LLMClientWrapper with interceptors
    Wrap-->>MS: LLMClientWrapper instance
    
    MS-->>Caller: Wrapped client
```

**Sources:** [src/memu/app/service.py:97-194]()

---

## Interceptor System

MemoryService provides two interceptor registries for observability and extension:

### LLM Interceptors

Register hooks around LLM API calls (before, after, on_error). See [LLM Interceptors](#4.6) for details.

**Methods:**
- `intercept_before_llm_call(fn, name=None, priority=0, where=None)`
- `intercept_after_llm_call(fn, name=None, priority=0, where=None)`
- `intercept_on_error_llm_call(fn, name=None, priority=0, where=None)`

**Sources:** [src/memu/app/service.py:228-256]()

### Workflow Interceptors

Register hooks around workflow steps (before, after, on_error).

**Methods:**
- `intercept_before_workflow_step(fn, name=None)`
- `intercept_after_workflow_step(fn, name=None)`
- `intercept_on_error_workflow_step(fn, name=None)`

**Sources:** [src/memu/app/service.py:258-295]()

---

## Subsection Overview

The following child pages provide detailed documentation for specific aspects of the Python SDK:

| Section | Title | Coverage |
|---------|-------|----------|
| [MemoryService API](#4.1) | MemoryService API | Complete method signatures for memorize() and retrieve(). |
| [Configuration Models](#4.2) | Configuration Models | Exhaustive field documentation for LLMConfig, DatabaseConfig, etc. |
| [Data Models](#4.3) | Data Models | Models for Resource, MemoryItem, and Category. |
| [CRUD Operations](#4.4) | CRUD Operations | Direct memory manipulation (create, update, delete, list). |
| [Pipeline Customization](#4.5) | Pipeline Customization | Customizing workflow steps and capabilities. |
| [LLM Interceptors](#4.6) | LLM Interceptors | Observability hooks and usage tracking. |

**Sources:** Table of contents structure from input.

---

# Page: MemoryService API

# MemoryService API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [uv.lock](uv.lock)

</details>



This page documents the `MemoryService` class, which is the primary Python interface for interacting with the MemU memory system. It provides methods for memory ingestion (`memorize()`), retrieval (`retrieve()`), and CRUD operations on memory items and categories.

For deployment-specific information about the REST API server, see [5.1](). For advanced customization of memory processing workflows, see [7.1]() and [7.2](). For details on the underlying storage architecture, see [7.6]().

---

## Overview

The `MemoryService` class ([src/memu/app/service.py:49-361]()) is the primary Python API for all memory operations. It implements a mixin-based composition pattern, combining three specialized interfaces into a single service class.

**Class Composition Hierarchy**

```mermaid
graph TB
    subgraph "Class Definition [src/memu/app/service.py:49]"
        MS["MemoryService"]
        MM["MemorizeMixin [src/memu/app/memorize.py:47]"]
        RM["RetrieveMixin [src/memu/app/retrieve.py:27]"]
        CM["CRUDMixin [src/memu/app/crud.py]"]
    end
    
    subgraph "Instance Attributes"
        llm_profiles["self.llm_profiles: LLMProfilesConfig"]
        database["self.database: Database"]
        fs["self.fs: LocalFS"]
        _llm_clients["self._llm_clients: dict[str, Any]"]
        _pipelines["self._pipelines: PipelineManager"]
        _workflow_runner["self._workflow_runner: WorkflowRunner"]
        _llm_interceptors["self._llm_interceptors: LLMInterceptorRegistry"]
        _workflow_interceptors["self._workflow_interceptors: WorkflowInterceptorRegistry"]
    end
    
    MS -->|"inherits"| MM
    MS -->|"inherits"| RM
    MS -->|"inherits"| CM
    MS -->|"__init__()"| llm_profiles
    MS -->|"__init__()"| database
    MS -->|"__init__()"| fs
    MS -->|"__init__()"| _llm_clients
    MS -->|"__init__()"| _pipelines
    MS -->|"__init__()"| _workflow_runner
    MS -->|"__init__()"| _llm_interceptors
    MS -->|"__init__()"| _workflow_interceptors
```

**Public Methods by Category**

| Category | Methods | Source Mixin |
|----------|---------|--------------|
| **Memory Operations** | `memorize()` | `MemorizeMixin` ([src/memu/app/memorize.py:65-95]()) |
| **Retrieval** | `retrieve()` | `RetrieveMixin` ([src/memu/app/retrieve.py:42-85]()) |
| **CRUD - Items** | `create_memory_item()`, `update_memory_item()`, `delete_memory_item()`, `list_memory_items()` | `CRUDMixin` ([src/memu/app/crud.py]()) |
| **CRUD - Categories** | `list_memory_categories()` | `CRUDMixin` ([src/memu/app/crud.py]()) |
| **Pipeline Modification** | `configure_pipeline()`, `insert_step_after()`, `insert_step_before()`, `replace_step()`, `remove_step()` | `MemoryService` ([src/memu/app/service.py:314-350]()) |
| **Interception Hooks** | `intercept_before_llm_call()`, `intercept_after_llm_call()`, `intercept_on_error_llm_call()` | `MemoryService` ([src/memu/app/service.py:202-230]()) |

**Sources:** [src/memu/app/service.py:49-95](), [src/memu/app/memorize.py:47-95](), [src/memu/app/retrieve.py:27-85](), [src/memu/app/__init__.py:1-34]()

---

## Initialization

### Constructor Signature

```python
class MemoryService(MemorizeMixin, RetrieveMixin, CRUDMixin):
    def __init__(
        self,
        *,
        llm_profiles: LLMProfilesConfig | dict[str, Any] | None = None,
        blob_config: BlobConfig | dict[str, Any] | None = None,
        database_config: DatabaseConfig | dict[str, Any] | None = None,
        memorize_config: MemorizeConfig | dict[str, Any] | None = None,
        retrieve_config: RetrieveConfig | dict[str, Any] | None = None,
        workflow_runner: WorkflowRunner | str | None = None,
        user_config: UserConfig | dict[str, Any] | None = None,
    )
```

**Configuration Parameters**

| Parameter | Type | Required | Default Behavior |
|-----------|------|----------|------------------|
| `llm_profiles` | `LLMProfilesConfig \| dict \| None` | No | Uses default OpenAI configuration ([src/memu/app/settings.py:102-126]()) |
| `blob_config` | `BlobConfig \| dict \| None` | No | Local storage at `./data/resources` ([src/memu/app/settings.py:141-143]()) |
| `database_config` | `DatabaseConfig \| dict \| None` | No | In-memory store with bruteforce vector search |
| `memorize_config` | `MemorizeConfig \| dict \| None` | No | 10 default categories, 4 memory types |
| `retrieve_config` | `RetrieveConfig \| dict \| None` | No | RAG method with all tiers enabled |
| `workflow_runner` | `WorkflowRunner \| str \| None` | No | `LocalWorkflowRunner` (sequential execution) |
| `user_config` | `UserConfig \| dict \| None` | No | Single-user mode with `user_id` field |

**Sources:** [src/memu/app/service.py:50-60](), [src/memu/app/settings.py:1-262]()

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Configuration Models [src/memu/app/settings.py]"
        LLM["LLMProfilesConfig"]
        BLOB["BlobConfig"]
        DB["DatabaseConfig"]
        MEM["MemorizeConfig"]
        RET["RetrieveConfig"]
        USER["UserConfig"]
    end
    
    subgraph "Nested Configurations"
        LLMC["LLMConfig"]
        META["MetadataStoreConfig"]
        VEC["VectorIndexConfig"]
        CAT["CategoryConfig"]
    end
    
    LLM -->|profiles| LLMC
    DB -->|metadata_store| META
    DB -->|vector_index| VEC
    MEM -->|memory_categories| CAT
```

**Sources:** [src/memu/app/service.py:61-68](), [src/memu/app/settings.py:67-262]()

### Initialization Flow

**Implementation Details**

| Step | Code Reference | Description |
|------|----------------|-------------|
| 1 | [src/memu/app/service.py:61-68]() | Calls `_validate_config()` for each parameter, converting dicts to Pydantic models |
| 2 | [src/memu/app/service.py:70-73]() | Assigns validated configs to instance attributes |
| 3 | [src/memu/app/service.py:77-80]() | Calls `build_database(config, user_model)` to create `Database` instance |
| 4 | [src/memu/app/service.py:85-87]() | Initializes empty client cache and interceptor registries |
| 5 | [src/memu/app/service.py:89-95]() | Resolves workflow runner, creates `PipelineManager`, registers pipelines |

**Sources:** [src/memu/app/service.py:50-95](), [src/memu/database/factory.py:10-25](), [src/memu/workflow/runner.py:35-49]()

---

## Core Operations

### memorize()

Processes a resource through the 7-step ingestion pipeline, extracting structured memory items and updating category summaries.

**Method Signature**

```python
async def memorize(
    self,
    *,
    resource_url: str,
    modality: str,
    user: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Workflow Execution**

The method invokes the `"memorize"` pipeline ([src/memu/app/memorize.py:97-166]()), which executes these steps sequentially:

1. `ingest_resource` - Fetches and stores file ([src/memu/app/memorize.py:181-184]())
2. `preprocess_multimodal` - Modality-specific preprocessing ([src/memu/app/memorize.py:186-197]())
3. `extract_items` - LLM-based memory extraction ([src/memu/app/memorize.py:199-227]())
4. `dedupe_merge` - Content hash deduplication ([src/memu/app/memorize.py:229-232]())
5. `categorize_items` - Embedding generation and storage ([src/memu/app/memorize.py:234-281]())
6. `persist_index` - Category summary updates ([src/memu/app/memorize.py:283-297]())
7. `build_response` - Format output ([src/memu/app/memorize.py:299-325]())

**Sources:** [src/memu/app/memorize.py:65-95](), [src/memu/app/memorize.py:97-166]()

### retrieve()

Queries the hierarchical memory system (categories → items → resources) using either RAG or LLM-based retrieval.

**Method Signature**

```python
async def retrieve(
    self,
    queries: list[dict[str, Any]],
    where: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Retrieval Methods**

The `retrieve_config.method` setting determines the workflow:

| Method | Workflow Name | Pipeline Steps |
|--------|---------------|----------------|
| `"rag"` | `retrieve_rag` | Route intention → Route category → Sufficiency → Recall items → Sufficiency → Recall resources → Build response ([src/memu/app/retrieve.py:106-200]()) |
| `"llm"` | `retrieve_llm` | Route intention → Rank categories → Sufficiency → Rank items → Sufficiency → Rank resources → Build response ([src/memu/app/retrieve.py:202-297]()) |

**Sources:** [src/memu/app/retrieve.py:42-85](), [src/memu/app/retrieve.py:106-297]()

---

## CRUD Operations

The `CRUDMixin` (implemented via workflows) provides standard management of memory entities.

*   `create_memory_item()`: Creates a new memory item and associates it with categories.
*   `update_memory_item()`: Updates content or category associations for an existing item.
*   `delete_memory_item()`: Removes an item and triggers category summary re-generation.
*   `list_memory_items()`: Lists items filtered by `where` scope.
*   `list_memory_categories()`: Lists categories filtered by `where` scope.

**Sources:** [src/memu/app/service.py:259-278](), [src/memu/app/crud.py]()

---

## LLM Interception System

The `MemoryService` provides hooks to intercept LLM calls for monitoring, logging, and usage tracking.

**Interception Architecture**

```mermaid
graph LR
    subgraph "LLM Call Flow [src/memu/llm/wrapper.py]"
        REQ["Request Preparation"]
        BEFORE["Before Interceptors"]
        CALL["LLM API Call"]
        AFTER["After Interceptors"]
        ERROR["Error Interceptors"]
        RES["Response Return"]
    end
    
    REQ --> BEFORE
    BEFORE --> CALL
    CALL --> AFTER
    CALL -.exception.-> ERROR
    AFTER --> RES
    ERROR -.handled.-> RES
```

**Methods:**
*   `intercept_before_llm_call(fn, ...)` ([src/memu/app/service.py:202-210]())
*   `intercept_after_llm_call(fn, ...)` ([src/memu/app/service.py:212-220]())
*   `intercept_on_error_llm_call(fn, ...)` ([src/memu/app/service.py:222-230]())

**Sources:** [src/memu/app/service.py:202-230](), [src/memu/llm/wrapper.py:128-203]()

---

## Configuration Reference

### LLM Client Management

The `MemoryService` implements lazy initialization and profile-based caching for LLM clients.

**Client Resolution Architecture**

```mermaid
graph TB
    subgraph "Client Backends"
        SDK["OpenAISDKClient [src/memu/llm/openai_sdk.py]"]
        HTTP["HTTPLLMClient [src/memu/llm/http_client.py]"]
        LAZY["LazyLLMClient [src/memu/llm/lazyllm_client.py]"]
    end
    
    subgraph "Resolution Logic [_init_llm_client]"
        INIT["_init_llm_client(config) [src/memu/app/service.py:97]"]
        CACHE["self._llm_clients: dict [src/memu/app/service.py:137]"]
    end
    
    INIT -->|"client_backend='sdk'"| SDK
    INIT -->|"client_backend='httpx'"| HTTP
    INIT -->|"client_backend='lazyllm_backend'"| LAZY
    
    SDK --> CACHE
    HTTP --> CACHE
    LAZY --> CACHE
```

**Backend Selection Logic**

| Backend Value | Client Class | Description |
|---------------|--------------|-------------|
| `"sdk"` | `OpenAISDKClient` | Official OpenAI SDK with batched embeddings ([src/memu/llm/openai_sdk.py:20]()) |
| `"httpx"` | `HTTPLLMClient` | Custom HTTP client for Grok, Doubao, etc. ([src/memu/llm/http_client.py:26]()) |
| `"lazyllm_backend"` | `LazyLLMClient` | Multi-source client for VLM/STT/Embed ([src/memu/llm/lazyllm_client.py:121]()) |

**Sources:** [src/memu/app/service.py:97-151](), [src/memu/llm/openai_sdk.py:20-37](), [src/memu/llm/http_client.py:26-34]()

---

## Usage Examples

### Basic In-Memory Setup

```python
from memu.app import MemoryService

# Minimal configuration
service = MemoryService(
    llm_profiles={"default": {"api_key": "sk-..."}},
    database_config={"metadata_store": {"provider": "inmemory"}}
)

# Memorize a conversation
result = await service.memorize(
    resource_url="./chat.json",
    modality="conversation",
    user={"user_id": "alice"}
)

# Retrieve memories
result = await service.retrieve(
    queries=[{"role": "user", "content": {"text": "What are my hobbies?"}}],
    where={"user_id": "alice"}
)
```

**Sources:** [tests/test_inmemory.py:17-56](), [src/memu/app/service.py:50-95]()

---

# Page: Configuration Models

# Configuration Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)

</details>



This page documents all Pydantic configuration models used to initialize and customize `MemoryService` behavior. Configuration models define LLM providers, database backends, pipeline settings, and memory organization rules.

For API usage patterns with these configurations, see [MemoryService API](#4.1). For the underlying data models stored in the database, see [Data Models](#4.3).

---

## Overview of Configuration System

memU uses a hierarchical Pydantic-based configuration system where all settings are type-checked, validated, and can be provided as dictionaries or model instances. The `MemoryService` constructor accepts six primary configuration groups:

### Configuration Dependency Graph

```mermaid
graph TB
    MS["MemoryService.__init__()"]
    
    MS --> LLM["llm_profiles: LLMProfilesConfig"]
    MS --> DB["database_config: DatabaseConfig"]
    MS --> BLOB["blob_config: BlobConfig"]
    MS --> MEM["memorize_config: MemorizeConfig"]
    MS --> RETR["retrieve_config: RetrieveConfig"]
    MS --> USER["user_config: UserConfig"]
    
    LLM --> LLMC["LLMConfig (per profile)"]
    LLMC --> LAZY["LazyLLMSource"]
    
    DB --> META["MetadataStoreConfig"]
    DB --> VEC["VectorIndexConfig"]
    
    MEM --> CATCFG["CategoryConfig (list)"]
    MEM --> CUSTPROMPT["CustomPrompt"]
    
    RETR --> RETCAT["RetrieveCategoryConfig"]
    RETR --> RETITEM["RetrieveItemConfig"]
    RETR --> RETRES["RetrieveResourceConfig"]
    
    USER --> USERMODEL["user_model: type[BaseModel]"]
```

**Sources:** [src/memu/app/service.py:50-69](), [src/memu/app/settings.py:1-322]()

---

## Core Configuration Models

### LLMProfilesConfig and LLMConfig

The `LLMProfilesConfig` model manages multiple named LLM client configurations. Each profile is an `LLMConfig` instance specifying provider, endpoints, models, and client backend.

#### LLMProfilesConfig Structure

| Field | Type | Description |
|-------|------|-------------|
| `root` | `dict[str, LLMConfig]` | Dictionary of profile name to LLM configuration |

The model automatically ensures a `"default"` profile exists. If only `"default"` is provided, an `"embedding"` profile is auto-created as a copy.

**Validation:** [src/memu/app/settings.py:269-288]()

#### LLMConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `str` | `"openai"` | Provider identifier for HTTP backend routing |
| `base_url` | `str` | `"https://api.openai.com/v1"` | API endpoint base URL |
| `api_key` | `str` | `"OPENAI_API_KEY"` | API key (can be environment variable name) |
| `chat_model` | `str` | `"gpt-4o-mini"` | Model for chat completions |
| `embed_model` | `str` | `"text-embedding-3-small"` | Model for embeddings |
| `client_backend` | `str` | `"sdk"` | Client implementation: `"sdk"`, `"httpx"`, or `"lazyllm_backend"` |
| `endpoint_overrides` | `dict[str, str]` | `{}` | Optional endpoint path overrides (e.g., `{"chat": "/v1/chat"}`) |
| `embed_batch_size` | `int` | `1` | Batch size for embedding calls (SDK backends) |
| `lazyllm_source` | `LazyLLMSource` | (see below) | LazyLLM-specific source configuration |

**Provider-Specific Defaults:** The `provider` field triggers automatic defaults. For `provider="grok"`, `base_url` switches to `"https://api.x.ai/v1"`, `api_key` to `"XAI_API_KEY"`, and `chat_model` to `"grok-2-latest"`. [src/memu/app/settings.py:128-138]()

#### LazyLLMSource Fields

Used when `client_backend="lazyllm_backend"`:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `source` | `str \| None` | `None` | Default source for all LazyLLM operations |
| `llm_source` | `str \| None` | `None` | Override source for LLM operations |
| `embed_source` | `str \| None` | `None` | Override source for embedding operations |
| `vlm_source` | `str \| None` | `None` | Override source for vision operations |
| `stt_source` | `str \| None` | `None` | Override source for speech-to-text |
| `vlm_model` | `str` | `"qwen-vl-plus"` | Vision language model name |
| `stt_model` | `str` | `"qwen-audio-turbo"` | Speech-to-text model name |

**Sources:** [src/memu/app/settings.py:92-139]()

#### Client Backend Initialization

The system maps `client_backend` to concrete implementation classes during `MemoryService` initialization.

### Code Entity Mapping: LLM Clients

```mermaid
graph LR
    "MemoryService._init_llm_client()" --> SDK_CHECK{"client_backend?"}
    
    SDK_CHECK -->|"sdk"| SDK["OpenAISDKClient"]
    SDK_CHECK -->|"httpx"| HTTP["HTTPLLMClient"]
    SDK_CHECK -->|"lazyllm_backend"| LAZY["LazyLLMClient"]
    
    SDK --> WRAP["LLMClientWrapper"]
    HTTP --> WRAP
    LAZY --> WRAP
    
    WRAP --> CACHE["MemoryService._llm_clients"]
```

**Sources:** [src/memu/app/service.py:97-151](), [src/memu/app/settings.py:102-139](), [src/memu/llm/openai_sdk.py:20-37]()

---

### DatabaseConfig

Configures metadata storage and vector indexing backends. The system supports three metadata stores (`inmemory`, `sqlite`, `postgres`) and three vector indexes (`none`, `bruteforce`, `pgvector`).

#### DatabaseConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `metadata_store` | `MetadataStoreConfig` | (see below) | Metadata storage configuration |
| `vector_index` | `VectorIndexConfig \| None` | (auto-configured) | Vector index configuration |

**Auto-Configuration Logic:** If `vector_index` is `None`, it is automatically set based on `metadata_store.provider`:
- `metadata_store.provider="postgres"` → `vector_index=VectorIndexConfig(provider="pgvector", dsn=<same_dsn>)`
- Otherwise → `vector_index=VectorIndexConfig(provider="bruteforce")`

[src/memu/app/settings.py:314-321]()

#### MetadataStoreConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `Literal["inmemory", "postgres", "sqlite"]` | `"inmemory"` | Metadata store backend |
| `ddl_mode` | `Literal["create", "validate"]` | `"create"` | Schema management mode (Postgres only) |
| `dsn` | `str \| None` | `None` | Database connection string (required for postgres/sqlite) |

[src/memu/app/settings.py:299-303]()

#### VectorIndexConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `Literal["bruteforce", "pgvector", "none"]` | `"bruteforce"` | Vector similarity search backend |
| `dsn` | `str \| None` | `None` | Postgres connection string (required for pgvector) |

[src/memu/app/settings.py:305-308]()

### Code Entity Mapping: Database Initialization

```mermaid
graph TD
    "MemoryService.__init__" --> "build_database()"
    "build_database()" --> PROV_CHECK{"config.metadata_store.provider"}
    
    PROV_CHECK -->|"inmemory"| INMEM["build_inmemory_database()"]
    PROV_CHECK -->|"postgres"| PG["build_postgres_database()"]
    PROV_CHECK -->|"sqlite"| SQLITE["build_sqlite_database()"]
    
    INMEM --> STORE_I["InMemoryStore"]
    PG --> STORE_P["PostgresStore"]
    
    STORE_I --> PROTO["Database Protocol"]
    STORE_P --> PROTO
```

**Sources:** [src/memu/app/service.py:77-80](), [src/memu/database/inmemory/__init__.py:10-22](), [src/memu/database/postgres/__init__.py:10-33](), [src/memu/app/settings.py:299-322]()

---

### BlobConfig

Configures local file system storage for ingested resources.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `str` | `"local"` | Blob storage backend |
| `resources_dir` | `str` | `"./data/resources"` | Directory path for storing resource files |

The `LocalFS` blob client uses this configuration to manage file ingestion via `fs.fetch()`. [src/memu/app/service.py:70](), [src/memu/app/memorize.py:182]()

**Sources:** [src/memu/app/settings.py:141-143](), [src/memu/app/service.py:70]()

---

### UserConfig

Enables multi-tenancy by defining a custom user scope model. All database entities include fields from this model, allowing memory isolation.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model` | `type[BaseModel]` | `DefaultUserModel` | Pydantic model defining user scope fields |

**Sources:** [src/memu/app/settings.py:249-258](), [src/memu/app/service.py:59-63]()

---

## Pipeline Configuration Models

### MemorizeConfig

Controls the 7-step `memorize()` pipeline behavior.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `memory_types` | `list[str]` | `["profile", "event", "skill", "tool"]` | Ordered list of memory types to extract |
| `memory_extract_llm_profile` | `str` | `"default"` | LLM profile for extraction step |
| `memory_categories` | `list[CategoryConfig]` | 10 default categories | Global category definitions |
| `category_assign_threshold` | `float` | `0.25` | Cosine similarity threshold for auto-categorization |
| `category_update_llm_profile` | `str` | `"default"` | LLM profile for summary updates |
| `enable_item_references` | `bool` | `False` | Enable `[ref:ITEM_ID]` citations in category summaries |
| `preprocess_llm_profile` | `str` | `"default"` | LLM profile for multimodal preprocessing |

**Sources:** [src/memu/app/settings.py:204-243](), [src/memu/app/memorize.py:97-166]()

---

### RetrieveConfig

Controls the dual-mode (RAG/LLM) `retrieve()` pipeline.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `method` | `Literal["rag", "llm"]` | `"rag"` | Retrieval strategy |
| `route_intention` | `bool` | `True` | Enable query rewriting and relevance routing |
| `category` | `RetrieveCategoryConfig` | (see below) | Category retrieval settings |
| `item` | `RetrieveItemConfig` | (see below) | Item retrieval settings |
| `resource` | `RetrieveResourceConfig` | (see below) | Resource retrieval settings |
| `sufficiency_check` | `bool` | `True` | Enable LLM sufficiency checks |
| `sufficiency_check_llm_profile` | `str` | `"default"` | LLM profile for sufficiency checks |

#### RetrieveItemConfig Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | `bool` | `True` | Whether to retrieve items |
| `top_k` | `int` | `5` | Maximum items to return |
| `ranking` | `Literal["similarity", "salience"]` | `"similarity"` | Ranking strategy |
| `recency_decay_days` | `float` | `30.0` | Half-life for recency decay in salience scoring |

**Sources:** [src/memu/app/settings.py:151-202](), [src/memu/app/retrieve.py:57-80]()

---

### CustomPrompt and PromptBlock

The `CustomPrompt` model allows fine-grained control over LLM prompts by breaking them into ordered blocks.

#### PromptBlock Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `label` | `str \| None` | `None` | Human-readable block identifier |
| `ordinal` | `int` | `0` | Sort order for block composition |
| `prompt` | `str \| None` | `None` | Prompt text content |

**Sources:** [src/memu/app/settings.py:38-65]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [src/memu/database/inmemory/repositories/memory_category_repo.py](src/memu/database/inmemory/repositories/memory_category_repo.py)
- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/models.py](src/memu/database/postgres/models.py)
- [src/memu/database/postgres/postgres.py](src/memu/database/postgres/postgres.py)
- [src/memu/database/postgres/repositories/memory_category_repo.py](src/memu/database/postgres/repositories/memory_category_repo.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_category.py](src/memu/database/repositories/memory_category.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)

</details>



This document describes the core data models that represent MemU's three-layer memory architecture. These models define the structure of Resources (Layer 1), MemoryItems (Layer 2), MemoryCategories (Layer 3), and their relationships, including specialized support for Tool Memory and automated user scoping.

## Three-Layer Model Hierarchy

MemU organizes memory using three interconnected entity types that map to the hierarchical architecture:

```mermaid
graph TB
    subgraph "Layer 1: Raw Data"
        Resource["Resource<br/>url, modality, local_path<br/>caption, embedding"]
    end
    
    subgraph "Layer 2: Extracted Memories"
        MemoryItem["MemoryItem<br/>resource_id, memory_type<br/>summary, embedding, extra"]
    end
    
    subgraph "Layer 3: Categorized Summaries"
        MemoryCategory["MemoryCategory<br/>name, description<br/>summary, embedding"]
    end
    
    subgraph "Relationships"
        CategoryItem["CategoryItem<br/>item_id, category_id"]
    end
    
    Resource -->|"extract from"| MemoryItem
    MemoryItem -->|"belongs to"| CategoryItem
    CategoryItem -->|"links to"| MemoryCategory
    
    style Resource fill:none
    style MemoryItem fill:none
    style MemoryCategory fill:none
```

**Sources:** [src/memu/database/models.py:68-106](), [src/memu/database/postgres/models.py:46-75]()

## Base Record and Common Fields

All backend-agnostic records inherit from `BaseRecord`, ensuring consistent identification and lifecycle tracking across different storage providers (SQLite, Postgres, In-Memory).

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID v4 identifier, default factory generated. |
| `created_at` | `datetime` | Creation timestamp in UTC. |
| `updated_at` | `datetime` | Last update timestamp in UTC. |

**Sources:** [src/memu/database/models.py:35-42](), [src/memu/database/postgres/models.py:28-44]()

## Resource Model (Layer 1)

The `Resource` model stores raw multimodal input data. It acts as the source of truth for all downstream extractions.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `url` | `str` | Yes | Original URL or file path. |
| `modality` | `str` | Yes | Type: `conversation`, `document`, `image`, `video`, `audio`. |
| `local_path` | `str` | Yes | Local filesystem path for the blob. |
| `caption` | `str \| None` | No | Textual description (e.g., from vision analysis). |
| `embedding` | `list[float] \| None` | No | Vector representation of the raw content. |

**Sources:** [src/memu/database/models.py:68-73](), [src/memu/database/postgres/models.py:46-51]()

## MemoryItem Model (Layer 2)

`MemoryItem` is the primary unit of memory. It supports semantic deduplication via `content_hash` and salience tracking through its `extra` field.

### Core Fields
- **resource_id**: Link to the source `Resource`.
- **memory_type**: Classified as `profile`, `event`, `knowledge`, `behavior`, `skill`, or `tool`. [src/memu/database/models.py:12-12]()
- **summary**: The core memory text.
- **happened_at**: Optional timestamp for when the event occurred.
- **extra**: A flexible JSON/Dict field for metadata.

### The `extra` Field Schema
The `extra` field is used extensively for advanced features:
- **Deduplication**: `content_hash` (generated by `compute_content_hash`). [src/memu/database/models.py:15-32]()
- **Salience**: `reinforcement_count` and `last_reinforced_at`. [src/memu/database/inmemory/repositories/memory_item_repo.py:152-156]()
- **References**: `ref_id` for linking to external system entities. [src/memu/database/sqlite/repositories/memory_item_repo.py:139-142]()
- **Tool Memory**: `when_to_use`, `metadata`, and `tool_calls`. [src/memu/database/models.py:90-93]()

**Sources:** [src/memu/database/models.py:76-94](), [src/memu/database/postgres/models.py:54-60]()

## MemoryCategory and CategoryItem (Layer 3)

`MemoryCategory` provides a high-level organizational structure, while `CategoryItem` maintains the many-to-many relationship between items and categories.

- **MemoryCategory**: Stores a `name`, `description`, and a generated `summary` that aggregates all items within that category. [src/memu/database/models.py:96-100]()
- **CategoryItem**: A simple join model linking `item_id` and `category_id`. [src/memu/database/models.py:103-106]()

## ToolCallResult Model

Specifically for `tool` type memories, `ToolCallResult` tracks the performance and outcomes of AI tool usage.

| Field | Type | Description |
|-------|------|-------------|
| `tool_name` | `str` | Name of the tool invoked. |
| `input/output` | `dict/str` | The parameters and return value. |
| `success` | `bool` | Whether the call succeeded. |
| `time_cost` | `float` | Execution time in seconds. |
| `call_hash` | `str` | MD5 hash of input+output for deduplication. |

**Sources:** [src/memu/database/models.py:43-66](), [src/memu/utils/tool.py:36-52]()

## Scoped Model Pattern

MemU uses a dynamic inheritance pattern to inject user-defined scope fields (like `user_id` or `agent_id`) into core database models without modifying the core library code.

### merge_scope_model
The `merge_scope_model` function combines a Pydantic `user_model` with a core `BaseRecord`. This ensures that every database query automatically filters by the user's specific context. [src/memu/database/models.py:108-121]()

### Scoped Entity Generation
The `build_scoped_models` function is the entry point for creating a full set of scoped Pydantic models. [src/memu/database/models.py:124-134]()

```mermaid
classDiagram
    class UserConfigModel {
        +str user_id
        +str agent_id
    }
    class Resource {
        +str url
        +str modality
    }
    class ScopedResource {
        <<Generated>>
        +str user_id
        +str agent_id
        +str url
        +str modality
    }
    UserConfigModel <|-- ScopedResource
    Resource <|-- ScopedResource
```

### build_table_model (Postgres/SQLModel)
For SQL-based backends, `build_table_model` performs the same merge but also applies SQLAlchemy `Index` constraints, ensuring that unique constraints (like category names) are scoped to the `user_id`. [src/memu/database/postgres/models.py:111-155]()

**Sources:** [src/memu/database/models.py:108-134](), [src/memu/database/postgres/models.py:92-169]()

---

# Page: CRUD Operations

# CRUD Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/crud.py](src/memu/app/crud.py)
- [src/memu/app/patch.py](src/memu/app/patch.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)

</details>



This page documents the CRUD (Create, Read, Update, Delete) operations for managing individual memory items in memU. These operations allow direct manipulation of memory items outside the standard extraction pipeline, enabling use cases such as manual memory editing, programmatic memory management, and data correction.

For information about memory extraction from resources, see [MemoryService API](#4.1). For data model schemas, see [Data Models](#4.3). For REST API endpoints, see [Memory APIs](#5.1).

---

## Overview

memU provides CRUD methods through the `CRUDMixin` [src/memu/app/crud.py:23-23]() and `PatchMixin` [src/memu/app/patch.py:23-23]() classes, which are composed into the `MemoryService` [src/memu/app/service.py:49-49]():

| Method | Purpose | Source |
|--------|---------|--------|
| `create_memory_item()` | Create a new memory item with specified type and categories | [src/memu/app/patch.py:37-73]() |
| `update_memory_item()` | Modify an existing memory item's type, content, or categories | [src/memu/app/patch.py:75-116]() |
| `delete_memory_item()` | Remove a memory item and unlink from categories | [src/memu/app/patch.py:118-144]() |
| `list_memory_items()` | Retrieve all memory items, optionally filtered by user scope | [src/memu/app/crud.py:38-57]() |
| `list_memory_categories()` | Retrieve all memory categories, optionally filtered by user scope | [src/memu/app/crud.py:59-77]() |
| `clear_memory()` | Wipe all memories, categories, and resources for a specific scope | [src/memu/app/crud.py:79-98]() |

All write operations (create, update, delete) trigger automatic category summary updates using LLM-based patching to maintain consistency in the memory hierarchy.

**Sources:** [src/memu/app/crud.py:23-98](), [src/memu/app/patch.py:23-144]()

---

## CRUD Operation Workflow Architecture

The diagram below shows how CRUD operations map to code entities and workflow steps:

### Code Entity to Workflow Mapping
```mermaid
graph TB
    subgraph "Service Mixins"
        PATCH["PatchMixin<br/>[patch.py:23]"]
        CRUD["CRUDMixin<br/>[crud.py:23]"]
    end
    
    subgraph "Workflow Pipelines"
        P_CREATE["patch_create"]
        P_UPDATE["patch_update"]
        P_DELETE["patch_delete"]
        C_LIST_I["crud_list_memory_items"]
        C_LIST_C["crud_list_memory_categories"]
        C_CLEAR["crud_clear_memory"]
    end
    
    subgraph "Workflow Steps"
        S_CREATE["_patch_create_memory_item<br/>[patch.py:218]"]
        S_UPDATE["_patch_update_memory_item<br/>[patch.py:254]"]
        S_DELETE["_patch_delete_memory_item<br/>[patch.py:315]"]
        S_PERSIST["_patch_persist_and_index<br/>[patch.py:339]"]
        S_LIST_I["_crud_list_memory_items<br/>[crud.py:206]"]
        S_CLEAR_C["_crud_clear_memory_categories<br/>[crud.py:236]"]
    end
    
    PATCH --> P_CREATE
    PATCH --> P_UPDATE
    PATCH --> P_DELETE
    CRUD --> C_LIST_I
    CRUD --> C_LIST_C
    CRUD --> C_CLEAR
    
    P_CREATE --> S_CREATE
    P_UPDATE --> S_UPDATE
    P_DELETE --> S_DELETE
    S_CREATE --> S_PERSIST
    S_UPDATE --> S_PERSIST
    S_DELETE --> S_PERSIST
    
    C_LIST_I --> S_LIST_I
    C_CLEAR --> S_CLEAR_C
```

**Sources:** [src/memu/app/patch.py:146-216](), [src/memu/app/crud.py:100-185]()

---

## Create Memory Item

The `create_memory_item()` method creates a new memory item directly without requiring resource extraction.

### Method Signature

```python
async def create_memory_item(
    self,
    *,
    memory_type: MemoryType,
    memory_content: str,
    memory_categories: list[str],
    user: dict[str, Any] | None = None,
    propagate: bool = True,
) -> dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `memory_type` | `MemoryType` | Yes | One of the allowed memory types [src/memu/app/patch.py:46-48]() |
| `memory_content` | `str` | Yes | The text content/summary of the memory |
| `memory_categories` | `list[str]` | Yes | List of category names to associate with |
| `user` | `dict[str, Any]` | No | User scope data for multi-tenancy [src/memu/app/patch.py:52-52]() |
| `propagate` | `bool` | No | Whether to update category summaries (default: True) |

### Internal Workflow

The create operation executes a three-step workflow defined in `_build_create_memory_item_workflow` [src/memu/app/patch.py:146-173]():

1. **`create_memory_item` step**: Generates embeddings for the content and creates the record in the `MemoryItemRepository` [src/memu/app/patch.py:218-252]().
2. **`persist_index` step**: Updates category summaries using LLM patching [src/memu/app/patch.py:339-352]().
3. **`build_response` step**: Constructs the final dictionary response [src/memu/app/patch.py:354-370]().

**Sources:** [src/memu/app/patch.py:37-73](), [src/memu/app/patch.py:146-173](), [src/memu/app/patch.py:218-252]()

---

## Update Memory Item

The `update_memory_item()` method modifies an existing memory item's type, content, or category associations.

### Method Signature

```python
async def update_memory_item(
    self,
    *,
    memory_id: str,
    memory_type: MemoryType | None = None,
    memory_content: str | None = None,
    memory_categories: list[str] | None = None,
    user: dict[str, Any] | None = None,
    propagate: bool = True,
) -> dict[str, Any]
```

### Category Reassignment Logic

The update operation handles category changes by computing the difference between existing and new associations:

```mermaid
sequenceDiagram
    participant S as update_memory_item()
    participant H as _patch_update_memory_item()
    participant DB as Database Store
    
    S->>H: Execute update step
    H->>DB: Fetch existing MemoryItem [patch.py:266]
    H->>DB: Fetch existing Category links [patch.py:284]
    Note over H: Compute cats_to_remove & cats_to_add [patch.py:295-296]
    H->>DB: unlink_item_category() [patch.py:298]
    H->>DB: link_item_category() [patch.py:304]
    H->>DB: update_item() [patch.py:308]
    H-->>S: Return category_updates for patching
```

**Key Implementation Details:**

1. **Differential Updates** [src/memu/app/patch.py:295-306](): Only modified category links are touched in the database.
2. **LLM Patching** [src/memu/app/patch.py:307-313](): Affected categories are marked for summary updates in the `category_updates` dictionary.

**Sources:** [src/memu/app/patch.py:75-116](), [src/memu/app/patch.py:254-313]()

---

## Delete Memory Item

The `delete_memory_item()` method removes a memory item and unlinks it from all associated categories.

### Implementation

The deletion process is handled by the `_patch_delete_memory_item` handler [src/memu/app/patch.py:315-337]():

1. **Discovery**: It fetches all categories linked to the item [src/memu/app/patch.py:326-326]().
2. **Marking**: It marks these categories for removal in the patching phase [src/memu/app/patch.py:327-328]().
3. **Execution**: It calls `store.delete_item()` to remove the record [src/memu/app/patch.py:329-329]().

**Sources:** [src/memu/app/patch.py:118-144](), [src/memu/app/patch.py:315-337]()

---

## List and Clear Operations

The `CRUDMixin` provides methods for bulk retrieval and deletion.

### List Memory Items
Retrieves memory items filtered by a `where` clause. The `where` dictionary is validated against the `user_model` fields via `_normalize_where` [src/memu/app/crud.py:195-204]().

### Clear Memory
The `clear_memory()` method [src/memu/app/crud.py:79-98]() executes a specialized workflow `crud_clear_memory` [src/memu/app/crud.py:150-185]() that deletes:
1. Memory Categories [src/memu/app/crud.py:236-242]()
2. Memory Items [src/memu/app/crud.py:244-250]()
3. Resources [src/memu/app/crud.py:252-258]()

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Intent"
        LIST["'Show me all memories for User A'"]
        CLEAR["'Delete everything for Tenant B'"]
    end

    subgraph "Code Entities"
        SERVICE["MemoryService"]
        WHERE["where={'user_id': 'A'}<br/>[crud.py:195]"]
        REPOS["InMemoryStore / PostgresStore<br/>[database/interfaces.py]"]
    end

    LIST --> SERVICE
    SERVICE --> WHERE
    WHERE --> REPOS
    CLEAR --> SERVICE
```

**Sources:** [src/memu/app/crud.py:38-98](), [src/memu/app/crud.py:195-204](), [src/memu/app/crud.py:236-258]()

---

## Category Summary Patching

All write operations (create, update, delete) trigger automatic category summary updates through the `_patch_category_summaries()` method [src/memu/app/patch.py:388-444]().

### Patch Prompt Structure

The system uses the `CATEGORY_PATCH_PROMPT` template [src/memu/prompts/category_patch/__init__.py]() which instructs the LLM to update the category summary based on the delta.

### Parallel Execution

All category updates are executed in parallel using `asyncio.gather()` [src/memu/app/patch.py:411-411]() to minimize latency when multiple categories are affected.

**Sources:** [src/memu/app/patch.py:388-444](), [src/memu/prompts/category_patch/category.py:1-45]()

---

## User Scoping and Multi-Tenancy

CRUD operations support multi-tenancy through user scope fields defined in the `UserConfig` [src/memu/app/settings.py:215-217]().

### Scope Application

User scope data is applied differently for write and read operations:

| Operation | Scope Behavior | Parameter |
|-----------|----------------|-----------|
| Create | Scope fields are stored with the item | `user={"user_id": "alice"}` |
| List Items | Scope filters results | `where={"user_id": "alice"}` |

**Sources:** [src/memu/app/patch.py:52-52](), [src/memu/app/crud.py:44-44](), [src/memu/app/settings.py:215-217]()

---

# Page: Pipeline Customization

# Pipeline Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)

</details>



## Purpose and Scope

This document explains how to customize the execution pipelines in memU using the `MemoryService` API. Pipeline customization allows you to modify workflow steps at runtime, including configuring step parameters, inserting custom steps, replacing existing steps, or removing steps entirely.

For general information about workflows and execution, see [Workflow System](#8.4). For details on LLM client configuration and interceptors, see [LLM Interceptors](#4.6).

## Overview

memU's workflow system organizes operations as sequences of `WorkflowStep` objects managed by a `PipelineManager` [src/memu/workflow/pipeline.py:10-15](). The `MemoryService` exposes five methods for pipeline customization [src/memu/app/service.py:390-426]():

| Method | Purpose | Returns |
|--------|---------|---------|
| `configure_pipeline()` | Modify configuration of an existing step | Revision number |
| `insert_step_after()` | Add a new step after a target step | Revision number |
| `insert_step_before()` | Add a new step before a target step | Revision number |
| `replace_step()` | Replace an existing step with a new one | Revision number |
| `remove_step()` | Remove a step from the pipeline | Revision number |

All methods return a revision number that tracks pipeline modifications. This enables versioning and debugging of pipeline changes.

**Sources:** [src/memu/app/service.py:390-426](), [src/memu/workflow/pipeline.py:10-15]()

## Registered Pipelines

The `MemoryService` registers eight pipelines during initialization in `_register_pipelines` [src/memu/app/service.py:315-348]():

```mermaid
graph TB
    PM["PipelineManager (src/memu/workflow/pipeline.py)"]
    
    subgraph "Ingestion Pipeline"
        M["'memorize'<br/>(7 steps)"]
    end
    
    subgraph "Retrieval Pipelines"
        RR["'retrieve_rag'<br/>(7 steps)"]
        RL["'retrieve_llm'<br/>(7 steps)"]
    end
    
    subgraph "CRUD Pipelines"
        PC["'patch_create'"]
        PU["'patch_update'"]
        PD["'patch_delete'"]
        LI["'crud_list_memory_items'"]
        LC["'crud_list_memory_categories'"]
        CM["'crud_clear_memory'"]
    end
    
    PM --> M
    PM --> RR
    PM --> RL
    PM --> PC
    PM --> PU
    PM --> PD
    PM --> LI
    PM --> LC
    PM --> CM
```

### Pipeline Purposes

| Pipeline Name | Purpose | Initial State Keys |
|--------------|---------|-------------------|
| `memorize` | 7-step ingestion workflow | resource_url, modality, memory_types, categories_prompt_str, ctx, store, category_ids, user |
| `retrieve_rag` | Vector similarity-based retrieval | method, original_query, context_queries, route_intention, retrieve_category, retrieve_item, retrieve_resource, sufficiency_check, ctx, store, where |
| `retrieve_llm` | LLM-based ranking retrieval | Same as retrieve_rag |
| `patch_create` | Create new memory item | item_data, ctx, store, user |
| `patch_update` | Update existing memory item | item_id, updates, ctx, store, user |
| `patch_delete` | Delete memory item | item_id, ctx, store, user |
| `crud_list_memory_items` | List memory items with filters | ctx, store, where |
| `crud_list_memory_categories` | List memory categories with filters | ctx, store, where |
| `crud_clear_memory` | Clear all memories | ctx, store, user |

**Sources:** [src/memu/app/service.py:315-348](), [src/memu/app/memorize.py:169-179](), [src/memu/app/retrieve.py:212-226]()

## WorkflowStep Structure

Each pipeline consists of ordered `WorkflowStep` instances [src/memu/workflow/step.py:17-25]() that define execution behavior:

```mermaid
graph LR
    subgraph "WorkflowStep (src/memu/workflow/step.py)"
        SI["step_id<br/>(unique identifier)"]
        R["role<br/>(semantic purpose)"]
        H["handler<br/>(WorkflowHandler)"]
        REQ["requires<br/>(set[str])"]
        PROD["produces<br/>(set[str])"]
        CAP["capabilities<br/>(set[str])"]
        CFG["config<br/>(dict[str, Any])"]
    end
    
    SI --> H
    R --> H
    REQ --> H
    PROD --> H
    CAP --> H
    CFG --> H
```

### WorkflowStep Fields

| Field | Type | Description |
|-------|------|-------------|
| `step_id` | `str` | Unique identifier for the step (e.g., "ingest_resource") |
| `role` | `str` | Semantic category of the step (e.g., "ingest", "extract") |
| `handler` | `WorkflowHandler` | Async function: `(state: WorkflowState, context: WorkflowContext) -> WorkflowState` |
| `requires` | `set[str]` | State keys that must exist before this step executes [src/memu/workflow/step.py:69-72]() |
| `produces` | `set[set]` | State keys this step adds/modifies |
| `capabilities` | `set[str]` | Resource requirements: "llm", "vector", "db", "io", "vision" |
| `config` | `dict[str, Any]` | Step-specific configuration (e.g., `{"chat_llm_profile": "default"}`) |

### Example: Memorize Pipeline Steps

The memorize pipeline consists of seven steps defined in `src/memu/app/memorize.py` [src/memu/app/memorize.py:97-166]():

```mermaid
graph TB
    S1["ingest_resource<br/>step_id: 'ingest_resource'<br/>capabilities: {'io'}"]
    S2["preprocess_multimodal<br/>step_id: 'preprocess_multimodal'<br/>capabilities: {'llm', 'vision'}"]
    S3["extract_items<br/>step_id: 'extract_items'<br/>capabilities: {'llm'}"]
    S4["dedupe_merge<br/>step_id: 'dedupe_merge'<br/>capabilities: set()"]
    S5["categorize_items<br/>step_id: 'categorize_items'<br/>capabilities: {'db', 'vector'}"]
    S6["persist_index<br/>step_id: 'persist_index'<br/>capabilities: {'db', 'llm'}"]
    S7["build_response<br/>step_id: 'build_response'<br/>capabilities: set()"]
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
```

**Sources:** [src/memu/app/memorize.py:97-166](), [src/memu/workflow/step.py:17-25]()

## Customization Methods

### Method 1: configure_pipeline()

Modifies configuration parameters for an existing step without changing its handler or position [src/memu/app/service.py:390-392]().

**Signature:**
```python
def configure_pipeline(
    self,
    *,
    step_id: str,
    configs: Mapping[str, Any],
    pipeline: str = "memorize"
) -> int
```

**Parameters:**
- `step_id`: Identifier of the step to configure (e.g., "extract_items")
- `configs`: Dictionary of configuration updates to merge with existing config
- `pipeline`: Name of the pipeline containing the step (default: "memorize")

**Returns:** Revision number of the modified pipeline

**Example Usage:**
```python
# Switch the extract_items step to use a different LLM profile
ms = MemoryService()
revision = ms.configure_pipeline(
    step_id="extract_items",
    configs={"chat_llm_profile": "gpt-4"},
    pipeline="memorize"
)
```

**Sources:** [src/memu/app/service.py:390-392]()

### Method 2: insert_step_after()

Inserts a new step immediately after a target step [src/memu/app/service.py:394-402]().

**Signature:**
```python
def insert_step_after(
    self,
    *,
    target_step_id: str,
    new_step: WorkflowStep,
    pipeline: str = "memorize"
) -> int
```

**Example Usage:**
```python
from memu.workflow.step import WorkflowStep

async def custom_validator(state: WorkflowState, context: WorkflowContext) -> WorkflowState:
    # Validate extracted items before categorization
    items = state.get("resource_plans", [])
    if not items:
        raise ValueError("No items extracted")
    return state

validation_step = WorkflowStep(
    step_id="validate_extraction",
    role="validation",
    handler=custom_validator,
    requires={"resource_plans"},
)

ms = MemoryService()
ms.insert_step_after(
    target_step_id="extract_items",
    new_step=validation_step,
    pipeline="memorize"
)
```

**Sources:** [src/memu/app/service.py:394-402]()

### Method 3: insert_step_before()

Inserts a new step immediately before a target step [src/memu/app/service.py:404-412]().

**Signature:**
```python
def insert_step_before(
    self,
    *,
    target_step_id: str,
    new_step: WorkflowStep,
    pipeline: str = "memorize"
) -> int
```

**Sources:** [src/memu/app/service.py:404-412]()

### Method 4: replace_step()

Replaces an existing step with a new implementation while maintaining its position in the pipeline [src/memu/app/service.py:414-422]().

**Signature:**
```python
def replace_step(
    self,
    *,
    target_step_id: str,
    new_step: WorkflowStep,
    pipeline: str = "memorize"
) -> int
```

**Sources:** [src/memu/app/service.py:414-422]()

### Method 5: remove_step()

Removes a step entirely from the pipeline [src/memu/app/service.py:424-426]().

**Signature:**
```python
def remove_step(
    self,
    *,
    target_step_id: str,
    pipeline: str = "memorize"
) -> int
```

**Warning:** Removing a step can break the pipeline if subsequent steps depend on keys it produces. The `PipelineManager` validates these dependencies [src/memu/workflow/pipeline.py:100-110]().

**Sources:** [src/memu/app/service.py:424-426](), [src/memu/workflow/pipeline.py:100-110]()

## Pipeline Customization Flow

The following diagram illustrates how customization operations modify the `PipelineManager`:

```mermaid
sequenceDiagram
    participant User
    participant MS as MemoryService (src/memu/app/service.py)
    participant PM as PipelineManager (src/memu/workflow/pipeline.py)
    participant WR as WorkflowRunner (src/memu/workflow/runner.py)
    
    User->>MS: configure_pipeline(step_id, configs)
    MS->>PM: config_step(pipeline, step_id, configs)
    PM->>PM: Update step.config
    PM->>PM: Increment revision
    PM-->>MS: Return revision
    MS-->>User: Return revision
    
    User->>MS: memorize(resource_url, modality)
    MS->>PM: build("memorize")
    PM-->>MS: List[WorkflowStep]
    MS->>WR: run("memorize", steps, initial_state)
    WR->>WR: run_steps(...) (src/memu/workflow/step.py)
    WR-->>MS: final_state
    MS-->>User: response
```

**Sources:** [src/memu/app/service.py:350-360](), [src/memu/app/service.py:390-426](), [src/memu/workflow/step.py:50-101]()

## Step Configuration Details

### LLM Profile Selection

Steps that use LLM capabilities typically support two configuration keys:

| Config Key | Purpose | Default Profile |
|------------|---------|----------------|
| `chat_llm_profile` | Profile for chat/completion operations | "default" |
| `embed_llm_profile` | Profile for embedding operations | "embedding" |

The `MemoryService` resolves profiles using `_llm_profile_from_context()` at execution time [src/memu/app/service.py:178-185](). This allows runtime profile selection based on step configuration.

### Step Context Propagation

During execution in `run_steps`, each step receives a `step_context` dictionary containing [src/memu/workflow/step.py:73-77]():

```python
{
    "step_id": str,           # Current step identifier
    "step_config": dict,      # Step configuration merged with defaults
    # ... other keys from WorkflowContext
}
```

This context is used by `_get_step_llm_client()` and `_get_step_embedding_client()` to select appropriate LLM clients [src/memu/app/service.py:193-226]().

**Sources:** [src/memu/app/service.py:178-226](), [src/memu/workflow/step.py:73-77]()

## Best Practices

1.  **Preserve Step Dependencies**: When modifying pipelines, ensure that each step's input requirements (`requires`) are satisfied by previous steps' outputs (`produces`). `PipelineManager.build()` validates this [src/memu/workflow/pipeline.py:100-110]().
2.  **Use Meaningful Step IDs**: Choose descriptive `step_id` values that reflect the step's purpose for easier debugging and configuration.
3.  **Declare Accurate Capabilities**: Properly declare capabilities ("llm", "vector", "db", "io", "vision") to ensure the pipeline has access to required resources [src/memu/workflow/step.py:24]().
4.  **Check Revision Numbers**: Use the returned revision number to verify that your changes were applied successfully.

**Sources:** [src/memu/workflow/pipeline.py:100-110](), [src/memu/workflow/step.py:24]()

---

# Page: LLM Interceptors

# LLM Interceptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)

</details>



LLM Interceptors provide observability and control over all LLM API calls made by memU. They enable tracking, logging, metrics collection, caching, and custom behavior injection at three lifecycle points: before the call, after successful completion, and on error. This system is implemented via the `LLMInterceptorRegistry` and `LLMClientWrapper` classes.

For information about workflow-level interception (monitoring pipeline steps rather than individual LLM calls), see [4.5]().

---

## Core Architecture

The LLM interception system consists of three layers:

1. **Registration Layer**: `MemoryService` exposes methods for registering interceptors which are stored in the registry [src/memu/app/service.py:86-87]().
2. **Management Layer**: `LLMInterceptorRegistry` stores and filters interceptors by priority and handles registration of `before`, `after`, and `on_error` hooks [src/memu/llm/wrapper.py:128-135]().
3. **Execution Layer**: `LLMClientWrapper` wraps all LLM clients and invokes interceptors around each call [src/memu/llm/wrapper.py:226-248]().

### System Component Mapping
The following diagram bridges the natural language concepts of the interception system to the specific code entities that implement them.

**LLM Interception Entity Map**
```mermaid
graph TB
    subgraph "Service Layer (memu.app.service)"
        MS["MemoryService"]
        MS_BEFORE["intercept_before_llm_call"]
        MS_AFTER["intercept_after_llm_call"]
        MS_ERROR["intercept_on_error_llm_call"]
    end
    
    subgraph "Registry Layer (memu.llm.wrapper)"
        REG["LLMInterceptorRegistry"]
        HANDLE["LLMInterceptorHandle"]
        FILTER["LLMCallFilter"]
        INT_OBJ["_LLMInterceptor"]
    end
    
    subgraph "Execution Layer (memu.llm.wrapper)"
        WRAP["LLMClientWrapper"]
        CTX["LLMCallContext"]
        REQ_V["LLMRequestView"]
        RESP_V["LLMResponseView"]
        USAGE["LLMUsage"]
    end

    MS_BEFORE -- "registers to" --> REG
    MS_AFTER -- "registers to" --> REG
    MS_ERROR -- "registers to" --> REG
    REG -- "returns" --> HANDLE
    REG -- "stores" --> INT_OBJ
    INT_OBJ -- "contains" --> FILTER
    
    WRAP -- "uses" --> REG
    WRAP -- "creates" --> CTX
    WRAP -- "creates" --> REQ_V
    WRAP -- "creates" --> RESP_V
    WRAP -- "calculates" --> USAGE
```
**Sources**: [src/memu/app/service.py:86-87](), [src/memu/llm/wrapper.py:17-113](), [src/memu/llm/wrapper.py:128-169](), [src/memu/llm/wrapper.py:226-248]()

---

## Interceptor Lifecycle

Every LLM call flows through three interception points managed by `LLMClientWrapper`. The wrapper intercepts standard methods like `chat`, `summarize`, `vision`, `embed`, and `transcribe` [src/memu/llm/wrapper.py:250-385]().

### Interceptor Data Flow
This diagram illustrates how data entities move from the application through the interceptors to the underlying LLM backends.

**LLM Call Interception Sequence**
```mermaid
sequenceDiagram
    participant App as "MemoryService / Workflow"
    participant Wrapper as "LLMClientWrapper"
    participant Registry as "LLMInterceptorRegistry"
    participant Client as "OpenAISDKClient / HTTPLLMClient"
    
    App->>Wrapper: chat(prompt, ...)
    Note over Wrapper: Create LLMCallContext & LLMRequestView
    Wrapper->>Registry: snapshot()
    
    loop For each 'before' interceptor
        Wrapper->>Wrapper: _run_before(ctx, request_view)
    end
    
    Wrapper->>Client: chat(prompt, ...)
    
    alt Success
        Client-->>Wrapper: (content, raw_response)
        Note over Wrapper: Create LLMResponseView & LLMUsage
        loop For each 'after' interceptor
            Wrapper->>Wrapper: _run_after(ctx, request_view, response_view, usage)
        end
        Wrapper-->>App: content
    else Error
        Client-->>Wrapper: Exception
        Note over Wrapper: Create LLMUsage (latency only)
        loop For each 'on_error' interceptor
            Wrapper->>Wrapper: _run_on_error(ctx, request_view, error, usage)
        end
        Wrapper-->>App: raise Exception
    end
```

**Key behaviors:**
- **Before interceptors** run in registration order (low priority → high priority) [src/memu/llm/wrapper.py:195]().
- **After/Error interceptors** run in reverse order (high priority → low priority) [src/memu/llm/wrapper.py:197-199]().
- **Registry snapshots** ensure consistent execution even if interceptors are added/removed during calls [src/memu/llm/wrapper.py:221-224]().
- **Best-effort token usage** extraction is performed on successful responses [src/memu/llm/wrapper.py:509-602]().

**Sources**: [src/memu/llm/wrapper.py:387-436](), [src/memu/llm/wrapper.py:450-493](), [src/memu/llm/wrapper.py:509-602]()

---

## Data Models

### LLMCallContext
An immutable context object describing the call's origin within the system [src/memu/llm/wrapper.py:17-27]().

| Field | Type | Description |
|-------|------|-------------|
| `profile` | `str` | The LLM profile name used (e.g., "default", "embedding") |
| `request_id` | `str` | A unique UUID generated for this specific call |
| `trace_id` | `str \| None` | The workflow trace ID, if available |
| `operation` | `str \| None` | The high-level operation name (e.g., "memorize") |
| `step_id` | `str \| None` | The specific workflow step ID (e.g., "extract_items") |
| `provider` | `str \| None` | The LLM provider (e.g., "openai", "grok") |
| `model` | `str \| None` | The specific model name used |

**Sources**: [src/memu/llm/wrapper.py:17-27](), [src/memu/app/service.py:153-166]()

### LLMUsage
Captured metrics for performance and cost tracking [src/memu/llm/wrapper.py:48-59]().

| Field | Type | Description |
|-------|------|-------------|
| `input_tokens` | `int \| None` | Tokens sent in the request |
| `output_tokens` | `int \| None` | Tokens received in the response |
| `total_tokens` | `int \| None` | Sum of input and output tokens |
| `latency_ms` | `float \| None` | Wall-clock time for the request in milliseconds |
| `status` | `str \| None` | Status of the call ("success" or "error") |

**Sources**: [src/memu/llm/wrapper.py:48-59]()

---

## Filtering and Configuration

Interceptors can be scoped using `LLMCallFilter` to target specific models, providers, or workflow steps [src/memu/llm/wrapper.py:61-86]().

### LLMCallFilter
| Field | Type | Matching Logic |
|-------|------|----------------|
| `operations` | `set[str]` | Matches `LLMCallContext.operation` (lowercase) |
| `step_ids` | `set[str]` | Matches `LLMCallContext.step_id` |
| `providers` | `set[str]` | Matches `LLMCallContext.provider` (lowercase) |
| `models` | `set[str]` | Matches `LLMCallContext.model` (lowercase) |
| `statuses` | `set[str]` | Matches the final status of the call |

**Sources**: [src/memu/llm/wrapper.py:61-86](), [src/memu/llm/wrapper.py:603-647]()

### Registration API

`MemoryService` provides a high-level API for attaching interceptors:

- `intercept_before_llm_call(fn, ...)`: Runs before the request is sent [src/memu/app/service.py:228-236]().
- `intercept_after_llm_call(fn, ...)`: Runs after a successful response is received [src/memu/app/service.py:238-246]().
- `intercept_on_error_llm_call(fn, ...)`: Runs if the LLM client raises an exception [src/memu/app/service.py:248-256]().

Each registration returns an `LLMInterceptorHandle` which can be used to remove the interceptor via `.dispose()` [src/memu/llm/wrapper.py:115-125]().

**Sources**: [src/memu/app/service.py:228-256](), [src/memu/llm/wrapper.py:115-125]()

---

## LLM Client Wrapping

`MemoryService` lazily initializes LLM clients based on `LLMProfilesConfig` [src/memu/app/service.py:61-64](). When a client is requested for a specific workflow step, it is wrapped with the interceptor logic [src/memu/app/service.py:168-189]().

### Initialization Flow
1. `_get_llm_base_client(profile)`: Retrieves or initializes the raw client (e.g., `OpenAISDKClient`) [src/memu/app/service.py:137-151]().
2. `_wrap_llm_client(...)`: Wraps the raw client in an `LLMClientWrapper` [src/memu/app/service.py:168-189]().
3. The wrapper is injected with the service's `LLMInterceptorRegistry` [src/memu/app/service.py:188]().

**Sources**: [src/memu/app/service.py:137-189](), [src/memu/llm/openai_sdk.py:20-37]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)

</details>



This document provides a high-level overview of the memU Cloud REST API. The API allows external applications to leverage memU's proactive memory framework over HTTP, enabling cross-language integration and remote memory management.

The REST API serves as a gateway to the core `MemoryService` logic, exposing endpoints for the hierarchical memory architecture: **Resources**, **MemoryItems**, and **Categories**.

## API Architecture

The memU Cloud API translates HTTP requests into operations executed by the underlying memory engine. It supports both synchronous management tasks and asynchronous long-running memory processing.

Title: REST API to Code Entity Mapping
```mermaid
graph TD
    subgraph "External Space"
        Client["REST Client / SDK"]
    end

    subgraph "API Gateway Layer"
        Endpoint["FastAPI Routes"]
        Auth["Auth Middleware"]
    end

    subgraph "Code Entity Space"
        MS["MemoryService"]
        CR["CRUDMixin"]
        WR["WorkflowRunner"]
    end

    Client -- "HTTP Request" --> Endpoint
    Endpoint -- "Validate API Key" --> Auth
    Auth -- "Invoke" --> MS
    MS -- "Simple Ops" --> CR
    MS -- "Heavy Tasks" --> WR
```
**Sources:** [readme/README_en.md:106-147](), [readme/README_zh.md:106-147]()

## Core Endpoints Overview

The API is structured around the primary memory lifecycle: ingestion, retrieval, and management.

| Category | Primary Endpoints | Description |
| :--- | :--- | :--- |
| **Ingestion** | `POST /api/v3/memory/memorize` | Triggers the 7-step processing pipeline to extract insights from raw data. |
| **Retrieval** | `POST /retrieve` | Performs hierarchical search (RAG or LLM-based) across stored memories. |
| **Management** | `POST /categories`, `GET /status/{task_id}` | Manages memory organization and tracks asynchronous processing tasks. |

For a complete list of endpoints, request/response schemas, and the async polling pattern, see **[Memory APIs](#5.1)**.

## Authentication and Clients

All requests to the memU Cloud API require authentication via an API key. This ensures secure access to private memory stores and manages resource allocation.

Title: Authentication Flow and SDK Bridging
```mermaid
graph LR
    subgraph "Clients"
        JS["JS SDK"]
        PY["CloudMemoryClient"]
    end

    subgraph "Headers"
        H1["Authorization: Bearer <KEY>"]
        H2["Content-Type: application/json"]
    end

    subgraph "Server Logic"
        Check["API Key Validation"]
        Rate["Rate Limiter"]
    end

    JS --> H1
    PY --> H1
    H1 --> Check
    Check --> Rate
```
**Sources:** [readme/README_en.md:23-25](), [readme/README_ja.md:23-25]()

### SDK Support
While the REST API can be called directly via `curl` or any HTTP library, memU provides official clients to simplify integration:
*   **Python Cloud Client**: A lightweight wrapper for the REST API (distinct from the local `MemoryService`).
*   **JavaScript SDK**: Designed for web-based agents and frontend integrations.

For details on header requirements, rate limits, and SDK usage, see **[Authentication and Headers](#5.2)**.

## Request and Configuration Patterns

The REST API allows for dynamic configuration injection. Unlike the local Python SDK, which is typically configured at initialization, the Cloud API allows you to override behavior (such as `top_k` for retrieval or specific `memory_categories` for extraction) on a per-request basis.

### Memory as a File System
The API reflects the "Memory as File System" philosophy. Endpoints are designed to allow users to navigate from broad **Categories** (Folders) down to specific **MemoryItems** (Files) extracted from raw **Resources** (Mount points).

| File System Concept | API Equivalent | Code Entity |
| :--- | :--- | :--- |
| 📁 Folder | 🏷️ Category | `MemoryCategory` |
| 📄 File | 🧠 Memory Item | `MemoryItem` |
| 📂 Mount Point | 📥 Resource | `Resource` |

**Sources:** [readme/README_en.md:41-57](), [readme/README_zh.md:41-57]()

## Child Pages

Detailed documentation is split into the following sub-sections:

*   **[Memory APIs](#5.1)**: Technical specifications for `memorize`, `retrieve`, and task status endpoints. Includes Pydantic-based request models and example JSON responses.
*   **[Authentication and Headers](#5.2)**: Security protocols, API key management, and guides for using the JavaScript/Python Cloud SDKs.

---

# Page: Memory APIs

# Memory APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [readme/README_en.md](readme/README_en.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_zh.md](readme/README_zh.md)

</details>



## Purpose and Scope

This document provides a complete technical reference for the memory-related REST API endpoints exposed by the memU server (v3). These endpoints enable external systems to interact with memU's core functionality: memorizing resources via asynchronous tasks, retrieving memories using RAG or LLM-based reasoning, and managing memory categories.

For Python SDK usage, see [MemoryService API](). For server deployment, see [Server Deployment]().

---

## API Overview

The Memory APIs (v3) follow an asynchronous pattern for resource-heavy operations like memorization and a synchronous pattern for retrieval and metadata management.

| Endpoint | Method | Type | Purpose |
|----------|--------|------|---------|
| `/api/v3/memory/memorize` | `POST` | Async | Ingest resources (conversations, docs, media) and extract memories. |
| `/status/{task_id}` | `GET` | Sync | Poll the status and result of an asynchronous memorization task. |
| `/api/v3/memory/retrieve` | `POST` | Sync | Query the memory system using RAG or LLM-based retrieval. |
| `/api/v3/memory/categories` | `POST` | Sync | Create or update custom memory categories. |

Sources: [readme/README_en.md:43-51](), [readme/README_en.md:106-147]()

---

## System Entity Mapping

The following diagram bridges the REST API surface to the internal Python class structure and data models.

**API to Code Entity Mapping**
```mermaid
graph LR
    subgraph "REST Layer (memu.server)"
        POST_MEM["POST /memorize"]
        GET_STAT["GET /status/{id}"]
        POST_RET["POST /retrieve"]
    end

    subgraph "Service Layer (memu.app.service)"
        MS["MemoryService (MemUService)"]
        TASK["TaskRunner / WorkflowRunner"]
    end

    subgraph "Logic Mixins (memu.app.mixins)"
        MEM_MIX["MemorizeMixin"]
        RET_MIX["RetrieveMixin"]
        CRUD_MIX["CRUDMixin"]
    end

    subgraph "Data Layer (memu.database)"
        REPO["Repository (Postgres/SQLite)"]
        MODEL_ITEM["MemoryItem"]
        MODEL_CAT["MemoryCategory"]
    end

    POST_MEM --> MS
    POST_RET --> MS
    MS --> MEM_MIX
    MS --> RET_MIX
    MS --> CRUD_MIX
    MEM_MIX --> TASK
    TASK --> REPO
    RET_MIX --> REPO
    REPO --> MODEL_ITEM
    REPO --> MODEL_CAT
```

Sources: [readme/README_en.md:113-147](), [readme/README_en.md:151-154]()

---

## Memorization Workflow (Async Task Pattern)

Because memorization involves multi-step LLM extraction and embedding generation, the v3 API uses an asynchronous polling pattern.

### 1. POST /api/v3/memory/memorize
Initiates the memorization pipeline for a specific resource.

**Request Schema**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `resource_url` | `string` | Yes | Path or URL to the resource (e.g., `conv.json`). |
| `modality` | `string` | Yes | `conversation`, `document`, `image`, `video`, `audio`. |
| `user_id` | `string` | Yes | Scope identifier for multi-tenancy. |
| `config` | `object` | No | Overrides for `MemorizeConfig`. |

**Response (202 Accepted)**
```json
{
  "task_id": "mem-task-abc-123",
  "status": "queued"
}
```

### 2. GET /status/{task_id}
Polls the execution status of the memorization task.

**Response (Processing)**
```json
{
  "task_id": "mem-task-abc-123",
  "status": "running",
  "progress": 0.45,
  "current_step": "extract_items"
}
```

**Response (Completed)**
```json
{
  "task_id": "mem-task-abc-123",
  "status": "completed",
  "result": {
    "resource_id": "res_uuid_001",
    "items_extracted": 5,
    "categories_updated": ["preferences", "skills"]
  }
}
```

Sources: [readme/README_en.md:106-147](), [readme/README_en.md:41-51]()

---

## Retrieval API

### POST /api/v3/memory/retrieve
Queries memories using either standard Vector RAG or LLM-based reasoning.

**Request Body**
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `query` | `string` | (Required) | The natural language query. |
| `user_id` | `string` | (Required) | User scope. |
| `method` | `string` | `rag` | `rag` (fast) or `llm` (deep reasoning). |
| `top_k` | `integer` | `5` | Number of items to return. |

**Response Example**
```json
{
  "items": [
    {
      "content": "User prefers dark mode in IDEs.",
      "memory_type": "profile",
      "score": 0.92
    }
  ],
  "is_sufficient": true,
  "retrieval_method": "rag"
}
```

Sources: [readme/README_en.md:41-51](), [readme/README_en.md:126-131]()

---

## Implementation Data Flow

The following diagram illustrates how a `memorize` request moves through the system from the API endpoint to persistent storage.

**Memorize Implementation Flow**
```mermaid
sequenceDiagram
    participant API as "POST /memorize"
    participant MS as "MemoryService"
    participant WR as "WorkflowRunner"
    participant LLM as "LLM (OpenAI/Grok)"
    participant DB as "Database (SQLAlchemy)"

    API->>MS: memorize(resource)
    MS->>WR: run_steps("memorize_pipeline")
    Note right of WR: Step 1: Ingest
    Note right of WR: Step 2: Preprocess
    WR->>LLM: Step 3: Extract MemoryItems (XML)
    LLM-->>WR: Parsed Memory Items
    WR->>LLM: Step 4: Categorize & Summarize
    WR->>DB: Step 5: Persist Resource & Items
    DB-->>MS: Success
    MS-->>API: Task ID / Result
```

Sources: [readme/README_en.md:106-147](), [readme/README_en.md:43-51]()

---

## Memory Categories API

### POST /api/v3/memory/categories
Allows users to define custom "folders" in the memory file system abstraction.

**Request Body**
| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique slug (e.g., `travel_plans`). |
| `title` | `string` | Display name. |
| `description` | `string` | Context for the LLM to know what belongs here. |
| `user_id` | `string` | Scope identifier. |

**Response**
```json
{
  "id": "travel_plans",
  "status": "created"
}
```

Sources: [readme/README_en.md:41-51](), [readme/README_en.md:58-72]()

---

## Error Handling

The API uses standard HTTP status codes with a structured JSON error body.

| Status | Code | Description |
|--------|------|-------------|
| `400` | `INVALID_PARAMS` | Missing `user_id` or unsupported `modality`. |
| `401` | `UNAUTHORIZED` | Invalid API Key. |
| `404` | `NOT_FOUND` | `task_id` or `category_id` does not exist. |
| `500` | `INTERNAL_ERROR` | LLM provider timeout or Database connection failure. |

**Error Body Example**
```json
{
  "error": {
    "code": "LLM_TIMEOUT",
    "message": "The upstream LLM provider failed to respond in time."
  }
}
```

Sources: [readme/README_en.md:24-25](), [readme/README_en.md:92]()

---

# Page: Authentication and Headers

# Authentication and Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the authentication mechanisms and HTTP headers required to interact with the memU Cloud API (`https://api.memu.so`). It covers API key authentication, required and optional headers, and common authentication-related error scenarios. This guide is applicable to developers using the REST API directly or via the Python and JavaScript SDKs.

For details on specific API endpoints and request/response formats, see [Memory APIs](5.1). For information on environment variables and configuration when self-hosting memU-server, see [Environment Variables](6.2).

---

## Authentication Method

The memU Cloud API uses **Bearer token authentication** via the HTTP `Authorization` header. All API requests must include a valid API key obtained from the memU Cloud platform.

### Obtaining an API Key

1. Sign up for a memU Cloud account at [memu.so](https://memu.so)
2. Navigate to your account settings or API key management page.
3. Generate a new API key for your application.
4. Store the API key securely (it will not be shown again after generation).

### Authentication Flow

The following diagram illustrates the interaction between the client and the memU Cloud infrastructure during an authenticated request.

**Authentication Sequence Diagram**
```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "api.memu.so (Gateway)"
    participant Auth as "Auth Service"
    participant Resource as "Resource Handler"
    
    Client->>API: "POST /api/v3/memory/memorize"<br/>"Authorization: Bearer <API_KEY>"
    API->>Auth: "Validate API Key"
    
    alt Valid API Key
        Auth-->>API: "Authenticated (user_id, scopes)"
        API->>Resource: "Process Request"
        Resource-->>API: "Response Data"
        API-->>Client: "200 OK + Data"
    else Invalid/Missing API Key
        Auth-->>API: "Authentication Failed"
        API-->>Client: "401 Unauthorized"
    else Rate Limit Exceeded
        Auth-->>API: "Rate Limit Exceeded"
        API-->>Client: "429 Too Many Requests"
    end
```

**Sources:** [README.md:257-270]()

---

## Required Headers

All requests to the memU Cloud API must include the following headers:

| Header Name | Value Format | Description | Example |
|-------------|--------------|-------------|---------|
| `Authorization` | `Bearer <API_KEY>` | Authentication token for API access | `Bearer sk-memu-1234567890abcdef` |
| `Content-Type` | `application/json` | Request body format (for POST requests) | `application/json` |

### Example Request

```bash
curl -X POST https://api.memu.so/api/v3/memory/memorize \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "resource_url": "https://example.com/conversation.json",
    "modality": "conversation"
  }'
```

**Sources:** [README.md:257-270]()

---

## Optional Headers

The following headers are optional but may be used to enhance functionality or debugging:

| Header Name | Value Format | Description | Example |
|-------------|--------------|-------------|---------|
| `X-Request-ID` | UUID or string | Client-generated unique identifier for request tracing | `550e8400-e29b-41d4-a716-446655440000` |
| `User-Agent` | String | Client application identifier | `memU-Python-SDK/1.0.0` |
| `Accept` | MIME type | Preferred response format (defaults to `application/json`) | `application/json` |

### Request Tracing Architecture

The `X-Request-ID` is propagated through internal services to allow for distributed tracing.

**Request ID Propagation**
```mermaid
graph LR
    Client["Client Application"]
    API["api.memu.so<br/>API Gateway"]
    Server["memU-server<br/>Processing Service"]
    
    Client -->|"POST /api/v3/memory/memorize<br/>X-Request-ID: req-123"| API
    API -->|"Forward with X-Request-ID"| Server
    Server -->|"Response with X-Request-ID"| API
    API -->|"Response with X-Request-ID"| Client
```

**Sources:** [README.md:257-270]()

---

## API Key Scopes and Permissions

memU Cloud API keys can have different permission scopes that control access to specific operations. Scopes are enforced at the gateway level.

| Scope | Operations Allowed | Use Case |
|-------|-------------------|----------|
| `memory:write` | `POST /api/v3/memory/memorize` | Ingest new memories |
| `memory:read` | `POST /api/v3/memory/retrieve`<br/>`POST /api/v3/memory/categories` | Query existing memories |
| `memory:admin` | All CRUD operations + clear memory | Full memory management |

**Sources:** [README.md:257-270]()

---

## Rate Limiting

The memU Cloud API enforces rate limits to ensure fair usage and system stability. Rate limits are applied per API key.

### Rate Limit Tiers

| Tier | Requests per Minute | Requests per Day | Concurrent Requests |
|------|---------------------|------------------|---------------------|
| Free | 60 | 1,000 | 5 |
| Pro | 600 | 50,000 | 20 |
| Enterprise | Custom | Custom | Custom |

### Rate Limit Headers

Every API response includes headers indicating your current rate limit status:

| Header Name | Description | Example |
|-------------|-------------|---------|
| `X-RateLimit-Limit` | Maximum requests allowed in the current window | `60` |
| `X-RateLimit-Remaining` | Requests remaining in the current window | `45` |
| `X-RateLimit-Reset` | Unix timestamp when the rate limit resets | `1704067200` |
| `Retry-After` | Seconds to wait before retrying (only on 429 errors) | `30` |

**Sources:** [README.md:257-270]()

---

## Authentication Error Responses

### Error Decision Logic

The following diagram represents the logic used by the API gateway to validate incoming requests.

**Auth Validation Logic**
```mermaid
graph TB
    Request["API Request"]
    
    Request --> CheckAuth{"Authorization<br/>Header Present?"}
    CheckAuth -->|No| E401_Missing["401 Unauthorized<br/>missing_credentials"]
    CheckAuth -->|Yes| CheckFormat{"Bearer Token<br/>Format Valid?"}
    
    CheckFormat -->|No| E401_Invalid["401 Unauthorized<br/>invalid_token_format"]
    CheckFormat -->|Yes| CheckKey{"API Key<br/>Valid?"}
    
    CheckKey -->|No| E401_Auth["401 Unauthorized<br/>invalid_api_key"]
    CheckKey -->|Yes| CheckScope{"Has Required<br/>Scope?"}
    
    CheckScope -->|No| E403["403 Forbidden<br/>insufficient_scope"]
    CheckScope -->|Yes| CheckRate{"Within Rate<br/>Limit?"}
    
    CheckRate -->|No| E429["429 Too Many Requests<br/>rate_limit_exceeded"]
    CheckRate -->|Yes| Success["200 OK<br/>Process Request"]
```

**Sources:** [README.md:257-270]()

---

## Integration Examples

### Python SDK Configuration

In the Python SDK, authentication is typically handled by setting environment variables or passing a configuration object. For the Cloud API, ensure your `LLMConfig` or environment is set up correctly.

```python
import os
from memu import MemoryService

# The SDK looks for MEMU_API_KEY by default
os.environ["MEMU_API_KEY"] = "sk-memu-..."

# Or configure via MemoryService initialization
# Note: Local storage (SQLite/InMemory) does not require an API key for auth, 
# but Cloud API interactions do.
```

### JavaScript/TypeScript Client

When using the memU Cloud API from a JavaScript environment, the `Authorization` header must be manually or automatically injected into the fetch request.

```javascript
const API_KEY = process.env.MEMU_API_KEY;

async function callMemuCloud(endpoint, data) {
    const response = await fetch(`https://api.memu.so/api/v3/memory/${endpoint}`, {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${API_KEY}`,
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });
    return response.json();
}
```

**Sources:** [tests/test_inmemory.py:8-36](), [README.md:257-270]()

---

## Security Best Practices

### API Key Management

1. **Never hardcode API keys** in source code or commit them to version control. Use `.gitignore` to exclude environment files like `.env` or `secrets.txt` [.gitignore:124-126](), [.gitignore:209-212]().
2. **Use environment variables** to store API keys.
3. **Rotate keys regularly** (recommended: every 90 days for production systems).
4. **Revoke compromised keys immediately** through the memU Cloud dashboard.

### Request Security

- Always use **HTTPS** (TLS 1.2 or higher) for API requests.
- Implement **exponential backoff** when encountering `429 Too Many Requests` or transient `5xx` errors.
- For local testing and development, you can use the `InMemory` or `SQLite` backends which do not require cloud authentication [tests/test_inmemory.py:8-36]().

**Sources:** [README.md:257-270](), [.gitignore:124-126](), [.gitignore:209-212]()

---

## Troubleshooting Authentication Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Missing Header** | `401 Unauthorized` | Include `Authorization: Bearer YOUR_API_KEY` |
| **Invalid Format** | `401 Unauthorized` | Ensure key starts with `sk-memu-` and has no whitespace |
| **Expired Key** | `401 Unauthorized` | Regenerate key from the dashboard |
| **Insufficient Scope** | `403 Forbidden` | Verify your key has `memory:write` or `memory:read` as needed |
| **Rate Limit** | `429 Too Many Requests` | Reduce request frequency or upgrade tier |

**Sources:** [README.md:257-270]()

---

# Page: Server Deployment

# Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides an overview of deploying MemU as a server application in production environments. It covers the deployment architecture, available deployment modes (development vs production), and the configuration system that controls runtime behavior.

For detailed CLI command reference, see [memu-server CLI](#6.1). For environment variables and production configuration specifics, see [Environment Variables](#6.2). For step-by-step PostgreSQL setup instructions, see [Self-Hosting Guide](#6.3).

---

## Deployment Architecture

MemU provides a command-line server entry point that initializes the `MemoryService` with production-appropriate settings. The server can run in multiple modes depending on the storage backend and configuration provided.

### Server Entry Point Diagram

```mermaid
graph TB
    CLI["memu-server CLI<br/>(pyproject.toml:80)"]
    MAIN["memu.server.cli:main()"]
    ENV["Environment Variables<br/>MEMU_* prefix"]
    CONFIG["Configuration Loading<br/>LLMProfilesConfig<br/>DatabaseConfig<br/>MemorizeConfig<br/>RetrieveConfig<br/>UserConfig<br/>BlobConfig"]
    SERVICE["MemoryService"]
    API["REST API Endpoints<br/>/memorize<br/>/retrieve<br/>/crud"]
    
    CLI --> MAIN
    ENV --> CONFIG
    CONFIG --> SERVICE
    MAIN --> SERVICE
    SERVICE --> API
    
    subgraph "Configuration Models"
        LLMCONF["LLMProfilesConfig"]
        DBCONF["DatabaseConfig"]
        MEMCONF["MemorizeConfig"]
        RETCONF["RetrieveConfig"]
        USERCONF["UserConfig"]
        BLOBCONF["BlobConfig"]
    end
    
    CONFIG --> LLMCONF
    CONFIG --> DBCONF
    CONFIG --> MEMCONF
    CONFIG --> RETCONF
    CONFIG --> USERCONF
    CONFIG --> BLOBCONF
```

**Sources:** [pyproject.toml:80]()

---

## Deployment Modes

MemU supports two primary deployment modes, controlled by the `DatabaseConfig` settings. The deployment mode is determined by the `metadata_store.provider` field.

| Mode | Metadata Store | Vector Index | Use Case | Persistence |
|------|---------------|--------------|----------|-------------|
| **Development** | `inmemory` | `bruteforce` | Local testing, development | No (transient) |
| **Production** | `postgres` | `pgvector` | Production deployments | Yes (PostgreSQL) |

The `vector_index` configuration automatically follows the metadata store unless explicitly overridden. When `metadata_store.provider="postgres"`, the system defaults to `vector_index.provider="pgvector"` using the same DSN.

**Sources:** [pyproject.toml:70]()

---

## Storage Backend Selection

The `MemoryService` uses a factory pattern to instantiate the appropriate storage backend based on configuration. This is critical for moving from a local SQLite or In-Memory setup to a robust PostgreSQL production environment.

```mermaid
graph TB
    SERVICE["MemoryService.__init__"]
    FACTORY["build_database()"]
    DBCONFIG["DatabaseConfig"]
    
    SERVICE --> FACTORY
    DBCONFIG --> FACTORY
    
    FACTORY --> INMEM["InMemoryDatabase<br/>+ InMemoryState<br/>+ Repositories"]
    FACTORY --> POSTGRES["PostgresDatabase<br/>+ SQLAlchemy Session<br/>+ pgvector"]
    
    INMEM --> DICT["Dict-based Storage<br/>No persistence"]
    POSTGRES --> PG["PostgreSQL<br/>+ Alembic migrations<br/>+ Vector search"]
```

Production deployments typically require the `postgres` optional dependency group to be installed: `pip install memu-py[postgres]`.

**Sources:** [pyproject.toml:70]()

---

## Configuration System

MemU's configuration system uses Pydantic models for type-safe configuration with validation. All configuration is injected at `MemoryService` initialization.

### Configuration Flow Diagram

```mermaid
graph LR
    INIT["MemoryService.__init__"]
    
    subgraph "Core Configuration Objects"
        LLMPROF["llm_profiles<br/>LLMProfilesConfig"]
        DBCFG["database_config<br/>DatabaseConfig"]
        BLOBCFG["blob_config<br/>BlobConfig"]
        MEMCFG["memorize_config<br/>MemorizeConfig"]
        RETCFG["retrieve_config<br/>RetrieveConfig"]
        USRCFG["user_config<br/>UserConfig"]
    end
    
    subgraph "Initialized Components"
        LLMCLIENT["LLM Client Cache"]
        DB["Database Instance"]
        FS["Blob Storage"]
        PIPES["PipelineManager"]
    end
    
    INIT --> LLMPROF
    INIT --> DBCFG
    INIT --> BLOBCFG
    INIT --> MEMCFG
    INIT --> RETCFG
    INIT --> USRCFG
    
    LLMPROF --> LLMCLIENT
    DBCFG --> DB
    BLOBCFG --> FS
    MEMCFG --> PIPES
    RETCFG --> PIPES
    USRCFG --> DB
```

Each configuration parameter can be passed as a typed Pydantic model instance, a dictionary (validated at runtime), or `None` (uses default values).

---

## Multi-Tenancy Support

MemU supports multi-tenancy through the `UserConfig` system, which defines a user scope model that is merged into all entity tables (Resource, MemoryItem, MemoryCategory).

### Multi-Tenancy Isolation Diagram

```mermaid
graph TB
    USERCONFIG["UserConfig"]
    USERMODEL["User Scope Model<br/>(e.g. user_id)"]
    DATABASE["Database Initialization"]
    
    USERCONFIG --> USERMODEL
    USERMODEL --> DATABASE
    
    subgraph "Dynamic Model Generation"
        RESOURCE["Resource Table<br/>+ scope fields"]
        ITEM["MemoryItem Table<br/>+ scope fields"]
        CATEGORY["MemoryCategory Table<br/>+ scope fields"]
    end
    
    DATABASE --> RESOURCE
    DATABASE --> ITEM
    DATABASE --> CATEGORY
    
    subgraph "Unique Indexes"
        IDX1["(user_id, resource_id)"]
        IDX2["(user_id, item_id)"]
        IDX3["(user_id, category_name)"]
    end
    
    RESOURCE --> IDX1
    ITEM --> IDX2
    CATEGORY --> IDX3
```

This ensures that data is isolated by the fields defined in the `UserConfig` model, such as `user_id` or `tenant_id`.

---

## Dependencies and Requirements

### Python Dependencies

MemU requires Python 3.13+ and includes several production dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic` | >=2.12.4 | Configuration models and validation |
| `sqlmodel` | >=0.0.27 | ORM and SQL integration |
| `alembic` | >=1.14.0 | Database migrations |
| `openai` | >=2.8.0 | Default LLM SDK client |
| `httpx` | >=0.28.1 | HTTP client backend for custom LLMs |

### Build System

MemU uses Maturin for building Rust+Python hybrid packages. Performance-critical components are implemented in Rust and exposed via the `memu._core` module.

```toml
[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"
```

**Sources:** [pyproject.toml:10-41]()

---

## Next Steps

- **[memu-server CLI](#6.1)** — Document the memu-server command-line interface and its options.
- **[Environment Variables](#6.2)** — List all supported environment variables for configuration and secrets management.
- **[Self-Hosting Guide](#6.3)** — Step-by-step guide for self-hosting memU with PostgreSQL and vector search.

**Sources:** [pyproject.toml:1-81](), [CHANGELOG.md:1-70]()

---

# Page: memu-server CLI

# memu-server CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The `memu-server` command-line interface (CLI) provides a standalone entry point to run the MemU framework as a persistent server process. It handles the initialization of the `MemoryService`, configuration of LLM backends, and starts the HTTP server to expose REST API endpoints for memory operations.

The CLI is registered as a Python console script via `pyproject.toml` [pyproject.toml:79-80](), pointing to the `main` function in `memu.server.cli`.

**Sources:** [pyproject.toml:79-80]()

---

## Installation and Entry Point

The CLI is included with the `memu-py` package. It requires Python 3.13 or higher [pyproject.toml:10-10]().

### Entry Point Definition
The `memu-server` command is mapped to the code as follows:

| Component | Value | Source |
| :--- | :--- | :--- |
| **Command Name** | `memu-server` | [pyproject.toml:80-80]() |
| **Module Path** | `memu.server.cli` | [pyproject.toml:80-80]() |
| **Function** | `main` | [pyproject.toml:80-80]() |

### Core Dependencies
The server relies on several key libraries defined in the project dependencies:
- **Pydantic**: For configuration validation [pyproject.toml:25-25]().
- **SQLModel/Alembic**: For database schema management and migrations [pyproject.toml:26-27]().
- **OpenAI/Httpx**: For LLM and embedding service communication [pyproject.toml:22-24]().

**Sources:** [pyproject.toml:10-27](), [pyproject.toml:79-80]()

---

## CLI Architecture

The CLI acts as the "Composition Root" for the server deployment, bridging user input (arguments/env) to the internal `MemoryService`.

### Natural Language to Code Entity Mapping

This diagram illustrates how CLI-level concepts map to specific code entities within the `memu` package.

Title: CLI to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'memu-server --chat-model gpt-4'"]
        EnvVar["'OPENAI_API_KEY=sk-...'"]
    end

    subgraph "Code Entity Space"
        CLI_Main["memu.server.cli:main"]
        LLM_Cfg["memu.llm.config:LLMConfig"]
        MS_Class["memu.app.service:MemoryService"]
        DB_Cfg["memu.database.config:DatabaseConfig"]
        Pipe_Mgr["memu.workflow.manager:PipelineManager"]
    end

    UserCmd -->|"Invokes"| CLI_Main
    EnvVar -->|"Parsed into"| LLM_Cfg
    CLI_Main -->|"Initializes"| MS_Class
    LLM_Cfg -->|"Injected into"| MS_Class
    DB_Cfg -->|"Injected into"| MS_Class
    MS_Class -->|"Uses"| Pipe_Mgr
```

**Sources:** [pyproject.toml:79-80](), [CHANGELOG.md:16-16]()

---

## Server Startup Data Flow

When `memu-server` is executed, it follows a structured initialization sequence to prepare the memory environment.

Title: Server Startup and Data Flow
```mermaid
sequenceDiagram
    participant OS as Operating System
    participant CLI as memu.server.cli:main
    participant CFG as Pydantic Models (LLMConfig/DatabaseConfig)
    participant MS as MemoryService (src/memu/app/service.py)
    participant DB as Database Layer (Alembic/SQLModel)

    OS->>CLI: Execute memu-server
    CLI->>CLI: Parse Arguments & Environment
    CLI->>CFG: Instantiate Config Models
    CFG-->>CLI: Validated Configuration
    CLI->>DB: Run Migrations (Alembic)
    Note over DB: [CHANGELOG.md:8-8] Fixes interpolation
    CLI->>MS: Initialize MemoryService(config)
    MS->>MS: Register Pipelines (WorkflowRunner)
    CLI->>OS: Start HTTP Server (Listen on Port)
```

**Sources:** [pyproject.toml:79-80](), [CHANGELOG.md:8-8]()

---

## Command Reference and Options

The CLI translates command-line flags into the framework's configuration models.

### Configuration Model Mapping

| CLI Flag Category | Target Code Entity | Description |
| :--- | :--- | :--- |
| **LLM Settings** | `LLMConfig` | Sets `provider`, `chat_model`, and `embed_model`. Supports `openai`, `grok`, `openrouter`, and `lazyllm` backends [CHANGELOG.md:65-68](). |
| **Network/Proxy** | `LLMConfig` | Configures HTTP proxy support for LLM and embedding clients [CHANGELOG.md:16-16](). |
| **Database** | `DatabaseConfig` | Configures the storage backend (SQLite, PostgreSQL, or InMemory). |
| **Memory Logic** | `MemorizeConfig` | Defines categories and salience-aware reinforcement settings [CHANGELOG.md:37-37](). |

### Backend Support
The CLI allows selecting various LLM backends recently integrated into the framework:
- **Grok (xAI)**: [CHANGELOG.md:67-67]()
- **OpenRouter**: [CHANGELOG.md:68-68]()
- **LazyLLM**: [CHANGELOG.md:65-65]()

**Sources:** [CHANGELOG.md:16-16](), [CHANGELOG.md:37-37](), [CHANGELOG.md:65-68]()

---

## Server Features and Lifecycle

### Database Migrations
The CLI ensures the database schema is up-to-date before the server starts. It utilizes Alembic for migrations. A recent fix in version 1.5.1 addressed interpolation issues in the Alembic URL [CHANGELOG.md:8-8]().

### Proactive Capabilities
Once the server is running via the CLI, it supports proactive memory features, including:
- **Salience-aware memory**: Tracking reinforcement of memory items [CHANGELOG.md:37-37]().
- **Tool Memory**: Specialized tracking for agent tool call results and statistics [CHANGELOG.md:38-38]().
- **Inline References**: Support for memory item references within category summaries [CHANGELOG.md:36-36]().

**Sources:** [CHANGELOG.md:8-8](), [CHANGELOG.md:36-38]()

---

## Troubleshooting

Common issues when running the CLI:

1. **Database Connection**: Ensure the database URL is correctly formatted. Version 1.5.1 fixed an Alembic interpolation bug [CHANGELOG.md:8-8]().
2. **Proxy Issues**: If the server cannot reach LLM providers, check proxy settings. HTTP proxy support was added in version 1.5.0 [CHANGELOG.md:16-16]().
3. **Python Version**: The CLI requires Python 3.13+ [pyproject.toml:10-10]().
4. **Missing Dependencies**: If using PostgreSQL, ensure the `postgres` optional dependency is installed (`pip install "memu-py[postgres]"`) [pyproject.toml:70-70]().

**Sources:** [pyproject.toml:10-10](), [pyproject.toml:70-70](), [CHANGELOG.md:8-16]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)

</details>



This section provides in-depth technical documentation for developers who need to understand MemU's internal architecture, customize behavior beyond configuration, or contribute to the codebase. It covers the implementation details of memory processing, retrieval algorithms, storage abstraction, and extension mechanisms.

**Scope**: This document introduces the structure of advanced topics and maps high-level system concepts to concrete code entities. For detailed walkthroughs of specific subsystems, see the child pages: [Memory Processing Pipeline](#7.1), [Retrieval Pipeline](#7.2), [Query Rewriting and Intent Prediction](#7.3), [LLM Prompts System](#7.4), [Embedding and Vector Search](#7.5), [Storage Layer Architecture](#7.6), and [LLM Interception System](#7.7).

**Prerequisites**: Familiarity with [Core Concepts](#2) and [Configuration Basics](#3.3) is recommended. For API-level usage, see [MemoryService API](#4.1).

---

## Navigating Advanced Topics

The advanced topics are organized by system layer and concern:

| Section | Focus | Key Use Cases |
|---------|-------|---------------|
| [Memory Processing Pipeline](#7.1) | Memory Processing Pipeline | Understanding ingestion flow, adding custom preprocessing |
| [Retrieval Pipeline](#7.2) | Retrieval Pipeline | Optimizing search strategy, debugging recall behavior |
| [Query Rewriting and Intent Prediction](#7.3) | Query Rewriting | Improving context resolution, customizing rewrite logic |
| [LLM Prompts System](#7.4) | LLM Prompts System | Overriding extraction/summary prompts, fine-tuning output |
| [Embedding and Vector Search](#7.5) | Embedding & Vector Search | Integrating custom embedders, performance tuning |
| [Storage Layer Architecture](#7.6) | Storage Layer | Multi-tenancy setup, custom backends, migration strategies |
| [LLM Interception System](#7.7) | LLM Interception | Monitoring, logging, request modification, error handling |
| [Tool Memory and Statistics](#7.8) | Tool Memory | Tracking tool performance and success rates |
| [Framework Integrations](#7.9) | Framework Integrations | Connecting to LangGraph or OpenAI SDKs |

---

## Pipeline Architecture Overview

MemU implements memory operations as composable workflows consisting of discrete steps. Each workflow is defined by a list of `WorkflowStep` objects that declare their data dependencies, capabilities, and handler functions.

### Workflow System Structure

```mermaid
graph TB
    subgraph "Workflow_Definition"
        WS1["WorkflowStep<br/>step_id='ingest_resource'<br/>role='ingest'<br/>handler=_memorize_ingest_resource"]
        WS2["WorkflowStep<br/>step_id='preprocess_multimodal'<br/>role='preprocess'"]
        WS3["WorkflowStep<br/>step_id='extract_items'<br/>role='extract'"]
        WS4["WorkflowStep<br/>More steps..."]
    end
    
    subgraph "Workflow_Execution"
        STATE["WorkflowState<br/>TypeAlias for dict[str, Any]<br/>Shared mutable state"]
        RUNNER["WorkflowRunner.run()<br/>PipelineManager.build()<br/>Returns: WorkflowState"]
    end
    
    subgraph "Step_Handlers"
        INGEST["MemorizeMixin._memorize_ingest_resource<br/>src/memu/app/memorize.py"]
        PREPROC["MemorizeMixin._memorize_preprocess_multimodal<br/>src/memu/app/memorize.py"]
        EXTRACT["MemorizeMixin._memorize_extract_items<br/>src/memu/app/memorize.py"]
    end
    
    WS1 --> RUNNER
    WS2 --> RUNNER
    WS3 --> RUNNER
    WS4 --> RUNNER
    
    RUNNER --> STATE
    STATE --> INGEST
    STATE --> PREPROC
    STATE --> EXTRACT
    
    INGEST -.updates.-> STATE
    PREPROC -.updates.-> STATE
    EXTRACT -.updates.-> STATE
```

**Key Concepts**:
- **WorkflowStep**: Immutable dataclass defined in `src/memu/workflow/step.py` with fields: `step_id`, `role`, `handler`, `requires`, `produces`, `capabilities`, `config`.
- **WorkflowState**: Type alias for `dict[str, Any]` passed through pipeline, accumulating data as steps execute.
- **Handler Functions**: Async methods that transform and return updated state.
- **PipelineManager**: Manages registered pipelines via `_pipelines` attribute in `MemoryService`, initialized in `_register_pipelines()` at [src/memu/app/service.py:91-95]().
- **Capabilities**: Set of strings like `{"llm", "vector", "db", "io", "vision"}` validated against `available_capabilities` at [src/memu/app/service.py:92-94]().

**Sources**: [src/memu/app/service.py:89-95](), [src/memu/workflow/step.py:1-40](), [docs/adr/0001-workflow-pipeline-architecture.md:1-21]()

---

## Code Organization: Mapping Concepts to Entities

This diagram maps high-level system components to their implementing classes and modules:

```mermaid
graph TB
    subgraph "Public_API"
        MS["MemoryService<br/>src/memu/app/service.py:49"]
        MEMORIZE_API["memorize()<br/>MemorizeMixin"]
        RETRIEVE_API["retrieve()<br/>RetrieveMixin"]
    end
    
    subgraph "Mixin_Implementations"
        MM["MemorizeMixin<br/>src/memu/app/memorize.py"]
        RM["RetrieveMixin<br/>src/memu/app/retrieve.py"]
        CM["CRUDMixin<br/>src/memu/app/crud.py"]
    end
    
    subgraph "Workflow_Management"
        PM["PipelineManager<br/>src/memu/workflow/pipeline.py"]
        WR["WorkflowRunner<br/>src/memu/workflow/runner.py"]
    end
    
    subgraph "Storage_Layer"
        DB_IF["Database (Protocol)<br/>src/memu/database/interfaces.py"]
        DB_FACTORY["build_database()<br/>src/memu/database/factory.py"]
        INMEM["InMemoryStore<br/>src/memu/database/inmemory/repo.py"]
        PG["PostgresStore<br/>src/memu/database/postgres/postgres.py"]
    end
    
    subgraph "LLM_Layer"
        LW["LLMClientWrapper<br/>src/memu/llm/wrapper.py"]
        LC["HTTPLLMClient<br/>src/memu/llm/http_client.py"]
    end
    
    MS --> MM
    MS --> RM
    MS --> CM
    MS --> PM
    MS --> WR
    
    MEMORIZE_API --> MM
    RETRIEVE_API --> RM
    
    MS -.creates.-> DB_FACTORY
    DB_FACTORY --> INMEM
    DB_FACTORY --> PG
    
    MM -.uses.-> DB_IF
    RM -.uses.-> DB_IF
    
    MS -.initializes.-> LW
    LW -.wraps.-> LC
```

**Key Relationships**:
- `MemoryService` at [src/memu/app/service.py:49]() uses multiple inheritance: `class MemoryService(MemorizeMixin, RetrieveMixin, CRUDMixin)`.
- **Storage Abstraction**: Storage is abstracted through a `Database` protocol with four repositories: `ResourceRepo`, `MemoryItemRepo`, `MemoryCategoryRepo`, and `CategoryItemRepo` [docs/architecture.md:113-121]().
- **Backend Selection**: `build_database()` selects the backend based on `database_config.metadata_store.provider` [docs/architecture.md:122-130]().
- **LLM Client Wrapper**: `LLMClientWrapper` provides interception hooks and usage tracking [src/memu/app/service.py:27-32]().

**Sources**: [src/memu/app/service.py:49-95](), [docs/architecture.md:32-51](), [docs/adr/0002-pluggable-storage-and-vector-strategy.md:1-28]()

---

## Memorize Pipeline: Step-by-Step Code Flow

The memorize workflow consists of seven steps defined in the `memorize` pipeline:

1.  **ingest_resource**: Fetches local/remote resources into the blob store via `LocalFS`.
2.  **preprocess_multimodal**: Modality-specific preprocessing (e.g., conversation segmentation or vision API for images).
3.  **extract_items**: LLM extraction into structured memory entries based on memory types.
4.  **dedupe_merge**: Placeholder stage for future deduplication logic.
5.  **categorize_items**: Persists resources, items, and relations; generates embeddings.
6.  **persist_index**: Updates category summaries and item references.
7.  **build_response**: Returns the final structured response.

**Sources**: [docs/architecture.md:73-86](), [src/memu/app/service.py:70-72]()

---

## Retrieval Pipeline: Dual-Method Architecture

MemU implements two distinct retrieval workflows, selected by configuration:

- **retrieve_rag**: Fast, embedding-driven ranking using vector similarity.
- **retrieve_llm**: Deep, LLM-driven ranking for complex semantic queries.

Both pipelines follow a staged pattern:
1.  **Route Intention**: Optional query rewriting and intent prediction.
2.  **Category Recall**: Fetching relevant memory categories.
3.  **Item Recall**: Fetching specific memory items (with optional salience ranking in RAG mode).
4.  **Resource Recall**: Fetching original source artifacts.
5.  **Sufficiency Checks**: Each stage can stop early if the LLM decides the gathered context is sufficient.

**Sources**: [docs/architecture.md:87-110](), [src/memu/app/settings.py:175-202]()

---

## Storage Layer: Architecture and Scope

MemU uses a repository-based storage abstraction behind a `Database` protocol.

- **Multi-Tenancy**: `UserConfig.model` is merged into record models so scope fields (like `user_id`) become first-class columns [docs/architecture.md:132-136]().
- **Vector Strategy**: 
    - `inmemory` and `sqlite` use brute-force cosine search.
    - `postgres` uses `pgvector` distance queries when enabled [docs/adr/0002-pluggable-storage-and-vector-strategy.md:20-28]().
- **Migrations**: For Postgres, the system runs migration bootstrap and attempts to enable the `vector` extension [docs/architecture.md:129-130]().

**Sources**: [docs/adr/0003-user-scope-in-data-model.md:1-18](), [src/memu/app/service.py:77-80](), [src/memu/database/postgres/__init__.py:10-33]()

---

## LLM Prompts System: Customization Architecture

The prompt system is modular, allowing overrides for specific memory types or categories.

- **Prompt Blocks**: Prompts are composed of blocks (`PromptBlock`) with ordinals to control ordering [src/memu/app/settings.py:38-42]().
- **Memory Types**: Default prompts are provided for `profile`, `event`, `skill`, `tool`, `behavior`, and `knowledge` [src/memu/app/settings.py:12-18]().
- **Category Summaries**: Categories use a summary prompt to condense multiple items into a single narrative [src/memu/app/settings.py:6-11]().

**Sources**: [src/memu/app/settings.py:38-64](), [src/memu/app/settings.py:74-89]()

---

## Next Steps

For detailed implementations of each subsystem:

- **Memory Processing Details**: See [Memory Processing Pipeline](#7.1).
- **Retrieval Algorithms**: See [Retrieval Pipeline](#7.2).
- **Query Optimization**: See [Query Rewriting and Intent Prediction](#7.3).
- **Prompt Engineering**: See [LLM Prompts System](#7.4).
- **Vector Search Tuning**: See [Embedding and Vector Search](#7.5).
- **Database Architecture**: See [Storage Layer Architecture](#7.6).
- **Observability**: See [LLM Interception System](#7.7).
- **Specialized Memory**: See [Tool Memory and Statistics](#7.8).
- **Integrations**: See [Framework Integrations](#7.9).

---

# Page: Memory Processing Pipeline

# Memory Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)

</details>



This document provides a detailed walkthrough of memU's memory processing pipeline (the `memorize` workflow). It explains how raw multimodal resources are transformed into structured, categorized memory items through a 7-step sequential workflow orchestrated by the `WorkflowRunner`.

The memory processing pipeline is the core ingestion mechanism in memU. It takes raw resources (conversations, documents, images, videos, audio) and produces structured `MemoryItem` records organized into `MemoryCategory` groups with updated summaries. The pipeline is implemented in the `MemorizeMixin` class and registered via the `PipelineManager`.

## Pipeline Overview

The memory processing pipeline is defined in `MemorizeMixin._build_memorize_workflow()` [src/memu/app/memorize.py:97-166]() and executed via `MemoryService.memorize()` [src/memu/app/memorize.py:65-95](). It operates as a sequential workflow where each `WorkflowStep` processes state data and passes results to the next step.

### High-Level Pipeline Flow

**Pipeline Entry Point: `MemoryService.memorize()`**

```mermaid
graph TD
    ClientCall["Client calls<br/>MemoryService.memorize()"]
    ValidateInput["Validate inputs:<br/>resource_url, modality, user"]
    EnsureCategories["Ensure categories initialized<br/>_ensure_categories_ready()"]
    BuildState["Build initial WorkflowState<br/>with memory_types, categories"]
    
    RunWorkflow["Execute workflow:<br/>_run_workflow('memorize', state)"]
    
    Step1["Step 1: ingest_resource<br/>Fetch resource via LocalFS"]
    Step2["Step 2: preprocess_multimodal<br/>Modality-specific preprocessing"]
    Step3["Step 3: extract_items<br/>LLM extracts memory items"]
    Step4["Step 4: dedupe_merge<br/>Deduplication placeholder"]
    Step5["Step 5: categorize_items<br/>Assign to categories + embeddings"]
    Step6["Step 6: persist_index<br/>Update category summaries"]
    Step7["Step 7: build_response<br/>Format return data"]
    
    ReturnResult["Return result dict:<br/>resource, items, categories"]
    
    ClientCall --> ValidateInput
    ValidateInput --> EnsureCategories
    EnsureCategories --> BuildState
    BuildState --> RunWorkflow
    RunWorkflow --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> ReturnResult
```

**Sources:** [src/memu/app/memorize.py:65-95](), [src/memu/app/memorize.py:97-166]()

### Pipeline Inputs and Outputs

**Inputs to `memorize()`:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `resource_url` | `str` | Yes | Path or URL to the resource to process |
| `modality` | `str` | Yes | Type of resource: `conversation`, `document`, `image`, `video`, `audio` |
| `user` | `dict[str, Any]` | No | User scope data for multi-tenancy (e.g., `{"user_id": "123"}`) |

**Returns:** A dictionary containing the processed `Resource`, extracted `MemoryItem` list, associated `MemoryCategory` list, and `CategoryItem` relations [src/memu/app/memorize.py:290-316]().

**Sources:** [src/memu/app/memorize.py:65-95](), [src/memu/app/memorize.py:290-316]()

## Pipeline Architecture

The memorize pipeline is built using the `WorkflowStep` abstraction [src/memu/workflow/step.py:17-25](), where each step declares its requirements, outputs, and capabilities. The `WorkflowRunner` executes steps sequentially using `run_steps` [src/memu/workflow/step.py:50-101]().

### Workflow Construction

The pipeline is defined in `MemorizeMixin._build_memorize_workflow()`:

```mermaid
graph TD
    BuildMethod["_build_memorize_workflow()"]
    
    Step1["WorkflowStep:<br/>step_id='ingest_resource'<br/>role='ingest'<br/>handler=_memorize_ingest_resource<br/>requires={'resource_url', 'modality'}<br/>produces={'local_path', 'raw_text'}"]
    
    Step2["WorkflowStep:<br/>step_id='preprocess_multimodal'<br/>role='preprocess'<br/>handler=_memorize_preprocess_multimodal<br/>requires={'local_path', 'modality', 'raw_text'}<br/>produces={'preprocessed_resources'}"]
    
    Step3["WorkflowStep:<br/>step_id='extract_items'<br/>role='extract'<br/>handler=_memorize_extract_items<br/>requires={'preprocessed_resources', 'memory_types', ...}<br/>produces={'resource_plans'}"]
    
    Step4["WorkflowStep:<br/>step_id='dedupe_merge'<br/>role='dedupe_merge'<br/>handler=_memorize_dedupe_merge<br/>requires={'resource_plans'}<br/>produces={'resource_plans'}"]
    
    Step5["WorkflowStep:<br/>step_id='categorize_items'<br/>role='categorize'<br/>handler=_memorize_categorize_items<br/>requires={'resource_plans', 'ctx', 'store', ...}<br/>produces={'resources', 'items', 'relations', 'category_updates'}"]
    
    Step6["WorkflowStep:<br/>step_id='persist_index'<br/>role='persist'<br/>handler=_memorize_persist_and_index<br/>requires={'category_updates', 'ctx', 'store'}<br/>produces={'categories'}"]
    
    Step7["WorkflowStep:<br/>step_id='build_response'<br/>role='emit'<br/>handler=_memorize_build_response<br/>requires={'resources', 'items', 'relations', ...}<br/>produces={'response'}"]
    
    BuildMethod --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
```

**Sources:** [src/memu/app/memorize.py:97-166]()

### State Management

Each step receives a `WorkflowState` dictionary and returns an updated state. The `WorkflowRunner` maintains state continuity across steps, validating `requires` and `produces` keys [src/memu/workflow/step.py:68-72]().

**Initial State Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `resource_url` | `str` | Input resource path/URL |
| `modality` | `str` | Resource type |
| `memory_types` | `list[MemoryType]` | Types to extract (profile, event, skill, etc.) |
| `categories_prompt_str` | `str` | Formatted category descriptions for LLM |
| `ctx` | `Context` | Service context with category mappings |
| `store` | `Database` | Database instance |
| `user` | `dict` | User scope data (e.g. `user_id`) |

**Sources:** [src/memu/app/memorize.py:79-88](), [src/memu/app/memorize.py:169-179]()

## The Seven-Step Workflow

### Step 1: Ingest Resource
**Handler:** `_memorize_ingest_resource()` [src/memu/app/memorize.py:181-184]()
**Purpose:** Fetches the resource using `LocalFS.fetch()` [src/memu/app/memorize.py:182](). It stores the file locally and extracts raw text content if applicable.

### Step 2: Preprocess Multimodal
**Handler:** `_memorize_preprocess_multimodal()` [src/memu/app/memorize.py:186-197]()
**Purpose:** Prepares content for extraction based on modality.
*   **Conversation:** Uses `format_conversation_for_preprocess` [src/memu/app/memorize.py:34]() and LLM to segment dialogue.
*   **Video:** Uses `VideoFrameExtractor` [src/memu/app/memorize.py:35]() to extract frames for vision processing.
*   **Image:** Uses Vision LLM to generate captions.
*   **Audio:** Uses transcription APIs to convert to text.

### Step 3: Extract Items
**Handler:** `_memorize_extract_items()` [src/memu/app/memorize.py:199-227]()
**Purpose:** Uses LLM profiles (e.g., `memory_extract_llm_profile` [src/memu/app/memorize.py:129]()) to extract structured memories. It uses prompts from `MEMORY_TYPE_PROMPTS` [src/memu/app/memorize.py:31]() to identify profiles, events, skills, or tools.

### Step 4: Dedupe Merge
**Handler:** `_memorize_dedupe_merge()` [src/memu/app/memorize.py:132-138]()
**Purpose:** Currently a placeholder stage for merging duplicate memories extracted from the same resource.

### Step 5: Categorize Items
**Handler:** `_memorize_categorize_items()` [src/memu/app/memorize.py:140-147]()
**Purpose:** This step performs critical "Code Entity Space" operations:
1.  Generates embeddings using the `embedding` profile [src/memu/app/memorize.py:146]().
2.  Persists the `Resource` in the `ResourceRepo` [src/memu/database/interfaces.py]().
3.  Creates `MemoryItem` records in the `MemoryItemRepo` [src/memu/database/interfaces.py]().
4.  Links items to categories via `CategoryItem` relations in the `CategoryItemRepo` [src/memu/database/interfaces.py]().

### Step 6: Persist and Index
**Handler:** `_memorize_persist_and_index()` [src/memu/app/memorize.py:149-156]()
**Purpose:** Updates `MemoryCategory` summaries using `CATEGORY_SUMMARY_PROMPT` [src/memu/app/memorize.py:21](). It incorporates the new `MemoryItem` summaries into the existing category markdown content.

### Step 7: Build Response
**Handler:** `_memorize_build_response()` [src/memu/app/memorize.py:158-164]()
**Purpose:** Finalizes the `WorkflowState` by assembling the response dictionary. It uses `_model_dump_without_embeddings` [src/memu/app/memorize.py:60]() to ensure large vector data isn't returned to the client unless requested.

**Sources:** [src/memu/app/memorize.py:97-166](), [src/memu/workflow/step.py:17-25]()

## Bridging Natural Language to Code Entities

The following diagrams illustrate how high-level processing concepts map to specific classes and repository methods within the codebase.

### Ingestion and Extraction Mapping
This diagram shows how a raw file becomes a set of extraction plans.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Raw Resource<br/>(e.g. Chat Log)"]
        Summary["Memory Summary<br/>'User likes coffee'"]
    end

    subgraph "Code Entity Space"
        MS["MemoryService.memorize()"]
        LFS["LocalFS.fetch()"]
        WStep["WorkflowStep: extract_items"]
        MI["MemoryItem (Model)"]
        MIRepo["MemoryItemRepo.create_item()"]
    end

    Input --> MS
    MS --> LFS
    LFS --> WStep
    WStep --> MI
    MI --> MIRepo
    MIRepo --> Summary
```

**Sources:** [src/memu/app/memorize.py:65-166](), [src/memu/database/models.py](), [src/memu/database/interfaces.py]()

### Storage and Categorization Mapping
This diagram shows how extracted memories are linked to the persistent storage layer.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CatName["Category: 'Preferences'"]
        Rel["Link: Item -> Category"]
    end

    subgraph "Code Entity Space"
        MC["MemoryCategory (Model)"]
        CI["CategoryItem (Model)"]
        MCR["MemoryCategoryRepo.get_category()"]
        CIR["CategoryItemRepo.link_item_category()"]
        DB["Database (Protocol)"]
    end

    CatName --> MC
    MC --> MCR
    Rel --> CI
    CI --> CIR
    MCR --> DB
    CIR --> DB
```

**Sources:** [src/memu/app/memorize.py:234-281](), [src/memu/database/models.py](), [src/memu/database/interfaces.py]()

## Observability and Interceptors

The pipeline supports deep observability through two interceptor systems:

1.  **Workflow Interceptors:** Registered in `WorkflowInterceptorRegistry` [src/memu/workflow/interceptor.py](), these run `before`, `after`, or `on_error` for every `WorkflowStep` [src/memu/workflow/step.py:87-99]().
2.  **LLM Interceptors:** Registered in `LLMInterceptorRegistry` [src/memu/llm/wrapper.py:128](), these capture `LLMCallContext` [src/memu/llm/wrapper.py:18]() and `LLMUsage` [src/memu/llm/wrapper.py:49]() for every chat, embedding, or vision call made during the pipeline.

**Sources:** [src/memu/workflow/step.py:50-101](), [src/memu/llm/wrapper.py:1-135]()

---

# Page: Retrieval Pipeline

# Retrieval Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/prompts/retrieve/llm_category_ranker.py](src/memu/prompts/retrieve/llm_category_ranker.py)
- [src/memu/prompts/retrieve/llm_item_ranker.py](src/memu/prompts/retrieve/llm_item_ranker.py)
- [src/memu/prompts/retrieve/llm_resource_ranker.py](src/memu/prompts/retrieve/llm_resource_ranker.py)
- [src/memu/prompts/retrieve/pre_retrieval_decision.py](src/memu/prompts/retrieve/pre_retrieval_decision.py)
- [src/memu/prompts/retrieve/query_rewriter_judger.py](src/memu/prompts/retrieve/query_rewriter_judger.py)

</details>



This page provides a detailed technical walkthrough of MemU's retrieval pipeline, covering both RAG (embedding-based) and LLM (semantic reasoning) retrieval methods. It explains the internal workflow steps, state transitions, and decision logic that power memory queries.

For a conceptual comparison of retrieval methods, see [Dual Retrieval Methods](#2.3). For query preprocessing details, see [Query Rewriting and Intent Prediction](#7.3). For prompt templates used during retrieval, see [LLM Prompts System](#7.4).

---

## Overview

The retrieval pipeline transforms user queries into relevant memory results through a multi-tier search process. Both RAG and LLM methods follow the same general structure but differ in their ranking mechanisms:

- **RAG Method**: Uses embedding vector similarity (cosine distance) for fast retrieval across all entities.
- **LLM Method**: Uses LLM-based semantic reasoning to rank candidates, typically with scoped searches.

Both methods support:
- **Route Intention**: Determining if retrieval is needed.
- **Query Rewriting**: Adding context from conversation history.
- **Tier-Based Recall**: Progressive search through categories → items → resources.
- **Sufficiency Checks**: Adaptive stopping when enough information is found.

**Sources**: [src/memu/app/retrieve.py:42-85](), [src/memu/app/retrieve.py:106-200](), [src/memu/app/retrieve.py:418-500]()

---

## Architecture

The retrieval pipeline is implemented as a workflow with sequential steps. The `RetrieveMixin` class in [src/memu/app/retrieve.py:27-40]() provides the public `retrieve()` method that orchestrates execution via the `WorkflowRunner`.

### Retrieval Workflow Structure

```mermaid
graph TB
    subgraph "Public API: RetrieveMixin"
        retrieve["retrieve(queries, where)"]
    end
    
    subgraph "Workflow Selection"
        method_check{{"RetrieveConfig.method == 'rag'?"}}
    end
    
    subgraph "RAG Workflow (retrieve_rag)"
        rag_route["_rag_route_intention"]
        rag_cat["_rag_route_category"]
        rag_cat_suff["_rag_category_sufficiency"]
        rag_items["_rag_recall_items"]
        rag_items_suff["_rag_item_sufficiency"]
        rag_res["_rag_recall_resources"]
        rag_build["_rag_build_context"]
    end
    
    subgraph "LLM Workflow (retrieve_llm)"
        llm_route["_llm_route_intention"]
        llm_cat["_llm_route_category"]
        llm_cat_suff["_llm_category_sufficiency"]
        llm_items["_llm_recall_items"]
        llm_items_suff["_llm_item_sufficiency"]
        llm_res["_llm_recall_resources"]
        llm_build["_llm_build_context"]
    end
    
    subgraph "Storage & Compute"
        db["Database Interfaces"]
        llm["LLMClientWrapper"]
        vector["Cosine Similarity / pgvector"]
    end
    
    retrieve --> method_check
    method_check -->|"Yes"| rag_route
    method_check -->|"No"| llm_route
    
    rag_route --> rag_cat
    rag_cat --> rag_cat_suff
    rag_cat_suff --> rag_items
    rag_items --> rag_items_suff
    rag_items_suff --> rag_res
    rag_res --> rag_build
    
    llm_route --> llm_cat
    llm_cat --> llm_cat_suff
    llm_cat_suff --> llm_items
    llm_items --> llm_items_suff
    llm_items_suff --> llm_res
    llm_res --> llm_build
    
    rag_cat -.-> vector
    rag_items -.-> vector
    llm_cat -.-> llm
    llm_items -.-> llm
```

**Sources**: [src/memu/app/retrieve.py:42-85](), [src/memu/app/retrieve.py:106-200](), [src/memu/app/retrieve.py:418-500]()

---

## Entry Point: `retrieve()` Method

The `retrieve()` method is the public interface for memory queries. It normalizes inputs, initializes workflow state, and delegates to either the `retrieve_rag` or `retrieve_llm` workflow.

### Method Signature

```python
async def retrieve(
    self,
    queries: list[dict[str, Any]],
    where: dict[str, Any] | None = None,
) -> dict[str, Any]
```

### Input Processing

| Step | Purpose | Implementation |
|------|---------|----------------|
| Extract query text | Get the actual query from the last message in the sequence | [src/memu/app/retrieve.py:51]() |
| Normalize `where` filters | Validate scope fields against the configured `user_model` | [src/memu/app/retrieve.py:53](), [src/memu/app/retrieve.py:87-104]() |
| Context Queries | Separate conversation history from the active query | [src/memu/app/retrieve.py:55]() |
| Workflow Selection | Choose `retrieve_rag` or `retrieve_llm` based on config | [src/memu/app/retrieve.py:63]() |

### Initial State Construction

The method constructs a `WorkflowState` dictionary with the following keys:

```python
state: WorkflowState = {
    "method": self.retrieve_config.method,
    "original_query": original_query,
    "context_queries": context_queries_objs,
    "route_intention": route_intention,
    "skip_rewrite": len(queries) == 1,
    "retrieve_category": retrieve_category,
    "retrieve_item": retrieve_item,
    "retrieve_resource": retrieve_resource,
    "sufficiency_check": sufficiency_check,
    "ctx": ctx,
    "store": store,
    "where": where_filters,
}
```

**Sources**: [src/memu/app/retrieve.py:42-85](), [src/memu/app/retrieve.py:65-78]()

---

## RAG Pipeline

The RAG retrieval workflow uses embedding vectors and cosine similarity for fast, scalable retrieval. It searches across all entities in parallel tiers.

### Step 1: Route Intention
**Handler**: `_rag_route_intention` [src/memu/app/retrieve.py:218-248]()

Determines if retrieval is needed and rewrites the query with context. It sets `needs_retrieval`, `rewritten_query`, and `active_query`. If `route_intention` is disabled, it defaults `needs_retrieval` to `True`.

### Step 2: Route Category
**Handler**: `_rag_route_category` [src/memu/app/retrieve.py:250-276]()

Retrieves top-K categories using vector similarity. It calls `_rank_categories_by_summary()` [src/memu/app/retrieve.py:688-729]() which uses the embedding client to generate a `query_vector` and compares it against category summaries.

### Step 3: Sufficiency After Category
**Handler**: `_rag_category_sufficiency` [src/memu/app/retrieve.py:278-311]()

Checks if category-level results are sufficient using `_decide_if_retrieval_needed()` [src/memu/app/retrieve.py:952-1018](). If sufficiency check is disabled or enough info is found, it stops further retrieval by setting `proceed_to_items` to `False`.

### Step 4: Recall Items
**Handler**: `_rag_recall_items` [src/memu/app/retrieve.py:313-332]()

Retrieves top-K items using vector similarity. Unlike the LLM method, RAG searches across the entire `MemoryItem` repository filtered by the `where` clause, not just items within selected categories.

### Step 5: Sufficiency After Items
**Handler**: `_rag_item_sufficiency` [src/memu/app/retrieve.py:334-362]()

Similar to Step 3, it evaluates if the retrieved items are sufficient to answer the query.

### Step 6: Recall Resources
**Handler**: `_rag_recall_resources` [src/memu/app/retrieve.py:364-388]()

Retrieves top-K resources. It builds a caption corpus using `_resource_caption_corpus()` and uses `cosine_topk` [src/memu/database/inmemory/vector.py:11]() for similarity search.

### Step 7: Build Context
**Handler**: `_rag_build_context` [src/memu/app/retrieve.py:390-416]()

Constructs the final response by materializing the hit lists into full `MemoryCategory`, `MemoryItem`, and `Resource` objects.

**Sources**: [src/memu/app/retrieve.py:106-200](), [src/memu/app/retrieve.py:218-416]()

---

## LLM Pipeline

The LLM retrieval workflow uses direct LLM reasoning to rank candidates at each tier. It performs **scoped searches** where item retrieval is limited to items within selected categories.

### Step 2: Route Category (LLM)
**Handler**: `_llm_route_category` [src/memu/app/retrieve.py:534-552]()

Uses `_llm_rank_categories()` [src/memu/app/retrieve.py:731-798]() with the `LLM_CATEGORY_RANKER_PROMPT` [src/memu/prompts/retrieve/llm_category_ranker.py:1-35](). The LLM analyzes all available categories and returns a ranked JSON list of IDs.

### Step 4: Recall Items (LLM)
**Handler**: `_llm_recall_items` [src/memu/app/retrieve.py:579-605]()

Uses `_llm_rank_items()` [src/memu/app/retrieve.py:800-880]() with the `LLM_ITEM_RANKER_PROMPT` [src/memu/prompts/retrieve/llm_item_ranker.py:1-40](). Crucially, it only considers items belonging to the categories selected in Step 2.

### Step 6: Recall Resources (LLM)
**Handler**: `_llm_recall_resources` [src/memu/app/retrieve.py:631-666]()

Uses `_llm_rank_resources()` [src/memu/app/retrieve.py:882-950]() with the `LLM_RESOURCE_RANKER_PROMPT` [src/memu/prompts/retrieve/llm_resource_ranker.py:1-40](). It ranks resources associated with the previously selected items.

**Sources**: [src/memu/app/retrieve.py:418-500](), [src/memu/app/retrieve.py:502-686](), [src/memu/app/retrieve.py:731-950]()

---

## Sufficiency Checks & Intent Routing

The pipeline uses specialized prompts to decide if retrieval is necessary and if enough information has been gathered.

### Pre-Retrieval Decision
The `_decide_if_retrieval_needed` helper [src/memu/app/retrieve.py:952-1018]() uses `PRE_RETRIEVAL_SYSTEM_PROMPT` and `PRE_RETRIEVAL_USER_PROMPT` [src/memu/prompts/retrieve/pre_retrieval_decision.py:1-54]().

**Logic**:
- **NO_RETRIEVE**: Greetings, casual chat, general knowledge, or meta-questions.
- **RETRIEVE**: Questions about past events, user preferences, habits, or historical data.

### Query Rewriting & Sufficiency Judgment
During the pipeline, the system can rewrite the query to be more specific. The `query_rewriter_judger` prompt [src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]() handles:
1. **Query Rewriting**: Incorporating conversation history into the query string.
2. **Sufficiency Judgment**: Marking the result as `ENOUGH` (stop) or `MORE` (continue to next tier).

**Sources**: [src/memu/app/retrieve.py:952-1018](), [src/memu/prompts/retrieve/pre_retrieval_decision.py](), [src/memu/prompts/retrieve/query_rewriter_judger.py]()

---

## Data Flow: Natural Language to Code Entities

The following diagram maps the transition from user-provided natural language queries to the internal code entities and repositories used during retrieval.

```mermaid
graph LR
    subgraph "Natural Language Space"
        user_q["User Query List"]
        hist["Conversation History"]
    end
    
    subgraph "Processing Logic (Code Entities)"
        mixin["RetrieveMixin"]
        intent["_decide_if_retrieval_needed"]
        rewriter["_rag_route_intention / _llm_route_intention"]
    end
    
    subgraph "Data Space (Repositories)"
        cat_repo["MemoryCategoryRepository"]
        item_repo["MemoryItemRepository"]
        res_repo["ResourceRepository"]
        rel_repo["CategoryItemRepository"]
    end
    
    user_q --> mixin
    hist --> intent
    intent --> rewriter
    
    rewriter -->|"Rank Categories"| cat_repo
    rewriter -->|"Rank Items"| item_repo
    rewriter -->|"Rank Resources"| res_repo
    
    mixin -.->|"Scoped Search (LLM)"| rel_repo
```

**Sources**: [src/memu/app/retrieve.py:27-40](), [src/memu/app/retrieve.py:952-1018](), [src/memu/app/retrieve.py:579-605]()

---

## LLM Ranking Comparison

| Tier | LLM Ranker Prompt | Code Handler |
|------|-------------------|--------------|
| Category | `LLM_CATEGORY_RANKER_PROMPT` | `_llm_rank_categories` |
| Item | `LLM_ITEM_RANKER_PROMPT` | `_llm_rank_items` |
| Resource | `LLM_RESOURCE_RANKER_PROMPT` | `_llm_rank_resources` |

**Sources**: [src/memu/app/retrieve.py:731-950](), [src/memu/prompts/retrieve/llm_category_ranker.py](), [src/memu/prompts/retrieve/llm_item_ranker.py](), [src/memu/prompts/retrieve/llm_resource_ranker.py]()

---

# Page: Query Rewriting and Intent Prediction

# Query Rewriting and Intent Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/prompts/retrieve/llm_category_ranker.py](src/memu/prompts/retrieve/llm_category_ranker.py)
- [src/memu/prompts/retrieve/llm_item_ranker.py](src/memu/prompts/retrieve/llm_item_ranker.py)
- [src/memu/prompts/retrieve/llm_resource_ranker.py](src/memu/prompts/retrieve/llm_resource_ranker.py)
- [src/memu/prompts/retrieve/pre_retrieval_decision.py](src/memu/prompts/retrieve/pre_retrieval_decision.py)
- [src/memu/prompts/retrieve/query_rewriter.py](src/memu/prompts/retrieve/query_rewriter.py)
- [src/memu/prompts/retrieve/query_rewriter_judger.py](src/memu/prompts/retrieve/query_rewriter_judger.py)

</details>



## Purpose and Scope

This page explains how memU transforms raw user queries into optimized retrieval queries and predicts user intent for proactive memory retrieval. Query rewriting improves retrieval accuracy by incorporating conversation context, while intent prediction enables the system to anticipate information needs before explicit requests.

For the overall retrieval pipeline architecture, see [7.2 Retrieval Pipeline](). For proactive memory lifecycle patterns, see [2.2 Proactive Memory Lifecycle]().

## Overview

The retrieval pipeline begins with the `route_intention` step, which performs two critical functions:

1.  **Query Rewriting**: Transforms the user's query by incorporating conversation context and clarifying ambiguous references.
2.  **Intent Prediction**: Determines whether memory retrieval is actually needed or if the query can be answered without accessing stored memories.

Both mechanisms operate differently depending on the retrieval method (`rag` or `llm`), with LLM mode providing deeper semantic understanding at the cost of additional inference time.

**Sources:** [src/memu/app/retrieve.py:228-258](), [src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40]()

## Query Rewriting Architecture

### Workflow Entry Point

Query rewriting occurs in the first step of both retrieval workflows. The system receives:

*   `original_query`: The user's current query text.
*   `context_queries`: Previous conversation turns (role + content pairs).
*   `skip_rewrite`: Flag to bypass rewriting for single-turn queries.

```mermaid
graph TD
    UserQuery["User Query<br/>(original_query)"]
    ContextQueries["Conversation History<br/>(context_queries)"]
    RouteIntention["route_intention Step<br/>WorkflowStep"]
    
    UserQuery --> RouteIntention
    ContextQueries --> RouteIntention
    
    RouteIntention --> Decision{"route_intention<br/>enabled?"}
    
    Decision -->|Yes| DecideRetrieval["_decide_if_retrieval_needed()<br/>LLM analyzes context"]
    Decision -->|No| PassThrough["Skip rewriting<br/>Use original_query"]
    
    DecideRetrieval --> OutputRewrite["needs_retrieval: bool<br/>rewritten_query: str"]
    PassThrough --> OutputDirect["needs_retrieval: true<br/>active_query = original_query"]
    
    OutputRewrite --> SetActive["active_query = rewritten_query"]
    SetActive --> NextSteps["Proceed to category<br/>item, resource retrieval"]
    OutputDirect --> NextSteps
```

**Diagram: Query Rewriting Entry Point**

The `route_intention` configuration flag in `RetrieveConfig` controls whether query rewriting is enabled. When disabled, the system bypasses intent analysis and uses the raw query directly.

**Sources:** [src/memu/app/retrieve.py:228-258](), [src/memu/app/retrieve.py:107-116]()

### RAG Mode Query Rewriting

RAG mode uses a lightweight query rewriting approach focused on resolving references and incorporating immediate context.

```mermaid
graph TB
    subgraph RAG_Route_Intention["_rag_route_intention"]
        CheckEnabled{"route_intention<br/>config enabled?"}
        
        CheckEnabled -->|No| DirectAssign["needs_retrieval = True<br/>rewritten_query = original_query<br/>active_query = original_query"]
        
        CheckEnabled -->|Yes| GetLLM["_get_step_llm_client()<br/>Retrieve LLM client"]
        GetLLM --> CallDecide["_decide_if_retrieval_needed()<br/>(original_query, context_queries)"]
        CallDecide --> CheckSkip{"skip_rewrite?"}
        CheckSkip -->|Yes| UseOriginal["rewritten_query = original_query"]
        CheckSkip -->|No| UseRewritten["Keep rewritten_query<br/>from LLM"]
        
        UseOriginal --> SetState["Set state:<br/>needs_retrieval<br/>rewritten_query<br/>active_query<br/>next_step_query = None"]
        UseRewritten --> SetState
        DirectAssign --> SetState
    end
```

**Diagram: RAG Mode Query Rewriting Flow**

Key characteristics of RAG mode:
*   Single-pass query rewriting at the beginning.
*   Uses `sufficiency_check_llm_profile` for lightweight inference.
*   `skip_rewrite` flag enforced when `len(queries) == 1` (no context).
*   Sets `active_query` once and uses it throughout the pipeline.

**Sources:** [src/memu/app/retrieve.py:228-258](), [src/memu/app/retrieve.py:52-78]()

### LLM Mode Query Rewriting

LLM mode implements more sophisticated query evolution with iterative refinement.

```mermaid
graph TB
    subgraph LLM_Route_Intention["_llm_route_intention"]
        CheckEnabled{"route_intention<br/>config enabled?"}
        
        CheckEnabled -->|No| DirectState["Same as RAG:<br/>Use original_query"]
        
        CheckEnabled -->|Yes| BuildHistory["Build query_history from<br/>context_queries"]
        BuildHistory --> GetLLM["_get_step_llm_client()"]
        GetLLM --> CallDecide["_decide_if_retrieval_needed()<br/>(original_query,<br/>context_queries,<br/>retrieved_content=None)"]
        
        CallDecide --> ExtractResults["Extract:<br/>needs_retrieval<br/>rewritten_query"]
        
        ExtractResults --> CheckSkip{"skip_rewrite?"}
        CheckSkip -->|Yes| ForceOriginal["rewritten_query = original_query"]
        CheckSkip -->|No| KeepRewritten["Keep LLM rewritten_query"]
        
        ForceOriginal --> UpdateState["Update state:<br/>needs_retrieval<br/>rewritten_query<br/>active_query = rewritten_query<br/>query_history"]
        KeepRewritten --> UpdateState
        DirectState --> UpdateState
    end
```

**Diagram: LLM Mode Query Rewriting Flow**

LLM mode builds a `query_history` list that includes previous turns, enabling the LLM to perform more context-aware query rewriting. The `active_query` can be updated multiple times during retrieval as sufficiency checks evolve the query.

**Sources:** [src/memu/app/retrieve.py:594-655]()

## Intent Prediction System

### Pre-Retrieval Decision Making

The `_decide_if_retrieval_needed` function implements intent prediction by analyzing whether the query actually requires memory access using the `pre_retrieval_decision.py` prompt logic.

| Decision Factor | Description |
| :--- | :--- |
| **Query Type** | Greeting, small talk, or acknowledgment may not need retrieval (`NO_RETRIEVE`). |
| **Context Sufficiency** | Recent conversation may already contain the answer. |
| **Specificity** | Vague queries may not benefit from memory lookup. |
| **Retrieved Content** | If provided, evaluates if existing content is sufficient (`ENOUGH` vs `MORE`). |

```mermaid
sequenceDiagram
    participant Caller as route_intention Step
    participant Decide as _decide_if_retrieval_needed
    participant Prompt as pre_retrieval_decision Prompts
    participant LLM as LLM Client
    
    Caller->>Decide: original_query, context_queries,<br/>retrieved_content
    
    Decide->>Decide: Format conversation history<br/>from context_queries
    
    Decide->>Prompt: Retrieve SYSTEM_PROMPT<br/>& USER_PROMPT templates
    
    Decide->>Decide: Build prompt with:<br/>- query_history<br/>- user_query<br/>- retrieved_content (if any)
    
    Decide->>LLM: chat(prompt)
    
    LLM-->>Decide: XML/JSON response:<br/>{decision, rewritten_query}
    
    Decide->>Decide: _extract_xml_tag() / _extract_json_blob()<br/>Parse response
    
    Decide-->>Caller: needs_retrieval: bool<br/>rewritten_query: str
```

**Diagram: Intent Prediction Sequence**

**Sources:** [src/memu/app/retrieve.py:869-944](), [src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40]()

### Prompt Structure for Intent Prediction

The system uses structured prompts from `pre_retrieval_decision.py` and `query_rewriter_judger.py`:

*   **Pre-Retrieval Decision** ([src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40]()):
    *   **Rules for NO_RETRIEVE**: Greetings, casual chat, meta-questions, or general knowledge.
    *   **Rules for RETRIEVE**: Questions about past events, user preferences, habits, or historical data.
    *   **Output Format**: Uses `<decision>` and `<rewritten_query>` tags.
*   **Query Rewriting & Sufficiency** ([src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]()):
    *   **Sufficiency Judgment**: Marks `ENOUGH` only if the retrieved content directly and specifically addresses the query.
    *   **Query Rewriting**: Incorporates conversation context to resolve pronouns and ambiguities.

**Sources:** [src/memu/prompts/retrieve/pre_retrieval_decision.py:1-40](), [src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]()

## Query Evolution During Retrieval

### Sufficiency Check Mechanism

After retrieving results at each hierarchical layer (category, item, resource), the system evaluates whether sufficient information has been gathered. If not, it can evolve the query for the next layer.

```mermaid
graph LR
    CategoryRetrieval["Category Retrieval<br/>Top-K summaries"]
    CategorySufficiency["sufficiency_after_category<br/>LLM evaluates context"]
    
    CategoryRetrieval --> CategorySufficiency
    
    CategorySufficiency --> Sufficient1{"Sufficient?"}
    Sufficient1 -->|Yes| BuildResponse1["Build response<br/>next_step_query set"]
    Sufficient1 -->|No| EvolveQuery1["Update next_step_query<br/>Refine for item layer"]
    
    EvolveQuery1 --> ItemRetrieval["Item Retrieval<br/>Vector search items"]
    ItemRetrieval --> ItemSufficiency["sufficiency_after_items<br/>LLM evaluates context"]
    
    ItemSufficiency --> Sufficient2{"Sufficient?"}
    Sufficient2 -->|Yes| BuildResponse2["Build response<br/>next_step_query set"]
    Sufficient2 -->|No| EvolveQuery2["Update next_step_query<br/>Refine for resource layer"]
    
    EvolveQuery2 --> ResourceRetrieval["Resource Retrieval<br/>Full documents"]
```

**Diagram: Query Evolution Through Hierarchical Retrieval**

**Sources:** [src/memu/app/retrieve.py:288-321](), [src/memu/app/retrieve.py:349-382]()

### Ranking and Selection

The system utilizes specialized rankers to select the most relevant entities at each stage:

*   **Category Ranking**: `llm_category_ranker.py` analyzes the query against available category summaries and returns a ranked JSON list of category IDs. [src/memu/prompts/retrieve/llm_category_ranker.py:1-35]()
*   **Item Ranking**: `llm_item_ranker.py` identifies relevant memory items within the already selected categories. [src/memu/prompts/retrieve/llm_item_ranker.py:1-40]()
*   **Resource Ranking**: `llm_resource_ranker.py` ranks full resources (documents/files) based on the query and context from identified categories/items. [src/memu/prompts/retrieve/llm_resource_ranker.py:1-40]()

**Sources:** [src/memu/prompts/retrieve/llm_category_ranker.py:1-35](), [src/memu/prompts/retrieve/llm_item_ranker.py:1-40](), [src/memu/prompts/retrieve/llm_resource_ranker.py:1-40]()

## Implementation Details

### Key Data Structures

The retrieval workflow state maintains several query-related fields:

| State Field | Type | Purpose |
| :--- | :--- | :--- |
| `original_query` | `str` | User's raw query, never modified. |
| `rewritten_query` | `str` | Initial rewrite from `route_intention`. |
| `active_query` | `str` | Current query used for retrieval operations. |
| `next_step_query` | `str \| None` | Predicted follow-up query for proactive retrieval. |
| `context_queries` | `list[dict]` | Previous conversation turns. |
| `query_history` | `list[dict]` | LLM mode: formatted history for prompt. |
| `skip_rewrite` | `bool` | Bypass rewriting for single-turn queries. |

**Sources:** [src/memu/app/retrieve.py:65-78]()

### Performance Characteristics

| Mode | Query Rewriting Cost | Query Evolution Cost | Total LLM Calls |
| :--- | :--- | :--- | :--- |
| **RAG** (no sufficiency) | 1 LLM call | 0 | 1 |
| **RAG** (with sufficiency) | 1 LLM call | 0-2 LLM calls | 1-3 |
| **LLM** (no sufficiency) | 1 LLM call | 0 | 4+ (ranking) |
| **LLM** (with sufficiency) | 1 LLM call | 0-2 LLM calls | 4-6+ |

The `route_intention=False` optimization in `RetrieveConfig` eliminates the initial query rewriting call, reducing latency for simple single-turn queries.

**Sources:** [src/memu/app/retrieve.py:106-210](), [src/memu/app/retrieve.py:578-592]()

## Proactive Query Prediction

### Next-Step Query Generation

The `next_step_query` field enables proactive memory retrieval by predicting what the user might ask next.

```mermaid
graph LR
    UserQuery["User: What are their preferences?"]
    Retrieval["Retrieve preferences:<br/>communication, food, work"]
    Response["Return preferences"]
    
    UserQuery --> Retrieval
    Retrieval --> Response
    
    Response --> NextStep["next_step_query:<br/>'Tell me about their work habits'"]
    
    NextStep -.->|Proactive| Prefetch["Background: Pre-fetch<br/>work habits context"]
    Prefetch -.-> Ready["Ready for follow-up"]
```

**Diagram: Next-Step Query Prediction**

The `next_step_query` is returned in every retrieval response, enabling the application to pre-fetch anticipated context or display suggested follow-up questions.

**Sources:** [src/memu/app/retrieve.py:406-431](), [src/memu/prompts/retrieve/query_rewriter_judger.py:1-36]()

---

# Page: LLM Prompts System

# LLM Prompts System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/prompts/category_summary/__init__.py](src/memu/prompts/category_summary/__init__.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/category_summary/category_with_refs.py](src/memu/prompts/category_summary/category_with_refs.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/references.py](src/memu/utils/references.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [tests/test_references.py](tests/test_references.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)

</details>



This document explains memU's prompt block system, which provides a modular and composable architecture for constructing LLM prompts. The system uses standardized blocks (objective, workflow, rules, output, examples, input) that can be customized per memory type while maintaining structural consistency.

For information about how these prompts are used in the overall memory processing pipeline, see [Memory Processing Pipeline](#7.1). For details on query rewriting and retrieval prompts, see [Query Rewriting and Intent Prediction](#7.3).

---

## Overview

memU uses a **block-based prompt architecture** where complex prompts are assembled from standardized, reusable components. This design enables:

1. **Modularity**: Each prompt consists of independent blocks that can be modified separately.
2. **Consistency**: All memory type prompts follow the same structural template.
3. **Customizability**: Users can override individual blocks without rewriting entire prompts.
4. **Maintainability**: Changes to prompt structure propagate automatically across all memory types.

The block system applies primarily to:
- **Memory Type Extraction Prompts**: Extract structured memory items from resources (profile, event, skill, tool, etc.).
- **Category Summary Prompts**: Aggregate new items into category summaries.

**Sources**: [src/memu/prompts/memory_type/__init__.py:1-47](), [src/memu/prompts/category_summary/category.py:146-296]()

---

## Prompt Block Architecture

### Block Structure

Each memory type prompt consists of seven standardized blocks assembled in a specific order:

**Diagram: Prompt Block Assembly**

```mermaid
graph TB
    subgraph "Prompt Block Assembly"
        OBJECTIVE["PROMPT_BLOCK_OBJECTIVE<br/>Task description and role"]
        WORKFLOW["PROMPT_BLOCK_WORKFLOW<br/>Step-by-step process"]
        RULES["PROMPT_BLOCK_RULES<br/>Constraints and guidelines"]
        CATEGORY["PROMPT_BLOCK_CATEGORY<br/>Available categories"]
        OUTPUT["PROMPT_BLOCK_OUTPUT<br/>Expected format (XML)"]
        EXAMPLES["PROMPT_BLOCK_EXAMPLES<br/>Input/output demonstrations"]
        INPUT["PROMPT_BLOCK_INPUT<br/>Actual resource content"]
    end
    
    OBJECTIVE --> WORKFLOW
    WORKFLOW --> RULES
    RULES --> CATEGORY
    CATEGORY --> OUTPUT
    OUTPUT --> EXAMPLES
    EXAMPLES --> INPUT
    
    ASSEMBLED["Assembled PROMPT string"]
    INPUT --> ASSEMBLED
```

**Sources**: [src/memu/prompts/memory_type/tool.py:102-110](), [src/memu/prompts/memory_type/skill.py:568-580]()

### Block Definitions

| Block Name | Purpose | Contains Variables |
|------------|---------|-------------------|
| `PROMPT_BLOCK_OBJECTIVE` | Defines the extraction task and LLM role | No |
| `PROMPT_BLOCK_WORKFLOW` | Describes the extraction process steps | Optional |
| `PROMPT_BLOCK_RULES` | Lists requirements, constraints, what to extract/avoid | Optional |
| `PROMPT_BLOCK_CATEGORY` | Lists available memory categories | `{categories_str}` |
| `PROMPT_BLOCK_OUTPUT` | Specifies XML output format | No |
| `PROMPT_BLOCK_EXAMPLES` | Provides concrete input/output examples | No |
| `PROMPT_BLOCK_INPUT` | Contains the actual resource to process | `{resource}` |

**Sources**: [src/memu/prompts/memory_type/tool.py:1-100](), [src/memu/prompts/memory_type/skill.py:352-566]()

---

## Memory Type Prompts

### Exported Constants

The `src/memu/prompts/memory_type/__init__.py` module exports the primary data structures used by the `MemoryService` to drive extraction:

| Constant | Type | Purpose |
|----------|------|---------|
| `DEFAULT_MEMORY_TYPES` | `list[str]` | Default memory types to extract: `["profile", "event"]` |
| `PROMPTS` | `dict[str, str]` | Complete assembled prompts for each memory type |
| `CUSTOM_PROMPTS` | `dict[str, dict[str, str]]` | Block-structured prompts for customization |
| `DEFAULT_MEMORY_CUSTOM_PROMPT_ORDINAL` | `dict[str, int]` | Block ordering for custom prompt assembly |

**Sources**: [src/memu/prompts/memory_type/__init__.py:4-38]()

### Block Ordinal System

The `DEFAULT_MEMORY_CUSTOM_PROMPT_ORDINAL` dict defines the assembly order for blocks. Blocks are joined with `\n\n` in ascending ordinal order.

```python
DEFAULT_MEMORY_CUSTOM_PROMPT_ORDINAL: dict[str, int] = {
    "objective": 10,
    "workflow": 20,
    "rules": 30,
    "category": 40,
    "output": 50,
    "examples": 60,
    "input": 90,
}
```

**Sources**: [src/memu/prompts/memory_type/__init__.py:30-38]()

### Memory Type Specifications

#### Profile & Event Memory Types
These are the core types extracted by default. They focus on long-term user facts and temporal occurrences.

**Sources**: [src/memu/prompts/memory_type/__init__.py:4-13]()

#### Skill Memory Type
Extracts technical competencies and workflows.
- **Rules**: Minimum 300 words per skill, requires frontmatter (name, description, category).
- **Output**: Markdown embedded in XML `<item><memory><content>...</content></memory></item>`.

**Sources**: [src/memu/prompts/memory_type/skill.py:352-484]()

#### Tool Memory Type
Extracts tool usage patterns and execution results from logs.
- **Special Field**: Includes a `<when_to_use>` hint for future retrieval decisions.
- **Metadata**: Captures success/failure context to help agents avoid repeated mistakes.

**Sources**: [src/memu/prompts/memory_type/tool.py:1-62]()

---

## Category Summary Prompts

The Category Summary system aggregates new memory items into existing category summaries. This process uses the `PROMPT_BLOCK_*` system defined in `category.py`.

### Template Variables

The category summary prompt uses these runtime variables:

| Variable | Description | Source |
|----------|-------------|--------|
| `{category}` | Name of the memory category | `MemoryCategory.name` |
| `{original_content}` | Existing summary text | `MemoryCategory.summary` |
| `{new_memory_items_text}` | Text of items to merge | `MemoryItem.summary` |
| `{target_length}` | Max token length | `MemorizeConfig` |

**Sources**: [src/memu/prompts/category_summary/category.py:264-278]()

### Workflow Steps
The specialist follows a 5-step process:
1. **Preprocessing**: Distinguish stable facts from one-off events.
2. **Core Operations**: Perform `Add` (deduplication check) or `Update` (conflict detection).
3. **Merge & Formatting**: Ensure Markdown hierarchy and category-content mapping.
4. **Summarize**: Condense to `{target_length}`.
5. **Output**: Return final Markdown only.

**Sources**: [src/memu/prompts/category_summary/category.py:152-197]()

---

## Item Reference System

When `category_with_refs.py` prompts are used, the system tracks the relationship between summarized points and the original `MemoryItem` IDs.

### Reference Identification
- **Ref ID**: Items can contain a `ref_id` in the `extra` field.
- **Lookup**: The `MemoryItemRepo` provides `list_items_by_ref_ids` to retrieve the source items linked to a summary.

**Sources**: [src/memu/database/sqlite/repositories/memory_item_repo.py:119-145](), [src/memu/database/models.py:88-89]()

---

## Data Flow: From Prompt to Entity

The following diagram bridges the Natural Language space (Prompts) to the Code Entity space (Models and Repositories).

**Diagram: Prompt-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space (Prompts)"
        EXTRACT_PROMPT["PROMPTS['tool']"]
        SUMM_PROMPT["PROMPT_BLOCK_OBJECTIVE (Category)"]
    end

    subgraph "Code Entity Space (Models & Repos)"
        MI["MemoryItem (Model)"]
        MC["MemoryCategory (Model)"]
        TCR["ToolCallResult (Model)"]
        MIR["MemoryItemRepo (Protocol)"]
    end

    EXTRACT_PROMPT -- "Generates XML content for" --> MI
    EXTRACT_PROMPT -- "Includes hints for" --> TCR
    SUMM_PROMPT -- "Updates summary field in" --> MC
    MI -- "Stored via create_item in" --> MIR
    MC -- "Aggregates items via" --> MIR
```

**Sources**: [src/memu/database/models.py:43-100](), [src/memu/database/repositories/memory_item.py:10-31](), [src/memu/prompts/memory_type/tool.py:50-62]()

---

## Tool Memory Statistics

Tool memories are unique because they track execution performance via the `ToolCallResult` model.

### Tool Statistics Logic
The `get_tool_statistics` function analyzes the `tool_calls` stored in the `MemoryItem.extra` field.

| Statistic | Calculation |
|-----------|-------------|
| `success_rate` | `successful_calls / recent_count` |
| `avg_time_cost` | `total_time / recent_count` |
| `avg_token_cost` | `total_tokens / valid_token_calls` |

**Sources**: [src/memu/utils/tool.py:55-102](), [src/memu/database/models.py:43-53]()

### Deduplication
The `ToolCallResult.generate_hash()` function creates an MD5 hash of `tool_name | input | output`. This prevents redundant tool memories from cluttering the system.

**Sources**: [src/memu/database/models.py:56-66](), [src/memu/database/sqlite/repositories/memory_item_repo.py:13-15]()

---

# Page: Embedding and Vector Search

# Embedding and Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/__init__.py](src/memu/__init__.py)
- [src/memu/database/inmemory/vector.py](src/memu/database/inmemory/vector.py)
- [src/memu/embedding/__init__.py](src/memu/embedding/__init__.py)
- [src/memu/embedding/backends/__init__.py](src/memu/embedding/backends/__init__.py)
- [src/memu/embedding/backends/base.py](src/memu/embedding/backends/base.py)
- [src/memu/embedding/backends/doubao.py](src/memu/embedding/backends/doubao.py)
- [src/memu/embedding/backends/openai.py](src/memu/embedding/backends/openai.py)
- [src/memu/embedding/http_client.py](src/memu/embedding/http_client.py)
- [src/memu/embedding/openai_sdk.py](src/memu/embedding/openai_sdk.py)
- [src/memu/llm/http_client.py](src/memu/llm/http_client.py)

</details>



This document describes the embedding generation and vector similarity search systems in memU. It covers how text is converted to vector embeddings, how those embeddings are stored in different database backends, and how similarity search and salience-aware ranking work.

For information about how vector search is used in the retrieval pipeline, see [7.2 Retrieval Pipeline](). For details on database configuration and backend selection, see [7.6 Storage Layer Architecture]().

---

## Overview

memU uses embeddings for three primary operations:

1.  **Memory Item Storage**: Each `MemoryItem` has an `embedding` field containing a dense vector representation of its summary.
2.  **Category Indexing**: Each `MemoryCategory` has an `embedding` field for category-level search.
3.  **Query Matching**: User queries are embedded and compared against stored embeddings using cosine similarity.

The system supports multiple embedding clients and backends, including OpenAI, Doubao (with multimodal support), and OpenRouter. Storage backends range from high-performance PostgreSQL with `pgvector` to local SQLite and In-Memory brute-force implementations.

Sources: [src/memu/llm/http_client.py:80-102](), [src/memu/embedding/http_client.py:27-58](), [src/memu/database/inmemory/vector.py:56-91]()

---

## Embedding Clients

memU provides two primary client implementations for generating embeddings: `OpenAIEmbeddingSDKClient` and `HTTPEmbeddingClient`.

### OpenAI SDK Client
The `OpenAIEmbeddingSDKClient` utilizes the official `openai` Python library. It includes built-in batching logic to handle provider limits.

- **Batching**: Automatically splits large input lists into chunks of `batch_size` (default 25) [src/memu/embedding/openai_sdk.py:12-16]().
- **Implementation**: Calls `client.embeddings.create` and casts the response data to `list[float]` [src/memu/embedding/openai_sdk.py:30-43]().

### HTTP Client and Backends
The `HTTPEmbeddingClient` is a flexible, lightweight alternative that communicates directly via HTTP. It uses a strategy pattern with `EmbeddingBackend` classes to handle different API schemas.

| Backend | Provider String | Endpoint | Features |
| :--- | :--- | :--- | :--- |
| `OpenAIEmbeddingBackend` | `"openai"` | `/embeddings` | Standard OpenAI schema [src/memu/embedding/backends/openai.py:8-18]() |
| `DoubaoEmbeddingBackend` | `"doubao"` | `/api/v3/embeddings` | Support for `encoding_format: float` and multimodal [src/memu/embedding/backends/doubao.py:31-44]() |
| `_OpenRouterEmbeddingBackend` | `"openrouter"` | `/api/v1/embeddings` | OpenAI-compatible via OpenRouter [src/memu/llm/http_client.py:57-67]() |

**Multimodal Support (Doubao)**:
The `DoubaoEmbeddingBackend` supports a specialized `embed_multimodal` method that accepts text, `image_url`, and `video_url` inputs [src/memu/embedding/http_client.py:78-139](). It uses the `DoubaoMultimodalEmbeddingInput` helper to format payloads for the `/multimodal` endpoint [src/memu/embedding/backends/doubao.py:8-29]().

Sources: [src/memu/embedding/openai_sdk.py:9-43](), [src/memu/embedding/http_client.py:21-24](), [src/memu/embedding/backends/doubao.py:31-71]()

---

## Embedding Generation Flow

```mermaid
flowchart TD
    TEXT["Text Input<br/>(item summary or query)"]
    MEM_SERV["MemoryService<br/>(via LLMProfilesConfig)"]
    
    subgraph "Embedding Clients"
        SDK["OpenAIEmbeddingSDKClient<br/>(Official SDK)"]
        HTTP["HTTPEmbeddingClient<br/>(Direct HTTP)"]
    end
    
    subgraph "Backends"
        OAI_B["OpenAIEmbeddingBackend"]
        DB_B["DoubaoEmbeddingBackend"]
        OR_B["_OpenRouterEmbeddingBackend"]
    end

    TEXT --> MEM_SERV
    MEM_SERV --> SDK
    MEM_SERV --> HTTP
    
    HTTP --> OAI_B
    HTTP --> DB_B
    HTTP --> OR_B
    
    OAI_B --> VEC["Vector<br/>list[float]"]
    DB_B --> VEC
    OR_B --> VEC
    SDK --> VEC
```

Sources: [src/memu/embedding/http_client.py:21-24](), [src/memu/embedding/openai_sdk.py:19-43](), [src/memu/llm/http_client.py:72-77]()

---

## Vector Search and Salience Scoring

memU implements vector search logic in `src/memu/database/inmemory/vector.py`, which is shared by the In-Memory and SQLite repository backends.

### Cosine Similarity
Similarity is calculated using `numpy` for vectorized performance. The `cosine_topk` function performs an O(n) top-k selection using `np.argpartition` [src/memu/database/inmemory/vector.py:56-91]().

### Salience Scoring Formula
The `salience_score` function implements a multi-factor ranking algorithm that combines semantic relevance with importance and freshness.

**Formula**: `score = similarity * reinforcement_factor * recency_factor`

1.  **Reinforcement Factor**: `math.log(reinforcement_count + 1)`. This logarithmic scaling prevents frequently repeated facts from completely dominating the search results [src/memu/database/inmemory/vector.py:42]().
2.  **Recency Factor**: `math.exp(-0.693 * days_ago / recency_decay_days)`. This implements an exponential half-life decay. After `recency_decay_days` (default 30), the factor is approximately 0.5 [src/memu/database/inmemory/vector.py:44-51]().

```python
# From src/memu/database/inmemory/vector.py:16-53
def salience_score(
    similarity: float,
    reinforcement_count: int,
    last_reinforced_at: datetime | None,
    recency_decay_days: float = 30.0,
) -> float:
    reinforcement_factor = math.log(reinforcement_count + 1)
    # ... recency calculation ...
    return similarity * reinforcement_factor * recency_factor
```

Sources: [src/memu/database/inmemory/vector.py:11-53](), [src/memu/database/inmemory/vector.py:94-127]()

---

## Retrieval Implementation

The system bridges Natural Language queries to Code Entities through the following flow:

```mermaid
flowchart LR
    USER_QUERY["User Query Text"]
    MS["MemoryService"]
    EC["HTTPEmbeddingClient"]
    DB["Database Backend"]
    
    subgraph "Vector Search Functions"
        CTK["cosine_topk()"]
        CTKS["cosine_topk_salience()"]
    end

    USER_QUERY --> MS
    MS --> EC
    EC -- "embed()" --> VEC["query_vec: list[float]"]
    VEC --> DB
    DB -- "ranking='similarity'" --> CTK
    DB -- "ranking='salience'" --> CTKS
    
    CTK --> RESULTS["Top-K Hits"]
    CTKS --> RESULTS
```

### Brute-Force vs pgvector
- **Brute-Force (SQLite/In-Memory)**: Uses `cosine_topk_salience` which iterates through the corpus, calculates cosine similarity for each item, applies salience factors, and sorts the results [src/memu/database/inmemory/vector.py:94-127]().
- **pgvector (PostgreSQL)**: Offloads similarity calculation to the database using the `<=>` (cosine distance) operator. Salience scoring is typically applied as a post-processing step or integrated into the SQL query if the `extra` metadata fields are indexed.

Sources: [src/memu/database/inmemory/vector.py:56-127](), [src/memu/embedding/http_client.py:60-76]()

---

## Configuration

The embedding behavior is configured via `LLMProfilesConfig`. Users can specify a specific profile for embeddings or rely on the default profile's `embed_model`.

| Parameter | Description |
| :--- | :--- |
| `provider` | The backend provider (e.g., `"openai"`, `"doubao"`) |
| `embed_model` | The specific model ID (e.g., `"text-embedding-3-small"`) |
| `base_url` | API endpoint base URL |
| `batch_size` | Number of inputs per request (SDK client only) |

Sources: [src/memu/llm/http_client.py:83-118](), [src/memu/embedding/openai_sdk.py:12-17]()

---

# Page: Storage Layer Architecture

# Storage Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sqlite.md](docs/sqlite.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/__init__.py](src/memu/database/__init__.py)
- [src/memu/database/factory.py](src/memu/database/factory.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/inmemory/repositories/memory_category_repo.py](src/memu/database/inmemory/repositories/memory_category_repo.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/database/postgres/migration.py](src/memu/database/postgres/migration.py)
- [src/memu/database/postgres/models.py](src/memu/database/postgres/models.py)
- [src/memu/database/postgres/postgres.py](src/memu/database/postgres/postgres.py)
- [src/memu/database/postgres/repositories/memory_category_repo.py](src/memu/database/postgres/repositories/memory_category_repo.py)
- [src/memu/database/repositories/memory_category.py](src/memu/database/repositories/memory_category.py)
- [src/memu/database/sqlite/__init__.py](src/memu/database/sqlite/__init__.py)
- [src/memu/database/sqlite/models.py](src/memu/database/sqlite/models.py)
- [src/memu/database/sqlite/repositories/__init__.py](src/memu/database/sqlite/repositories/__init__.py)
- [src/memu/database/sqlite/repositories/base.py](src/memu/database/sqlite/repositories/base.py)
- [src/memu/database/sqlite/repositories/category_item_repo.py](src/memu/database/sqlite/repositories/category_item_repo.py)
- [tests/test_postgres_migration_config.py](tests/test_postgres_migration_config.py)

</details>



## Purpose and Scope

This document provides a deep dive into memU's storage layer architecture, covering the repository pattern abstraction, triple backend implementations (In-Memory, PostgreSQL, and SQLite), dynamic model generation for multi-tenancy, and vector indexing strategies. It details how the `Database` protocol enables seamless switching between providers while maintaining strict tenant isolation through scope model propagation.

Sources: [src/memu/database/factory.py:15-43](), [src/memu/database/interfaces.py:61-118]()

---

## Repository Pattern and Abstraction

memU implements a clean repository abstraction that decouples application logic from storage implementations. This pattern enables switching between transient in-memory storage for testing, lightweight SQLite for local edge use, and PostgreSQL for production without changing application code.

### Database Protocol

The `Database` protocol defines the contract that all storage backends must implement. Each database instance exposes four repository interfaces and maintains state for cached access.

| Component | Interface | Purpose |
|-----------|-----------|---------|
| `resource_repo` | `ResourceRepo` | CRUD operations for `Resource` entities [src/memu/database/repositories/resource.py:9-12]() |
| `memory_category_repo` | `MemoryCategoryRepo` | CRUD operations for `MemoryCategory` entities [src/memu/database/repositories/memory_category.py:10-34]() |
| `memory_item_repo` | `MemoryItemRepo` | CRUD operations for `MemoryItem` entities with vector search [src/memu/database/repositories/memory_item.py:10-14]() |
| `category_item_repo` | `CategoryItemRepo` | Manages many-to-many relationships between categories and items [src/memu/database/repositories/category_item.py:9-12]() |

### System Entity Mapping

The following diagram bridges the Natural Language Space (System Concepts) to the Code Entity Space (Implementation Classes).

**Title: Storage Layer Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        MEM["Memory Item"]
        CAT["Memory Category"]
        SRC["Raw Resource"]
        REL["Category Assignment"]
    end
    
    subgraph "Code Entity Space (Protocols)"
        MIR["MemoryItemRepo"]
        MCR["MemoryCategoryRepo"]
        RR["ResourceRepo"]
        CIR["CategoryItemRepo"]
    end

    subgraph "Concrete Implementations (Postgres Example)"
        PGMIR["PostgresMemoryItemRepo"]
        PGMCR["PostgresMemoryCategoryRepo"]
        PGRR["PostgresResourceRepo"]
        PGCIR["PostgresCategoryItemRepo"]
    end

    MEM --- MIR
    CAT --- MCR
    SRC --- RR
    REL --- CIR

    MIR --> PGMIR
    MCR --> PGMCR
    RR --> PGRR
    CIR --> PGCIR
```
Sources: [src/memu/database/interfaces.py:61-118](), [src/memu/database/repositories/memory_category.py:10-34]()

---

## Database Providers

memU supports three primary providers via the `build_database` factory [src/memu/database/factory.py:15-43]().

### 1. In-Memory Backend
The in-memory implementation uses Python dictionaries for transient storage. It is the default provider and is ideal for unit tests and rapid prototyping.
- **State**: Managed via `InMemoryState` [src/memu/database/inmemory/state.py:10-15]().
- **Persistence**: None; data is lost on process restart.
- **Logic**: Uses `matches_where` helper for simple filtering [src/memu/database/inmemory/repositories/filter.py:9-12]().

### 2. SQLite Backend
Provides lightweight file-based persistence. Since SQLite lacks a native vector type, embeddings are serialized as JSON strings in the `embedding_json` column and parsed lazily via Python properties [src/memu/database/sqlite/models.py:56-76]().
- **Models**: `SQLiteResourceModel`, `SQLiteMemoryItemModel`, etc. [src/memu/database/sqlite/models.py:48-144]().
- **Storage**: Local `.db` file.

### 3. PostgreSQL Backend
Production-grade persistence using `SQLModel` and `pgvector`.
- **Vector Search**: Uses the `VECTOR` type for high-performance similarity search [src/memu/database/postgres/models.py:10-13]().
- **Migrations**: Managed via Alembic with automated `pgvector` extension checks [src/memu/database/postgres/migration.py:49-66]().

Sources: [src/memu/database/factory.py:28-40](), [src/memu/database/sqlite/models.py:1-144](), [src/memu/database/postgres/migration.py:35-87]()

---

## Dynamic Model Generation and Scope Propagation

memU uses **dynamic model generation** to support multi-tenancy. At initialization, the `MemoryService` accepts a `user_model` (a Pydantic `BaseModel`) which defines the "Scope" (e.g., `user_id`, `org_id`).

### Model Merging Process

The `build_scoped_models` function merges user-defined scope fields into core memU entities.

**Title: Dynamic Model Generation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        UM["User Model (e.g. DefaultUserModel)"]
        CM["Core SQLModel (e.g. MemoryItemModel)"]
    end

    subgraph "build_table_model() Logic"
        VAL["Validate No Field Overlap"]
        IDX["Generate ix_{table}__scope"]
        UNI["Generate ix_{table}__unique_scoped"]
        TYPE["type(MergedTable, (UM, CM), ...)"]
    end

    subgraph "Output Space (Database Schema)"
        TABLE["Scoped SQLModel Table"]
    end

    UM --> VAL
    CM --> VAL
    VAL --> IDX
    IDX --> UNI
    UNI --> TYPE
    TYPE --> TABLE
```
Sources: [src/memu/database/postgres/models.py:111-169](), [src/memu/database/sqlite/models.py:183-241]()

### Key Implementation Details:
- **Conflict Detection**: The system raises a `TypeError` if user scope fields conflict with core fields like `id` or `created_at` [src/memu/database/postgres/models.py:121-123]().
- **Indexing**: Composite indexes are automatically created on all scope fields to ensure query performance in multi-tenant environments [src/memu/database/postgres/models.py:130-131]().
- **Uniqueness**: Unique constraints (like category names) are automatically made "scope-unique" by prepending scope fields to the index [src/memu/database/postgres/models.py:132-134]().

---

## Schema Management and Migrations

For the PostgreSQL backend, memU uses Alembic to handle schema evolution.

### Migration Lifecycle
1. **Extension Check**: On startup, the system attempts `CREATE EXTENSION IF NOT EXISTS vector` [src/memu/database/postgres/migration.py:53]().
2. **Table Creation**: If `ddl_mode="create"`, `metadata.create_all(engine)` is called to initialize missing tables [src/memu/database/postgres/migration.py:69]().
3. **Alembic Upgrade**: The system runs `command.upgrade(cfg, "head")` to apply any pending incremental migrations [src/memu/database/postgres/migration.py:85]().

### Scope-Aware Migrations
Because table models are generated dynamically based on the `user_model`, the Alembic configuration must be scope-aware. The `make_alembic_config` function injects the `scope_model` into the Alembic environment attributes [src/memu/database/postgres/migration.py:27-32]().

Sources: [src/memu/database/postgres/migration.py:35-87](), [src/memu/database/postgres/postgres.py:46-57]()

---

## Data Flow: Persistence Example

When `MemoryService.memorize()` is called, the data flows through the storage layer as follows:

1. **Service Layer**: Receives data and `user_data` (scope values) [src/memu/app/service.py:49-80]().
2. **Repository**: `get_or_create_category` is called. It builds a filter including both the category name and the scope fields from `user_data` [src/memu/database/postgres/repositories/memory_category_repo.py:77-79]().
3. **ORM Layer**: SQLModel executes a `select` with the composite scope filters [src/memu/database/postgres/repositories/memory_category_repo.py:80]().
4. **Cache Update**: On successful write, the repository updates the local `self.categories` dictionary for fast subsequent retrieval [src/memu/database/postgres/repositories/memory_category_repo.py:157-159]().

Sources: [src/memu/database/postgres/repositories/memory_category_repo.py:65-109](), [src/memu/app/service.py:49-80]()

---

# Page: LLM Interception System

# LLM Interception System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/__init__.py](src/memu/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/embedding/http_client.py](src/memu/embedding/http_client.py)
- [src/memu/llm/http_client.py](src/memu/llm/http_client.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)

</details>



## Purpose and Scope

The LLM Interception System provides a hook-based mechanism for intercepting LLM API calls throughout the MemU pipeline. This system enables monitoring, logging, request/response modification, and error handling without modifying core workflow logic. Interceptors can be registered at the `MemoryService` level and are automatically applied to all LLM operations across memorization, retrieval, and CRUD workflows.

This page covers the interception API, hook registration, execution order, metadata propagation, and usage tracking. For information about LLM client abstractions and provider configuration, see [8.3](). For workflow system details, see [8.4]().

**Sources:** [src/memu/llm/wrapper.py:1-14](), [src/memu/app/service.py:1-100]()

---

## Architecture Overview

The interception system consists of three main components: the `LLMInterceptorRegistry` that manages registered hooks, the `LLMClientWrapper` that wraps actual LLM clients and applies interceptors, and the `MemoryService` registration API that provides a user-facing interface.

The system uses `LLMCallContext` to pass execution details to interceptors and `LLMUsage` to capture performance and token data.

Title: LLM Interception Architecture
```mermaid
graph TB
    subgraph "User Code"
        USER["Application Code"]
    end
    
    subgraph "MemoryService API"
        REGISTER_BEFORE["intercept_before_llm_call()"]
        REGISTER_AFTER["intercept_after_llm_call()"]
        REGISTER_ERROR["intercept_on_error_llm_call()"]
    end
    
    subgraph "Registry Layer"
        REGISTRY["LLMInterceptorRegistry"]
        HANDLE["LLMInterceptorHandle"]
    end
    
    subgraph "Wrapper Layer"
        WRAPPER["LLMClientWrapper"]
        CONTEXT["LLMCallContext<br/>operation, step_id, trace_id, tags"]
        BASE_CLIENT["Base LLM Client<br/>OpenAISDKClient or HTTPLLMClient"]
    end
    
    subgraph "Workflow Execution"
        STEP["WorkflowStep.execute()"]
        LLM_CALL["client.chat() or client.embed()"]
    end
    
    USER --> REGISTER_BEFORE
    USER --> REGISTER_AFTER
    USER --> REGISTER_ERROR
    
    REGISTER_BEFORE --> REGISTRY
    REGISTER_AFTER --> REGISTRY
    REGISTER_ERROR --> REGISTRY
    
    REGISTRY --> HANDLE
    
    STEP --> LLM_CALL
    LLM_CALL --> WRAPPER
    
    WRAPPER --> CONTEXT
    WRAPPER --> REGISTRY
    WRAPPER --> BASE_CLIENT
    
    BASE_CLIENT -.actual API call.-> LLM_CALL
```

**Sources:** [src/memu/llm/wrapper.py:18-27](), [src/memu/llm/wrapper.py:128-135](), [src/memu/llm/wrapper.py:99-106]()

---

## Interceptor Types

Three types of interceptors can be registered, each serving a distinct purpose in the LLM call lifecycle:

| Interceptor Type | Method | Execution Point | Primary Use Cases |
|------------------|--------|-----------------|-------------------|
| **Before** | `intercept_before_llm_call()` | Before LLM API request | Request modification, parameter validation, pre-logging |
| **After** | `intercept_after_llm_call()` | After successful response | Response processing, metrics collection, usage tracking |
| **Error** | `intercept_on_error_llm_call()` | On exception during call | Error handling, retry logic, fallback responses |

**Sources:** [src/memu/llm/wrapper.py:141-169]()

---

## Data Models and Metadata

The system relies on several frozen dataclasses to ensure consistent data propagation through the interception chain.

### LLMCallContext
`LLMCallContext` provides the "Who, Where, and How" of the call. It is constructed for every invocation.
- `profile`: The LLM profile name (e.g., "gpt-4o").
- `request_id`: A unique UUID for the specific call.
- `operation`: The high-level workflow (e.g., `memorize`).
- `step_id`: The specific `WorkflowStep` identifier.

### LLMUsage
`LLMUsage` captures best-effort token usage and latency extraction from provider responses.
- `input_tokens` / `output_tokens`: Raw token counts.
- `latency_ms`: Duration of the API call.
- `cached_input_tokens`: Tokens served from provider cache (if supported).

**Sources:** [src/memu/llm/wrapper.py:18-27](), [src/memu/llm/wrapper.py:49-59]()

---

## Filtering with LLMCallFilter

The `where` parameter in registration methods can accept an `LLMCallFilter` or a custom callable. This allows interceptors to target specific models, providers, or workflow steps.

Title: Interceptor Filtering Logic
```mermaid
graph LR
    subgraph "Code Entities"
        FILTER["LLMCallFilter"]
        MATCH["LLMCallFilter.matches()"]
        CTX["LLMCallContext"]
    end

    subgraph "Filter Criteria"
        OPS["operations: set"]
        STEPS["step_ids: set"]
        PROVS["providers: set"]
        MODELS["models: set"]
    end

    CTX --> MATCH
    FILTER --> OPS
    FILTER --> STEPS
    FILTER --> PROVS
    FILTER --> MODELS
    OPS & STEPS & PROVS & MODELS --> MATCH
    MATCH -- "True/False" --> EXEC["Execute Interceptor"]
```

**Sources:** [src/memu/llm/wrapper.py:62-86]()

---

## Interceptor Function Signatures

Interceptors are asynchronous callables. They can return modified values to influence the rest of the chain.

### Before Interceptor
```python
async def before_hook(
    ctx: LLMCallContext,
    req: LLMRequestView
) -> LLMRequestView | None:
    # Modify req.content or req.metadata here
    return modified_req 
```

### After Interceptor
```python
async def after_hook(
    ctx: LLMCallContext,
    req: LLMRequestView,
    res: LLMResponseView,
    usage: LLMUsage
) -> LLMResponseView | None:
    # Log usage.total_tokens or modify res.content
    return None # Proceed with original
```

**Sources:** [src/memu/llm/wrapper.py:141-169]()

---

## Token Usage Extraction

The `LLMClientWrapper` performs "best-effort" extraction of token usage from raw provider responses. It handles variations between the `OpenAISDKClient` (which returns `ChatCompletion` objects) and the `HTTPLLMClient` (which returns raw JSON dictionaries).

1. **OpenAI SDK**: Accesses `response.usage` fields directly [src/memu/llm/openai_sdk.py:62-64]().
2. **HTTP Backends**: Parsed from the JSON response body using keys like `usage`, `prompt_tokens`, and `completion_tokens` [src/memu/llm/http_client.py:143-146]().
3. **Latency**: Calculated using `time.perf_counter()` around the core call site in the wrapper.

**Sources:** [src/memu/llm/wrapper.py:49-59](), [src/memu/llm/http_client.py:143-146](), [src/memu/llm/openai_sdk.py:158-160]()

---

## Priority and Execution Order

Interceptors are executed based on their `priority` (descending) and registration `order` (ascending).

1. **Before Interceptors**: High priority runs first to allow early request modification.
2. **After Interceptors**: High priority runs first to allow early response processing.
3. **Error Interceptors**: Executed if the base client or a "Before" interceptor raises an exception. If an error interceptor returns a non-`None` value, the error is suppressed, and that value is returned as the call result.

**Sources:** [src/memu/llm/wrapper.py:186-202](), [src/memu/llm/wrapper.py:205-215]()

---

## Summary of Key Classes

| Class | Role | Source |
|-------|------|--------|
| `LLMClientWrapper` | The proxy that triggers interceptors and measures latency. | [src/memu/llm/wrapper.py:218]() |
| `LLMInterceptorRegistry` | Thread-safe storage for registered hooks. | [src/memu/llm/wrapper.py:128]() |
| `LLMCallContext` | Immutable snapshot of the call environment. | [src/memu/llm/wrapper.py:18]() |
| `LLMCallFilter` | Logic for conditional interceptor execution. | [src/memu/llm/wrapper.py:62]() |
| `LLMUsage` | Standardized container for token and performance metrics. | [src/memu/llm/wrapper.py:49]() |

**Sources:** [src/memu/llm/wrapper.py:1-250]()

---

# Page: Tool Memory and Statistics

# Tool Memory and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)

</details>



This document details the **Tool Memory** system, a specialized memory type designed to track tool usage patterns, execution results, and performance statistics in memU. Tool memory enables agents to learn from their tool invocation history and make data-driven decisions about tool selection based on past success rates, performance metrics, and usage context.

For information about general memory types (profile, event, skill), see [Memory Types and Salience](#2.5). For details on the overall memory extraction pipeline, see [Memory Processing Pipeline](#7.1).

---

## Purpose and Architecture

Tool memory serves as a **learning layer** for agent tool usage. Unlike profile or event memories that capture static facts or temporal occurrences, tool memories track:

- **Usage patterns**: When and why specific tools were invoked.
- **Execution results**: Success/failure outcomes with context.
- **Performance metrics**: Time costs, token consumption, quality scores.
- **Retrieval hints**: `when_to_use` fields for smart context assembly.

This specialized memory type is declared in the `MemoryType` literal [src/memu/database/models.py:12]() and is fully integrated into the memorize/retrieve pipelines via specialized prompts [src/memu/prompts/memory_type/tool.py:1-121]().

**Sources:** [src/memu/database/models.py:12](), [src/memu/prompts/memory_type/tool.py:1-121]()

---

## Data Model Architecture

### ToolCallResult Model

The `ToolCallResult` class represents a single tool invocation with comprehensive tracking:

```mermaid
classDiagram
    class ToolCallResult {
        +str tool_name
        +dict|str input
        +str output
        +bool success
        +float time_cost
        +int token_cost
        +float score
        +str call_hash
        +datetime created_at
        +generate_hash() str
        +ensure_hash() None
    }
    
    class MemoryItem {
        +str id
        +str memory_type
        +str summary
        +dict extra
        +list~float~ embedding
        +datetime created_at
    }
    
    MemoryItem "1" *-- "0..*" ToolCallResult : "stores in extra.tool_calls"
```

**Field Descriptions:**

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `tool_name` | `str` | Name of the invoked tool | (required) |
| `input` | `dict\|str` | Tool input parameters | `""` |
| `output` | `str` | Tool output result | `""` |
| `success` | `bool` | Invocation success status | `True` |
| `time_cost` | `float` | Execution time in seconds | `0.0` |
| `token_cost` | `int` | Token consumption (-1 if unknown) | `-1` |
| `score` | `float` | Quality score (0.0-1.0) | `0.0` |
| `call_hash` | `str` | MD5 hash for deduplication | `""` |
| `created_at` | `datetime` | Timestamp of invocation | (auto) |

**Hash Generation:**

The `generate_hash()` method [src/memu/database/models.py:56-60]() creates an MD5 hash from `tool_name`, `input`, and `output`. This enables deduplication of identical tool calls. The `ensure_hash()` method [src/memu/database/models.py:62-65]() automatically generates the hash if `call_hash` is empty.

**Sources:** [src/memu/database/models.py:43-66](), [tests/test_tool_memory.py:54-125]()

---

## Storage in MemoryItem.extra

Tool memories are stored as `MemoryItem` records with `memory_type="tool"`. The `extra` field (a JSON dict) contains specialized fields for tool history and metadata.

```mermaid
graph TB
    subgraph "MemoryItem (memory_type='tool')"
        MI["MemoryItem<br/>id, summary, embedding"]
        EXTRA["extra: dict"]
    end
    
    subgraph "Tool-Specific Fields in extra"
        WHEN["when_to_use: str<br/>(retrieval hint)"]
        META["metadata: dict<br/>(tool_name, avg_success_rate)"]
        CALLS["tool_calls: list[dict]<br/>(serialized ToolCallResult)"]
    end
    
    MI --> EXTRA
    EXTRA --> WHEN
    EXTRA --> META
    EXTRA --> CALLS
    
    CALLS --> TC1["ToolCallResult dict 1"]
    CALLS --> TC2["ToolCallResult dict 2"]
    CALLS --> TC3["ToolCallResult dict N"]
```

### Field Definitions in extra

As documented in [src/memu/database/models.py:90-93]():

| Field | Type | Purpose |
|-------|------|---------|
| `when_to_use` | `str` | Hint for when this memory should be retrieved during query routing |
| `metadata` | `dict` | Type-specific metadata (e.g., `tool_name`, `avg_success_rate`) |
| `tool_calls` | `list[dict]` | Tool call history (serialized `ToolCallResult` objects) |

**Sources:** [src/memu/database/models.py:76-94](), [tests/test_tool_memory.py:137-151]()

---

## Tool Call Management API

The `src/memu/utils/tool.py` module provides utility functions for managing tool calls within memory items.

```mermaid
graph LR
    subgraph "Tool Utility Functions"
        GET["get_tool_calls(item)<br/>→ list[dict]"]
        SET["set_tool_calls(item, calls)<br/>→ None"]
        ADD["add_tool_call(item, call)<br/>→ None"]
        STATS["get_tool_statistics(item, recent_n)<br/>→ dict"]
    end
    
    ITEM["MemoryItem<br/>(memory_type='tool')"]
    
    ITEM --> GET
    SET --> ITEM
    ADD --> ITEM
    ITEM --> STATS
    
    ADD --> VALIDATE["Validate<br/>memory_type=='tool'"]
    ADD --> HASH["ensure_hash()"]
    ADD --> APPEND["Append to<br/>extra.tool_calls"]
```

### add_tool_call(item, tool_call)

Appends a single `ToolCallResult` to a tool memory's call history.

**Function:** [src/memu/utils/tool.py:36-52]()

**Behavior:**
1. Validates that `item.memory_type == "tool"` (raises `ValueError` otherwise) [src/memu/utils/tool.py:46-48]().
2. Calls `tool_call.ensure_hash()` to generate `call_hash` if missing [src/memu/utils/tool.py:49]().
3. Serializes the `ToolCallResult` to dict via `model_dump()` and appends to `item.extra["tool_calls"]` [src/memu/utils/tool.py:50-52]().

---

### get_tool_statistics(item, recent_n)

Calculates aggregate statistics over the most recent N tool calls in a memory item.

**Function:** [src/memu/utils/tool.py:55-102]()

**Returns:** `dict[str, Any]` with the following metrics:

| Metric | Type | Calculation |
|--------|------|-------------|
| `total_calls` | `int` | Total number of tool calls stored |
| `recent_calls_analyzed` | `int` | Number of calls included in analysis |
| `avg_time_cost` | `float` | Mean time_cost across recent calls (rounded to 3 decimals) |
| `success_rate` | `float` | Proportion of successful calls (rounded to 4 decimals) |
| `avg_score` | `float` | Mean quality score (rounded to 3 decimals) |
| `avg_token_cost` | `float` | Mean token consumption, excluding unknown (-1) costs |

**Sources:** [src/memu/utils/tool.py:36-102](), [tests/test_tool_memory.py:153-281]()

---

## Tool Memory Extraction Pipeline

Tool memories are extracted during the memorize pipeline's `extract_items` step. The system uses specialized prompt blocks to identify tool usage patterns from logs or execution traces.

```mermaid
graph TB
    INPUT["Resource<br/>(agent logs/<br/>tool traces)"]
    
    INPUT --> PREPROCESS["Step 2:<br/>preprocess_multimodal"]
    PREPROCESS --> EXTRACT["Step 3:<br/>extract_items"]
    
    EXTRACT --> PROMPT["LLM with<br/>Tool Memory Prompt"]
    
    subgraph "Tool Memory Prompt Blocks"
        OBJ["OBJECTIVE:<br/>Extract tool usage<br/>patterns"]
        WF["WORKFLOW:<br/>Identify tool calls,<br/>inputs, outputs"]
        RULES["RULES:<br/>- Capture success/failure<br/>- Include when_to_use<br/>- Focus on learnings"]
        OUT["OUTPUT:<br/>XML with memory,<br/>when_to_use, categories"]
    end
    
    PROMPT --> OBJ
    PROMPT --> WF
    PROMPT --> RULES
    PROMPT --> OUT
    
    PROMPT --> XML["<memory><br/>  <content>Tool usage pattern</content><br/>  <when_to_use>Hint</when_to_use><br/>  <categories>...</categories><br/></memory>"]
    
    XML --> PARSE["Parse XML<br/>to MemoryItem"]
    PARSE --> STORE["MemoryItem<br/>memory_type='tool'<br/>extra.when_to_use"]
```

### Prompt Structure

The tool memory prompt [src/memu/prompts/memory_type/tool.py:102-110]() consists of several blocks defined in `src/memu/prompts/memory_type/tool.py`:

1. **OBJECTIVE** (lines 1-4): Defines the extractor role as a "Professional Tool Memory Extractor".
2. **WORKFLOW** (lines 6-17): Outlines the identification of tool calls, inputs, and outputs.
3. **RULES** (lines 19-43): Specifies what to extract (successful patterns, failures with lessons learned) and what not to extract (trivial calls).
4. **OUTPUT** (lines 50-62): Defines the XML format requiring `<content>`, `<when_to_use>`, and `<categories>`.
5. **EXAMPLES** (lines 64-93): Demonstrates extraction from a log showing both successful reads and `FileNotFoundError` scenarios.

**Sources:** [src/memu/prompts/memory_type/tool.py:1-121]()

---

## Integration with Repository Layer

Repositories handle the specialized creation of tool items by mapping `tool_record` fields into the `extra` dictionary.

**SQLite Implementation:**
The `SQLiteMemoryItemRepo` (and others) maps `when_to_use`, `metadata`, and `tool_calls` from the `tool_record` into the database's `extra` JSON field [src/memu/database/sqlite/repositories/memory_item_repo.py:133-142]().

**PostgreSQL Implementation:**
The `PostgresMemoryItemRepo` similarly populates the `extra` dict during `create_item` [src/memu/database/postgres/repositories/memory_item_repo.py:133-142]().

**Sources:** [src/memu/database/sqlite/repositories/memory_item_repo.py:133-142](), [src/memu/database/postgres/repositories/memory_item_repo.py:133-142]()

---

## Testing and Validation

The test suite [tests/test_tool_memory.py:1-328]() provides comprehensive coverage for the tool memory lifecycle:

- **Deduplication**: Tests `generate_hash` to ensure identical tool calls produce matching MD5 digests [tests/test_tool_memory.py:74-101]().
- **Validation**: Ensures `add_tool_call` raises `ValueError` if called on non-tool memory types [tests/test_tool_memory.py:177-192]().
- **Statistics**: Verifies the accuracy of `get_tool_statistics` for time cost, success rate, and token cost averages [tests/test_tool_memory.py:211-281]().

**Sources:** [tests/test_tool_memory.py:1-328]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/langgraph_integration.md](docs/langgraph_integration.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [examples/getting_started_robust.py](examples/getting_started_robust.py)
- [examples/langgraph_demo.py](examples/langgraph_demo.py)
- [src/memu/client/__init__.py](src/memu/client/__init__.py)
- [src/memu/client/openai_wrapper.py](src/memu/client/openai_wrapper.py)
- [src/memu/integrations/__init__.py](src/memu/integrations/__init__.py)
- [src/memu/integrations/langgraph.py](src/memu/integrations/langgraph.py)
- [tests/integrations/test_langgraph.py](tests/integrations/test_langgraph.py)

</details>



This page documents the integration layer of memU, which provides adapters for popular AI frameworks and LLM clients. These integrations allow developers to add long-term memory to agents with minimal code changes by wrapping existing clients or exposing memU capabilities as standard tools.

## LangGraph Integration

The LangGraph integration provides a seamless adapter to expose memU's core operations—`memorize` and `retrieve`—as standard LangChain/LangGraph tools [docs/langgraph_integration.md:1-11](). This enables agents to persist information and recall it across sessions using memU as a long-term memory backend.

### MemULangGraphTools Adapter

The `MemULangGraphTools` class acts as the bridge between the `MemoryService` and the LangChain ecosystem [src/memu/integrations/langgraph.py:53-58](). It produces `StructuredTool` objects that are fully typed and compatible with LangGraph's `ToolNode` [src/memu/integrations/langgraph.py:105-111]().

#### Tool: save_memory
This tool persists text, conversation snippets, or facts associated with a specific user [src/memu/integrations/langgraph.py:109-110]().
- **Implementation**: It creates a temporary file to hold the content and calls `memory_service.memorize` with the `modality="conversation"` [src/memu/integrations/langgraph.py:76-91]().
- **Input Schema**: `SaveRecallInput` (fields: `content`, `user_id`, `metadata`) [src/memu/integrations/langgraph.py:33-39]().

#### Tool: search_memory
This tool retrieves relevant memories based on semantic search queries [src/memu/integrations/langgraph.py:161-162]().
- **Implementation**: It constructs a query list and a `where` filter (containing the `user_id`), then calls `memory_service.retrieve` [src/memu/integrations/langgraph.py:123-134]().
- **Input Schema**: `SearchRecallInput` (fields: `query`, `user_id`, `limit`, `metadata_filter`, `min_relevance_score`) [src/memu/integrations/langgraph.py:41-51]().

### Data Flow: LangGraph Tool Execution

The following diagram illustrates how a LangGraph agent interacts with memU through the tool adapter.

**LangGraph to memU Tool Flow**
```mermaid
sequenceDiagram
    participant Agent as "LangGraph Agent"
    participant Tool as "save_memory (StructuredTool)"
    participant Adapter as "MemULangGraphTools"
    participant Service as "MemoryService"
    participant FS as "Temporary Storage"

    Agent->>Tool: ainvoke({"content": "...", "user_id": "123"})
    Tool->>Adapter: _save(content, user_id)
    Adapter->>FS: Write content to uuid.txt
    Adapter->>Service: memorize(resource_url=file_path, user={"user_id": "123"})
    Service-->>Adapter: Task Acknowledged
    Adapter->>FS: os.remove(file_path)
    Adapter-->>Tool: "Memory saved successfully"
    Tool-->>Agent: ToolOutput
```
**Sources:** [src/memu/integrations/langgraph.py:73-111](), [docs/langgraph_integration.md:21-70]()

---

## OpenAI Client Wrapper

The OpenAI client wrapper provides an "auto-recall" mechanism. It wraps a standard OpenAI client so that every call to `chat.completions.create` automatically triggers a memory retrieval and injects relevant context into the prompt before it reaches the LLM [src/memu/client/openai_wrapper.py:1-6]().

### MemuOpenAIWrapper Components

The wrapper is implemented as a nested proxy system:
1.  **`MemuOpenAIWrapper`**: Proxies the main OpenAI client and replaces the `chat` attribute [src/memu/client/openai_wrapper.py:155-211]().
2.  **`MemuChat`**: Proxies the `chat` namespace and replaces the `completions` attribute [src/memu/client/openai_wrapper.py:130-153]().
3.  **`MemuChatCompletions`**: The core logic handler that intercepts `create` and `acreate` calls [src/memu/client/openai_wrapper.py:17-124]().

### Automatic Memory Injection Process

When `create()` or `acreate()` is called, the wrapper performs the following steps:
1.  **Query Extraction**: It extracts the most recent user message from the `messages` list [src/memu/client/openai_wrapper.py:34-46]().
2.  **Retrieval**: It calls `MemoryService.retrieve` using the extracted query and the configured `user_data` (e.g., `user_id`) [src/memu/client/openai_wrapper.py:73-83]().
3.  **Prompt Augmentation**: If memories are found, it formats them into a `<memu_context>` block and appends them to the system message (or inserts a new system message at index 0) [src/memu/client/openai_wrapper.py:48-71]().
4.  **Upstream Call**: It calls the original OpenAI `chat.completions.create` with the modified message list [src/memu/client/openai_wrapper.py:108]().

### Implementation: Natural Language to Code Entity Space

This diagram maps the conceptual "Auto-Recall" feature to the specific classes and methods in the `memu.client` module.

**Auto-Recall Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query: 'What is my favorite drink?'"]
        MemoryContext["Recalled Context: '- User likes Espresso'"]
    end

    subgraph "Code Entity Space (src/memu/client/)"
        Wrapper["MemuOpenAIWrapper"]
        ChatProxy["MemuChat"]
        CompProxy["MemuChatCompletions"]
        
        Extract["_extract_user_query()"]
        Retrieve["_retrieve_memories()"]
        Inject["_inject_memories()"]
    end

    UserQuery --> Extract
    Extract --> Retrieve
    Retrieve --> Inject
    Inject --> MemoryContext
    
    Wrapper -- "wraps" --> ChatProxy
    ChatProxy -- "wraps" --> CompProxy
    CompProxy -- "contains" --> Extract
    CompProxy -- "contains" --> Retrieve
    CompProxy -- "contains" --> Inject
```
**Sources:** [src/memu/client/openai_wrapper.py:17-211](), [src/memu/client/__init__.py:1-22]()

---

## Technical Details

### Dependency Management
The integrations are designed to be optional.
- **LangGraph**: Requires `langchain-core` and `langgraph`. If these are missing, the integration raises a descriptive `ImportError` [src/memu/integrations/langgraph.py:18-22]().
- **OpenAI**: Designed to wrap the standard `openai` library but uses `TYPE_CHECKING` and generic attribute proxying (`__getattr__`) to remain flexible [src/memu/client/openai_wrapper.py:125-127]().

### Sync/Async Handling in OpenAI Wrapper
Since the standard OpenAI client is synchronous but `MemoryService.retrieve` is asynchronous, the `MemuChatCompletions.create` method includes logic to run the async retrieval within a sync context using `asyncio.run` or `loop.run_until_complete` [src/memu/client/openai_wrapper.py:85-103]().

### Tool Configuration Table

| Tool Name | Class | Purpose | Primary Dependency |
| :--- | :--- | :--- | :--- |
| `save_memory` | `MemULangGraphTools` | Persist facts/conversations | `langchain-core` |
| `search_memory` | `MemULangGraphTools` | Semantic retrieval | `langchain-core` |
| `wrap_openai` | `MemuOpenAIWrapper` | Transparent context injection | `openai` |

**Sources:** [src/memu/integrations/langgraph.py:66-71](), [src/memu/client/openai_wrapper.py:155-177](), [docs/langgraph_integration.md:74-91]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the memU system, focusing on component relationships, deployment models, and the configuration-driven design. It covers the core service orchestration, LLM client abstraction, storage backends, and workflow execution infrastructure.

For detailed information about specific subsystems:
- For overall design principles and ADRs, see [Overall System Design](#8.1)
- For the Rust performance layer, see [Python-Rust Hybrid Architecture](#8.2)
- For LLM provider integration, see [LLM Client Abstraction](#8.3)
- For the workflow engine, see [Workflow System](#8.4)

---

## Deployment Models

memU supports two primary deployment models: **Cloud** (hosted service) and **Self-Hosted** (direct SDK integration). Both models share the same core system but differ in how they expose the memory service.

```mermaid
graph TB
    subgraph "Cloud Deployment"
        CLOUD_API["memU Cloud API<br/>api.memu.so"]
        MEMU_SERVER["memu-server<br/>FastAPI REST endpoints"]
        
        CLOUD_API --> MEMU_SERVER
    end
    
    subgraph "Self-Hosted Deployment"
        SDK_APP["Application Code"]
        SDK_IMPORT["from memu.app import MemoryService"]
    end
    
    subgraph "Core memU System"
        MS["MemoryService<br/>src/memu/app/service.py"]
        
        MS --> WORKFLOWS["Workflow Pipelines"]
        MS --> LLM_LAYER["LLM Client Layer"]
        MS --> DB_LAYER["Storage Backends"]
    end
    
    MEMU_SERVER --> MS
    SDK_APP --> SDK_IMPORT
    SDK_IMPORT --> MS
    
    WORKFLOWS --> MEMO["memorize pipeline"]
    WORKFLOWS --> RETR["retrieve_rag pipeline"]
    WORKFLOWS --> CRUD["CRUD pipelines"]
```

**Sources:** [docs/architecture.md:5-30](), [src/memu/app/service.py:49-60]()

---

## MemoryService: Composition Root

The `MemoryService` class ([src/memu/app/service.py:49-60]()) serves as the central orchestrator, combining three mixin classes and managing all subsystems through lazy initialization and dependency injection.

```mermaid
graph TB
    MS["MemoryService"]
    
    subgraph "Mixin Classes"
        MEMO_MIX["MemorizeMixin<br/>src/memu/app/memorize.py"]
        RETR_MIX["RetrieveMixin<br/>src/memu/app/retrieve.py"]
        CRUD_MIX["CRUDMixin<br/>src/memu/app/crud.py"]
    end
    
    subgraph "Configuration Models"
        LLM_PROF["LLMProfilesConfig"]
        MEMO_CFG["MemorizeConfig"]
        RETR_CFG["RetrieveConfig"]
        DB_CFG["DatabaseConfig"]
        USER_CFG["UserConfig"]
        BLOB_CFG["BlobConfig"]
    end
    
    subgraph "Managed Subsystems"
        DB["Database<br/>build_database()"]
        LLM_CLIENTS["_llm_clients: dict<br/>Lazy-initialized cache"]
        WF_RUNNER["_workflow_runner<br/>WorkflowRunner"]
        PIPELINES["_pipelines<br/>PipelineManager"]
        FS["fs: LocalFS<br/>Blob storage"]
    end
    
    MS --> MEMO_MIX
    MS --> RETR_MIX
    MS --> CRUD_MIX
    
    MS --> LLM_PROF
    MS --> MEMO_CFG
    MS --> RETR_CFG
    MS --> DB_CFG
    MS --> USER_CFG
    MS --> BLOB_CFG
    
    MS --> DB
    MS --> LLM_CLIENTS
    MS --> WF_RUNNER
    MS --> PIPELINES
    MS --> FS
```

**Key responsibilities:**
- **Configuration validation** ([src/memu/app/service.py:61-68]()): Validates all configuration models on initialization.
- **Lazy LLM client creation** ([src/memu/app/service.py:137-151]()): Clients instantiated on first use via `_get_llm_base_client()`.
- **Database factory delegation** ([src/memu/app/service.py:77-80]()): Uses `build_database()` to construct storage backend.
- **Pipeline registration** ([src/memu/app/service.py:95]()): Registers standard pipelines in `_register_pipelines()`.

**Sources:** [src/memu/app/service.py:49-96](), [AGENTS.md:9-12]()

---

## Configuration-Driven Architecture

All system behavior is controlled by Pydantic configuration models ([src/memu/app/settings.py]()). This enables zero-code changes for switching providers, storage backends, or retrieval methods.

| Config Class | Purpose | Key Fields |
|--------------|---------|------------|
| `LLMProfilesConfig` | Profile management | `profiles`, `default` |
| `LLMConfig` | Provider settings | `provider`, `base_url`, `chat_model`, `client_backend` |
| `DatabaseConfig` | Storage settings | `metadata_store`, `vector_index` |
| `UserConfig` | Data scoping | `model` (merged into records) |
| `MemorizeConfig` | Extraction logic | `memory_types`, `memory_categories` |

**User Scope Propagation:**
As defined in [ADR 0003](docs/adr/0003-user-scope-in-data-model.md:1-20), `UserConfig.model` is merged into all persisted entities. This ensures that fields like `user_id` or `agent_id` are first-class columns in the database, enabling strict data isolation.

**Sources:** [src/memu/app/settings.py:67-322](), [docs/adr/0003-user-scope-in-data-model.md:12-18]()

---

## LLM Client Abstraction Layer

The LLM client layer provides a unified interface across multiple providers through three backends defined in `LLMConfig.client_backend` ([src/memu/app/settings.py:110-113]()):

1. **`sdk`**: Official OpenAI SDK wrapper ([src/memu/app/service.py:102-110]()).
2. **`httpx`**: Provider-adapted HTTP backend supporting OpenAI, Doubao, Grok, and OpenRouter ([src/memu/app/service.py:111-119]()).
3. **`lazyllm_backend`**: Adapter for LazyLLM sources ([src/memu/app/service.py:120-132]()).

For details on backends and proxy support, see [LLM Client Abstraction](#8.3).

---

## Storage Layer Architecture

Storage is abstracted through a `Database` protocol with four specific repositories: `ResourceRepo`, `MemoryItemRepo`, `MemoryCategoryRepo`, and `CategoryItemRepo` ([docs/architecture.md:115-120]()).

```mermaid
graph LR
    subgraph "Factory"
        F["build_database()"]
    end
    
    subgraph "Backends"
        IM["inmemory<br/>Brute-force similarity"]
        SQ["sqlite<br/>JSON-based vectors"]
        PG["postgres<br/>pgvector native search"]
    end
    
    F -->|config.provider| IM
    F -->|config.provider| SQ
    F -->|config.provider| PG
```

**Vector Strategy:**
- **Postgres**: Uses `pgvector` for native distance queries ([ADR 0002](docs/adr/0002-pluggable-storage-and-vector-strategy.md:20-29)).
- **SQLite/InMemory**: Uses local brute-force cosine similarity ([docs/architecture.md:126-128]()).

**Sources:** [src/memu/database/factory.py:24-30](), [docs/adr/0002-pluggable-storage-and-vector-strategy.md:18-29]()

---

## Workflow Execution System

Core operations like `memorize` and `retrieve` are modeled as named pipelines composed of ordered `WorkflowStep` units ([ADR 0001](docs/adr/0001-workflow-pipeline-architecture.md:14-20)).

- **`PipelineManager`**: Manages registration and runtime mutation of pipelines ([src/memu/workflow/pipeline.py]()).
- **`WorkflowRunner`**: Executes the steps. The default is `LocalWorkflowRunner` ([src/memu/workflow/runner.py:13]()).
- **`WorkflowStep`**: Defines the work unit with `requires` and `produces` keys for state validation ([src/memu/workflow/step.py]()).

For the full list of the 8 named pipelines and execution details, see [Workflow System](#8.4).

**Sources:** [docs/adr/0001-workflow-pipeline-architecture.md:1-20](), [src/memu/app/service.py:89-95]()

---

# Page: Overall System Design

# Overall System Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of the memU system, covering its major components, deployment topologies, and interaction patterns. It maps high-level system concepts to concrete code entities to help developers understand how components fit together.

The architecture is built around the **composition-root pattern**, where `MemoryService` [src/memu/app/service.py:49-50]() serves as the central hub that wires together configuration, storage, LLM clients, and workflow execution.

**Sources:** [docs/architecture.md:3-8](), [src/memu/app/service.py:49-60]()

---

## System Topology

memU follows a modular architecture that supports pluggable storage and LLM backends. The system is designed around a "memory as file system" abstraction, implemented via a three-layer persistence model.

### High-Level Architecture
The following diagram bridges the Natural Language concepts (Input/Query) to the Code Entity Space (Service, Pipelines, Repositories).

```mermaid
flowchart TD
  INPUT["Input Resource / Query"] --> MS["MemoryService<br/>(src/memu/app/service.py)"]
  MS --> WP["Workflow Pipelines<br/>(src/memu/workflow/pipeline.py)"]
  WP --> LLMC["LLM Clients<br/>(src/memu/llm/*)"]
  WP --> REPO["Database Repositories<br/>(src/memu/database/interfaces.py)"]
  
  subgraph "Data Entities (Code Models)"
    REPO --> R["Resource<br/>(src/memu/database/models.py)"]
    REPO --> MI["MemoryItem<br/>(src/memu/database/models.py)"]
    REPO --> MC["MemoryCategory<br/>(src/memu/database/models.py)"]
    REPO --> CI["CategoryItem<br/>(src/memu/database/models.py)"]
  end
```

**Sources:** [docs/architecture.md:9-30](), [src/memu/app/service.py:49-96]()

---

## Core Runtime Components

### MemoryService as Composition Root

The `MemoryService` class [src/memu/app/service.py:49-50]() is the primary entry point for the SDK. It inherits from three mixins to provide its public API:
*   `MemorizeMixin`: Implements the `memorize()` ingestion flow [src/memu/app/service.py:49]().
*   `RetrieveMixin`: Implements the `retrieve()` query flow [src/memu/app/service.py:49]().
*   `CRUDMixin`: Provides direct manipulation of memory records (create, update, delete, list) [src/memu/app/service.py:49]().

During initialization, it constructs the storage backend via `build_database()` [src/memu/app/service.py:77-80]() and prepares the `PipelineManager` for workflow execution [src/memu/app/service.py:91-95]().

**Sources:** [src/memu/app/service.py:49-96](), [docs/architecture.md:34-51]()

### Workflow Engine

All major operations in memU are modeled as **Workflow Pipelines** [docs/adr/0001-workflow-pipeline-architecture.md:1-21](). This ensures that complex multi-stage tasks like `memorize` are observable and customizable.

*   **WorkflowStep**: A discrete unit of execution with `requires` and `produces` state keys [src/memu/workflow/step.py:17-25]().
*   **WorkflowRunner**: An abstraction (defaulting to `LocalWorkflowRunner`) that executes steps sequentially [src/memu/workflow/runner.py:13-28]().
*   **PipelineManager**: Manages the registration and runtime mutation (insert/replace/remove) of pipelines [src/memu/workflow/pipeline.py:34]().

**Sources:** [src/memu/workflow/step.py:17-48](), [src/memu/workflow/runner.py:28-40](), [docs/adr/0001-workflow-pipeline-architecture.md:12-20]()

---

## LLM Infrastructure

LLM access is profile-based, allowing different models to be used for different tasks (e.g., a cheap model for summarization and a high-quality model for extraction).

```mermaid
graph LR
    subgraph "LLM Client Selection"
        MS_GET["MemoryService._get_llm_base_client()"]
        FACTORY["MemoryService._init_llm_client()"]
    end

    subgraph "Code Implementations (src/memu/llm/*)"
        SDK["OpenAISDKClient<br/>(openai_sdk.py)"]
        HTTP["HTTPLLMClient<br/>(http_client.py)"]
        LAZY["LazyLLMClient<br/>(lazyllm_client.py)"]
    end

    MS_GET --> FACTORY
    FACTORY --> SDK
    FACTORY --> HTTP
    FACTORY --> LAZY
```

The service uses an **Interception System** to wrap these clients [src/memu/app/service.py:168-185](), enabling logging, usage tracking, and error handling via `LLMInterceptorRegistry` [src/memu/llm/wrapper.py:31-32]().

**Sources:** [src/memu/app/service.py:97-151](), [docs/architecture.md:138-152]()

---

## Storage Layer Architecture

memU employs a pluggable storage strategy defined by the `Database` protocol [src/memu/database/interfaces.py:25](). This allows the system to scale from zero-setup local development to production-grade PostgreSQL deployments.

### Pluggable Backends
1.  **InMemory**: In-process state using dictionaries, suitable for testing [docs/adr/0002-pluggable-storage-and-vector-strategy.md:20]().
2.  **SQLite**: File-based persistence using SQLModel, storing embeddings as JSON with brute-force similarity [docs/adr/0002-pluggable-storage-and-vector-strategy.md:21]().
3.  **PostgreSQL**: Production backend with `pgvector` support for scalable similarity search [docs/adr/0002-pluggable-storage-and-vector-strategy.md:22]().

### User Scope Propagation
A critical design decision (**ADR 0003**) is embedding user scope (e.g., `user_id`) directly into the data models [docs/adr/0003-user-scope-in-data-model.md:12-15](). The `UserConfig.model` is merged with core records so that every memory item is natively associated with a specific owner, ensuring strict data isolation at the database level [docs/adr/0003-user-scope-in-data-model.md:22-26]().

**Sources:** [docs/adr/0002-pluggable-storage-and-vector-strategy.md:1-29](), [docs/adr/0003-user-scope-in-data-model.md:1-20](), [src/memu/database/factory.py:77-80]()

---

## Data Model & Salience

The system organizes data into a hierarchical structure:
*   **Resource**: Raw artifacts (chat logs, docs) [docs/architecture.md:13]().
*   **MemoryItem**: Atomic, extracted memories with associated embeddings [docs/architecture.md:14]().
*   **MemoryCategory**: High-level groupings (e.g., "Personal Info", "Work Life") [docs/architecture.md:15]().

### Salience-Aware Ranking
When retrieving items, memU can rank results using a **Salience** strategy [src/memu/app/settings.py:160-163](). This combines:
1.  **Semantic Similarity**: Vector distance to the query.
2.  **Reinforcement**: Frequency of similar memories being ingested.
3.  **Recency**: Exponential decay based on `recency_decay_days` (default 30) [src/memu/app/settings.py:164-167]().

**Sources:** [docs/architecture.md:11-17](), [src/memu/app/settings.py:151-168](), [AGENTS.md:39-40]()

---

## Implementation Summary Table

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Composition Root** | `MemoryService` [src/memu/app/service.py:49]() | Orchestrates config, storage, and workflows. |
| **Workflow Runner** | `LocalWorkflowRunner` [src/memu/workflow/runner.py:28]() | Executes pipeline steps sequentially. |
| **Storage Factory** | `build_database` [src/memu/database/factory.py:77]() | Instantiates the correct backend (SQLite/PG/InMem). |
| **Config Registry** | `LLMProfilesConfig` [src/memu/app/settings.py:7-11]() | Manages model routing and provider settings. |
| **Pipeline Manager** | `PipelineManager` [src/memu/workflow/pipeline.py:34]() | Validates and stores named execution flows. |

**Sources:** [src/memu/app/service.py:49-96](), [src/memu/workflow/runner.py:28-40](), [src/memu/app/settings.py:102-127]()

---

# Page: Python-Rust Hybrid Architecture

# Python-Rust Hybrid Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.python-version](.python-version)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains the Python-Rust hybrid architecture of memU, focusing on the build system configuration, the `memu._core` Rust module, and the multi-platform compilation pipeline. This page covers the technical implementation of the maturin-based build process and how Python and Rust components are integrated.

For information about the overall system design and component relationships, see section 8.1. For details on the LLM client implementations (which are pure Python), see section 8.3.

## Architecture Overview

memU uses a **Python-first architecture with a Rust core module** for performance-critical operations. The build system is managed by **maturin**, a tool specifically designed for building and publishing Rust-based Python packages.

### System Component Map
The following diagram bridges the natural language architecture concepts to specific code entities and configurations.

**Diagram: Hybrid Architecture Component Mapping**
```mermaid
graph TB
    subgraph "Python Space (src/memu)"
        PY_PKG["Python Package [memu]"]
        CLI["Server CLI [memu.server.cli:main]"]
    end
    
    subgraph "Rust Native Space (memu._core)"
        CORE_MOD["Native Extension [_core]"]
        RUST_LOGIC["Rust Implementation Logic"]
    end
    
    subgraph "Build & Orchestration"
        MATURIN_CFG["Maturin Config [tool.maturin]"]
        PYPROJ["Project Metadata [pyproject.toml]"]
        RELEASE_WF["Release Workflow [release-please.yml]"]
    end

    PYPROJ -- "Defines Backend" --> MATURIN_CFG
    MATURIN_CFG -- "Compiles To" --> CORE_MOD
    CORE_MOD -- "Imported By" --> PY_PKG
    PYPROJ -- "Defines Entrypoint" --> CLI
    RELEASE_WF -- "Triggers Build" --> MATURIN_CFG

    style CORE_MOD stroke-dasharray: 5 5
```
**Sources:** [pyproject.toml:33-40](), [pyproject.toml:80](), [.github/workflows/release-please.yml:82-83]()

## Maturin Build System

### Configuration

The build system is configured in `pyproject.toml` using the maturin backend. This configuration defines how the Rust code is compiled and where the resulting binary is placed within the Python package structure.

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `build-system.requires` | `["maturin>=1.0,<2.0"]` | Declares maturin as the build backend requirement [pyproject.toml:34]() |
| `build-system.build-backend` | `"maturin"` | Specifies maturin as the PEP 517 build backend [pyproject.toml:35]() |
| `tool.maturin.module-name` | `"memu._core"` | Names the compiled Rust extension module [pyproject.toml:38]() |
| `tool.maturin.python-packages` | `["memu"]` | Lists Python packages to include in the wheel [pyproject.toml:39]() |
| `tool.maturin.python-source` | `"src"` | Specifies the root directory for Python source [pyproject.toml:40]() |

**Sources:** [pyproject.toml:33-40]()

### Build Backend Selection

The `[build-system]` section at [pyproject.toml:33-35]() declares maturin as the build backend. This instructs tools like `pip` or `uv` to use maturin for compiling the native components. Maturin handles the complexities of calling `cargo` (the Rust package manager) and packaging the resulting shared objects (`.so` or `.pyd` files) into a Python wheel.

## The `memu._core` Rust Module

### Module Naming and Structure

The Rust extension is exposed as `memu._core` within the installed Python package. This naming is strictly controlled via `tool.maturin.module-name` at [pyproject.toml:38](). 

While the high-level API (e.g., `MemoryService`) is written in Python, performance-intensive tasks or low-level integrations are handled by this native core. 

**Diagram: Import and Execution Flow**
```mermaid
graph LR
    subgraph "Python Runtime"
        APP["Application Code"]
        MEMU_PY["memu (Python)"]
    end
    
    subgraph "Native Layer"
        CORE_BIN["memu._core (Rust Binary)"]
    end
    
    APP -- "Calls" --> MEMU_PY
    MEMU_PY -- "import _core" --> CORE_BIN
    CORE_BIN -- "Returns Data" --> MEMU_PY
```
**Sources:** [pyproject.toml:38-40]()

### Python-Source Configuration

The `python-source = "src"` directive at [pyproject.toml:40]() instructs maturin to look for Python packages in the `src/` directory. Combined with `python-packages = ["memu"]` at [pyproject.toml:39](), maturin packages:

- All Python code from `src/memu/`
- The compiled Rust extension as `memu._core`

This results in a **unified package** where Python modules and the Rust extension coexist under the same `memu` namespace.

## Multi-Platform Build Pipeline

### Supported Platforms

The release pipeline builds wheels for five platform targets to ensure broad compatibility.

| Platform | OS Runner | Architecture | Rust Target | Maturin Args |
|----------|-----------|--------------|-------------|--------------|
| Linux x86_64 | `ubuntu-latest` | x86_64 | `x86_64-unknown-linux-gnu` | `--compatibility manylinux_2_39` |
| Linux ARM64 | `ubuntu-latest` | aarch64 | `aarch64-unknown-linux-gnu` | `--compatibility manylinux_2_39` |
| macOS Intel | `macos-15-intel` | x86_64 | (native) | (none) |
| macOS Apple Silicon | `macos-latest` | aarch64 | (native) | (none) |
| Windows | `windows-latest` | x86_64 | (native) | (none) |

**Sources:** [.github/workflows/release-please.yml:34-59]()

### Build Workflow Architecture

The build process is automated via GitHub Actions, triggered by the `release-please` workflow.

**Diagram: Release Build Pipeline**
```mermaid
flowchart TD
    RP_TRIGGER["Release Created [release-please]"] --> BUILD_WHEELS["Job: build-wheels"]
    RP_TRIGGER --> BUILD_SDIST["Job: build-sdist"]
    
    subgraph "Wheel Matrix"
        LINUX_X64["Linux x86_64"]
        LINUX_ARM["Linux ARM64"]
        MAC_ARM["macOS aarch64"]
        WIN_X64["Windows x86_64"]
    end
    
    BUILD_WHEELS --> LINUX_X64
    BUILD_WHEELS --> LINUX_ARM
    
    LINUX_ARM -- "Requires" --> CROSS_ENV["aarch64-linux-gnu-gcc"]
    
    LINUX_X64 -- "maturin build" --> WHL_ARTIFACT["Wheel (.whl)"]
    BUILD_SDIST -- "maturin sdist" --> SDIST_ARTIFACT["Source Dist (.tar.gz)"]
    
    WHL_ARTIFACT --> PUBLISH["Job: publish (PyPI)"]
    SDIST_ARTIFACT --> PUBLISH
```
**Sources:** [.github/workflows/release-please.yml:26-161]()

### Cross-Compilation for Linux ARM64

The Linux ARM64 build requires additional setup to enable cross-compilation from x86_64 runners:

1. **Install cross-compilation toolchain** at [.github/workflows/release-please.yml:76-80]():
   ```bash
   sudo apt-get install -y gcc-aarch64-linux-gnu g++-aarch64-linux-gnu
   ```

2. **Set linker environment variable** at [.github/workflows/release-please.yml:85]():
   ```bash
   CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-linux-gnu-gcc
   ```

3. **Specify target in maturin build** at [.github/workflows/release-please.yml:83]():
   ```bash
   uvx maturin build --release --target aarch64-unknown-linux-gnu
   ```

**Sources:** [.github/workflows/release-please.yml:76-85]()

## Python Version Requirements

### Minimum Python Version

The package requires Python 3.13 or later, as specified in [pyproject.toml:10](). This is enforced across the build and test pipelines.

- **Build pipeline**: All matrix jobs use Python 3.13 at [.github/workflows/release-please.yml:39,44,49,54,59]().
- **CI builds**: The test matrix uses Python 3.13 at [.github/workflows/build.yml:11]().
- **Project configuration**: Explicitly specified in [.python-version:1]().

**Sources:** [pyproject.toml:10](), [.python-version:1](), [.github/workflows/release-please.yml:39](), [.github/workflows/build.yml:11]()

## Development Workflow

### Local Development Build

For local development, the build process uses `uv sync` which handles the compilation of the Rust extension automatically based on the `pyproject.toml` configuration.

1. **Sync dependencies**: `uv sync --frozen` at [.github/workflows/build.yml:28]().
2. **Build Verification**: The CI workflow runs `uv run make test` at [.github/workflows/build.yml:35]() which exercises both Python and native code.

### CI Build Verification

The continuous integration workflow at `.github/workflows/build.yml` verifies builds on every push:

1. **Setup**: Install `uv` and Python 3.13.
2. **Sync**: `uv sync --frozen` installs dependencies and builds the native extension.
3. **Style checks**: `uv run make check` validates code quality.
4. **Tests**: `uv run make test` runs the full test suite.

**Sources:** [.github/workflows/build.yml:1-36]()

## Artifact Distribution

### Wheel File Naming

Built wheels follow the naming convention: `memu_py-{version}-cp313-cp313-{platform}.whl`. The version is sourced from [pyproject.toml:3]().

### Source Distribution

The source distribution (sdist) is built using `uvx maturin sdist` at [.github/workflows/release-please.yml:114](). This allows users on platforms without pre-built wheels to compile the Rust extension locally, provided they have a Rust toolchain installed.

**Sources:** [.github/workflows/release-please.yml:94-121](), [pyproject.toml:1-3]()

---

# Page: LLM Client Abstraction

# LLM Client Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/grok.md](docs/integrations/grok.md)
- [docs/providers/grok.md](docs/providers/grok.md)
- [examples/example_5_with_lazyllm_client.py](examples/example_5_with_lazyllm_client.py)
- [src/memu/__init__.py](src/memu/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/embedding/http_client.py](src/memu/embedding/http_client.py)
- [src/memu/llm/backends/__init__.py](src/memu/llm/backends/__init__.py)
- [src/memu/llm/backends/grok.py](src/memu/llm/backends/grok.py)
- [src/memu/llm/http_client.py](src/memu/llm/http_client.py)
- [src/memu/llm/lazyllm_client.py](src/memu/llm/lazyllm_client.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [tests/llm/test_grok_provider.py](tests/llm/test_grok_provider.py)
- [tests/test_lazyllm.py](tests/test_lazyllm.py)

</details>



## Purpose and Scope

This document describes MemU's pluggable LLM client architecture, which enables the system to interface with various LLM providers through a unified abstraction layer. The system supports multiple backend implementations, including an OpenAI SDK-based client, a flexible HTTP-based client for custom endpoints (supporting Grok, Doubao, and OpenRouter), and a framework-integrated `LazyLLMClient`.

The abstraction handles chat completions, vision analysis, embeddings, and audio transcription across diverse backends while supporting HTTP proxy configurations for restricted environments.

---

## Abstraction Overview

MemU's LLM client abstraction decouples core memory operations from specific provider implementations. This allows the system to:

1.  **Switch Backends:** Transition between `sdk`, `httpx`, and `lazyllm_backend` via configuration [src/memu/app/settings.py:41-58]().
2.  **Support Diverse Providers:** Native handling for OpenAI, xAI (Grok), Doubao (ByteDance), and OpenRouter [src/memu/llm/http_client.py:72-77]().
3.  **Unified Interface:** Maintain a consistent API for `summarize()`, `embed()`, `vision()`, and `transcribe()` regardless of the underlying protocol.
4.  **Proxy Support:** Global support for `MEMU_HTTP_PROXY` or standard `HTTP_PROXY` environment variables [src/memu/llm/http_client.py:19-20]().

**Architecture Diagram: LLM Backend Selection**

```mermaid
graph TB
    subgraph "Configuration [LLMConfig]"
        CFG["client_backend choice"]
    end
    
    subgraph "Client Factory [MemoryService.__init__]"
        FACTORY{"Backend?"}
        FACTORY -->|"'sdk'"| SDK["OpenAISDKClient<br/>(Official SDK)"]
        FACTORY -->|"'httpx'"| HTTP["HTTPLLMClient<br/>(Direct REST)"]
        FACTORY -->|"'lazyllm_backend'"| LAZY["LazyLLMClient<br/>(Framework Integrated)"]
    end

    subgraph "HTTP Backend Logic"
        HTTP --> B_FACTORY{"Provider?"}
        B_FACTORY -->|"openai"| B1["OpenAILLMBackend"]
        B_FACTORY -->|"grok"| B2["GrokBackend"]
        B_FACTORY -->|"doubao"| B3["DoubaoLLMBackend"]
        B_FACTORY -->|"openrouter"| B4["OpenRouterLLMBackend"]
    end

    SDK & HTTP & LAZY --> INTERFACE["Unified Client Methods:<br/>- chat/summarize()<br/>- embed()<br/>- vision()<br/>- transcribe()"]
```

Sources: [src/memu/app/service.py:51-71](), [src/memu/llm/http_client.py:72-77](), [src/memu/llm/lazyllm_client.py:9-15]()

---

## Implementation Variants

### 1. OpenAISDKClient
The SDK-based client wraps the official `openai` Python library. It is the recommended choice for standard OpenAI or Azure OpenAI deployments where official SDK stability and retry logic are preferred.

*   **File:** `src/memu/llm/openai_sdk.py`
*   **Key Feature:** Uses `AsyncOpenAI` for high-performance asynchronous calls [src/memu/llm/openai_sdk.py:37]().
*   **Batching:** Supports internal batching for embeddings to stay within provider limits [src/memu/llm/openai_sdk.py:164-170]().

### 2. HTTPLLMClient
A pure `httpx` implementation that communicates with REST endpoints. This is the most extensible client, using a "Backend" strategy pattern to handle provider-specific payload structures.

*   **File:** `src/memu/llm/http_client.py`
*   **Supported Backends:**
    *   **Grok (xAI):** Configured via `provider="grok"`, defaults to `https://api.x.ai/v1` [src/memu/llm/backends/grok.py:1]().
    *   **Doubao:** Specialized for ByteDance's Ark platform, supporting multimodal embeddings [src/memu/llm/backends/doubao.py:1]().
    *   **OpenRouter:** Routes to hundreds of models via a single OpenAI-compatible API [src/memu/llm/backends/openrouter.py:1]().
*   **Endpoint Overrides:** Allows remapping specific operations (e.g., routing `embeddings` to a different URL than `chat`) [src/memu/llm/http_client.py:103-110]().

### 3. LazyLLMClient
Integrates with the `LazyLLM` framework, allowing MemU to leverage LazyLLM's `OnlineModule` system for model discovery and management.

*   **File:** `src/memu/llm/lazyllm_client.py`
*   **Source Management:** Defines sources for `llm`, `vlm`, `embed`, and `stt` independently (defaulting to `qwen`) [src/memu/llm/lazyllm_client.py:12-33]().
*   **Async Bridge:** Uses `asyncio.to_thread` to wrap LazyLLM's synchronous calls [src/memu/llm/lazyllm_client.py:35-42]().

---

## Data Flow: LLM Interception and Metadata

All LLM calls are wrapped to support observability. The `LLMClientWrapper` (often referenced as `self.openai` in `MemoryService`) allows registering interceptors for logging, cost tracking, and debugging.

**Code Entity Diagram: LLM Call Wrapping**

```mermaid
graph LR
    subgraph "Service Layer"
        MS["MemoryService<br/>[service.py]"]
    end

    subgraph "Interception [llm/wrapper.py]"
        WRAP["LLMClientWrapper"]
        REG["LLMInterceptorRegistry"]
        CTX["LLMCallContext<br/>(request_id, trace_id, step_id)"]
    end

    subgraph "Concrete Clients"
        OC["OpenAISDKClient"]
        HC["HTTPLLMClient"]
        LC["LazyLLMClient"]
    end

    MS -->|"calls"| WRAP
    WRAP -->|"triggers"| REG
    REG -->|"before/after hooks"| CTX
    WRAP -->|"executes"| OC & HC & LC
```

Sources: [src/memu/llm/wrapper.py:18-27](), [src/memu/llm/wrapper.py:128-135](), [src/memu/app/service.py:51-71]()

---

## Configuration and Proxy Support

### LLMConfig Parameters
The `LLMConfig` Pydantic model governs client instantiation:

| Field | Description |
| :--- | :--- |
| `client_backend` | `"sdk"`, `"httpx"`, or `"lazyllm_backend"` [src/memu/app/settings.py:58]() |
| `provider` | Provider string for HTTP backend (e.g., `"grok"`, `"doubao"`) [src/memu/app/settings.py:42]() |
| `base_url` | Base API URL [src/memu/app/settings.py:43]() |
| `endpoint_overrides` | Dictionary to override specific paths like `/embeddings` [src/memu/app/settings.py:54]() |

### Proxy Configuration
The `HTTPLLMClient` and `HTTPEmbeddingClient` automatically detect proxy settings from the environment to support enterprise or firewalled environments.

1.  Checks `MEMU_HTTP_PROXY` [src/memu/llm/http_client.py:20]().
2.  Falls back to standard `HTTP_PROXY` or `HTTPS_PROXY` [src/memu/llm/http_client.py:20]().
3.  Applies the proxy to the underlying `httpx.AsyncClient` [src/memu/llm/http_client.py:154]().

---

## Usage in Workflows

LLM clients are primarily consumed by `WorkflowStep` handlers during the `memorize` and `retrieve` processes.

*   **Extraction:** `_memorize_extract_items` uses `chat` to parse raw text into XML-structured memory items [src/memu/app/memorize.py:117-130]().
*   **Preprocessing:** `_memorize_preprocess_multimodal` uses `vision` for images/videos and `transcribe` for audio [src/memu/app/memorize.py:107-115]().
*   **Retrieval:** `_rag_route_intention` uses the client to rewrite queries or decide if retrieval is necessary [src/memu/app/retrieve.py:108-116]().

**Sources:**
*   [src/memu/app/service.py:51-71]() - MemoryService client initialization.
*   [src/memu/llm/http_client.py:80-118]() - HTTPLLMClient implementation.
*   [src/memu/llm/openai_sdk.py:20-38]() - OpenAISDKClient implementation.
*   [src/memu/llm/lazyllm_client.py:9-33]() - LazyLLMClient implementation.
*   [src/memu/llm/wrapper.py:18-60]() - LLM Call metadata and context models.
*   [src/memu/app/memorize.py:97-166]() - Memorize workflow step definitions.
*   [src/memu/app/retrieve.py:106-163]() - Retrieve workflow step definitions.

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)

</details>



## Purpose and Scope

The Workflow System is the orchestration engine of memU. It provides a structured, declarative framework for executing multi-step processes like memorization and retrieval. By decoupling the execution logic (Handlers) from the sequence (Pipelines) and the execution strategy (Runners), the system achieves high extensibility and observability.

The system is built around the `WorkflowRunner` interface, the `PipelineManager` registry, and the `WorkflowStep` contract. It supports interceptors for cross-cutting concerns like logging and tracing.

---

## Core Components

### WorkflowStep

The `WorkflowStep` dataclass defines a single unit of work within a pipeline. It specifies not just the code to run, but the data contract required for that code to succeed.

| Field | Type | Description |
|-------|------|-------------|
| `step_id` | `str` | Unique identifier for the step (e.g., `"extract_items"`). |
| `role` | `str` | Semantic category (e.g., `"extract"`, `"preprocess"`). |
| `handler` | `WorkflowHandler` | The callable (sync or async) that executes the logic. |
| `requires` | `set[str]` | Keys that must exist in `WorkflowState` before execution. |
| `produces` | `set[str]` | Keys this step guarantees to add or update in the state. |
| `capabilities` | `set[str]` | System features required (e.g., `"llm"`, `"vision"`, `"db"`). |
| `config` | `dict[str, Any]` | Step-specific parameters passed via context. |

**Sources:** [src/memu/workflow/step.py:16-38](), [src/memu/workflow/step.py:68-72]()

### WorkflowState and Context

- **WorkflowState**: A `dict[str, Any]` that acts as the shared blackboard for a pipeline execution. Steps read inputs from it and write results back to it. [src/memu/workflow/step.py:11-11]()
- **WorkflowContext**: A read-only `Mapping[str, Any]` containing execution metadata like `step_id`, `trace_id`, and `workflow_name`. It is used for configuration and observability. [src/memu/workflow/step.py:12-12](), [src/memu/workflow/step.py:73-76]()

---

## Workflow Execution Architecture

The `WorkflowRunner` protocol defines how steps are orchestrated. The default implementation is `LocalWorkflowRunner`, which executes steps sequentially in the current process.

### Execution Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Request: 'Memorize this video'"]
    end

    subgraph "Code Entity Space: Workflow System"
        MS["MemoryService<br/>(app/service.py)"]
        WR["WorkflowRunner<br/>(workflow/runner.py)"]
        RS["run_steps<br/>(workflow/step.py)"]
        WStep["WorkflowStep<br/>(workflow/step.py)"]
        WIR["WorkflowInterceptorRegistry<br/>(workflow/interceptor.py)"]
    end

    REQ --> MS
    MS -->|"_run_workflow()"| WR
    WR -->|"run()"| RS
    RS -->|"1. before_interceptors"| WIR
    RS -->|"2. step.run(state, context)"| WStep
    WStep -->|"3. execute handler"| Handler["Step Handler<br/>(e.g. _memorize_extract_items)"]
    RS -->|"4. after_interceptors"| WIR
    RS -->|"5. next step..."| RS
```
**Sources:** [src/memu/workflow/runner.py:12-25](), [src/memu/workflow/step.py:50-101](), [src/memu/app/service.py:280-284]()

### Interceptor Integration

The `WorkflowInterceptorRegistry` allows attaching hooks to the execution lifecycle without modifying step handlers.

- **`register_before`**: Called before a step runs. Receives `WorkflowStepContext` and the current `WorkflowState`. [src/memu/workflow/interceptor.py:78-89]()
- **`register_after`**: Called after a step completes successfully. [src/memu/workflow/interceptor.py:91-102]()
- **`register_on_error`**: Triggered if a step raises an exception. [src/memu/workflow/interceptor.py:104-115]()

The `run_steps` function manages the snapshotting of interceptors and ensures they are executed in order (or reverse order for `after`/`on_error` hooks). [src/memu/workflow/step.py:86-101]()

---

## Pipeline Management

The `PipelineManager` is responsible for registering, building, and modifying named pipelines. It maintains a registry of `WorkflowStep` sequences and validates them against `available_capabilities`. [src/memu/workflow/pipeline.py:6-7]()

### The 8 Named Pipelines

`MemoryService` registers eight core pipelines during initialization via `_register_pipelines`.

| Pipeline Name | Purpose | Key Steps |
|---------------|---------|-----------|
| `memorize` | Standard 24/7 proactive memory ingestion. | `ingest`, `preprocess`, `extract`, `dedupe`, `categorize`, `persist` |
| `retrieve_rag` | Fast, vector-based similarity retrieval. | `route`, `category_search`, `item_search` |
| `retrieve_llm` | Reasoning-heavy retrieval with intent prediction. | `predict_intent`, `query_rewrite`, `llm_ranker` |
| `patch_create` | Direct manual creation of memory items. | `validate`, `persist` |
| `patch_update` | Targeted update of existing items. | `fetch`, `apply_patch`, `persist` |
| `patch_delete` | Removal of specific items or categories. | `verify`, `delete` |
| `crud_list_memory_items` | Filtered listing of memory items. | `query_db`, `format_output` |
| `crud_list_memory_categories` | Listing of memory categories. | `query_db`, `format_output` |

**Sources:** [src/memu/app/service.py:250-278](), [src/memu/app/service.py:91-95]()

---

## Technical Data Flow

The following diagram maps how configuration data and state flow through the internal classes during a `memorize()` call.

### Data Flow: MemoryService to WorkflowStep

```mermaid
graph LR
    subgraph "Initialization"
        Config["MemorizeConfig<br/>(app/settings.py)"]
        PM["PipelineManager<br/>(workflow/pipeline.py)"]
    end

    subgraph "Execution Context"
        State["WorkflowState<br/>(dict)"]
        Ctx["WorkflowContext<br/>(Mapping)"]
    end

    subgraph "Step Execution"
        Handler["_memorize_extract_items<br/>(app/memorize.py)"]
        LLM["LLMClientWrapper<br/>(llm/wrapper.py)"]
    end

    Config -->|"_register_pipelines()"| PM
    PM -->|"build()"| Steps["list[WorkflowStep]"]
    State -->|"passed to"| Handler
    Ctx -->|"contains step_config"| Handler
    Handler -->|"_get_step_llm_client()"| LLM
    LLM -->|"uses profile from context"| LLMCall["LLM Call"]
```
**Sources:** [src/memu/app/service.py:91-95](), [src/memu/workflow/step.py:40-47](), [src/memu/app/service.py:186-200]()

### Runner Resolution

The system supports multiple runner backends. While `local` is the default, others (like Temporal or Burr) can be registered via `register_workflow_runner`.

- **`resolve_workflow_runner(spec)`**: Converts a string (e.g., `"local"`) or a `WorkflowRunner` instance into the active runner. [src/memu/workflow/runner.py:61-82]()
- **`LocalWorkflowRunner`**: Simply calls `run_steps` from `memu.workflow.step`. [src/memu/workflow/runner.py:28-39]()

---

## Key Functions and Classes

### `run_steps`
The core execution loop. It iterates through a list of `WorkflowStep` objects, validates state keys, builds the `WorkflowStepContext`, and triggers interceptors.
- **Location**: `src/memu/workflow/step.py` [line 50-101]()
- **Behavior**: If a step's `requires` keys are missing from the `state`, it raises a `KeyError` before execution. [line 69-72]()

### `PipelineManager`
The registry for all workflows. It provides methods to modify pipelines at runtime, such as `insert_step_after` or `replace_step`.
- **Location**: `src/memu/workflow/pipeline.py`
- **Capability Check**: Ensures that steps requiring `"vision"` or `"llm"` can only be registered if the system provides those capabilities. [src/memu/app/service.py:91-94]()

### `WorkflowInterceptorRegistry`
A thread-safe registry for hooks.
- **Location**: `src/memu/workflow/interceptor.py` [line 56-165]()
- **Strict Mode**: If `strict=True`, exceptions in interceptors will crash the workflow; otherwise, they are logged and ignored. [line 74-76]()

**Sources:** [src/memu/workflow/step.py:50-101](), [src/memu/workflow/interceptor.py:56-165](), [src/memu/workflow/runner.py:28-82]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides comprehensive information for developers who want to contribute to the memU project, including setup instructions, development workflows, testing procedures, and release processes.

**Scope:** This page covers the overall development process and toolchain. For detailed information on specific aspects, see:
- **Project directory layout**: [Project Structure](#9.1)
- **Local build instructions**: [Building from Source](#9.2)
- **Contribution workflow**: [Contributing Guidelines](#9.3)
- **Test suite documentation**: [Testing and Quality Assurance](#9.4)
- **Release automation**: [Release Pipeline](#9.5)

---

## Development Prerequisites

memU requires the following tools and versions:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | `>=3.13` | Primary language runtime |
| Rust | `stable` | Builds `memu._core` native extension |
| uv | Latest | Python package and dependency management |
| maturin | `>=1.0,<2.0` | Python-Rust build backend |

**Optional dependencies:**
- PostgreSQL development libraries (for `postgres` extra: `pip install memu-py[postgres]`)
- LangGraph packages (for `langgraph` extra: `pip install memu-py[langgraph]`)
- Claude SDK (for `claude` extra: `pip install memu-py[claude]`)

**Sources:** [pyproject.toml:10-10](), [pyproject.toml:33-35](), [pyproject.toml:69-72]()

---

## Development Environment Setup

### Quick Start

```bash
# 1. Fork the repository on GitHub
# 2. Clone your fork locally
git clone https://github.com/YOUR_USERNAME/MemU.git
cd MemU

# 3. Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 4. Install development dependencies and pre-commit hooks
make install

# 5. Verify setup by running tests
make test
```

**Sources:** [CONTRIBUTING.md:28-42](), [pyproject.toml:10-10]()

### Dependency Groups

The project defines modular dependency groups in `pyproject.toml` to keep the environment lean.

```mermaid
graph TB
    ALL["All Dependencies"]
    CORE["Core Runtime<br/>(always installed)"]
    DEV["dev group"]
    DOCS["docs group"]
    LINT["lint group"]
    TEST["test group"]
    
    ALL --> CORE
    ALL --> DEV
    DEV --> DOCS
    DEV --> LINT
    DEV --> TEST
    
    CORE -.-> C1["defusedxml"]
    CORE -.-> C2["httpx"]
    CORE -.-> C3["numpy"]
    CORE -.-> C4["openai"]
    CORE -.-> C5["pydantic"]
    CORE -.-> C6["sqlmodel"]
    CORE -.-> C7["alembic"]
    CORE -.-> C8["pendulum"]
    CORE -.-> C9["langchain-core"]
    CORE -.-> C10["lazyllm"]
    
    DOCS -.-> D1["mkdocs"]
    DOCS -.-> D2["mkdocs-material"]
    DOCS -.-> D3["mkdocstrings"]
    
    LINT -.-> L1["deptry"]
    LINT -.-> L2["mypy"]
    LINT -.-> L3["pre-commit"]
    LINT -.-> L4["ruff"]
    
    TEST -.-> T1["pytest"]
    TEST -.-> T2["pytest-asyncio"]
    TEST -.-> T3["pytest-cov"]
```

**Sources:** [pyproject.toml:20-31](), [pyproject.toml:42-67]()

---

## Development Workflow Overview

The contribution process follows a standard fork-and-pull-request model with strict linting enforcement.

```mermaid
flowchart LR
    START["Developer<br/>Local Machine"]
    FORK["Fork & Clone<br/>GitHub Repo"]
    BRANCH["Create Branch<br/>feature/ or bugfix/"]
    
    subgraph LOCAL["Local Development Cycle"]
        EDIT["Edit Code<br/>src/memu/**/*.py"]
        TEST["Run Tests<br/>make test"]
        LINT["Check Style<br/>make check"]
    end
    
    COMMIT["Commit Changes<br/>Conventional Commits"]
    PUSH["Push to Fork"]
    PR["Open Pull Request<br/>to main branch"]
    
    subgraph CI["GitHub Actions CI"]
        CI_BUILD["build.yml<br/>Checks style & tests"]
        CI_PASS{Pass?}
    end
    
    REVIEW["Code Review<br/>Maintainers"]
    MERGE["Merge to main"]
    
    START --> FORK
    FORK --> BRANCH
    BRANCH --> EDIT
    EDIT --> TEST
    TEST --> LINT
    LINT --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> CI_BUILD
    CI_BUILD --> CI_PASS
    CI_PASS -->|Yes| REVIEW
    CI_PASS -->|No| EDIT
    REVIEW --> MERGE
```

**Sources:** [CONTRIBUTING.md:106-133](), [CONTRIBUTING.md:136-157]()

---

## Build System Architecture

memU uses a **Python-Rust hybrid architecture** built with `maturin`. This allows high-performance core logic in Rust while maintaining a clean Python interface.

```mermaid
graph TB
    subgraph "Source Components"
        PY_SRC["src/memu/**/*.py<br/>Python Logic"]
        RS_CORE["memu._core<br/>Rust Native Extension"]
        CLI["memu-server<br/>memu.server.cli:main"]
    end
    
    subgraph "Build System"
        MATURIN["maturin backend"]
        UV["uv package manager"]
    end
    
    subgraph "Distribution"
        WHEEL["Python Wheel<br/>(.whl)"]
        PYPI["PyPI Repository"]
    end
    
    PY_SRC --> MATURIN
    RS_CORE --> MATURIN
    MATURIN --> WHEEL
    UV --> MATURIN
    WHEEL --> PYPI
    CLI --> PY_SRC
```

### Key Build Configuration

**[tool.maturin]** section in `pyproject.toml`:
- `module-name`: `memu._core` [pyproject.toml:38-38]()
- `python-packages`: `["memu"]` [pyproject.toml:39-39]()
- `python-source`: `src` [pyproject.toml:40-40]()

**Sources:** [pyproject.toml:33-40](), [pyproject.toml:79-80]()

---

## Common Development Commands

The `Makefile` simplifies frequent development tasks.

| Command | Purpose | Underlying Tools |
|---------|---------|------------------|
| `make install` | Create venv and install dependencies | `uv sync`, `pre-commit install` |
| `make test` | Run tests with coverage | `pytest`, `pytest-cov` |
| `make check` | Run all quality checks | `uv lock`, `pre-commit`, `mypy`, `deptry` |

### Style Check Components

```bash
# Individual checks (called by make check)
uv run mypy src tests                  # Static type checking
uv run deptry src                      # Check for obsolete dependencies
uv run pre-commit run -a               # Linting and formatting (ruff)
```

**Sources:** [Makefile:1-23](), [CONTRIBUTING.md:44-50]()

---

## Code Quality Tools Configuration

### mypy (Type Checking)

Configuration in `[tool.mypy]` section:
- **Target**: Python 3.13 [pyproject.toml:88-88]()
- **Strictness**: `disallow_untyped_defs = true` [pyproject.toml:89-89]()
- **Overrides**: Relaxed for `tests/` [pyproject.toml:97-103]() and `memu.client.openai_wrapper` [pyproject.toml:112-116]().

### ruff (Linting and Formatting)

memU uses `ruff` with a 120-character line length [pyproject.toml:119-119]().
- **Selected Rules**: `YTT`, `S` (Bandit), `B` (Bugbear), `A`, `C4`, `T10`, `SIM`, `I` (Isort), `C90`, `E`, `W`, `F`, `PGH`, `UP`, `RUF`, `TRY` [pyproject.toml:123-154]().
- **Ignores**: `E501` (LineTooLong), `E731` (DoNotAssignLambda) [pyproject.toml:155-160]().

### pytest (Testing)

Configuration in `[tool.pytest.ini_options]`:
- **Paths**: `tests/` [pyproject.toml:177-177]()
- **Async**: `asyncio_mode = "auto"` [pyproject.toml:180-180]()
- **Coverage**: Measures `memu` package, skipping empty files [pyproject.toml:169-174]().

---

## Release Pipeline

The release process is automated via `release-please`.

1. **Versioning**: Managed by `release-please` based on conventional commits [CHANGELOG.md:1-3]().
2. **Artifacts**: Wheels and Source Distributions (`sdist`) are built using `maturin`.
3. **Distribution**: Packages are published to PyPI.
4. **CLI**: The `memu-server` entrypoint is registered for distribution [pyproject.toml:79-80]().

**Sources:** [pyproject.toml:1-40](), [CHANGELOG.md:1-10]()

---

## Detailed Development Sub-pages

For deeper technical details, please refer to the child pages:

- **[Project Structure](#9.1)** — Deep dive into the `src/memu` directory layout.
- **[Building from Source](#9.2)** — Step-by-step compilation and environment sync.
- **[Contributing Guidelines](#9.3)** — Detailed coding standards and PR templates.
- **[Testing and Quality Assurance](#9.4)** — Overview of the test suites and coverage reports.
- **[Release Pipeline](#9.5)** — Details on the GitHub Actions release workflow.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [pyproject.toml](pyproject.toml)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)

</details>



This page provides an overview of the MemU repository structure, explaining the organization of directories, modules, and key files. It describes how the Python and Rust components are arranged, where core functionality resides, and how the system is composed via the `MemoryService`.

For information about building the project from source, see [Building from Source (9.2)](). For details on the internal architecture and design patterns, see [System Architecture (8)]().

---

## Repository Layout

The MemU repository follows a standard Python package structure with Rust integration through Maturin. The project is organized into distinct areas for source code, tests, examples, configuration, and build artifacts.

### High-Level Directory Structure

```mermaid
graph TB
    ROOT["Repository Root"]
    SRC["src/<br/>Python source code"]
    MEMU["src/memu/<br/>Main package"]
    TESTS["tests/<br/>Test suite"]
    EXAMPLES["examples/<br/>Usage examples"]
    CONFIG["Configuration Files<br/>pyproject.toml"]
    ALEMBIC["alembic/<br/>Database migrations"]
    DOCS["Documentation<br/>README.md, CHANGELOG.md"]
    
    ROOT --> SRC
    ROOT --> TESTS
    ROOT --> EXAMPLES
    ROOT --> CONFIG
    ROOT --> ALEMBIC
    ROOT --> DOCS
    SRC --> MEMU
    
    MEMU --> APP["app/<br/>Service, Mixins, Settings"]
    MEMU --> DATABASE["database/<br/>Repository layer & Backends"]
    MEMU --> WORKFLOW["workflow/<br/>Pipeline engine"]
    MEMU --> LLM["llm/<br/>LLM clients & Wrappers"]
    MEMU --> PROMPTS["prompts/<br/>Prompt templates"]
    MEMU --> INTEGRATIONS["integrations/<br/>Framework adapters"]
    MEMU --> SERVER["server/<br/>REST API + CLI"]
    MEMU --> CORE["_core<br/>Rust module (compiled)"]
```

**Sources:** [pyproject.toml:38-41](), [AGENTS.md:18-30]()

---

## Core Package Organization (`src/memu/`)

The `src/memu/` directory contains the primary Python package. The package is structured by functional area, with the `app/` directory serving as the core orchestration layer.

### Module Structure Table

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `memu.app` | Central orchestration and public API | `MemoryService`, `MemorizeMixin`, `RetrieveMixin`, `CRUDMixin` |
| `memu.database` | Data persistence abstraction | `Database`, `ResourceRepo`, `MemoryItemRepo`, `build_database` |
| `memu.workflow` | Pipeline execution engine | `WorkflowStep`, `WorkflowRunner`, `PipelineManager` |
| `memu.llm` | LLM client implementations | `HTTPLLMClient`, `OpenAISDKClient`, `LLMClientWrapper` |
| `memu.embedding` | Embedding generation services | `OpenAISDKClient` (embed methods) |
| `memu.prompts` | Prompt template library | `CATEGORY_SUMMARY_PROMPT`, `DEFAULT_MEMORY_TYPE_PROMPTS` |
| `memu.integrations` | External framework support | `MemULangGraphTools` (LangGraph adapter) |
| `memu.client` | Client-side wrappers | `MemuChatCompletions` (OpenAI wrapper) |
| `memu.server` | REST API and CLI | `memu.server.cli:main` entrypoint |
| `memu._core` | Rust compiled module | Performance-critical operations (compiled by Maturin) |

**Sources:** [pyproject.toml:38-41](), [src/memu/app/service.py:49-59](), [AGENTS.md:18-30]()

---

## Python-Rust Hybrid Structure

MemU uses Maturin to build a hybrid Python-Rust package. The Rust code compiles into a Python extension module named `memu._core`, which is imported alongside the pure Python modules.

### Build Configuration

The build system is configured in `pyproject.toml` to handle the hybrid layout:

| Configuration Key | Value | Purpose |
|-------------------|-------|---------|
| `build-system.requires` | `["maturin>=1.0,<2.0"]` | Declares Maturin as the build backend |
| `tool.maturin.module-name` | `"memu._core"` | Names the compiled Rust extension module |
| `tool.maturin.python-packages` | `["memu"]` | Includes Python package in the wheel |
| `tool.maturin.python-source` | `"src"` | Specifies location of Python source files |

**Sources:** [pyproject.toml:33-41]()

---

## Service Layer Structure (`src/memu/app/`)

The `MemoryService` class is the **composition root** of the system. It initializes all subsystems including databases, LLM clients, and workflow pipelines.

### Service Composition Diagram

```mermaid
graph TB
    subgraph "src/memu/app/"
        MS["MemoryService<br/>service.py"]
        MM["MemorizeMixin<br/>memorize.py"]
        RM["RetrieveMixin<br/>retrieve.py"]
        CM["CRUDMixin<br/>crud.py"]
        SET["Settings Models<br/>settings.py"]
    end
    
    subgraph "Subsystem Initialization"
        DB["build_database()<br/>database/factory.py"]
        LLM["_init_llm_client()<br/>llm/"]
        PIPE["PipelineManager<br/>workflow/pipeline.py"]
    end
    
    MS -- inherits --> MM
    MS -- inherits --> RM
    MS -- inherits --> CM
    
    MS -- configures --> SET
    MS -- constructs --> DB
    MS -- constructs --> LLM
    MS -- registers --> PIPE
```

**Sources:** [src/memu/app/service.py:49-96](), [AGENTS.md:9-10]()

---

## Storage Layer Organization (`src/memu/database/`)

The storage layer implements a repository pattern behind a `Database` protocol. It supports three backends: `inmemory`, `sqlite`, and `postgres`.

### Storage Backend Mapping

| Backend | Location | Vector Strategy |
|---------|----------|-----------------|
| In-Memory | `src/memu/database/inmemory/` | Brute-force similarity in-process |
| SQLite | `src/memu/database/sqlite/` | Brute-force similarity via JSON storage |
| PostgreSQL | `src/memu/database/postgres/` | `pgvector` distance queries |

**Sources:** [src/memu/database/factory.py:24-25](), [docs/adr/0002-pluggable-storage-and-vector-strategy.md:18-28](), [docs/architecture.md:122-130]()

---

## Workflow System Organization (`src/memu/workflow/`)

The workflow system provides a flexible pipeline execution engine. Workflows are defined as sequences of `WorkflowStep` units, each declaring its required and produced state keys.

### Workflow Entity Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        STEP_DESC["A discrete task in a pipeline"]
        RUNNER_DESC["The engine that executes tasks"]
        PIPE_DESC["A named sequence of tasks"]
    end

    subgraph "Code Entity Space"
        STEP_CODE["WorkflowStep<br/>src/memu/workflow/step.py"]
        RUNNER_CODE["WorkflowRunner<br/>src/memu/workflow/runner.py"]
        MANAGER_CODE["PipelineManager<br/>src/memu/workflow/pipeline.py"]
    end

    STEP_DESC <--> STEP_CODE
    RUNNER_DESC <--> RUNNER_CODE
    PIPE_DESC <--> MANAGER_CODE
```

**Sources:** [src/memu/workflow/step.py:36](), [src/memu/workflow/runner.py:35](), [src/memu/workflow/pipeline.py:34]()

---

## Data Model and User Scope

MemU uses a dynamic model generation approach to inject user-defined scope fields (e.g., `user_id`, `agent_id`) into core memory records.

### Scoped Data Model Diagram

```mermaid
graph TB
    subgraph "Core Data Models"
        RES["Resource"]
        ITEM["MemoryItem"]
        CAT["MemoryCategory"]
    end

    subgraph "User Configuration"
        U_CFG["UserConfig.model<br/>src/memu/app/settings.py"]
    end

    subgraph "Persisted Record"
        REC["Combined Record<br/>(Core Fields + Scope Fields)"]
    end

    RES --> REC
    ITEM --> REC
    CAT --> REC
    U_CFG --> REC
```

**Sources:** [docs/adr/0003-user-scope-in-data-model.md:1-20](), [src/memu/app/service.py:62-63]()

---

## Entry Points and CLI

The package provides a command-line interface through a script entry point defined in `pyproject.toml`.

### Entry Point Configuration

```toml
[project.scripts]
memu-server = "memu.server.cli:main"
```

**Sources:** [pyproject.toml:79-80]()

---

## Dependencies and Requirements

MemU requires Python 3.13+ and utilizes several key libraries for its operations:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `openai` | `>=2.8.0` | Official SDK for LLM and Embeddings |
| `sqlmodel` | `>=0.0.27` | ORM for SQLite and PostgreSQL |
| `alembic` | `>=1.14.0` | Database schema migrations |
| `lazyllm` | `>=0.7.3` | Multi-source LLM adapter |
| `pydantic` | `>=2.12.4` | Settings and data validation |

**Sources:** [pyproject.toml:10-31]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for building **memU** from source. This process involves synchronizing Python dependencies using `uv`, compiling the Rust-based core module with `maturin`, and setting up the local development environment including pre-commit hooks and testing frameworks.

## Purpose and Scope

Building memU from source is required for:
- Local development and contribution to the core logic.
- Running the full test suite across different database backends.
- Customizing the memory processing pipelines.
- Developing and testing the Rust-Python hybrid interface.

This guide assumes a development environment with **Python 3.13+** and the **Rust toolchain** installed.

---

## Build System Architecture

memU utilizes a hybrid build system. The performance-critical components are implemented in Rust, while the high-level framework and SDK are in Python.

### Core Build Components

- **uv**: Fast Python package and project manager used for dependency synchronization and virtual environment management [pyproject.toml:42-67]().
- **maturin**: The build backend that bridges Rust and Python, handling the compilation of the `memu._core` module [pyproject.toml:33-41]().
- **Makefile**: Provides a unified interface for common development tasks like installation, linting, and testing [Makefile:1-23]().

### Build Flow Diagram

```mermaid
graph TD
    subgraph "Input_Space"
        PY_SRC["Python Source (src/memu/)"]
        RS_SRC["Rust Source (src/lib.rs)"]
        PY_PROJ["pyproject.toml"]
    end

    subgraph "Build_Process"
        UV_SYNC["'uv sync' (Dependency Management)"]
        MAT_DEV["'maturin develop' (Rust Compilation)"]
        PRE_INST["'pre-commit install' (Hook Setup)"]
    end

    subgraph "Output_Artifacts"
        VENV[".venv/ (Virtual Env)"]
        CORE_BIN["memu._core (Compiled Binary)"]
        WHL["dist/*.whl (Distribution Wheel)"]
    end

    PY_PROJ --> UV_SYNC
    UV_SYNC --> VENV
    RS_SRC --> MAT_DEV
    MAT_DEV --> CORE_BIN
    CORE_BIN --> WHL
    PY_SRC --> WHL
    PRE_INST --> VENV
```

**Sources:** [pyproject.toml:33-41](), [Makefile:1-6](), [.github/workflows/release-please.yml:63-83]()

---

## Local Development Workflow

The recommended workflow for setting up a local development environment is managed via the provided `Makefile`.

### 1. Environment Initialization
To create a virtual environment, install all dependency groups (dev, docs, lint, test), and set up pre-commit hooks, run:
```bash
make install
```
This command executes `uv sync` and `uv run pre-commit install` [Makefile:2-5]().

### 2. Dependency Groups
memU defines several dependency groups in `pyproject.toml` to keep the environment lean or comprehensive as needed:
- **dev**: Includes `langchain-openai` and `langgraph` for integration testing [pyproject.toml:43-49]().
- **lint**: Includes `ruff`, `mypy`, and `deptry` for code quality [pyproject.toml:56-62]().
- **test**: Includes `pytest` and `pytest-asyncio` [pyproject.toml:63-67]().
- **docs**: Includes `mkdocs-material` for documentation [pyproject.toml:50-55]().

### 3. Optional Dependencies
For specific backend support, you can install optional extras:
```bash
uv pip install -e ".[postgres,langgraph,claude]"
```
**Sources:** [pyproject.toml:69-72](), [Makefile:1-6]()

---

## Compiling the Rust Core

The `memu._core` module is defined in the `[tool.maturin]` section of `pyproject.toml` [pyproject.toml:37-41]().

### Development Compilation
To compile the Rust code and install it into your current virtual environment for immediate use:
```bash
uv run maturin develop
```

### Production Wheel Building
To build a release-optimized wheel for distribution:
```bash
uvx maturin build --release --out dist
```
The CI/CD pipeline uses this approach to generate wheels for multiple platforms (Linux x86_64/ARM64, macOS, Windows) [ .github/workflows/release-please.yml:26-59]().

**Sources:** [pyproject.toml:37-41](), [.github/workflows/release-please.yml:82-83]()

---

## Code Quality and Testing

Before submitting code, it must pass the quality gate managed by the `check` and `test` targets.

### Static Analysis and Linting
Run the comprehensive check suite:
```bash
make check
```
This target performs the following actions:
1. **Lock Check**: Verifies `uv.lock` is consistent with `pyproject.toml` [Makefile:9-10]().
2. **Linting**: Runs `pre-commit` (which executes `ruff` and `ruff-format`) [Makefile:11-12](), [.pre-commit-config.yaml:15-21]().
3. **Type Checking**: Runs `mypy` with strict configuration [Makefile:13-14](), [pyproject.toml:86-96]().
4. **Dependency Audit**: Runs `deptry` to find obsolete or missing dependencies [Makefile:15-16]().

### Local Testing
Execute the test suite with coverage reporting:
```bash
make test
```
This runs `pytest` using the configuration in `pyproject.toml`, which sets `asyncio_mode = "auto"` and targets the `tests/` directory [Makefile:20-23](), [pyproject.toml:176-181]().

**Sources:** [Makefile:7-23](), [pyproject.toml:117-181]()

---

## System Integration Diagram

This diagram maps the high-level build commands to the specific code entities and configurations they interact with.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        BUILD["Build memU"]
        LINT["Check Code Quality"]
        TEST["Run Tests"]
    end

    subgraph "Code_Entity_Space"
        MAKE_INST["Makefile: 'install'"]
        MAKE_CHK["Makefile: 'check'"]
        MAKE_TST["Makefile: 'test'"]
        
        PY_PROJ_CFG["pyproject.toml: '[tool.ruff]'"]
        PY_TEST_CFG["pyproject.toml: '[tool.pytest.ini_options]'"]
        MAT_CFG["pyproject.toml: '[tool.maturin]'"]
        
        CLI_SRV["memu.server.cli:main"]
    end

    BUILD --> MAKE_INST
    MAKE_INST --> MAT_CFG
    
    LINT --> MAKE_CHK
    MAKE_CHK --> PY_PROJ_CFG
    
    TEST --> MAKE_TST
    MAKE_TST --> PY_TEST_CFG
    
    MAKE_INST --> CLI_SRV
```

**Sources:** [Makefile:1-23](), [pyproject.toml:37-181](), [pyproject.toml:80]()

---

## Continuous Integration (CI)

The build process is mirrored in GitHub Actions to ensure consistency across environments.

- **Build Workflow**: Triggered on push/PR, it syncs dependencies, runs `make check`, and `make test` on an Ubuntu runner [ .github/workflows/build.yml:1-36]().
- **Release Workflow**: Uses `release-please` to manage versioning and `maturin` to build and publish wheels to PyPI when a release is created [ .github/workflows/release-please.yml:1-161]().

**Sources:** [.github/workflows/build.yml:1-36](), [.github/workflows/release-please.yml:1-161]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/improvement_suggestion.yml](.github/ISSUE_TEMPLATE/improvement_suggestion.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)

</details>



This document outlines the standards and processes for contributing code, documentation, and other improvements to memU. It covers code style requirements, type checking standards, testing expectations, and the pull request workflow.

---

## Overview

memU follows a standard GitHub-based contribution workflow with strict code quality requirements. All contributions must pass automated checks for linting (Ruff), type checking (MyPy), and tests (pytest) before being merged. The project uses conventional commits and automated releases.

**Key Principles:**
- **Type Safety**: All production code must be fully typed.
- **Code Consistency**: Ruff handles both linting and formatting.
- **Test Coverage**: Maintain test coverage > 80% [CONTRIBUTING.md:61]().
- **Workflow Integrity**: Preserve existing `WorkflowStep` contracts (`requires`/`produces` keys) [AGENTS.md:36]().
- **Data Isolation**: Never bypass scope filtering; validate `where` behavior against `UserConfig.model` [AGENTS.md:39]().

---

## Implementation Guidance for AI Agents

For AI coding agents or developers working on core features, follow the architectural boundaries defined in the `AGENTS.md` guide.

**Core Architecture Mapping:**

| Component | File Path | Role |
|-----------|-----------|------|
| **Composition Root** | [src/memu/app/service.py:36-60]() | `MemoryService` initialization and mixin assembly. |
| **Memorize Flow** | [src/memu/app/memorize.py:1-84]() | Implementation of the 7-step ingestion pipeline. |
| **Retrieve Flow** | [src/memu/app/retrieve.py:1-110]() | Staged retrieval (RAG vs LLM modes). |
| **Storage Factory** | [src/memu/database/factory.py:1-30]() | Backend selection logic (InMemory/SQLite/Postgres). |
| **Workflow Engine** | [src/memu/workflow/*:1-64]() | `WorkflowRunner` and `PipelineManager` logic. |

**Sources**: [AGENTS.md:18-31](), [docs/architecture.md:34-51]()

---

## Code Style and Quality Standards

### Ruff and MyPy
memU uses **Ruff** for code formatting and linting (line length: 120) and **MyPy** for strict type hints [CONTRIBUTING.md:55-58]().

### Workflow Step Contracts
When adding new capabilities, they should be integrated through existing pipeline steps or new clearly named steps [AGENTS.md:37](). Every step must declare its `requires` and `produces` keys to ensure pipeline integrity [docs/architecture.md:54-60]().

### Storage Parity
If a repository contract in `src/memu/database/interfaces.py` changes, you **must** update all relevant backends:
1. `inmemory` [src/memu/database/inmemory/*]()
2. `sqlite` [src/memu/database/sqlite/*]()
3. `postgres` [src/memu/database/postgres/*]()

**Sources**: [AGENTS.md:24-27](), [AGENTS.md:38]()

---

## Testing Requirements

New features must include tests for both the "happy path" and edge cases [AGENTS.md:48]().

**Available Commands**:
```bash
make test              # Run all tests with coverage [CONTRIBUTING.md:48]()
make check             # Run all checks (lock file, pre-commit, mypy, deptry) [CONTRIBUTING.md:49]()
```

**Testing Matrix**:
Verify changes across:
- **Backends**: `inmemory`, `sqlite`, `postgres` [AGENTS.md:57]().
- **Retrieval Modes**: `rag`, `llm` [AGENTS.md:57]().

**Sources**: [CONTRIBUTING.md:46-50](), [AGENTS.md:57]()

---

## Pull Request Workflow

### 1. Issue Creation
Before starting, search existing issues to avoid duplicates. Create a new issue for major changes and discuss the approach [CONTRIBUTING.md:88-90]().

**Templates**:
- **Bug Report**: Include environment details, reproduction steps, and error logs [CONTRIBUTING.md:94-98]().
- **Feature Request**: Describe the problem, proposed solution, and use cases [CONTRIBUTING.md:100-104]().

### 2. Development
- Create a feature branch: `git checkout -b feature/amazing-feature` [CONTRIBUTING.md:108-113]().
- Keep commits focused and atomic [CONTRIBUTING.md:116-117]().
- Follow **Conventional Commits** [CONTRIBUTING.md:134-148]().

### 3. Submission
Submit a PR with a descriptive title. Ensure the **PR Quality Checklist** is met:
- PR title follows `feat:`, `fix:`, `docs:` format.
- Documentation updated where applicable.
- Related issues linked (e.g., "Fixes #123").

**Sources**: [CONTRIBUTING.md:106-148](), [.github/PULL_REQUEST_TEMPLATE.md:30-36]()

---

## Data Model and Scoping Rules

memU enforces strict data isolation. Scope fields (like `user_id` or `agent_id`) are modeled as first-class fields on memory records [docs/adr/0003-user-scope-in-data-model.md:1-5]().

**Implementation Rule**:
All repository writes must accept `user_data` and all reads must apply `where` filters [docs/adr/0003-user-scope-in-data-model.md:17-18]().

### Natural Language Space to Code Entity Space

The following diagram maps high-level contribution concepts to specific code entities and files.

**Contribution Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want to add a new storage provider'"]
        B["'I want to add a new memory extraction step'"]
        C["'I want to add a new LLM provider'"]
    end

    subgraph "Code Entity Space"
        A --> A1["Database Protocol"]
        A1 --> A2["src/memu/database/interfaces.py"]
        
        B --> B1["WorkflowStep"]
        B1 --> B2["src/memu/app/memorize.py"]
        
        C --> C1["HTTPLLMClient"]
        C1 --> C2["src/memu/llm/client.py"]
    end
```

**Memory Lifecycle Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        M["'Memorize a conversation'"]
        R["'Retrieve a memory'"]
    end

    subgraph "Code Entity Space"
        M --> M1["MemorizeMixin.memorize()"]
        M1 --> M2["src/memu/app/memorize.py"]
        
        R --> R1["RetrieveMixin.retrieve()"]
        R1 --> R2["src/memu/app/retrieve.py"]
    end
```

**Sources**: [docs/architecture.md:34-51](), [AGENTS.md:18-29](), [docs/adr/0003-user-scope-in-data-model.md:1-20]()

---

## Security

**Do not** create public issues for security vulnerabilities. Email security issues privately to [contact@nevamind.ai](mailto:contact@nevamind.ai) [CONTRIBUTING.md:202-204]().

**Sources**: [CONTRIBUTING.md:200-207]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/langgraph_integration.md](docs/langgraph_integration.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [examples/example_4_openrouter_memory.py](examples/example_4_openrouter_memory.py)
- [examples/getting_started_robust.py](examples/getting_started_robust.py)
- [examples/langgraph_demo.py](examples/langgraph_demo.py)
- [src/memu/integrations/__init__.py](src/memu/integrations/__init__.py)
- [src/memu/integrations/langgraph.py](src/memu/integrations/langgraph.py)
- [src/memu/llm/backends/openrouter.py](src/memu/llm/backends/openrouter.py)
- [tests/integrations/test_langgraph.py](tests/integrations/test_langgraph.py)
- [tests/test_openrouter.py](tests/test_openrouter.py)
- [tests/test_postgres.py](tests/test_postgres.py)
- [tests/test_salience.py](tests/test_salience.py)
- [tests/test_sqlite.py](tests/test_sqlite.py)

</details>



This document describes the testing infrastructure, code quality tools, and quality assurance practices for the memU codebase. It covers the automated test suite, static analysis configuration, and integration testing patterns for various backends and LLM providers.

---

## Overview

The memU project maintains code quality through a multi-layered approach combining automated testing, static type checking, code linting, and dependency validation. The system is designed to catch issues early in the development cycle and maintain consistency across the codebase.

**Quality Assurance Pillars:**

| Pillar | Tools | Purpose |
|--------|-------|---------|
| **Unit & Integration Testing** | `pytest`, `pytest-asyncio`, `pytest-cov` | Verify functional correctness and measure code coverage. |
| **Static Type Checking** | `mypy` | Enforce type safety and catch type-related bugs. |
| **Code Linting** | `ruff` | Enforce code style, detect anti-patterns, and ensure consistency. |
| **Dependency Management** | `deptry` | Validate dependency usage and detect unused imports. |
| **Pre-commit Hooks** | `pre-commit` | Run automated checks before commits. |

**Sources:** [pyproject.toml:42-67](), [pyproject.toml:86-181]()

---

## Test Framework Architecture

### Test Execution Layer

```mermaid
graph TB
    subgraph "Test Runner"
        PYTEST["pytest 8.4.2+"]
        PYTEST_ASYNC["pytest-asyncio 0.24.0+"]
        PYTEST_COV["pytest-cov 7.0.0+"]
    end
    
    subgraph "Test Suite"
        TEST_SQLITE["test_sqlite.py<br/>SQLite Backend"]
        TEST_POSTGRES["test_postgres.py<br/>PostgreSQL Backend"]
        TEST_OPENROUTER["test_openrouter.py<br/>OpenRouter Provider"]
        TEST_LANGGRAPH["test_langgraph.py<br/>Integration Tools"]
        TEST_SALIENCE["test_salience.py<br/>Ranking Logic"]
    end
    
    subgraph "System Under Test (SUT)"
        MEM_SVC["MemoryService<br/>(src/memu/app/service.py)"]
        DB_REPO["Repository Pattern<br/>(src/memu/database/)"]
        LLM_CLIENT["LLM Clients<br/>(src/memu/llm/)"]
    end
    
    PYTEST --> PYTEST_ASYNC
    PYTEST_ASYNC --> TEST_SQLITE
    PYTEST_ASYNC --> TEST_POSTGRES
    PYTEST_ASYNC --> TEST_OPENROUTER
    PYTEST_ASYNC --> TEST_LANGGRAPH
    
    TEST_SQLITE --> MEM_SVC
    TEST_POSTGRES --> MEM_SVC
    TEST_OPENROUTER --> MEM_SVC
    TEST_LANGGRAPH --> MEM_SVC
    
    MEM_SVC --> DB_REPO
    MEM_SVC --> LLM_CLIENT
```

**Sources:** [pyproject.toml:63-67](), [tests/test_sqlite.py:6-51](), [tests/test_postgres.py:18-29](), [tests/integrations/test_langgraph.py:11-38]()

### Pytest Configuration

The test suite is configured via `[tool.pytest.ini_options]` in [pyproject.toml:176-180]():

*   **`testpaths = ["tests"]`**: Discovery limited to the `tests/` directory.
*   **`log_cli = true`**: Enables real-time log output during execution.
*   **`asyncio_mode = "auto"`**: Automatically detects and runs async tests.

**Sources:** [pyproject.toml:176-180]()

---

## Backend Integration Testing

The project maintains specific integration tests for different storage backends to ensure consistency across the `Database` protocol.

### SQLite and Brute-force Testing
The `test_sqlite.py` script verifies the file-based storage path. It uses a temporary database file and configures the `vector_index` to use `bruteforce` search, as SQLite does not natively support vector indexing like `pgvector`.

**Test Flow ([tests/test_sqlite.py:23-85]()):**
1.  Creates a temporary file via `tempfile.NamedTemporaryFile`.
2.  Initializes `MemoryService` with `provider: "sqlite"`.
3.  Executes `service.memorize()` on a conversation JSON.
4.  Performs both `rag` and `llm` retrieval methods.
5.  Cleans up the temporary file in a `finally` block.

**Sources:** [tests/test_sqlite.py:28-32](), [tests/test_sqlite.py:40-51](), [tests/test_sqlite.py:80-84]()

### PostgreSQL and pgvector Testing
The `test_postgres.py` script tests the production-grade storage path. It expects a running PostgreSQL instance with the `pgvector` extension.

**Configuration ([tests/test_postgres.py:18-29]()):**
*   **DSN**: Defaults to `postgresql+psycopg://postgres:postgres@127.0.0.1:5432/memu`.
*   **DDL Mode**: Set to `create` to ensure the schema is generated.
*   **Vector Index**: Automatically configures to use `pgvector` when the postgres provider is detected.

**Sources:** [tests/test_postgres.py:10](), [tests/test_postgres.py:24](), [tests/test_postgres.py:26]()

---

## LLM and Provider Testing

### OpenRouter Workflow
The `test_openrouter.py` file validates the system's ability to work with OpenAI-compatible aggregators. It specifically tests:
*   **Conversation Memorization**: Extracting items using models like `anthropic/claude-3.5-sonnet`.
*   **Embedding Generation**: Using `openai/text-embedding-3-small` via the OpenRouter endpoint.
*   **Retrieval Logic**: Verifying that `MemoryService.retrieve` correctly filters by `user_id`.

**Sources:** [tests/test_openrouter.py:102-120](), [src/memu/llm/backends/openrouter.py:8-33]()

### Salience and Ranking
The `test_salience.py` suite focuses on the ranking algorithms, ensuring that recency decay and importance scores correctly influence the order of retrieved items.

---

## Integration Tooling Quality

### LangGraph Integration
The `MemULangGraphTools` adapter is tested in `tests/integrations/test_langgraph.py` using `pytest.importorskip` to handle optional dependencies.

**Mocking Pattern ([tests/integrations/test_langgraph.py:15-27]()):**
The tests use `unittest.mock.AsyncMock` to simulate `MemoryService` responses, allowing the validation of tool logic without making actual LLM calls.

**Test Cases:**
*   **`test_adapter_initialization`**: Verifies that `save_memory` and `search_memory` tools are correctly exposed as `StructuredTool` instances.
*   **`test_save_memory_tool_execution`**: Ensures the tool correctly handles temporary file creation and calls `service.memorize` with the expected `user_id` mapping.

**Sources:** [tests/integrations/test_langgraph.py:31-42](), [tests/integrations/test_langgraph.py:45-60](), [src/memu/integrations/langgraph.py:73-111]()

---

## Static Analysis and Linting

### Mypy Configuration
memU enforces strict typing for production code while allowing flexibility for tests.

| Configuration | Setting | File/Line |
|---------------|---------|-----------|
| Python Version | 3.13 | [pyproject.toml:88]() |
| Disallow Untyped Defs | `true` (Global) | [pyproject.toml:90]() |
| Disallow Untyped Defs | `false` (Tests) | [pyproject.toml:99]() |
| Implicit Optional | `false` | [pyproject.toml:92]() |
| Error Codes | `true` | [pyproject.toml:95]() |

**Sources:** [pyproject.toml:86-116]()

### Ruff Linter
Ruff is configured with a broad set of rules including security (`S`), bugbear (`B`), and modern Python upgrades (`UP`).

*   **Line Length**: 120 characters [pyproject.toml:119]().
*   **Target Version**: `py313` [pyproject.toml:118]().
*   **Security**: Bandit (`S`) rules are active for production code but ignored (`S101`) in tests to allow `assert` statements [pyproject.toml:163]().

**Sources:** [pyproject.toml:117-168]()

### Dependency Health (`deptry`)
The `deptry` tool ensures that all imported packages are declared in `pyproject.toml` and detects unused dependencies. It specifically ignores `claude-agent-sdk` for rule `DEP002` (unused dependency) because it is used in external examples.

**Sources:** [pyproject.toml:82-84]()

---

## Quality Assurance Workflow

### Code Entity to Test Mapping

```mermaid
graph LR
    subgraph "Source Code (src/memu/)"
        APP["app/service.py"]
        INT["integrations/langgraph.py"]
        LLM["llm/backends/openrouter.py"]
        DB["database/repository/"]
    end
    
    subgraph "Test Suite (tests/)"
        T_POST["test_postgres.py"]
        T_SQL["test_sqlite.py"]
        T_OPEN["test_openrouter.py"]
        T_LANG["integrations/test_langgraph.py"]
    end
    
    APP --> T_POST
    APP --> T_SQL
    INT --> T_LANG
    LLM --> T_OPEN
    DB --> T_POST
```

**Sources:** [tests/test_sqlite.py:6](), [tests/test_postgres.py:3](), [tests/test_openrouter.py:24](), [tests/integrations/test_langgraph.py:12]()

### Running the Suite
Developers can run the full suite using standard `pytest` commands. For integration tests requiring an API key, the `OPENAI_API_KEY` or `OPENROUTER_API_KEY` must be exported to the environment.

```bash
# Run all tests with coverage
pytest --cov=memu

# Run a specific backend test
pytest tests/test_sqlite.py
```

**Sources:** [tests/test_sqlite.py:25](), [tests/test_openrouter.py:10](), [pyproject.toml:176-180]()

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [assets/banner.png](assets/banner.png)
- [assets/benchmark.png](assets/benchmark.png)
- [assets/star.gif](assets/star.gif)
- [assets/usecase/ai_companion-0000.jpg](assets/usecase/ai_companion-0000.jpg)

</details>



## Purpose and Scope

This document describes MemU's automated release pipeline, which handles semantic versioning, multi-platform package builds, and publication to PyPI and GitHub Releases. The pipeline is triggered by commits to the `main` branch and uses Google's `release-please` tool to automate version management based on conventional commit messages.

For information about the build tooling (maturin, uv) used within this pipeline, see [Building from Source](#9.2). For contributing guidelines including commit message format, see [Contributing Guidelines](#9.3). For validation and testing workflows that run on pull requests, see [Testing and Quality Assurance](#9.4).

---

## Pipeline Overview

The release pipeline is defined in `.github/workflows/release-please.yml` as a GitHub Actions workflow that orchestrates three sequential phases:

1. **Release Decision** - `release-please` job analyzes commit history using `googleapis/release-please-action@v4`.
2. **Artifact Building** - Parallel jobs (`build-wheels` matrix + `build-sdist`) compile platform-specific wheels and source distribution using Maturin.
3. **Publication** - `publish` job uploads artifacts to both GitHub Releases and PyPI.

### Workflow File Structure

The workflow contains four job definitions:

| Job Name | Runs On | Purpose | Outputs |
|----------|---------|---------|---------|
| `release-please` | `ubuntu-latest` | Determine if release needed | `releases_created`, `tag_name` |
| `build-wheels` | Matrix: 5 platforms | Build platform-specific wheels | Artifact: `wheels-{label}` |
| `build-sdist` | `ubuntu-latest` | Build source distribution | Artifact: `sdist` |
| `publish` | `ubuntu-latest` | Upload to PyPI and GitHub | N/A |

**Sources:** [.github/workflows/release-please.yml:1-125]()

### Release Flow Diagram

```mermaid
graph TB
    subgraph "Trigger"
        PUSH["Push to main branch"]
    end
    
    subgraph "Phase 1: Release Decision"
        RP["release-please job<br/>googleapis/release-please-action@v4"]
        ANALYZE["Analyze conventional commits"]
        DECISION{"Release needed?"}
    end
    
    subgraph "Phase 2: Parallel Builds"
        MATRIX["Build matrix strategy"]
        LINUX_X64["build-wheels<br/>linux-x86_64"]
        LINUX_ARM["build-wheels<br/>linux-aarch64"]
        MAC_INTEL["build-wheels<br/>macos-x86_64"]
        MAC_ARM["build-wheels<br/>macos-aarch64"]
        WINDOWS["build-wheels<br/>windows-x86_64"]
        SDIST["build-sdist<br/>Source Dist"]
    end
    
    subgraph "Phase 3: Publication"
        DOWNLOAD["Download all artifacts"]
        GH_RELEASE["Upload to GitHub Releases<br/>svenstaro/upload-release-action@v2"]
        PYPI["Publish to PyPI<br/>pypa/gh-action-pypi-publish"]
    end
    
    PUSH --> RP
    RP --> ANALYZE
    ANALYZE --> DECISION
    
    DECISION -->|"releases_created == true"| MATRIX
    DECISION -->|"false"| END["No release"]
    
    MATRIX --> LINUX_X64
    MATRIX --> LINUX_ARM
    MATRIX --> MAC_INTEL
    MATRIX --> MAC_ARM
    MATRIX --> WINDOWS
    MATRIX --> SDIST
    
    LINUX_X64 --> DOWNLOAD
    LINUX_ARM --> DOWNLOAD
    MAC_INTEL --> DOWNLOAD
    MAC_ARM --> DOWNLOAD
    WINDOWS --> DOWNLOAD
    SDIST --> DOWNLOAD
    
    DOWNLOAD --> GH_RELEASE
    DOWNLOAD --> PYPI
```

**Sources:** [.github/workflows/release-please.yml:1-161]()

---

## Release Please Automation

### Conventional Commit Analysis

The `release-please` job uses the `googleapis/release-please-action@v4` action to analyze commit messages and determine version bumps according to Semantic Versioning:

| Commit Type | Version Bump | Example |
|-------------|--------------|---------|
| `feat:` | Minor (0.x.0) | `feat(memory): add semantic search` |
| `fix:` | Patch (0.0.x) | `fix(llm): resolve timeout issues` |
| `BREAKING CHANGE:` | Major (x.0.0) | Footer with `BREAKING CHANGE:` |
| `docs:`, `chore:`, etc. | None | Documentation/maintenance changes |

The action is configured with:
- **release-type**: `python` [ .github/workflows/release-please.yml:23 ]()
- **target-branch**: `main` [ .github/workflows/release-please.yml:24 ]()
- **Outputs**: `releases_created` and `tag_name` [ .github/workflows/release-please.yml:17-18 ]()

**Sources:** [.github/workflows/release-please.yml:14-25](), [CONTRIBUTING.md:134-157]()

---

## Multi-Platform Build System

### Build Matrix Configuration

When a release is created (`releases_created == 'true'`), the `build-wheels` job executes in parallel across five platform configurations using a matrix strategy:

| OS | Label | Target | Extra Args |
|----|-------|--------|------------|
| `ubuntu-latest` | `linux-x86_64` | `x86_64-unknown-linux-gnu` | `--compatibility manylinux_2_39` |
| `ubuntu-latest` | `linux-aarch64` | `aarch64-unknown-linux-gnu` | `--compatibility manylinux_2_39` |
| `macos-15-intel`| `macos-x86_64` | "" | "" |
| `macos-latest`  | `macos-aarch64`| "" | "" |
| `windows-latest`| `windows-x86_64`| "" | "" |

**Sources:** [.github/workflows/release-please.yml:31-59]()

### Wheel Build Process

The `build-wheels` job performs the following steps to compile the Python-Rust hybrid package:

1. **Environment Setup**: Installs `uv` and `maturin`. [ .github/workflows/release-please.yml:63-69 ]()
2. **Rust Toolchain**: Configures the stable Rust toolchain for the specific target. [ .github/workflows/release-please.yml:71-75 ]()
3. **Cross-Compilation**: For `linux-aarch64`, it installs `gcc-aarch64-linux-gnu` and configures the linker. [ .github/workflows/release-please.yml:76-81,85 ]()
4. **Maturin Build**: Executes `uvx maturin build --release --out dist`. [ .github/workflows/release-please.yml:83 ]()
5. **Artifact Upload**: Uploads the resulting `.whl` files. [ .github/workflows/release-please.yml:87-92 ]()

**Sources:** [.github/workflows/release-please.yml:60-93]()

### Source Distribution Build

The `build-sdist` job creates the platform-independent source distribution (tarball) using `maturin sdist --out dist`. [ .github/workflows/release-please.yml:114 ]()

**Sources:** [.github/workflows/release-please.yml:94-122]()

---

## Publication Phase

### Artifact Collection

The `publish` job depends on all build jobs completing successfully. [ .github/workflows/release-please.yml:126-129 ]()
It downloads all artifacts into a single `dist/` directory:
- **Wheels**: Downloads using pattern `wheels-*` and merges them. [ .github/workflows/release-please.yml:136-141 ]()
- **Sdist**: Downloads the `sdist` artifact. [ .github/workflows/release-please.yml:143-147 ]()

### Dual Publication Strategy

1. **GitHub Releases**: Uses `svenstaro/upload-release-action@v2` to upload all files in `dist/` to the specific release tag. [ .github/workflows/release-please.yml:149-155 ]()
2. **PyPI Publication**: Uses `pypa/gh-action-pypi-publish@release/v1` to publish the package to PyPI. [ .github/workflows/release-please.yml:157-161 ]()

**Sources:** [.github/workflows/release-please.yml:123-161]()

---

## Permissions and Security

### GitHub Permissions

The workflow requires elevated permissions to manage releases and publish to PyPI:

| Scope | Permission | Purpose |
|-------|------------|---------|
| Workflow | `contents: write` | Create release tags and commits |
| Workflow | `issues: write` | Comment on/manage issues for release |
| Workflow | `pull-requests: write` | Open and merge release PRs |
| `publish` Job | `id-token: write` | Trusted publisher OIDC auth for PyPI |

**Sources:** [.github/workflows/release-please.yml:6-9,132-134]()

### PyPI Trusted Publishing

The pipeline uses PyPI's trusted publisher (OIDC) authentication, which is configured via the `environment: pypi` setting. This eliminates the need for manual API tokens in repository secrets. [ .github/workflows/release-please.yml:131 ]()

**Sources:** [.github/workflows/release-please.yml:131-133]()

---

## Code Quality Enforcement

In addition to the release pipeline, the `build.yml` workflow ensures that code merged into `main` (and thus eligible for release) passes all quality checks.

```mermaid
graph LR
    subgraph "build.yml workflow"
        SYNC["uv sync --frozen"]
        CHECK["uv run make check"]
        TEST["uv run make test"]
    end
    
    SYNC --> CHECK
    CHECK --> TEST
```

The `make check` command runs `pre-commit`, `mypy` (static types), and `deptry` (dependency audit). [ Makefile:8-16 ]()
The `make test` command runs `pytest` with coverage reporting. [ Makefile:20-23 ]()

**Sources:** [.github/workflows/build.yml:1-36](), [Makefile:1-23]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [examples/proactive/memory/config.py](examples/proactive/memory/config.py)
- [examples/proactive/memory/local/__init__.py](examples/proactive/memory/local/__init__.py)
- [examples/proactive/memory/local/common.py](examples/proactive/memory/local/common.py)
- [examples/proactive/memory/local/memorize.py](examples/proactive/memory/local/memorize.py)
- [examples/proactive/memory/local/tools.py](examples/proactive/memory/local/tools.py)
- [examples/proactive/memory/platform/__init__.py](examples/proactive/memory/platform/__init__.py)
- [examples/proactive/memory/platform/memorize.py](examples/proactive/memory/platform/memorize.py)
- [examples/proactive/memory/platform/tools.py](examples/proactive/memory/platform/tools.py)
- [examples/proactive/proactive.py](examples/proactive/proactive.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)

</details>



This page provides practical, real-world examples demonstrating memU's capabilities across different use cases. Each example includes working code patterns, configuration snippets, and architectural diagrams that connect high-level concepts to specific code entities in the codebase.

For API reference documentation, see [Python SDK Reference](#4). For deployment patterns, see [Server Deployment](#6). For architectural deep-dives, see [Advanced Topics](#7).

---

## Overview of Example Patterns

memU supports multiple integration patterns depending on your deployment model and use case:

| Pattern | Use Case | Key Files | Deployment |
|---------|----------|-----------|------------|
| **Local SDK** | Direct Python integration | `MemoryService` class | Self-hosted |
| **Cloud API** | HTTP-based integration | `/api/v3/memory/*` endpoints | memU Cloud |
| **Proactive Agent** | 24/7 background learning | Background task + MCP tools | Both |
| **Batch Processing** | Bulk memory ingestion | Async workflows | Both |

**Architecture: Example Integration Patterns**

```mermaid
graph TB
    subgraph "Pattern 1: Local SDK Direct Integration"
        APP1["Application Code"]
        MS1["MemoryService<br/>memorize/retrieve"]
        DB1["SQLite/PostgreSQL"]
        
        APP1 -->|"await memorize()"| MS1
        APP1 -->|"await retrieve()"| MS1
        MS1 --> DB1
    end
    
    subgraph "Pattern 2: Cloud API Integration"
        APP2["Application Code"]
        HTTP["HTTP Client<br/>aiohttp/requests"]
        CLOUD["api.memu.so<br/>POST /api/v3/memory/memorize"]
        
        APP2 --> HTTP
        HTTP --> CLOUD
    end
    
    subgraph "Pattern 3: Proactive Background Agent"
        AGENT["Main Agent Loop"]
        BG["Background Task<br/>asyncio.create_task"]
        MCP["MCP Tools<br/>memu_memory/memu_todos"]
        MS3["MemoryService"]
        
        AGENT -->|"trigger every N messages"| BG
        BG --> MS3
        AGENT -->|"call tools"| MCP
        MCP --> MS3
    end
    
    subgraph "Pattern 4: Multi-modal Batch"
        BATCH["Batch Processor"]
        FS["File System<br/>images/videos/docs"]
        MEMO["memorize pipeline<br/>7 steps"]
        VEC["Vector Store"]
        
        BATCH -->|"for file in files"| FS
        FS --> MEMO
        MEMO --> VEC
    end
    
    style MS1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLOUD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MS3 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MEMO fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [examples/proactive/proactive.py:1-199](), [examples/proactive/memory/local/memorize.py:1-39](), [examples/proactive/memory/platform/memorize.py:1-32]()

---

## Basic Memorization Examples

### Simple Conversation Memory

The most common use case is memorizing chat conversations to build user profiles and preferences. This example processes multiple conversation files and generates structured memory categories.

For details, see [Conversation Memory](#10.1).

**Code Pattern:**

```python
from memu.app import MemoryService

# Initialize service with OpenAI profile
service = MemoryService(
    llm_profiles={
        "default": {
            "api_key": "your-openai-key",
            "chat_model": "gpt-4o-mini",
        }
    }
)

# Memorize a conversation resource
result = await service.memorize(
    resource_url="examples/resources/conversations/conv1.json",
    modality="conversation"
)
```

**Data Flow: Conversation → Memory Items**

```mermaid
flowchart LR
    JSON["conv1.json<br/>{role, content, timestamp}"]
    INGEST["ingest_resource"]
    PREPROCESS["preprocess_multimodal"]
    EXTRACT["extract_items<br/>LLM: profile/event/skill"]
    ITEMS["MemoryItems<br/>embedding + salience"]
    CATS["Categories<br/>summary updates"]
    
    JSON --> INGEST
    INGEST --> PREPROCESS
    PREPROCESS --> EXTRACT
    EXTRACT --> ITEMS
    ITEMS --> CATS
    
    style EXTRACT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ITEMS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [examples/example_1_conversation_memory.py:51-117](), [examples/proactive/memory/local/memorize.py:13-38]()

---

### Skill Extraction from Logs

Extracting technical skills and lessons learned from agent execution logs. This pattern uses incremental learning where each log file updates the existing memory state.

For details, see [Skill Extraction from Logs](#10.2).

```python
# Custom config for skill extraction
skill_categories = [
    {"name": "deployment_execution", "description": "Deployment actions"},
    {"name": "lessons_learned", "description": "Key reflections"}
]

service = MemoryService(
    llm_profiles={"default": {"api_key": api_key, "chat_model": "gpt-4o-mini"}},
    memorize_config={
        "memory_types": ["skill"],
        "memory_categories": skill_categories,
    }
)

# Incremental update per log file
result = await service.memorize(resource_url="logs/deploy_v1.log", modality="document")
```

**Sources:** [examples/example_2_skill_extraction.py:134-214]()

---

### Multi-modal Content Processing

Processing images, videos, and documents with vision APIs to generate a unified memory category file.

For details, see [Multi-modal Content Processing](#10.3).

```python
resources = [
    ("docs/manual.pdf", "document"),
    ("images/diagram.png", "image"),
]

for resource_file, modality in resources:
    await service.memorize(resource_url=resource_file, modality=modality)
```

**Sources:** [examples/example_3_multimodal_memory.py:58-137]()

---

## Proactive Agent Pattern

Building a 24/7 proactive agent that predicts intent and pre-fetches context using a background task pattern.

For details, see [Proactive Agent Pattern](#10.4).

**Sequence: Proactive Task Management**

```mermaid
sequenceDiagram
    participant User
    participant MainLoop as "proactive.py<br/>ClaudeSDKClient"
    participant MemTask as "asyncio.create_task"
    participant MemU as "MemoryService<br/>memorize()"
    participant MCP as "tools.py<br/>memu_todos"
    
    User->>MainLoop: "Ask about task"
    MainLoop->>MainLoop: "Process request"
    
    Note over MainLoop,MemTask: Threshold Reached (N=2)
    MainLoop->>MemTask: "trigger_memorize()"
    MemTask->>MemU: "memorize()"
    
    MainLoop->>MCP: "get_todos()"
    MCP->>MemU: "list_memory_categories()"
    MemU-->>MainLoop: "Pending tasks: [Todo]"
```

**Sources:** [examples/proactive/proactive.py:1-199](), [examples/proactive/memory/local/tools.py:1-43]()

---

## Custom Memory Types and Categories

Guide for defining custom memory types (e.g., "record") beyond the defaults and configuring custom categories with specialized summarization prompts.

For details, see [Custom Memory Types and Categories](#10.5).

```python
# examples/proactive/memory/config.py
memorize_config = {
    "memory_types": ["record"],
    "memory_type_prompts": {
        "record": {
            "objective": {"ordinal": 10, "prompt": "Extract planned/done records"},
            "workflow": {"ordinal": 20, "prompt": "Focus on user asks and agent suggestions"}
        }
    }
}
```

**Sources:** [examples/proactive/memory/config.py:1-50]()

---

## OpenRouter and Multi-Provider Setup

Example using OpenRouter for LLM access and switching between different providers like Grok or Doubao for specific memory tasks.

For details, see [OpenRouter and Multi-Provider Setup](#10.6).

```python
service = MemoryService(
    llm_profiles={
        "default": {
            "backend": "openrouter",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": "sk-or-...",
            "chat_model": "anthropic/claude-3-5-sonnet"
        }
    }
)
```

**Sources:** [examples/proactive/memory/local/common.py:11-31](), [examples/proactive/memory/platform/tools.py:6-23]()

---

# Page: Conversation Memory

# Conversation Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [examples/output/conversation_example/activities.md](examples/output/conversation_example/activities.md)
- [examples/output/conversation_example/experiences.md](examples/output/conversation_example/experiences.md)
- [examples/output/conversation_example/goals.md](examples/output/conversation_example/goals.md)
- [examples/output/conversation_example/habits.md](examples/output/conversation_example/habits.md)
- [examples/output/conversation_example/knowledge.md](examples/output/conversation_example/knowledge.md)
- [examples/output/conversation_example/opinions.md](examples/output/conversation_example/opinions.md)
- [examples/output/conversation_example/personal_info.md](examples/output/conversation_example/personal_info.md)
- [examples/output/conversation_example/preferences.md](examples/output/conversation_example/preferences.md)
- [examples/output/conversation_example/relationships.md](examples/output/conversation_example/relationships.md)
- [examples/output/conversation_example/work_life.md](examples/output/conversation_example/work_life.md)
- [examples/resources/conversations/conv1.json](examples/resources/conversations/conv1.json)
- [examples/resources/conversations/conv2.json](examples/resources/conversations/conv2.json)
- [examples/resources/conversations/conv3.json](examples/resources/conversations/conv3.json)
- [examples/resources/docs/doc1.txt](examples/resources/docs/doc1.txt)
- [examples/resources/docs/doc2.txt](examples/resources/docs/doc2.txt)
- [examples/resources/images/image1.png](examples/resources/images/image1.png)
- [examples/resources/logs/log1.txt](examples/resources/logs/log1.txt)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)
- [src/memu/utils/conversation.py](src/memu/utils/conversation.py)

</details>



This page demonstrates how MemU extracts and organizes memories from multi-turn conversations. Conversation processing is one of MemU's primary use cases, enabling AI agents and assistants to build structured, queryable knowledge from chat histories.

---

## Purpose and Scope

Conversation memory extraction transforms unstructured chat logs into structured, categorized memories. MemU processes conversation JSON files through its three-layer architecture, extracting discrete memory items (facts, preferences, events) and organizing them into semantic categories (personal_info, preferences, relationships). [examples/example_1_conversation_memory.py:51-60]()

**Key Use Cases:**
- Personal AI assistants maintaining user profiles and health goals. [examples/resources/conversations/conv3.json:1-67]()
- Travel assistants remembering dietary restrictions and activity preferences. [examples/resources/conversations/conv2.json:1-67]()
- Technical assistants tracking developer stacks and project goals. [examples/resources/conversations/conv1.json:1-54]()

---

## Conversation Data Format

MemU expects conversations in JSON format. The `MemoryService` uses utility functions to normalize these into a line-based format suitable for LLM preprocessing. [src/memu/utils/conversation.py:7-24]()

**Standard Format (Array of Messages):**
Used in the core conversation examples. [examples/resources/conversations/conv1.json:1-54]()

```json
[
  {
    "role": "user",
    "content": "Hi! I'm Alex. I'm a software engineer working at TechCorp."
  },
  {
    "role": "assistant",
    "content": "Nice to meet you, Alex!"
  }
]
```

**Structured Format (with Timestamps):**
Allows the system to extract temporal event memories. [examples/resources/conversations/conv3.json:2-6]()

```json
[
  {
    "role": "user",
    "created_at": "2025-03-10T22:00:00Z",
    "content": "I've been having trouble sleeping lately."
  }
]
```

**Normalization Logic:**
The `format_conversation_for_preprocess` function converts JSON into a flat string where each message is prefixed with an index `[idx]`, timestamp (if available), and role `[role]`. [src/memu/utils/conversation.py:60-69]()

**Sources:** [src/memu/utils/conversation.py:7-90](), [examples/resources/conversations/conv1.json](), [examples/resources/conversations/conv3.json]()

---

## Processing Pipeline

The conversation memory pipeline follows the 7-step `memorize()` workflow.

### Conversation Ingestion Flow

```mermaid
graph TB
    JSON["Conversation JSON File<br/>'conv1.json'"]
    
    STEP1["Step 1: ingest_resource<br/>Create Resource object"]
    STEP2["Step 2: preprocess_multimodal<br/>format_conversation_for_preprocess"]
    STEP3["Step 3: extract_items<br/>LLM extraction per memory_type<br/>(profile, event, skill, tool)"]
    STEP4["Step 4: dedupe_merge<br/>Content hash deduplication<br/>reinforcement_count++"]
    STEP5["Step 5: categorize_items<br/>Assign to categories<br/>(personal_info, work_life, etc.)"]
    STEP6["Step 6: persist_index<br/>Update Category Summaries<br/>PROMPT_BLOCK_WORKFLOW"]
    STEP7["Step 7: build_response<br/>Return items + categories"]
    
    JSON --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
    STEP5 --> STEP6
    STEP6 --> STEP7
```

**Sources:** [src/memu/utils/conversation.py:7-36](), [examples/example_1_conversation_memory.py:88-102](), [src/memu/prompts/category_summary/category.py:152-179]()

---

## Memory Types and Categories

### Extracted Memory Types
When processing conversations, MemU typically extracts four types of items:

| Memory Type | Prompt Source | Example Extraction |
|-------------|---------------|-------------------|
| `profile` | `profile.py` | "Alex is a software engineer" [examples/resources/conversations/conv1.json:4]() |
| `event` | `event.py` | "Product launch next month" [examples/resources/conversations/conv3.json:15]() |
| `skill` | `skill.py` | "Proficient in Python and Go" [examples/resources/conversations/conv1.json:12]() |
| `tool` | `tool.py` | "Uses Kafka for event streaming" [examples/resources/conversations/conv1.json:28]() |

**Sources:** [examples/example_2_skill_extraction.py:199-203](), [src/memu/prompts/memory_type/skill.py:2-82]()

### Categorization and Summarization
After extraction, items are grouped into categories. The `MemoryService` uses a specialized prompt to merge new items into existing category profiles. [src/memu/prompts/category_summary/category.py:1-51]()

**Category Summary Rules:**
- **Add**: New unique information. [src/memu/prompts/category_summary/category.py:25-29]()
- **Update**: Replace outdated entries (e.g., location changes). [src/memu/prompts/category_summary/category.py:20-24]()
- **No Deletion**: Only implicit replacement through newer items is allowed. [src/memu/prompts/category_summary/category.py:149-150]()
- **Subject Clarity**: Distinguish the user from related persons (e.g., partner's preferences). [src/memu/prompts/category_summary/category.py:161-162]()

**Sources:** [src/memu/prompts/category_summary/category.py:146-179](), [examples/resources/conversations/conv2.json:15-16]()

---

## Implementation Example

### Processing Multiple Conversations
The following code demonstrates how to initialize the service and process a sequence of chat logs. [examples/example_1_conversation_memory.py:70-114]()

```python
from memu.app import MemoryService

# Initialize service with default LLM profile
service = MemoryService(
    llm_profiles={
        "default": {
            "api_key": os.getenv("OPENAI_API_KEY"),
            "chat_model": "gpt-4o-mini",
        },
    }
)

# Process files incrementally
conversation_files = ["conv1.json", "conv2.json", "conv3.json"]
for conv_file in conversation_files:
    result = await service.memorize(
        resource_url=conv_file, 
        modality="conversation"
    )
    # result['categories'] contains updated summaries
```

### Output Generation
MemU can generate Markdown files for each category, providing a human-readable "User Profile". [examples/example_1_conversation_memory.py:23-48]()

```python
async def generate_memory_md(categories, output_dir):
    for cat in categories:
        name = cat.get("name")
        summary = cat.get("summary", "")
        # Cleans LLM tags like <content> before writing to file
        cleaned = summary.replace("<content>", "").replace("</content>", "").strip()
        with open(f"{output_dir}/{name}.md", "w") as f:
            f.write(cleaned)
```

**Sources:** [examples/example_1_conversation_memory.py:23-114]()

---

## Incremental Learning Flow

MemU is designed for **Incremental Learning**, where each new conversation evolves the existing memory state. [examples/example_2_skill_extraction.py:138-143]()

```mermaid
graph LR
    subgraph "Conversation 1"
        C1["'I work in Python'"] --> MS1["MemoryService"]
    end
    subgraph "Memory State V1"
        S1["Category: Work<br/>- Works in Python"]
    end
    subgraph "Conversation 2"
        C2["'I am learning Go'"] --> MS2["MemoryService"]
    end
    subgraph "Memory State V2"
        S2["Category: Work<br/>- Works in Python<br/>- Learning Go"]
    end
    
    MS1 --> S1
    S1 --> MS2
    MS2 --> S2
```

**Conflict Resolution:**
If a new conversation contains conflicting information (e.g., moving from Beijing to Shanghai), the `Update` operation in the `category_summary` prompt ensures the more recent/specific information takes priority. [src/memu/prompts/category_summary/category.py:86-106]()

**Sources:** [examples/example_2_skill_extraction.py:138-143](), [src/memu/prompts/category_summary/category.py:19-24]()

---

## Advanced: Skill Extraction from Conversations

While `profile` memory captures "who" the user is, `skill` extraction focuses on "what" the user can do or has learned. [src/memu/prompts/memory_type/skill.py:2-22]()

**Extraction Criteria for Skills:**
- **Action/Phase**: What was attempted? [examples/example_2_skill_extraction.py:159]()
- **Outcome**: Success or Failure metrics. [examples/example_2_skill_extraction.py:160-162]()
- **Lesson**: What was learned for future iterations? [examples/example_2_skill_extraction.py:164]()

This is particularly useful when the "conversation" is actually an agent execution log or a technical discussion about a project. [examples/example_2_skill_extraction.py:154-176]()

**Sources:** [examples/example_2_skill_extraction.py:154-197](), [src/memu/prompts/memory_type/skill.py:2-82]()

---

# Page: Skill Extraction from Logs

# Skill Extraction from Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [examples/resources/logs/log2.txt](examples/resources/logs/log2.txt)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)

</details>



**Purpose**: This page demonstrates how to extract technical skills, capabilities, and competencies from agent execution logs, workflow documentation, and deployment traces using the `skill` memory type. The extracted skills are formatted as comprehensive, production-ready profiles that can be referenced and applied in future scenarios.

For tracking tool invocation statistics and performance metrics, see [7.8 Tool Memory and Statistics](). For general multi-modal content processing, see [10.3 Multi-modal Content Processing]().

---

## Overview

Skill extraction transforms unstructured agent logs and execution traces into structured knowledge about *how* things were done, not just *what* was done. Unlike the `tool` memory type which tracks tool call statistics, the `skill` memory type extracts reusable approaches, patterns, and competencies.

### Memory Type: `skill`

The `skill` memory type is defined in the `MemoryType` literal at [src/memu/database/models.py:12-12]():

```python
MemoryType = Literal["profile", "event", "knowledge", "behavior", "skill", "tool"]
```

Skills are stored as `MemoryItem` records with `memory_type="skill"` and contain comprehensive markdown-formatted profiles including:
- Core principles and fundamental approaches
- Implementation details and techniques
- Success patterns and common pitfalls
- Concrete examples from the source material

### Skill vs Tool Memory

| Aspect | Skill Memory | Tool Memory |
|--------|--------------|-------------|
| **Purpose** | Extract competencies and approaches | Track tool call statistics |
| **Input** | Logs, documentation, traces | Tool execution results |
| **Output** | Markdown skill profiles (300+ words) | Performance metrics and usage patterns |
| **Fields** | `summary` (markdown profile) | `extra.tool_calls`, `extra.metadata` |
| **Use Case** | Learn deployment strategies, incident response | Monitor tool performance, success rates |

**Sources**: [src/memu/database/models.py:1-148](), [src/memu/prompts/memory_type/skill.py:1-82]()

---

## Skill Memory Type Architecture

The following diagram illustrates how raw log data is transformed into structured `MemoryItem` entities within the codebase.

**Diagram: Natural Language Logs to Code Entity Space**
```mermaid
graph TB
    subgraph "Natural Language Space (Logs & Docs)"
        LOGS["Agent Execution Logs<br/>(e.g. log2.txt)"]
        WORKFLOW["Workflow Documentation<br/>(Technical Docs)"]
    end
    
    subgraph "Extraction Pipeline (Code Entities)"
        INGEST["ingest_resource<br/>(WorkflowStep)"]
        PREPROCESS["preprocess_multimodal<br/>(WorkflowStep)"]
        EXTRACT["extract_items<br/>(WorkflowStep)"]
        
        INGEST --> PREPROCESS
        PREPROCESS --> EXTRACT
    end
    
    subgraph "Skill Prompt System (src/memu/prompts/memory_type/skill.py)"
        PROMPT_OBJ["PROMPT_BLOCK_OBJECTIVE"]
        PROMPT_WF["PROMPT_BLOCK_WORKFLOW"]
        PROMPT_RULES["PROMPT_BLOCK_RULES"]
        PROMPT_CAT["PROMPT_BLOCK_CATEGORY"]
        PROMPT_OUT["PROMPT_BLOCK_OUTPUT"]
        
        PROMPT_OBJ --> EXTRACT
        PROMPT_WF --> EXTRACT
        PROMPT_RULES --> EXTRACT
        PROMPT_CAT --> EXTRACT
        PROMPT_OUT --> EXTRACT
    end
    
    subgraph "Data Model (src/memu/database/models.py)"
        ITEM["MemoryItem Class"]
        ITEM_TYPE["memory_type: 'skill'"]
        ITEM_SUMMARY["summary: Markdown Content"]
        
        ITEM --> ITEM_TYPE
        ITEM --> ITEM_SUMMARY
    end
    
    LOGS --> INGEST
    WORKFLOW --> INGEST
    EXTRACT --> ITEM
```

The extraction process uses a specialized prompt template at [src/memu/prompts/memory_type/skill.py:1-82]() that enforces specific structural requirements to ensure depth and actionability.

**Sources**: [src/memu/prompts/memory_type/skill.py:1-82](), [src/memu/database/models.py:76-94](), [examples/resources/logs/log2.txt:1-10]()

---

## Skill Prompt Structure

The skill extraction prompt is composed of modular blocks. In [examples/example_2_skill_extraction.py](), a custom prompt is provided to focus specifically on actions and outcomes.

### Prompt Blocks and Assembly

**Diagram: Skill Prompt Block Composition**
```mermaid
graph LR
    subgraph "Prompt Block Definitions"
        OBJ["PROMPT_BLOCK_OBJECTIVE"]
        WF["PROMPT_BLOCK_WORKFLOW"]
        RULES["PROMPT_BLOCK_RULES"]
        CAT["PROMPT_BLOCK_CATEGORY"]
        OUT["PROMPT_BLOCK_OUTPUT"]
        EX["PROMPT_BLOCK_EXAMPLES"]
    end
    
    subgraph "Assembly Logic"
        JOIN["MemoryService._assemble_prompt()"]
        FINAL["Final LLM System Prompt"]
    end
    
    OBJ --> JOIN
    WF --> JOIN
    RULES --> JOIN
    CAT --> JOIN
    OUT --> JOIN
    EX --> JOIN
    JOIN --> FINAL
```

### Extraction Rules

The system enforces a strict structure for skill profiles at [src/memu/prompts/memory_type/skill.py:24-82]():

**Required Structure**:
1. **Frontmatter** (YAML): `name`, `description`, `category`, `demonstrated-in`
2. **Introduction**: Brief context of the skill.
3. **Core Principles**: Fundamental approaches.
4. **When to Use**: Specific situational triggers.
5. **Implementation Guide**: Prerequisites, techniques, and step-by-step process.
6. **Example from Resource**: Concrete evidence from the logs (e.g., [examples/resources/logs/log2.txt:136-141]()).
7. **Success Patterns**: What works well.
8. **Common Pitfalls**: What to avoid (e.g., missing database indexes).
9. **Key Takeaways**: Critical insights.

**Sources**: [src/memu/prompts/memory_type/skill.py:12-82](), [examples/example_2_skill_extraction.py:154-176]()

---

## Example Workflow: Incremental Skill Extraction

The example at [examples/example_2_skill_extraction.py:1-275]() demonstrates incremental learning from deployment logs.

### Workflow Pattern

```mermaid
sequenceDiagram
    participant USER as "User Script"
    participant SERVICE as "MemoryService"
    participant LLM as "LLM (GPT-4o-mini)"
    participant DB as "Database (SQLite/Postgres)"
    
    USER->>SERVICE: Initialize(memorize_config=skill_config)
    
    loop For each log file (log1, log2, log3)
        USER->>SERVICE: memorize(resource_url=log_file)
        SERVICE->>LLM: Extract skills using skill_prompt
        LLM-->>SERVICE: XML Skill Profiles
        SERVICE->>DB: create_memory_item(type="skill")
        SERVICE->>DB: update_category_summary()
        SERVICE-->>USER: result (items + categories)
        
        USER->>LLM: generate_skill_md(cumulative_skills)
        Note right of USER: Generates production-ready<br/>Markdown guide.
    end
```

### Custom Configuration

The example defines custom categories to organize technical skills at [examples/example_2_skill_extraction.py:179-197]():

```python
skill_categories = [
    {"name": "deployment_execution", "description": "Deployment actions, traffic shifting"},
    {"name": "incident_response_rollback", "description": "Incident response, rollback"},
    {"name": "performance_monitoring", "description": "Metrics, performance analysis"},
    {"name": "database_management", "description": "DB capacity planning, optimization"},
    {"name": "lessons_learned", "description": "Key reflections, root cause analyses"},
    # ...
]
```

**Sources**: [examples/example_2_skill_extraction.py:179-203]()

---

## Processing and Output Generation

### File Processing Loop

The script processes resources sequentially, allowing the memory to evolve. Each `memorize` call updates the `MemoryCategory` summaries using the `PROMPT_BLOCK_WORKFLOW` logic found in [src/memu/prompts/category_summary/category.py:153-181]().

```python
# From examples/example_2_skill_extraction.py
for resource_file, modality in resources:
    result = await service.memorize(resource_url=resource_file, modality=modality)
    total_items += len(result.get("items", []))
    categories = result.get("categories", [])
```

### LLM-Based Output Generation

The `generate_skill_md` function [examples/example_2_skill_extraction.py:25-132]() synthesizes extracted skills into a production-ready guide. It uses the `AsyncOpenAI` client directly to transform raw memory items into a structured document.

**Required Structure for Output**:
- **Frontmatter**: YAML metadata including versioning.
- **Deployment Procedure**: Instructions with commands.
- **Rollback Procedure**: Thresholds and exact commands (derived from logs like [examples/resources/logs/log2.txt:152-160]()).
- **Common Pitfalls**: Extracted from failures (e.g., missing indexes).

**Sources**: [examples/example_2_skill_extraction.py:25-132](), [src/memu/prompts/category_summary/category.py:146-181]()

---

## Skill Profile Content

A skill profile generated by the system captures the "How" and "Why". For example, from the failure in `log2.txt` [examples/resources/logs/log2.txt:136-148](), the system extracts:

| Section | Content from Log |
|---------|------------------|
| **Skill Name** | `database-index-validation-for-new-queries` |
| **Context** | Production Microservice Deployment (Attempt 2) |
| **Root Cause** | Missing index on `user_segment` field during high traffic |
| **Lesson** | Staging data volume must match production to catch index issues |
| **Action Item** | Add `user_segment` index before Attempt 3 |

**Sources**: [examples/resources/logs/log2.txt:136-176](), [src/memu/prompts/memory_type/skill.py:24-82]()

---

## Configuration and Usage

### Explicit Memory Type Enablement

By default, `MemoryService` uses `profile` and `event` types. To enable skill extraction, you must configure the `memorize_config` at [examples/example_2_skill_extraction.py:199-203]():

```python
memorize_config = {
    "memory_types": ["skill"],
    "memory_type_prompts": {"skill": skill_prompt},
    "memory_categories": skill_categories,
}
```

### Summary Table

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Service** | `MemoryService` | Orchestrates the extraction workflow. |
| **Data Model** | `MemoryItem` | Stores the extracted skill markdown. |
| **Prompt** | `PROMPT_LEGACY` | Defines the 8-section skill template. |
| **Workflow** | `generate_skill_md` | Synthesizes multiple memories into a guide. |
| **Input** | `log2.txt` | Raw source for "lessons learned" and "pitfalls". |

**Sources**: [src/memu/app.py:16-16](), [src/memu/database/models.py:76-76](), [src/memu/prompts/memory_type/skill.py:1-1](), [examples/example_2_skill_extraction.py:25-25]()

---

# Page: Multi-modal Content Processing

# Multi-modal Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)
- [src/memu/utils/video.py](src/memu/utils/video.py)

</details>



## Purpose and Scope

This page demonstrates how to use MemU to process multiple content modalities (documents, images, videos, audio) within a single memory system, creating unified memory categories that integrate information across different media types. The example shows how specialized preprocessing handles each modality's unique characteristics while the categorization system creates cohesive summaries that blend insights from all sources.

For general memory processing concepts, see **2.2 Proactive Memory Lifecycle**. For modality-specific architecture details, see **2.4 Multi-modal Memory Processing**. For retrieval across multimodal content, see **2.3 Dual Retrieval Methods**.

---

## Example Overview

The multimodal example `example_3_multimodal_memory.py` demonstrates processing documents and images to build technical documentation categories. This pattern is useful for knowledge bases that combine text (tutorials, guides) with visual content (diagrams, screenshots).

**Key Features Demonstrated:**
- Processing heterogeneous resource types in sequence [examples/example_3_multimodal_memory.py:102-106]().
- Custom category definitions tailored to content domain [examples/example_3_multimodal_memory.py:78-87]().
- Incremental category updates as each resource is processed [examples/example_3_multimodal_memory.py:117-120]().
- Unified markdown output combining all modalities [examples/example_3_multimodal_memory.py:23-55]().

### Example Structure

```mermaid
flowchart TB
    INIT["MemoryService Initialization<br/>example_3_multimodal_memory.py:91-99"]
    CATS["Custom Categories Defined<br/>lines 78-87"]
    RES["Resource List<br/>lines 102-106"]
    
    DOC1["Process doc1.txt<br/>modality: document"]
    DOC2["Process doc2.txt<br/>modality: document"]
    IMG["Process image1.png<br/>modality: image"]
    
    PREP_DOC["Document Preprocessing"]
    PREP_IMG["Image Preprocessing<br/>Vision API"]
    
    EXTRACT["Memory Item Extraction"]
    CATEGORIZE["Category Assignment"]
    
    OUTPUT["Markdown Output<br/>line 129"]
    
    INIT --> CATS
    CATS --> RES
    RES --> DOC1
    RES --> DOC2
    RES --> IMG
    
    DOC1 --> PREP_DOC
    DOC2 --> PREP_DOC
    IMG --> PREP_IMG
    
    PREP_DOC --> EXTRACT
    PREP_IMG --> EXTRACT
    
    EXTRACT --> CATEGORIZE
    CATEGORIZE --> OUTPUT
```

**Sources:** [examples/example_3_multimodal_memory.py:1-138]().

---

## Modality Types and Preprocessing

MemU supports five core modalities, each with specialized preprocessing logic that extracts structured content suitable for memory extraction.

### Supported Modalities

| Modality | Input Format | Preprocessing Method | Output |
|----------|-------------|---------------------|---------|
| `document` | Text files (.txt, .md) | Text condensation and caption extraction | Processed text + caption |
| `image` | Image files (.png, .jpg) | Vision API analysis | Detailed description + caption |
| `video` | Video files (.mp4) | Frame extraction + Vision API | Frame description + caption |
| `audio` | Audio files (.mp3, .wav) | Transcription (if needed) | Transcribed text |
| `conversation` | JSON message arrays | Segmentation by topic | Multiple text segments + captions |

### Video Processing with VideoFrameExtractor

The `VideoFrameExtractor` class in `src/memu/utils/video.py` provides the technical foundation for video modality processing. It relies on `ffmpeg` and `ffprobe` to handle video files [src/memu/utils/video.py:18-28]().

**Key Functions:**
- `extract_middle_frame`: Calculates the video duration using `ffprobe` and extracts a single high-quality frame at the midpoint [src/memu/utils/video.py:31-118]().
- `extract_multiple_frames`: Extracts $N$ evenly-spaced frames for more complex video analysis [src/memu/utils/video.py:121-209]().

```mermaid
sequenceDiagram
    participant MS as MemoryService
    participant VFE as VideoFrameExtractor
    participant FF as FFmpeg/FFprobe
    participant VA as Vision API
    
    MS->>VFE: extract_middle_frame(video_path)
    VFE->>FF: ffprobe -show_entries format=duration
    FF-->>VFE: duration (e.g. 60s)
    VFE->>FF: ffmpeg -ss 30 -i video -vframes 1
    FF-->>VFE: frame_001.jpg
    VFE-->>MS: path/to/frame.jpg
    
    MS->>VA: vision(prompt, frame_path)
    VA-->>MS: "This video shows a system architecture diagram..."
```

**Sources:** [src/memu/utils/video.py:15-209]().

---

## Document and Skill Extraction

The system can extract structured skills and technical competencies from documents and logs, as seen in `example_2_skill_extraction.py`.

### Skill Extraction Workflow

The extraction process uses specialized prompts to transform raw text into "Skill Profiles" [src/memu/prompts/memory_type/skill.py:2-22](). These profiles include:
1. **Skill Name**: Clear, memorable identifier.
2. **Context**: Situations where the skill was demonstrated.
3. **Implementation Guide**: Specific techniques and tools used.
4. **Success Patterns & Pitfalls**: Lessons learned from the source material.

**Sources:** [src/memu/prompts/memory_type/skill.py:13-21](), [examples/example_2_skill_extraction.py:154-176]().

---

## Category Integration Across Modalities

Categories provide the unifying abstraction that integrates information from different modalities.

### Category Summary Updates

After items are extracted from an image or document, the category summaries are updated. The `PROMPT_BLOCK_WORKFLOW` defines how new information is merged into existing profiles [src/memu/prompts/category_summary/category.py:152-179]().

**Merge Logic:**
- **Conflict Detection**: Compare new items with existing ones for semantic overlap (e.g., updating a version number) [src/memu/prompts/category_summary/category.py:168]().
- **Deduplication**: Ensure new items aren't semantically identical to existing ones [src/memu/prompts/category_summary/category.py:173]().
- **Time Integration**: Naturally embed dates and times for event-based memories [src/memu/prompts/category_summary/category.py:171]().

**Sources:** [src/memu/prompts/category_summary/category.py:146-179]().

---

## Custom Categories for Multimodal Content

The example `example_3_multimodal_memory.py` defines domain-specific categories optimized for technical documentation.

### Category Configuration

```python
# From example_3_multimodal_memory.py:78-87
multimodal_categories = [
    {"name": "technical_documentation", "description": "Technical documentation, guides, and tutorials"},
    {"name": "architecture_concepts", "description": "System architecture, design patterns, and structural concepts"},
    {"name": "best_practices", "description": "Best practices, recommendations, and guidelines"},
    {"name": "code_examples", "description": "Code snippets, examples, and implementation details"},
    {"name": "visual_diagrams", "description": "Visual concepts, diagrams, charts, and illustrations from images"},
]
```

The `visual_diagrams` category is particularly important for multimodal processing as it ensures image-derived insights are properly categorized and discoverable during retrieval [examples/example_3_multimodal_memory.py:86]().

**Sources:** [examples/example_3_multimodal_memory.py:78-87]().

---

## Running the Example

### Prerequisites

1. Set OpenAI API key:
   ```bash
   export OPENAI_API_KEY=your_api_key
   ```

2. Ensure resource files exist:
   - `examples/resources/docs/doc1.txt`
   - `examples/resources/docs/doc2.txt`
   - `examples/resources/images/image1.png`

3. For video processing: Install `ffmpeg` (required for `VideoFrameExtractor`).

### Execution

```bash
python examples/example_3_multimodal_memory.py
```

**Process Flow:**
1. Initialize `MemoryService` with custom categories [examples/example_3_multimodal_memory.py:91-99]().
2. Loop through resources sequentially [examples/example_3_multimodal_memory.py:109-122]().
3. For each resource, call `service.memorize(resource_url, modality)` [examples/example_3_multimodal_memory.py:117]().
4. Categories are updated incrementally with each call.
5. Generate markdown files from final category summaries via `generate_memory_md` [examples/example_3_multimodal_memory.py:23-55]().

**Sources:** [examples/example_3_multimodal_memory.py:58-134]().

---

## Related Examples

- **10.1 Conversation Memory**: Processing structured conversational data [examples/example_1_conversation_memory.py]().
- **10.2 Skill Extraction from Logs**: Incremental learning patterns applicable to multimodal workflows [examples/example_2_skill_extraction.py]().
- **10.5 Custom Memory Types and Categories**: Advanced category and prompt customization.

**Sources:** [examples/example_1_conversation_memory.py:1-118](), [examples/example_2_skill_extraction.py:1-214]().

---

# Page: Proactive Agent Pattern

# Proactive Agent Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/proactive/memory/config.py](examples/proactive/memory/config.py)
- [examples/proactive/memory/local/__init__.py](examples/proactive/memory/local/__init__.py)
- [examples/proactive/memory/local/common.py](examples/proactive/memory/local/common.py)
- [examples/proactive/memory/local/memorize.py](examples/proactive/memory/local/memorize.py)
- [examples/proactive/memory/local/tools.py](examples/proactive/memory/local/tools.py)
- [examples/proactive/memory/platform/__init__.py](examples/proactive/memory/platform/__init__.py)
- [examples/proactive/memory/platform/memorize.py](examples/proactive/memory/platform/memorize.py)
- [examples/proactive/memory/platform/tools.py](examples/proactive/memory/platform/tools.py)
- [examples/proactive/proactive.py](examples/proactive/proactive.py)

</details>



## Purpose and Scope

This document describes the **Proactive Agent Pattern**, an architectural pattern for building 24/7 AI agents that continuously learn from interactions and autonomously suggest next actions without explicit user requests. The pattern implements memU's core design philosophy: "never sleeps, never forgets."

This pattern demonstrates how to integrate memU's memory system with a conversational agent (e.g., Claude) to enable:
- **Background memorization** of conversations during agent execution.
- **Proactive task management** via memory-based todo tracking.
- **Autonomous workflow continuation** by retrieving and acting on pending tasks.

For general memory operations, see the Quick Start Guide. For memory processing internals, see the Memory Processing Pipeline. For retrieval strategies, see the Retrieval Pipeline.

---

## Architecture Overview

The proactive agent pattern consists of two parallel execution threads that communicate through a shared memory system:

**Proactive Agent Architecture**
```mermaid
graph TB
    subgraph "Main Agent Thread [proactive.py]"
        USER_INPUT["User Input"]
        CLAUDE["ClaudeSDKClient<br/>(proactive.py:168)"]
        PROCESS_RESPONSE["process_response()<br/>(proactive.py:81)"]
        NEXT_INPUT["get_next_input()<br/>(proactive.py:37)"]
        CHECK_TODOS["Check Todos<br/>via mcp__memu__memu_todos"]
        
        USER_INPUT --> CLAUDE
        CLAUDE --> PROCESS_RESPONSE
        PROCESS_RESPONSE --> NEXT_INPUT
        NEXT_INPUT --> CHECK_TODOS
        CHECK_TODOS --> |"Has [todo]"| CLAUDE
        CHECK_TODOS --> |"No todos"| USER_INPUT
    end
    
    subgraph "Memory Thread [memorize.py]"
        TRIGGER_MEM["trigger_memorize()<br/>(proactive.py:20)"]
        DUMP_CONV["dump_conversation_resource()<br/>(memorize.py:13)"]
        MEM_SERVICE["MemoryService.memorize()<br/>(memorize.py:38)"]
        EXTRACT_ITEMS["extract_items step<br/>(memorize pipeline)"]
        PERSIST_CATS["persist_index step<br/>(update todo category)"]
        
        TRIGGER_MEM --> DUMP_CONV
        DUMP_CONV --> MEM_SERVICE
        MEM_SERVICE --> EXTRACT_ITEMS
        EXTRACT_ITEMS --> PERSIST_CATS
    end
    
    subgraph "Shared State"
        CONV_MSGS["conversation_messages<br/>(proactive.py:127)"]
        RUNNING_MEM["RUNNING_MEMORIZATION<br/>(proactive.py:17)"]
        MEM_DB[("Memory Database<br/>(categories, items, resources)")]
    end
    
    PROCESS_RESPONSE --> |"Append"| CONV_MSGS
    CONV_MSGS --> |"Every N_MESSAGES_MEMORIZE"| TRIGGER_MEM
    TRIGGER_MEM --> |"Create asyncio.Task"| RUNNING_MEM
    PERSIST_CATS --> MEM_DB
    CHECK_TODOS --> |"list_memory_categories()"| MEM_DB
```

Sources: [examples/proactive/proactive.py:1-198](), [examples/proactive/memory/local/memorize.py:1-39]()

---

## Core Components

### Main Loop: `run_conversation_loop()`

The main conversation loop orchestrates the proactive pattern by managing conversation state and triggering memorization at regular intervals.

**Conversation Loop Flow**
```mermaid
graph LR
    subgraph "proactive.py:125-152"
        INIT["iteration = 0<br/>conversation_messages = []"]
        GET_INPUT["get_next_input(iteration)"]
        QUERY["client.query(user_input)"]
        RESPONSE["process_response(client)"]
        APPEND["Append to conversation_messages"]
        CHECK_MEM["check_and_memorize(conversation_messages)"]
        INCREMENT["iteration++"]
        
        INIT --> GET_INPUT
        GET_INPUT --> |"user_input"| QUERY
        QUERY --> RESPONSE
        RESPONSE --> APPEND
        APPEND --> CHECK_MEM
        CHECK_MEM --> INCREMENT
        INCREMENT --> GET_INPUT
    end
    
    GET_INPUT --> |"should_break"| EXIT["Return conversation_messages"]
```

**Key Variables:**
- `conversation_messages: list[dict[str, any]]` [examples/proactive/proactive.py:127-127](): Accumulates user/assistant messages until memorization threshold.
- `iteration: int` [examples/proactive/proactive.py:128-128](): Controls when to check todos (iteration > 0) vs. wait for user input (iteration == 0).
- `N_MESSAGES_MEMORIZE = 2` [examples/proactive/proactive.py:16-16](): Threshold for triggering background memorization.

Sources: [examples/proactive/proactive.py:125-152]()

### Memory Trigger: `trigger_memorize()`

Creates a background `asyncio.Task` to memorize conversations without blocking the main loop:

| Function | Purpose | Global State |
|----------|---------|--------------|
| `trigger_memorize(messages)` [examples/proactive/proactive.py:20-34]() | Create background memorization task | Sets `RUNNING_MEMORIZATION` |
| `check_and_memorize(messages)` [examples/proactive/proactive.py:97-124]() | Check threshold, skip if task running | Reads `RUNNING_MEMORIZATION` |

The `check_and_memorize()` function ensures only one memorization task runs at a time by checking `RUNNING_MEMORIZATION.done()` [examples/proactive/proactive.py:109-109]() before triggering a new task.

Sources: [examples/proactive/proactive.py:20-123]()

### Proactive Input: `get_next_input()`

Determines whether to wait for user input or proactively continue with pending todos:

**Input Selection Logic**
```mermaid
flowchart TD
    START["get_next_input(iteration)"]
    CHECK_ITER{"iteration == 0?"}
    GET_USER["get_user_input()<br/>Wait for user"]
    GET_TODOS["_get_todos()<br/>list_memory_categories()"]
    CHECK_TODO{"Contains '[todo]'?"}
    AUTO_CONTINUE["Return: 'Please continue with<br/>the following todos...'"]
    
    START --> CHECK_ITER
    CHECK_ITER --> |"Yes"| GET_USER
    CHECK_ITER --> |"No"| GET_TODOS
    GET_TODOS --> CHECK_TODO
    CHECK_TODO --> |"Yes"| AUTO_CONTINUE
    CHECK_TODO --> |"No"| GET_USER
    
    GET_USER --> RETURN["Return: (user_input, should_break)"]
    AUTO_CONTINUE --> RETURN
```

**Workflow:**
1. **First iteration** (iteration == 0): Wait for user input to initialize the conversation [examples/proactive/proactive.py:46-47]().
2. **Subsequent iterations**: Check todo category via `_get_todos()` [examples/proactive/proactive.py:49-49]().
3. **If todos exist with `[todo]` markers**: Inject todo list as next user message, continuing autonomously [examples/proactive/proactive.py:54-55]().
4. **If no todos**: Wait for user input [examples/proactive/proactive.py:57-57]().

Sources: [examples/proactive/proactive.py:37-78](), [examples/proactive/memory/local/tools.py:22-32]()

---

## Memory Configuration for Proactive Tasks

The proactive pattern uses custom memory configuration to optimize for task tracking.

### Custom Memory Type: `record`

Defined in `memorize_config` [examples/proactive/memory/config.py:2-24]():
- **Objective**: Extract detailed records for what are planned to do, and what have been done [examples/proactive/memory/config.py:9-9]().
- **Workflow**: Focus on user requests, agent plans, and agent actions [examples/proactive/memory/config.py:13-13]().

### Custom Category: `todo`

The `todo` category is configured with special summarization logic [examples/proactive/memory/config.py:25-49]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `target_length` | `None` | No length limit for tracking all tasks [examples/proactive/memory/config.py:29-29]() |
| Custom `objective` | "specialist in task management" | Guides LLM to maintain task status [examples/proactive/memory/config.py:33-33]() |
| Custom `workflow` | Update markdown to show status | Structured task tracking [examples/proactive/memory/config.py:37-38]() |
| Custom `rules` | "Explicitly mark it as [Done] or [Todo]" | Enables detection via string matching [examples/proactive/memory/config.py:41-41]() |

The `[todo]` marker enables proactive detection in `get_next_input()`.

Sources: [examples/proactive/memory/config.py:1-66]()

### Retrieve Configuration

The pattern uses lightweight RAG-based retrieval optimized for task checking [examples/proactive/memory/config.py:52-66]():

- `method`: `"rag"` (Fast embedding-based retrieval) [examples/proactive/memory/config.py:53-53]().
- `route_intention`: `False` (Skip LLM intention detection) [examples/proactive/memory/config.py:54-54]().
- `sufficiency_check`: `False` (Skip LLM sufficiency checks) [examples/proactive/memory/config.py:55-55]().
- `item.enabled`: `True` with `top_k: 10` [examples/proactive/memory/config.py:59-62]().

Sources: [examples/proactive/memory/config.py:52-66]()

---

## Tool Integration via MCP

The pattern exposes memory operations as MCP (Model Context Protocol) tools, enabling the Claude agent to call them during execution.

**MCP Tool Interaction**
```mermaid
graph TB
    subgraph "Claude Agent"
        CLAUDE_CLIENT["ClaudeSDKClient"]
        TOOL_CALL["Tool Call:<br/>mcp__memu__memu_todos"]
    end
    
    subgraph "MCP Server [tools.py]"
        MCP_SERVER["memu_server<br/>(create_sdk_mcp_server)"]
        GET_TODOS_TOOL["@tool('memu_todos')<br/>get_todos()"]
        GET_MEM_TOOL["@tool('memu_memory')<br/>get_memory(args)"]
    end
    
    subgraph "MemoryService [app.py]"
        LIST_CATS["list_memory_categories()<br/>(where={'user_id': USER_ID})"]
        RETRIEVE["retrieve(query, where)"]
    end
    
    CLAUDE_CLIENT --> |"options.mcp_servers"| MCP_SERVER
    TOOL_CALL --> GET_TODOS_TOOL
    GET_TODOS_TOOL --> LIST_CATS
    GET_MEM_TOOL --> RETRIEVE
```

### Tool Definitions

- **`memu_todos` Tool**: Retrieves todo category summary [examples/proactive/memory/local/tools.py:35-40]().
- **`memu_memory` Tool**: Retrieves memory based on a text query [examples/proactive/memory/local/tools.py:10-20]().

### Agent Configuration

The `ClaudeAgentOptions` [examples/proactive/proactive.py:156-162]() configures the MCP server and allowed tools:
```python
options = ClaudeAgentOptions(
    mcp_servers={"memu": memu_server},
    allowed_tools=[
        "mcp__memu__memu_todos",
    ],
)
```

Sources: [examples/proactive/memory/local/tools.py:1-43](), [examples/proactive/proactive.py:156-162]()

---

## Deployment Variants

The proactive pattern supports two deployment modes:

### Local Deployment

Uses `MemoryService` directly with local storage backends.

- **Initialization**: `get_memory_service()` in `common.py` [examples/proactive/memory/local/common.py:11-31]() initializes a singleton `MemoryService` with the provided configurations.
- **Memorization**: `memorize()` in `memorize.py` [examples/proactive/memory/local/memorize.py:34-38]() dumps the conversation to a JSON resource file and calls `memory_service.memorize()`.

Sources: [examples/proactive/memory/local/common.py:1-32](), [examples/proactive/memory/local/memorize.py:1-39]()

### Platform Deployment

Uses memU Cloud API for hosted memory.

- **Memorization**: `memorize()` in `platform/memorize.py` [examples/proactive/memory/platform/memorize.py:13-31]() sends a POST request to `https://api.memu.so/api/v3/memory/memorize`.
- **Tools**: `tools.py` in `platform/` [examples/proactive/memory/platform/tools.py:12-41]() uses `aiohttp` to interact with the retrieval and category endpoints.

Sources: [examples/proactive/memory/platform/memorize.py:1-32](), [examples/proactive/memory/platform/tools.py:1-53]()

---

## Complete Workflow Sequence

**Proactive Execution Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Main as "run_conversation_loop()"
    participant Claude as "ClaudeSDKClient"
    participant MemTask as "RUNNING_MEMORIZATION"
    participant MemSvc as "MemoryService"
    participant DB as "Memory Database"
    
    User->>Main: "Generate a FastAPI example"
    Main->>Claude: query(user_input)
    Claude->>Main: AssistantMessage
    Main->>Main: Append to conversation_messages
    
    Note over Main,MemTask: check_and_memorize() triggered (len >= 2)
    Main->>MemTask: trigger_memorize(messages.copy())
    MemTask->>MemSvc: memorize(resource_url, modality='conversation')
    MemSvc->>MemSvc: extract_items → dedupe_merge → categorize_items
    MemSvc->>DB: Store items with category='todo'
    MemSvc->>MemSvc: persist_index (update todo summary)
    MemSvc->>DB: Update category summary with [Todo] markers
    
    Main->>Main: conversation_messages.clear()
    Main->>Main: get_next_input(iteration=1)
    Main->>DB: list_memory_categories(where={'user_id': USER_ID})
    DB-->>Main: categories[todo] = "- [Todo] Ask user to specify response type"
    Main->>Claude: "Please continue with the following todos..."
    Claude->>Claude: Tool call: mcp__memu__memu_todos
    Claude-->>Main: "What response type do you need?"
```

Sources: [examples/proactive/proactive.py:125-194](), [examples/proactive/memory/local/memorize.py:34-38]()

---

## Usage Example

### Running the Proactive Agent

```bash
cd examples/proactive
export OPENAI_API_KEY=your_api_key
python proactive.py
```

### Key Behavioral Characteristics

1. **Background Memorization**: Conversation is memorized every `N_MESSAGES_MEMORIZE` messages without blocking [examples/proactive/proactive.py:104-123]().
2. **Proactive Continuation**: After iteration 0, the agent checks todos and continues autonomously if tasks exist [examples/proactive/proactive.py:49-55]().
3. **Task State Tracking**: The `todo` category maintains `[Done]` and `[Todo]` markers for progress tracking [examples/proactive/memory/config.py:41-41]().
4. **Graceful Shutdown**: On exit, remaining messages are memorized and any running task is awaited [examples/proactive/proactive.py:171-193]().

Sources: [examples/proactive/proactive.py:155-198]()

---

## Configuration Reference

### Tuneable Parameters

| Parameter | Location | Default | Purpose |
|-----------|----------|---------|---------|
| `N_MESSAGES_MEMORIZE` | `proactive.py:16` | 2 | Messages before triggering memorization |
| `USER_ID` | `memorize.py:10` | "claude_user" | Memory scope identifier |
| `retrieve_config.method` | `config.py:53` | "rag" | Retrieval strategy (rag/llm) |
| `item.top_k` | `config.py:61` | 10 | Max items returned per query |

Sources: [examples/proactive/proactive.py:16-17](), [examples/proactive/memory/config.py:52-66](), [examples/proactive/memory/local/common.py:11-31]()

---

## Best Practices

1. **Memorization Frequency**: Set `N_MESSAGES_MEMORIZE` based on conversation length. Lower values (2-3) for responsive proactive suggestions; higher values (5-10) for cost reduction.
2. **Todo Marker Format**: Use explicit `[Done]` and `[Todo]` markers in custom category prompts [examples/proactive/memory/config.py:41-41]() to enable reliable string-based detection.
3. **Task Isolation**: Use `asyncio.create_task()` [examples/proactive/proactive.py:28-28]() for memorization to prevent blocking the main conversation loop.
4. **Graceful Shutdown**: Always await `RUNNING_MEMORIZATION` before exit [examples/proactive/proactive.py:176-176]() to prevent data loss.
5. **User Scoping**: Always pass `user={"user_id": USER_ID}` to `memorize()` [examples/proactive/memory/local/memorize.py:38-38]() and `where={"user_id": USER_ID}` to `retrieve()` [examples/proactive/memory/local/tools.py:17-17]() for multi-user systems.

Sources: [examples/proactive/proactive.py:16-194](), [examples/proactive/memory/config.py:39-46]()

---

# Page: Custom Memory Types and Categories

# Custom Memory Types and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_1_conversation_memory.py](examples/example_1_conversation_memory.py)
- [examples/example_2_skill_extraction.py](examples/example_2_skill_extraction.py)
- [examples/example_3_multimodal_memory.py](examples/example_3_multimodal_memory.py)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/prompts/category_summary/category.py](src/memu/prompts/category_summary/category.py)
- [src/memu/prompts/memory_type/skill.py](src/memu/prompts/memory_type/skill.py)

</details>



This page demonstrates how to define custom memory types and categories with specialized extraction prompts for domain-specific use cases. By customizing these configurations, you can tailor MemU's extraction and categorization behavior to match your application's memory structure.

For understanding the three-layer memory architecture that these customizations operate within, see **2.1. Three-Layer Memory Architecture**. For detailed API reference on configuration models, see **4.2. Configuration Models**. For other examples of MemU usage, see **10.1. Conversation Memory** and **10.2. Skill Extraction from Logs**.

---

## Overview of Memory Types and Categories

MemU uses **memory types** to classify individual memory items during extraction, and **memory categories** to group related items into thematic summaries. By default, MemU provides several memory types and ten categories optimized for personal memory scenarios, but these can be fully customized for specialized domains.

**Sources:** [src/memu/app/settings.py:12-18](), [src/memu/app/settings.py:30-89]()

---

## Default Memory Types

The default memory types are defined in `DEFAULT_MEMORY_TYPES` at [src/memu/prompts/memory_type/__init__.py:14]():

```python
DEFAULT_MEMORY_TYPES: list[str] = ["profile", "event"]
```

Additional specialized memory types are available in the codebase:

| Memory Type | Purpose | Prompt Module |
|-------------|---------|---------------|
| `profile` | Personal information about entities (demographics, identity, relationships) | [src/memu/prompts/memory_type/profile.py]() |
| `event` | Temporal experiences, activities, time-bound occurrences | [src/memu/prompts/memory_type/event.py]() |
| `knowledge` | Facts, learned information, general knowledge | [src/memu/prompts/memory_type/knowledge.py]() |
| `behavior` | Habits, routines, patterns, tendencies | [src/memu/prompts/memory_type/behavior.py]() |
| `skill` | Technical capabilities, competencies, learned skills | [src/memu/prompts/memory_type/skill.py]() |
| `tool` | Tool usage patterns, execution results, performance metrics | [src/memu/prompts/memory_type/tool.py]() |

Each memory type has an associated extraction prompt stored in the `PROMPTS` dictionary at [src/memu/prompts/memory_type/__init__.py:17]().

**Sources:** [src/memu/prompts/memory_type/__init__.py:12-18](), [src/memu/prompts/memory_type/skill.py:1-82]()

---

## Default Memory Categories

The default categories are defined in `_default_memory_categories()` and cover common personal memory scenarios:

```python
# From src/memu/app/settings.py:74-89
[
    {"name": "personal_info", "description": "Personal information about the user"},
    {"name": "preferences", "description": "User preferences, likes and dislikes"},
    {"name": "relationships", "description": "Information about relationships with others"},
    {"name": "activities", "description": "Activities, hobbies, and interests"},
    {"name": "goals", "description": "Goals, aspirations, and objectives"},
    {"name": "experiences", "description": "Past experiences and events"},
    {"name": "knowledge", "description": "Knowledge, facts, and learned information"},
    {"name": "opinions", "description": "Opinions, viewpoints, and perspectives"},
    {"name": "habits", "description": "Habits, routines, and patterns"},
    {"name": "work_life", "description": "Work-related information and professional life"},
]
```

**Sources:** [src/memu/app/settings.py:74-89]()

---

## Configuration Architecture

The following diagram shows how memory type and category configurations flow through `MemoryService` and are validated into Pydantic models:

### Memory Configuration Flow
```mermaid
graph TB
    subgraph "MemorizeConfig Pydantic Model [src/memu/app/settings.py]"
        MC["MemorizeConfig"]
        MT["memory_types: list[str]"]
        MTP["memory_type_prompts: dict[str, str | CustomPrompt]"]
        MCAT["memory_categories: list[CategoryConfig]"]
        THRESH["category_assign_threshold: float = 0.25"]
    end
    
    subgraph "CategoryConfig Pydantic Model [src/memu/app/settings.py]"
        CNAME["name: str"]
        CDESC["description: str"]
        CTLEN["target_length: int | None"]
        CSPROMPT["summary_prompt: str | CustomPrompt | None"]
    end
    
    subgraph "MemoryService [src/memu/app/service.py]"
        INIT["__init__"]
        SVCMC["self.memorize_config"]
        SVCCAT["self.category_configs"]
        SVCCATMAP["self.category_config_map"]
    end
    
    subgraph "Data Pipeline Entities"
        EXTRACT["extract_items step"]
        CATEGORIZE["categorize_items step"]
        SUMMARIZE["persist_index step"]
    end
    
    MC --> MT
    MC --> MTP
    MC --> MCAT
    
    MCAT --> CNAME
    MCAT --> CDESC
    MCAT --> CSPROMPT
    
    INIT --> SVCMC
    SVCMC --> MT
    SVCMC --> MCAT
    MCAT --> SVCCAT
    SVCCAT --> SVCCATMAP
    
    MT --> EXTRACT
    MTP --> EXTRACT
    THRESH --> CATEGORIZE
    CSPROMPT --> SUMMARIZE
    CTLEN --> SUMMARIZE
```

**Sources:** [src/memu/app/settings.py:67-89](), [src/memu/app/service.py:50-73]()

---

## Defining Custom Memory Types

Custom memory types are defined by providing a list of type names and corresponding extraction prompts in `MemorizeConfig`. The prompt template receives `{resource}` as a placeholder for the input content.

### Example: Skill and Issue Extraction

```python
from memu.app import MemoryService

# Custom prompt for a specialized "issue" type
issue_prompt = """
Identify problems or blockers mentioned.
Text: {resource}
"""

service = MemoryService(
    llm_profiles={"default": {"api_key": "sk-..."}},
    memorize_config={
        "memory_types": ["skill", "issue"],
        "memory_type_prompts": {
            "issue": issue_prompt,
            # 'skill' will use the default prompt if not provided here
        }
    }
)
```

**Sources:** [examples/example_2_skill_extraction.py:154-203](), [src/memu/app/settings.py:12-18]()

---

## Defining Custom Categories

Categories are defined using the `CategoryConfig` model, which specifies the category name, description, and optional summary behavior.

### Multimodal Custom Categories

```python
# Define custom categories for technical documentation and visual data
tech_categories = [
    {"name": "architecture_concepts", "description": "System architecture and structural concepts"},
    {"name": "visual_diagrams", "description": "Visual concepts from images and diagrams"}
]

service = MemoryService(
    llm_profiles={"default": {"api_key": "sk-..."}},
    memorize_config={
        "memory_categories": tech_categories
    }
)
```

**Sources:** [examples/example_3_multimodal_memory.py:78-99]()

---

## Extraction and Categorization Flow

The extraction pipeline uses the configured memory types to drive the LLM extraction step, while the categorization step uses embeddings of the category descriptions to route items.

### Pipeline Logic Diagram
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        RAW["Raw Resource (Logs/Docs)"]
        PROMPT["Extraction Prompt (XML Template)"]
    end
    
    subgraph "Code Entity Space [src/memu/app/memorize.py]"
        STEP1["extract_items step"]
        STEP2["categorize_items step"]
        DB["Database Persistence"]
    end
    
    subgraph "Data Models [src/memu/database/models.py]"
        MITEM["MemoryItem object"]
        CATITEM["CategoryItem relation"]
    end

    RAW --> STEP1
    PROMPT --> STEP1
    STEP1 --> MITEM
    MITEM --> STEP2
    STEP2 --> CATITEM
    CATITEM --> DB
```

**Sources:** [src/memu/app/memorize.py:1-50](), [src/memu/database/models.py:1-100]()

---

## Advanced: Custom Summary Prompts with PromptBlock

Each category can have a custom summary prompt using the `CustomPrompt` structure. This is a `RootModel` containing `PromptBlock` components that are assembled by their `ordinal` values.

```python
from memu.app.settings import CategoryConfig, CustomPrompt, PromptBlock

# Advanced category with structured summary prompt blocks
advanced_category = CategoryConfig(
    name="deployment_execution",
    description="Deployment actions and procedures",
    target_length=500,
    summary_prompt=CustomPrompt(root={
        "instruction": PromptBlock(
            ordinal=0,
            prompt="Summarize deployment execution procedures."
        ),
        "format": PromptBlock(
            ordinal=1,
            prompt="Use a step-by-step list."
        )
    })
)
```

The `complete_prompt_blocks` function ensures that any required blocks not provided by the user are filled in with system defaults.

**Sources:** [src/memu/app/settings.py:38-65](), [src/memu/prompts/category_summary/category.py:146-179]()

---

## Tool Memory Type and Statistics

The `tool` memory type is specialized for tracking agent performance. It uses the `ToolCallResult` model to store metadata about specific tool invocations within the `extra` field of a `MemoryItem`.

### Tool Memory Structure
| Field | Location | Description |
|-------|----------|-------------|
| `when_to_use` | `MemoryItem.extra` | Natural language hint for retrieval |
| `tool_calls` | `MemoryItem.extra` | List of `ToolCallResult` objects |
| `avg_success_rate`| `MemoryItem.extra` | Computed metric from history |

**Sources:** [src/memu/database/models.py:43-94](), [src/memu/prompts/memory_type/tool.py:1-121]()

---

## Configuration Defaults Summary

The `MemorizeConfig` model provides the following default behaviors:

| Field | Default Value | Description |
|-------|---------------|-------------|
| `category_assign_threshold` | `0.25` | Minimum similarity for categorization |
| `memory_types` | `["profile", "event"]` | Default extraction types |
| `default_category_summary_target_length` | `400` | Default summary size in chars |
| `enable_item_references` | `False` | Whether to include `[ref:ID]` in summaries |

**Sources:** [src/memu/app/settings.py:204-243](), [src/memu/app/service.py:66-73]()

---

# Page: OpenRouter and Multi-Provider Setup

# OpenRouter and Multi-Provider Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/grok.md](docs/integrations/grok.md)
- [docs/providers/grok.md](docs/providers/grok.md)
- [examples/example_4_openrouter_memory.py](examples/example_4_openrouter_memory.py)
- [examples/example_5_with_lazyllm_client.py](examples/example_5_with_lazyllm_client.py)
- [src/memu/llm/backends/__init__.py](src/memu/llm/backends/__init__.py)
- [src/memu/llm/backends/grok.py](src/memu/llm/backends/grok.py)
- [src/memu/llm/backends/openrouter.py](src/memu/llm/backends/openrouter.py)
- [src/memu/llm/lazyllm_client.py](src/memu/llm/lazyllm_client.py)
- [tests/llm/test_grok_provider.py](tests/llm/test_grok_provider.py)
- [tests/test_lazyllm.py](tests/test_lazyllm.py)
- [tests/test_openrouter.py](tests/test_openrouter.py)
- [tests/test_postgres.py](tests/test_postgres.py)

</details>



This document explains how to configure memU to work with OpenRouter and other LLM providers. It covers the pluggable backend architecture, provider-specific configuration, and examples of switching between multiple providers for different tasks.

For general LLM client configuration, see [Configuration Models](#4.2). For information about LLM interceptors and observability, see [LLM Interceptors](#4.6).

---

## Overview

memU supports multiple LLM providers through a pluggable backend system. The `HTTPLLMClient` class provides a unified interface that dispatches to provider-specific backends, while the configuration system allows easy switching between providers without code changes.

**Key Features:**
- **Provider Abstraction**: Single client interface works with multiple backends [src/memu/llm/backends/__init__.py:1-8]().
- **OpenRouter Support**: Native support for OpenRouter's multi-model API [src/memu/llm/backends/openrouter.py:8-12]().
- **Profile-Based Configuration**: Use different providers for chat vs embeddings [tests/test_openrouter.py:102-120]().
- **OpenAI-Compatible**: Any OpenAI-compatible API can be used via the `OpenAILLMBackend` [src/memu/llm/backends/openai.py]().

Sources: [src/memu/llm/backends/openrouter.py:1-71](), [src/memu/llm/backends/__init__.py:1-8]()

---

## OpenRouter Overview

OpenRouter (https://openrouter.ai) is an LLM aggregation service that provides access to multiple model providers through a single API. It uses OpenAI-compatible endpoints, making integration straightforward.

**Benefits of OpenRouter:**
- Access to multiple model providers (Anthropic, Google, Meta, etc.) [examples/example_4_openrouter_memory.py:72-73]().
- Unified billing and API key management.
- Model routing based on cost and performance.

memU treats OpenRouter as a first-class provider with dedicated backend support in `OpenRouterLLMBackend` [src/memu/llm/backends/openrouter.py:8-11]().

Sources: [tests/test_openrouter.py:1-162](), [examples/example_4_openrouter_memory.py:1-113]()

---

## Provider Architecture

### System Diagram: LLM Backend Dispatch

The following diagram shows how the `MemoryService` selects and uses different LLM backends based on the provided configuration.

```mermaid
graph TB
    subgraph "MemoryService_Configuration"
        PROFILES["llm_profiles dict<br/>{default: {...}, embedding: {...}}"]
    end
    
    subgraph "Client_Selection_Layer"
        CLIENT_CACHE["_llm_clients<br/>Lazy-initialized cache"]
        WRAPPER["LLMClientWrapper<br/>+interceptors +metadata"]
    end
    
    subgraph "Client_Implementations"
        HTTP["HTTPLLMClient<br/>Pluggable backends"]
        SDK["OpenAISDKClient<br/>Official SDK"]
        LAZY["LazyLLMClient<br/>LazyLLM framework integration"]
    end
    
    subgraph "HTTPLLMClient_Backend_Registry"
        BACKEND_MAP["LLM_BACKENDS dict"]
        OPENAI_B["OpenAILLMBackend<br/>/v1/chat/completions"]
        DOUBAO_B["DoubaoLLMBackend<br/>/api/v3/chat/completions"]
        GROK_B["GrokBackend<br/>/v1/chat/completions"]
        ROUTER_B["OpenRouterLLMBackend<br/>/api/v1/chat/completions"]
    end
    
    PROFILES --> CLIENT_CACHE
    CLIENT_CACHE --> WRAPPER
    WRAPPER --> HTTP
    WRAPPER --> SDK
    WRAPPER --> LAZY
    
    HTTP --> BACKEND_MAP
    BACKEND_MAP --> OPENAI_B
    BACKEND_MAP --> DOUBAO_B
    BACKEND_MAP --> GROK_B
    BACKEND_MAP --> ROUTER_B
    
    OPENAI_B --> API1["OpenAI API"]
    DOUBAO_B --> API2["Doubao API"]
    GROK_B --> API3["Grok API"]
    ROUTER_B --> API4["OpenRouter API"]
```

**Dispatch Flow:**
1. `MemoryService` reads `llm_profiles` configuration.
2. Lazily initializes clients per profile and caches in `_llm_clients` dict.
3. Wraps each client in `LLMClientWrapper` for interceptor support.
4. `HTTPLLMClient` selects a backend from the registry [src/memu/llm/backends/__init__.py:1-7]().
5. `LazyLLMClient` uses `lazyllm.OnlineModule` for model access [src/memu/llm/lazyllm_client.py:62-62]().

Sources: [src/memu/llm/backends/__init__.py:1-7](), [src/memu/llm/lazyllm_client.py:9-33](), [src/memu/llm/backends/grok.py:6-12]()

---

## Configuration Structure

### Example: Multi-Provider Configuration

```python
from memu.app import MemoryService

service = MemoryService(
    llm_profiles={
        # OpenRouter for chat
        "default": {
            "provider": "openrouter",
            "client_backend": "httpx",
            "base_url": "https://openrouter.ai",
            "api_key": os.getenv("OPENROUTER_API_KEY"),
            "chat_model": "anthropic/claude-3.5-sonnet",
            "embed_model": "openai/text-embedding-3-small",
        },
        # Grok for specialized tasks
        "grok_profile": {
            "provider": "grok",
            "client_backend": "httpx",
            "base_url": "https://api.x.ai/v1",
            "api_key": os.getenv("XAI_API_KEY"),
            "chat_model": "grok-2-latest",
        },
    }
)
```

Sources: [tests/test_openrouter.py:102-121](), [docs/providers/grok.md:38-49](), [examples/example_4_openrouter_memory.py:65-76]()

---

## OpenRouter-Specific Setup

### OpenRouter Backend Implementation

The `OpenRouterLLMBackend` class [src/memu/llm/backends/openrouter.py:8-12]() implements the OpenAI-compatible API format for OpenRouter.

**Summary Payload Structure [src/memu/llm/backends/openrouter.py:14-30]():**
```python
{
    "model": "anthropic/claude-3.5-sonnet",
    "messages": [
        {"role": "system", "content": "Summarize the text..."},
        {"role": "user", "content": "text_to_summarize"}
    ],
    "temperature": 0.2,
    "max_tokens": 4096
}
```

**Vision Payload Structure [src/memu/llm/backends/openrouter.py:35-70]():**
The backend supports sending base64 encoded images with a text prompt.

Sources: [src/memu/llm/backends/openrouter.py:14-70]()

---

## Grok (xAI) Provider

memU includes first-class support for Grok via `GrokBackend` [src/memu/llm/backends/grok.py:6-9]().

**Configuration Defaults [docs/providers/grok.md:27-31]():**
- **Base URL**: `https://api.x.ai/v1`
- **Model**: `grok-2-latest`
- **API Key Env**: `GROK_API_KEY` or `XAI_API_KEY` [docs/integrations/grok.md:12-18]()

Sources: [docs/providers/grok.md:1-49](), [src/memu/llm/backends/grok.py:6-12]()

---

## LazyLLM Integration

The `LazyLLMClient` [src/memu/llm/lazyllm_client.py:9-10]() allows memU to leverage the LazyLLM framework for multi-model access, including support for Qwen models.

### LazyLLM Data Flow

```mermaid
graph LR
    subgraph "MemoryService_App"
        SERVICE["MemoryService.memorize()"]
    end
    
    subgraph "LazyLLM_Client_Logic"
        L_CLIENT["LazyLLMClient.chat()"]
        L_MODULE["lazyllm.OnlineModule<br/>type='llm'"]
        L_VLM["lazyllm.OnlineModule<br/>type='vlm'"]
    end
    
    subgraph "Model_Backends"
        QWEN["Qwen / Online Services"]
    end
    
    SERVICE --> L_CLIENT
    L_CLIENT --> L_MODULE
    L_MODULE --> QWEN
```

**Key Features:**
- **Asynchronous Execution**: Uses `asyncio.to_thread` to wrap synchronous LazyLLM calls [src/memu/llm/lazyllm_client.py:35-42]().
- **Multimodal Support**: Dedicated `vision`, `embed`, and `transcribe` methods [src/memu/llm/lazyllm_client.py:93-159]().
- **Source Selection**: Configurable sources for LLM, VLM, Embeddings, and STT [src/memu/llm/lazyllm_client.py:14-33]().

Sources: [src/memu/llm/lazyllm_client.py:9-159](), [examples/example_5_with_lazyllm_client.py:1-217]()

---

## Complete Workflow Example (OpenRouter)

This walkthrough based on `example_4_openrouter_memory.py` shows how to process multiple conversations into memory categories.

1. **Initialization**: Configure `MemoryService` with OpenRouter credentials [examples/example_4_openrouter_memory.py:65-76]().
2. **Memorization**: Loop through JSON conversation files and call `service.memorize()` [examples/example_4_openrouter_memory.py:88-97]().
3. **Category Extraction**: The system extracts `MemoryCategory` objects from the results [examples/example_4_openrouter_memory.py:97-97]().
4. **Persistence**: Write the summarized memory categories to Markdown files [examples/example_4_openrouter_memory.py:22-43]().

Sources: [examples/example_4_openrouter_memory.py:1-113](), [tests/test_openrouter.py:46-65]()

---

## Provider Comparison

| Provider | Backend Class | Default Model | Base URL |
| :--- | :--- | :--- | :--- |
| `openai` | `OpenAILLMBackend` | `gpt-4o` | `https://api.openai.com/v1` |
| `grok` | `GrokBackend` | `grok-2-latest` | `https://api.x.ai/v1` |
| `openrouter` | `OpenRouterLLMBackend` | N/A | `https://openrouter.ai` |
| `doubao` | `DoubaoLLMBackend` | N/A | `https://ark.cn-beijing.volces.com` |

Sources: [src/memu/llm/backends/__init__.py:1-7](), [docs/providers/grok.md:27-31](), [tests/llm/test_grok_provider.py:10-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/inmemory/repositories/memory_item_repo.py](src/memu/database/inmemory/repositories/memory_item_repo.py)
- [src/memu/database/models.py](src/memu/database/models.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/database/postgres/repositories/memory_item_repo.py](src/memu/database/postgres/repositories/memory_item_repo.py)
- [src/memu/database/repositories/memory_item.py](src/memu/database/repositories/memory_item.py)
- [src/memu/database/sqlite/repositories/memory_item_repo.py](src/memu/database/sqlite/repositories/memory_item_repo.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)
- [src/memu/prompts/memory_type/__init__.py](src/memu/prompts/memory_type/__init__.py)
- [src/memu/prompts/memory_type/tool.py](src/memu/prompts/memory_type/tool.py)
- [src/memu/utils/tool.py](src/memu/utils/tool.py)
- [src/memu/workflow/__init__.py](src/memu/workflow/__init__.py)
- [src/memu/workflow/interceptor.py](src/memu/workflow/interceptor.py)
- [src/memu/workflow/runner.py](src/memu/workflow/runner.py)
- [src/memu/workflow/step.py](src/memu/workflow/step.py)
- [tests/test_inmemory.py](tests/test_inmemory.py)
- [tests/test_tool_memory.py](tests/test_tool_memory.py)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the memU framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Memory Entities

### Resource
The raw input unit of the memory system. A `Resource` represents an external data source (conversation log, document, image, or video) that has been ingested into the system.
*   **Implementation**: Defined as a Pydantic model in [src/memu/database/models.py:68-74]().
*   **Data Flow**: Ingested during the `ingest_resource` step of the memorize pipeline [src/memu/app/memorize.py:99-106](). It includes a `local_path` where the file is stored and an optional `embedding` for semantic search.

### MemoryItem
The fundamental unit of extracted "fact" or "insight". Unlike a Resource, which is raw data, a `MemoryItem` is a structured summary of a specific piece of information.
*   **Implementation**: Defined in [src/memu/database/models.py:76-82]().
*   **Salience**: Items can track their own importance via `reinforcement_count` and `last_reinforced_at` stored in the `extra` field [src/memu/database/models.py:84-87]().
*   **Types**: Items are categorized by `MemoryType` (profile, event, knowledge, behavior, skill, tool) [src/memu/database/models.py:12-12]().

### MemoryCategory
A high-level organizational unit (similar to a folder in a file system) that groups related `MemoryItems`.
*   **Implementation**: Defined in [src/memu/database/models.py:96-101]().
*   **Dynamic Summary**: Categories maintain a `summary` that is periodically updated by the LLM to reflect the collective knowledge of its associated items [src/memu/app/memorize.py:149-156]().

### CategoryItem
A join table/relation entity that links a `MemoryItem` to a `MemoryCategory`.
*   **Implementation**: Defined in [src/memu/database/models.py:103-106]().

---

## Architectural Concepts

### Memory as File System
An abstraction where the memory hierarchy is treated like a directory structure to improve developer intuition.
*   **Categories** $\approx$ Folders
*   **MemoryItems** $\approx$ Files
*   **Resources** $\approx$ Mount points
*   **Cross-references** $\approx$ Symlinks (implemented via `ref_id` in the `extra` field) [src/memu/database/models.py:89-89]().

### Scoped Models
A pattern used to inject user-specific fields (like `user_id` or `org_id`) into core memory entities without hardcoding them into the base classes.
*   **Mechanism**: The `merge_scope_model` function dynamically creates new classes at runtime that inherit from both a `UserConfig` model and a `BaseRecord` [src/memu/database/models.py:108-121]().
*   **Usage**: Initialized in `MemoryService` via `build_scoped_models` [src/memu/app/service.py:77-80]().

### Salience-Aware Ranking
A retrieval strategy that ranks memories based on a combination of semantic similarity, frequency of reinforcement, and temporal recency.
*   **Formula**: Implemented in `cosine_topk_salience` [src/memu/database/inmemory/repositories/memory_item_repo.py:180-192]().
*   **Configuration**: Controlled by `RetrieveItemConfig` with `ranking="salience"` [src/memu/app/settings.py:160-163]().

---

## Pipeline & Execution

### WorkflowStep
A discrete unit of work within a memory pipeline. Each step defines its requirements, what it produces, and the capabilities it needs (e.g., `llm`, `vector`, `io`).
*   **Implementation**: [src/memu/workflow/step.py]().
*   **Registration**: Steps are assembled into pipelines within `MemorizeMixin` [src/memu/app/memorize.py:97-166]() and `RetrieveMixin` [src/memu/app/retrieve.py:106-194]().

### LLM Interceptor
A middleware-like system that allows developers to hook into LLM calls (before, after, or on error) for logging, cost tracking, or data modification.
*   **Registry**: `LLMInterceptorRegistry` manages these hooks [src/memu/llm/wrapper.py:128-135]().
*   **Context**: Each call provides an `LLMCallContext` containing metadata like `operation` and `step_id` [src/memu/llm/wrapper.py:18-26]().

---

## System Mapping Diagrams

### Memory Processing Data Flow
This diagram maps the natural language "Memorize" process to the internal code entities and steps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'User said they like coffee'"]
    end

    subgraph "Code Entity Space (MemoryService)"
        MS["MemoryService.memorize()"]
        Ingest["_memorize_ingest_resource"]
        Extract["_memorize_extract_items"]
        Persist["_memorize_persist_and_index"]
    end

    subgraph "Storage Layer (Models)"
        Res["Resource Model"]
        Item["MemoryItem Model"]
        Cat["MemoryCategory Model"]
    end

    Input --> MS
    MS --> Ingest
    Ingest --> Res
    MS --> Extract
    Extract --> Item
    MS --> Persist
    Persist --> Cat
    Item -.->|linked by CategoryItem| Cat
```
**Sources**: [src/memu/app/service.py:49-50](), [src/memu/app/memorize.py:65-95](), [src/memu/database/models.py:68-106]()

### Retrieval Logic Mapping
This diagram shows how a user query is transformed through the RAG pipeline into retrieved code entities.

```mermaid
graph LR
    subgraph "Query Space"
        Q["User Query"]
        RQ["Rewritten Query"]
    end

    subgraph "Retrieval Pipeline (RetrieveMixin)"
        RI["_rag_route_intention"]
        RC["_rag_route_category"]
        RIH["_rag_recall_items"]
    end

    subgraph "Database Space (Repositories)"
        VSC["vector_search_categories"]
        VSI["vector_search_items"]
    end

    Q --> RI
    RI --> RQ
    RQ --> RC
    RC --> VSC
    VSC --> RIH
    RIH --> VSI
    VSI --> Result["List[MemoryItem]"]
```
**Sources**: [src/memu/app/retrieve.py:42-86](), [src/memu/app/retrieve.py:106-163](), [src/memu/database/repositories/memory_item.py:50-52]()

---

## Abbreviations & Jargon

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation | The standard fast retrieval method using vector search. | [src/memu/app/retrieve.py:106]() |
| **VLM** | Vision Language Model | LLM backend capable of processing image/video resources. | [src/memu/app/settings.py:98]() |
| **STT** | Speech-to-Text | Component used for audio resource ingestion. | [src/memu/app/settings.py:99]() |
| **Salience** | Salience | A score combining semantic similarity, frequency, and recency. | [src/memu/database/inmemory/vector.py]() |
| **Dedupe** | Deduplication | Process of merging similar facts into a single reinforced item. | [src/memu/app/memorize.py:131-138]() |
| **Content Hash** | Content Hash | A 16-char hex string used to identify unique memory content. | [src/memu/database/models.py:15-32]() |

**Sources**: [src/memu/app/settings.py:92-100](), [src/memu/database/models.py:15-32](), [src/memu/app/retrieve.py:106-163]()