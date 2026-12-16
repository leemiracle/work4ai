<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/actions.ts](app/actions.ts)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This document covers advanced capabilities in Scira that extend beyond basic chat and search functionality. These features enable automated research workflows, personal data integration, persistent memory management, and deep technical analysis.

The primary advanced features are:
- **Scheduled Lookouts**: Recurring research tasks executed via cron schedules. For details, see [Scheduled Lookouts](#8.1).
- **Connectors**: Integration with external data sources (Google Drive, Notion, OneDrive) via Supermemory. For details, see [Connectors & External Data](#8.2).
- **Memory System**: Personal memory storage and retrieval for contextual AI interactions. For details, see [Memory System](#8.3).
- **MCP Integration**: Model Context Protocol for connecting local and remote tools. For details, see [MCP (Model Context Protocol) Integration](#8.4).
- **Extreme Search & Canvas**: Multi-step deep research and interactive visual dashboards. For details, see [Extreme Search & Canvas Mode](#8.5).
- **XQL (X Query Language)**: Advanced querying for X (Twitter) post analysis. For details, see [XQL — X Query Language](#8.6).

---

## Scheduled Lookouts System

Scheduled Lookouts enable users to configure recurring research tasks that execute automatically on cron schedules. The system uses Upstash QStash as the serverless message queue and scheduling infrastructure.

### Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        UI["lookout-card / lookout-form"]
        Status["run-status-badge"]
    end
    
    subgraph "Server Actions [app/actions.ts]"
        CreateLookout["createLookout()"]
        GetLookouts["getLookoutsByUserId()"]
        UpdateLookout["updateLookout()"]
        DeleteLookout["deleteLookout()"]
    end
    
    subgraph "Database [lib/db/schema.ts]"
        LookoutsTable["lookout table"]
    end
    
    subgraph "Infrastructure"
        QStashClient["QStash Client"]
        CronParser["CronExpressionParser"]
    end
    
    subgraph "Execution"
        ExecuteAPI["/api/lookout route"]
        SearchAPI["/api/search"]
    end
    
    UI --> CreateLookout
    CreateLookout --> CronParser
    CreateLookout --> LookoutsTable
    CreateLookout --> QStashClient
    QStashClient --> ExecuteAPI
    ExecuteAPI --> SearchAPI
```

**Diagram: Scheduled Lookouts Execution Flow**

Sources: [app/actions.ts:37-42](), [env/server.ts:43](), [app/actions.ts:63]()

For technical implementation details, including QStash integration and cron scheduling with `CRON_TZ`, see [Scheduled Lookouts](#8.1).

---

## Connectors & Memory System

Scira integrates with the **Supermemory** ecosystem to provide both external data connectivity and personal long-term memory.

### Integration Architecture

```mermaid
graph TD
    subgraph "User Context"
        Memory["Memory System"]
        Connectors["Connectors System"]
    end

    subgraph "Tools [lib/tools/]"
        MemTools["createMemoryTools()"]
        ConnTools["createConnectorsSearchTool()"]
    end

    subgraph "External [Supermemory API]"
        SM_API["Supermemory Cloud"]
        GDrive["Google Drive"]
        Notion["Notion"]
        OneDrive["OneDrive"]
    end

    Memory --> MemTools
    Connectors --> ConnTools
    MemTools --> SM_API
    ConnTools --> SM_API
    SM_API --> GDrive
    SM_API --> Notion
    SM_API --> OneDrive
```

**Diagram: Personal Data & Memory Integration**

Sources: [lib/tools/supermemory.ts:1-9](), [lib/tools/connectors-search.ts:1-10](), [env/server.ts:45]()

- **Connectors**: Documented in [Connectors & External Data](#8.2), this system manages OAuth flows for Google Drive, Notion, and OneDrive.
- **Memory**: Documented in [Memory System](#8.3), this uses `userId`-scoped `containerTags` to save and search personal facts using `search_memories` and `add_memory` tools.

---

## MCP (Model Context Protocol)

Scira supports the Model Context Protocol (MCP), allowing the AI to interact with a growing ecosystem of third-party tools and "Apps".

| Component | Role | File Reference |
|-----------|------|----------------|
| **McpServerList** | UI for managing connected MCP servers | `components/mcp/mcp-server-list.tsx` |
| **OAuth Flow** | Handles managed credentials for MCP apps | `lib/mcp/oauth.ts` |
| **AppBridge** | Secure iframe sandboxing for MCP app UIs | `components/mcp/app-bridge.tsx` |
| **API Routes** | Endpoints for server management and tool calling | `/api/mcp/*` |

For details on encryption, `PostMessageTransport`, and elicitation cards, see [MCP (Model Context Protocol) Integration](#8.4).

Sources: [env/server.ts:48-61](), [lib/utils.ts:117-124]()

---

## Extreme Search & Canvas Mode

For complex queries requiring more than a single search, Scira provides **Extreme Search** and **Canvas Mode**.

- **Extreme Search**: A high-agency tool (`extremeSearchTool`) that performs multi-step planning, executes Python code via **Daytona**, and stores artifacts in R2.
- **Canvas Mode**: A specialized UI mode that uses the `scira-code` model to generate interactive dashboards and visual reports using a `json-render` catalog.

For details on the multi-step planning logic and Canvas CSS animations, see [Extreme Search & Canvas Mode](#8.5).

Sources: [lib/tools/extreme-search.ts:1-25](), [lib/utils.ts:207-214](), [env/server.ts:13]()

---

## XQL — X Query Language

XQL is an advanced feature for Pro users that provides a domain-specific language for querying X (Twitter) posts with high precision.

- **Interface**: Located at `/xql`, it provides a dedicated environment for tweet analysis.
- **Tooling**: Uses the `x-search` tool (powered by Grok) to execute complex queries.
- **Rendering**: Utilizes `react-tweet` for high-fidelity post display.

For the XQL grammar and Pro gating logic, see [XQL — X Query Language](#8.6).

Sources: [lib/tools/x-search.ts:1-10](), [lib/utils.ts:94-99](), [env/server.ts:8]()

---

## Feature Access Control

Advanced features are typically gated behind Pro or Max subscription tiers.

| Feature | Group ID | Requirement |
|---------|----------|-------------|
| Connectors | `connectors` | Pro + Auth |
| Memory | `memory` | Auth |
| Apps (MCP) | `mcp` | Pro + Auth |
| Extreme Search | `extreme` | Auth |
| Canvas | `canvas` | Pro + Auth |
| XQL | N/A | Pro |

Sources: [lib/utils.ts:77-216]()

---

