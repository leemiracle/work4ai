<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 1 Overview · fetched 2026-11-12 -->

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

