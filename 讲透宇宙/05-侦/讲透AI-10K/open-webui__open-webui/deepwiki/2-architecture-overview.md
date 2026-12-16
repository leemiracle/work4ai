<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/config.py](backend/open_webui/config.py)
- [backend/open_webui/main.py](backend/open_webui/main.py)
- [backend/open_webui/retrieval/loaders/datalab_marker.py](backend/open_webui/retrieval/loaders/datalab_marker.py)
- [backend/open_webui/retrieval/loaders/external_document.py](backend/open_webui/retrieval/loaders/external_document.py)
- [backend/open_webui/retrieval/loaders/main.py](backend/open_webui/retrieval/loaders/main.py)
- [backend/open_webui/retrieval/loaders/mineru.py](backend/open_webui/retrieval/loaders/mineru.py)
- [backend/open_webui/retrieval/loaders/mistral.py](backend/open_webui/retrieval/loaders/mistral.py)
- [backend/open_webui/retrieval/utils.py](backend/open_webui/retrieval/utils.py)
- [backend/open_webui/retrieval/web/firecrawl.py](backend/open_webui/retrieval/web/firecrawl.py)
- [backend/open_webui/retrieval/web/main.py](backend/open_webui/retrieval/web/main.py)
- [backend/open_webui/retrieval/web/utils.py](backend/open_webui/retrieval/web/utils.py)
- [backend/open_webui/routers/retrieval.py](backend/open_webui/routers/retrieval.py)
- [backend/open_webui/utils/middleware.py](backend/open_webui/utils/middleware.py)
- [src/lib/apis/index.ts](src/lib/apis/index.ts)
- [src/lib/apis/retrieval/index.ts](src/lib/apis/retrieval/index.ts)
- [src/lib/components/admin/Settings/Documents.svelte](src/lib/components/admin/Settings/Documents.svelte)
- [src/lib/components/chat/SettingsModal.svelte](src/lib/components/chat/SettingsModal.svelte)
- [src/lib/stores/index.ts](src/lib/stores/index.ts)
- [src/routes/(app)/+layout.svelte](src/routes/(app)/+layout.svelte)
- [src/routes/(app)/+page.svelte](src/routes/(app)/+page.svelte)
- [src/routes/(app)/c/[id]/+page.svelte](src/routes/(app)/c/[id]/+page.svelte)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)

</details>



## Purpose and Scope

This document provides a high-level overview of Open WebUI's system architecture, design patterns, and component relationships. It outlines the structure of the codebase and the interactions between major subsystems, bridging natural language concepts to concrete code entities.

