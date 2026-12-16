<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 13 OpenClaw Plugin Integration · fetched 2026-11-13 -->

# OpenClaw Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-openclaw/README.md](apps/memos-local-openclaw/README.md)
- [apps/memos-local-openclaw/index.ts](apps/memos-local-openclaw/index.ts)
- [apps/memos-local-openclaw/package.json](apps/memos-local-openclaw/package.json)
- [apps/memos-local-openclaw/src/client/connector.ts](apps/memos-local-openclaw/src/client/connector.ts)
- [apps/memos-local-openclaw/src/config.ts](apps/memos-local-openclaw/src/config.ts)
- [apps/memos-local-openclaw/src/hub/server.ts](apps/memos-local-openclaw/src/hub/server.ts)
- [apps/memos-local-openclaw/src/ingest/providers/index.ts](apps/memos-local-openclaw/src/ingest/providers/index.ts)
- [apps/memos-local-openclaw/src/recall/engine.ts](apps/memos-local-openclaw/src/recall/engine.ts)
- [apps/memos-local-openclaw/src/storage/sqlite.ts](apps/memos-local-openclaw/src/storage/sqlite.ts)
- [apps/memos-local-openclaw/src/types.ts](apps/memos-local-openclaw/src/types.ts)
- [apps/memos-local-openclaw/src/viewer/html.ts](apps/memos-local-openclaw/src/viewer/html.ts)
- [apps/memos-local-openclaw/src/viewer/server.ts](apps/memos-local-openclaw/src/viewer/server.ts)
- [apps/memos-local-openclaw/tests/client-connector.test.ts](apps/memos-local-openclaw/tests/client-connector.test.ts)
- [apps/memos-local-openclaw/tests/config.test.ts](apps/memos-local-openclaw/tests/config.test.ts)
- [apps/memos-local-openclaw/tests/hub-server.test.ts](apps/memos-local-openclaw/tests/hub-server.test.ts)
- [apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts](apps/memos-local-openclaw/tests/viewer-env-resolution.test.ts)

</details>



This page provides an overview of the MemOS OpenClaw plugins, focusing on the `memos-local-openclaw` plugin and its integration within the OpenClaw ecosystem. MemOS offers both local and collaborative solutions to enhance AI agents with robust memory capabilities.

