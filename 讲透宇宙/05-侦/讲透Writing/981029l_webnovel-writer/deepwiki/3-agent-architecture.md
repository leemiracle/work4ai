<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 3 Agent Architecture · fetched 2026-11-12 -->

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/context-agent.md
- .claude/agents/data-agent.md
- .claude/scripts/context_pack_builder.py
- .claude/scripts/data_modules/migrate_state_to_sqlite.py
- .claude/skills/webnovel-init/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/system-data-flow.md

</details>



The Webnovel Writer system is powered by a multi-agent architecture designed to separate the concerns of context preparation, creative generation, and data persistence. The system employs eight specialized agents: two primary coordinators (**Context Agent** and **Data Agent**) and six **Quality Checker Agents**.

This architecture follows a "Read-Write-Verify" cycle where the Context Agent prepares the environment, the LLM generates the prose, the Checker Agents verify the quality, and the Data Agent extracts and persists new information back into the [Data Layer & Persistence](#4).

## Dual-Agent Coordination Model

The system utilizes a dual-agent model to maintain a "Long-Term Memory" while keeping the working context window efficient. This is achieved by moving heavy data processing out of the main writing loop.

| Agent | Role | Primary Responsibility | Key Files |
| :--- | :--- | :--- | :--- |
| **Context Agent** | Context Engineer (Read) | Assembles the "Context Pack" JSON before writing. | [.claude/agents/context-agent.md:9-11]() |
| **Data Agent** | Data Engineer (Write) | Extracts entities and updates `index.db` after writing. | [.claude/agents/data-agent.md:9-11]() |

### System Data Flow (v5.1)

The following diagram illustrates how the agents bridge the gap between Natural Language (Outlines/Prose) and the Code Entity Space (SQLite/JSON).

**Diagram: Agent-Data Interaction Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Outline["大纲 (Outline Files)"]
        Prose["正文 (Chapter Prose)"]
    end

    subgraph "Agent Layer"
        CA["Context Agent"]
        Writer["LLM Writer"]
        DA["Data Agent"]
    end

    subgraph "Code Entity Space (Data Layer)"
        IDX[".webnovel/index.db"]
        STATE[".webnovel/state.json"]
        VEC[".webnovel/vectors.db"]
    end

    %% Flow
    Outline -->|Read| CA
    IDX -->|SQL Query| CA
    STATE -->|Read Snapshot| CA
    CA -->|Assemble ContextPack| Writer
    Writer -->|Generate| Prose
    Prose -->|Extract Entities| DA
    DA -->|upsert_entity| IDX
    DA -->|process_chapter| STATE
    DA -->|index-chapter| VEC
```
Sources: [.claude/skills/webnovel-query/references/system-data-flow.md:38-41](), [.claude/agents/context-agent.md:30-35](), [.claude/agents/data-agent.md:32-35]()

## Context Agent: Pre-Writing Context Assembly {#3.1}

The **Context Agent** is responsible for "On-Demand Recall." Instead of stuffing the entire project history into the prompt, it queries the `index.db` and `vectors.db` to build a chapter-specific context package.

*   **Core Logic**: It analyzes the current chapter outline to identify which characters, locations, and plot threads are relevant [.claude/agents/context-agent.md:102-107]().
*   **Tooling**: It uses the `ContextPackBuilder` class to execute SQL queries via `index_manager` and semantic searches via `rag_adapter` [.claude/scripts/context_pack_builder.py:56-58]().
*   **Optimization**: In v5.1, it prioritizes "Core" entities (Protagonist + Tier 1 characters) and loads others only if detected in the outline [.claude/agents/context-agent.md:13-17]().

For details, see [Context Agent: Pre-Writing Context Assembly](#3.1).

Sources: [.claude/agents/context-agent.md:7-17](), [.claude/scripts/context_pack_builder.py:88-102]()

## Data Agent: Post-Writing Data Extraction {#3.2}

The **Data Agent** acts as the system's "Sensory Processor." After a chapter is written, it parses the text to update the world state.

*   **Entity Resolution**: It identifies mentions of characters and maps them to unique IDs using an alias index (e.g., mapping "The Young Master" to `xiaoyan`) [.claude/agents/data-agent.md:148-153]().
*   **Incremental Writes**: It uses `upsert-entity` and `record-state-change` commands to update the SQLite `index.db`, ensuring `state.json` remains small (< 5KB) [.claude/agents/data-agent.md:157-172]().
*   **Scene Slicing**: It breaks chapters into scenes based on location or perspective shifts for RAG indexing [.claude/agents/data-agent.md:195-203]().

For details, see [Data Agent: Post-Writing Data Extraction](#3.2).

Sources: [.claude/agents/data-agent.md:13-17](), [.claude/agents/data-agent.md:115-139]()

## Quality Checker Agents {#3.3}

The system employs six specialized checkers that run in parallel during the `/webnovel-review` workflow. These agents do not modify the text; they provide a "Review Summary Table" with grades and critical issues.

| Agent | Focus Area |
| :--- | :--- |
| **Consistency Checker** | Verifies facts against the `Context Pack` and `index.db`. |
| **OOC Checker** | Ensures character dialogue and actions match their established traits. |
| **Continuity Checker** | Tracks physical movement and object locations across scenes. |
| **Anti-AI Detector** | Flags "AI-isms" like excessive metaphors or repetitive sentence structures. |
| **Dialogue Reality Enforcer** | Filters out modern slang in period dramas or "theatre-style" overacting. |
| **Metadata Extractor** | Validates that all technical requirements (word count, POV) are met. |

For details, see [Quality Checker Agents](#3.3).

Sources: [.claude/agents/data-agent.md:231-234](), [Wiki Table of Contents: 3.3]()

## Agent Tool Permissions

Agents interact with the codebase through a restricted set of tools defined in their manifests:

*   **Context Agent**: `Read`, `Grep`, `Bash` (to run `index_manager` queries) [.claude/agents/context-agent.md:4]().
*   **Data Agent**: `Read`, `Write` (to save chapter files), `Bash` (to run SQLite update scripts) [.claude/agents/data-agent.md:4]().
*   **Checkers**: Typically `Read` only, ensuring they cannot introduce hallucinations into the source text.

Sources: [.claude/agents/context-agent.md:4](), [.claude/agents/data-agent.md:4]()

---

