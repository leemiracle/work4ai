<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/utils.ts](lib/utils.ts)
- [next.config.ts](next.config.ts)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to Scira, an agentic research platform that enables users to conduct research at the speed of thought. The system plans multi-step workflows, retrieves information from live sources, and provides cited answers to help users think faster.

This overview covers:
- The application's core architecture and design patterns.
- The 17+ search modes and their specialized capabilities.
- The AI model provider system supporting 180+ models from 10+ providers.
- The 28-tool ecosystem spanning search, financial, location, media, and utility functions.
- The technology stack and key dependencies.
- High-level request flow and system integration patterns.

For detailed information about specific subsystems, see:
- **Project Setup**: [Page 2]()
- **Application Architecture**: [Page 3]()
- **Chat Interface**: [Page 4]()
- **Backend Services**: [Page 5]()
- **Content Rendering**: [Page 6]()
- **User Management**: [Page 7]()
- **Advanced Features**: [Page 8]()

**Sources:** [README.md:1-10](), [README.md:43-96](), [package.json:1-190]()

## Application Purpose

Scira is an agentic research platform that plans, retrieves, and cites information to accelerate research workflows. The system breaks complex questions into sub-tasks, searches live sources, cross-checks evidence, and delivers grounded answers with inline citations [README.md:43-48](). The platform supports 180+ AI models from providers including xAI, OpenAI, Anthropic, Google, and more [README.md:119-135]().

The system implements **Agentic Planning**, where the AI selects the right models and tools to execute multi-step workflows end-to-end [README.md:53-53](). It features specialized search modes for Web, X (Twitter), Academic papers, Stocks, and more [README.md:58-78](). Advanced features include **Lookouts** for recurring research monitoring [README.md:56-56]() and **Connectors** for searching personal data in Google Drive, Notion, and OneDrive [README.md:75-75]().

**Sources:** [README.md:1-10](), [README.md:43-56](), [README.md:58-78]()

## High-Level System Architecture

Scira is built on Next.js 16 (Canary) [package.json:153]() and utilizes the Vercel AI SDK for model orchestration [package.json:111]().

```mermaid
graph TB
    subgraph "Client Layer (Next.js App Router)"
        UI["ChatInterface<br/>(components/chat/chat-interface.tsx)"]
        Form["FormComponent<br/>(components/chat/form.tsx)"]
        Renderer["MarkdownRenderer<br/>(components/markdown-renderer.tsx)"]
    end
    
    subgraph "Server Layer (Next.js API & Actions)"
        SearchAPI["/api/search<br/>(app/api/search/route.ts)"]
        Actions["Server Actions<br/>(app/actions.ts)"]
        McpAPI["/api/mcp<br/>(app/api/mcp/route.ts)"]
    end
    
    subgraph "AI & Tool Orchestration"
        SciraProvider["scira Custom Provider<br/>(ai/providers.ts)"]
        ToolLoader["loadConfiguredTools<br/>(lib/search/tool-loader.ts)"]
        SearchStrategy["SearchStrategy Pattern<br/>(lib/tools/web-search.ts)"]
    end
    
    subgraph "Persistence & Services"
        DB[("PostgreSQL<br/>(Drizzle ORM)")]
        Redis[("Upstash Redis<br/>(Rate Limiting/Cache)")]
        Storage[("Vercel Blob / S3")]
    end
    
    subgraph "External Integrations"
        SearchEngines["Exa / Tavily / Firecrawl / Parallel"]
        ModelProviders["xAI / OpenAI / Anthropic / Google"]
        ExternalApps["Notion / Slack / GitHub (MCP)"]
    end
    
    UI --> Form
    Form --> SearchAPI
    SearchAPI --> SciraProvider
    SearchAPI --> ToolLoader
    ToolLoader --> SearchStrategy
    SearchStrategy --> SearchEngines
    SciraProvider --> ModelProviders
    Actions --> DB
    Actions --> Redis
    McpAPI --> ExternalApps
    Renderer --> UI
```

**Architectural Diagram: Scira System Layers**

The architecture follows a clear separation:
1.  **Frontend**: React components utilizing `useChat` and `useDataStream` for real-time interaction [package.json:31]().
2.  **API Layer**: Edge-compatible routes handling streaming text and tool calls via `streamText` [package.json:102]().
3.  **Tool System**: A factory-based tool loading mechanism that dynamically injects capabilities based on the active `SearchGroupId` [lib/utils.ts:41-59]().
4.  **Data Layer**: Type-safe persistence using Drizzle ORM with PostgreSQL [package.json:130]().

**Sources:** [package.json:111-160](), [app/layout.tsx:1-163](), [lib/utils.ts:25-59](), [next.config.ts:1-105]()

## Search Modes System

Scira organizes functionality into 18+ distinct search modes (defined as `SearchGroupId`). The search mode determines the toolset, system prompt, and UI presentation.

