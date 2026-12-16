<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 12 Glossary · fetched 2026-11-12 -->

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