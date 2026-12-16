# Page: Webnovel Writer: System Overview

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

# Page: Getting Started & Project Setup

# Getting Started & Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/archive_manager.py
- .claude/scripts/data_modules/tests/test_data_modules.py
- .claude/scripts/init_project.py
- .claude/scripts/requirements.txt
- .claude/scripts/status_reporter.py
- .claude/skills/webnovel-init/SKILL.md
- .claude/skills/webnovel-init/references/genre-tropes.md

</details>



This page details the installation, configuration, and initialization process for a new webnovel project using the Webnovel Writer system. It focuses on the `webnovel-init` skill, the underlying project structure, and the multi-mode initialization logic that establishes the "Truth" for a novel's lifecycle.

## Project Initialization Overview

The initialization process is handled by the `webnovel-init` skill [ .claude/skills/webnovel-init/SKILL.md:1-7](). This skill transforms a blank directory into a structured webnovel project by generating the necessary directory hierarchy, configuration files, and the core `state.json` file which acts as the runtime source of truth [ .claude/scripts/init_project.py:3-14]().

### Initialization Modes

The system supports three distinct initialization modes, allowing authors to choose the depth of AI-assisted world-building during the setup phase [ .claude/skills/webnovel-init/SKILL.md:59-66]():

| Mode | Duration | Scope |
| :--- | :--- | :--- |
| **Quick** | ~5 mins | Basic project metadata (Title, Genre, Protagonist Name). |
| **Standard** | 15-20 mins | Quick + Golden Finger design and core selling point definition. |
| **Deep** | 30-45 mins | Standard + Market positioning, creative evaluation, and deep character archetypes. |

## The `webnovel-init` Workflow

The initialization follows a strict 9-step pipeline to ensure all data modules are correctly seeded.

### 1. Reference Loading & Context Preparation
The skill first loads genre-specific tropes and the system data flow specification to prime the LLM's understanding of Chinese webnovel structures [ .claude/skills/webnovel-init/SKILL.md:29-39](). It references `genre-tropes.md` which contains templates for genres like *Xuanhuan* (Cultivation), *Urban Ability*, and *Dog-blood Romance* [ .claude/skills/webnovel-init/references/genre-tropes.md:12-64]().

### 2. Genre Selection & Template Injection
Upon the user selecting a genre (e.g., 修仙/Cultivation), the system injects a specific markdown template from `${CLAUDE_PLUGIN_ROOT}/templates/genres/` [ .claude/skills/webnovel-init/SKILL.md:77-94](). This ensures the generated world-building files adhere to genre-specific logic (e.g., power levels for Cultivation vs. office politics for Urban).

### 3. Data Collection (Standard/Deep)
For non-quick modes, the system uses `AskUserQuestion` to gather details on:
*   **Golden Finger (Cheats):** Type (System, Rebirth, Old Man in Ring), cost/limitation, and growth curve [ .claude/skills/webnovel-init/SKILL.md:118-124]().
*   **Creative Depth:** Inspiration combinations (A+B+C) and market positioning [ .claude/skills/webnovel-init/SKILL.md:138-144]().

### 4. File Generation
The process culminates in the execution of `init_project.py` [ .claude/scripts/init_project.py:205-224](). This script is the "sole authorized entry point" for file generation [ .claude/scripts/init_project.py:12-13]().

**Project Initialization Data Flow**

```mermaid
graph TD
    User["User (/webnovel-init)"] --> Skill["webnovel-init Skill"]
    Skill --> Tropes["Load genre-tropes.md"]
    Skill --> Templates["Load Genre Template (.md)"]
    Skill --> Collect["AskUserQuestion (Metadata)"]
    Collect --> Script["init_project.py"]
    
    subgraph "Filesystem Generation"
        Script --> State["state.json (v5.1 Schema)"]
        Script --> Dirs["Directory Structure"]
        Script --> Settings["Setting Files (.md)"]
        Script --> Outline["Master Outline (.md)"]
    end

    State --> SQLite["index.db (Initial Seed)"]
```
Sources: [ .claude/skills/webnovel-init/SKILL.md:9-25](), [ .claude/scripts/init_project.py:1-14]()

## Directory Structure

A successfully initialized project follows a standardized structure designed for multi-agent access and long-term maintenance.

| Path | Purpose |
| :--- | :--- |
| `.webnovel/state.json` | The core runtime state (Progress, Protagonist status, Strand tracker) [ .claude/scripts/init_project.py:160](). |
| `.webnovel/archive/` | Storage for inactive entities and old review reports to prevent `state.json` bloat [ .claude/scripts/archive_manager.py:75](). |
| `设定集/` (Setting Sets) | Markdown files for Worldview, Power Systems, and Character Cards [ .claude/scripts/init_project.py:161-164](). |
| `大纲/` (Outlines) | The Master Outline (`总纲.md`) and subsequent volume/chapter plans [ .claude/scripts/init_project.py:165](). |
| `正文/` (Main Text) | Organized by volumes (e.g., `正文/第1卷/`) containing chapter `.md` files [ .claude/scripts/init_project.py:242](). |
| `审查报告/` (Review Reports) | Output from the `/webnovel-review` skill [ .claude/scripts/init_project.py:243](). |

Sources: [ .claude/scripts/init_project.py:229-244](), [ .claude/scripts/archive_manager.py:7-17]()

## State Initialization (`state.json`)

The `state.json` file is initialized with the **v5.1 Hybrid Storage Architecture**. In this version, heavy entity data is moved to `index.db`, while `state.json` remains a lean (<5KB) file for high-frequency runtime tracking [ .claude/scripts/init_project.py:53-59]().

### Key State Schema Components
*   **`project_info`**: Metadata including title and genre [ .claude/scripts/init_project.py:65]().
*   **`progress`**: Tracks `current_chapter`, `total_words`, and planned volumes [ .claude/scripts/init_project.py:96-101]().
*   **`protagonist_state`**: Synchronized status of the main character (Realm, Location, Golden Finger status) [ .claude/scripts/init_project.py:104-109]().
*   **`strand_tracker`**: Pacing state for the "Strand Weave" system (Quest/Fire/Constellation) [ .claude/scripts/init_project.py:82-91]().

**Entity Mapping: Code to State**

```mermaid
classDiagram
    class StateManager {
        +state_file: Path
        +load_state()
        +save_state()
        +update_progress(chapter, words)
    }
    class StateJSON {
        +project_info: dict
        +progress: dict
        +protagonist_state: dict
        +strand_tracker: dict
        +plot_threads: dict
    }
    class InitScript {
        +init_project()
        +_ensure_state_schema()
    }
    
    InitScript ..> StateJSON : "Generates initial"
    StateManager ..> StateJSON : "Manages at runtime"
```
Sources: [ .claude/scripts/init_project.py:52-113](), [ .claude/scripts/data_modules/tests/test_data_modules.py:110-128]()

## System Constraints (The Three Laws)

Upon completion, the initialization skill enforces the **Three Laws of Webnovel Writing**, which are presented to the user as the project's operational guidelines [ .claude/skills/webnovel-init/SKILL.md:175-179]():

1.  **Outline as Law (大纲即法律):** Agents must follow the generated outline and are forbidden from unauthorized plot deviations.
2.  **Setting as Physics (设定即物理):** All generation must comply with the established worldview and power systems.
3.  **Discovery via Extraction (发明需识别):** Any new entities created during writing must be automatically extracted by the `Data Agent` and logged into the `index.db`.

## Post-Initialization Verification

The final step involves verifying the file integrity and performing an initial Git commit to establish a baseline [ .claude/skills/webnovel-init/SKILL.md:167-173]().

```bash
# Manual verification of core files
ls -la .webnovel/state.json
ls -la 设定集/*.md
# Check for SQLite index
ls -la .webnovel/index.db
```

Sources: [ .claude/skills/webnovel-init/SKILL.md:169-172](), [ .claude/scripts/init_project.py:53-59]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/data-agent.md
- .claude/references/entity-management-spec.md
- .claude/scripts/context_pack_builder.py
- .claude/skills/webnovel-init/references/system-data-flow.md
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md
- README.md

</details>



This page explains the foundational design principles that govern the entire Webnovel Writer system. Understanding these concepts is crucial before diving into the specifics of individual subsystems, as they inform the architecture, data flow, and agent behaviors throughout the codebase. We will cover 'Outline as Law', 'Setting as Physics', the Three Laws, the Dual-Agent model, and the v5.1 hybrid storage architecture.

## The Three Laws of Anti-Hallucination

The Webnovel Writer system is built upon three core principles designed to combat AI hallucination and maintain narrative consistency over long-form webnovel generation. These laws dictate how information is managed and enforced across the system.

| Law                  | Description                  | Enforcement Mechanism                               |
| :------------------- | :--------------------------- | :-------------------------------------------------- |
| **Outline as Law**   | The generated content must strictly adhere to the provided outline. | `Context Agent` [README.md:32]() forcibly loads chapter outlines into the writing context. |
| **Setting as Physics** | All generated content must respect established world settings and character attributes. | The `Consistency Checker` [README.md:33]() agent performs real-time validation against the `index.db` and `state.json`. |
| **Invention Must Be Identified** | Any new entity (character, item, location, etc.) introduced must be explicitly recognized and stored. | The `Data Agent` [README.md:34]() automatically extracts and disambiguates new entities from the generated text. |

Sources:
- [README.md:30-37]()

## Strand Weave Pacing System

The Strand Weave system is a tri-linear narrative pacing model designed to ensure dynamic and engaging storytelling by balancing three distinct narrative "strands." It prevents monotony and ensures a consistent flow of different story elements.

| Strand            | Meaning           | Ideal Proportion | Description                                  |
| :---------------- | :---------------- | :--------------- | :------------------------------------------- |
| **Quest**         | Main Plot         | 60%              | Drives the core conflict and protagonist's journey. |
| **Fire**          | Emotional/Relationship | 20%              | Develops character relationships (romance, friendship, mentorship). |
| **Constellation** | World-building/Lore | 20%              | Expands the world, introduces new factions, locations, or lore. |

The system enforces "rhythm red lines" to prevent any single strand from dominating for too long or disappearing entirely:
- A `Quest` strand should not run for more than 5 consecutive chapters.
- A `Fire` strand must appear at least once every 10 chapters.
- A `Constellation` strand must appear at least once every 15 chapters.
- Each chapter should ideally contain at least 2 different strands.

The `strand_tracker` in `state.json` [webnovel-plan/references/strand-weave-pattern.md:28-39]() is used to monitor and enforce these rules. The `Pacing Checker` agent [README.md:246]() is responsible for validating the distribution ratios during the review phase.

Sources:
- [README.md:38-53]()
- [webnovel-plan/references/strand-weave-pattern.md:12-26]()
- [webnovel-plan/references/strand-weave-pattern.md:28-39]()
- [webnovel-plan/SKILL.md:45-51]()
- [webnovel-review/SKILL.md:83]()

## Dual-Agent Architecture (v5.1)

The system employs a dual-agent architecture, consisting of a `Context Agent` and a `Data Agent`, which operate in a read-write cycle to manage narrative state and ensure consistency. This design was introduced in v5.1 to address the issue of `state.json` bloat in previous versions.

### Context Agent (Read)

The `Context Agent` is responsible for assembling a comprehensive "context pack" for the AI writer before chapter generation. It acts as an information retrieval specialist, gathering all necessary background data.

**Responsibilities**: Prepares precise context for writing [README.md:165]().

**Workflow**:
1. Reads the current chapter's outline to determine required information [README.md:168]().
2. Retrieves a snapshot of the protagonist's current state from `state.json` [README.md:169]().
3. Queries `index.db` (v5.1 schema) for relevant entities and aliases [README.md:170]().
4. Performs RAG (Retrieval Augmented Generation) semantic search for historical scenes [README.md:171]().
5. Searches the `设定集` (settings collection) for relevant world settings [README.md:172]().
6. Evaluates the urgency of foreshadowing elements [README.md:173]().
7. Assembles the final context pack as a JSON object [README.md:174]().

**Output Structure (Context Pack JSON)**:
The `ContextPackBuilder` class [context_pack_builder.py:56]() is responsible for constructing this output.

```json
{
  "core": {
    "chapter_outline": "本章大纲",
    "protagonist_snapshot": {...},
    "recent_summaries": [...]
  },
  "scene": {
    "location_context": {...},
    "appearing_characters": [...],
    "urgent_foreshadowing": [...]
  },
  "global": {
    "worldview_skeleton": "...",
    "power_system_skeleton": "...",
    "style_contract_ref": "..."
  },
  "rag": [...],
  "alerts": {
    "disambiguation_warnings": [...],
    "disambiguation_pending": [...]
  }
}
```
[README.md:177-202]()

Sources:
- [README.md:163-202]()
- [webnovel-query/references/system-data-flow.md:46-49]()
- [context_pack_builder.py:56]()

### Data Agent (Write)

The `Data Agent` is responsible for extracting structured information from the generated chapter text and updating the system's data layer. It ensures that all new entities, state changes, and relationships are properly recorded.

**Responsibilities**: Semantically extracts entities from the main text and synchronizes state [README.md:208]().

**Workflow**:
1. **Entity Extraction**: Identifies characters, locations, items, techniques, and factions [README.md:211]().
2. **Entity Disambiguation**:
   - High confidence (>0.8): Automatically adopted.
   - Medium confidence (0.5-0.8): Adopted but a warning is recorded.
   - Low confidence (<0.5): Tagged for manual confirmation [README.md:212-217]().
3. **Write to Storage**: Updates `index.db` (entities, aliases, state_changes) [README.md:218]().
4. **Scene Slicing**: Divides the chapter into logical scenes based on location, time, or perspective changes [README.md:219]().
5. **Vector Embedding**: Stores scene summaries in the vector database for RAG [README.md:220]().

**Output Format**:

```json
{
  "entities_extracted": [
    {"id": "xiaoyan", "type": "角色", "mentions": ["萧炎", "他"], "confidence": 0.95}
  ],
  "entities_new": [
    {"suggested_id": "hongyi_girl", "name": "红衣女子", "type": "角色", "tier": "装饰"}
  ],
  "state_changes": [
    {"entity_id": "xiaoyan", "field": "realm", "old": "斗者", "new": "斗师", "reason": "突破"}
  ],
  "relationships_new": [
    {"from": "xiaoyan", "to": "hongyi_girl", "type": "相识", "description": "初次见面"}
  ],
  "scenes_chunked": 4,
  "uncertain": [
    {"mention": "那位前辈", "candidates": [{"type": "角色", "id": "yaolao"}, {"type": "角色", "id": "elder_zhang"}], "confidence": 0.6}
  ],
  "warnings": []
}
```
[README.md:223-237]()

The `data-agent` skill [data-agent.md:1-6]() is responsible for executing this workflow. It uses Python scripts from `data_modules/index_manager.py` [data-agent.md:71-81]() and `data_modules/state_manager.py` [data-agent.md:181-183]() for database interactions.

Sources:
- [README.md:206-237]()
- [data-agent.md:1-6]()
- [data-agent.md:71-81]()
- [data-agent.md:181-183]()
- [webnovel-query/references/system-data-flow.md:52-55]()

### Dual-Agent Interaction Diagram

The following diagram illustrates the interaction between the `Context Agent` and `Data Agent` within the v5.1 architecture.

```mermaid
graph TD
    subgraph "Webnovel Writer System"
        A[User Request: /webnovel-write Chapter N] --> B(Context Agent: "context-agent")
        B -- "Context Pack JSON" --> C(AI Writer: "webnovel-write")
        C -- "Raw Chapter Text (Markdown)" --> D(Review Agents: "webnovel-review")
        D -- "Reviewed Chapter Text" --> E(Data Agent: "data-agent")
        E -- "Updated Data" --> F(Data Layer)
        F -- "Query Data" --> B
    end

    subgraph "Data Layer (v5.1 Hybrid Storage)"
        F --> G[state.json: "progress", "protagonist_state", "strand_tracker"]
        F --> H[index.db: "entities", "aliases", "state_changes", "relationships", "chapters", "scenes"]
        F --> I[vectors.db: "scene_embeddings"]
        H -- "Entity Data" --> B
        I -- "RAG Results" --> B
        G -- "State Snapshot" --> B
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ddf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#eee,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Dual-Agent Architecture and Data Flow
Sources:
- [README.md:56-84]()
- [README.md:163-237]()
- [webnovel-query/references/system-data-flow.md:44-57]()

## v5.1 Hybrid Storage Architecture

The v5.1 architecture introduces a hybrid storage model to overcome the limitations of previous versions, particularly the `state.json` file's tendency to grow excessively large, leading to performance issues and increased token usage for LLMs. The core change is the migration of detailed entity and relationship data from `state.json` to a SQLite database (`index.db`).

### Data Distribution

| Data Type                | v5.0 Storage Location | v5.1 Storage Location          | Description                                  |
| :----------------------- | :-------------------- | :----------------------------- | :------------------------------------------- |
| `entities_v3`            | `state.json`          | **`index.db`** (`entities` table) | Detailed entity information.                 |
| `alias_index`            | `state.json`          | **`index.db`** (`aliases` table) | Mapping of aliases to entity IDs.            |
| `state_changes`          | `state.json`          | **`index.db`** (`state_changes` table) | Historical record of entity attribute changes. |
| `structured_relationships` | `state.json`          | **`index.db`** (`relationships` table) | Relationships between entities.              |
| `progress`               | `state.json`          | `state.json` (retained)        | Current chapter, word count, volume.         |
| `protagonist_state`      | `state.json`          | `state.json` (retained)        | Snapshot of the protagonist's current status. |
| `strand_tracker`         | `state.json`          | `state.json` (retained)        | Tracks narrative pacing.                     |
| `disambiguation_*`       | `state.json`          | `state.json` (retained)        | Warnings and pending items for disambiguation. |

The `state.json` file is now significantly streamlined, typically remaining under 5KB, and primarily holds high-level progress, protagonist state, and workflow-related metadata.

Sources:
- [webnovel-query/references/system-data-flow.md:28-42]()
- [webnovel-query/references/system-data-flow.md:149]()
- [references/entity-management-spec.md:9-15]()
- [references/entity-management-spec.md:23-36]()

### `index.db` Schema

The `index.db` SQLite database is the central repository for all detailed entity, relationship, and chapter/scene metadata.

```sql
-- 实体表
CREATE TABLE entities (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,  -- 角色/地点/物品/势力/招式
    canonical_name TEXT NOT NULL,
    tier TEXT DEFAULT '装饰',  -- 核心/重要/次要/装饰
    desc TEXT,
    current_json TEXT,  -- JSON 格式的当前状态
    first_appearance INTEGER,
    last_appearance INTEGER,
    is_protagonist INTEGER DEFAULT 0,
    created_at TEXT,
    updated_at TEXT
);

-- 别名表 (一对多)
CREATE TABLE aliases (
    alias TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    PRIMARY KEY (alias, entity_id, entity_type)
);

-- 状态变化表
CREATE TABLE state_changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id TEXT NOT NULL,
    field TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    reason TEXT,
    chapter INTEGER,
    created_at TEXT
);

-- 关系表
CREATE TABLE relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_entity TEXT NOT NULL,
    to_entity TEXT NOT NULL,
    type TEXT NOT NULL,
    description TEXT,
    chapter INTEGER,
    created_at TEXT,
    UNIQUE(from_entity, to_entity, type)
);

-- Additional tables (chapters, scenes, appearances) are also part of index.db
```
[references/entity-management-spec.md:41-85]()
[webnovel-query/references/system-data-flow.md:154-202]()

The `IndexManager` class (e.g., `data_modules.index_manager`) provides the API for interacting with `index.db`, including `get-core-entities` [data-agent.md:71](), `get-aliases` [data-agent.md:74](), `upsert-entity` [data-agent.md:161](), and `record-state-change` [data-agent.md:167]().

Sources:
- [references/entity-management-spec.md:41-85]()
- [webnovel-query/references/system-data-flow.md:154-202]()
- [data-agent.md:71-81]()
- [data-agent.md:161-171]()

### `vectors.db`

The `vectors.db` is a SQLite database used to store vector embeddings of scene summaries. It is a crucial component of the RAG (Retrieval Augmented Generation) system, enabling semantic search for relevant historical content. The `rag_adapter` module (`data_modules.rag_adapter`) handles the indexing and retrieval operations, including calling external embedding APIs.

Sources:
- [webnovel-query/references/system-data-flow.md:23]()
- [data-agent.md:217-220]()

### Hybrid Storage Architecture Diagram

```mermaid
graph TD
    subgraph "Project Root"
        A[正文/ (Chapter Files)]
        B[大纲/ (Outline Files)]
        C[设定集/ (Setting Files)]
        D[.webnovel/]
    end

    subgraph ".webnovel/ Directory"
        D --> D1[state.json: "progress", "protagonist_state", "strand_tracker", "disambiguation_*"]
        D --> D2[index.db: "entities", "aliases", "state_changes", "relationships", "chapters", "scenes", "appearances"]
        D --> D3[vectors.db: "scene_embeddings"]
        D --> D4[workflow_state.json: "workflow_breakpoints"]
        D --> D5[archive/: "archived_data"]
    end

    subgraph "Data Flow"
        A -- "Chapter Content" --> DA(Data Agent)
        DA -- "Extract Entities, State Changes" --> D2
        DA -- "Update Progress, Protagonist State" --> D1
        DA -- "Scene Summaries" --> D3
        CA(Context Agent) -- "Query Entities, Aliases" --> D2
        CA -- "Query Protagonist State, Progress" --> D1
        CA -- "Retrieve Relevant Scenes" --> D3
        CA -- "Chapter Outline" --> B
        CA -- "World Settings" --> C
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#eee,stroke:#333,stroke-width:2px
    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style D2 fill:#f9f,stroke:#333,stroke-width:2px
    style D3 fill:#f9f,stroke:#333,stroke-width:2px
    style D4 fill:#f9f,stroke:#333,stroke-width:2px
    style D5 fill:#f9f,stroke:#333,stroke-width:2px
    style DA fill:#bbf,stroke:#333,stroke-width:2px
    style CA fill:#bbf,stroke:#333,stroke-width:2px
```
Title: v5.1 Hybrid Storage Architecture
Sources:
- [webnovel-query/references/system-data-flow.md:16-26]()
- [webnovel-query/references/system-data-flow.md:119-147]()
- [webnovel-query/references/system-data-flow.md:151-202]()
- [references/entity-management-spec.md:23-36]()
- [data-agent.md:31-36]()
- [context_pack_builder.py:69-73]()

---

# Page: CLI Skills: The Writing Workflow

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

# Page: webnovel-plan: Outline Generation

# webnovel-plan: Outline Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/references/entity-management-spec.md
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/cool-points-guide.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md
- .claude/skills/webnovel-review/references/strand-weave-pattern.md

</details>



The `/webnovel-plan` skill is the architectural engine of the Webnovel Writer system. It transforms high-level story concepts into actionable, chapter-by-chapter blueprints. Unlike traditional outlining, this skill enforces strict narrative pacing through the **Strand Weave** system and ensures reader engagement by calculating **Cool-Point** density at the planning stage.

## 1. Skill Workflow and Data Flow

The planning process is a multi-step pipeline that moves from loading global constraints to generating a structured Markdown volume outline. It interacts with the project's state to ensure continuity with existing chapters.

### Workflow Diagram: Concept to Outline
The following diagram illustrates how the `webnovel-plan` skill (defined in [.claude/skills/webnovel-plan/SKILL.md]()) orchestrates data retrieval and processing.

**Outline Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Input: Theme/Conflict"]
        GenreRef["Genre Tropes & Patterns"]
        CoolRef["Cool-Point Methodology"]
    end

    subgraph "Code Entity Space"
        Skill[".claude/skills/webnovel-plan/SKILL.md"]
        StateMgr["state.json (Progress/Strand Tracker)"]
        UpdateScript["scripts/update_state.py"]
        OutputDoc["大纲/第N卷-详细大纲.md"]
    end

    UserReq --> Skill
    Skill -->|Step 1-3: Load| GenreRef
    Skill -->|Step 1-3: Load| CoolRef
    StateMgr -->|Step 4: Context| Skill
    Skill -->|Step 7: Generate| OutputDoc
    Skill -->|Step 9: Persist| UpdateScript
    UpdateScript -->|Atomic Write| StateMgr
```
**Sources:** [.claude/skills/webnovel-plan/SKILL.md:9-24](), [.claude/skills/webnovel-plan/SKILL.md:149-156](), [.claude/skills/webnovel-query/references/system-data-flow.md:61-70]()

## 2. Strand Weave Pacing Pattern

The system uses a tri-linear narrative balancing system called **Strand Weave** to prevent pacing fatigue. Every chapter in the outline must be assigned to one of three "Strands," each with specific frequency constraints.

### Strand Definitions and Constraints
| Strand | Target Ratio | Definition | Constraint |
| :--- | :--- | :--- | :--- |
| **Quest** | 55-65% | Core tasks, combat, leveling up, revenge. | Max 5 consecutive chapters. |
| **Fire** | 20-30% | Emotional development (romance, friendship). | Must appear at least once every 10 chapters. |
| **Constellation** | 10-20% | World-building, lore, hidden factions. | Must appear at least once every 15 chapters. |

### Strand Tracking Logic
The `strand_tracker` object in `state.json` maintains the historical distribution to guide the planner's next decisions.

**Strand State Transition**
```mermaid
stateDiagram-v2
    [*] --> Quest: Chapter 1-5
    Quest --> Fire: chapters_since_switch >= 5
    Quest --> Constellation: chapters_since_switch >= 5
    Fire --> Quest: Emotional Beat Resolved
    Constellation --> Quest: Lore Revealed
    Fire --> Constellation: Transition
```
**Sources:** [.claude/skills/webnovel-plan/references/strand-weave-pattern.md:12-27](), [.claude/skills/webnovel-plan/SKILL.md:40-50]()

## 3. Cool-Point Engineering Framework

Cool-Points (爽点) are structured as engineering requirements rather than abstract concepts. The planner embeds these into the outline using the **30/40/30 Formula**.

### The 30/40/30 Structure
1.  **Setup (30%)**: Establishing expectations and information gaps.
2.  **Delivery (40%)**: The trigger event and emotional peak.
3.  **Twist (30%)**: A "fake ending" followed by a secondary revelation or reward.

### Density Requirements
The planner validates the outline against the following density standards:
*   **Per Chapter**: $\ge 1$ Small Cool-Point (Single mode, e.g., Face-slapping).
*   **Every 5 Chapters**: $\ge 1$ Combined Cool-Point (2+ modes, e.g., Hidden identity + Overpowering reversal).
*   **Every 10-15 Chapters**: $\ge 1$ Milestone Cool-Point (Significant status change for the protagonist).

