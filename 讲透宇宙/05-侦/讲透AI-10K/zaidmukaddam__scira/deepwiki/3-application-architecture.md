<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 3 Application Architecture · fetched 2026-11-19 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [ai/providers.ts](ai/providers.ts)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document explains the overall system architecture of Scira, focusing on how the AI model routing, tool ecosystem, and search mode configurations integrate to form an agentic research platform. Scira is built on a modular architecture that separates the user's intent (Search Modes) from the execution capabilities (Tools) and the intelligence layer (AI Models).

For detailed implementation of specific subsystems, see the following child pages:
- [Search Modes & Core Concepts](#3.1) — Details on the 17+ search modes and the `SearchGroupId` system.
- [AI Model Provider System](#3.2) — Documentation on the custom Scira provider and the 180+ supported models.
- [Tool System & Capabilities](#3.3) — Technical breakdown of the 28+ AI tools and their execution lifecycle.

## High-Level System Overview

Scira's architecture follows a request-response flow where a user query is routed through a configuration layer before reaching the AI SDK for execution. The core logic resides in `lib/search` and `app/actions.ts`, orchestrating the relationship between search groups, tools, and models.

```mermaid
graph TD
    subgraph "Frontend (Next.js Client)"
        UI["ChatInterface & Form"]
        Selector["ModelSwitcher & GroupToggle"]
    end

    subgraph "API Layer (Next.js Routes)"
        SearchAPI["/api/search"]
        Actions["Server Actions (app/actions.ts)"]
    end

    subgraph "Configuration & Logic"
        Groups["Search Groups (lib/utils.ts)"]
        ToolLoader["Tool Loader (lib/search/tool-loader.ts)"]
        ModelRouter["Scira Provider (ai/providers.ts)"]
    end

    subgraph "External Services"
        LLMs["AI Models (xAI, OpenAI, etc.)"]
        Tools["Search APIs (Exa, Tavily, etc.)"]
        DB["Database (Drizzle/Postgres)"]
    end

    UI --> SearchAPI
    Selector --> SearchAPI
    SearchAPI --> Actions
    Actions --> Groups
    Actions --> ToolLoader
    Actions --> ModelRouter
    ModelRouter --> LLMs
    ToolLoader --> Tools
    Actions --> DB
```

**Sources:** [app/actions.ts:1-50](), [lib/utils.ts:41-59](), [ai/providers.ts:87-113]()

## AI Model Routing System

Scira utilizes a custom provider named `scira` defined in `ai/providers.ts`. This system abstracts over 10+ underlying providers (OpenAI, xAI, Anthropic, Google, etc.) and provides specialized routing for different tasks.

### Key Components:
- **Custom Provider**: The `scira` object uses `customProvider` from the Vercel AI SDK to map internal model IDs (e.g., `scira-default`) to specific upstream models [ai/providers.ts:87-91]().
- **Reasoning Middleware**: Uses `extractReasoningMiddleware` to handle models that output "thinking" tokens inside `<think>` tags [ai/providers.ts:36-43]().
- **Retry Logic**: Implements `createRetryable` to provide automatic fallbacks between different providers or regions for high-availability models [ai/providers.ts:94-111]().

**Sources:** [ai/providers.ts:87-205](), [ai/providers.ts:36-43]()

## Search Mode Configuration

The system is organized into **Search Groups** (defined by `SearchGroupId`). These groups act as the primary architectural boundary, determining which tools are active and what system instructions are sent to the AI.

| Group Component | Purpose | Location |
|-----------------|---------|----------|
| `SearchGroupId` | Union type defining valid modes (web, x, extreme, etc.) | [lib/utils.ts:41-59]() |
| `getSearchGroups` | Returns UI metadata (names, icons, descriptions) | [lib/utils.ts:77-216]() |
| `groupTools` | Maps Group IDs to specific tool identifiers | [app/actions.ts:217-248]() |
| `groupInstructions` | Maps Group IDs to specialized system prompts | [app/actions.ts:250-1097]() |

For details, see [Search Modes & Core Concepts](#3.1).

## Tool Ecosystem

Scira features 28+ specialized tools that the AI can invoke. These are centrally managed and lazily loaded to optimize performance.

### Tool Categories:
- **Search & Retrieval**: `webSearchTool`, `academicSearchTool`, `xSearchTool` [lib/tools/index.ts:3-9]().
- **Productivity**: `codeInterpreterTool`, `textTranslateTool`, `fileQuerySearchTool` [lib/tools/index.ts:4-26]().
- **Financial/Data**: `stockChartTool`, `coinDataTool`, `predictionSearchTool` [lib/tools/index.ts:1-28]().
- **Personal/Pro**: `createMemoryTools`, `createConnectorsSearchTool` [lib/tools/index.ts:23-24]().

The `loadConfiguredTools` factory (detailed in [Tool System & Capabilities](#3.3)) dynamically instantiates these tools based on the active `SearchGroupId`.

**Sources:** [lib/tools/index.ts:1-30](), [app/actions.ts:217-248]()

## Search Server Helpers (`lib/search`)

The `lib/search` directory contains critical infrastructure for orchestrating complex research tasks:

1.  **Tool Loading**: Logic for dynamically importing and configuring tools based on environment variables and user permissions.
2.  **Stream Processing**: Utilities for handling the AI SDK's `streamText` output, including custom data stream events like `data-query_completion` [lib/tools/web-search.ts:136-147]().
3.  **Search Strategy Pattern**: Implements different strategies (e.g., `ParallelSearchStrategy`) for executing web searches across multiple providers [lib/tools/web-search.ts:114-118]().

```mermaid
classDiagram
    class SearchStrategy {
        <<interface>>
        +search(queries, options)
    }
    class ParallelSearchStrategy {
        +search()
    }
    class ExaSearchStrategy {
        +search()
    }
    SearchStrategy <|-- ParallelSearchStrategy
    SearchStrategy <|-- ExaSearchStrategy
    
    class WebSearchTool {
        +execute()
    }
    WebSearchTool --> SearchStrategy : uses
```

**Sources:** [lib/tools/web-search.ts:91-118](), [lib/tools/web-search.ts:13-28]()

## Integration with Database and Persistence

Scira uses **Drizzle ORM** for persistence, primarily tracking chat history, user preferences, and tool usage limits.
- **Usage Limits**: Constants in `lib/constants.ts` define daily search caps for free users [lib/constants.ts:1-5]().
- **Memory**: Pro users can persist information via `createMemoryTools`, which interacts with the Supermemory API [lib/tools/supermemory.ts:5-9]().

**Sources:** [lib/constants.ts:1-13](), [lib/tools/supermemory.ts:1-9]()

---