The `memos-local-openclaw` plugin provides a full-write local memory system with hybrid retrieval, task summarization, and skill evolution. It operates entirely on-device, ensuring data privacy and persistence. For details on its internal architecture, including the ingestion pipeline, SQLite storage, recall engine, and viewer server, see [memos-local-openclaw Architecture](#13.1).

MemOS also supports team collaboration and memory sharing through its Hub/Client architecture. This enables multi-agent memory sharing, skill distribution, and secure authentication. For a deeper dive into these features, refer to [Hub Sharing and Team Features](#13.2).

For users requiring a hosted memory service, the MemOS Cloud OpenClaw Plugin offers a scalable solution with optimized token usage and advanced recall capabilities. More information can be found in [Cloud OpenClaw Plugin](#13.3).

## OpenClaw Plugin Ecosystem Overview

The MemOS OpenClaw plugins extend OpenClaw's capabilities by providing sophisticated memory management. This includes storing, retrieving, and managing long-term memory, enabling context-aware and personalized interactions. The ecosystem offers two primary deployment models:

*   **Local Plugin (`memos-local-openclaw`)**: An on-device solution that keeps all data local, offering hybrid search, task summarization, and skill evolution. It includes a web-based Memory Viewer for management.
*   **Cloud Plugin**: A hosted memory service designed for scalability and multi-agent memory sharing across instances.

The `memos-local-openclaw` plugin is identified by `id: "memos-local-openclaw-plugin"` in its configuration [apps/memos-local-openclaw/package.json:21-21](). It registers various memory-related functionalities with the OpenClaw host, such as `memory_search`, `memory_get`, `memory_timeline`, `task_summary`, `skill_get`, `skill_install`, and `memory_viewer` [apps/memos-local-openclaw/index.ts:4-6]().

### Plugin Configuration

The `memos-local-openclaw` plugin can be configured via the `pluginConfigSchema` [apps/memos-local-openclaw/index.ts:152-171](). Key configuration options include:

*   `viewerPort`: Specifies the HTTP port for the Memory Viewer (default 18799) [apps/memos-local-openclaw/index.ts:156-159]().
*   `telemetry`: Controls anonymous usage analytics [apps/memos-local-openclaw/index.ts:160-169]().

The plugin also handles the dynamic loading and verification of native bindings for `better-sqlite3` to ensure compatibility across different Node.js environments [apps/memos-local-openclaw/index.ts:15-16]().

```mermaid
graph TD
    subgraph "OpenClaw_Host"
        OCAPI["OpenClawPluginApi"]
    end

    subgraph "memos-local-openclaw_Plugin"
        direction LR
        PluginEntry["index.ts (memosLocalPlugin)"]
        Config["pluginConfigSchema"]
        SqliteBinding["ensureSqliteBinding"]
        SqliteStore["SqliteStore (src/storage/sqlite.ts)"]
        Embedder["Embedder (src/embedding/index.ts)"]
        IngestWorker["IngestWorker (src/ingest/worker.ts)"]
        RecallEngine["RecallEngine (src/recall/engine.ts)"]
        ViewerServer["ViewerServer (src/viewer/server.ts)"]
        HubServer["HubServer (src/hub/server.ts)"]
        SkillEvolver["SkillEvolver (src/skill/evolver.ts)"]
        SkillInstaller["SkillInstaller (src/skill/installer.ts)"]
        Telemetry["Telemetry (src/telemetry.ts)"]
    end

    PluginEntry -- "Registers" --> OCAPI
    PluginEntry -- "Uses" --> Config
    PluginEntry -- "Ensures" --> SqliteBinding
    PluginEntry -- "Initializes" --> SqliteStore
    PluginEntry -- "Initializes" --> Embedder
    PluginEntry -- "Initializes" --> IngestWorker
    PluginEntry -- "Initializes" --> RecallEngine
    PluginEntry -- "Initializes" --> ViewerServer
    PluginEntry -- "Initializes" --> HubServer
    PluginEntry -- "Initializes" --> SkillEvolver
    PluginEntry -- "Initializes" --> SkillInstaller
    PluginEntry -- "Initializes" --> Telemetry

    SqliteBinding -- "Loads" --> "better-sqlite3"
    SqliteStore -- "Manages" --> "SQLite_Database"
    Embedder -- "Generates" --> "Embeddings"
    IngestWorker -- "Processes" --> "Incoming_Messages"
    RecallEngine -- "Performs" --> "Memory_Search"
    ViewerServer -- "Serves" --> "Memory_Viewer_UI"
    HubServer -- "Manages" --> "Team_Sharing"
    SkillEvolver -- "Evolves" --> "Skills"
    SkillInstaller -- "Installs" --> "Skills"
    Telemetry -- "Collects" --> "Anonymous_Usage_Data"
```
**Diagram: `memos-local-openclaw` Plugin High-Level Architecture**
Sources: [apps/memos-local-openclaw/index.ts:1-35](), [apps/memos-local-openclaw/package.json:20-29]()

## memos-local-openclaw Architecture

The `memos-local-openclaw` plugin is designed for on-device memory management. It features a robust ingestion pipeline, persistent SQLite storage, a sophisticated recall engine, and a web-based viewer server. This architecture ensures that all memory operations, from capturing conversations to retrieving relevant information, are handled locally.

The plugin's core components include:
*   **Ingestion Pipeline**: Responsible for processing incoming messages, summarizing them using LLMs via `Summarizer`, generating embeddings, and handling deduplication [apps/memos-local-openclaw/src/viewer/server.ts:10-14]().
*   **SQLite Storage**: A local database managed by `SqliteStore` [apps/memos-local-openclaw/src/storage/sqlite.ts:8-17](). It uses FTS5 for full-text search and supports extensive migrations for schema evolution, such as adding `provider` and `model` columns to embedding tables [apps/memos-local-openclaw/src/storage/sqlite.ts:45-51](), [apps/memos-local-openclaw/src/storage/sqlite.ts:133-158]().
*   **Recall Engine**: Implements hybrid search strategies in `RecallEngine`, combining FTS5, vector similarity search, and pattern-based fallback [apps/memos-local-openclaw/src/recall/engine.ts:31-91]().
*   **Viewer Server**: A local HTTP server (`ViewerServer`) that provides a web interface (`viewerHTML`) for users to inspect and manage memories, tasks, and skills [apps/memos-local-openclaw/src/viewer/server.ts:109-130](), [apps/memos-local-openclaw/src/viewer/html.ts:1-3]().

For a detailed breakdown of these components and their interactions, see [memos-local-openclaw Architecture](#13.1).

Sources: [apps/memos-local-openclaw/src/storage/sqlite.ts:8-124](), [apps/memos-local-openclaw/src/recall/engine.ts:31-140](), [apps/memos-local-openclaw/src/viewer/server.ts:109-165]()

## Hub Sharing and Team Features

MemOS extends its memory capabilities to support collaborative environments through its Hub/Client architecture. This allows multiple agents or users to share and access a common pool of memories and skills.

Key aspects of the Hub Sharing and Team Features include:
*   **Hub Server**: The `HubServer` class manages shared resources, rate limiting, and online user tracking [apps/memos-local-openclaw/src/hub/server.ts:27-48](). It uses an `authStatePath` (typically `hub-auth.json`) to persist admin tokens and instance identifiers [apps/memos-local-openclaw/src/hub/server.ts:178-194]().
*   **Client Hub Integration**: The `connectToHub` function handles the connection lifecycle, including registration status checks for pending users and automatic re-joining [apps/memos-local-openclaw/src/client/connector.ts:28-91]().
*   **Skill Synchronization**: Capabilities for publishing and pulling skill bundles to/from the hub, enabling teams to share evolved agent capabilities [apps/memos-local-openclaw/index.ts:28-30]().
*   **Multi-Instance Support**: Hub ports are derived or configured to avoid conflicts in multi-instance setups, with automatic port retry on `EADDRINUSE` [apps/memos-local-openclaw/src/hub/server.ts:84-109]().

For an in-depth explanation of the Hub/Client architecture, team memory sharing, skill distribution, and authentication mechanisms, see [Hub Sharing and Team Features](#13.2).

Sources: [apps/memos-local-openclaw/src/hub/server.ts:27-109](), [apps/memos-local-openclaw/src/client/connector.ts:28-115](), [apps/memos-local-openclaw/README.md:51-62]()

## Cloud OpenClaw Plugin

The MemOS Cloud OpenClaw Plugin offers a robust, hosted memory service for AI agents. This plugin is designed for scenarios where scalability and centralized management are critical. It provides a seamless integration with the MemOS Cloud infrastructure, allowing agents to leverage powerful memory recall features without maintaining a local database.

The Cloud Plugin focuses on:
*   **Recall Engine**: Leveraging the cloud-based MemOS recall engine for efficient and scalable memory retrieval.
*   **Lifecycle Hooks**: Integrating with the cloud service to manage memory ingestion and processing via specialized hooks.
*   **Optimized Retrieval**: Designed to minimize token consumption by intelligently retrieving only the most relevant context.
*   **Multi-agent Sharing**: Facilitating memory sharing across multiple agent instances through a centralized cloud service.

For detailed information on how to integrate and utilize the MemOS Cloud OpenClaw Plugin, refer to [Cloud OpenClaw Plugin](#13.3).

Sources: [apps/memos-local-openclaw/README.md:8-12](), [apps/memos-local-openclaw/index.ts:65-100]()

---