### Search Group Configuration
The search groups are defined in `lib/utils.ts` and categorized by their requirements (Auth/Pro).

| Mode ID | Display Name | Primary Capability | Auth | Pro |
| :--- | :--- | :--- | :--- | :--- |
| `web` | Web | General internet search (Exa/Tavily/Parallel) | No | No |
| `extreme` | Extreme | Multi-step deep research + Code Execution | Yes | No |
| `x` | X | Real-time X/Twitter post search via Grok | No | No |
| `academic` | Academic | Scholarly papers and citations | No | No |
| `stocks` | Stocks | Market data and OHLC charts | No | No |
| `code` | Code | Programming context and documentation | No | No |
| `connectors`| Connectors | Search Drive, Notion, OneDrive | Yes | Yes |
| `memory` | Memory | Personal memory storage (Supermemory) | Yes | No |
| `canvas` | Canvas | Interactive dashboards and visual reports | Yes | Yes |

**Sources:** [lib/utils.ts:41-59](), [lib/utils.ts:77-216](), [README.md:58-78]()

## Tool Ecosystem

Scira provides 28+ specialized tools registered with the AI SDK. These are defined in `lib/tools/index.ts` and loaded dynamically based on the search mode.

```mermaid
graph LR
    subgraph "Search Tools"
        Web["webSearchTool"]
        X["xSearchTool"]
        Academic["academicSearchTool"]
        Reddit["redditSearchTool"]
    end
    
    subgraph "Productivity Tools"
        Interpreter["codeInterpreterTool"]
        Translate["textTranslateTool"]
        Memory["createMemoryTools"]
        Files["fileQuerySearchTool"]
    end
    
    subgraph "Financial & Location"
        Stocks["stockChartTool"]
        Crypto["coinDataTool"]
        Weather["weatherTool"]
        Maps["findPlaceOnMapTool"]
    end
    
    subgraph "Media"
        YouTube["youtubeSearchTool"]
        Spotify["spotifySearchTool"]
        Movies["movieTvSearchTool"]
    end
```

**Diagram: Tool Category Mapping**

Key implementations include:
-   **Web Search**: Implements a Strategy pattern supporting Exa, Firecrawl, Parallel, and Tavily [lib/utils.ts:62-66]().
-   **Code Execution**: Uses `@daytonaio/sdk` for sandboxed Python execution [package.json:38]().
-   **Memory**: Integrated via `@supermemory/tools` using `userId`-scoped container tags [lib/tools/supermemory.ts:5-9]().
-   **Charts**: Uses `recharts` and `echarts` for interactive data visualization [package.json:131-132](), [package.json:169]().

**Sources:** [lib/tools/index.ts:1-30](), [README.md:80-118](), [package.json:38](), [lib/tools/supermemory.ts:1-9]()

## Technology Stack

### Core Dependencies
Scira leverages a modern TypeScript stack with heavy emphasis on AI orchestration and performance.

| Category | Library / Service | Purpose |
| :--- | :--- | :--- |
| **Framework** | Next.js 16 (Canary) | App Router, Server Actions, Edge Functions [package.json:153]() |
| **AI SDK** | Vercel AI SDK (`ai`) | Unified LLM interface and streaming [package.json:111]() |
| **Database** | Drizzle ORM + PG | Type-safe database management [package.json:130](), [package.json:158]() |
| **Auth** | Better Auth | Authentication and Session management [package.json:118]() |
| **State** | Jotai | Atomic client-side state management [package.json:143]() |
| **Validation** | Zod | Schema validation and Environment variables [package.json:189]() |
| **Config** | `@t3-oss/env-nextjs` | Type-safe environment variable management [package.json:83]() |

**Sources:** [package.json:19-190](), [env/server.ts:1-64](), [env/client.ts:1-17]()

### AI Model Providers
The `scira` custom provider in `ai/providers.ts` wraps multiple SDKs:
-   **Direct SDKs**: Anthropic, OpenAI, Google, Groq, Mistral, xAI [package.json:20-32]().
-   **Compatibility**: `ai-sdk-ollama` for local models [package.json:114]().
-   **Specialized**: `@ai-sdk/mcp` for Model Context Protocol integrations [package.json:27]().

**Sources:** [package.json:20-32](), [package.json:111-115]()

## Infrastructure & Configuration

### Environment Management
The system uses a dual-schema approach for environment variables:
-   **Server**: Validates keys for AI providers (OpenAI, XAI, etc.), Database URLs, and Secrets [env/server.ts:8-62]().
-   **Client**: Exposes public keys like `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` [env/client.ts:7-10]().

### Build System
The project uses Next.js with **Turbopack** for development and build optimizations, including package aliasing for MathJax and extensive `optimizePackageImports` for UI libraries [next.config.ts:21-60]().

**Sources:** [env/server.ts:1-64](), [env/client.ts:1-17](), [next.config.ts:10-68]()

---

