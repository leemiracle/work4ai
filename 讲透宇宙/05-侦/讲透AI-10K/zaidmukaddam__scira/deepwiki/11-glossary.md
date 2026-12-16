<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [ai/providers.ts](ai/providers.ts)
- [app/actions.ts](app/actions.ts)
- [app/api/search/route.ts](app/api/search/route.ts)
- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/extreme-search.tsx](components/extreme-search.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [env/client.ts](env/client.ts)
- [env/server.ts](env/server.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)
- [lib/tools/extreme-search.ts](lib/tools/extreme-search.ts)
- [lib/tools/index.ts](lib/tools/index.ts)
- [lib/tools/supermemory.ts](lib/tools/supermemory.ts)
- [lib/tools/web-search.ts](lib/tools/web-search.ts)
- [lib/types.ts](lib/types.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



This page defines codebase-specific terms, jargon, and architectural concepts used within Scira. It serves as a technical reference for engineers to understand the mapping between high-level features and their implementation details.

## Core Architectural Terms

### Agentic Planning
The process where the system breaks a complex user query into discrete, executable steps. Unlike a simple RAG (Retrieval-Augmented Generation) flow, Scira uses LLMs to generate a structured research plan, selects appropriate tools for each step, and executes them sequentially or in parallel.
*   **Implementation**: Handled primarily via the `streamText` function from the Vercel AI SDK in the search API.
*   **Sources**: [app/api/search/route.ts:1-18](), [lib/tools/extreme-search.ts:1-6]()

### Search Group (SearchGroupId)
A logical categorization of search modes that dictates which tools are available to the AI and how the UI should be presented.
*   **Code Pointer**: Defined as a TypeScript union type `SearchGroupId`.
*   **Key Values**: `web`, `x`, `academic`, `youtube`, `extreme`, `memory`, `canvas`.
*   **Sources**: [lib/utils.ts:41-59](), [lib/utils.ts:77-216]()

### Tool Execution Lifecycle
The sequence of events from tool invocation to UI rendering.
1.  **Invocation**: The LLM decides to call a tool based on the `SearchGroupId` configuration.
2.  **Execution**: The tool function (e.g., `webSearchTool`) executes on the server.
3.  **Streaming**: Results are streamed to the client using `UIMessageStreamWriter`.
4.  **Rendering**: The `MessagePartRenderer` identifies the tool output and selects the appropriate component (e.g., `SearchLoadingState` or `MapComponent`).
*   **Sources**: [app/api/search/route.ts:66](), [components/message-parts/index.tsx:140-155]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between user-facing concepts and the specific code identifiers used to implement them.

### Diagram 1: Search Request Flow
This diagram tracks a search request from the API entry point through the provider and tool selection logic.

```mermaid
graph TD
    subgraph "API Layer"
        A["/api/search/route.ts"] --> B["initializeChatAndChecks"]
    end

    subgraph "Logic Layer"
        B --> C["getGroupConfig()"]
        C --> D["loadConfiguredTools()"]
        D --> E["lib/search/tool-loader.ts"]
    end

    subgraph "AI Provider Layer"
        E --> F["ai/providers.ts"]
        F --> G["scira customProvider"]
    end

    subgraph "Data Persistence"
        B --> H["lib/db/queries.ts"]
        H --> I["maindb (Drizzle)"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```
**Sources**: [app/api/search/route.ts:57-66](), [ai/providers.ts:87-126](), [lib/db/queries.ts:92-113]()

### Diagram 2: UI Component Hierarchy
This diagram maps UI elements seen by the user to the React components and hooks that manage them.

```mermaid
graph LR
    subgraph "Frontend Entry"
        Z["ChatInterface"] --> Y["useDataStream"]
    end

    subgraph "Message Rendering"
        Y --> X["MessagePartRenderer"]
        X --> W["MarkdownRenderer"]
        X --> V["ExtremeSearchComponent"]
    end

    subgraph "State & Sync"
        Z --> U["useSyncedPreferences"]
        U --> T["/api/preferences"]
    end

    subgraph "Visualizations"
        V --> S["ChartWithFullView"]
        V --> R["Cambio.Root"]
    end

    style Z stroke-width:2px
    style X stroke-width:2px
    style V stroke-width:2px
```
**Sources**: [components/message-parts/index.tsx:5-10](), [components/extreme-search.tsx:83-112](), [components/settings-dialog.tsx:25]()

---

## Technical Glossary Table

| Term | Technical Definition | Code Pointer |
| :--- | :--- | :--- |
| **Extreme Search** | A deep research tool using multi-step planning, web scraping, and Daytona-sandboxed code execution. | [lib/tools/extreme-search.ts:10-23]() |
| **Scira Provider** | A `customProvider` implementation that routes requests to various LLM backends (xAI, OpenAI, Groq, etc.). | [ai/providers.ts:87-90]() |
| **Canvas Mode** | A specialized search group that generates interactive dashboards and visual reports via `@json-render`. | [lib/utils.ts:207-214]() |
| **Lookout** | A background task system for recurring research, scheduled via QStash and stored in the `lookout` table. | [app/actions.ts:37-42]() |
| **Supermemory** | An integration for personal memory storage and semantic search over user-provided data. | [lib/tools/supermemory.ts]() |
| **Drizzle ORM** | The TypeScript ORM used for all PostgreSQL database interactions (via `maindb`). | [lib/db/queries.ts:25]() |
| **Better Auth** | The authentication framework handling OAuth (GitHub, Google, Twitter) and session management. | [lib/auth-client.ts:14]() |
| **Pro/Max Gating** | Logic that checks `isProUser` or `isMaxUser` flags to restrict access to models (e.g., Claude 3.5 Sonnet) or tools. | [app/api/search/route.ts:22-24]() |

---

## Feature-Specific Implementation Details

### Extreme Search Workflow
The `extremeSearch` tool is one of the most complex entities in the codebase. It orchestrates multiple external services to provide high-fidelity research.

*   **Planning**: Uses `scira-default` or `scira-ext-1` to generate a `ResearchPlan`.
*   **Execution**: 
    *   **Search**: Parallel queries via `Exa` and `Firecrawl`.
    *   **Analysis**: Python code execution in a `Daytona` sandbox for data processing and chart generation.
*   **Storage**: Artifacts (like generated charts) are stored in Cloudflare R2 via `r2Client`.
*   **Rendering**: The `ExtremeSearchComponent` uses `framer-motion` for step-by-step animations and `Cambio` for image zooming.

**Sources**: [lib/tools/extreme-search.ts:1-38](), [components/extreme-search.tsx:11-30](), [lib/r2.ts:21-22]()

### Search Strategy Pattern
The `web-search.ts` file implements a strategy pattern to handle different search providers dynamically.

*   **SearchStrategy Interface**: Defines a common `search` method.
*   **ParallelSearchStrategy**: Uses the `Parallel` AI search engine for batch processing.
*   **ExaSearchStrategy**: Optimized for semantic search and content extraction.
*   **Deduplication**: The `deduplicateByDomainAndUrl` helper ensures unique sources across multi-query searches.

**Sources**: [lib/tools/web-search.ts:91-102](), [lib/tools/web-search.ts:45-61](), [lib/tools/web-search.ts:114-118]()

### Subscription & Pricing Logic
Scira uses a tiered subscription model (Free, Pro, Max) with support for regional pricing (specifically India).

*   **Pricing Table**: Managed in `pricing-table.tsx`, which handles upgrades, downgrades, and proration previews.
*   **Discounting**: The `getDiscountConfigAction` calculates student and regional discounts (INR support).
*   **Usage Tracking**: Limits are enforced via `incrementMessageUsage` and `incrementExtremeSearchUsage` in the database.

**Sources**: [app/pricing/_component/pricing-table.tsx:22-30](), [app/actions.ts:21-30](), [lib/db/queries.ts:12-16]()