For in-depth technical details on each subsystem, see the child pages:
- [System Components and Data Flow](#2.1) — How components interact from user input through backend to AI response delivery.
- [Frontend Architecture](#2.2) — SvelteKit frontend: component hierarchy, stores, routing.
- [Backend Architecture](#2.3) — FastAPI backend: router organization, middleware pipeline, service layer.
- [Data and Storage Layer](#2.4) — SQL schema, migrations, vector DBs, cloud storage providers.
- [Real-time Communication Architecture](#2.5) — Socket.IO, Redis-backed state, WebSocket event flow.

Sources: [backend/open_webui/main.py:1-190](), [src/routes/+layout.svelte:1-55]()

---

## System Architecture and Technology Stack

Open WebUI follows a client-server architecture featuring a clean separation between the SvelteKit frontend presentation layer (`src/routes/+layout.svelte` [src/routes/+layout.svelte:1-55]()) and the FastAPI backend API and service layer (`backend/open_webui/main.py` [backend/open_webui/main.py:17-44]()). Modularity enables seamless integration with multiple AI providers, vector databases, and storage providers (`backend/open_webui/config.py` [backend/open_webui/config.py:152-175]()).

### High-Level Architecture (Natural Language to Code Entity Space)

The following diagram bridges domain concepts to specific code entities across the stack:

```mermaid
graph TB
    subgraph ClientLayer
        Browser["Browser"]
        ChatComponent["Chat.svelte"]
        GlobalStores["index.ts"]
    end
    
    subgraph RealTimeLayer
        SocketClient["socket.io-client"]
        SocketServer["socket/main.py"]
        RedisState["RedisStore"]
    end
    
    subgraph BackendAPI
        FastAPIInstance["main.py"]
        ChatRouter["routers/chats.py"]
        RetrievalRouter["routers/retrieval.py"]
        ChatMiddleware["utils/middleware.py"]
    end
    
    subgraph DataPersistence
        SQLAlchemyEngine["internal/db.py"]
        VectorFactory["retrieval/vector/factory.py"]
        StorageProvider["config.py"]
    end
    
    Browser --> ChatComponent
    ChatComponent --> GlobalStores
    ChatComponent --> SocketClient
    SocketClient --> SocketServer
    SocketServer --> RedisState
    ChatComponent --> FastAPIInstance
    FastAPIInstance --> ChatRouter
    FastAPIInstance --> RetrievalRouter
    ChatRouter --> ChatMiddleware
    ChatMiddleware --> RetrievalRouter
    FastAPIInstance --> SQLAlchemyEngine
    RetrievalRouter --> VectorFactory
    FastAPIInstance --> StorageProvider
```

Sources: [backend/open_webui/main.py:17-187](), [backend/open_webui/socket/main.py:194-207](), [backend/open_webui/internal/db.py:141-141](), [backend/open_webui/utils/middleware.py:1-48](), [src/lib/stores/index.ts:1-40]()

---

## Subsystem Overview and Links to Child Pages

### 2.1 System Components and Data Flow
The system processes user interactions from the SvelteKit frontend through FastAPI REST and WebSocket endpoints defined in `backend/open_webui/main.py` [backend/open_webui/main.py:151-187](), routing payloads via middleware components (`backend/open_webui/utils/middleware.py` [backend/open_webui/utils/middleware.py:1-48]()) and executing retrieval tasks before streaming model completions. For a comprehensive breakdown of request lifecycles and pipeline execution, see [System Components and Data Flow](#2.1).

Sources: [backend/open_webui/main.py:151-187](), [backend/open_webui/utils/middleware.py:1-48]()

### 2.2 Frontend Architecture
Built with SvelteKit and state management via reactive stores (`src/lib/stores/index.ts` [src/lib/stores/index.ts:1-40]()), the frontend manages component hierarchies, routing, and persistent user settings. For detailed store patterns, layouts, and component structures, see [Frontend Architecture](#2.2).

Sources: [src/lib/stores/index.ts:1-40]()

### 2.3 Backend Architecture
The backend is driven by a FastAPI application instance defined in `backend/open_webui/main.py` [backend/open_webui/main.py:17-25](), orchestrating routers, authentication guards, and middleware pipelines. For details on router organization, dependency injection, and service layers, see [Backend Architecture](#2.3).

Sources: [backend/open_webui/main.py:17-187]()

### 2.4 Data and Storage Layer
Relational data is managed via SQLAlchemy ORM sessions (`backend/open_webui/internal/db.py`), with migrations handled by Alembic (`backend/open_webui/config.py` [backend/open_webui/config.py:63-78]()). Vector databases are instantiated through a factory (`backend/open_webui/retrieval/vector/factory.py`), and file assets are stored using pluggable storage providers (`backend/open_webui/config.py` [backend/open_webui/config.py:152-175]()). For database schemas, migrations, and storage configuration, see [Data and Storage Layer](#2.4).

Sources: [backend/open_webui/internal/db.py:1-145](), [backend/open_webui/config.py:63-175]()

### 2.5 Real-time Communication Architecture
Real-time messaging, typing indicators, and collaboration are powered by Socket.IO (`backend/open_webui/socket/main.py` [backend/open_webui/socket/main.py:194-207]()) with Redis pub/sub backplanes for multi-instance synchronization. For socket lifecycle management and event routing, see [Real-time Communication Architecture](#2.5).

Sources: [backend/open_webui/socket/main.py:194-207]()

---

## Request Flow Mapping

The sequence of a chat completion request demonstrates how frontend actions map to backend handlers:

```mermaid
sequenceDiagram
    participant UI as "Chat.svelte"
    participant API as "apis/openai.ts"
    participant MW as "utils/middleware.py"
    participant RAG as "retrieval/utils.py"
    participant LLM as "routers/openai.py"
    
    UI->>API: "chatCompletion()"
    API->>MW: "POST /api/chat/completions"
    MW->>RAG: "query_collection()"
    RAG-->>MW: "relevant chunks"
    MW->>LLM: "generate_chat_completion()"
    LLM-->>MW: "stream response"
    MW-->>UI: "token stream"
```

Sources: [backend/open_webui/utils/middleware.py:1-48](), [backend/open_webui/retrieval/utils.py:1-60]()

---

