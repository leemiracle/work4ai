<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 3 Memory Pipeline · fetched 2026-11-13 -->

# Memory Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/memory/extract/pipeline/user_memory.py](src/everos/memory/extract/pipeline/user_memory.py)
- [src/everos/memory/search/agentic.py](src/everos/memory/search/agentic.py)
- [src/everos/service/memorize.py](src/everos/service/memorize.py)

</details>



The **Memory Pipeline** is the core engine of EverOS, responsible for transforming raw, unstructured conversation data, agent trajectories, and external documents into a structured, multi-dimensional memory graph. It handles the full lifecycle of a memory—from the moment a message or document is received to its long-term storage in Markdown, semantic indexing in LanceDB or Milvus, and background evolution via the Offline Memory Engine (OME) [docs/how-memory-works.md:1-5]().

This pipeline operates as a dual-track process: a **Synchronous Track** that ensures immediate persistence to Markdown (the source of truth) and an **Asynchronous Track** that handles deep semantic extraction, indexing, and periodic reflection [docs/how-memory-works.md:109-132]().

## Pipeline Overview

The pipeline is orchestrated by the `memorize` and `knowledge` services and follows a structured flow [src/everos/service/memorize.py:1-21]():

1.  **Ingestion & Parsing**: Raw messages are ingested via `MemorizeAddRequest` and parsed into standardized content objects [docs/how-memory-works.md:110-110](). Documents follow a specialized knowledge ingestion path [docs/knowledge.md:15-20]().
2.  **Boundary Detection**: For chat sessions, the system determines conversation boundaries to create discrete `MemCell` entries [docs/how-memory-works.md:112-115]().
3.  **Extraction**: The `UserMemoryPipeline` and agent memory pipelines extract semantic layers like Episodes, Atomic Facts, and Agent Skills [docs/how-memory-works.md:119-120]().
4.  **Persistence**: The "Markdown-first" strategy ensures data is written to the `.md` source tree before returning responses [docs/how-memory-works.md:120-122]().
5.  **Cascade & Indexing**: The cascade daemon watches for Markdown changes and syncs them to the derived search indexes [docs/how-memory-works.md:129-133]().

### System Flow: Natural Language to Code Entities

The following diagram illustrates how natural language input is transformed into specific code entities and stored across the storage stack, bridging natural language space to code entity space.

**Memory Ingestion Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawMsg["RawMessage"]
        MultimodalContent["MultimodalContent"]
        UploadedDoc["UploadedDocument"]
    end

    subgraph "CodeEntitySpace"
        A["MemorizeAddRequest"]
        B["IngestService"]
        C["UserMemoryPipeline"]
        D["AlgoMemCell"]
        E["Episode"]
        F["AtomicFact"]
        K["KnowledgeService"]
        T["KnowledgeTopic"]
    end

    subgraph "InfrastructureLayer"
        G["EpisodeWriter"]
        H["SqliteManagerMdChangeState"]
        I["LancedbManagerTables"]
    end

    RawMsg & MultimodalContent --> A
    UploadedDoc --> K
    A --> B
    B --> C
    K --> T
    C --> D
    D --> E & F
    E & F & T --> G
    G -- "Watcher" --> H
    H -- "Reconciler" --> I