**Sources:** [.claude/skills/webnovel-plan/references/cool-points-guide.md:52-68](), [.claude/skills/webnovel-plan/references/cool-points-guide.md:92-106]()

## 4. Implementation Details

### Chapter Outline Schema
When generating the detailed outline file in `大纲/第{volume_id}卷-详细大纲.md`, the AI follows a specific schema to ensure the `webnovel-write` skill has sufficient context.

| Field | Purpose |
| :--- | :--- |
| **Goal** | The narrative purpose of the chapter. |
| **Cool-Point** | Specific mode (e.g., "Pig eating Tiger") and content. |
| **Strand** | Quest, Fire, or Constellation classification. |
| **Entities** | New characters, items, or locations to be registered in `index.db`. |
| **Foreshadowing** | Specific plot seeds to be planted or harvested. |

### State Synchronization
After the outline is generated, the system calls `scripts/update_state.py` to synchronize the project's progress. This prevents the planner from re-generating the same volume and ensures the `Context Agent` knows which chapters are ready for writing.

**Sources:** [.claude/skills/webnovel-plan/SKILL.md:112-118](), [.claude/skills/webnovel-plan/SKILL.md:151-155](), [.claude/skills/webnovel-query/references/system-data-flow.md:119-147]()

---

# Page: webnovel-write: Chapter Generation Pipeline

# webnovel-write: Chapter Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-write/SKILL.md
- .claude/skills/webnovel-write/prompts/polish.md
- .claude/skills/webnovel-write/prompts/review.md
- .claude/skills/webnovel-write/prompts/writer.md
- .claude/skills/webnovel-write/references/core-constraints.md
- .claude/skills/webnovel-write/references/polish-guide.md

</details>



The `webnovel-write` skill implements a high-rigidity, six-step production pipeline designed to generate high-quality webnovel chapters (3000-5000 words) while strictly adhering to established project outlines and world-building settings. It utilizes a dual-agent architecture where a **Context Agent** prepares the environment and a **Data Agent** persists the results, mediated by a multi-agent review and polish phase.

## Pipeline Overview

The pipeline follows a sequential workflow defined in the skill's core logic. Each step must be validated before proceeding to the next to ensure narrative consistency and stylistic integrity.

### Workflow Diagram: Code to Process Mapping

The following diagram illustrates how CLI commands and internal agents interact with the project's data structures during the generation process.

**Chapter Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["/webnovel-write command"]
        Draft["Chapter Draft (.md)"]
        Review["Review Reports (7 Agents)"]
        Final["Polished Chapter"]
    end

    subgraph "Code Entity Space"
        Skill[".claude/skills/webnovel-write/SKILL.md"]
        ContextAgent["ContextAgent (subagent)"]
        Writer["LLM (Writer Prompt)"]
        Checkers["7x Checker Agents"]
        DataAgent["DataAgent (subagent)"]
        State["state.json"]
        DB["index.db (SQLite)"]
    end

    User --> Skill
    Skill -->|"Step 1"| ContextAgent
    ContextAgent -->|"Reads"| State
    ContextAgent -->|"Queries"| DB
    ContextAgent -->|"Output"| ContextPack["Context Pack JSON"]

    ContextPack -->|"Step 2"| Writer
    Writer -->|"Generates"| Draft

    Draft -->|"Step 3"| Checkers
    Checkers -->|"Parallel Review"| Review

    Review -->|"Step 4"| Polish["Polish Logic"]
    Polish --> Final

    Final -->|"Step 5"| DataAgent
    DataAgent -->|"Updates"| State
    DataAgent -->|"Writes"| DB

    Final -->|"Step 6"| Git["Git Version Control"]
```
Sources: [.claude/skills/webnovel-write/SKILL.md:1-21](), [.claude/skills/webnovel-write/SKILL.md:30-60]()

---

## The Six Steps of Generation

### 1. Context Preparation
The `context-agent` is invoked to assemble a "Context Pack JSON". This package synchronizes the current state of the world with the specific requirements of the chapter outline.
*   **Entity Resolution**: Queries `index.db` for relevant characters and locations [.claude/skills/webnovel-write/SKILL.md:47]().
*   **State Snapshot**: Extracts the `protagonist_state` from `state.json` [.claude/skills/webnovel-write/SKILL.md:46]().
*   **Semantic RAG**: Retrieves related plot points and foreshadowing via `data_modules.rag_adapter` [.claude/skills/webnovel-write/SKILL.md:48]().

### 2. Generation (The "Outline as Law" Phase)
The writer generates pure text without XML tags, governed by three core constraints:
*   **Outline as Law**: 100% execution of the chapter outline [.claude/skills/webnovel-write/references/core-constraints.md:17]().
*   **Setting as Physics**: Character power levels must not exceed the limits defined in the context pack [.claude/skills/webnovel-write/references/core-constraints.md:18]().
*   **Genre Anchoring**: Mandatory loading of genre-specific prompts (e.g., `xuanhuan`, `rules-mystery`) to prevent "style drift" [.claude/skills/webnovel-write/SKILL.md:91-103]().

### 3. Multi-Agent Review
Seven specialized agents perform a parallel audit of the draft. A summary table is generated, and "Critical" issues gate the transition to the polish phase.
*   **Checkers**: `high-point-checker`, `consistency-checker`, `pacing-checker`, `ooc-checker`, `continuity-checker`, `anti-ai-detector`, and `dialogue-reality-enforcer` [.claude/skills/webnovel-write/SKILL.md:124-132]().

### 4. Polish & Anti-AI Detection
The system applies a `polish-guide.md` to fix issues identified in Step 3. A key component is the **Anti-AI Detection Engine**, which uses `grep` patterns to identify and eliminate "AI-isms" like "In conclusion," "Firstly/Secondly," or overly academic conjunctions [.claude/skills/webnovel-write/SKILL.md:196-207]().
*   **Naturalization**: Adjusts sentence length ratios and adds "imperfections" (pause words, oral expressions) based on the genre [.claude/skills/webnovel-write/references/polish-guide.md:119-155]().

### 5. Data Extraction
The `Data Agent` processes the finalized text to perform incremental updates to the project databases.
*   **Entity Extraction**: Identifies new characters or items and writes them to `index.db` [.claude/skills/webnovel-write/SKILL.md:108]().
*   **State Update**: Synchronizes changes to the protagonist's status in `state.json`.

### 6. Version Control
The chapter is committed to Git to provide a recovery point and maintain a history of the manuscript [.claude/skills/webnovel-write/SKILL.md:20]().

---

## Core Constraints & Genre Systems

The pipeline relies on a hierarchical prompt system where specific genre rules override general writing guidelines.

| Constraint Type | File Reference | Purpose |
| :--- | :--- | :--- |
| **Global Bottom Line** | `prompts/writer.md` | Universal rules for pacing, word counts (3200-3800), and chapter hooks [.claude/skills/webnovel-write/prompts/writer.md:14-23](). |
| **Genre Specifics** | `prompts/genres/{genre}/writer.md` | Tone, vocabulary constraints, and power system logic [.claude/skills/webnovel-write/SKILL.md:95](). |
| **Physical Laws** | `references/core-constraints.md` | Hard limits on character progression and time-line logic (e.g., healing/pregnancy durations) [.claude/skills/webnovel-write/references/core-constraints.md:61-81](). |

### Genre-Specific Writer Prompts
The system supports multiple genres, each with distinct "Substyle" modifiers. For details on how these are loaded and managed, see **[Genre Prompts & Substyle System](#2.2.1)**.

### Writing Reference Guides
Auxiliary guides are injected into the LLM context based on chapter content (e.g., combat scenes, emotional dialogue). For a full list of these references, see **[Writing Reference Guides](#2.2.2)**.

**Sources:**
- [.claude/skills/webnovel-write/SKILL.md:1-210]()
- [.claude/skills/webnovel-write/references/core-constraints.md:1-89]()
- [.claude/skills/webnovel-write/references/polish-guide.md:1-165]()
- [.claude/skills/webnovel-write/prompts/writer.md:1-84]()

---

# Page: Genre Prompts & Substyle System

# Genre Prompts & Substyle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-write/prompts/genres/dark/writer.md
- .claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md
- .claude/skills/webnovel-write/prompts/genres/period-drama/writer.md
- .claude/skills/webnovel-write/prompts/genres/realistic/writer.md
- .claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md
- .claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md
- .claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md
- backend/services/project_prompt_store.py

</details>



The **Genre Prompts & Substyle System** is a core component of the `webnovel-write` pipeline. It ensures that the LLM adopts the specific narrative voice, pacing, and thematic constraints of a chosen genre (e.g., Xuanhuan, Rules-Mystery, Dog-blood Romance). The system uses a snapshot mechanism to lock these prompts into a project-specific directory, preventing global updates from unexpectedly changing the writing style of an ongoing novel.

## 1. System Architecture & Data Flow

The system bridges high-level genre definitions in `genre_catalog.py` with low-level Markdown prompt templates. When a project is initialized or a chapter is written, the system resolves the genre "bucket" and substyle to inject the correct writing protocol.

### 2.1.1 Logical to Physical Mapping
The following diagram illustrates how natural language genre selections are mapped to specific code entities and file paths.

**Diagram: Genre Resolution and Injection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User Genre Selection (e.g. '凡人流')"]
    end

    subgraph "Code Entity Space (Logic)"
        Catalog["genre_catalog.py"]
        Store["ProjectPromptStore (project_prompt_store.py)"]
        CanonicalID["canonical_substyle_id()"]
        BucketID["get_genre_bucket()"]
    end

    subgraph "Physical Storage (Templates)"
        GlobalPrompts[".claude/skills/webnovel-write/prompts/genres/"]
        XuanhuanDir["xuanhuan/writer.md"]
        SubstyleFile["xuanhuan/substyles/fanren.md"]
        ProjectSnapshot[".webnovel/prompts/genre-writer.md"]
    end

    UserChoice --> Catalog
    Catalog --> CanonicalID
    Catalog --> BucketID
    BucketID --> GlobalPrompts
    GlobalPrompts --> Store
    Store --> ProjectSnapshot
    ProjectSnapshot --> WritingPipeline["webnovel-write Pipeline"]
```
**Sources:** `backend/services/genre_catalog.py:1-50`(), `backend/services/project_prompt_store.py:152-175`()

## 2. Genre Catalog & Normalization

The `genre_catalog.py` file acts as the single source of truth for all supported genres and their associated "buckets" (folders). It provides normalization functions to handle various aliases for the same genre.

### Key Functions
*   **`canonical_genre_id(name)`**: Maps various user inputs (e.g., "玄幻", "xuanhuan", "修炼") to a standardized genre ID `[backend/services/genre_catalog.py:14-14]()`.
*   **`get_genre_bucket(genre_id)`**: Returns the physical directory name in the `.claude` prompts folder associated with that genre `[backend/services/project_prompt_store.py:155-155]()`.
*   **`canonical_substyle_id(genre, substyle)`**: Validates and normalizes the substyle (e.g., mapping "凡人流" to `fanren`) `[backend/services/project_prompt_store.py:154-154]()`.

**Sources:** `backend/services/genre_catalog.py:1-14`(), `backend/services/project_prompt_store.py:14-15`()

## 3. Project Prompt Store (Snapshot Mechanism)

The `ProjectPromptStore` class manages the lifecycle of prompts within a specific project. Instead of reading from the global `.claude` directory during every write operation, the system "snapshots" the templates into the project's local storage.

### Prompt Slots
Prompts are organized into "slots," each with a specific role in the writing pipeline:

| Slot ID | Filename | Purpose |
| :--- | :--- | :--- |
| `writer_base` | `writer-base.md` | General structural constraints for all chapters `[backend/services/project_prompt_store.py:25-31]()`. |
| `genre_writer` | `genre-writer.md` | Genre-specific writing protocols (e.g., how to write "Dark" vs "Romance") `[backend/services/project_prompt_store.py:33-39]()`. |
| `substyle_writer` | `substyle-writer.md` | Finer-grained style adjustments (e.g., "Gou-dao" vs "Upgrade-flow" in Xuanhuan) `[backend/services/project_prompt_store.py:41-47]()`. |
| `chapter_hard_constraints` | `chapter-hard-constraints.md` | Enforces word counts and outline adherence `[backend/services/project_prompt_store.py:65-74]()`. |

### Implementation Details
*   **Storage Location**: Project prompts are stored in `[project_root]/.webnovel/prompts/` `[backend/services/project_prompt_store.py:19-19]()`.
*   **Meta Tracking**: A `meta.json` file tracks the version, genre, and substyle associated with the current snapshots `[backend/services/project_prompt_store.py:20-20]()`.
*   **Initialization**: The `ensure_project_prompts` function is called during project setup to copy global templates to the project directory `[backend/services/project_prompt_store.py:187-210]()`.

**Sources:** `backend/services/project_prompt_store.py:17-103`(), `backend/services/project_prompt_store.py:187-210`()

## 4. Genre Writing Protocols

Each genre has a dedicated `writer.md` file that defines its core reading experience, forbidden elements, and "Cool-Point" mechanics.

### 4.1 Xuanhuan (Cultivation)
Focuses on the "Upward Trajectory" (昂扬向上). It mandates "Hard Anchors" like cultivation levels and resource acquisition in every chapter `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:5-15]()`.
*   **Key Constraint**: Must include at least 3 categories of cultivation elements (e.g., meridians, pills, realm gaps) `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:59-69]()`.

### 4.2 Rules-Mystery (规则怪谈)
Focuses on "Cognitive Pressure" (认知压迫). It emphasizes precise, cold descriptions and the discovery/verification of contradictory rules `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:5-17]()`.
*   **Forbidden**: "Cheap" jump scares or supernatural horror without a rule-based logic `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:129-135]()`.

### 4.3 Dog-Blood Romance (狗血言情)
Focuses on "Emotional Tug-of-War" (情绪拉扯). It prioritizes subtext in dialogue and physical reactions (micro-expressions) over external plot `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:5-15]()`.
*   **Key Mechanic**: The "Emotional Temperature Scale" (Cold to Boiling) `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:32-40]()`.

### 4.4 Dark (黑暗题材)
Focuses on the "Law of the Jungle" (丛林法则). Every victory must come with a clear cost, and alliances are always transactional `[.claude/skills/webnovel-write/prompts/genres/dark/writer.md:5-14]()`.

**Sources:** `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:1-192]()`, `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:1-136]()`, `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:1-166]()`, `[.claude/skills/webnovel-write/prompts/genres/dark/writer.md:1-112]()`

## 5. Pipeline Injection

During the `webnovel-write` process, the `Context Agent` assembles the final prompt by reading from the project's prompt store.

**Diagram: Prompt Assembly for LLM**
```mermaid
graph LR
    subgraph "Prompt Assembly"
        Base["writer_base"]
        Genre["genre_writer"]
        Substyle["substyle_writer"]
        HardCons["chapter_hard_constraints"]
    end

    subgraph "Pipeline Execution"
        Assemble["PromptBuilder.assemble()"]
        LLM["Claude-3.5-Sonnet"]
    end

    Base --> Assemble
    Genre --> Assemble
    Substyle --> Assemble
    HardCons --> Assemble
    Assemble --> LLM
```

The system ensures that `genre_writer_prompt` and `substyle_writer_prompt` are injected into the `polish` and `writing_user_prompt` slots to maintain consistency during both initial generation and the subsequent refinement phase `[backend/services/project_prompt_store.py:90-101]()`.

**Sources:** `backend/services/project_prompt_store.py:76-103`()

---

# Page: Writing Reference Guides

# Writing Reference Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-init/references/creativity/selling-points.md
- .claude/skills/webnovel-init/references/worldbuilding/character-design.md
- .claude/skills/webnovel-init/references/worldbuilding/power-systems.md
- .claude/skills/webnovel-write/references/writing/combat-scenes.md
- .claude/skills/webnovel-write/references/writing/desire-description.md
- .claude/skills/webnovel-write/references/writing/dialogue-writing.md
- .claude/skills/webnovel-write/references/writing/emotion-psychology.md
- .claude/skills/webnovel-write/references/writing/scene-description.md
- .claude/skills/webnovel-write/references/writing/typesetting.md

</details>



The Writing Reference Guides are a collection of specialized Markdown files that serve as the tactical "playbook" for the chapter generation pipeline. These guides are dynamically injected into the LLM context during the `webnovel-write` process to ensure that generated content adheres to professional webnovel standards regarding pacing, emotional resonance, sensory detail, and technical formatting.

## Reference System Architecture

The reference guides are stored in `.claude/skills/webnovel-write/references/writing/` and are categorized by narrative function. During the execution of the `/webnovel-write` skill, the system selects relevant guides based on the chapter's requirements (e.g., a combat-heavy chapter will load the `combat-scenes.md` guide).

### Data Flow: Reference Injection

The following diagram illustrates how natural language writing principles from the reference guides are transformed into system prompts for the generation agents.

**Reference to Prompt Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Markdown Guides)"
        A["combat-scenes.md"]
        B["emotion-psychology.md"]
        C["dialogue-writing.md"]
        D["typesetting.md"]
    end

    subgraph "Code Entity Space (Pipeline Logic)"
        E["ContextPackBuilder"]
        F["GenrePromptManager"]
        G["ChapterGenerator (LLM)"]
    end

    A -->|"Load Reference"| E
    B -->|"Load Reference"| E
    C -->|"Load Reference"| E
    D -->|"Hard Constraint"| F

    E -->|"Context Pack JSON"| G
    F -->|"System Instruction"| G

    G -->|"Output"| H["Generated Chapter Content"]
```

**Sources:**
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:1-8]()
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:1-8]()
- [.claude/skills/webnovel-write/references/writing/typesetting.md:1-3]()

---

## Technical Reference Modules

### 1. Combat Scene Techniques (`combat-scenes.md`)
This guide enforces a "Five-Phase Structure" for battles to prevent repetitive "he hit, I hit" descriptions. It categorizes combat by word count and intensity, from "Instant Kill" (50-100 words) to "Epic Battle" (2000+ words).

| Phase | Content Focus | Pacing |
| :--- | :--- | :--- |
| **Start** | Confrontation, atmosphere, psychological maneuvering | Slow |
| **Probe** | Initial exchanges, testing strength | Gradual |
| **Escalation** | Main conflict, revealing "trump cards" | Fast |
| **Climax** | Decisive blow, emotional peak | Extremely Fast |
| **Ending** | Aftermath, victory/defeat impact | Slow |

**Critical Logic: The Suspension Rule**
If the outline only specifies the start of a battle, the system is strictly forbidden from finishing the fight in one chapter. It must stop at a "High-Point Prelude" or the end of the first conflict wave to maintain chapter hooks [[.claude/skills/webnovel-write/references/writing/combat-scenes.md:32-43]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:12-30]()
- [.claude/skills/webnovel-write/references/writing/combat-scenes.md:53-70]()

### 2. Emotion & Psychology (`emotion-psychology.md`)
This module provides a hierarchy of psychological depth, moving from conscious thoughts to subconscious leaks.

*   **Three Layers of Psychology**:
    1.  **Conscious**: Thoughts the character is aware of.
    2.  **Subconscious**: Feelings the character refuses to face.
    3.  **Unconscious Leakage**: Micro-expressions or involuntary actions (e.g., clenched fists while saying "I'm fine").
*   **Intensity Grading**: Dictates word count based on emotional weight. Level 1 (Daily) uses ~10 words, while Level 4 (Climax) requires 100-200 words of internal struggle [[.claude/skills/webnovel-write/references/writing/emotion-psychology.md:92-100]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:12-30]()
- [.claude/skills/webnovel-write/references/writing/emotion-psychology.md:126-136]()

### 3. Dialogue & Subtext (`dialogue-writing.md`)
Focuses on the "Subtext Five-Layer Analysis" (Emotion, Motivation, Relationship, Plot, Theme). It establishes a "Golden Ratio" for webnovels:
*   **Dialogue**: 40-50%
*   **Narrative**: 30-40%
*   **Psychology**: 10-20%

It specifically targets the "Said Disease" (overuse of "he said/she said") by requiring dialogue to be anchored with actions or environmental changes [[.claude/skills/webnovel-write/references/writing/dialogue-writing.md:165-173]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/dialogue-writing.md:12-48]()
- [.claude/skills/webnovel-write/references/writing/dialogue-writing.md:108-129]()

### 4. Scene Description & Sensory Detail (`scene-description.md`)
Implements a multi-sensory approach (Visual, Auditory, Tactile, Olfactory, Gustatory). It uses "Sensory Interweaving" modes:
*   **Parallel**: Multiple senses presented simultaneously.
*   **Progressive**: Increasing intensity (e.g., faint scent → light touch → hot breath).
*   **Contrast**: Using opposing sensations (e.g., biting cold wind vs. warm embrace) [[.claude/skills/webnovel-write/references/writing/scene-description.md:45-69]()] .

**Sources:**
- [.claude/skills/webnovel-write/references/writing/scene-description.md:12-42]()
- [.claude/skills/webnovel-write/references/writing/scene-description.md:150-171]()

---

## Formatting & Typesetting Standards

The `typesetting.md` guide defines the "Mobile-First" reading experience. This is a set of hard constraints enforced during the `polish` phase of the `webnovel-write` pipeline.

### Rules for Mobile Optimization
1.  **Paragraph Function**: One paragraph per action or piece of information.
2.  **Length Limit**: No paragraph should exceed 5 lines on a standard mobile screen.
3.  **Dialogue Formatting**: "One person, one line." Switching speakers requires a mandatory line break [[.claude/skills/webnovel-write/references/writing/typesetting.md:7-21]()] .
4.  **Chapter Hooks**: Every chapter must end with a "Hook" (Question, Threat, Promise, or Reversal) [[.claude/skills/webnovel-write/references/writing/typesetting.md:41-46]()] .

### Reference Implementation Diagram

This diagram shows how the `typesetting.md` rules are enforced by the system's `QualityChecker` agents.

```mermaid
graph LR
    subgraph "Input Reference"
        TS["typesetting.md"]
    end

    subgraph "Agent Logic"
        AC["Anti-AI Detector"]
        DR["Dialogue Reality Enforcer"]
        PC["Pacing Checker"]
    end

    TS -->|"Rule: Paragraph Length"| AC
    TS -->|"Rule: One Person One Line"| DR
    TS -->|"Rule: Chapter Hooks"| PC

    AC -->|"Score"| Res["Review Summary Table"]
    DR -->|"Score"| Res
    PC -->|"Score"| Res
```

**Sources:**
- [.claude/skills/webnovel-write/references/writing/typesetting.md:1-61]()
- [.claude/skills/webnovel-init/references/worldbuilding/character-design.md:1-4]()

---

## Worldbuilding Reference Integration

While writing guides focus on *how* to write, worldbuilding references provide the *what*. These are often cross-referenced during the `webnovel-write` process.

*   **Power Systems (`power-systems.md`)**: Defines the "Inflation Control Valve" (Map Resets or New Dimensions) to ensure the protagonist's growth remains meaningful [[.claude/skills/webnovel-init/references/worldbuilding/power-systems.md:61-66]()] .
*   **Character Design (`character-design.md`)**: Uses the **D-F-W-N-C Model** (Desire, Flaw, Wound, Need, Change) to ensure character consistency during dialogue and psychological segments [[.claude/skills/webnovel-init/references/worldbuilding/character-design.md:9-25]()] .

**Sources:**
- [.claude/skills/webnovel-init/references/worldbuilding/power-systems.md:37-49]()
- [.claude/skills/webnovel-init/references/worldbuilding/character-design.md:42-63]()

---

# Page: webnovel-review: Quality Assurance Agents

# webnovel-review: Quality Assurance Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/anti-ai-detector.md
- .claude/agents/consistency-checker.md
- .claude/agents/continuity-checker.md
- .claude/agents/dialogue-reality-enforcer.md
- .claude/agents/high-point-checker.md
- .claude/agents/ooc-checker.md
- .claude/references/entity-management-spec.md
- .claude/scripts/data_modules/style_sampler.py
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md
- .claude/skills/webnovel-review/references/core-constraints.md
- .claude/skills/webnovel-write/prompts/chapter-hard-constraints.md

</details>



The `webnovel-review` skill is a critical quality gate in the chapter production pipeline. It invokes a five-dimensional parallel review system where specialized agents evaluate the generated text against the project's "Three Laws" (Outline as Law, Setting as Physics, Invention must be Declared). This process ensures that the chapter maintains high reader satisfaction (Cool-Points), narrative balance (Strand Weave), and logical consistency before moving to the final polish phase.

## Review Workflow Architecture

The review process is triggered automatically during the `/webnovel-write` pipeline or manually via the `/webnovel-review` command. It utilizes the `Task` tool to run multiple checker agents in parallel to minimize latency.

### The Five-Dimensional Review Process

The system evaluates every chapter across five core metrics, each managed by a dedicated sub-agent:

1.  **Cool-Point Density**: Ensuring reader satisfaction mechanics are executed correctly.
2.  **Setting Consistency**: Verifying that power levels, locations, and world rules match `state.json`.
3.  **Strand Weave Pacing**: Checking the distribution of Quest, Fire, and Constellation plot lines.
4.  **Character Integrity (OOC)**: Preventing "Out-of-Character" behavior and ensuring speech pattern consistency.
5.  **Narrative Continuity**: Monitoring timeline logic, scene transitions, and foreshadowing health.

### System Data Flow: Review Phase

The following diagram illustrates how the review agents bridge the gap between the raw text (Natural Language) and the system's structured state (Code Entity Space).

**Review Data Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (Chapter Text)"
        TEXT["正文/第NNNN章.md"]
    end

    subgraph "Review Agent Subsystem"
        HPC["high-point-checker"]
        CSC["consistency-checker"]
        PC["pacing-checker"]
        OOC["ooc-checker"]
        CTC["continuity-checker"]
    end

    subgraph "Code Entity Space (System State)"
        STATE["state.json"]
        DB["index.db (SQLite)"]
        CONF["core-constraints.md"]
    end

    TEXT --> HPC & CSC & PC & OOC & CTC
    STATE -- "protagonist_state" --> CSC
    STATE -- "strand_tracker" --> PC
    DB -- "entities / relationships" --> CSC & OOC
    CONF -- "Three Laws" --> CSC & CTC

    HPC & CSC & PC & OOC & CTC --> REPORT["审查报告/第N-M章审查报告.md"]
```
Sources: [.claude/skills/webnovel-review/SKILL.md:76-122](), [.claude/skills/webnovel-query/references/system-data-flow.md:43-57](), [.claude/agents/consistency-checker.md:19-36]()

---

## The Checker Agents

The system utilizes seven specialized agents (five core, two auxiliary) to perform the review.

