<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 5 Backend Services & APIs · fetched 2026-11-19 -->

# Backend Services & APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/actions.ts](app/actions.ts)
- [app/api/search/route.ts](app/api/search/route.ts)

</details>



This document covers the server-side architecture of Scira, focusing on API routes, server actions, and business logic. It details the request processing pipeline, streaming implementation, tool orchestration, and database operations that power the AI search functionality.

For information about the AI model routing system and provider configuration, see [AI Model Provider System](#3.2). For details on the 28 available tools and their execution lifecycle, see [Tool System & Capabilities](#3.3). For frontend components that consume these APIs, see [Chat Interface & User Input](#4).

---

## API Routes Architecture

Scira implements a Next.js App Router architecture with primary API endpoints and multiple server actions. The API layer handles real-time streaming, tool orchestration, and message persistence.

### Primary API Endpoints

```mermaid
graph TB
    subgraph "Client Layer"
        ChatInterface["ChatInterface Component"]
        RaycastClient["Raycast Extension"]
    end
    
    subgraph "API Routes Layer"
        SearchAPI["/api/search/route.ts<br/>POST function"]
        ChatAPI["/api/chat/route.ts<br/>POST function"]
        LookoutAPI["/api/lookout/route.ts<br/>POST function"]
    end
    
    subgraph "Core Processing"
        StreamText["streamText()<br/>AI SDK"]
        CreateUIStream["createUIMessageStream()<br/>AI SDK"]
        ResumableContext["getStreamContext()<br/>resumable-stream"]
    end
    
    subgraph "Database Layer"
        SaveMessages["saveMessages()"]
        SaveChat["saveChat()"]
        CreateStreamId["createStreamId()"]
    end
    
    ChatInterface --> SearchAPI
    RaycastClient --> ChatAPI
    SearchAPI --> CreateUIStream
    ChatAPI --> StreamText
    
    CreateUIStream --> StreamText
    StreamText --> ResumableContext
    
    SearchAPI --> SaveMessages
    SearchAPI --> SaveChat
    SearchAPI --> CreateStreamId
```

**Primary API Endpoints**

| Route | Method | Purpose | Response Type |
|-------|--------|---------|---------------|
| `/api/search` | POST | Main chat interface endpoint with resumable streaming | Server-Sent Events (SSE) |
| `/api/chat` | POST | Raycast integration endpoint without resumable streams | Server-Sent Events (SSE) |
| `/api/lookout` | POST | Scheduled lookout execution endpoint (QStash webhook) | JSON |
| `/api/suggest` | POST | Follow-up question generation endpoint | JSON |

**Sources:** [app/api/search/route.ts:1-18](), [app/actions.ts:1-60]()

---

## Search API Endpoint Deep Dive

The `/api/search` endpoint is the core of Scira's backend, handling all interactive chat requests with streaming responses, tool execution, and message persistence. For a detailed breakdown of this endpoint, request processing, and message hydration, see **[Search API & Stream Processing](#5.1)**.

### Request Processing Pipeline

The system implements a sophisticated parallel execution strategy to minimize latency. It splits initialization into "Critical Checks" (auth, rate limits) and "Chat Initialization" (title generation, DB record creation).

```mermaid
graph TB
    Request["POST /api/search"]
    
    subgraph "initializeChatAndChecks()"
        Check1["getLightweightUser()"]
        Check2["getChatByIdForValidation()"]
        Check3["unauthenticatedRateLimit.limit()"]
    end
    
    subgraph "Configuration & Auth"
        Config["getGroupConfig()"]
        User["getComprehensiveUserData()"]
    end
    
    subgraph "Persistence"
        SaveC["saveChat()"]
        SaveM["saveMessages()"]
    end
    
    Request --> Check1
    Check1 --> Config
    Config --> User
    User --> SaveC
    SaveC --> SaveM
```

**Sources:** [app/api/search/route.ts:95-138](), [app/api/search/route.ts:283-450]()

---

## Chat API & Additional Routes

Scira provides specialized endpoints for integrations and specific features like voice transcription and image proxying.

- **Raycast Integration**: The `/api/chat` endpoint provides a simplified interface for the Scira Raycast extension.
- **Autocomplete**: The `/api/suggest` endpoint provides real-time query suggestions.
- **Voice & Media**: `/api/transcribe` handles audio-to-text conversion, while `/api/proxy-image` manages secure image fetching for the UI.

For details on these specialized routes, see **[Chat API & Additional Routes](#5.2)**.

**Sources:** [app/api/search/route.ts:1-50](), [app/actions.ts:156-200]()

---

## Server Actions & Business Logic

Scira uses Next.js Server Actions in `app/actions.ts` to handle complex business logic that doesn't require streaming. This includes chat management (delete, rename, branch), user preferences, and scheduled lookouts.

### Key Logic Areas
- **Usage Tracking**: Functions like `incrementMessageUsage` and `getHistoricalUsageData` manage rate limits and analytics [app/actions.ts:23-30]().
- **Lookouts**: Orchestrates scheduled research tasks using Upstash QStash [app/actions.ts:37-42]().
- **Connectors**: Manages OAuth flows and synchronization for Google Drive, Notion, and OneDrive [app/actions.ts:70-77]().

For a full documentation of these functions, see **[Server Actions & Business Logic](#5.3)**.

---

## Web Search Tool Implementation

The `webSearchTool` is the primary mechanism for Scira's information retrieval. It utilizes a strategy pattern to support multiple providers (Exa, Tavily, Firecrawl) with intelligent fallback and deduplication logic.

For a deep dive into the search strategy, temporal context injection, and result processing, see **[Web Search Tool Implementation](#5.4)**.

**Sources:** [app/actions.ts:84-88](), [app/api/search/route.ts:66-68]()

---

## Export & Document Generation

Scira allows users to export research results into professional formats.
- **DOCX**: Uses the `docx` library to convert Markdown and citations into Word documents.
- **PDF**: Utilizes `pdf-lib` for high-fidelity document generation.

For details on the citation preprocessing and download flows, see **[Export & Document Generation](#5.5)**.

**Sources:** [app/actions.ts:53-55]() (referencing external libraries like ElevenLabs/docx indirectly via action logic)

---

## Stream Processing & Resumability

Scira implements resumable streaming using the `resumable-stream` library with Redis as a backing store. This allows clients to reconnect to a stream if the connection drops without losing context or restarting the AI generation.

```mermaid
graph LR
    subgraph "Stream Management"
        SId["createStreamId()"]
        SContext["getStreamContext()"]
        UIStream["createUIMessageStream()"]
    end
    
    SId --> SContext
    SContext --> UIStream
    UIStream --> Response["SSE Response"]
```

**Sources:** [app/api/search/route.ts:32-44](), [app/api/search/route.ts:265-281]()

---

