<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/WORKING.md](docs/architecture/WORKING.md)

</details>



This document provides a comprehensive overview of Vane's internal architecture, design patterns, and how major components interact. It serves as a technical reference for developers seeking to understand the system's structure and component relationships.

For detailed information about specific architectural subsystems, refer to:
- [System Overview](#3.1) - Three-tier architecture and component interactions
- [Search and Chat Pipeline](#3.2) - Classification, research, and answer generation phases
- [Model Provider System](#3.3) - Model registry and provider abstraction
- [Data Persistence](#3.4) - State management across client, server, and storage layers
- [Session Management](#3.5) - Real-time event streaming and block updates

## Architectural Overview

Vane is a Next.js-based application that implements a three-tier architecture combining web frontend, API layer, and backend search/AI logic. The system orchestrates multiple external services (LLM providers, search engines, embedding models) through a unified interface while maintaining conversation state and streaming real-time updates to clients.

The architecture emphasizes:
- **Separation of concerns** through layered design
- **Provider abstraction** via registry and factory patterns
- **Real-time communication** using Server-Sent Events (SSE) via `SessionManager` [src/lib/session.ts:11-103]()
- **Parallel execution** for research and widget gathering [docs/architecture/WORKING.md:13-17]()
- **Pluggable components** for models, research actions, and widgets

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

## Core Architecture Layers

```mermaid
graph TB
    subgraph "Layer 1: Client (Browser)"
        UI["React Components<br/>(src/components)"]
        AppRoutes["Next.js App Routes<br/>(src/app)"]
        ChatHook["useChat Hook<br/>(src/components/chat.tsx)"]
        LocalStore["localStorage<br/>(preferences, model selections)"]
    end
    
    subgraph "Layer 2: API (Next.js Route Handlers)"
        ChatAPI["POST /api/chat<br/>(src/app/api/chat/route.ts)"]
        SearchAPI["POST /api/search<br/>(src/app/api/search/route.ts)"]
        ConfigAPI["GET/POST /api/config<br/>(src/app/api/config)"]
        ProvidersAPI["/api/providers/*<br/>(src/app/api/providers)"]
        MediaAPI["/api/images, /api/videos<br/>(src/app/api/images, videos)"]
        UploadsAPI["POST /api/uploads<br/>(src/app/api/uploads)"]
    end
    
    subgraph "Layer 3: Backend Logic (src/lib)"
        SearchAgentMain["SearchAgent<br/>(src/lib/agents/search/index.ts)"]
        ClassifierModule["Classifier<br/>(src/lib/agents/search/classifier.ts)"]
        ResearcherModule["Researcher<br/>(src/lib/agents/search/researcher)"]
        WidgetsModule["Widgets<br/>(src/lib/agents/search/widgets)"]
        WriterModule["Writer<br/>(src/lib/agents/search/writer.ts)"]
        
        ModelRegistryClass["ModelRegistry<br/>(src/lib/models/registry.ts)"]
        ConfigManagerClass["ConfigManager<br/>(src/lib/config.ts)"]
        SessionManagerClass["SessionManager<br/>(src/lib/session.ts)"]
        DBModule["Database<br/>(src/lib/db)"]
    end
    
    subgraph "Layer 4: Data & External"
        SQLiteDB["SQLite Database<br/>(data/db.sqlite)"]
        ConfigJSON["config.json<br/>(data/config.json)"]
        UploadsDir["Uploads Directory<br/>(uploads/)"]
        
        SearXNGService["SearXNG<br/>(src/lib/searxng.ts)"]
        LLMProviders["LLM Providers<br/>(src/lib/models/providers)"]
        EmbeddingProviders["Embedding Models<br/>(src/lib/models/providers)"]
    end
    
    UI --> ChatHook
    ChatHook --> ChatAPI
    ChatHook --> LocalStore
    AppRoutes --> ConfigAPI
    AppRoutes --> ProvidersAPI
    AppRoutes --> MediaAPI
    AppRoutes --> UploadsAPI
    
    ChatAPI --> SearchAgentMain
    SearchAPI --> SearchAgentMain
    
    SearchAgentMain --> ClassifierModule
    SearchAgentMain --> ResearcherModule
    SearchAgentMain --> WidgetsModule
    SearchAgentMain --> WriterModule
    SearchAgentMain --> SessionManagerClass
    
    ClassifierModule --> ModelRegistryClass
    WriterModule --> ModelRegistryClass
    ResearcherModule --> SearXNGService
    
    ConfigAPI --> ConfigManagerClass
    ProvidersAPI --> ConfigManagerClass
    
    ModelRegistryClass --> LLMProviders
    ModelRegistryClass --> EmbeddingProviders
    
    UploadsAPI --> EmbeddingProviders
    
    SearchAgentMain --> DBModule
    DBModule --> SQLiteDB
    
    ConfigManagerClass --> ConfigJSON
    
    SessionManagerClass -.SSE Stream.-> ChatAPI
    ChatAPI -.Streaming Response.-> ChatHook
```

**Architecture Diagram: Core Component Relationships**

This diagram maps Vane's four architectural layers to their concrete implementations in the codebase. Each layer has distinct responsibilities and communicates through well-defined interfaces.

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

## Layer Responsibilities

### Layer 1: Client Layer

| Component | Path | Responsibility |
|-----------|------|----------------|
| React Components | `src/components` | Reusable UI elements (MessageBox, Settings, etc.) |
| App Routes | `src/app` | Next.js page routing (/, /c, /discover, /library) |
| useChat Hook | `src/components/chat.tsx` | Centralized chat state management and SSE consumption |
| localStorage | Browser API | Persists user preferences and model selections |

The client layer manages UI state through React Context. The `useChat` hook subscribes to Server-Sent Events from the API layer and maintains the current conversation state, including messages, streaming blocks, and loading states.

**Sources:** [docs/architecture/README.md:9-11]()

### Layer 2: API Layer

| Endpoint | Path | Purpose |
|----------|------|---------|
| POST /api/chat | `src/app/api/chat/route.ts` | Main chat interface with streaming |
| POST /api/search | `src/app/api/search/route.ts` | Programmatic search API |
| /api/config | `src/app/api/config` | System configuration CRUD |
| /api/providers/* | `src/app/api/providers` | Model provider management |
| /api/images, /api/videos | `src/app/api/images`, `src/app/api/videos` | Media search endpoints |
| POST /api/uploads | `src/app/api/uploads` | File upload and processing |

API routes serve as the interface between frontend and backend, delegating business logic to the backend layer while handling HTTP concerns (request parsing, response streaming, error handling).

**Sources:** [docs/architecture/README.md:13-17](), [docs/architecture/WORKING.md:11-12]()

### Layer 3: Backend Logic Layer

| Module | Path | Responsibility |
|--------|------|----------------|
| SearchAgent | `src/lib/agents/search/index.ts` | Orchestrates classification → research → writing pipeline |
| Classifier | `src/lib/agents/search/classifier.ts` | Determines search strategy and query rewriting |
| Researcher | `src/lib/agents/search/researcher` | Executes research actions (web, academic, social, files) |
| Widgets | `src/lib/agents/search/widgets` | Contextual data retrieval (weather, stocks, etc.) |
| Writer | `src/lib/agents/search/writer.ts` | Generates cited answers from context |
| ModelRegistry | `src/lib/models/registry.ts` | Factory for loading chat/embedding models |
| ConfigManager | `src/lib/config.ts` | Configuration persistence and validation |
| SessionManager | `src/lib/session.ts` | Real-time event streaming and block patching |
| Database | `src/lib/db` | SQLite schema and queries |

The backend layer implements the core search and chat logic. The `SearchAgent` orchestrates a three-phase pipeline detailed in [Search and Chat Pipeline](#3.2). The `ModelRegistry` abstracts provider differences (see [Model Provider System](#3.3)).

**Sources:** [docs/architecture/README.md:19-35](), [src/lib/session.ts:11-103]()

### Layer 4: Data & External Services

| Resource | Location | Type |
|----------|----------|------|
| SQLite Database | `data/db.sqlite` | Persistent storage for chats and messages |
| Configuration File | `data/config.json` | System settings and provider credentials |
| Uploads Directory | `uploads/` | User-uploaded files with embeddings |
| SearXNG | External service | Meta-search engine integration |
| LLM Providers | External APIs | OpenAI, Anthropic, Gemini, Groq, Ollama, etc. |
| Embedding Models | External APIs | Semantic search over documents |

External dependencies are abstracted through provider interfaces. SearXNG integration is implemented in `src/lib/searxng.ts`, while model providers reside in `src/lib/models/providers/`.

**Sources:** [docs/architecture/README.md:25-38]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatHook as "useChat Hook"
    participant ChatRoute as "/api/chat"
    participant SearchAgent as "SearchAgent"
    participant SessionMgr as "SessionManager"
    participant Classifier as "Classifier"
    participant Researcher as "Researcher"
    participant Widgets as "Widgets"
    participant Writer as "Writer"
    
    User->>ChatHook: "Send message"
    ChatHook->>ChatRoute: "POST request + history"
    ChatRoute->>SearchAgent: "searchAsync(session, query)"
    
    Note over SearchAgent: "Phase 1: Classification"
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier-->>SearchAgent: "{skipSearch, sources, standaloneQuery}"
    
    par "Parallel Execution"
        SearchAgent->>Researcher: "research(query, classification)"
        Researcher-->>SearchAgent: "searchFindings[]"
    and
        SearchAgent->>Widgets: "executeAll(query)"
        Widgets-->>SearchAgent: "widgetOutputs[]"
    end
    
    SearchAgent->>SessionMgr: "emitBlock(ResearchBlock)"
    SessionMgr-->>ChatHook: "SSE: research progress"
    
    Note over SearchAgent: "Phase 2: Answer Generation"
    SearchAgent->>Writer: "generate(context, history)"
    
    loop "Streaming chunks"
        Writer->>SessionMgr: "updateBlock(TextBlock, patch)"
        SessionMgr-->>ChatHook: "SSE: RFC6902 patch"
        SessionMgr-->>User: "Display chunk"
    end
    
    SearchAgent->>SessionMgr: "emit('end')"
    SessionMgr-->>ChatHook: "SSE: complete"
    ChatHook-->>User: "Final display"
```

**Request Flow Diagram: Chat Message Processing**

This sequence shows how a user message flows through the system from UI to completion, highlighting the three-phase pipeline (classification, parallel research/widgets, answer generation) and real-time streaming via `SessionManager`.

**Sources:** [docs/architecture/WORKING.md:9-58](), [src/lib/session.ts:50-74]()

## Design Patterns

### Registry Pattern

The `ModelRegistry` class implements a registry pattern to manage provider instances and model loading. Each provider extends `BaseModelProvider` and implements standardized methods. The registry loads provider configurations and instantiates them on demand. See [Model Provider System](#3.3) for details.

**Sources:** [docs/architecture/README.md:29-35]()

### Action Registry Pattern

The research system uses an action registry to manage research tools. Each research action (e.g., `web_search`, `scrape_url`) implements a standardized interface. The `ActionRegistry` exposes these tools to the LLM, which decides which actions to invoke based on research needs.

**Sources:** [docs/architecture/WORKING.md:39-44]()

### Event Emitter Pattern

The `SessionManager` class ([src/lib/session.ts:11-103]()) uses Node.js `EventEmitter` [src/lib/session.ts:1]() for real-time streaming:

| Event Type | Purpose | Emitted By |
|------------|---------|------------|
| `data` | Stream message blocks or patches | Writer, Researcher, Widgets |
| `end` | Signal completion | SearchAgent |
| `error` | Report failures | Any component |

The client subscribes via Server-Sent Events, receiving `Block` [src/lib/types.ts:118-123]() updates or RFC6902 patches [src/lib/session.ts:62-74]() as they occur. See [Session Management](#3.5) for details.

**Sources:** [src/lib/session.ts:1-103](), [src/lib/types.ts:118-123]()

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Next.js 14 (App Router), React, TypeScript, TailwindCSS |
| **API** | Next.js Route Handlers, Server-Sent Events (SSE) |
| **Backend** | Node.js, TypeScript |
| **Database** | SQLite (via Drizzle ORM) |
| **Search** | SearXNG (meta-search engine) |
| **AI Providers** | OpenAI, Anthropic, Google Gemini, Groq, Ollama, etc. |
| **Persistence** | RFC6902 JSON Patching for real-time block updates |

The application runs as a single Next.js server process that handles both frontend rendering and backend API requests.

**Sources:** [docs/architecture/README.md:1-38](), [src/lib/session.ts:2]()

## Summary

Vane's architecture achieves modularity through clear layering, extensibility through registry patterns, and responsiveness through event-driven streaming. The three-tier design separates UI concerns from business logic, while the provider abstraction allows seamless integration of multiple AI services. Real-time updates via SSE provide immediate feedback during long-running operations, and persistent storage ensures conversation continuity.

For deeper exploration of specific subsystems, refer to the child pages under this Architecture section ([System Overview](#3.1) through [Session Management](#3.5)).

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

---

