<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .gitattributes
- README.md
- docs/README.md
- docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md
- docs/architecture/multi-agent-adaptation-spec-2026-06-05.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py

</details>



## Purpose and Scope

This page provides a comprehensive overview of the webnovel-writer system's fundamental architectural components, design patterns, and tier relationships. It covers the three-tier architecture (Skills, Agents, Data Layer), the v5.1 architectural migration from monolithic JSON to hybrid SQLite, and how components interact through defined interfaces.

For detailed information about specific subsystems, see:
- [Dual-Agent Architecture (v5.1)](#3.1) — Explain the separation between Context Agent (read-only) and Data Agent (write-only), their responsibilities and interaction patterns. Document the model:inherit setting and how sub-agents dynamically use the active Claude model.
- [Storage System (v5.1)](#3.2) — Document the v5.1 migration from monolithic JSON to hybrid SQLite+JSON architecture, explaining state.json, index.db, and vectors.db. Cover the mixin-based IndexManager design (IndexChapterMixin, IndexEntityMixin, IndexDebtMixin, IndexReadingMixin, IndexObservabilityMixin) and the SQLStateManager integration.
- [StateManager and Concurrency Control](#3.3) — Explain the StateManager's role, pending patch system (_EntityPatch), lock-reread-merge-write pattern using filelock, and atomic write mechanisms via security_utils.atomic_write_json. Document the SQLStateManager dual-write strategy.
- [Configuration System](#3.4) — Document DataModulesConfig, environment variable loading (three-tier: process env > project .env > global ~/.claude/webnovel-writer/.env), configuration categories, and how to customize system behavior. Cover the config.py module and its role in the data_modules package.
- [RAG Hybrid Retrieval](#3.5) — Explain the three-stage RAG architecture: vector search + BM25 + reranking, including configuration and API integration. Document the QueryRouter (auto/vector/bm25/hybrid/graph_hybrid modes), RRF fusion, the parent-child chunk indexing strategy, and fallback behavior when embedding keys are absent.
- [Long-Term Memory System](#3.6) — Document the long-term memory subsystem introduced in v6.x: the ScratchpadManager (memory_scratchpad.json), MemoryOrchestrator, MemoryWriter, MemoryItem schema, and the compactor. Explain the memory contract protocol (memory_contract.py) and the MemoryContractAdapter. Cover the seven memory categories (character_state, story_fact, world_rule, timeline, open_loop, reader_promise, relationship), the working/episodic/semantic budget allocation, and the bootstrap_from_index migration path.

Sources: [README.md:11-16](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:1-10]()

---

## Three-Tier Architecture

The webnovel-writer system employs a **three-tier architecture** designed to solve AI writing's "forgetting" and "hallucination" problems for long-form webnovel creation. The architecture strictly separates user commands (Skills), AI intelligence (Agents), and persistent storage (Data Layer).

### Layer 1: Skills (User Commands)
The Skills layer exposes the Claude Code commands that form the user interface. These are orchestration scripts that manage the workflow between agents and data modules. The system provides 8 core skills:
- `/webnovel-init`: Initializes a new book project [README.md:37]().
- `/webnovel-plan`: Plans volume and chapter outlines [README.md:38]().
- `/webnovel-write`: The core writing workflow, including context assembly, drafting, review, polishing, and data extraction [README.md:39]().
- `/webnovel-review`: Reviews chapters for quality [README.md:40]().
- `/webnovel-query`: Queries project status, entities, and foreshadowing [README.md:41]().
- `/webnovel-learn`: Extracts reusable writing patterns into long-term memory [README.md:42]().
- `/webnovel-dashboard`: Launches a read-only visualization panel [README.md:43]().
- `/webnovel-doctor`: Performs health checks on project files, databases, RAG, and dependencies [README.md:44]().

Sources: [README.md:35-44](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:61-73]()

### Layer 2: Agents (AI Intelligence)
The Agents layer implements specialized AI agents with strict permission boundaries. The v5.1 architecture introduced the **Dual-Agent Model**:
- **Context Agent** (`context-agent.md`): A read-only agent that assembles the "Creation Execution Package" or "task book" for writing [README.md:156-157]().
- **Data Agent** (`data-agent.md`): A write-only agent that extracts entities and updates the database after a chapter is written [README.md:160-161]().
- **Review Agents** (`reviewer.md`): Parallel checkers (e.g., High-point, Consistency, Pacing, OOC, Continuity) that enforce quality gates and provide feedback [README.md:158-159]().
- **Deconstruction Agent** (`deconstruction-agent.md`): Used during initialization to analyze reference texts and extract patterns [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:95-96]().

Sources: [README.md:51](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:74-83]()

### Layer 3: Data Layer (Persistent Storage)
The Data layer uses a **hybrid SQLite+JSON architecture** (v5.1) to ensure performance and data integrity:
- `.story-system/`: The "single source of truth" for pre-write contracts and post-write commits [README.md:63-64]().
- `.webnovel/state.json`: A lightweight, read-model JSON file for runtime metadata and progress tracking [README.md:65]().
- `index.db`: A structured SQLite database for entities, aliases, state changes, relationships, and other indexed data [README.md:66]().
- `vectors.db`: A SQLite database storing vector embeddings for RAG-based semantic retrieval [README.md:66]().
- `summaries/`: Stores chapter summaries [README.md:66]().
- `memory_scratchpad.json`: Stores long-term memory items [README.md:66]().
- `projection_log.jsonl`: Logs the execution of data projections to various read models [README.md:67]().

Sources: [README.md:63-67](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:78-79]()

---

## System Component Relationships

The following diagram bridges the **Natural Language Space** (user commands and agent roles) with the **Code Entity Space** (Python classes and database files).

**Diagram: Component Integration Map**

```mermaid
graph TB
    subgraph "Skills (User Interface)"
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        QUERY["/webnovel-query"]
        LEARN["/webnovel-learn"]
        DASHBOARD["/webnovel-dashboard"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph "Agents (Intelligence)"
        CA["Context Agent<br/>(agents/context-agent.md)"]
        DA["Data Agent<br/>(agents/data-agent.md)"]
        REV["Reviewer<br/>(agents/reviewer.md)"]
        DECON["Deconstruction Agent<br/>(agents/deconstruction-agent.md)"]
    end
    
    subgraph "Runtime CLI (scripts/webnovel.py)"
        WEBNOVEL_CLI["webnovel.py"]
    end

    subgraph "Data Modules (Python Packages)"
        DM_CONFIG["data_modules.config.DataModulesConfig"]
        SM_STATE["data_modules.state_manager.StateManager"]
        IM_INDEX["data_modules.index_manager.IndexManager"]
        RAG_ADAPTER["data_modules.rag_adapter.RAGAdapter"]
        MEM_ORCH["data_modules.memory_orchestrator.MemoryOrchestrator"]
        CHAP_OUT_LOADER["scripts.chapter_outline_loader.load_chapter_outline"]
    end
    
    subgraph "Storage (Data Layer)"
        STORY_SYS[".story-system/"]
        STATE_JSON[".webnovel/state.json"]
        INDEX_DB["index.db"]
        VECTORS_DB["vectors.db"]
        MEM_SCRATCH[".webnovel/memory_scratchpad.json"]
        OUTLINES["大纲/"]
        SETTINGS["设定集/"]
    end
    
    INIT --> WEBNOVEL_CLI
    PLAN --> WEBNOVEL_CLI
    WRITE --> WEBNOVEL_CLI
    QUERY --> WEBNOVEL_CLI
    LEARN --> WEBNOVEL_CLI
    DASHBOARD --> WEBNOVEL_CLI
    DOCTOR --> WEBNOVEL_CLI

    WEBNOVEL_CLI --> DM_CONFIG
    WEBNOVEL_CLI --> SM_STATE
    WEBNOVEL_CLI --> IM_INDEX
    WEBNOVEL_CLI --> RAG_ADAPTER
    WEBNOVEL_CLI --> MEM_ORCH
    WEBNOVEL_CLI --> CHAP_OUT_LOADER

    WRITE -- "calls Agent tool" --> CA
    WRITE -- "calls Agent tool" --> REV
    WRITE -- "calls Agent tool" --> DA
    INIT -- "calls Agent tool" --> DECON

    CA --> CHAP_OUT_LOADER
    CA --> SM_STATE
    CA --> IM_INDEX
    CA --> RAG_ADAPTER
    CA --> MEM_ORCH

    DA --> SM_STATE
    DA --> IM_INDEX
    DA --> RAG_ADAPTER
    DA --> MEM_ORCH

    REV --> SM_STATE
    REV --> IM_INDEX

    DECON --> RAG_ADAPTER

    SM_STATE --> STATE_JSON
    SM_STATE --> INDEX_DB
    IM_INDEX --> INDEX_DB
    RAG_ADAPTER --> VECTORS_DB
    MEM_ORCH --> MEM_SCRATCH

    CHAP_OUT_LOADER --> OUTLINES
    CA --> SETTINGS
    CA --> STORY_SYS
    DA --> STORY_SYS
    WEBNOVEL_CLI --> STORY_SYS
```

Sources: [README.md:48-60](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:29-59](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:156-161](), [webnovel-writer/scripts/chapter_outline_loader.py:149-166]()

---

## v5.1 Architectural Migration

The v5.1 update moved the system from a monolithic JSON state to a hybrid SQLite model to prevent "token explosion" and handle multi-volume projects.

### v5.1 Storage Split
Data is partitioned based on its query patterns and size constraints:

**Diagram: Data Partitioning Logic**

```mermaid
graph LR
    subgraph "state.json (Read Model / Metadata)"
        P["progress"]
        PS["protagonist_state"]
        ST["strand_tracker"]
        PM["project_memory"]
    end
    
    subgraph "index.db (Structured / Indexed / Canonical)"
        E["entities"]
        A["aliases"]
        SC["state_changes"]
        F["foreshadowing_index"]
        REL["relationships"]
        DEBT["chase_debt"]
        REV_METRICS["review_metrics"]
        SCENES["scenes"]
    end
    
    subgraph "vectors.db (Unstructured / Semantic)"
        V["embeddings"]
        C["content_chunks"]
    end

    subgraph "memory_scratchpad.json (Long-Term Memory)"
        MI["MemoryItem"]
        COMPACTOR["Compacted Memory"]
    end

    subgraph ".story-system/ (Source of Truth)"
        CONTRACTS["runtime contracts"]
        COMMITS["CHAPTER_COMMITs"]
    end
    
    SM_STATE["StateManager"] --> P & PS & ST & PM
    IM_INDEX["IndexManager"] --> E & A & SC & F & REL & DEBT & REV_METRICS & SCENES
    RAG_ADAPTER["RAGAdapter"] --> V & C
    MEM_ORCH["MemoryOrchestrator"] --> MI & COMPACTOR
    WEBNOVEL_CLI["webnovel.py"] --> CONTRACTS & COMMITS
```

Sources: [README.md:63-67](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:78-79]()

---

## Core Design Patterns

### 1. Dual-Agent Pattern (Read/Write Separation)
The system separates the **Context Agent** (which builds the prompt) from the **Data Agent** (which processes the output). This ensures that the agent writing the story is not distracted by the overhead of managing database updates, and vice-versa.
- **Context Agent**: Reads from `index.db`, `state.json`, `memory_scratchpad.json`, and `.story-system/` to create a "task book" [README.md:156-157]().
- **Data Agent**: Analyzes the generated chapter to update `index.db`, `vectors.db`, `state.json`, and `memory_scratchpad.json` via the projection system [README.md:160-161]().

For details, see [Dual-Agent Architecture (v5.1)](#3.1).
Sources: [README.md:156-161]()

### 2. Anti-Hallucination Three Laws
The architecture enforces three core principles to maintain narrative consistency:
- **Outline is Law**: The Context Agent is forced to load chapter outlines; deviation is a failure state [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:79]().
- **Setting is Physics**: The Consistency Checker validates all AI output against the `设定集/` (Settings) directory.
- **Inventions Must Be Identified**: Any new entity introduced by the AI must be extracted and indexed by the Data Agent.

For details, see [Anti-Hallucination Three Laws](#1.2).
Sources: [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:79]()

### 3. Strand Weave Pacing System
A specialized pacing logic (Quest/Fire/Constellation) is embedded in the `state.json`'s `strand_tracker`. It enforces rhythm redlines, such as ensuring the main plot (Quest) doesn't stall for more than 5 chapters.

For details, see [Strand Weave Pacing System](#7.2).

### 4. Hybrid RAG Retrieval
The system uses a three-stage retrieval pipeline:
1. **QueryRouter**: Automatically selects between vector, BM25, or hybrid modes [README.md:131]().
2. **RRF Fusion**: Combines results from multiple search strategies.
3. **Reranking**: Uses `jina-reranker-v3` to ensure the most relevant context is placed in the top-K results [README.md:127-128]().

For details, see [RAG Hybrid Retrieval](#3.5).
Sources: [README.md:131](), [README.md:127-128]()

### 5. Long-Term Memory System
Introduced in v6.x, the long-term memory system captures and manages crucial story elements to combat AI forgetting. It uses a `memory_scratchpad.json` managed by the `ScratchpadManager` and orchestrated by the `MemoryOrchestrator`. Memories are categorized (e.g., `character_state`, `story_fact`, `world_rule`) and compacted to manage budget.

For details, see [Long-Term Memory System](#3.6).

---

## Project Directory Structure

The physical file layout reflects the logical separation of concerns.

| Layer | Directory | Purpose |
|-------|-----------|---------|
| **Workspace** | `.claude/` | Pointer to the current active project (`.webnovel-current-project`). |
| **Data Layer** | `.webnovel/` | Contains `state.json`, `index.db`, `vectors.db`, `memory_scratchpad.json`, `projection_log.jsonl`, and backups. |
| **Source of Truth** | `.story-system/` | Stores pre-write contracts and post-write `CHAPTER_COMMIT` events. |
| **Content** | `正文/` | Chapter markdown files. |
| **Planning** | `大纲/` | Volume and chapter outlines. |
| **Settings** | `设定集/` | Character bios, world-building, and power systems. |
| **Reports** | `审查报告/` | Stores chapter review reports. |

Sources: [README.md:103-109]()

---

## Summary of Child Pages

- [Dual-Agent Architecture (v5.1)](#3.1): Detailed breakdown of Context vs. Data agents, their responsibilities, and interaction patterns.
- [Storage System (v5.1)](#3.2): Schema definitions for SQLite and JSON structures, including `state.json`, `index.db`, and `vectors.db`.
- [StateManager and Concurrency Control](#3.3): How the system handles state updates, pending patches, file locking, and atomic writes.
- [Configuration System](#3.4): Environment variables, `DataModulesConfig` settings, and configuration loading hierarchy.
- [RAG Hybrid Retrieval](#3.5): The mechanics of vector search, BM25, reranking, and the `QueryRouter`.
- [Long-Term Memory System](#3.6): Explanation of the `ScratchpadManager`, `MemoryOrchestrator`, `MemoryItem` schema, and memory categories.

---

