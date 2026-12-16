<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · extra page Step 1: Context Agent · fetched 2026-11-12 -->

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

