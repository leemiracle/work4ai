<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 8 Persistence and Configuration · fetched 2026-11-16 -->

# Persistence and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/settings_service.py](src/services/settings_service.py)

</details>



IDAssist utilizes SQLite databases for persistent storage of its configuration, user settings, and analysis data. This page provides a high-level overview of the different SQLite-backed stores and the migration system that ensures schema compatibility across updates. Detailed information about each service and its schema can be found in the linked child pages.

## SettingsService

The `SettingsService` is a thread-safe singleton responsible for managing all plugin-wide configuration. It stores data in `settings.db`, located within the IDA user directory [src/services/settings_service.py:50-53](). This database holds key-value pairs for general settings, as well as dedicated tables for LLM and MCP provider configurations, OAuth credentials, and SymGraph settings. The service provides a CRUD (Create, Read, Update, Delete) API for interacting with these settings.

For details on the `settings.db` schema, thread-safety, and specific configuration options, see [SettingsService](#8.1).

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[SettingsService] --> B(settings.db)
    end

    subgraph "settings.db Tables"
        B --> C(settings)
        B --> D(llm_providers)
        B --> E(mcp_providers)
        B --> F(oauth_credentials)
        B --> G(symgraph_settings)
    end

    C -- "Key-Value Pairs" --> H[General Settings]
    D -- "LLM Provider Config" --> I[API Keys, URLs, Models]
    E -- "MCP Provider Config" --> J[Command, Args, Env]
    F -- "OAuth Tokens" --> K[Access/Refresh Tokens]
    G -- "SymGraph Specifics" --> L[Sync Settings]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
```
**SettingsService Overview**
Sources: [src/services/settings_service.py:15-141]()

## Analysis DB and Context Services

Beyond general settings, IDAssist maintains an `analysis.db` for storing data specific to the currently loaded binary. This database is managed by the `AnalysisDbService` and houses information such as provenance data, renames, chat histories, and GraphRAG-related entities. Several other services, including `BinaryContextService`, `FunctionSummaryService`, `ContextWindowManager`, `RagService`, and `RLHFService`, interact with this database to persist and retrieve their respective data. The `ServiceRegistry` ensures these services are properly initialized and accessible.

For a deep dive into the `analysis.db` schema, the roles of the various context services, and how they contribute to the overall analysis, see [Analysis DB and Context Services](#8.2).

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[AnalysisDbService] --> B(analysis.db)
        C[BinaryContextService] --> B
        D[FunctionSummaryService] --> B
        E[ContextWindowManager] --> B
        F[RagService] --> B
        G[RLHFService] --> B
    end

    subgraph "analysis.db Tables"
        B --> H(BNAnalysis)
        B --> I(BNChatHistory)
        B --> J(BNChatMessages)
        B --> K(GraphNodes)
        B --> L(GraphEdges)
        B --> M(GraphCommunities)
        B --> N(RAGDocuments)
        B --> O(RLHFTranscripts)
    end

    H -- "Binary Provenance" --> P[Binary Hash, Path]
    I -- "Old Chat History" --> Q[Legacy Chat Data]
    J -- "Native Chat Messages" --> R[Provider-specific Messages]
    K -- "Semantic Graph Nodes" --> S[Functions, Strings, etc.]
    L -- "Semantic Graph Edges" --> T[Relationships]
    M -- "Graph Communities" --> U[Clustered Nodes]
    N -- "RAG Documents" --> V[Ingested Text]
    O -- "RLHF Feedback" --> W[User Ratings, Approvals]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
```
**Analysis Database and Related Services**
Sources: [src/services/db_migrations.py:71-87]()

## Schema Migrations

To ensure compatibility and allow for schema evolution, IDAssist incorporates a database migration system. The `_run_migrations` method within `SettingsService` orchestrates the execution of various migration scripts located in the `src/services/migrations/` package [src/services/settings_service.py:143-165](). These migrations handle changes such as adding new columns (e.g., `provider_type`, `timeout`, `bypass_proxy`, `aws_bedrock_config`), updating existing data, and creating new tables. The `DatabaseMigrations` class provides utilities for managing schema versions [src/services/db_migrations.py:11-69]().

For a detailed explanation of the migration runner and the specific changes introduced by each migration script, see [Schema Migrations](#8.3).

```mermaid
graph TD
    subgraph "IDAssist Plugin Lifecycle"
        A[IDAssistPlugin Init] --> B[SettingsService Init]
        B --> C[SettingsService._init_database()]
        C --> D[SettingsService._create_tables()]
        D --> E[SettingsService._run_migrations()]
    end

    subgraph "Migration System"
        E --> F{Migration Scripts}
        F -- "migrate_add_provider_type" --> G[Add 'provider_type' column]
        F -- "migrate_add_bypass_proxy" --> H[Add 'bypass_proxy' column]
        F -- "migrate_add_provider_timeout" --> I[Add 'timeout' column]
        F -- "migrate_add_oauth_credentials" --> J[Add OAuth tables]
        F -- "migrate_add_mcp_stdio_fields" --> K[Add MCP stdio fields]
        F -- "migrate_add_aws_bedrock_config" --> L[Add AWS Bedrock config]
        F -- "migrate_provider_type_names" --> M[Rename provider types]
    end

    subgraph "Database Files"
        N(settings.db)
        O(analysis.db)
    end

    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```
**Schema Migration Flow**
Sources: [src/services/settings_service.py:143-165](), [src/services/db_migrations.py:11-69]()

---