### 1. high-point-checker (Cool-Points)
Focuses on "爽点" (Cool-Point) engineering. It scans for the **6 standard execution modes** (e.g., Underdog Reveal, Authority Challenge) and enforces the **30/40/30 Formula** (Setup/Delivery/Twist).
*   **Hard Constraint**: Every chapter must have ≥ 1 cool-point.
*   **Diversity**: No single mode should exceed 80% of the review range.
*   **For details, see [Cool-Point Engineering Framework](#2.3.1)**.

### 2. consistency-checker (Settings)
Enforces the "Setting as Physics" law. It compares the chapter text against `state.json` and the `设定集/` (World-building) directory.
*   **Power Level**: Checks if `protagonist_state.power.realm` matches the abilities used.
*   **Location**: Validates that movement between locations is described and logical.
*   **Entity Accuracy**: Ensures names like "Luoyun Sect" do not hallucinate into "Liuyun Sect".

### 3. pacing-checker (Strand Weave)
Analyzes the narrative balance between the three strands (Quest, Fire, Constellation).
*   **Distribution**: Enforces the 60/25/15 ratio.
*   **Switching**: Triggers warnings if the `strand_tracker` shows a single strand (usually Quest) exceeding 5 consecutive chapters.
*   **For details, see [Strand Weave Pacing System](#2.3.2)**.

### 4. ooc-checker (Character Integrity)
Protects character profiles stored in `设定集/角色卡/`.
*   **Behavioral Sampling**: Compares actions in the text against the character's established personality traits and values.
*   **Speech Patterns**: Flags modern slang (e.g., "666") in period settings or sudden personality shifts without psychological buildup.

### 5. continuity-checker (Narrative Flow)
The guardian of logic and transitions.
*   **Foreshadowing**: Tracks "Short/Mid/Long-term" foreshadowing and flags items that have been dormant for >15 chapters.
*   **Transitions**: Rates scene transitions from A (Natural) to F (Broken).
*   **Outline Adherence**: Compares the chapter against the `大纲/` files to ensure "Outline as Law".

### 6. Auxiliary Agents
*   **anti-ai-detector**: Scans for "AI-isms" and repetitive phrasing to ensure the text reads naturally.
*   **dialogue-reality-enforcer**: Ensures dialogue is not overly expository or "on-the-nose".

Sources: [.claude/agents/high-point-checker.md:23-41](), [.claude/agents/consistency-checker.md:37-115](), [.claude/agents/ooc-checker.md:54-126](), [.claude/agents/continuity-checker.md:37-117](), [.claude/skills/webnovel-plan/references/strand-weave-pattern.md:12-27]()

---

## Output: Review Summary Table

The final output is a structured Markdown report saved to `审查报告/`. It includes a **Summary Table** that determines if the chapter is allowed to proceed to the polish phase.

| Metric | Score | Status | Requirement |
| :--- | :--- | :--- | :--- |
| **Cool-Point Density** | X/10 | ✅/🔴 | ≥1 per chapter |
| **Setting Consistency** | X/10 | ✅/🔴 | 0 Critical Violations |
| **Pacing Control** | X/10 | ✅/🟠 | Matches Strand Weave |
| **Character (OOC)** | X/10 | ✅/🔴 | 0 Severe OOC |
| **Continuity** | X/10 | ✅/🟠 | No Logic Holes |

### Gating & Issue Handling
*   **Red Issues (🔴)**: Critical violations (e.g., Power level conflict, Severe OOC). These **gate the process**; the user is prompted to fix these immediately or the Data Agent will not update the state.
*   **Orange Issues (🟠)**: Medium priority (e.g., Pacing drift). Recommended for fixing during the polish phase.
*   **Yellow Issues (🟡)**: Minor optimizations.

Sources: [.claude/skills/webnovel-review/SKILL.md:93-129](), [.claude/agents/ooc-checker.md:76-98](), [.claude/agents/consistency-checker.md:162-166]()

---

## Data Interaction and Persistence

Review results are not just text; they are integrated back into the system state using `update_state.py`.

**Review State Management**
```mermaid
sequenceDiagram
    participant S as webnovel-review Skill
    participant A as Checker Agents
    participant US as update_state.py
    participant SJ as state.json

    S->>A: Invoke Parallel Tasks
    A-->>S: Return Sub-reports
    S->>S: Compile Final Report
    S->>US: --add-review {chapter_range} {report_path}
    US->>SJ: Append to review_checkpoints
```
Sources: [.claude/skills/webnovel-review/SKILL.md:130-139](), [.claude/skills/webnovel-query/references/system-data-flow.md:119-146]()

---

## Child Pages

*   [Cool-Point Engineering Framework](#2.3.1) — Deep dive into the cool-points-guide, execution modes, and the 30/40/30 formula.
*   [Strand Weave Pacing System](#2.3.2) — Detailed explanation of Quest/Fire/Constellation balancing and the `strand_tracker` logic.

---

# Page: Cool-Point Engineering Framework

# Cool-Point Engineering Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/high-point-checker.md
- .claude/skills/webnovel-plan/references/cool-points-guide.md
- .claude/skills/webnovel-review/references/cool-points-guide.md

</details>



The **Cool-Point Engineering Framework** is a standardized methodology for designing and auditing "cool-points" (爽点 - *shuǎng diǎn*), which are the primary units of reader satisfaction in webnovels. This framework is operationalized through the `cool-points-guide.md` and enforced by the `high-point-checker` agent. It ensures that narrative progression maintains high engagement by managing tension, payoff, and information asymmetry.

## Core Execution Modes

The framework defines six standard execution modes that categorize how a "cool-point" is delivered to the reader. Each mode has specific pattern requirements and keyword triggers used by the `high-point-checker` during analysis.

| Mode | Pattern | Minimal Requirements |
| :--- | :--- | :--- |
| **Flex & Counter** (装逼打脸) | Contempt → Display of Power → Shock/Regret | Setup + Reversal + Reaction |
| **Underdog Reveal** (扮猪吃虎) | Surface Weakness → Critical Explosion → Amazement | Concealment + Underestimation + Domination |
| **Underdog Victory** (越级反杀) | Power Gap → Strategic/Power-up Win → Disbelief | Gap Display + Strategy/Power-up + Reversal |
| **Authority Challenge** (打脸权威) | Authority Doubt → Proof by Action → Recognition/Awkwardness | Authority Established + Challenge + Success |
| **Villain Downfall** (反派翻车) | Villain Smugness → Plan Failure → Disgrace | Villain Setup + Protagonist Counter + Downfall |
| **Sweet Surprise** (甜蜜超预期) | Flat Daily Life → Unexpected Surprise → Emotional Rise | Anticipation + Exceeding Expectation + Emotion |

Sources: [.claude/agents/high-point-checker.md:27-35](), [.claude/skills/webnovel-review/references/cool-points-guide.md:12-49]()

## The 30/40/30 Formula

To prevent "sudden payoffs" (payoffs without build-up), the framework mandates a structural distribution for every cool-point event.

1.  **Setup (铺垫) - 30%**: Establishing expectations, creating contrast between the current state and the impending reveal, and setting up the **Information Gap**.
2.  **Delivery (兑现) - 40%**: The trigger event, the execution (dialogue/action), and the emotional peak of the cool-point.
3.  **Twist/Aftermath (微反转) - 30%**: A "false ending" where the reader thinks the scene is over, followed by a secondary reveal (e.g., "I have one more thing") and the lingering consequences.

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:52-68](), [.claude/agents/high-point-checker.md:76-79]()

## Density and Diversity Standards

The `high-point-checker` evaluates chapter ranges against strict density baselines to ensure pacing consistency.

### Required Density
*   **Per Chapter**: ≥ 1 Small Cool-Point (Single Mode).
*   **Every 5 Chapters**: ≥ 1 Composite Cool-Point (2+ Modes stacked).
*   **Every 10-15 Chapters**: ≥ 1 Milestone Cool-Point (Significant change in protagonist status).

### Diversity Check
The system prevents "monotony risk" by flagging any single execution mode that accounts for >80% of cool-points in the reviewed range. For example, excessive reliance on "Flex & Counter" without "Underdog Victory" or "Villain Downfall" triggers a warning.

Sources: [.claude/agents/high-point-checker.md:38-42](), [.claude/agents/high-point-checker.md:50-67](), [.claude/skills/webnovel-review/references/cool-points-guide.md:92-106]()

## Press-Release (压扬) Ratios

The framework manages the ratio of "Pressure" (tension/suppression) to "Release" (payoff/relief) based on the genre.

| Genre Category | Ratio (Press:Release) | Description |
| :--- | :--- | :--- |
| **Traditional Power Fantasy** | 3:7 | Light suppression, rapid release. |
| **Hardcore Drama** | 5:5 | Balanced narrative weight. |
| **Dark / Tragedy** | 7:3 | Long-term suppression for massive explosive payoff. |

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:73-79](), [.claude/agents/high-point-checker.md:80-83]()

## Information Gap Management

Cool-points are engineered by manipulating the "Information Gap" (信息差) between the reader and the characters.

*   **Reader Known**: Information the reader possesses from previous chapters.
*   **Character Known**: Information characters in the current scene possess.
*   **Core Gap**: Information the reader knows but the antagonist/supporting characters do not (e.g., the protagonist's hidden strength). This creates **Anticipation**.
*   **Reversal Info**: New information revealed during the "Twist" phase to exceed reader expectations.

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:109-124]()

## Foreshadowing Hierarchy

The framework categorizes foreshadowing (伏笔) into three layers based on the recovery cycle (the number of chapters between the hint and the payoff).

| Layer | Recovery Cycle | Example |
| :--- | :--- | :--- |
| **Core** | 50-300 Chapters | Protagonist's origin, ultimate enemy, cheat source. |
| **Branch** | 30-100 Chapters | Supporting character motives, mysterious items. |
| **Decorative** | 10-30 Chapters | Scene details, small habits, passerby mentions. |

Sources: [.claude/skills/webnovel-review/references/cool-points-guide.md:227-234]()

## Implementation: Data Flow & Logic

The `high-point-checker` agent acts as the primary executor of this framework. It reads chapter content and generates a structured report that influences the subsequent "Polish" phase of the writing pipeline.

### Cool-Point Validation Logic
Title: High-Point Checker Execution Flow
```mermaid
graph TD
    subgraph "Input Space"
        A["正文/ (Chapter Files)"]
    end

    subgraph "Code Entity Space: high-point-checker"
        B["Step 1: Load Target Chapters"]
        C["Step 2: Scan Pattern Keywords"]
        D["Step 3: Density Check"]
        E["Step 4: Type Diversity Check"]
        F["Step 5: Quality Assessment (30/40/30)"]
        G["Step 6: Generate Report"]
    end

    subgraph "Reference Space"
        H["cool-points-guide.md"]
    end

    A --> B
    H -- "Provides 6 Modes & Ratios" --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [.claude/agents/high-point-checker.md:17-91](), [.claude/skills/webnovel-review/references/cool-points-guide.md:1-10]()

### Structural Relationship
Title: Framework Integration with Skills
```mermaid
graph LR
    subgraph "Skill Layer"
        P["/webnovel-plan"]
        R["/webnovel-review"]
    end

    subgraph "Reference Layer"
        CPG["cool-points-guide.md"]
    end

    subgraph "Agent Layer"
        HPC["high-point-checker"]
    end

    P -- "Loads for Outline Generation" --> CPG
    R -- "Invokes Agent" --> HPC
    HPC -- "Uses Rules from" --> CPG
    HPC -- "Outputs Grade (A-F)" --> R
```
Sources: [.claude/skills/webnovel-plan/references/cool-points-guide.md:1-4](), [.claude/skills/webnovel-review/references/cool-points-guide.md:1-4](), [.claude/agents/high-point-checker.md:85-90]()

---

# Page: Strand Weave Pacing System

# Strand Weave Pacing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/pacing-checker.md
- .claude/settings.local.json
- .claude/skills/webnovel-review/references/strand-weave-pattern.md

</details>



The **Strand Weave Pacing System** is a tri-linear narrative balancing framework designed to prevent reader fatigue and maintain structural variety in long-form webnovels. It categorizes every chapter into one of three functional "strands"—**Quest**, **Fire**, or **Constellation**—and enforces hard constraints on their distribution and frequency using the `pacing-checker` agent and the `strand_tracker` state object.

## 1. The Tri-Linear Strand Model

The system classifies narrative content based on its dominant function. While a chapter may contain elements of multiple strands, it is assigned a single **Dominant Strand** (occupying $\ge 60\%$ of content) for tracking purposes [.claude/agents/pacing-checker.md:57-59]().

| Strand | Type | Ideal Ratio | Definition | Typical Plot Elements |
| :--- | :--- | :--- | :--- | :--- |
| **Quest** | Main Line | 55-65% | Core tasks, leveling, combat, and progression. | Sect competitions, secret realms, breakthroughs, revenge. |
| **Fire** | Emotional | 20-30% | Relationship development (romance, friendship, mentorship). | First encounters, ambiguous tension, hero saving the beauty. |
| **Constellation** | Worldbuilding | 10-20% | Setting expansion, factions, social networks, and lore. | Revealing hidden powers, new continents, protagonist's origins. |

Sources: [.claude/skills/webnovel-review/references/strand-weave-pattern.md:12-18](), [.claude/agents/pacing-checker.md:51-55]()

## 2. Pacing Constraints and Enforcement

The system imposes "Low Freedom" rules that must be executed to ensure the narrative does not become monotonous. These are enforced by the `pacing-checker` during the review phase [.claude/skills/webnovel-review/references/strand-weave-pattern.md:20-27]().

### 2.1 Hard Constraints (Warning Thresholds)

| Rule | Violation Condition | Severity | Impact of Violation |
| :--- | :--- | :--- | :--- |
| **Quest Overload** | Continuous Quest $\ge$ 5 chapters | High | Combat fatigue; lack of emotional depth. |
| **Fire Drought** | Gap since last Fire > 10 chapters | Medium | Stagnant character relationships; reduced empathy. |
| **Constellation Absence** | Gap since last Constellation > 15 chapters | Low | Thin worldbuilding; lack of scale/stakes. |

Sources: [.claude/agents/pacing-checker.md:87-94](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:20-27]()

### 2.2 System Flow: Natural Language to Code Entities

The following diagram illustrates how the abstract pacing concepts are mapped to specific files and data structures within the codebase.

**Strand Enforcement Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narrative Pacing Rules"]
        B["Quest/Fire/Constellation Concepts"]
    end

    subgraph "Code Entity Space"
        C[".claude/agents/pacing-checker.md"]
        D[".claude/skills/webnovel-review/references/strand-weave-pattern.md"]
        E["state.json (strand_tracker)"]
        F["scripts/status_reporter.py"]
    end

    A -->|Defined in| D
    B -->|Classified by| C
    C -->|Reads/Writes| E
    F -->|Analyzes| E
    F -->|Reports to| C
```
Sources: [.claude/agents/pacing-checker.md:31-45](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:1-8]()

## 3. Technical Implementation

### 3.1 The Strand Tracker (`state.json`)
The `strand_tracker` is a persistent object within `state.json` that maintains the narrative's historical distribution. It is updated by the `Data Agent` after every chapter generation [.claude/skills/webnovel-review/references/strand-weave-pattern.md:105-106]().

```json
{
  "strand_tracker": {
    "last_quest_chapter": 45,
    "last_fire_chapter": 43,
    "last_constellation_chapter": 40,
    "current_dominant": "quest",
    "chapters_since_switch": 3,
    "history": [
      {"chapter": 45, "strand": "quest"},
      {"chapter": 46, "strand": "quest"}
    ]
  }
}
```
Sources: [.claude/skills/webnovel-review/references/strand-weave-pattern.md:30-41](), [.claude/agents/pacing-checker.md:72-85]()

### 3.2 Automated Analysis via `status_reporter`
The `pacing-checker` utilizes the `status_reporter.py` script to perform automated trend analysis across the entire project history.

**Execution Command:**
`python -m scripts.status_reporter --focus strand --project-root "${PROJECT_ROOT}"` [.claude/agents/pacing-checker.md:37-39]()

The script calculates:
1. **Distribution Statistics**: Percentage of each strand over the last 20 chapters [.claude/agents/pacing-checker.md:121-131]().
2. **Violation Detection**: Flags gaps that exceed the defined thresholds [.claude/agents/pacing-checker.md:41-45]().

### 3.3 The Pacing Review Workflow
The `pacing-checker` follows a structured protocol to evaluate the narrative flow of a specific chapter range [.claude/agents/pacing-checker.md:17-18]().

**Pacing Check Sequence**
```mermaid
sequenceDiagram
    participant PC as pacing-checker (Agent)
    participant SR as status_reporter.py
    participant SJ as state.json
    participant CH as Chapter Content (.md)

    PC->>SJ: Read strand_tracker history
    PC->>CH: Analyze dominant strand (60% rule)
    PC->>SR: Invoke --focus strand
    SR->>SJ: Calculate historical trends
    SR-->>PC: Return distribution & violations
    PC->>PC: Apply Warning Thresholds
    Note over PC: Generate Pacing Review Report
```
Sources: [.claude/agents/pacing-checker.md:19-47](), [.claude/agents/pacing-checker.md:144-147]()

## 4. Anti-Patterns
The system explicitly forbids the following patterns to ensure quality:
*   **Approval of 5+ consecutive Quest chapters** without a high-severity warning [.claude/agents/pacing-checker.md:207]().
*   **Ignoring Fire droughts** exceeding 10 chapters [.claude/agents/pacing-checker.md:208]().
*   **Static Pacing**: Accepting identical patterns (e.g., exactly 4 Quest, 1 Fire) across 20+ chapters, which creates predictable and robotic narrative rhythms [.claude/agents/pacing-checker.md:209]().

Sources: [.claude/agents/pacing-checker.md:205-210](), [.claude/skills/webnovel-review/references/strand-weave-pattern.md:101-106]()

---

# Page: webnovel-query & webnovel-resume

# webnovel-query & webnovel-resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/references/entity-management-spec.md
- .claude/scripts/data_modules/entity_linker.py
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-query/references/tag-specification.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md

</details>



This page documents the auxiliary skills used for manual data retrieval and workflow recovery. `/webnovel-query` provides a manual interface for RAG-based (Retrieval-Augmented Generation) searches across the project's knowledge base, while `/webnovel-resume` manages the restoration of writing sessions interrupted by system crashes or context window timeouts.

## 1. webnovel-query: Manual Knowledge Retrieval

The `/webnovel-query` skill allows authors to manually search the project's databases (SQLite and Vector) to verify facts, check character status, or find specific past scenes.

### 1.1 Data Flow and Query Architecture
Queries are resolved by searching three distinct layers:
1.  **State Layer**: High-level project progress and protagonist snapshots in `state.json` [[.claude/skills/webnovel-query/references/system-data-flow.md:21-21](), [.claude/skills/webnovel-query/references/system-data-flow.md:121-147]()].
2.  **Index Layer**: Structured entity data, relationships, and state changes in `index.db` [[.claude/skills/webnovel-query/references/system-data-flow.md:151-197]()].
3.  **Vector Layer**: Semantic search for past scenes and descriptions in `vectors.db` [[.claude/skills/webnovel-query/references/system-data-flow.md:24-24]()].

### 1.2 Query Tag Specification (v5.1)
While the **Data Agent** automatically extracts entities during the writing pipeline, authors can use manual XML tags to force-index specific data or correct the AI's extraction [[.claude/skills/webnovel-query/references/tag-specification.md:10-14]()].

| Tag | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `<entity>` | Define a new entity | `type`, `name`, `tier`, `desc` |
| `<entity-alias>` | Register a nickname or title | `id` (or `ref`), `alias` |
| `<entity-update>` | Change entity properties | `id`, child tags: `<set>`, `<inc>`, `<add>` |
| `<foreshadow>` | Track a plot thread | `content`, `tier`, `target` (chapter) |
| `<relationship>` | Define a link between entities | `char1`, `char2`, `type`, `desc` |

**Sources:** [[.claude/skills/webnovel-query/references/tag-specification.md:21-30](), [.claude/skills/webnovel-query/references/tag-specification.md:46-53]()]

### 1.3 Entity Linking & Disambiguation
The system uses `EntityLinker` to resolve mentions in queries to specific IDs. In v5.1, the system supports **One-to-Many Aliases**, where a single name (e.g., "Sect Leader") can map to multiple entities [[.claude/references/entity-management-spec.md:238-248](), [.claude/scripts/data_modules/entity_linker.py:64-67]()].

**Disambiguation Logic:**
*   **Confidence > 0.8**: Automatic adoption [[.claude/scripts/data_modules/entity_linker.py:83-84]()].
*   **Confidence 0.5 - 0.8**: Adopt with a warning logged to `state.json` [[.claude/scripts/data_modules/entity_linker.py:85-86]()].
*   **Confidence < 0.5**: Mark for manual confirmation; do not write to `index.db` [[.claude/scripts/data_modules/entity_linker.py:87-88]()].

**Sources:** [[.claude/references/entity-management-spec.md:114-117](), [.claude/scripts/data_modules/entity_linker.py:75-89]()]

---

## 2. webnovel-resume: Interruption Recovery

The `/webnovel-resume` skill manages the `workflow_state.json` file to track progress through the six-step writing pipeline. It prevents data corruption by ensuring that a partially written chapter is handled correctly before continuing.

### 2.1 The workflow_state.json Schema
The system maintains a state file in `.webnovel/workflow_state.json` to record the current active task [[.claude/skills/webnovel-query/references/system-data-flow.md:23-23]()].

### 2.2 Recovery Strategy: "Delete and Restart"
The primary philosophy for recovery is **Option A: Cleanup and Restart** [[.claude/skills/webnovel-resume/references/workflow-resume.md:42-47]()]. The system discourages "continuing" a half-finished chapter to avoid logic breaks and context loss [[.claude/skills/webnovel-resume/references/workflow-resume.md:55-60]()].

**Interruption Difficulty & Strategy Table:**

| Step | Task Name | Impact of Interruption | Recovery Strategy |
| :--- | :--- | :--- | :--- |
| **1** | Context Agent | None (Read-only) | Re-execute directly [[.claude/skills/webnovel-resume/references/workflow-resume.md:17-17]()] |
| **2** | Content Generation | Partial `.md` file | **Delete file** and restart Step 1 [[.claude/skills/webnovel-resume/references/workflow-resume.md:18-18]()] |
| **3** | Review | Missing report | User choice: Re-review or skip [[.claude/skills/webnovel-resume/references/workflow-resume.md:19-19]()] |
| **4** | Polish | Partially edited file | Continue or delete/restart [[.claude/skills/webnovel-resume/references/workflow-resume.md:20-20]()] |
| **5** | Data Agent | Missing DB entries | Re-run (Idempotent) [[.claude/skills/webnovel-resume/references/workflow-resume.md:21-21]()] |
| **6** | Git Backup | Uncommitted changes | Check staging and commit [[.claude/skills/webnovel-resume/references/workflow-resume.md:22-22]()] |

**Sources:** [[.claude/skills/webnovel-resume/references/workflow-resume.md:15-22]()]

### 2.3 System Architecture: Recovery Workflow

This diagram illustrates how the `workflow_manager.py` script bridges the natural language "Resume" command to the code-level state management.

**Workflow Recovery Bridge**
```mermaid
graph TD
    User["User Command: /webnovel-resume"] --> Detect["workflow_manager.py detect"]
    Detect --> ReadState["Read .webnovel/workflow_state.json"]
    
    subgraph "Code Entity Space"
        ReadState --> StateManager["StateManager (state.json)"]
        ReadState --> IndexManager["IndexManager (index.db)"]
    end

    ReadState --> Decision{Check Step ID}
    
    Decision -- "Step 2 (Writing)" --> Cleanup["workflow_manager.py cleanup --chapter N"]
    Cleanup --> DeleteMD["Delete '正文/第N章.md'"]
    DeleteMD --> Restart["Restart /webnovel-write N"]

    Decision -- "Step 5 (Data)" --> DataAgent["Data Agent Re-run"]
    DataAgent --> SQLWrite["sql_state_manager.py: Commit to index.db"]
```
**Sources:** [[.claude/skills/webnovel-resume/references/workflow-resume.md:28-30](), [.claude/skills/webnovel-resume/references/workflow-resume.md:42-47](), [.claude/skills/webnovel-query/references/system-data-flow.md:72-82]()]

---

## 3. Implementation Details

### 3.1 Data Management Modules
The query and resume skills rely on the `data_modules` package for persistence and retrieval.

| Module | Role | Key Functions |
| :--- | :--- | :--- |
| `IndexManager` | SQLite Interface | `get_entities_by_alias()`, `register_alias()` [[.claude/scripts/data_modules/index_manager.py:40-48]()] |
| `EntityLinker` | Disambiguation | `evaluate_confidence()`, `process_uncertain()` [[.claude/scripts/data_modules/entity_linker.py:75-114]()] |
| `WorkflowManager` | Recovery | `detect()`, `cleanup()`, `clear()` [[.claude/skills/webnovel-resume/references/workflow-resume.md:29-52]()] |

### 3.2 Query Logic Flow
When a user performs a query, the system traverses the following path:

**Query Execution Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant S as webnovel-query Skill
    participant EL as EntityLinker
    participant IM as IndexManager
    participant DB as index.db (SQLite)

    U->>S: "Where is the protagonist now?"
    S->>EL: lookup_alias("ProtagonistName")
    EL->>IM: get_entities_by_alias("ProtagonistName")
    IM->>DB: SELECT * FROM aliases WHERE alias = ...
    DB-->>IM: entity_id: "luchen"
    IM-->>EL: entity_id
    EL-->>S: Resolved Entity ID
    S->>IM: get_entity_state("luchen")
    IM->>DB: SELECT current_json FROM entities WHERE id = "luchen"
    DB-->>S: {"location": "Tianyun Sect", ...}
    S-->>U: "The protagonist is currently at Tianyun Sect."
```
**Sources:** [[.claude/scripts/data_modules/entity_linker.py:50-63](), [.claude/references/entity-management-spec.md:37-53](), [.claude/references/entity-management-spec.md:134-151]()]

### 3.3 Atomic State Updates
To prevent corruption during resume/query operations, the `update_state.py` script is used for all modifications to `state.json`. It ensures that updates to `progress`, `protagonist_state`, and `strand_tracker` are atomic [[.claude/skills/webnovel-query/references/system-data-flow.md:66-66](), [.claude/skills/webnovel-query/references/system-data-flow.md:117-117]()].

**Sources:** [[.claude/skills/webnovel-query/references/system-data-flow.md:61-71]()]

---

# Page: Agent Architecture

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

# Page: Context Agent: Pre-Writing Context Assembly

# Context Agent: Pre-Writing Context Assembly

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



The **Context Agent** is a specialized subsystem responsible for gathering, filtering, and assembling all necessary information required for an LLM to write a high-quality chapter. It operates on the philosophy of "On-Demand Recall" — instead of providing the writer with a massive, unfiltered dump of project data, it intelligently selects relevant entities, plot threads, and stylistic samples based on the current chapter's outline.

## Purpose and Scope

The Context Agent serves as the bridge between the **Data Layer** (SQLite, JSON, Vector DB) and the **Writing Pipeline**. Its primary goal is to produce a **Context Pack JSON** that fits within the LLM's token budget (typically ~4000-5000 tokens) while maximizing narrative continuity and stylistic consistency.

Key responsibilities include:
*   **Outline Analysis**: Identifying the location, characters, and events required for the current chapter.
*   **State Snapshotting**: Retrieving the current status of the protagonist and core entities.
*   **Semantic Retrieval**: Using RAG to find historically relevant scenes from previous chapters.
*   **Foreshadowing Management**: Identifying "urgent" plot threads that need to be advanced or resolved.
*   **Style Injection**: Selecting high-quality writing samples that match the chapter's tone (e.g., combat vs. dialogue).

Sources: [.claude/agents/context-agent.md:1-12](), [.claude/scripts/context_pack_builder.py:2-29]()

## Pipeline Implementation: ContextPackBuilder

The core logic is implemented in the `ContextPackBuilder` class within `context_pack_builder.py`. This class coordinates multiple data sources to build the final context object.

### Context Assembly Data Flow

The following diagram illustrates how the `ContextPackBuilder` interacts with the system's storage and logic modules to assemble the context pack.

**Diagram: Context Assembly Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        CHAPTER_NUM["chapter_num"]
        PROJ_ROOT["project_root"]
    end

    subgraph "ContextPackBuilder (Code Entity Space)"
        CPB["ContextPackBuilder class"]
        BUILD["build(chapter_num)"]
        CORE["_build_core()"]
        SCENE["_build_scene()"]
        GLOBAL["_build_global()"]
        ALERTS["_build_alerts()"]
    end

    subgraph "Data Layer (v5.1 Storage)"
        INDEX_DB[".webnovel/index.db (SQLite)"]
        STATE_JSON[".webnovel/state.json (Slim)"]
        VECTORS_DB[".webnovel/vectors.db (Chroma/SQLite)"]
        OUTLINE_DIR["大纲/ (Markdown)"]
    end

    CHAPTER_NUM --> BUILD
    PROJ_ROOT --> CPB
    
    BUILD --> CORE
    BUILD --> SCENE
    BUILD --> GLOBAL
    BUILD --> ALERTS

    CORE --> OUTLINE_DIR
    CORE --> STATE_JSON
    SCENE --> INDEX_DB
    SCENE --> VECTORS_DB
    GLOBAL --> STATE_JSON
    ALERTS --> STATE_JSON

    CORE -- "Returns chapter_outline, protagonist_snapshot" --> BUILD
    SCENE -- "Returns location_context, appearing_characters" --> BUILD
    GLOBAL -- "Returns worldview_skeleton, style_contract" --> BUILD
    ALERTS -- "Returns disambiguation_warnings" --> BUILD

    BUILD --> FINAL_JSON["Context Pack JSON"]
```
Sources: [.claude/scripts/context_pack_builder.py:56-102](), [.claude/agents/context-agent.md:19-35]()

### Execution Steps

1.  **Outline Analysis**: The agent reads the chapter outline from `大纲/` using `_get_chapter_outline()`. It uses regex patterns to extract chapter-specific instructions if a dedicated file doesn't exist but a volume outline does. [scripts/context_pack_builder.py:156-195]()
2.  **State Snapshot**: It retrieves the `protagonist_state` from `state.json`. In v5.1, this is a slim snapshot containing the protagonist's current realm, location, and key items. [scripts/context_pack_builder.py:197-215]()
3.  **Entity Resolution**: Using the `index_manager`, the agent queries `index.db` for entities mentioned in the outline. It fetches their `current_json` state and most recent appearances. [agents/context-agent.md:135-155]()
4.  **Semantic RAG Retrieval**: The agent calls `rag_adapter` to perform a hybrid search (BM25 + Vector) based on the outline's keywords to find relevant historical scenes. [agents/context-agent.md:163-174]()
5.  **Foreshadowing Check**: It calculates the "urgency" of active plot threads. Urgency increases as the gap between the "planted chapter" and "current chapter" grows. [agents/context-agent.md:184-196]()
6.  **Style Sample Selection**: Based on the chapter type (e.g., "combat"), it retrieves 2-3 high-quality samples from the style library to serve as few-shot examples for the LLM. [agents/context-agent.md:197-207]()

Sources: [.claude/agents/context-agent.md:94-228](), [.claude/scripts/context_pack_builder.py:104-145]()

## The Context Pack JSON Schema

The output of the Context Agent is a structured JSON object. The writing agent (`webnovel-write`) consumes this to populate its system prompt.

| Section | Key Fields | Purpose |
| :--- | :--- | :--- |
| `core` | `chapter_outline`, `protagonist_snapshot`, `recent_summaries` | Essential narrative requirements and immediate history. |
| `scene` | `location_context`, `appearing_characters`, `urgent_foreshadowing` | Environmental data and character states for the current scene. |
| `global` | `worldview_skeleton`, `power_system_skeleton`, `style_contract_ref` | Constant world rules and stylistic constraints. |
| `rag` | `related_scenes` | Semantic history retrieved from the vector database. |
| `alerts` | `disambiguation_warnings` | Warnings about entity name collisions or low-confidence extractions. |

Sources: [.claude/scripts/context_pack_builder.py:12-29](), [.claude/agents/context-agent.md:37-92]()

## Integration with SQLite (v5.1 Architecture)

In version 5.1, the Context Agent moved from reading a monolithic `state.json` to performing targeted SQL queries against `index.db`. This prevents "token explosion" where the context becomes too large as the novel progresses.

**Diagram: SQL Entity Retrieval Logic**
```mermaid
flowchart LR
    subgraph "Context Agent Query Logic"
        REQ["Outline: 'Xiao Yan fights in Misty Cloud Sect'"]
        PARSE["Parse Entities: [xiaoyan, misty_cloud_sect]"]
    end

    subgraph "index.db (SQLite Tables)"
        ENTITIES["entities table: id, canonical_name, tier, current_json"]
        ALIASES["aliases table: alias, entity_id"]
        APPEARANCES["appearances table: entity_id, chapter_id"]
    end

    PARSE -->|"get_by_alias('Xiao Yan')"| ALIASES
    ALIASES -->|"id: xiaoyan"| ENTITIES
    ENTITIES -->|"Return snapshot"| SNAP["Entity Snapshot"]
    
    PARSE -->|"search_scenes('Misty Cloud Sect')"| APPEARANCES
    APPEARANCES -->|"Return chapter list"| HIST["Historical Context"]
```
Sources: [.claude/agents/context-agent.md:13-18](), [.claude/scripts/data_modules/migrate_state_to_sqlite.py:4-21](), [.claude/agents/context-agent.md:135-155]()

### Key Database Functions Used
*   `get-core-entities`: Retrieves all entities with `tier` set to "Core" or "Important". [agents/context-agent.md:117]()
*   `get-by-alias`: Resolves a natural language name (e.g., "Old Yao") to a unique ID (e.g., `yaolao`) using the `aliases` table. [agents/context-agent.md:150-151]()
*   `get-state-changes`: Retrieves the most recent 10 attribute changes for an entity to provide "recent memory". [agents/context-agent.md:119-120]()

Sources: [.claude/agents/context-agent.md:112-155](), [.claude/scripts/context_pack_builder.py:78-86]()

---

# Page: Data Agent: Post-Writing Data Extraction

# Data Agent: Post-Writing Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/data-agent.md
- .claude/scripts/context_pack_builder.py
- .claude/skills/webnovel-init/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/system-data-flow.md

</details>



The **Data Agent** is a specialized intelligent data engineer responsible for the "Post-Writing" phase of the chapter production pipeline. Its primary role is to transform unstructured narrative text into structured updates for the system's long-term memory. Operating under the v5.1 hybrid storage architecture, it performs entity extraction, disambiguation, and incremental writes to the SQLite-based `index.db` and `vectors.db` while maintaining a lightweight `state.json`.

## 1. Pipeline Overview

The Data Agent is invoked automatically after a chapter has passed the review and polish phases. It processes the chapter text through a multi-stage pipeline to ensure the world state remains synchronized with the narrative.

### Data Agent Execution Flow
The following diagram illustrates the transition from the "Natural Language Space" (Chapter Text) to the "Code Entity Space" (Database Schemas).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Text (.md)"]
    end

    subgraph "Data Agent (data-agent.md)"
        B["Step A: Load Context"]
        C["Step B: AI Entity Extraction"]
        D["Step C: Disambiguation"]
        E["Step E: Scene Slicing"]
    end

    subgraph "Code Entity Space (Data Layer)"
        F[("index.db (SQLite)")]
        G[("vectors.db (SQLite)")]
        H["state.json (Lightweight)"]
    end

    A --> B
    B -- "Queries" --> F
    B --> C
    C --> D
    D -- "upsert-entity / record-state-change" --> F
    D -- "sync_protagonist_from_entity()" --> H
    E -- "index-chapter" --> G
    E -- "process-chapter" --> F
```
**Sources:** [.claude/agents/data-agent.md:61-245](), [.claude/agents/data-agent.md:193-193]()

## 2. Entity Extraction & Disambiguation

Unlike previous versions that relied on regex or manual tagging, the v5.1 Data Agent uses semantic understanding to identify entities and their states.

### Extraction Logic
The agent extracts four primary data types from the text:
1.  **Appeared Entities**: Existing entities mentioned in the chapter [.claude/agents/data-agent.md:41-43]().
2.  **New Entities**: Novel characters, items, or locations requiring new IDs [.claude/agents/data-agent.md:44-46]().
3.  **State Changes**: Updates to entity attributes (e.g., a character's cultivation level rising from "Fighter" to "Master") [.claude/agents/data-agent.md:47-49]().
4.  **Relationships**: New or evolving bonds between entities [.claude/agents/data-agent.md:50-52]().

### The Confidence Threshold System
To ensure data integrity, the agent applies a three-tier confidence strategy for entity matching (e.g., mapping "The Sect Leader" to a specific ID like `lintian`):

| Confidence Range | Action Taken | Resulting State |
| :--- | :--- | :--- |
| **> 0.8** | Automatic Adoption | Data is written to `index.db` without intervention. |
| **0.5 - 0.8** | Adopt with Warning | Data is written, but a warning is logged to `state.json`. |
| **< 0.5** | Manual Review | Data is held in `pending_review` and not written to the index. |

**Sources:** [.claude/agents/data-agent.md:117-139]()

## 3. Incremental SQLite Writes (v5.1 Data Chain)

The "Data Chain" concept refers to the sequential updates made to the SQLite databases. This replaces the legacy method of appending large JSON blocks to `state.json`, which caused "token explosion" and performance degradation [.claude/agents/data-agent.md:13-17]().

### Database Interaction (index.db)
The Data Agent utilizes the `index_manager` module to perform atomic operations:
*   **`upsert-entity`**: Creates or updates core entity metadata [.claude/agents/data-agent.md:161-162]().
*   **`register-alias`**: Maps multiple names (e.g., "Xiao Yan", "That Kid", "Him") to a single entity ID [.claude/agents/data-agent.md:164-165]().
*   **`record-state-change`**: Logs a historical record of an attribute change for timeline tracking [.claude/agents/data-agent.md:167-168]().
*   **`process-chapter`**: Finalizes the chapter entry, linking all scenes and appearances [.claude/agents/data-agent.md:175-177]().

### State Synchronization
While most data moves to SQLite, the `state.json` is updated with a "Protagonist Snapshot". The function `sync_protagonist_from_entity()` is called to ensure the `protagonist_state` (realm, location, etc.) in the JSON file matches the latest entity data in the database [.claude/agents/data-agent.md:193-193]().

**Sources:** [.claude/agents/data-agent.md:155-194](), [.claude/skills/webnovel-query/references/system-data-flow.md:37-42]()

## 4. Scene Slicing & Vector Indexing

To support Semantic RAG (Retrieval-Augmented Generation), the Data Agent slices the chapter into granular scenes.

### Slicing Criteria
Scenes are split based on:
*   **Location Changes**: Transitions between different settings.
*   **Time Jumps**: Significant skips in the narrative timeline.
*   **POV Shifts**: Changes in the perspective character.

### Vectorization Pipeline
For each slice, the agent generates a 50-100 word summary [.claude/agents/data-agent.md:203-203](). This summary is passed to the `rag_adapter` module, which:
1.  Calls the **Modal Embedding API** to generate vectors [.claude/agents/data-agent.md:223-223]().
2.  Stores the vectors in `vectors.db` [.claude/agents/data-agent.md:35-35]().
3.  Updates the **BM25 index** for hybrid keyword/semantic search [.claude/agents/data-agent.md:225-225]().

**Sources:** [.claude/agents/data-agent.md:195-226]()

## 5. Implementation Reference: Data Flow

The following diagram maps the specific CLI commands and Python modules used by the Data Agent during the extraction process.

```mermaid
sequenceDiagram
    participant DA as Data Agent (.md)
    participant IM as index_manager.py
    participant RA as rag_adapter.py
    participant SM as state_manager.py

    DA->>IM: get-core-entities / get-aliases
    IM-->>DA: Existing Entity Context
    DA->>DA: AI Extraction & Disambiguation
    DA->>IM: upsert-entity (New/Updated Entities)
    DA->>IM: record-state-change (Attribute History)
    DA->>RA: index-chapter (Scene Vectors)
    DA->>SM: process-chapter (Update state.json progress)
    DA->>DA: Generate Final Processing Report
```
**Sources:** [.claude/agents/data-agent.md:68-81](), [.claude/agents/data-agent.md:160-183](), [.claude/agents/data-agent.md:218-219]()

---

# Page: Quality Checker Agents

# Quality Checker Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/anti-ai-detector.md
- .claude/agents/consistency-checker.md
- .claude/agents/continuity-checker.md
- .claude/agents/dialogue-reality-enforcer.md
- .claude/agents/high-point-checker.md
- .claude/agents/ooc-checker.md
- .claude/scripts/data_modules/style_sampler.py
- .claude/skills/webnovel-write/prompts/chapter-hard-constraints.md

</details>



The Quality Checker Agents are a specialized suite of six asynchronous analysis tools designed to enforce narrative integrity, stylistic consistency, and reader satisfaction. These agents operate during the `/webnovel-review` phase of the writing pipeline, transforming raw chapter content into structured quality reports that gate the final polishing step.

## Agent Suite Overview

The system employs a five-dimensional parallel review architecture. Each agent is specialized in a specific domain of novel quality, ranging from logical consistency to "Cool-Point" density.

### System Architecture & Data Flow

The following diagram illustrates how the Quality Checker Agents interface with the codebase entities and the data layer.

**Diagram: Checker Agent Execution Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        ReviewSkill["/webnovel-review (Skill)"]
        StateMgr["StateManager (state.json)"]
        IndexMgr["IndexManager (index.db)"]
        StyleSampler["StyleSampler.py"]
    end

    subgraph "Quality Checker Agents"
        CC["consistency-checker"]
        OC["ooc-checker"]
        CONT["continuity-checker"]
        AAI["anti-ai-detector"]
        DRE["dialogue-reality-enforcer"]
        HP["high-point-checker"]
    end

    ReviewSkill -->|Invoke| CC & OC & CONT & AAI & DRE & HP
    CC -->|Read| StateMgr
    OC -->|Read| IndexMgr
    HP -->|Analyze| StyleSampler
    AAI -->|Filter| StyleSampler
```
**Sources**: [.claude/agents/consistency-checker.md:19-36](), [.claude/scripts/data_modules/style_sampler.py:158-175](), [.claude/agents/anti-ai-detector.md:168-175]()

---

## 1. consistency-checker (Setting Integrity)
This agent enforces the "Setting as Physics" law. It ensures that the protagonist's power levels, locations, and world-building facts remain consistent with the established state.

### Input/Output Contract
*   **Input**: Chapter range, `state.json` (for current realm/location), and `设定集/` (world bible).
*   **Check Tiers**:
    1.  **Power System**: Verifies that abilities used match the protagonist's current realm in `protagonist_state.power.realm` [.claude/agents/consistency-checker.md:39-60]().
    2.  **Location**: Flags "teleportation" errors where characters move between distant locations without travel descriptions [.claude/agents/consistency-checker.md:61-82]().
    3.  **Entity Matching**: Performs side-by-side comparison between the Outline and Content. Names must match exactly (e.g., "Luoyun Sect" vs "Liuyun Sect") [.claude/agents/consistency-checker.md:101-115]().

**Sources**: [.claude/agents/consistency-checker.md:1-180]()

---

## 2. ooc-checker (Character Integrity)
The Out-Of-Character (OOC) checker prevents character assassination by comparing current behavior against established `角色卡` (Character Cards).

### Grading System
| Level | Definition | Action |
| :--- | :--- | :--- |
| **Minor Deviation** | Slight shift in behavior with explanation. | Flag for additional foreshadowing [.claude/agents/ooc-checker.md:56-75](). |
| **Moderate OOC** | Inconsistent action without setup. | **Mandatory Rewrite**; block pipeline [.claude/agents/ooc-checker.md:76-98](). |
| **Severe OOC** | Opposite of core traits (e.g., high-IQ villain making dumb mistakes). | Critical Failure; immediate rejection [.claude/agents/ooc-checker.md:99-116](). |

**Sources**: [.claude/agents/ooc-checker.md:1-218]()

---

## 3. continuity-checker (Narrative Flow)
Focuses on scene transitions and plot thread management. It ensures that no "hanging" threads are forgotten for more than 15 chapters.

### Key Functions
*   **Foreshadowing Tracker**: Classifies foreshadowing into Short (1-3 chapters), Mid (4-10), and Long-term (10+). Flags risks if long-term hooks remain dormant [.claude/agents/continuity-checker.md:90-116]().
*   **Pacing Drag Check**: Identifies "filler" chapters (e.g., two consecutive chapters of scenery description) and suggests compression [.claude/agents/continuity-checker.md:158-173]().

**Sources**: [.claude/agents/continuity-checker.md:1-255]()

---

## 4. anti-ai-detector (Stylistic Sanitizer)
Identifies and eliminates formulaic AI writing patterns. It uses a pattern-matching algorithm to score "AI-ness" vs "Humanity."

### Detection Logic
1.  **Cliché Patterns**: Scans for phrases like "eyes flashed with complex emotions" or "time seemed to stand still" [.claude/agents/anti-ai-detector.md:73-92]().
2.  **Emotional Depth**: Calculates the ratio of "Shallow Emotion Words" (e.g., "he was angry") to "Concrete Actions" (e.g., "he clenched his fists"). High ratios trigger a failure [.claude/agents/anti-ai-detector.md:111-124]().

**Sources**: [.claude/agents/anti-ai-detector.md:1-182]()

---

## 5. dialogue-reality-enforcer
Enforces human speech patterns by penalizing overly formal or "perfect" dialogue.

### Genre-Specific Constraints
The agent adjusts its "Incompleteness Requirement" based on the project genre:
*   **Level A (Suspense/Dark)**: High frequency of interruptions (`——`) and hesitations (`...`) [.claude/agents/dialogue-reality-enforcer.md:67-70]().
*   **Level C (Xuanhuan/Romance)**: Lower frequency; focuses on emotional tension rather than stuttering [.claude/agents/dialogue-reality-enforcer.md:75-79]().

**Sources**: [.claude/agents/dialogue-reality-enforcer.md:1-275]()

---

## 6. high-point-checker (Cool-Point Engineering)
Analyzes the "Cool-Point" (爽点) density to ensure reader retention.

### Execution Protocol
The agent identifies the **6 Standard Execution Modes** (e.g., Flex & Counter, Underdog Reveal, Villain Downfall) [.claude/agents/high-point-checker.md:23-35]().

**Density Baseline Requirements**:
*   **Every Chapter**: $\ge 1$ Minor Cool-Point.
*   **Every 5 Chapters**: $\ge 1$ Combo Cool-Point (2+ modes).
*   **Every 10-15 Chapters**: $\ge 1$ Milestone (status change) [.claude/agents/high-point-checker.md:36-46]().

**Sources**: [.claude/agents/high-point-checker.md:1-146]()

---

## 7. Style Sampling & Quality Gating
The `StyleSampler` class in `data_modules/style_sampler.py` acts as the final arbiter for high-quality content.

**Diagram: Style Extraction Logic**
```mermaid
graph LR
    subgraph "style_sampler.py"
        Extract["StyleSampler.extract_candidates()"]
        Score["_calculate_quality_score()"]
        AI_Det["_detect_ai_traces()"]
        Dial_Det["_check_dialogue_reality()"]
    end

    Content["Chapter Content"] --> Extract
    Extract --> AI_Det
    Extract --> Dial_Det
    AI_Det & Dial_Det --> Score
    Score -->|Score >= 85| DB[("style_samples.db")]
```

*   **Quality Threshold**: Only chapters with a review score $\ge 85$ are considered for style sampling [.claude/scripts/data_modules/style_sampler.py:173-174]().
*   **Hard Constraints**: Content must pass the `anti-ai-detector` (score $< 30$) and `dialogue-reality-enforcer` (score $> 70$) before being stored as a reference for future chapters [.claude/scripts/data_modules/style_sampler.py:180-188]().

**Sources**: [.claude/scripts/data_modules/style_sampler.py:1-238](), [.claude/skills/webnovel-write/prompts/chapter-hard-constraints.md:1-19]()

---

# Page: Data Layer & Persistence

# Data Layer & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py
- .claude/scripts/data_modules/index_manager.py
- .claude/scripts/data_modules/sql_state_manager.py
- .claude/scripts/data_modules/state_manager.py

</details>



The Webnovel Writer system employs a v5.1 hybrid storage architecture designed to balance human-readability with high-performance querying and large-scale data persistence. This layer manages the "Outline as Law" and "Setting as Physics" principles by ensuring every character, location, and plot thread is tracked across millions of words.

### Hybrid Storage Architecture

The persistence layer is divided into three distinct components, each optimized for a specific data access pattern. The `StateManager` serves as the primary coordinator, synchronizing data between the legacy JSON format and the modern SQLite index.

| Component | File | Primary Role | Implementation Class |
| :--- | :--- | :--- | :--- |
| **State Store** | `state.json` | High-level project status, pacing, and active plot threads. | `StateManager` |
| **Entity Index** | `index.db` | Structured entity data, aliases, state history, and relationships. | `IndexManager` / `SQLStateManager` |
| **Vector Store** | `vectors.db` | Semantic embeddings for RAG-based context retrieval. | `RAGAdapter` |

#### Data Flow and Synchronization
The system uses a "JSON-first, SQLite-backed" approach. Small, frequently accessed project metadata remains in `state.json`, while "heavy" data (like entity lists and state changes) is migrated to `index.db` to prevent performance degradation as the novel grows [.claude/scripts/data_modules/state_manager.py:11-14]().

**Storage Interaction Diagram**
```mermaid
graph TD
    subgraph "Data_Layer_Interface"
        SM["StateManager"]
        SSM["SQLStateManager"]
        RA["RAGAdapter"]
    end

    subgraph "Physical_Storage"
        SJ[("state.json")]
        IDB[("index.db")]
        VDB[("vectors.db")]
    end

    SM -- "Atomic Writes (filelock)" --> SJ
    SM -- "Syncs Heavy Data" --> SSM
    SSM -- "CRUD Operations" --> IDB
    RA -- "Semantic Search" --> VDB
    
    SM -- "Retrieves Global Progress" --> SJ
    SSM -- "Queries Entity Details" --> IDB
```
Sources: [.claude/scripts/data_modules/state_manager.py:81-128](), [.claude/scripts/data_modules/sql_state_manager.py:44-90]()

---

### 4.1 State Management (state.json)
The `StateManager` class manages the `state.json` file, which acts as the "Source of Truth" for the project's current status. It handles the `protagonist_state`, `strand_tracker` (pacing), and `plot_threads` [.claude/scripts/data_modules/state_manager.py:133-166](). To prevent data corruption during parallel agent execution, it implements a file-locking concurrency model with atomic writes via `security_utils` [.claude/scripts/data_modules/state_manager.py:196-205]().

For details, see [State Management (state.json & StateManager)](#4.1).

### 4.2 Entity Index (index.db)
The `IndexManager` maintains a SQLite database (`index.db`) containing relational data that is too bulky for JSON. This includes the `entities`, `aliases`, `appearances`, and `relationships` tables [.claude/scripts/index_manager.py:100-210](). The `SQLStateManager` provides a high-level API for the Data Agent to record incremental changes and for the Context Agent to perform complex entity resolution [.claude/scripts/data_modules/sql_state_manager.py:101-137]().

For details, see [Entity Index (index.db & IndexManager)](#4.2).

### 4.3 RAG System (vectors.db)
Semantic persistence is handled by the RAG (Retrieval-Augmented Generation) system. It uses a `vectors.db` (typically FAISS or similar via `rag_adapter`) to store embeddings of every scene. The `EmbeddingAPIClient` interacts with external providers (OpenAI or Modal) to generate these embeddings [.claude/scripts/data_modules/api_client.py:38-43](). Retrieval utilizes a hybrid RRF (Reciprocal Rank Fusion) approach combining BM25 keyword matching with vector similarity [.claude/scripts/data_modules/config.py:146-149]().

For details, see [RAG System (vectors.db & Embedding/Rerank APIs)](#4.3).

### 4.4 Entity Linking & Reporting
This component bridges the raw data in the databases to actionable insights for the agents. The `EntityLinker` disambiguates mentions in new text against the `aliases` table in `index.db` [.claude/scripts/data_modules/sql_state_manager.py:176-182](). The `ArchiveManager` and `StatusReporter` use the stored data to generate health reports, such as character "heatmaps" and foreshadowing urgency scores based on the `foreshadowing_urgency_threshold_show` configuration [.claude/scripts/data_modules/config.py:178-190]().

For details, see [Entity Linking, Archiving & Status Reporting](#4.4).

---

### Code Entity Mapping
The following diagram maps high-level storage concepts to the specific Python classes and database schemas used in the implementation.

**Natural Language to Code Entity Space**
```mermaid
classDiagram
    class StateManager {
        +save_state()
        +load_state()
        -_pending_entity_patches
        -_lock_path
    }
    class SQLStateManager {
        +upsert_entity(EntityData)
        +record_state_change()
        +get_core_entities()
    }
    class IndexManager {
        +_init_db()
        +register_alias()
        +get_entities_by_type()
    }
    class EmbeddingAPIClient {
        +embed(texts)
        +embed_batch()
    }

    StateManager ..> SQLStateManager : "v5.1 delegation"
    SQLStateManager --> IndexManager : "SQL execution"
    IndexManager --|> SQLite_Tables : "chapters, entities, aliases"
    EmbeddingAPIClient --|> Vector_Store : "vectors.db"
```
Sources: [.claude/scripts/data_modules/state_manager.py:80-118](), [.claude/scripts/data_modules/sql_state_manager.py:44-98](), [.claude/scripts/data_modules/index_manager.py:93-100](), [.claude/scripts/data_modules/api_client.py:38-50]()

---

# Page: State Management (state.json & StateManager)

# State Management (state.json & StateManager)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/archive_manager.py
- .claude/scripts/data_modules/index_manager.py
- .claude/scripts/data_modules/sql_state_manager.py
- .claude/scripts/data_modules/state_manager.py
- .claude/scripts/data_modules/tests/test_data_modules.py
- .claude/scripts/init_project.py
- .claude/scripts/status_reporter.py

</details>



This page documents the state management system of Webnovel Writer. As of version 5.1, the system utilizes a hybrid architecture where `state.json` serves as a high-level "Source of Truth" for narrative pacing and progress, while detailed entity and relationship data are offloaded to a SQLite-based `index.db` for performance and scalability.

## StateManager Class

The `StateManager` class is the primary interface for reading and updating the project's state. It ensures data integrity across parallel agent processes and handles the synchronization between the JSON state and the SQLite index.

### Key Responsibilities
- **Schema Enforcement**: Ensures `state.json` contains required fields like `project_info`, `progress`, and `strand_tracker` [[.claude/scripts/data_modules/state_manager.py:133-165]]().
- **Concurrency Control**: Implements a file-locking mechanism using `.lock` files to prevent "read-modify-write" race conditions during multi-agent operations [[.claude/scripts/data_modules/state_manager.py:196-205]]().
- **Atomic Writes**: Uses `atomic_write_json` to ensure that state files are never left in a corrupted state if a write is interrupted [[.claude/scripts/data_modules/state_manager.py:27-30]]().
- **SQLite Synchronization**: Manages the `SQLStateManager` to mirror entity updates and state changes into `index.db` [[.claude/scripts/data_modules/state_manager.py:99-107]]().

### Implementation Diagram: State Update Flow
The following diagram illustrates how `StateManager` handles an update (e.g., from a Data Agent) and propagates it to both persistence layers.

**State Update Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DataAgent"] -- "process_chapter_result()" --> B["StateManager"]
        B -- "acquire lock" --> C["filelock (.state.json.lock)"]
        B -- "read latest" --> D["read_json_safe()"]
        B -- "merge patches" --> E["_pending_entity_patches"]
        E -- "sync" --> F["SQLStateManager"]
        F -- "SQL INSERT/UPDATE" --> G["index.db (SQLite)"]
        B -- "atomic write" --> H["state.json"]
        H -- "release lock" --> C
    end

    subgraph "Natural Language Space"
        I["Chapter Content"] --> J["Extracted Entities/Events"]
        J --> A
    end
```
Sources: [[.claude/scripts/data_modules/state_manager.py:80-128]](), [[.claude/scripts/data_modules/state_manager.py:196-216]]()

---

## state.json Schema

The `state.json` file is kept lean (typically < 5KB) to ensure fast I/O during the writing loop. It tracks the "macro" state of the novel.

| Field | Description | Sub-fields |
| :--- | :--- | :--- |
| `project_info` | Metadata about the novel | `title`, `genre`, `target_words` |
| `progress` | Current writing status | `current_chapter`, `total_words`, `last_updated` |
| `protagonist_state` | Real-time status of the lead | `name`, `power (realm/layer)`, `location` |
| `strand_tracker` | Pacing & Strand Weave data | `current_dominant`, `last_quest_chapter`, `history` |
| `plot_threads` | Active narrative hooks | `active_threads`, `foreshadowing` |

### Protagonist Synchronization
The `protagonist_state` is a specialized subset of the state used to provide immediate context to the `Context Agent`. While other characters are retrieved from the SQLite index via RAG, the protagonist's current `realm` and `location` are always available in the JSON for zero-latency injection into writer prompts [[.claude/scripts/init_project.py:103-110]]().

Sources: [[.claude/scripts/data_modules/state_manager.py:133-165]](), [[.claude/scripts/init_project.py:60-91]]()

---

## Concurrency & Persistence Model

### File-Locking Concurrency
When multiple agents (e.g., a Reviewer and a Data Extractor) attempt to update the state, `StateManager` uses a `filelock` on `state.json.lock`. The process is:
1. **Lock**: Acquire the filesystem lock.
2. **Reload**: Read the most recent version of `state.json` from disk to capture changes made by other processes.
3. **Patch**: Apply only the incremental changes (pending patches) stored in the current instance.
4. **Commit**: Write the file atomically and release the lock.

### v5.1 Data Migration
To prevent `state.json` from growing indefinitely (which would slow down the system in 500+ chapter novels), large data collections are moved to `index.db` [[.claude/scripts/data_modules/index_manager.py:152-209]]():
- **Entities**: Moved from `entities_v3` to the `entities` table.
- **Aliases**: Moved from `alias_index` to the `aliases` table (supporting 1-to-many mappings).
- **Relationships**: Moved to the `relationships` table.
- **State Changes**: Historical logs moved to the `state_changes` table.

### Data Flow: Hybrid Storage
```mermaid
graph LR
    subgraph "StateManager (JSON Interface)"
        S1["Progress Tracking"]
        S2["Strand Pacing"]
        S3["Protagonist Snapshot"]
    end

    subgraph "SQLStateManager (SQLite Interface)"
        DB1[("entities table")]
        DB2[("aliases table")]
        DB3[("relationships table")]
    end

    S1 -- "mirrors" --> DB1
    S3 -- "synced from" --> DB1
    
    style S1 stroke-dasharray: 5 5
    style DB1 stroke-width:2px
```
Sources: [[.claude/scripts/data_modules/state_manager.py:11-14]](), [[.claude/scripts/data_modules/index_manager.py:152-209]](), [[.claude/scripts/data_modules/sql_state_manager.py:44-50]]()

---

## Archive & Maintenance

The `ArchiveManager` prevents performance degradation by pruning `state.json` and `index.db`.

### Archiving Rules
- **Characters**: Secondary or "decoration" tier characters who haven't appeared for >50 chapters are marked as `is_archived` in SQLite or moved to `archive/characters.json` [[.claude/scripts/archive_manager.py:149-160]]().
- **Foreshadowing**: Resolved plot threads (status = "已回收") are moved to `archive/plot_threads.json` after 20 chapters [[.claude/scripts/archive_manager.py:192-200]]().
- **Reports**: Old review reports are moved to `archive/reviews.json` after 50 chapters [[.claude/scripts/archive_manager.py:16]]().

### Status Reporting
The `StatusReporter` reads the current state to generate a `health_report.md`. It calculates:
- **Character Heatmaps**: Based on `last_appearance` in `index.db` [[.claude/scripts/status_reporter.py:46-52]]().
- **Strand Distribution**: Validates if the `strand_tracker` history matches the target ratios (Quest/Fire/Constellation) [[.claude/scripts/status_reporter.py:33-35]]().

Sources: [[.claude/scripts/archive_manager.py:63-100]](), [[.claude/scripts/status_reporter.py:124-150]]()

---

# Page: Entity Index (index.db & IndexManager)

# Entity Index (index.db & IndexManager)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/references/entity-management-spec.md
- .claude/scripts/data_modules/entity_linker.py
- .claude/scripts/data_modules/index_manager.py
- .claude/scripts/data_modules/sql_state_manager.py
- .claude/scripts/data_modules/state_manager.py
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-query/references/tag-specification.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md

</details>



This page documents the central indexing and entity persistence layer of the Webnovel Writer system. In version 5.1, the system transitioned from a JSON-heavy storage model to a hybrid architecture where bulk data—including entities, aliases, relationships, and scene metadata—is stored in a SQLite database (`index.db`), while `state.json` is reserved for lightweight progress tracking.

## 1. Storage Architecture (v5.1)

The `index.db` serves as the primary relational store for the project. This shift solves the "token explosion" problem where a massive `state.json` would exceed LLM context limits during pre-writing assembly.

### 1.1 index.db Schema Definition
The database is initialized with several key tables designed to support entity resolution and narrative consistency.

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `entities` | Master record for all story elements. | `id`, `type`, `canonical_name`, `tier`, `current_json`, `is_protagonist` |
| `aliases` | Maps various mentions/nicknames to entity IDs. | `alias`, `entity_id`, `entity_type` |
| `appearances` | Tracks which entities appear in which chapters. | `entity_id`, `chapter`, `mentions`, `confidence` |
| `scenes` | Granular index of chapter subdivisions. | `chapter`, `scene_index`, `start_line`, `end_line`, `summary` |
| `chapters` | Metadata for full chapters. | `chapter`, `title`, `word_count`, `summary` |
| `state_changes` | Audit log of attribute changes (e.g., level up). | `entity_id`, `field`, `old_value`, `new_value`, `chapter` |
| `relationships` | Tracks connections between entities. | `from_entity`, `to_entity`, `type`, `description`, `chapter` |

**Sources:**
- [.claude/scripts/data_modules/index_manager.py:100-210]()
- [.claude/references/entity-management-spec.md:37-86]()

### 1.2 Data Flow: Code to Database
The following diagram illustrates how high-level narrative concepts are translated into the `index.db` relational structure by the `Data Agent`.

**Diagram: Narrative to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Chapter Text)"
        TEXT["'Xiao Yan broke through to the Dou Shi realm at the Misty Cloud Sect.'"]
    end

    subgraph "Code Entity Space (Data Agent & IndexManager)"
        DA["DataAgent.extract_entities()"]
        IM["IndexManager.upsert_entity()"]
        SC["IndexManager.record_state_change()"]
        
        DB_E[("index.db: entities table")]
        DB_A[("index.db: aliases table")]
        DB_CH[("index.db: state_changes table")]
    end

    TEXT --> DA
    DA -- "Identify 'Xiao Yan'" --> IM
    DA -- "Identify 'Misty Cloud Sect'" --> IM
    DA -- "Detect 'Breakthrough'" --> SC

    IM --> DB_E
    IM --> DB_A
    SC --> DB_CH
```
**Sources:**
- [.claude/scripts/data_modules/index_manager.py:93-130]()
- [.claude/references/entity-management-spec.md:102-132]()

---

## 2. Manager APIs

The system provides two primary classes for interacting with the index: `IndexManager` (low-level SQL operations) and `SQLStateManager` (high-level entity logic).

### 2.1 IndexManager
`IndexManager` handles the raw SQLite lifecycle, including table initialization and indexed lookups.

- **`_init_db()`**: Ensures all tables and indexes (e.g., `idx_entities_type`, `idx_aliases_alias`) exist [[.claude/scripts/data_modules/index_manager.py:100-220]()]
- **`upsert_entity(meta: EntityMeta)`**: Performs a `REPLACE INTO` on the entities table [[.claude/scripts/data_modules/index_manager.py:230-250]()]
- **`get_entities_by_alias(alias: str)`**: Supports "One-to-Many" alias resolution, returning all potential entity matches for a given name [[.claude/scripts/data_modules/index_manager.py:280-300]()]

### 2.2 SQLStateManager
`SQLStateManager` provides a compatibility layer that mimics the old `StateManager` (JSON) API but redirects writes to SQLite.

- **`upsert_entity(entity: EntityData)`**: Orchestrates the writing of the entity record while simultaneously registering the `canonical_name` and all provided `aliases` into the `aliases` table [[.claude/scripts/data_modules/sql_state_manager.py:101-137]()]
- **`record_state_change(...)`**: Records delta updates with reasons and chapter timestamps for historical tracking [[.claude/scripts/data_modules/sql_state_manager.py:190-212]()]
- **`get_core_entities()`**: Filters the database for entities where `tier` is '核心' (Core) or '重要' (Important), or `is_protagonist` is true [[.claude/scripts/data_modules/sql_state_manager.py:154-163]()]

**Sources:**
- [.claude/scripts/data_modules/index_manager.py:93-100]()
- [.claude/scripts/data_modules/sql_state_manager.py:44-98]()

---

## 3. Entity Logic & Rules

### 3.1 Entity Tiers
Entities are categorized by their narrative importance, which dictates how they are retrieved by the `Context Agent` during pre-writing.

| Tier | Name (CN) | Description | Retrieval Logic |
|------|-----------|-------------|-----------------|
| **Core** | 核心 | Primary characters/locations. | Always loaded into context. |
| **Important** | 重要 | Significant supporting elements. | Always loaded into context. |
| **Side** | 支线 | Recurring elements. | Loaded if mentioned in recent chapters. |
| **Decor** | 装饰 | One-off flavor elements. | Loaded only via specific RAG hits. |

**Sources:**
- [.claude/references/entity-management-spec.md:45-46]()
- [.claude/skills/webnovel-query/references/tag-specification.md:33-37]()

### 3.2 ID Generation Rules
To ensure uniqueness and maintainability, entity IDs follow a strict pinyin-based generation logic implemented in the `Data Agent` and specified in the management spec.

1. **Prefixes**: 
   - Items: `item_`
   - Locations: `loc_`
   - Factions: `faction_`
   - Skills: `skill_`
   - Characters: No prefix.
2. **Format**: Lowercase pinyin with spaces removed.
3. **Collision**: Append numeric suffixes (e.g., `xiaoyan_1`) if the base ID exists.

**Sources:**
- [.claude/references/entity-management-spec.md:202-230]()

---

## 4. Entity Linking & Disambiguation

The `EntityLinker` module bridges the gap between raw text mentions and the `index.db` IDs.

### 4.1 Disambiguation Pipeline
When the `Data Agent` extracts a mention, it uses the following confidence-based logic:

- **Confidence > 0.8**: Automatic adoption; the mention is linked to the ID in `index.db`.
- **Confidence 0.5 - 0.8**: Adopted, but a warning is logged to `state.json` (`disambiguation_warnings`).
- **Confidence < 0.5**: Marked for manual review in `state.json` (`disambiguation_pending`).

**Diagram: Entity Linking Data Flow**
```mermaid
graph LR
    subgraph "Data Agent Extraction"
        MENTION["Mention: 'The Sect Leader'"]
    end

    subgraph "EntityLinker.py"
        LOOKUP["lookup_alias_all()"]
        EVAL["evaluate_confidence()"]
    end

    subgraph "index.db"
        AL_TAB[("aliases table")]
    end

    subgraph "state.json"
        WARN["disambiguation_warnings"]
    end

    MENTION --> LOOKUP
    LOOKUP -- "Query" --> AL_TAB
    AL_TAB -- "Multiple Matches" --> EVAL
    EVAL -- "Low Confidence" --> WARN
```

**Sources:**
- [.claude/scripts/data_modules/entity_linker.py:75-89]()
- [.claude/references/entity-management-spec.md:114-118]()
- [.claude/scripts/data_modules/state_manager.py:171-175]()

### 4.2 SQLite Sync Mechanism
The `StateManager` (responsible for `state.json`) maintains a reference to `SQLStateManager`. During the `save_state()` operation, any pending entity updates or state changes gathered during the chapter generation process are flushed to `index.db` to ensure atomicity between the JSON and SQL layers.

**Sources:**
- [.claude/scripts/data_modules/state_manager.py:101-107]()
- [.claude/scripts/data_modules/state_manager.py:119-127]()

---

# Page: RAG System (vectors.db & Embedding/Rerank APIs)

# RAG System (vectors.db & Embedding/Rerank APIs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py

</details>



The RAG (Retrieval-Augmented Generation) system provides the semantic memory for the Webnovel Writer. It enables the Context Agent to retrieve relevant historical scenes, character interactions, and plot points to ensure narrative continuity. The system uses a hybrid retrieval approach combining BM25 keyword matching with vector-based semantic search, followed by a re-ranking phase to prioritize the most relevant context.

### System Architecture & Data Flow

The RAG system is built upon three primary components: the `vectors.db` storage, the `RAGAdapter` interface, and the `EmbeddingAPIClient`/`RerankAPIClient` for external model interactions.

#### RAG Retrieval Pipeline
This diagram illustrates the flow from a natural language query to the final ranked results, mapping system components to code entities.

```mermaid
graph TD
    Query["User/Agent Query"] --> RAGAdapter["RAGAdapter.search()"]
    
    subgraph "Hybrid Retrieval Phase"
        RAGAdapter --> BM25["BM25 (SQLite FTS5)"]
        RAGAdapter --> VectorSearch["Vector Search (vectors.db)"]
        BM25 --> BM25Results["Top K BM25 Candidates"]
        VectorSearch --> VectorResults["Top K Vector Candidates"]
    end

    BM25Results --> RRF["RRF Fusion (Reciprocal Rank Fusion)"]
    VectorResults --> RRF
    
    RRF --> Candidates["Merged Candidates"]
    
    subgraph "Re-ranking Phase"
        Candidates --> Reranker["RerankAPIClient.rerank()"]
        Reranker --> OpenAI["Mode: openai (Jina/Cohere)"]
        Reranker --> Modal["Mode: modal (Custom)"]
        Reranker --> Embedding["Mode: embedding (Cosine Similarity)"]
    end
    
    OpenAI --> FinalResults["Ranked Scene Contexts"]
    Modal --> FinalResults
    Embedding --> FinalResults
    
    FinalResults --> Output["ContextPackBuilder"]
```
**Sources:** [.claude/scripts/data_modules/rag_adapter.py:10-45](), [.claude/scripts/data_modules/api_client.py:230-260]()

---

### Vector Database (vectors.db)

The `vectors.db` is a specialized SQLite database used to store high-dimensional embeddings of scene slices. While the primary entity metadata resides in `index.db`, `vectors.db` focuses on the mathematical representation of text for semantic search.

*   **Scene Slicing:** Large chapters are broken down into smaller, semantically coherent scenes during the data extraction phase by the `Data Agent` [.claude/scripts/data_modules/config.py:155-158]().
*   **Storage Schema:** It maps `scene_id` to its corresponding embedding vector (stored as a BLOB) and the raw text snippet [.claude/scripts/data_modules/rag_adapter.py:80-100]().
*   **Indexing:** It supports pre-filtering based on BM25 candidates or recent chapters to optimize search performance in large projects [.claude/scripts/data_modules/config.py:151-154]().

**Sources:** [.claude/scripts/data_modules/config.py:92-94](), [.claude/scripts/data_modules/rag_adapter.py:50-75]()

---

### API Clients: Embedding & Reranking

The system interacts with external AI services via the `EmbeddingAPIClient` and `RerankAPIClient`. These clients support multiple modes to accommodate different infrastructure setups (local, cloud, or hybrid).

#### Embedding API Client
The `EmbeddingAPIClient` handles the conversion of text into vectors. It supports:
*   **OpenAI Compatible:** Standard `/v1/embeddings` endpoints (e.g., ModelScope, OpenAI) [[.claude/scripts/data_modules/api_client.py:72-78]()].
*   **Modal Custom:** Custom endpoints for specialized deployments [[.claude/scripts/data_modules/api_client.py:79-81]()].
*   **Batching:** Automatic batching of texts to respect provider limits and improve throughput [[.claude/scripts/data_modules/api_client.py:184-190]()].

#### Rerank API Client (Three Modes)
The system supports three distinct reranking strategies configured via `rerank_api_type` [[.claude/scripts/data_modules/config.py:123-126]()]:

| Mode | Description | Code Implementation |
| :--- | :--- | :--- |
| `openai` | Uses standard rerank providers like Jina AI or Cohere via `/v1/rerank`. | `RerankAPIClient._rerank_openai()` |
| `modal` | Uses a custom JSON structure for Modal-hosted rerankers. | `RerankAPIClient._rerank_modal()` |
| `embedding` | **Default.** Calculates cosine similarity between the query embedding and candidate embeddings locally. No separate Rerank API needed. | `RerankAPIClient._rerank_by_embedding()` |

**Sources:** [.claude/scripts/data_modules/api_client.py:6-18](), [.claude/scripts/data_modules/api_client.py:240-300]()

---

### Hybrid Retrieval & RRF Fusion

To maximize retrieval accuracy, the system employs **Reciprocal Rank Fusion (RRF)** to combine results from two different search methodologies.

1.  **BM25 (Keyword):** Effective for finding specific names, unique items, or technical terms.
2.  **Vector (Semantic):** Effective for finding themes, emotional tones, or conceptually related scenes.

The fusion score is calculated as:
$Score(d) = \sum_{r \in R} \frac{1}{k + r(d)}$
Where $r(d)$ is the rank of document $d$ in result set $R$, and $k$ is a constant (default 60) [[.claude/scripts/data_modules/config.py:149-150]()].

**Sources:** [.claude/scripts/data_modules/rag_adapter.py:210-245](), [.claude/scripts/data_modules/config.py:146-150]()

---

### Scene Slicing Pipeline

When a chapter is completed, the `Data Agent` processes the text through the scene slicing pipeline before indexing.

```mermaid
graph LR
    subgraph "Code Entity: Data Agent"
        Chapter["Raw Chapter Text"] --> Slicer["Scene Slicer"]
        Slicer --> Slices["Scene Fragments (500-1000 chars)"]
    end

    subgraph "Code Entity: EmbeddingAPIClient"
        Slices --> Batcher["embed_batch()"]
        Batcher --> API["External API (Qwen/OpenAI)"]
        API --> Vectors["Vector List"]
    end

    subgraph "Persistence"
        Vectors --> VDB["vectors.db (BLOB)"]
        Slices --> VDB
    end
```

**Implementation Details:**
*   **Confidence Thresholds:** The system uses `extraction_confidence_high` (0.8) and `extraction_confidence_medium` (0.5) to decide which extracted entities and scenes are reliable enough for RAG indexing [[.claude/scripts/data_modules/config.py:156-157]()].
*   **Concurrency:** Embedding operations are performed with a default concurrency of 64 to speed up indexing of long novels [[.claude/scripts/data_modules/config.py:133-135]()].

**Sources:** [.claude/scripts/data_modules/config.py:133-158](), [.claude/scripts/data_modules/api_client.py:184-210]()

---

# Page: Entity Linking, Archiving & Status Reporting

# Entity Linking, Archiving & Status Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/archive_manager.py
- .claude/scripts/data_modules/entity_linker.py
- .claude/scripts/data_modules/tests/test_data_modules.py
- .claude/scripts/init_project.py
- .claude/scripts/status_reporter.py
- .claude/skills/webnovel-query/references/tag-specification.md

</details>



This page documents the auxiliary data management systems that ensure long-term stability and narrative coherence for webnovels exceeding 2 million words. It covers the disambiguation of entities during extraction, the automated pruning of the runtime state to prevent performance degradation, and the generation of health reports to track narrative pacing and consistency.

## 1. EntityLinker: Disambiguation Pipeline

The `EntityLinker` is a core component of the **Data Agent** pipeline. Its primary role is to map "mentions" (textual references in a chapter) to unique "Entity IDs" stored in the `index.db` SQLite database [[.claude/scripts/data_modules/entity_linker.py:4-15]]().

### Implementation & Logic
The system supports a one-to-many alias mapping, allowing the same name (e.g., "Elder Zhang") to potentially refer to different entities, which are then resolved based on type or context [[.claude/scripts/data_modules/tests/test_data_modules.py:51-62]]().

- **Alias Management**: Since v5.1, aliases are stored in the `aliases` table of `index.db` rather than `state.json` [[.claude/scripts/data_modules/entity_linker.py:11-14]]().
- **Confidence Scoring**: The linker evaluates AI extraction results against three thresholds defined in `DataModulesConfig` [[.claude/scripts/data_modules/entity_linker.py:75-89]]():
    - **High (auto)**: Automatically adopted.
    - **Medium (warn)**: Adopted but adds a warning to `state.json`.
    - **Low (manual)**: Rejected; requires manual intervention via the `disambiguation_pending` queue [[.claude/scripts/init_project.py:70]]().

### Data Flow: Entity Resolution
The following diagram illustrates how a mention in natural language is resolved to a code entity ID.

**Mention to Entity ID Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Text Mention: 'Little Yan'"]
    end

    subgraph "Code Entity Space (EntityLinker)"
        B["EntityLinker.lookup_alias('Little Yan')"]
        C{"IndexManager.get_entities_by_alias()"}
        D["SQLite: index.db (aliases table)"]
    end

    subgraph "Resolution Logic"
        E{"Confidence Evaluation"}
        F["Action: 'auto' (Adopt)"]
        G["Action: 'manual' (Queue)"]
    end

    A --> B
    B --> C
    C --> D
    D --> C
    C --> E
    E -- "Score > 0.8" --> F
    E -- "Score < 0.4" --> G
    F --> H["Update index.db (appearances)"]
    G --> I["state.json (disambiguation_pending)"]
```
Sources: [[.claude/scripts/data_modules/entity_linker.py:35-62]](), [[.claude/scripts/data_modules/entity_linker.py:75-114]](), [[.claude/scripts/init_project.py:69-70]]()

---

## 2. ArchiveManager: State Pruning

To maintain a slim `state.json` (ideally < 5KB), the `ArchiveManager` prunes inactive data into the `.webnovel/archive/` directory [[.claude/scripts/archive_manager.py:5-16]]().

### Archiving Strategy
The manager monitors several thresholds to trigger "intelligent archiving":
- **Inactive Characters**: Secondary characters (tier: "支线" or "装饰") who have not appeared for >50 chapters are moved to `archive/characters.json` [[.claude/scripts/archive_manager.py:14-16, 95]]().
- **Resolved Foreshadowing**: Plot threads marked as "Resolved" (已回收) for >20 chapters are moved to `archive/plot_threads.json` [[.claude/scripts/archive_manager.py:15, 96]]().
- **Old Reviews**: Quality reports older than 50 chapters are moved to `archive/reviews.json` [[.claude/scripts/archive_manager.py:16, 97]]().

### Key Functions
- `check_trigger_conditions()`: Checks if `state.json` exceeds 1.0MB or if the chapter count is a multiple of 10 [[.claude/scripts/archive_manager.py:130-147]]().
- `identify_inactive_characters()`: Queries `IndexManager` to find entities whose `last_appearance` is significantly lower than the `current_chapter` [[.claude/scripts/archive_manager.py:149-190]]().
- `atomic_write_json()`: Ensures that state pruning does not result in data loss during a crash [[.claude/scripts/archive_manager.py:111-115]]().

Sources: [[.claude/scripts/archive_manager.py:63-100]](), [[.claude/scripts/archive_manager.py:149-162]]()

---

## 3. StatusReporter: Health Reporting

The `StatusReporter` provides a "macro view" of the novel's health, generating a Markdown report at `.webnovel/health_report.md` [[.claude/scripts/status_reporter.py:5-19]]().

### Analysis Metrics
| Metric | Implementation Logic | Code Reference |
| :--- | :--- | :--- |
| **Character Heatmap** | Tracks "dropped" characters based on absence duration. | [[.claude/scripts/status_reporter.py:46-52]]() |
| **Foreshadowing Urgency** | Calculates a score based on tier (Core/Side) and chapters elapsed since burial. | [[.claude/scripts/status_reporter.py:54-60]]() |
| **Strand Weave Pacing** | Analyzes the ratio of Quest/Fire/Constellation strands across the last 50 chapters. | [[.claude/scripts/status_reporter.py:33-34]]() |
| **Cool-Point Density** | Visualizes high-point frequency using ASCII bar charts. | [[.claude/scripts/status_reporter.py:61-69]]() |

### Implementation Details
The reporter scans chapter files and extracts metadata from the "Chapter Statistics" (本章统计) block found at the end of generated chapters [[.claude/scripts/status_reporter.py:139-150]](). It uses `IndexManager` to fetch character appearances and relationships for Mermaid diagram generation [[.claude/scripts/status_reporter.py:173-189]]().

**Status Reporting Data Flow**
```mermaid
graph TD
    subgraph "Data Sources"
        DB1[("index.db (SQLite)")]
        JSON1["state.json"]
        MD1["Chapter Files (*.md)"]
    end

    subgraph "StatusReporter Logic"
        SR["StatusReporter.scan_chapters()"]
        EX["_extract_stats_field()"]
        IM["IndexManager.get_entities_by_type()"]
    end

    subgraph "Output: health_report.md"
        REP1["Mermaid: Character Relation Graph"]
        REP2["Table: Foreshadowing Urgency"]
        REP3["Chart: Strand Distribution"]
    end

    MD1 --> EX
    EX --> SR
    DB1 --> IM
    IM --> SR
    JSON1 --> SR
    SR --> REP1
    SR --> REP2
    SR --> REP3
```
Sources: [[.claude/scripts/status_reporter.py:124-138]](), [[.claude/scripts/status_reporter.py:162-210]](), [[.claude/scripts/status_reporter.py:71-79]]()

---

## 4. Manual Tagging & Override

While the **Data Agent** automates extraction, users can manually override or assist the linker using XML tags in chapter comments [[.claude/skills/webnovel-query/references/tag-specification.md:10-15]]().

- `<entity-alias>`: Manually links a specific alias to an ID [[.claude/skills/webnovel-query/references/tag-specification.md:24]]().
- `<entity-update>`: Directly modifies entity attributes (e.g., `realm`, `location`) in the database [[.claude/skills/webnovel-query/references/tag-specification.md:25]]().
- `tier` attribute: Explicitly sets the importance level (Core/Side/Decorative) which influences the `ArchiveManager` and `StatusReporter` logic [[.claude/skills/webnovel-query/references/tag-specification.md:33-36]]().

Sources: [[.claude/skills/webnovel-query/references/tag-specification.md:19-56]]()

---

# Page: Web UI: Frontend & Backend

# Web UI: Frontend & Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/__pycache__/main.cpython-310.pyc
- backend/main.py
- backend/requirements.txt
- backend/routers/__init__.py
- backend/routers/__pycache__/__init__.cpython-310.pyc
- backend/routers/__pycache__/characters.cpython-310.pyc
- backend/routers/__pycache__/outlines.cpython-310.pyc
- backend/services/ai_service.py
- backend/services/skill_executor.py
- frontend/src/views/ProjectView.vue

</details>



The Webnovel Writer Web UI provides a modern, graphical interface for managing the long-form creative writing process. It is built as a decoupled application featuring a **FastAPI** backend and a **Vue 3** frontend. This system bridges the gap between the natural language "Skills" (defined in the `.claude/skills` directory) and a structured workspace for the author.

## Architecture Overview

The application follows a two-layer routing architecture. The backend serves as a proxy and coordinator, while the frontend manages complex state transitions between project selection and the active writing workspace.

### System Bridge: Skills to Web API
The core innovation of the Web UI is the `SkillExecutor` class. It allows the FastAPI backend to programmatically invoke the same `.claude` slash-command workflows used in the CLI, ensuring consistency across both interfaces.

| Component | Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Frontend** | User Interface & Workspace State | `ProjectStore`, `WorkspaceLayout`, `Axios Client` |
| **Backend** | API Routing & Skill Execution | `SkillExecutor`, `ProjectsManager`, `AIService` |
| **Skills Layer** | Business Logic & LLM Workflows | `/webnovel-plan`, `/webnovel-write`, `/webnovel-review` |

### Code-to-System Mapping
The following diagram illustrates how web requests are routed through the backend to trigger the underlying writing skills.

**Web-to-Skill Request Flow**
```mermaid
graph TD
    subgraph "Frontend Space (Vue/Vite)"
        UI["WorkspaceView.vue"] -- "POST /api/chapters/write" --> AX["api/index.js (Axios)"]
    end

    subgraph "Backend Space (FastAPI)"
        R["routers/chapters.py"] -- "calls" --> SE["SkillExecutor.py"]
        SE -- "invokes" --> CL["Skill: /webnovel-write"]
        SE -- "uses" --> AI["AIService.py"]
    end

    subgraph "Data & Skill Space"
        CL -- "reads/writes" --> ST["state.json"]
        CL -- "queries" --> RAG["vectors.db"]
        AI -- "requests" --> LLM["OpenAI/Claude API"]
    end
```
Sources: [backend/main.py:14-38](), [backend/services/skill_executor.py:43-49](), [frontend/src/views/ProjectView.vue:6-10]()

---

## Backend API (FastAPI)

The backend is organized into functional routers that map directly to the system's data modules. It manages multi-project registration via the `ProjectsManager` and handles long-running AI tasks using Server-Sent Events (SSE) for real-time feedback in the UI.

### Key Services
*   **SkillExecutor**: The bridge that executes `.claude/skills` logic within the Python environment [backend/services/skill_executor.py:43-45]().
*   **AIService**: A centralized wrapper for OpenAI-compatible APIs, supporting both standard and streaming completions [backend/services/ai_service.py:19-25]().
*   **ProjectsManager**: Manages the registry of webnovel projects and handles project-level configuration [backend/main.py:32]().

For detailed documentation on the API endpoints and service logic, see **[Backend API (FastAPI)](#5.1)**.

Sources: [backend/main.py:14-38](), [backend/services/skill_executor.py:1-40]()

---

## Frontend Application (Vue/Vite)

The frontend is a Single Page Application (SPA) built with **Vue 3**, **Vite**, and **Pinia**. It features a "Premium Redesign" focused on a high-density information workspace suitable for professional writers.

### Two-Layer Routing
The frontend uses a hierarchical routing strategy:
1.  **Project Selector (HomeView)**: Users select an existing project or initialize a new one via the `ProjectView` [frontend/src/views/ProjectView.vue:2-10]().
2.  **Workspace (WorkspaceLayout)**: Once a project is active, the UI switches to a sidebar-driven workspace containing the Dashboard, Outline Editor, Writing Room, and Entity Manager.

### Main Workspace Views
*   **Dashboard**: Project health and progress overview.
*   **Outline View**: Tree-based management of volumes and chapters [backend/routers/outlines.py:28-38]().
*   **Write View**: The primary editor where `webnovel-write` is triggered.
*   **Entity Manager**: Interface for the `CharacterLibrary` and world-building files [backend/routers/characters.py:2-5]().

For details on frontend components, stores, and the UI architecture, see **[Frontend Application (Vue/Vite)](#5.2)**.

Sources: [frontend/src/views/ProjectView.vue:12-30](), [backend/routers/outlines.py:28-38]()

---

## Workspace Integration Diagram

This diagram shows how the `ProjectStore` acts as the source of truth for the frontend, synchronizing with the backend routers.

**Frontend State & Backend Sync**
```mermaid
sequenceDiagram
    participant UI as Vue Component
    participant Store as Pinia (projectStore)
    participant API as FastAPI Router
    participant Skill as SkillExecutor

    UI->>Store: dispatch fetchStatus()
    Store->>API: GET /api/projects/status
    API-->>Store: return ProjectMetadata
    Store-->>UI: update Reactive State

    UI->>API: POST /api/chapters/write (chapter_id)
    API->>Skill: run_skill("webnovel-write", args)
    Skill-->>API: Stream SSE Events
    API-->>UI: Progress Updates (SSE)
```
Sources: [frontend/src/views/ProjectView.vue:194-208](), [backend/services/skill_executor.py:43-49](), [backend/main.py:31-38]()

---

# Page: Backend API (FastAPI)

# Backend API (FastAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/__pycache__/main.cpython-310.pyc
- backend/main.py
- backend/requirements.txt
- backend/routers/__init__.py
- backend/routers/__pycache__/__init__.cpython-310.pyc
- backend/routers/__pycache__/characters.cpython-310.pyc
- backend/routers/__pycache__/outlines.cpython-310.pyc
- backend/routers/ai.py
- backend/routers/chapters.py
- backend/routers/characters.py
- backend/routers/outlines.py
- backend/routers/projects.py
- backend/routers/rag.py
- backend/services/activity_logger.py
- backend/services/ai_service.py
- backend/services/projects_manager.py
- backend/services/skill_executor.py
- backend/utils.py

</details>



The backend of the Webnovel Writer system is a **FastAPI** application that serves as the orchestration layer between the Vue 3 frontend and the core logic residing in the `.claude/skills` and `.claude/scripts` directories. It provides a RESTful API for project management, content generation, and data retrieval, while leveraging a specialized `SkillExecutor` to bridge HTTP requests to the system's autonomous agent workflows.

## System Architecture & Data Flow

The backend follows a modular router-based architecture. It imports existing logic from the project's data modules and scripts by dynamically adding the `.claude/scripts` path to the Python environment [backend/main.py:10-12]().

### Backend Component Interaction
This diagram illustrates how the FastAPI routers interact with core services and the underlying file-based data layer.

**Backend Service Mapping**
```mermaid
graph TD
    subgraph "FastAPI Layer"
        MA["main.py (FastAPI App)"]
        R_AI["routers/ai.py"]
        R_PROJ["routers/projects.py"]
        R_CHAP["routers/chapters.py"]
        R_ENT["routers/entities.py"]
    end

    subgraph "Service Layer"
        SE["SkillExecutor (skill_executor.py)"]
        AIS["AIService (ai_service.py)"]
        PM["ProjectsManager (projects_manager.py)"]
    end

    subgraph "Core Logic (Code Entity Space)"
        CL_SK["/skills (webnovel-write, etc.)"]
        CL_SC["/scripts (workflow_manager.py, etc.)"]
    end

    subgraph "Persistence Layer"
        SJ["state.json"]
        IDB["index.db (SQLite)"]
        VDB["vectors.db (Chroma/FAISS)"]
    end

    MA --> R_AI & R_PROJ & R_CHAP & R_ENT
    R_AI --> SE
    R_PROJ --> PM
    SE --> AIS
    SE --> CL_SK
    SE --> CL_SC
    CL_SC --> SJ & IDB & VDB
```
Sources: [backend/main.py:14-38](), [backend/services/skill_executor.py:31-41](), [backend/services/projects_manager.py:11-13]()

---

## Core Services

### SkillExecutor: The Workflow Bridge
The `SkillExecutor` class is the primary interface for executing complex, multi-step writing workflows. It wraps the command-line "skills" (like `/webnovel-init` or `/webnovel-write`) into asynchronous Python methods [backend/services/skill_executor.py:43-46]().

*   **Skill Mapping**: It replicates the logic of `.claude/skills` by calling the corresponding Python scripts in `.claude/scripts/` [backend/services/skill_executor.py:34-40]().
*   **Concurrency Control**: Implements a thread-safe file locking mechanism (`_get_file_lock`) to prevent race conditions when multiple API calls attempt to modify the same project files [backend/services/skill_executor.py:67-80]().
*   **Entity Normalization**: Provides utility methods like `_normalize_entity_name` and `_name_key` to ensure consistent entity identification between the AI's natural language output and the filesystem/database [backend/services/skill_executor.py:91-104]().

### AIService: LLM Integration
`AIService` handles all interactions with OpenAI-compatible APIs [backend/services/ai_service.py:19-22]().

*   **Chat & Stream**: Supports both standard JSON responses (`chat`) and Server-Sent Events (`chat_stream`) for real-time content generation [backend/services/ai_service.py:36-165]().
*   **Resilience**: Implements a retry mechanism with exponential backoff (up to 3 retries) and custom timeouts (1800s) for long-form generation [backend/services/ai_service.py:69-94]().
*   **SSE Handling**: Corrects common SSE formatting issues, such as `data: [DONE]` signals or raw JSON returned instead of a stream [backend/services/ai_service.py:149-165]().

### ProjectsManager: Multi-Project Registry
The `ProjectsManager` maintains a global registry of all webnovel projects on the local machine [backend/services/projects_manager.py:2-10]().

*   **Global Registry**: Stores project metadata in `~/.webnovel/projects.json` [backend/services/projects_manager.py:12-13]().
*   **Project Discovery**: Automatically detects projects by scanning for `state.json` or standard directories like `大纲` (Outline) and `正文` (Chapters) [backend/services/projects_manager.py:31-58]().
*   **Status Syncing**: Periodically refreshes project statistics, including total word counts and chapter counts, by reading the project's internal `state.json` [backend/services/projects_manager.py:95-148]().

Sources: [backend/services/skill_executor.py](), [backend/services/ai_service.py](), [backend/services/projects_manager.py]()

---

## API Router Modules

### 1. AI Writing (`/api/ai`)
This router exposes the core generation capabilities. It utilizes `StreamingResponse` to provide real-time feedback during long-running tasks like project initialization or chapter writing [backend/routers/ai.py:121-149]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/init-stream` | POST | Starts project initialization workflow (Genre, Protagonist, etc.) |
| `/plan-stream` | POST | Generates or updates volume outlines and chapter lists |
| `/write-stream` | POST | Executes the 6-step writing pipeline for a specific chapter |

### 2. Chapter Management (`/api/chapters`)
Handles CRUD operations for the novel's text files located in the `正文/` directory [backend/routers/chapters.py:196-216]().

*   **Automated Extraction**: When a chapter is updated via `PUT /{chapter_id}`, the backend can trigger the Data Agent to extract entities and update the state automatically [backend/routers/chapters.py:41-44]().
*   **Review Gating**: Includes logic to block automatic data extraction if the AI review contains "P0" or "P1" critical issues (e.g., character name drift or setting conflicts) [backend/routers/chapters.py:140-192]().

### 3. Entity & Character Management (`/api/entities`, `/api/characters`)
Provides a structured view of the "Setting as Physics" data.

*   **Character Profiles**: The `/api/characters/profile` endpoint aggregates data from multiple sources: the character's Markdown file, the `state.json` protagonist status, and relationships found in `宝物库` (Treasures) or `势力库` (Factions) [backend/routers/characters.py:65-87]().
*   **Fuzzy Matching**: Uses `_normalize_name` and alias matching to find character files even if the AI refers to them by different titles [backend/routers/characters.py:8-30]().

**Entity Resolution Flow**
```mermaid
sequenceDiagram
    participant UI as Frontend (Vue)
    participant R as routers/characters.py
    participant SE as SkillExecutor
    participant FS as Filesystem (.md)

    UI->>R: GET /profile?name="Li Qiye"
    R->>R: _normalize_name("Li Qiye")
    R->>SE: _find_character_file_by_name()
    SE->>FS: Scan 设定集/角色库/
    FS-->>SE: Match found: "李七夜.md"
    SE-->>R: File Path
    R->>R: _extract_markdown_field()
    R-->>UI: JSON Profile (Realm, Status, Items)
```
Sources: [backend/routers/ai.py](), [backend/routers/chapters.py](), [backend/routers/characters.py]()

---

## Streaming and SSE Implementation

The backend uses **Server-Sent Events (SSE)** for all AI-heavy operations to ensure the UI remains responsive.

1.  **Event Generator**: Functions like `execute_init_stream` yield JSON-encoded strings representing progress updates [backend/routers/ai.py:130-147]().
2.  **StreamingResponse**: FastAPI's `StreamingResponse` wraps the generator with the `text/event-stream` media type [backend/routers/ai.py:149]().
3.  **UI Consumption**: The frontend listens for these events to update progress bars and log windows in real-time.

Sources: [backend/routers/ai.py:121-149](), [backend/services/ai_service.py:97-165]()

---

# Page: Frontend Application (Vue/Vite)

# Frontend Application (Vue/Vite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/views/ProjectView.vue
- frontend/src/views/PromptConfigView.vue

</details>



The frontend of the Webnovel Writer system is a modern Single Page Application (SPA) built with **Vue 3**, **Vite**, and **Pinia**. It provides a comprehensive graphical interface for managing the entire novel production lifecycle, from initial project creation and genre configuration to real-time chapter generation and entity relationship visualization.

## Routing Architecture

The application employs a two-layer routing strategy designed to separate global project management from project-specific workspaces.

1.  **Project Selector Layer**: The entry point (`HomeView`) allows users to select from existing projects or initialize a new one.
2.  **Workspace Layer**: Once a project is selected, the application transitions into the `WorkspaceLayout`. This layout provides a persistent sidebar and top navigation for the specific project's tools.

### Route Mapping to Code Entities

The following diagram illustrates how URL paths map to specific Vue components and their underlying data stores.

**Frontend Route & Store Association**
```mermaid
graph TD
    subgraph "URL Space"
        R_Home["/"]
        R_Workspace["/workspace/:id"]
        R_Write["/workspace/:id/write"]
        R_Entities["/workspace/:id/entities"]
        R_Prompts["/workspace/:id/prompts"]
    end

    subgraph "Component Space (Code)"
        C_HomeView["HomeView.vue"]
        C_Layout["WorkspaceLayout.vue"]
        C_WriteView["WriteView.vue"]
        C_EntityView["EntityView.vue"]
        C_PromptConfig["PromptConfigView.vue"]
    end

    subgraph "State Space (Pinia)"
        S_Project["useProjectStore"]
        S_AiTask["useAiTaskStore"]
    end

    R_Home --> C_HomeView
    R_Workspace --> C_Layout
    C_Layout --> R_Write
    C_Layout --> R_Entities
    C_Layout --> R_Prompts

    R_Write --> C_WriteView
    R_Entities --> C_EntityView
    R_Prompts --> C_PromptConfig

    C_HomeView -.-> S_Project
    C_WriteView -.-> S_AiTask
    C_PromptConfig -.-> S_Project
```
**Sources:** [frontend/src/views/ProjectView.vue:3-14](), [frontend/src/views/PromptConfigView.vue:3-9]()

---

## Workspace Views

The workspace is divided into specialized views, each targeting a specific phase of the writing workflow.

### 1. Dashboard & Project Management (`ProjectView.vue`)
This view handles the project's lifecycle. It includes the "Premium Redesign" UI for project initialization, genre selection, and AI configuration.
*   **Genre Profile**: Users select a genre (e.g., Xuanhuan) and a substyle (e.g., Mortal Flow). The `syncProjectGenreDraft` function [frontend/src/views/ProjectView.vue:112-117]() manages the local state before committing to the backend.
*   **AI Config**: Provides a UI to configure `base_url`, `api_key`, and `model` [frontend/src/views/ProjectView.vue:32-40](). It uses `aiApi.getModels()` to fetch available models from the configured provider [frontend/src/views/ProjectView.vue:137-148]().

### 2. Prompt Configuration (`PromptConfigView.vue`)
This view allows for granular control over the LLM prompts used for writing, reviewing, and extraction.
*   **Snapshot Mechanism**: Prompts are snapshotted into the project directory upon creation. This view reads those project-specific templates [frontend/src/views/PromptConfigView.vue:210-212]().
*   **Draft Management**: Uses a `draftMap` to track unsaved changes [frontend/src/views/PromptConfigView.vue:15-16]().
*   **Variable Validation**: The `getMissingVariables` function ensures that required placeholders (e.g., `{protagonist}`) are present in edited prompts [frontend/src/views/PromptConfigView.vue:77-81]().

### 3. Writing & AI Tasks
The writing interface bridges the frontend to the `.claude` skill system.
*   **Task Tracking**: Uses `useAiTaskStore` to monitor the progress of long-running generation tasks (e.g., `/webnovel-write`).
*   **SSE Integration**: Connects to the FastAPI backend's Server-Sent Events (SSE) to provide real-time streaming of AI responses.

### 4. Entity & RAG Management
*   **Entity View**: Interfaces with `index.db` to display character profiles, cultivation levels, and items.
*   **RAG Explorer**: Allows manual querying of the vector database (`vectors.db`) via the `ragApi`.

---

## Data Flow & State Management

The frontend uses **Pinia** for global state and **Axios** for API communication.

### Pinia Stores
| Store | Responsibility | Key State/Actions |
| :--- | :--- | :--- |
| `useProjectStore` | Project metadata and status | `fetchStatus()`, `title`, `genre`, `initialized` |
| `useAiTaskStore` | Tracking background AI processes | `tasks`, `updateTask()`, `currentTaskId` |

### API Client Architecture
The system uses a modular API client located in `frontend/src/api/index.js`.

**Data Flow: UI to Backend**
```mermaid
sequenceDiagram
    participant UI as PromptConfigView.vue
    participant Store as useProjectStore
    participant API as projectsApi (axios)
    participant BE as FastAPI Backend

    UI->>Store: check initialized status
    UI->>API: updatePromptConfig(payload)
    API->>BE: POST /api/projects/prompt-config
    BE-->>API: 200 OK (JSON)
    API-->>UI: Response data
    UI->>UI: applyPromptConfig(data)
```
**Sources:** [frontend/src/views/PromptConfigView.vue:106-123](), [frontend/src/views/ProjectView.vue:194-208]()

---

## Implementation Details

### Dirty State & Navigation Guards
To prevent data loss, the `PromptConfigView` implements navigation guards.
*   **`isDirty(id)`**: Compares the current `draftMap` value against the `originalPrompt` [frontend/src/views/PromptConfigView.vue:56-58]().
*   **`onBeforeRouteLeave`**: Intercepts router transitions if there are unsaved changes, triggering a `ConfirmDialog` [frontend/src/views/PromptConfigView.vue:167-171]().
*   **`beforeunload`**: A standard browser listener to prevent tab closure during active editing [frontend/src/views/PromptConfigView.vue:160-165]().

### Genre & Substyle Normalization
Since genres and substyles are dynamic, the frontend performs normalization to ensure UI consistency.
*   **`normalizeGenres`**: Ensures every genre object has `aliases` and `substyles` arrays to prevent runtime null pointer errors [frontend/src/views/ProjectView.vue:75-81]().
*   **`pickSubstyleId`**: Logic to select a default substyle if the user hasn't explicitly chosen one [frontend/src/views/ProjectView.vue:93-99]().

**Sources:** [frontend/src/views/ProjectView.vue:75-104](), [frontend/src/views/PromptConfigView.vue:159-188]()

---

# Page: Genre & Template Library

# Genre & Template Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/genres/dark/dark-plot-patterns.md
- .claude/genres/dark/power-struggle.md
- .claude/genres/dark/survival-cost.md
- .claude/skills/webnovel-init/SKILL.md
- .claude/skills/webnovel-init/references/genre-tropes.md

</details>



The **Genre & Template Library** is a multi-layered knowledge system that provides the "creative physics" for the Webnovel Writer. It ensures that generated content adheres to the specific tropes, power systems, and pacing expectations of various webnovel sub-genres. This system is divided into static reference guides (used for RAG and agent reasoning) and initialization templates (used to scaffold new projects).

## System Architecture

The library operates at three distinct levels of the writing process:

1.  **Initialization (.claude/templates/genres/)**: High-level structural templates used by `/webnovel-init` to generate the starting `state.json` and initial setting files [ .claude/skills/webnovel-init/SKILL.md:77-94]().
2.  **Reference (.claude/genres/)**: Deep domain knowledge regarding specific mechanics like "Survival Costs" in Dark fiction or "Cultivation Levels" in Xuanhuan [ .claude/genres/dark/survival-cost.md:1-3]().
3.  **Prompting (genre_catalog.py)**: The bridge between these files and the LLM, injecting specific "Writer Prompts" based on the selected genre and substyle.

### Genre Knowledge Flow

The following diagram illustrates how genre data flows from static files into the active writing state.

**Diagram: Genre Data Injection Pipeline**
```mermaid
graph TD
    subgraph "Template Space (.claude/templates/)"
        T1["genres/修仙.md"]
        T2["genres/狗血言情.md"]
        T3["golden-finger-templates.md"]
    end

    subgraph "Reference Space (.claude/genres/)"
        R1["dark/survival-cost.md"]
        R2["dark/dark-plot-patterns.md"]
        R3["xuanhuan/power-systems.md"]
    end

    subgraph "Logic & Execution"
        INIT["/webnovel-init (SKILL.md)"]
        WRITE["/webnovel-write (Pipeline)"]
        CATALOG["genre_catalog.py"]
    end

    subgraph "Project Instance"
        STATE["state.json"]
        SETTING["设定集/*.md"]
    end

    T1 & T2 & T3 --> INIT
    INIT --> STATE
    INIT --> SETTING
    
    R1 & R2 & R3 --> WRITE
    CATALOG --> WRITE
```
Sources: [ .claude/skills/webnovel-init/SKILL.md:13-25](), [ .claude/skills/webnovel-init/SKILL.md:77-98]()

---

## Genre Initialization Templates

When a user runs `/webnovel-init`, the system prompts for a genre. Depending on the choice, the `webnovel-init` skill executes a `cat` command on the corresponding template file to populate the agent's context before generating the project structure [ .claude/skills/webnovel-init/SKILL.md:77-94]().

| Genre | Template Path | Key Focus |
| :--- | :--- | :--- |
| **Xuanhuan (修仙)** | `templates/genres/修仙.md` | Cultivation ranks, sect hierarchy, spirit roots. |
| **System (系统流)** | `templates/genres/系统流.md` | Interface mechanics, quest rewards, shop systems. |
| **Urban (都市异能)** | `templates/genres/都市异能.md` | Hidden societies, modern power scaling, wealth tropes. |
| **Dog-Blood (狗血言情)** | `templates/genres/狗血言情.md` | Emotional tension, "crematorium" arcs, misunderstandings. |
| **Dark (黑暗题材)** | `templates/genres/黑暗题材.md` | Survival costs, ruthless protagonists, power struggles. |

Sources: [ .claude/skills/webnovel-init/SKILL.md:77-94](), [ .claude/skills/webnovel-init/references/genre-tropes.md:12-46]()

---

## Reference Library & "Cool-Point" Patterns

Beyond initialization, the library contains deep-dive reference files used during the planning and writing phases. These files define the "Logic of the Genre."

### Example: Dark Genre Logic
In the `dark` genre family, the system enforces a "Survival Cost" mechanic where every gain requires a proportional loss [ .claude/genres/dark/survival-cost.md:3-7](). This is categorized into three levels:
*   **Resource Cost**: Material wealth or equipment [ .claude/genres/dark/survival-cost.md:9-18]().
*   **Relationship Cost**: Sacrificing allies or trust [ .claude/genres/dark/survival-cost.md:27-35]().
*   **Self Cost**: Permanent injury, lifespan reduction, or moral erosion [ .claude/genres/dark/survival-cost.md:37-45]().

### Genre-Specific Plot Patterns
The library provides templates for common narrative arcs to ensure the AI doesn't drift into generic storytelling. For example, the `dark-plot-patterns.md` file defines the "Abandoned Pawn Awakening" (弃子觉醒) and "Chess Piece Backlash" (棋子反噬) templates [ .claude/genres/dark/dark-plot-patterns.md:9-13](), [ .claude/genres/dark/dark-plot-patterns.md:75-78]().

**Diagram: Genre Reference to Code Association**
```mermaid
graph LR
    subgraph "Natural Language Guides"
        G1["survival-cost.md"]
        G2["dark-plot-patterns.md"]
        G3["power-struggle.md"]
    end

    subgraph "Code Entities"
        P1["webnovel-plan skill"]
        P2["ContextPackBuilder"]
        P3["Quality Checker Agents"]
    end

    G1 -->|Constraints| P3
    G2 -->|Sequence Templates| P1
    G3 -->|Relationship Logic| P2
```
Sources: [ .claude/genres/dark/survival-cost.md:1-3](), [ .claude/genres/dark/dark-plot-patterns.md:1-3](), [ .claude/genres/dark/power-struggle.md:1-3]()

---

## Genre Families

The system categorizes genres into three primary families, each documented in detail on its own child page:

### [Xuanhuan / Cultivation Genres](#6.1)
Focuses on internal energy systems, world-building through "Realms" (境界), and the progression from a mortal to a god. Includes substyles like "Invincible Flow" (无敌流) and "Mortal Flow" (凡人流).
*   **Key Files**: `xuanhuan/power-systems.md`, `templates/genres/修仙.md`.

### [Modern & Realistic Genres](#6.2)
Focuses on urban fantasy, workplace drama, and high-emotion romance (Dog-Blood). These genres prioritize social hierarchy and interpersonal tension over raw physical power.
*   **Key Files**: `templates/genres/都市异能.md`, `templates/genres/狗血言情.md`, `genre-tropes.md`.

### [Specialty Genres: Dark, Rules-Mystery & Period Drama](#6.3)
Focuses on niche mechanics:
*   **Dark**: High-stakes power struggles and moral ambiguity [ .claude/genres/dark/power-struggle.md:7-13]().
*   **Rules-Mystery**: Logic-based horror following strict environmental "rules."
*   **Period Drama**: Court intrigue and historical power dynamics.
*   **Key Files**: `.claude/genres/dark/*`, `templates/genres/规则怪谈.md`.

Sources: [ .claude/skills/webnovel-init/SKILL.md:81-93](), [ .claude/skills/webnovel-init/references/genre-tropes.md:47-114]()

---

# Page: Xuanhuan / Cultivation Genres

# Xuanhuan / Cultivation Genres

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md

</details>



This page documents the technical implementation and design philosophy of the **Xuanhuan (玄幻)** and **Cultivation (修真)** genre family within the Webnovel Writer system. It covers the power system architectures, the three supported substyles, and the specific prompt engineering used to enforce "Cool-Point" density and "High-Energy" prose.

## 1. Genre Philosophy & Core Mechanics

The Xuanhuan genre in this system is governed by the principle of **"Upward Mobility and Power Quantization."** Unlike realistic genres, every chapter in a Xuanhuan novel must ground itself in "Hard Anchors" (硬锚点) that quantify the protagonist's progress.

### Power System Design (Code Entity Space)
The system tracks cultivation progress through the `protagonist_state` in `state.json`. The `Data Agent` extracts these updates post-generation to ensure the next chapter's context reflects the new power level.

| Category | Technical Requirement | Implementation |
| :--- | :--- | :--- |
| **Cultivation** | Progress in Qi, Soul, or Body | `state.json` -> `protagonist_state.cultivation` |
| **Resources** | Spirit stones, pills, or artifacts | `index.db` -> `entities` (Type: ITEM) |
| **Combat** | Techniques, spells, and intent | `index.db` -> `entities` (Type: SKILL) |
| **Hierarchy** | Sect ranks or world layers | `index.db` -> `entities` (Type: ORGANIZATION) |

**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:61-69](), [.claude/persistence/state_manager.py:45-80]() (implied by state schema).

---

## 2. The Three Substyles

The system supports three distinct "flavors" of Xuanhuan, toggled via the `substyle` parameter during project initialization or prompt loading in `genre_catalog.py`.

### 2.1 Hot-Blooded Leveling (热血升级流)
*   **Focus:** Direct confrontation, rapid breakthroughs, and public "face-slapping" (打脸).
*   **Prose Style:** Short, punchy sentences. High frequency of "Power Feedback" verbs (shatter, explode, suppress).
*   **Logic:** High risk, high reward. The protagonist is an "unsheathed sword."

### 2.2 Mortal/Realistic (凡人流)
*   **Focus:** Resource management, cautious planning, and the "Information Gap."
*   **Prose Style:** More descriptive of arrays, pill-making, and tactical positioning.
*   **Logic:** Steady growth. Every breakthrough is a result of calculated risk and resource accumulation.

### 2.3 The Hidden Way (苟道流)
*   **Focus:** Concealing strength, "Invincible while staying low-key," and sudden lethal counterattacks.
*   **Prose Style:** Internal monologues focusing on safety margins and contingency plans.
*   **Logic:** The "Cool-Point" comes from the contrast between the world's perception (weak) and the protagonist's true power (overwhelming).

**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:5-16](), [data_modules/genre_catalog.py:12-45]() (contextual reference to substyle loading).

---

## 3. Implementation: The Xuanhuan Writer Prompt

The `writer.md` for Xuanhuan acts as a "System Instruction" for the LLM, enforcing specific linguistic and structural constraints.

### The "High-Energy" Prose Pipeline
The prompt explicitly forbids "horror" or "mystery" descriptors (e.g., "eerie," "suffocating") to maintain the genre's upward momentum.

**Prose Transformation Logic:**
| Input Style | Xuanhuan Transformation (The "Sword" Style) |
| :--- | :--- |
| **Slow/Vague** | "He continued practicing and felt stronger." -> **"The third meridian shattered under the Qi tide; his punch now carries the force of a falling mountain."** |
| **Action** | "He hit the enemy." -> **"[Mountain-Crushing Fist] unleashed! Golden Qi spiraled as the opponent's ribs snapped with a dull thud."** |
| **Atmosphere** | "The cave was dark." -> **"The cave hummed with ancient power, the air thick with the scent of high-grade spirit ore."** |

**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:22-48](), [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:89-98]().

---

## 4. Technical Architecture: Context to Generation

This diagram illustrates how Xuanhuan-specific data flows from the storage layer into the LLM prompt during the `/webnovel-write` execution.

**Xuanhuan Data Flow Diagram**
```mermaid
graph TD
    subgraph "Storage Layer (Code Space)"
        DB1["index.db (SQLite)"] -- "Fetch Skills/Items" --> CM["ContextManager"]
        S1["state.json"] -- "Fetch Cultivation Level" --> CM
    end

    subgraph "Context Assembly"
        CM --> CPB["ContextPackBuilder"]
        CPB --> CP["Context Pack (JSON)"]
    end

    subgraph "Prompt Injection"
        XW["xuanhuan/writer.md"] -- "Genre Rules" --> PE["Prompt Engine"]
        CP -- "Dynamic State" --> PE
        SUB["Substyle Config"] -- "Logic Flavor" --> PE
    end

    subgraph "LLM Generation"
        PE --> LLM["Claude-3.5-Sonnet"]
        LLM --> CHAP["Generated Chapter"]
    end

    subgraph "Post-Processing"
        CHAP --> DA["DataAgent.extract_entities()"]
        DA -- "Update Cultivation" --> S1
        DA -- "New Loot/Skills" --> DB1
    end
```
**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:57-69](), [.claude/persistence/state_manager.py:10-30](), [.claude/persistence/index_manager.py:50-100]().

---

## 5. Cool-Point Engineering (Xuanhuan Specific)

The Xuanhuan genre uses a strict **Cool-Point Density Formula** enforced by the `high-point-checker` agent.

### 5.1 The 3500-Word Chapter Structure
The system expects a specific pacing for every 3500-word Xuanhuan chapter:

| Position | Content | Technical Requirement |
| :--- | :--- | :--- |
| **0-500w** | Hook/Conflict | Must contain action or immediate tension. |
| **500-1500w** | Conflict/Hard Anchor | At least one "Small Cool-Point" (Showcasing power). |
| **1500-3000w** | High Tide/Combat | The "Medium Cool-Point" (Victory/Breakthrough). |
| **3000-3500w** | Harvest/Hook | Quantified gain + Cliffhanger for next chapter. |

### 5.2 Combat Structure Algorithm
Combat scenes are not randomized; they follow a specific structural ratio:
1.  **Confrontation (15%):** Aura clashing, power level comparison.
2.  **Exchange (30%):** Move vs. Move, showcasing techniques.
3.  **Turning Point (20%):** Hidden trump card (底牌) revealed.
4.  **Climax (25%):** Decisive strike, usually involving "Over-leveling" (越级) logic.
5.  **Aftermath (10%):** Bystander shock ("Hissing," "Impossible!").

**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:79-86](), [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:170-182]().

---

## 6. Entity Mapping & Logic Constraints

To ensure the LLM doesn't drift into other genres, the `xuanhuan/writer.md` prompt implements a "Negative Constraint" system.

**Genre Boundary Enforcement Diagram**
```mermaid
classDiagram
    class XuanhuanRules {
        +HardAnchors: Cultivation, Technique, Resource
        +ProseStyle: Sharp, Upward, Fast
        +Forbidden: Horror, Mystery, Helplessness
    }

    class CombatLogic {
        +MoveName: String
        +VisualEffect: String
        +PowerFeedback: String
    }

    class CoolPointModes {
        +Crushing: Face-slapping
        +OverLevel: Weak vs Strong
        +Shock: Bystander Reaction
        +Harvest: Quantified Gains
    }

    XuanhuanRules *-- CombatLogic : "Uses"
    XuanhuanRules *-- CoolPointModes : "Enforces"

    note for XuanhuanRules "Enforced by .claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md"
    note for CombatLogic "Rule: Action = Move + Visual + Feedback"
```

**Key Implementation Details:**
*   **Digitalized Gains:** The prompt requires the writer to avoid vague terms like "became stronger" and instead use "Qi density increased by 30%" or "One punch can now shatter a Foundation Establishment shield." [[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:137]()]
*   **Bystander Effect:** Every major feat must be accompanied by a "Third-party reaction" to amplify the "Cool-Point." [[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:138]()]

**Sources:** [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:118-140](), [.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:184-192]().

---

# Page: Modern & Realistic Genres

# Modern & Realistic Genres

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md
- .claude/skills/webnovel-write/prompts/genres/realistic/writer.md
- .claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md

</details>



This page documents the technical implementation and writing protocols for the realistic/urban genre family, dog-blood romance, and the specialized "Zhihu-short" format. These genres prioritize emotional resonance, social realism, and information-density over the power-scaling and world-building seen in Xuanhuan.

## 1. Genre Family Overview

The system categorizes these genres into distinct prompt sets within the `webnovel-write` skill. Each genre has a dedicated `writer.md` that acts as the primary instruction set for the LLM during the generation phase of the pipeline.

### Core Genre Mapping
| Genre Key | Primary Focus | Substyles / Patterns |
| :--- | :--- | :--- |
| `realistic` | Urban realism, workplace, growth | Career reversal (职场逆袭), Urban power (都市异能), Slice of life |
| `dog-blood-romance` | High-tension emotional conflict | Rich family drama (豪门修罗场), Wife-chasing (追妻火葬场) |
| `zhihu-short` | High information density, twists | First-person "Answer" style, unreliable narrators |

**Sources:** 
- [.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:1-5]()
- [.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:1-5]()
- [.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:1-5]()

---

## 2. Implementation: From Prompt to Chapter

The genre-specific logic is injected into the writing pipeline via the `writer.md` files. These files are structured to provide the LLM with "Writing Protocols" (behavioral constraints) and "Anti-AI Detection" (stylistic grounding).

### System Entity Mapping: Writing Pipeline
The following diagram illustrates how the `writer.md` instructions for these genres are processed by the system.

**Genre Instruction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Genre: realistic"] --> B["writer.md (Urban Realism)"]
        C["Genre: dog-blood-romance"] --> D["writer.md (Romance)"]
    end

    subgraph "Code Entity Space"
        E["webnovel-write skill"] --> F["PromptManager"]
        F --> G["ContextPackBuilder"]
        G --> H["Claude 3.5 Sonnet"]
    end

    B -- "Injects 'Life Details' Protocol" --> H
    D -- "Injects 'Emotional Tension' Protocol" --> H
    H -- "Generates Chapter" --> I["Chapter Data Extraction"]
    I --> J["index.db (entities/scenes)"]
```
**Sources:**
- [.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:20-27]()
- [.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:18-31]()

---

## 3. Realistic & Urban Genres (都市现实)

The `realistic` genre emphasizes "Smoke and Fire" (烟火气) — specific, grounded details that prevent the story from feeling "suspended" (悬浮).

### Writing Protocols
- **Sensory Substitution**: The prompt enforces replacing abstract emotions with concrete actions. Instead of "He was anxious," the model is instructed to write "He checked his bank balance for the third time" [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:24-27]()] .
- **Social Conflict Matrix**: Conflicts are derived from real-world pressures: mortgage, workplace politics, and family obligations [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:82-94]()] .
- **Dialogue Realism**: Implements a "Spoken Word" protocol where characters use pauses, catchphrases, and emotional shifts rather than formal prose [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:52-62]()] .

### Prohibited Patterns (Anti-AI)
The `realistic` writer prompt contains a "Bottom Line" section that explicitly forbids:
1. **Inherited Wealth/Cheats**: No sudden inheritances or "Gold Fingers" without foreshadowing [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:118-118]()] .
2. **Supernatural Elements**: Strict prohibition against cultivation or rules-mystery elements [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:119-119]()] .

**Sources:**
- [.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:1-137]()

---

## 4. Dog-Blood Romance (狗血言情)

This genre focuses on "Emotional Pull" (情绪拉扯). The writing protocol dictates that every chapter must result in a change in the distance (emotional or physical) between the leads.

### Emotional Temperature Table
The system uses a "Temperature Scale" to guide the LLM through scene pacing:
- **Cold**: Misunderstandings, cold wars, distance.
- **Warm**: Accidental concern, softening of heart.
- **Hot**: Heartbeat exposure, intimacy.
- **Boiling**: Confession, kiss, embrace.
- **Sudden Drop**: Third-party appearance, identity exposure.

**Sources:** [.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:32-41]()

### Dialogue & Subtext
The prompt enforces "Subtext is Soul" (潜台词是灵魂). The LLM is instructed to create a mismatch between what characters say and what they think [[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:59-72]()] .

| Scenario | Code/Instruction Pattern |
| :--- | :--- |
| **Ambiguity** | Use distance testing, name changes (e.g., Mr. Li -> Li Mo), and eye contact [[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:83-91]()] |
| **Heartbeat** | Replace "She was moved" with "Ear tips burned," "Chest jumping," or "Twiddling scarf" [[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:104-110]()] |

---

## 5. Zhihu-Short Genre (知乎短篇)

The `zhihu-short` genre uses a specialized "Information Density" protocol. It is designed for fast-paced, first-person narratives with frequent cognitive reversals.

### Cognitive Reversal Logic
The system implements a "Hook Layout" requirement: a micro-suspense must be placed every 500 words [[.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:56-67]()] .

**Zhihu-Short Hook Execution**
```mermaid
graph LR
    subgraph "Information Flow"
        S1["Hook: Abnormality"] --> S2["Information Gap"]
        S2 --> S3["Cognitive Conflict"]
        S3 --> S4["Reversal (The Truth)"]
    end

    subgraph "Code Constraints"
        C1["Max Paragraph: 200 chars"]
        C2["First-Person POV"]
        C3["Calm/Objective Tone"]
    end

    S1 --- C1
    S2 --- C2
    S4 --- C3
```

### Key Writing Protocols
- **Unreliable Narrator**: Instructions to allow the narrator to omit key info or have biased memories [[.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:109-115]()] .
- **The "Three Paragraph" Rule**: A hook must be thrown within the first 3 paragraphs of the chapter [[.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:32-41]()] .
- **Foreshadowing Recycle**: Every reversal must have at least 2 supporting clues previously embedded in the text [[.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:70-75]()] .

**Sources:**
- [.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:1-160]()

---

## 6. Anti-Gothic/Horror Vocabulary Filter

Across all Modern & Realistic genres, the system enforces a "Prohibited Vocabulary List" to prevent the LLM from defaulting to "Gothic/Horror" descriptions (a common AI bias).

| Genre | Prohibited Tones | Forbidden Words |
| :--- | :--- | :--- |
| **Realistic** | Suspenseful, Eerie | Dead silence, Rotten, Creepy, Oozing darkness [[.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:128-128]()] |
| **Romance** | Horror, Thriller | Suffocating silence, Moldy, Inexplicable unease [[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:157-157]()] |
| **Zhihu-Short** | Pure Atmosphere | Shuddering, Disgusting, Staring from darkness [[.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:151-151]()] |

**Sources:**
- [.claude/skills/webnovel-write/prompts/genres/realistic/writer.md:124-137]()
- [.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:153-166]()
- [.claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md:147-160]()

---

# Page: Specialty Genres: Dark, Rules-Mystery & Period Drama

# Specialty Genres: Dark, Rules-Mystery & Period Drama

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/genres/dark/dark-plot-patterns.md
- .claude/genres/dark/power-struggle.md
- .claude/genres/dark/survival-cost.md
- .claude/skills/webnovel-write/prompts/genres/dark/writer.md
- .claude/skills/webnovel-write/prompts/genres/period-drama/writer.md
- .claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md

</details>



This page documents the technical implementation and narrative logic for the "Specialty" genre family within the Webnovel Writer system. Unlike standard progression fantasy, these genres—**Dark (黑暗题材)**, **Rules-Mystery (规则怪谈)**, and **Period Drama (古言/宫斗)**—utilize specialized writing prompts and survival-cost mechanics to enforce high-tension, high-stakes storytelling.

## 1. Genre-Specific Prompt Architecture

The system handles these specialty genres through a substyle-driven prompt injection mechanism. When a project is initialized with one of these genres, the `webnovel-write` pipeline loads the corresponding `writer.md` template to override default prose behaviors.

### Mapping Natural Language Space to Prompt Entities

The following diagram illustrates how the genre configurations in the codebase map to specific writing instructions used by the LLM during chapter generation.

**Figure 1: Genre-to-Prompt Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Data Layer)"
        A[".claude/genres/"] --> A1["dark/"]
        A --> A2["rules-mystery/"]
        A --> A3["period-drama/"]
        
        B["writer.md"] --- A1
        C["survival-cost.md"] --- A1
        D["dark-plot-patterns.md"] --- A1
    end

    subgraph "Natural Language Space (LLM Context)"
        A1 -->|Injected via| P1["Dark Writer Prompt"]
        A2 -->|Injected via| P2["Rules-Mystery Prompt"]
        A3 -->|Injected via| P3["Period-Drama Prompt"]
        
        P1 --> T1["'Law of the Jungle' Logic"]
        P2 --> T2["'Cognitive Oppression' Tone"]
        P3 --> T3["'Subtext & Etiquette' Filter"]
    end

    style P1 stroke-dasharray: 5 5
    style P2 stroke-dasharray: 5 5
    style P3 stroke-dasharray: 5 5
```
**Sources:** [.claude/skills/webnovel-write/prompts/genres/dark/writer.md:1-10](), [.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:1-7](), [.claude/skills/webnovel-write/prompts/genres/period-drama/writer.md:1-5]()

---

## 2. Dark Genre (黑暗题材)

The Dark genre focuses on "Law of the Jungle" (弱肉强食) dynamics. It is technically distinguished by its **Survival Cost System**, which ensures that every protagonist victory incurs a measurable loss.

### 2.1 Survival Cost Mechanics
The system categorizes costs into three tiers, which the `Data Agent` tracks to ensure narrative consistency:

| Tier | Category | Code/Prompt Implementation | Example Impact |
|:---|:---|:---|:---|
| **Tier 1** | Resource (资源) | Tracked in `protagonist_state` | Depleting savings for a breakthrough. |
| **Tier 2** | Relationship (关系) | Relationship Matrix updates | Sacrificing an ally's trust for a strategic chip. |
| **Tier 3** | Self (自身) | Permanent Status Changes | Permanent injury or lifespan reduction for power. |

**Sources:** [.claude/genres/dark/survival-cost.md:7-46](), [.claude/skills/webnovel-write/prompts/genres/dark/writer.md:106-108]()

### 2.2 Plot Patterns & Logic
The Dark genre uses five core conflict modes to drive the `webnovel-plan` skill:
1. **Weak vs. Strong:** Survival under systemic oppression.
2. **Interest vs. Morality:** Ethical dilemmas where survival requires compromise.
3. **Trust vs. Suspicion:** Information gaps and betrayal loops.
4. **Individual vs. Organization:** Infiltration and subversion of large sects/entities.
5. **Ambition vs. Cost:** The price of ascending the power hierarchy.

**Sources:** [.claude/genres/dark/dark-plot-patterns.md:48-57](), [.claude/genres/dark/power-struggle.md:7-62]()

---

## 3. Rules-Mystery Genre (规则怪谈)

The Rules-Mystery genre relies on "Cognitive Oppression" (认知压迫). The writing pipeline is modified to emphasize environmental details over emotional internal monologues.

### 3.1 Cognitive Oppression Pipeline
The `writer.md` for this genre enforces a "Cold Observation" style, prioritizing objective anomalies over subjective fear.

**Figure 2: Rules-Mystery Data Flow**
```mermaid
sequenceDiagram
    participant W as webnovel-write
    participant C as Context Agent
    participant P as Rules-Mystery Prompt
    participant D as Data Agent (Extraction)

    W->>C: Request Context (Rules + Anomalies)
    C->>W: Return Active Rules & Hidden Anomalies
    W->>P: Apply "Cognitive Oppression" Tone
    Note over P: Force "Everything is Normal" <br/>except 2-3 specific details
    P->>W: Generate Chapter
    W->>D: Extract Rule Violations & New Clues
    D->>W: Update state.json (Rule Verification Status)
```
**Sources:** [.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:20-40](), [.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:67-75]()

### 3.2 Rule Design Requirements
Rules must follow a three-layer structure:
- **Surface Level:** Appears as a standard regulation (e.g., "No walking after 10 PM").
- **Structural Anomaly:** Contradictions discovered through cross-referencing chapters.
- **Consequence Logic:** Specific, visual punishments for violations.

**Sources:** [.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:50-65]()

---

## 4. Period Drama (古言/宫斗)

The Period Drama genre (Ancient Romance/Palace Intrigue) shifts the focus from external action to **Subtext and Etiquette (礼法与潜台词)**.

### 4.1 Linguistic Constraints
The `period-drama/writer.md` prompt includes a "Banned Word List" (反诡异禁词表) to prevent modern slang or horror-genre tropes from leaking into the prose. It mandates the use of:
- **Status Markers:** Correct usage of `老爷`, `夫人`, `嫡庶`, etc. [.claude/skills/webnovel-write/prompts/genres/period-drama/writer.md:35-38]()
- **Implicit Emotion:** Expressing feelings through objects (jade pendants, tea) rather than direct "I love you" statements. [.claude/skills/webnovel-write/prompts/genres/period-drama/writer.md:92-100]()

### 4.2 Power Struggle Patterns
The genre treats dialogue as the primary "Combat System." Each conversation is prompted to include:
1. **Politeness as Probing:** Gauging an opponent's favor/status.
2. **Concern as Recruitment:** Offering gifts to form secret alliances.
3. **Submission as Concealment:** Surface-level obedience hiding a counter-plot.

**Sources:** [.claude/skills/webnovel-write/prompts/genres/period-drama/writer.md:53-81](), [.claude/skills/webnovel-write/prompts/genres/period-drama/writer.md:114-122]()

---

## 5. Technical Implementation: The Writer Prompt Override

During the `webnovel-write` execution, the system selects the prompt based on the `genre` field in the project configuration.

```python
# Conceptual logic within the writing pipeline
def get_writer_prompt(project_genre, substyle):
    # Path resolution: .claude/skills/webnovel-write/prompts/genres/{genre}/writer.md
    base_path = f".claude/skills/webnovel-write/prompts/genres/{project_genre}"
    prompt_content = load_file(f"{base_path}/writer.md")
    
    # Inject survival cost or rule logic if applicable
    if project_genre == "dark":
        patterns = load_file(".claude/genres/dark/dark-plot-patterns.md")
        prompt_content += f"\n## Plot Patterns\n{patterns}"
        
    return prompt_content
```
**Sources:** [.claude/skills/webnovel-write/prompts/genres/dark/writer.md:1-5](), [.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:1-5]()

---

# Page: Configuration & Infrastructure

# Configuration & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/.gitignore
- .claude/agents/pacing-checker.md
- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py
- .claude/scripts/requirements.txt
- .claude/settings.local.json

</details>



This section documents the foundational infrastructure, configuration resolution logic, and environment setup required for the Webnovel Writer system. The system employs a multi-layered configuration strategy that bridges the CLI environment, the local project data, and the global user settings.

## Configuration Resolution Strategy

The system resolves configuration through a hierarchical lookup process, ensuring that local project overrides take precedence over global defaults. This is primarily managed by the `DataModulesConfig` class and helper functions in the data modules.

### Configuration Hierarchy
1.  **Environment Variables**: Highest priority. Loaded from the shell or a `.env` file in the project root [ .claude/scripts/data_modules/config.py:7-9, 17-37]().
2.  **Global UI Config**: The system attempts to read from `~/.webnovel_writer/config/ai_config.json` to synchronize settings with the Web UI [ .claude/scripts/data_modules/config.py:42-73]().
3.  **DataModulesConfig Defaults**: Hardcoded fallback values for thresholds, timeouts, and API endpoints [ .claude/scripts/data_modules/config.py:111-203]().

### DataModulesConfig Class
The `DataModulesConfig` class serves as the central source of truth for all data-related parameters, including database paths, API concurrency limits, and narrative pacing constraints [ .claude/scripts/data_modules/config.py:77-203]().

| Category | Key Parameters | Purpose |
| :--- | :--- | :--- |
| **Project Paths** | `state_file`, `index_db`, `chapters_dir` | Defines the v5.1 hybrid storage layout [ .claude/scripts/data_modules/config.py:83-108](). |
| **API Tuning** | `embed_concurrency`, `api_max_retries` | Controls throughput for RAG and extraction [ .claude/scripts/data_modules/config.py:133-144](). |
| **RAG/Retrieval** | `vector_top_k`, `rrf_k`, `bm25_top_k` | Parameters for the hybrid search fusion [ .claude/scripts/data_modules/config.py:146-154](). |
| **Pacing (Strand)** | `strand_quest_max_consecutive` | Hard constraints for the Strand Weave system [ .claude/scripts/data_modules/config.py:198-203](). |

**Sources:** [ .claude/scripts/data_modules/config.py:7-203]()

## Infrastructure Components

The infrastructure consists of Python-based utilities, API clients for LLM services, and security measures for data integrity.

### API & Connectivity
The `EmbeddingAPIClient` manages connections to embedding and reranking services. It supports three rerank modes: `openai` (standard /v1/rerank), `modal` (custom), and `embedding` (cosine similarity fallback) [ .claude/scripts/data_modules/api_client.py:4-18]().

### Configuration Flow Diagram
The following diagram illustrates how configuration data flows from the environment and disk into the code entities.

**Configuration Resolution Flow**
```mermaid
graph TD
    ENV[".env / Shell Variables"] -->|Priority 1| DMC["DataModulesConfig (Code Entity)"]
    UI_JSON["~/.webnovel_writer/config/ai_config.json"] -->|Priority 2| DMC
    DEFAULTS["Hardcoded Defaults"] -->|Priority 3| DMC

    DMC -->|Provides Paths| SM["StateManager (state.json)"]
    DMC -->|Provides Paths| IM["IndexManager (index.db)"]
    DMC -->|Provides API Keys| AC["EmbeddingAPIClient"]
    
    AC -->|Uses| SEM["asyncio.Semaphore"]
    AC -->|Calls| EP["/v1/embeddings"]
```
**Sources:** [ .claude/scripts/data_modules/config.py:17-73](), [ .claude/scripts/data_modules/api_client.py:38-56]()

## Environment & Dependencies

The system requires Python 3.8+ and relies on a minimal set of core dependencies to maintain portability across CLI and Web environments.

### Python Dependencies
Core dependencies are managed via `.claude/scripts/requirements.txt` [ .claude/scripts/requirements.txt:1-10]():
- `aiohttp`: Used by `EmbeddingAPIClient` for asynchronous API calls [ .claude/scripts/data_modules/api_client.py:21, 52-56]().
- `filelock`: Used by `StateManager` to prevent race conditions during atomic writes to `state.json` [ .claude/scripts/requirements.txt:6]().

### Project Structure & Git
The `.claude/.gitignore` ensures that environment-specific files, virtual environments, and temporary test artifacts are not committed to version control [ .claude/.gitignore:1-28](). Local permissions for the Claude Code environment (such as allowed bash commands and script execution) are defined in `.claude/settings.local.json` [ .claude/settings.local.json:1-32]().

## Child Pages

### [Python Scripts & Utilities](#7.1)
Covers the standalone utility layer located in `.claude/scripts/`. This includes the `workflow_manager.py` for session recovery, `status_reporter.py` for health checks, and `archive_manager.py` for database pruning.
For details, see [Python Scripts & Utilities](#7.1).

### [Testing & Data Integrity](#7.2)
Documents the validation framework, including the `pytest` suite in `data_modules/tests/` and stress-test scripts designed to verify system stability at 500-chapter scales. Covers the atomic write guarantees and index recovery procedures.
For details, see [Testing & Data Integrity](#7.2).

**Sources:** [ .claude/scripts/requirements.txt:1-10](), [ .claude/.gitignore:1-28](), [ .claude/settings.local.json:1-32](), [ .claude/agents/pacing-checker.md:36-45]()

---

# Page: Python Scripts & Utilities

# Python Scripts & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/archive_manager.py
- .claude/scripts/data_modules/entity_linker.py
- .claude/scripts/data_modules/tests/test_data_modules.py
- .claude/scripts/init_project.py
- .claude/scripts/requirements.txt
- .claude/scripts/status_reporter.py
- .claude/skills/webnovel-query/references/tag-specification.md

</details>



This page serves as a technical reference for the standalone Python scripts and utility modules located in `.claude/scripts/`. These tools handle critical infrastructure tasks including project initialization, state persistence, data archiving, and system health reporting.

## Overview of Script Infrastructure

The scripts are designed to bridge the gap between the high-level Claude Code skills and the low-level data persistence layer. They ensure that even as a webnovel grows to millions of words, the system remains performant through intelligent archiving and atomic data operations.

### Key Components
- **Lifecycle Management**: `init_project.py` and `workflow_manager.py`.
- **Data Persistence & Safety**: `security_utils.py`, `backup_manager.py`, and `archive_manager.py`.
- **Analysis & Reporting**: `status_reporter.py`.
- **Utility Modules**: `chapter_paths.py` and `update_state.py`.

---

## Project Initialization & Lifecycle

The initialization process sets up the directory structure and the foundational `state.json` file.

### init_project.py
This script is the "sole allowed entry point" for generating the project structure [ .claude/scripts/init_project.py:12-14 ](). It creates the standard directory tree (e.g., `设定集/`, `正文/`, `审查报告/`) and initializes the v5.1 schema for `state.json` [ .claude/scripts/init_project.py:229-244 ]().

**Key Function: `_ensure_state_schema(state)`**
Ensures `state.json` contains mandatory fields while keeping it lean (< 5KB) by excluding entity data now stored in `index.db` [ .claude/scripts/init_project.py:52-59 ]().
- **Fields**: `project_info`, `progress`, `protagonist_state`, `strand_tracker`, and `plot_threads` [ .claude/scripts/init_project.py:61-91 ]().

### workflow_manager.py
Manages interruption recovery and session state. It tracks the current step in the multi-stage writing pipeline (Context -> Gen -> Review -> Polish -> Extract) to allow the `/webnovel-resume` skill to restart from the last successful checkpoint.

Sources: [ .claude/scripts/init_project.py:1-114 ](), [ .claude/scripts/init_project.py:225-246 ]()

---

## Data & Archive Management

As the project scales, these scripts prevent `state.json` from becoming a performance bottleneck and ensure data integrity.

### archive_manager.py
Implements a pruning strategy to move inactive data from `state.json` to `.webnovel/archive/` [ .claude/scripts/archive_manager.py:7-16 ]().

**Archive Criteria:**
| Data Type | Trigger Condition | Target File |
| :--- | :--- | :--- |
| **Characters** | > 50 chapters since last appearance (Minor/Side tiers) | `archive/characters.json` |
| **Plot Threads** | Status is "Resolved" and > 20 chapters old | `archive/plot_threads.json` |
| **Reviews** | Older than 50 chapters | `archive/reviews.json` |

The script uses `IndexManager` to identify inactive entities in the SQLite database [ .claude/scripts/archive_manager.py:150-160 ]().

### security_utils.py
Provides low-level primitives for safe file operations.
- **`atomic_write_json`**: Ensures that file writes do not corrupt data if the process is interrupted. It writes to a temporary file first and then renames it [ .claude/scripts/archive_manager.py:112-115 ]().
- **`create_secure_directory`**: Creates directories with restricted permissions to protect project data [ .claude/scripts/archive_manager.py:82-86 ]().

**Data Flow: State Update and Archiving**
Title: State Management and Archiving Flow
```mermaid
graph TD
    subgraph "Execution Space"
        UA["update_state.py"]
        AM["ArchiveManager"]
    end

    subgraph "Persistence Layer"
        SJ["state.json"]
        IDB["index.db (SQLite)"]
        ARC["/archive/*.json"]
    end

    UA -->|1. Update Progress| SJ
    UA -->|2. Sync Entities| IDB
    AM -->|3. Check Thresholds| SJ
    AM -->|4. Query Inactivity| IDB
    AM -->|5. Move Data| ARC
    AM -.->|6. Cleanup| SJ
```
Sources: [ .claude/scripts/archive_manager.py:7-32 ](), [ .claude/scripts/archive_manager.py:150-190 ](), [ .claude/scripts/archive_manager.py:112-115 ]()

---

## Status & Health Reporting

### status_reporter.py
Generates a comprehensive Markdown health report (`.webnovel/health_report.md`) to provide authors with a "macro view" of their work [ .claude/scripts/status_reporter.py:5-18 ]().

**Key Metrics Tracked:**
1.  **Character Drop-off**: Detects characters who haven't appeared for a significant duration [ .claude/scripts/status_reporter.py:46-52 ]().
2.  **Foreshadowing Urgency**: Ranks unresolved plot threads based on "distance" (word count/chapters) since they were planted [ .claude/scripts/status_reporter.py:54-60 ]().
3.  **Strand Weave Balance**: Calculates the ratio of Quest, Fire, and Constellation strands using data extracted from chapter metadata [ .claude/scripts/status_reporter.py:13-14 ]().
4.  **Cool-Point Density**: Analyzes the frequency of "high-point" scenes across the manuscript [ .claude/scripts/status_reporter.py:10-11 ]().

**Entity and Status Mapping**
Title: Status Reporter Data Mapping
```mermaid
graph LR
    subgraph "Code Entities"
        SR["StatusReporter class"]
        IM["IndexManager"]
        EP["extract_chapter_num_from_filename"]
    end

    subgraph "Report Sections"
        CH["Character Heatmap"]
        FS["Foreshadowing Urgency"]
        SW["Strand Weave Ratio"]
    end

    SR -->|calls| IM
    SR -->|uses| EP
    IM -->|queries| CH
    IM -->|queries| FS
    SR -->|parses MD metadata| SW
```
Sources: [ .claude/scripts/status_reporter.py:3-18 ](), [ .claude/scripts/status_reporter.py:124-149 ](), [ .claude/scripts/status_reporter.py:205-225 ]()

---

## Data Modules (Internal Utilities)

The `data_modules/` directory contains Python classes that encapsulate the core logic for the v5.1 hybrid storage architecture.

### EntityLinker
Located in `.claude/scripts/data_modules/entity_linker.py`, this class handles entity disambiguation and alias management [ .claude/scripts/data_modules/entity_linker.py:4-15 ]().
- **Confidence Scoring**: Categorizes AI extractions into `auto`, `warn`, or `manual` based on thresholds (High/Medium) defined in `DataModulesConfig` [ .claude/scripts/data_modules/entity_linker.py:75-88 ]().
- **Alias Resolution**: Maps mentions (e.g., "Xiao Yan", "Chief Xiao") to a unique `entity_id` using the `aliases` table in `index.db` [ .claude/scripts/data_modules/entity_linker.py:50-67 ]().

### StateManager
Central coordinator for `state.json` updates. It provides high-level methods like `process_chapter_result` to atomically update progress, record state changes (e.g., cultivation level breaks), and register new relationships [ .claude/scripts/data_modules/tests/test_data_modules.py:175-207 ]().

### IndexManager
The SQLite interface for `index.db`. It handles the storage of all structured entity data, chapter metadata, and scene slices [ .claude/scripts/data_modules/entity_linker.py:40-48 ]().

Sources: [ .claude/scripts/data_modules/entity_linker.py:1-88 ](), [ .claude/scripts/data_modules/tests/test_data_modules.py:110-207 ]()

---

## Testing & Integrity

### test_data_modules.py
Contains the unit test suite for the utility scripts. It validates:
- **Entity Linking**: Alias registration and one-to-many mapping [ .claude/scripts/data_modules/tests/test_data_modules.py:36-72 ]().
- **State Changes**: Recording and retrieving historical changes to entity attributes [ .claude/scripts/data_modules/tests/test_data_modules.py:141-159 ]().
- **Schema Compatibility**: Ensuring that projects initialized with `init_project.py` are fully compatible with `StateManager` [ .claude/scripts/data_modules/tests/test_data_modules.py:208-226 ]().

### requirements.txt
Lists core dependencies:
- `aiohttp`: For asynchronous API calls to LLM providers [ .claude/scripts/requirements.txt:5 ]().
- `filelock`: For managing concurrency when multiple agents access `state.json` [ .claude/scripts/requirements.txt:6 ]().

Sources: [ .claude/scripts/data_modules/tests/test_data_modules.py:1-226 ](), [ .claude/scripts/requirements.txt:1-10 ]()

---

# Page: Testing & Data Integrity

# Testing & Data Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/scripts/archive_manager.py
- .claude/scripts/data_modules/entity_linker.py
- .claude/scripts/data_modules/tests/test_data_modules.py
- .claude/scripts/init_project.py
- .claude/scripts/status_reporter.py
- .claude/skills/webnovel-query/references/tag-specification.md

</details>



This page documents the validation framework and safety mechanisms of the Webnovel Writer system. It covers the automated test suite, the stress-testing infrastructure for long-form narrative consistency, and the multi-layered data integrity protocols (atomic writes, concurrency locking, and recovery procedures) required to support projects exceeding 2 million words.

## Test Suite Architecture

The system employs a modular testing approach located in `data_modules/tests/`. The primary focus is on validating the hybrid storage engine (v5.1) where data is split between `state.json` and SQLite-based `index.db`.

### Core Test Modules
The `TestEntityLinker` and `TestStateManager` classes in `data_modules/tests/test_data_modules.py` provide the baseline for data integrity validation.

| Test Class | Focus Area | Key Validations |
|:---|:---|:---|
| `TestEntityLinker` | Alias Resolution | One-to-many alias mapping, confidence threshold evaluation, and entity ID lookup. [data_modules/tests/test_data_modules.py:36-108]() |
| `TestStateManager` | State Persistence | Entity CRUD operations, state change history tracking, and relationship integrity. [data_modules/tests/test_data_modules.py:110-207]() |
| `TestDataSchema` | Schema Evolution | Compatibility between `init_project.py` generated files and `StateManager` APIs. [data_modules/tests/test_data_modules.py:208-227]() |

### Data Flow: Code Entities to Persistence
The following diagram illustrates how test entities move from natural language mentions in the code space to structured storage.

**Entity Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mention: 'Xiao Yan'"]
        B["Action: 'Breakthrough'"]
    end

    subgraph "Code Entity Space (data_modules)"
        C["EntityLinker.lookup_alias()"]
        D["StateManager.record_state_change()"]
        E["DisambiguationResult"]
    end

    subgraph "Persistence Space"
        F[("index.db: aliases table")]
        G[("index.db: state_changes table")]
        H[("state.json: progress")]
    end

    A --> C
    C -- "Query" --> F
    C -- "Return ID" --> E
    E --> D
    B --> D
    D -- "SQL Write" --> G
    D -- "JSON Write" --> H
```
**Sources:** [data_modules/tests/test_data_modules.py:39-61](), [data_modules/entity_linker.py:35-50](), [data_modules/entity_linker.py:75-88]()

---

## Data Integrity & Safety Guarantees

To prevent data corruption during the long-running writing process (which may span months), the system implements three primary safety layers.

### 1. Atomic Write Pattern
All modifications to `state.json` and configuration files use an atomic write pattern via `atomic_write_json`. This ensures that a crash during a write operation does not leave the file in a truncated or corrupted state.
- **Implementation**: The data is first written to a temporary file (`.tmp`), flushed to disk, and then renamed to the target filename. [init_project.py:28-28](), [archive_manager.py:112-115]()

### 2. Filelock Concurrency Model
The `StateManager` and `ArchiveManager` utilize file-based locking (`use_lock=True`) to prevent race conditions between the Web UI backend (FastAPI) and the CLI tools (Claude Code).
- **Behavior**: If a skill is updating the state, the archive manager or background status reporter will wait for the lock to release before attempting modifications. [archive_manager.py:114-114]()

### 3. Archive & Pruning Strategy
To maintain performance at a 500-1000 chapter scale, the `ArchiveManager` implements a "Cold Storage" strategy for `state.json`.
- **Trigger Conditions**: Triggered if `state.json` exceeds 1.0MB or every 10 chapters. [archive_manager.py:94-100]()
- **Pruning Logic**:
    - **Inactive Characters**: Entities (tier: "支线" or "装饰") not appearing for >50 chapters. [archive_manager.py:152-175]()
    - **Resolved Plot Threads**: Foreshadowing marked as "已回收" for >20 chapters. [archive_manager.py:192-205]()

**Data Integrity Hierarchy**
```mermaid
graph BT
    subgraph "Safety Layers"
        L1["Atomic Writes (Rename Pattern)"]
        L2["File Locking (flock/portalocker)"]
        L3["Automatic Backups (.webnovel/backups/)"]
    end

    subgraph "Entity Logic"
        M1["security_utils.atomic_write_json"]
        M2["ArchiveManager.save_state"]
        M3["init_project._ensure_state_schema"]
    end

    M1 --> L1
    M2 --> L2
    M3 --> L3
```
**Sources:** [archive_manager.py:63-100](), [init_project.py:52-113](), [archive_manager.py:112-115]()

---

## Recovery & Rebuild Procedures

In the event of database desynchronization or corruption, the system provides recovery paths via index and vector rebuilds.

### Index Rebuild (index.db)
The `StatusReporter` and `IndexManager` can reconstruct the `index.db` by re-scanning the `正文/` (chapters) directory.
- **Scan Logic**: The `scan_chapters()` function iterates through all Markdown files, extracts chapter numbers using `extract_chapter_num_from_filename`, and re-parses the "本章统计" (Chapter Stats) block. [status_reporter.py:162-210]()
- **Entity Recovery**: If entities are missing from the SQLite tables, the reporter attempts to resolve them using the `canonical_name` and `protagonist_state` stored in the `state.json` backup. [status_reporter.py:173-189]()

### Status & Health Reporting
The `StatusReporter` serves as the primary diagnostic tool for data integrity. It generates a `health_report.md` that highlights:
- **Character Dropout**: Characters missing for excessive chapter ranges (Red/Yellow alerts). [status_reporter.py:46-52]()
- **Foreshadowing Expiry**: Plot threads that have remained un-resolved beyond their target chapter range. [status_reporter.py:54-59]()
- **Strand Weave Violations**: Imbalances in the Quest/Fire/Constellation pacing ratios. [status_reporter.py:13-14]()

**Diagnostic Flow**
| Component | Function | Recovery Action |
|:---|:---|:---|
| `status_reporter.py` | `scan_chapters` | Rebuilds chapter-entity mapping from disk. [status_reporter.py:162-228]() |
| `archive_manager.py` | `restore_character` | Moves entity from `archive/` back to active index. [archive_manager.py:25-26]() |
| `init_project.py` | `_ensure_state_schema` | Repairs missing or corrupted keys in `state.json`. [init_project.py:52-78]() |

**Sources:** [status_reporter.py:124-160](), [archive_manager.py:63-100](), [init_project.py:52-113]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/high-point-checker.md
- .claude/references/entity-management-spec.md
- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py
- .claude/scripts/data_modules/index_manager.py
- .claude/scripts/data_modules/sql_state_manager.py
- .claude/scripts/data_modules/state_manager.py
- .claude/skills/webnovel-init/SKILL.md
- .claude/skills/webnovel-init/references/genre-tropes.md
- .claude/skills/webnovel-plan/SKILL.md
- .claude/skills/webnovel-plan/references/strand-weave-pattern.md
- .claude/skills/webnovel-query/references/system-data-flow.md
- .claude/skills/webnovel-resume/references/workflow-resume.md
- .claude/skills/webnovel-review/SKILL.md
- .claude/skills/webnovel-review/references/cool-points-guide.md
- .claude/skills/webnovel-write/SKILL.md
- .claude/skills/webnovel-write/references/polish-guide.md
- README.md

</details>



This glossary provides definitions for codebase-specific terms, technical components, and Chinese webnovel domain jargon used throughout the **Webnovel Writer** system. It serves as a reference for onboarding engineers to understand the mapping between narrative concepts and their implementation in code.

## Core System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Context Pack** | A JSON bundle assembled before writing that contains all necessary state, RAG results, and outlines. | `Context Agent` output in [README.md:180-202]() |
| **Data Chain** | The automated pipeline that extracts entities and updates state after a chapter is written. | `Data Agent` in [README.md:207-236]() |
| **Dual-Agent** | The architectural split between the **Context Agent** (Read) and **Data Agent** (Write). | [README.md:162-162]() |
| **Skill** | A high-level workflow triggered via Claude Code slash commands (e.g., `/webnovel-write`). | [.claude/skills/]() directory |
| **Subagent** | Specialized LLM personas invoked by Skills to perform discrete tasks like quality checking. | [.claude/agents/]() directory |

**Sources:** [README.md:160-238](), [.claude/skills/webnovel-write/SKILL.md:30-65]()

---

## Domain Jargon (Webnovel Concepts)

### Cool-Points (爽点 - Shuǎng Diǎn)
The fundamental unit of reader satisfaction. The system categorizes these into 6 standard execution modes to ensure narrative impact.
*   **Implementation**: Checked by `high-point-checker`.
*   **Logic**: Follows the **30/40/30 Formula** (30% Setup, 40% Delivery, 30% Twist).
*   **Code Reference**: [.claude/agents/high-point-checker.md:25-35](), [.claude/skills/webnovel-review/references/cool-points-guide.md:52-68]()

### Strand Weave (节奏系统)
A pacing methodology that balances three narrative "strands" to prevent reader fatigue.
*   **Quest**: Main plot/conflict (Target: 60%).
*   **Fire**: Character relationships/emotions (Target: 20%).
*   **Constellation**: World-building/lore (Target: 20%).
*   **Code Reference**: `Pacing Checker` in [README.md:40-53](), `DataModulesConfig` limits in [.claude/scripts/data_modules/config.py:198-203]()

### Golden Finger (金手指 - Jīn Shǒu Zhǐ)
The "cheat" or unique power-up the protagonist possesses (e.g., a System, a leveling artifact).
*   **Implementation**: Defined during project initialization and stored in `state.json`.
*   **Code Reference**: [.claude/skills/webnovel-init/SKILL.md:95-124]()

---

## Technical Components & Data Flow

### Hybrid Storage Architecture (v5.1)
The system uses a three-tier storage model to balance speed, searchability, and scalability.

1.  **`state.json`**: Lightweight runtime state (<5KB). Managed by `StateManager`.
2.  **`index.db`**: SQLite database for structured entities, aliases, and relationships. Managed by `IndexManager`.
3.  **`vectors.db`**: Vector database for RAG (Retrieval-Augmented Generation).

#### Data Flow: Natural Language to Code Entities
The following diagram illustrates how text generated by the LLM is transformed into structured data within the system.

**Text-to-Entity Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter Content (Markdown)"]
    end

    subgraph "Processing Space (Data Agent)"
        B["Entity Extraction (AI)"]
        C["Disambiguation Logic"]
        D["Confidence Scoring"]
    end

    subgraph "Code Entity Space (Data Layer)"
        E[(".claude/scripts/data_modules/state_manager.py:StateManager")]
        F[(".claude/scripts/data_modules/index_manager.py:IndexManager")]
        G[("index.db (SQLite)")]
        H[("state.json (JSON)")]
    end

    A --> B
    B --> C
    C --> D
    D -- "Confidence > 0.8" --> E
    E --> F
    F --> G
    E --> H
```
**Sources:** [.claude/scripts/data_modules/state_manager.py:80-128](), [.claude/references/entity-management-spec.md:100-132](), [.claude/scripts/data_modules/index_manager.py:152-210]()

---

## Technical Definitions Table

| Term | Implementation Detail | File Path |
| :--- | :--- | :--- |
| **Atomic Write** | Ensures `state.json` is never corrupted during concurrent agent writes using file locks. | [.claude/scripts/data_modules/state_manager.py:196-205]() |
| **Entity Tier** | Categorization of entities into `Core`, `Important`, `Secondary`, or `Decorative`. | [.claude/scripts/data_modules/index_manager.py:58-70]() |
| **RRF Fusion** | Reciprocal Rank Fusion used to combine BM25 and Vector search results. | [.claude/scripts/data_modules/config.py:146-149]() |
| **OOC** | "Out Of Character" - A check performed to ensure character actions align with their profile. | [.claude/skills/webnovel-write/references/polish-guide.md:49-51]() |
| **Anti-AI Detection** | A regex and frequency-based check for "GPT-isms" like "Furthermore" or "In conclusion". | [.claude/skills/webnovel-write/references/polish-guide.md:107-118]() |

---

## Entity Linking & RAG Logic

The system resolves narrative references (e.g., "The Sect Leader") to specific IDs (e.g., `loc_tianyunzong_leader`) using an alias-matching system.

**Context Assembly & Retrieval Flow**
```mermaid
graph LR
    subgraph "Input"
        Outline["Chapter Outline"]
    end

    subgraph "Context Agent Pipeline"
        Resolve[(".claude/scripts/data_modules/sql_state_manager.py:resolve_alias")]
        Search[(".claude/scripts/data_modules/api_client.py:EmbeddingAPIClient")]
        Build[(".claude/scripts/data_modules/state_manager.py:_ensure_state_schema")]
    end

    subgraph "Data Sources"
        DB[("index.db: aliases table")]
        VEC[("vectors.db")]
        STATE[("state.json: protagonist_state")]
    end

    Outline --> Resolve
    Resolve --> DB
    Outline --> Search
    Search --> VEC
    Build --> STATE
    
    Resolve & Search & Build --> Pack["Context Pack JSON"]
```
**Sources:** [.claude/scripts/data_modules/sql_state_manager.py:176-182](), [.claude/scripts/data_modules/api_client.py:38-50](), [.claude/skills/webnovel-write/SKILL.md:30-60]()

## Abbreviations

*   **RAG**: Retrieval-Augmented Generation.
*   **BM25**: Best Matching 25 (Keyword ranking function).
*   **SSE**: Server-Sent Events (Used for streaming LLM responses in Web UI).
*   **OOC**: Out of Character.
*   **GF**: Golden Finger.

**Sources:** [.claude/scripts/data_modules/config.py:145-150](), [.claude/scripts/data_modules/api_client.py:4-18](), [README.md:144-145]()