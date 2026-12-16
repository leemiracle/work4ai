<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 9 Data Persistence and Storage · fetched 2026-11-19 -->

# Data Persistence and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)

</details>



## Purpose and Scope

This document describes the data persistence mechanisms in AstrBot, covering the structured database layer, file-based configuration, and specialized media management. AstrBot uses a multi-layered storage approach: **SQLModel (SQLAlchemy)** for structured relational data, a hierarchical **File System** for configuration and media, and specialized session managers for state synchronization. Relational data is primarily stored in SQLite, while complex objects like message chains, tool schemas, and persona instructions are handled via JSON-typed columns within the relational schema.

For specific details on schema and implementation, see the child pages:
- [Database Architecture](#9.1) — Explain SQLite setup, tables, and the database helper abstraction
- [File Storage and Directory Structure](#9.2) — Cover data paths, plugin storage, attachments, and temporary files
- [Conversation and Message History](#9.3) — Detail platform_session, platform_message_history, conversation management, and persistent group message history with LLM search tool
- [Attachment and Media Storage](#9.4) — Explain the attachments table, file uploads, and retrieval mechanisms

---

## Database Architecture

AstrBot utilizes **SQLite** as its primary relational engine, abstracted through **SQLModel** and **SQLAlchemy**. The system implements an asynchronous database helper `SQLiteDatabase` that manages connection pooling with a 30s busy timeout to ride out brief write bursts from concurrent operations [astrbot/core/db/sqlite.py:50-64](). The `BaseDatabase` abstract class provides the foundation for session management using `async_sessionmaker` [astrbot/core/db/__init__.py:34-57]().

### Code-to-Entity Mapping

The following diagram bridges high-level storage concepts to the specific Python classes and database tables defined in the codebase.

Title: "Database Code-to-Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DB["DatabaseEngine"]
        PO["DataModelsPO"]
        Stats["UsageStatistics"]
        Conv["ChatHistory"]
        Cron["ScheduledTasks"]
        Pers["AIPersonas"]
        Prefs["SharedPreferences"]
    end

    subgraph "CodeEntitySpace"
        SQLite["SQLiteDatabase"]
        BaseDB["BaseDatabase"]
        SQLM["SQLModelMetadata"]
        SP["SharedPreferences"]
        
        P_Stat["PlatformStat"]
        Pr_Stat["ProviderStat"]
        C_V2["ConversationV2"]
        P_Hist["PlatformMessageHistory"]
        Cron_T["CronJob"]
        Pers_T["Persona"]
        Proj_T["ChatUIProject"]
        Pref_T["Preference"]
    end

    DB --- SQLite
    SQLite --|> BaseDB
    PO --- SQLM
    SQLM --> P_Stat
    SQLM --> Pr_Stat
    SQLM --> C_V2
    SQLM --> P_Hist
    SQLM --> Cron_T
    SQLM --> Pers_T
    SQLM --> Proj_T
    SQLM --> Pref_T
    
    Stats --- P_Stat
    Stats --- Pr_Stat
    Conv --- C_V2
    Conv --- P_Hist
    Cron --- Cron_T
    Pers --- Pers_T
    Prefs --- SP
    SP --- Pref_T
```
Sources: [astrbot/core/db/sqlite.py:50-65](), [astrbot/core/db/po.py:19-303](), [astrbot/core/db/__init__.py:34-57]()

### Core Database Operations
The `SQLiteDatabase` class provides methods for managing platform statistics, conversation metadata, and message history. It includes forward-compatibility logic in `initialize()` to ensure legacy tables like `personas` are updated with `folder_id`, `sort_order`, and `skills` columns during startup [astrbot/core/db/sqlite.py:57-137](). It also ensures `platform_message_history` contains `llm_checkpoint_id` for conversation tracking [astrbot/core/db/sqlite.py:140-165]().

For details, see [Database Architecture](#9.1).

Sources: [astrbot/core/db/sqlite.py:57-165](), [astrbot/core/db/po.py:67-179]()

---

## File Storage and Directory Structure

AstrBot maintains a centralized data directory to store non-relational assets. The directory structure is managed to separate configuration, plugins, and temporary assets. The `SharedPreferences` system uses a JSON file as a fallback/overlay for the `Preference` table, employing an asynchronous write queue to ensure performance without blocking the main event loop.

### Storage Hierarchy
The system handles a variety of persistence needs through specific data models and file paths.

| Category | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Conversations** | LLM-formatted message history | `ConversationV2` [astrbot/core/db/po.py:67-109]() |
| **Personas** | AI instruction sets and prompts | `Persona` [astrbot/core/db/po.py:145-179]() |
| **Attachments** | Metadata for images and files | `Attachment` [astrbot/core/db/po.py:253-265]() |
| **Preferences** | User/System settings & KV store | `Preference` [astrbot/core/db/po.py:214-226]() |
| **Projects** | Dashboard WebChat workspaces | `ChatUIProject` [astrbot/core/db/po.py:278-303]() |

For details, see [File Storage and Directory Structure](#9.2).

Sources: [astrbot/core/db/po.py:67-303]()

---

## Conversation and Message History

Message history is split into raw platform logs and structured LLM conversations. `ConversationV2` stores OpenAI-formatted message lists in a `JSON` column and tracks `token_usage` [astrbot/core/db/po.py:67-91](). `PlatformMessageHistory` acts as a ledger for platform events, storing raw content and optional `llm_checkpoint_id` [astrbot/core/db/po.py:236-250](). The `ConversationManager` coordinates between the database and shared preferences, maintaining session-to-conversation mappings [astrbot/core/conversation_mgr.py:19-28](). It provides methods to switch between different conversation threads within the same platform session [astrbot/core/conversation_mgr.py:126-137]().

### History Data Flow

Title: "Conversation History Data Flow"
```mermaid
sequenceDiagram
    participant P as "PlatformAdapter"
    participant CM as "ConversationManager"
    participant DB as "SQLiteDatabase"
    participant PMH as "PlatformMessageHistory"
    participant CV2 as "ConversationV2"

    P->>DB: "insert_platform_message_history()"
    DB->>PMH: "INSERT content JSON"
    
    Note over P,CV2: "LLM Interaction occurs"
    
    CM->>DB: "update_conversation()"
    DB->>CV2: "UPDATE content JSON-List"
```
Sources: [astrbot/core/db/__init__.py:200-209](), [astrbot/core/db/po.py:67-109](), [astrbot/core/db/po.py:236-250](), [astrbot/core/conversation_mgr.py:19-28]()

For details, see [Conversation and Message History](#9.3).

---

## Attachment and Media Storage

AstrBot handles media through metadata records stored in the database and physical files mapped to the local file system. The `Attachment` model tracks the file identity, size, name, and associated platform context [astrbot/core/db/po.py:253-265](). Uploaded media is processed via platform adapters and file token services, allowing seamless retrieval during agent execution or chat interactions.

For details, see [Attachment and Media Storage](#9.4).

Sources: [astrbot/core/db/po.py:253-265]()

---

