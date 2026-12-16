<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 1 Webnovel Writer: System Overview · fetched 2026-11-12 -->

# Webnovel Writer: System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/pacing-checker.md
- .claude/settings.local.json
- README.md

</details>



The **Webnovel Writer** is a professional-grade long-form webnovel creation system designed to scale up to **2 million words** while solving common AI limitations such as "forgetting" (context loss) and "hallucinations" (logic inconsistency) [README.md:1-8](). It leverages a dual-interface architecture, combining a high-productivity CLI via Claude Code with a visual Web UI for project management and world-building [README.md:121-156]().

## System Architecture

The system is built on a modular three-layer architecture: a **Skills** layer for user interaction, an **Agent** layer for intelligent processing, and a **Data Layer** for persistent storage [README.md:58-85]().

### High-Level Component Interaction

The following diagram illustrates how user commands flow through the system to manipulate the underlying data structures.

**System Workflow: From Command to Persistence**
```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["Claude Code CLI (/webnovel-*)"]
        WebUI["FastAPI + Vue Web UI"]
    end

    subgraph "Skill & Agent Logic"
        direction TB
        S_Write["/webnovel-write Skill"]
        S_Plan["/webnovel-plan Skill"]
        
        CA["Context Agent (ContextPackBuilder)"]
        DA["Data Agent (Entity Extraction)"]
        QC["Quality Checkers (5-Dimensional Review)"]
    end

    subgraph "Data Layer (v5.1 Hybrid Storage)"
        SJ["state.json (StateManager)"]
        IDB["index.db (SQLite IndexManager)"]
        VDB["vectors.db (RAG Adapter)"]
    end

    CLI --> S_Write
    CLI --> S_Plan
    WebUI --> S_Write
    
    S_Write --> CA
    CA --> SJ
    CA --> IDB
    CA --> VDB
    
    S_Write --> DA
    DA --> IDB
    DA --> VDB
    DA --> SJ
    
    S_Write --> QC
```
Sources: [README.md:58-85](), [README.md:164-177](), [README.md:209-221]()

## Dual-Interface Architecture

Webnovel Writer provides two primary ways to interact with the writing pipeline:

1.  **CLI (Claude Code Skills)**: Optimized for rapid, iterative writing. It uses six specialized slash-commands (e.g., `/webnovel-write`, `/webnovel-plan`) to execute complex multi-agent workflows directly within the terminal [README.md:62-68]().
2.  **Web UI (FastAPI + Vue 3)**: Provides a visual dashboard for project initialization, tree-based outline editing, entity relationship graphing, and semantic RAG searches [README.md:123-145]().

For details on setting up these interfaces, see **[Getting Started & Project Setup](#1.1)**.

## Core Philosophy: The Three Laws

To prevent AI hallucinations and maintain narrative integrity over hundreds of chapters, the system enforces the **Anti-Hallucination Three Laws** [README.md:30-37]():

| Law | Description | Implementation |
| :--- | :--- | :--- |
| **Outline as Law** | AI must follow the generated outline without unauthorized deviation. | `Context Agent` strictly injects chapter outlines into prompts. |
| **Setting as Physics** | World settings (power levels, geography) are immutable rules. | `Consistency Checker` validates text against the setting DB. |
| **Invention must be Identified** | Every new entity (character, item) must be indexed. | `Data Agent` extracts and disambiguates new entities automatically. |

For a deep dive into these principles and the storage architecture, see **[Core Concepts & Terminology](#1.2)**.

## Narrative Control: Strand Weave

The system manages pacing through the **Strand Weave** system, which balances three narrative threads [README.md:38-46]():
*   **Quest (Mainline)**: Conflict and progression (Target: 60%).
*   **Fire (Emotion)**: Character relationships and bonds (Target: 20%).
*   **Constellation (Worldview)**: Lore and faction expansion (Target: 20%).

The `pacing-checker` agent enforces "Red Lines," such as preventing more than 5 consecutive Quest chapters to avoid reader fatigue [.claude/agents/pacing-checker.md:89-94]().

## Code Entity Mapping

The following diagram bridges the conceptual agents to their specific implementations in the codebase.

**Agent to Code Mapping**
```mermaid
classDiagram
    class ContextAgent {
        +ContextPackBuilder builder
        +assemble_json()
        +evaluate_foreshadowing()
    }
    class DataAgent {
        +EntityLinker linker
        +extract_entities()
        +slice_scenes()
    }
    class QualityCheckers {
        +high-point-checker
        +pacing-checker
        +consistency-checker
        +ooc-checker
    }
    class Persistence {
        +StateManager state_json
        +IndexManager index_db
        +RAGAdapter vectors_db
    }

    ContextAgent ..> Persistence : reads
    DataAgent ..> Persistence : writes
    QualityCheckers ..> Persistence : validates
```
Sources: [README.md:164-238](), [.claude/agents/pacing-checker.md:72-85](), [README.md:79-83]()

## Child Sections

*   **[Getting Started & Project Setup](#1.1)**: Installation, `webnovel-init` skill, and project directory structure.
*   **[Core Concepts & Terminology](#1.2)**: Detailed explanation of the Three Laws, Strand Weave, and the hybrid storage model.

---
**Sources:**
* [README.md:1-266]()
* [.claude/agents/pacing-checker.md:1-217]()
* [.claude/settings.local.json:1-33]()

---

