<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/config.yaml](config/config.yaml)
- [trendradar/__main__.py](trendradar/__main__.py)
- [version_configs](version_configs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within TrendRadar. It serves as a technical reference for onboarding engineers to understand the internal language and implementation details of the system.

## 1. Core Application Concepts

### AppContext
The central dependency injection and service orchestration container. It encapsulates the global configuration and provides access to singleton-like services (Storage, Scheduler, AI) to avoid global state.
*   **Implementation**: `AppContext` class in [trendradar/context.py:47-79]().
*   **Role**: Manages lifecycle, provides formatted time based on configured timezones [trendradar/context.py:160-175](), and initializes the storage backend [trendradar/context.py:183-209]().

Sources: [trendradar/context.py:47-79](), [trendradar/context.py:160-175](), [trendradar/context.py:183-209]()

### Report Modes
The strategy used to determine which news items are included in a notification or report batch.
*   **Daily**: A summary of all matching news collected since the start of the current day [trendradar/__main__.py:47-52]().
*   **Current**: A snapshot of news currently appearing on the hotlists of monitored platforms [trendradar/__main__.py:41-46]().
*   **Incremental**: A delta-only mode that only processes and notifies about news items that have appeared since the last crawl [trendradar/__main__.py:35-40]().

Sources: [trendradar/__main__.py:35-52]()

### NewsItem vs. RSSItem
The internal data structures representing the two primary types of data ingested by the system.
*   **NewsItem**: Represents a trending topic from a platform (e.g., Weibo, Baidu). Includes `rank` and `platform_id` [trendradar/storage/base.py:14-25]().
*   **RSSItem**: Represents a post from a standard RSS/Atom feed. Includes `guid` and `author` [trendradar/storage/base.py:40-52]().

Sources: [trendradar/storage/base.py:14-52]()

## 2. Filtering & Scoring Jargon

### Keyword Matching
The process of filtering news titles against a list of user-defined patterns in `frequency_words.txt`.
*   **Word Groups**: A syntax allowing logical AND matching (e.g., `AI+OpenAI`) [trendradar/core/analyzer.py:23-29]().
*   **Global Filters**: Negative keywords (prefixed with `-`) that exclude a title if matched [trendradar/core/analyzer.py:31-35]().

Sources: [trendradar/core/analyzer.py:23-35]()

### AI Interest Scoring
A semantic filtering mechanism that uses LLMs to score news relevance against a natural language description in `ai_interests.txt`.
*   **Implementation**: `AIFilterPipeline` [trendradar/ai/filter_pipeline.py:43-43]().
*   **Logic**: Titles are scored from 0.0 to 1.0. Only items exceeding `min_score` are retained [config/config.yaml:196-198]().

Sources: [config/config.yaml:196-198](), [trendradar/ai/filter_pipeline.py:43-55]()

### Hotspot Weight (Frequency)
A calculation of how "hot" a topic is based on its recurrence across different platforms or time intervals.
*   **Logic**: Handled by `count_word_frequency` [trendradar/core/analyzer.py:108-115]().

Sources: [trendradar/core/analyzer.py:108-115]()

## 3. Storage & Infrastructure

### Storage Backend
The abstraction layer for data persistence. TrendRadar supports local and remote storage.
*   **Local**: Uses SQLite databases partitioned by date (e.g., `output/db/2023-10-27/news.db`) [trendradar/storage/local.py:15-25]().
*   **Remote**: Syncs data to S3-compatible object storage [trendradar/storage/remote.py:18-30]().
*   **Schema**: Managed via `SQLiteStorageMixin` [trendradar/storage/sqlite_mixin.py:18-27]().

Sources: [trendradar/storage/local.py:15-25](), [trendradar/storage/remote.py:18-30](), [trendradar/storage/sqlite_mixin.py:18-27]()

### MCP (Model Context Protocol)
A protocol used to expose TrendRadar's data to AI agents (like Claude or Cursor).
*   **Server**: Implemented in the `mcp_server` package [mcp_server/__init__.py:1-8]().
*   **Tools**: Functions like `trigger_crawl` [mcp_server/tools/system.py:201-210]() and `query_news` that agents can call.

Sources: [mcp_server/__init__.py:1-8](), [mcp_server/tools/system.py:201-210]()

## 4. System Architecture Diagrams

### Data Flow: Crawl to Storage
The following diagram illustrates how the `DataFetcher` interacts with the `StorageManager` via the `NewsAnalyzer` (the main entry point).

**Diagram: Data Ingestion Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["config.yaml"]
    end

    subgraph "CodeEntitySpace"
        Fetcher["DataFetcher"]
        Analyzer["NewsAnalyzer"]
        Storage["StorageManager"]
        SQLite["sqlite_mixin.py"]
        
        Analyzer --> Fetcher
        Fetcher --> Analyzer
        Analyzer --> Storage
        Storage --> SQLite
    end

    UserConfig -.-> Analyzer
```
Sources: [trendradar/__main__.py:78-91](), [trendradar/storage/manager.py:44-55](), [trendradar/storage/sqlite_mixin.py:119-130]()

### Filtering Logic: Keyword vs AI
This diagram shows the decision path within `AppContext` for selecting a filtering strategy.

**Diagram: Filter Selection & Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Method["filter.method"]
    end

    subgraph "CodeEntitySpace"
        Ctx["AppContext"]
        KMatch["matches_word_groups"]
        AIPipe["AIFilterPipeline"]
        
        Ctx --> KMatch
        Ctx --> AIPipe
    end
    
    Method -.-> Ctx
```
Sources: [trendradar/context.py:139-156](), [trendradar/core/analyzer.py:23-45](), [trendradar/ai/filter_pipeline.py:43-55]()

## 5. Technical Abbreviations Reference

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **UA** | User Agent | Used in `DataFetcher` to mimic browsers during crawling. |
| **GUID** | Globally Unique Identifier | Primary key for deduplicating `RSSItem` entries [trendradar/storage/sqlite_mixin.py:105-113](). |
| **Webhook** | HTTP Callback | Used by `NotificationDispatcher` for Feishu, DingTalk, and Slack [trendradar/notification/dispatcher.py:15-30](). |
| **LiteLLM** | Lightweight LLM Library | The underlying library for multi-provider AI support [config/config.yaml:230-245](). |

Sources: [trendradar/storage/sqlite_mixin.py:105-113](), [trendradar/notification/dispatcher.py:15-30](), [config/config.yaml:230-245]()