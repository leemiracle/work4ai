# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- docs/architecture/overview.md
- docs/guides/commands.md
- docs/guides/genres.md
- docs/guides/rag-and-config.md
- docs/operations/operations.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/__init__.py
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/run_behavior_evals.py

</details>



## Purpose and Scope

This document provides a high-level introduction to the **webnovel-writer** system, an AI-assisted long-form webnovel creation platform built on Claude Code. The system is designed to support **200万字 (2 million words)** continuous serialization without the typical degradation problems of AI writing tools—namely, context forgetting and narrative hallucination. [README.md:1-10]()

This overview covers:
- The problem webnovel-writer solves.
- Core architectural principles (Anti-hallucination Three Laws).
- System architecture across three layers: Skills, Agents, and Data.
- Storage architecture and data flow.
- Typical workflow overview.

For detailed information on specific subsystems:
- **Architecture details**: see [System Architecture](#1.1)
- **Anti-Hallucination principles**: see [Anti-Hallucination Three Laws](#1.2)

Sources: [README.md:1-10](), [README.md:119-128]()

---

## Problem Statement: AI Hallucination in Long-Form Writing

Traditional AI writing tools fail at long-form serialization due to three critical problems:

| Problem | Manifestation | Impact |
|---------|---------------|--------|
| **Context Forgetting** | AI cannot recall events from 50+ chapters ago | Continuity errors, forgotten plot threads |
| **Narrative Hallucination** | AI invents facts contradicting established canon | Power level inconsistencies, timeline violations |
| **Entity Confusion** | AI conflates similar characters or misuses aliases | "萧炎" vs "小炎子" treated as different people |

**webnovel-writer solves this through architectural constraints:** [README.md:10-10]()
1. **Forced outline adherence**: Prevents plot drift.
2. **Structured world-building storage**: Uses SQLite indexing to prevent canon violations.
3. **Automated entity extraction**: Prevents identity confusion via disambiguation.
4. **RAG-based semantic retrieval**: Provides relevant historical context.
5. **Multi-dimensional quality gates**: Catches errors before they propagate.

Sources: [README.md:8-10](), [README.md:119-128]()

---

## Anti-Hallucination Three Laws

The system enforces three immutable constraints that prevent AI from introducing inconsistencies. For details, see [Anti-Hallucination Three Laws](#1.2).

### Law 1: 大纲即法律 (Outline is Law)
The chapter outline is the authoritative specification. AI must not deviate from the planned plot points. This is enforced by the Context Agent which loads the chapter outline [docs/architecture/overview.md:16-16]().

### Law 2: 设定即物理 (Setting is Physics)
World-building rules (power systems, geography, factions) are immutable laws of physics. AI cannot contradict established settings. This is enforced by the Reviewer Agent's consistency checks [docs/architecture/overview.md:17-17]().

### Law 3: 发明需识别 (Inventions Must Be Identified)
New entities (characters, locations, items) must be extracted and indexed. No "ghost entities" that exist only in AI memory. This is enforced by the Data Agent's automatic extraction and disambiguation [docs/architecture/overview.md:18-18]().

Sources: [README.md:119-128](), [docs/architecture/overview.md:16-18]()

---

## System Architecture Overview

The system is organized into a three-tier architecture: **Skills**, **Agents**, and the **Data Layer**. For details, see [System Architecture](#1.1).

### Architecture Diagram: Component Interaction

This diagram illustrates how user commands (Skills) invoke specialized Agents, which in turn interact with the underlying Data Layer modules and storage.

```mermaid
graph TB
    subgraph SkillsLayer["Skills Layer (User Commands)"]
        init["/webnovel-init"]
        plan["/webnovel-plan"]
        write["/webnovel-write"]
        review["/webnovel-review"]
        query["/webnovel-query"]
        learn["/webnovel-learn"]
        dash["/webnovel-dashboard"]
        doctor["/webnovel-doctor"]
    end
    
    subgraph AgentsLayer["Agents Layer (AI Logic)"]
        direction LR
        context["context-agent.md<br/>(Context Agent)"]
        data["data-agent.md<br/>(Data Agent)"]
        reviewer["reviewer.md<br/>(Reviewer Agent)"]
    end
    
    subgraph DataLayer["Data Layer (Persistence)"]
        direction TB
        subgraph PythonModules["Python Modules (scripts/)"]
            sm["StateManager<br/>state_manager.py"]
            im["IndexManager<br/>index_manager.py"]
            rag["RAGAdapter<br/>rag_adapter.py"]
            mem["MemoryOrchestrator<br/>memory_orchestrator.py"]
        end
        
        subgraph StorageFiles["Storage (.webnovel/)"]
            state["state.json<br/>(Runtime State)"]
            indexdb[("index.db<br/>(SQLite Entities)")]
            vectorsdb[("vectors.db<br/>(RAG Vectors)")]
            scratchpad["memory_scratchpad.json<br/>(Long-Term Memory)"]
            storysystem[".story-system/<br/>(Commit Chain)"]
        end
    end
    
    SkillsLayer --> AgentsLayer
    AgentsLayer --> PythonModules
    PythonModules --> StorageFiles

    write --> context
    write --> reviewer
    write --> data
    
    context --> im
    context --> rag
    context --> mem
    
    data --> sm
    data --> im
    data --> rag
    data --> mem
    
    reviewer --> im
    
    sm --> state
    sm --> indexdb
    im --> indexdb
    rag --> vectorsdb
    mem --> scratchpad
    data --> storysystem
    write --> storysystem
```

Sources: [README.md:14-19](), [README.md:42-46](), [README.md:72-76](), [README.md:121-125](), [docs/architecture/overview.md:37-51]()

### Dual-Agent Architecture (v5.1)

The system employs an asymmetric dual-agent design where two core agents have complementary, non-overlapping responsibilities: [README.md:121-128]()

*   **Context Agent (`agents/context-agent.md`)**: A read-only specialist that assembles the "Context Pack" (outlines, entity states, RAG results) before writing begins. [docs/architecture/overview.md:57-60]()
*   **Data Agent (`agents/data-agent.md`)**: A write-only specialist that extracts new entities, updates states, and indexes scenes into the vector database after writing is complete. It produces commit artifacts that drive projection writers to update `state.json`, `index.db`, summaries, and long-term memory. [docs/architecture/overview.md:62-65]()

By default, these agents use `model: inherit` to follow the active Claude model in the session. [webnovel-writer/evals/fixtures/behavior/fast.json:127-128]()

Sources: [README.md:94-115](), [README.md:121-128](), [docs/architecture/overview.md:57-65](), [webnovel-writer/evals/fixtures/behavior/fast.json:127-128]()

---

## Typical Chapter Writing Workflow

The `/webnovel-write` command implements a 9-step sequential pipeline with quality gates: [README.md:151-163]()

1.  **Pre-check**: Verifies project root, placeholders, and Story System health.
2.  **Runtime Contract Refresh**: Updates the chapter's runtime contract.
3.  **Context Assembly**: The Context Agent generates the writing task brief.
4.  **Drafting**: The main model drafts the chapter text.
5.  **Five-Dimensional Review**: The Reviewer Agent performs multi-dimensional review, blocking if critical issues are found.
6.  **Polishing**: The draft is refined, formatted, and undergoes an Anti-AI final check.
7.  **Data Extraction**: The Data Agent extracts facts from the text.
8.  **Commit & Projection**: A `CHAPTER_COMMIT` is generated, driving updates to `state.json`, `index.db`, summaries, memory, and vectors.
9.  **Backup**: Chapter-level backup is performed.

### Entity Space Mapping: Workflow to Code

The following diagram maps the logical workflow steps to the specific code entities and storage files involved in the process.

```mermaid
graph LR
    subgraph Workflow["Workflow Steps (webnovel-write)"]
        S1["Step 1: Pre-check"]
        S3["Step 3: Context Assembly"]
        S5["Step 5: Review"]
        S7["Step 7: Data Extraction"]
        S8["Step 8: Commit & Projection"]
    end

    subgraph CodeEntities["Code Entities (scripts/)"]
        WGate["webnovel.py<br/>(write-gate)"]
        CPB["context_pack_builder.py"]
        Reviewer["review_pipeline.py"]
        DAgent["data_agent.py"]
        CCService["chapter_commit_service.py"]
        ProjRouter["event_projection_router.py"]
    end

    subgraph Storage["Storage (.webnovel/, .story-system/)"]
        SS["MASTER_SETTING.json<br/>(Story System)"]
        State["state.json<br/>(Runtime State)"]
        IndexDB[("index.db<br/>(SQLite Index)")]
        VectorsDB[("vectors.db<br/>(RAG Vectors)")]
        Scratchpad["memory_scratchpad.json<br/>(Long-Term Memory)"]
        Commits["commits/<br/>(CHAPTER_COMMITs)"]
        ProjLog["projection_log.jsonl"]
    end

    S1 --> WGate
    S3 --> CPB
    S5 --> Reviewer
    S7 --> DAgent
    S8 --> CCService

    WGate --> SS
    CPB --> IndexDB
    CPB --> VectorsDB
    CPB --> State
    Reviewer --> IndexDB
    DAgent --> Commits
    CCService --> Commits
    CCService --> ProjRouter
    ProjRouter --> State
    ProjRouter --> IndexDB
    ProjRouter --> VectorsDB
    ProjRouter --> Scratchpad
    ProjRouter --> ProjLog
```

Sources: [README.md:151-163](), [docs/guides/commands.md:109-111](), [docs/architecture/overview.md:80-88]()

---

## Core Components Summary

| Component | Role | Child Page |
|-----------|------|------------|
| **Skills** | User-facing commands like `/webnovel-write`. | [Skills (User Commands)](#4) |
| **Agents** | Specialized AI roles for context and data. | [Agents](#5) |
| **Data Layer** | SQLite + JSON hybrid storage system. | [Data Management](#6) |
| **RAG System** | Hybrid retrieval (Vector + BM25 + Rerank). | [RAG Hybrid Retrieval](#3.5) |
| **Dashboard** | Read-only visualization panel. | [Dashboard](#10) |

Sources: [README.md:14-19](), [README.md:84-92](), [README.md:121-128]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .gitattributes
- README.md
- docs/README.md
- docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md
- docs/architecture/multi-agent-adaptation-spec-2026-06-05.md
- docs/architecture/overview.md
- docs/guides/genres.md
- docs/guides/rag-and-config.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/__init__.py
- webnovel-writer/scripts/chapter_outline_loader.py

</details>



## Purpose and Scope

This page documents the high-level system architecture of `webnovel-writer`, explaining how the three-tier design (Skills, Agents, Data Layer) enables AI-assisted long-form webnovel creation while preventing hallucination and memory loss. The system specifically addresses the "forgetting" problem in long-term serialization by enforcing a dual-agent model and structured data management [README.md:13-16]().

## Three-Tier Architecture Overview

The system is organized into three distinct layers with strict boundaries, as defined in the canonical architecture [docs/architecture/overview.md:35-51]().

**Architecture Layers and Component Distribution**

```mermaid
graph TB
    subgraph Layer1["<b>Skills Layer</b><br/>User Interface (Claude Code)"]
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        REVIEW["/webnovel-review"]
        QUERY["/webnovel-query"]
        DASH["/webnovel-dashboard"]
        LEARN["/webnovel-learn"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph Layer2["<b>Agent Layer</b><br/>Intelligence Processing"]
        direction LR
        subgraph CoreAgents["Dual-Agent Model (v5.1)"]
            CTX["Context Agent<br/>(Read-Only)"]
            DATA["Data Agent<br/>(Write-Only)"]
            DECON["Deconstruction Agent"]
        end
        
        subgraph ReviewAgents["6-Dimensional Review"]
            HP["High-point Checker"]
            CONS["Consistency Checker"]
            PACE["Pacing Checker"]
            OOC["OOC Checker"]
            CONT["Continuity Checker"]
            RP["Reader-pull Checker"]
        end
    end
    
    subgraph Layer3["<b>Data Layer</b><br/>Python Modules + Storage"]
        direction TB
        
        subgraph PythonModules["scripts/ & data_modules/"]
            CPB["context_pack_builder.py"]
            SM["state_manager.py"]
            IM["index_manager.py"]
            RAG["rag_adapter.py"]
            CFG["config.py"]
            SS["story_system.py"]
        end
        
        subgraph Storage[".webnovel/ Storage"]
            STATE["state.json<br/>Runtime State"]
            INDEX["index.db<br/>SQLite Entities"]
            VECTORS["vectors.db<br/>Scene Embeddings"]
            SCRATCHPAD["memory_scratchpad.json<br/>Long-Term Memory"]
            PROJLOG["projection_log.jsonl<br/>Projection Log"]
        end
        
        subgraph StorySystemFiles[".story-system/ Contract & Commit"]
            MASTERSETTING["MASTER_SETTING.json"]
            VOLUMES["volumes/"]
            CHAPTERS["chapters/"]
            REVIEWS["reviews/"]
            COMMITS["commits/"]
            EVENTS["events/"]
        end

        subgraph FileSystem["Project Content"]
            CHAPTERS["正文/ (Chapters)"]
            SETTINGS["设定集/ (Settings)"]
            OUTLINES["大纲/ (Outlines)"]
        end
    end
    
    User[User / Claude Code] --> Skills
    Skills --> Agents
    Agents --> StorySystemFiles
    StorySystemFiles --> Commit[accepted CHAPTER_COMMIT]
    Commit --> Storage
    Commit --> FileSystem
    Storage --> Dashboard[只读 Dashboard]
    FileSystem --> Dashboard

    WRITE --> CTX
    WRITE --> DATA
    WRITE --> ReviewAgents
    PLAN --> DECON

    CTX --> CPB
    CPB --> STATE
    CPB --> INDEX
    CPB --> OUTLINES
    CPB --> SETTINGS
    CPB --> MASTERSETTING
    CPB --> VOLUMES
    CPB --> CHAPTERS
    
    DATA --> SM
    DATA --> IM
    DATA --> RAG
    
    SM --> STATE
    IM --> INDEX
    RAG --> VECTORS
    
    DASH --> INDEX
    DASH --> STATE
    DASH --> SCRATCHPAD
    DASH --> PROJLOG
    DASH --> CHAPTERS
    DASH --> OUTLINES
    DASH --> SETTINGS
```

Sources: [docs/architecture/overview.md:35-51](), [README.md:48-60](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:61-62](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:154-178]()

| Layer | Purpose | Key Characteristics |
|-------|---------|---------------------|
| **Skills Layer** | User-facing commands | Eight commands integrated into Claude Code [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:61-62](). |
| **Agent Layer** | AI processing | Four specialized agents including the dual-agent core and six review dimensions [docs/architecture/overview.md:55-61](). |
| **Data Layer** | Storage & Retrieval | Hybrid SQLite + JSON architecture with a contract-first Story System [docs/architecture/overview.md:79-104](). |

## Skills Layer: User Interface

The Skills Layer exposes the user-facing commands. These are implemented as Claude Code skills located in the `webnovel-writer/skills/` directory [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:42-50]().

### Core Skills and Functions

| Skill | Primary Function | Key File Impact |
|-------|------------------|-----------------|
| `/webnovel-init` | Project setup and directory creation [README.md:37](). | Creates `PROJECT_ROOT`, `.story-system/`, `.webnovel/`, `正文/`, `大纲/`, `设定集/`, `审查报告/` [README.md:102-109](). |
| `/webnovel-plan` | Outline and cool-point planning [README.md:38](). | Generates files in `大纲/` and updates `.story-system/` contracts [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:141-146](). |
| `/webnovel-write` | Chapter generation and data extraction [README.md:39](). | Generates `正文/` and updates `.webnovel/` data via `CHAPTER_COMMIT` [README.md:161](). |
| `/webnovel-review` | Post-writing quality assessment [README.md:40](). | Generates review reports in `审查报告/` [README.md:108](). |
| `/webnovel-query` | Read-only query of project state, settings, and memory [README.md:41](). | Reads from `state.json`, `index.db`, `memory_scratchpad.json`. |
| `/webnovel-learn` | Extracts reusable writing patterns into project memory [README.md:42](). | Updates `memory_scratchpad.json`. |
| `/webnovel-dashboard` | Launches a read-only visualization panel [README.md:43](). | Reads from various `.webnovel/` files and `index.db`. |
| `/webnovel-doctor` | Performs a phase-aware health check of project files, DB, RAG, and dependencies [README.md:44](). | Provides diagnostic output. |

Sources: [README.md:37-44](), [README.md:102-109](), [README.md:161](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:61-73](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:141-146]()

## Agent Layer: Dual-Agent Architecture

The v5.1 architecture enforces a strict separation of concerns between reading context and writing data to prevent race conditions and hallucinations [docs/architecture/overview.md:41-50]().

### 1. Context Agent (Read-Only)
The **Context Agent** acts as a "Context Package Engineer." Before writing begins, it assembles a "Creation Execution Package" [docs/architecture/overview.md:58-61]().
- **Implementation**: Invoked by `/webnovel-write` [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:181](). It uses `scripts/context_pack_builder.py` to gather information.
- **Data Flow**: Reads from `state.json`, `index.db`, `大纲/`, `设定集/`, and the `.story-system/` contracts [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:183-184]().
- **Enforcement**: Ensures "Outline is Law" by forcing the inclusion of specific chapter beats [docs/architecture/overview.md:15]().

### 2. Data Agent (Write-Only)
The **Data Agent** acts as a "Data Chain Engineer." After a chapter is polished, it extracts new information to maintain the data loop [docs/architecture/overview.md:62-65]().
- **Implementation**: Invoked by `/webnovel-write` [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:206](). It orchestrates `StateManager` and `IndexManager` to process `accepted_events`, `state_deltas`, `entity_deltas`, and `summary_text` [docs/architecture/overview.md:63-64]().
- **Process**: Extracts entities, performs disambiguation, updates character states, and chunks scenes for RAG [docs/architecture/overview.md:17]().

### 3. Deconstruction Agent
The **Deconstruction Agent** is used during project initialization (`/webnovel-init`) to analyze reference texts and extract patterns or constraints.
- **Implementation**: Invoked by `/webnovel-init` [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:95]().
- **Data Flow**: Processes user-provided reference texts and returns `init_reference_research` [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:96](). It does not write any project files directly.

### 4. Review Agents (6-Dimensional)
During the writing workflow, six parallel checkers evaluate the draft [docs/architecture/overview.md:66-78]().

| Checker | Code Entity / Focus | Law Enforced |
|---------|---------------------|--------------|
| **High-point** | `agents/reviewer.md` | Cool-point density and quality [docs/architecture/overview.md:73](). |
| **Consistency** | `agents/reviewer.md` | "Setting is Physics" (battle power, locations, timeline consistency) [docs/architecture/overview.md:16](). |
| **Pacing** | `agents/reviewer.md` | Strand Weave ratios (Quest/Fire/Constellation) and pacing redlines [docs/architecture/overview.md:20-32](). |
| **OOC** | `agents/reviewer.md` | Character behavior consistency with established persona [docs/architecture/overview.md:76](). |
| **Continuity** | `agents/reviewer.md` | Scene and narrative coherence [docs/architecture/overview.md:77](). |
| **Reader-pull** | `agents/reviewer.md` | Hook strength, expectation management, and reader engagement [docs/architecture/overview.md:78](). |

Sources: [docs/architecture/overview.md:13-32](), [docs/architecture/overview.md:55-78](), [docs/architecture/multi-agent-adaptation-spec-2026-06-05.md:76-81](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:95-96](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:181-184](), [docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md:206]()

## Data Layer: Storage and Processing

The Data Layer uses a hybrid approach to balance Git-friendliness with high-performance querying [docs/architecture/overview.md:37](). The core principle is that `.story-system/` files are the "source of truth" for pre-write contracts and post-write commits, while `.webnovel/` files serve as derived read-models or projections [docs/architecture/overview.md:6-9]().

**Data Layer Entity Mapping**

```mermaid
graph LR
    subgraph CodeEntities["Python Modules (scripts/ & data_modules/)"]
        SS["story_system.py<br/>(Story System Logic)"]
        SM["StateManager class<br/>(state_manager.py)"]
        IM["IndexManager class<br/>(index_manager.py)"]
        RA["RAGAdapter class<br/>(rag_adapter.py)"]
        COL["chapter_outline_loader.py<br/>(Outline Loading)"]
    end

    subgraph StorySystemFiles[".story-system/ Contract & Commit"]
        MASTERSETTING["MASTER_SETTING.json<br/>(Master Contract)"]
        VOLUMES["volumes/<br/>(Volume Contracts)"]
        CHAPTERS["chapters/<br/>(Chapter Contracts)"]
        REVIEWS["reviews/<br/>(Review Contracts)"]
        COMMITS["commits/chapter_XXX.commit.json<br/>(Accepted Chapter Commits)"]
        EVENTS["events/chapter_XXX.events.json<br/>(Event Audit Chain)"]
    end

    subgraph PhysicalStorage[".webnovel/ Directory (Read-Models)"]
        SJSON["state.json<br/>(Runtime State Projection)"]
        IDB["index.db<br/>(SQLite Entities Projection)"]
        VDB["vectors.db<br/>(SQLite RAG Embeddings Projection)"]
        SCRATCHPAD["memory_scratchpad.json<br/>(Long-Term Memory Projection)"]
        PROJLOG["projection_log.jsonl<br/>(Projection Execution Log)"]
    end

    subgraph ProjectContent["Project Content Files"]
        OUTLINES["大纲/<br/>(Outline Files)"]
        SETTINGS["设定集/<br/>(Setting Files)"]
        TEXTS["正文/<br/>(Chapter Text Files)"]
    end

    SS -- "Generates/Reads" --> MASTERSETTING
    SS -- "Generates/Reads" --> VOLUMES
    SS -- "Generates/Reads" --> CHAPTERS
    SS -- "Generates/Reads" --> REVIEWS
    SS -- "Writes" --> COMMITS
    SS -- "Writes" --> EVENTS

    COMMITS -- "Drives Projections" --> SJSON
    COMMITS -- "Drives Projections" --> IDB
    COMMITS -- "Drives Projections" --> VDB
    COMMITS -- "Drives Projections" --> SCRATCHPAD
    COMMITS -- "Logs" --> PROJLOG

    SM -- "Manages" --> SJSON
    IM -- "Manages" --> IDB
    RA -- "Manages" --> VDB

    COL -- "Reads" --> OUTLINES
    
    subgraph RAGPipeline["RAG Pipeline"]
        QR["QueryRouter"]
        RRF["RRF Fusion"]
    end
    
    RA --> QR
    QR --> RRF
```

Sources: [docs/architecture/overview.md:6-9](), [docs/architecture/overview.md:79-104](), [docs/rag-and-config.md:3-8](), [webnovel-writer/scripts/chapter_outline_loader.py:149-166]()

### 1. Story System (Contract-Driven)
The Story System, located in `.story-system/`, is the independent runtime for contracts, commits, and event auditing [docs/architecture/overview.md:80]().
- **Contract Seeds**: `MASTER_SETTING.json` and anti-pattern configurations [docs/architecture/overview.md:82]().
- **Runtime Contracts**: `volumes/` and `reviews/` directories contain contracts for planning and review [docs/architecture/overview.md:83]().
- **Chapter Commit Chain**: `commits/chapter_XXX.commit.json` records accepted facts and drives projections [docs/architecture/overview.md:84]().
- **Event Audit Chain**: `events/chapter_XXX.events.json` tracks revision proposals and override ledgers [docs/architecture/overview.md:85]().
- **Core Logic**: Implemented in `scripts/story_system.py`.

### 2. Storage Components (Projections/Read-Models)
These files are projections derived from the Story System's commit chain, serving as read-models for querying and display [docs/architecture/overview.md:8]().
- **`state.json`**: Stores lightweight, frequently changing state like `protagonist_state` and `strand_tracker`.
- **`index.db` (SQLite)**: Stores entities, aliases, relationship graphs, foreshadowing debts, and review metrics.
- **`vectors.db` (SQLite)**: Stores scene embeddings for semantic retrieval.
- **`memory_scratchpad.json`**: Stores long-term memory items.
- **`projection_log.jsonl`**: Logs the execution of projections, useful for debugging synchronization issues [README.md:66]().

### 3. RAG Retrieval Architecture
The system uses a multi-stage retrieval pipeline [docs/rag-and-config.md:3-8]():
1. **QueryRouter**: Routes queries to `vector`, `bm25`, `hybrid`, or `graph_hybrid` modes.
2. **RRF Fusion**: Combines results from different retrieval methods using Reciprocal Rank Fusion.
3. **Rerank**: Final stage using `jina-reranker-v3` (default) to ensure top-K relevance [docs/rag-and-config.md:13]().

### 4. Environment and Configuration
Configuration is managed by `DataModulesConfig` with a three-tier loading priority [docs/rag-and-config.md:23-28]():
1. Process Environment Variables (highest priority).
2. Project-level `.env` file (at `PROJECT_ROOT`).
3. Global User-level `.env` (at `~/.claude/webnovel-writer/.env`).
If Embedding Keys are not configured, the system automatically falls back to BM25 keyword retrieval [docs/rag-and-config.md:51]().

Sources: [docs/architecture/overview.md:6-9](), [docs/architecture/overview.md:79-104](), [docs/rag-and-config.md:1-55](), [README.md:66]()

---

# Page: Anti-Hallucination Three Laws

# Anti-Hallucination Three Laws

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

This page documents the three foundational design principles that prevent AI hallucination and maintain narrative consistency across long-form webnovel creation (200万字+ scale). These laws define how the system constrains AI generation to ensure factual accuracy, internal consistency, and traceable world-building.

For implementation details of the agent layer that enforces these laws, see [Dual-Agent Architecture (v5.1)](#3.1). For the complete chapter writing workflow that applies these laws, see [webnovel-write](#4.1).

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:23-26](), [webnovel-writer/agents/context-agent.md:50-52]()

---

## Overview: The Hallucination Problem in Long-Form AI Writing

AI language models suffer from two critical failure modes when writing long-form fiction:

1. **Memory Decay**: Models lose track of earlier story elements (character states, plot threads, world rules) as context windows overflow.
2. **Confabulation**: Models generate plausible-sounding but factually incorrect details that contradict established canon.

The Anti-Hallucination Three Laws address these failures through **architectural constraints** rather than simple prompt engineering. Each law corresponds to a specific agent and validation gate that enforces the constraint programmatically.

**Sources**: [webnovel-writer/agents/context-agent.md:50-52]()

---

## The Three Laws

| Law | Constraint | Enforcement Agent | Mechanism |
|-----|------------|-------------------|-----------|
| **Outline is Law** | AI must follow chapter outlines; no improvisation | Context Agent | Mandatory outline loading before generation |
| **Setting is Physics** | AI must obey established world rules; no contradictions | Reviewer Agent (Consistency Dimension) | Post-generation validation against settings and `index.db` |
| **Inventions Must Be Identified** | New entities must be extracted and indexed | Data Agent | Automatic entity extraction with confidence-based disambiguation |

**Sources**: [webnovel-writer/agents/context-agent.md:50-52]()

---

## Diagram: Three Laws Enforcement Architecture

```mermaid
graph TD
    subgraph "Chapter Writing Cycle (webnovel-write)"
        INPUT[("Chapter N Request")] --> PREFLIGHT["Preflight Checks"]
        PREFLIGHT --> REFRESH_CONTRACTS["Refresh Story Contracts (webnovel.py story-system)"]
    end
    
    subgraph "Law 1: Outline is Law"
        L1_CONSTRAINT["CONSTRAINT: Outline is Law"]
        L1_AGENT["context-agent.md<br/>Context Agent"]
        L1_TOOL_CALL["Agent tool call: webnovel-writer:context-agent"]
        L1_DATA_FLOW["Context Pack JSON<br/>(core.chapter_outline)"]
        L1_ENFORCEMENT["Enforcement: Mandatory outline loading<br/>(memory-contract load-context)"]

        REFRESH_CONTRACTS --> L1_TOOL_CALL
        L1_TOOL_CALL --> L1_AGENT
        L1_AGENT -- "Loads chapter outline" --> L1_ENFORCEMENT
        L1_ENFORCEMENT --> L1_DATA_FLOW
        L1_DATA_FLOW --> GENERATION["Step 2: Draft Chapter Content"]
    end
    
    subgraph "Law 2: Setting is Physics"
        L2_CONSTRAINT["CONSTRAINT: Setting is Physics"]
        L2_AGENT["reviewer.md<br/>Reviewer Agent"]
        L2_TOOL_CALL["Agent tool call: webnovel-writer:reviewer"]
        L2_DATA_FLOW["Review Results JSON<br/>(review_results.json)"]
        L2_ENFORCEMENT["Enforcement: Consistency Dimension Check<br/>(webnovel.py review-pipeline)"]
        L2_SOURCES["Sources: index.db (entities, state_changes), 设定集/*.md"]

        GENERATION --> L2_TOOL_CALL
        L2_TOOL_CALL --> L2_AGENT
        L2_AGENT -- "Checks 'setting' dimension" --> L2_ENFORCEMENT
        L2_ENFORCEMENT --> L2_DATA_FLOW
        L2_DATA_FLOW --> POLISH["Step 4: Polish Process<br/>(Fix violations)"]
        L2_AGENT --> L2_SOURCES
    end
    
    subgraph "Law 3: Inventions Must Be Identified"
        L3_CONSTRAINT["CONSTRAINT: Inventions Must Be Identified"]
        L3_AGENT["data-agent.md<br/>Data Agent"]
        L3_TOOL_CALL["Agent tool call: webnovel-writer:data-agent"]
        L3_DATA_FLOW["Extraction Results JSON<br/>(extraction_result.json)"]
        L3_ENFORCEMENT["Enforcement: Entity Extraction & Indexing<br/>(webnovel.py chapter-commit)"]
        L3_TARGET_DB["Target: index.db (entities, aliases)"]

        POLISH --> L3_TOOL_CALL
        L3_TOOL_CALL --> L3_AGENT
        L3_AGENT -- "Extracts new entities" --> L3_ENFORCEMENT
        L3_ENFORCEMENT --> L3_DATA_FLOW
        L3_DATA_FLOW --> L3_TARGET_DB
        L3_TARGET_DB --> COMMIT["Step 5: Commit Chapter"]
    end
    
    COMMIT --> BACKUP["Step 6: Git Backup"]
    BACKUP --> OUTPUT[("Chapter N Completed")]

    style L1_AGENT fill:#add8e6,stroke:#333,stroke-width:2px
    style L2_AGENT fill:#fffacd,stroke:#333,stroke-width:2px
    style L3_AGENT fill:#90ee90,stroke:#333,stroke-width:2px
```
**Diagram: Three Laws mapped to enforcement agents and code artifacts**

This diagram shows how each law translates into concrete code artifacts. Law 1 is enforced **before** generation by the Context Agent, Law 2 is validated **during** review by the Reviewer Agent (specifically its consistency dimension), and Law 3 is applied **after** polishing by the Data Agent.

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:18-20](), [webnovel-writer/skills/webnovel-write/SKILL.md:56-70](), [webnovel-writer/skills/webnovel-write/SKILL.md:86-96](), [webnovel-writer/skills/webnovel-write/SKILL.md:124-134](), [webnovel-writer/skills/webnovel-write/SKILL.md:183-194](), [webnovel-writer/agents/context-agent.md:50-52](), [webnovel-writer/agents/reviewer.md:10-12](), [webnovel-writer/agents/data-agent.md:10-12]()

---

## Law 1: Outline is Law

### Principle

The AI writer **must strictly follow** the chapter outline loaded by the Context Agent. Improvisation, tangent plots, or deviations from the outline structure are prohibited. This law prevents the model from inventing plot developments that contradict the planned story arc.

**Sources**: [webnovel-writer/agents/context-agent.md:50-52]()

### Enforcement Mechanism

The `context-agent` enforces this law by **mandatory outline loading** as the first step of context assembly. The `webnovel-write` skill explicitly calls the `context-agent` to generate a writing task list, which is derived from the chapter outline.

1.  **Context Agent Call**: The `webnovel-write` skill uses the `Agent` tool to run `webnovel-writer:context-agent` [webnovel-writer/skills/webnovel-write/SKILL.md:86-86]().
2.  **Outline Loading**: The `context-agent` uses `webnovel.py memory-contract load-context --chapter {NNNN}` to retrieve the base context package, which includes `story_contracts` (MASTER/volume/chapter/review) [webnovel-writer/agents/context-agent.md:21-22](), [webnovel-writer/agents/context-agent.md:36-36](). This ensures the chapter outline is loaded.
3.  **Task List Generation**: The `context-agent` then organizes the writing task list, prioritizing "本章硬性约束" (hard constraints for this chapter) which includes `chapter_directive.goal` and `must_cover_nodes` from the outline [webnovel-writer/skills/webnovel-write/SKILL.md:75-76]().
4.  **Hard Constraint**: The `context-agent` explicitly states "三大定律：大纲即法律" (Three Laws: Outline is Law) [webnovel-writer/agents/context-agent.md:50-50]().

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:86-96](), [webnovel-writer/skills/webnovel-write/SKILL.md:75-76](), [webnovel-writer/agents/context-agent.md:21-22](), [webnovel-writer/agents/context-agent.md:36-36](), [webnovel-writer/agents/context-agent.md:50-50]()

### Violation Examples and Prevention

| Violation Type | Example | Prevention |
|----------------|---------|------------|
| Skipped Plot Point | Outline says "Protagonist finds sword", but chapter skips it | The `reviewer` agent's `continuity` dimension checks if `上章钩子是否有回应` (hooks from previous chapter are addressed) [webnovel-writer/agents/reviewer.md:53-53](). The `fulfillment_result.json` generated by the `data-agent` tracks `covered_nodes` and `missed_nodes` [webnovel-writer/agents/data-agent.md:75-75](). |
| Added Tangent | Outline has 3 scenes, but chapter adds 4th unplanned scene | The `context-agent`'s output prioritizes `chapter_directive.goal` and `must_cover_nodes` [webnovel-writer/skills/webnovel-write/SKILL.md:75-76](). The `reviewer` agent's `logic` dimension checks `因果关系是否成立` (causal relationships) [webnovel-writer/agents/reviewer.md:63-63](). |
| Changed Outcome | Outline says "Protagonist fails", but chapter writes success | The `reviewer` agent's `logic` dimension checks `战斗/冲突结果是否符合已建立的力量对比` (battle/conflict outcomes match established power levels) [webnovel-writer/agents/reviewer.md:65-65](). |

**Sources**: [webnovel-writer/agents/reviewer.md:53-53](), [webnovel-writer/agents/data-agent.md:75-75](), [webnovel-writer/skills/webnovel-write/SKILL.md:75-76](), [webnovel-writer/agents/reviewer.md:63-63](), [webnovel-writer/agents/reviewer.md:65-65]()

---

## Law 2: Setting is Physics

### Principle

Established world rules (power systems, geography, timelines, character abilities) function as **immutable physical laws**. The AI cannot contradict previously established settings, character states, or internal logic.

**Sources**: [webnovel-writer/agents/context-agent.md:50-52]()

### Enforcement Mechanism

The `reviewer` agent enforces this law through **post-generation validation** across multiple dimensions, particularly "设定一致性" (setting consistency), "时间线" (timeline), "叙事连贯" (narrative continuity), "角色一致性" (character consistency), and "逻辑" (logic) [webnovel-writer/agents/reviewer.md:42-66]().

1.  **Reviewer Agent Call**: The `webnovel-write` skill uses the `Agent` tool to run `webnovel-writer:reviewer` [webnovel-writer/skills/webnovel-write/SKILL.md:124-124]().
2.  **Dimension Checks**: The `reviewer` agent performs checks for:
    *   **设定一致性 (setting)**: `角色能力是否与当前境界匹配` (character abilities match realm), `地点描述是否与世界观一致` (location descriptions match world view), `物品/货币使用是否符合已建立规则` (item/currency usage conforms to rules) [webnovel-writer/agents/reviewer.md:43-46]().
    *   **时间线 (timeline)**: `本章时间是否与上章衔接` (chapter time connects to previous), `倒计时/截止日期是否正确推进` (countdown/deadlines advance correctly), `角色同时出现在两个地点` (character in two places) [webnovel-writer/agents/reviewer.md:48-51]().
    *   **角色一致性 (character)**: `对话风格是否符合角色特征` (dialogue style matches character), `行为是否与已建立的性格/动机一致` (behavior matches established personality/motivation), `角色知识边界` (character knowledge boundaries) [webnovel-writer/agents/reviewer.md:57-60]().
    *   **逻辑 (logic)**: `因果关系是否成立` (causal relationships), `角色决策是否有合理动机` (character decisions have reasonable motivation), `战斗/冲突结果是否符合已建立的力量对比` (battle/conflict outcomes match established power levels) [webnovel-writer/agents/reviewer.md:62-65]().
3.  **Tool Usage**: The `reviewer` agent uses `webnovel.py state get-entity` and `webnovel.py index get-state-changes` to query current and historical states for validation [webnovel-writer/agents/reviewer.md:27-30]().
4.  **Structured Output**: The `reviewer` returns a JSON with `issues` and `dimension_results` [webnovel-writer/agents/reviewer.md:97-123](), which are then processed by `webnovel.py review-pipeline` [webnovel-writer/skills/webnovel-write/SKILL.md:154-160]().

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:124-134](), [webnovel-writer/agents/reviewer.md:42-66](), [webnovel-writer/agents/reviewer.md:27-30](), [webnovel-writer/agents/reviewer.md:97-123](), [webnovel-writer/skills/webnovel-write/SKILL.md:154-160]()

### Code Implementation: Review Pipeline and Metrics

The `review-pipeline` command processes the `reviewer`'s output, generates a report, and saves metrics. If `blocking=true` issues are found, the process may halt for user intervention [webnovel-writer/skills/webnovel-write/SKILL.md:162-163]().

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" review-pipeline \
  --chapter {chapter_num} \
  --review-results "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --metrics-out "${PROJECT_ROOT}/.webnovel/tmp/review_metrics.json" \
  --report-file "审查报告/第{chapter_num}章审查报告.md" \
  --save-metrics
```

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:154-160](), [webnovel-writer/skills/webnovel-write/SKILL.md:162-163]()

### Violation Severity Levels

The `reviewer.md` defines a strict severity classification for issues:

| Severity | Definition | Example |
|----------|------------|---------|
| **critical** | Factual contradiction, logical impossibility | `blocking: true` [webnovel-writer/agents/reviewer.md:108-108]() |
| **high** | Significant inconsistency, plot hole | `blocking: true` [webnovel-writer/agents/reviewer.md:108-108]() |
| **medium** | Minor inconsistency, awkward phrasing | `blocking: false` [webnovel-writer/agents/reviewer.md:108-108]() |
| **low** | Stylistic suggestion, minor detail | `blocking: false` [webnovel-writer/agents/reviewer.md:108-108]() |

**Sources**: [webnovel-writer/agents/reviewer.md:102-108]()

---

## Law 3: Inventions Must Be Identified

### Principle

Whenever the AI introduces a **new entity** (character, location, item), it must be extracted and indexed. This ensures that "invented" details are tracked for future consistency checks.

**Sources**: [webnovel-writer/agents/context-agent.md:50-52]()

### Enforcement Mechanism: Data Agent Pipeline

The `data-agent` handles the transition from "Natural Language" to "Code Entity" after the chapter has been polished.

1.  **Data Agent Call**: The `webnovel-write` skill uses the `Agent` tool to run `webnovel-writer:data-agent` [webnovel-writer/skills/webnovel-write/SKILL.md:183-183]().
2.  **Extraction**: The `data-agent` extracts structured information from the chapter text, including `accepted_events`, `state_deltas`, `entity_deltas`, `entities_appeared`, `scenes`, and `summary_text` [webnovel-writer/agents/data-agent.md:77-77]().
3.  **Disambiguation**: The agent performs extraction and disambiguation in one pass. Entities with `confidence > 0.8` are automatically adopted, `0.5-0.8` are adopted with a warning, and `<0.5` are flagged for manual review [webnovel-writer/agents/data-agent.md:30-31]().
4.  **Artifact Generation**: The `data-agent` generates three JSON artifacts: `fulfillment_result.json`, `disambiguation_result.json`, and `extraction_result.json` [webnovel-writer/agents/data-agent.md:75-77](). These are temporary files and the `data-agent` does not directly write to the `state/index/summaries/memory/vectors/projection` [webnovel-writer/agents/data-agent.md:64-64]().
5.  **Indexing**: The `webnovel.py chapter-commit` command (run by the main `webnovel-write` process, not the `data-agent` itself) then processes these artifacts and updates the `index.db` and other canonical data stores [webnovel-writer/agents/data-agent.md:24-24]().

**Sources**: [webnovel-writer/skills/webnovel-write/SKILL.md:183-194](), [webnovel-writer/agents/data-agent.md:30-31](), [webnovel-writer/agents/data-agent.md:75-77](), [webnovel-writer/agents/data-agent.md:64-64](), [webnovel-writer/agents/data-agent.md:24-24]()

### Code Integration: Entity Extraction Schema

The `extraction_result.json` schema defines how new entities and state changes are recorded. For example, `entity_deltas` captures new characters, organizations, locations, or items, and `state_deltas` records changes to existing entities [webnovel-writer/agents/data-agent.md:80-82]().

```json
{
  "accepted_events": [{"event_id": "evt-ch100-001", "chapter": 100, "event_type": "open_loop_created", "subject": "three_year_promise", "payload": {"content": "三年之约提及"}}],
  "state_deltas": [{"entity_id": "xiaoyan", "field": "realm", "old": "斗者", "new": "斗师"}],
  "entity_deltas": [{"entity_id": "hongyi_girl", "action": "upsert", "entity_type": "角色", "payload": {"name": "红衣女子"}}],
  "entities_appeared": [{"id": "xiaoyan", "type": "角色", "mentions": ["萧炎"], "confidence": 0.95}],
  "scenes": [{"index": 1, "start_line": 1, "end_line": 30, "location": "萧炎房间", "summary": "药老提醒三年之约", "characters": ["xiaoyan", "yaolao"]}],
  "summary_text": "摘要"
}
```

**Sources**: [webnovel-writer/agents/data-agent.md:94-103](), [webnovel-writer/agents/data-agent.md:80-82]()

---

## Summary: Three Laws as Architectural Constraints

The Anti-Hallucination Three Laws are not just prompts; they are integrated into the `webnovel-write` workflow:

1.  **Law 1 (Pre-Gen)**: `Context Agent` loads the outline as the "Legal" boundary [webnovel-writer/agents/context-agent.md:50-50]().
2.  **Law 2 (Post-Gen)**: `Reviewer Agent` validates the draft against "Physics" (the `index.db` and `设定集/`) [webnovel-writer/agents/reviewer.md:42-66]().
3.  **Law 3 (Post-Review)**: `Data Agent` identifies and indexes "Inventions" to update the world state for the next chapter [webnovel-writer/agents/data-agent.md:30-31]().

**Sources**: [webnovel-writer/agents/context-agent.md:50-50](), [webnovel-writer/agents/reviewer.md:42-66](), [webnovel-writer/agents/data-agent.md:30-31]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/templates/output/state-schema.md

</details>



This page guides you through installing the `webnovel-writer` system, configuring external API services, and creating your first novel project. By the end of this guide, you will have a working project structure and understand the basic workflow for planning and writing chapters.

For detailed information about specific commands, see [Skills (User Commands)](#4). For advanced configuration options, see [Configuration System](#3.4). For troubleshooting installation issues, see [Troubleshooting and Recovery](#9).

---

## Prerequisites

Before installing `webnovel-writer`, ensure your environment meets these requirements:

| Dependency | Version | Purpose |
|------------|---------|---------|
| **Python** | ≥ 3.10 | Runs core data modules and Dashboard backend |
| **Claude Code** | Latest | Primary AI interface and skill executor |
| **Git** | Any | Version control and automatic chapter backups |
| **pip** | Latest | Python package installation |

**Optional but Recommended**:
- Text editor with markdown support (for manual outline editing)
- PowerShell (for running tests via `run_tests.ps1`)

Sources: [README.md:4-5](), [README.md:32-36](), [docs/operations.md:97-98]()

---

## Installation

### Step 1: Install Plugin

The system is distributed as a Claude Code plugin. You can install it from the official Marketplace:

```bash
claude plugin marketplace add lingfengQAQ/webnovel-writer --scope user
claude plugin install webnovel-writer@webnovel-writer-marketplace --scope user
```

> **Note**: Use `--scope project` instead of `--scope user` if you only want the plugin active in the current directory.

Sources: [README.md:23-30]()

### Step 2: Install Python Dependencies

Install the required Python packages for the writing pipeline and the Dashboard:

```bash
python -m pip install -r https://raw.githubusercontent.com/lingfengQAQ/webnovel-writer/HEAD/requirements.txt
```

This installs dependencies from both the core scripts and the visualization dashboard.

Sources: [README.md:32-38](), [requirements.txt:1-3]()

---

## Environment Configuration

The system requires external API access for **embedding** (semantic search) and **reranking** (relevance scoring). Configuration is managed through environment variables.

### Configuration Loading Order

The system loads configuration in the following priority:
1. **Process Environment Variables** (Highest priority)
2. **Project Root `.env`** (Specific to one novel)
3. **Global User `.env`** (`~/.claude/webnovel-writer/.env`)

Sources: [docs/rag-and-config.md:15-19]()

### Creating the .env File

Navigate to your project directory and create a `.env` file based on the example provided in the repository:

```bash
cp .env.example .env
```

**Minimum Configuration Example**:

```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```

> **Fallback Behavior**: If no `EMBED_API_KEY` is provided, the RAG system will automatically fallback to BM25 keyword search.

Sources: [README.md:50-68](), [docs/rag-and-config.md:21-36]()

---

## Project Initialization

Initialize your novel project using the `/webnovel-init` skill in Claude Code.

### Directory Hierarchy

The system operates across four distinct directory levels to separate the engine from the creative content:

```mermaid
graph TD
    subgraph "Claude Workspace"
        WR["WORKSPACE_ROOT"]
        CP[".claude/"]
        PTR[".webnovel-current-project"]
    end
    
    subgraph "Plugin Cache (External)"
        PR["CLAUDE_PLUGIN_ROOT"]
        SK["skills/"]
        AG["agents/"]
        SC["scripts/"]
    end
    
    subgraph "Novel Project"
        NR["PROJECT_ROOT"]
        DATA[".webnovel/"]
        TEXT["正文/ (Content)"]
        OUT["大纲/ (Outlines)"]
        SET["设定集/ (Settings)"]
    end
    
    WR --> CP
    CP --> PTR
    PTR -.->|Points to| NR
    NR --> DATA
    NR --> TEXT
    NR --> OUT
    NR --> SET
    PR --> SK
    PR --> AG
    PR --> SC
```

**Diagram: Directory hierarchy bridging the Workspace, the Plugin source, and the specific Project files.**

Sources: [docs/operations.md:3-44]()

### Initialization Usage

In Claude Code, execute:

```bash
/webnovel-init
```

The command will:
1. Prompt for a book title.
2. Create a `PROJECT_ROOT` sub-directory under your current workspace.
3. Write the project location to the `.webnovel-current-project` pointer file.
4. Generate the standard directory structure (`正文/`, `大纲/`, `设定集/`).

For details on initialization modes (Quick/Standard/Deep), see [Project Initialization](#2.2).

Sources: [README.md:40-48](), [docs/operations.md:5-22]()

---

## First Workflow: Plan and Write

After initialization, follow this basic workflow to create your first chapter.

### Step 1: Planning

```bash
/webnovel-plan 1
```
Creates the volume and chapter outlines. For details, see [webnovel-plan](#4.2).

### Step 2: Writing

```bash
/webnovel-write 1
```
Triggers the full dual-agent writing pipeline.

```mermaid
sequenceDiagram
    participant U as User
    participant CA as Context Agent (Read)
    participant CL as Claude (Generator)
    participant RV as Review Agents (Check)
    participant DA as Data Agent (Write)

    U->>CA: /webnovel-write [chapter]
    CA->>CA: Assemble Context Pack
    Note over CA: Reads state.json, index.db, RAG
    CA->>CL: Provide Context + Instructions
    CL->>CL: Generate Chapter Content
    CL->>RV: Parallel 5-D Review
    Note over RV: High-point, Consistency, Pacing, etc.
    RV->>CL: Polish & Redline Fixes
    CL->>DA: Final Content
    DA->>DA: Extract Entities & Update DB
    Note over DA: Writes index.db, vectors.db, state.json
    DA->>U: Chapter Finished + Git Backup
```

**Diagram: The Dual-Agent workflow showing the transition from "Natural Language" generation to "Code Entity" storage in the Data Layer.**

Sources: [docs/architecture.md:27-50](), [README.md:190-219]()

---

## Verification and Dashboard

### Preflight Check
If you encounter path resolution issues, run the unified preflight check:
```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<WORKSPACE_ROOT>" preflight
```

### Visualization
Launch the read-only visualization panel to view your project status:
```bash
/webnovel-dashboard
```
The Dashboard provides a read-only view of your entity graph, chapter progress, and "Reading Power" (cool-point) distribution.

Sources: [README.md:78-92]()

---

## Further Reading
- [Installation and Configuration](#2.1) — Detailed API and environment setup.
- [Project Initialization](#2.2) — Detailed breakdown of initialization modes and directory structure.
- [Core Architecture](#3) — Deep dive into the storage and agent systems.

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .gitignore
- README.md
- requirements.txt
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/dashboard/requirements.txt
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/config.py
- webnovel-writer/scripts/tests/test_validate_csv.py

</details>



## Purpose and Scope

This document covers the environment setup, dependency installation, and API configuration required to run the `webnovel-writer` system. It explains how the configuration system loads settings from environment variables, how to configure external embedding and reranking services, and the fallback behavior when keys are missing.

For information about initializing a new novel project and generating the project structure, see [Project Initialization](#2.2). For details on the internal workings of the configuration system, see [Configuration System](#3.4).

---

## Prerequisites

Before installing `webnovel-writer`, ensure the following software is available on your system:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| **Python** | >= 3.10 | Runtime for data processing modules (`StateManager`, `IndexManager`, `RAGAdapter`). |
| **Claude Code** | Latest | Command-line interface for executing skills and agents. |
| **Git** | Any | Version control and automatic chapter backups. |

**Sources:** [README.md:73-79]()

---

## Installation Steps

### 1. Environment Setup

The system operates within a four-layer directory hierarchy. Ensure your workspace is prepared according to the standard Claude Code marketplace layout.

```text
workspace-root/ (WORKSPACE_ROOT)
├── .claude/
│   └── .webnovel-current-project   # Pointer to the active project
├── Project_A/ (PROJECT_ROOT)
└── Project_B/
```

**Sources:** [README.md:99-109]()

### 2. Install Python Dependencies

The system requires specific Python libraries for asynchronous API calls, database management, and file locking. Install them via the provided requirements files:

```bash
# Install core and dashboard dependencies
python -m pip install -r https://raw.githubusercontent.com/lingfengQAQ/webnovel-writer/HEAD/requirements.txt
```

This command installs dependencies listed in [requirements.txt:1-2](), which includes `webnovel-writer/scripts/requirements.txt` and `webnovel-writer/dashboard/requirements.txt`.
For example, the dashboard dependencies include `fastapi`, `httpx`, `uvicorn`, and `watchdog` [webnovel-writer/dashboard/requirements.txt:1-4]().

**Sources:** [README.md:87-89](), [requirements.txt:1-2](), [webnovel-writer/dashboard/requirements.txt:1-4]()

---

## Environment Variables and Configuration

The system uses a tiered approach for loading configuration, primarily for API keys and RAG (Retrieval-Augmented Generation) settings.

### Loading Order (Precedence)

The `_load_dotenv()` function in `webnovel-writer/scripts/data_modules/config.py` defines the loading order for `.env` files [webnovel-writer/scripts/data_modules/config.py:51-77]().

1.  **Process Environment Variables**: Highest priority. Explicitly set environment variables are not overridden by `.env` files [webnovel-writer/scripts/data_modules/config.py:44]().
2.  **Project-level `.env`**: Located at `${PROJECT_ROOT}/.env`. Loaded first [webnovel-writer/scripts/data_modules/config.py:60]().
3.  **User-level Global `.env`**: Located at `~/.claude/webnovel-writer/.env`. Loaded as a fallback if not defined at the project level [webnovel-writer/scripts/data_modules/config.py:63-64]().

**Sources:** [webnovel-writer/scripts/data_modules/config.py:51-77]()

### .env File Format

Create a `.env` file in your `PROJECT_ROOT` with the following minimum configuration for embedding and reranking services:

```bash
# Embedding Service (Default: Qwen/Qwen3-Embedding-8B)
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

# Reranker Service (Default: jina-reranker-v3)
RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```

These values are accessed by the `DataModulesConfig` class [webnovel-writer/scripts/data_modules/config.py:146-158]().

**Sources:** [README.md:122-129](), [webnovel-writer/scripts/data_modules/config.py:146-158]()

### Fallback Behavior

*   **Missing Embedding Key**: If `EMBED_API_KEY` is not provided, the system will automatically fall back to BM25 keyword-based retrieval, though semantic recall will be weaker [README.md:132](). The `EMBED_BASE_URL` and `EMBED_MODEL` also have default values if not specified [webnovel-writer/scripts/data_modules/config.py:146-147]().
*   **Missing Reranker Key**: The system will skip the reranking stage [README.md:132](). Similar to embedding, `RERANK_BASE_URL` and `RERANK_MODEL` have default values [webnovel-writer/scripts/data_modules/config.py:156-157]().

**Sources:** [README.md:131-132](), [webnovel-writer/scripts/data_modules/config.py:146-147](), [webnovel-writer/scripts/data_modules/config.py:156-157]()

---

## Implementation Diagrams

### Configuration Data Flow
The following diagram illustrates how the system bridges the "Natural Language Space" (user environment variables) to the "Code Entity Space" (internal configuration objects).

```mermaid
graph TD
    subgraph "Natural Language Space (Env)"
        ENV_FILE[".env File"]
        OS_ENV["OS Environment Variables"]
        EMBED_KEY["EMBED_API_KEY"]
        RERANK_KEY["RERANK_API_KEY"]
        EMBED_BASE_URL["EMBED_BASE_URL"]
        EMBED_MODEL["EMBED_MODEL"]
        RERANK_BASE_URL["RERANK_BASE_URL"]
        RERANK_MODEL["RERANK_MODEL"]
    end

    subgraph "Code Entity Space (System)"
        ConfigModule["webnovel-writer/scripts/data_modules/config.py"]
        LoadDotenv["_load_dotenv()"]
        DataModulesConfig["DataModulesConfig (dataclass)"]
        EmbedAPIClient["EmbeddingAPIClient"]
        RerankAPIClient["RerankAPIClient"]
    end

    OS_ENV -- "Highest Priority" --> LoadDotenv
    ENV_FILE -- "Project/Global .env" --> LoadDotenv
    LoadDotenv -- "Sets os.environ" --> DataModulesConfig
    
    DataModulesConfig -- "embed_api_key" --> EmbedAPIClient
    DataModulesConfig -- "embed_base_url" --> EmbedAPIClient
    DataModulesConfig -- "embed_model" --> EmbedAPIClient
    
    DataModulesConfig -- "rerank_api_key" --> RerankAPIClient
    DataModulesConfig -- "rerank_base_url" --> RerankAPIClient
    DataModulesConfig -- "rerank_model" --> RerankAPIClient

    style DataModulesConfig stroke-width:2px
    style EmbedAPIClient stroke-width:2px
    style RerankAPIClient stroke-width:2px
```

**Sources:** [webnovel-writer/scripts/data_modules/config.py:51-77](), [webnovel-writer/scripts/data_modules/config.py:146-158]()

### Directory Hierarchy and Pointers
This diagram shows how the system resolves file paths using the workspace pointer.

```mermaid
graph BT
    subgraph "FileSystem"
        WORKSPACE_ROOT["WORKSPACE_ROOT"]
        CLAUDE_DIR[".claude/"]
        WEBNOVEL_CURRENT_PROJECT[".webnovel-current-project"]
        PROJECT_ROOT["PROJECT_ROOT (e.g., MyNovel/)"]
        DOT_ENV_PROJECT[".env (in PROJECT_ROOT)"]
        DOT_ENV_GLOBAL["~/.claude/webnovel-writer/.env"]
        INDEX_DB[".webnovel/index.db"]
    end

    subgraph "Code Logic"
        GetProjectRoot["webnovel.py --project-root logic"]
        LoadEnvLogic["_load_dotenv() in config.py"]
        DataModulesConfigPaths["DataModulesConfig.project_root, .webnovel_dir, etc."]
    end

    WEBNOVEL_CURRENT_PROJECT -->|Contains Path to| PROJECT_ROOT
    PROJECT_ROOT -->|Contains| DOT_ENV_PROJECT
    PROJECT_ROOT -->|Contains| INDEX_DB
    WORKSPACE_ROOT -->|Contains| CLAUDE_DIR
    CLAUDE_DIR -->|Contains| WEBNOVEL_CURRENT_PROJECT
    LoadEnvLogic -- "Loads if exists" --> DOT_ENV_PROJECT
    LoadEnvLogic -- "Loads if exists & not overridden" --> DOT_ENV_GLOBAL
    GetProjectRoot -- "Determines" --> PROJECT_ROOT
    DataModulesConfigPaths -- "Derives from" --> PROJECT_ROOT

    style DataModulesConfigPaths stroke-width:2px
    style LoadEnvLogic stroke-width:2px
```

**Sources:** [README.md:99-109](), [webnovel-writer/scripts/data_modules/config.py:51-77](), [webnovel-writer/scripts/data_modules/config.py:95-142]()

---

## API Reference: RAG Defaults

The system is pre-configured with high-performance defaults optimized for webnovel content (specifically Chinese/English multi-lingual contexts).

| Service | Default Model | Provider Example |
| :--- | :--- | :--- |
| **Embedding** | `Qwen/Qwen3-Embedding-8B` | ModelScope |
| **Reranker** | `jina-reranker-v3` | Jina AI |

These defaults are specified in the `DataModulesConfig` class [webnovel-writer/scripts/data_modules/config.py:147](), [webnovel-writer/scripts/data_modules/config.py:157]().

**Sources:** [README.md:122-129](), [webnovel-writer/scripts/data_modules/config.py:147](), [webnovel-writer/scripts/data_modules/config.py:157]()

---

## Verification and Maintenance

After installation, verify the setup using the following commands:

### 1. Index Check
Ensure the SQLite databases (`index.db` and `vectors.db`) are accessible and initialized.
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" index stats
```

### 2. RAG Connectivity
Verify that the embedding and reranking APIs are reachable.
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" rag stats
```

### 3. Smoke Test
Run the automated smoke test suite to verify the full toolchain.
```bash
pwsh "${CLAUDE_PLUGIN_ROOT}/scripts/run_tests.ps1" -Mode smoke
```

**Sources:** [README.md:209-213]()

---

# Page: Project Initialization

# Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md
- webnovel-writer/templates/output/state-schema.md

</details>



This page documents the `/webnovel-init` command, which bootstraps a new webnovel project by generating the necessary directory structure, configuration files, and template documents. The initialization process supports three modes (Quick/Standard/Deep) that balance speed versus thoroughness of setup.

For information about installing dependencies and configuring API keys before initialization, see [Installation and Configuration](#2.1). For details on the storage architecture created during initialization, see [Storage System (v5.1)](#3.2).

---

## Purpose and Scope

The `/webnovel-init` skill is the **entry point** for all new projects. It performs the following operations:

1. **Creates project directory structure** - Generates folders for chapters (`正文/`), settings (`设定集/`), outlines (`大纲/`), and runtime state (`.webnovel/`) [[webnovel-writer/scripts/init_project.py:153-166]()].
2. **Initializes `state.json`** - Bootstraps the v5.1 runtime state file with protagonist snapshot, progress tracking, and strand rhythm [[webnovel-writer/scripts/init_project.py:122-170]()].
3. **Generates template documents** - Creates skeleton markdown files for worldbuilding, power systems, character design, and outlines [[webnovel-writer/scripts/init_project.py:224-382]()].
4. **Configures Git version control** - Initializes repository with appropriate `.gitignore` and first commit [[webnovel-writer/scripts/init_project.py:385-432]()].
5. **Establishes Workspace Pointer** - Writes the `.webnovel-current-project` file to the workspace root to track the active project [[webnovel-writer/scripts/init_project.py:31-31]()].

The initialization process is **idempotent** - running it multiple times on the same directory will merge new fields into existing `state.json` without overwriting user content [[webnovel-writer/scripts/init_project.py:169-211]()].

---

## Hierarchy and Pointers

The system operates within a four-layer directory hierarchy to manage the relationship between the plugin, the workspace, and the specific novel project.

### Four-Layer Hierarchy

| Layer | Code Identifier | Description |
|-------|-----------------|-------------|
| **Claude Plugin Root** | `CLAUDE_PLUGIN_ROOT` | The directory containing the skill definitions, scripts, and global templates [[webnovel-writer/skills/webnovel-write/SKILL.md:49-50]()] |
| **Workspace Root** | `WORKSPACE_ROOT` | The directory where the user runs Claude. Contains the project pointer [[webnovel-writer/skills/webnovel-write/SKILL.md:47-47]()] |
| **Project Root** | `PROJECT_ROOT` | The specific folder containing the novel's files (e.g., `./my-novel/`) [[webnovel-writer/skills/webnovel-write/SKILL.md:52-52]()] |
| **Internal Data** | `.webnovel/` | Hidden directory inside the Project Root for `state.json`, `index.db`, and `vectors.db` [[webnovel-writer/skills/webnovel-write/SKILL.md:60-60]()] |

### The Project Pointer
The system uses a pointer file named `.webnovel-current-project` located in the `WORKSPACE_ROOT`. This file contains the relative or absolute path to the active `PROJECT_ROOT`. This allows the user to have multiple novel projects in one workspace and switch between them. The `write_current_project_pointer` function in `project_locator.py` is responsible for creating and updating this file [[webnovel-writer/scripts/init_project.py:31-31]()].

**Sources:** [[webnovel-writer/scripts/init_project.py:31-31]()]

---

## Initialization Modes

The skill supports three modes with increasing depth and time investment. The `/webnovel-init` skill itself is primarily designed for the "Deep Mode" workflow, which involves structured interaction to gather comprehensive creative information.

| Mode | Duration | Workflow Steps | Use Case |
|------|----------|----------------|----------|
| ⚡ **Quick** | 5 min | Basic info collection | Rapid prototyping, testing workflow |
| 📝 **Standard** | 15-20 min | + Golden Finger design | Standard project setup with core selling points |
| 🎯 **Deep** | 30-45 min | + Creative deep dive | Production-quality projects requiring thorough planning |

**Sources:** [[webnovel-writer/skills/webnovel-init/SKILL.md:1-21]()]

---

## Initialization Workflow

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Step0: "/webnovel-init invoked"
    
    state "Step 0: Pre-check & Env Setup" as Step0
    state "Step 1: Inspiration Source (Optional)" as Step1_5
    state "Step 2: Story Core & Market Positioning" as Step2
    state "Step 3: Character Skeleton & Conflict" as Step3
    state "Step 4: Golden Finger & Cost" as Step4
    state "Step 5: World & Power Rules" as Step5
    state "Step 6: Creative Constraint Package" as Step6
    state "Step 7: Consistency Review & Final Confirmation" as Step7
    state "Step 8: `init_project.py` Execution" as Step8
    
    Step0 --> Step1_5: "Set WORKSPACE_ROOT, CLAUDE_PLUGIN_ROOT"
    Step1_5 --> Step2: "User provides original idea or reference"
    Step2 --> Step3: "Define Title/Genre/Scale"
    Step3 --> Step4: "Define Protagonist/Relationships"
    Step4 --> Step5: "Define GF Type/Name/Cost"
    Step5 --> Step6: "Define World Scale/Power System"
    Step6 --> Step7: "Generate Anti-Trope Rules, Idea Packages"
    Step7 --> Step8: "User Approves"
    Step8 --> [*]: "Project Ready"
    
    note right of Step0
        Checks `CLAUDE_PLUGIN_ROOT`
        and write permissions.
        Loads `system-data-flow.md`, `genre-tropes.md`.
    end note
    
    note right of Step1_5
        Uses `AskUserQuestion` for input.
        Calls `webnovel-writer:deconstruction-agent`
        if reference text provided.
    end note

    note right of Step6
        Generates 2-3 creative packages.
        User selects one.
        Checks "Sufficiency Gate".
    end note
```

**Diagram: Initialization workflow showing decision points and data collection stages.**

**Sources:** [[webnovel-writer/skills/webnovel-init/SKILL.md:45-250]()]

---

### Step-by-Step Execution

#### Step 0: Pre-check and Context Loading
The skill verifies environment variables like `WORKSPACE_ROOT` and `CLAUDE_PLUGIN_ROOT`. It loads `references/system-data-flow.md` and `references/genre-tropes.md` to ensure the AI understands the architecture and genre conventions [[webnovel-writer/skills/webnovel-init/SKILL.md:49-66](), [webnovel-writer/skills/webnovel-init/SKILL.md:129-153]()].

#### Step 1.5: Inspiration Source Inquiry (Optional)
Before collecting the story core, the agent uses `AskUserQuestion` to ask the user for inspiration. If the user provides a reference work with text, the `webnovel-writer:deconstruction-agent` is invoked to analyze it. The results are processed, and potential `do_not_copy` items and `canon_contamination_warnings` are noted as redlines for subsequent creative generation [[webnovel-writer/skills/webnovel-init/SKILL.md:68-112](), [webnovel-writer/skills/webnovel-init/SKILL.md:114-120]()].

#### Step 2: Story Core and Market Positioning
Collects basic metadata: Book title, Genre (supports A+B composites like "修仙+末世"), target word count or chapter count, one-sentence story, core conflict, and target readers/platform. The genre is mapped to canonical types and stored in `project_info.genre` [[webnovel-writer/skills/webnovel-init/SKILL.md:113-120](), [webnovel-writer/skills/webnovel-init/SKILL.md:122-127]()].

#### Step 3: Character Skeleton and Relationship Conflict
Defines the protagonist's name, core desire, and character flaw. It also covers protagonist structure (single/multiple), romance configuration, and antagonist layering. This ensures the story is driven by internal character needs rather than just plot [[webnovel-writer/skills/webnovel-init/SKILL.md:128-133]()].

#### Step 4: Golden Finger and Fulfillment Mechanism
Detailed design of the cheat/system: its type, name, style, visibility, and the **irreversible cost** associated with its use. Specific details are collected for system-flow, rebirth, or inheritance types [[webnovel-writer/skills/webnovel-init/SKILL.md:135-140]()].

#### Step 5: Worldview and Power Rules
Collects information on world scale (single city/multi-region/continent/multi-realm), power system type, faction structure, and social hierarchy. Genre-specific details like currency, sect hierarchy, and realm chains are also gathered [[webnovel-writer/skills/webnovel-init/SKILL.md:142-146]()].

#### Step 6: Creative Constraint Package (Deep Only)
The AI summarizes confirmed inspirations, loads anti-trope libraries based on genre, and generates 2-3 "Creative Constraint Packages." Each package includes a unique selling point, anti-trope rules, hard constraints, protagonist flaw drivers, antagonist mirroring, and an opening hook. The user reviews these, potentially aided by a five-dimensional scoring system, and selects one. This step includes a "sufficiency gate" to ensure all critical information is collected before proceeding [[webnovel-writer/skills/webnovel-init/SKILL.md:148-170](), [webnovel-writer/skills/webnovel-init/SKILL.md:25-32](), [webnovel-writer/skills/webnovel-init/SKILL.md:155-156]()].

#### Step 7: Consistency Review and Final Confirmation
The AI presents a "draft initialization summary" for user confirmation, covering the story core, protagonist core, golden finger core, world core, and creative constraints. If the user confirms, the process proceeds to file generation. If not, the AI returns to the relevant step for minimal re-collection [[webnovel-writer/skills/webnovel-init/SKILL.md:172-177]()].

#### Step 8: File Generation
Upon confirmation, the `init_project.py` script is invoked with the collected JSON payload to generate the project files [[webnovel-writer/skills/webnovel-init/SKILL.md:180-181]()].

**Sources:** [[webnovel-writer/skills/webnovel-init/SKILL.md:45-250]()]

---

## Python Script Architecture

### `init_project.py` Parameter Flow

```mermaid
graph TD
    subgraph "CLI Entry Point"
        MAIN["main() [init_project.py:444]"]
    end
    
    subgraph "Core Logic"
        INIT["init_project() [init_project.py:130]"]
        SCHEMA["_ensure_state_schema() [init_project.py:122]"]
        BUILD_OUTLINE["_build_master_outline() [init_project.py:184]"]
        APPLY_REPLACEMENTS["_apply_label_replacements() [init_project.py:84]"]
        INJECT_VOLUME_ROWS["_inject_volume_rows() [init_project.py:213]"]
    end
    
    subgraph "External Utils"
        ATOMIC["atomic_write_json() [security_utils.py]"]
        POINTER["write_current_project_pointer() [project_locator.py]"]
        RESOLVE_GENRE["resolve_genre_input() [genre_taxonomy.py]"]
        RESOLVE_STEMS["resolve_template_stems() [genre_taxonomy.py]"]
    end

    MAIN --> INIT
    INIT --> SCHEMA
    INIT --> POINTER
    INIT --> RESOLVE_GENRE
    INIT --> RESOLVE_STEMS
    INIT --> BUILD_OUTLINE
    INIT --> APPLY_REPLACEMENTS
    INIT --> INJECT_VOLUME_ROWS
    INIT --> ATOMIC
    
    SCHEMA --> STATE_JSON[".webnovel/state.json"]
    INIT --> DIRS["Directory Tree"]
    INIT --> TEMPLATES["Markdown Templates"]
```

**Diagram: Mapping of `init_project.py` functions to generated file entities.**

**Sources:** [[webnovel-writer/scripts/init_project.py:122-170](), [webnovel-writer/scripts/init_project.py:444-460](), [webnovel-writer/scripts/init_project.py:184-211](), [webnovel-writer/scripts/init_project.py:84-96](), [webnovel-writer/scripts/init_project.py:213-230](), [webnovel-writer/scripts/init_project.py:31-31](), [webnovel-writer/scripts/init_project.py:33-34]()]

---

### `state.json` Schema Initialization

The `_ensure_state_schema()` function initializes or merges the following top-level fields to maintain the v5.1 "Slim State" architecture (< 5KB) [[webnovel-writer/scripts/init_project.py:122-129]()]:

```python
# state.json structure (v5.1)
{
    "project_info": {
        "title": "",
        "genre": "",
        "genre_label": "",
        "genre_tags": {
            "route": [],
            "trope": [],
            "format": [],
            "templates": []
        },
        "target_words": 0,
        "target_chapters": 0
    },
    "progress": {
        "current_chapter": 0,
        "total_words": 0,
        "last_updated": "",
        "volumes_completed": [],
        "current_volume": 1,
        "volumes_planned": []
    },
    "protagonist_state": {
        "name": "",
        "power": {"realm": "", "layer": 1, "bottleneck": ""},
        "location": {"current": "", "last_chapter": 0},
        "golden_finger": {"name": "", "level": 1, "cooldown": 0, "skills": []},
        "attributes": {}
    },
    "relationships": {},
    "world_settings": {
        "power_system": [],
        "factions": [],
        "locations": []
    },
    "review_checkpoints": [],
    "strand_tracker": {
        "last_quest_chapter": 0,
        "last_fire_chapter": 0,
        "last_constellation_chapter": 0,
        "current_dominant": "quest",
        "chapters_since_switch": 0,
        "history": []
    },
    "plot_threads": {
        "active_threads": [],
        "foreshadowing": []
    },
    "disambiguation_warnings": [],
    "disambiguation_pending": [],
    "chapter_meta": {}
}
```

**Note:** Large data entities like `entities_v3` and `relationships` are no longer stored here; they are managed by the `IndexManager` in `index.db` [[webnovel-writer/scripts/init_project.py:151-152]()].

**Sources:** [[webnovel-writer/scripts/init_project.py:122-170](), [webnovel-writer/templates/output/state-schema.md:8-73]()]

---

## Generated Project Structure

### Complete File Tree After Initialization

```mermaid
graph TD
    PR["PROJECT_ROOT/"]
    
    PR --> DOTWN[".webnovel/"]
    DOTWN --> STATE["state.json (Slim State)"]
    DOTWN --> BK["backups/"]
    DOTWN --> IDEA_BANK["idea_bank.json"]
    
    PR --> STORY_SYSTEM[".story-system/"]
    STORY_SYSTEM --> MASTER_SETTING["MASTER_SETTING.json"]
    
    PR --> SETTINGS["设定集/ (Settings)"]
    SETTINGS --> WORLD["世界观.md"]
    SETTINGS --> POWER["力量体系.md"]
    SETTINGS --> CHARS_DIR["角色库/"]
    CHARS_DIR --> PROTAGONIST_CARD["主角卡.md"]
    CHARS_DIR --> PROTAGONIST_GROUP_CARD["主角组.md (Conditional)"]
    CHARS_DIR --> HEROINE_CARD["女主卡.md (Conditional)"]
    SETTINGS --> GOLDEN_FINGER["金手指设计.md (Conditional)"]
    SETTINGS --> ANTI_VILLAIN["反派设计.md"]
    
    PR --> OUTLINE["大纲/ (Outlines)"]
    OUTLINE --> MASTER_OUTLINE["总纲.md"]
    
    PR --> CONTENT["正文/ (Chapters)"]
    CONTENT --> VOL1["第1卷/"]
    
    PR --> GIT[".gitignore"]
```

**Diagram: The standard four-layer project hierarchy as generated by `init_project.py`.**

**Sources:** [[webnovel-writer/scripts/init_project.py:153-166](), [webnovel-writer/skills/webnovel-init/SKILL.md:13-14](), [webnovel-writer/scripts/init_project.py:224-382](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:24-26](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:72-73]()]

---

### Template File Generation Details

| File | Purpose | Logic |
|------|---------|-------|
| `设定集/世界观.md` | Core world rules and factions | Generated with genre-specific placeholders, potentially including "规则怪谈" or "知乎短篇" if those tags are present in the genre [[webnovel-writer/scripts/init_project.py:227-252](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:98-100]()] |
| `设定集/力量体系.md` | Boundary and progression rules | Includes 境界链 (realm chain) skeleton [[webnovel-writer/scripts/init_project.py:254-276]()] |
| `大纲/总纲.md` | High-level volume planning | Uses `_build_master_outline` to create volume rows, initially only for the first volume. Subsequent volumes are added by `webnovel-plan` [[webnovel-writer/scripts/init_project.py:173-199](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:49-52]()] |
| `设定集/主角卡.md` | Protagonist's core attributes | Always generated [[webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:24-24]()] |
| `设定集/主角组.md` | For multiple protagonists | Generated conditionally if `protagonist_structure` indicates multiple protagonists (e.g., "双主角", "多主角") [[webnovel-writer/scripts/init_project.py:114-117](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:72-72]()] |
| `设定集/女主卡.md` | For female lead characters | Generated conditionally if `heroine_config` is not "无女主" and `heroine_names` are provided [[webnovel-writer/scripts/init_project.py:119-122](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:73-73]()] |
| `设定集/金手指设计.md` | Mechanics of the protagonist's edge | Generated conditionally if a golden finger is specified [[webnovel-writer/scripts/init_project.py:306-335](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:26-26]()] |
| `设定集/反派设计.md` | Antagonist hierarchy and mirroring | Always generated [[webnovel-writer/scripts/init_project.py:278-304]()] |
| `.story-system/MASTER_SETTING.json` | Core story system contracts | Generated to store high-level story rules and constraints [[webnovel-writer/skills/webnovel-init/SKILL.md:13-13]()] |
| `.webnovel/idea_bank.json` | Stores creative ideas and inspirations | Generated to hold collected ideas, especially from deconstruction agent [[webnovel-writer/skills/webnovel-init/SKILL.md:13-13]()] |

**Sources:** [[webnovel-writer/scripts/init_project.py:224-382](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:24-26](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:49-52](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:72-73](), [webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py:98-100](), [webnovel-writer/skills/webnovel-init/SKILL.md:13-14](), [webnovel-writer/scripts/init_project.py:114-122]()]

---

## Related Commands

After initialization, the typical workflow proceeds to:

1. **[webnovel-plan](#4.2)** - Create volume and chapter outlines based on the generated `总纲.md`.
2. **[webnovel-write](#4.1)** - Generate chapters using the dual-agent architecture.
3. **[webnovel-learn and webnovel-dashboard](#4.6)** - Visualize the newly created project structure and state.

**Sources:** [[webnovel-writer/skills/webnovel-write/SKILL.md:1-6](), [webnovel-writer/skills/webnovel-plan/SKILL.md:1-6](), [webnovel-writer/skills/webnovel-review/SKILL.md:1-6]()]

---

# Page: Core Architecture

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

# Page: Dual-Agent Architecture (v5.1)

# Dual-Agent Architecture (v5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
- webnovel-writer/scripts/data_modules/webnovel.py
- webnovel-writer/scripts/review_pipeline.py

</details>



## Purpose and Scope

This document explains the dual-agent architecture introduced in v5.1, which separates the chapter writing workflow into two specialized agents with strict read/write boundaries. The Context Agent handles all data retrieval and context assembly (read-only operations), while the Data Agent handles all data extraction and persistence (write-only operations). This separation is designed to prevent AI hallucinations, manage context window limits for long-form novels, and ensure data integrity across the SQLite and JSON storage layers.

---

## Architectural Overview

The v5.1 architecture enforces a **strict separation of concerns** between reading and writing operations. This separation eliminates race conditions, simplifies debugging, and enables parallel execution of read operations. Both agents utilize the `model: inherit` setting to dynamically use the active Claude model configured in the environment [webnovel-writer/agents/context-agent.md:5]()[webnovel-writer/agents/data-agent.md:5]().

### Agent Responsibilities

| Agent | Role | Access Pattern | Primary Tools | Output |
|-------|------|----------------|---------------|--------|
| **Context Agent** | Context Package Engineer | Read-only | Read, Grep, Bash [webnovel-writer/agents/context-agent.md:4]() | Creation Execution Package [webnovel-writer/agents/context-agent.md:70-78]() |
| **Data Agent** | Data Chain Engineer | Write-only | Read, Write, Bash [webnovel-writer/agents/data-agent.md:4]() | Processing Report JSON [webnovel-writer/agents/data-agent.md:111-121]() |

### Dual-Agent Workflow Diagram

The following diagram bridges the Natural Language workflow to the Code Entity Space by mapping agent steps to specific CLI commands and scripts.

```mermaid
graph TB
    subgraph "Chapter Writing Cycle"
        START["/webnovel-write"]
    end
    
    subgraph "Context Agent (READ)"
        CA["agents/context-agent.md"]
        
        CA --> R1["webnovel.py memory-contract load-context"]
        CA --> R2["webnovel.py memory-contract query-entity"]
        CA --> R3["webnovel.py memory-contract query-rules"]
        CA --> R4["webnovel.py memory-contract get-timeline"]
        CA --> R5["webnovel.py index get-reader-signals"]
        
        R1 & R2 & R3 & R4 & R5 --> PACK["Creation Execution Package<br/>(Writing Task Book)"]
    end
    
    subgraph "Generation & Review"
        PACK --> WRITER["Claude 3.5 Sonnet<br/>Chapter Draft"]
        WRITER --> REVIEW["Parallel Review Gate<br/>(5 Checkers)"]
    end
    
    subgraph "Data Agent (WRITE)"
        REVIEW --> DA["agents/data-agent.md"]
        
        DA --> W1["webnovel.py index get-core-entities"]
        DA --> W2["webnovel.py index recent-appearances"]
        DA --> W3["webnovel.py index get-aliases"]
        DA --> W4["webnovel.py index get-by-alias"]
        
        W1 & W2 & W3 & W4 --> ARTIFACTS["tmp/fulfillment_result.json<br/>tmp/disambiguation_result.json<br/>tmp/extraction_result.json"]
    end
    
    ARTIFACTS --> NEXT["Ready for Chapter Commit"]
```
Sources: [webnovel-writer/agents/context-agent.md:20-34](), [webnovel-writer/agents/data-agent.md:17-22](), [webnovel-writer/agents/context-agent.md:70-78](), [webnovel-writer/agents/data-agent.md:71-73]()

---

## Context Agent (Read-Only)

The Context Agent acts as the "Context Package Engineer." Its goal is to provide a "ready-to-write" execution package that eliminates the need for the writer LLM to perform additional lookups [webnovel-writer/agents/context-agent.md:10-11]().

### Context Assembly Levels

The agent assembles data from multiple sources based on a prioritized hierarchy:

1.  **User Requirements:** Highest priority [webnovel-writer/agents/context-agent.md:14]().
2.  **Chapter Outline / `chapter_directive.goal`:** Core guidance [webnovel-writer/agents/context-agent.md:14]().
3.  **MASTER_SETTING:** Global settings [webnovel-writer/agents/context-agent.md:14]().
4.  **Reasoning Adjudication:** Derived from `chapter` contracts, including `style_priority`, `pacing_strategy`, `genre` [webnovel-writer/agents/context-agent.md:35-38]().
5.  **CHAPTER_COMMIT:** Previous chapter's commit [webnovel-writer/agents/context-agent.md:14]().
6.  **CSV Retrieval:** Dynamic context items like `chapter_focus`, `dynamic_context` [webnovel-writer/agents/context-agent.md:38-39]().

The agent's output is a five-paragraph writing task book [webnovel-writer/agents/context-agent.md:70-78]().

### Implementation and Data Flow

The agent performs specific Bash calls to retrieve stateful information:

```mermaid
graph LR
    subgraph "Data Retrieval Layer"
        CLI["webnovel.py CLI"]
        
        CLI -->|"memory-contract load-context --chapter {NNNN}"| BASE_PACK["Base Context Package<br/>(story_contracts, recent_summaries, urgent_loops, active_rules, protagonist, memory_pack, genre_profile_excerpt)"]
        CLI -->|"memory-contract query-entity --id {entity_id}"| ENTITY_DATA["Entity Data"]
        CLI -->|"memory-contract query-rules --domain {domain}"| RULE_DATA["Rule Data"]
        CLI -->|"memory-contract get-timeline --from {N} --to {M}"| TIMELINE_DATA["Timeline Data"]
        CLI -->|"index get-reader-signals --limit 5 --last-n 20"| READER_SIGNALS["Reader Signals"]
    end

    subgraph "Context Agent Logic (agents/context-agent.md)"
        CA["Context Agent"]
        CA_LOAD["1. Load Base Package & Outline"]
        CA_VOL["2. Determine Volume Number"]
        CA_QUERY["3. Deep Query (if needed)"]
        CA_LOOPS["4. Foreshadowing (urgent_loops)"]
        CA_ASSEMBLE["5. Assemble Task Book"]
        CA_VALIDATE["6. Redline Validation"]
    end

    BASE_PACK & ENTITY_DATA & RULE_DATA & TIMELINE_DATA & READER_SIGNALS --> CA_LOAD
    CA_LOAD --> CA_VOL
    CA_VOL --> CA_QUERY
    CA_QUERY --> CA_LOOPS
    CA_LOOPS --> CA_ASSEMBLE
    CA_ASSEMBLE --> CA_VALIDATE
    CA_VALIDATE --> OUTPUT["Five-Paragraph Writing Task Book"]
```
Sources: [webnovel-writer/agents/context-agent.md:20-48](), [webnovel-writer/agents/context-agent.md:40-48](), [webnovel-writer/agents/context-agent.md:70-78]()

---

## Data Agent (Write-Only)

The Data Agent acts as the "Data Chain Engineer." It is responsible for closing the loop by extracting new information from the generated text and persisting it to the storage layer [webnovel-writer/agents/data-agent.md:10-12]().

### Confidence-Based Disambiguation

A critical feature of the Data Agent is its disambiguation strategy for entities. It uses confidence scores to decide whether to auto-update the database or warn the user [webnovel-writer/agents/data-agent.md:30-31]():

| Confidence Range | Action |
| :--- | :--- |
| **> 0.8** | Auto-adopt. |
| **0.5 - 0.8** | Adopt with `warning`. |
| **< 0.5** | Mark for manual confirmation (`pending`). |

### Execution Pipeline

The Data Agent follows a rigid pipeline to ensure all data modules are synchronized. It generates three primary JSON artifacts to `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32](): `fulfillment_result.json`, `disambiguation_result.json`, and `extraction_result.json` [webnovel-writer/agents/data-agent.md:73-77]().

```mermaid
graph TD
    subgraph "Data Agent Pipeline (agents/data-agent.md)"
        A[("A. Load: Read Chapter Text, Entity Index, Aliases")] --> B[("B. Extract & Disambiguate: Entities, State Changes, Events")]
        B --> C[("C. Generate Artifacts: fulfillment_result.json, disambiguation_result.json, extraction_result.json")]
        C --> D[("D. Summarize & Scene Chunk: summary_text, scenes")]
        D --> E[("E. Validate Artifacts: Schema Check")]
        E --> F[("F. Output Artifacts to .webnovel/tmp/")]
    end

    subgraph "Data Agent Tools"
        TOOL_GET_CORE_ENTITIES["webnovel.py index get-core-entities"]
        TOOL_RECENT_APPEARANCES["webnovel.py index recent-appearances"]
        TOOL_GET_ALIASES["webnovel.py index get-aliases"]
        TOOL_GET_BY_ALIAS["webnovel.py index get-by-alias"]
    end

    TOOL_GET_CORE_ENTITIES & TOOL_RECENT_APPEARANCES & TOOL_GET_ALIASES & TOOL_GET_BY_ALIAS --> A
    F --> ARTIFACTS_OUT[("Generated Artifacts")]
```
Sources: [webnovel-writer/agents/data-agent.md:28-55](), [webnovel-writer/agents/data-agent.md:73-77](), [webnovel-writer/agents/data-agent.md:17-22]()

---

## Model Inheritance and Configuration

Both agents use the `model: inherit` configuration [webnovel-writer/agents/context-agent.md:5]()[webnovel-writer/agents/data-agent.md:5](). This allows the system to:
- Use the same high-intelligence model (e.g., Claude 3.5 Sonnet) for both planning and extraction.
- Respect environment variables defined in the three-tier configuration system (Process Env > Project `.env` > Global `.env`).

### Observability and Performance

The architecture includes a mandatory performance logging system to identify bottlenecks in the data chain. The Data Agent must report `duration_ms` for its execution [webnovel-writer/agents/data-agent.md:119](). If total execution exceeds 30,000ms, an explanation is required in the report [webnovel-writer/agents/data-agent.md:108](). The `SubagentRun` signal is used by the main process to record `status`, `problems`, `auto_handled`, `needs_user_action`, `duration_ms`, and `outputs` [webnovel-writer/agents/data-agent.md:111-121]().
Sources: [webnovel-writer/agents/data-agent.md:111-121](), [webnovel-writer/agents/data-agent.md:108]()

---

# Page: Storage System (v5.1)

# Storage System (v5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_entity_linker_cli.py
- webnovel-writer/scripts/data_modules/tests/test_migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/tests/test_rag_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_relationship_graph.py
- webnovel-writer/scripts/data_modules/tests/test_sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



## Purpose and Scope

This document describes the v5.1 storage architecture of the webnovel-writer system, which uses a hybrid SQLite + JSON approach to manage project data. The v5.1 redesign addresses token explosion and concurrency issues from the pre-v5.1 monolithic JSON architecture by offloading heavy relational data to SQLite while maintaining a lightweight JSON state for rapid synchronization.

**Covered in this document:**
- `state.json` schema and size constraints.
- `index.db` SQLite schema and mixin-based `IndexManager` design.
- `vectors.db` structure for RAG embeddings.
- The `SQLStateManager` integration and dual-write strategy.
- Unified CLI entry point via `webnovel.py`.

---

## Overview of v5.1 Storage Architecture

The v5.1 storage system splits data across three primary files in the `.webnovel/` directory. This separation ensures that the AI context remains lean while providing deep historical and relational lookup capabilities.

| File | Purpose | Size Constraint | Format |
|------|---------|----------------|--------|
| `state.json` | Runtime metadata and progress tracking | < 5KB | JSON |
| `index.db` | Entity catalog, aliases, history, and observability | No limit | SQLite |
| `vectors.db` | Scene embeddings for semantic search | No limit | SQLite |

### Storage Architecture Diagram

```mermaid
graph TB
    subgraph "Project Directory (.webnovel/)"
        STATE["state.json<br/>(Runtime Metadata)"]
        INDEX["index.db<br/>(SQLite Entities/History)"]
        VECTORS["vectors.db<br/>(RAG Embeddings)"]
    end
    
    subgraph "Data Modules Layer"
        WN["webnovel.py<br/>(Unified CLI)"]
        SM["StateManager<br/>(state_manager.py)"]
        SQLSM["SQLStateManager<br/>(sql_state_manager.py)"]
        IM["IndexManager<br/>(index_manager.py)"]
    end

    WN --> SM
    WN --> IM
    SM --> SQLSM
    SQLSM --> IM
    
    SM -.->|Atomic Write| STATE
    IM -.->|SQL Queries| INDEX
    
    subgraph "IndexManager Mixins"
        M1["IndexChapterMixin"]
        M2["IndexEntityMixin"]
        M3["IndexDebtMixin"]
        M4["IndexReadingMixin"]
        M5["IndexObservabilityMixin"]
    end
    
    IM --- M1
    IM --- M2
    IM --- M3
    IM --- M4
    IM --- M5

    style STATE fill:#ffffff
    style INDEX fill:#ffffff
    style VECTORS fill:#ffffff
```
**Sources:** [webnovel-writer/scripts/data_modules/webnovel.py:4-21](), [webnovel-writer/templates/output/index-schema.md:3-5](), [webnovel-writer/templates/output/state-schema.md:3-5]()

---

## state.json Structure

`state.json` maintains a minimal footprint by storing only runtime state that changes frequently or requires fast access without database queries. Large arrays (entities, history) are migrated to `index.db`.

### Key Fields and Schema

The file is structured to provide a "snapshot" of the current project status for the Context Agent.

| Field | Purpose |
|-------|---------|
| `project_info` | Basic metadata (title, genre, targets). |
| `progress` | Chapter tracking and volume planning. |
| `protagonist_state` | High-frequency snapshot of the MC (power, location). |
| `strand_tracker` | Rhythm control (Quest/Fire/Constellation) metadata. |
| `plot_threads` | Active threads and foreshadowing summaries. |
| `chapter_meta` | Hook, pattern, and ending data for the current/recent chapters. |

**Sources:** [webnovel-writer/templates/output/state-schema.md:7-66]()

---

## index.db and IndexManager Mixins

The `index.db` is the primary relational store. Its management is handled by `IndexManager`, which utilizes a mixin-based architecture to separate concerns across different data domains.

### Mixin Responsibilities

The `IndexManager` class [webnovel-writer/scripts/data_modules/index_manager.py:231-232]() inherits from several mixin classes, each responsible for a specific set of tables and functionalities within `index.db`.

| Mixin | Tables Managed | Primary Functions |
|-------|----------------|-------------------|
| `IndexChapterMixin` | `chapters`, `scenes` | Indexing chapter content, word counts, and scene summaries. |
| `IndexEntityMixin` | `entities`, `aliases`, `appearances` | Entity CRUD, alias resolution, and appearance tracking. |
| `IndexDebtMixin` | `chase_debt`, `debt_events` | Tracking "foreshadowing debt" and payoff events. |
| `IndexReadingMixin` | `chapter_reading_power` | Analyzing the "reading power" or engagement metrics per chapter. |
| `IndexObservabilityMixin` | `review_metrics`, `tool_call_stats` | Storing AI review scores and system performance logs. |

**Sources:** [webnovel-writer/scripts/data_modules/index_manager.py:46-51]()

### Core Table Schema (v5.1)

The `index.db` schema was significantly expanded in v5.1 to accommodate data migrated from `state.json`.

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `entities` | `id`, `type`, `canonical_name`, `current_json` | Master record for characters, items, and locations. |
| `aliases` | `alias`, `entity_id` | Mapping mentions (e.g., "Young Master") to unique IDs. |
| `state_changes` | `entity_id`, `field`, `old_value`, `new_value` | Historical log of entity attribute changes. |
| `relationships` | `from_entity`, `to_entity`, `type` | Directed graph of character/faction relations. |
| `scenes` | `chapter`, `scene_index`, `summary` | Granular breakdown of chapters for RAG. |
| `chapters` | `chapter`, `title`, `word_count` | Metadata for each chapter. |
| `override_contracts` | `chapter`, `constraint_type`, `rationale_type` | Records when soft suggestions are overridden. |
| `chase_debt` | `id`, `debt_type`, `source_chapter`, `due_chapter` | Tracks narrative debts (e.g., unfulfilled foreshadowing). |
| `debt_events` | `debt_id`, `event_type`, `chapter` | Log of events related to narrative debts. |
| `chapter_reading_power` | `chapter`, `hook_type`, `hook_strength` | Metrics on a chapter's engagement potential. |
| `review_metrics` | `start_chapter`, `end_chapter`, `overall_score` | Stores results from chapter review agents. |
| `tool_call_stats` | `tool_name`, `success`, `timestamp` | Observability for AI tool calls. |
| `invalid_facts` | `fact_hash`, `status`, `reason` | Tracks facts identified as invalid by review agents. |

**Sources:** [webnovel-writer/templates/output/index-schema.md:9-83](), [webnovel-writer/scripts/data_modules/index_manager.py:247-340]()

---

## Unified CLI: webnovel.py

The `webnovel.py` script serves as the stable entry point for all agents and skills. It abstracts the underlying storage complexity and ensures correct project root resolution.

### Key Commands

- `where`: Prints the resolved project root. [webnovel-writer/scripts/data_modules/webnovel.py:103-106]()
- `use <path>`: Binds a project to the current workspace by writing a pointer file. [webnovel-writer/scripts/data_modules/webnovel.py:157-186]()
- `preflight`: Validates the environment and database connectivity. [webnovel-writer/scripts/data_modules/webnovel.py:143-155]()
- `index <subcommand>`: Direct access to `IndexManager` functions (e.g., `stats`, `process-chapter`). [webnovel-writer/scripts/data_modules/webnovel.py:15-16]()

**Sources:** [webnovel-writer/scripts/data_modules/webnovel.py:1-30]()

---

## Data Flow: Hybrid SQLite+JSON Integration

The `SQLStateManager` coordinates the "Dual-Write" strategy. When the Data Agent processes a chapter, the system performs the following:

1.  **JSON Update**: The `StateManager` updates volatile fields in `state.json` (e.g., `current_chapter`). This is done by accumulating pending changes in `_pending_entity_patches`, `_pending_alias_entries`, etc., and then performing an atomic write using `security_utils.atomic_write_json` [webnovel-writer/scripts/data_modules/state_manager.py:127]().
2.  **SQLite Sync**: The `SQLStateManager` extracts entities and relationships from the chapter payload and invokes `IndexManager` to upsert records into `index.db`. The `StateManager` initializes `SQLStateManager` if `enable_sqlite_sync` is `True` [webnovel-writer/scripts/data_modules/state_manager.py:130-135]().
3.  **Vector Indexing**: If RAG is enabled, the chapter is chunked into scenes and stored in `vectors.db` via the `RAGAdapter`.

### Component Interaction Diagram

```mermaid
sequenceDiagram
    participant DA as "Data Agent"
    participant SM as "StateManager (state_manager.py)"
    participant SQLSM as "SQLStateManager (sql_state_manager.py)"
    participant IM as "IndexManager (index_manager.py)"
    participant RAG as "RAGAdapter (rag_adapter.py)"
    participant STATE_JSON as "state.json"
    participant INDEX_DB as "index.db"
    participant VECTORS_DB as "vectors.db"

    DA->>SM: process_chapter_result(chapter_payload)
    activate SM
    SM->>SM: Accumulate _pending_entity_patches, _pending_state_changes, etc.
    SM->>SQLSM: process_chapter_entities(chapter_payload)
    activate SQLSM
    SQLSM->>IM: upsert_entity(EntityData)
    SQLSM->>IM: register_alias(alias, entity_id, type)
    SQLSM->>IM: record_state_change(...)
    SQLSM->>IM: upsert_relationship(...)
    IM->>INDEX_DB: INSERT/UPDATE "entities", "aliases", "state_changes", "relationships"
    deactivate SQLSM
    SM->>RAG: store_chunks(scene_chunks)
    activate RAG
    RAG->>VECTORS_DB: INSERT embeddings
    deactivate RAG
    SM->>SM: _save_state()
    SM->>STATE_JSON: atomic_write_json(updated_state)
    deactivate SM
```

**Sources:** [webnovel-writer/scripts/data_modules/webnovel.py:16-17](), [webnovel-writer/templates/output/index-schema.md:84-85](), [webnovel-writer/scripts/data_modules/state_manager.py:106-160](), [webnovel-writer/scripts/data_modules/state_manager.py:130-135](), [webnovel-writer/scripts/data_modules/sql_state_manager.py:95-106](), [webnovel-writer/scripts/data_modules/sql_state_manager.py:113-120](), [webnovel-writer/scripts/data_modules/sql_state_manager.py:122-130](), [webnovel-writer/scripts/data_modules/sql_state_manager.py:132-140](), [webnovel-writer/scripts/data_modules/rag_adapter.py:10-11]()

---

# Page: StateManager and Concurrency Control

# StateManager and Concurrency Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/event_projection_router.py
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/index_projection_writer.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/state_projection_writer.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_event_projection_router.py
- webnovel-writer/scripts/data_modules/tests/test_projection_writers.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



## Purpose and Scope

This document explains the `StateManager` class and its concurrency control mechanisms that enable safe parallel processing in the webnovel-writer system. The StateManager is responsible for managing all writes to `state.json` and synchronizing data to `index.db` (v5.1), implementing a sophisticated pending patch system that prevents race conditions when multiple agents or processes attempt concurrent updates.

For information about the storage architecture and file formats, see [Storage System (v5.1)](#3.2). For the dual-agent architecture that relies on these concurrency mechanisms, see [Dual-Agent Architecture (v5.1)](#3.1). For API reference documentation, see [StateManager API](#8.1).

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:1-14]()

---

## StateManager Architecture

The `StateManager` class serves as the central coordinator for all state mutations in the system. In v5.1, it implements a hybrid architecture that writes to both `state.json` (lightweight progress tracking) and `index.db` (bulk entity data) while ensuring atomic consistency across both storage layers.

### Class Structure

```mermaid
graph TB
    subgraph "StateManager Class [state_manager.py]"
        SM["StateManager"]
        
        SM --> CONFIG["config: DataModulesConfig<br/>Project configuration"]
        SM --> STATE["_state: Dict[str, Any]<br/>In-memory state snapshot"]
        SM --> LOCK["_lock_path: Path<br/>state.json.lock"]
        
        SM --> SQL["_sql_state_manager: SQLStateManager<br/>v5.1 SQLite sync adapter"]
        
        subgraph "Pending Patch Queues"
            SM --> PEP["_pending_entity_patches<br/>Dict[tuple[str,str], _EntityPatch]"]
            SM --> PAE["_pending_alias_entries<br/>Dict[str, List[Dict]]"]
            SM --> PSC["_pending_state_changes<br/>List[Dict]"]
            SM --> PSR["_pending_structured_relationships<br/>List[Dict]"]
            SM --> PDW["_pending_disambiguation_warnings<br/>List[Dict]"]
            SM --> PDP["_pending_disambiguation_pending<br/>List[Dict]"]
            SM --> PPC["_pending_progress_chapter<br/>Optional[int]"]
            SM --> PPW["_pending_progress_words_delta<br/>int"]
            SM --> PCS["_pending_chapter_status<br/>Dict[str, str]"]
            SM --> PCM["_pending_chapter_meta<br/>Dict[str, Any]"]
        end
        
        subgraph "SQLite Cache"
            SM --> PSD["_pending_sqlite_data<br/>entities_appeared/entities_new<br/>state_changes/relationships_new"]
        end
    end
    
    subgraph "Storage Targets"
        JSON["state.json<br/>&lt;5KB progress snapshot"]
        INDEXDB["index.db<br/>SQLite entity database"]
    end
    
    SM --> JSON
    SQL --> INDEXDB
    
    subgraph "Key Methods"
        SAVE["save_state()<br/>Lock-reread-merge-write"]
        SYNC["_sync_to_sqlite()<br/>Atomic SQLite sync"]
        PROCESS["process_chapter_result()<br/>Batch entity processing"]
        UPDATE["update_entity()<br/>Accumulate patches"]
    end
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:80-160]()

---

## The Pending Patch System

The pending patch system is the foundation of StateManager's concurrency-safe design. Instead of immediately writing changes to disk, all mutations are accumulated in memory as "patches" that are later merged during the atomic write phase.

### _EntityPatch Dataclass

The `_EntityPatch` dataclass captures incremental updates to an entity, distinguishing between metadata updates (top-level fields) and state updates (nested `current` fields):

```mermaid
graph LR
    subgraph "_EntityPatch Structure [state_manager.py]"
        EP["_EntityPatch"]
        
        EP --> ET["entity_type: str<br/>角色/地点/物品/势力/招式"]
        EP --> EI["entity_id: str<br/>Unique identifier"]
        EP --> REP["replace: bool<br/>True for new entities"]
        EP --> BASE["base_entity: Optional[Dict]<br/>Complete snapshot for new entities"]
        EP --> TOP["top_updates: Dict[str, Any]<br/>canonical_name/tier/desc/is_protagonist"]
        EP --> CUR["current_updates: Dict[str, Any]<br/>realm/layer/location state fields"]
        EP --> APP["appearance_chapter: Optional[int]<br/>Max appearance across patches"]
    end
    
    subgraph "Merge Strategy"
        TOP --> MS1["Metadata Merge:<br/>Direct replacement<br/>of top-level fields"]
        CUR --> MS2["State Merge:<br/>Field-level merge<br/>within current dict"]
        APP --> MS3["Appearance Merge:<br/>first = min non-zero<br/>last = max"]
    end
```

**Table: _EntityPatch Fields and Merge Behavior**

| Field | Type | Purpose | Merge Strategy |
|-------|------|---------|----------------|
| `entity_type` | `str` | Entity category | Identity field (not merged) |
| `entity_id` | `str` | Unique identifier | Identity field (not merged) |
| `replace` | `bool` | New entity flag | If True, use `base_entity` as foundation |
| `base_entity` | `Optional[Dict]` | Complete entity snapshot | Only used for new entities (`replace=True`) |
| `top_updates` | `Dict[str, Any]` | Metadata updates | Direct field replacement |
| `current_updates` | `Dict[str, Any]` | Nested state updates | Merged into `current` dict |
| `appearance_chapter` | `Optional[int]` | Latest appearance | `max()` across patches |

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:68-78](), [webnovel-writer/scripts/data_modules/state_manager.py:393-437]()

### Patch Accumulation Workflow

When a process calls methods like `update_entity()` or `add_entity()`, changes are accumulated in pending queues rather than written immediately:

```mermaid
sequenceDiagram
    participant Process as "Process A"
    participant SM as "StateManager"
    participant Memory as "_pending_entity_patches"
    participant Disk as "state.json (not touched)"
    
    Process->>SM: update_entity(entity_id, {"realm": "筑基"})
    SM->>SM: Get or create _EntityPatch for entity_id
    SM->>Memory: patch.current_updates["realm"] = "筑基"
    Note over SM,Disk: NO disk I/O yet
    
    Process->>SM: update_entity_appearance(entity_id, chapter=10)
    SM->>Memory: patch.appearance_chapter = max(existing, 10)
    
    Process->>SM: update_entity(entity_id, {"tier": "核心"})
    SM->>Memory: patch.top_updates["tier"] = "核心"
    
    Note over Process,Disk: All changes accumulated in memory<br/>Disk remains unchanged
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:703-745](), [webnovel-writer/scripts/data_modules/state_manager.py:747-768]()

---

## Lock-Reread-Merge-Write Pattern

The core concurrency control mechanism is the **lock-reread-merge-write** pattern implemented in `save_state()`. This ensures that concurrent processes don't overwrite each other's changes.

### The Four-Phase Write Process

```mermaid
stateDiagram-v2
    [*] --> CheckPending: save_state() called
    
    CheckPending --> Return: No pending changes
    CheckPending --> AcquireLock: Has pending changes
    
    state AcquireLock {
        [*] --> Wait: Acquire FileLock
        Wait --> Timeout: 10s timeout
        Wait --> Locked: Lock acquired
        Timeout --> [*]: Raise RuntimeError
    }
    
    AcquireLock --> Reread: Lock acquired
    
    state Reread {
        [*] --> ReadDisk: Read state.json from disk
        ReadDisk --> Validate: _ensure_state_schema()
        Validate --> [*]: disk_state ready
    }
    
    Reread --> Merge
    
    state Merge {
        [*] --> Progress
        Progress --> Entities: "progress: max(chapter), sum(words)"
        Entities --> Warnings: "entities: field-level merge"
        Warnings --> ChapterStatus: "chapter_status: monotonic update"
        ChapterStatus --> ChapterMeta: "chapter_meta: update"
        ChapterMeta --> [*]: "warnings: append + deduplicate"
        
        note right of Entities
            Only merge pending patches
            from this process instance
            NOT full state overwrite
        end note
    }
    
    Merge --> Write
    
    state Write {
        [*] --> AtomicJSON: atomic_write_json(disk_state)
        AtomicJSON --> SyncSQL: _sync_to_sqlite()
        SyncSQL --> Clear: Clear pending queues
        Clear --> [*]
    }
    
    Write --> ReleaseLock
    ReleaseLock --> [*]: Return
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:196-338]()

### Detailed Merge Strategies by Data Type

The merge phase applies different strategies for different data types to ensure correct concurrent behavior:

**Table: Merge Strategies for Concurrent Writes**

| Data Type | Pending Queue | Merge Strategy | Concurrent Behavior |
|-----------|---------------|----------------|---------------------|
| **Progress** | `_pending_progress_chapter` | `max(disk, pending)` | Latest chapter wins |
| **Progress** | `_pending_progress_words_delta` | `disk + sum(deltas)` | Word counts accumulate |
| **Chapter Status** | `_pending_chapter_status` | Monotonic update | Status can only advance (drafted -> reviewed -> committed) or reset from rejected |
| **Chapter Meta** | `_pending_chapter_meta` | Overwrite | Latest chapter metadata wins |
| **Entities** | `_pending_entity_patches` | Field-level merge | Independent field updates don't conflict |
| **Aliases** | `_pending_alias_entries` | Append + deduplicate | Aliases from all processes preserved |
| **State Changes** | `_pending_state_changes` | Append | All state changes logged |
| **Relationships** | `_pending_structured_relationships` | Append | All relationships preserved |
| **Warnings** | `_pending_disambiguation_warnings` | Append + deduplicate + truncate | Last N warnings kept |

**Example: Concurrent Entity Updates**

```mermaid
sequenceDiagram
    participant PA as "Process A"
    participant PB as "Process B"
    participant Disk as "state.json"
    participant Lock as "state.json.lock"
    
    Note over PA,PB: Both processes load state.json at T=0
    
    PA->>PA: update_entity("萧炎", {"realm": "筑基"})
    PB->>PB: update_entity("萧炎", {"location": "天云宗"})
    
    Note over PA,PB: Changes accumulated in memory
    
    PA->>Lock: Acquire lock (T=1)
    PB->>Lock: Wait for lock...
    Lock-->>PA: Lock acquired
    
    PA->>Disk: Re-read latest state.json
    Note over PA: Merge pending: {"realm": "筑基"}
    PA->>Disk: atomic_write_json(merged)
    PA->>Lock: Release lock
    
    Lock-->>PB: Lock acquired (T=2)
    PB->>Disk: Re-read latest state.json (has realm=筑基)
    Note over PB: Merge pending: {"location": "天云宗"}
    PB->>Disk: atomic_write_json(merged)
    Note over Disk: Final state has BOTH updates:<br/>realm=筑基, location=天云宗
    PB->>Lock: Release lock
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:224-321]()

---

## Concurrency Control Mechanisms

### FileLock with Timeout

The StateManager uses `filelock.FileLock` to implement exclusive access to `state.json`:

```python
lock = filelock.FileLock(str(self._lock_path), timeout=10)
try:
    with lock:
        # Critical section: reread, merge, write
        disk_state = read_json_safe(self.config.state_file, default={})
        # ... merge logic ...
        atomic_write_json(self.config.state_file, disk_state, use_lock=False, backup=True)
except filelock.Timeout:
    raise RuntimeError("无法获取 state.json 文件锁，请稍后重试")
```

**Key characteristics:**
- **Lock path**: `state.json.lock` (same convention as `atomic_write_json`)
- **Timeout**: 10 seconds (prevents indefinite blocking)
- **Scope**: Entire reread-merge-write operation is atomic
- **Release**: Automatic via context manager

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:96-97](), [webnovel-writer/scripts/data_modules/state_manager.py:224-338]()

### Avoiding the Read-Modify-Write Race Condition

The traditional read-modify-write pattern fails under concurrency:

```mermaid
graph TB
    subgraph "❌ UNSAFE: Direct Read-Modify-Write"
        A1["Process A: Read state.json<br/>萧炎: {realm: 炼气}"]
        A2["Process A: Modify in memory<br/>萧炎: {realm: 筑基}"]
        A3["Process A: Write state.json"]
        
        B1["Process B: Read state.json<br/>萧炎: {realm: 炼气}"]
        B2["Process B: Modify in memory<br/>萧炎: {location: 天云宗}"]
        B3["Process B: Write state.json"]
        
        A1 --> A2
        A2 --> A3
        B1 --> B2
        B2 --> B3
        
        A3 -.overwrites.-> LOST["❌ LOST UPDATE<br/>Final state missing location"]
        B3 -.overwrites.-> LOST2["❌ LOST UPDATE<br/>Final state missing realm"]
    end
    
    subgraph "✅ SAFE: Lock-Reread-Merge-Write"
        C1["Process A: Accumulate patches<br/>{realm: 筑基}"]
        C2["Process A: Acquire lock"]
        C3["Process A: Reread disk"]
        C4["Process A: Merge patches"]
        C5["Process A: Write + Release"]
        
        D1["Process B: Accumulate patches<br/>{location: 天云宗}"]
        D2["Process B: Wait for lock"]
        D3["Process B: Reread disk (has realm)"]
        D4["Process B: Merge patches"]
        D5["Process B: Write + Release"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
        
        D1 --> D2
        C5 --> D3
        D3 --> D4
        D4 --> D5
        
        D5 --> SUCCESS["✅ SUCCESS<br/>Final state has BOTH<br/>realm AND location"]
    end
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:196-221]()

### Atomic Write Mechanisms

The system utilizes `security_utils.atomic_write_json` to ensure that partial writes do not corrupt state files. This utility writes to a temporary file first and then performs an atomic rename. Within `StateManager`, this is often combined with `FileLock` for multi-process safety.

```python
# From snapshot_manager.py
lock = FileLock(str(self._snapshot_lock_path(chapter)), timeout=10)
with lock:
    atomic_write_json(path, data, use_lock=False, backup=False)
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:321-322]()

---

## SQLStateManager Dual-Write Strategy (v5.1)

In v5.1, the StateManager performs **dual writes**: changes are written to both `state.json` (lightweight) and `index.db` (SQLite) atomically within the same lock.

### Dual-Write Architecture

```mermaid
graph TB
    subgraph "save_state() Critical Section"
        LOCK["File Lock Acquired"]
        REREAD["Reread state.json"]
        MERGE["Merge Pending Patches"]
        
        LOCK --> REREAD
        REREAD --> MERGE
        
        subgraph "Dual Write Phase"
            WRITE1["atomic_write_json()<br/>state.json"]
            WRITE2["_sync_to_sqlite()<br/>index.db"]
            
            MERGE --> WRITE1
            WRITE1 --> WRITE2
        end
        
        WRITE2 --> CLEAR["Clear Pending Queues"]
        CLEAR --> RELEASE["Release Lock"]
    end
    
    subgraph "state.json Content (v5.1)"
        JSON1["progress: {current_chapter, total_words}"]
        JSON2["protagonist_state: {realm, location snapshot}"]
        JSON3["strand_tracker: {rhythm metadata}"]
        JSON4["disambiguation_warnings: [last N warnings]"]
        JSON5["plot_threads: {active/foreshadowing}"]
        JSON6["chapter_meta: {hook/pattern/ending}"]
        
        JSON_SIZE["Total: &lt;5KB"]
    end
    
    subgraph "index.db Content (v5.1)"
        SQL1["entities: canonical_name, tier, current_json"]
        SQL2["aliases: one-to-many mappings"]
        SQL3["state_changes: full change history"]
        SQL4["relationships: entity connections"]
        SQL5["chapter_index: appearances metadata"]
        
        SQL_SIZE["Total: Unbounded (indexed)"]
    end
    
    WRITE1 --> JSON1 & JSON2 & JSON3 & JSON4 & JSON5 & JSON6
    WRITE2 --> SQL1 & SQL2 & SQL3 & SQL4 & SQL5
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:320-338](), [webnovel-writer/scripts/data_modules/state_manager.py:340-377]()

### _sync_to_sqlite() Implementation

The `_sync_to_sqlite()` method processes two distinct data sources:

1.  **Batch data from `process_chapter_result()`**: Collected in `_pending_sqlite_data`
2.  **Direct updates from `add_entity()`, `update_entity()`, etc.**: Stored in `_pending_entity_patches`

```mermaid
sequenceDiagram
    participant Save as "save_state()"
    participant Sync as "_sync_to_sqlite()"
    participant Batch as "_pending_sqlite_data"
    participant Patches as "_pending_entity_patches"
    participant SQL as "SQLStateManager"
    participant DB as "index.db"
    
    Save->>Sync: Call after atomic_write_json()
    
    Sync->>Batch: Process batch data (if chapter set)
    Batch->>SQL: process_chapter_entities(entities_appeared, entities_new, ...)
    SQL->>DB: Batch INSERT/UPDATE with mentions
    
    Note over Batch,DB: Track processed (entity_id, chapter) to avoid duplicates
    
    Sync->>Patches: Process direct updates
    Patches->>SQL: For each _EntityPatch:
    Note over SQL: If patch.base_entity: upsert_entity()
    Note over SQL: If patch.top_updates: update metadata
    Note over SQL: If patch.current_updates: update_entity_current()
    SQL->>DB: Atomic SQLite transactions
    
    Sync->>Patches: Process _pending_alias_entries
    Patches->>SQL: register_alias() for each
    
    Sync->>Patches: Process _pending_state_changes
    Patches->>SQL: record_state_change() for each
    
    Sync->>Patches: Process _pending_structured_relationships
    Patches->>SQL: upsert_relationship() for each
    
    Sync->>Sync: _clear_pending_sqlite_data()
    
    Note over Sync: Pending queues cleared by save_state() after return
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:340-377](), [webnovel-writer/scripts/data_modules/state_manager.py:379-526]()

---

## Entity Management Operations

### get_entity(): SQLite-First Read Pattern

Entity reads follow a **SQLite-first** strategy with fallback to in-memory state for backward compatibility:

```mermaid
graph TB
    START["get_entity(entity_id)"]
    
    START --> CHECK_SQL{"SQLStateManager<br/>available?"}
    
    CHECK_SQL -->|Yes| SQL_READ["Read from index.db<br/>via SQLStateManager._index_manager"]
    CHECK_SQL -->|No| MEM_READ["Read from _state['entities_v3']"]
    
    SQL_READ --> FOUND_SQL{"Entity found?"}
    FOUND_SQL -->|Yes| RETURN["Return entity dict"]
    FOUND_SQL -->|No| MEM_READ
    
    MEM_READ --> TYPE_CHECK{"entity_type<br/>provided?"}
    TYPE_CHECK -->|Yes| LOOKUP_TYPE["Lookup in entities_v3[entity_type]"]
    TYPE_CHECK -->|No| SCAN_ALL["Scan all entity types"]
    
    LOOKUP_TYPE --> RETURN
    SCAN_ALL --> RETURN
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:563-648]()

### update_entity(): Patch Accumulation

The `update_entity()` method demonstrates the pending patch system in action:

```python
def update_entity(self, entity_id: str, updates: Dict[str, Any], entity_type: str = None) -> bool:
    # Find entity type if not provided
    if not entity_type:
        entity_type = self.get_entity_type(entity_id)
    
    # Get or create patch
    patch = self._pending_entity_patches.get((entity_type, entity_id))
    if patch is None:
        patch = _EntityPatch(entity_type=entity_type, entity_id=entity_id)
        self._pending_entity_patches[(entity_type, entity_id)] = patch
    
    # Categorize updates
    for key, value in updates.items():
        if key in ["attributes", "current"] and isinstance(value, dict):
            # State updates go to current_updates
            patch.current_updates.update(value)
        else:
            # Metadata updates go to top_updates
            patch.top_updates[key] = value
```

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:703-745]()

---

## Summary

The StateManager's concurrency control mechanisms enable safe parallel processing through:

1.  **Pending patch queues**: Changes accumulate in memory without touching disk.
2.  **Lock-reread-merge-write pattern**: Prevents lost updates by re-reading latest state before merging.
3.  **Field-level merge strategies**: Different data types use appropriate merge semantics (max, sum, append, deduplicate).
4.  **Dual-write atomicity**: Both `state.json` and `index.db` are updated within the same lock.
5.  **SQLite-first reads**: Queries hit indexed database for performance.
6.  **Graceful degradation**: System works without SQLite (falls back to in-memory).

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py:1-1198]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/config.py
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



## Purpose and Scope

The Configuration System provides centralized, environment-aware settings management for all data modules in the webnovel-writer system. It implements a dataclass-based configuration pattern with automatic environment variable loading, singleton access, and hierarchical organization of settings across 15 distinct categories ranging from API credentials to narrative quality thresholds.

This page documents the `DataModulesConfig` class, environment variable loading, and configuration categories. For information about how the RAG system uses retrieval configurations, see RAG Hybrid Retrieval. For API client implementation details, see API Reference.

---

## Configuration Architecture

The configuration system follows a three-stage loading pattern: environment file parsing → environment variable population → dataclass instantiation with defaults.

### Configuration Data Flow
Title: "Configuration Initialization and Singleton Access"
```mermaid
graph TB
    subgraph "Stage 1: Environment File Loading"
        ENV_CWD[".env file<br/>(current working directory)"]
        ENV_GLOBAL["~/.claude/webnovel-writer/.env<br/>(global user config)"]
        FUNC["_load_dotenv()<br/>[config.py:51-65]"]
        
        ENV_CWD --> FUNC
        ENV_GLOBAL --> FUNC
        
        FUNC --> PARSE["Parse key=value pairs<br/>[config.py:34-46]"]
        PARSE --> OSENV["os.environ<br/>(only if not set)"]
    end
    
    subgraph "Stage 2: Environment Variables"
        OSENV --> E1["EMBED_BASE_URL"]
        OSENV --> E2["EMBED_MODEL"]
        OSENV --> E3["EMBED_API_KEY"]
        OSENV --> R1["RERANK_BASE_URL"]
        OSENV --> R2["RERANK_MODEL"]
        OSENV --> R3["RERANK_API_KEY"]
    end
    
    subgraph "Stage 3: DataModulesConfig Instantiation"
        DMC["DataModulesConfig<br/>[config.py:91-240]"]
        
        E1 --> F1["embed_base_url<br/>[config.py:147]"]
        E2 --> F2["embed_model<br/>[config.py:148]"]
        E3 --> F3["embed_api_key<br/>[config.py:149]"]
        R1 --> F4["rerank_base_url<br/>[config.py:154]"]
        R2 --> F5["rerank_model<br/>[config.py:155]"]
        R3 --> F6["rerank_api_key<br/>[config.py:156]"]
        
        F1 & F2 & F3 & F4 & F5 & F6 --> DMC
        
        DEFAULTS["Hardcoded defaults<br/>ModelScope/Jina"] --> DMC
    end
    
    subgraph "Stage 4: Global Singleton"
        DMC --> CACHE["_default_config<br/>[config.py:243]"]
        CACHE --> GETTER["get_config()<br/>[config.py:246-252]"]
        GETTER --> CONSUMERS["API clients<br/>StateManager<br/>RAGAdapter<br/>IndexManager"]
    end
```
Sources: [webnovel-writer/scripts/data_modules/config.py:1-252]()

---

## DataModulesConfig Class

The `DataModulesConfig` dataclass at [webnovel-writer/scripts/data_modules/config.py:91-240]() organizes 80+ configuration fields into 15 functional categories. All fields use `field(default_factory=...)` to enable lazy evaluation of environment variables.

### Configuration Categories Overview

| Category | Fields | Primary Consumer | Lines |
|----------|--------|------------------|-------|
| **Project Paths** | `project_root`, `webnovel_dir`, `state_file`, `index_db`, `chapters_dir`, `settings_dir`, `outline_dir`, `story_system_dir`, `story_system_chapters_dir`, `story_system_master_json`, `story_system_anti_patterns_json` | All modules | [webnovel-writer/scripts/data_modules/config.py:95-143]() |
| **Embedding API** | `embed_api_type`, `embed_base_url`, `embed_model`, `embed_api_key` | `EmbeddingAPIClient` | [webnovel-writer/scripts/data_modules/config.py:145-151]() |
| **Rerank API** | `rerank_api_type`, `rerank_base_url`, `rerank_model`, `rerank_api_key` | `RerankAPIClient` | [webnovel-writer/scripts/data_modules/config.py:153-159]() |
| **Concurrency** | `embed_concurrency`, `rerank_concurrency`, `embed_batch_size` | `api_client.py` | [webnovel-writer/scripts/data_modules/config.py:161-163]() |
| **Timeouts** | `cold_start_timeout`, `normal_timeout` | API clients (warmup detection) | [webnovel-writer/scripts/data_modules/config.py:165-167]() |
| **Retry Logic** | `api_max_retries`, `api_retry_delay` | Exponential backoff in API calls | [webnovel-writer/scripts/data_modules/config.py:169-171]() |
| **Retrieval (RAG)** | `vector_top_k`, `bm25_top_k`, `rerank_top_n`, `rrf_k`, `vector_full_scan_max_vectors`, `vector_prefilter_bm25_candidates`, `vector_prefilter_recent_candidates` | `RAGAdapter` | [webnovel-writer/scripts/data_modules/config.py:173-186]() |
| **Graph-RAG** | `graph_rag_enabled`, `graph_rag_expand_hops`, `graph_rag_max_expanded_entities`, `graph_rag_candidate_limit`, `graph_rag_boost_same_entity`, `graph_rag_boost_related_entity`, `graph_rag_boost_recency`, `relationship_graph_from_index_enabled` | `RAGAdapter` | [webnovel-writer/scripts/data_modules/config.py:188-197]() |
| **Entity Extraction** | `extraction_confidence_high`, `extraction_confidence_medium` | Data Agent disambiguation | [webnovel-writer/scripts/data_modules/config.py:199-201]() |
| **List Truncation** | `max_disambiguation_warnings`, `max_disambiguation_pending`, `max_state_changes` | StateManager, Context Agent | [webnovel-writer/scripts/data_modules/config.py:203-205]() |
| **Context Assembly** | `context_recent_summaries_window`, `context_recent_meta_window`, `context_alerts_slice`, `context_max_appearing_characters`, `context_max_urgent_foreshadowing`, `context_story_skeleton_interval`, `context_story_skeleton_max_samples`, `context_story_skeleton_snippet_chars`, `context_extra_section_budget`, `context_ranker_enabled`, `context_ranker_recency_weight`, `context_ranker_frequency_weight`, `context_ranker_hook_bonus`, `context_ranker_length_bonus_cap` | Context Agent | [webnovel-writer/scripts/data_modules/config.py:207-221]() |
| **Foreshadowing Urgency** | `foreshadowing_urgency_threshold_low`, `foreshadowing_urgency_threshold_medium`, `foreshadowing_urgency_threshold_high`, `foreshadowing_tier_weight_core`, `foreshadowing_tier_weight_important`, `foreshadowing_tier_weight_minor`, `foreshadowing_tier_weight_decorative` | Context Agent urgency calculation | [webnovel-writer/scripts/data_modules/config.py:223-230]() |
| **Strand Weave Pacing** | `strand_quest_max_consecutive`, `strand_fire_max_gap`, `strand_constellation_max_gap`, `strand_quest_ratio_min`, `strand_quest_ratio_max`, `strand_fire_ratio_min`, `strand_fire_ratio_max`, `strand_constellation_ratio_min`, `strand_constellation_ratio_max` | Pacing Checker | [webnovel-writer/scripts/data_modules/config.py:232-240]() |
| **Cool-Point Pacing** | `pacing_segment_size`, `pacing_words_per_point_excellent`, `pacing_words_per_point_good`, `pacing_words_per_point_acceptable` | High-point Checker | [webnovel-writer/scripts/data_modules/config.py:242-245]() |
| **Context Template Weights** | `context_template_weights_dynamic` | Context Agent | [webnovel-writer/scripts/data_modules/config.py:247]() |

Sources: [webnovel-writer/scripts/data_modules/config.py:91-240]()

---

## Environment Variable Loading

The system uses a three-tier priority for loading configuration variables:
1. **Process Environment Variables** (Highest priority)
2. **Project-specific `.env`** (In `PROJECT_ROOT`)
3. **User-level Global `.env`** (In `~/.claude/webnovel-writer/.env`)

The `_load_dotenv()` function at [webnovel-writer/scripts/data_modules/config.py:51-65]() implements the custom `.env` parser.

### Loading Logic
Title: "Environment Loading Priority and Search Order"
```mermaid
graph LR
    subgraph "Search Paths (Priority Order)"
        P1["Path.cwd() / .env<br/>(current directory)<br/>[config.py:59]"]
        P2["_get_user_claude_root() / webnovel-writer / .env<br/>(global user config)<br/>[config.py:62]"]
    end
    
    subgraph "Parsing Logic [config.py:34-46]"
        READ["Read line"]
        SKIP{"Skip?<br/>empty/comment/#"}
        PARSE["Split on '='"]
        CHECK{"Key in<br/>os.environ?"}
        SET["Set os.environ[key]"]
    end
    
    P1 --> FUNC_LOAD_DOTENV_FILE_CWD["_load_dotenv_file(P1, override=False)"]
    FUNC_LOAD_DOTENV_FILE_CWD --> P2
    P2 --> FUNC_LOAD_DOTENV_FILE_GLOBAL["_load_dotenv_file(P2, override=False)"]
    
    FUNC_LOAD_DOTENV_FILE_CWD & FUNC_LOAD_DOTENV_FILE_GLOBAL --> FILE_EXISTS{"File exists?<br/>[config.py:31]"}
    FILE_EXISTS -->|No| END["No .env loaded<br/>(use defaults)"]
    FILE_EXISTS -->|Yes| READ
    
    READ --> SKIP
    SKIP -->|Yes| READ
    SKIP -->|No| PARSE
    PARSE --> CHECK
    CHECK -->|No| SET
    CHECK -->|Yes| SKIP2["Skip (already set)"]
    SET --> READ
    SKIP2 --> READ
```
Sources: [webnovel-writer/scripts/data_modules/config.py:17-65]()

### Minimum Configuration Example
Recommended `.env` setup for individual book projects:
```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```
Sources: [webnovel-writer/scripts/data_modules/config.py:147-156]() (implied by default values)

---

## API Configuration and Fallbacks

The `EmbeddingAPIClient` and `RerankAPIClient` in `api_client.py` consume these configurations to build requests.

### API Client Behavior
- **Type Selection**: Supports `openai` (standard `/v1/embeddings`) and `modal` (custom endpoint) [webnovel-writer/scripts/data_modules/config.py:145, 153]() (implied by `embed_api_type` and `rerank_api_type`).
- **URL Construction**: If `embed_api_type == "openai"`, the client automatically appends `/v1/embeddings` if not present.
- **Authentication**: Injects `Authorization: Bearer {key}` if a key is provided.
- **RAG Fallback**: If `EMBED_API_KEY` is missing, semantic retrieval automatically falls back to BM25.

### Performance and Retry Logic
Title: "API Client Performance and Reliability Settings"
```mermaid
graph TB
    subgraph "Concurrency Control"
        EC["embed_concurrency: 64<br/>asyncio.Semaphore limit<br/>[config.py:161]"]
        RC["rerank_concurrency: 32<br/>asyncio.Semaphore limit<br/>[config.py:162]"]
        EB["embed_batch_size: 64<br/>Batch chunking size<br/>[config.py:163]"]
    end
    
    subgraph "Timeout Management"
        CST["cold_start_timeout: 300s<br/>First request (warmup)<br/>[config.py:165]"]
        NT["normal_timeout: 180s<br/>Subsequent requests<br/>[config.py:166]"]
        WARM["_warmed_up flag<br/>Tracks first success"]
    end
    
    subgraph "Retry Logic"
        MR["api_max_retries: 3<br/>Total attempts<br/>[config.py:169]"]
        BD["api_retry_delay: 1.0s<br/>Base delay (exponential backoff)<br/>[config.py:170]"]
        RETRYABLE["Retryable status:<br/>429, 500, 502, 503, 504"]
    end
    
    EC --> SEM1["EmbeddingAPIClient.sem"]
    RC --> SEM2["RerankAPIClient.sem"]
    
    CST --> TIMEOUT1["First embed call"]
    NT --> TIMEOUT2["After _warmed_up = True"]
    WARM --> TIMEOUT1
    WARM --> TIMEOUT2
    
    MR --> LOOP["for attempt in range(max_retries)"]
    RETRYABLE --> CHECK{"Status<br/>retryable?"}
    CHECK -->|Yes| SLEEP["await asyncio.sleep(delay)"]
```
Sources: [webnovel-writer/scripts/data_modules/config.py:161-171]()

---

## Project Path Resolution

The system dynamically resolves paths relative to the `PROJECT_ROOT`. This allows the same codebase to operate on multiple different novel projects by switching the root directory.

### Path Hierarchy
Title: "Dynamic Path Resolution from Project Root"
```mermaid
graph TB
    ROOT["project_root<br/>[config.py:95]"]
    
    ROOT --> WD["webnovel_dir<br/>.webnovel/<br/>[config.py:99]"]
    ROOT --> CH["chapters_dir<br/>正文/<br/>[config.py:117]"]
    ROOT --> SE["settings_dir<br/>设定集/<br/>[config.py:121]"]
    ROOT --> OU["outline_dir<br/>大纲/<br/>[config.py:125]"]
    ROOT --> SS["story_system_dir<br/>.story-system/<br/>[config.py:129]"]
    
    WD --> SF["state_file<br/>state.json<br/>[config.py:103]"]
    WD --> SCRATCH["scratchpad_file<br/>memory_scratchpad.json<br/>[config.py:107]"]
    WD --> IDB["index_db<br/>index.db<br/>[config.py:111]"]
    
    SS --> SSC["story_system_chapters_dir<br/>.story-system/chapters/<br/>[config.py:133]"]
    SS --> SSM["story_system_master_json<br/>MASTER_SETTING.json<br/>[config.py:137]"]
    SS --> SSAP["story_system_anti_patterns_json<br/>anti_patterns.json<br/>[config.py:141]"]
```
Sources: [webnovel-writer/scripts/data_modules/config.py:95-143]()

---

## Narrative Quality Thresholds

Configuration also defines the "Physics" of the narrative system, enforced by the various Checker agents.

### Pacing and Cool-Point Redlines
- **Strand Weave Pacing**: Enforces limits like `strand_quest_max_consecutive = 5` (主线连续不超过5章) [webnovel-writer/scripts/data_modules/config.py:232]().
- **Gap Constraints**: `strand_fire_max_gap = 10` (感情线断档不超过10章) [webnovel-writer/scripts/data_modules/config.py:233]().
- **Cool-Point Density**: Defines `pacing_words_per_point_good = 1500` as a quality benchmark [webnovel-writer/scripts/data_modules/config.py:244]().

### Entity Extraction Confidence
Used by the Data Agent to determine when to automatically update the database versus warning the user:
- **High Confidence (>0.8)**: Automatic update [webnovel-writer/scripts/data_modules/config.py:199]().
- **Medium Confidence (>0.5)**: Update with warning [webnovel-writer/scripts/data_modules/config.py:200]().
- **Low Confidence (<0.5)**: Manual intervention required.

Sources: [webnovel-writer/scripts/data_modules/config.py:199-200, 232-245]()

---

# Page: RAG Hybrid Retrieval

# RAG Hybrid Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/cli_args.py
- webnovel-writer/scripts/data_modules/memory/store.py
- webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/rag_adapter.py
- webnovel-writer/scripts/data_modules/sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_entity_linker_cli.py
- webnovel-writer/scripts/data_modules/tests/test_migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/tests/test_rag_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_relationship_graph.py
- webnovel-writer/scripts/data_modules/tests/test_sql_state_manager.py

</details>



## Purpose and Scope

This document details the RAG (Retrieval Augmented Generation) hybrid retrieval system used in `webnovel-writer` to semantically search historical scenes during chapter creation. The system combines vector similarity search with keyword matching, then refines results using cross-encoder reranking to achieve high precision recall of relevant narrative context.

The RAG architecture is a three-stage pipeline: **Vector Search + BM25 + Reranking**. It is designed to solve the "AI forgetting" problem in long-form fiction by providing the LLM with relevant historical context from thousands of previously written scenes.

**Scope of this document:**
- Three-stage retrieval pipeline (retrieve → fuse → rerank) implementation.
- `QueryRouter` modes (auto, vector, bm25, hybrid, graph_hybrid).
- Reciprocal Rank Fusion (RRF) algorithm and parent-child chunk indexing.
- Configuration, API client architecture (`EmbeddingAPIClient`, `RerankAPIClient`), and fallback behavior.

**Sources:** [docs/rag-and-config.md:1-8](), [webnovel-writer/scripts/data_modules/api_client.py:1-22]()

---

## Three-Stage Architecture

The RAG system follows a three-stage pipeline designed to balance recall (capturing all potentially relevant scenes) with precision (ranking the most relevant scenes highest).

### Data Flow Diagram

The following diagram illustrates how a natural language query moves through the system's code entities to produce final search results.

**System Data Flow: Query to Result**

```mermaid
graph TB
    subgraph Input["User Query"]
        Q["'萧炎在乌坦城的战斗'" ]
    end
    
    subgraph Stage1["Stage 1: Dual Retrieval"]
        direction LR
        subgraph VectorPath["Vector Path"]
            E_CLI["EmbeddingAPIClient.embed()<br/>api_client.py:118"]
            V_DB[("vectors.db<br/>vectors table")]
            V_TOP["Vector Top-K"]
        end
        
        subgraph BM25Path["BM25 Path"]
            BM25_M["BM25 Implementation<br/>(Keyword Search)"]
            B_TOP["BM25 Top-K"]
        end
    end
    
    subgraph Stage2["Stage 2: Fusion"]
        RRF["Reciprocal Rank Fusion (RRF)<br/>config.rrf_k=60"]
        MERGED["Merged Candidate List"]
    end
    
    subgraph Stage3["Stage 3: Reranking"]
        R_CLI["RerankAPIClient.rerank()<br/>api_client.py:302"]
        JINA["Jina/Cohere API"]
        FINAL["Top-N Final Results"]
    end
    
    Q --> E_CLI
    Q --> BM25_M
    E_CLI --> V_DB
    V_DB --> V_TOP
    BM25_M --> B_TOP
    V_TOP --> RRF
    B_TOP --> RRF
    RRF --> MERGED
    MERGED --> R_CLI
    R_CLI --> JINA
    JINA --> FINAL
```

**Sources:** [docs/rag-and-config.md:3-8](), [webnovel-writer/scripts/data_modules/api_client.py:118-124](), [webnovel-writer/scripts/data_modules/api_client.py:302-310]()

---

## QueryRouter and Retrieval Modes

The system utilizes a `QueryRouter` to determine the optimal retrieval strategy. While "auto" is the default, multiple modes are supported to handle different query intents.

| Mode | Description | Implementation Detail |
| :--- | :--- | :--- |
| `vector` | Dense embedding search only. | Uses `EmbeddingAPIClient` to fetch from `vectors.db`. |
| `bm25` | Keyword search only. | Fallback when `EMBED_API_KEY` is missing. |
| `hybrid` | Vector + BM25 + RRF. | The standard three-stage pipeline. |
| `graph_hybrid` | Entity Graph + Hybrid. | Combines `index.db` relationships with hybrid search. |
| `auto` | System-selected mode. | Typically defaults to `hybrid`. |

**Fallback Behavior:** If the `EMBED_API_KEY` is absent in the environment configuration, the system automatically falls back to `BM25` for retrieval to ensure the system remains functional. This is handled within the `RAGAdapter`'s `_update_degraded_mode` method, which checks for embedding client errors like authentication failures. [webnovel-writer/scripts/data_modules/rag_adapter.py:83-89]()

**Sources:** [docs/rag-and-config.md:3-8](), [docs/rag-and-config.md:33-35](), [webnovel-writer/scripts/data_modules/rag_adapter.py:83-89]()

---

## Parent-Child Chunk Indexing

To balance retrieval granularity with LLM context window limits, the system employs a parent-child indexing strategy within `vectors.db`.

1.  **Parent Chunks**: Large narrative units (e.g., a full scene or a 1000-word block). These provide the "big picture" context.
2.  **Child Chunks**: Smaller sub-segments (e.g., 200-300 words). These are what the vector search actually indexes for high-precision matching.
3.  **Retrieval Logic**: When a child chunk is matched with high similarity, the system can optionally retrieve the surrounding "Parent" context to ensure the AI understands the full scene.

**Vector Schema (`vectors.db`):**
The `vectors` table stores these chunks with the following key fields:
- `chunk_id`: Unique identifier for the chunk.
- `parent_chunk_id`: Links child chunks to their parent narrative unit.
- `chunk_type`: Identifies if the record is a parent or child.
- `embedding`: The 1536 or 1024-dimension vector.
- `chapter`: The chapter number the chunk belongs to.
- `scene_index`: The index of the scene within the chapter.
- `content`: The text content of the chunk.
- `source_file`: The original file path from which the chunk was extracted.
- `created_at`: Timestamp of creation.

The schema is versioned with `RAG_SCHEMA_VERSION` [webnovel-writer/scripts/data_modules/rag_adapter.py:39]() and includes migration logic to ensure compatibility [webnovel-writer/scripts/data_modules/rag_adapter.py:93-112]().

**Sources:** [webnovel-writer/references/entity-management-spec.md:24-35](), [docs/operations.md:27-32](), [webnovel-writer/scripts/data_modules/rag_adapter.py:39](), [webnovel-writer/scripts/data_modules/rag_adapter.py:41-50](), [webnovel-writer/scripts/data_modules/rag_adapter.py:93-112]()

---

## API Integration and Configuration

The RAG system relies on external APIs for embeddings and reranking. These are managed via `api_client.py`.

### Configuration (config.py)
The system supports OpenAI-compatible endpoints for both embedding and reranking.

```python
# Configuration Examples
embed_api_type = "openai" # or "modal"
embed_base_url = "https://api.openai.com/v1"
embed_model = "text-embedding-3-small"

rerank_api_type = "openai" # Jina/Cohere compatible
rerank_model = "jina-reranker-v2-base-multilingual"
```

**Sources:** [webnovel-writer/scripts/data_modules/api_client.py:12-22]()

### API Clients Implementation

The `EmbeddingAPIClient` and `RerankAPIClient` handle the heavy lifting of network communication.

**Embedding Flow (`EmbeddingAPIClient`):**
1.  **Batching**: Texts are sent in batches to the provider.
2.  **Preprocessing**: Empty strings are replaced with a single space to prevent API errors. [webnovel-writer/scripts/data_modules/api_client.py:123-124]()
3.  **Retry Mechanism**: Implements exponential backoff for status codes 429, 500, 502, 503, 504. [webnovel-writer/scripts/data_modules/api_client.py:161-165]()
4.  **Timeout**: Uses a `cold_start_timeout` (300s) for the first call and `normal_timeout` (180s) thereafter. [webnovel-writer/scripts/data_modules/api_client.py:126]()

**Reranking Flow (`RerankAPIClient`):**
1.  **Query-Doc Pairs**: Sends the original query along with all candidates from Stage 2.
2.  **Relevance Scoring**: The API returns a `relevance_score` for each document.
3.  **Top-N Selection**: The client sorts by score and returns the top results (defaulting to `config.rerank_top_n`).

**Sources:** [webnovel-writer/scripts/data_modules/api_client.py:41-117](), [webnovel-writer/scripts/data_modules/api_client.py:229-300]()

---

## Operations and Maintenance

### Indexing Chapters
To populate the RAG system, chapters must be indexed into `vectors.db`. This is done via the CLI.

```bash
# Index a specific chapter
python "scripts/webnovel.py" --project-root "${PROJECT_ROOT}" rag index-chapter --chapter 1

# Check RAG statistics
python "scripts/webnovel.py" --project-root "${PROJECT_ROOT}" rag stats
```

**Sources:** [webnovel-writer/scripts/data_modules/rag_adapter.py:700-701](), [webnovel-writer/scripts/data_modules/rag_adapter.py:703-704]()

### Environment Setup
The system loads `.env` files in a specific hierarchy to determine API keys and endpoints.

1.  **Process Env**: Highest priority.
2.  **Project `.env`**: Located at `${PROJECT_ROOT}/.env`.
3.  **Global `.env`**: Located at `~/.claude/webnovel-writer/.env`.

**Sources:** [docs/operations.md:89-92](), [docs/rag-and-config.md:15-19]()

### Code Entity Mapping: Retrieval Pipeline

The following diagram maps the logical retrieval steps to the specific Python classes and methods in the codebase.

```mermaid
classDiagram
    class QueryRouter {
        +route(query, mode)
    }
    class EmbeddingAPIClient {
        +embed(texts)
        -_build_payload(texts)
        -_parse_response(data)
    }
    class RerankAPIClient {
        +rerank(query, documents)
        -_build_payload(query, docs)
    }
    class RAGAdapter {
        +store_chunks(chunks)
        +vector_search(query)
        +bm25_search(query)
        +hybrid_search(query)
        +graph_hybrid_search(query)
        +search(query, mode)
    }
    
    QueryRouter --> RAGAdapter : determines search method
    RAGAdapter ..> EmbeddingAPIClient : uses for vector operations
    RAGAdapter ..> RerankAPIClient : uses for reranking
    RAGAdapter ..> IndexManager : uses for BM25 and graph data
    
    note for RAGAdapter "RAGAdapter orchestrates the retrieval process, calling EmbeddingAPIClient for vector embeddings, RerankAPIClient for reranking, and IndexManager for BM25 and graph-related data."
```

**Sources:** [webnovel-writer/scripts/data_modules/api_client.py:41-48](), [webnovel-writer/scripts/data_modules/api_client.py:229-236](), [docs/operations.md:89-92](), [webnovel-writer/scripts/data_modules/rag_adapter.py:70-76](), [webnovel-writer/scripts/data_modules/rag_adapter.py:300-301](), [webnovel-writer/scripts/data_modules/rag_adapter.py:320-321](), [webnovel-writer/scripts/data_modules/rag_adapter.py:340-341](), [webnovel-writer/scripts/data_modules/rag_adapter.py:360-361](), [webnovel-writer/scripts/data_modules/rag_adapter.py:380-381]()

---

# Page: Long-Term Memory System

# 3.6 Long-Term Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/memory/long-term-memory-architecture-v2.md
- webnovel-writer/scripts/data_modules/cli_args.py
- webnovel-writer/scripts/data_modules/genre_aliases.py
- webnovel-writer/scripts/data_modules/memory/store.py
- webnovel-writer/scripts/data_modules/memory/writer.py
- webnovel-writer/scripts/data_modules/memory_contract.py
- webnovel-writer/scripts/data_modules/memory_contract_adapter.py
- webnovel-writer/scripts/data_modules/rag_adapter.py
- webnovel-writer/scripts/data_modules/schemas.py
- webnovel-writer/scripts/data_modules/sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_memory_cli.py
- webnovel-writer/scripts/data_modules/tests/test_memory_contract.py
- webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_urgency_utils.py
- webnovel-writer/scripts/data_modules/urgency_utils.py
- webnovel-writer/scripts/memory_cli.py

</details>



This section documents the **Long-Term Memory System** introduced in the v6.x series of the webnovel-writer project. The system addresses the challenge of AI forgetting and hallucination by providing a robust, structured memory subsystem enabling persistent storage, retrieval, and reasoning over story elements.

We cover the core components including the **ScratchpadManager**, **MemoryOrchestrator**, **MemoryWriter**, the **MemoryItem schema**, and the **compactor**. The **memory_contract.py** defines the memory contract protocol (a type-safe interface), which the **MemoryContractAdapter** implements as a thin wrapper to existing modules, enabling a unified memory API. We also explain the seven memory categories, the multi-layer token budget allocation, and the bootstrap migration path from legacy structures.

---

## 3.6.1 Purpose and Scope

The long-term memory system's goal is to consolidate all relevant story state and world knowledge extracted or inferred during the writing process into a structured scratchpad that survives across multiple chapters and writing sessions. It enables:

- Persistent storage of diverse story data (characters, rules, timeline, open loops, etc.).
- Efficient querying and conflict detection.
- Incremental updates from chapter results.
- Preparation of rich memory context for AI agents writing or reviewing chapters.

This facilitates deeper story continuity and hallucination prevention by grounding generation with a consistent memory source.

---

## 3.6.2 Core Components Overview

### ScratchpadManager (`memory_scratchpad.json`)

- Manages persistent JSON storage of structured long-term memory, called the **scratchpad**.
- Organizes memory items into seven categories each backed by separate buckets (lists).
- Supports atomic load, save, query, conflict detection, and status updates on memory items.
- Implements optimistic concurrency control using file locks.
- Performs automatic **compaction** to prune stale or redundant items beyond a configurable threshold.

### MemoryItem Schema

- Defines a normalized data structure for a memory fact or event.
- Fields include `id`, `layer` (working/episodic/semantic), `category`, `subject`, `field`, `value`, `status`, and metadata.
- Implements consistent keys for de-duplication and conflict analysis.

### MemoryWriter

- Maps chapter commit results into memory items.
- Derives item IDs deterministically for consistency.
- Inserts or updates items in the scratchpad via `ScratchpadManager`.
- Handles diverse categories including character states, story facts, relationships, open loops, etc.
- Manages urgency propagation and conflict marking.
- Key class for writing story state deeply into memory after AI processing.

### MemoryOrchestrator

- Builds context memory packs by assembling scratchpad contents intelligently (segmenting by working/episodic/semantic layers).
- Tracks and manages token budgets for AI context window constraints.
- Supplies memory sections used by Context Agent and other AI functions.

### MemoryContract Protocol and Adapter

- `memory_contract.py` defines the protocol interface for memory operations (commit, load, query, etc.) as type-safe dataclasses and runtime-checked Protocol.
- `MemoryContractAdapter` implements this protocol as a thin adapter delegating to StateManager, IndexManager, MemoryWriter, ScratchpadManager, and MemoryOrchestrator.
- Provides a single façade for consumers to interact with memory abstractly, decoupling lower-level implementations.

---

## 3.6.3 Detailed Component Descriptions

### 3.6.3.1 `ScratchpadManager`

The `ScratchpadManager` is responsible for managing the persistent `memory_scratchpad.json`. Core features:

- **Data Structure**: Stored data conforms to the `ScratchpadData` dataclass, grouping `MemoryItem` instances into buckets mapped from the seven memory categories.

- **Concurrency and Atomicity**:
  - Uses `FileLock` to prevent concurrent writes.
  - Saves are atomic with backups on each write.
  - Supports conflict detection by inspecting keys for duplicates with status `"active"`.

- **API Highlights**:
  - `load()` to read the current scratchpad state.
  - `save()` to persist updates, with compactor enabled by default to maintain concise size.
  - `upsert_item()` inserts or updates a memory item, marking prior items with the same key as outdated if applicable.
  - `query()` allows filtered retrieval by category, subject, and status.
  - `mark_status()` to update the status (e.g., `"outdated"`, `"contradicted"`).
  - `stats()` provides memory usage metrics.

- **Compactor Integration**:
  - Upon saving, if items exceed a threshold (default 500), triggers the compactor to prune oldest or least urgent items.

This provides the fundamental reliable storage and indexed querying layer for memory items.

---

### 3.6.3.2 `MemoryItem` Schema

Memory items encapsulate discrete pieces of story memory as immutable facts or events. Each item has:

| Field          | Description                                                   |
|----------------|---------------------------------------------------------------|
| `id`           | Unique identifier computed by hashed key plus prefix          |
| `layer`        | One of `"working"`, `"episodic"`, or `"semantic"` (explained below) |
| `category`     | One of seven categories (see below)                           |
| `subject`      | Primary subject entity or domain                               |
| `field`        | Specific attribute or field within `subject`                  |
| `value`        | Content stored (string)                                       |
| `status`       | `"active"`, `"outdated"`, `"contradicted"`, or `"tentative"` |
| `source_chapter`| Chapter number when item was created                          |
| `evidence`     | List of trace strings showing provenance                       |
| `payload`      | Additional arbitrary JSON compatible metadata                 |
| `created_at`, `updated_at` | ISO timestamps                                       |

The deterministic `id` construction ensures consistent de-duplication and update tracking.

---

### 3.6.3.3 Seven Memory Categories

Memory items are grouped into the following **categories**, reflecting the kinds of narrative data stored:

| Category         | Description                                                  |
|------------------|--------------------------------------------------------------|
| `character_state`| Character attribute changes and current states               |
| `story_fact`     | General facts and chapter hooks                              |
| `world_rule`     | World-building rules and physics constraints                 |
| `timeline`       | Key timeline events with story progression details           |
| `open_loop`      | Unresolved mysteries, foreshadowing, and promises           |
| `reader_promise` | Reader-facing promises and expectations                      |
| `relationship`   | Relationships between entities, e.g., alliances or rivalries |

Items in these categories are stored in specific buckets internally for efficient operations.

---

### 3.6.3.4 Memory Layers and Budget Allocation

Memory is organized conceptually into three **layers** reflecting token budget management in AI context:

| Layer      | Description                                                | Budget Allocation Example              |
|------------|------------------------------------------------------------|--------------------------------------|
| Working    | High-relevance immediate context, often recent or ongoing | Smallest portion (e.g., 10-15% tokens) |
| Episodic   | Mid-term narrative elements linking current plot threads  | Moderate portion (e.g., 30-40%)       |
| Semantic   | Global world knowledge, facts, rules, open loops          | Largest portion (e.g., 40-60%)         |

The `MemoryOrchestrator` uses token budgets to select how many and which items from these layers to load into AI context packs. This ensures balance between specificity and generality, controlling context window size.

---

### 3.6.3.5 `MemoryWriter`

`MemoryWriter` converts chapter commit results (structured changes, entities, relationships, and extracted memory facts) into `MemoryItem` instances for the scratchpad:

- Uses deterministic hash-based ID creation combining category, subject, field, and chapter to avoid duplicate keys.
- Handles upsert with overwrite and outdated marking for prior facts.
- Supports categories:
  - **Character State**: per field state changes and first seen for entities.
  - **Story Fact**: chapter hooks and important facts.
  - **Relationships**: entity-to-entity relationship edges.
  - **World Rules, Timeline Events, Open Loops, Reader Promises**: from `memory_facts` deep extraction.
- Coerces open loop content and urgency values carefully to prevent crashes.
- Aggregates statistics on items added, updated, or marked outdated.
- Central module writing consistent memory updates post-chapter.

---

### 3.6.3.6 `MemoryOrchestrator`

The `MemoryOrchestrator` reads the scratchpad and intelligently assembles memory bundles for AI context:

- Builds segmented context **memory packs** by category and layer.
- Limits token count per layer according to configured budgets.
- Selects most relevant or recent items per category and layer.
- Adds additional context such as `working_memory` concept derived from reader promises or open loops.
- Supplies this package to the Context Agent to provide grounded, layered memory context for generation or review tasks.

---

### 3.6.3.7 `memory_contract.py` - Memory Contract Protocol

- Defines a **Python `Protocol`** called `MemoryContract` describing the API signature consumers depend on:
  - `commit_chapter(int, dict) -> CommitResult`
  - `load_context(int, int) -> ContextPack`
  - `query_entity(str) -> Optional[EntitySnapshot]`
  - `query_rules(str) -> List[Rule]`
  - `read_summary(int) -> str`
  - `get_open_loops(str) -> List[OpenLoop]`
  - `get_timeline(int, int) -> List[TimelineEvent]`
- Includes typed dataclasses for these return types.
- This abstraction decouples data consumers (agents, skills, etc.) from underlying memory implementations.

---

### 3.6.3.8 `MemoryContractAdapter`

- Implements `MemoryContract` as a **thin adapter** delegating to existing components:
  - `StateManager` for entity state and relationships.
  - `MemoryWriter` for memory item writing.
  - `ScratchpadManager` for querying memory items.
  - `MemoryOrchestrator` for loading memory packs.
- This adapter does not restructure storage but wraps disparate modules to unify memory access and mutation.
- Supports both legacy and new commit flows.
- Provides CLI access via `memory_cli.py` exposing commands like `load-context`, `query-entity`, `read-summary`, `get-open-loops`, etc.

---

## 3.6.4 Data Flow Diagram

```mermaid
flowchart TD
  A[Chapter Commit Result (dict)] --> B[MemoryWriter]
  B --> C[ScratchpadManager]
  C --> D[Long-Term Memory: memory_scratchpad.json]

  E[StateManager / IndexManager] --> F[MemoryContractAdapter]
  B --> F
  C --> F
  G[MemoryOrchestrator] --> F

  F -->|commit_chapter| B
  F -->|load_context| G
  F -->|query_entity| E
  F -->|query_rules| C
  F -->|read_summary|get_summary_file[Filesystem: summaries/chXXXX.md]
  F -->|get_open_loops|get_open_loops_bucket[Scratchpad open_loop bucket]
  F -->|get_timeline|get_timeline_bucket[Scratchpad timeline bucket]

  style A fill:#fff,stroke:#000,stroke-width:1px
  style B fill:#fff,stroke:#000,stroke-width:1px
  style C fill:#fff,stroke:#000,stroke-width:1px
  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:2px,stroke-dasharray: 5 5
  style G fill:#fff,stroke:#000,stroke-width:1px
  style get_summary_file fill:#fff,stroke:#000,stroke-width:1px
  style get_open_loops_bucket fill:#fff,stroke:#000,stroke-width:1px
  style get_timeline_bucket fill:#fff,stroke:#000,stroke-width:1px
```

This diagram shows how chapter results flow through the `MemoryWriter` into the `ScratchpadManager` stored JSON, and how the `MemoryContractAdapter` integrates various managers and the orchestrator to fulfill memory contract calls.

---

## 3.6.5 Seven Memory Categories and Buckets Mapping

The `ScratchpadManager` stores memory items partitioned by these categories and mapped to internal **buckets**:

| Category         | Bucket Name (attr in ScratchpadData) |
|------------------|-------------------------------------|
| `character_state`| `characters`                        |
| `story_fact`     | `facts`                            |
| `world_rule`     | `rules`                            |
| `timeline`       | `timeline_events`                  |
| `open_loop`      | `open_loops`                      |
| `reader_promise` | `reader_promises`                  |
| `relationship`   | `relationships`                   |

Each bucket holds a list of `MemoryItem` objects relevant to the category for efficient management.

---

## 3.6.6 Working / Episodic / Semantic Layer Allocation

Memory items are further classified by their `layer` field, affecting how they are allocated into the AI context token budget when loading context for generation:

- **Working Layer**:
  - Short-term, frequently updated facts or changes.
  - High relevance to immediate chapter.
  - Uses smallest portion of token budget.

- **Episodic Layer**:
  - Mid-term, story arc or plot thread information.
  - Links recent chapters or narrative arcs.

- **Semantic Layer**:
  - Long-term, global story facts, rules, and unresolved mysteries.
  - Largest budget allocation to support holistic story coherence.

The `MemoryOrchestrator` balances the total allowed token count by trimming items from each layer accordingly when building the memory pack to fit AI input limits.

---

## 3.6.7 Bootstrap Migration Path: `bootstrap_from_index`

Older projects or data from pre-v6 memory handling migrate via integration with `index.db` and other legacy structures:

- `MemoryContractAdapter` can ingest data from legacy `StateManager` and `IndexManager`.
- The `bootstrap_from_index()` function (part of orchestrator or adapter) migrates memory items extracted from SQLite `index.db` to the new `memory_scratchpad.json`.
- This allows incremental adoption of the long-term memory system without losing historical data.
- Ensures smooth upgrade path for existing projects.

---

## 3.6.8 Key Functions and Classes Summary

| Class / Function          | File & Lines               | Role Summary                                                      |
|--------------------------|----------------------------|------------------------------------------------------------------|
| `ScratchpadManager`      | `memory/store.py:34-185`   | Persistent memory storage, upsert, query, conflict detection     |
| `MemoryItem` schema      | `memory/schema.py:15-168`  | Immutable memory fact/event data structure                        |
| `MemoryWriter`           | `memory/writer.py:18-179`  | Maps chapter commit results to memory items                       |
| `MemoryOrchestrator`     | `memory/orchestrator.py:30-100` (not shown fully) | Assembles context memory packs with token budget control         |
| `MemoryContract` Protocol| `memory_contract.py:110-143`| Memory API interface expected by consumers                        |
| `MemoryContractAdapter`  | `memory_contract_adapter.py:31-157` | Thin adapter implementing MemoryContract, delegating to managers |
| `bootstrap_from_index()` | Part of adapter/orchestrator (not extracted) | Migrates legacy data to new scratchpad format                    |

---

## 3.6.9 Memory Contract CLI Interface

The memory subsystem exposes CLIs via `memory_cli.py` providing introspection and debugging commands for the memory content:

- `load-context --chapter N`: Load structured memory pack context for chapter N.
- `query-entity --id ENTITY_ID`: Return snapshot of a story entity.
- `query-rules [--domain DOMAIN]`: List world-building rules, optionally filtered.
- `read-summary --chapter N`: Return written chapter summary text.
- `get-open-loops [--status STATUS]`: List unresolved plot threads or foreshadowing.
- `get-timeline --from N --to M`: Return timeline events in chapter range.

This CLI binds into `MemoryContractAdapter` for consistent operation, allowing tooling, testing, and diagnostics.

---

## 3.6.10 Bridging Natural Language Space and Code Entity Space

### System Components and Code Entities Diagram

```mermaid
flowchart TD
  NL1["Scratchpad (长期记忆笔记)"] -->|Managed by| C1[ScratchpadManager<br/>(`memory/store.py`)]
  NL2["Memory Items (记忆项)"] -->|Schema in| C2[MemoryItem<br/>(`memory/schema.py`)]
  NL3["Chapter Commit Results (章节结果)"] -->|Converted by| C3[MemoryWriter<br/>(`memory/writer.py`)]
  NL4["Context Memory Pack (上下文记忆包)"] -->|Built by| C4[MemoryOrchestrator<br/>(`memory/orchestrator.py`)]
  NL5["Unified Memory API (记忆契约)"] -->|Protocol defined in| C5[MemoryContract Protocol<br/>(`memory_contract.py`)]
  NL5 -->|Adapter implemented in| C6[MemoryContractAdapter<br/>(`memory_contract_adapter.py`)]
  NL6["State & Index Managers"] -->|Delegate to| C6

  C6 --> C1
  C6 --> C3
  C6 --> C4
  C6 --> C5
```

---

## 3.6.11 Summary

The Long-Term Memory System in webnovel-writer provides a robust memory foundation for managing story state, world rules, character information, unresolved plot points, and timelines persistently. It formalizes the memory contract interface with type safety and supplies a unifying adapter to integrate legacy modules.

The memory layers and categories implement a thoughtful token budget allocation fit for AI prompt contexts, and the compactor ensures memory remains scalable.

This foundational subsystem supports subsequent agents and skills by providing reliable memory grounding that is critical for reducing AI hallucinations and improving story coherence across long-form content creation.

---

### Sources

- `scripts/data_modules/memory_contract_adapter.py:1-157`  
- `scripts/data_modules/memory_contract.py:1-143`  
- `scripts/data_modules/memory/writer.py:1-179`  
- `scripts/data_modules/memory/store.py:1-185`  
- `scripts/memory_cli.py:1-123`  
- `scripts/data_modules/tests/test_memory_contract_adapter.py:1-208`  
- `scripts/data_modules/tests/test_memory_contract.py:1-114`

---

# Page: Skills (User Commands)

# Skills (User Commands)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

This page documents the seven user-facing commands (skills) that form the primary interface to the `webnovel-writer` system. Skills are Claude Code commands invoked with the `/webnovel-*` prefix. They orchestrate the underlying agent layer and data modules to perform high-level operations like planning, writing, and auditing long-form fiction.

For detailed documentation of the chapter writing workflow, see [webnovel-write](#4.1). For information about the agents that skills invoke, see [Agents](#5). For the data structures that skills read and write, see [Data Management](#6).

**Sources:** [README.md:15-19](), [README.md:35-43]()

---

## Overview

The system provides seven skills organized into functional categories. These commands bridge the gap between Natural Language requests and the complex execution logic of the Python backend and AI agents.

| Skill | Category | Primary Function | Typical Usage Frequency |
|-------|----------|------------------|------------------------|
| `/webnovel-init` | Setup | Project initialization, genre selection | Once per project |
| `/webnovel-plan` | Planning | Volume/chapter outline creation | Once per volume |
| `/webnovel-write` | Production | Chapter generation with quality gates | Once per chapter |
| `/webnovel-review` | Quality | Post-production quality audit | As needed |
| `/webnovel-query` | Inspection | Runtime data lookup | As needed |
| `/webnovel-learn` | Memory | Reusable pattern extraction | As needed |
| `/webnovel-dashboard`| Visual | Read-only project visualization | As needed |
| `/webnovel-doctor` | Maintenance | Project health check | As needed |

**Sources:** [README.md:35-43](), [README.md:196-205]()

---

## Skill Architecture

### File System Structure

Skills are implemented as Claude Code skill definitions. Each skill is a self-contained subdirectory containing metadata and behavior prompts that define how Claude should use the available tools (Bash, Read, Grep).

```
webnovel-writer/
├── .claude-plugin/plugin.json # Plugin manifest
├── agents/                    # Agent prompt definitions
│   ├── context-agent.md
│   ├── data-agent.md
│   └── reviewer.md
└── skills/                    # Skill definitions
    ├── webnovel-init/SKILL.md
    ├── webnovel-plan/SKILL.md
    ├── webnovel-write/SKILL.md
    ├── webnovel-review/SKILL.md
    ├── webnovel-query/SKILL.md
    ├── webnovel-resume/SKILL.md
    ├── webnovel-learn/SKILL.md
    └── webnovel-dashboard/SKILL.md
```

**Sources:** [README.md:104-113](), [README.md:196-205](), [webnovel-writer/.claude-plugin/plugin.json:1-18]()

### Skill to System Architecture Mapping

The following diagram shows how skills map to the three-layer system architecture, associating system names with code entities.

```mermaid
graph TD
    subgraph "User Interface Layer (Skills)"
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        REVIEW["/webnovel-review"]
        QUERY["/webnovel-query"]
        LEARN["/webnovel-learn"]
        DASH["/webnovel-dashboard"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph "Agent Layer (Prompts)"
        CA[("context-agent.md")]
        REV[("reviewer.md")]
        DA[("data-agent.md")]
        DECON[("deconstruction-agent.md")]
    end
    
    subgraph "Python Execution Layer (Scripts)"
        WEBNOVEL_PY["webnovel.py (CLI Entry)"]
        SM["state_manager.py"]
        IM["index_manager.py"]
        RAG["rag_adapter.py"]
        PROJ_WRITER["projection_writer.py"]
        USER_REPORT["user_report.py"]
    end
    
    subgraph "Data Layer (Persistence)"
        STATE["state.json"]
        INDEX_DB["index.db (SQLite)"]
        VECTORS_DB["vectors.db (SQLite)"]
        MEMORY_JSON["project_memory.json"]
        STORY_SYSTEM["story-system/"]
        SUMMARIES["summaries/"]
        SCRATCHPAD["memory_scratchpad.json"]
    end
    
    INIT --> WEBNOVEL_PY
    PLAN --> WEBNOVEL_PY
    WRITE --> WEBNOVEL_PY
    REVIEW --> WEBNOVEL_PY
    QUERY --> WEBNOVEL_PY
    LEARN --> WEBNOVEL_PY
    DASH --> WEBNOVEL_PY
    DOCTOR --> WEBNOVEL_PY

    WEBNOVEL_PY -- "orchestrates" --> CA
    WEBNOVEL_PY -- "orchestrates" --> REV
    WEBNOVEL_PY -- "orchestrates" --> DA
    WEBNOVEL_PY -- "orchestrates" --> DECON

    WEBNOVEL_PY -- "calls" --> SM
    WEBNOVEL_PY -- "calls" --> IM
    WEBNOVEL_PY -- "calls" --> RAG
    WEBNOVEL_PY -- "calls" --> PROJ_WRITER
    WEBNOVEL_PY -- "calls" --> USER_REPORT

    SM -- "manages" --> STATE
    IM -- "manages" --> INDEX_DB
    RAG -- "manages" --> VECTORS_DB
    PROJ_WRITER -- "writes to" --> STATE
    PROJ_WRITER -- "writes to" --> INDEX_DB
    PROJ_WRITER -- "writes to" --> VECTORS_DB
    PROJ_WRITER -- "writes to" --> MEMORY_JSON
    PROJ_WRITER -- "writes to" --> SUMMARIES
    PROJ_WRITER -- "writes to" --> SCRATCHPAD
    
    INIT -- "creates" --> STORY_SYSTEM
    PLAN -- "updates" --> STORY_SYSTEM
    WRITE -- "commits to" --> STORY_SYSTEM
    
    QUERY -- "reads from" --> INDEX_DB
    QUERY -- "reads from" --> STATE
    DASH -- "reads from" --> INDEX_DB
    DASH -- "reads from" --> STATE
    DASH -- "reads from" --> MEMORY_JSON
```

**Diagram: Skill to System Architecture Mapping**

This diagram illustrates the flow from a user command (Skill) through the orchestration scripts and AI agents down to the persistence layer. `/webnovel-write` is the most complex, invoking the `webnovel.py` CLI which coordinates multiple agents and projection writers.

**Sources:** [README.md:48-60](), [README.md:150-163](), [README.md:208-213](), [webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py:51-60]()

---

## Command Interface Patterns

### Input Argument Patterns

Skills accept arguments following these patterns:

| Pattern | Example | Skills |
|---------|---------|--------|
| No arguments | `/webnovel-init`, `/webnovel-resume`, `/webnovel-dashboard` | init, resume, dashboard, doctor |
| Single integer | `/webnovel-write 1`, `/webnovel-plan 1` | write, plan |
| Range notation | `/webnovel-review 1-5` | review |
| Keyword/Tag | `/webnovel-query 萧炎`, `/webnovel-query 伏笔` | query |
| Natural Language | `/webnovel-learn "这个钩子设计有效"` | learn |

**Sources:** [README.md:198-205]()

### State Mutation Categories

```mermaid
graph LR
    subgraph "Read-Only (Safety)"
        QUERY["/webnovel-query"]
        DASH["/webnovel-dashboard"]
        DOCTOR["/webnovel-doctor"]
    end
    
    subgraph "Write-Active (Mutation)"
        INIT["/webnovel-init"]
        PLAN["/webnovel-plan"]
        WRITE["/webnovel-write"]
        LEARN["/webnovel-learn"]
        RESUME["/webnovel-resume"]
        REVIEW["/webnovel-review"]
    end
    
    subgraph "Code Entities (Persistence)"
        STATE["state.json"]
        INDEX["index.db"]
        VECTORS["vectors.db"]
        MEM["project_memory.json"]
        STORY_SYSTEM["story-system/"]
        SUMMARIES["summaries/"]
        SCRATCHPAD["memory_scratchpad.json"]
    end
    
    INIT --> STATE
    INIT --> STORY_SYSTEM
    PLAN --> STATE
    PLAN --> STORY_SYSTEM
    WRITE --> STATE
    WRITE --> INDEX
    WRITE --> VECTORS
    WRITE --> MEM
    WRITE --> STORY_SYSTEM
    WRITE --> SUMMARIES
    WRITE --> SCRATCHPAD
    LEARN --> MEM
    REVIEW --> INDEX
    REVIEW --> STATE
    
    QUERY -.reads.-> INDEX
    QUERY -.reads.-> STATE
    QUERY -.reads.-> MEM
    DASH -.reads.-> INDEX
    DASH -.reads.-> STATE
    DASH -.reads.-> MEM
    DOCTOR -.reads.-> INDEX
    DOCTOR -.reads.-> STATE
    DOCTOR -.reads.-> STORY_SYSTEM
    RESUME -.reads.-> STATE
    RESUME -.reads.-> STORY_SYSTEM
```

**Diagram: Skill State Mutation Patterns**

This diagram associates user commands with the specific files they mutate. `/webnovel-write` is the primary writer for the database files (`index.db`, `vectors.db`), while `/webnovel-dashboard` and `/webnovel-query` are primarily read-only to prevent accidental data corruption. `/webnovel-doctor` is also read-only.

**Sources:** [README.md:48-60](), [webnovel-writer/skills/webnovel-init/SKILL.md:10-14](), [webnovel-writer/skills/webnovel-plan/SKILL.md:10-14](), [webnovel-writer/skills/webnovel-write/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-review/SKILL.md:2-5]()

---

## Individual Skill Summaries

### /webnovel-init - Project Initialization
**Purpose:** Bootstraps a new project by creating the directory structure, genre templates, and initial state files. It involves a structured interactive process to collect core story information.
- **Key Files:** `.webnovel/state.json`, `设定集/`, `大纲/总纲.md`, `.story-system/MASTER_SETTING.json`.
- **Details:** For a comprehensive guide, see [Project Initialization](#2.2).
- **Sources:** [README.md:37](), [webnovel-writer/skills/webnovel-init/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-init/SKILL.md:13-14]()

### /webnovel-plan - Outlining
**Purpose:** Generates volume-level outlines, detailed chapter beats, and a timeline based on the overall master outline. It also integrates new settings discovered during planning back into the setting collection.
- **Example:** `/webnovel-plan 1` (Plans the first volume).
- **Details:** For a detailed explanation of the planning process, see [webnovel-plan](#4.2).
- **Sources:** [README.md:38](), [webnovel-writer/skills/webnovel-plan/SKILL.md:2-5]()

### /webnovel-write - Chapter Production
**Purpose:** The core workflow command for generating a chapter. It orchestrates context assembly, draft generation, a five-dimensional parallel review, polishing, data extraction, and Git backup. It supports different execution modes.
- **Modes:** Standard, `--fast`, `--minimal`.
- **Details:** For a complete breakdown of the chapter writing workflow, see [webnovel-write](#4.1).
- **Sources:** [README.md:39](), [webnovel-writer/skills/webnovel-write/SKILL.md:2-5](), [webnovel-writer/skills/webnovel-write/SKILL.md:15-20]()

### /webnovel-review - Quality Audit
**Purpose:** Evaluates the quality of completed chapters using a multi-dimensional review agent. This skill is distinct from the inline review gate within `/webnovel-write` and is used for historical analysis and generating quality trend reports.
- **Example:** `/webnovel-review 1-5` (Reviews chapters 1 through 5).
- **Details:** For more information on the review process and its outputs, see [webnovel-review](#4.3).
- **Sources:** [README.md:40](), [webnovel-writer/skills/webnovel-review/SKILL.md:2-5]()

### /webnovel-query - Knowledge Retrieval
**Purpose:** Provides a mechanism to query the system's knowledge base for entities, settings, foreshadowing, and overall system status. It supports different query levels and types.
- **Example:** `/webnovel-query 萧炎` (Queries information about the character Xiao Yan).
- **Details:** For a comprehensive guide on querying, see [webnovel-query](#4.4).
- **Sources:** [README.md:41]()

### /webnovel-resume - Failure Recovery
**Purpose:** A recovery skill designed to handle task interruptions and workflow breakpoints. It detects stalled tasks, analyzes recovery options, and can perform cleanup operations.
- **Details:** For an in-depth look at the recovery mechanisms, see [webnovel-resume](#4.5).
- **Sources:** [README.md:220-221]()

### /webnovel-learn and /webnovel-dashboard
**Purpose:** `/webnovel-learn` extracts reusable writing patterns and insights into `project_memory.json` for long-term memory. `/webnovel-dashboard` launches a read-only visualization panel that displays project status, entity graphs, outlines, and chapter progress.
- **Details:** For more information on memory extraction and the dashboard's capabilities, see [webnovel-learn and webnovel-dashboard](#4.6).
- **Sources:** [README.md:42-43]()

---

# Page: webnovel-write

# webnovel-write

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
- webnovel-writer/scripts/data_modules/webnovel.py
- webnovel-writer/scripts/review_pipeline.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

The `webnovel-write` skill orchestrates the complete chapter generation workflow using the v5.1 dual-agent architecture. It is the primary user interface for creating individual chapters (default 2000-2500 words) through a six-step sequential pipeline with mandatory quality gates and strict execution modes.

This page documents the workflow execution, quality checkpoints, and agent orchestration. For details on the underlying agents, see [Step 1: Context Agent](#4.1.1) and [Step 5: Data Agent Processing](#4.1.4). For the review system architecture, see [Step 3: Five-Dimensional Parallel Review](#4.1.2). For polish process internals, see [Step 4: Polish Process](#4.1.3).

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:1-15]()

---

## Workflow Architecture

### Execution Modes

The workflow supports three modes to balance quality and speed:

| Mode | Command | Steps Included |
| :--- | :--- | :--- |
| **Standard** | `/webnovel-write` | Step 1→2→3→4→5→6 |
| **Fast** | `/webnovel-write --fast` | Step 1→2→3(轻量)→4→5→6 |
| **Minimal** | `/webnovel-write --minimal` | Step 1→2→3(写 no-review artifact)→4(仅排版)→5→6 |

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:16-21]()

### Pipeline Entity Mapping

The following diagram bridges the logical workflow steps to the specific code entities and scripts responsible for execution.

```mermaid
graph TB
    subgraph "Natural Language Space (Workflow)"
        START["User: /webnovel-write"]
        PREFLIGHT["Preflight & Contract Refresh"]
        STEP1["Step 1: Context Agent (Context Assembly)"]
        STEP2["Step 2: Draft Chapter"]
        STEP3["Step 3: Review (5-Dimensional)"]
        STEP4["Step 4: Polish"]
        STEP5["Step 5: Data Agent (Extraction & Persistence)"]
        STEP6["Step 6: Git Backup"]
    end

    subgraph "Code Entity Space (Implementation)"
        WEBNOVEL_CLI["webnovel.py"]
        PREFLIGHT_CMD["webnovel.py preflight"]
        PLACEHOLDER_SCAN_CMD["webnovel.py placeholder-scan"]
        STORY_SYSTEM_CMD["webnovel.py story-system"]
        WRITE_GATE_CMD["webnovel.py write-gate"]
        CONTEXT_AGENT_CALL["Agent: webnovel-writer:context-agent"]
        CLAUDE_GENERATE["Claude Model (Drafting)"]
        REVIEWER_AGENT_CALL["Agent: webnovel-writer:reviewer"]
        REVIEW_PIPELINE_CMD["webnovel.py review-pipeline"]
        POLISH_LOGIC["Polish Logic (Internal)"]
        DATA_AGENT_CALL["Agent: webnovel-writer:data-agent"]
        CHAPTER_COMMIT_CMD["webnovel.py chapter-commit"]
        BACKUP_MANAGER_CMD["backup_manager.py"]
    end

    START --> PREFLIGHT
    PREFLIGHT --> PREFLIGHT_CMD
    PREFLIGHT --> PLACEHOLDER_SCAN_CMD
    PREFLIGHT --> STORY_SYSTEM_CMD
    PREFLIGHT --> WRITE_GATE_CMD

    PREFLIGHT --> STEP1
    STEP1 --> CONTEXT_AGENT_CALL

    CONTEXT_AGENT_CALL --> STEP2
    STEP2 --> CLAUDE_GENERATE

    CLAUDE_GENERATE --> STEP3
    STEP3 --> REVIEWER_AGENT_CALL
    REVIEWER_AGENT_CALL --> REVIEW_PIPELINE_CMD

    REVIEW_PIPELINE_CMD --> STEP4
    STEP4 --> POLISH_LOGIC

    POLISH_LOGIC --> STEP5
    STEP5 --> DATA_AGENT_CALL

    DATA_AGENT_CALL --> STEP6
    STEP6 --> CHAPTER_COMMIT_CMD
    STEP6 --> BACKUP_MANAGER_CMD

    style CONTEXT_AGENT_CALL stroke-dasharray: 5 5
    style REVIEWER_AGENT_CALL stroke-dasharray: 5 5
    style DATA_AGENT_CALL stroke-dasharray: 5 5
```

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:44-276](), [webnovel-writer/scripts/data_modules/webnovel.py:11-17]()

---

## Workflow Execution Steps

### Step 0: Preflight and Environment
Before writing, the system normalizes paths and validates the project structure using `webnovel.py`. This includes:
- Setting `WORKSPACE_ROOT`, `SCRIPTS_DIR`, and `SKILL_ROOT`.
- Running `webnovel.py preflight` to check environment and project health.
- Running `webnovel.py placeholder-scan` to identify any unresolved placeholders.
- Refreshing the story system contracts (`webnovel.py story-system`) based on the chapter goal and genre, ensuring `MASTER_SETTING.json`, `volume_{NNN}.json`, and `chapter_{NNN}.review.json` are present.
- Checking the `write-gate` for pre-conditions.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:44-79](), [webnovel-writer/scripts/data_modules/webnovel.py:171-215]()

### Step 1: Context Agent
Invokes the `context-agent` via the `Agent` tool to assemble a "Creation Execution Package" (写作任务书). This package is structured with strict priority:
1. Chapter hard constraints (`chapter_directive.goal`, `time_anchor`, etc.)
2. Core Beat Nodes (CBNs), Plot Points (CPNs), and Ending Nodes (CENs) from `must_cover_nodes`.
3. Forbidden zones (`forbidden_zones`).
4. Style guidance (reasoning, OOC warnings, anti_patterns).
5. Dynamic context (`dynamic_context`) for stylistic reference.
- **For details, see [Step 1: Context Agent](#4.1.1).**

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:82-115]()

### Step 2: Drafting
The main chapter text is drafted based solely on the writing task package from Step 1. It avoids loading external constraints (like `core-constraints`/`anti-ai-guide`) as these are internalized in the task package. The output is pure chapter text, without placeholders, focusing on structured nodes (CBNs, CPNs, CENs) if present.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:117-120]()

### Step 3: Five-Dimensional Parallel Review
A mandatory quality gate where the `reviewer` agent is invoked via the `Agent` tool. It performs a 5-dimensional review (High-point, Consistency, Pacing, OOC, Continuity) and returns a strict JSON schema. The main process then uses `webnovel.py review-pipeline` to process these results, generate a report, and save metrics to `index.db`.
- In `--fast` mode, only setting/timeline/continuity are checked.
- In `--minimal` mode, the reviewer is skipped, and a no-review artifact is generated for downstream steps.
- Blocking issues (`blocking=true`) must be fixed or user-overridden before proceeding to Step 4.
- **For details, see [Step 3: Five-Dimensional Parallel Review](#4.1.2).**

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:121-170](), [webnovel-writer/scripts/review_pipeline.py:172-181]()

### Step 4: Polish Process
This step refines the drafted chapter. It involves:
1. Fixing non-blocking issues identified in Step 3.
2. Adapting the writing style using `references/style-adapter.md`.
3. Typesetting based on `references/writing/typesetting.md`.
4. Performing a final Anti-AI check using `references/polish-guide.md`.
The process only modifies expression, not facts. In `--minimal` mode, only typesetting is performed.
- **For details, see [Step 4: Polish Process](#4.1.3).**

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:172-178]()

### Step 5: Data Agent Processing
The `data-agent` is invoked via the `Agent` tool to extract story facts from the polished chapter. It generates `fulfillment_result.json`, `disambiguation_result.json`, and `extraction_result.json`. These artifacts are then used by `webnovel.py chapter-commit` to update the project's state, index, and vector databases.
- **For details, see [Step 5: Data Agent Processing](#4.1.4).**

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:179-220]()

### Step 6: Git Backup
The final step involves committing the new chapter and its associated artifacts to Git. This includes:
- Committing the chapter file (`正文/第{NNNN}章-{title}.md`).
- Committing the review report (`审查报告/第{NNNN}章审查报告.md`).
- Committing the chapter summary (`.webnovel/summaries/ch{NNNN}.md`).
- Creating a Git tag `ch{NNNN}`.
This step also triggers a backup using `backup_manager.py`.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:221-276]()

---

## Data Flow and Persistence

The following diagram illustrates how data flows between the skill and the storage layer, highlighting the role of `webnovel.py` as a unified CLI entry point for various data modules.

```mermaid
graph TD
    subgraph "webnovel-write Skill"
        A[/"webnovel-write" Command/]
    end

    subgraph "Unified CLI (webnovel.py)"
        B[webnovel.py]
    end

    subgraph "Data Modules & Scripts"
        C1[extract_chapter_context.py]
        C2[story_system.py]
        C3[review_pipeline.py]
        C4[chapter_commit.py]
        C5[backup_manager.py]
        C6[index_manager.py]
        C7[state_manager.py]
        C8[rag_adapter.py]
    end

    subgraph "Storage Layer"
        D1[state.json]
        D2[index.db]
        D3[vectors.db]
        D4[正文/Chapter Files]
        D5[审查报告/Review Reports]
        D6[.webnovel/summaries/Summaries]
        D7[.webnovel/tmp/Artifacts]
        D8[.story-system/Contracts]
    end

    A --> B
    B -- "extract-context" --> C1
    B -- "story-system" --> C2
    B -- "review-pipeline" --> C3
    B -- "chapter-commit" --> C4
    B -- "backup" --> C5
    B -- "index/state/rag commands" --> C6 & C7 & C8

    C1 --> D7
    C2 --> D8
    C3 --> D7 & D5 & D2
    C4 --> D1 & D2 & D3 & D4 & D6
    C5 --> D4 & D5 & D6
    C6 --> D2
    C7 --> D1
    C8 --> D3
```

**Sources:** [webnovel-writer/scripts/data_modules/webnovel.py:11-17](), [webnovel-writer/scripts/data_modules/webnovel.py:75-92](), [webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py:123-131](), [webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py:171-179](), [webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py:218-226]()

---

## Reference Loading Strategy

The skill follows a tiered loading strategy to prevent context window saturation, triggered by specific steps or conditions:
- **Preflight/Contract Refresh**: Loads `MASTER_SETTING.json`, `volume_{NNN}.json`, `chapter_{NNN}.review.json` for hard constraints.
- **Step 1 (Context Agent)**: Loads outlines, state, entities, RAG retrieval results, and settings to build the Creation Execution Package.
- **Step 2 (Drafting)**: Internalizes `core-constraints` and `anti-ai-guide` into the task package.
- **Step 3 (Review)**: `review-schema.md` is always loaded. `cool-points-guide.md` or `strand-weave-pattern.md` are loaded if relevant to the review. `blocking-override-guidelines.md` is loaded if user arbitration is needed.
- **Step 4 (Polish)**: Sections of `polish-guide.md`, `typesetting.md`, and `style-adapter.md` are loaded.
- **CSV Retrieval (Step 2, as needed)**: `reference_search.py` is used to query specific tables (e.g., `命名规则`, `场景写法`, `写作技法`) based on chapter content (new characters, combat, dialogue, emotional descriptions, common tropes).

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:35-40](), [webnovel-writer/skills/webnovel-write/SKILL.md:61-62](), [webnovel-writer/skills/webnovel-write/SKILL.md:71-79](), [webnovel-writer/skills/webnovel-write/SKILL.md:94-95](), [webnovel-writer/skills/webnovel-write/SKILL.md:117-118](), [webnovel-writer/skills/webnovel-write/SKILL.md:172-173]()

---

## Sufficiency Gate

The `webnovel-write` skill enforces strict "hard rules" and a sufficiency gate throughout its execution:
- **No Skipping/Faking**: It is forbidden to skip steps, jump steps, or fake review outputs.
- **Agent Tool Usage**: Subagents (`context-agent`, `reviewer`, `data-agent`) must be called using the `Agent` tool; their outputs cannot be verbally substituted by the main process.
- **Single Review Round**: Review is run only once. Blocking issues are fixed locally or by user arbitration before proceeding.
- **Failure Recovery**: Only failed steps are re-run; no full rollback.
- **Reference Loading**: References are loaded on-demand per step.
- **Priority Chain**: User requirements > State machine hard thresholds > Project constraints (outline, settings, memory) > Skill workflow > Reference suggestions.
- **Context Sufficiency**: The `context-agent` must return a complete writing task package; otherwise, it returns a blocker.
- **Review Blocking**: If `blocking=true` issues are found, the process halts for user arbitration or targeted fixes.
- **Anti-AI Check**: If `anti_ai_force_check=fail`, the process cannot proceed to Step 5.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:23-34](), [webnovel-writer/skills/webnovel-write/SKILL.md:80-81](), [webnovel-writer/skills/webnovel-write/SKILL.md:96](), [webnovel-writer/skills/webnovel-write/SKILL.md:161-162](), [webnovel-writer/skills/webnovel-write/SKILL.md:176]()

---

## Child Pages

- [Step 1: Context Agent](#4.1.1) — Context assembly and the Context Contract v2.
- [Step 3: Five-Dimensional Parallel Review](#4.1.2) — Parallel subagents and the review quality gate.
- [Step 4: Polish Process](#4.1.3) — Issue fixing, AI trace detection, and naturalization.
- [Step 5: Data Agent Processing](#4.1.4) — Extraction, state synchronization, and RAG indexing.

---

# Page: Step 1: Context Agent

# Step 1: Context Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/references/index/reference-gap-register.md
- webnovel-writer/references/index/reference-loading-map.md
- webnovel-writer/scripts/data_modules/__init__.py
- webnovel-writer/scripts/data_modules/context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
- webnovel-writer/scripts/extract_chapter_context.py
- webnovel-writer/skills/webnovel-write/references/writing/combat-scenes.md
- webnovel-writer/skills/webnovel-write/references/writing/dialogue-writing.md
- webnovel-writer/skills/webnovel-write/references/writing/emotion-psychology.md
- webnovel-writer/skills/webnovel-write/references/writing/scene-description.md

</details>



## Purpose and Scope

The Context Agent is the first step in the `/webnovel-write` workflow and serves as the **READ-ONLY intelligence layer** in the v5.1 dual-agent architecture. Its primary goal is to assemble a "Creation Execution Package" — a comprehensive context pack containing all information needed to "start writing immediately" without further queries.

This agent enforces the "Anti-Hallucination Three Laws" by ensuring the Outline is Law and Settings are Physics. It implements **Context Contract v2**, providing a unified, rankable, and traceable schema for the Writer and Review agents.

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:127-128]()

---

## Architectural Position

The Context Agent sits at the beginning of the chapter writing pipeline. It aggregates data from the hybrid storage layer (SQLite + JSON) and the file system to produce a three-layered execution package.

**Diagram: Context Agent in the Dual-Agent Architecture**

```mermaid
graph TB
    subgraph "Step 1: Context Agent (READ-ONLY)"
        CM[ContextManager]
        EM[extract_chapter_context.py]
        CR[ContextRanker]
        PV[PrewriteValidator]
        WGB[WritingGuidanceBuilder]
        MO[MemoryOrchestrator]

        CM -- "calls" --> EM
        CM -- "uses" --> CR
        CM -- "uses" --> PV
        CM -- "uses" --> WGB
        CM -- "optionally uses" --> MO
    end

    subgraph "Data Sources (Read Operations)"
        OUTLINE["大纲/卷N/第N章.md<br/>Chapter outline"]
        STATE["state.json<br/>Protagonist/Progress"]
        INDEX["index.db<br/>Entities/Debt/Foreshadowing"]
        VECTORS["vectors.db<br/>Scene embeddings"]
        SETTINGS["设定集/*.md<br/>World/Power/Style"]
        SUMM[".webnovel/summaries/<br/>Chapter Summaries"]
        PREFS[".webnovel/preferences.json<br/>User Preferences"]
        PROJ_MEM[".webnovel/project_memory.json<br/>Project Memory"]
        STORY_CONTRACTS[".story-system/chapters/chapter_NNN.json<br/>Runtime Contracts"]
        REFERENCES["references/*.md, *.csv<br/>Genre Profiles, Writing Guides"]
        MEMORY_SCRATCHPAD[".webnovel/memory_scratchpad.json<br/>Working Memory"]

        EM --> OUTLINE
        EM --> STATE
        EM --> SUMM
        CM --> INDEX
        CM --> VECTORS
        CM --> SETTINGS
        CM --> PREFS
        CM --> PROJ_MEM
        CM --> STORY_CONTRACTS
        CM --> REFERENCES
        MO --> MEMORY_SCRATCHPAD
    end

    subgraph "Output: Creation Execution Package"
        PACK["Context Pack (JSON Payload)"]
    end

    CM --> PACK
    PACK --> WRITER["Step 2: Writer Agent"]
```

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:58-100](), [webnovel-writer/scripts/data_modules/context_manager.py:166-179](), [webnovel-writer/scripts/extract_chapter_context.py:1-11]()

---

## Context Contract v2 and Loading Levels

The system uses **Context Contract v2** to maintain stability and high hit rates for the LLM. It organizes information into prioritized sections. The `ContextManager` assembles the context pack, and the `ContextRanker` then ranks and filters the content based on predefined weights.

### Reference Loading Levels
The Context Agent loads information based on three levels of depth, though these are implicitly handled by the `ContextManager`'s various data loading methods rather than explicit L0/L1/L2 labels in the code:
*   **L0 (Core):** Essential chapter metadata, protagonist state, and the immediate previous chapter's hook. Handled by `_load_outline`, `_load_state`, `_load_recent_summaries`, `_load_recent_meta` [webnovel-writer/scripts/data_modules/context_manager.py:181-192]().
*   **L1 (Scene):** Appearing characters matched via `aliases` table and location-specific constraints. Handled by `_load_scene_context` which queries `IndexManager` [webnovel-writer/scripts/data_modules/context_manager.py:240-241]().
*   **L2 (RAG/Global):** Semantic retrieval from `vectors.db` and global settings from `设定集/`. Handled by `_load_rag_context`, `_load_genre_profile`, `_load_writing_guidance` [webnovel-writer/scripts/data_modules/context_manager.py:260-261]().

### Section Ranking Rules
To prevent context overflow, the agent uses a weighted ranker (`ContextRanker`) to sort content. The `_assemble_json_payload` method iterates through `SECTION_ORDER` [webnovel-writer/scripts/data_modules/context_manager.py:131]() and applies weights resolved by `_resolve_template_weights` [webnovel-writer/scripts/data_modules/context_manager.py:122]().
*   **`core.recent_summaries`**: Sorted by recency; bonuses for "hooks" or "conflict".
*   **`scene.appearing_characters`**: Sorted by frequency + recency; penalties for "pending invalid" states.
*   **`alerts`**: Prioritizes `critical/high` risks or disambiguation conflicts.

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:30-38](), [webnovel-writer/scripts/data_modules/context_manager.py:115-117](), [webnovel-writer/scripts/data_modules/context_manager.py:121-141]()

---

## Execution Flow

The `ContextManager` class orchestrates the context assembly process. The `build_context` method is the primary entry point [webnovel-writer/scripts/data_modules/context_manager.py:103-107]().

### Step 1: Initialize `ContextManager`
An instance of `ContextManager` is created, which in turn initializes `IndexManager` and `ContextRanker` [webnovel-writer/scripts/data_modules/context_manager.py:99-100]().

### Step 2: Build Raw Context Pack (`_build_pack`)
The `_build_pack` method gathers various pieces of information:
*   **State Loading:** Loads `state.json` [webnovel-writer/scripts/data_modules/context_manager.py:167]().
*   **Runtime Sources:** Loads runtime contracts from `.story-system/` [webnovel-writer/scripts/data_modules/context_manager.py:168]().
*   **Memory Orchestrator (Optional):** If `context_use_memory_orchestrator` is enabled, `MemoryOrchestrator.build_memory_pack` is called to retrieve working, episodic, and semantic memory items [webnovel-writer/scripts/data_modules/context_manager.py:171-177]().
*   **Core Context:** Includes chapter outline (`_load_outline`), protagonist snapshot, recent summaries, and recent chapter metadata (`_load_recent_meta`) [webnovel-writer/scripts/data_modules/context_manager.py:181-192]().
*   **Scene Context:** Loads appearing characters, locations, and items from `index.db` [webnovel-writer/scripts/data_modules/context_manager.py:240-241]().
*   **Global Context:** Loads project preferences, project memory, alerts, and foreshadowing debt [webnovel-writer/scripts/data_modules/context_manager.py:250-257]().
*   **RAG Context:** Triggers RAG retrieval based on chapter outline keywords [webnovel-writer/scripts/data_modules/context_manager.py:260-261]().
*   **Genre Profile:** Extracts genre-specific hints from `references/genre-profiles.md` [webnovel-writer/scripts/data_modules/context_manager.py:269-270]().
*   **Writing Guidance:** Builds guidance items and checklists using `WritingGuidanceBuilder` [webnovel-writer/scripts/data_modules/context_manager.py:278-280]().
*   **Plot Structure:** Loads chapter plot structure [webnovel-writer/scripts/data_modules/context_manager.py:288]().
*   **Story Contracts:** Includes `MASTER_SETTING`, `VOLUME_BRIEF`, `CHAPTER_BRIEF`, and `REVIEW_CONTRACT` [webnovel-writer/scripts/data_modules/context_manager.py:297-300]().
*   **Prewrite Validation:** Performs validation checks using `PrewriteValidator` [webnovel-writer/scripts/data_modules/context_manager.py:309]().

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:166-310]()

### Step 3: Rank Context Pack
The `ContextRanker` is invoked to rank and filter the assembled context based on configured weights [webnovel-writer/scripts/data_modules/context_manager.py:116](). This ensures that the most relevant information is prioritized and context windows are managed.

### Step 4: Assemble JSON Payload
The `_assemble_json_payload` method constructs the final output, applying template weights and ordering sections according to `SECTION_ORDER` [webnovel-writer/scripts/data_modules/context_manager.py:121-141](). It also sets the `context_contract_version` to "v3" [webnovel-writer/scripts/data_modules/context_manager.py:127]().

### Step 5: Logic Redline Validation
The `PrewriteValidator` performs checks such as `validate_chapter_outline_integrity`, `validate_foreshadowing_debt`, and `validate_entity_consistency` [webnovel-writer/scripts/data_modules/prewrite_validator.py:100-102](). These validations help identify potential inconsistencies or issues before generation.

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:309]()

---

## Creation Execution Package Schema

The final output is a single execution package, a JSON payload, structured by the `ContextManager`'s `SECTION_ORDER` [webnovel-writer/scripts/data_modules/context_manager.py:77-94]().

### 1. The Task Book (Conceptual)
While not a distinct "Task Book" object, the assembled context pack effectively serves this purpose, containing various sections that guide the Writer Agent. Key sections include:
*   `core`: Chapter outline, protagonist snapshot, recent summaries, recent meta.
*   `scene`: Appearing characters, locations, items.
*   `global`: Preferences, project memory, alerts, foreshadowing debt.
*   `reader_signal`: Reader-pull analysis.
*   `genre_profile`: Genre-specific writing strategies.
*   `writing_guidance`: Methodology guidance and writing checklists.
*   `plot_structure`: Detailed chapter plot structure.
*   `story_contract`: Master setting, volume brief, chapter brief, review contract.
*   `prewrite_validation`: Validation results and warnings.

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:181-310]()

### 2. Context Contract v2
This is the structured JSON metadata within the payload, including `meta` (with `context_contract_version: "v3"`), `sections`, `template`, and `weights`. It includes the `reader_signal` (review trends) and `genre_profile` (genre-specific strategies).

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:126-128]()

### 3. Step 2A Generation Prompt
The Context Agent's output is consumed by the Writer Agent to construct its generation prompt. The structured context pack provides all necessary elements like chapter beats (from `plot_structure`), immutable facts (from `story_contract` and `prewrite_validation`), and final checklist items (from `writing_guidance`).

**Sources:** [webnovel-writer/scripts/data_modules/context_manager.py:288](), [webnovel-writer/scripts/data_modules/context_manager.py:297-300](), [webnovel-writer/scripts/data_modules/context_manager.py:309]()

---

## Key Implementation Classes

### `ContextManager`
The central orchestrator in `webnovel-writer/scripts/data_modules/context_manager.py` [webnovel-writer/scripts/data_modules/context_manager.py:58](). It manages the connection to `index.db` via `IndexManager` [webnovel-writer/scripts/data_modules/context_manager.py:99]() and coordinates the loading of various data sources to build the context pack.

### `extract_chapter_context.py`
A utility script focused on extracting text-based context, particularly the chapter outline and summaries [webnovel-writer/scripts/extract_chapter_context.py:11](). It implements the `_build_rag_query` logic to trigger semantic search only when specific keywords (e.g., "关系", "恩怨", "冲突") are present in the outline [webnovel-writer/scripts/extract_chapter_context.py:39-54](), [webnovel-writer/scripts/extract_chapter_context.py:173-192]().

**Diagram: Context Retrieval Data Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        OUT["Chapter Outline (大纲/*.md)"]
        SET["Settings (设定集/*.md)"]
        PREFS["User Preferences (.webnovel/preferences.json)"]
        PROJ_MEM["Project Memory (.webnovel/project_memory.json)"]
        REFERENCES["Reference Docs (references/*.md, *.csv)"]
    end

    subgraph "Code Entity Space"
        CM["ContextManager<br/>(context_manager.py)"]
        EM["extract_chapter_context.py"]
        IM["IndexManager<br/>(index.db)"]
        RA["RAGAdapter<br/>(vectors.db)"]
        SM["StateManager<br/>(state.json)"]
        MO["MemoryOrchestrator<br/>(memory_scratchpad.json)"]
        WGB["WritingGuidanceBuilder"]
        PV["PrewriteValidator"]
        SR["StoryRuntimeSources<br/>(.story-system/*.json)"]
    end

    OUT -- "load_chapter_outline" --> EM
    EM -- "Outline Text" --> CM
    CM -- "Query Entities, Summaries" --> IM
    CM -- "Query State" --> SM
    CM -- "Query Memory (if enabled)" --> MO
    CM -- "Build Guidance" --> WGB
    CM -- "Validate Context" --> PV
    CM -- "Load Runtime Contracts" --> SR

    EM -- "Keywords for RAG" --> RA
    RA -- "Vector Search" --> VDB[("vectors.db")]
    RA -- "BM25/Rerank" --> IM

    SET -- "extract_genre_section" --> CM
    PREFS -- "load_preferences" --> CM
    PROJ_MEM -- "load_project_memory" --> CM
    REFERENCES -- "extract_markdown_refs" --> CM

    CM -- "Ranked & Filtered Context" --> PACK["Creation Execution Package<br/>(JSON Payload)"]
```

**Sources:** [webnovel-writer/scripts/extract_chapter_context.py:194-205](), [webnovel-writer/scripts/data_modules/context_manager.py:166-310](), [webnovel-writer/scripts/data_modules/__init__.py:88-90]()

---

# Page: Step 3: Five-Dimensional Parallel Review

# Step 3: Five-Dimensional Parallel Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/evals/evals.json
- webnovel-writer/agents/reviewer.md
- webnovel-writer/references/outlining/plot-signal-vs-spoiler.md
- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/review/blocking-override-guidelines.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-review/evals/evals.json
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



## Purpose and Scope

Step 3 implements a mandatory multi-dimensional quality assurance gate in the chapter writing workflow. After draft generation (Step 2) and before polishing (Step 4), this step executes parallel review agents that analyze different quality dimensions of the generated chapter. This step is a **critical quality gate** that cannot be bypassed—the system determines which agents to run based on routing signals, and their metrics must be persisted to the database before the workflow can proceed.

For information about the overall chapter writing workflow, see webnovel-write. For the polishing process that follows this step, see Step 4: Polish Process.

## Architectural Position

Step 3 sits between content generation and content refinement in the dual-agent architecture. It transitions the chapter from a raw draft into a "reviewed draft" accompanied by a structured `review_metrics` entry in `index.db`.

**Workflow Sequence Diagram**

```mermaid
sequenceDiagram
    participant User
    participant Writer as "webnovel-write skill"
    participant Router as "Review Gate Router"
    participant ReviewerAgent as "reviewer (Unified Review Agent)"
    participant ReviewSchema as "review_schema.py"
    participant DB as "index.db (SQLStateManager)"
    
    User->>Writer: "Generate Chapter N"
    Writer->>Writer: "Generate Draft"
    
    Note over Writer,ReviewerAgent: Step 3: Five-Dimensional Parallel Review
    Writer->>ReviewerAgent: "Call reviewer agent with chapter text"
    ReviewerAgent->>ReviewerAgent: "Performs 5-dimensional checks"
    ReviewerAgent-->>Writer: "JSON Report (ReviewResult object)"
    
    Writer->>ReviewSchema: "Parse raw JSON into ReviewResult"
    ReviewSchema->>ReviewSchema: "Calculate overall_score, dimension_scores"
    Writer->>DB: "save-review-metrics (webnovel.py index)"
    DB-->>Writer: "Success"
    
    Writer-->>User: "Summary Table & Quality Verdict"
```

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:1-24](), [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:86-90]()

## Review Gate Routing Logic

The system uses a dynamic routing mechanism to decide which checkers to run. This prevents "reviewer fatigue" on minor chapters while ensuring heavy scrutiny for climax chapters.

### Routing Modes
- **Standard/`--fast`**: Uses `auto` routing. It always runs 3 core checkers and adds conditional checkers if specific signals are detected [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:12-13]().
- **`--minimal`**: Runs only the 3 core checkers regardless of signals [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:13-14]().

### Checker Selection
The previous architecture used separate agents for each dimension. In v6, a unified `reviewer` agent performs all 5 core checks. Other specialized agents like `high-point-checker` and `ooc-checker` are now integrated into the `reviewer` agent's process or are called as sub-components.

| Category | Agent Name | Trigger Condition |
| :--- | :--- | :--- |
| **Core** | `reviewer` (Unified) | Always. Performs checks for `setting`, `timeline`, `continuity`, `character`, `logic` [webnovel-writer/agents/reviewer.md:13-15](). |
| **Conditional** | `reader-pull-checker` | Non-transition chapters, open hooks, or explicit user request [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:34-37]() |
| **Conditional** | `high-point-checker` | Climax chapters, battle scenes, or big reveals [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:38-40]() |
| **Conditional** | `pacing-checker` | Chapter count >= 10, rhythm imbalance detected, or explicit request [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:41-44]() |

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:10-45](), [webnovel-writer/agents/reviewer.md:13-15]()

## The Checker Output Schema

The unified `reviewer` agent outputs a JSON object adhering to the `ReviewResult` schema defined in `scripts/data_modules/review_schema.py` and documented in `references/review-schema.md`. This schema replaces the older `checker-output-schema.md` and no longer includes an `overall_score` directly from the agent. Instead, it focuses on a structured list of issues and explicit conclusions for each dimension.

### `ReviewIssue` Data Class
The `ReviewIssue` dataclass [webnovel-writer/scripts/data_modules/review_schema.py:53-61]() defines the structure for individual problems found by the reviewer.

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `severity` | `critical` / `high` / `medium` / `low` | ✅ | Severity of the issue. Valid values are defined in `VALID_SEVERITIES` [webnovel-writer/scripts/data_modules/review_schema.py:21](). |
| `category` | `continuity` / `setting` / `character` / `timeline` / `ai_flavor` / `logic` / `pacing` / `other` | ✅ | Classification of the issue. Valid values are defined in `VALID_CATEGORIES` [webnovel-writer/scripts/data_modules/review_schema.py:22-25](). |
| `location` | `string` | ✅ | Location of the issue (e.g., "第3段" or "具体引用"). |
| `description` | `string` | ✅ | Detailed description of the problem. |
| `evidence` | `string` | ❌ | Original text quote or data comparison that serves as proof. |
| `fix_hint` | `string` | ❌ | Suggestion for how to fix the issue. |
| `blocking` | `bool` | ❌ | Indicates if the issue blocks further progress. Defaults to `true` if `severity` is `critical` [webnovel-writer/scripts/data_modules/review_schema.py:68](). |

### `ReviewResult` Data Class
The `ReviewResult` dataclass [webnovel-writer/scripts/data_modules/review_schema.py:76-80]() encapsulates the entire review report for a chapter.

```json
{
  "chapter": 100,
  "issues": [
    {
      "severity": "critical",
      "category": "timeline",
      "location": "第3段",
      "description": "上章黄昏→本章晨光，无时间流逝交代",
      "evidence": "上章结尾：'夕阳西下'；本章开头：'晨光熹微'",
      "fix_hint": "增加时间过渡描写",
      "blocking": true
    },
    {
      "severity": "high",
      "category": "ai_flavor",
      "location": "第5段",
      "description": "连续使用'稳住心神'，AI痕迹重",
      "evidence": "'稳住心神'出现3次",
      "fix_hint": "替换为具体动作描写",
      "blocking": false
    }
  ],
  "issues_count": 2,
  "blocking_count": 1,
  "has_blocking": true,
  "dimension_results": [
    {"dimension": "setting", "conclusion": "pass"},
    {"dimension": "timeline", "conclusion": "发现1个问题：上章黄昏→本章晨光，无时间流逝交代"},
    {"dimension": "continuity", "conclusion": "pass"},
    {"dimension": "character", "conclusion": "pass"},
    {"dimension": "logic", "conclusion": "pass"}
  ],
  "summary": "2个问题：1个阻断，1个高优"
}
```
The `reviewer` agent is mandated to provide a conclusion for each of the five dimensions (`setting`, `timeline`, `continuity`, `character`, `logic`) in the `dimension_results` field, explicitly stating "pass" if no issues are found [webnovel-writer/agents/reviewer.md:68-73]().

The `parse_review_output` function [webnovel-writer/scripts/data_modules/review_schema.py:165-183]() is used to deserialize the raw JSON output from the agent into a `ReviewResult` object.

### Severity Levels
- `critical`: Must be fixed before proceeding to Step 4. `blocking` is automatically `true` [webnovel-writer/scripts/data_modules/review_schema.py:68]().
- `high`: High priority, should be fixed.
- `medium`: Suggested fix.
- `low`: Optional.

Sources: [webnovel-writer/references/review-schema.md:1-33](), [webnovel-writer/scripts/data_modules/review_schema.py:1-183]()

## Data Persistence: `review_metrics`

The system saves the aggregated review data into the `review_metrics` table in `index.db`. This is performed via the `webnovel.py index save-review-metrics` command [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:88-90](). The `ReviewResult.to_metrics_dict()` method [webnovel-writer/scripts/data_modules/review_schema.py:145-162]() converts the detailed `ReviewResult` into a format suitable for `index.db`.

### Database Schema (`index.db`)
The `review_metrics` table stores:
- `chapter`: The chapter number [webnovel-writer/scripts/data_modules/review_schema.py:149]().
- `start_chapter` / `end_chapter`: Integer range (typically the same as `chapter` for single-chapter reviews) [webnovel-writer/scripts/data_modules/review_schema.py:150-151]().
- `overall_score`: Float (0-100), derived from issue penalties [webnovel-writer/scripts/data_modules/review_schema.py:152]().
- `dimension_scores`: JSON dictionary of individual dimension scores (e.g., `{"setting": 90.0, "timeline": 65.0}`) [webnovel-writer/scripts/data_modules/review_schema.py:153]().
- `severity_counts`: JSON dictionary (e.g., `{"critical": 1, "high": 0, "medium": 0, "low": 0}`) [webnovel-writer/scripts/data_modules/review_schema.py:154]().
- `critical_issues`: List of descriptions for critical issues [webnovel-writer/scripts/data_modules/review_schema.py:155]().
- `report_file`: Path to the full review report [webnovel-writer/scripts/data_modules/review_schema.py:156]().
- `notes`: A single string containing a summary of issues, blocking status, and categories [webnovel-writer/scripts/data_modules/review_schema.py:157]().
- `issues_count`: Total number of issues [webnovel-writer/scripts/data_modules/review_schema.py:158]().
- `blocking_count`: Number of blocking issues [webnovel-writer/scripts/data_modules/review_schema.py:159]().
- `categories`: List of unique categories found in issues [webnovel-writer/scripts/data_modules/review_schema.py:160]().
- `timestamp`: ISO formatted timestamp of the review [webnovel-writer/scripts/data_modules/review_schema.py:161]().

The `overall_score` is calculated by applying penalties based on issue severity. For example, a `critical` issue incurs a 35.0 point penalty, `high` 15.0, `medium` 6.0, and `low` 2.0 [webnovel-writer/scripts/data_modules/review_schema.py:36-41](). This score is primarily for trend observation and sorting, not for gate decisions [webnovel-writer/references/review-schema.md:43]().

Sources: [webnovel-writer/skills/webnovel-write/references/step-3-review-gate.md:92-101](), [webnovel-writer/references/review-schema.md:34-55](), [webnovel-writer/scripts/data_modules/review_schema.py:145-162]()

## Key Review Agents

### Unified `reviewer` Agent
The `reviewer` agent [webnovel-writer/agents/reviewer.md:1-143]() is responsible for performing the five core review dimensions:
1.  **Setting Consistency**: Checks if character abilities match their current realm, location descriptions align with world-building, and item usage follows established rules [webnovel-writer/agents/reviewer.md:43-46]().
2.  **Timeline**: Verifies chapter time continuity, correct progression of countdowns/deadlines, and prevents characters from appearing in multiple locations simultaneously [webnovel-writer/agents/reviewer.md:48-51]().
3.  **Narrative Continuity**: Ensures previous chapter hooks are addressed, scene transitions are smooth, and emotional arcs are consistent [webnovel-writer/agents/reviewer.md:53-56]().
4.  **Character Consistency (OOC)**: Assesses dialogue style and behavior against established character traits and motivations, and checks if characters use information they shouldn't know [webnovel-writer/agents/reviewer.md:58-61]().
5.  **Logic**: Examines causal relationships, rational character motivations, and whether combat/conflict outcomes align with established power dynamics [webnovel-writer/agents/reviewer.md:63-66]().

The `reviewer` agent does not assign an overall score or provide general advice; it strictly identifies verifiable issues with evidence and suggests fixes [webnovel-writer/agents/reviewer.md:16-17](). It explicitly avoids evaluating writing quality or suggesting plot changes [webnovel-writer/agents/reviewer.md:76-79]().

### `append_ai_flavor_anti_patterns`
After the review, the `append_ai_flavor_anti_patterns` function [webnovel-writer/scripts/data_modules/review_schema.py:199-229]() processes `ai_flavor` issues. If an `ai_flavor` issue with `medium`, `high`, or `critical` severity is found, its `evidence` (or `description`) is extracted and added to the `.story-system/anti_patterns.json` file. This helps the system learn and avoid common AI-generated linguistic patterns in future drafts. Duplicates are automatically handled [webnovel-writer/scripts/data_modules/review_schema.py:210-213]().

Sources: [webnovel-writer/agents/reviewer.md:1-143](), [webnovel-writer/scripts/data_modules/review_schema.py:199-229]()

## Quality Gates (Blocking Issues)

The primary quality gate mechanism relies on the `blocking` field within `ReviewIssue` objects.
- If any issue has `blocking=true`, the workflow is halted. `critical` severity issues automatically set `blocking=true` [webnovel-writer/scripts/data_modules/review_schema.py:68]().
- The `has_blocking` property of `ReviewResult` [webnovel-writer/scripts/data_modules/review_schema.py:90]() indicates if any blocking issues exist.

Specific scenarios that are typically `blocking` and require user intervention are:
- **Setting Conflicts**: Discrepancies with established character abilities, world rules, or faction relationships [webnovel-writer/references/blocking-override-guidelines.md:24]().
- **Timeline Conflicts**: Inconsistencies in event order, time spans, or unexplained time jumps [webnovel-writer/references/blocking-override-guidelines.md:25]().
- **Factual Errors**: Revival of dead characters, reappearance of destroyed items [webnovel-writer/references/blocking-override-guidelines.md:26]().
- **Continuity Breaks**: Unexplained disconnections between the end of one chapter and the beginning of the next [webnovel-writer/references/blocking-override-guidelines.md:27]().

The system allows for overriding blocking issues in certain cases (e.g., pacing deviations, minor character style shifts, optional nodes not fully covered), but explicitly prohibits overriding issues related to core facts, settings, or timeline integrity [webnovel-writer/references/blocking-override-guidelines.md:29-34]().

Sources: [webnovel-writer/references/review-schema.md:28-33](), [webnovel-writer/references/blocking-override-guidelines.md:1-48](), [webnovel-writer/scripts/data_modules/review_schema.py:68](), [webnovel-writer/scripts/data_modules/review_schema.py:90]()

---

# Page: Step 4: Polish Process

# Step 4: Polish Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md
- webnovel-writer/skills/webnovel-write/references/polish-guide.md

</details>



## Purpose and Scope

Step 4 implements a mandatory five-stage polish pipeline that transforms reviewed chapter drafts into publication-ready text. This step executes **after** the five-dimensional parallel review (Step 3) and **before** data extraction (Step 5). The polish process enforces quality gates through automated detection, fixes critical narrative issues, and ensures output naturalness while respecting immutable narrative constraints ("redlines").

This process is governed by the `polish-guide.md` which defines the boundary between style transformation (Step 2B) and quality/issue fixing (Step 4).

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:1-18]()

---

## Sequential Sub-step Architecture

The polish process enforces a strict sequential order with mandatory checkpoints. Each sub-step must complete before the next can begin, and skipping any sub-step invalidates the entire workflow.

**Diagram: Polish Pipeline State Machine**

```mermaid
stateDiagram-v2
    [*] --> Step4_Start: "Review reports available"
    
    Step4_Start --> Sub40: "Begin polish"
    
    state Sub40 {
        [*] --> LoadPolishGuide: "Load polish-guide.md"
        LoadPolishGuide --> LoadAntiAIGuide: "Load anti-ai-guide.md"
        LoadAntiAIGuide --> [*]: "Guides loaded"
    }
    
    Sub40 --> Sub41: "✓ Guides loaded"
    
    state Sub41 {
        [*] --> ClassifyIssues: "Load issues from Step 3 JSON"
        ClassifyIssues --> FixCritical: "priority: critical"
        FixCritical --> FixHigh: "priority: high"
        FixHigh --> FixMedium: "priority: medium/low"
        FixMedium --> [*]: "Issues addressed"
    }
    
    Sub41 --> Sub42: "✓ Issues fixed"
    
    state Sub42 {
        [*] --> AntiAI_Check: "Execute 7-layer rules"
        AntiAI_Check --> HighRisk_WordCheck: "Grep 200+ word library"
        HighRisk_WordCheck --> SentencePattern_Check: "Check structure"
        SentencePattern_Check --> Rewrite: "Fail threshold"
        Rewrite --> AntiAI_Check: "Re-verify"
        SentencePattern_Check --> [*]: "anti_ai_force_check: pass"
    }
    
    Sub42 --> Sub43: "✓ AI traces pass"
    
    state Sub43 {
        [*] --> Naturalize: "Apply Hard/Soft rules"
        Naturalize --> CheckMetrics: "Verify pause/short-sentence ratios"
        CheckMetrics --> [*]: "Naturalization complete"
    }
    
    Sub43 --> Sub44: "✓ Naturalization checked"
    
    state Sub44 {
        [*] --> NoPoison_Check: "Execute No-Poison rules"
        NoPoison_Check --> Redline_Verify: "Check 4 Redlines"
        Redline_Verify --> [*]: "No violations"
    }
    
    Sub44 --> Sub45: "✓ Redlines valid"
    
    state Sub45 {
        [*] --> BuildChecklist: "Format final report"
        BuildChecklist --> [*]: "Output markdown table"
    }
    
    Sub45 --> Step5: "Proceed to Data Agent"
```

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:38-45]()

---

## 4.0: Loading Reference Guides

Sub-step 4.0 is a mandatory prerequisite that loads reference documents into the context.

### Required Files
The system reads the following via the Bash tool:
1. `skills/webnovel-write/references/polish-guide.md`: Master polish guidelines including the 200+ word Anti-AI library, No-Poison checks, and redline verification. [webnovel-writer/skills/webnovel-write/references/polish-guide.md]()
2. `skills/webnovel-write/references/anti-ai-guide.md`: Provides additional Anti-AI writing guidelines, common pitfalls, and quick checks. [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md]()

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:1-18](), [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:1-10]()

---

## 4.1: Review Issue Remediation

Sub-step 4.1 addresses issues identified in Step 3's review. Issues are prioritized by severity as defined in the `polish-guide.md`.

### Severity-Based Priority Queue
The `issues` input to the polish process is a JSON array, where each issue has a `severity` field [webnovel-writer/skills/webnovel-write/references/polish-guide.md:23-28](). The system processes these issues in a defined order: `critical` first, then `high`, then `medium`, and finally `low`.

| Severity | Processing Rule | Implementation |
|----------|-----------------|----------------|
| `critical` | **Must Fix** | Blocks workflow if unaddressed without deviation log. |
| `high` | **Priority Fix** | Must be addressed before lower tiers. |
| `medium` | **Conditional Fix** | Processed if there is sufficient context length and clear benefit. |
| `low` | **Optional Fix** | May be addressed if time and context allow. |

### Remediation Actions
The `polish-guide.md` specifies concrete actions for different issue categories:
- `OOC`: Restore character voice, risk preference, and decision boundaries.
- `POWER_CONFLICT`: Roll back abilities to legal realms or add "cost/path" logic.
- `TIMELINE_ISSUE`: Add temporal anchors to clarify time progression.
- `LOCATION_ERROR`: Add movement descriptions and spatial anchors.
- `PACING_IMBALANCE`: Insert missing events or remove redundant explanatory paragraphs.
- `CONTINUITY_BREAK`: Add transition sentences and anchoring actions.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:243-260]()

---

## 4.2: AI Trace Detection (Phase 1 Anti-AI)

Sub-step 4.2 implements a comprehensive 7-layer detection and rewrite algorithm to eliminate "AI-flavor" (mechanical/academic tone) from the generated text. This is a mandatory check, and failure (`anti_ai_force_check: fail`) requires re-entry into Step 4.

### The 7-Layer Rule System
The `polish-guide.md` details the rules, which are applied to the entire chapter, including dialogue and chapter boundaries.
1.  **High-Risk Words (Layer 1)**: Checks against a 200+ word library categorized into:
    *   Summary/Conclusion words (e.g., "综合", "总之", "由此可见") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:105-107]()
    *   Enumeration/Template words (e.g., "首先", "其次", "第一") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:109-112]()
    *   Academic/Formal words (e.g., "某种程度上", "本质上", "在于") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:114-116]()
    *   Logical Connectors (e.g., "因此", "然而", "与此同时") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:118-120]()
    *   Direct Emotion statements (e.g., "非常愤怒", "心中五味杂陈") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:122-124]()
    *   Action clichés (e.g., "皱起眉头", "深吸一口气", "缓缓开口") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:126-128]()
    *   Environmental clichés (e.g., "空气仿佛凝固", "夜色如墨") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:130-132]()
    *   Narrative Fillers (e.g., "事实上", "某种意义上", "一般来说") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:134-136]()
    *   Abstract/Vague words (e.g., "命运", "成长", "价值") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:138-140]()
    *   Mechanical Openings/Closings (e.g., "故事要从", "未完待续", "更大的阴谋正在酝酿") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:142-144]()
    *   Expression Templates (e.g., "眸中闪过", "嘴角微微上扬") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:146-148]()
    *   Generic Adverbs (e.g., "缓缓", "淡淡", "微微") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:152-154]()
    *   Internal Monologue clichés (e.g., "心中暗道", "心中一凛") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:157-159]()
    *   Transition/Progression Templates (e.g., "话虽如此", "然而下一刻") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:163-165]()
2.  **Sentence Patterns (Layer 2)**: Prohibits "首先/其次/最后" structures, continuous "Subject + Verb + Object" sentences, and list-style narration. Enforces sentence length variation. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:170-181]()
3.  **Adjective and Adverb Limits (Layer 3)**: Rewrites consecutive adjectives and limits high-frequency adverbs like "很/非常". Prioritizes "action + result + cost" over abstract evaluations. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:183-187]()
4.  **Four-Character Idiom/Cliché Limits (Layer 4)**: Limits density and ensures idioms serve a narrative function. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:189-193]()
5.  **Dialogue De-AI (Layer 5)**: Removes "manual-style" explanations, ensures dialogue has intent (probing, pressuring, evading), allows for natural interruptions and non-standard speech patterns. Limits generic "said tags". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:195-203]()
6.  **Paragraph Structure (Layer 6)**: Enforces a single-sentence paragraph ratio of 25-45% and suggests paragraph length (20-100 characters). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:205-209]()
7.  **Punctuation Rhythm (Layer 7)**: Limits consecutive ellipses/exclamation marks and suggests splitting long sentences with many commas. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:211-215]()

### Anti-AI Rewrite Algorithm
The system applies specific linguistic transformations to address detected AI traces:
-   **Abstract Emotion** → `Physiological Reaction + Current Intent + Next Action` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:218]()
-   **Conclusion Sentence** → `Fact Details + Cost/Risk + Decision` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:219]()
-   **Continuous Explanations** (>=3 sentences) → Mix of dialogue, action, and rhetorical questions [webnovel-writer/skills/webnovel-write/references/polish-guide.md:220]()
-   **Continuous Homogeneous Sentences** (>=3) → Break with short sentences or action anchors [webnovel-writer/skills/webnovel-write/references/polish-guide.md:221]()
-   **Dialogue Explaining Background** → Transform into "confrontational dialogue with intent" [webnovel-writer/skills/webnovel-write/references/polish-guide.md:222]()
-   **Emotion Tags** (e.g., "他感到X") → Physiological reaction + micro-action + environmental mapping (e.g., "他的手在发抖，茶水洒了半桌") [webnovel-writer/skills/webnovel-write/references/polish-guide.md:223]()
-   **Instant Emotion Switching** → Add transitions (lingering feelings, hesitation) [webnovel-writer/skills/webnovel-write/references/polish-guide.md:224]()
-   **Generic Reactions** → Customize reactions based on character personality [webnovel-writer/skills/webnovel-write/references/polish-guide.md:225]()

The `anti-ai-guide.md` further reinforces these principles by highlighting common AI pitfalls and providing a "quick check" list for authors. For example, it advises against "every paragraph completes a closed loop" and "using adverbs to modify everything" [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:11-23]().

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:47-234](), [webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md:1-75]()

---

## 4.3: Naturalization and Style Adaptation

Sub-step 4.3 applies "Hard" and "Soft" rules to ensure the text fits the webnovel medium, integrating with the `style-adapter` linguistic transformation. This step aims to enhance readability and engagement for the target audience.

### Hard Rules (Mandatory)
These rules must be satisfied for the chapter to pass:
1.  The chapter must contain at least one clear "Progress Point" (information, action, relationship, or situation advancement). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:264]()
2.  Key dialogues must have discernible intent (e.g., probing, pressuring, evading, inducing). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:265]()
3.  Abstract judgment sentences must be converted into expressions of "action/reaction/cost". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:266]()

### Soft Rules (Recommended)
These are best practices for webnovel pacing and engagement:
1.  The chapter opening should introduce conflict, risk, or strong emotion within the first 200-400 characters. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:269]()
2.  The middle section of the chapter should have rhythmic pulses (e.g., a peak every 800-1400 characters, or at least one in shorter chapters). [webnovel-writer/skills/webnovel-write/references/polish-guide.md:270]()
3.  The latter part or end of the chapter should leave an unresolved issue or an anchor for future expectations. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:271]()

### Style Rules (Context-Dependent)
These rules are applied based on the chapter's type and narrative needs:
1.  Avoid continuous large paragraphs of pure explanation; prioritize alternating "information + action/reaction". [webnovel-writer/skills/webnovel-write/references/polish-guide.md:274]()
2.  Allow for a gentle conclusion, but avoid abrupt endings. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:275]()

### Naturalization Metrics
The `polish-guide.md` provides quantitative targets for naturalization:

| Metric | Undesirable | Target |
|--------|-------------|--------|
| Pause Words (e.g., "嗯", "这个") | < 0.5 times/500 chars | 1-2 times/500 chars |
| Uncertain Expressions | 0 times | >= 2 times/chapter |
| Short Sentence Ratio | < 20% | 30-50% |
| Colloquialisms | 0 times/1000 chars | >= 2 times/1000 chars |

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:70-81](), [webnovel-writer/skills/webnovel-write/references/polish-guide.md:262-278]()

---

## 4.4: No-Poison Check and Redline Verification

Sub-step 4.4 performs two critical checks: the "No-Poison" check to avoid common webnovel pitfalls and "Redline Verification" to ensure core narrative integrity.

### No-Poison (毒点规避) Check
This check identifies and addresses common "poison points" that can alienate webnovel readers. If any poison point is hit, the system must add at least two of "motivation/resistance/cost" to justify the narrative choice.
1.  **Lowered IQ for Plot (降智推进)**: Characters ignore common sense solely to advance the plot.
2.  **Forced Misunderstanding (强行误会)**: Misunderstandings that could be resolved with a simple explanation are prolonged.
3.  **Saintly Behavior Without Cost (圣母无代价)**: Unconditional forgiveness of high-risk individuals without consequences.
4.  **Tool-like Side Characters (工具人配角)**: Side characters appear only at functional plot points without independent motivations.
5.  **Double Standards (双标裁决)**: Inconsistent evaluation standards for similar actions without narrative explanation.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:280-287]()

### Redline Verification
This step enforces the "Polish Redlines" to prevent the AI from hallucinating changes to the core narrative during the cleanup process. These are immutable constraints:
1.  **No Plot Changes**: "Outline is Law" (大纲即法律). The core plot structure and events from the outline cannot be altered.
2.  **No Setting Changes**: "Setting is Physics" (设定即物理). Established world rules, magic systems, and physical laws must remain consistent.
3.  **No Deletion of Foreshadowing**: Critical setups, hints, and future plot points must be preserved.
4.  **No Relationship Base-line Shifts**: Core character dynamics, established relationships, and personality traits are immutable.

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:290-293]()

---

## 4.5: Output and Checklist

The polish process concludes with a mandatory checklist and report generation. If `anti_ai_force_check` or `poison_check` is `fail`, the workflow is blocked from proceeding to Step 5, requiring further iteration within Step 4.

### Output Contract
The system must output a `[润色报告]` (Polish Report) containing:
-   Counts of fixed issues (Critical/High/Medium).
-   `anti_ai_force_check: pass/fail` [webnovel-writer/skills/webnovel-write/references/polish-guide.md:85]()
-   `poison_check: pass/fail` (derived from the No-Poison check).
-   **Deviation Records**: Documenting any high-risk expressions or narrative choices retained for plot necessity, including their location, reason, and cost. [webnovel-writer/skills/webnovel-write/references/polish-guide.md:87]()

**Sources:** [webnovel-writer/skills/webnovel-write/references/polish-guide.md:83-87](), [webnovel-writer/skills/webnovel-write/references/polish-guide.md:235-240]()

---

# Page: Step 5: Data Agent Processing

# Step 5: Data Agent Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/scripts/chapter_commit.py
- webnovel-writer/scripts/data_modules/chapter_commit_service.py
- webnovel-writer/scripts/data_modules/story_contracts.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py

</details>



## Purpose and Scope

Step 5 is the **data chain processing phase** of the chapter writing workflow, executed after the chapter has been polished and quality-checked. The Data Agent (数据链工程师) is responsible for extracting structured information from the completed chapter text and writing it to the project's data layer, enabling future chapters to query this information via the Context Agent.

This page documents the Data Agent's invocation, processing pipeline, disambiguation strategy, and storage operations. It also covers the observability timing system and the minimal rollback strategy.

**Key Characteristics**:
- **Write-only agent**: The Data Agent only writes to storage; it never reads for context assembly [webnovel-writer/agents/data-agent.md:24-25]().
- **AI-driven extraction**: Uses LLM capabilities to extract entities semantically, replacing regex matching with confidence-controlled quality [webnovel-writer/agents/data-agent.md:30-31]().
- **Observability**: Records per-step execution time to `data_agent_timing.jsonl` [webnovel-writer/agents/data-agent.md:119-120]() (though the file is not explicitly named in the provided `data-agent.md` content, the concept of timing is present).
- **v5.1 SQLite-first**: Writes structured data to `index.db`, keeping `state.json` minimal [webnovel-writer/agents/data-agent.md:28-29]().

Sources: [webnovel-writer/agents/data-agent.md:1-31]()

---

## Invocation from Workflow

The Data Agent is invoked after Step 4 (Polish Process) completes successfully. It requires a valid `chapter_file` and the `review_score` from the previous review gate.

### Invocation Parameters

```json
{
  "chapter": 100,
  "chapter_file": "正文/第0100章-标题.md",
  "project_root": "D:/wk/斗破苍穹"
}
```

**Required Parameters**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `chapter` | int | Chapter number for indexing [webnovel-writer/agents/data-agent.md:59-59](). |
| `chapter_file` | string | Actual chapter file path [webnovel-writer/agents/data-agent.md:59-59](). |
| `project_root` | string | Absolute path to project directory [webnovel-writer/agents/data-agent.md:59-59](). |

The `review_score` is not directly passed to the Data Agent as an input parameter in `data-agent.md` but is a condition for style extraction in the overall workflow.

Sources: [webnovel-writer/agents/data-agent.md:57-60]()

---

## Processing Pipeline Overview

The Data Agent executes a sequence of steps (A-D) to transform unstructured text into structured data. The overall process is described in `data-agent.md` as "流程" (Flow).

### Pipeline Execution Flow

```mermaid
graph TD
    Input["Chapter File<br/>(Markdown)"]
    
    StepA["A 加载<br/>(Load Chapter Text, Entity Index, Aliases)"]
    StepB["B 提取与消歧<br/>(Extraction & Disambiguation)"]
    StepC["C 生成 artifacts<br/>(Generate JSON Artifacts to .webnovel/tmp/)"]
    StepD["D 摘要与场景切片<br/>(Summarize & Scene Chunking)"]
    
    Input --> StepA
    StepA --> StepB
    StepB --> StepC
    StepC --> StepD
```

The `chapter-commit` process, which is distinct from the Data Agent's direct execution, then takes these artifacts and applies projections to various stores. The Data Agent itself does not directly write to `state.json`, `index.db`, `summaries`, `memory`, or `vectors`. Instead, it generates temporary artifacts that the `chapter-commit` service consumes.

Sources: [webnovel-writer/agents/data-agent.md:28-36](), [webnovel-writer/agents/data-agent.md:63-67]()

---

## Entity Extraction and Disambiguation

The Data Agent performs semantic extraction of entities and resolves mentions using a confidence-based strategy. This is part of "B 提取与消歧" (Extraction & Disambiguation) [webnovel-writer/agents/data-agent.md:30-31]().

### Confidence Tiers

| Range | Action | Write to Artifact? | Log Warning? |
|-------|--------|--------------------|--------------|
| **> 0.8** | Auto-adopt | ✅ Yes | ❌ No |
| **0.5 - 0.8** | Adopt with warning | ✅ Yes | ⚠️ Yes |
| **< 0.5** | Pending manual review | ❌ No | ⚠️ Yes |

Sources: [webnovel-writer/agents/data-agent.md:30-31]()

### Data Flow: Extraction to Artifacts

The Data Agent uses tools like `index get-core-entities`, `index recent-appearances`, `index get-aliases`, and `index get-by-alias` to aid in extraction and disambiguation [webnovel-writer/agents/data-agent.md:16-21](). However, it explicitly states that it does not directly write to `state/index/summaries/memory/vectors/projection` [webnovel-writer/agents/data-agent.md:64-65](). Instead, it generates three JSON artifacts in `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32-32]().

```mermaid
graph LR
    Agent["Data Agent"]
    
    subgraph "Tools"
        GetCoreEntities["index get-core-entities"]
        RecentAppearances["index recent-appearances"]
        GetAliases["index get-aliases"]
        GetByAlias["index get-by-alias"]
    end
    
    ArtifactsDir[".webnovel/tmp/"]
    
    Agent -- "A 加载" --> GetCoreEntities
    Agent -- "A 加载" --> RecentAppearances
    Agent -- "A 加载" --> GetAliases
    Agent -- "A 加载" --> GetByAlias
    
    Agent -- "B 提取与消歧" --> ArtifactsDir
    Agent -- "C 生成 artifacts" --> ArtifactsDir
    Agent -- "D 摘要与场景切片" --> ArtifactsDir
    
    ArtifactsDir -- "Consumed by chapter-commit" --> ChapterCommitService["ChapterCommitService"]
```

The `ChapterCommitService` then validates these artifacts and applies them to the actual data stores [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-44]().

Sources: [webnovel-writer/agents/data-agent.md:16-21](), [webnovel-writer/agents/data-agent.md:32-32](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-44]()

---

## Scene Chunking and Vector Embedding

Scene chunking and summarization are part of "D 摘要与场景切片" (Summarize & Scene Chunking) [webnovel-writer/agents/data-agent.md:34-36](). The Data Agent writes the `scenes` field into `extraction_result.json` [webnovel-writer/agents/data-agent.md:35-36]().

### Scene Schema
Each scene object includes `index`, `start_line`, `end_line`, `location`, `summary`, `characters`, and `content` [webnovel-writer/agents/data-agent.md:36-36]().

```json
{
  "scenes": [
    {
      "index": 1,
      "start_line": 1,
      "end_line": 30,
      "location": "萧炎房间",
      "summary": "药老提醒三年之约",
      "characters": ["xiaoyan", "yaolao"]
    }
  ]
}
```

The actual vector embedding (RAG Indexing) is performed by the `VectorProjectionWriter` as part of the `chapter-commit` process, not directly by the Data Agent [webnovel-writer/scripts/data_modules/chapter_commit_service.py:104-111]().

Sources: [webnovel-writer/agents/data-agent.md:34-36](), [webnovel-writer/agents/data-agent.md:100-101](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:104-111]()

---

## Observability: Timing and Bottlenecks

The Data Agent is designed to record its execution duration. The main process (not the agent itself) is responsible for timing and reporting.

### Timing Log (`data_agent_timing.jsonl`)
The `SubagentRun` signal mechanism indicates that the main process records `duration_ms` for the Data Agent [webnovel-writer/agents/data-agent.md:119-119](). If processing takes longer than 30 seconds, the agent should provide a reason [webnovel-writer/agents/data-agent.md:108-108]().

```json
{
  "status": "completed",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 12345,
  "outputs": {
    "fulfillment_result.json": "path/to/fulfillment_result.json",
    "disambiguation_result.json": "path/to/disambiguation_result.json",
    "extraction_result.json": "path/to/extraction_result.json"
  }
}
```

Sources: [webnovel-writer/agents/data-agent.md:108-108](), [webnovel-writer/agents/data-agent.md:113-121]()

---

## Style Extraction and Debt Management

### Style Extraction Threshold
The provided `data-agent.md` does not explicitly mention a `review_score` threshold for style extraction. The `data-agent` is focused on extracting facts and generating artifacts. The `context-agent.md` mentions `style_priority` and `genre` from the `reasoning` object in the chapter contract, which are consumed by the Context Agent, not extracted by the Data Agent [webnovel-writer/agents/context-agent.md:38-39]().

### Debt Interest Calculation
The `data-agent.md` does not describe debt accrual. The `extraction_result.json` schema includes `accepted_events` which can contain `open_loop_created` or `promise_paid_off` events [webnovel-writer/agents/data-agent.md:47-48](), which are related to managing story promises and debts, but the calculation of "interest" is not part of the Data Agent's direct responsibilities.

Sources: [webnovel-writer/agents/data-agent.md:47-48](), [webnovel-writer/agents/context-agent.md:38-39]()

---

## Minimal Rollback Strategy

The Data Agent adheres to a minimal rollback strategy by focusing on generating temporary artifacts and clearly defining its boundaries.

1.  **Artifact Generation**: The Data Agent generates three temporary JSON artifacts (`fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json`) to `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32-32](). It does not directly modify the persistent state or index databases [webnovel-writer/agents/data-agent.md:64-65](). This means any issues during Data Agent processing do not corrupt the main data stores.
2.  **Disambiguation Warnings**: Entities with confidence `< 0.5` are marked for manual review and are not automatically written to the artifacts, preventing "data poisoning" [webnovel-writer/agents/data-agent.md:30-31]().
3.  **Error Handling**: If artifact generation fails, the process can simply re-run steps C/D. If the `chapter-commit` (which consumes these artifacts) fails, the JSON artifacts can be fixed and re-submitted [webnovel-writer/agents/data-agent.md:107-108](). Projection failures are handled by the main process via `projections retry`, not by the Data Agent [webnovel-writer/agents/data-agent.md:108-108]().

Sources: [webnovel-writer/agents/data-agent.md:30-32](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/agents/data-agent.md:107-108]()

---

# Page: webnovel-plan

# webnovel-plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-plan/references/outlining/chapter-planning.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

The `webnovel-plan` skill manages the hierarchical transition from a master outline (`大纲/总纲.md`) into granular volume and chapter blueprints. It enforces narrative consistency through a systematic workflow that includes setting baselines, volume beat sheets, and chapter-level "cool-point" (爽点) distribution. These plans serve as the primary directive for the **Context Agent** during the writing phase, ensuring the AI adheres to the "Outline is Law" principle.

**Sources:** [webnovel-writer/skills/webnovel-plan/SKILL.md:6-9](), [webnovel-writer/README.md:175-188]()

---

## Planning Workflow

The planning process follows a progressive disclosure model (L0/L1/L2) to prevent context window saturation while maintaining deep architectural alignment.

```mermaid
graph TB
    subgraph "Phase 1: Initialization"
        START["/webnovel-plan"] --> GUARD["Project Root Guard<br/>(webnovel.py where)"]
        GUARD --> LOAD_BASE["Load state.json &<br/>大纲/总纲.md"]
        LOAD_BASE --> BASELINE["Build Setting Baseline<br/>(Incremental updates to 设定集/)"]
    end

    subgraph "Phase 2: Volume Structuring"
        BASELINE --> BEAT["Generate Volume Beat Sheet<br/>(大纲-卷节拍表.md)"]
        BEAT --> TIME["Generate Volume Timeline<br/>(大纲-卷时间线.md)"]
        TIME --> SKELETON["Generate Volume Skeleton<br/>(Strand Weave & Cool-point Density)"]
    end

    subgraph "Phase 3: Chapter Detailing"
        SKELETON --> CH_OUTLINE["Batch Chapter Outlines<br/>(大纲/第N卷-详细大纲.md)"]
        CH_OUTLINE --> ENRICH["Enrich Settings<br/>(Extract new entities from outline)"]
        ENRICH --> SAVE["Validate & Update state.json"]
    end

    style START fill:#f9f9f9,stroke:#333
    style CH_OUTLINE fill:#f9f9f9,stroke:#333
    style BEAT fill:#f9f9f9,stroke:#333
```
Sources: [webnovel-writer/skills/webnovel-plan/SKILL.md:1-206]()

### 1. Setting Baseline (Step 2)
Before planning chapters, the system ensures the `设定集/` (Settings) files are in a "writing-ready" state. It performs incremental updates to `世界观.md`, `力量体系.md`, and `主角卡.md` to define boundaries like power levels, costs, and character flaws.
**Sources:** [webnovel-writer/skills/webnovel-plan/SKILL.md:82-102]()

### 2. Volume Beat Sheet & Timeline (Steps 4 & 5)
The system generates two critical control documents using templates:
*   **Beat Sheet (节拍表):** Maps the volume's "Catalyst → Midpoint Reversal → Climax → New Hook" arc.
*   **Timeline (时间线):** Establishes a temporal baseline (e.g., "Post-apocalypse Day X") and tracks countdown events (D-N) to prevent chronological hallucinations.
**Sources:** [webnovel-writer/skills/webnovel-plan/SKILL.md:108-125](), [webnovel-writer/skills/webnovel-plan/SKILL.md:127-135]()

---

## Cool-Point Distribution System

The planner utilizes a mathematical approach to reader satisfaction, categorized as "Cool-Points" (爽点).

### 30/40/30 Formula
Every major payoff is structured to maximize emotional impact:
*   **30% Setup (压):** Build expectations and information asymmetry.
*   **40% Delivery (扬):** The peak event (action, revelation, or reversal).
*   **30% Twist/Impact (后劲):** A false ending or a lingering consequence that exceeds expectations.

**Sources:** [webnovel-writer/references/shared/cool-points-guide.md:52-68]()

### Density and Intensity Standards
The planner distributes cool-points across three tiers:
| Tier | Frequency | Scope |
| :--- | :--- | :--- |
| **Small** | 1-2 per chapter | Local interaction, minor "face-slapping". |
| **Combo** | 1 per 5 chapters | Stacked modes (e.g., Underdog Victory + Reveal). |
| **Milestone** | 1 per volume | Status-changing victory or realm breakthrough. |

**Sources:** [webnovel-writer/references/shared/cool-points-guide.md:92-106](), [webnovel-writer/skills/webnovel-plan/SKILL.md:208-216]()

---

## Strand Weave Pacing

The system categorizes chapters into three "Strands" to maintain narrative variety and prevent fatigue.

```mermaid
graph LR
    subgraph "Code Entity: state.json (strand_tracker)"
        QUEST["Quest Strand (55-65%)<br/>Main Plot/Combat"]
        FIRE["Fire Strand (20-30%)<br/>Relationships/Emotion"]
        CONST["Constellation (10-20%)<br/>Worldbuilding/Lore"]
    end

    QUEST --> REDLINE["Rhythm Redlines"]
    FIRE --> REDLINE
    CONST --> REDLINE

    subgraph "Enforcement Logic"
        REDLINE --> R1["Quest <= 5 consecutive"]
        REDLINE --> R2["Fire gap <= 10 chapters"]
        REDLINE --> R3["Min 2 strands per chapter"]
    end
```
Sources: [webnovel-writer/skills/webnovel-plan/SKILL.md:185-201](), [webnovel-writer/references/shared/strand-weave-pattern.md:10-35]()

---

## Chapter Beat Structure

The `webnovel-plan` skill generates detailed chapter outlines, each containing structured nodes to guide the writing process. These nodes are crucial for ensuring narrative progression and adherence to the overall plan.

### Structured Nodes (CBN/CPNs/CEN)
The chapter outlines include specific structural nodes:
*   `CBN` (Chapter Beginning Node): The starting point of the chapter, logically connecting to the previous chapter's `CEN`. Each chapter has exactly one `CBN`.
*   `CPNs` (Chapter Progression Nodes): 2-4 nodes that drive the chapter's plot forward, arranged chronologically.
*   `CEN` (Chapter Ending Node): The concluding point of the chapter, often ending with an open question or hook for the next chapter. Each chapter has exactly one `CEN`.

The format for these nodes is `主体 | 动作/变化 | 对象/结果` (Subject | Action/Change | Object/Result). This format provides a clear, actionable instruction for the writing agent without being overly prescriptive.

**Example Nodes:**
*   `萧炎 | 抵达 | 迦南学院入口`
*   `萧炎 | 展示 | 异火控制力`
*   `药老 | 对萧炎产生 | 明确兴趣`
*   `萧炎 | 意识到 | 学院考核远比预想更严苛`

### Additional Constraints
*   **`必须覆盖节点` (Must-Cover Nodes):** Up to 4 critical nodes per chapter, typically including the `CBN`, `CEN`, and 1-2 core `CPNs`. These are non-negotiable for the writing agent.
*   **`本章禁区` (Forbidden Zones):** Up to 5 hard prohibitions for the chapter, preventing specific events or plot points.

**Sources:** [webnovel-writer/skills/webnovel-plan/SKILL.md:147-158](), [webnovel-writer/skills/webnovel-plan/references/outlining/chapter-planning.md:299-322]()

---

## Integration with Writing Workflow

Once an outline is generated, it is consumed by the `webnovel-write` skill. The `chapter_outline_loader.py` script is the bridge between the planning files and the Context Agent.

### Chapter Outline Loading Logic
The loader searches for outlines in the following priority:
1.  **Split Files:** `大纲/第{N}章.md`.
2.  **Volume Outlines:** `大纲/第{V}卷-详细大纲.md`.

It uses regex to extract the specific section for the current chapter, ensuring the Context Agent only sees the relevant plan.

```python
# From chapter_outline_loader.py
def load_chapter_outline(project_root: Path, chapter_num: int, max_chars: int | None = 1500) -> str:
    # 1. Try split file
    split_outline = _find_split_outline_file(outline_dir, chapter_num)
    if split_outline: return split_outline.read_text()

    # 2. Try volume file and extract section
    volume_outline = _find_volume_outline_file(project_root, chapter_num)
    outline = _extract_outline_section(volume_outline.read_text(), chapter_num)
    return outline
```

**Sources:** [webnovel-writer/scripts/chapter_outline_loader.py:112-129](), [webnovel-writer/scripts/chapter_outline_loader.py:100-109]()

### Feeding the Context Agent
The Context Agent assembles the "Creation Execution Package" by combining:
*   **The Outline:** Loaded via `chapter_outline_loader.py`.
*   **The Timeline:** From `大纲/第V卷-时间线.md` to enforce chronological constraints.
*   **Cool-Point Specs:** To guide the scene's emotional beats.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:75-80](), [webnovel-writer/skills/webnovel-plan/SKILL.md:132-135]()

---

## Technical Data Flow

The following diagram bridges the natural language planning process with the underlying code components.

```mermaid
graph TD
    USER_CMD["User Command: /webnovel-plan [volume_num]"] --> SKILL_PLAN["Skill: webnovel-plan/SKILL.md"]
    
    subgraph "Code Entity Space"
        SKILL_PLAN --> CLI_WHERE["webnovel.py where"]
        CLI_WHERE --> PROJECT_ROOT["PROJECT_ROOT (env var)"]
        SKILL_PLAN --> CLI_PLACEHOLDER_SCAN["webnovel.py placeholder-scan"]
        SKILL_PLAN --> CLI_KNOWLEDGE["webnovel.py knowledge query-entity-state/query-relationships"]
        SKILL_PLAN --> CLI_MEMORY_CONTRACT["webnovel.py memory-contract get-open-loops"]
        SKILL_PLAN --> CLI_MASTER_OUTLINE_SYNC["webnovel.py master-outline-sync"]
        SKILL_PLAN --> CLI_UPDATE_STATE["webnovel.py update-state"]
        SKILL_PLAN --> CLI_STORY_SYSTEM["webnovel.py story-system"]

        PROJECT_ROOT --> STATE_JSON["state.json (via cat)"]
        PROJECT_ROOT --> OUTLINE_MD["大纲/总纲.md (via cat)"]
        PROJECT_ROOT --> SETTING_MD["设定集/*.md (via cat)"]
        PROJECT_ROOT --> SUMMARIES_MD["summaries/ch*.md (via cat)"]
        PROJECT_ROOT --> IDEA_BANK_JSON[".webnovel/idea_bank.json (via cat)"]
    end

    subgraph "Data Layer"
        STATE_JSON --> PROJECT_INFO["project_info.genre"]
        STATE_JSON --> VOLUME_PLANNED["progress.volume_planned"]
        OUTLINE_MD --> VOLUME_GOALS["Volume Goals/Conflicts"]
        SETTING_MD --> WORLD_RULES["World Rules/Power Systems"]
        SUMMARIES_MD --> PREVIOUS_CHAPTER_CONTEXT["Previous Chapter Summaries"]
        IDEA_BANK_JSON --> NEW_IDEAS["New Ideas/Concepts"]
    end

    SKILL_PLAN -- "Reads & Updates" --> SETTING_MD
    SKILL_PLAN -- "Generates" --> VOLUME_BEAT_MD["大纲/第{V}卷-节拍表.md"]
    SKILL_PLAN -- "Generates" --> VOLUME_TIMELINE_MD["大纲/第{V}卷-时间线.md"]
    SKILL_PLAN -- "Generates" --> VOLUME_DETAIL_OUTLINE_MD["大纲/第{V}卷-详细大纲.md"]
    SKILL_PLAN -- "Generates" --> VOLUME_WRITEBACK_JSON["大纲/第{V}卷-总纲写回.json"]

    VOLUME_DETAIL_OUTLINE_MD -- "Feeds into Context Agent" --> CONTEXT_AGENT["Context Agent (webnovel-write)"]
    VOLUME_WRITEBACK_JSON --> CLI_MASTER_OUTLINE_SYNC
    VOLUME_PLANNED --> CLI_UPDATE_STATE
    PROJECT_INFO --> CLI_STORY_SYSTEM
```
Sources: [webnovel-writer/skills/webnovel-plan/SKILL.md:28-216](), [webnovel-writer/skills/webnovel-write/SKILL.md:61-62](), [webnovel-writer/skills/webnovel-review/SKILL.md:38-44]()

---

# Page: webnovel-review

# webnovel-review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
- webnovel-writer/scripts/data_modules/webnovel.py
- webnovel-writer/scripts/review_pipeline.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



## Purpose and Scope

The `webnovel-review` skill provides a multi-dimensional quality assessment for completed chapters. It leverages the same specialized review agents used in the Step 3: Five-Dimensional Parallel Review of the writing workflow but operates as a standalone diagnostic tool.

While the inline review gate in `webnovel-write` is designed to block or trigger polishing for a single new chapter, `webnovel-review` is built for historical analysis, batch auditing of chapter ranges, and generating long-term quality trend reports. It allows authors to evaluate narrative health (pacing, OOC, cool-point density) across multiple volumes without re-running the full generation pipeline.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:120-121](), [webnovel-writer/skills/webnovel-review/SKILL.md:10-12]()

---

## Command Overview

### Execution Modes
The skill is invoked via the CLI and supports single chapters or ranges:
- `webnovel-review 45`: Evaluates chapter 45.
- `webnovel-review 45-50`: Evaluates a sequence of 5 chapters to analyze pacing and character drift.

### Use Cases
| Feature | Description |
| :--- | :--- |
| **Historical Audit** | Reviewing early chapters after a major setting change to ensure retcon consistency. |
| **Quality Trend Analysis** | Using `quality_trend_report.py` to visualize score fluctuations over time. |
| **Manual Edit Validation** | Running a review after a human author manually rewrites a chapter to ensure it still meets system standards. |

**Sources:** [webnovel-writer/skills/webnovel-review/SKILL.md:5-6]()

---

## Review Architecture and Data Flow

The review process bridges the **Natural Language Space** (chapter text and character cards) with the **Code Entity Space** (structured JSON schemas and SQLite metrics).

### Review Execution Diagram
This diagram illustrates how the `webnovel-review` command orchestrates data from the storage layer to the parallel agents.

```mermaid
graph TD
    subgraph "Storage Layer (Code Entity Space)"
        STATE["state.json"]
        INDEX["index.db"]
        CHAPTERS["正文/ (Markdown Files)"]
        CHAR_CARDS["设定集/角色卡/"]
        STORY_SYSTEM_CONTRACTS[".story-system/contracts/"]
    end

    subgraph "Orchestration"
        CMD["webnovel-review command"]
        WEBNOVEL_PY["webnovel.py"]
        REVIEW_PIPELINE["review_pipeline.py"]
    end

    subgraph "Parallel Review Agents"
        REVIEWER_AGENT["webnovel-writer:reviewer (Agent Tool)"]
    end

    subgraph "Output & Observability"
        REVIEW_RESULTS_TMP["tmp/review_results.json"]
        REVIEW_METRICS_TMP["tmp/review_metrics.json"]
        REPORT_FILE["审查报告/第{NNN}章审查报告.md"]
        INDEX_DB_REVIEW_METRICS["index.db: review_metrics table"]
        STATE_JSON_REVIEW_RECORD["state.json: review_records"]
        USER_REPORT["user-report (CLI)"]
    end

    CMD -- "1. Resolve PROJECT_ROOT" --> WEBNOVEL_PY
    WEBNOVEL_PY -- "where" --> PROJECT_ROOT_RESOLVED[PROJECT_ROOT]
    PROJECT_ROOT_RESOLVED --> STATE
    PROJECT_ROOT_RESOLVED --> CHAPTERS

    CMD -- "2. Refresh runtime contracts if needed" --> WEBNOVEL_PY
    WEBNOVEL_PY -- "story-system" --> STORY_SYSTEM_CONTRACTS

    CMD -- "3. Load References" --> CORE_CONSTRAINTS["references/shared/core-constraints.md"]
    CMD --> REVIEW_SCHEMA["references/review-schema.md"]
    CMD --> COOL_POINTS_GUIDE["references/shared/cool-points-guide.md"]
    CMD --> STRAND_WEAVE_PATTERN["references/shared/strand-weave-pattern.md"]
    CMD --> BLOCKING_OVERRIDE_GUIDELINES["references/review/blocking-override-guidelines.md"]

    CMD -- "4. Load State & Chapter Text" --> STATE
    CMD --> CHAPTERS

    CMD -- "5. Call Reviewer Agent" --> REVIEWER_AGENT
    REVIEWER_AGENT -- "Strict JSON output" --> REVIEW_RESULTS_TMP

    CMD -- "6. Generate Report & Persist Metrics" --> REVIEW_PIPELINE
    REVIEW_PIPELINE -- "Reads" --> REVIEW_RESULTS_TMP
    REVIEW_PIPELINE -- "Writes" --> REVIEW_RESULTS_TMP
    REVIEW_PIPELINE -- "Writes" --> REVIEW_METRICS_TMP
    REVIEW_PIPELINE -- "Writes" --> REPORT_FILE
    REVIEW_PIPELINE -- "save-metrics" --> INDEX_DB_REVIEW_METRICS

    CMD -- "7. Write Compatibility Record" --> WEBNOVEL_PY
    WEBNOVEL_PY -- "update-state --add-review" --> STATE_JSON_REVIEW_RECORD

    CMD -- "8. Handle Blocking Issues" --> ASK_USER_QUESTION[AskUserQuestion]

    CMD -- "Final Report" --> USER_REPORT
```

**Sources:** [webnovel-writer/skills/webnovel-review/SKILL.md:24-199](), [webnovel-writer/scripts/review_pipeline.py:172-205]()

---

## Specialized Review Dimensions

### 1. High-point (Cool-point) Analysis
The `high-point-checker` evaluates the "satisfaction" factor of the narrative. It identifies 8 standard execution modes, including "Face-slapping" (装逼打脸) and "Identity Reveal" (身份掉马).

**Key Metrics:**
- **Density**: Checks for cool-points every 5 and 10-15 chapters.
- **30/40/30 Formula**: Evaluates if the structure follows 30% Setup, 40% Delivery, and 30% Aftermath.
- **Diversity**: Ensures no single mode exceeds 80% of the reviewed range to avoid monotony.

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:259-260]()

### 2. OOC (Out-of-Character) Detection
The `ooc-checker` acts as the guardian of character integrity. It performs a three-level adjudication of character behavior against the profiles stored in `设定集/角色卡/`.

| Level | Definition | Code Behavior |
| :--- | :--- | :--- |
| **Level 1: Slight Deviation** | Reasonable in-world explanation exists. | Passed with note. |
| **Level 2: Moderate Distortion** | Inconsistent behavior lacking setup. | Warning issued. |
| **Level 3: Severe Collapse** | Behavior contradicts core traits (e.g., "Smart" antagonist becoming "Dumb"). | Violation/Failure. |

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:259-260]()

---

## Implementation Details

### Output Schema and Persistence
All review agents must adhere to the `review_schema.py` for structured output. The `reviewer` agent returns a strict JSON output, which the main process then writes to `${PROJECT_ROOT}/.webnovel/tmp/review_results.json` [webnovel-writer/skills/webnovel-review/SKILL.md:19-20](). The `review-pipeline` script then processes this raw output, normalizes it, and saves the metrics.

The `review_pipeline.py` script is responsible for:
1. Reading the raw JSON from `review_results.json` [webnovel-writer/scripts/review_pipeline.py:154]().
2. Parsing it into a `ReviewResult` object using `parse_review_output` [webnovel-writer/scripts/review_pipeline.py:155]().
3. Appending AI flavor anti-patterns if detected [webnovel-writer/scripts/review_pipeline.py:156]().
4. Converting the `ReviewResult` into a metrics dictionary [webnovel-writer/scripts/review_pipeline.py:157]().
5. Overwriting `review_results.json` with the normalized JSON [webnovel-writer/scripts/review_pipeline.py:158-162]().
6. Optionally writing the metrics to `metrics-out` file [webnovel-writer/scripts/review_pipeline.py:193-199]().
7. Generating a human-readable report file [webnovel-writer/scripts/review_pipeline.py:125-128]().
8. Persisting the `ReviewMetrics` record to `index.db` if `--save-metrics` is specified [webnovel-writer/scripts/review_pipeline.py:180]().

The `ReviewMetrics` record is defined in `data_modules.index_manager` and includes `overall_score`, `dimension_scores`, `severity_counts`, `critical_issues`, and `report_file` [webnovel-writer/scripts/review_pipeline.py:133-144]().

**Sources:** [webnovel-writer/skills/webnovel-review/SKILL.md:19-20](), [webnovel-writer/scripts/review_pipeline.py:154-162](), [webnovel-writer/scripts/review_pipeline.py:193-199](), [webnovel-writer/scripts/review_pipeline.py:125-128](), [webnovel-writer/scripts/review_pipeline.py:180](), [webnovel-writer/scripts/review_pipeline.py:133-144]()

### Quality Trend Reporting
The `quality_trend_report.py` utility (not directly provided in the file contents but referenced) aggregates the `review_metrics` stored in `index.db`. It generates a longitudinal view of the project's quality, highlighting:
1. **Score Volatility**: Rapid drops in OOC or Consistency scores.
2. **Pacing Fatigue**: Identifying "Quest Overload" where the main plot runs for too many chapters without character-driven "Fire" scenes.
3. **Database Integration**: The report pulls from the `review_metrics` table which stores the JSON output of every `webnovel-review` run.

**Sources:** [webnovel-writer/scripts/review_pipeline.py:133-144]()

---

## Comparison: Standalone Review vs. Inline Step 3

| Feature | `webnovel-write` Step 3 | `webnovel-review` Skill |
| :--- | :--- | :--- |
| **Primary Goal** | Real-time quality gate for new chapter. | Historical/Batch audit for completed chapters. |
| **Data Action** | Triggers `polish` or `rollback` within the writing workflow. | Generates report, saves `review_metrics` to `index.db`, and updates `state.json` for compatibility. |
| **Context** | Local (Current Chapter + L1 Context). | Global (Can load large ranges/baselines, refreshes runtime contracts if needed). |
| **User Input** | Automatic, with user intervention for blocking issues. | Manual command with chapter/range parameters, user decision for blocking issues. |
| **Reviewer Call** | `Agent` tool call to `webnovel-writer:reviewer` [webnovel-writer/skills/webnovel-write/SKILL.md:124](). | `Agent` tool call to `webnovel-writer:reviewer` [webnovel-writer/skills/webnovel-review/SKILL.md:69](). |
| **Review Pipeline** | Called by `webnovel-write` after reviewer output [webnovel-writer/skills/webnovel-write/SKILL.md:153](). | Called directly by `webnovel-review` after reviewer output [webnovel-writer/skills/webnovel-review/SKILL.md:96](). |

**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:124](), [webnovel-writer/skills/webnovel-write/SKILL.md:153](), [webnovel-writer/skills/webnovel-review/SKILL.md:69](), [webnovel-writer/skills/webnovel-review/SKILL.md:96]()

---

# Page: webnovel-query

# webnovel-query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/references/shared/naming-and-voice-gaps.md
- webnovel-writer/scripts/data_modules/knowledge_query.py
- webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py
- webnovel-writer/skills/webnovel-query/SKILL.md

</details>



## Purpose and Scope

The `/webnovel-query` skill provides a read-only interface for retrieving runtime information from the project's data layer. It allows users to inspect entities, settings, foreshadowing items, system state, and project statistics without modifying any data.

This page documents the query command's architecture, supported query types, and output formats. For information about how entities are extracted and indexed, see Data Agent Processing. For details on the underlying storage schemas, see index.db Schema and state.json Schema.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:3-3]()

---

## Query Architecture

The query skill operates as a read-only facade over the v5.1 hybrid storage architecture, prioritizing SQLite queries for structured data and falling back to file system searches for unstructured content.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface"
        ["/webnovel-query [keyword]"]
    end
    
    subgraph "Query Resolution Layer"
        ROUTER["Query Router<br/>(Claude Code Skill Logic)"]
        
        ROUTER --> TYPE1["Entity Query"]
        ROUTER --> TYPE2["Setting Query"]
        ROUTER --> TYPE3["Foreshadowing Query"]
        ROUTER --> TYPE4["Stats Query"]
        ROUTER --> TYPE5["Alias Query"]
    end
    
    subgraph "Data Access Layer"
        direction LR
        
        subgraph "Python Modules"
            KQ["KnowledgeQuery<br/>knowledge_query.py"]
            MC["MemoryContract<br/>memory_contract.py"]
            RAG["RAGAdapter<br/>rag_adapter.py"]
        end
    end
    
    subgraph "Storage Layer"
        direction TB
        
        DB[("index.db<br/>SQLite")]
        STATE["state.json<br/><5KB"]
        VECTORS[("vectors.db<br/>SQLite")]
        FILES["File System<br/>设定集/"]
        STORY_SYSTEM[".story-system/<br/>(Contracts)"]
    end
    
    ROUTER --> KQ
    ROUTER --> MC
    ROUTER --> RAG
    ROUTER --> FILES
    ROUTER --> STORY_SYSTEM
    
    KQ --> DB
    MC --> DB
    MC --> STATE
    RAG --> VECTORS
```

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:28-38]()

---

## Data Flow and Query Resolution

The query skill follows a hierarchical resolution strategy to locate information across multiple data sources, utilizing the dual-agent architecture's read-only path. It prioritizes "pre-write" truth sources (contracts) over "post-write" truth sources (accepted commits) and then projection layers (index.db/state.json).

### Query Resolution Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> ParseInput: "User input"
    
    ParseInput --> ClassifyQuery: "Identify query type"
    
    state ClassifyQuery {
        [*] --> EntityState: "角色历史状态"
        [*] --> EntityRelation: "实体关系"
        [*] --> WorldRules: "世界规则"
        [*] --> Foreshadowing: "伏笔 / open loop"
        [*] --> ComplexQuery: "综合 / 复杂"
        [*] --> StaticSetting: "静态设定"
    }
    
    EntityState --> CallKnowledgeQueryState: "knowledge query-entity-state"
    EntityRelation --> CallKnowledgeQueryRelation: "knowledge query-relationships"
    WorldRules --> CallMemoryContractRules: "memory-contract query-rules"
    Foreshadowing --> CallMemoryContractOpenLoops: "memory-contract get-open-loops"
    ComplexQuery --> CallMemoryContractLoadContext: "memory-contract load-context"
    StaticSetting --> GrepAndRead: "Grep + Read 设定集"

    CallKnowledgeQueryState --> PrioritizeTruthSource
    CallKnowledgeQueryRelation --> PrioritizeTruthSource
    CallMemoryContractRules --> PrioritizeTruthSource
    CallMemoryContractOpenLoops --> PrioritizeTruthSource
    CallMemoryContractLoadContext --> PrioritizeTruthSource
    GrepAndRead --> PrioritizeTruthSource

    state PrioritizeTruthSource {
        [*] --> MasterSetting: ".story-system/MASTER_SETTING.json"
        MasterSetting --> VolumeContracts: ".story-system/volumes/*.json"
        VolumeContracts --> ChapterContracts: ".story-system/chapters/*.json"
        ChapterContracts --> AcceptedCommits: "latest accepted .story-system/commits/chapter_XXX.commit.json"
        AcceptedCommits --> MemoryContractResults: "memory-contract series queries"
        MemoryContractResults --> ProjectionLayer: ".webnovel/state.json / index.db"
        ProjectionLayer --> [*]: "Truth Source Identified"
    }
    
    PrioritizeTruthSource --> RetrieveData: "Call specific tool"
    RetrieveData --> FormatOutput: "Format results"
    FormatOutput --> [*]: "Display to user"
```

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:28-38](), [webnovel-writer/skills/webnovel-query/SKILL.md:54-67]()

---

## Query Types

The query skill supports several primary query categories, each accessing different data sources and returning specialized output formats. The system first identifies the query type and then uses the narrowest tool available.

| Query Type | Keywords | Narrowest Tool |
|---|---|---|
| **角色历史状态** (Character Historical State) | 某角色在第N章时 / 时间点状态 / 境界变化 | `knowledge query-entity-state` |
| **实体关系** (Entity Relationships) | 关系 / 敌友 / 师徒 / 阵营归属 | `knowledge query-relationships` |
| **世界规则** (World Rules) | 力量规则 / 设定铁律 / 境界体系约束 | `memory-contract query-rules` |
| **伏笔 / open loop** (Foreshadowing / Open Loop) | 伏笔 / 紧急伏笔 / 未闭合悬念 | `memory-contract get-open-loops` |
| **综合 / 复杂** (Comprehensive / Complex) | 跨多类型、需要时间线 + 长期记忆联合 | `memory-contract load-context` |
| **静态设定** (Static Settings) | 角色卡 / 力量体系 / 世界观 / 势力 / 标签格式 | `Grep` + `Read` 设定集 |

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:28-38]()

---

## Entity Query Details

Entity queries retrieve comprehensive information about characters, locations, items, techniques, and factions from the `index.db` SQLite database. The `KnowledgeQuery` class [webnovel-writer/scripts/data_modules/knowledge_query.py:10-11]() is responsible for these operations.

### Entity Query Data Aggregation

```mermaid
graph TD
    subgraph "Query Input"
        Q["entity_id, chapter_num"]
    end
    
    subgraph "KnowledgeQuery (knowledge_query.py)"
        KQ_STATE["entity_state_at_chapter(entity_id, chapter)"]
        KQ_REL["entity_relationships_at_chapter(entity_id, chapter)"]
    end
    
    subgraph "index.db (SQLite)"
        DB_STATE_CHANGES["state_changes table<br/>(entity_id, field, new_value, chapter)"]
        DB_REL_EVENTS["relationship_events table<br/>(from_entity, to_entity, type, chapter)"]
    end
    
    Q --> KQ_STATE
    Q --> KQ_REL
    
    KQ_STATE --> DB_STATE_CHANGES: "SELECT field, new_value WHERE entity_id = ? AND chapter <= ?"
    KQ_REL --> DB_REL_EVENTS: "SELECT relationships WHERE (from_entity = ? OR to_entity = ?) AND chapter <= ?"
    
    DB_STATE_CHANGES --> KQ_STATE_RESULT["Aggregated State<br/>(field: value)"]
    DB_REL_EVENTS --> KQ_REL_RESULT["Aggregated Relationships<br/>(from, to, type, since_chapter)"]
    
    KQ_STATE_RESULT --> Output["Formatted Query Result"]
    KQ_REL_RESULT --> Output
```

Sources: [webnovel-writer/scripts/data_modules/knowledge_query.py:10-11](), [webnovel-writer/scripts/data_modules/knowledge_query.py:13-44](), [webnovel-writer/scripts/data_modules/knowledge_query.py:46-78]()

### Example Entity State Query Output

When querying an entity's state at a specific chapter, the `entity_state_at_chapter` method [webnovel-writer/scripts/data_modules/knowledge_query.py:13-44]() returns the accumulated state changes up to that chapter.

```json
{
  "entity_id": "hanli",
  "at_chapter": 60,
  "state_at_chapter": {
    "realm": "筑基中期"
  }
}
```

Sources: [webnovel-writer/scripts/data_modules/knowledge_query.py:31-40](), [webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py:97-99]()

### Example Entity Relationships Query Output

The `entity_relationships_at_chapter` method [webnovel-writer/scripts/data_modules/knowledge_query.py:46-78]() provides all relationships involving the specified entity up to the given chapter.

```json
{
  "entity_id": "hanli",
  "at_chapter": 50,
  "relationships": [
    {
      "from_entity": "hanli",
      "to_entity": "陈巧倩",
      "relationship_type": "合作",
      "description": "",
      "since_chapter": 45
    }
  ]
}
```

Sources: [webnovel-writer/scripts/data_modules/knowledge_query.py:61-70](), [webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py:117-122]()

---

## Foreshadowing and Plot Thread Queries

Foreshadowing queries retrieve unresolved plot threads using `memory-contract get-open-loops`. This leverages the long-term memory system to identify open narrative arcs.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:34-34](), [webnovel-writer/skills/webnovel-query/SKILL.md:81-81]()

---

## System Status Query

The query skill can also provide system status information, though the specific tools for "urgency" and "golden finger" are not explicitly detailed in the provided `SKILL.md` beyond their mention in the description. The `SKILL.md` does mention `memory-contract load-context` for complex queries that might involve system status.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:3-3](), [webnovel-writer/skills/webnovel-query/SKILL.md:35-35]()

---

## Tag Specification Format

The `webnovel-query` skill can provide information about the tag specification format itself, by reading `references/tag-specification.md`. This is categorized under "静态设定" (Static Settings) and uses `Grep` and `Read` tools.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:49-49](), [webnovel-writer/skills/webnovel-query/SKILL.md:87-87]()

---

## Implementation Details

### Project Root Protection

The skill establishes `WORKSPACE_ROOT`, `SCRIPTS_DIR`, `SKILL_ROOT`, and `PROJECT_ROOT` environment variables to ensure operations are confined to the current project and prevent unauthorized access to plugin files. `PROJECT_ROOT` is validated to contain `.webnovel/state.json`.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:16-21]()

### Module Responsibilities

- **`knowledge_query.py`**: Provides methods for querying entity historical states (`entity_state_at_chapter`) and relationships (`entity_relationships_at_chapter`) from `index.db`. [webnovel-writer/scripts/data_modules/knowledge_query.py:10-11]()
- **`memory-contract` commands**: A series of commands (e.g., `query-rules`, `get-open-loops`, `load-context`) that interact with the long-term memory system and contracts.
- **`Grep` and `Read`**: Used for direct file system access to static settings and reference documents.

### Storage Locations

- **`index.db`**: Stores structured data like entities, state changes, and relationships. Accessed by `KnowledgeQuery`. [webnovel-writer/scripts/data_modules/knowledge_query.py:14-15]()
- **`.story-system/`**: Contains master settings, volume contracts, chapter contracts, and accepted commit files, representing the "truth sources" for the narrative.
- **`state.json`**: Stores high-level project state, including plot threads (open loops).
- **`设定集/`**: Directory for static setting documents, queried via `Grep` and `Read`.

Sources: [webnovel-writer/skills/webnovel-query/SKILL.md:55-61]()

---

# Page: webnovel-resume

# webnovel-resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/guides/commands.md
- docs/operations/operations.md
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/run_behavior_evals.py

</details>



## Purpose and Scope

The `/webnovel-resume` skill provides **workflow recovery** capabilities for handling task interruptions during long-running operations. When a chapter writing task, review process, or planning session is interrupted (due to timeouts, errors, or manual cancellation), this skill analyzes the current state, detects the last successful checkpoint, and offers safe recovery options to continue work without data loss or duplicate processing.

This page documents the breakpoint detection mechanism, recovery strategies, and integration with the state management system.

**Key Capabilities:**
- Automatic detection of workflow interruption points via `workflow detect` [scripts/workflow_manager.py:30]()
- State integrity verification across `state.json`, `index.db`, and file system [skills/webnovel-resume/references/workflow-resume.md:70]()
- Multiple recovery strategies (continue, rollback, restart step) [skills/webnovel-resume/references/workflow-resume.md:14-23]()
- Heuristic analysis of task duration to recommend recovery vs. rollback [skills/webnovel-resume/references/workflow-resume.md:65-70]()
- Destructive artifact cleanup for clean restarts [scripts/workflow_manager.py:168]()

Sources: [skills/webnovel-resume/references/workflow-resume.md:1-72](), [scripts/workflow_manager.py:1-45]()

---

## Workflow Interruption Scenarios

The system classifies interruptions based on the specific Step in the `webnovel-write` workflow. Each step has a difficulty rating and a default recovery strategy.

| Step | Name | Impact | Difficulty | Default Strategy |
|------|------|--------|------------|------------------|
| **Step 1** | Context Agent | Read-only; no side effects | ⭐ | Re-execute directly [skills/webnovel-resume/references/workflow-resume.md:16]() |
| **Step 2A** | Draft Generation | Partial chapter file | ⭐⭐ | **Delete half-finished file**, restart Step 1 [skills/webnovel-resume/references/workflow-resume.md:18]() |
| **Step 3** | Review | Review incomplete | ⭐⭐⭐ | User choice: Re-run or Skip [skills/webnovel-resume/references/workflow-resume.md:20]() |
| **Step 4** | Polish | Partially polished file | ⭐⭐ | Continue polish or delete/rewrite [skills/webnovel-resume/references/workflow-resume.md:21]() |
| **Step 5** | Data Agent | Incomplete entity extraction | ⭐⭐ | Re-run (Idempotent) [skills/webnovel-resume/references/workflow-resume.md:22]() |
| **Step 6** | Git Backup | Not committed | ⭐⭐⭐ | Check staging area, commit/rollback [skills/webnovel-resume/references/workflow-resume.md:23]() |

Sources: [skills/webnovel-resume/references/workflow-resume.md:12-24]()

---

## Breakpoint Detection Architecture

The `workflow_manager.py` script serves as the core engine for detecting stalled tasks and identifying the precise breakpoint.

**Diagram: Breakpoint Detection Logic**

```mermaid
graph TB
    START["/webnovel-resume"] --> DETECT["workflow_manager.py detect"]
    DETECT --> LOAD_WF["Load workflow_state.json"]
    
    LOAD_WF --> CHECK_TASK{"current_task exists?"}
    
    CHECK_TASK -->|No| HEURISTIC["Heuristic Detection:<br/>state.json vs File System"]
    CHECK_TASK -->|Yes| CHECK_STATUS{"Status == 'running'?"}
    
    CHECK_STATUS -->|Yes| ANALYZE_STEP["Identify current_step ID<br/>Check last_heartbeat"]
    CHECK_STATUS -->|No| IDLE["No active task"]
    
    ANALYZE_STEP --> TRACE["Scan call_trace.jsonl<br/>for last event"]
    TRACE --> OUTPUT["Return Breakpoint:<br/>Step ID + Name + Args"]
    
    HEURISTIC --> OUTPUT
    
    style CHECK_TASK fill:#ffffff,stroke:#333,stroke-width:2px
    style CHECK_STATUS fill:#ffffff,stroke:#333,stroke-width:2px
```

**Key Detection Entities:**
- **`workflow_state.json`**: Stores the `current_task`, including `started_at`, `status`, and `completed_steps` [scripts/workflow_manager.py:73-76]().
- **`call_trace.jsonl`**: An observability log that records fine-grained events like `step_started`, `step_completed`, and `step_order_violation` [scripts/workflow_manager.py:79-81]().
- **Heartbeat Tracking**: The `last_heartbeat` timestamp in the task state helps identify if a process crashed recently or has been stalled for hours [scripts/workflow_manager.py:148]().

Sources: [scripts/workflow_manager.py:1-128](), [scripts/data_modules/tests/test_workflow_manager.py:82-103]()

---

## State Analysis Process

When a task is resumed, the system performs a multi-source reconciliation to ensure the AI does not "hallucinate" progress or create inconsistent data.

**Diagram: Multi-Source State Reconciliation**

```mermaid
graph LR
    subgraph "State Sources"
        SJ["state.json<br/>(Authoritative Progress)"]
        WFS["workflow_state.json<br/>(Task Breakpoint)"]
        CT["call_trace.jsonl<br/>(Execution History)"]
        FS["File System<br/>(正文/ and 大纲/)"]
    end
    
    subgraph "Reconciliation Engine"
        DETECT_FUNC["workflow_manager.py<br/>detect_interruption()"]
        DETECT_FUNC --> D1["Verify Step Order"]
        DETECT_FUNC --> D2["Check File Existence"]
        DETECT_FUNC --> D3["Match Chapter Num"]
    end
    
    SJ --> DETECT_FUNC
    WFS --> DETECT_FUNC
    CT --> DETECT_FUNC
    FS --> DETECT_FUNC
```

**Consistency Rules:**
1. **Step Order**: Steps must follow the sequence defined in `get_pending_steps()` [scripts/workflow_manager.py:130-139]().
2. **File Verification**: If Step 2A is marked complete, the chapter file must exist in `正文/` [scripts/chapter_paths.py:109-135]().
3. **Owner Validation**: Each step must be called by its expected agent (e.g., Step 1 by `context-agent`, Step 5 by `data-agent`) [scripts/workflow_manager.py:105-127]().

Sources: [scripts/workflow_manager.py:105-162](), [scripts/chapter_paths.py:109-135](), [skills/webnovel-resume/references/system-data-flow.md:24-35]()

---

## Recovery Strategies

The system prioritizes **clean restarts** over "smart continuation" of partial text to prevent quality degradation.

### Strategy A: Delete and Restart (Recommended)
This strategy is used for Step 2A (Drafting) or Step 4 (Polishing). It involves the destructive `cleanup` operation.
- **Action**: Run `workflow cleanup --chapter {N} --confirm` [skills/webnovel-resume/references/workflow-resume.md:45]().
- **Logic**: Deletes the half-finished `.md` file and clears the `workflow_state.json` [skills/webnovel-resume/references/workflow-resume.md:46]().
- **Rationale**: New AI sessions lack the specific "creative flow" or "thought trace" of the interrupted session, making continuation prone to logical breaks [skills/webnovel-resume/references/workflow-resume.md:56-61]().

### Strategy B: Rollback to Stable State
Used when the interruption happened over 24 hours ago or multiple files are inconsistent.
- **Action**: `git reset --hard ch{N-1}` [skills/webnovel-resume/references/workflow-resume.md:52]().
- **Logic**: Reverts the entire workspace to the last tagged stable chapter [skills/webnovel-resume/references/workflow-resume.md:67-69]().

### Strategy C: Idempotent Re-run
Used for Step 5 (Data Agent).
- **Action**: Simply re-run the Data Agent.
- **Logic**: The Data Agent is designed to be idempotent; it will re-scan the chapter and update `index.db` without duplicating entries [skills/webnovel-resume/references/workflow-resume.md:22]().

The `run-ledger write-resume` command is specifically designed to provide recovery suggestions for `/webnovel-write` by analyzing credible breakpoints. It does not automatically overwrite files but offers options to the user [docs/guides/commands.md:151]().

Sources: [skills/webnovel-resume/references/workflow-resume.md:41-70](), [scripts/workflow_manager.py:149-174](), [docs/guides/commands.md:151]()

---

## Implementation Details

### `workflow_manager.py`
This module manages the lifecycle of a task. Key functions include:
- `start_task(command, args)`: Initializes a new task or increments `retry_count` if re-entering an active task [scripts/workflow_manager.py:191-210]().
- `cleanup_artifacts(chapter_num, confirm)`: A destructive operation that deletes draft files and resets Git state for a specific chapter [scripts/workflow_manager.py:168-174](). It requires a `--confirm` flag to execute [scripts/data_modules/tests/test_workflow_manager.py:149-160]().
- `safe_append_call_trace(event, payload)`: Logs events to the observability trace with error handling to prevent recovery itself from failing [scripts/workflow_manager.py:98-103]().

### `chapter_paths.py`
Used during recovery to find the actual file that needs cleaning or resuming.
- `find_chapter_file(project_root, chapter_num)`: Robustly locates chapter files regardless of whether the project uses "Flat Layout" (`正文/第0001章.md`) or "Volume Layout" (`正文/第1卷/第001章.md`) [scripts/chapter_paths.py:109-135]().

The `run-ledger` CLI subcommand is responsible for recording the state of writing steps and generating resume suggestions [docs/guides/commands.md:150-151](). This is crucial for the `/webnovel-write` skill to pick up from a failed point rather than restarting from scratch [docs/guides/commands.md:109]().

Sources: [scripts/workflow_manager.py:191-210](), [scripts/chapter_paths.py:5-10](), [scripts/data_modules/tests/test_workflow_manager.py:149-174](), [docs/guides/commands.md:109, 150-151]()

---

## Data Flow for Recovery

**Diagram: Cleanup and Restart Data Flow**

```mermaid
graph LR
    USER["User Command"] --> RESUME["/webnovel-resume"]
    RESUME --> CLEAN["workflow_manager.py<br/>cleanup_artifacts()"]
    
    subgraph "Destructive Operations"
        CLEAN --> DEL_FILE["Delete 正文/第NNNN章.md"]
        CLEAN --> GIT_REV["git checkout -- 正文/"]
        CLEAN --> CLEAR_WF["workflow_manager.py<br/>clear_state()"]
    end
    
    CLEAR_WF --> RESTART["/webnovel-write {N}"]
    
    style DEL_FILE fill:#ffffff,stroke:#333,stroke-dasharray: 5 5
    style GIT_REV fill:#ffffff,stroke:#333,stroke-dasharray: 5 5
```

The `run_last.log` file located at `.webnovel/logs/run_last.log` is a desensitized log that captures technical details of the last run, which is invaluable for troubleshooting and understanding the context of an interruption [docs/operations/operations.md:166-169](). This log helps in diagnosing issues that might lead to the need for recovery.

Sources: [skills/webnovel-resume/references/workflow-resume.md:43-48](), [scripts/workflow_manager.py:168-174](), [scripts/data_modules/tests/test_workflow_manager.py:175-195](), [docs/operations/operations.md:166-169]()

---

# Page: webnovel-learn and webnovel-dashboard

# webnovel-learn and webnovel-dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/dashboard/watcher.py
- webnovel-writer/scripts/data_modules/story_runtime_health.py
- webnovel-writer/scripts/data_modules/story_runtime_sources.py
- webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py
- webnovel-writer/scripts/data_modules/tests/test_dashboard_watcher.py
- webnovel-writer/skills/webnovel-dashboard/SKILL.md
- webnovel-writer/skills/webnovel-doctor/SKILL.md
- webnovel-writer/skills/webnovel-learn/SKILL.md

</details>



This page documents the auxiliary skills of the webnovel-writer system: `webnovel-learn` for pattern extraction and `webnovel-dashboard` for project visualization. While the core writing workflow handles content generation, these tools focus on long-term project memory and observability.

## 1. webnovel-learn: Pattern Extraction and Project Memory

The `webnovel-learn` skill is designed to capture reusable writing patterns from the current session or user input and store them in the project's long-term memory [webnovel-writer/skills/webnovel-learn/SKILL.md:2-3](). This prevents the "style drift" common in LLM-generated long-form fiction by codifying successful narrative techniques.

### 1.1 Implementation and Data Flow
When a user executes `/webnovel-learn`, the system identifies successful narrative elements—such as a particularly effective hook or a well-paced dialogue sequence—and saves them to `.webnovel/project_memory.json` [webnovel-writer/skills/webnovel-learn/SKILL.md:23]().

The process involves:
1.  Reading the `progress.current_chapter` from `"$PROJECT_ROOT/.webnovel/state.json"` to associate the pattern with a chapter [webnovel-writer/skills/webnovel-learn/SKILL.md:21-22](). If missing, `source_chapter: null` is used.
2.  Parsing user input (text after `/webnovel-learn`) or extracting approved writing from the current conversation [webnovel-writer/skills/webnovel-learn/SKILL.md:23]().
3.  Categorizing the input into a `pattern_type` such as `hook`, `pacing`, `dialogue`, `payoff`, `emotion`, `format`, or `other` [webnovel-writer/skills/webnovel-learn/SKILL.md:23-24]().
4.  Calling the `project-memory add-pattern` subcommand of `webnovel.py` to write the pattern [webnovel-writer/skills/webnovel-learn/SKILL.md:29-35](). This ensures proper JSON formatting and avoids manual file manipulation.
5.  Before adding, the system scans existing patterns to prevent duplicates based on `pattern_type` and `description` [webnovel-writer/skills/webnovel-learn/SKILL.md:42-43]().

**Pattern Types Supported:**
*   `hook`: Effective opening techniques that increase reader retention [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `pacing`: Specific distributions of "cool points" or tension [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `dialogue`: Character-specific speech patterns or verbal tics [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `payoff`: Methods for resolving foreshadowing (frequently linked to the "Debt" system) [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `emotion`: Linguistic patterns that evoke specific reader responses [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `format`: Structural or stylistic patterns [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().
*   `other`: General patterns not fitting other categories [webnovel-writer/skills/webnovel-learn/SKILL.md:24]().

### 1.2 Data Structure: project_memory.json
The patterns are stored in `.webnovel/project_memory.json` as an array of objects, each containing `pattern_type`, `description`, `category` (optional), and `importance` (high/medium/low) [webnovel-writer/skills/webnovel-learn/SKILL.md:32-34](). This file is then used by the Context Agent during chapter assembly.

**Pattern Learning Logic Diagram**
The following diagram illustrates how the `webnovel-learn` skill bridges natural language feedback into the system's state management.

```mermaid
graph TD
    User["User Input (e.g., '/webnovel-learn great hook')"] --> SkillCall["/webnovel-learn command"]
    SkillCall --> ProjectRootGuard["Project Root Guard (webnovel.py where)"]
    ProjectRootGuard -- "PROJECT_ROOT resolved" --> ReadState["Read state.json for current_chapter"]
    ReadState --> ParseInput["Parse User Input / Extract Approved Writing"]
    ParseInput --> CategorizePattern["Categorize pattern_type (hook, pacing, etc.)"]
    CategorizePattern --> AddPattern["Call webnovel.py project-memory add-pattern"]
    AddPattern -- "pattern_type, description, category, importance" --> ProjectMemoryFile[".webnovel/project_memory.json"]
    ProjectMemoryFile -- "New pattern appended" --> Success["Success: project_memory.json updated"]

    subgraph Constraints
        NoDelete["No deletion, only append"]
        NoManualEdit["No manual editing of JSON"]
        DuplicateCheck["Skip if pattern_type + description identical"]
    end
    AddPattern --> Constraints
```
Sources: [webnovel-writer/skills/webnovel-learn/SKILL.md:10-49]()

## 2. webnovel-dashboard: Visualization Panel

The `webnovel-dashboard` provides a read-only, real-time visualization of the project's state, entities, and narrative rhythm [webnovel-writer/skills/webnovel-dashboard/SKILL.md:9-16](). It is implemented as a decoupled FastAPI backend with a React/Vite frontend.

### 2.1 Backend Architecture
The backend is a FastAPI application defined in `dashboard/app.py` [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:45](). It serves project data via a REST API and monitors file changes using a `FileWatcher` based on `watchdog` [webnovel-writer/dashboard/watcher.py:1-6]().

**Key Backend Components:**
*   **App Factory:** `create_app(project_root)` initializes the server and starts the `FileWatcher` [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:45-46]().
*   **Path Guard:** Ensures all file reads are restricted to the `PROJECT_ROOT`, preventing path traversal attacks.
*   **Database Integration:** Connects to `index.db` and `state.json` in read-only mode to fetch entities, relationships, scenes, and project state [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:112-117]().
*   **FileWatcher (`dashboard.watcher.py`):** Monitors key files (`state.json`, `index.db`, `workflow_state.json`) within `.webnovel/` and all `.json` files within `.story-system/` for modifications or creations [webnovel-writer/dashboard/watcher.py:31-32](). When changes are detected, it dispatches messages to connected frontend clients via Server-Sent Events (SSE) [webnovel-writer/dashboard/watcher.py:93-97]().

**Read-Only API Endpoints:**
The dashboard exposes several read-only API endpoints to retrieve project data.
| Endpoint | Data Source | Description |
| :--- | :--- | :--- |
| `/api/project/info` | `state.json` | Returns full project state and metadata. |
| `/api/entities` | `index.db` | Lists characters, locations, and items. |
| `/api/relationships` | `index.db` | Returns the social/political graph between entities. |
| `/api/chapters` | `index.db` | Provides chapter metadata and outline progress. |
| `/api/reading-power` | `index.db` | Returns "cool point" and pacing metrics. |
| `/api/story-runtime/health` | `.story-system/` contracts | Provides health status of the story runtime, including latest commit and fallback sources [webnovel-writer/scripts/data_modules/story_runtime_health.py:66-86](). |

### 2.2 Dashboard Execution Flow
The dashboard is launched via `python -m dashboard.server --project-root "${PROJECT_ROOT}"` [webnovel-writer/skills/webnovel-dashboard/SKILL.md:64]().

```mermaid
sequenceDiagram
    participant User as "User (CLI)"
    participant Skill as "webnovel-dashboard Skill"
    participant Server as "dashboard.server"
    participant App as "FastAPI App (dashboard.app)"
    participant Watcher as "FileWatcher (dashboard.watcher)"
    participant StateFile as ".webnovel/state.json"
    participant IndexDB as ".webnovel/index.db"
    participant StorySystemDir as ".story-system/"
    participant Frontend as "React Frontend (dist/)"

    User->>Skill: /webnovel-dashboard
    Skill->>Server: python -m dashboard.server --project-root
    Server->>App: create_app(PROJECT_ROOT)
    App->>Watcher: start(watch_webnovel_dir, watch_story_system_dir)
    Watcher->>StateFile: Monitors changes
    Watcher->>IndexDB: Monitors changes
    Watcher->>StorySystemDir: Monitors changes
    App->>Frontend: Serves static files (index.html)
    Frontend->>App: API requests (e.g., /api/project/info)
    App->>StateFile: Reads state.json
    App->>IndexDB: Reads index.db
    App->>StorySystemDir: Reads .story-system/ contracts
    App-->>Frontend: Returns JSON data
    Watcher-->>Frontend: SSE notifications on file change
    Frontend->>App: Re-fetches data on SSE notification
```
Sources: [webnovel-writer/skills/webnovel-dashboard/SKILL.md:17-70](), [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:45-46](), [webnovel-writer/dashboard/watcher.py:1-145](), [webnovel-writer/scripts/data_modules/story_runtime_health.py:66-86]()

### 2.3 Visualization Capabilities
The dashboard surfaces data that is otherwise difficult to parse in raw JSON/SQLite format:

1.  **Entity Graph:** A visual representation of the `relationships` table, showing how characters and factions interact across chapters.
2.  **Strand Weave Pacing:** Displays the distribution of plot strands (Quest/Fire/Constellation) to ensure narrative rhythm [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:79-83]().
3.  **Outline View:** A side-by-side comparison of planned chapter beats vs. actual generated content.
4.  **Reading Power Analysis:** Graphs the "chase debt" and "cool point" density to identify pacing lulls [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:157-179]().
5.  **Chapter Progress:** Visualizes overall project progress, including total words, current chapter, and volume planning [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:58-78]().

### 2.4 Security and Safety
*   **Strictly Read-Only:** The dashboard is a pure read-only panel, providing no modification interfaces and not altering any project files [webnovel-writer/skills/webnovel-dashboard/SKILL.md:86]().
*   **File Access Restriction:** File access is limited to the `PROJECT_ROOT` range, and it defaults to listening on `localhost` [webnovel-writer/skills/webnovel-dashboard/SKILL.md:87]().
*   **Frontend Build Product Check:** The skill checks for the existence of `frontend/dist/index.html` to ensure a complete plugin installation [webnovel-writer/skills/webnovel-dashboard/SKILL.md:49-53]().

Sources: [webnovel-writer/skills/webnovel-dashboard/SKILL.md:1-89](), [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:1-234](), [webnovel-writer/dashboard/watcher.py:1-145](), [webnovel-writer/scripts/data_modules/story_runtime_health.py:1-86](), [webnovel-writer/scripts/data_modules/story_runtime_sources.py:1-86]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md

</details>



## Purpose and Scope

This page provides a comprehensive overview of the **agent layer** in the webnovel-writer system. Agents are specialized AI components that perform focused tasks within the chapter creation workflow, operating on top of the data layer and below the user-facing skills layer.

This page covers:
- Agent architecture and classification (Core vs. Review agents)
- Agent invocation patterns and execution flow
- Mapping of agents to underlying Python modules and code entities
- Model inheritance and configuration

For detailed documentation of individual agents, see:
- Context Agent implementation: [Context Agent (Context Package Engineer)](#5.1)
- Data Agent implementation: [Data Agent (Data Chain Engineer)](#5.2)
- High-point Checker: [High-point Checker](#5.3)
- Other Review Agents: [Other Review Agents](#5.4)

For information on how agents are invoked during chapter writing, see [webnovel-write](#4.1).

**Sources:** [webnovel-writer/README.md:9-20](), [webnovel-writer/README.md:94-115]()

---

## Agent Taxonomy

The system implements **7 specialized agents** organized into two categories based on their roles in the v5.1 dual-agent architecture. All agents by default use `model: inherit`, meaning they inherit the model used by the active Claude Code session [webnovel-writer/agents/context-agent.md:5](), [webnovel-writer/agents/data-agent.md:5](), [webnovel-writer/agents/reviewer.md:5](), [webnovel-writer/agents/deconstruction-agent.md:5]().

### Agent Classification Diagram

```mermaid
graph TB
    subgraph "Agent Layer (7 Agents)"
        direction TB
        
        subgraph "Core Agents (v5.1 Dual Architecture)"
            CA["Context Agent<br/>上下文包工程师<br/>READ ONLY<br/>context-agent.md"]
            DA["Data Agent<br/>数据链工程师<br/>WRITE ONLY<br/>data-agent.md"]
        end
        
        subgraph "Review Agents (5 Parallel Checkers)"
            REV["Reviewer<br/>统一审查 agent<br/>reviewer.md"]
            %% The reviewer agent is a unified agent that performs 5 dimensions of checks.
            %% The individual checkers (High-point, Consistency, Pacing, OOC, Continuity)
            %% are conceptual dimensions within the reviewer, not separate agent files.
            %% For this diagram, we'll represent the reviewer as the single agent file.
        end

        subgraph "Utility Agents"
            DECON["Deconstruction Agent<br/>参考书拆解<br/>deconstruction-agent.md"]
        end
    end
    
    subgraph "Operational Constraints"
        R1["Context Agent: NO writes to disk"]
        R2["Data Agent: NO content generation"]
        R3["Reviewer: Strict output format"]
        R4["Deconstruction Agent: NO canon writes"]
    end
    
    CA -.enforces.-> R1
    DA -.enforces.-> R2
    REV -.enforces.-> R3
    DECON -.enforces.-> R4
```

**Sources:** [webnovel-writer/agents/context-agent.md:1-7](), [webnovel-writer/agents/data-agent.md:1-7](), [webnovel-writer/agents/reviewer.md:1-7](), [webnovel-writer/agents/deconstruction-agent.md:1-7]()

---

## Agent-to-Code Entity Mapping

This diagram bridges the natural language agent names to concrete code entities in the codebase:

```mermaid
graph LR
    subgraph "Agent Definitions (webnovel-writer/agents/)"
        CA_MD["context-agent.md"]
        DA_MD["data-agent.md"]
        REV_MD["reviewer.md"]
        DECON_MD["deconstruction-agent.md"]
    end
    
    subgraph "Python Logic (webnovel-writer/scripts/)"
        direction TB
        
        subgraph "Context Agent Pipeline"
            WNV_MEM_LOAD["webnovel.py<br/>memory-contract load-context"]
            WNV_MEM_QUERY["webnovel.py<br/>memory-contract query-entity/rules/timeline"]
            WNV_INDEX_READER["webnovel.py<br/>index get-reader-signals"]
        end
        
        subgraph "Data Agent Pipeline"
            WNV_INDEX_GET_ENTITIES["webnovel.py<br/>index get-core-entities"]
            WNV_INDEX_RECENT_APP["webnovel.py<br/>index recent-appearances"]
            WNV_INDEX_GET_ALIASES["webnovel.py<br/>index get-aliases/get-by-alias"]
        end
        
        subgraph "Reviewer Agent Pipeline"
            WNV_STATE_GET_ENTITY["webnovel.py<br/>state get-entity"]
            WNV_INDEX_GET_STATE_CHANGES["webnovel.py<br/>index get-state-changes"]
        end

        subgraph "Deconstruction Agent Pipeline"
            READ_TOOL["Read<br/>(tool)"]
            GREP_TOOL["Grep<br/>(tool)"]
            BASH_TOOL["Bash<br/>(tool)"]
        end
    end
    
    CA_MD --> WNV_MEM_LOAD
    CA_MD --> WNV_MEM_QUERY
    CA_MD --> WNV_INDEX_READER
    
    DA_MD --> WNV_INDEX_GET_ENTITIES
    DA_MD --> WNV_INDEX_RECENT_APP
    DA_MD --> WNV_INDEX_GET_ALIASES
    
    REV_MD --> WNV_STATE_GET_ENTITY
    REV_MD --> WNV_INDEX_GET_STATE_CHANGES

    DECON_MD --> READ_TOOL
    DECON_MD --> GREP_TOOL
    DECON_MD --> BASH_TOOL
```

**Sources:** [webnovel-writer/agents/context-agent.md:21-34](), [webnovel-writer/agents/data-agent.md:16-22](), [webnovel-writer/agents/reviewer.md:24-31](), [webnovel-writer/agents/deconstruction-agent.md:33-35]()

---

## Core Agents (v5.1 Dual Architecture)

The v5.1 architecture enforces strict **read/write separation** between the two core agents to prevent data corruption and enable safe concurrent operations.

### Context Agent (上下文包工程师)

**Role:** Assemble comprehensive context for chapter generation without modifying any persistent state. It acts as a "Context Compressor" that researches and outputs a five-paragraph writing brief for the drafting stage [webnovel-writer/agents/context-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/context-agent.md`

**Invoked By:** `/webnovel-write` Step 1 (implicitly, as part of context assembly)

**Key Operations:**

| Operation | Data Source | Logic Component |
|-----------|-------------|---------------|
| Load context base package | `story_contracts`, `recent_summaries`, `urgent_loops`, `active_rules`, `protagonist`, `memory_pack`, `genre_profile_excerpt` | `webnovel.py memory-contract load-context` [webnovel-writer/agents/context-agent.md:24-25](), [webnovel-writer/agents/context-agent.md:36]() |
| Query entities | `index.db` | `webnovel.py memory-contract query-entity` [webnovel-writer/agents/context-agent.md:29-30]() |
| Query rules | `index.db` | `webnovel.py memory-contract query-rules` [webnovel-writer/agents/context-agent.md:30-31]() |
| Get timeline | `index.db` | `webnovel.py memory-contract get-timeline` [webnovel-writer/agents/context-agent.md:31-32]() |
| Get reader signals | `index.db` | `webnovel.py index get-reader-signals` [webnovel-writer/agents/context-agent.md:32-33]() |
| Redline validation | Internal logic | `context-agent.md:63-67` |

**Constraints:**
- **READ ONLY**: Does not write to disk [webnovel-writer/agents/context-agent.md:13]().
- **Stateless**: Multiple invocations with same chapter number produce identical output.
- Does not modify outlines, create data, or change nodes [webnovel-writer/agents/context-agent.md:64]().

For details, see [Context Agent (Context Package Engineer)](#5.1).

**Sources:** [webnovel-writer/agents/context-agent.md:11-13](), [webnovel-writer/agents/context-agent.md:24-33](), [webnovel-writer/agents/context-agent.md:63-67]()

---

### Data Agent (数据链工程师)

**Role:** Extract structured information from chapter text and generate commit artifacts. It is responsible for processing the chapter content to update the system's knowledge base [webnovel-writer/agents/data-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/data-agent.md`

**Invoked By:** `/webnovel-write` Step 5 (implicitly, as part of data agent processing)

**Key Operations:**

| Step | Operation | Description |
|------|-----------|-------------|
| A | Load | Reads chapter text and queries entity index/aliases [webnovel-writer/agents/data-agent.md:28](). |
| B | Extraction & Disambiguation | Extracts facts and resolves ambiguities with confidence thresholds (>0.8 auto, 0.5-0.8 warn, <0.5 manual) [webnovel-writer/agents/data-agent.md:30](). |
| C | Generate Artifacts | Produces three JSON artifacts (`fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json`) to `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32](), [webnovel-writer/agents/data-agent.md:73-77](). |
| D | Summary & Scene Chunking | Writes `summary_text` and `scenes` fields to `extraction_result.json` [webnovel-writer/agents/data-agent.md:34-35](). |

**Constraints:**
- **WRITE ONLY**: Does not generate additional LLM calls [webnovel-writer/agents/data-agent.md:64]().
- Does not directly write to `state/index/summaries/memory/vectors/projection` (these are handled by the chapter-commit projection chain) [webnovel-writer/agents/data-agent.md:65]().
- Only generates temporary artifacts [webnovel-writer/agents/data-agent.md:65]().

For details, see [Data Agent (Data Chain Engineer)](#5.2).

**Sources:** [webnovel-writer/agents/data-agent.md:11-13](), [webnovel-writer/agents/data-agent.md:28-35](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/agents/data-agent.md:73-77]()

---

## Review Agents (Five-Dimensional Parallel Quality Gates)

The system uses a unified `reviewer` agent that performs checks across five dimensions: setting consistency, timeline, narrative continuity, character consistency, and logic [webnovel-writer/agents/reviewer.md:14-16](). This agent executes during `/webnovel-write` Step 3.

### Review Agent Execution Flow

```mermaid
stateDiagram-v2
    [*] --> DraftGenerated: Step 2 complete
    
    state ReviewProcess {
        direction LR
        REV["Reviewer Agent<br/>(reviewer.md)"]
    }
    
    DraftGenerated --> REV: Perform 5-dimensional checks
    REV --> AllChecksComplete: All dimensions checked
    AllChecksComplete --> Step4: Proceed to Polish
    
    note right of ReviewProcess
        CRITICAL GATE:
        Step 3 enforces boundary.
        Reviewer must report on all 5 dimensions.
    end note
```

**Sources:** [webnovel-writer/agents/reviewer.md:14-16](), [webnovel-writer/agents/reviewer.md:70-74]()

---

### Review Agent Dimensions

The `reviewer` agent checks the chapter against the following five dimensions, outputting a conclusion for each:

| Dimension | Description | Key Checks |
|-----------|-------------|------------|
| **Setting Consistency** | Matches established world rules, character abilities, and item usage [webnovel-writer/agents/reviewer.md:43-46](). | Character abilities vs. realm, location descriptions, item rules. |
| **Timeline** | Ensures temporal coherence and correct progression of events [webnovel-writer/agents/reviewer.md:48-51](). | Chapter time vs. previous, countdowns, character locations. |
| **Narrative Continuity** | Checks for smooth transitions and resolution of previous hooks [webnovel-writer/agents/reviewer.md:53-56](). | Response to previous chapter's hook, scene transitions, emotional arcs. |
| **Character Consistency** | Verifies character dialogue, behavior, and knowledge boundaries [webnovel-writer/agents/reviewer.md:58-61](). | Dialogue style, actions vs. personality/motivation, character knowledge. |
| **Logic** | Assesses causality, character motivations, and power balance [webnovel-writer/agents/reviewer.md:63-66](). | Cause-effect, rational decisions, combat outcomes. |

The agent must provide a conclusion for each of these five dimensions, even if no issues are found [webnovel-writer/agents/reviewer.md:70-74]().

For details, see [High-point Checker](#5.3) and [Other Review Agents](#5.4).

**Sources:** [webnovel-writer/agents/reviewer.md:14-16](), [webnovel-writer/agents/reviewer.md:43-66](), [webnovel-writer/agents/reviewer.md:70-74]()

---

## Utility Agents

### Deconstruction Agent

**Role:** Analyzes reference novels to extract transferable creative patterns and initialization candidates for `/webnovel-init`, without contaminating the new project's canon [webnovel-writer/agents/deconstruction-agent.md:11-13]().

**File Reference:** `webnovel-writer/agents/deconstruction-agent.md`

**Invoked By:** `/webnovel-init` (as a sub-agent)

**Key Operations:**
- Identifies reader promises, opening hooks, cool-point loops, protagonist/antagonist pressure models, pacing structures, and genre fulfillment methods [webnovel-writer/agents/deconstruction-agent.md:15-16]().
- Extracts conditional frameworks, emotional chains, core trope boundaries, and display/comparison methods [webnovel-writer/agents/deconstruction-agent.md:17]().
- Provides `init_reference_research` JSON containing transferable patterns and differentiation requirements [webnovel-writer/agents/deconstruction-agent.md:18]().

**Constraints:**
- **NO CANON WRITES**: Absolutely forbidden from writing any files to `.story-system/`, `.webnovel/`, `设定集/`, `大纲/`, `正文/`, or any other project canon [webnovel-writer/agents/deconstruction-agent.md:39-40]().
- Does not directly write reference characters, settings, or plot facts into the new project's canon [webnovel-writer/agents/deconstruction-agent.md:19]().
- Only returns structured JSON results, does not write any files [webnovel-writer/agents/deconstruction-agent.md:37]().

**Sources:** [webnovel-writer/agents/deconstruction-agent.md:11-19](), [webnovel-writer/agents/deconstruction-agent.md:37](), [webnovel-writer/agents/deconstruction-agent.md:39-40]()

---

## Agent Invocation Architecture

### Agent Lifecycle in Chapter Writing Workflow

```mermaid
 sequenceDiagram
    participant Write_Skill as /webnovel-write
    participant CA as Context Agent
    participant Writer as Claude (Writer)
    participant Reviewer as Reviewer Agent
    participant DA as Data Agent
    
    Write_Skill->>CA: Step 1: Assemble Context
    CA-->>Write_Skill: context_pack.json
    
    Write_Skill->>Writer: Step 2: Write Chapter
    Writer-->>Write_Skill: Chapter Draft
    
    Write_Skill->>Reviewer: Step 3: Perform 5-dimensional Review
    Reviewer-->>Write_Skill: Review Reports (JSON)
    
    Note over Write_Skill: Step 4: Polish
    
    Write_Skill->>DA: Step 5: Data Extraction
    DA->>DA: Generate tmp artifacts (JSON)
    DA-->>Write_Skill: Artifacts Paths
```

**Sources:** [webnovel-writer/agents/context-agent.md:11-13](), [webnovel-writer/agents/data-agent.md:11-13](), [webnovel-writer/agents/reviewer.md:11-16]()

---

## Agent Configuration

All agents respect centralized configuration and environment variables.

### Model Settings
Individual agents can be assigned specific models in their frontmatter [webnovel-writer/agents/context-agent.md:5]():
```yaml
---
name: context-agent
model: inherit
---
```
The `model: inherit` setting means the agent will use the Claude model currently active in the main Claude Code session.

### Environment Integration
Agents utilize settings from the project `.env` for various operations. For example, the Data Agent's vector embedding process would rely on an embedding API key.

**Sources:** [webnovel-writer/agents/context-agent.md:5](), [webnovel-writer/agents/data-agent.md:5](), [webnovel-writer/agents/reviewer.md:5](), [webnovel-writer/agents/deconstruction-agent.md:5]()

---

# Page: Context Agent (Context Package Engineer)

# Context Agent (Context Package Engineer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/references/index/reference-gap-register.md
- webnovel-writer/references/index/reference-loading-map.md
- webnovel-writer/scripts/data_modules/__init__.py
- webnovel-writer/scripts/data_modules/context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
- webnovel-writer/scripts/extract_chapter_context.py
- webnovel-writer/skills/webnovel-write/references/writing/combat-scenes.md
- webnovel-writer/skills/webnovel-write/references/writing/dialogue-writing.md
- webnovel-writer/skills/webnovel-write/references/writing/emotion-psychology.md
- webnovel-writer/skills/webnovel-write/references/writing/scene-description.md

</details>



## Purpose and Scope

The Context Agent (上下文包工程师) is the **read-only** component of the v5.1 dual-agent architecture responsible for assembling comprehensive, structured "Creation Execution Packages." It performs parallel read operations across multiple data sources—including outlines, protagonist snapshots, entity queries, RAG retrieval, and foreshadowing evaluation—to provide the Writer Agent with precise, actionable information.

Its primary goal is to ensure the Writer Agent can "start writing immediately" without information overload, enforcing the "Outline is Law" and "Setting is Physics" principles. It outputs a standardized **Context Contract v2** schema that ensures continuity between chapters.

**Sources:** [agents/context-agent.md:1-12](), [README.md:1-85]()

---

## Role in the Dual-Agent Architecture

The Context Agent operates under a strict **read-only contract**: it queries data from `state.json`, `index.db`, `vectors.db`, and the file system, but never mutates state. This separation ensures:

- **Concurrency safety**: Multiple Context Agents can run in parallel without coordination.
- **Idempotency**: Re-running context assembly for a specific chapter produces identical results.
- **Data Integrity**: Context retrieval failures cannot corrupt the project state.

The Context Agent is invoked at **Step 1** of the `webnovel-write` workflow. It transforms raw project data into a three-layered execution package: the Task Book, the Context Contract, and the Direct-Write Prompt.

**Sources:** [agents/context-agent.md:31-60](), [README.md:268-306]()

---

## Architecture: Context Assembly Pipeline

The Context Agent aggregates data from five primary sources to build the execution package. The process is orchestrated by `extract_chapter_context.py` and supported by the `chapter_outline_loader.py` utility.

### System Data Flow: Code Entity Mapping

```mermaid
graph TD
    subgraph CLI_Entry["CLI Entry Space"]
        CMD["python webnovel.py memory-contract load-context"] -- calls --> EXTRACT["extract_chapter_context.py"]
    end

    subgraph Logic_Layer["Code Entity Space (Logic)"]
        CM["ContextManager<br/>(data_modules.context_manager.py)"]
        CM -- "build_context" --> CM_BUILD_PACK["_build_pack"]
        CM_BUILD_PACK -- "load_chapter_outline" --> COL["chapter_outline_loader.py"]
        CM_BUILD_PACK -- "load_runtime_sources" --> SRS["story_runtime_sources.py"]
        CM_BUILD_PACK -- "MemoryOrchestrator.build_memory_pack" --> MO["MemoryOrchestrator<br/>(data_modules.memory.orchestrator)"]
        CM_BUILD_PACK -- "IndexManager" --> IM["IndexManager<br/>(data_modules.index_manager)"]
        CM_BUILD_PACK -- "PrewriteValidator" --> PV["PrewriteValidator<br/>(data_modules.prewrite_validator)"]
        CM_BUILD_PACK -- "ContextRanker.rank_pack" --> CR["ContextRanker<br/>(data_modules.context_ranker)"]
        CM_BUILD_PACK -- "build_guidance_items" --> WGB["writing_guidance_builder.py"]
        CM_BUILD_PACK -- "extract_genre_section" --> GPB["genre_profile_builder.py"]
        CM_BUILD_PACK -- "QueryRouter" --> QR["QueryRouter<br/>(data_modules.query_router)"]
        QR -- "route_intent" --> RAG["RAGAdapter<br/>(data_modules.rag_adapter)"]
        CM -- "Output" --> CEP["Creation Execution Package<br/>(Context Contract v3)"]
    end

    subgraph Data_Layer["Code Entity Space (Data)"]
        STATE["state.json"]
        IDB["index.db<br/>(SQLite)"]
        VDB["vectors.db<br/>(Chroma/FAISS)"]
        OUTLINE_MD["大纲/ (Markdown)"]
        STORY_SYSTEM["story-system/ (JSON Contracts)"]
        PREFERENCES["preferences.json"]
        PROJECT_MEMORY["project_memory.json"]
        SUMMARIES["summaries/ (Markdown)"]
        REFERENCES["references/ (Markdown)"]
    end

    COL -- "reads" --> OUTLINE_MD
    SRS -- "reads" --> STORY_SYSTEM
    IM -- "queries" --> IDB
    MO -- "queries" --> IDB
    MO -- "queries" --> STATE
    RAG -- "queries" --> VDB
    RAG -- "queries" --> IDB
    WGB -- "reads" --> REFERENCES
    GPB -- "reads" --> REFERENCES
    CM_BUILD_PACK -- "reads" --> STATE
    CM_BUILD_PACK -- "reads" --> PREFERENCES
    CM_BUILD_PACK -- "reads" --> PROJECT_MEMORY
    CM_BUILD_PACK -- "reads" --> SUMMARIES
```

The `ContextManager` class [scripts/data_modules/context_manager.py:58-100]() is the central orchestrator for building the context pack. It initializes `IndexManager` and `ContextRanker` and then calls `_build_pack` to gather all necessary data.

**Sources:** [scripts/extract_chapter_context.py:1-54](), [scripts/chapter_outline_loader.py:1-130](), [agents/context-agent.md:103-133](), [scripts/data_modules/context_manager.py:58-100]()

---

## Core Retrieval Operations

### 1. Outline Loading and Volume Mapping
The `chapter_outline_loader` module is responsible for loading the chapter outline.
- **Volume Mapping**: `load_chapter_outline` [scripts/chapter_outline_loader.py:11-13]() first attempts to find the correct volume file by checking `state.json` for `progress.volumes_planned` [scripts/chapter_outline_loader.py:35-72](). If no match is found, it falls back to searching all outline files.
- **Extraction**: Once the volume file is identified, `_extract_outline_section` [scripts/chapter_outline_loader.py:100-109]() uses regex to extract the specific chapter's outline content.

**Sources:** [scripts/chapter_outline_loader.py:11-13](), [scripts/chapter_outline_loader.py:35-72](), [scripts/chapter_outline_loader.py:100-109]()

### 2. Protagonist Snapshot and State Summary
The `_build_pack` method in `ContextManager` [scripts/data_modules/context_manager.py:166]() loads the current `state.json` [scripts/data_modules/context_manager.py:167]() and extracts key information:
- **Protagonist State**: The `protagonist_snapshot` is directly taken from `state.get("protagonist_state", {})` [scripts/data_modules/context_manager.py:182]().
- **Recent Summaries**: `_load_recent_summaries` [scripts/data_modules/context_manager.py:200]() retrieves summaries from previous chapters, preferring `.webnovel/summaries/chNNNN.md` files.
- **Recent Meta**: `_load_recent_meta` [scripts/data_modules/context_manager.py:214]() fetches metadata from recent chapters.

The `extract_state_summary` function in `extract_chapter_context.py` provides a compact summary of the project's current state:
- **Progress**: Current chapter and total word count [scripts/extract_chapter_context.py:119-123]().
- **Protagonist State**: Current power realm, layer, location, and "Golden Finger" status [scripts/extract_chapter_context.py:125-133]().
- **Strand Tracker**: The last 5 "Strands" (Quest/Fire/Constellation) from `state.json` to indicate pacing history [scripts/extract_chapter_context.py:135-147]().

**Sources:** [scripts/data_modules/context_manager.py:166-217](), [scripts/extract_chapter_context.py:111-160]()

### 3. Entity Queries
The `ContextManager` interacts with the `IndexManager` [scripts/data_modules/context_manager.py:99]() to retrieve entity information.
- **Appearing Characters**: `_load_appearing_characters` [scripts/data_modules/context_manager.py:220]() fetches characters that have appeared recently.
- **Invalid Items Filtering**: The `filter_invalid_items` method [scripts/data_modules/context_manager.py:143]() ensures that entities marked as "invalid" in `index.db` are not included in the context pack. This prevents the AI from referencing erroneous facts.
- **Confidence Filtering**: `apply_confidence_filter` [scripts/data_modules/context_manager.py:157]() can filter items based on a minimum confidence score, typically used for disambiguated entities.

**Sources:** [scripts/data_modules/context_manager.py:99](), [scripts/data_modules/context_manager.py:143-164](), [scripts/data_modules/context_manager.py:220]()

### 4. RAG Retrieval and Triggering
The `_build_rag_query` function in `extract_chapter_context.py` [scripts/extract_chapter_context.py:173]() determines if a RAG query is needed based on keywords in the chapter outline.
- **Trigger Keywords**: Keywords like "关系" (relationship), "伏笔" (foreshadowing), "地点" (location) trigger a RAG search [scripts/extract_chapter_context.py:39-54]().
- **Query Construction**: If triggered, a query is constructed, specifying the chapter, topic, and a snippet of the outline [scripts/extract_chapter_context.py:173-192]().
- **RAG Execution**: The `_search_with_rag` function [scripts/extract_chapter_context.py:194]() uses `RAGAdapter` [scripts/extract_chapter_context.py:203]() and `QueryRouter` [scripts/extract_chapter_context.py:206]() to perform the search against `vectors.db` and `index.db`. It includes logic for fallback if embedding keys are missing [scripts/extract_chapter_context.py:212-214]().

| Trigger Category | Keywords | Topic Generated |
| :--- | :--- | :--- |
| **Social** | 关系, 恩怨, 冲突, 敌对, 同盟, 师徒 | 人物关系与动机 |
| **World** | 地点, 势力 | 地点势力与场景约束 |
| **Plot** | 伏笔, 线索, 回收 | 伏笔与线索 |
| **General** | (default) | 剧情关键线索 |

**Sources:** [scripts/extract_chapter_context.py:39-54](), [scripts/extract_chapter_context.py:173-192](), [scripts/extract_chapter_context.py:194-214]()

---

## Foreshadowing and Debt Evaluation

A critical task of the Context Agent is managing "Narrative Debt." It evaluates the `foreshadowing` list within `plot_threads` in `state.json` to determine what must be addressed in the current chapter [scripts/extract_chapter_context.py:149-160]().

### Urgency Ranking Logic
The `extract_state_summary` function identifies active and urgent foreshadowing items. Urgent items are those with `urgency > 50` [scripts/extract_chapter_context.py:154](). The `ContextManager` also loads `urgent_loops` from runtime sources [scripts/data_modules/context_manager.py:230]().

The `context-agent.md` agent definition specifies the following logic for foreshadowing:
- `urgent_loops` are already in the base package.
- Items with `remaining <= 5` chapters or those that are overdue **must** be processed.
- A maximum of 5 optional foreshadowing items are included to prevent clutter.

| Priority Level | Criteria | Output Requirement |
| :--- | :--- | :--- |
| **Highest Priority** | `remaining <= 5` or overdue | Must be listed in Task Book; cannot be truncated. |
| **Optional** | `remaining > 5` | Max 5 items displayed to avoid clutter. |
| **Data Missing** | Field absent in `state.json` | Explicit warning: "Structured data missing." |

**Sources:** [agents/context-agent.md:44-45](), [scripts/extract_chapter_context.py:149-160](), [scripts/data_modules/context_manager.py:230]()

---

## Context Ranking and Weighting

The `ContextManager` uses `ContextRanker` [scripts/data_modules/context_manager.py:100]() to prioritize and filter context sections.
- **Template Weights**: `_resolve_template_weights` [scripts/data_modules/context_manager.py:300]() applies predefined weights based on the active template (e.g., `DEFAULT_TEMPLATE`) and the current chapter number. These weights are defined in `context_weights.py` [scripts/data_modules/context_weights.py:1-100]().
- **Dynamic Weights**: Weights can be adjusted dynamically based on the chapter's stage (e.g., early, mid, late story) [scripts/data_modules/context_manager.py:300-307]().
- **Section Ordering**: The `SECTION_ORDER` list [scripts/data_modules/context_manager.py:77-94]() dictates the final arrangement of sections in the output payload.

**Sources:** [scripts/data_modules/context_manager.py:100](), [scripts/data_modules/context_manager.py:300-307](), [scripts/data_modules/context_manager.py:77-94](), [scripts/data_modules/context_weights.py:1-100]()

---

## Output Format: The Creation Execution Package

The Context Agent produces a single JSON payload, which is the "Context Contract v3" [scripts/data_modules/context_manager.py:127](). This package is then consumed by the Writer Agent.

The `_assemble_json_payload` method [scripts/data_modules/context_manager.py:120]() constructs the final output, including `meta` information and ordered sections based on resolved weights.

### Context Contract v3 Schema

```mermaid
graph TD
    A[ContextManager.build_context()] --> B{_assemble_json_payload}
    B --> C[Payload (Dict[str, Any])]

    subgraph Payload Structure
        C -- "meta" --> C_META[Meta Info<br/>(chapter, context_contract_version, context_weight_stage)]
        C -- "core" --> C_CORE[Core Context<br/>(chapter_outline, protagonist_snapshot, recent_summaries, recent_meta)]
        C -- "story_contract" --> C_SC[Story Contracts<br/>(master, volume, chapter, review)]
        C -- "runtime_status" --> C_RS[Runtime Status<br/>(active_rules, urgent_loops, memory_pack)]
        C -- "latest_commit" --> C_LC[Latest Commit<br/>(summary, meta)]
        C -- "prewrite_validation" --> C_PV[Prewrite Validation<br/>(warnings, issues)]
        C -- "scene" --> C_SCENE[Scene Context<br/>(appearing_characters, current_location, current_time)]
        C -- "global" --> C_GLOBAL[Global Context<br/>(world_rules, master_setting)]
        C -- "reader_signal" --> C_RDR[Reader Signals<br/>(recent_reading_power, review_trends)]
        C -- "genre_profile" --> C_GP[Genre Profile<br/>(excerpt, composite_hints)]
        C -- "writing_guidance" --> C_WG[Writing Guidance<br/>(methodology, checklist)]
        C -- "plot_structure" --> C_PS[Plot Structure<br/>(chapter_plot_structure)]
        C -- "memory" --> C_MEM[Memory<br/>(project_memory)]
        C -- "long_term_memory" --> C_LTM[Long-Term Memory<br/>(working, episodic, semantic)]
        C -- "preferences" --> C_PREF[Preferences<br/>(user_preferences)]
        C -- "alerts" --> C_ALERTS[Alerts<br/>(disambiguation_warnings)]
    end
```

**Sources:** [scripts/data_modules/context_manager.py:120-141](), [scripts/data_modules/context_manager.py:127]()

---

## Execution Flow and Safety Checks

Before the package is finalized, the Context Agent performs a "Logic Red-Line Check" to ensure internal consistency.

### Logic Red-Line Validation

```mermaid
graph TD
    subgraph Validation["Consistency Check (Step 6)"]
        R1["Fact Consistency<br/>(事实无冲突)"]
        R2["Temporal Continuity<br/>(时空有承接)"]
        R3["Ability Source<br/>(能力有来源)"]
        R4["Motivation Coherence<br/>(动机不断裂)"]
        R5["Contract Alignment<br/>(合同与任务书一致)"]
        R6["Time Correctness<br/>(时间正确)"]
        R7["Memory Completeness<br/>(记忆未遗漏)"]
        R8["Node Conflict<br/>(节点不冲突)"]
        R9["Five-Paragraph Completeness<br/>(五段完整可独立支撑起草)"]
        R10["Character Motivation Non-Empty<br/>(角色动机非空)"]
        R11["Foreshadowing Output by Urgency<br/>(伏笔已按紧急度输出)"]
    end

    CEP["Draft Context Pack"] --> Validation
    Validation -- "Fail (任一 fail)" --> REGEN["Return to Step 5<br/>(重组)"]
    Validation -- "Pass" --> FINAL["Final Context Package"]
```

The `context-agent.md` agent definition outlines a comprehensive list of validation checks that must pass. If any check fails, the agent returns to step 5 (assembly) to re-evaluate and re-construct the context pack [agents/context-agent.md:48-49](), [agents/context-agent.md:63-68]().

**Critical Failure Conditions (examples from `context-agent.md`):**
- **Time Logic**: "时间规则：跨夜须过渡、倒计时不跳跃、不回跳" (Time rules: overnight transitions required, countdowns must not skip, no jumping back in time) [agents/context-agent.md:43]().
- **Causality**: "能力 ≤ 已有记录" (Abilities must not exceed recorded levels) [agents/context-agent.md:51]().
- **Contract Conflict**: "合同与任务书一致" (Contract must be consistent with the task book) [agents/context-agent.md:66]().

**Sources:** [agents/context-agent.md:48-49](), [agents/context-agent.md:63-68](), [agents/context-agent.md:43](), [agents/context-agent.md:51](), [agents/context-agent.md:66]()

---

# Page: Data Agent (Data Chain Engineer)

# Data Agent (Data Chain Engineer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/scripts/chapter_commit.py
- webnovel-writer/scripts/data_modules/chapter_commit_service.py
- webnovel-writer/scripts/data_modules/story_contracts.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py

</details>



**Purpose**: This document provides complete technical documentation for the Data Agent component, which handles all write operations in the dual-agent architecture. The Data Agent extracts structured information from completed chapter text, performs confidence-based entity disambiguation, updates storage systems (`index.db` and `state.json`), chunks scenes for RAG retrieval, and generates vector embeddings.

**Scope**: This page covers the Data Agent's execution pipeline, disambiguation algorithms, storage write operations, and observability requirements. For details about the entity extraction subsystem and confidence thresholds, see [Entity Extraction and Disambiguation](#5.2.1).

---

## Overview

The Data Agent is the **write-only** component in the v5.1 dual-agent architecture, operating strictly after chapter generation and polishing are complete. Its core responsibility is to transform unstructured chapter text into structured, queryable data stored across the system's hybrid storage layer.

**Key Characteristics**:

| Attribute | Value |
|-----------|-------|
| **Execution Trigger** | Automatically invoked as Step 5 in the `webnovel-write` skill [webnovel-writer/agents/data-agent.md:27-27]() |
| **Model Setting** | `model: inherit` (dynamically uses the active Claude model) [webnovel-writer/agents/data-agent.md:5-5]() |
| **Storage Targets** | `index.db` (SQLite), `state.json` (Minimal JSON), `vectors.db` (RAG), `summaries/` (Markdown) [webnovel-writer/agents/data-agent.md:65-67]() |
| **Primary Responsibility** | AI entity extraction, disambiguation, scene chunking, and index building [webnovel-writer/agents/data-agent.md:10-12]() |
| **Observability** | Mandatory per-step timing logs in `data_agent_timing.jsonl` [webnovel-writer/agents/data-agent.md:113-113]() |

**Sources**: [webnovel-writer/agents/data-agent.md:1-121]()

---

## Architecture Position

The Data Agent acts as the bridge between raw creative output and the system's long-term memory. It ensures that every character introduced, every realm breakthrough, and every plot point is indexed for future retrieval by the Context Agent.

```mermaid
graph TD
    subgraph "Chapter Writing Workflow"
        W4["Step 4: Polish Process"]
        W5["Step 5: Data Agent Processing"]
        W6["Step 6: Git Backup"]
    end

    subgraph "Data Agent Pipeline (A-I)"
        A["A: Load Context<br/>(index.db queries)"]
        B["B: Extraction & Disambiguation"]
        C["C: Generate Artifacts"]
        D["D: Summarize & Scene Chunk"]
        E["E: Commit & Project"]
    end

    subgraph "Code Entities & Storage"
        CLI_webnovel_py["webnovel.py CLI Entry"]
        ChapterCommitService_py["ChapterCommitService"]
        IDB[("index.db<br/>SQLite")]
        SJSON["state.json<br/>Minimal JSON"]
        VDB[("vectors.db<br/>Vector Store")]
        StoryContractPaths_py["StoryContractPaths"]
        EventProjectionRouter_py["EventProjectionRouter"]
    end

    W4 --> W5
    W5 --> CLI_webnovel_py
    CLI_webnovel_py -- calls --> ChapterCommitService_py
    ChapterCommitService_py -- orchestrates --> A
    A -- "Read Text + Index" --> B
    B -- "extraction_result.json, disambiguation_result.json, fulfillment_result.json" --> C
    C -- "summary_text, scenes" --> D
    D -- "payload" --> E
    E -- "apply_projections()" --> EventProjectionRouter_py
    EventProjectionRouter_py -- "updates" --> IDB
    EventProjectionRouter_py -- "updates" --> SJSON
    EventProjectionRouter_py -- "updates" --> VDB
    E -- "persists commit" --> StoryContractPaths_py
    StoryContractPaths_py -- "writes to" --> ".story-system/commits/"

    E --> W6
```

**Sources**: [webnovel-writer/agents/data-agent.md:27-78](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:29-172](), [webnovel-writer/scripts/chapter_commit.py:20-39](), [webnovel-writer/scripts/data_modules/story_contracts.py:22-76]()

---

## The A-through-I Pipeline

The Data Agent executes a standardized pipeline, primarily orchestrated by the `ChapterCommitService` [webnovel-writer/scripts/data_modules/chapter_commit_service.py:29-31]() after the `data-agent` LLM has generated the necessary artifacts. The `data-agent` itself defines the steps A-D, while the `ChapterCommitService` handles the commit building and projection (Step E).

### Step A: Loading
The process begins by loading the chapter text and querying existing entity indexes and aliases. This is done using `index get-core-entities` and `index get-aliases` CLI commands [webnovel-writer/agents/data-agent.md:18-21]().

### Step B: Extraction and Disambiguation
The Data Agent extracts structured information from the chapter text and performs entity disambiguation.
*   **Confidence Strategy**: Entities are resolved using a threshold system: >0.8 (Auto), 0.5-0.8 (Warning), <0.5 (Manual) [webnovel-writer/agents/data-agent.md:31-32]().
*   For more details, see [Entity Extraction and Disambiguation](#5.2.1).

### Step C: Artifact Generation
The Data Agent generates three primary JSON artifacts into `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:34-34]():
*   `fulfillment_result.json`: Details planned, covered, missed, and extra outline nodes [webnovel-writer/agents/data-agent.md:75-76]().
*   `disambiguation_result.json`: Contains any pending disambiguation issues [webnovel-writer/agents/data-agent.md:77-77]().
*   `extraction_result.json`: Holds accepted events, state deltas, entity deltas, appeared entities, scenes, and a chapter summary [webnovel-writer/agents/data-agent.md:78-78]().

### Step D: Summarization and Scene Chunking
Within the `extraction_result.json`, the agent generates a chapter summary (`summary_text`) and segments the chapter into `scenes`. Each scene includes `index`, `start_line`, `end_line`, `location`, `summary`, `characters`, and `content` [webnovel-writer/agents/data-agent.md:37-40](). This structured scene data is crucial for later RAG retrieval.

### Step E: Commit Building and Projection
The `ChapterCommitService` takes the generated artifacts and constructs a comprehensive commit payload [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-49](). This payload is then persisted as a `.commit.json` file [webnovel-writer/scripts/data_modules/chapter_commit_service.py:91-96]() and subsequently applied to various storage systems via projection writers [webnovel-writer/scripts/data_modules/chapter_commit_service.py:123-162]().

The projection writers update:
1.  **`index.db`**: Updates entities, aliases, state changes, relationships, and scenes.
2.  **`state.json`**: Updates protagonist state, plot threads, and chapter metadata.
3.  **`vectors.db`**: Stores scene embeddings for RAG.
4.  **`summaries/`**: Creates chapter summary markdown files.
5.  **`memory/`**: Updates long-term memory components.

The `ChapterCommitService` also determines the overall `status` of the commit (e.g., "accepted" or "rejected") based on review results, missed outline nodes, and pending disambiguation [webnovel-writer/scripts/data_modules/chapter_commit_service.py:45-48]().

**Sources**: [webnovel-writer/agents/data-agent.md:18-78](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-162]()

---

## Observability and Timing

The Data Agent's execution is meticulously timed to ensure performance and identify bottlenecks.

**Timing Requirements**:
*   **Log File**: The main process records timing information, including `duration_ms` for the `data-agent`'s execution [webnovel-writer/agents/data-agent.md:119-119]().
*   **Status Reporting**: The `data-agent` reports its `status` (completed, partial, failed), `problems`, `auto_handled` actions, and `needs_user_action` flags [webnovel-writer/agents/data-agent.md:114-120]().

**Sample Timing Report (Conceptual)**:
```json
{
  "subagent_run": {
    "name": "data-agent",
    "status": "completed",
    "duration_ms": 28500,
    "problems": [],
    "auto_handled": ["adopted_high_confidence_alias"],
    "needs_user_action": false,
    "outputs": {
      "fulfillment_result.json": "path/to/fulfillment_result.json",
      "disambiguation_result.json": "path/to/disambiguation_result.json",
      "extraction_result.json": "path/to/extraction_result.json"
    }
  }
}
```

**Sources**: [webnovel-writer/agents/data-agent.md:113-121]()

---

## Child Pages

*   [Entity Extraction and Disambiguation](#5.2.1) — Detailed documentation on the `entity_linker.py` logic, alias resolution, and confidence-based thresholds.

---

# Page: Entity Extraction and Disambiguation

# Entity Extraction and Disambiguation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_entity_linker_cli.py
- webnovel-writer/scripts/data_modules/tests/test_migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/tests/test_rag_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_relationship_graph.py
- webnovel-writer/scripts/data_modules/tests/test_sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



## Purpose and Scope

This page documents the **confidence-based entity extraction and disambiguation system** that powers the Data Agent's ability to identify and resolve entity mentions in chapter text. The system automatically extracts entities from raw text, matches them against existing entities in the database, and uses a three-tier confidence strategy to balance automation with quality control.

**Scope of this page:**
- AI-driven entity extraction from chapter text.
- Confidence-based disambiguation thresholds (>0.8 auto, 0.5-0.8 warn, <0.5 manual).
- Alias resolution using one-to-many mappings in `index.db`.
- Documentation of the `entity_linker.py` module, its logic, and the `aliases` table.
- CLI commands for alias management and entity retrieval.

**Related pages:**
- For the overall Data Agent workflow, see [Data Agent (Data Chain Engineer)](#5.2)
- For storage architecture, see [Storage System (v5.1)](#3.2)
- For index management, see [index.db Schema (v5.1)](#6.2)

Sources: [webnovel-writer/scripts/data_modules/state_manager.py:4-14](), [webnovel-writer/scripts/data_modules/index_manager.py:4-15]()

---

## Entity Extraction Pipeline

The Data Agent performs **AI-driven entity extraction** directly from chapter text. It identifies mentions, maps them to existing IDs via the `aliases` table, or suggests new IDs for unrecognized entities.

### Extraction Process Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        ChapterText["Chapter Content<br/>'萧炎走进了乌坦城...'"]
        Mentions["Mentions:<br/>'萧炎', '他', '乌坦城'"]
    end

    subgraph "Code Entity Space"
        DataAgent["Data Agent<br/>(webnovel-writer/agents/data-agent.md)"]
        EntityLinker["EntityLinker<br/>(webnovel-writer/scripts/data_modules/entity_linker.py)"]
        StateManager["StateManager<br/>(webnovel-writer/scripts/data_modules/state_manager.py)"]
        IndexManager["IndexManager<br/>(webnovel-writer/scripts/data_modules/index_manager.py)"]
        
        DB_Aliases["index.db: aliases table"]
        DB_Entities["index.db: entities table"]
    end

    ChapterText --> DataAgent
    DataAgent -- "Extracted Mentions" --> EntityLinker
    
    EntityLinker -- "lookup_alias()" --> IndexManager
    IndexManager -- "get_entity_aliases()" --> DB_Aliases
    IndexManager -- "get_entity()" --> DB_Entities
    
    EntityLinker -- "process_extraction_result()" --> StateManager
    StateManager -- "_record_disambiguation()" --> StateJSON["state.json<br/>(disambiguation_warnings, disambiguation_pending)"]
    StateManager -- "add_entity(), update_entity()" --> IndexManager
    IndexManager -- "upsert_entity(), register_alias()" --> DB_Entities
    IndexManager -- "upsert_entity(), register_alias()" --> DB_Aliases
    
    EntityLinker --> Result["Structured JSON Output<br/>(entities_appeared, entities_new)"]
```

**Bridge: Natural Language Mentions to Code Entities**

The `EntityLinker` class [webnovel-writer/scripts/data_modules/entity_linker.py]() is central to this process, providing methods like `lookup_alias()` [webnovel-writer/scripts/data_modules/entity_linker.py:100-107]() and `process_extraction_result()` [webnovel-writer/scripts/data_modules/entity_linker.py:110-136]() to handle the mapping. The `StateManager` [webnovel-writer/scripts/data_modules/state_manager.py:106]() then persists the results.

Sources: [webnovel-writer/scripts/data_modules/entity_linker.py](), [webnovel-writer/scripts/data_modules/state_manager.py](), [webnovel-writer/scripts/data_modules/index_manager.py]()

### Input and Context Loading

Before extraction, the system loads existing entity data from `index.db` to provide context for the AI. This is primarily handled by `IndexManager` [webnovel-writer/scripts/data_modules/index_manager.py:232]() and `SQLStateManager` [webnovel-writer/scripts/data_modules/sql_state_manager.py:20]().

```bash
# Load core entities for context
python -X utf8 "scripts/webnovel.py" --project-root "." index get-core-entities

# Query specific aliases
python -X utf8 "scripts/webnovel.py" --project-root "." index get-aliases --entity "xiaoyan"

# Resolve a mention to an entity ID
python -X utf8 "scripts/webnovel.py" --project-root "." index get-by-alias --alias "萧炎"
```

Sources: [webnovel-writer/scripts/data_modules/index_manager.py:400-403](), [webnovel-writer/scripts/data_modules/index_manager.py:410-413](), [webnovel-writer/scripts/data_modules/index_manager.py:405-408]()

---

## Three-Tier Confidence Strategy

The disambiguation system uses a **graduated confidence threshold** approach. This prevents cascading errors from low-confidence matches while allowing high-confidence matches to proceed without human intervention. The `EntityLinker.evaluate_confidence()` method [webnovel-writer/scripts/data_modules/entity_linker.py:138-150]() implements this logic.

### Decision Logic

| Confidence Range | Classification | Action |
|------------------|----------------|--------|
| **> 0.8** | High | **Auto-adopt**: Written to `index.db` without confirmation. |
| **0.5 - 0.8** | Medium | **Adopt + Warn**: Written to `index.db`, but a warning is logged to `state.json` in `disambiguation_warnings`. |
| **< 0.5** | Low | **Manual Review**: Not written to `index.db`. Flagged in `disambiguation_pending` in `state.json`. |

Sources: [webnovel-writer/scripts/data_modules/entity_linker.py:138-150](), [webnovel-writer/scripts/data_modules/state_manager.py:204-207]()

### Data Flow for Disambiguation

```mermaid
graph TD
    Extraction["AI Extraction Result<br/>(mention: '那位前辈', confidence: 0.6)"]
    
    Extraction --> EntityLinker["EntityLinker.evaluate_confidence()<br/>(webnovel-writer/scripts/data_modules/entity_linker.py)"]
    
    EntityLinker -- "> 0.8" --> Auto["Auto-Adopted<br/>(adopted=True, warning=None)"]
    Auto --> IndexDB["index.db<br/>(entities/aliases tables)"]
    
    EntityLinker -- "0.5 - 0.8" --> Warn["Adopted with Warning<br/>(adopted=True, warning='消歧警告')"]
    Warn --> StateManager["StateManager._record_disambiguation()<br/>(webnovel-writer/scripts/data_modules/state_manager.py)"]
    StateManager --> StateJSON_Warnings["state.json<br/>(disambiguation_warnings)"]
    Warn --> IndexDB
    
    EntityLinker -- "< 0.5" --> Pending["Manual Review Needed<br/>(adopted=False, warning='需人工确认')"]
    Pending --> StateManager
    StateManager --> StateJSON_Pending["state.json<br/>(disambiguation_pending)"]
```

**Confidence-Based Data Routing**

The `StateManager._record_disambiguation()` method [webnovel-writer/scripts/data_modules/state_manager.py:600-629]() is responsible for recording these warnings and pending items into `state.json`.

Sources: [webnovel-writer/scripts/data_modules/entity_linker.py:138-150](), [webnovel-writer/scripts/data_modules/state_manager.py:600-629](), [webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py:86-105]()

---

## Alias Resolution System

The v5.1 architecture supports **one-to-many alias mappings** stored in `index.db`. This allows multiple names (nicknames, titles, pronouns) to map to a single canonical entity ID. The `IndexManager` [webnovel-writer/scripts/data_modules/index_manager.py:232]() and `SQLStateManager` [webnovel-writer/scripts/data_modules/sql_state_manager.py:20]() handle the persistence of aliases.

### SQLite Schema: aliases table

The `aliases` table is managed by the `IndexEntityMixin` [webnovel-writer/scripts/data_modules/index_entity_mixin.py:16]() within `IndexManager`.

```sql
CREATE TABLE aliases (
    alias TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    PRIMARY KEY (alias, entity_id, entity_type)
);
```

This table allows a single `alias` to be associated with multiple `entity_id` and `entity_type` combinations, enabling the one-to-many mapping.

Sources: [webnovel-writer/scripts/data_modules/index_entity_mixin.py:16](), [webnovel-writer/scripts/data_modules/index_manager.py:279-284]()

### Alias Resolution Logic

The `EntityLinker.lookup_alias()` method [webnovel-writer/scripts/data_modules/entity_linker.py:100-107]() queries the `aliases` table. The `IndexManager.get_entity_by_alias()` method [webnovel-writer/scripts/data_modules/index_manager.py:405-408]() performs the actual database lookup.

1.  **Direct Match**: Search `aliases` table for the exact mention string.
2.  **Contextual Boost**: If multiple entities share an alias (e.g., "宗主" - Sect Leader), the system might use recent appearances and location context to differentiate, though the `lookup_alias_all()` method [webnovel-writer/scripts/data_modules/entity_linker.py:109-114]() returns all potential matches for further processing.
3.  **Pinyin ID Generation**: New entities get IDs based on pinyin to ensure uniqueness. This is typically handled during the `suggested_id` generation by the AI model or a pre-processing step before `EntityLinker.register_new_entities()` [webnovel-writer/scripts/data_modules/entity_linker.py:152-170]() is called.

Sources: [webnovel-writer/scripts/data_modules/entity_linker.py:100-114](), [webnovel-writer/scripts/data_modules/index_manager.py:405-408](), [webnovel-writer/scripts/data_modules/entity_linker.py:152-170]()

---

## CLI Commands for Management

Users and agents interact with the disambiguation system through `webnovel.py` CLI commands, which wrap the `IndexManager` and `EntityLinker` functionalities.

### Entity and Alias Retrieval
*   **`get-by-alias`**: Finds entity IDs associated with a specific name. This command uses `IndexManager.get_entity_by_alias()` [webnovel-writer/scripts/data_modules/index_manager.py:405-408]().
    ```bash
    python scripts/webnovel.py --project-root "." index get-by-alias --alias "萧炎"
    ```
*   **`get-core-entities`**: Retrieves all entities marked as 'Core' or 'Important' for context assembly. This uses `IndexManager.get_core_entities()` [webnovel-writer/scripts/data_modules/index_manager.py:400-403]().

### Alias Registration
*   **`register-alias`**: Manually links a new name to an existing entity ID. This command calls `IndexManager.register_alias()` [webnovel-writer/scripts/data_modules/index_manager.py:395-398]().
    ```bash
    python scripts/webnovel.py --project-root "." index register-alias \
      --alias "小炎子" \
      --entity "xiaoyan" \
      --type "角色"
    ```

### Entity Persistence
*   **`upsert-entity`**: Creates or updates a canonical entity record in the `entities` table. This command uses `IndexManager.upsert_entity()` [webnovel-writer/scripts/data_modules/index_manager.py:389-392]().
    ```bash
    python scripts/webnovel.py --project-root "." index upsert-entity --data '{"id":"xiaoyan", "type":"角色", "canonical_name":"萧炎"}'
    ```

Sources: [webnovel-writer/scripts/data_modules/index_manager.py:389-413](), [webnovel-writer/scripts/data_modules/tests/test_entity_linker_cli.py:87-98]()

---

## Integration with State Management

The disambiguation process is integrated into the `state.json` lifecycle. While `index.db` holds the permanent records, `state.json` tracks the "risks" (warnings and pending items) to inform the Context Agent.

### State Update (Step D)
During `Step D` of the Data Agent pipeline, the system calls `StateManager.process_chapter_result()` [webnovel-writer/scripts/data_modules/state_manager.py:500-503](). This method:
1.  Updates `progress.current_chapter` [webnovel-writer/scripts/data_modules/state_manager.py:504]().
2.  Syncs `protagonist_state` [webnovel-writer/scripts/data_modules/state_manager.py:505]().
3.  Records `disambiguation_warnings` for items in the 0.5-0.8 confidence range via `_record_disambiguation()` [webnovel-writer/scripts/data_modules/state_manager.py:600-629]().
4.  Records `disambiguation_pending` for items below 0.5 via `_record_disambiguation()` [webnovel-writer/scripts/data_modules/state_manager.py:600-629]().

These `disambiguation_warnings` and `disambiguation_pending` lists are stored directly in the `state.json` file [webnovel-writer/scripts/data_modules/state_manager.py:204-207]().

Sources: [webnovel-writer/scripts/data_modules/state_manager.py:500-505](), [webnovel-writer/scripts/data_modules/state_manager.py:600-629](), [webnovel-writer/scripts/data_modules/state_manager.py:204-207]()

---

# Page: High-point Checker

# High-point Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



## Purpose and Scope

The **High-point Checker** is a specialized review agent focused on the quality assurance of reader satisfaction mechanisms, specifically "Cool-points" (爽点). It analyzes chapters to ensure healthy density, type diversity, and execution quality according to established narrative patterns.

As a companion in the same review gate, the **OOC Checker** serves as the guardian of character integrity, preventing "Out-Of-Character" (OOC) violations by comparing current chapter behavior against established character profiles.

Both agents execute during the **Five-Dimensional Parallel Review** (Step 3 of the writing workflow) and output structured JSON reports following a unified schema.

**Sources**: [webnovel-writer/references/review-schema.md:1-6](), [webnovel-writer/agents/reviewer.md:1-18]()

---

## High-point Checker: Cool-Point Analysis

The High-point Checker is implicitly part of the overall review process, contributing to the `pacing` and `logic` categories of issues. Its analysis is guided by the `reading-power-taxonomy.md` reference.

### Core Execution Modes
The system recognizes and evaluates various "Cool-Point Patterns" (爽点模式). The `reading-power-taxonomy.md` defines 8 such patterns, including 6 existing ones and 2 extended modes.

| Mode | Chinese Name | Typical Trigger | Core Structure |
| :--- | :--- | :--- | :--- |
| **Flex & Counter** | 装逼打脸 | 嘲讽→反转→震惊 | Setup + Reversal + Reaction |
| **Underdog Reveal** | 扮猪吃虎 | 示弱→暴露→碾压 | Concealment + Underestimation + Domination |
| **Underdog Victory** | 越级反杀 | 越级挑战→策略→逆转 | Gap Display + Strategy + Reversal |
| **Authority Challenge** | 打脸权威 | 权威→挑战→成功 | Establish Authority + Challenge + Success |
| **Villain Downfall** | 反派翻车 | 得意→反杀→落幕 | Villain Setup + Counter + Downfall |
| **Sweet Surprise** | 甜蜜超预期 | 期待→超预期→升华 | Anticipation + Exceeding Expectation |
| **Misunderstanding Elevation** | 迪化误解 | 主角随意行为→配角脑补 | Accidental Act + Info Gap + Brain-supplement |
| **Identity Reveal** | 身份掉马 | 身份伪装→关键揭露→震惊 | Long-term Setup + Trigger + Group Reaction |

**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:160-226]()

### Density and Diversity Standards
The `core-constraints.md` and `reading-power-taxonomy.md` provide soft guidance for cool-point density and diversity:
*   **Per Chapter**: "爽点密度由题材与章型共同决定：过渡章允许低密度，但不允许“整章无收获”." [webnovel-writer/references/shared/core-constraints.md:66-67]()
*   **Rolling Window**: "组合爽点与里程碑爽点采用滚动窗口评估（5章/10-15章），用于预警而非逐章硬判。" [webnovel-writer/references/shared/core-constraints.md:68-69]()
*   **Type Diversity**: "连续同类型爽点达到 3 章记为风险预警，优先通过类型变体或执行差异化修正。" [webnovel-writer/references/shared/core-constraints.md:70-71]()

### Quality Assessment (The 30/40/30 Formula)
The `reading-power-taxonomy.md` suggests a structural breakdown for cool-points:
1.  **Setup (30%)**: "建立信息差、压力、期待" [webnovel-writer/references/reading-power-taxonomy.md:234]()
2.  **Delivery (40%)**: "核心爽点执行" [webnovel-writer/references/reading-power-taxonomy.md:235]()
3.  **Aftermath (30%)**: "反应、收获、新期待" [webnovel-writer/references/reading-power-taxonomy.md:236]()

This formula is a "软化版" (softened version) and serves as a reference, not a hard requirement [webnovel-writer/references/reading-power-taxonomy.md:227-230]().

**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:227-239](), [webnovel-writer/references/shared/core-constraints.md:65-71]()

---

## OOC Checker: Character Integrity

The OOC Checker is integrated into the `reviewer` agent, which handles "角色一致性" (character consistency) as one of its five dimensions [webnovel-writer/agents/reviewer.md:57-61]().

### Analysis Workflow
The `reviewer` agent's "角色一致性" check involves:
*   **Dialogue Style**: "对话风格是否符合角色特征" [webnovel-writer/agents/reviewer.md:58]()
*   **Behavior Consistency**: "行为是否与已建立的性格/动机一致" [webnovel-writer/agents/reviewer.md:59]()
*   **Knowledge Boundaries**: "角色是否使用了不应知道的信息" [webnovel-writer/agents/reviewer.md:60]()

The `reviewer` agent uses tools like `Read`, `Grep`, and `Bash` to query character states and recent changes [webnovel-writer/agents/reviewer.md:21-33]().

### Three-Level Determination
While not explicitly defined as "Level 1/2/3" in the `reviewer` agent's documentation, the concept of severity is captured by the `severity` field in the `ReviewIssue` schema: `critical | high | medium | low` [webnovel-writer/references/review-schema.md:19](). A "serious collapse" or "Villain IQ Drop" would likely be flagged as `critical` or `high` severity.

**Sources**: [webnovel-writer/agents/reviewer.md:40-66](), [webnovel-writer/references/review-schema.md:19]()

---

## Data Flow and Code Entities

The review process is orchestrated by a unified `reviewer` agent, which performs checks across multiple dimensions, including those traditionally associated with High-point and OOC analysis.

### Review Gate Logic Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        ChapterFile["Draft Chapter File<br/>(正文/第00XX章-标题.md)"]
        CharacterCards["Character Cards<br/>(设定集/角色卡/*.md)"]
        GenreProfiles["Genre Profiles<br/>(references/genre-profiles.md)"]
        ReadingPowerTaxonomy["Reading Power Taxonomy<br/>(references/reading-power-taxonomy.md)"]
        CoreConstraints["Core Constraints<br/>(references/shared/core-constraints.md)"]
    end

    subgraph "Code Entity Space (Step 3 Review)"
        ReviewerAgent["reviewer<br/>(agents/reviewer.md)"]
        StateManager["StateManager<br/>(state get-entity)"]
        IndexManager["IndexManager<br/>(index get-state-changes)"]
        ReviewIssueClass["ReviewIssue<br/>(scripts/data_modules/review_schema.py)"]
        ReviewResultClass["ReviewResult<br/>(scripts/data_modules/review_schema.py)"]
    end

    subgraph "Output Schema"
        ReviewResultsJSON["review_results.json<br/>(Unified JSON Output)"]
        ReviewMetricsJSON["review_metrics.json<br/>(for index.db)"]
    end

    ChapterFile -- "Reads chapter text" --> ReviewerAgent
    CharacterCards -- "Informs character consistency" --> ReviewerAgent
    GenreProfiles -- "Informs pacing/cool-point expectations" --> ReviewerAgent
    ReadingPowerTaxonomy -- "Defines cool-point types/hooks" --> ReviewerAgent
    CoreConstraints -- "Defines hard/soft rules" --> ReviewerAgent

    ReviewerAgent -- "Queries character state" --> StateManager
    ReviewerAgent -- "Queries state changes" --> IndexManager

    ReviewerAgent -- "Generates issues" --> ReviewIssueClass
    ReviewIssueClass -- "Aggregates into result" --> ReviewResultClass
    ReviewResultClass -- "Serialized to" --> ReviewResultsJSON
    ReviewResultClass -- "Converted to metrics" --> ReviewMetricsJSON

    style ReviewerAgent fill:#fff,stroke:#333,stroke-width:2px
    style ReviewIssueClass fill:#fff,stroke:#333,stroke-width:2px
    style ReviewResultClass fill:#fff,stroke:#333,stroke-width:2px
    style StateManager fill:#fff,stroke:#333,stroke-width:2px
    style IndexManager fill:#fff,stroke:#333,stroke-width:2px
```
**Sources**: [webnovel-writer/agents/reviewer.md:1-18](), [webnovel-writer/agents/reviewer.md:21-33](), [webnovel-writer/scripts/data_modules/review_schema.py:74-162](), [webnovel-writer/references/review-schema.md:34-54]()

---

## Technical Implementation Details

### Reviewer Agent Output Schema
The `reviewer` agent produces a structured JSON output that adheres to the `ReviewResult` and `ReviewIssue` dataclasses defined in `scripts/data_modules/review_schema.py`. This output is the "唯一事实源" (single source of truth) for review results [webnovel-writer/references/review-schema.md:4-5]().

```json
{
  "chapter": 100,
  "issues": [
    {
      "severity": "critical",
      "category": "character",
      "location": "第N段",
      "description": "角色行为与设定严重不符：主角突然变得懦弱",
      "evidence": "原文引用：'他颤抖着跪下，乞求饶恕。' vs 角色卡：'坚韧不屈，永不言败'",
      "fix_hint": "重新审视角色动机，或增加行为铺垫",
      "blocking": true
    },
    {
      "severity": "high",
      "category": "pacing",
      "location": "章末",
      "description": "章末钩子强度不足，缺乏驱动力",
      "evidence": "章末描写：'主角平静地回到了房间。'",
      "fix_hint": "引入新的危机或未解决的问题",
      "blocking": false
    }
  ],
  "issues_count": 2,
  "blocking_count": 1,
  "has_blocking": true,
  "dimension_results": [
    {"dimension": "setting", "conclusion": "pass"},
    {"dimension": "timeline", "conclusion": "pass"},
    {"dimension": "continuity", "conclusion": "pass"},
    {"dimension": "character", "conclusion": "发现1个问题：主角行为与设定严重不符"},
    {"dimension": "logic", "conclusion": "pass"}
  ],
  "summary": "2个问题：1个阻断，1个高优"
}
```
The `ReviewIssue` dataclass defines fields like `severity`, `category`, `location`, `description`, `evidence`, `fix_hint`, and `blocking` [webnovel-writer/scripts/data_modules/review_schema.py:53-61](). The `blocking` field defaults to `True` if `severity` is `critical` [webnovel-writer/scripts/data_modules/review_schema.py:68]().

**Sources**: [webnovel-writer/agents/reviewer.md:94-123](), [webnovel-writer/references/review-schema.md:1-6](), [webnovel-writer/scripts/data_modules/review_schema.py:53-61](), [webnovel-writer/scripts/data_modules/review_schema.py:68]()

### Review Metrics and Penalties
The `ReviewResult` class also provides methods to convert the issue list into a `metrics_dict` for storage in `index.db.review_metrics` [webnovel-writer/scripts/data_modules/review_schema.py:145-162](). This includes calculating an `overall_score` based on `SEVERITY_PENALTIES` [webnovel-writer/scripts/data_modules/review_schema.py:36-41](), and `dimension_scores` [webnovel-writer/scripts/data_modules/review_schema.py:112-117]().

| Severity | Penalty |
| :--- | :--- |
| `critical` | 35.0 |
| `high` | 15.0 |
| `medium` | 6.0 |
| `low` | 2.0 |

**Sources**: [webnovel-writer/scripts/data_modules/review_schema.py:36-41](), [webnovel-writer/scripts/data_modules/review_schema.py:112-117](), [webnovel-writer/scripts/data_modules/review_schema.py:145-162]()

### Success Criteria and Redlines
The `core-constraints.md` document outlines "Hard Invariants" (硬约束) that, if violated, result in `MUST_FIX` status and cannot be appealed [webnovel-writer/references/reading-power-taxonomy.md:305-315](). These align with `critical` issues in the review schema.

| Constraint ID | Constraint Name | Definition | Trigger Condition |
| :--- | :--- | :--- | :--- |
| HARD-001 | 可读性底线 | 关键信息缺失导致看不懂 | 读者无法理解"发生了什么/谁在做什么/为什么" |
| HARD-002 | 承诺违背 | 上章钩子完全不兑现 | 明确的章末承诺在下章无任何回应 |
| HARD-003 | 节奏灾难 | 连续N章无任何推进 | 无新信息/无关系变化/无能力变化/无局势变化 |
| HARD-004 | 冲突真空 | 整章无问题/目标/代价 | 读者无法回答"这章要解决什么" |

The `reviewer` agent's `blocking` field directly reflects these hard redlines: "存在任何 `blocking=true` 的 issue → Step 4 不得开始" [webnovel-writer/references/review-schema.md:28]().

**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:305-315](), [webnovel-writer/references/review-schema.md:28]()

---

# Page: Other Review Agents

# Other Review Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/evals/evals.json
- webnovel-writer/agents/reviewer.md
- webnovel-writer/references/outlining/plot-signal-vs-spoiler.md
- webnovel-writer/references/review/blocking-override-guidelines.md
- webnovel-writer/skills/webnovel-review/evals/evals.json

</details>



## Purpose and Scope

This document describes the specialized review agents that form the core of the five-dimensional parallel review system: **Consistency Checker**, **Pacing Checker**, **OOC Checker**, **Continuity Checker**, and **Reader-pull Checker**. These agents execute in parallel during Step 3 of the `webnovel-write` workflow to enforce the **Anti-Hallucination Three Laws** and ensure narrative quality.

For information about the High-point Checker (cool-point analysis), see High-point Checker. For the overall chapter writing workflow, see webnovel-write.

Sources: [webnovel-writer/agents/reviewer.md:1-7]()

---

## Overview

The review agents implement specialized validation layers that translate abstract narrative qualities into structured technical reports. They are designed as autonomous subagents invoked via the Task tool during the review phase. The `reviewer` agent is a unified agent responsible for checking multiple dimensions.

### Agent Responsibilities

| Agent | Primary Responsibility | Core Principle Enforced |
|-------|----------------------|------------------------|
| **Consistency Checker** | Power level, location, timeline validation | Law 2: Setting is Physics |
| **Pacing Checker** | Strand Weave ratio distribution and rhythm | Narrative Balance |
| **OOC Checker** | Character consistency (Out-of-Character detection) | Law 1: Outline is Law |
| **Continuity Checker** | Scene transitions and foreshadowing tracking | Narrative Coherence |
| **Reader-pull Checker** | Hooks, micro-payoffs, and retention mechanics | Reader Engagement |

Sources: [webnovel-writer/agents/reviewer.md:1-7](), [webnovel-writer/agents/reviewer.md:43-66]()

---

## Review Agent Architecture

### Data Flow and Interaction

The following diagram bridges the "Natural Language Space" (narrative concepts) to the "Code Entity Space" (SQLite tables and JSON schemas). The `reviewer` agent is a unified agent that performs checks across multiple dimensions.

```mermaid
graph TD
    subgraph "Review Layer (Natural Language Space)"
        DRAFT["Chapter Draft Text"]
        REVIEWER_AGENT["Reviewer Agent (Unified)"]
    end

    subgraph "Storage Layer (Code Entity Space)"
        INDEX_DB[("index.db")]
        STATE_JSON["state.json"]
        
        subgraph "SQLite Tables"
            T_METRICS["review_metrics"]
            T_READING["chapter_reading_power"]
            T_INVALID["invalid_facts"]
            T_DEBT["chase_debt"]
            T_CONTRACT["override_contracts"]
        end
        
        subgraph "State JSON Fields"
            F_STRAND["strand_tracker"]
            F_META["chapter_meta"]
            F_PROTAG["protagonist_state"]
        end
    end

    DRAFT --> REVIEWER_AGENT
    
    REVIEWER_AGENT -- "query state get-entity" --> F_PROTAG
    REVIEWER_AGENT -- "query index get-state-changes" --> T_METRICS
    REVIEWER_AGENT -- "read summaries/chNNNN.md" --> STATE_JSON
    REVIEWER_AGENT -- "read 设定集/" --> STATE_JSON

    REVIEWER_AGENT -- "Output: review_results.json" --> T_METRICS

    style INDEX_DB stroke-width:2px
    style STATE_JSON stroke-width:2px
```

Sources: [webnovel-writer/agents/reviewer.md:20-31](), [webnovel-writer/agents/reviewer.md:94-122]()

---

## Reviewer Agent (Unified)

The `reviewer` agent is a unified agent responsible for checking five dimensions: **Setting Consistency**, **Timeline**, **Narrative Continuity**, **Character Consistency (OOC)**, and **Logic**. It does not score or give overall recommendations, only identifies verifiable issues.

Sources: [webnovel-writer/agents/reviewer.md:9-14]()

### Validation Layers

The `reviewer` agent performs checks in the following order:

1.  **Setting Consistency** (`category: setting`):
    *   Character abilities matching current realm.
    *   Location descriptions consistent with world-building.
    *   Item/currency usage conforming to established rules.
    *   This enforces "Setting is Physics".

2.  **Timeline** (`category: timeline`):
    *   Chapter time connecting with the previous chapter (no unexplained jumps or regressions).
    *   Countdown/deadline progression.
    *   Characters appearing in multiple locations simultaneously.

3.  **Narrative Continuity** (`category: continuity`):
    *   Response to hooks from the previous chapter.
    *   Scene transitions.
    *   Emotional arc continuity.

4.  **Character Consistency (OOC)** (`category: character`):
    *   Dialogue style matching character traits.
    *   Behavior consistent with established personality/motivation.
    *   Character knowledge boundaries (not using information they shouldn't know).
    *   This is the OOC Checker's primary function.

5.  **Logic** (`category: logic`):
    *   Causal relationships.
    *   Reasonable character motivations for decisions.
    *   Battle/conflict outcomes consistent with established power levels.

Sources: [webnovel-writer/agents/reviewer.md:40-66]()

### Severity Classification Table

The `reviewer` agent uses the following severity levels for issues:

| Severity | Description |
|----------|-------------|
| `critical` | Confirmed factual contradiction, blocking issue. |
| `high`     | Significant inconsistency, likely to break immersion. |
| `medium`   | Minor inconsistency, noticeable but not critical. |
| `low`      | Small detail, potential for improvement. |

Sources: [webnovel-writer/agents/reviewer.md:101-109]()

### Prohibited States

The `reviewer` agent has strict boundaries and prohibitions:
*   Does not score or give overall pass/fail.
*   Does not evaluate writing quality or suggest plot changes.
*   Does not repeat outline content.
*   Only reports verifiable issues with evidence.

Sources: [webnovel-writer/agents/reviewer.md:75-82]()

Specific scenarios that are typically `critical` and block progression (as per `blocking-override-guidelines.md`):
*   **Setting conflicts**: Character abilities, world rules, faction relationships contradicting established settings.
*   **Timeline conflicts**: Event order, time spans contradicting previous chapters.
*   **Factual errors**: Character resurrection, reappearance of destroyed items.
*   **Continuity breaks**: Previous chapter's ending not connecting with current chapter's beginning.

Sources: [webnovel-writer/references/review/blocking-override-guidelines.md:23-28]()

### Repair Suggestion Output Format

The `reviewer` agent outputs a structured JSON. Each issue includes a `fix_hint` field.

```json
{
  "chapter": 100,
  "issues": [
    {
      "severity": "critical | high | medium | low",
      "category": "continuity | setting | character | timeline | logic",
      "location": "第N段 或 具体引用",
      "description": "问题描述",
      "evidence": "原文引用 vs 数据记录",
      "fix_hint": "修复方向",
      "blocking": true
    }
  ],
  "issues_count": 1,
  "blocking_count": 1,
  "has_blocking": true,
  "dimension_results": [
    {"dimension": "setting", "conclusion": "pass"},
    {"dimension": "timeline", "conclusion": "发现1个问题：上章黄昏→本章晨光，无时间流逝交代"},
    {"dimension": "continuity", "conclusion": "pass"},
    {"dimension": "character", "conclusion": "pass"},
    {"dimension": "logic", "conclusion": "pass"}
  ],
  "summary": "N个问题：X个阻断，Y个高优"
}
```

The `dimension_results` field must explicitly cover all five dimensions (`setting`, `timeline`, `continuity`, `character`, `logic`), even if no issues are found (in which case `conclusion` is "pass"). The `category` field for issues will only use these five values.

Sources: [webnovel-writer/agents/reviewer.md:94-122](), [webnovel-writer/agents/reviewer.md:124-126]()

---

## Pacing Checker (Integrated into Reviewer)

While not a standalone agent in the provided `reviewer.md`, pacing checks are a critical part of the review process. The `reviewer` agent's `category` enum includes `pacing`, indicating that pacing issues can be identified and reported. The `webnovel-plan` skill's "Strand Weave Pacing System" defines the rhythm control.

### Strand Classification and Thresholds

The Strand Weave Pacing System defines three types of narrative strands: Quest, Fire, and Constellation.

| Strand | Indicator | Max Absence | Impact of Violation |
|--------|-----------|-------------|---------------------|
| **Quest** | Combat/Tasks/Leveling | 5 chapters (consecutive) | Reader fatigue (overload) |
| **Fire** | Relationships/Emotion | 10 chapters | Character stagnation |
| **Constellation** | Worldview/Factions | 15 chapters | Shallow world-building |

Sources: [webnovel-writer/references/review/blocking-override-guidelines.md:30-32]() (mentions pacing deviation as an overrideable issue)

### Implementation Logic

The `reviewer` agent can identify pacing issues, such as a chapter being too slow or too fast, and report them with `category: pacing`. These are typically considered `soft suggestions` and can be overridden by the user if the pacing deviation is intentional (e.g., a transitional chapter).

Sources: [webnovel-writer/references/review/blocking-override-guidelines.md:30-32]()

---

## Reader-pull Checker (Implicit in Reviewer)

The concept of "Reader-pull" is crucial for reader engagement. While not explicitly defined as a separate agent in `reviewer.md`, the `reviewer` agent's `logic` and `continuity` checks can indirectly cover aspects of reader-pull, such as whether hooks are responded to or if there's a clear causal chain. The `webnovel-plan` skill also distinguishes between "Plot Signal vs Spoiler" to manage reader anticipation.

### Constraint Hierarchy

The `deconstruction-agent` (used during `webnovel-init`) identifies "reader promise" and "opening hook patterns," which are foundational to reader-pull. The `webnovel-plan` skill emphasizes that outlines should provide "signals" rather than "spoilers" to maintain reader engagement.

Sources: [webnovel-writer/agents/deconstruction-agent.md:16-18](), [webnovel-writer/references/outlining/plot-signal-vs-spoiler.md:13-17]()

### Override Contract and Debt

The `blocking-override-guidelines.md` document mentions that issues related to "pacing deviation" can be considered for override. This implies that if a chapter intentionally deviates from optimal reader-pull mechanics (e.g., a slow chapter for setup), it might be flagged but allowed to proceed with user confirmation.

Sources: [webnovel-writer/references/review/blocking-override-guidelines.md:30-32]()

---

# Page: Data Management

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

# Page: state.json Schema

# state.json Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/templates/output/state-schema.md

</details>



## Purpose and Scope

This document provides a complete reference for the `state.json` file structure in the webnovel-writer v5.1 architecture. It covers all top-level fields, their data types, purposes, and relationships to other system components.

**Related pages:**
- For SQLite-stored data (entities, aliases, state changes, relationships), see index.db Schema (v5.1)
- For how StateManager manages concurrent writes to state.json, see StateManager and Concurrency Control
- For the v5.1 storage migration rationale, see Storage System (v5.1)

## v5.1 Architecture: Lightweight State

In v5.1, `state.json` has been **dramatically reduced** from a monolithic data store to a **lightweight runtime state file**. Heavy structured data (entities, aliases, state changes, relationships) has been migrated to `index.db` (SQLite) to prevent file bloat and token overflow [templates/output/state-schema.md:1-5]().

### Design Philosophy

```mermaid
graph LR
    subgraph "Pre-v5.1 (DEPRECATED)"
        OLD["state.json<br/>50KB-500KB"]
        OLD --> BLOAT1["entities_v3<br/>All entity data"]
        OLD --> BLOAT2["alias_index<br/>All aliases"]
        OLD --> BLOAT3["state_changes<br/>All history"]
        OLD --> BLOAT4["structured_relationships<br/>All relationships"]
    end
    
    subgraph "v5.1 (CURRENT)"
        NEW["state.json<br/>&lt;5KB"]
        NEW --> KEEP1["project_info<br/>Project metadata"]
        NEW --> KEEP2["progress<br/>Runtime metadata"]
        NEW --> KEEP3["protagonist_state<br/>Quick access snapshot"]
        NEW --> KEEP4["plot_threads<br/>Active storylines"]
        NEW --> KEEP5["strand_tracker<br/>Pacing rhythm"]
        NEW --> KEEP6["chapter_meta<br/>Hook/Pattern/Ending"]
        NEW --> KEEP7["disambiguation_warnings<br/>Low-confidence matches"]
        NEW --> KEEP8["disambiguation_pending<br/>Pending disambiguation"]
        NEW --> KEEP9["world_settings<br/>High-level settings"]
        NEW --> KEEP10["review_checkpoints<br/>Review reports"]
        NEW --> KEEP11["relationships<br/>Legacy/Compatibility"]
        
        DB[("index.db<br/>SQLite")]
        DB --> DATA1["entities table"]
        DB --> DATA2["aliases table"]
        DB --> DATA3["state_changes table"]
        DB --> DATA4["relationships table"]
    end
    
    OLD -.Migration.-> NEW
    OLD -.Migration.-> DB
    
    BLOAT1 & BLOAT2 & BLOAT3 & BLOAT4 -.Moved to.-> DB
```

Sources: [templates/output/state-schema.md:1-5](), [scripts/data_modules/state_manager.py:200-202](), [scripts/init_project.py:137-138]()

### What Stays in state.json (v5.1)

| Category | Field | Purpose | Typical Size |
|----------|-------|---------|--------------|
| **Metadata** | `project_info` | Title, genre, target words/chapters [templates/output/state-schema.md:9-14]() | ~200 bytes |
| **Progress** | `progress` | Current chapter, volumes completed, planned ranges [templates/output/state-schema.md:15-24]() | ~300 bytes |
| **Protagonist** | `protagonist_state` | Fast-access snapshot of realm, location, and golden finger [templates/output/state-schema.md:25-30]() | ~500 bytes |
| **Narrative** | `plot_threads` | Active storylines and foreshadowing [templates/output/state-schema.md:48-51]() | ~1-2KB |
| **Pacing** | `strand_tracker` | Quest/Fire/Constellation rhythm tracking [templates/output/state-schema.md:40-47]() | ~300 bytes |
| **Chapter Meta** | `chapter_meta` | Hooks, emotional rhythm, and ending context per chapter [templates/output/state-schema.md:54-65]() | ~1KB per 10 chapters |
| **Alerts** | `disambiguation_warnings` | Recent low-confidence entity matches [templates/output/state-schema.md:52]() | ~500 bytes |
| **Alerts** | `disambiguation_pending` | Entities pending manual disambiguation [scripts/data_modules/state_manager.py:207]() | ~500 bytes |
| **Settings** | `world_settings` | High-level world settings (power system, factions, locations) [scripts/data_modules/state_manager.py:184]() | ~500 bytes |
| **Reviews** | `review_checkpoints` | Records of past review reports [templates/output/state-schema.md:44-46]() | ~100 bytes |
| **Compatibility** | `relationships` | Legacy field, now primarily for `update_state.py` compatibility [scripts/init_project.py:144]() | ~100 bytes |

Sources: [templates/output/state-schema.md:7-66](), [scripts/data_modules/state_manager.py:170-210](), [scripts/init_project.py:141-161]()

---

## Complete Field Reference

### Top-Level Schema

```mermaid
graph TD
    ROOT["state.json<br/>(Dict)"]
    
    ROOT --> F1["project_info<br/>Dict"]
    ROOT --> F2["progress<br/>Dict"]
    ROOT --> F3["protagonist_state<br/>Dict"]
    ROOT --> F4["relationships<br/>Dict"]
    ROOT --> F5["world_settings<br/>Dict"]
    ROOT --> F6["review_checkpoints<br/>List"]
    ROOT --> F7["strand_tracker<br/>Dict"]
    ROOT --> F8["plot_threads<br/>Dict"]
    ROOT --> F9["disambiguation_warnings<br/>List"]
    ROOT --> F10["disambiguation_pending<br/>List"]
    ROOT --> F11["chapter_meta<br/>Dict[str, Dict]"]
    
    F2 --> F2A["current_chapter: int"]
    F2 --> F2B["total_words: int"]
    F2 --> F2C["last_updated: str"]
    F2 --> F2D["volumes_completed: List"]
    F2 --> F2E["current_volume: int"]
    F2 --> F2F["volumes_planned: List"]
    
    F3 --> F3A["name: str"]
    F3 --> F3B["power: Dict"]
    F3 --> F3C["location: Dict"]
    F3 --> F3D["golden_finger: Dict"]
    F3 --> F3E["attributes: Dict"]
    
    F5 --> F5A["power_system: List"]
    F5 --> F5B["factions: List"]
    F5 --> F5C["locations: List"]
    
    F7 --> F7A["last_quest_chapter: int"]
    F7 --> F7B["last_fire_chapter: int"]
    F7 --> F7C["last_constellation_chapter: int"]
    F7 --> F7D["current_dominant: str"]
    F7 --> F7E["chapters_since_switch: int"]
    F7 --> F7F["history: List"]
    
    F8 --> F8A["active_threads: List"]
    F8 --> F8B["foreshadowing: List"]
    
    F11 --> F11A["<chapter_num>: Dict"]
    F11A --> F11B["hook: Dict"]
    F11A --> F11C["pattern: Dict"]
    F11A --> F11D["ending: Dict"]
```

Sources: [templates/output/state-schema.md:7-73](), [scripts/data_modules/state_manager.py:170-210](), [scripts/init_project.py:141-180]()

---

### Field: `project_info`

**Type:** `Dict[str, Any]`

**Purpose:** Stores project-level metadata and targets.

**Schema:** [templates/output/state-schema.md:9-14]()
```json
{
  "title": "Example Novel",
  "genre": "修仙",
  "genre_label": "仙侠",
  "genre_tags": {
    "route": ["仙侠"],
    "trope": [],
    "format": [],
    "templates": ["仙侠"]
  },
  "target_words": 1000000,
  "target_chapters": 500
}
```
Sources: [templates/output/state-schema.md:9-18]()

---

### Field: `progress`

**Type:** `Dict[str, Any]`

**Purpose:** Tracks writing progress and volume planning.

**Schema:** [templates/output/state-schema.md:15-24]()
```json
{
  "current_chapter": 10,
  "total_words": 30000,
  "last_updated": "2026-02-01 10:30:00",
  "volumes_completed": [],
  "current_volume": 1,
  "volumes_planned": [
    {"volume": 1, "chapters_range": "1-100", "planned_at": "2026-02-01"}
  ],
  "chapter_status": {
    "1": "chapter_committed",
    "2": "chapter_drafted"
  }
}
```
The `chapter_status` sub-field tracks the workflow status of each chapter (e.g., `chapter_drafted`, `chapter_reviewed`, `chapter_committed`, `chapter_rejected`). This status is monotonic, meaning it can only advance in a predefined order, except when a chapter is `chapter_rejected`, allowing it to revert to `chapter_drafted` for rework [scripts/data_modules/state_manager.py:113-114](), [scripts/data_modules/tests/test_chapter_status.py:49-66]().

Sources: [templates/output/state-schema.md:15-29](), [scripts/data_modules/state_manager.py:113-114](), [scripts/data_modules/tests/test_chapter_status.py:49-66]()

---

### Field: `protagonist_state`

**Type:** `Dict[str, Any]`

**Purpose:** Fast-access snapshot of protagonist's current state. Synchronized from the `entities` table in `index.db` via `StateManager.sync_protagonist_from_entity()` and `StateManager.sync_protagonist_to_entity()` [scripts/data_modules/state_manager.py:600-630]().

**Schema:** [templates/output/state-schema.md:25-30]()
```json
{
  "name": "主角名",
  "power": {"realm": "筑基", "layer": 1, "bottleneck": "神识不足"},
  "location": {"current": "青云宗", "last_chapter": 9},
  "golden_finger": {"name": "神秘小鼎", "level": 2, "cooldown": 0, "skills": ["炼丹", "寻宝"]},
  "attributes": {"悟性": "超凡", "根骨": "上佳"}
}
```
Sources: [templates/output/state-schema.md:25-30](), [scripts/data_modules/state_manager.py:600-630](), [scripts/init_project.py:174-180]()

---

### Field: `relationships`

**Type:** `Dict[str, Any]`

**Purpose:** This field is largely deprecated in v5.1+ for storing structured relationships, which have moved to `index.db`. It is maintained for compatibility, particularly for `update_state.py` [scripts/init_project.py:144](). If it contains a list from older versions, it will be migrated to `structured_relationships` (which then moves to `index.db`) [scripts/data_modules/state_manager.py:175-182]().

**Schema:** [templates/output/state-schema.md:31]()
```json
{}
```
Sources: [templates/output/state-schema.md:31](), [scripts/data_modules/state_manager.py:175-182](), [scripts/init_project.py:144]()

---

### Field: `world_settings`

**Type:** `Dict[str, List]`

**Purpose:** Stores high-level, project-wide settings for power systems, factions, and locations.

**Schema:** [templates/output/state-schema.md:32-36]()
```json
{
  "power_system": ["灵气复苏", "修仙等级：炼气、筑基、金丹"],
  "factions": ["青云宗", "魔道联盟"],
  "locations": ["天元大陆", "东海"]
}
```
Sources: [templates/output/state-schema.md:32-36](), [scripts/data_modules/state_manager.py:184]()

---

### Field: `review_checkpoints`

**Type:** `List[Dict[str, Any]]`

**Purpose:** Records metadata about past review reports, allowing tracking of review history.

**Schema:** [templates/output/state-schema.md:44-46]()
```json
[
  {"chapters": "1-5", "report": "审查报告/第1-5章审查报告.md", "reviewed_at": "2026-02-26 20:00:00"}
]
```
Sources: [templates/output/state-schema.md:44-46](), [scripts/data_modules/state_manager.py:186]()

---

### Field: `strand_tracker`

**Type:** `Dict[str, Any]`

**Purpose:** Implements the Strand Weave Pacing System for rhythm control.

**Schema:** [templates/output/state-schema.md:40-47]()
```json
{
  "last_quest_chapter": 8,
  "last_fire_chapter": 10,
  "last_constellation_chapter": 5,
  "current_dominant": "fire",
  "chapters_since_switch": 2,
  "history": [
    {"chapter": 1, "dominant": "quest", "reason": "initial"},
    {"chapter": 5, "dominant": "fire", "reason": "major conflict"}
  ]
}
```

**Fields:**
| Key | Type | Description |
|-----|------|-------------|
| `last_quest_chapter` | `int` | Last chapter with Quest (任务线) dominance |
| `last_fire_chapter` | `int` | Last chapter with Fire (战火线) dominance |
| `last_constellation_chapter` | `int` | Last chapter with Constellation (星座线) dominance |
| `current_dominant` | `str` | Active strand: `quest`, `fire`, or `constellation` |
| `chapters_since_switch` | `int` | Number of chapters since the `current_dominant` strand was last switched |
| `history` | `List[Dict]` | A chronological record of dominant strand changes |

Sources: [templates/output/state-schema.md:40-47](), [scripts/data_modules/state_manager.py:188-198]()

---

### Field: `plot_threads`

**Type:** `Dict[str, List]`

**Purpose:** Manages active plot threads and foreshadowing elements.

**Schema:** [templates/output/state-schema.md:48-51]()
```json
{
  "active_threads": [
    {"id": "thread_001", "summary": "主角寻找失散的妹妹", "status": "进行中", "urgency": "高"},
    {"id": "thread_002", "summary": "宗门大比", "status": "即将开始", "urgency": "中"}
  ],
  "foreshadowing": [
    {"id": "fs_001", "content": "神秘老者赠予主角一枚玉佩", "chapter_planted": 5, "chapter_payoff_hint": 50, "status": "未兑现"}
  ]
}
```
Sources: [templates/output/state-schema.md:48-51](), [scripts/data_modules/state_manager.py:185]()

---

### Field: `disambiguation_warnings`

**Type:** `List[Dict[str, Any]]`

**Purpose:** Stores warnings for entity disambiguation where confidence was moderate, requiring potential manual review.

**Schema:** [templates/output/state-schema.md:52]()
```json
[
  {
    "chapter": 1,
    "mention": "宗主",
    "candidates": ["zongzhu_id", "lintian_id"],
    "suggested": "zongzhu_id",
    "confidence": 0.4,
    "warning": "消歧警告：'宗主' 匹配 'zongzhu_id' (0.4), 需人工确认"
  }
]
```
Sources: [templates/output/state-schema.md:52](), [scripts/data_modules/state_manager.py:204-205]()

---

### Field: `disambiguation_pending`

**Type:** `List[Dict[str, Any]]`

**Purpose:** Stores records of entity mentions that could not be confidently disambiguated and require manual intervention.

**Schema:** [scripts/data_modules/state_manager.py:207]()
```json
[
  {
    "chapter": 1,
    "mention": "神秘人",
    "candidates": [],
    "suggested": null,
    "confidence": 0.1,
    "warning": "消歧警告：'神秘人' 匹配失败，需人工处理"
  }
]
```
Sources: [scripts/data_modules/state_manager.py:207](), [scripts/data_modules/tests/test_state_manager_extra.py:87-107]()

---

### Field: `chapter_meta`

**Type:** `Dict[str, Dict]`

**Purpose:** Stores structural and emotional metadata for each chapter to ensure narrative continuity. The keys are zero-padded chapter numbers (e.g., "0001").

**Schema:** [templates/output/state-schema.md:54-65]()
```json
{
  "0001": {
    "hook": {"type": "危机钩", "content": "强敌登门", "strength": "strong"},
    "pattern": {
      "opening": "冲突开场",
      "hook": "危机钩",
      "emotion_rhythm": "低→高",
      "info_density": "medium"
    },
    "ending": {"time": "夜晚", "location": "宗门大殿", "emotion": "紧张"}
  }
}
```
Sources: [templates/output/state-schema.md:54-73](), [scripts/data_modules/state_manager.py:187]()

---

## Snapshot Management

The system uses `StateManager` to manage the `state.json` file, which includes loading, saving, and applying updates.

### State Management Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        SM["StateManager<br/>scripts/data_modules/state_manager.py"]
        SQLSM["SQLStateManager<br/>scripts/data_modules/sql_state_manager.py"]
        AU["atomic_write_json<br/>scripts/security_utils.py"]
        RL["read_json_safe<br/>scripts/security_utils.py"]
        FL["filelock.FileLock<br/>(state.json.lock)"]
    end
    
    subgraph "Natural Language Space"
        STATE_FILE["state.json"]
        LOCK_FILE["state.json.lock"]
        INDEX_DB["index.db<br/>(SQLite)"]
    end
    
    SM -- "init()" --> RL
    RL -- "reads" --> STATE_FILE
    SM -- "updates pending data" --> SM
    SM -- "save_state()" --> FL
    FL -- "acquires lock" --> LOCK_FILE
    FL -- "re-reads state" --> RL
    RL -- "reads" --> STATE_FILE
    SM -- "merges pending" --> SM
    SM -- "writes" --> AU
    AU -- "writes to" --> STATE_FILE
    SM -- "if enabled" --> SQLSM
    SQLSM -- "syncs data to" --> INDEX_DB
    FL -- "releases lock" --> LOCK_FILE
```

**Implementation Details:**
- **Concurrency Control:** `StateManager` uses `filelock.FileLock` to ensure atomic read-modify-write operations on `state.json`, preventing race conditions [scripts/data_modules/state_manager.py:127-127]().
- **Atomic Writes:** `security_utils.atomic_write_json` is used for safe file writes, ensuring data integrity even if the process crashes during write [scripts/data_modules/state_manager.py:41-42]().
- **SQLite Synchronization:** In v5.1+, `StateManager` integrates with `SQLStateManager` to dual-write relevant data to `index.db`, ensuring consistency between the lightweight `state.json` and the comprehensive SQLite database [scripts/data_modules/state_manager.py:130-136]().
- **Schema Evolution:** `_ensure_state_schema` method ensures that `state.json` always contains the necessary fields, handling migrations from older formats [scripts/data_modules/state_manager.py:165-210]().

Sources: [scripts/data_modules/state_manager.py:106-161](), [scripts/data_modules/state_manager.py:165-210](), [scripts/data_modules/state_manager.py:127-127](), [scripts/data_modules/state_manager.py:41-42]()

## Summary Table: Data Distribution (v5.1)

| Data Type | state.json | index.db (SQLite) |
|-----------|------------|-------------------|
| **Entities** | Snapshot (Protagonist only) | Full structured records (`entities` table) |
| **Aliases** | None | Full mapping table (`aliases` table) |
| **History** | None | Full state_changes table (`state_changes` table) |
| **Relationships** | Legacy/Compatibility field | Structured graph (`relationships` table) |
| **Progress** | Current chapter/volume, chapter status | Chapter index & word counts (`chapters` table) |
| **Pacing** | Active strand trackers | Review metrics & scores (`review_metrics` table), debt tracking (`chase_debt`, `debt_events`) |
| **Chapter Meta** | Hook, pattern, ending per chapter | Chapter summary, characters, location (`chapters` table) |
| **Disambiguation** | Warnings and pending items | None (these are transient UI concerns) |
| **World Settings** | High-level power system, factions, locations | None (these are high-level narrative settings) |

Sources: [templates/output/state-schema.md:1-5](), [scripts/data_modules/state_manager.py:170-210](), [scripts/data_modules/index_manager.py:247-340]()

---

# Page: index.db Schema (v5.1)

# index.db Schema (v5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/chapter_commit_schema.py
- webnovel-writer/scripts/data_modules/event_log_store.py
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/override_ledger_service.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_commit_schema.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_event_log_store.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



This document specifies the SQLite database schema for `index.db`, which stores structured entity data, relationships, aliases, state history, and indexing metadata for webnovel projects. The v5.1 architecture migrated heavy structured data from `state.json` to SQLite to address token explosion and enable indexed queries.

For runtime state management and persistence APIs, see [3.3 StateManager and Concurrency Control](). For the lightweight JSON complement to this database, see [6.1 state.json Schema](). For vector embeddings and RAG retrieval, see [6.3 vectors.db and RAG System]().

---

## Purpose and Architecture

### v5.1 Storage Migration

The v5.1 release introduced a **hybrid SQLite+JSON architecture** to replace the monolithic JSON approach. Previously, all entity data, aliases, state changes, and relationships were stored in `state.json`, causing performance degradation as projects grew.

The `index.db` database solves these issues by:
- **Indexed queries**: Sub-millisecond lookups via SQLite B-tree indexes.
- **Normalized schema**: Separate tables for entities, aliases, and relationships with foreign keys [scripts/data_modules/index_manager.py:245-340]().
- **Atomic transactions**: ACID guarantees for concurrent writes.
- **Efficient filtering**: SQL WHERE clauses replace manual JSON traversal.
- **Observability**: Dedicated tables for tracking tool calls, review metrics, and invalid facts [scripts/data_modules/index_manager.py:400-430]().

### Mixin Architecture of IndexManager

The `IndexManager` class [scripts/data_modules/index_manager.py:231-231]() (and its CLI entry point in `webnovel.py`) is implemented using a mixin pattern to segregate responsibilities:
- **IndexChapterMixin**: Manages `chapters` and `scenes` tables.
- **IndexEntityMixin**: Handles `entities`, `aliases`, and `appearances`.
- **IndexDebtMixin**: Manages `chase_debt`, `debt_events`, and `override_contracts` (v5.3).
- **IndexReadingMixin**: Tracks `chapter_reading_power`.
- **IndexObservabilityMixin**: Handles `invalid_facts`, `tool_call_stats`, and `review_metrics` (v5.4).

Sources: [scripts/data_modules/index_manager.py:29-33](), [scripts/data_modules/index_manager.py:231-231]()

---

## Database Location and Access

The database file is located at:
```
<project_root>/.webnovel/index.db
```

### System Integration Diagram
This diagram bridges the "Natural Language Space" of user commands to the "Code Entity Space" of the database management system.

```mermaid
graph TD
    subgraph "User Commands (Skills)"
        W["webnovel-write"]
        Q["webnovel-query"]
    end

    subgraph "Code Entry Space (scripts/data_modules/)"
        WN["webnovel.py (Unified CLI)"]
        IM["IndexManager (SQL Logic)"]
    end

    subgraph "Storage Layer"
        IDB[(".webnovel/index.db (SQLite)")]
    end

    W -- "calls" --> WN
    Q -- "calls" --> WN
    WN -- "instantiates" --> IM
    IM -- "executes SQL on" --> IDB
```
Sources: [scripts/data_modules/webnovel.py:4-21]()

---

## Schema Overview

### Entity-Relationship Diagram

```mermaid
erDiagram
    entities ||--o{ aliases : "has many"
    entities ||--o{ state_changes : "tracks history"
    entities ||--o{ relationships : "source/target"
    entities ||--o{ appearances : "mentions in"
    entities ||--o{ invalid_facts : "related to"

    chapters ||--o{ scenes : "contains"
    chapters ||--o{ appearances : "context"
    chapters ||--o{ state_changes : "triggers"
    chapters ||--o{ chapter_index : "metadata for"
    chapters ||--o{ foreshadowing_index : "contains"
    chapters ||--o{ chapter_reading_power : "metrics for"
    chapters ||--o{ override_contracts : "related to"
    chapters ||--o{ review_metrics : "metrics for"
    chapters ||--o{ writing_checklist_scores : "scores for"
    chapters ||--o{ story_events : "contains"

    chase_debt ||--o{ debt_events : "history"
    chase_debt ||--o{ override_contracts : "linked to"

    override_contracts ||--o{ debt_events : "triggers"

    entities {
        TEXT id PK
        TEXT type
        TEXT canonical_name
        TEXT tier
        TEXT desc
        TEXT current_json
        INTEGER first_appearance
        INTEGER last_appearance
        BOOLEAN is_protagonist
        BOOLEAN is_archived
    }

    chapters {
        INTEGER chapter PK
        TEXT title
        TEXT location
        INTEGER word_count
        TEXT characters
        TEXT summary
        TIMESTAMP created_at
    }

    scenes {
        INTEGER id PK
        INTEGER chapter FK
        INTEGER scene_index
        INTEGER start_line
        INTEGER end_line
        TEXT location
        TEXT summary
        TEXT characters
        TIMESTAMP created_at
    }

    aliases {
        TEXT alias PK
        TEXT entity_id FK
        TEXT entity_type
        TEXT canonical_name
        TIMESTAMP created_at
    }

    state_changes {
        INTEGER id PK
        TEXT entity_id FK
        TEXT field
        TEXT old_value
        TEXT new_value
        TEXT reason
        INTEGER chapter FK
        TIMESTAMP timestamp
    }

    relationships {
        INTEGER id PK
        TEXT from_entity FK
        TEXT to_entity FK
        TEXT type
        TEXT description
        INTEGER chapter FK
        TIMESTAMP created_at
    }

    appearances {
        INTEGER id PK
        TEXT entity_id FK
        INTEGER chapter FK
        INTEGER scene_index
        TEXT mention
        REAL confidence
        TIMESTAMP created_at
    }

    chapter_index {
        INTEGER chapter PK
        TEXT title
        TEXT summary
        TEXT characters_json
        TEXT locations_json
        TEXT plot_points_json
        TEXT themes_json
        TEXT keywords_json
        TEXT chapter_file_path
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    foreshadowing_index {
        INTEGER id PK
        INTEGER chapter FK
        TEXT event_type
        TEXT description
        TEXT trigger_condition
        TEXT resolution_chapter
        TEXT status
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    chase_debt {
        INTEGER id PK
        TEXT debt_type
        REAL original_amount
        REAL current_amount
        REAL interest_rate
        INTEGER source_chapter FK
        INTEGER due_chapter
        INTEGER override_contract_id FK
        TEXT status
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    debt_events {
        INTEGER id PK
        INTEGER debt_id FK
        TEXT event_type
        REAL amount
        INTEGER chapter FK
        TEXT note
        TIMESTAMP timestamp
    }

    chapter_reading_power {
        INTEGER chapter PK
        TEXT hook_type
        TEXT hook_strength
        TEXT coolpoint_patterns_json
        TEXT micropayoffs_json
        TEXT hard_violations_json
        TEXT soft_suggestions_json
        BOOLEAN is_transition
        INTEGER override_count
        REAL debt_balance
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    override_contracts {
        INTEGER id PK
        INTEGER chapter FK
        TEXT constraint_type
        TEXT constraint_id
        TEXT rationale_type
        TEXT rationale_text
        TEXT payback_plan
        INTEGER due_chapter
        TEXT status
        TEXT record_type
        TEXT field
        TEXT base_value
        TEXT override_value
        TEXT source_level
        TEXT reason_tag
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    invalid_facts {
        INTEGER id PK
        TEXT fact_hash UNIQUE
        TEXT fact_content
        TEXT source_chapter
        TEXT invalidation_reason
        TEXT status
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    tool_call_stats {
        INTEGER id PK
        TEXT tool_name
        TEXT call_type
        INTEGER chapter
        BOOLEAN success
        TEXT error_message
        REAL duration_ms
        TEXT input_hash
        TEXT output_hash
        TIMESTAMP timestamp
    }

    review_metrics {
        INTEGER id PK
        INTEGER start_chapter
        INTEGER end_chapter
        REAL overall_score
        TEXT dimension_scores_json
        TEXT severity_counts_json
        TEXT critical_issues_json
        TEXT report_file
        TEXT notes
        TIMESTAMP created_at
    }

    writing_checklist_scores {
        INTEGER chapter PK
        TEXT template
        INTEGER total_items
        INTEGER required_items
        INTEGER completed_items
        INTEGER completed_required
        REAL total_weight
        REAL completed_weight
        REAL completion_rate
        REAL score
        TEXT score_breakdown_json
        TEXT pending_items_json
        TEXT source
        TEXT notes
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    story_events {
        INTEGER id PK
        TEXT event_id UNIQUE
        INTEGER chapter FK
        TEXT event_type
        TEXT subject
        TEXT payload_json
        TIMESTAMP created_at
    }
```
Sources: [scripts/data_modules/index_manager.py:245-430](), [scripts/data_modules/event_log_store.py:111-122]()

---

## Table Schemas

### 1. Core Entity Tables

#### `entities` Table
Stores the canonical state of all identified characters, locations, items, and factions [scripts/data_modules/index_manager.py:290-300]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT (PK) | Unique identifier (e.g., pinyin/English ID). |
| `type` | TEXT | Category (角色, 地点, 物品, 招式, 势力). |
| `canonical_name` | TEXT | The primary name used in the novel. |
| `tier` | TEXT | Importance level (核心/重要/次要/装饰). |
| `desc` | TEXT | Description of the entity. |
| `current_json` | TEXT | Full state snapshot as a JSON string. |
| `first_appearance` | INTEGER | Chapter number of first appearance. |
| `last_appearance` | INTEGER | Chapter number of last appearance. |
| `is_protagonist` | BOOLEAN | True if the entity is the protagonist. |
| `is_archived` | BOOLEAN | True if the entity is archived. |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `aliases` Table
Supports one-to-many name mapping for disambiguation [scripts/data_modules/index_manager.py:302-308]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `alias` | TEXT (PK) | The alternative name or nickname. |
| `entity_id` | TEXT (FK) | Reference to `entities.id`. |
| `entity_type` | TEXT | Type of the entity (e.g., 角色). |
| `canonical_name` | TEXT | Canonical name of the entity. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

### 2. Narrative Tracking Tables

#### `state_changes` Table
Logs every modification to an entity's state over time [scripts/data_modules/index_manager.py:310-319]().
- **Key Fields**: `field` (the attribute changed), `old_value`, `new_value`, and `reason` (narrative justification).

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `entity_id` | TEXT (FK) | ID of the entity whose state changed. |
| `field` | TEXT | The field that was changed. |
| `old_value` | TEXT | The value before the change. |
| `new_value` | TEXT | The value after the change. |
| `reason` | TEXT | The reason for the state change. |
| `chapter` | INTEGER (FK) | Chapter number where the change occurred. |
| `timestamp` | TIMESTAMP | Timestamp of the state change. |

#### `relationships` Table
Directed graph of connections between entities [scripts/data_modules/index_manager.py:321-329]().
- **Key Fields**: `from_entity`, `to_entity`, `type` (e.g., 师徒, 敌对), and `chapter`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `from_entity` | TEXT (FK) | ID of the source entity. |
| `to_entity` | TEXT (FK) | ID of the target entity. |
| `type` | TEXT | Type of relationship (e.g., 师徒, 敌对). |
| `description` | TEXT | Description of the relationship. |
| `chapter` | INTEGER (FK) | Chapter number where the relationship was established/changed. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

#### `chapters` Table
Stores metadata for each chapter [scripts/data_modules/index_manager.py:245-255]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `chapter` | INTEGER (PK) | Chapter number. |
| `title` | TEXT | Chapter title. |
| `location` | TEXT | Primary location of the chapter. |
| `word_count` | INTEGER | Word count of the chapter. |
| `characters` | TEXT | JSON array of main characters in the chapter. |
| `summary` | TEXT | Summary of the chapter. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

#### `scenes` Table
Breaks down chapters into smaller narrative units [scripts/data_modules/index_manager.py:257-267]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `chapter` | INTEGER (FK) | Chapter number. |
| `scene_index` | INTEGER | Index of the scene within the chapter. |
| `start_line` | INTEGER | Starting line number of the scene. |
| `end_line` | INTEGER | Ending line number of the scene. |
| `location` | TEXT | Primary location of the scene. |
| `summary` | TEXT | Summary of the scene. |
| `characters` | TEXT | JSON array of characters in the scene. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

#### `appearances` Table
Records when an entity appears in a chapter/scene [scripts/data_modules/index_manager.py:331-339]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `entity_id` | TEXT (FK) | ID of the entity that appeared. |
| `chapter` | INTEGER (FK) | Chapter number where the appearance occurred. |
| `scene_index` | INTEGER | Scene index within the chapter. |
| `mention` | TEXT | The specific mention of the entity (e.g., "萧炎", "他"). |
| `confidence` | REAL | Confidence score of the entity linking. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

#### `chapter_index` Table
Provides a comprehensive index for chapter content [scripts/data_modules/index_manager.py:341-353]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `chapter` | INTEGER (PK) | Chapter number. |
| `title` | TEXT | Chapter title. |
| `summary` | TEXT | Detailed summary of the chapter. |
| `characters_json` | TEXT | JSON array of all characters mentioned. |
| `locations_json` | TEXT | JSON array of all locations mentioned. |
| `plot_points_json` | TEXT | JSON array of key plot points. |
| `themes_json` | TEXT | JSON array of themes present. |
| `keywords_json` | TEXT | JSON array of keywords. |
| `chapter_file_path` | TEXT | Path to the chapter's markdown file. |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `foreshadowing_index` Table
Tracks foreshadowing events and their resolution [scripts/data_modules/index_manager.py:355-366]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `chapter` | INTEGER (FK) | Chapter where the foreshadowing was introduced. |
| `event_type` | TEXT | Type of foreshadowing event (e.g., "mystery", "promise"). |
| `description` | TEXT | Description of the foreshadowed event. |
| `trigger_condition` | TEXT | Conditions for the event to be triggered. |
| `resolution_chapter` | TEXT | Chapter where the foreshadowing was resolved (or "pending"). |
| `status` | TEXT | Current status (e.g., "active", "resolved", "decayed"). |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `story_events` Table
Mirrors story events from `EventLogStore` for quick querying [scripts/data_modules/event_log_store.py:111-122]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `event_id` | TEXT (UNIQUE) | Unique identifier for the event. |
| `chapter` | INTEGER (FK) | Chapter number where the event occurred. |
| `event_type` | TEXT | Type of story event (e.g., `open_loop_created`, `promise_created`). |
| `subject` | TEXT | Main subject of the event. |
| `payload_json` | TEXT | JSON string containing additional event details. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

### 3. Reading Power and Debt (v5.3)
These tables track "Reader Pull" and narrative "debts" (unresolved foreshadowing or promises).

#### `chase_debt` Table
Tracks outstanding narrative hooks or "debts" [scripts/data_modules/index_manager.py:368-380]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `debt_type` | TEXT | Type of debt (e.g., `hook_strength`, `micropayoff`, `coolpoint`). |
| `original_amount` | REAL | Initial amount of the debt. |
| `current_amount` | REAL | Current amount of the debt (including interest). |
| `interest_rate` | REAL | Interest rate per chapter. |
| `source_chapter` | INTEGER (FK) | Chapter where the debt was incurred. |
| `due_chapter` | INTEGER | Chapter by which the debt should be resolved. |
| `override_contract_id` | INTEGER (FK) | ID of the associated `override_contracts` entry. |
| `status` | TEXT | Current status (e.g., `active`, `paid`, `overdue`, `written_off`). |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `debt_events` Table
Logs events related to `chase_debt` entries [scripts/data_modules/index_manager.py:382-391]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `debt_id` | INTEGER (FK) | ID of the associated `chase_debt`. |
| `event_type` | TEXT | Type of event (e.g., `created`, `interest_accrued`, `partial_payment`). |
| `amount` | REAL | Amount involved in the event. |
| `chapter` | INTEGER (FK) | Chapter number where the event occurred. |
| `note` | TEXT | Additional notes for the event. |
| `timestamp` | TIMESTAMP | Timestamp of the event. |

#### `chapter_reading_power` Table
Stores metrics related to a chapter's "reading power" or engagement [scripts/data_modules/index_manager.py:393-404]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `chapter` | INTEGER (PK) | Chapter number. |
| `hook_type` | TEXT | Type of hook at the end of the chapter. |
| `hook_strength` | TEXT | Strength of the hook (`strong`, `medium`, `weak`). |
| `coolpoint_patterns_json` | TEXT | JSON array of cool-point patterns used. |
| `micropayoffs_json` | TEXT | JSON array of micro-payoffs delivered. |
| `hard_violations_json` | TEXT | JSON array of hard constraint violations. |
| `soft_suggestions_json` | TEXT | JSON array of soft suggestions. |
| `is_transition` | BOOLEAN | True if the chapter is a transitional chapter. |
| `override_count` | INTEGER | Number of `override_contracts` for this chapter. |
| `debt_balance` | REAL | Current outstanding debt balance for this chapter. |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `override_contracts` Table
Records specific AI instructions that override default logic for certain plot arcs [scripts/data_modules/index_manager.py:406-424]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `chapter` | INTEGER (FK) | Chapter where the contract was created. |
| `constraint_type` | TEXT | Type of constraint (e.g., `SOFT_HOOK_STRENGTH`). |
| `constraint_id` | TEXT | Specific identifier for the constraint. |
| `rationale_type` | TEXT | Type of rationale (e.g., `TRANSITIONAL_SETUP`). |
| `rationale_text` | TEXT | Detailed explanation for the override. |
| `payback_plan` | TEXT | Description of how the override will be resolved. |
| `due_chapter` | INTEGER | Chapter by which the override should be resolved. |
| `status` | TEXT | Current status (`pending`, `fulfilled`, `overdue`, `cancelled`). |
| `record_type` | TEXT | Type of record (e.g., `soft_deviation`, `amend_proposal`). |
| `field` | TEXT | Field being overridden. |
| `base_value` | TEXT | Original value. |
| `override_value` | TEXT | Overridden value. |
| `source_level` | TEXT | Source of the override (e.g., `master`). |
| `reason_tag` | TEXT | Tag for the reason (e.g., `world_rule_broken`). |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

### 4. Observability and Metrics (v5.4)
Tables added to monitor system health and AI performance.

#### `invalid_facts` Table
Records of hallucinations or factual errors identified during review [scripts/data_modules/index_manager.py:426-430]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `fact_hash` | TEXT (UNIQUE) | Hash of the fact content for uniqueness. |
| `fact_content` | TEXT | The content of the invalid fact. |
| `source_chapter` | TEXT | Chapter(s) where the fact was observed. |
| `invalidation_reason` | TEXT | Reason why the fact is considered invalid. |
| `status` | TEXT | Status (`pending`, `confirmed`, `resolved`). |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

#### `tool_call_stats` Table
Performance tracking for LLM tool usage [scripts/data_modules/index_manager.py:432-444]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `tool_name` | TEXT | Name of the tool called. |
| `call_type` | TEXT | Type of call (e.g., `extraction`, `review`). |
| `chapter` | INTEGER | Chapter number related to the call. |
| `success` | BOOLEAN | True if the tool call was successful. |
| `error_message` | TEXT | Error message if the call failed. |
| `duration_ms` | REAL | Duration of the tool call in milliseconds. |
| `input_hash` | TEXT | Hash of the input payload. |
| `output_hash` | TEXT | Hash of the output payload. |
| `timestamp` | TIMESTAMP | Timestamp of the tool call. |

#### `review_metrics` Table
Scores from the 5-dimensional review gate [scripts/data_modules/index_manager.py:446-457]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Auto-incrementing primary key. |
| `start_chapter` | INTEGER | Starting chapter of the review. |
| `end_chapter` | INTEGER | Ending chapter of the review. |
| `overall_score` | REAL | Overall review score. |
| `dimension_scores_json` | TEXT | JSON object of scores per dimension. |
| `severity_counts_json` | TEXT | JSON object of issue counts by severity. |
| `critical_issues_json` | TEXT | JSON array of critical issues found. |
| `report_file` | TEXT | Path to the full review report file. |
| `notes` | TEXT | Additional notes for the review. |
| `created_at` | TIMESTAMP | Timestamp of creation. |

#### `writing_checklist_scores` Table
Records scores for writing checklists, typically from Context Contract v2 Phase F [scripts/data_modules/index_manager.py:459-475]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `chapter` | INTEGER (PK) | Chapter number. |
| `template` | TEXT | Template used for the checklist (e.g., `plot`). |
| `total_items` | INTEGER | Total items in the checklist. |
| `required_items` | INTEGER | Number of required items. |
| `completed_items` | INTEGER | Number of completed items. |
| `completed_required` | INTEGER | Number of completed required items. |
| `total_weight` | REAL | Total weight of all items. |
| `completed_weight` | REAL | Weight of completed items. |
| `completion_rate` | REAL | Completion rate. |
| `score` | REAL | Overall score. |
| `score_breakdown_json` | TEXT | JSON object of score breakdown. |
| `pending_items_json` | TEXT | JSON array of pending items. |
| `source` | TEXT | Source of the score (e.g., `context_manager`). |
| `notes` | TEXT | Additional notes. |
| `created_at` | TIMESTAMP | Timestamp of creation. |
| `updated_at` | TIMESTAMP | Timestamp of last update. |

---

## Data Flow: Extraction to Index

This diagram illustrates how the `Data Agent` processes a completed chapter and updates the `index.db`.

```mermaid
sequenceDiagram
    participant DA as Data Agent
    participant WN as webnovel.py
    participant IM as IndexManager
    participant DB as index.db

    DA->>WN: --project-root [PATH] index process-chapter --chapter [N]
    WN->>IM: process_chapter(chapter_data)
    IM->>DB: BEGIN TRANSACTION
    IM->>DB: INSERT INTO chapters ...
    IM->>DB: INSERT INTO scenes ...
    IM->>DB: UPDATE entities (upsert)
    IM->>DB: INSERT INTO state_changes ...
    IM->>DB: INSERT INTO aliases ...
    IM->>DB: INSERT INTO relationships ...
    IM->>DB: INSERT INTO appearances ...
    IM->>DB: INSERT INTO chapter_index ...
    IM->>DB: INSERT INTO foreshadowing_index ...
    IM->>DB: INSERT INTO chase_debt ...
    IM->>DB: INSERT INTO debt_events ...
    IM->>DB: INSERT INTO chapter_reading_power ...
    IM->>DB: INSERT INTO override_contracts ...
    IM->>DB: INSERT INTO invalid_facts ...
    IM->>DB: INSERT INTO tool_call_stats ...
    IM->>DB: INSERT INTO review_metrics ...
    IM->>DB: INSERT INTO writing_checklist_scores ...
    IM->>DB: INSERT INTO story_events ...
    IM->>DB: COMMIT
    DB-->>IM: Success
    IM-->>WN: Return Status
    WN-->>DA: Final Report
```
Sources: [scripts/data_modules/index_manager.py:245-475](), [scripts/data_modules/event_log_store.py:111-122]()

---

## Performance and Integrity

### Indexing Strategy
The `IndexManager` ensures fast retrieval by maintaining indexes on:
- `aliases(alias)` for name resolution [scripts/data_modules/index_manager.py:307-307]().
- `state_changes(entity_id, chapter)` for temporal state reconstruction [scripts/data_modules/index_manager.py:318-318]().
- `scenes(chapter, scene_index)` for RAG context assembly [scripts/data_modules/index_manager.py:266-266]().
- `story_events(chapter)` and `story_events(event_type)` for efficient event querying [scripts/data_modules/event_log_store.py:125-128]().

### Database Maintenance
The `webnovel` CLI provides tools for database health:
- `python webnovel.py index stats`: Provides a summary of all table counts and storage usage.
- `python webnovel.py preflight`: Validates that the database is accessible and the schema version is compatible.

Sources: [scripts/data_modules/index_manager.py:266-266](), [scripts/data_modules/index_manager.py:307-307](), [scripts/data_modules/index_manager.py:318-318](), [scripts/data_modules/event_log_store.py:125-128]()

---

# Page: vectors.db and RAG System

# vectors.db and RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/cli_args.py
- webnovel-writer/scripts/data_modules/index_entity_mixin.py
- webnovel-writer/scripts/data_modules/memory/store.py
- webnovel-writer/scripts/data_modules/rag_adapter.py
- webnovel-writer/scripts/data_modules/sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_project_locator.py
- webnovel-writer/scripts/data_modules/tests/test_projection_schema_compat.py
- webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py
- webnovel-writer/scripts/data_modules/vector_projection_writer.py
- webnovel-writer/scripts/project_locator.py

</details>



## Purpose and Scope

This document details the `vectors.db` SQLite database and the Retrieval-Augmented Generation (RAG) system used for semantic scene retrieval. The `vectors.db` stores vector embeddings of chapter scenes, summaries, events, and entity deltas to enable the Context Agent to retrieve historically relevant narrative content during chapter generation [scripts/data_modules/rag_adapter.py:4-11]().

The RAG system implements a hybrid retrieval pipeline combining Vector Semantic Search and BM25 Keyword Search, fused via Reciprocal Rank Fusion (RRF) and optionally reranked [scripts/data_modules/rag_adapter.py:10-11](). This design addresses the complementary weaknesses of pure semantic search and pure keyword search.

Sources: [scripts/data_modules/rag_adapter.py:4-11](), [scripts/data_modules/rag_adapter.py:68-75]()

---

## Database Schema and Storage

### vectors.db Structure

The `vectors.db` file is a SQLite database stored within the `.webnovel/` directory [scripts/data_modules/rag_adapter.py:139-142](). It uses a specialized schema to support parent-child relationships between summaries and specific scenes or events.

**RAG Schema and Dataclasses:**
The system utilizes the `SearchResult` dataclass to pass data between the retrieval pipeline and the agents [scripts/data_modules/rag_adapter.py:54-65]().

| Field | Type | Description |
|-------|------|-------------|
| `chunk_id` | `str` | Unique identifier (e.g., `ch0047_scene_...`) [scripts/data_modules/rag_adapter.py:57]() |
| `chapter` | `int` | Chapter number the chunk belongs to [scripts/data_modules/rag_adapter.py:58]() |
| `scene_index` | `int` | Sequential index (0 for summaries/events) [scripts/data_modules/rag_adapter.py:59]() |
| `content` | `str` | The actual text content of the chunk [scripts/data_modules/rag_adapter.py:60]() |
| `score` | `float` | Relevance score from the retrieval pipeline [scripts/data_modules/rag_adapter.py:61]() |
| `source` | `str` | "vector", "bm25", or "hybrid" [scripts/data_modules/rag_adapter.py:62]() |
| `chunk_type` | `str` | "summary", "scene", "event", or "entity_delta" [scripts/data_modules/vector_projection_writer.py:58-115]() |

**Schema Versioning:**
The system tracks `RAG_SCHEMA_VERSION` (currently `2`) in the `rag_schema_meta` table to manage migrations and ensure compatibility [scripts/data_modules/rag_adapter.py:40](), [scripts/data_modules/rag_adapter.py:187-204]().

### Mapping Code Entities to Storage

```mermaid
graph LR
    subgraph "vectors.db (SQLite Storage)"
        VDB["vectors.db"]
        VT["vectors table"]
        MT["rag_schema_meta table"]
        VDB --> VT
        VDB --> MT
        
        VT --> C1["chunk_id (PK)"]
        VT --> C2["chapter (INT)"]
        VT --> C3["embedding (BLOB)"]
        VT --> C4["chunk_type (TEXT)"]
        VT --> C5["parent_chunk_id (TEXT)"]
    end
    
    subgraph "Code Entity Space"
        VPW["VectorProjectionWriter"]
        RA["RAGAdapter"]
        SR["SearchResult (dataclass)"]
        
        VPW -- "collects chunks from" --> CP["commit_payload"]
        RA -- "queries" --> VT
        RA -- "instantiates" --> SR
    end
```

Sources: [scripts/data_modules/rag_adapter.py:40-51](), [scripts/data_modules/rag_adapter.py:154-171](), [scripts/data_modules/vector_projection_writer.py:44-61]()

---

## Data Ingestion and Projection

### VectorProjectionWriter

The `VectorProjectionWriter` is responsible for transforming chapter commit artifacts into indexable chunks [scripts/data_modules/vector_projection_writer.py:18-20](). It processes the `commit_payload` after a chapter is successfully written and accepted [scripts/data_modules/vector_projection_writer.py:22-24]().

**Chunk Types and Logic:**
1.  **Summary**: A high-level overview of the chapter (`chXXXX_summary`) [scripts/data_modules/vector_projection_writer.py:51-61]().
2.  **Scene**: Specific scenes within the chapter, often linked to the summary as a parent [scripts/data_modules/vector_projection_writer.py:109-118]().
3.  **Event**: Significant plot events (e.g., `power_breakthrough`) formatted into natural language [scripts/data_modules/vector_projection_writer.py:63-79]().
4.  **Entity Delta**: Changes to character or world states formatted for semantic search [scripts/data_modules/vector_projection_writer.py:81-97]().

**ID Stability:**
Chunk IDs are generated using a SHA-1 hash of the kind, chapter, and key to ensure stability even if the processing order changes [scripts/data_modules/vector_projection_writer.py:134-137]().

Sources: [scripts/data_modules/vector_projection_writer.py:22-42](), [scripts/data_modules/vector_projection_writer.py:134-137](), [scripts/data_modules/tests/test_vector_projection_writer.py:94-121]()

---

## Retrieval Pipeline

### Architecture and Flow

The `RAGAdapter` coordinates the hybrid retrieval process. It uses a `QueryRouter` to determine the best retrieval strategy (e.g., `hybrid`, `vector`, or `bm25`) [scripts/data_modules/rag_adapter.py:71-75]().

```mermaid
graph TB
    subgraph "Query Entry"
        QR["QueryRouter"]
    end

    subgraph "Retrieval Stage (RAGAdapter)"
        VS["Vector Search (Cosine)"]
        BS["BM25 Search (Keyword)"]
    end

    subgraph "Fusion & Scoring"
        RRF["Reciprocal Rank Fusion"]
    end

    QR -- "mode: hybrid" --> VS
    QR -- "mode: hybrid" --> BS
    VS -- "ranks" --> RRF
    BS -- "ranks" --> RRF
    RRF -- "SearchResult list" --> Final["Context Agent"]
```

**Degraded Mode:**
If the `EMBED_API_KEY` is missing or authentication fails (HTTP 401), the `RAGAdapter` sets a `degraded_mode_reason` and falls back to BM25-only retrieval to maintain system availability [scripts/data_modules/rag_adapter.py:83-89]().

Sources: [scripts/data_modules/rag_adapter.py:68-76](), [scripts/data_modules/rag_adapter.py:83-89]()

---

## Memory Integration

### ScratchpadManager

While `vectors.db` handles long-term semantic retrieval of plot history, the `ScratchpadManager` handles structured, short-term "working memory" in `memory_scratchpad.json` [scripts/data_modules/memory/store.py:4-6]().

**Key Features:**
- **Bucketing**: Categorizes memory into character states, story facts, world rules, etc [scripts/data_modules/memory/store.py:16-24]().
- **Status Management**: Items can be `active`, `outdated`, or `contradicted` [scripts/data_modules/memory/store.py:141-156]().
- **Compaction**: Automatically triggers the `compact_scratchpad` function when the item count exceeds the `memory_compactor_threshold` (default 500) to prevent context window overflow [scripts/data_modules/memory/store.py:50-55]().

Sources: [scripts/data_modules/memory/store.py:34-39](), [scripts/data_modules/memory/store.py:50-55](), [scripts/data_modules/memory/store.py:138-165]()

---

# Page: File System Structure

# File System Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/guides/commands.md
- docs/operations/operations.md
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/scripts/run_behavior_evals.py
- webnovel-writer/templates/output/state-schema.md

</details>



This document describes the project directory layout, file organization conventions, and the purpose of each directory created by the webnovel-writer system. It covers the distinction between the Workspace and Project roots, the volume layout vs. flat layout, and the implementation of chapter filename conventions.

---

## Workspace vs. Project Root

The system operates across four conceptual directory layers to support multi-project management and plugin isolation.

1.  **WORKSPACE_ROOT**: The top-level directory where Claude Code is active. It often contains multiple novel projects. [docs/operations.md:17-17]()
2.  **WORKSPACE_ROOT/.claude/**: Contains the workspace pointer file `.webnovel-current-project` which stores the absolute path to the active `PROJECT_ROOT`. [docs/operations.md:18-18](), [docs/operations.md:27-28]()
3.  **PROJECT_ROOT**: The specific novel project directory (e.g., `凡人资本论/`). This contains the `.webnovel/` data folder and the manuscript. [docs/operations.md:19-19](), [docs/operations.md:36-39]()
4.  **CLAUDE_PLUGIN_ROOT**: The location of the plugin's code (skills, agents, scripts), typically in the Claude plugin cache. [docs/operations.md:20-20](), [docs/operations.md:63-65]()

```mermaid
graph TD
    subgraph "Workspace Layer"
        WR["WORKSPACE_ROOT"]
        CL["WORKSPACE_ROOT/.claude/"]
        PTR[".webnovel-current-project"]
    end

    subgraph "Project Layer (PROJECT_ROOT)"
        PR["Novel Project A/"]
        WN[".webnovel/"]
        TEXT["正文/"]
        SET["设定集/"]
        OUT["大纲/"]
    end

    WR --> CL
    CL --> PTR
    PTR -. "Points to" .-> PR
    PR --> WN
    PR --> TEXT
    PR --> SET
    PR --> OUT

    subgraph "Code Entity Space"
        LOC["project_locator.py"]
        WRITE_PTR["write_current_project_pointer()"]
        INIT["init_project.py"]
    end

    PTR -- "Managed by" --> WRITE_PTR
    INIT -- "Creates" --> PR
```
**Diagram: Workspace Pointer and Project Resolution**
Sources: [docs/operations.md:13-32](), [scripts/init_project.py:32-32](), [scripts/init_project.py:214-222]()

---

## Directory Tree Overview

All novel projects follow a standardized layout designed to separate runtime state from human-readable content.

```mermaid
graph TB
    ROOT["PROJECT_ROOT"]
    
    ROOT --> WN[".webnovel/"]
    ROOT --> SS[".story-system/"]
    ROOT --> TEXT["正文/"]
    ROOT --> SETTINGS["设定集/"]
    ROOT --> OUTLINE["大纲/"]
    
    WN --> STATE["state.json<br/>(Slim state)"]
    WN --> INDEX["index.db<br/>(SQLite entities)"]
    WN --> VECTORS["vectors.db<br/>(RAG embeddings)"]
    WN --> LOGS["logs/run_last.log"]
    
    SS --> MASTER["MASTER_SETTING.json"]
    SS --> COMMITS["commits/*.commit.json"]
    
    TEXT --> VOL1["第1卷/"]
    VOL1 --> CH1["第0001章-标题.md"]
    
    SETTINGS --> CHARS["主角卡.md"]
    SETTINGS --> WORLD["世界观.md"]
    
    OUTLINE --> MASTER_OUT["总纲.md"]
```
**Diagram: Internal Project Layout**
Sources: [docs/operations.md:38-59](), [scripts/init_project.py:133-181](), [scripts/init_project.py:184-210]()

---

## Core Directories

### `.webnovel/` - Runtime and Read Models
This directory houses the system's "read-model" projections. In v5.1+, it uses a hybrid SQLite+JSON architecture to prevent `state.json` bloat. [scripts/init_project.py:133-140]()

*   **`state.json`**: Minimalist progress tracking, protagonist snapshots, and `strand_tracker` pacing data. [scripts/init_project.py:141-161](), [templates/output/state-schema.md:7-73]()
*   **`index.db`**: SQLite database containing entities, aliases, state changes, and chapter metadata. [docs/operations.md:42-42]()
*   **`vectors.db`**: SQLite database storing scene-level embeddings for RAG retrieval. [docs/operations.md:43-43]()
*   **`logs/run_last.log`**: Desensitized execution log for the most recent run, used for troubleshooting. [docs/operations.md:166-169]()

### `.story-system/` - Source of Truth
The "Mainline" source of truth. Unlike the `.webnovel/` directory which can be rebuilt, this contains the canonical history of the project. [docs/operations.md:7-9]()

*   **`MASTER_SETTING.json`**: The core project configuration and genre rules. [docs/operations.md:49-49]()
*   **`commits/`**: Contains accepted `CHAPTER_COMMIT` files which are the only entry point for facts. [docs/operations.md:8-8](), [docs/operations.md:53-53]()
*   **`events/`**: Raw event logs used for event chain health checks. [docs/operations.md:54-54](), [docs/operations.md:210-211]()

### `正文/` - The Manuscript
Contains the actual novel chapters. The system supports two layout modes:

1.  **Flat Layout**: Chapters are stored directly under `正文/` as `第0001章.md`.
2.  **Volume Layout**: Chapters are grouped into volume subdirectories (e.g., `正文/第1卷/`). [docs/operations.md:50-51]()

#### Chapter Filename Conventions
The system uses the convention `第{padded_num}章-{title}.md`.
*   **Padding**: Typically 4 digits (e.g., `0001`).
*   **Initialization**: The `init_project.py` script ensures these directories exist during setup. [scripts/init_project.py:7-14]()

---

### `设定集/` - Settings (The Physics)
Documents defining the world rules, power systems, and character profiles. [scripts/init_project.py:9-9]()

*   **`世界观.md`**: Core rules and environmental descriptions. [scripts/init_project.py:98-100]()
*   **`主角卡.md`**: Detailed profile for the protagonist. [scripts/init_project.py:24-24]()
*   **`主角组.md`**: Created only if `protagonist_structure` indicates multiple leads. [scripts/init_project.py:113-115](), [scripts/data_modules/tests/test_init_project_pruning.py:55-74]()

### `大纲/` - Outlines (The Law)
Hierarchical planning files that dictate plot progression.

*   **`总纲.md`**: The high-level master plot skeleton. [scripts/init_project.py:184-210]()
*   **`爽点规划.md`**: Cool-point distribution and pacing strategy. [scripts/data_modules/tests/test_init_project_pruning.py:29-29]()

---

## Data Flow and Implementation

The `init_project.py` script is the primary entry point for generating this structure. It uses a pruning strategy to avoid creating "dead" templates (e.g., skipping `女主卡.md` if the user specifies "No Heroine"). [scripts/data_modules/tests/test_init_project_pruning.py:8-33]()

| Component | Class/Function | Purpose |
| :--- | :--- | :--- |
| **State Init** | `_ensure_state_schema` | Bootstraps `state.json` with v5.1+ required fields. [scripts/init_project.py:133-181]() |
| **Outline Gen** | `_build_master_outline` | Generates the volume-based skeleton for `总纲.md`. [scripts/init_project.py:184-210]() |
| **Project Pointer** | `write_current_project_pointer` | Links the workspace to the new project root. [scripts/init_project.py:32-32]() |
| **Genre Logic** | `resolve_genre_input` | Normalizes genre names into canonical tags. [scripts/init_project.py:33-33]() |

```mermaid
sequenceDiagram
    participant U as User (/webnovel-init)
    participant I as init_project.py
    participant S as security_utils.py
    participant FS as File System

    U->>I: init_project(path, title, genre)
    I->>I: _ensure_state_schema()
    I->>S: atomic_write_json(".webnovel/state.json")
    S->>FS: Atomic write to disk
    I->>I: _build_master_outline()
    I->>FS: Create 大纲/总纲.md
    I->>FS: Create 设定集/世界观.md
    I->>I: write_current_project_pointer()
    I-->>U: Project Ready
```
**Diagram: Initialization Sequence**
Sources: [scripts/init_project.py:1-34](), [scripts/init_project.py:133-210](), [scripts/data_modules/tests/test_init_project_pruning.py:8-33]()

---

## Configuration and Environment
Project-specific behavior is controlled via `.env` files.

*   **Loading Order**: System Env > Project `.env` > Global `~/.claude/webnovel-writer/.env`.
*   **Template**: A `.env.example` is generated during initialization to guide RAG configuration. [docs/guides/commands.md:14-14]()

Sources: [docs/operations.md:1-60](), [scripts/init_project.py:1-210](), [docs/guides/commands.md:1-15]()

---

# Page: Projection Writers and Event Routing

# Projection Writers and Event Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/event_projection_router.py
- webnovel-writer/scripts/data_modules/index_entity_mixin.py
- webnovel-writer/scripts/data_modules/index_projection_writer.py
- webnovel-writer/scripts/data_modules/projection_log.py
- webnovel-writer/scripts/data_modules/projections.py
- webnovel-writer/scripts/data_modules/state_projection_writer.py
- webnovel-writer/scripts/data_modules/summary_projection_writer.py
- webnovel-writer/scripts/data_modules/tests/test_event_projection_router.py
- webnovel-writer/scripts/data_modules/tests/test_project_locator.py
- webnovel-writer/scripts/data_modules/tests/test_projection_schema_compat.py
- webnovel-writer/scripts/data_modules/tests/test_projection_writers.py
- webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py
- webnovel-writer/scripts/data_modules/vector_projection_writer.py
- webnovel-writer/scripts/project_locator.py

</details>



The projection writer subsystem is responsible for translating the unified `commit_payload` (generated by the Data Agent) into persistent updates across the various specialized storage layers of the webnovel project. It ensures that a single AI extraction event—such as a character leveling up—is correctly reflected in the `state.json` for immediate context, the `index.db` for relational tracking, and the `vectors.db` for future RAG retrieval.

### System Architecture and Data Flow

The projection process follows a "fan-out" pattern. When a chapter commit is finalized, the `ChapterCommitService` invokes the projection subsystem to distribute data [webnovel-writer/scripts/data_modules/tests/test_projection_writers.py:75-84]().

#### Projection Pipeline Diagram
The following diagram illustrates how the `EventProjectionRouter` coordinates the flow from the Data Agent's output to specific storage writers.

```mermaid
graph TD
    subgraph "Data Agent Output"
        DA["commit_payload (JSON)"]
    end

    subgraph "Routing Layer"
        Router["EventProjectionRouter"]
        Log["projection_log.jsonl"]
    end

    subgraph "Projection Writers"
        SPW["StateProjectionWriter"]
        IPW["IndexProjectionWriter"]
        VPW["VectorProjectionWriter"]
        MPW["MemoryProjectionWriter"]
        SumPW["SummaryProjectionWriter"]
    end

    subgraph "Storage Layer"
        StateFile["state.json"]
        IndexDB["index.db (SQLite)"]
        VectorDB["vectors.db (Chroma/SQLite)"]
        MemStore["memory_scratchpad.json"]
        SumDir[".webnovel/summaries/"]
    end

    DA --> Router
    Router -- "Accepted/Rejected Status" --> SPW
    Router -- "Route by Event Type" --> IPW
    Router -- "Route by Event Type" --> VPW
    Router -- "Route by Event Type" --> MPW
    Router -- "Route by Summary Text" --> SumPW

    SPW --> StateFile
    IPW --> IndexDB
    VPW --> VectorDB
    MPW --> MemStore
    SumPW --> SumDir
    
    SPW -.-> Log
    IPW -.-> Log
    VPW -.-> Log
```
**Sources:** [webnovel-writer/scripts/data_modules/event_projection_router.py:10-45](), [webnovel-writer/scripts/data_modules/state_projection_writer.py:49-118](), [webnovel-writer/scripts/data_modules/vector_projection_writer.py:18-42]()

---

### EventProjectionRouter

The `EventProjectionRouter` is the central dispatcher. It examines the `commit_payload` and determines which writers must be activated based on the `meta.status` and the specific types of events extracted [webnovel-writer/scripts/data_modules/event_projection_router.py:27-44]().

#### Routing Table
The router uses a static mapping to associate event types with storage targets:

| Event Type | Targets |
| :--- | :--- |
| `character_state_changed` | `state`, `memory`, `vector` |
| `power_breakthrough` | `state`, `memory`, `vector` |
| `relationship_changed` | `index`, `vector` |
| `world_rule_revealed` | `memory`, `vector` |
| `artifact_obtained` | `index`, `vector` |
| `open_loop_created` | `memory` |

**Sources:** [webnovel-writer/scripts/data_modules/event_projection_router.py:11-22]()

---

### Projection Writers Detail

#### 1. StateProjectionWriter
Updates the high-level `state.json`. It is unique because it handles both `accepted` and `rejected` commits.
- **Rejected Status:** Updates `progress.chapter_status` to `chapter_rejected` to prevent the workflow from proceeding [webnovel-writer/scripts/data_modules/state_projection_writer.py:59-65]().
- **Accepted Status:** Applies `state_deltas`, advances `current_chapter`, and recalculates `total_words` [webnovel-writer/scripts/data_modules/state_projection_writer.py:70-100]().
- **Concurrency:** Uses `filelock` and `atomic_write_json` to ensure the monolithic state file is not corrupted during simultaneous read/writes [webnovel-writer/scripts/data_modules/state_projection_writer.py:26-46]().

#### 2. IndexProjectionWriter
Interfaces with `IndexManager` to update the SQLite relational database. It records:
- **Chapter Metadata:** Title, location, and word count [webnovel-writer/scripts/data_modules/index_projection_writer.py:60-93]().
- **Scene Segmentation:** Chapter scenes with character participants and line ranges [webnovel-writer/scripts/data_modules/index_projection_writer.py:95-123]().
- **Entity Appearances:** Tracking which chapters a character or item appears in [webnovel-writer/scripts/data_modules/index_projection_writer.py:125-150]().

#### 3. VectorProjectionWriter
Converts extraction artifacts into text chunks for embedding.
- **Chunking Logic:** It generates unique `chunk_id`s for summaries, scenes, events, and entity deltas [webnovel-writer/scripts/data_modules/vector_projection_writer.py:44-120]().
- **Hierarchy:** Scene chunks are often linked to a parent `summary` chunk via `parent_chunk_id` to facilitate hierarchical RAG retrieval [webnovel-writer/scripts/data_modules/vector_projection_writer.py:110-118]().

#### 4. SummaryProjectionWriter
Writes a standalone Markdown file for each chapter in `.webnovel/summaries/chXXXX.md`. This provides a human-readable and LLM-friendly history of the plot [webnovel-writer/scripts/data_modules/summary_projection_writer.py:10-21]().

---

### Commit Payload Schema and Status Flow

The projection writers are designed to be resilient to schema variations (e.g., `field` vs `field_path`) and follow a strict status flow [webnovel-writer/scripts/data_modules/tests/test_projection_schema_compat.py:27-51]().

#### Status Lifecycle
1.  **Accepted:** All writers are triggered. The chapter is considered "canonical."
2.  **Rejected:** Only the `StateProjectionWriter` runs to mark the chapter as failed [webnovel-writer/scripts/data_modules/event_projection_router.py:30-32]().
3.  **Retry/Replay:** The system can re-run projections using the `projections` CLI if a specific writer (like the vector database) was offline during the initial commit.

#### Code Entity Mapping
The following diagram bridges the logical storage concepts to the Python classes and file paths.

```mermaid
classDiagram
    class EventProjectionRouter {
        +route(event) List
        +required_writers(payload) List
    }
    class StateProjectionWriter {
        +apply(payload) dict
        -state_path: Path
    }
    class IndexProjectionWriter {
        +apply(payload) dict
        -manager: IndexManager
    }
    class VectorProjectionWriter {
        +apply(payload) dict
        -_collect_chunks(payload) List
    }

    EventProjectionRouter ..> StateProjectionWriter : routes to
    EventProjectionRouter ..> IndexProjectionWriter : routes to
    EventProjectionRouter ..> VectorProjectionWriter : routes to

    StateProjectionWriter --|> ".webnovel/state.json" : writes
    IndexProjectionWriter --|> ".webnovel/index.db" : writes
    VectorProjectionWriter --|> ".webnovel/vectors.db" : writes
```
**Sources:** [webnovel-writer/scripts/data_modules/state_projection_writer.py:49-55](), [webnovel-writer/scripts/data_modules/index_projection_writer.py:20-28](), [webnovel-writer/scripts/data_modules/vector_projection_writer.py:18-22]()

---

### Observability and Replay

The outcome of every projection attempt is logged in `projection_log.jsonl`. This log tracks:
- **Writer Name:** (e.g., `vector`, `index`).
- **Applied Status:** Boolean indicating success.
- **Reason:** Error messages or "commit_rejected" [webnovel-writer/scripts/data_modules/vector_projection_writer.py:22-42]().

#### CLI Commands
- **Replay:** Users can force a replay of projections if data synchronization is lost.
- **Retry:** Specifically targets writers that returned `applied: False` in the log.

**Sources:** [webnovel-writer/scripts/data_modules/vector_projection_writer.py:30-42](), [webnovel-writer/scripts/data_modules/state_projection_writer.py:113-118]()

---

# Page: Design Patterns and Methodologies

# Design Patterns and Methodologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



**Purpose**: This page documents the narrative design frameworks and software engineering patterns that guide the `webnovel-writer` system. It bridges narrative theory (cool-point engineering, pacing control, information management) with technical implementation patterns (confidence-based decision trees, state machine workflows, and the "Three Laws" of anti-hallucination).

**Scope**: This page serves as a high-level overview. For deep technical details, refer to the child pages:
*   [Cool Points Design (爽点设计)](#7.1)
*   [Strand Weave Pacing System](#7.2)
*   [Information Asymmetry Design](#7.3)
*   [Genre Templates](#7.4)

---

## Narrative Design Patterns

The system systematizes creative writing through measurable metrics and structural constraints defined in the `reading-power-taxonomy.md` and `core-constraints.md` references.

### Cool-Point Engineering (爽点工程化)

Cool-points are the primary driver of reader satisfaction. The system identifies 6 core execution modes (e.g., "Flex & Counter", "Underdog Reveal") and 2 expansion modes ("Misunderstanding Elevation", "Identity Reveal"). It suggests a **30/40/30 formula** (Setup/Delivery/Aftermath) for structural balance.

The `High-point Checker` validates these moments against density thresholds. For details, see [Cool Points Design (爽点设计)](#7.1).

**Cool-Point Architecture Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        M1["Flex & Counter (装逼打脸)"]
        M2["Underdog Reveal (扮猪吃虎)"]
        M3["Misunderstanding Elevation (迪化误解)"]
        M4["Identity Reveal (身份掉马)"]
    end
    
    subgraph "Code Entity Space"
        TAX["Taxonomy Reference<br/>references/reading-power-taxonomy.md"]
        HPC["HighPointChecker Agent<br/>(Reviewer Sub-module)"]
        RM["ReviewResult<br/>scripts/data_modules/review_schema.py"]
    end
    
    M1 & M2 & M3 & M4 --> TAX
    TAX -- "Validation Rules" --> HPC
    HPC -- "Generates" --> RM
```
**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:159-226](), [webnovel-writer/references/reading-power-taxonomy.md:228-243]()

### Strand Weave Pacing System

Rhythm is controlled via the **Quest/Fire/Constellation** (Main Plot/Emotional/Worldbuilding) tri-strand model. The system enforces "Redlines" to prevent narrative stagnation (e.g., Quest主线 cannot exceed 5 consecutive chapters without a shift). These constraints are defined in `core-constraints.md`. For details, see [Strand Weave Pacing System](#7.2).

**Sources**: [webnovel-writer/references/shared/core-constraints.md:70-77]()

### Information Asymmetry and Micro-Fulfillment

The system manages the gap between reader knowledge and character knowledge. It uses a **Foreshadowing Debt** system to track "planted" vs "revealed" information, ensuring **Micro-fulfillments** (微兑现) — such as information, relationship, or resource gains — occur frequently enough to maintain engagement. For details, see [Information Asymmetry Design](#7.3).

**Sources**: [webnovel-writer/references/reading-power-taxonomy.md:245-264](), [webnovel-writer/references/shared/core-constraints.md:39-39]()

---

## Engineering Methodologies

### Anti-Hallucination "Three Laws"

The system enforces three core engineering principles to maintain consistency over hundreds of chapters, as defined in `core-constraints.md`.

| Law | Technical Implementation | Code Reference |
| :--- | :--- | :--- |
| **Outline is Law** | Context Agent assembles the "Task Book" from `大纲/` files. | [webnovel-writer/references/shared/core-constraints.md:21-21]() |
| **Setting is Physics** | All abilities/items must exist in `index.db` before use. | [webnovel-writer/references/shared/core-constraints.md:22-22]() |
| **Inventions Must Be Identified** | Data Agent extracts new entities after writing to update the graph. | [webnovel-writer/references/shared/core-constraints.md:23-23]() |

### Confidence-Based Data Chain

To prevent AI hallucinations from corrupting the knowledge graph, the `Data Agent` employs a tiered confidence system for entity extraction and disambiguation.

**Data Flow: Text to Knowledge Graph**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CH["Chapter Text (.md)"]
        ENT["New Character/Item"]
    end

    subgraph "Code Entity Space"
        DA["Data Agent Workflow"]
        COL["chapter_outline_loader.py"]
        RS["review_schema.py"]
        IDX["IndexManager (SQLite)"]
        DB[("index.db")]
    end

    CH -- "Input" --> DA
    COL -- "Context" --> DA
    DA -- "Confidence > 0.8" --> IDX
    DA -- "Issues" --> RS
    IDX --> DB
```
**Sources**: [webnovel-writer/scripts/chapter_outline_loader.py:149-166](), [webnovel-writer/scripts/data_modules/review_schema.py:15-35]()

### Lock-Reread-Merge-Write (LRMW)

The system manages concurrency through a strict LRMW pattern in the `StateManager`. This ensures data integrity when multiple sub-agents (Reviewers, Data Agent, Context Agent) interact with the shared state. It utilizes `atomic_write_json` from `security_utils` to prevent file corruption.

**Sources**: [webnovel-writer/scripts/data_modules/review_schema.py:195-197](), [README.md:164-164]()

---

## Genre-Specific Methodologies

The system includes 37+ pre-defined genre templates. Each template overrides base parameters to match specific "reading tastes."

*   **Genre Profile Builder**: Dynamically adjusts weights for hook types and pacing redlines based on the selected genre (e.g., `玄幻修仙` vs `言情`).
*   **Style Adapters**: Uses the `style-adapter.md` to transform raw AI output into genre-compliant prose (e.g., emphasizing "Action-Reaction-Counter" for e-sports genres).

For details, see [Genre Templates](#7.4).

**Sources**: [webnovel-writer/skills/webnovel-write/references/style-adapter.md:41-46](), [README.md:179-190]()

---

# Page: Cool Points Design (爽点设计)

# Cool Points Design (爽点设计)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



## Purpose and Scope

This document provides a comprehensive guide to **cool-point engineering** (爽点设计), the systematic methodology for designing reader satisfaction moments in Chinese webnovels. Cool-points are engineered emotional payoffs that create the signature "satisfying" experience (爽感) central to the webnovel genre.

The system utilizes a standardized taxonomy defined in `reading-power-taxonomy.md` [webnovel-writer/references/reading-power-taxonomy.md:1-7]() to guide planning, writing, and review. These design principles are enforced by the High-point Checker and the `ReviewResult` logic [webnovel-writer/scripts/data_modules/review_schema.py:75-143](), which evaluates chapter density and quality.

---

## Execution Modes

The system defines **8 fundamental cool-point patterns** (6 standard + 2 expanded), each with a distinct narrative structure and emotional trajectory.

### Mode Taxonomy

| Mode | Key Characteristics | Typical Trigger |
|------|-----------------|-----------------|
| **装逼打脸** (Flex & Counter) | Mockery/Waste → Reversal → Shock | 嘲讽→反转→震惊 |
| **扮猪吃虎** (Underdog Reveal) | Weakness/Hidden strength → Domination | 示弱→暴露→碾压 |
| **越级反杀** (Underdog Victory) | Power gap → Weak beats strong → Awe | 差距→策略→逆转 |
| **打脸权威** (Authority Challenge) | Authority/Seniors → Protagonist succeeds | 权威→挑战→成功 |
| **反派翻车** (Villain Downfall) | Villain pride/Plot → Failure/Counter-kill | 得意→反杀→落幕 |
| **甜蜜超预期** (Sweet Surprise) | Expectation/Heartbeat → Beyond expectation | 期待→超预期→升华 |
| **迪化误解** (Misunderstanding) | Random act → Side character brain-up | 无心插柳→脑补升华 |
| **身份掉马** (Identity Reveal) | Disguise → Critical reveal → Mass shock | 长期铺垫→高光揭露 |

**Sources:** [webnovel-writer/references/reading-power-taxonomy.md:161-226]()

---

## The 30/40/30 Formula

Each cool-point follows a **three-phase structure** to maximize emotional impact. This formula ensures proper buildup, delivery, and amplification.

| Phase | Proportion | Function |
|-------|-----------|----------|
| **铺垫 (Setup)** | ~30% | Establish information gap, pressure, and expectation. |
| **兑现 (Delivery)** | ~40% | Core execution of the cool-point. |
| **余波 (Aftermath)** | ~30% | Reactions, harvests, and new expectations. |

**Sources:** [webnovel-writer/references/reading-power-taxonomy.md:228-242]()

---

## Reading Power Taxonomy: Hooks and Payoffs

Beyond major "cool points," the system tracks "Reading Power" (追读力) through hooks and micro-payoffs.

### Hook Types (章末钩子)
Hooks are categorized by their psychological trigger to ensure readers click the next chapter [webnovel-writer/references/reading-power-taxonomy.md:13-105]():
- **Crisis Hook (危机钩)**: Approaching danger or enemies.
- **Mystery Hook (悬念钩)**: Information gaps and unsolved mysteries.
- **Desire Hook (渴望钩)**: Imminent rewards, breakthroughs, or revenge.
- **Emotion Hook (情绪钩)**: Triggering strong empathy, anger, or heartbeat.
- **Choice Hook (选择钩)**: High-stakes decisions or dilemmas.

### Micro-Payoffs (微兑现)
To prevent "filler" chapters, every chapter should provide at least one micro-payoff [webnovel-writer/references/reading-power-taxonomy.md:245-264]():
- **Information**: New clues or secrets revealed.
- **Relationship**: Progress in character dynamics.
- **Capability**: Skill upgrades or minor breakthroughs.
- **Resource**: Obtaining items or wealth.
- **Recognition**: Gaining "face" or respect.

**Sources:** [webnovel-writer/references/reading-power-taxonomy.md:13-156](), [webnovel-writer/references/reading-power-taxonomy.md:245-287]()

---

## Density Standards and Constraints

The system categorizes cool-point and pacing requirements into **Hard Invariants** (blocking) and **Soft Guidance** (negotiable) [webnovel-writer/references/reading-power-taxonomy.md:303-315]().

### Hard Invariants (Must Fix)
- **HARD-001 (Readability)**: Readers must understand what happened and why.
- **HARD-002 (Broken Promise)**: Failure to address a clear hook from the previous chapter.
- **HARD-003 (Pacing Disaster)**: N consecutive chapters without any progress (info, relation, or power).
- **HARD-004 (Conflict Vacuum)**: Entire chapter lacks a goal, problem, or cost.

### Pacing Redlines (Strand Weave)
The system monitors the balance of different plot "strands" [webnovel-writer/references/shared/core-constraints.md:70-77]():
- **Quest (Mainline)**: Warning if continuous for >5 chapters.
- **Fire (Romance)**: Warning if absent for >10 chapters.
- **Constellation (World)**: Warning if absent for >15 chapters.

**Sources:** [webnovel-writer/references/reading-power-taxonomy.md:305-315](), [webnovel-writer/references/shared/core-constraints.md:70-77]()

---

## System Architecture

The following diagrams illustrate how narrative design maps to code entities and the review pipeline.

### Design to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Design"
        Taxonomy["reading-power-taxonomy.md"]
        Constraints["core-constraints.md"]
    end

    subgraph "Code Entities (scripts/data_modules/)"
        RS_Py["review_schema.py"]
        RI_Class["ReviewIssue (Class)"]
        RR_Class["ReviewResult (Class)"]
    end

    Taxonomy -->|Defines Categories| RI_Class
    Constraints -->|Defines Severity| RI_Class
    RI_Class -->|Aggregated into| RR_Class
    RR_Class -->|Calculates| Metrics["overall_score & blocking_count"]
```

**Sources:** [webnovel-writer/scripts/data_modules/review_schema.py:53-143](), [webnovel-writer/references/reading-power-taxonomy.md:3-7]()

### Review Gate Logic

```mermaid
graph LR
    subgraph "Input"
        Draft["Chapter Draft (Step 2)"]
        Outline["Chapter Outline"]
    end

    subgraph "Review Logic (Step 3)"
        Reviewer["Reviewer Agent"]
        IssueGen["Issue Generation"]
    end

    subgraph "Validation (review_schema.py)"
        SeverityCheck{"Severity == critical?"}
        BlockFlag["blocking = true"]
        Gate{"Has Blocking?"}
    end

    Draft --> Reviewer
    Reviewer --> IssueGen
    IssueGen --> SeverityCheck
    SeverityCheck -- Yes --> BlockFlag
    BlockFlag --> Gate
    Gate -- Yes --> Stop["Workflow Blocked"]
    Gate -- No --> Polish["Proceed to Polish (Step 4)"]
```

**Sources:** [webnovel-writer/scripts/data_modules/review_schema.py:62-69](), [webnovel-writer/references/review-schema.md:27-32](), [webnovel-writer/skills/webnovel-write/references/style-adapter.md:56-64]()

---

# Page: Strand Weave Pacing System

# Strand Weave Pacing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md
- webnovel-writer/templates/output/state-schema.md

</details>



## Purpose and Scope

The Strand Weave Pacing System is a narrative rhythm control framework that prevents monotonous storytelling by ensuring a balanced distribution of three content types (strands) across chapters. This system enforces structural diversity through automated tracking and review, addressing the common webnovel pitfall of excessive combat/advancement chapters without emotional or world-building interludes.

The system is primarily managed through the `strand_tracker` in `state.json` and enforced by the review pipeline using the `pacing` category in the structured review schema.

**Sources:** [references/shared/core-constraints.md:70-77](), [scripts/data_modules/review_schema.py:22-25]()

---

## The Three Strands

The system categorizes narrative content into three mutually exclusive strands. While a chapter can have multiple "colors," it must have exactly one **dominant strand**.

| Strand | Chinese Name | Definition | Indicators |
|--------|--------------|------------|------------|
| **Quest** | 主线剧情 | Main plot/Action | Combat, tasks, exploration, upgrades, defeating villains. |
| **Fire** | 感情线 | Relationships | Emotional development, romance, friendship, master-disciple bonds. |
| **Constellation** | 世界观扩展 | World-building | Faction relations, power systems, history, global politics. |

**Sources:** [references/shared/core-constraints.md:72-76](), [scripts/init_project.py:152-161]()

---

## Pacing Redlines and Constraints

The system enforces specific pacing redlines. Violations of these constraints are categorized as `pacing` issues in the review schema and can range from `low` to `critical` severity.

### Hard Redlines
| 情节线 (Strand) | 警告条件 (Warning Condition) | Logic |
|:---|:---|:---|
| **Quest (主线)** | 连续 5+ 章 | Prevents combat fatigue and repetitive "leveling" loops. |
| **Fire (感情线)** | >10 章未出现 | Prevents character stagnation and loss of reader empathy. |
| **Constellation (世界观)** | >15 章未出现 | Prevents the setting from feeling shallow or disconnected. |

**Sources:** [references/shared/core-constraints.md:72-76](), [references/reading-power-taxonomy.md:313-314]()

### Success Criteria
A healthy chapter must also meet "Hard Invariants" related to pacing:
*   **HARD-003 (Pacing):** No continuous N chapters without advancement (where N is defined by genre profile).
*   **HARD-004 (Conflict):** The chapter must not be a "conflict vacuum"—it must have a goal or price.

**Sources:** [references/reading-power-taxonomy.md:313-315]()

---

## State Tracking: `strand_tracker`

The `strand_tracker` is initialized during project setup and updated by the Data Agent after each chapter is committed. It resides in `state.json` to provide a lightweight, persistent record of the story's rhythm.

### Data Schema in `state.json`
The `strand_tracker` maintains counters and a historical log of dominant strands.

```json
{
  "strand_tracker": {
    "last_quest_chapter": 0,
    "last_fire_chapter": 0,
    "last_constellation_chapter": 0,
    "current_dominant": "quest",
    "chapters_since_switch": 0,
    "history": []
  }
}
```

**Sources:** [scripts/init_project.py:152-161](), [templates/output/state-schema.md:47-54]()

---

## Pacing Checker Implementation

The pacing system is enforced during **Step 3: Review** of the `webnovel-write` workflow. The reviewer analyzes the draft against the historical data in `state.json`.

### Review Logic Flow
The system maps natural language pacing requirements to structured code entities during the review process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Quest Overload (5+ chapters)"]
        N2["Fire Drought (>10 chapters)"]
        N3["Constellation Gap (>15 chapters)"]
    end

    subgraph "Code Entity Space: scripts/data_modules/"
        E1["ReviewIssue(category='pacing', severity='high')"]
        E2["ReviewResult.blocking_count"]
        E3["state.json -> strand_tracker"]
    end

    N1 -->|Detected by Agent| E1
    N2 -->|Detected by Agent| E1
    E1 -->|Aggregated| E2
    E3 -->|Input to| E1
    E2 -->|If > 0| Stop["Workflow Blocked (Step 3)"]
```

**Sources:** [scripts/data_modules/review_schema.py:53-73](), [references/review-schema.md:15-26]()

### Data Flow Diagram
This diagram illustrates how the `strand_tracker` data flows from initialization to enforcement.

```mermaid
sequenceDiagram
    participant Init as init_project.py
    participant State as state.json (strand_tracker)
    participant Review as review_schema.py
    participant Write as webnovel-write (Step 3)

    Init->>State: Initialize strand_tracker counters
    Note over State: last_quest: 0, last_fire: 0...
    Write->>State: Read history for context
    Write->>Review: Generate ReviewIssue(category='pacing')
    Review-->>Write: Return blocking=true if severity=critical
    Note right of Write: If blocked, user must revise pacing
```

**Sources:** [scripts/init_project.py:152-161](), [scripts/data_modules/review_schema.py:165-183]()

---

## Integration with Review Schema

Pacing violations are reported using the `ReviewIssue` class. If a pacing violation is deemed `critical`, it automatically sets `blocking=true`, preventing the workflow from proceeding to the polishing phase.

| Field | Value/Role |
|:---|:---|
| `category` | Must be `"pacing"` for strand weave issues. |
| `severity` | `critical` (blocks), `high`, `medium`, or `low`. |
| `fix_hint` | Suggests how to shift the strand (e.g., "Add a relationship beat"). |

**Sources:** [scripts/data_modules/review_schema.py:22-25](), [scripts/data_modules/review_schema.py:53-68]()

---

# Page: Information Asymmetry Design

# Information Asymmetry Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/references/reading-power-taxonomy.md
- webnovel-writer/references/review-schema.md
- webnovel-writer/references/shared/core-constraints.md
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/review_schema.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_review_schema.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py
- webnovel-writer/skills/webnovel-write/references/style-adapter.md

</details>



## Purpose and Scope

This document explains the information asymmetry design methodology used in `webnovel-writer` to create reader anticipation and payoff moments. Information asymmetry refers to the deliberate gap between what readers know and what characters know, which generates engagement through dramatic irony and expectation management.

This page covers the technical implementation of the **Reader-pull Checker**'s hook strength analysis, the **Foreshadowing Debt** tracking system, and the **Micro-fulfillment (微兑现)** concept.

---

## Information Asymmetry Fundamentals

Information asymmetry is a narrative technique where the system intentionally creates and maintains knowledge gaps between different stakeholders in the story:

| Stakeholder | Knowledge Level | Purpose |
|-------------|----------------|---------|
| **Reader** | Highest | Knows protagonist's true capabilities, hidden identities, future plans. |
| **Protagonist** | Medium-High | Knows their own secrets but may not know antagonist plans. |
| **Supporting Characters** | Medium | Limited knowledge of protagonist's true status. |
| **Antagonists** | Low | Underestimate protagonist, leading to face-slapping (打脸) moments. |

The core principle: **Reader knowledge > Character knowledge = Anticipation → Payoff**. This is enforced via the `core-constraints.md` laws where "Setting is Physics" and "Outline is Law" [webnovel-writer/references/shared/core-constraints.md:17-23]().

---

## Reader-pull Checker and Hook Analysis

The system evaluates "Reader-pull" (追读力) to ensure narrative momentum. This is primarily handled during the 5-dimensional review phase of the `webnovel-write` skill [webnovel-writer/references/reading-power-taxonomy.md:5-6]().

### Hook Strength and Types
The system classifies hooks into primary types based on the `Reading Power Taxonomy` [webnovel-writer/references/reading-power-taxonomy.md:1-3]():

| Type | Taxonomy Identifier | Description |
|------|---------------------|-------------|
| **Crisis Hook** | `Crisis Hook` | Danger approaching or enemies appearing [webnovel-writer/references/reading-power-taxonomy.md:19](). |
| **Mystery Hook** | `Mystery Hook` | Information gaps or unsolved mysteries [webnovel-writer/references/reading-power-taxonomy.md:20](). |
| **Desire Hook** | `Desire Hook` | Rewards or achievements are anticipated [webnovel-writer/references/reading-power-taxonomy.md:21,96](). |
| **Emotion Hook** | `Emotion Hook` | Triggers anger, empathy, or heart-fluttering moments [webnovel-writer/references/reading-power-taxonomy.md:25-27](). |
| **Choice Hook** | `Choice Hook` | Dilemmas or high-stakes decisions [webnovel-writer/references/reading-power-taxonomy.md:60-62](). |

Hooks are assigned a **Strength** level [webnovel-writer/references/reading-power-taxonomy.md:142-149]():
- **Strong**: Readers must know the outcome immediately (Volume ends/Major turns).
- **Medium**: Readers want to know, but can wait (Standard plot chapters).
- **Weak**: Maintains reading inertia (Transitional/filler chapters).

### Hook Strength Analysis Flow
Review agents output a structured `ReviewResult` containing issues related to pacing and hooks [webnovel-writer/scripts/data_modules/review_schema.py:75-78]().

```mermaid
graph TD
    subgraph "Input Data Space"
        CH["Chapter Text"]
        ST["state.json -> strand_tracker"]
        TAX["reading-power-taxonomy.md"]
    end

    subgraph "Reviewer Agent Logic"
        IDENT["Identify Anchor Points<br/>(Chapter End)"]
        EVAL["Evaluate Hook Type & Strength"]
        CHECK["Check Fulfillment of Previous Promise"]
        STRAND["Strand Balance Check<br/>(Quest/Fire/Constellation)"]
    end

    subgraph "Data Entity Space"
        RR["ReviewResult Class"]
        RM["index.db -> review_metrics"]
    end

    CH --> IDENT
    ST --> STRAND
    TAX --> EVAL
    IDENT --> EVAL
    EVAL --> RR
    STRAND --> RR
    RR -->|"to_metrics_dict()"| RM
```
**Sources:** [webnovel-writer/scripts/data_modules/review_schema.py:145-163](), [webnovel-writer/references/shared/core-constraints.md:70-77]().

---

## Micro-fulfillment (微兑现)

Micro-fulfillment refers to small, frequent payoffs within a chapter that satisfy reader expectations while larger plot threads remain open [webnovel-writer/references/reading-power-taxonomy.md:247-251]().

### Fulfillment Types
The system recognizes several micro-fulfillment signals [webnovel-writer/references/reading-power-taxonomy.md:255-264]():
- **Information**: Revealing new clues or truths.
- **Relationship**: Progress or confirmation of character bonds.
- **Ability**: Mastering a skill or showing progress.
- **Resource**: Obtaining items, wealth, or status.
- **Recognition**: Gaining "face" or status in front of others.
- **Clue**: Recalling or advancing a specific foreshadowing point.

### Enforcement
The `style-adapter.md` mandates 1-3 micro-fulfillments per chapter depending on the genre profile [webnovel-writer/skills/webnovel-write/references/style-adapter.md:36,61](). Failure to provide any "harvest" (收获) in a chapter is a violation of the `HARD-003` (Pacing Catastrophe) or `HARD-004` (Conflict Vacuum) constraints [webnovel-writer/references/reading-power-taxonomy.md:313-314]().

---

## Foreshadowing and Debt Tracking

The system uses a "Debt" system to manage the tension between narrative quality and commercial "pull."

### The "Override Contract" and Debt System
When a chapter violates "Soft Guidance" (e.g., weak hook strength or missing micro-fulfillment), the system allows the author to proceed by creating an `Override Contract` [webnovel-writer/references/reading-power-taxonomy.md:316-318]().

1.  **Contract Creation**: The `IndexManager` records the rationale (e.g., `TRANSITIONAL_SETUP`, `ARC_TIMING`) in the `override_contracts` table [webnovel-writer/scripts/data_modules/index_manager.py:138-149,231]().
2.  **Debt Accrual**: This generates a "Chase Debt" (追读力债务) entry in `index.db` [webnovel-writer/scripts/data_modules/index_manager.py:152-164]().
3.  **Interest Calculation**: Debts accrue interest per chapter (default 10%) via `IndexDebtMixin.accrue_interest` [webnovel-writer/scripts/data_modules/index_manager.py:49,159]().
4.  **Debt Events**: All changes (creation, interest, payments) are logged in the `debt_events` table [webnovel-writer/scripts/data_modules/index_manager.py:167-178]().

### Data Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space (scripts/data_modules/)"
        IM["IndexManager Class"]
        SM["StateManager Class"]
        DB["index.db (SQLite)"]
    end

    subgraph "Information Design Entities"
        OC["OverrideContractMeta"]
        CD["ChaseDebtMeta"]
        DE["DebtEventMeta"]
        RP["ChapterReadingPowerMeta"]
    end

    IM -->|"upsert_entity()"| DB
    IM -->|"IndexDebtMixin"| DB
    SM -->|"process_chapter_result()"| IM
    
    DB -- "table: override_contracts" --- OC
    DB -- "table: chase_debt" --- CD
    DB -- "table: debt_events" --- DE
    DB -- "table: chapter_reading_power" --- RP
```
**Sources:** [webnovel-writer/scripts/data_modules/index_manager.py:231-233](), [webnovel-writer/scripts/data_modules/state_manager.py:106-135](), [webnovel-writer/scripts/data_modules/index_manager.py:180-193]().

---

## Implementation Details

### Constraint Layering
The system distinguishes between **Hard Constraints** (Must Fix) and **Soft Suggestions** (Overrideable) [webnovel-writer/references/reading-power-taxonomy.md:303-318]().

| Constraint Level | ID | Action | Example |
|------------------|----|--------|---------|
| **Hard (Invariants)** | `HARD-002` | Blocking | Promise violation (hook from previous chapter not addressed) [webnovel-writer/references/reading-power-taxonomy.md:312](). |
| **Hard (Invariants)** | `HARD-004` | Blocking | Conflict vacuum (no goal or cost in chapter) [webnovel-writer/references/reading-power-taxonomy.md:314](). |
| **Soft (Guidance)** | N/A | Override | Weak hook strength or missing micro-fulfillment [webnovel-writer/references/reading-power-taxonomy.md:321-322](). |

### Review and Blocking
The `ReviewIssue` class determines if an issue is "blocking" based on its severity [webnovel-writer/scripts/data_modules/review_schema.py:53-68]().
- `severity="critical"` automatically sets `blocking=True` [webnovel-writer/scripts/data_modules/review_schema.py:68]().
- The `ReviewResult` calculates a `blocking_count` which prevents the workflow from proceeding to the polishing step [webnovel-writer/scripts/data_modules/review_schema.py:85-91]().

### Success Metrics
Success is tracked via the `review_metrics` table in `index.db`, which stores `overall_score`, `dimension_scores`, and `severity_counts` for every chapter [webnovel-writer/scripts/data_modules/index_manager.py:196-207]().

**Sources:**
- [webnovel-writer/scripts/data_modules/index_manager.py:47-51]()
- [webnovel-writer/scripts/data_modules/review_schema.py:21-41]()
- [webnovel-writer/references/reading-power-taxonomy.md:305-340]()
- [webnovel-writer/references/shared/core-constraints.md:33-48]()

---

# Page: Genre Templates

# Genre Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md
- webnovel-writer/references/genre-profiles.md
- webnovel-writer/references/taxonomy/genre-index.csv
- webnovel-writer/scripts/genre_taxonomy.py
- webnovel-writer/scripts/validate_csv.py

</details>



This document describes the genre template system that provides pre-configured worldbuilding frameworks, narrative structures, and trope patterns for 37+ popular webnovel genres. These templates are organized by category (玄幻修仙, 都市现代, 言情, etc.) and include specialized anti-trope rules and composite genre logic.

---

## Purpose and Scope

The genre template system provides **pre-built narrative frameworks** to ensure stylistic consistency and genre-specific quality. Each template defines:

- **Power systems** and progression mechanics (e.g., realm hierarchies).
- **Worldbuilding conventions** (factions, realms, hierarchies).
- **Narrative tropes** and expected story beats.
- **Anti-trope rules** to prevent cliché saturation and drive innovation.
- **Pacing expectations** and cool-point density targets (e.g., `density_per_chapter`).

Templates are utilized during project initialization (`/webnovel-init`) and referenced by the **Context Agent** and **Checkers** to weight suggestions and evaluate chapter quality.

**Sources:** [references/genre-profiles.md:3-7](), [docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md:8-12]()

---

## Genre Taxonomy and Resolver

As of the 2026-06-04 convergence plan, the system distinguishes between user-facing labels and internal canonical genres to ensure retrieval stability while maintaining variety.

### The Two Namespaces
1.  **`canonical_genre`**: A stable 15-value enum used for CSV retrieval, Story System routing, and `state.json` indexing. [scripts/genre_taxonomy.py:22-26]()
2.  **`template_files`**: Preset markdown files located in `templates/genres/` used during project initialization. [scripts/genre_taxonomy.py:8-9]()

### Genre Taxonomy Resolution Logic
The `scripts/genre_taxonomy.py` module implements a resolver that maps natural language input (e.g., "知乎短篇风的规则怪谈") to specific code entities and templates.

```mermaid
graph TD
    subgraph "Input Layer"
        USER_IN["User Input String"]
    end

    subgraph "Code Entity Space (genre_taxonomy.py)"
        RESOLVER["resolve_genre_input()"]
        LOADER["load_genre_taxonomy()"]
        INDEX_CSV["genre-index.csv"]
    end

    subgraph "Output Space"
        CANONICAL["canonical_genre (e.g., 悬疑)"]
        TEMPLATES["template_files (e.g., 规则怪谈.md)"]
        TAGS["route_tags / trope_tags"]
    end

    USER_IN --> RESOLVER
    RESOLVER --> LOADER
    LOADER --> INDEX_CSV
    INDEX_CSV --> RESOLVER
    RESOLVER --> CANONICAL
    RESOLVER --> TEMPLATES
    RESOLVER --> TAGS
```
**Diagram: Mapping Natural Language Input to Canonical Code Entities**

**Sources:** [scripts/genre_taxonomy.py:178-210](), [docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md:130-144]()

---

## Genre Profile Architecture

The system uses a structured profile schema defined in `references/genre-profiles.md`. This allows the AI to programmatically adjust writing weights based on the selected genre.

### Core Data Entities

| Component | Code Reference | Responsibility |
|-----------|----------------|----------------|
| **Hook Config** | `hook_config` | Defines preferred hook types (e.g., Crisis, Desire) and strength baselines. |
| **Coolpoint Config** | `coolpoint_config` | Sets density targets (High/Medium/Low) and milestone intervals. |
| **Micropayoff Config** | `micropayoff_config` | Manages "micro-fulfillment" types like ability or resource rewards. |
| **Pacing Config** | `pacing_config` | Defines redlines for stagnation thresholds and line-specific gaps. |
| **Override Config** | `override_config` | Sets debt multipliers and allowable rationale for breaking rules. |

**Sources:** [references/genre-profiles.md:13-64]()

### Implementation Diagram: Profile Data Flow

```mermaid
graph TD
    subgraph "Data Layer"
        GP["genre-profiles.md"]
        TAX["genre-index.csv"]
    end

    subgraph "Logic Layer"
        GT["genre_taxonomy.py"]
        RESOLVE["resolve_genre_input()"]
    end

    subgraph "Execution Layer"
        CONTEXT["Context Agent (Step 1)"]
        CHECKER["Review Agents (Step 3)"]
    end

    GP --> RESOLVE
    TAX --> GT
    GT --> RESOLVE
    RESOLVE --> CONTEXT
    RESOLVE --> CHECKER
```

**Diagram: Genre Profile Processing from Natural Language to Code Logic**

**Sources:** [references/genre-profiles.md:1-10](), [scripts/genre_taxonomy.py:59-70]()

---

## Genre Categories and Profiles

The system supports 37+ templates. Key profiles include:

### 1. Cultivation/Fantasy (shuangwen, xianxia)
- **Characteristics**: High cool-point density (`high`), emphasis on realm breakthroughs, and resource rewards. [references/genre-profiles.md:88-92]()
- **Pacing**: Stagnation threshold of 3-4 chapters. [references/genre-profiles.md:100-103]()
- **Canonical Mapping**: Maps to `玄幻` or `仙侠`. [references/taxonomy/genre-index.csv:12-18]()

### 2. Romance (romance)
- **Characteristics**: Emotional hooks are primary. High frequency of "Fire" (emotional) strands. [references/genre-profiles.md:173-176]()
- **Pacing**: Max gap for emotional line is 5 chapters. [references/genre-profiles.md:193]()
- **Canonical Mapping**: Maps to `现言`, `古言`, or `幻言`. [references/taxonomy/genre-index.csv:40-51]()

### 3. Mystery/Rules Horror (mystery, rules-mystery)
- **Characteristics**: Low cool-point density, high information/clue payoff. Logic integrity is the primary override rationale. [references/genre-profiles.md:223-232]()
- **Rules**: Transition chapters allowed: 1 (very strict). [references/genre-profiles.md:282]()
- **Canonical Mapping**: Maps to `悬疑`. [references/taxonomy/genre-index.csv:29-36]()

---

## Composite Genre Rules

The system allows projects to combine up to **two** genres. This is managed by the `resolve_genre_input` logic:

1.  **Maximum Genres**: 2 (usually a primary and a secondary). [docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md:134-144]()
2.  **Ratio**: 7:3 (Primary:Secondary).
3.  **Conflict Resolution**: 
    - When multiple labels point to different canonicals, the system flags `ambiguous_canonical` in warnings. [scripts/genre_taxonomy.py:172-175]()
    - The `canonical_genre` is determined by a priority list: `route` > `platform` > `canonical` > `preset` > `legacy`. [scripts/genre_taxonomy.py:31-39]()

**Sources:** [scripts/genre_taxonomy.py:165-176](), [docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md:162-167]()

---

## Technical Implementation: `genre_taxonomy.py`

The `genre_taxonomy.py` module is the central authority for parsing `genre-index.csv` and resolving user inputs into data structures used by the rest of the system.

### Key Classes and Functions

-   **`GenreEntry`**: Dataclass representing a single row in the taxonomy index. [scripts/genre_taxonomy.py:43-52]()
-   **`GenreResolution`**: The result object containing the resolved canonical genre, templates, and tags. [scripts/genre_taxonomy.py:60-69]()
-   **`resolve_genre_input()`**: The primary entry point that splits input tokens, performs exact and substring matching, and selects the canonical genre. [scripts/genre_taxonomy.py:178-210]()

```mermaid
classDiagram
    class GenreTaxonomy {
        +entries: tuple[GenreEntry]
        +lookup: dict[str, GenreEntry]
    }
    class GenreResolution {
        +raw_label: str
        +canonical_genre: str
        +template_files: list[str]
        +route_tags: list[str]
    }
    class TaxonomyResolver {
        +resolve_genre_input(raw_label)
        +_choose_canonical(entries)
    }

    GenreTaxonomy "1" *-- "many" GenreEntry
    TaxonomyResolver ..> GenreResolution : "Produces"
    TaxonomyResolver ..> GenreTaxonomy : "Uses"
```

**Diagram: Class Relationship for Genre Logic**

**Sources:** [scripts/genre_taxonomy.py:42-76](), [scripts/genre_taxonomy.py:165-176]()

---

## Usage and Validation

### Validation Tool
The `scripts/validate_csv.py` utility ensures the integrity of the genre system by checking:
- Existence of all `template_file` references in `templates/genres/`. [scripts/validate_csv.py:65-67]()
- Coverage of all template files by the `genre-index.csv`. [scripts/validate_csv.py:69-71]()
- Correctness of `canonical_genre` values against the 15-value enum. [scripts/validate_csv.py:76-77]()

### Project Initialization
During `init_project.py`, the system calls the taxonomy resolver to determine which files to load and what metadata to write to `state.json`.

**Sources:** [scripts/validate_csv.py:50-82](), [docs/operations/genre-taxonomy-convergence-plan-2026-06-04.md:212-216]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/LICENSE
- webnovel-writer/README.md
- webnovel-writer/scripts/data_modules/api_client.py
- webnovel-writer/scripts/data_modules/tests/test_api_client.py
- webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
- webnovel-writer/scripts/data_modules/webnovel.py
- webnovel-writer/scripts/review_pipeline.py
- webnovel-writer/scripts/webnovel.py
- webnovel-writer/skills/webnovel-init/references/init-collection-schema.md
- webnovel-writer/skills/webnovel-query/references/system-data-flow.md

</details>



This page provides a technical reference for the programmatic interfaces to the webnovel-writer data modules. These APIs are the low-level building blocks used by the agent layer ([Agents](#5)) and skills layer ([Skills (User Commands)](#4)) to read and write project data.

**Scope**: This documentation covers the Python APIs and CLI commands for direct interaction with the data layer. For higher-level workflows like chapter writing or planning, see the Skills documentation ([Skills (User Commands)](#4)). For understanding the storage architecture that these APIs interact with, see [Storage System (v5.1)](#3.2).

**Target Audience**: Developers extending the system, debugging data issues, or implementing custom workflows outside the standard skills.

## Overview

The data modules provide two primary interaction methods:

1.  **Python APIs** - Import modules directly and call methods programmatically.
2.  **CLI Commands** - Invoke via the unified entry point `webnovel.py` or directly via `python -m data_modules.<module>`.

All modules are located in `scripts/data_modules/` and operate on the `.webnovel/` storage directory within a project root.

### Module Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        SM["StateManager<br/>(state_manager.py)"]
        IM["IndexManager<br/>(index_manager.py)"]
        CPB["ContextPackBuilder<br/>(context_pack_builder.py)"]
        RAG["RAGAdapter<br/>(rag_adapter.py)"]
        CFG["DataModulesConfig<br/>(config.py)"]
        UR["UserReportBuilder<br/>(user_report.py)"]
    end
    
    subgraph "Storage Layer"
        STATE[("state.json<br/>(&lt;5KB)")]
        INDEX[("index.db<br/>(SQLite)")]
        VECTORS[("vectors.db<br/>(SQLite)")]
        RL[("run_ledger.json<br/>(Resume)")]
    end
    
    subgraph "Helper Modules"
        SQLSM["SQLStateManager<br/>(sql_state_manager.py)"]
        API["APIClient<br/>(api_client.py)"]
        SEC["security_utils<br/>(atomic writes)"]
    end
    
    SM --> STATE
    SM --> SQLSM
    SQLSM --> IM
    IM --> INDEX
    RAG --> VECTORS
    RAG --> API
    SM --> SEC
    
    CPB --> SM
    CPB --> IM
    CPB --> RAG
    
    UR --> IM
    UR --> RL
    
    CFG -.configures.-> SM
    CFG -.configures.-> IM
    CFG -.configures.-> RAG
```

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:75-92](), [webnovel-writer/skills/webnovel-query/references/system-data-flow.md:75-87]()

### Unified CLI Entry Point

The `webnovel.py` script serves as the stable CLI for all skills and agents. It automatically resolves the project root via `project_locator` and provides a consistent interface for sub-commands. It handles Windows UTF-8 compatibility and ensures the correct `PYTHONPATH` for internal module imports.

**Typical Usage**:
```bash
# Environment and Story System health check
python scripts/webnovel.py preflight

# Data operations
python scripts/webnovel.py index stats
python scripts/webnovel.py state process-chapter --chapter 100 --data @payload.json
python scripts/webnovel.py extract-context --chapter 100 --format json
```

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:1-34](), [webnovel-writer/scripts/webnovel.py:24-36]()

## Core API Modules

The system provides five primary API surfaces, each with distinct responsibilities:

| Module | Purpose | Read/Write | Primary Storage |
| :--- | :--- | :--- | :--- |
| **StateManager** ([StateManager API](#8.1)) | Manages `state.json` and coordinates SQLite sync | Both | `state.json` + `index.db` |
| **IndexManager** ([IndexManager CLI Commands](#8.2)) | Direct SQLite operations for entities, aliases, relationships | Both | `index.db` |
| **ContextPackBuilder** ([ContextPackBuilder API](#8.3)) | Aggregates context from all data sources | Read-only | All sources |
| **RAGAdapter** ([RAGAdapter CLI Commands](#8.4)) | Vector embeddings and hybrid retrieval | Both | `vectors.db` |
| **Author Reporting** ([Author-Friendly Reporting API](#8.5)) | Generates human-readable status and error reports | Read-only | `index.db` + logs |

### Data Flow Pattern

The system uses a "Write-Ahead" pattern where the **Data Agent** extracts facts from the generated chapter and pushes them through the `StateManager` and `IndexManager` for persistence.

```mermaid
graph LR
    subgraph "Write Operations (Data Agent)"
        WRITE[/"Chapter Result<br/>(JSON)"/]
        WRITE --> SM_WRITE["StateManager<br/>.process_chapter_result()"]
        SM_WRITE --> STATE_W[("state.json")]
        SM_WRITE --> SQLSM["SQLStateManager<br/>._sync_to_sqlite()"]
        SQLSM --> IM_WRITE["IndexManager<br/>.upsert_entity()"]
        IM_WRITE --> INDEX_W[("index.db")]
        
        WRITE --> RAG_WRITE["RAGAdapter<br/>.index_chapter()"]
        RAG_WRITE --> VECTORS_W[("vectors.db")]
    end
    
    subgraph "Read Operations (Context Agent)"
        CPB_READ["ContextPackBuilder<br/>.build()"]
        CPB_READ --> SM_READ["StateManager<br/>.get_entity()"]
        SM_READ --> SQLSM_READ["SQLStateManager<br/>._index_manager"]
        SQLSM_READ --> IM_READ["IndexManager<br/>.get_entity()"]
        IM_READ --> INDEX_R[("index.db")]
        
        CPB_READ --> RAG_READ["RAGAdapter<br/>.search()"]
        RAG_READ --> VECTORS_R[("vectors.db")]
        
        CPB_READ --> READ[\"Context Pack<br/>(JSON)"/]
    end
```

Sources: [webnovel-writer/skills/webnovel-query/references/system-data-flow.md:45-60](), [webnovel-writer/scripts/data_modules/webnovel.py:111-130]()

## Configuration and API Client

All modules rely on the `DataModulesConfig` and a unified `api_client.py` for external LLM/Embedding services.

### Embedding and Rerank Integration
The `EmbeddingAPIClient` and `RerankAPIClient` support both standard OpenAI-compatible endpoints and custom Modal-hosted services. They include built-in exponential backoff retry logic and concurrency control via semaphores.

**Key Configs**:
*   `embed_api_type`: "openai" or "modal".
*   `api_max_retries`: Default 3.
*   `embed_concurrency`: Limits parallel API requests.

Sources: [webnovel-writer/scripts/data_modules/api_client.py:4-22](), [webnovel-writer/scripts/data_modules/api_client.py:120-165]()

## Sub-Pages

For detailed API references, see the following pages:

*   **[StateManager API](#8.1)**: Complete method reference for state management, entity CRUD, progress tracking, and protagonist synchronization.
*   **[IndexManager CLI Commands](#8.2)**: SQLite operations for entities, aliases, relationships, and chapter indexing via `webnovel.py index`.
*   **[ContextPackBuilder API](#8.3)**: Context aggregation and pack building for the Context Agent using `extract_chapter_context.py`.
*   **[RAGAdapter CLI Commands](#8.4)**: Vector operations, hybrid search (BM25 + Vector), and scene indexing via `webnovel.py rag`.
*   **[Author-Friendly Reporting API](#8.5)**: Documentation for `user_report.py`, `error_catalog.py`, and the desensitized run logs for author-facing feedback.

## Quick Reference Tables

### CLI Commands Summary

| Tool | Sub-command | Purpose |
| :--- | :--- | :--- |
| `webnovel` | `preflight` | Check environment, scripts, and Story System health |
| `webnovel` | `where` | Output the resolved project root path |
| `webnovel` | `index` | Invoke `IndexManager` (stats, get-core-entities, etc.) |
| `webnovel` | `state` | Invoke `StateManager` (process-chapter, get-progress) |
| `webnovel` | `rag` | Invoke `RAGAdapter` (index-chapter, search) |
| `webnovel` | `extract-context` | Invoke `ContextPackBuilder` for chapter assembly |
| `webnovel` | `status` | Generate health reports and foreshadowing urgency |

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:75-92](), [webnovel-writer/scripts/data_modules/webnovel.py:171-215]()

---

# Page: StateManager API

# StateManager API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py

</details>



The StateManager is the v5.1 state management module that provides programmatic interfaces for reading and writing to `state.json` while maintaining synchronization with `index.db` (SQLite). It implements atomic write operations, concurrent access safety through file locking, and a pending patch system to prevent race conditions in multi-agent scenarios.

**Scope**: This page documents the `StateManager` class API, its data structures, and internal mechanisms. For high-level architectural context, see [Storage System (v5.1)](#3.2) and [StateManager and Concurrency Control](#3.3). For SQLite-specific operations, see [index.db Schema (v5.1)](#6.2) and [IndexManager CLI Commands](#8.2).

---

## Overview

The `StateManager` class [scripts/data_modules/state_manager.py:106-1124]() serves as the primary interface for managing project state across both JSON and SQLite storage backends. In v5.1, it offloads heavy structured data (entities, aliases, relationships, state changes) to `index.db` while keeping `state.json` under 5KB for runtime metadata like progress tracking, protagonist snapshots, and disambiguation warnings.

**Key responsibilities**:
- Entity lifecycle management (create, read, update) [scripts/data_modules/state_manager.py:650-768]()
- Progress tracking (`current_chapter`, `total_words`) [scripts/data_modules/state_manager.py:540-560]()
- State change history recording [scripts/data_modules/state_manager.py:772-798]()
- Relationship graph management [scripts/data_modules/state_manager.py:809-831]()
- Protagonist state synchronization [scripts/data_modules/state_manager.py:1061-1123]()
- Disambiguation warning collection [scripts/data_modules/state_manager.py:845-932]()
- Atomic writes with concurrent access safety [scripts/data_modules/state_manager.py:196-338]()

**Architecture pattern**: The StateManager implements a **dual-write architecture** where all mutations accumulate in pending patch queues (`_pending_entity_patches`, `_pending_state_changes`, etc.) and are flushed atomically during `save_state()` to both `state.json` and `index.db`. This ensures consistency across storage backends while preventing race conditions.

Sources: [scripts/data_modules/state_manager.py:1-127](), [scripts/data_modules/state_manager.py:106-1124]()

---

## Data Classes

The StateManager defines four primary data classes for type-safe state representation:

### EntityState Dataclass

```mermaid
classDiagram
    class EntityState {
        +str id
        +str name
        +str type
        +str tier
        +List~str~ aliases
        +Dict~str,Any~ attributes
        +int first_appearance
        +int last_appearance
    }
```

**EntityState** [scripts/data_modules/state_manager.py:44-55]() represents a single entity in the narrative world. The `type` field accepts one of five predefined categories: `"角色"`, `"地点"`, `"物品"`, `"势力"`, `"招式"` [scripts/data_modules/state_manager.py:110](). The `tier` field indicates narrative importance: `"核心"`, `"重要"`, `"次要"`, or `"装饰"` [scripts/data_modules/state_manager.py:50]().

### Relationship Dataclass

```mermaid
classDiagram
    class Relationship {
        +str from_entity
        +str to_entity
        +str type
        +str description
        +int chapter
    }
```

**Relationship** [scripts/data_modules/state_manager.py:57-65]() models directed edges in the entity relationship graph. The `type` field categorizes the relationship (e.g., `"师徒"`, `"敌对"`, `"盟友"`), while `description` provides narrative context.

### StateChange Dataclass

```mermaid
classDiagram
    class StateChange {
        +str entity_id
        +str field
        +Any old_value
        +Any new_value
        +str reason
        +int chapter
        +str timestamp
    }
```

**StateChange** [scripts/data_modules/state_manager.py:67-77]() captures an audit trail of entity attribute mutations. The `timestamp` field is auto-populated with ISO 8601 format via `datetime.now().isoformat()` [scripts/data_modules/state_manager.py:76]().

### _EntityPatch Dataclass (Internal)

```mermaid
classDiagram
    class _EntityPatch {
        +str entity_type
        +str entity_id
        +bool replace
        +Optional~Dict~ base_entity
        +Dict top_updates
        +Dict current_updates
        +Optional~int~ appearance_chapter
    }
```

**_EntityPatch** [scripts/data_modules/state_manager.py:79-89]() is an internal data structure used by the pending patch system. It distinguishes between:
- `top_updates`: Metadata changes (`canonical_name`, `tier`, `desc`)
- `current_updates`: Nested state changes (`realm`, `location`, etc.)
- `base_entity`: Full snapshot for new entity creation
- `replace`: Boolean flag indicating new entity vs. incremental update

Sources: [scripts/data_modules/state_manager.py:44-89]()

---

## StateManager Class

### Initialization

```python
StateManager(config=None, enable_sqlite_sync: bool = True)
```

**Parameters**:
- `config`: `DataModulesConfig` instance. If `None`, calls `get_config()` [scripts/data_modules/state_manager.py:124]().
- `enable_sqlite_sync`: Enable SQLite synchronization (default: `True`) [scripts/data_modules/state_manager.py:116]().

**Initialization flow**:

```mermaid
graph TB
    Init["StateManager.__init__()"]
    Init --> LoadConfig["Load config or get_config()"]
    LoadConfig --> SetupLock["Setup lock path:<br/>state.json.lock"]
    SetupLock --> InitSQL{enable_sqlite_sync?}
    InitSQL -->|Yes| ImportSQL["Import SQLStateManager"]
    InitSQL -->|No| SkipSQL["Set _sql_state_manager = None"]
    ImportSQL --> CheckImport{Import successful?}
    CheckImport -->|Yes| CreateSQL["Create SQLStateManager instance"]
    CheckImport -->|No| SilentDegrade["Silent degradation:<br/>_sql_state_manager = None"]
    CreateSQL --> InitPending
    SkipSQL --> InitPending
    SilentDegrade --> InitPending
    InitPending["Initialize pending queues:<br/>_pending_entity_patches<br/>_pending_alias_entries<br/>_pending_state_changes<br/>_pending_structured_relationships<br/>_pending_disambiguation_warnings<br/>_pending_disambiguation_pending<br/>_pending_progress_chapter<br/>_pending_progress_words_delta"]
    InitPending --> InitSQLData["Initialize _pending_sqlite_data:<br/>entities_appeared<br/>entities_new<br/>state_changes<br/>relationships_new<br/>chapter"]
    InitSQLData --> LoadState["_load_state()"]
```

The initialization process sets up multiple pending patch queues [scripts/data_modules/state_manager.py:140-150]() that accumulate mutations until `save_state()` is called. If SQLite sync is enabled, it attempts to import `SQLStateManager` but silently degrades if unavailable [scripts/data_modules/state_manager.py:132-137]().

**Schema enforcement**: The `_ensure_state_schema()` method [scripts/data_modules/state_manager.py:165-225]() guarantees that `state.json` contains required top-level keys like `project_info`, `progress`, `protagonist_state`, `world_settings`, `plot_threads`, `strand_tracker`, etc. In v5.1, it explicitly handles the migration of list-based relationships to `structured_relationships` and manages the transition to SQLite [scripts/data_modules/state_manager.py:175-181]().

Sources: [scripts/data_modules/state_manager.py:116-225]()

---

## Progress Management

### get_current_chapter()

```python
def get_current_chapter(self) -> int
```

Returns the current chapter number from `state["progress"]["current_chapter"]` [scripts/data_modules/state_manager.py:540-542]().

### update_progress()

```python
def update_progress(self, chapter: int, words: int = 0)
```

Updates both in-memory state and pending patch queues:
1. Sets `progress["current_chapter"]` to the provided chapter [scripts/data_modules/state_manager.py:550]().
2. Increments `progress["total_words"]` by `words` if non-zero [scripts/data_modules/state_manager.py:551-552]().
3. Records pending changes: `_pending_progress_chapter = max(existing, chapter)` and `_pending_progress_words_delta += words` [scripts/data_modules/state_manager.py:554-559]().

The merge strategy during `save_state()` uses `max()` for chapter (to handle concurrent chapter writes) and `sum()` for word deltas (accumulative) [scripts/data_modules/state_manager.py:243-250]().

Sources: [scripts/data_modules/state_manager.py:540-560]()

---

## Entity Management (CRUD)

The StateManager provides SQLite-first entity operations with automatic fallback to in-memory `state.json` for backward compatibility.

### get_entity()

```python
def get_entity(self, entity_id: str, entity_type: str = None) -> Optional[Dict]
```

**Retrieval strategy** [scripts/data_modules/state_manager.py:563-580]():
1. **Primary**: Query `_sql_state_manager._index_manager.get_entity(entity_id)` if SQLite sync enabled [scripts/data_modules/state_manager.py:566-569]().
2. **Fallback**: Search in-memory `state["entities_v3"][entity_type][entity_id]` if provided [scripts/data_modules/state_manager.py:572-574]().
3. **Exhaustive**: Iterate all entity types if `entity_type` is `None` [scripts/data_modules/state_manager.py:576-580]().

**Return format** (v5.1):
```python
{
    "id": "xiao_yan",
    "type": "角色",
    "canonical_name": "萧炎",
    "tier": "核心",
    "desc": "主角",
    "current_json": {"realm": "斗帝", "location": "天云宗"},
    "first_appearance": 1,
    "last_appearance": 100,
    "is_protagonist": True
}
```

### get_entity_type()

```python
def get_entity_type(self, entity_id: str) -> Optional[str]
```

Returns the entity's type string (`"角色"`, `"地点"`, etc.) by querying SQLite first [scripts/data_modules/state_manager.py:582-594]().

### get_all_entities()

```python
def get_all_entities(self) -> Dict[str, Dict]
```

Returns a flattened dictionary of all entities keyed by `entity_id`. In v5.1, it iterates through all five entity types using `_index_manager.get_entities_by_type()` [scripts/data_modules/state_manager.py:596-615](), producing:

```python
{
    "xiao_yan": {..., "type": "角色"},
    "tian_yun_zong": {..., "type": "地点"},
    ...
}
```

### add_entity()

```python
def add_entity(self, entity: EntityState) -> bool
```

Creates a new entity with the following workflow:

```mermaid
graph TB
    Input["add_entity(entity: EntityState)"]
    Input --> Validate["Validate entity_type<br/>in ENTITY_TYPES"]
    Validate --> InitV3["Initialize entities_v3<br/>if missing"]
    InitV3 --> CheckExists{Entity exists?}
    CheckExists -->|Yes| ReturnFalse["Return False"]
    CheckExists -->|No| BuildV3["Build v3_entity dict:<br/>canonical_name<br/>tier<br/>desc<br/>current<br/>first_appearance<br/>last_appearance<br/>history"]
    BuildV3 --> UpdateMem["Update in-memory<br/>state['entities_v3']"]
    UpdateMem --> CreatePatch["Create _EntityPatch:<br/>replace=True<br/>base_entity=v3_entity"]
    CreatePatch --> AddPending["Add to _pending_entity_patches"]
    AddPending --> RegisterAliases["Register aliases to SQLite:<br/>canonical_name + entity.aliases"]
    RegisterAliases --> ReturnTrue["Return True"]
```

**Key details**:
- Converts `EntityState` to v3 format [scripts/data_modules/state_manager.py:667-676]().
- Creates a `_EntityPatch` with `replace=True` and `base_entity` populated [scripts/data_modules/state_manager.py:679-684]().
- Immediately registers aliases to SQLite if sync enabled [scripts/data_modules/state_manager.py:687-692]().

### update_entity()

```python
def update_entity(self, entity_id: str, updates: Dict[str, Any], entity_type: str = None) -> bool
```

Updates entity attributes with field-level merge logic:

**Update routing** [scripts/data_modules/state_manager.py:703-745]():

| Update Key | Behavior | Patch Queue |
|------------|----------|-------------|
| `"attributes"` (dict) | Merge into `entity["current"]` | `patch.current_updates` |
| `"current"` (dict) | Merge into `entity["current"]` | `patch.current_updates` |
| Other keys | Overwrite `entity[key]` | `patch.top_updates` |

The `_EntityPatch` accumulates both `top_updates` and `current_updates` separately, allowing the merge logic in `_sync_pending_patches_to_sqlite()` to apply them correctly [scripts/data_modules/state_manager.py:429-480]().

Sources: [scripts/data_modules/state_manager.py:561-768]()

---

## State Change Recording

### record_state_change()

```python
def record_state_change(
    entity_id: str,
    field: str,
    old_value: Any,
    new_value: Any,
    reason: str,
    chapter: int
)
```

Records an audit trail entry in the state change history [scripts/data_modules/state_manager.py:772-798]():

1. Creates a `StateChange` dataclass with auto-populated `timestamp`.
2. Converts to dict via `asdict(change)`.
3. Appends to in-memory `state["state_changes"]`.
4. Queues to `_pending_state_changes` for SQLite sync.
5. **Side effect**: Calls `update_entity(entity_id, {"attributes": {field: new_value}})` to update the entity's current state [scripts/data_modules/state_manager.py:797]().

### get_state_changes()

```python
def get_state_changes(self, entity_id: Optional[str] = None) -> List[Dict]
```

Retrieves state change history, optionally filtered by `entity_id` [scripts/data_modules/state_manager.py:800-805]().

Sources: [scripts/data_modules/state_manager.py:770-805]()

---

## Relationship Management

### add_relationship()

```python
def add_relationship(
    from_entity: str,
    to_entity: str,
    rel_type: str,
    description: str,
    chapter: int
)
```

Creates a directed relationship edge [scripts/data_modules/state_manager.py:809-831]():

1. Constructs a `Relationship` dataclass.
2. Converts to dict via `asdict(rel)`.
3. Appends to `state["structured_relationships"]` [scripts/data_modules/state_manager.py:827]().
4. Queues to `_pending_structured_relationships` for SQLite sync.

**Naming convention**: v5.0+ uses `structured_relationships` (list of relationship objects) vs. `relationships` (dict of character relationship summaries) to avoid collision [scripts/data_modules/state_manager.py:826-827]().

Sources: [scripts/data_modules/state_manager.py:807-841]()

---

## Batch Processing

### process_chapter_result()

```python
def process_chapter_result(self, chapter: int, result: Dict) -> List[str]
```

The primary batch processing method used by the Data Agent to apply extraction results. It processes five result categories in sequence:

```mermaid
graph TB
    Input["process_chapter_result(chapter, result)"]
    Input --> SetChapter["_pending_sqlite_data['chapter'] = chapter"]
    
    SetChapter --> ProcessAppeared["Process entities_appeared:<br/>For each entity:<br/>- update_entity_appearance()<br/>- Cache to _pending_sqlite_data"]
    
    ProcessAppeared --> ProcessNew["Process entities_new:<br/>For each entity:<br/>- Create EntityState<br/>- add_entity()<br/>- Cache to _pending_sqlite_data"]
    
    ProcessNew --> ProcessChanges["Process state_changes:<br/>For each change:<br/>- record_state_change()<br/>- Cache to _pending_sqlite_data"]
    
    ProcessChanges --> ProcessRels["Process relationships_new:<br/>For each relationship:<br/>- add_relationship()<br/>- Cache to _pending_sqlite_data"]
    
    ProcessRels --> ProcessUncertain["Process uncertain:<br/>Call _record_disambiguation()"]
    
    ProcessUncertain --> UpdateProgress["update_progress(chapter)"]
    
    UpdateProgress --> SyncProtag["sync_protagonist_from_entity()"]
    
    SyncProtag --> ReturnWarnings["Return warnings"]
```

**Input format** [scripts/data_modules/state_manager.py:934-1012]():

```python
result = {
    "entities_appeared": [{"id": "xiao_yan", "type": "角色"}],
    "entities_new": [{"suggested_id": "yao_lao", "name": "药老", "type": "角色"}],
    "state_changes": [{"entity_id": "xiao_yan", "field": "realm", "new": "斗师"}],
    "relationships_new": [{"from": "xiao_yan", "to": "yao_lao", "type": "师徒"}],
    "uncertain": [{"mention": "小炎子", "suggested": "xiao_yan", "confidence": 0.75}]
}
```

**Disambiguation handling**: The `_record_disambiguation()` method [scripts/data_modules/state_manager.py:845-932]() applies a confidence strategy:
- `confidence >= 0.5`: Add to `disambiguation_warnings` [scripts/data_modules/state_manager.py:922-926]().
- `confidence < 0.5`: Add to `disambiguation_pending` for manual review [scripts/data_modules/state_manager.py:927-930]().

Sources: [scripts/data_modules/state_manager.py:934-1012]()

---

## Protagonist Synchronization

The StateManager maintains bidirectional synchronization between `entities_v3[entity_id]` and `protagonist_state`.

### sync_protagonist_from_entity()

```python
def sync_protagonist_from_entity(self, entity_id: str = None)
```

Copies entity state to `protagonist_state` snapshot [scripts/data_modules/state_manager.py:1061-1092]():

```mermaid
graph LR
    Entity["entities_v3[entity_id]['current']"]
    Entity -->|realm, layer| Power["protagonist_state['power']"]
    Entity -->|location| Location["protagonist_state['location']"]
```

**Synchronized fields**:
- `current["realm"]` → `protagonist_state["power"]["realm"]`
- `current["location"]` → `protagonist_state["location"]["current"]`

Sources: [scripts/data_modules/state_manager.py:1041-1123]()

---

## Internal Mechanisms

### Pending Patch System

The StateManager accumulates mutations in multiple pending queues before flushing to disk [scripts/data_modules/state_manager.py:140-150]():

```mermaid
graph TB
    subgraph "Pending Queues"
        EPatch["_pending_entity_patches<br/>Dict[Tuple[str,str], _EntityPatch]"]
        AEntry["_pending_alias_entries"]
        SChange["_pending_state_changes"]
        SRel["_pending_structured_relationships"]
        DWarn["_pending_disambiguation_warnings"]
        DPend["_pending_disambiguation_pending"]
        ProgCh["_pending_progress_chapter"]
        ProgWords["_pending_progress_words_delta"]
    end
    
    subgraph "Write Methods"
        AddEntity["add_entity()"]
        UpdateEntity["update_entity()"]
        RecordChange["record_state_change()"]
        AddRel["add_relationship()"]
        ProcessChapter["process_chapter_result()"]
        UpdateProgress["update_progress()"]
    end
    
    AddEntity --> EPatch
    UpdateEntity --> EPatch
    RecordChange --> SChange
    AddRel --> SRel
    ProcessChapter --> DWarn
    ProcessChapter --> DPend
    UpdateProgress --> ProgCh
    UpdateProgress --> ProgWords
    
    subgraph "Flush"
        SaveState["save_state()"]
    end
    
    EPatch --> SaveState
    AEntry --> SaveState
    SChange --> SaveState
    SRel --> SaveState
    DWarn --> SaveState
    DPend --> SaveState
    ProgCh --> SaveState
    ProgWords --> SaveState
```

### Lock-Reread-Merge-Write Pattern

The `save_state()` method [scripts/data_modules/state_manager.py:196-338]() implements a conflict resolution pattern using `filelock` [scripts/data_modules/state_manager.py:227]():

```mermaid
sequenceDiagram
    participant Method as save_state()
    participant Lock as state.json.lock
    participant Disk as state.json
    participant SQLite as index.db
    
    Method->>Lock: Acquire lock
    Method->>Disk: read_json_safe()
    Method->>Method: Merge progress (max chapter, sum words)
    Method->>Method: Merge disambiguation (deduplicate + truncate)
    Method->>Method: Remove SQLite-migrated fields
    Method->>Disk: atomic_write_json()
    Method->>Method: _sync_to_sqlite()
    Method->>SQLite: Flush pending patches
    Method->>Method: Clear pending queues
    Method->>Lock: Release lock
```

**v5.1 enforcement**: The pattern forcibly removes `entities_v3`, `alias_index`, `state_changes`, and `structured_relationships` from `state.json` after merge, ensuring these fields never reappear [scripts/data_modules/state_manager.py:254-259]().

Sources: [scripts/data_modules/state_manager.py:196-338](), [scripts/data_modules/state_manager.py:340-527]()

---

## CLI Interface

The StateManager provides a command-line interface for direct state inspection and manipulation [scripts/data_modules/state_manager.py:1126-1197]():

### Available Commands

```bash
# Get current progress
python -m scripts.data_modules.state_manager get-progress

# Get specific entity
python -m scripts.data_modules.state_manager get-entity --id xiao_yan

# List all entities
python -m scripts.data_modules.state_manager list-entities

# Process Data Agent result
python -m scripts.data_modules.state_manager process-chapter \
    --chapter 50 \
    --data '{"entities_appeared":[...],"entities_new":[...]}'
```

Sources: [scripts/data_modules/state_manager.py:1126-1197]()

---

# Page: IndexManager CLI Commands

# IndexManager CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py
- webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
- webnovel-writer/scripts/data_modules/webnovel.py
- webnovel-writer/scripts/review_pipeline.py

</details>



## Purpose and Scope

The `IndexManager` provides a command-line interface for interacting with `index.db`, the SQLite database that stores structured entity data in the v5.1+ architecture. These commands enable reading and writing entities, aliases, state changes, relationships, and chapter metadata. In the modern unified architecture, these operations are typically routed through `webnovel.py`, which serves as the stable entry point for all skills and agents [webnovel-writer/scripts/data_modules/webnovel.py:4-9]().

The `IndexManager` implementation utilizes a mixin-based architecture, inheriting functionality from specialized classes such as `IndexChapterMixin`, `IndexEntityMixin`, `IndexDebtMixin`, `IndexReadingMixin`, and `IndexObservabilityMixin` [webnovel-writer/scripts/data_modules/index_manager.py:231-232]().

---

## Command Invocation Pattern

The system uses a unified CLI entry point to manage path resolution and environment setup. While direct module calls are possible, the recommended pattern uses the `webnovel` wrapper to avoid path and argument errors [webnovel-writer/scripts/data_modules/webnovel.py:7-9]().

### Unified Entry Point (Recommended)
```bash
python scripts/data_modules/webnovel.py --project-root <path> index <command> [options]
```

### Direct Module Invocation
```bash
python -m data_modules.index_manager <command> [options] --project-root <path>
```

The system automatically resolves the `project_root` by looking for `.webnovel/state.json` if the path is not explicitly provided [webnovel-writer/scripts/data_modules/webnovel.py:48-53]().

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:1-21](), [webnovel-writer/scripts/data_modules/index_manager.py:231-240]()

---

## Command Architecture Overview

### CLI Routing and Data Flow

```mermaid
graph TB
    subgraph "Unified Entry Point [webnovel.py]"
        U_CLI["webnovel.py main()"]
        PROJ_LOC["project_locator.py<br/>resolve_project_root()"]
    end

    subgraph "IndexManager Mixins [index_manager.py]"
        CLI["IndexManager Class"]
        CH_MIXIN["IndexChapterMixin"]
        EN_MIXIN["IndexEntityMixin"]
        DB_MIXIN["IndexDebtMixin"]
        RD_MIXIN["IndexReadingMixin"]
        OB_MIXIN["IndexObservabilityMixin"]
    end
    
    subgraph "index.db Schema [SQLite]"
        ENTITIES[("entities table<br/>canonical_name, tier,<br/>current_json, is_protagonist")]
        ALIASES[("aliases table<br/>alias, entity_id,<br/>entity_type")]
        STATECHANGES[("state_changes table<br/>entity_id, field,<br/>old/new_value, reason")]
        DEBT[("chase_debt table<br/>debt_type, amount,<br/>interest_rate")]
        METRICS[("review_metrics table<br/>overall_score,<br/>dimension_scores")]
        INVALID[("invalid_facts table<br/>fact_id, status")]
    end
    
    U_CLI --> PROJ_LOC
    PROJ_LOC --> CLI
    CLI --> CH_MIXIN
    CLI --> EN_MIXIN
    CLI --> DB_MIXIN
    
    EN_MIXIN --> ENTITIES
    EN_MIXIN --> ALIASES
    EN_MIXIN --> STATECHANGES
    DB_MIXIN --> DEBT
    OB_MIXIN --> METRICS
    OB_MIXIN --> INVALID
```

**IndexManager Architecture**: The `IndexManager` aggregates functionality from multiple mixins to provide a unified interface to the `index.db` SQLite tables [webnovel-writer/scripts/data_modules/index_manager.py:47-51]().

Sources: [webnovel-writer/scripts/data_modules/index_manager.py:34-51](), [webnovel-writer/scripts/data_modules/index_manager.py:231-232](), [webnovel-writer/scripts/data_modules/webnovel.py:111-130]()

---

## Query Commands (Read Operations)

### get-core-entities
Retrieves core entities (tier: "核心", "重要") from the database.
**Database Operation:** Queries `entities` table filtered by `tier` and `is_archived=0` [webnovel-writer/scripts/data_modules/index_manager.py:82-95]().

### get-by-alias
Finds an entity by its alias. This supports the v5.1 one-to-many alias resolution logic [webnovel-writer/scripts/data_modules/index_manager.py:30-32]().
**Database Operation:** Queries the `aliases` table and joins with `entities`.

### stats
Displays database statistics, including entity counts by type and chapter coverage [webnovel-writer/scripts/data_modules/index_manager.py:14-15]().
**Database Operation:** Executes `COUNT` queries across `entities`, `chapters`, and `scenes`.

Sources: [webnovel-writer/scripts/data_modules/index_manager.py:28-33](), [webnovel-writer/scripts/data_modules/index_manager.py:82-95]()

---

## Mutation Commands (Write Operations)

### upsert-entity
Creates or updates an entity. This command handles `EntityMeta` objects [webnovel-writer/scripts/data_modules/index_manager.py:82-95]().
**Database Operation:** `INSERT OR REPLACE` into `entities`. If `update_metadata` is true, it also refreshes the alias index [webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py:130-142]().

### register-alias
Registers a new alias for an existing entity [webnovel-writer/scripts/data_modules/tests/test_data_modules.py:78-83]().
**Database Operation:** Inserts a row into the `aliases` table.

### process-chapter
The primary command for the Data Agent to commit chapter results [webnovel-writer/scripts/data_modules/webnovel.py:16-17]().
**Database Operation:** Atomic transaction updating `chapters`, `scenes`, and entity `last_appearance` values [webnovel-writer/scripts/data_modules/index_manager.py:246-270]().

### accrue-interest
v5.3+ command to calculate and apply interest to "Chase Debt" (reading power debt) [webnovel-writer/scripts/data_modules/index_manager.py:15-16]().
**Database Operation:** Updates `current_amount` in `chase_debt` based on `interest_rate` [webnovel-writer/scripts/data_modules/index_manager.py:152-165]().

### save-review-metrics
Saves results from the 5-dimensional review gate into the database [webnovel-writer/scripts/review_pipeline.py:179-180]().
**Database Operation:** Inserts `ReviewMetrics` into the `review_metrics` table [webnovel-writer/scripts/data_modules/index_manager.py:196-207]().

### mark-invalid
Marks a fact or entity state as invalid/hallucinated [webnovel-writer/scripts/data_modules/index_manager.py:18-19]().
**Database Operation:** Inserts into the `invalid_facts` table.

Sources: [webnovel-writer/scripts/data_modules/index_manager.py:15-20](), [webnovel-writer/scripts/data_modules/index_manager.py:231-270](), [webnovel-writer/scripts/review_pipeline.py:172-182]()

---

## CLI Integration Workflow

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Command (Claude Code)"
        CMD["/webnovel-write<br/>(Chapter 100)"]
    end

    subgraph "CLI Entry Logic [webnovel.py]"
        W_PY["webnovel.py"]
        RESOLVE["_resolve_root()"]
        MOD_RUN["_run_data_module()"]
    end

    subgraph "Index Management Logic"
        INDEX_M["IndexManager Class"]
        CH_PROC["process_chapter()"]
        MET_SAVE["save_review_metrics()"]
    end

    subgraph "Storage [index.db]"
        CH_TAB["chapters table"]
        MET_TAB["review_metrics table"]
    end

    CMD -->|executes| W_PY
    W_PY --> RESOLVE
    W_PY --> MOD_RUN
    MOD_RUN -->|calls| INDEX_M
    INDEX_M --> CH_PROC
    INDEX_M --> MET_SAVE
    CH_PROC -->|SQL| CH_TAB
    MET_SAVE -->|SQL| MET_TAB
```

**Workflow Mapping**: When the user triggers a write workflow, `webnovel.py` isolates the environment and forwards the call to `IndexManager` (via `_run_data_module`), which executes the appropriate mixin logic to update SQLite tables [webnovel-writer/scripts/data_modules/webnovel.py:111-130](), [webnovel-writer/scripts/data_modules/index_manager.py:231-232]().

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:111-130](), [webnovel-writer/scripts/data_modules/index_manager.py:231-240](), [webnovel-writer/scripts/review_pipeline.py:172-200]()

---

## Implementation Details

### Mixin-Based Architecture
The `IndexManager` is composed of several mixins to keep the logic modular:
*   `IndexChapterMixin`: Handles chapter and scene metadata [webnovel-writer/scripts/data_modules/index_manager.py:47]().
*   `IndexEntityMixin`: Manages entities, aliases, and state changes [webnovel-writer/scripts/data_modules/index_manager.py:48]().
*   `IndexDebtMixin`: Tracks "Chase Debt" and interest [webnovel-writer/scripts/data_modules/index_manager.py:49]().
*   `IndexReadingMixin`: Manages chapter reading power metrics [webnovel-writer/scripts/data_modules/index_manager.py:50]().
*   `IndexObservabilityMixin`: Records review metrics and tool stats [webnovel-writer/scripts/data_modules/index_manager.py:51]().

### Unified Entry Point (webnovel.py)
The unified CLI script performs three critical tasks:
1.  **Project Localization**: Automatically finds the book root containing `.webnovel/state.json` [webnovel-writer/scripts/data_modules/webnovel.py:48-54]().
2.  **Argument Stripping**: Prevents downstream `argparse` conflicts by removing the `--project-root` argument before forwarding to specific modules [webnovel-writer/scripts/data_modules/webnovel.py:56-72]().
3.  **Module Isolation**: Uses `importlib` and `sys.argv` manipulation to run sub-modules as if they were standalone scripts [webnovel-writer/scripts/data_modules/webnovel.py:111-130]().

Sources: [webnovel-writer/scripts/data_modules/webnovel.py:48-130](), [webnovel-writer/scripts/data_modules/index_manager.py:47-51]()

---

# Page: ContextPackBuilder API

# ContextPackBuilder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/__init__.py
- webnovel-writer/scripts/data_modules/context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_context_manager.py
- webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
- webnovel-writer/scripts/extract_chapter_context.py

</details>



The `ContextPackBuilder` (implemented via `ContextManager` and `extract_chapter_context.py`) provides a structured API for assembling comprehensive context packs for chapter writing. It aggregates data from multiple sources (`state.json`, `index.db`, outlines, settings, and RAG retrieval) into a standardized JSON structure consumed by the Context Agent. This system implements the v5.1+ hybrid data access with intelligent weighting, ranking, and memory orchestration.

For information about how the Context Agent uses context packs in the chapter writing workflow, see [Step 1: Context Agent](). For programmatic state manipulation, see [StateManager API](). For entity queries, see [IndexManager CLI Commands]().

Sources: [scripts/data_modules/context_manager.py:4-23](), [scripts/extract_chapter_context.py:4-11]()

---

## Purpose and Scope

The Context Pack Builder serves four primary functions:

1.  **Data Aggregation**: Collects context from 10+ distinct data sources including outlines, state, entities, aliases, foreshadowing, project memory, and RAG results.
2.  **Weighted Assembly**: Applies template-based weights (e.g., `plot`, `battle`, `drama`) to prioritize different context sections within a token budget.
3.  **Memory Orchestration**: Integrates with the `MemoryOrchestrator` (v6.x) to inject working, episodic, and semantic memory layers.
4.  **Context Ranking**: Uses `ContextRanker` to score and prune items based on relevance to the current chapter outline.

Sources: [scripts/data_modules/context_manager.py:62-94](), [scripts/data_modules/context_manager.py:102-118](), [scripts/data_modules/context_manager.py:168-178]()

---

## System Integration

### Context Assembly Workflow

The assembly process bridges the gap between raw data storage and the LLM's prompt space, incorporating the new Story Contract and Memory systems.

Title: Context Assembly Data Flow (v6.2)
```mermaid
graph TB
    subgraph "ContextManager.build_context()"
        INIT["__init__(config)"]
        MEM_ORCH["MemoryOrchestrator.build_memory_pack()"]
        BUILD_PACK["_build_pack(chapter)"]
        RANK["context_ranker.rank_pack()"]
        ASSEMBLE["_assemble_json_payload()"]
    end
    
    subgraph "Data Sources (Natural Language & DB)"
        OUTLINE["load_chapter_outline()"]
        STATE["state.json<br/>protagonist_state"]
        INDEX["index.db<br/>IndexManager"]
        RAG["RAGAdapter<br/>Vector/BM25 Search"]
        CONTRACT["story_contracts<br/>MASTER_SETTING"]
        GUIDE["writing_guidance_builder"]
    end
    
    subgraph "Output Structure (Context Contract v3)"
        CORE["core: outline, protagonist, summaries"]
        SCENE["scene: locations, characters, RAG"]
        GLOBAL["global: worldview, power, genre"]
        LTM["long_term_memory: working/episodic/semantic"]
        STORY_C["story_contract: master/chapter/volume"]
    end

    OUTLINE --> BUILD_PACK
    STATE --> BUILD_PACK
    INDEX --> BUILD_PACK
    RAG --> BUILD_PACK
    CONTRACT --> BUILD_PACK
    
    BUILD_PACK --> RANK
    RANK --> ASSEMBLE
    
    ASSEMBLE --> CORE
    ASSEMBLE --> SCENE
    ASSEMBLE --> GLOBAL
    ASSEMBLE --> LTM
    ASSEMBLE --> STORY_C
    
    CORE --> OUTPUT["Final Context Pack JSON"]
    SCENE --> OUTPUT
    LTM --> OUTPUT
    STORY_C --> OUTPUT
```

Sources: [scripts/data_modules/context_manager.py:102-118](), [scripts/data_modules/context_manager.py:120-141](), [scripts/data_modules/context_manager.py:165-210]()

---

## Class Reference: ContextManager

The `ContextManager` class is the central orchestrator for context assembly.

**Location:** [scripts/data_modules/context_manager.py:58-94]()

### Key Methods

#### build_context()
`build_context(chapter: int, template: str | None = None, max_chars: Optional[int] = None) -> Dict[str, Any]`

The main entry point. It resolves the active template, builds the raw pack, applies ranking logic, and assembles the final JSON payload. It automatically enables the `ContextRanker` if configured.

Sources: [scripts/data_modules/context_manager.py:102-118]()

#### _assemble_json_payload()
`_assemble_json_payload(pack: Dict[str, Any], template: str = DEFAULT_TEMPLATE) -> Dict[str, Any]`

Transforms the raw `pack` into the final structure by applying weights and section ordering. It includes `meta` information like the `context_contract_version` (currently v3) and the `context_weight_stage`.

Sources: [scripts/data_modules/context_manager.py:120-141]()

#### _build_pack()
Internal method that aggregates raw data:
*   **Memory Orchestration**: If `context_use_memory_orchestrator` is enabled, it fetches working, episodic, and semantic memory layers.
*   **Core**: Chapter outline via `load_chapter_outline` and protagonist state.
*   **Story Contracts**: Loads `MASTER_SETTING`, `VOLUME_BRIEF`, and `CHAPTER_BRIEF` via `load_runtime_sources`.
*   **Scene**: Appearing characters (filtered by confidence and invalid status) and location context.
*   **RAG**: Dynamic retrieval using the chapter outline as a query.
*   **Guidance**: Writing checklists and methodology strategy cards.

Sources: [scripts/data_modules/context_manager.py:165-220](), [scripts/data_modules/context_manager.py:33-33]()

---

## Context Weighting and Ranking

### Template-Based Weighting
The system uses `TEMPLATE_WEIGHTS` to allocate the budget across sections.

| Section | Plot Template | Battle Template | Drama Template |
| :--- | :--- | :--- | :--- |
| `core` | 0.35 | 0.30 | 0.30 |
| `scene` | 0.25 | 0.40 | 0.30 |
| `global` | 0.15 | 0.15 | 0.15 |
| `writing_guidance` | 0.10 | 0.05 | 0.10 |

Sources: [scripts/data_modules/context_weights.py:34-38](), [scripts/data_modules/context_manager.py:131-136]()

### ContextRanker Scoring
The `ContextRanker` (at `scripts/data_modules/context_ranker.py`) scores entities and RAG results based on their presence in the current chapter outline.

Title: Ranking Logic
```mermaid
graph LR
    OUTLINE["Chapter Outline"]
    ITEM["Context Item<br/>(Character/Scene)"]
    
    subgraph "Scoring Rules"
        MATCH["Name Match: +1.0"]
        ALIAS["Alias Match: +0.8"]
        DESC["Desc Match: +0.3"]
        TIER["Tier Multiplier:<br/>Core x1.5"]
    end
    
    OUTLINE & ITEM --> MATCH
    OUTLINE & ITEM --> ALIAS
    OUTLINE & ITEM --> DESC
    
    MATCH & ALIAS & DESC --> TIER --> FINAL_SCORE["Final Relevance Score"]
```

Sources: [scripts/data_modules/context_manager.py:115-116](), [scripts/data_modules/tests/test_context_manager.py:67-74]()

---

## Output Structure (Context Contract v3)

The resulting context pack follows a standardized schema divided into logical sections.

| Section | Content | Source |
| :--- | :--- | :--- |
| `meta` | `chapter`, `template`, `context_contract_version: v3` | Internal |
| `core` | `chapter_outline`, `protagonist_snapshot`, `recent_summaries` | `state.json`, `extract_chapter_context.py` |
| `story_contract` | `master_setting`, `volume_brief`, `chapter_brief` | `story_runtime_sources.py` |
| `scene` | `location_context`, `appearing_characters`, `rag_context` | `index.db`, `RAGAdapter` |
| `long_term_memory` | `working_memory`, `episodic_memory`, `semantic_memory` | `MemoryOrchestrator` |
| `writing_guidance`| `strategy_card`, `writing_checklist` | `writing_guidance_builder.py` |
| `alerts` | `disambiguation_warnings`, `pending_invalid_facts` | `IndexManager`, `state.json` |

Sources: [scripts/data_modules/context_manager.py:124-131](), [scripts/data_modules/context_manager.py:77-94](), [scripts/data_modules/tests/test_context_manager.py:109-116]()

---

## Extraction Utilities (`extract_chapter_context.py`)

This script provides standalone utilities used by both the `ContextManager` and CLI tools.

*   **`extract_chapter_outline`**: Uses `load_chapter_outline` to find the relevant segment in volume-based or chapter-based outline files.
*   **`extract_state_summary`**: Provides a human-readable summary of `state.json` fields including Protagonist power, current location, and strand history (supporting both `strand` and `dominant` keys).
*   **`_search_with_rag`**: Orchestrates the `RAGAdapter` to perform hybrid search (Vector + BM25) based on keywords found in the chapter outline. It includes a fallback to BM25 if no embedding API key is present.

Sources: [scripts/extract_chapter_context.py:66-68](), [scripts/extract_chapter_context.py:110-161](), [scripts/extract_chapter_context.py:194-220](), [scripts/extract_chapter_context.py:212-214]()

---

## Configuration Options

Configuration is managed via `DataModulesConfig`. Key parameters affecting context assembly include:

*   **`context_ranker_enabled`**: (bool) Whether to use `ContextRanker` to prune low-relevance items.
*   **`context_use_memory_orchestrator`**: (bool) Whether to enable the v6.x long-term memory system.
*   **`context_recent_summaries_window`**: (int) Number of previous chapters to include in the summary list.
*   **`rag_top_k`**: (int) Number of RAG results to retrieve for the `rag_context` section.

Sources: [scripts/data_modules/context_manager.py:115-115](), [scripts/data_modules/context_manager.py:168-168](), [scripts/data_modules/context_manager.py:185-185](), [scripts/extract_chapter_context.py:198-198]()

---

# Page: RAGAdapter CLI Commands

# RAGAdapter CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/cli_args.py
- webnovel-writer/scripts/data_modules/index_entity_mixin.py
- webnovel-writer/scripts/data_modules/memory/store.py
- webnovel-writer/scripts/data_modules/rag_adapter.py
- webnovel-writer/scripts/data_modules/sql_state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_project_locator.py
- webnovel-writer/scripts/data_modules/tests/test_projection_schema_compat.py
- webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py
- webnovel-writer/scripts/data_modules/vector_projection_writer.py
- webnovel-writer/scripts/project_locator.py

</details>



## Purpose and Scope

This page documents the command-line interface and internal logic for `data_modules.rag_adapter`, the component responsible for vector embedding storage, BM25 indexing, and hybrid retrieval. The RAGAdapter manages the `vectors.db` SQLite database, which stores scene-level, event, and summary embeddings to support semantic search during context assembly. It implements the **QueryRouter** logic, **RRF (Reciprocal Rank Fusion)** algorithm, and **BM25 fallback** mechanisms to ensure robust retrieval even when embedding services are unavailable.

---

## Overview

The RAGAdapter provides CLI commands and programmatic APIs for:
- **Indexing chapter scenes**: Generating embeddings via external APIs and updating local SQLite/BM25 indexes.
- **Hybrid Retrieval**: Combining vector similarity with keyword relevance.
- **Vector Management**: Monitoring database health, schema migrations, and statistics.
- **Projection Writing**: Atomic updates to the vector database via the `VectorProjectionWriter` [scripts/data_modules/vector_projection_writer.py:18-18]().

All commands are typically invoked via the unified entry point:
```bash
python scripts/webnovel.py --project-root <path> rag <command> [options]
```

**Sources:** [scripts/data_modules/rag_adapter.py:68-70](), [scripts/data_modules/vector_projection_writer.py:1-20]()

---

## Architecture and Data Flow

The RAG system bridges the gap between natural language (chapter text) and high-dimensional vector space (embeddings).

### Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        TXT["Chapter Text (.md)"]
        SUM["Scene/Event Summary (String)"]
        QUERY["User Query (Natural Language)"]
    end

    subgraph "Code Entity Space (scripts/data_modules/)"
        VPW["VectorProjectionWriter (vector_projection_writer.py)"]
        RA["RAGAdapter (rag_adapter.py)"]
        API["APIClient (api_client.py)"]
        QR["QueryRouter (query_router.py)"]
    end

    subgraph "Storage Space (.webnovel/)"
        VDB[("vectors.db (SQLite)")]
        BM25["FTS5 Virtual Table"]
    end

    TXT -- "Data Agent Extraction" --> VPW
    VPW -- "collect_chunks()" --> SUM
    SUM -- "embed()" --> API
    API -- "Vector [float]" --> RA
    RA -- "INSERT" --> VDB
    RA -- "Tokenize" --> BM25

    QUERY -- "route()" --> QR
    QR -- "search()" --> RA
    RA -- "Vector Search" --> VDB
    RA -- "Keyword Search" --> BM25
    RA -- "RRF Fusion" --> RA
```

**Sources:** [scripts/data_modules/rag_adapter.py:34-35](), [scripts/data_modules/vector_projection_writer.py:44-45](), [scripts/data_modules/rag_adapter.py:68-75]()

---

## Command Reference

### `index-chapter`
Indexes a chapter's content into the vector database. This process handles multiple chunk types including summaries, scenes, events, and entity deltas.

**Usage:**
```bash
python scripts/webnovel.py --project-root "." rag index-chapter --chapter 1
```

**Implementation Logic:**
1. **Chunk Collection**: `VectorProjectionWriter._collect_chunks` gathers text from the commit payload [scripts/data_modules/vector_projection_writer.py:44-45]().
2. **Chunk Types**:
    - `summary`: Chapter-level summary [scripts/data_modules/vector_projection_writer.py:58-58]().
    - `scene`: Specific scenes with location/content [scripts/data_modules/vector_projection_writer.py:115-115]().
    - `event`: Plot events (e.g., power breakthroughs) [scripts/data_modules/vector_projection_writer.py:76-76]().
    - `entity_delta`: Changes to entity state [scripts/data_modules/vector_projection_writer.py:94-94]().
3. **ID Generation**: Uses `_unique_chunk_id` to create stable, hash-based IDs (e.g., `ch0001_scene_a1b2c3d4e5f6`) [scripts/data_modules/vector_projection_writer.py:134-137]().
4. **Embedding Generation**: Calls the configured embedding API.
5. **Storage**: Inserts into the `vectors` table in `vectors.db` [scripts/data_modules/rag_adapter.py:209-220]().

**Sources:** [scripts/data_modules/vector_projection_writer.py:44-120](), [scripts/data_modules/rag_adapter.py:41-51]()

### `stats`
Displays the current state of the vector database, including schema version and item counts.

**Usage:**
```bash
python scripts/webnovel.py --project-root "." rag stats
```

**Sources:** [scripts/data_modules/rag_adapter.py:187-204]()

---

## Retrieval Logic

### QueryRouter Modes
The `QueryRouter` determines the retrieval strategy based on the query content and system configuration.

| Mode | Description | Fallback |
| :--- | :--- | :--- |
| `vector` | Pure semantic search using cosine similarity on `embedding` BLOBs. | BM25 (if auth fails) |
| `bm25` | Keyword-based search using SQLite FTS5. | None |
| `hybrid` | Combines Vector + BM25 using RRF. | BM25 |
| `graph_hybrid` | Combines vector search with entity relationship graphs from `index.db`. | Hybrid |
| `auto` | System automatically selects mode via `QueryRouter`. | BM25 |

**Sources:** [scripts/data_modules/rag_adapter.py:34-34](), [scripts/data_modules/rag_adapter.py:63-65](), [scripts/data_modules/rag_adapter.py:87-89]()

### RRF (Reciprocal Rank Fusion)
When using `hybrid` mode, RAGAdapter merges results from vector and BM25 searches. This allows the system to value both semantic similarity and exact keyword matches (like unique character names).

**Algorithm:**
The RAGAdapter implements RRF to rank documents that appear in multiple result sets higher without requiring score normalization.

**Sources:** [scripts/data_modules/rag_adapter.py:62-65]()

### BM25 Fallback Logic
The system monitors API health. If the embedding service returns a `401 Unauthorized` or other fatal errors, `_update_degraded_mode` sets a reason (e.g., `embedding_auth_failed`), triggering an automatic fallback to BM25-only search [scripts/data_modules/rag_adapter.py:83-89]().

**Sources:** [scripts/data_modules/rag_adapter.py:79-89]()

---

## Data Management

### Schema Versioning
The `vectors.db` includes a `rag_schema_meta` table to track the `schema_version` (currently "2") [scripts/data_modules/rag_adapter.py:40-40](). If a schema mismatch is detected, the adapter performs an automatic migration, backing up the old database to `.webnovel/backups/` [scripts/data_modules/rag_adapter.py:139-148]().

### Data Schema: `SearchResult`
Results returned by the RAGAdapter follow a standardized dataclass [scripts/data_modules/rag_adapter.py:55-65]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `chunk_id` | `str` | Unique identifier (hash-based) |
| `chapter` | `int` | Source chapter number |
| `content` | `str` | Text content of the chunk |
| `score` | `float` | Rank score (higher is better) |
| `source` | `str` | Retrieval source (`vector`, `bm25`, or `hybrid`) |
| `chunk_type` | `str` | Type: `scene`, `summary`, `event`, or `entity_delta` |

**Sources:** [scripts/data_modules/rag_adapter.py:55-65](), [scripts/data_modules/vector_projection_writer.py:109-118]()

---

## Operational Diagrams

### Vector Projection Flow
This diagram illustrates how the `VectorProjectionWriter` transforms a chapter commit into vector chunks.

```mermaid
graph LR
    subgraph "Commit Payload"
        P[Payload] --> S[Summary Text]
        P --> E[Accepted Events]
        P --> D[Entity Deltas]
        P --> SC[Scenes]
    end

    subgraph "VectorProjectionWriter (vector_projection_writer.py)"
        VPW["_collect_chunks()"]
        FMT["_event_to_text() / _delta_to_text()"]
        HID["_unique_chunk_id()"]
    end

    S --> VPW
    E --> FMT
    D --> FMT
    FMT --> VPW
    SC --> VPW
    VPW --> HID
    HID --> OUT["List[Dict] Chunks"]
```

**Sources:** [scripts/data_modules/vector_projection_writer.py:44-120](), [scripts/data_modules/vector_projection_writer.py:139-180]()

### Database Initialization and Migration
The `RAGAdapter` ensures the SQLite schema is up-to-date upon instantiation.

```mermaid
sequenceDiagram
    participant R as RAGAdapter
    participant DB as vectors.db

    R->>R: _init_db()
    R->>DB: _inspect_vectors_schema()
    alt Schema Outdated
        R->>DB: _backup_vector_db()
        R->>DB: _rebuild_vectors_table()
        Note over R,DB: Migrates data to vectors_migrating
    end
    R->>DB: _ensure_schema_meta()
    R->>DB: _ensure_tables() (vectors, rag_schema_meta)
```

**Sources:** [scripts/data_modules/rag_adapter.py:90-117](), [scripts/data_modules/rag_adapter.py:154-186]()

---

# Page: Author-Friendly Reporting API

# Author-Friendly Reporting API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/author-friendly-reporting-plan-2026-06-07.md
- docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md
- webnovel-writer/references/author_error_catalog.json
- webnovel-writer/references/author_glossary.json
- webnovel-writer/scripts/data_modules/author_glossary.py
- webnovel-writer/scripts/data_modules/error_catalog.py
- webnovel-writer/scripts/data_modules/review_author_view.py
- webnovel-writer/scripts/data_modules/run_logger.py
- webnovel-writer/scripts/data_modules/tests/test_author_glossary.py
- webnovel-writer/scripts/data_modules/tests/test_error_catalog.py
- webnovel-writer/scripts/data_modules/tests/test_review_author_view.py
- webnovel-writer/scripts/data_modules/tests/test_run_logger.py

</details>



The **Author-Friendly Reporting API** (v6.2.0) introduces a translation and presentation layer between the system's rigorous engineering core and the end-user (author). Its primary purpose is to hide technical jargon (e.g., "projection", "artifact", "schema") and replace it with writing-centric terminology, while ensuring that no issues are silenced and every automated action is transparently reported [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:41-61]().

## 1. Reporting Architecture

The reporting subsystem follows a three-tier architecture where the **Author Shell** consumes raw data from the **Engine** and uses the **Author Layer** (Glossary and Catalog) to render a human-readable summary [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:65-84]().

### Data Flow for Report Generation

The reporting components are read-only consumers of engineering artifacts. They do not modify the core story state or the write-path [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:141-154]().

```mermaid
graph TD
    subgraph "Engine (Data Sources)"
        A["state.json"]
        B["review_result.json"]
        C["projection_log.jsonl"]
        D["Error Codes"]
    end

    subgraph "Author Layer (Translation)"
        E["author_glossary.py"]
        F["error_catalog.py"]
        G["review_author_view.py"]
    end

    subgraph "Author Shell (Presentation)"
        H["user_report.py"]
        I["Three-Section Report"]
    end

    A & B & C & D --> E & F & G
    E & F & G --> H
    H --> I
```
Sources: [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:143-152](), [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:167-176]()

## 2. Core Components

### 2.1 Author Glossary (`author_glossary.py`)
This module serves as the "Single Source of Truth" for translating technical terms into author-friendly Chinese [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:252-260](). It loads definitions from `author_glossary.json` [webnovel-writer/references/author_glossary.json:1-145]().

*   **Key Function**: `author_label(term)` returns the author-facing name (e.g., "subagent" → "写作助手") [webnovel-writer/scripts/data_modules/author_glossary.py:75-78]().
*   **Key Function**: `explain(term)` provides a one-sentence description of the component's role in the writing process [webnovel-writer/scripts/data_modules/author_glossary.py:80-84]().

### 2.2 Error Catalog (`error_catalog.py`)
This component maps internal error codes and log patterns to actionable advice [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:104-110]().

*   **Class**: `AuthorError` encapsulates the title, reason, impact, and next action for any system issue [webnovel-writer/scripts/data_modules/error_catalog.py:16-26]().
*   **Classification**: Issues are categorized into four severity levels:
    1.  `Completed`: No issues.
    2.  `Partial`: Non-blocking issues or degradations.
    3.  `Needs User`: Requires author decision (e.g., ambiguity resolution).
    4.  `Unfinished`: Critical failure [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:241-249]().

### 2.3 Review Author View (`review_author_view.py`)
This module transforms the detailed JSON output of the 5-dimensional review agents into a concise summary [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:111-117]().

*   **Logic**: It prioritizes `blocking` issues and limits the output to the top 3 most critical actions to avoid overwhelming the user [webnovel-writer/scripts/data_modules/review_author_view.py:49-79]().
*   **Output**: Includes a verdict (e.g., "⛔必须先改", "⚠️建议改", "✅可以继续") [webnovel-writer/scripts/data_modules/review_author_view.py:59-79]().

## 3. Standardized Reporting Format

All major skills (init, plan, write, review) output a unified three-section report via `user_report.py` [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:221-240]().

| Section | Content |
| :--- | :--- |
| **I. Files & Status** | List of generated artifacts and their completion state. |
| **II. Issues & Timing** | Categorized issues: Auto-handled, Suggested, and Mandatory. |
| **III. Next Steps** | Actionable advice with copy-pasteable commands. |

Sources: [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:223-239]()

## 4. Run Ledger and Write-Resume

To support "Re-run to Resume" (续跑), the system maintains a `run_ledger.json` that tracks the state of the current task [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:164-165]().

*   **Mechanism**: When a command is re-executed, the system checks the ledger for "trusted completed steps" and resumes from the first failure point [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:192-202]().
*   **Safety Boundary**: The system will halt and ask for user confirmation if it detects manual edits to the draft or if the outline has changed since the last run [docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md:166-170]().

## 5. Observability and Logs

Technical details are desensitized and stored for debugging without cluttering the author's view.

*   **Run Logger**: `run_logger.py` writes to `.webnovel/logs/run_last.log` [webnovel-writer/scripts/data_modules/run_logger.py:14]().
*   **Redaction**: The logger automatically masks sensitive keys like `api_key`, `secret`, and `token` using regex patterns [webnovel-writer/scripts/data_modules/run_logger.py:15-21](), [webnovel-writer/scripts/data_modules/run_logger.py:33-46]().

```mermaid
classDiagram
    class AuthorError {
        +str code
        +str severity
        +str title
        +str next_action
        +bool auto_handle
    }
    class ErrorCatalogEntry {
        +tuple match_codes
        +tuple match_contains
        +AuthorError error
    }
    class ReviewAuthorView {
        +str verdict
        +str status
        +tuple actions
    }
    
    ErrorCatalogEntry *-- AuthorError : "defines"
    ReviewAuthorView ..> AuthorError : "aligns severity"
```
Sources: [webnovel-writer/scripts/data_modules/error_catalog.py:16-47](), [webnovel-writer/scripts/data_modules/review_author_view.py:12-16]()

## 6. CLI Commands

The reporting system is primarily accessed through internal skill calls, but several CLI utilities support it:

*   **`user-report`**: Generates the final summary for the current task.
*   **`write-resume`**: Internal command used by `/webnovel-resume` to analyze the ledger and restart the workflow.
*   **`run-logger`**: Utility for appending desensitized events to the last run log [webnovel-writer/scripts/data_modules/run_logger.py:76-96]().

Sources: [docs/architecture/author-friendly-reporting-plan-2026-06-07.md:54-61](), [webnovel-writer/scripts/data_modules/run_logger.py:76-99]()

---

# Page: Troubleshooting and Recovery

# Troubleshooting and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/archive/architecture/narrative-intelligence-roadmap-2026-06-10.md
- docs/guides/commands.md
- docs/operations/operations.md
- docs/superpowers/plans/2026-06-10-audit-fix-plan.md
- webnovel-writer/dashboard/app.py
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/backup_manager.py
- webnovel-writer/scripts/run_behavior_evals.py
- webnovel-writer/scripts/tests/test_backup_manager.py
- webnovel-writer/scripts/tests/test_dashboard_security.py

</details>



This page provides diagnostic procedures and recovery strategies for handling failures in the `webnovel-writer` system. It covers database corruption, workflow interruptions, and the transition from legacy data structures to the modern hybrid architecture.

For information about the normal workflow and quality gates, see [webnovel-write](#4.1). For information about the storage architecture and why these failure modes exist, see [Storage System (v5.1)](#3.2).

---

## Purpose and Scope

This document addresses three categories of failures:

1.  **Data Layer Failures**: Corrupted `state.json`, `index.db`, or `vectors.db` requiring rebuild from source chapters.
2.  **Workflow Interruptions**: Task breakpoints during chapter writing that require safe recovery using `/webnovel-resume`.
3.  **Migration Issues**: Converting pre-v5.1 projects to the SQLite hybrid architecture and ensuring data integrity during state slimming.

Each section provides diagnostic commands, root cause analysis, and high-level recovery procedures.

---

## Failure Detection and Diagnosis

### Common Symptoms and Their Causes

| Symptom | Likely Cause | Diagnostic Command |
| :--- | :--- | :--- |
| `RuntimeError: 无法获取 state.json 文件锁` | Concurrent write conflict or orphaned lock | `ls -la .webnovel/state.json.lock` |
| `KeyError` when accessing entities | `index.db` out of sync with chapters | `python scripts/webnovel.py index stats` |
| Missing RAG results in context packs | `vectors.db` corruption or empty | `python scripts/webnovel.py rag stats` |
| `/webnovel-write` stops mid-workflow | Agent timeout or API failure | `/webnovel-resume` |
| `sqlite_sync_ok=False` in output | SQLStateManager failed to commit patches | `python webnovel.py projections retry --chapter N` |
| Corrupt `state.json` | Improper shutdown during write | Check for `state.corrupt_*.json` in `.webnovel/` |

Sources: [webnovel-writer/scripts/data_modules/state_manager.py:393-416](), [docs/operations/operations.md:103-112](), [webnovel-writer/scripts/init_project.py:294-300]()

### Diagnostic Workflow

```mermaid
graph TB
    Start["User reports issue"]
    
    CheckPre["1. Run webnovel.py preflight"]
    CheckDoc["2. Run webnovel.py doctor"]
    CheckLedger["3. Check run_ledger.json"]
    CheckGit["4. Verify Git Status"]
    
    PreOK{Preflight<br/>passed?}
    DocOK{Doctor<br/>healthy?}
    LedgerOK{Ledger<br/>consistent?}
    GitOK{Git<br/>clean?}
    
    FixEnv["Fix API keys or<br/>Python paths"]
    RebuildDB["Rebuild DB via<br/>index/rag commands"]
    ResumeFlow["Run /webnovel-resume"]
    RollbackGit["Run backup_manager<br/>rollback"]
    
    IdentifyRoot["Identify root cause:<br/>API timeout?<br/>Disk full?<br/>Conflict?"]
    
    Start --> CheckPre
    CheckPre --> PreOK
    
    PreOK -->|No| FixEnv
    PreOK -->|Yes| CheckDoc
    
    CheckDoc --> DocOK
    DocOK -->|No| RebuildDB
    DocOK -->|Yes| CheckLedger
    
    CheckLedger --> LedgerOK
    LedgerOK -->|No| ResumeFlow
    LedgerOK -->|Yes| CheckGit
    
    CheckGit --> GitOK
    GitOK -->|No| RollbackGit
    GitOK -->|Yes| IdentifyRoot
    
    FixEnv --> IdentifyRoot
    RebuildDB --> IdentifyRoot
    ResumeFlow --> IdentifyRoot
    RollbackGit --> IdentifyRoot
    
    IdentifyRoot --> End["Apply prevention<br/>strategy"]
```

**Title**: Diagnostic Workflow for Troubleshooting System Failures

Sources: [docs/operations/operations.md:85-98](), [webnovel-writer/scripts/backup_manager.py:231-254](), [webnovel-writer/evals/fixtures/behavior/fast.json:141-157]()

---

## Rebuilding Corrupted Databases

If the SQLite databases (`index.db` or `vectors.db`) become corrupted or out of sync with the markdown files in `正文/`, they must be rebuilt from the ground truth chapter files.

### 9.1 Rebuilding Corrupted Databases
This process involves iterating through chapter files and re-running the extraction and embedding pipelines.
*   **Index Rebuild**: Use `python scripts/webnovel.py index process-chapter --chapter N` to re-extract entities and metadata into `index.db`. [webnovel-writer/scripts/data_modules/state_manager.py:1005-1013]()
*   **Vector Rebuild**: Use `python scripts/webnovel.py rag index-chapter --chapter N` to re-generate embeddings for `vectors.db`. [docs/operations/operations.md:129-134]()
*   **Health Reporting**: Use `status_reporter.py` (via `webnovel.py status`) to generate health reports and identify gaps in the index. [docs/operations/operations.md:120-127]()
*   **Projection Replay**: Use `webnovel.py projections replay` to reconstruct the read-model from the `.story-system/commits/` source of truth. [docs/operations/operations.md:136-144]()

For details, see [Rebuilding Corrupted Databases](#9.1).

Sources: [docs/operations/operations.md:113-144](), [webnovel-writer/scripts/data_modules/state_manager.py:393-416]()

---

## Workflow Recovery

When a `/webnovel-write` task is interrupted, the system uses the `RunLedger` and Git integration to allow safe resumption.

### 9.2 Workflow Recovery
The system tracks the lifecycle of a task through `run_ledger.json`.
*   **Breakpoints**: The system identifies the last successful step (e.g., `draft`, `review`, `data`, `commit`, `projection`, `backup`) using `run_ledger.py`. [docs/operations/operations.md:155-161]()
*   **Anonymized Logging**: `run_last.log` provides a detailed, desensitized log of the last execution for debugging without leaking API keys. [docs/operations/operations.md:163-170]()
*   **Git Rollback**: If data becomes inconsistent, `backup_manager.py` provides a forward-only rollback that creates a new commit based on a previous chapter tag (`chN`), ensuring history is never lost. [webnovel-writer/scripts/backup_manager.py:294-307]()
*   **Corrupt State Recovery**: If `state.json` is corrupted, the system automatically backs it up as `state.corrupt_*.json` before attempting a rebuild. [webnovel-writer/scripts/init_project.py:294-300]()

For details, see [Workflow Recovery](#9.2).

Sources: [webnovel-writer/scripts/backup_manager.py:60-73](), [docs/operations/operations.md:145-161](), [webnovel-writer/scripts/run_behavior_evals.py:108-129]()

---

## Migration from Pre-v5.1

Projects created before version 5.1 used a monolithic JSON architecture. Version 5.1 introduced a hybrid SQLite system to handle larger datasets efficiently.

### 9.3 Migration from Pre-v5.1
Migrating an old project requires moving entity, relationship, and state change data from the old `state.json` into the new `index.db`.
*   **Migration Script**: `migrate_state_to_sqlite.py` automates the transfer. It includes a safety check that prevents pruning the old `state.json` if errors are detected. [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:235-258]()
*   **Atomic Writes**: Post-migration updates use `security_utils.atomic_write_json` to prevent partial file corruption. [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:105-106]()
*   **Verification**: The `state_validator.py` ensures the integrity of the migrated entities and relationships.

For details, see [Migration from Pre-v5.1](#9.3).

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:235-258](), [docs/operations/operations.md:171-181]()

---

## System Component Mapping

The following diagram maps high-level troubleshooting concepts to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Troubleshooting_Interface"
        WR["/webnovel-resume"]
        WD["/webnovel-doctor"]
        BP["backup_manager.py"]
    end

    subgraph "Code_Entity_Space"
        RL["run_ledger.py"]
        SM["StateManager"]
        IM["IndexManager"]
        GBM["GitBackupManager"]
        SRH["story_runtime_health.py"]
    end

    subgraph "Data_Storage"
        RJ["run_ledger.json"]
        IDB["index.db"]
        VDB["vectors.db"]
        RLOG["run_last.log"]
        GIT[".git/"]
    end

    WR --> RL
    WD --> SRH
    BP --> GBM
    RL --> RJ
    RL --> RLOG
    GBM --> GIT
    SRH --> IDB
    SRH --> VDB
    IM --> IDB
    SM --> IDB
```

**Title**: Mapping Troubleshooting Commands to Code Entities and Data Stores

Sources: [webnovel-writer/dashboard/app.py:55-58](), [webnovel-writer/scripts/backup_manager.py:75-87](), [docs/operations/operations.md:155-170]()

---

## Summary of Recovery Commands

| Goal | Command |
| :--- | :--- |
| Resume interrupted task | `/webnovel-resume` |
| Check project health | `/webnovel-doctor --deep` |
| Re-index a specific chapter | `python webnovel.py index process-chapter --chapter N` |
| Re-vectorize a chapter | `python webnovel.py rag index-chapter --chapter N` |
| Retry failed projection | `python webnovel.py projections retry --chapter N` |
| Rollback to chapter N | `python backup_manager.py --rollback N` |
| View desensitized logs | `cat .webnovel/logs/run_last.log` |

Sources: [docs/operations/operations.md:85-107](), [webnovel-writer/scripts/backup_manager.py:22-37](), [docs/operations/operations.md:158-167]()

---

# Page: Rebuilding Corrupted Databases

# Rebuilding Corrupted Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/data_modules/doctor.py
- webnovel-writer/scripts/data_modules/tests/test_doctor.py

</details>



## Purpose and Scope

This document provides technical procedures for rebuilding the SQLite databases (`index.db` and `vectors.db`) when they become corrupted, inconsistent with chapter files, or need to be regenerated after configuration changes. These databases are the authoritative source for entity indexing and semantic retrieval in the v5.1 storage architecture.

The core mechanism for restoration involves re-parsing the chapter markdown files located in the `正文/` directory. This process utilizes the `index process-chapter` and `rag index-chapter` CLI commands provided by the unified entry point script `webnovel.py`. Additionally, the system includes diagnostic tools like `doctor.py` and `status_reporter.py` to identify corruption and verify health post-rebuild.

**Sources**: [docs/architecture.md:37-38](), [docs/operations.md:73-92](), [webnovel-writer/scripts/webnovel.py:1-14]()

---

## Database Corruption Scenarios

The system maintains two SQLite databases that may require rebuilding under specific circumstances:

| Database | Purpose | Rebuild Triggers |
|----------|---------|------------------|
| `index.db` | Entity metadata, aliases, state changes, relationships, scenes, chapter index, foreshadowing, and review metrics. | Manual edits to chapter files, entity extraction failures, schema version mismatches, or file system corruption. |
| `vectors.db` | Scene embeddings for RAG retrieval. | Embedding model changes (e.g., switching from Qwen to another provider), RAG configuration updates, or semantic search quality issues. |

### Common Symptoms

**index.db corruption**:
- `webnovel-query` returns outdated or missing entities.
- Context Agent fails to find known characters/locations despite them being in the text.
- Disambiguation warnings reference non-existent entities.
- SQLite errors during chapter processing.

**vectors.db corruption**:
- RAG retrieval returns irrelevant or no results.
- Context Agent falls back to BM25-only search because vector search fails.
- Embedding API errors logged during scene chunking.

**Sources**: [docs/architecture.md:41-50](), [docs/rag-and-config.md:33-36](), [docs/operations.md:73-92]()

---

## System Architecture Context

The rebuilding process bridges the "Natural Language Space" (Markdown chapters) back into the "Code Entity Space" (SQLite tables).

**Database Rebuild Pipeline Architecture**

```mermaid
graph TB
    subgraph "Natural Language Space (Source)"
        CHAPTERS["正文/第N章-标题.md"]
    end
    
    subgraph "CLI Entry Point (webnovel.py)"
        W_CLI["webnovel.py"]
    end
    
    subgraph "Code Entity Space (Logic)"
        IDX_CMD["index process-chapter"]
        RAG_CMD["rag index-chapter"]
        DATA_MOD["data_modules.webnovel"]
        DOCTOR["doctor.py (Health Check)"]
    end
    
    subgraph "Data Layer (Targets)"
        INDEX_DB[("index.db<br/>entities, aliases,<br/>state_changes,<br/>relationships,<br/>scenes,<br/>review_metrics")]
        VECTORS_DB[("vectors.db<br/>scene_embeddings")]
    end
    
    subgraph "External Dependencies"
        EMBED_API["Embedding API<br/>(Qwen3-Embedding-8B)"]
    end
    
    CHAPTERS --> W_CLI
    W_CLI --> DATA_MOD
    DATA_MOD --> IDX_CMD
    DATA_MOD --> RAG_CMD
    DATA_MOD --> DOCTOR
    
    IDX_CMD --> INDEX_DB
    RAG_CMD --> EMBED_API
    EMBED_API --> VECTORS_DB
    
    style CHAPTERS fill:#fff
    style INDEX_DB fill:#fff
    style VECTORS_DB fill:#fff
    style W_CLI fill:#fff
```

**Sources**: [docs/architecture.md:27-39](), [docs/operations.md:24-32](), [webnovel-writer/scripts/webnovel.py:24-31](), [webnovel-writer/scripts/data_modules/doctor.py:14-24]()

---

## Health Diagnosis with Doctor.py

Before rebuilding, use the `doctor.py` module to identify the extent of corruption or missing files. This tool performs "preflight" checks and validates JSON integrity.

### Key Functions
- `build_doctor_report(project_root)`: Orchestrates all checks and returns a status report. [webnovel-writer/scripts/data_modules/doctor.py:255-255]()
- `_json_checks(project_root)`: Validates that `state.json` and other core JSON files are readable and contain valid objects. [webnovel-writer/scripts/data_modules/doctor.py:183-183]()
- `_check_database_integrity(db_path)`: Executes `PRAGMA integrity_check` on SQLite files. [webnovel-writer/scripts/data_modules/doctor.py:218-218]()

### Running Diagnostics
The `doctor` module classifies issues into `ok`, `warning`, `error`, and `blocker`. If `index.db` fails the integrity check, it will suggest a repair path involving the CLI commands described below.

**Sources**: [webnovel-writer/scripts/data_modules/doctor.py:34-63](), [webnovel-writer/scripts/data_modules/doctor.py:218-238]()

---

## Rebuilding index.db

The `index.db` is rebuilt by re-running the extraction logic on existing chapter files. This populates tables managed by the `IndexManager` mixins.

### Single Chapter Rebuild
To rebuild the index for a specific chapter (e.g., Chapter 1), use the `index process-chapter` command.

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" index process-chapter --chapter 1
```

**What happens**:
1. The script reads the specified chapter from the `正文/` directory. [docs/operations.md:29-29]()
2. It re-triggers the Data Agent's extraction logic to identify entities, relationships, and state changes. [docs/architecture.md:47-49]()
3. Data is persisted into `index.db` tables such as `entities`, `aliases`, and `scenes`. [docs/architecture.md:37-37]()

### Verification
After processing, verify the database state using the `stats` command:

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" index stats
```

**Sources**: [docs/operations.md:73-78](), [webnovel-writer/scripts/webnovel.py:7-14]()

---

## Rebuilding vectors.db

The `vectors.db` requires an active internet connection and valid API keys, as it depends on external embedding models.

### API Configuration
Ensure the `.env` file in the `PROJECT_ROOT` or `~/.claude/webnovel-writer/` contains valid embedding credentials.

```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key
```

**Sources**: [docs/rag-and-config.md:15-31]()

### Vector Rebuild Command
To regenerate embeddings for a chapter:

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" rag index-chapter --chapter 1
```

**What happens**:
1. The chapter is split into scenes.
2. Each scene is sent to the configured `EMBED_MODEL` (default: `Qwen3-Embedding-8B`). [docs/rag-and-config.md:10-12]()
3. Resulting vectors are stored in `vectors.db`. [docs/architecture.md:47-49]()

### Verification
Check vector counts and status:

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" rag stats
```

**Sources**: [docs/operations.md:87-92](), [docs/rag-and-config.md:3-8]()

---

## Health Reporting and Quality Trends

The system provides tools to generate health reports and analyze quality trends from the data stored in `index.db`.

### Status Reporter (`status_reporter.py`)
The `status` command (which maps to the status reporter logic) generates health reports focusing on specific narrative or system metrics. It utilizes `build_story_runtime_health` to check the current project phase and chapter continuity.

```bash
# Generate a full health report
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" status -- --focus all
```

**Sources**: [docs/operations.md:80-85](), [webnovel-writer/scripts/data_modules/doctor.py:31-31]()

### Quality Trend Report
The system tracks review metrics (from the Five-Dimensional Parallel Review) in the `review_metrics` table of `index.db`. The `quality_trend_report.py` tool aggregates these scores to visualize the project's health over time.

**Metrics Analyzed**:
- **High-point Density**: Cool-point distribution quality. [docs/architecture.md:55-55]()
- **Pacing**: Adherence to the Strand Weave rhythm (Quest/Fire/Constellation). [docs/architecture.md:13-26]()
- **Consistency**: Frequency of OOC (Out-of-Character) or setting violations. [docs/architecture.md:56-58]()

**Sources**: [docs/architecture.md:51-61]()

---

## Troubleshooting and Recovery Workflow

If databases are severely corrupted, follow this sequence:

```mermaid
graph TD
    A["Detect Corruption (SQL Errors/Missing Data)"] --> B["Run doctor.py for detailed diagnosis"]
    B --> C["Backup existing .webnovel/ folder"]
    C --> D["Delete corrupted index.db and vectors.db"]
    D --> E["Run 'index process-chapter' for all chapters (1..N)"]
    E --> F["Run 'rag index-chapter' for all chapters (1..N)"]
    F --> G["Run 'index stats' and 'rag stats' to verify"]
    G --> H["Generate Health Report (status --focus all)"]
    H --> I["Verify with /webnovel-query"]
```

**Sources**: [docs/operations.md:73-92](), [docs/architecture.md:5-11](), [webnovel-writer/scripts/data_modules/doctor.py:255-280]()

---

# Page: Workflow Recovery

# Workflow Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/guides/commands.md
- docs/operations/operations.md
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/data_modules/run_logger.py
- webnovel-writer/scripts/data_modules/tests/test_run_logger.py
- webnovel-writer/scripts/run_behavior_evals.py

</details>



## Purpose and Scope

This document explains the workflow recovery mechanisms in the `webnovel-writer` system, specifically the `/webnovel-resume` command and the underlying breakpoint detection system managed by the **RunLedger** and **RunLogger** subsystems. Workflow recovery handles task interruptions during chapter creation, allowing users to safely resume work without data loss or state corruption by leveraging structured step tracking, anonymized logs, and observability traces.

For general troubleshooting, see [Troubleshooting and Recovery](). For database corruption recovery, see [Rebuilding Corrupted Databases](). For version migration, see [Migration from Pre-v5.1]().

**Sources**: [docs/operations/operations.md:145-161](), [webnovel-writer/scripts/data_modules/run_logger.py:13-14]()

---

## Breakpoint Detection Mechanism

The system tracks workflow progress using `run_ledger.json` and `call_trace.jsonl`. These files provide a granular view of task execution that persists across CLI sessions.

### RunLedger and Step Tracking (Code Entity Space)

The `run-ledger` subsystem tracks the lifecycle of a chapter writing task. When `/webnovel-write` executes, it records progress across six primary `WRITE_STEPS`: `draft`, `review`, `data`, `commit`, `projection`, and `backup`.

**Diagram: Workflow Recovery Data Flow**

```mermaid
graph TD
    subgraph "Filesystem (.webnovel/)"
        RL["run_ledger.json"]
        CT["observability/call_trace.jsonl"]
        LL["logs/run_last.log"]
    end

    subgraph "webnovel.py (CLI)"
        WR["run-ledger write-resume"]
        RS["run-ledger record-write-step"]
        RLG["run-log --event"]
    end

    subgraph "Author Reporting"
        UR["user-report --stage write"]
    end

    RS -->|updates steps| RL
    RLG -->|redacted append| LL
    WR -->|reads status| RL
    WR -->|generates| UR
    UR -->|output to| "Author"
```

**Sources**: [docs/operations/operations.md:155-161](), [docs/guides/commands.md:151-161](), [docs/guides/commands.md:215-218]()

### RunLogger and Anonymized Logs
The system maintains a `run_last.log` which records technical details of the last execution. To protect user privacy, the `run_logger.py` module automatically redacts sensitive information.
- **Redaction Logic**: The `ASSIGNMENT_RE` regex identifies patterns like `KEY=value` or `key: value`, while `SENSITIVE_KEY_RE` targets specific keywords such as `api_key`, `secret`, `token`, and `password`.
- **Implementation**: The `write_run_log` function ensures the `.webnovel/logs/` directory exists and writes a JSON record containing the event name and a redacted payload.

**Sources**: [webnovel-writer/scripts/data_modules/run_logger.py:13-21](), [webnovel-writer/scripts/data_modules/run_logger.py:33-46](), [webnovel-writer/scripts/data_modules/run_logger.py:53-73]()

---

## Step Interruption and Recovery Difficulty

The system categorizes workflow steps by their side effects and recovery difficulty. This guides the `write-resume` logic in determining whether a step can be skipped or must be re-executed.

| Step | Name | Side Effects | Difficulty | Default Recovery Strategy |
|------|------|--------------|------------|---------------------------|
| **draft** | Draft Generation | Partial file | ⭐⭐ | **Delete draft**, restart generation |
| **review** | Parallel Review | Reports generated | ⭐⭐⭐ | Check `review_results.json` existence |
| **data** | Data Agent | Tmp artifacts | ⭐⭐ | Re-run (Idempotent artifact generation) |
| **commit** | Chapter Commit | Story System write | ⭐⭐⭐ | Check if `.commit.json` is `accepted` |
| **projection**| Read-model Update| DB/Vector writes | ⭐⭐ | Run `projections retry` |
| **backup** | Git/File Backup | Commits/Tags | ⭐ | Re-run backup command |

**Sources**: [docs/operations/operations.md:103-111](), [docs/operations/operations.md:138-143](), [docs/guides/commands.md:124-130]()

---

## Recovery Procedures

### Phase 1: Detection
Recovery begins by calling `run-ledger write-resume`. This command analyzes `run_ledger.json` to identify the last successfully completed step and the current "blocking" issue.

```bash
python webnovel.py --project-root "." run-ledger write-resume --chapter 12
```

**Sources**: [docs/operations/operations.md:157-159](), [docs/guides/commands.md:159]()

### Phase 2: Artifact Cleanup
If a task is stuck during the drafting or polishing phase, partial artifacts may need to be removed. The `cleanup_artifacts --confirm` operation (internal to the workflow manager) handles destructive removal of temporary files in `.webnovel/tmp/`.

**Diagram: Cleanup and Resume Logic**

```mermaid
graph TD
    subgraph "Cleanup Operation"
        CMD["run-ledger write-resume"]
        CHK["Check Artifacts (.webnovel/tmp/)"]
        DEL["cleanup_artifacts --confirm"]
    end

    subgraph "Recovery Logic"
        AUTO["Auto-handled: Projection Retry"]
        USER["Needs User: Manual Edit Required"]
        MUST["Must Handle: Blocking Review"]
    end

    CMD --> CHK
    CHK -->|Incomplete/Corrupt| DEL
    DEL -->|Reset Step| RL["run_ledger.json"]
    RL --> AUTO
    RL --> USER
    RL --> MUST
```

**Sources**: [docs/operations/operations.md:149-156](), [docs/guides/commands.md:102-107]()

### Phase 3: Execution (The /webnovel-resume Command)
The `/webnovel-resume` command leverages the `user-report` API to provide a guided UI.

**Status Classifications**:
1.  **Completed**: Target products and critical validations passed.
2.  **Partial**: Main products saved, but some items were skipped or auto-handled (e.g., projection retry).
3.  **Needs User**: System stops at a safe point for author adjudication (e.g., chapter already accepted).
4.  **Unfinished**: Critical failure; requires re-running based on the report's "Next Step" suggestion.

**Sources**: [docs/operations/operations.md:147-156](), [docs/guides/commands.md:102-107]()

---

## Data Structures

### run_ledger.json Schema
The ledger maintains the `SCHEMA_VERSION` and a map of `WRITE_STEPS` with their execution status, timestamps, and artifact paths.

```json
{
  "schema_version": "webnovel-run-ledger/v1",
  "chapter_num": 12,
  "steps": {
    "draft": {"status": "completed", "updated_at": "2023-10-27T10:00:00Z"},
    "review": {"status": "failed", "error": "OOC Checker timeout"},
    "data": {"status": "pending"},
    "commit": {"status": "pending"},
    "projection": {"status": "pending"},
    "backup": {"status": "pending"}
  },
  "last_stable_state": {
    "accepted_commit": "chapter_0011.commit.json"
  }
}
```

**Sources**: [docs/operations/operations.md:155-161](), [docs/guides/commands.md:158-161]()

### Run Log Entry (run_last.log)
Each entry is a single-line JSON object (JSONL) containing redacted technical metadata.

```json
{"created_at": "2023-10-27T10:05:00Z", "event": "write_failed", "payload": {"chapter": 12, "reason": "projection timeout", "api_key": "<redacted>"}, "schema_version": "webnovel-run-log/v1"}
```

**Sources**: [webnovel-writer/scripts/data_modules/run_logger.py:62-68](), [webnovel-writer/scripts/data_modules/tests/test_run_logger.py:37-40]()

---

# Page: Migration from Pre-v5.1

# Migration from Pre-v5.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/scripts/archive_manager.py
- webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/tests/test_archive_manager.py
- webnovel-writer/scripts/data_modules/tests/test_entity_linker_cli.py
- webnovel-writer/scripts/data_modules/tests/test_migrate_state_to_sqlite.py
- webnovel-writer/scripts/data_modules/tests/test_rag_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_relationship_graph.py
- webnovel-writer/scripts/data_modules/tests/test_sql_state_manager.py

</details>



This page provides a complete guide for migrating webnovel projects from the pre-v5.1 monolithic JSON architecture to the v5.1 hybrid SQLite+JSON architecture. The migration addresses critical performance issues (token explosion, linear scan overhead, file lock contention) that emerge as projects grow beyond 20 chapters.

**Scope**: This guide covers automated migration via `migrate_state_to_sqlite.py`, data archival using `archive_manager.py`, and verification logic to ensure project integrity.

---

## Why Migrate

### The Pre-v5.1 Bloat Problem

Pre-v5.1 projects store all structured data in a monolithic `state.json` file. As chapters accumulate, this file grows unbounded, leading to significant overhead.

| Data Category | Growth Rate | Impact at Chapter 50 |
|---------------|-------------|----------------------|
| `entities_v3` | ~2KB per entity | 100+ entities = 200KB |
| `alias_index` | ~100 bytes per alias | 300+ aliases = 30KB |
| `state_changes` | ~200 bytes per change | 500+ changes = 100KB |
| `structured_relationships` | ~150 bytes per relationship | 200+ relationships = 30KB |
| **Total** | | **>360KB (>100k tokens)** |

**Consequences**:
- **Token explosion**: Context Agent must load the entire `state.json` into every request.
- **Linear scans**: Finding an entity requires scanning all entities in a JSON dictionary.
- **Write conflicts**: Concurrent agents cannot safely modify the same file without heavy locking.

### The v5.1 Solution

The v5.1 architecture splits data between a slimmed `state.json` and a high-performance `index.db` (SQLite).

```mermaid
graph LR
    subgraph "Pre-v5.1_Architecture"
        OLD["state.json<br/>(monolithic)"]
        OLD --> OE["entities_v3"]
        OLD --> OA["alias_index"]
        OLD --> OS["state_changes"]
        OLD --> OR["structured_relationships"]
        OLD --> OP["progress/config"]
    end
    
    subgraph "v5.1_Architecture"
        NEW["state.json<br/>(<5KB)"]
        NEW --> NP["progress"]
        NEW --> NPS["protagonist_state"]
        NEW --> NST["strand_tracker"]
        
        DB[("index.db<br/>(SQLite)")]
        DB --> DBE["entities_table"]
        DB --> DBA["aliases_table"]
        DB --> DBS["state_changes_table"]
        DB --> DBR["relationships_table"]
    end
    
    OE -.migrate.-> DBE
    OA -.migrate.-> DBA
    OS -.migrate.-> DBS
    OR -.migrate.-> DBR
    OP -.retain.-> NP
```

**Title**: Data Migration Flow to v5.1

**Benefits**:
- `state.json` size becomes constant (<5KB) [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:12-21]().
- SQLite indexed queries replace JSON linear scans (O(1) vs O(n)).
- Automatic backups are created before any transformation [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:81-85]().

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:4-21](), [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:81-85]()

---

## Migration Tools and Components

### 1. migrate_state_to_sqlite.py
This is the primary migration engine. It reads the legacy `state.json` and populates the SQLite tables.
- **Implementation**: It uses `SQLStateManager` to perform `upsert_entity`, `register_alias`, and `record_state_change` operations [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:88-191]().
- **Safety**: Supports a `--dry-run` mode to analyze data without writing [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:40-51]().
- **Atomic Writes**: Uses `atomic_write_json` to update the slimmed `state.json` only after SQLite insertion succeeds [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:236-241]().

### 2. archive_manager.py
Manages the lifecycle of data that is too old for the active state but too valuable to delete.
- **Thresholds**: Automatically archives characters inactive for >50 chapters and resolved plot threads >20 chapters old [webnovel-writer/scripts/archive_manager.py:94-97]().
- **Storage**: Moves data to `.webnovel/archive/` (e.g., `characters.json`, `plot_threads.json`) [webnovel-writer/scripts/archive_manager.py:88-91]().
- **Recovery**: Provides a `--restore-character` command to bring archived entities back into the active SQLite index [webnovel-writer/scripts/archive_manager.py:25-26]().

### 3. state_validator.py (Verification Logic)
Ensures the migration preserved data integrity.
- It verifies that every entity has a valid `canonical_name` and `id` [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:105-116]().
- It checks for skipped entries due to malformed JSON in the legacy file [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:144-151]().

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:40-51](), [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:88-191](), [webnovel-writer/scripts/archive_manager.py:88-100](), [webnovel-writer/scripts/archive_manager.py:25-26]()

---

## Migration Execution

The following diagram maps how the migration script interacts with the `SQLStateManager` and the file system.

```mermaid
sequenceDiagram
    participant CLI as migrate_state_to_sqlite.py
    participant SQL as SQLStateManager
    participant DB as index.db (SQLite)
    participant FS as state.json (File)

    CLI->>FS: Load legacy JSON
    CLI->>FS: Create backup (state.json.backup-*)
    Note over CLI: Extract entities_v3, alias_index, etc.
    
    loop For each Entity
        CLI->>SQL: upsert_entity(EntityData)
        SQL->>DB: INSERT INTO entities...
    end

    loop For each Alias
        CLI->>SQL: register_alias(alias, id, type)
        SQL->>DB: INSERT INTO aliases...
    end

    CLI->>FS: atomic_write_json (Slimmed State)
    Note over FS: Remove migrated keys
```

**Title**: Migration Execution Sequence

### Running the Migration

Run the migration script from the project root:

```bash
python -m data_modules.migrate_state_to_sqlite --project-root "." --backup
```
[webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:24-27]()

### Data Mapping Reference

| Pre-v5.1 JSON Field | v5.1 SQLite Table | SQLStateManager Method |
|---------------------|-------------------|------------------------|
| `entities_v3` | `entities` | `upsert_entity` |
| `alias_index` | `aliases` | `register_alias` |
| `state_changes` | `state_changes` | `record_state_change` |
| `structured_relationships` | `relationships` | `upsert_relationship` |

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:6-10](), [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:88-226](), [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:24-27]()

---

## Post-Migration Archival

Once the project is on v5.1+, use the `ArchiveManager` to keep the SQLite database and state file lean during long-form writing (e.g., 2 million words).

```bash
# Check for data that can be archived
python archive_manager.py --auto-check --dry-run

# Execute archival
python archive_manager.py --auto-check
```
[webnovel-writer/scripts/archive_manager.py:18-33]()

### Archival Workflow
1. **Identification**: `identify_inactive_characters` queries `IndexManager` for characters with a `last_appearance` significantly behind the `current_chapter` [webnovel-writer/scripts/archive_manager.py:148-154]().
2. **Persistence**: Selected items are appended to JSON files in the `archive/` directory [webnovel-writer/scripts/archive_manager.py:125-127]().
3. **Removal**: The `ArchiveManager` updates the entity status to `archived` in SQLite or removes the entry from the active `state.json` [webnovel-writer/scripts/archive_manager.py:236-250]().

Sources: [webnovel-writer/scripts/archive_manager.py:18-33](), [webnovel-writer/scripts/archive_manager.py:148-154](), [webnovel-writer/scripts/archive_manager.py:236-250]()

---

## Rollback Procedure

If the migration fails or data appears corrupted:

1. **Locate Backup**: Find the `state.json.backup-YYYYMMDD_HHMMSS` file in `.webnovel/` [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:81-85]().
2. **Restore JSON**: Rename the backup to `state.json`.
3. **Reset Database**: Delete the `index.db` file. The system will recreate it on the next run, allowing for a fresh migration attempt.

Sources: [webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:81-85]()

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/archive/architecture/narrative-intelligence-roadmap-2026-06-10.md
- docs/superpowers/plans/2026-06-10-audit-fix-plan.md
- webnovel-writer/dashboard/app.py
- webnovel-writer/dashboard/frontend/dist/index.html
- webnovel-writer/dashboard/frontend/package-lock.json
- webnovel-writer/dashboard/frontend/package.json
- webnovel-writer/dashboard/frontend/src/App.jsx
- webnovel-writer/dashboard/frontend/src/api.js
- webnovel-writer/dashboard/frontend/src/index.css
- webnovel-writer/dashboard/frontend/src/main.jsx
- webnovel-writer/dashboard/frontend/vite.config.js
- webnovel-writer/scripts/backup_manager.py
- webnovel-writer/scripts/tests/test_backup_manager.py
- webnovel-writer/scripts/tests/test_dashboard_security.py

</details>



The Dashboard is a dedicated visualization suite designed to provide authors and developers with a real-time, read-only overview of the webnovel project's state. It surfaces complex data stored in the system's hybrid storage layer (SQLite and JSON) through an interactive web interface, allowing for deep analysis of entity relationships, plot pacing, and narrative "reading power."

The dashboard is launched via the `webnovel-dashboard` skill, which executes a **FastAPI** (migrated from Flask) backend that serves a pre-built **React** frontend [webnovel-writer/dashboard/app.py:2-19]().

## System Architecture

The dashboard operates as a decoupled observer of the project's `.webnovel/` directory. It utilizes a `FileWatcher` to monitor changes [webnovel-writer/dashboard/app.py:28]() and provides a strictly read-only API to ensure the integrity of the project data [webnovel-writer/dashboard/app.py:4]().

### Data Flow and Interaction

The following diagram illustrates how the Dashboard components interact with the core project storage:

**Dashboard Integration Diagram**
```mermaid
graph TD
    subgraph "Core_Project_Storage"
        INDEX_DB[("index.db (SQLite)")]
        STATE_JSON["state.json (Project State)"]
        CHAPTERS["正文/ (Markdown Chapters)"]
    end

    subgraph "Dashboard_Backend_FastAPI"
        APP["dashboard.app (FastAPI)"]
        WATCHER["dashboard.watcher (FileWatcher)"]
        GUARD["dashboard.path_guard (safe_resolve)"]
        
        APP --> GUARD
        WATCHER --> APP
    end

    subgraph "Dashboard_Frontend_React_Vite"
        UI["React SPA (App.jsx)"]
        API_CLIENT["api.js (Fetch/SSE)"]
    end

    %% Interactions
    APP -- "Read-only SQL" --> INDEX_DB
    APP -- "Read-only File Access" --> STATE_JSON
    APP -- "Path Validation" --> CHAPTERS
    
    API_CLIENT -- "GET /api/*" --> APP
    API_CLIENT -- "SSE /api/events" --> APP
    UI -- "User Interaction" --> API_CLIENT
```
Sources: [webnovel-writer/dashboard/app.py:1-40](), [webnovel-writer/dashboard/frontend/src/api.js:74-93]()

## Sub-System Overviews

### Dashboard Backend
The backend is built using **FastAPI** and is designed with a "Strictly Read-Only" philosophy [webnovel-writer/dashboard/app.py:4](). It provides endpoints to query entities, relationships, and chapter metadata directly from `index.db` and `state.json`.

Key responsibilities include:
*   **Path Security**: Using `path_guard.py` to prevent directory traversal attacks when serving project files via `safe_resolve` [webnovel-writer/dashboard/app.py:21]().
*   **Live Updates**: Implementing a `FileWatcher` to notify the frontend of data changes via Server-Sent Events (SSE) at `/api/events` [webnovel-writer/dashboard/app.py:22, 28]().
*   **Health Monitoring**: Integrating with `story_runtime_health.py` to provide system status reports [webnovel-writer/dashboard/app.py:55-58]().
*   **Environment Validation**: Surfacing the status of RAG components (Embedding/Rerank API keys) [webnovel-writer/dashboard/app.py:195-212]().

For details, see [Dashboard Backend](#10.1).

### Dashboard Frontend
The frontend is a **React** application built with **Vite**, served as static assets from the `dashboard/frontend/dist` directory [webnovel-writer/dashboard/app.py:30](). It utilizes **ECharts** for complex data visualizations [webnovel-writer/dashboard/frontend/package.json:12-13]().

Primary visualizations include:
*   **Entity Graph**: A network visualization of characters and their relationships [webnovel-writer/dashboard/frontend/src/api.js:42-44]().
*   **Pacing Radar**: A rhythm display showing the "Strand Weave" (dominant plot threads) across chapters [webnovel-writer/dashboard/frontend/src/App.jsx:18]().
*   **Foreshadowing Tracker**: Monitoring the status of narrative "debts" and hooks [webnovel-writer/dashboard/frontend/src/App.jsx:19]().
*   **System Status**: A diagnostic panel for API keys and vector database health [webnovel-writer/dashboard/frontend/src/App.jsx:21]().

For details, see [Dashboard Frontend](#10.2).

## Key Data Interfaces

The dashboard exposes several critical API routes that bridge the gap between the internal data structures and the user interface.

| Endpoint | Data Source | Purpose |
| :--- | :--- | :--- |
| `/api/project/info` | `state.json` | Project-wide settings and current progress [webnovel-writer/dashboard/app.py:68-80]() |
| `/api/entities` | `index.db` | List of all characters, items, and locations [webnovel-writer/dashboard/frontend/src/api.js:34-36]() |
| `/api/relationships` | `index.db` | Directed graph data for entity interactions [webnovel-writer/dashboard/frontend/src/api.js:42-44]() |
| `/api/env-status` | `DataModulesConfig` | RAG/API readiness (Embed, Rerank, Vector DB) [webnovel-writer/dashboard/app.py:195-212]() |
| `/api/files/read` | Project Root | Safe retrieval of chapter content for the browser view [webnovel-writer/dashboard/app.py:21](). |
| `/api/events` | `FileWatcher` | SSE stream for real-time UI refresh on file changes [webnovel-writer/dashboard/frontend/src/api.js:76]() |

Sources: [webnovel-writer/dashboard/app.py:1-220](), [webnovel-writer/dashboard/frontend/src/api.js:1-94]()

---

# Page: Dashboard Backend

# Dashboard Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/archive/architecture/narrative-intelligence-roadmap-2026-06-10.md
- docs/superpowers/plans/2026-06-10-audit-fix-plan.md
- webnovel-writer/dashboard/app.py
- webnovel-writer/dashboard/watcher.py
- webnovel-writer/scripts/backup_manager.py
- webnovel-writer/scripts/data_modules/story_runtime_health.py
- webnovel-writer/scripts/data_modules/story_runtime_sources.py
- webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py
- webnovel-writer/scripts/data_modules/tests/test_dashboard_watcher.py
- webnovel-writer/scripts/tests/test_backup_manager.py
- webnovel-writer/scripts/tests/test_dashboard_security.py

</details>



The Dashboard Backend is a read-only service designed to visualize the internal state and narrative data of a webnovel project. It provides a real-time view of project progress, entity relationships, and narrative metrics by interfacing directly with the project's data layer (`state.json`, `index.db`, and `vectors.db`).

## Core Architecture

The backend is implemented using **FastAPI** (migrated from Flask in earlier versions) to provide high-performance asynchronous endpoints. It ensures strict read-only access to project data, preventing the dashboard from accidentally corrupting the writing state.

### System Components Diagram
This diagram illustrates how the backend entities associate with the physical data layer.

**Dashboard Backend Entity Map**
```mermaid
graph TD
    subgraph "Data Layer (Natural Language & Storage)"
        STATE_F["state.json"]
        INDEX_F["index.db"]
        VECTOR_F["vectors.db"]
        STORY_F[".story-system/"]
    end

    subgraph "Code Entity Space (dashboard/)"
        APP["app.py (FastAPI App)"]
        WATCHER["watcher.py (FileWatcher)"]
        GUARD["path_guard.py (safe_resolve)"]
        SERVER["server.py (Uvicorn Entry)"]
        
        SERVER -->|initializes| APP
        APP -->|reads| STATE_F
        APP -->|queries| INDEX_F
        APP -->|inspects| VECTOR_F
        APP -->|validates paths via| GUARD
        APP -->|subscribes to| WATCHER
    end

    subgraph "Visualization Space"
        SSE["SSE Event Stream"]
        UI["React Frontend"]
    end

    WATCHER -.->|monitors| STATE_F
    WATCHER -.->|monitors| STORY_F
    WATCHER -.->|pushes to| SSE
    UI -->|GET| APP
    SSE -.->|triggers| UI
```
Sources: [webnovel-writer/dashboard/app.py:1-22](), [webnovel-writer/dashboard/watcher.py:1-15](), [webnovel-writer/dashboard/server.py:1-15]()

## Entry Point and Server Initialization

The backend is launched via `dashboard/server.py`. It resolves the project root directory and configures the FastAPI application with necessary CORS settings to allow local development (typically on port 5173 for Vite).

### Project Root Resolution
The server determines the active project using `resolve_project_root` from `project_locator.py`, ensuring it targets the directory containing the `.webnovel` folder [webnovel-writer/scripts/backup_manager.py:64-64]().

### Security and Path Guard
To prevent directory traversal attacks, the backend uses `path_guard.py`. The `safe_resolve` function ensures that any requested file (such as a chapter markdown) is strictly contained within the project's subdirectories [webnovel-writer/dashboard/app.py:21-21](). Additionally, the API enforces a size limit, rejecting files larger than 2MB with a `413 Request Entity Too Large` status [webnovel-writer/scripts/tests/test_dashboard_security.py:55-67]().

Sources: [webnovel-writer/dashboard/app.py:30-38](), [webnovel-writer/dashboard/path_guard.py:11-28]()

## API Implementation (`app.py`)

The backend provides several read-only endpoints to surface data from the `IndexManager` and `StateManager`.

### Key Data Endpoints
| Endpoint | Data Source | Implementation Detail |
| :--- | :--- | :--- |
| `/api/project/info` | `state.json` | Loads `project_info`, `progress`, and `protagonist_state` [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:51-71](). |
| `/api/project/health` | `story_runtime_health.py` | Returns `mainline_ready` status and `latest_commit_status` [webnovel-writer/scripts/data_modules/story_runtime_health.py:66-87](). |
| `/api/entities` | `index.db` | Queries the `entities` and `aliases` tables [webnovel-writer/scripts/data_modules/tests/test_dashboard_app.py:125-135](). |
| `/api/analysis/pacing` | `state.json` | Extracts the `strand_tracker` history to visualize narrative rhythm [webnovel-writer/dashboard/app.py:131-150](). |
| `/api/analysis/rag` | `vectors.db` | Inspects the vector database for record counts and API key presence [webnovel-writer/dashboard/app.py:163-192](). |

### Story Runtime Integration
The dashboard integrates with the v7 Story Repo specification by reading "contracts" and "commits" from the `.story-system/` directory. It uses `load_runtime_sources` to determine if the current chapter has an accepted commit or is relying on fallback data [webnovel-writer/scripts/data_modules/story_runtime_sources.py:54-82]().

Sources: [webnovel-writer/dashboard/app.py:55-58](), [webnovel-writer/scripts/data_modules/story_runtime_health.py:66-87]()

## Real-time Monitoring (`watcher.py`)

The backend utilizes the `watchdog` library to monitor file system events and notify the frontend via Server-Sent Events (SSE).

### Watcher Logic
1.  **File Selection**: The `_WebnovelFileHandler` filters for changes in `state.json`, `index.db`, and `workflow_state.json` within `.webnovel/`, as well as any `.json` file within `.story-system/` [webnovel-writer/dashboard/watcher.py:31-52]().
2.  **SSE Dispatch**: When a `FileModifiedEvent` or `FileCreatedEvent` occurs, the `_on_change` method is triggered [webnovel-writer/dashboard/watcher.py:93-98]().
3.  **Thread Safety**: Notifications are dispatched to the main event loop using `loop.call_soon_threadsafe` to ensure non-blocking delivery to subscribers [webnovel-writer/dashboard/watcher.py:97-97]().

**File Update Sequence**
```mermaid
sequenceDiagram
    participant DA as Data Agent (CLI)
    participant FS as File System
    participant W as FileWatcher (watchdog)
    participant APP as app.py (FastAPI)
    participant UI as React Frontend

    DA->>FS: atomic_write_json(state.json)
    FS-->>W: on_modified("state.json")
    W->>APP: _dispatch(json_payload)
    APP->>UI: SSE Event: {"file": "state.json", "kind": "modified"}
    UI->>APP: GET /api/project/info
    APP-->>UI: 200 OK (Updated State)
```
Sources: [webnovel-writer/dashboard/watcher.py:54-68](), [webnovel-writer/dashboard/watcher.py:99-108](), [webnovel-writer/scripts/data_modules/tests/test_dashboard_watcher.py:10-27]()

## Data Connectivity
The backend connects to the data layer using the following configurations:
- **SQLite**: Direct connection to `index.db` and `vectors.db` using `sqlite3` [webnovel-writer/dashboard/app.py:9-12]().
- **JSON**: Atomic reads of `state.json` and `.story-system` contracts [webnovel-writer/dashboard/app.py:68-80]().
- **Environment**: Loads configuration via `DataModulesConfig`, which identifies the paths for the vector database and API keys for RAG status reporting [webnovel-writer/dashboard/app.py:164-167]().

Sources: [webnovel-writer/dashboard/app.py:195-211](), [webnovel-writer/scripts/data_modules/story_contracts.py:11-12]()

---

# Page: Dashboard Frontend

# Dashboard Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/dashboard/frontend/design.md
- webnovel-writer/dashboard/frontend/dist/index.html
- webnovel-writer/dashboard/frontend/package-lock.json
- webnovel-writer/dashboard/frontend/package.json
- webnovel-writer/dashboard/frontend/src/App.jsx
- webnovel-writer/dashboard/frontend/src/api.js
- webnovel-writer/dashboard/frontend/src/index.css
- webnovel-writer/dashboard/frontend/src/main.jsx
- webnovel-writer/dashboard/frontend/vite.config.js

</details>



The Dashboard Frontend is a React-based single-page application (SPA) built with Vite, designed to provide a read-only, real-time visualization of the webnovel project state. It surfaces data from the `index.db` (SQLite) and `state.json` files, offering specialized views for entity relationships, narrative pacing, and project progress using a retro "Pixel Writer Hub" aesthetic.

### Architecture Overview

The frontend communicates with the Dashboard Backend (Flask) via a RESTful API for data fetching and Server-Sent Events (SSE) for real-time updates.

#### Data Flow and Synchronization
The frontend maintains synchronization with the backend through a `refreshToken` state [webnovel-writer/dashboard/frontend/src/App.jsx:26](). When an SSE event is received indicating a file change (detected by the backend's `watcher.py`), the `refreshToken` is incremented [webnovel-writer/dashboard/frontend/src/App.jsx:40-45](), triggering a re-fetch of the active page's data via `useEffect` hooks [webnovel-writer/dashboard/frontend/src/App.jsx:35-37]().

| Component | Responsibility | Implementation |
| :--- | :--- | :--- |
| **API Client** | Wraps `fetch` and `EventSource` for backend communication. | `api.js` |
| **State Management** | Local component state using `useState` and `useCallback`. | `App.jsx` |
| **Visualization** | Pixel-art themed charts and graphs using ECharts. | `echarts`, `echarts-for-react` |
| **Routing** | SPA routing using React Router. | `main.jsx`, `App.jsx` |

**Sources:** [webnovel-writer/dashboard/frontend/src/App.jsx:24-56](), [webnovel-writer/dashboard/frontend/src/api.js:3-16](), [webnovel-writer/dashboard/frontend/package.json:11-16]()

### Component Structure and Navigation

The `App` component serves as the layout engine [webnovel-writer/dashboard/frontend/src/App.jsx:61-98](), featuring a sidebar with navigation items and a main content area using `Outlet` for child routes [webnovel-writer/dashboard/frontend/src/App.jsx:94]().

#### Navigation Items (`NAV_ITEMS`)
The dashboard is organized into six primary functional areas [webnovel-writer/dashboard/frontend/src/App.jsx:15-22]():
1.  **Overview (`/`)**: High-level project stats, score trends, and word counts.
2.  **Characters (`/characters`)**: Entity relationships and character details.
3.  **Pacing (`/pacing`)**: Visualization of hook strength and Strand Weave rhythm.
4.  **Foreshadowing (`/foreshadowing`)**: Tracking unresolved plot threads (Gantt chart).
5.  **Files (`/files`)**: Document browser for the project directory.
6.  **System (`/system`)**: System environment status and story health.

**Sources:** [webnovel-writer/dashboard/frontend/src/App.jsx:15-22](), [webnovel-writer/dashboard/frontend/src/main.jsx:7-12]()

### Visual Design Specification

The dashboard utilizes a "Pixel Writer Hub" design [webnovel-writer/dashboard/frontend/design.md:1](), characterized by:
*   **Palette**: A warm, paper-like background (`#fff7e8`) with sharp accents like `--accent-blue` (`#26a8ff`) for data [webnovel-writer/dashboard/frontend/design.md:12-28]().
*   **Typography**: `Press Start 2P` for titles and `Noto Sans SC` for body text [webnovel-writer/dashboard/frontend/design.md:53-58]().
*   **UI Elements**: Hard borders (3px solid), no border-radius, and pixel-art icons from the `pixelarticons` set [webnovel-writer/dashboard/frontend/design.md:60-66](), [webnovel-writer/dashboard/frontend/design.md:196-203]().

### Visualization Modules

#### 1. Entity Graph (`CharactersPage`)
Renders a 2D force-directed graph using ECharts [webnovel-writer/dashboard/frontend/design.md:131-134]().
*   **Nodes**: Represent entities with category-specific colors (Characters: blue, Organizations: purple, Locations: green) [webnovel-writer/dashboard/frontend/design.md:143]().
*   **Timeline Slider**: Allows users to filter nodes and relationships by chapter number to see the narrative evolve [webnovel-writer/dashboard/frontend/design.md:135-140]().

#### 2. Strand Weave & Pacing
Visualizes pacing metrics defined in the **Strand Weave** system [webnovel-writer/dashboard/frontend/design.md:145-152]():
*   **Strand Distribution**: Stacked bar charts showing the distribution of Quest, Fire, and Constellation strands per chapter.
*   **Hook Strength**: Area line charts showing narrative tension.

#### 3. Foreshadowing Tracker
A custom Gantt-style chart showing plot threads from "buried" to "resolved" [webnovel-writer/dashboard/frontend/design.md:153-158]().
*   **Status Colors**: Red for overdue, amber for urgent, blue for active, and green for resolved [webnovel-writer/dashboard/frontend/design.md:162]().

### Data Mapping: Frontend to Code Entities

The following diagram bridges the visual components of the Dashboard to the underlying data structures and backend routes.

**Dashboard Data Mapping**
```mermaid
graph TD
    subgraph "Frontend Pages (main.jsx)"
        UI_OVER["OverviewPage"]
        UI_CHAR["CharactersPage"]
        UI_PACE["PacingPage"]
        UI_FORE["ForeshadowingPage"]
    end

    subgraph "API Client (api.js)"
        API_TREND["fetchChapterTrend()"]
        API_ENT["fetchEntities()"]
        API_REL["fetchRelationships()"]
        API_SSE["subscribeSSE()"]
    end

    subgraph "Backend Space (server.py / index.db)"
        DB_CHAPTERS["chapter_index table"]
        DB_ENTITIES["entities table"]
        DB_RELATIONS["relationships table"]
        DB_METRICS["review_metrics table"]
    end

    UI_OVER -- "calls" --> API_TREND
    UI_CHAR -- "calls" --> API_ENT
    UI_CHAR -- "calls" --> API_REL
    
    API_TREND -- "queries" --> DB_CHAPTERS
    API_TREND -- "queries" --> DB_METRICS
    API_ENT -- "queries" --> DB_ENTITIES
    API_REL -- "queries" --> DB_RELATIONS
    
    API_SSE -- "triggers refreshToken" --> UI_OVER
```
**Sources:** [webnovel-writer/dashboard/frontend/src/api.js:26-48](), [webnovel-writer/dashboard/frontend/src/App.jsx:39-56](), [webnovel-writer/dashboard/frontend/src/main.jsx:7-12]()

### API Integration (`api.js`)

The frontend utilizes two primary communication patterns:

#### `fetchJSON(path, params)`
A utility for standard GET requests. It automatically handles URL parameter serialization and response status validation [webnovel-writer/dashboard/frontend/src/api.js:3-16]().
*   **Usage**: Fetching static entity lists, chapter trends, or environment status [webnovel-writer/dashboard/frontend/src/api.js:18-72]().

#### `subscribeSSE(onMessage, handlers)`
A wrapper for the browser `EventSource` API. It connects to the `/api/events` endpoint to receive real-time notifications [webnovel-writer/dashboard/frontend/src/api.js:74-93]().
*   **Connection Status**: The `onOpen` and `onError` handlers update the `connected` state in `App.jsx`, which is displayed in the sidebar [webnovel-writer/dashboard/frontend/src/App.jsx:47-50](), [webnovel-writer/dashboard/frontend/src/App.jsx:85-90]().

### Build and Deployment

The dashboard is built using Vite and produces a set of static assets in the `dist/` directory [webnovel-writer/dashboard/frontend/vite.config.js:11-13]().

**Frontend Assets Structure**
```mermaid
graph LR
    subgraph "Source (src/)"
        SRC_MAIN["main.jsx"]
        SRC_APP["App.jsx"]
        SRC_API["api.js"]
        SRC_CSS["index.css"]
    end

    subgraph "Build Output (dist/)"
        INDEX["index.html"]
        JS_VEND["assets/react-vendor-[hash].js"]
        JS_ECH["assets/echarts-vendor-[hash].js"]
        JS_APP["assets/index-[hash].js"]
        CSS_APP["assets/index-[hash].css"]
    end

    SRC_MAIN -- "Vite Build" --> JS_APP
    SRC_APP -- "Vite Build" --> JS_APP
    SRC_API -- "Vite Build" --> JS_APP
    SRC_CSS -- "Vite Build" --> CSS_APP
    
    INDEX -- "references" --> JS_APP
    INDEX -- "references" --> CSS_APP
```

**File Reference:**
*   **Entry Point**: `webnovel-writer/dashboard/frontend/dist/index.html` [webnovel-writer/dashboard/frontend/dist/index.html:1-18]()
*   **Manual Chunking**: Vite is configured to split vendors (React, ECharts) into separate files to optimize loading [webnovel-writer/dashboard/frontend/vite.config.js:14-22]().

**Sources:** [webnovel-writer/dashboard/frontend/vite.config.js:1-24](), [webnovel-writer/dashboard/frontend/dist/index.html:1-18]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .coveragerc
- .github/workflows/plugin-release.yml
- CHANGELOG.md
- docs/operations/plugin-release.md
- pytest.ini
- releases/README.md
- releases/v6.2.0.md
- webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py
- webnovel-writer/scripts/tests/__init__.py

</details>



This section documents the development infrastructure supporting the `webnovel-writer` project. It covers the automated testing environment, continuous integration (CI) workflows for version consistency, and the automated release pipeline. The infrastructure ensures that the dual-agent architecture and data modules remain stable across updates while maintaining strict version synchronization across the plugin ecosystem.

## Testing Infrastructure

The project utilizes `pytest` as its primary testing framework to validate the logic of data modules, state management, and workflow transitions. The configuration is designed to enforce high code quality standards, specifically targeting a minimum of 90% test coverage [pytest.ini:5-5]().

The testing environment is orchestrated through several configuration files and scripts:
*   **`pytest.ini`**: Defines the test paths within `webnovel-writer/scripts/data_modules/tests` and `webnovel-writer/scripts/tests`, setting the `pythonpath` to ensure modules are importable [pytest.ini:2-3]().
*   **Coverage Enforcement**: Uses `.coveragerc` to control the scope of coverage reporting, omitting test files themselves to ensure accurate metrics [ .coveragerc:1-8]().
*   **Behavior Evaluation**: Beyond unit tests, the system uses `run_behavior_evals.py` to validate AI agent behavior against specific fixtures [CHANGELOG.md:28-28]().
*   **Execution Modes**: A PowerShell runner (`run_tests.ps1`) supports different testing tiers, ranging from rapid "smoke" tests to full suites exercising complex workflow managers like `test_workflow_manager.py`.

For details on test suites and runner configurations, see [Testing](#11.1).

### Infrastructure Component Map

The following diagram illustrates the relationship between the testing tools and the code entities they validate.

**Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "TestingTools"
        ["pytest.ini"] --> ["pytest_runner"]
        ["run_tests.ps1"] --> ["pytest_runner"]
        ["run_behavior_evals.py"] --> ["eval_engine"]
    end

    subgraph "CodeEntities"
        ["pytest_runner"] -- "validates" --> ["WorkflowManager"]
        ["pytest_runner"] -- "validates" --> ["UnifiedCLI"]
        ["pytest_runner"] -- "validates" --> ["StateManager"]
        ["eval_engine"] -- "checks" --> ["ContextAgent"]
    end

    subgraph "TestSuites"
        ["test_workflow_manager.py"] -- "targets" --> ["WorkflowManager"]
        ["test_webnovel_unified_cli.py"] -- "targets" --> ["UnifiedCLI"]
        ["test_coverage_boost.py"] -- "covers" --> ["ScratchpadManager"]
    end
```
Sources: [pytest.ini:1-6](), [webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:14-18](), [CHANGELOG.md:28-30]()

## Release and Version Management

The project employs a multi-file versioning strategy to ensure that Claude plugin metadata, marketplace listings, and user documentation stay in sync. This is managed by the `sync_plugin_version.py` utility, which coordinates three primary files:
1.  `webnovel-writer/.claude-plugin/plugin.json`: The local plugin manifest [docs/operations/plugin-release.md:49-49]().
2.  `.claude-plugin/marketplace.json`: The global marketplace entry [docs/operations/plugin-release.md:50-50]().
3.  `README.md`: The user-facing version history and badges [docs/operations/plugin-release.md:51-52]().

### CI/CD Pipelines

Automated workflows are implemented via GitHub Actions to maintain repository integrity:

*   **Consistency Checks**: The `plugin-version.yml` workflow triggers on pushes or PRs affecting metadata. It executes `sync_plugin_version.py --check` to verify that all version strings across the three files match exactly [docs/operations/plugin-release.md:84-89]().
*   **Automated Release**: The `plugin-release.yml` workflow automates the creation of GitHub Releases. It validates release notes in `releases/vX.Y.Z.md`, checks the plugin package structure via `validate_plugin_package.py`, and automatically creates git tags (e.g., `v6.2.0`) [.github/workflows/plugin-release.yml:54-113]().

For details on the synchronization logic and release steps, see [Release Pipeline](#11.2).

### Release Automation Logic

This diagram bridges the CI/CD logic to the specific files and functions that manage the release state.

**Release Automation Logic**
```mermaid
graph TD
    subgraph "CICD_Trigger"
        ["workflow_dispatch"] --> ["plugin-release.yml"]
        ["push_master"] --> ["plugin-release.yml"]
    end

    subgraph "Logic_Scripts"
        ["plugin-release.yml"] -- "calls" --> ["sync_plugin_version.py"]
        ["plugin-release.yml"] -- "calls" --> ["validate_release_notes.py"]
        ["plugin-release.yml"] -- "calls" --> ["validate_plugin_package.py"]
    end

    subgraph "Code_Entity_Space_Files"
        ["sync_plugin_version.py"] -- "updates" --> ["plugin.json"]
        ["sync_plugin_version.py"] -- "updates" --> ["marketplace.json"]
        ["validate_release_notes.py"] -- "reads" --> ["releases/vX.Y.Z.md"]
        ["plugin-release.yml"] -- "creates" --> ["GitHub_Release"]
    end
```
Sources: [.github/workflows/plugin-release.yml:58-70](), [docs/operations/plugin-release.md:28-29](), [docs/operations/plugin-release.md:71-78]()

## Infrastructure Summary Table

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Testing** | Unit/Integration testing with 90% coverage gate | `pytest.ini`, `run_tests.ps1`, `.coveragerc` |
| **Behavior Eval** | Validating AI agent output quality and consistency | `run_behavior_evals.py`, `evals/fixtures/` |
| **Consistency CI** | Validates version alignment across metadata files | `plugin-version.yml`, `sync_plugin_version.py` |
| **Release CD** | Tags releases and creates GitHub Release entries | `plugin-release.yml`, `validate_release_notes.py` |
| **Documentation** | Versioned release notes for authors and maintainers | `CHANGELOG.md`, `releases/vX.Y.Z.md` |

Sources: [pytest.ini:1-5](), [.github/workflows/plugin-release.yml:1-16](), [docs/operations/plugin-release.md:28-31](), [CHANGELOG.md:5-25]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .coveragerc
- docs/guides/commands.md
- docs/operations/operations.md
- pytest.ini
- webnovel-writer/evals/fixtures/behavior/fast.json
- webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py
- webnovel-writer/scripts/run_behavior_evals.py
- webnovel-writer/scripts/tests/__init__.py
- webnovel-writer/scripts/tests/test_run_behavior_evals.py

</details>



The webnovel-writer testing infrastructure is built on `pytest` and designed to ensure the stability of core data modules, CLI interfaces, and workflow management logic. It utilizes a combination of unit tests, behavior evaluations, and coverage reporting to maintain high quality for the AI-assisted writing pipeline.

### Test Infrastructure Configuration

The testing environment is governed by two primary configuration files that define the execution scope and coverage requirements.

#### Pytest Configuration (`pytest.ini`)
The `pytest.ini` file centralizes test execution settings. It sets the `pythonpath` to `webnovel-writer/scripts` to ensure that `data_modules` can be imported correctly. It also enforces a strict coverage threshold.

| Setting | Value | Purpose |
| :--- | :--- | :--- |
| `testpaths` | `webnovel-writer/scripts/data_modules/tests webnovel-writer/scripts/tests` | Defines where pytest looks for tests. |
| `pythonpath` | `webnovel-writer/scripts` | Adds the scripts root to `sys.path`. |
| `addopts` | `-q --cov --cov-fail-under=90` | Enables coverage and enforces a 90% minimum. |

Sources: `[pytest.ini:1-6]()`

#### Coverage Configuration (`.coveragerc`)
Coverage tracking is focused strictly on functional logic within `webnovel-writer/scripts/data_modules`. Tests themselves are omitted from coverage metrics.

Sources: `[.coveragerc:1-8]()`

---

### Behavior Evaluation Framework

A specialized evaluation system, `run_behavior_evals.py`, is used to verify "behavioral contracts"—rules that ensure AI agents and skills adhere to architectural boundaries (e.g., the Data Agent must not write directly to the state).

#### Core Evaluation Logic
The framework reads test cases from JSON fixtures (e.g., `evals/fixtures/behavior/fast.json`) and validates them against the current codebase and skill definitions.

*   **Skill Frontmatter**: Ensures all skills in `skills/*/SKILL.md` have a `name` and `description` `[webnovel-writer/scripts/run_behavior_evals.py:58-69]()`.
*   **Skill Contract**: Validates that specific strings, ordering of commands, or forbidden patterns exist within skill documentation `[webnovel-writer/scripts/run_behavior_evals.py:72-105]()`.
*   **Boundary Enforcement**: Specifically checks that the `data-agent` is restricted to artifact output in `.webnovel/tmp/` and does not call direct index/state update commands `[webnovel-writer/scripts/run_behavior_evals.py:132-152]()`.

**Behavior Eval Data Flow**
This diagram bridges the behavioral requirements defined in JSON to the code entities that enforce them.

Title: Behavior Contract Evaluation Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        BC["Behavior Contract (JSON)"]
        SR["Skill Requirements"]
        AB["Agent Boundaries"]
    end

    subgraph "Code_Entity_Space"
        RBE["run_behavior_evals.py"]
        FM["_frontmatter()"]
        EC["_eval_skill_contract()"]
        ED["_eval_data_agent_boundary()"]
        SKILL["skills/*/SKILL.md"]
        AGENT["agents/data-agent.md"]
    end

    BC -->|defines| SR
    BC -->|defines| AB
    RBE -->|parses| BC
    RBE -->|calls| EC
    RBE -->|calls| ED
    EC -->|reads| SKILL
    ED -->|reads| AGENT
    SKILL -->|parsed_by| FM
```
Sources: `[webnovel-writer/scripts/run_behavior_evals.py:16-152]()`, `[webnovel-writer/evals/fixtures/behavior/fast.json:1-159]()`

---

### Coverage Boost and Edge Case Testing

The `test_coverage_boost.py` suite targets edge cases in CLI argument parsing and the long-term memory compactor.

#### CLI Argument Parsing (`cli_args.py`)
Tests ensure robust handling of global flags and JSON payloads:
*   **Flag Extraction**: Validates that `--project-root` is correctly extracted from `sys.argv` even when using the `flag=value` format `[webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:43-62]()`.
*   **JSON Loading**: Tests `load_json_arg` for security, ensuring it rejects attempts to read files outside the allowed base directory (e.g., using `..` to escape) `[webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:69-96]()`.

#### Memory Compactor (`compactor.py`)
The compactor logic for the `memory_scratchpad.json` is verified through:
*   **Deduplication**: Ensuring only the latest "outdated" items are kept for a specific key `[webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:149-165]()`.
*   **Open Loop Cleanup**: Verifying that `open_loop` items with a `resolved` status are purged during compaction `[webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:167-181]()`.

---

### Test Execution (PowerShell Runner)

The `run_tests.ps1` script is the primary entry point for developers. It supports:
1.  **Smoke Mode**: Runs a fast subset of tests for quick validation.
2.  **Full Mode**: Runs the complete suite with full coverage analysis.

It also integrates the behavior evaluation and plugin package validation:
```powershell
pwsh "scripts/run_tests.ps1" -Mode smoke
python "scripts/run_behavior_evals.py" --format text
```
Sources: `[docs/operations/operations.md:171-180]()`

### Summary of Key Test Suites

| Test File | Target Component | Purpose |
| :--- | :--- | :--- |
| `test_webnovel_unified_cli.py` | `webnovel.py` | Validates CLI routing and project root resolution. |
| `test_coverage_boost.py` | `cli_args.py`, `compactor.py` | Tests path security and memory compaction logic. |
| `run_behavior_evals.py` | AI Agents & Skills | Enforces architectural boundaries and documentation contracts. |
| `test_run_behavior_evals.py` | `run_behavior_evals.py` | Meta-test ensuring the eval framework itself is functional `[webnovel-writer/scripts/tests/test_run_behavior_evals.py:19-26]()`. |

**System Integrity Data Flow**
This diagram shows how the various test entities interact with the system's core data files.

Title: System Integrity and Data Validation
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ST["System Stability"]
        DH["Data Health"]
    end

    subgraph "Code_Entity_Space"
        PT["pytest"]
        RBE["run_behavior_evals.py"]
        SM["ScratchpadManager"]
        IDX["IndexManager"]
        STATE[".webnovel/state.json"]
        DB[".webnovel/index.db"]
        MEM[".webnovel/memory_scratchpad.json"]
    end

    PT -->|validates| SM
    PT -->|validates| IDX
    RBE -->|verifies_usage_of| STATE
    SM -->|manages| MEM
    IDX -->|manages| DB
    ST -.-> PT
    DH -.-> RBE
```
Sources: `[webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:130-181]()`, `[docs/operations/operations.md:7-11]()`

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/plugin-release.yml
- .github/workflows/plugin-version.yml
- CHANGELOG.md
- docs/operations/plugin-release.md
- releases/README.md
- releases/v6.2.0.md
- webnovel-writer/scripts/sync_plugin_version.py
- webnovel-writer/scripts/tests/test_validate_plugin_package.py
- webnovel-writer/scripts/validate_plugin_package.py

</details>



The webnovel-writer release pipeline ensures that the Claude Code plugin's versioning remains consistent across multiple configuration files and that new releases are tagged and published systematically. The pipeline relies on GitHub Actions and specialized Python scripts to maintain a "single source of truth" for the system's version and package integrity.

## Version Synchronization Strategy

The system utilizes a three-file synchronization strategy to ensure the plugin version is identical across all entry points. The `sync_plugin_version.py` script is the core utility responsible for validating and updating these files.

### Key Version Files
| File Path | Purpose |
| :--- | :--- |
| `webnovel-writer/.claude-plugin/plugin.json` | The primary manifest for the Claude Code plugin [.github/workflows/plugin-release.yml:9](). |
| `.claude-plugin/marketplace.json` | The metadata file used by the marketplace to list and update the plugin [.github/workflows/plugin-release.yml:8](). |
| `README.md` | User-facing documentation containing a version history table and a version badge [webnovel-writer/scripts/sync_plugin_version.py:13-19](). |
| `CHANGELOG.md` | Long-term update log that must contain the current version [docs/operations/plugin-release.md:28-28](). |
| `releases/vX.Y.Z.md` | The unique source for GitHub Release body text [docs/operations/plugin-release.md:29-29](). |

### Synchronization Logic
The `sync_plugin_version.py` script manages these files through two primary modes:
1.  **Check Mode (`--check`)**: Compares the version strings in `plugin.json`, `marketplace.json`, and the `README.md` (both the badge and the "current" row). It exits with an error if they do not match [webnovel-writer/scripts/sync_plugin_version.py:155-187]().
2.  **Sync Mode (`--version`)**: Updates all three files to a new target version, including injecting release notes into the `README.md` table and updating the version badge URL [webnovel-writer/scripts/sync_plugin_version.py:125-152]().

### Versioning Flow Diagram
This diagram illustrates how the `sync_plugin_version.py` script bridges the gap between the release configuration and the actual file entities.

Title: Version Metadata Synchronization Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        V_IN["Target Version (e.g., 6.2.0)"]
        N_IN["Release Notes Summary"]
    end

    subgraph "Code Entity Space (sync_plugin_version.py)"
        S_SYNC["sync_versions()"]
        S_CHECK["check_versions()"]
        S_README["update_readme_release()"]
        S_MARKET["get_marketplace_plugin()"]
    end

    subgraph "File System Entities"
        F_PLUGIN["webnovel-writer/.claude-plugin/plugin.json"]
        F_MKT[".claude-plugin/marketplace.json"]
        F_README["README.md"]
    end

    V_IN --> S_SYNC
    N_IN --> S_SYNC
    
    S_SYNC --> S_README
    S_SYNC --> S_MARKET
    
    S_README --> F_README
    S_MARKET --> F_MKT
    S_SYNC --> F_PLUGIN
    
    F_PLUGIN -.-> S_CHECK
    F_MKT -.-> S_CHECK
    F_README -.-> S_CHECK
```
Sources: [webnovel-writer/scripts/sync_plugin_version.py:125-187](), [docs/operations/plugin-release.md:39-53]()

## GitHub Actions Workflows

The CI/CD pipeline is split into two automated workflows: one for continuous consistency checks and one for release execution.

### Automated Consistency: `plugin-version.yml`
This workflow triggers on every `push` or `pull_request` that modifies version-related files or release notes [plugin-version.yml:3-23](). It ensures that no developer accidentally increments the version in one file while forgetting the others.

*   **Metadata Check**: Runs `python webnovel-writer/scripts/sync_plugin_version.py --check` [plugin-version.yml:40-40]().
*   **Release Note Check**: Runs `python webnovel-writer/scripts/validate_release_notes.py` to ensure the `CHANGELOG.md` and `releases/` folder are up to date [plugin-version.yml:43-43]().

### Release Execution: `plugin-release.yml`
This workflow handles the formal release process. It triggers automatically on pushes to `master` that modify specific release-related paths, or via manual `workflow_dispatch` [plugin-release.yml:3-17]().

#### Release Execution Steps
1.  **Resolve Version**: Determines the version from the manual input or by reading `plugin.json` [plugin-release.yml:41-52]().
2.  **Metadata Validation**: Runs `sync_plugin_version.py --check` with the expected version [plugin-release.yml:54-60]().
3.  **Release Note Validation**: Runs `validate_release_notes.py` to ensure the specific version file exists in `releases/` [plugin-release.yml:62-67]().
4.  **Package Validation**: Runs `validate_plugin_package.py` to check the internal structure of the plugin (frontmatter, licenses, etc.) [plugin-release.yml:69-70]().
5.  **Tagging**: Checks if a git tag for the version already exists. If not, it creates a new tag (e.g., `v6.2.0`) and pushes it [plugin-release.yml:72-91]().
6.  **GitHub Release**: Creates a formal release entry using the content from `releases/v${version}.md` as the body [plugin-release.yml:106-113]().

### Release Pipeline Architecture
The following diagram maps the GitHub Actions workflow steps to the internal script functions and file outputs.

Title: Release Pipeline Execution
```mermaid
graph LR
    subgraph "GitHub Actions (plugin-release.yml)"
        W_START["Push to master / Dispatch"]
        W_VAL_META["Validate release metadata"]
        W_VAL_PKG["Validate plugin package"]
        W_TAG["Create and push tag"]
        W_RELEASE["Create GitHub Release"]
    end

    subgraph "Python Scripts"
        S_SYNC["sync_plugin_version.py"]
        S_PKG["validate_plugin_package.py"]
        S_NOTES["validate_release_notes.py"]
    end

    subgraph "Git/GitHub Entities"
        G_TAG["Git Tag (vX.Y.Z)"]
        G_REL["GitHub Release Page"]
    end

    W_START --> W_VAL_META
    W_VAL_META --> S_SYNC
    W_VAL_META --> S_NOTES
    W_VAL_META --> W_VAL_PKG
    W_VAL_PKG --> S_PKG
    
    W_VAL_PKG -- "If Success" --> W_TAG
    W_TAG --> G_TAG
    W_TAG --> W_RELEASE
    W_RELEASE --> G_REL
```
Sources: [.github/workflows/plugin-release.yml:28-113](), [docs/operations/plugin-release.md:67-78]()

## Key Implementation Details

### Package Validation (`validate_plugin_package.py`)
This script performs a deep audit of the plugin structure before release.
*   **Version Mismatch**: Detects if `plugin.json`, `marketplace.json`, or the `README.md` badge are out of sync [webnovel-writer/scripts/validate_plugin_package.py:135-176]().
*   **Frontmatter Check**: Ensures all `SKILL.md` and agent `.md` files have the required `name` and `description` fields [webnovel-writer/scripts/validate_plugin_package.py:179-190]().
*   **Security Check**: Scans for absolute local paths (e.g., `/Users/username/`) that might have been accidentally included in the package [webnovel-writer/scripts/validate_plugin_package.py:19-19]().

### README Table Parsing
The `sync_plugin_version.py` script uses regex to identify the "Current" version in the `README.md` history table. It looks for a row formatted as `| **vX.Y.Z (当前)** | Notes |` [webnovel-writer/scripts/sync_plugin_version.py:16-18]().

*   **`parse_readme_rows()`**: Iterates through lines to find matches for the version row pattern [webnovel-writer/scripts/sync_plugin_version.py:51-65]().
*   **`update_readme_release()`**: Specifically targets the row following the `| 版本 | 说明 |` header to inject or update release information and updates the version badge URL [webnovel-writer/scripts/sync_plugin_version.py:94-122]().

### Release Note Audit
As per the Release Guide, the release notes must cover all changes from the previous tag to the current HEAD [docs/operations/plugin-release.md:5-15](). This is categorized into:
*   **Author Changes**: User-facing improvements to writing, planning, or reviewing.
*   **Compatibility**: Migration requirements for existing projects.
*   **Maintainer Changes**: Internal technical updates (CLI, schema, CI) [docs/operations/plugin-release.md:17-22]().

Sources: [webnovel-writer/scripts/sync_plugin_version.py:1-187](), [webnovel-writer/scripts/validate_plugin_package.py:1-200](), [docs/operations/plugin-release.md:1-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/references/author_error_catalog.json
- webnovel-writer/references/author_glossary.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/author_glossary.py
- webnovel-writer/scripts/data_modules/error_catalog.py
- webnovel-writer/scripts/data_modules/genre_aliases.py
- webnovel-writer/scripts/data_modules/index_manager.py
- webnovel-writer/scripts/data_modules/memory/writer.py
- webnovel-writer/scripts/data_modules/memory_contract_adapter.py
- webnovel-writer/scripts/data_modules/review_author_view.py
- webnovel-writer/scripts/data_modules/schemas.py
- webnovel-writer/scripts/data_modules/state_manager.py
- webnovel-writer/scripts/data_modules/tests/test_author_glossary.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
- webnovel-writer/scripts/data_modules/tests/test_data_modules.py
- webnovel-writer/scripts/data_modules/tests/test_error_catalog.py
- webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py
- webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
- webnovel-writer/scripts/data_modules/tests/test_review_author_view.py
- webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py
- webnovel-writer/scripts/data_modules/tests/test_urgency_utils.py
- webnovel-writer/scripts/data_modules/urgency_utils.py
- webnovel-writer/skills/webnovel-init/SKILL.md
- webnovel-writer/skills/webnovel-plan/SKILL.md
- webnovel-writer/skills/webnovel-review/SKILL.md
- webnovel-writer/skills/webnovel-write/SKILL.md

</details>



This page provides definitions for codebase-specific terms, domain jargon, and system concepts used in the `webnovel-writer` project. It serves as a technical reference for onboarding engineers to understand the relationship between narrative theory and the underlying implementation.

## 1. System Core Concepts

The following terms define the high-level architecture and the "Three Laws" of the system.

| Term | Definition | Implementation Reference |
|:---|:---|:---|
| **Dual-Agent Model** | The architectural split between the **Context Agent** (read-only) and **Data Agent** (write-only) to prevent state corruption. | [webnovel-writer/agents/context-agent.md:1-5](), [webnovel-writer/agents/data-agent.md:8-12]() |
| **Anti-Hallucination Three Laws** | Core design principles: 1. Outline is Law, 2. Setting is Physics, 3. Inventions Must Be Identified. | [README.md:13-15]() |
| **Story System** | The single source of truth introduced in v6.0.0. Facts flow from "Contracts" to "Commits" and then to projections. | [README.md:62-69]() |
| **Project Root** | The directory containing `.webnovel/`, `正文/`, and `设定集/`. Resolved via the `where` command. | [webnovel-writer/skills/webnovel-write/SKILL.md:51-52]() |
| **RunLedger** | A v6.2.0 mechanism tracking workflow steps (draft, review, commit, projection) to ensure atomic completion and recovery. | [webnovel-writer/skills/webnovel-write/SKILL.md:213-220]() |

**Sources:** [README.md](), [webnovel-writer/agents/data-agent.md](), [webnovel-writer/skills/webnovel-write/SKILL.md]()

## 2. Technical Components & Files

Definitions of specific code entities and storage mechanisms.

### Data Flow Architecture
The system bridges high-level narrative intent with low-level database persistence through a projection-based architecture.

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Output)"
        A["正文/ (Chapter Text)"]
        B["大纲/ (Outlines)"]
        C["设定集/ (Settings)"]
    end

    subgraph "Code Entity Space (Data Modules)"
        D["index.db (IndexManager)"]
        E["state.json (StateManager)"]
        F["vectors.db (RAGAdapter)"]
        G["memory_scratchpad.json (ScratchpadManager)"]
        H["EventProjectionRouter"]
    end

    A -->|"Data Agent Extraction"| H
    H -->|"Sync Index"| D
    H -->|"Update State"| E
    H -->|"Embed Scenes"| F
    H -->|"Write Memory"| G
    B -->|"Context Assembly"| CA["ContextPackBuilder"]
    CA -->|"Read Model"| E
```
**Sources:** [README.md:48-60](), [webnovel-writer/scripts/data_modules/state_manager.py:106-115](), [webnovel-writer/scripts/data_modules/index_manager.py:231-235]()

*   **`index.db`**: A SQLite database managed by `IndexManager`. It stores structured entities, aliases, relationships, and historical state changes. [webnovel-writer/scripts/data_modules/index_manager.py:33-51]()
*   **`state.json`**: A lightweight JSON file managed by `StateManager`. It contains "hot" data like protagonist snapshots and plot thread trackers. [webnovel-writer/scripts/data_modules/state_manager.py:165-190]()
*   **`MemoryItem`**: A structured unit of long-term memory categorized by types like `character_state`, `world_rule`, or `open_loop`. [webnovel-writer/scripts/data_modules/memory_contract.py:20-40]()
*   **`ScratchpadManager`**: Manages the `memory_scratchpad.json` for episodic and semantic memory storage. [webnovel-writer/scripts/data_modules/memory_contract_adapter.py:53-56]()
*   **`EventProjectionRouter`**: Routes `CHAPTER_COMMIT` events to various writers (State, Index, Vector, Memory) to ensure eventual consistency. [README.md:62-67]()

## 3. Narrative Engineering Terms

The system translates traditional Chinese webnovel tropes into technical constraints.

*   **Cool-Point (爽点)**: Cathartic patterns (e.g., "Flex & Counter") analyzed by the `High-point Checker`. [webnovel-writer/skills/webnovel-plan/SKILL.md:52-54]()
*   **Strand Weave (多线交织)**: A pacing system (Quest/Fire/Constellation) tracked in `state.json` to manage plot rhythm. [webnovel-writer/scripts/data_modules/state_manager.py:188-198]()
*   **Micro-Fulfillment (微兑现)**: Small plot payoffs within a chapter to maintain reader engagement. [webnovel-writer/scripts/data_modules/index_manager.py:187-189]()
*   **Foreshadowing Debt (追读力债务)**: A v5.3 metric in `index.db` tracking "active" foreshadowing that hasn't been resolved. [webnovel-writer/scripts/data_modules/index_manager.py:152-164]()
*   **AmendProposal**: A structured proposal generated when the system detects an inconsistency that requires modifying previous facts. [webnovel-writer/scripts/data_modules/author_glossary.py:10-15]()

**Sources:** [webnovel-writer/skills/webnovel-plan/SKILL.md](), [webnovel-writer/scripts/data_modules/state_manager.py](), [webnovel-writer/scripts/data_modules/index_manager.py]()

## 4. Agent Workflow Roles

Mapping of system operations to specific agent logic.

```mermaid
sequenceDiagram
    participant Skill as "webnovel-write"
    participant CA as "context-agent"
    participant W as "Claude (Writer)"
    participant R as "reviewer"
    participant DA as "data-agent"
    participant EPR as "EventProjectionRouter"

    Skill->>CA: Step 1: build_context()
    CA-->>Skill: WritingGuidanceBuilder -> Task Book
    Skill->>W: Step 2: Drafting
    W-->>Skill: Chapter Draft
    Skill->>R: Step 3: validate_chapter()
    R-->>Skill: review_results.json (Blocking?)
    Skill->>DA: Step 5: extract_facts()
    DA-->>Skill: extraction_result.json
    Skill->>EPR: Step 5.2: Commit & Project
    EPR->>EPR: Update index.db / state.json / memory
```
**Sources:** [webnovel-writer/skills/webnovel-write/SKILL.md:82-205](), [webnovel-writer/scripts/data_modules/memory_contract_adapter.py:122-134]()

| Term | Definition |
|:---|:---|
| **Entity Disambiguation** | Resolving ambiguous mentions to specific IDs in `index.db` (e.g., "Senior" -> `char_001`). [webnovel-writer/scripts/data_modules/state_manager.py:87-103]() |
| **WritingGuidanceBuilder** | Component in `context-agent` that prioritizes constraints (Law, Physics, Inventions) into a prompt for the writer. [webnovel-writer/skills/webnovel-write/SKILL.md:75-81]() |
| **AuthorError** | A user-friendly error classification system that translates technical failures into actionable narrative issues. [webnovel-writer/scripts/data_modules/error_catalog.py:10-25]() |
| **MemoryContractAdapter** | A wrapper that satisfies the `MemoryContract` protocol by delegating to existing storage managers. [webnovel-writer/scripts/data_modules/memory_contract_adapter.py:31-35]() |

**Sources:** [webnovel-writer/scripts/data_modules/state_manager.py](), [webnovel-writer/skills/webnovel-write/SKILL.md](), [webnovel-writer/scripts/data_modules/memory_contract_adapter.py]()

## 5. File Layout Definitions

*   **`.story-system/`**: The "Fact Source" containing `MASTER_SETTING.json` and chapter commit history. [README.md:64-65]()
*   **`.webnovel/`**: The "Read Model" directory containing `state.json`, `index.db`, and `vectors.db`. [README.md:104]()
*   **`设定集/` (Bible)**: Human-readable markdown files (World, Power, Characters) used for consistency checks. [webnovel-writer/skills/webnovel-plan/SKILL.md:101-105]()
*   **`大纲/` (Outline)**: Volume and chapter beats used to drive the Context Agent. [webnovel-writer/skills/webnovel-plan/SKILL.md:158-160]()

**Sources:** [README.md](), [webnovel-writer/skills/webnovel-plan/SKILL.md]()