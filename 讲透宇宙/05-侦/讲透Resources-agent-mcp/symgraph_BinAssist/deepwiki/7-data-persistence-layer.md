<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 7 Data Persistence Layer · fetched 2026-11-16 -->

# Data Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/settings_service.py](src/services/settings_service.py)

</details>



The Data Persistence Layer in BinAssist is responsible for the lifecycle of all non-volatile data, including user configurations, binary analysis results, LLM conversation histories, and semantic knowledge graphs. It utilizes two distinct SQLite databases located in the Binary Ninja user directory to separate global application state from binary-specific analysis data.

### Architecture Overview

Persistence is managed by two primary singleton services: `SettingsService` and `AnalysisDBService`. Both services implement thread-safe access patterns using reentrant locks (`threading.RLock`) to ensure database integrity during concurrent operations from background worker threads and the UI.

#### Database Separation
| Database | Service | Scope | Primary Contents |
| :--- | :--- | :--- | :--- |
| `settings.db` | `SettingsService` | Global | LLM/MCP providers, API keys, UI preferences, OAuth tokens. |
| `analysis.db` | `AnalysisDBService` | Per-Binary | Function explanations, chat history, GraphRAG nodes/edges. |

**Data Flow and Service Interaction**
The following diagram illustrates how various services interact with the persistence layer to retrieve configuration and store analysis results.

**Persistence Layer Interaction Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SettingsService["SettingsService (singleton)"]
        AnalysisDBService["AnalysisDBService (singleton)"]
        DBMigrations["DatabaseMigrations"]
    end

    subgraph "Storage Space"
        settings_db[("settings.db")]
        analysis_db[("analysis.db")]
    end

    subgraph "Consumer Services"
        LLMProviderFactory["LLMProviderFactory"]
        GraphStore["GraphStore"]
        ExplainController["ExplainController"]
        QueryController["QueryController"]
    end

    LLMProviderFactory -- "get_active_provider()" --> SettingsService
    ExplainController -- "get_analysis()" --> AnalysisDBService
    QueryController -- "save_chat_message()" --> AnalysisDBService
    GraphStore -- "CRUD operations" --> AnalysisDBService

    SettingsService -- "SQL" --> settings_db
    AnalysisDBService -- "SQL" --> analysis_db
    DBMigrations -- "migrate_analysis_db()" --> analysis_db
end
```
Sources: [src/services/settings_service.py:27-59](), [src/services/analysis_db_service.py:29-60](), [src/services/db_migrations.py:89-116]()

---

### Analysis Database (`analysis.db`)

The `AnalysisDBService` manages the `analysis.db` file. This database acts as the long-term memory for BinAssist's analysis of specific binaries. Data is indexed by a binary hash (SHA256) to ensure that explanations and chat histories remain contextually relevant even when multiple binaries are open.

Key responsibilities include:
*   **Context Caching**: Storing LLM-generated summaries for functions and lines to avoid redundant API calls [src/services/analysis_db_service.py:31-33]().
*   **Conversation Persistence**: Storing full chat histories, including provider-specific "native" message formats to support complex tool-calling metadata [src/services/db_migrations.py:159-190]().
*   **GraphRAG Storage**: Persisting the semantic knowledge graph (nodes, edges, and communities) and providing FTS5 full-text search capabilities over decompiled code and summaries [src/services/analysis_db_service.py:156-186]().

For a deep dive into the schema and hash-based retrieval, see [Analysis Database (analysis.db)](#7.1).

Sources: [src/services/analysis_db_service.py:1-120](), [src/services/db_migrations.py:159-200]()

---

### Settings Database (`settings.db`)

The `SettingsService` manages the `settings.db` file, which stores global application state. Unlike the analysis database, these settings are binary-agnostic and persist across different Binary Ninja sessions and files.

Key responsibilities include:
*   **Provider Management**: CRUD operations for LLM providers (OpenAI, Anthropic, Ollama, etc.) and MCP (Model Context Protocol) servers [src/services/settings_service.py:102-140]().
*   **Secrets Storage**: Securely storing API keys and OAuth credentials (refresh tokens) for cloud providers [src/services/settings_service.py:167-174]().
*   **System Prompts**: Versioning and managing the system prompts used to guide LLM behavior across different tabs [src/services/settings_service.py:155-175]().

For details on the serialization layer and provider configurations, see [Settings Database (settings.db)](#7.2).

Sources: [src/services/settings_service.py:83-145](), [src/services/settings_service.py:167-175]()

---

### Migration System

BinAssist uses a centralized migration utility, `DatabaseMigrations`, to handle schema evolution. When the plugin initializes, it checks the `schema_version` table in each database and applies pending migration scripts sequentially.

**Migration Lifecycle**
```mermaid
sequenceDiagram
    participant S as SettingsService/AnalysisDBService
    participant M as DatabaseMigrations
    participant DB as SQLite File

    S->>M: get_schema_version(db_path)
    M->>DB: SELECT version FROM schema_version
    DB-->>M: current_version (e.g., 2)
    M-->>S: version 2
    
    S->>M: migrate_analysis_db(db_path)
    Note over M: Check migrations > 2
    M->>M: _migration_003_native_message_storage()
    M->>DB: ALTER TABLE / CREATE TABLE
    M->>M: set_schema_version(db_path, 3)
    M->>DB: INSERT INTO schema_version
    M-->>S: Success
```
Sources: [src/services/db_migrations.py:24-55](), [src/services/db_migrations.py:89-116]()

**Schema Evolution Examples:**
*   **Migration 003**: Introduced `BNChatMessages` for native provider format storage [src/services/db_migrations.py:159-160]().
*   **Migration 006**: Enabled FTS5 virtual tables for the semantic graph [src/services/db_migrations.py:100-100]().
*   **Migration 010**: Added support for agent transcripts and tool approval logs [src/services/db_migrations.py:104-104]().

Sources: [src/services/db_migrations.py:89-105]()

---

