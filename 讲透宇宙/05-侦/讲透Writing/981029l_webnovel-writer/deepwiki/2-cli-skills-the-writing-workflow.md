<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 2 CLI Skills: The Writing Workflow · fetched 2026-11-12 -->

# CLI Skills: The Writing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/references/entity-management-spec.md
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md
- README.md

</details>



This page provides a high-level overview of the six core Claude Code slash-commands (Skills) that drive the Webnovel Writer ecosystem. These skills transform raw creative intent into a structured, long-form webnovel by chaining together specialized agents, data persistence layers, and quality assurance protocols.

The workflow follows a linear progression from project initialization to iterative chapter production, with built-in recovery and query capabilities to maintain consistency over millions of words.

## The Six Core Skills

The system architecture is built around six primary entry points within the Claude Code CLI [README.md:62-68](). These skills coordinate the interaction between the **Context Agent** (reading) and the **Data Agent** (writing) [README.md:70-74]().

### 1. `/webnovel-init`
Initializes a new project directory. It creates the necessary folder structure (正文, 大纲, 设定集), generates the foundational `.webnovel/state.json`, and initializes the SQLite `index.db` [README.md:119-120](), [.claude/skills/webnovel-query/references/system-data-flow.md:65]().

### 2. `/webnovel-plan`
Generates volume and chapter-level outlines. It enforces the **Strand Weave** pacing system and ensures **Cool-Point** density requirements are met before writing begins [.claude/skills/webnovel-plan/SKILL.md:15-24]().
*   **For details, see [webnovel-plan: Outline Generation](#2.1)**

### 3. `/webnovel-write`
The primary engine for chapter generation. It executes a multi-step pipeline: context assembly via Context Agent, drafting, multi-agent review, polishing, and data extraction via Data Agent [.claude/skills/webnovel-query/references/system-data-flow.md:87-115]().
*   **For details, see [webnovel-write: Chapter Generation Pipeline](#2.2)**

### 4. `/webnovel-review`
Invokes a five-dimensional parallel review system. It uses specialized checkers (High-point, Consistency, Pacing, OOC, Continuity) to grade chapters and identify critical issues [.claude/skills/webnovel-review/SKILL.md:76-85]().
*   **For details, see [webnovel-review: Quality Assurance Agents](#2.3)**

### 5. `/webnovel-query`
Provides RAG-based (Retrieval-Augmented Generation) semantic search across the entire project history. It allows the user or agents to query the `vectors.db` and `index.db` for specific plot points or entity details [README.md:144-145]().
*   **For details, see [webnovel-query & webnovel-resume](#2.4)**

### 6. `/webnovel-resume`
A disaster recovery skill that uses `workflow_state.json` to detect where a session was interrupted. it offers strategies like "Delete and Restart" to ensure no corrupted or "hallucinated" half-chapters enter the permanent record [.claude/skills/webnovel-resume/references/workflow-resume.md:24-47]().
*   **For details, see [webnovel-query & webnovel-resume](#2.4)**

---

## Workflow Data Flow: From Intent to Database

The following diagram bridges the **Natural Language Space** (User Commands) to the **Code Entity Space** (Scripts and Databases) by showing how data flows through the system during a typical writing cycle.

### Pipeline Data Interaction
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        U["User Command (/webnovel-write)"]
    end

    subgraph "Code Entity Space (Logic & Persistence)"
        CA["ContextAgent (Logic)"]
        DA["DataAgent (Logic)"]
        SM["StateManager (state.json)"]
        IM["IndexManager (index.db)"]
        RA["RAGAdapter (vectors.db)"]
        US["update_state.py (Script)"]
    end

    U --> CA
    CA -- "Reads Progress" --> SM
    CA -- "Queries Entities" --> IM
    CA -- "Retrieves Scenes" --> RA
    
    CA -- "Assembles ContextPack" --> Writer["Writer (LLM)"]
    Writer -- "Generates Markdown" --> DA
    
    DA -- "Extracts Entities" --> IM
    DA -- "Updates Protagonist" --> SM
    DA -- "Indexes Text" --> RA
    DA -- "Triggers Update" --> US
```
**Sources:** [README.md:58-84](), [.claude/skills/webnovel-query/references/system-data-flow.md:43-57](), [.claude/skills/webnovel-query/references/system-data-flow.md:87-115]()

---

## The Production Loop

Chapter production is an iterative loop where each chapter's output becomes the input for the next, mediated by the **Data Agent** to prevent memory bloat.

### Chapter Production Pipeline
| Phase | Action | Responsible Code Entity | Key Output |
| :--- | :--- | :--- | :--- |
| **Pre-Write** | Context Assembly | `Context Agent` | `Context Pack JSON` |
| **Drafting** | Content Generation | `Writer` (via `webnovel-write`) | `Chapter.md` (Raw) |
| **QA** | 5-D Parallel Review | `Quality Checker Agents` | `Review Report.md` |
| **Post-Write** | Data Extraction | `Data Agent` | `index.db` Updates |
| **Finalize** | State Sync & Backup | `update_state.py` & `Git` | `state.json` Update |

**Sources:** [README.md:164-236](), [.claude/skills/webnovel-query/references/system-data-flow.md:87-115]()

### Entity Life Cycle Diagram
This diagram illustrates how a character or item mentioned in text becomes a permanent code entity.

```mermaid
graph LR
    subgraph "Text Space"
        T["Chapter Markdown Text"]
    end

    subgraph "Extraction & Linking (Code)"
        DA["DataAgent"]
        EL["EntityLinker"]
        IM["IndexManager"]
    end

    subgraph "Persistence (Storage)"
        DB[("index.db: entities table")]
        AL[("index.db: aliases table")]
    end

    T --> DA
    DA -- "confidence > 0.8" --> EL
    EL -- "generate_entity_id()" --> IM
    IM --> DB
    IM --> AL
```
**Sources:** [.claude/references/entity-management-spec.md:102-132](), [.claude/references/entity-management-spec.md:202-230]()

---

## Inter-Skill Relationships

*   **/webnovel-plan** must be executed before **/webnovel-write** can function, as the `Context Agent` requires a chapter outline from the `大纲/` directory to build the context pack [README.md:34]().
*   **/webnovel-review** is automatically triggered at the end of a **/webnovel-write** session but can be called independently to audit historical chapters [.claude/skills/webnovel-review/SKILL.md:3]().
*   **/webnovel-resume** acts as a safety net for **/webnovel-write**, reading the `workflow_state.json` created by the writing process to recover from CLI crashes or API timeouts [.claude/skills/webnovel-resume/references/workflow-resume.md:27-30]().

**Sources:** [README.md:152-156](), [.claude/skills/webnovel-query/references/system-data-flow.md:87-115]()

---