```
Sources: [docs/how-memory-works.md:109-134](), [src/everos/memory/extract/pipeline/user_memory.py:53-80]()

---

## 3.1. Memory Extraction: Ingest, Parse, and Pipeline

The first stage involves the ingest service, which standardizes incoming messages and handles multimodal parsing [docs/how-memory-works.md:109-116](). The pipeline uses LLM-based boundary detection to segment message streams into manageable cells, creating `MemCell` records and triggering downstream user and agent memory pipelines [src/everos/service/memorize.py:1-21]().

The extraction subsystem relies on the `PromptSlot` system to load customizable system prompts dynamically via `PromptLoader`, avoiding hardcoded templates [src/everos/memory/prompt_slots.py:1-50](). For detailed information on the ingest service, boundary detection, and atomic fact extraction, see [Memory Extraction: Ingest, Parse, and Pipeline](#3.1).

Sources: [docs/how-memory-works.md:109-134](), [src/everos/service/memorize.py:1-21](), [src/everos/memory/prompt_slots.py:1-50]()

---

## 3.2. Memory Strategies: User and Agent Memory Types

EverOS supports multiple memory models, each governed by specialized extraction strategies [docs/how-memory-works.md:17-20](). User memories include `Episode` narratives, `AtomicFact` knowledge items, `Foresight` predictions, and user profiles [docs/how-memory-works.md:59-65](). Agent memories encompass `AgentCase` execution traces and `AgentSkill` capabilities [docs/how-memory-works.md:68-71]().

Strategies are conditionally executed based on available component capabilities (such as embedding providers), safely no-oping when features are disabled without crashing upstream execution [src/everos/service/memorize.py:115-144](). For details on per-type extraction functions and clustering routines, see [Memory Strategies: User and Agent Memory Types](#3.2).

Sources: [docs/how-memory-works.md:57-71](), [src/everos/service/memorize.py:115-144]()

---

## 3.3. Cascade Daemon: Markdown-to-Index Sync

The cascade daemon is a background subsystem maintaining eventual consistency between the Markdown source tree and the derived search indexes [docs/how-memory-works.md:129-134](). It uses a combination of filesystem watchers, scanners, and workers (`claim_pending_batch`) to process changes recorded in the `md_change_state` SQLite table [docs/how-memory-works.md:75-76]().

The daemon runs supervised loops with automated optimize, prune, and rebuild beats, supported by an operational runbook for manual maintenance (`status`, `sync`, `fix`, `backfill`, `rebuild`) [docs/how-memory-works.md:91-95](). For full architectural details, see [Cascade Daemon: Markdown-to-Index Sync](#3.3).

Sources: [docs/how-memory-works.md:74-96](), [docs/how-memory-works.md:129-134]()

---

## 3.4. OME: Offline Memory Engine

The **Offline Memory Engine (OME)** is an isolated background task scheduler responsible for executing long-running memory maintenance and consolidation strategies [docs/how-memory-works.md:124-127](). Built on `engine.py` and APScheduler storage backends, OME enforces strict isolation rules, preventing background jobs from importing live request services or entrypoint layers [docs/how-memory-works.md:77-79]().

OME supports hot-reloading configuration via `ome.toml` and exposes manual trigger endpoints (`POST /api/v2/ome/trigger`) with exponential backoff and jitter [docs/how-memory-works.md:77-83](). For subsystem internals and job execution rules, see [OME: Offline Memory Engine](#3.4).

Sources: [docs/how-memory-works.md:77-85](), [docs/how-memory-works.md:124-127]()

---

## 3.5. Reflection: Episode Consolidation

Reflection is an offline self-improvement mechanism that periodically consolidates fragmented conversational episodes into coherent narratives [docs/reflection.md:3-9](). Executed via the `reflect_episodes` OME strategy, it follows a strict pipeline: Select clustered episodes, Merge them chronologically via LLM, Re-extract atomic facts from the merged text, and Deprecate superseded source files [docs/reflection.md:112-132]().

Merged narratives are stored in Markdown with `parent_type: cluster`, and audit reports are maintained in SQLite [docs/reflection.md:58-67](). For operational guidance and pipeline details, see [Reflection: Episode Consolidation](#3.5).

Sources: [docs/reflection.md:3-178]()

---

## 3.6. Multimodal Memory

EverOS treats non-text content—including images, PDFs, audio, office documents, HTML, and email—as first-class citizens in the ingestion pipeline [docs/multimodal.md:3-8](). Using the `everalgo-parser` optional extension, the parser module normalizes diverse binary formats into standard text payloads [docs/multimodal.md:31-48]().

Complex office document formats require a running LibreOffice instance for conversion before LLM parsing [docs/multimodal.md:76-86](). Once normalized, multimodal contents enter the standard extraction and indexing pipeline alongside regular text messages [docs/multimodal.md:31-48](). For complete configuration and payload format guidelines, see [Multimodal Memory](#3.6).

Sources: [docs/multimodal.md:3-90]()

---

### Component Interaction Diagram

This diagram shows how internal components interact during a memorize call, bridging service entrypoints to persistence and extraction code entities.

**Memorize Service Interaction**
```mermaid
sequenceDiagram
    participant API as "FastAPI"
    participant SVC as "MemorizeService"
    participant PIPE as "UserMemoryPipeline"
    participant MD as "EpisodeWriter"
    participant DB as "SqliteManager"
    participant CAS as "CascadeDaemon"

    API->>SVC: memorize(payload)
    SVC->>PIPE: run()
    PIPE->>MD: append_entry()
    MD-->>PIPE: success
    PIPE->>DB: upsert()
    PIPE-->>SVC: PipelineOutcome
    SVC-->>API: 200 OK
    
    Note over CAS, DB: Asynchronous Indexing
    CAS->>DB: claim_pending_batch()
    CAS->>MD: read_content()
    CAS->>CAS: lancedb_upsert()
```
Sources: [src/everos/memory/extract/pipeline/user_memory.py:73-163](), [docs/how-memory-works.md:109-134]()

### Storage Layer Responsibilities

| Layer | Backed by | Role | Consistency |
| :--- | :--- | :--- | :--- |
| **Markdown** | `.md` files | Source of Truth (Human Readable) | Strong (Sync Write) |
| **SQLite** | `system.db` | System State & Cascade Queue | Strong |
| **LanceDB / Milvus** | `.lance` / Remote | Vector & BM25 Index | Eventual (Async Indexing) |

Sources: [docs/how-memory-works.md:26-34]()

---

