<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 8 API Reference · fetched 2026-11-12 -->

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

