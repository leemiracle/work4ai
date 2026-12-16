<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 4 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API/SEARCH.md](docs/API/SEARCH.md)
- [src/app/api/search/route.ts](src/app/api/search/route.ts)

</details>





This document provides a comprehensive overview of Vane's REST API architecture and common patterns. The API layer consists of Next.js route handlers that expose search, chat, configuration, and utility endpoints for programmatic interaction with Vane's search engine.

For detailed documentation of specific endpoints, see:
- [Chat API](#4.1) — Interactive chat with streaming responses and block-based updates.
- [Search API](#4.2) — Programmatic search interface with synchronous and SSE streaming modes.
- [Configuration API](#4.3) — System configuration and model provider management.
- [Media and Utility APIs](#4.4) — Specialized search (images/videos), suggestions, and file uploads.

For information about the backend systems these APIs invoke, see [Backend Systems](#6).

---

## API Architecture

Vane's API layer is implemented as Next.js route handlers that serve as the interface between client applications and the backend search engine. All API endpoints follow REST conventions and return JSON responses, with optional Server-Sent Events (SSE) streaming for real-time updates.

### API Request Flow

```mermaid
graph TB
    Client["Client Application"]
    RouteHandler["Next.js Route Handler<br/>/api/chat or /api/search"]
    Validation["Zod Schema Validation<br/>bodySchema.safeParse()"]
    Registry["ModelRegistry<br/>loadChatModel()<br/>loadEmbeddingModel()"]
    SessionMgr["SessionManager<br/>createSession()"]
    Agent["SearchAgent or APISearchAgent<br/>searchAsync()"]
    Stream["SSE Response Stream<br/>ReadableStream / TransformStream"]
    
    Client -->|"POST JSON body"| RouteHandler
    RouteHandler --> Validation
    Validation -->|"Valid"| Registry
    Validation -->|"Invalid"| Error400["400 Bad Request"]
    Registry --> SessionMgr
    SessionMgr --> Agent
    Agent -->|"session.subscribe()"| SessionMgr
    SessionMgr -->|"Events: data, end, error"| Stream
    Stream -->|"Content-Type: text/event-stream"| Client
    
    style RouteHandler fill:#f9f9f9
    style Validation fill:#f9f9f9
    style SessionMgr fill:#f9f9f9
```

**Diagram: API Request Processing Pipeline**

Sources: [src/app/api/chat/route.ts:103-254](), [src/app/api/search/route.ts:19-208]()

### Core Components

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| Route Handlers | `src/app/api/*/route.ts` | HTTP request handling, validation, response formatting |
| `ModelRegistry` | `src/lib/models/registry.ts` | Loading chat and embedding models from providers |
| `SessionManager` | `src/lib/session.ts` | Managing ephemeral sessions and event streaming |
| `SearchAgent` | `src/lib/agents/search/index.ts` | Orchestrating search pipeline for the UI chat endpoint |
| `APISearchAgent` | `src/lib/agents/search/api.ts` | Simplified search orchestration for the programmatic search endpoint |

Sources: [src/app/api/chat/route.ts:1-153](), [src/app/api/search/route.ts:1-52]()

---

## Common Request Patterns

### Model Selection

All search and chat endpoints require specification of both a chat model and an embedding model using the `ModelWithProvider` type:

```typescript
// Type definition from src/lib/models/types.ts
interface ModelWithProvider {
  providerId: string;  // UUID of the provider
  key: string;         // Model identifier (e.g., "gpt-4o-mini")
}
```

**Example:**
```json
{
  "chatModel": {
    "providerId": "550e8400-e29b-41d4-a716-446655440000",
    "key": "gpt-4o-mini"
  },
  "embeddingModel": {
    "providerId": "550e8400-e29b-41d4-a716-446655440000",
    "key": "text-embedding-3-large"
  }
}
```

To obtain valid provider IDs and model keys, query `GET /api/providers` (see [Configuration API](#4.3)).

Sources: [src/app/api/chat/route.ts:22-32](), [src/app/api/search/route.ts:8-17](), [docs/API/SEARCH.md:9-48]()

### Request Validation

All API endpoints use Zod schemas for request validation. Invalid requests return a `400` status with detailed error information. The chat endpoint uses `safeValidateBody` to handle this logic.

```typescript
// Validation logic from src/app/api/chat/route.ts
const result = bodySchema.safeParse(data);
if (!result.success) {
  return {
    success: false,
    error: result.error.issues.map((e: any) => ({
      path: e.path.join('.'),
      message: e.message,
    })),
  };
}
```

Sources: [src/app/api/chat/route.ts:52-69](), [src/app/api/chat/route.ts:109-114]()

### Conversation History

Both chat and search endpoints accept an optional `history` parameter for multi-turn conversations. This is an array of tuples where the first element is the role (`human` or `assistant`) and the second is the content.

```json
{
  "history": [
    ["human", "What is Vane?"],
    ["assistant", "Vane is an AI-powered search engine..."],
    ["human", "How does it work?"]
  ]
}
```

The history is transformed into `ChatTurnMessage[]` internally:

```typescript
const history: ChatTurnMessage[] = body.history.map((msg) => {
  return msg[0] === 'human'
    ? { role: 'user', content: msg[1] }
    : { role: 'assistant', content: msg[1] };
});
```

Sources: [src/app/api/chat/route.ts:138-150](), [src/app/api/search/route.ts:44-48]()

### Optimization Modes

The `optimizationMode` parameter controls the balance between speed and quality. This is passed to the `SearchAgent` and ultimately affects the prompt generation and research depth.

| Mode | Characteristics | Code Behavior |
|------|-----------------|---------------|
| `speed` | Prioritize speed | Fastest answer generation |
| `balanced` | Balanced quality | Standard research depth |
| `quality` | Maximum quality | Triggers "Quality Mode" instructions for comprehensive (2000+ words) responses |

Sources: [src/app/api/chat/route.ts:36-38](), [src/lib/prompts/search/writer.ts:36](), [docs/API/SEARCH.md:104-108]()

---

## Response Formats

### Server-Sent Events (SSE) Streaming

Both chat and search endpoints support real-time streaming via Server-Sent Events. The response stream sends newline-delimited JSON objects. The chat endpoint uses a `TransformStream` to pipe events from the `SessionManager` to the client.

```mermaid
sequenceDiagram
    participant Client
    participant RouteHandler as "Route Handler"
    participant Session as "SessionManager"
    participant Agent as "SearchAgent"
    
    Client->>RouteHandler: POST request
    RouteHandler->>Session: createSession()
    RouteHandler->>Agent: searchAsync(session, input)
    
    Note over RouteHandler: Create TransformStream/ReadableStream
    RouteHandler-->>Client: Response with Content-Type: text/event-stream
    
    loop For each event
        Agent->>Session: emitBlock() or updateBlock()
        Session->>RouteHandler: session.subscribe callback
        RouteHandler->>Client: JSON object + newline
    end
    
    Agent->>Session: emit('end')
    Session->>RouteHandler: end event
    RouteHandler->>Client: messageEnd or done
    RouteHandler->>Client: Close stream
```

**Diagram: SSE Streaming Event Flow**

Sources: [src/app/api/chat/route.ts:155-211](), [src/app/api/search/route.ts:118-192]()

### Chat Endpoint Event Types

The `/api/chat` endpoint streams these specific event types used by the frontend:

- `block`: New content block (text, source, research, or widget).
- `updateBlock`: Incremental update to an existing block using JSON Patch.
- `researchComplete`: Indicates the research phase has finished.
- `messageEnd`: Final event indicating the stream is closed.
- `error`: Sent if an exception occurs during the search pipeline.

Sources: [src/app/api/chat/route.ts:161-210]()

### Search Endpoint Event Types

The `/api/search` endpoint (when `stream: true`) uses a simplified event structure:

- `init`: Initial connection message.
- `sources`: Array of all search results used.
- `response`: Individual chunks of the generated text.
- `done`: Completion indicator.

Sources: [src/app/api/search/route.ts:122-180](), [docs/API/SEARCH.md:154-174]()

---

## Session and Block Management

### SessionManager Role

The `SessionManager` handles real-time communication and state during a search turn. It maintains an in-memory map of `blocks` which are updated via `session.updateBlock()` using RFC 6902 JSON patches.

```mermaid
graph TB
    subgraph "Session Lifecycle"
        Create["SessionManager.createSession()<br/>Returns Session instance"]
        Subscribe["session.subscribe(callback)<br/>Register event listener"]
        Emit["session.emit(event, data)<br/>or session.emitBlock(block)"]
        Update["session.updateBlock(id, patch)<br/>JSON Patch operations"]
    end
    
    subgraph "Block Storage"
        Blocks["blocks: Map<string, Block>"]
        GetAllBlocks["session.getAllBlocks()"]
    end
    
    Create --> Subscribe
    Subscribe --> Emit
    Emit --> Blocks
    Update --> Blocks
    Blocks --> GetAllBlocks
    GetAllBlocks --> Database["Update db.messages.responseBlocks"]
    
    style Create fill:#f9f9f9
    style Blocks fill:#f9f9f9
```

**Diagram: Session and Block Life-cycle**

Sources: [src/lib/session.ts](), [src/lib/agents/search/index.ts:142-188](), [src/app/api/chat/route.ts:153-159]()

### Block Types

The system uses specific block types to structure the UI response:

| Block Type | Usage | Data |
|------------|-------|------|
| `text` | Main AI response | `string` (incremental updates) |
| `widget` | UI components (Weather, etc.) | `widgetType`, `params` |
| `source` | Search citations | Metadata and snippet |
| `research` | Agent reasoning/steps | Tool calls and progress |

Sources: [src/lib/agents/search/index.ts:146-172](), [src/lib/types.ts]()

---

## Error Handling

Vane uses standard HTTP status codes and JSON error bodies.

### HTTP Status Codes

| Status | Condition |
|--------|-----------|
| `200` | Success (Standard or Streaming) |
| `400` | Validation error (Missing fields, invalid schema, empty content) |
| `500` | Internal error (Model failure, search timeout, database error) |

### Error Response Structure

```json
{
  "message": "Error description",
  "error": { /* Optional details like Zod issues */ }
}
```

Sources: [src/app/api/chat/route.ts:109-126](), [src/app/api/search/route.ts:23-28](), [src/app/api/search/route.ts:201-207]()

---

## Endpoint Summary

| Endpoint | Method | Purpose | Sub-page |
|----------|--------|---------|----------|
| `/api/chat` | POST | Main chat interface with full agent blocks | [Chat API](#4.1) |
| `/api/search` | POST | Programmatic search (sync or simple stream) | [Search API](#4.2) |
| `/api/config` | GET/POST | System-wide configuration | [Configuration API](#4.3) |
| `/api/providers` | GET/POST | Model provider and model management | [Configuration API](#4.3) |
| `/api/images` | POST | Image search using SearXNG | [Media and Utility APIs](#4.4) |
| `/api/videos` | POST | Video search using SearXNG | [Media and Utility APIs](#4.4) |
| `/api/uploads` | POST | File upload for RAG | [Media and Utility APIs](#4.4) |

Sources: [src/app/api/chat/route.ts](), [src/app/api/search/route.ts](), [docs/API/SEARCH.md:8-54]()

---

