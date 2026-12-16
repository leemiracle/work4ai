<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · extra page Entity Extraction and Disambiguation · fetched 2026-11-12 -->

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

