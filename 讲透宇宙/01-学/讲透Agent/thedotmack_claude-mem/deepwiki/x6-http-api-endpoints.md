<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page HTTP API Endpoints · fetched 2026-11-13 -->

# HTTP API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/context/ContextBuilder.ts](src/services/context/ContextBuilder.ts)
- [src/services/context/ObservationCompiler.ts](src/services/context/ObservationCompiler.ts)
- [src/services/infrastructure/GracefulShutdown.ts](src/services/infrastructure/GracefulShutdown.ts)
- [src/services/server/Server.ts](src/services/server/Server.ts)
- [src/services/telemetry/skill-id.ts](src/services/telemetry/skill-id.ts)
- [src/services/worker/http/BaseRouteHandler.ts](src/services/worker/http/BaseRouteHandler.ts)
- [src/services/worker/http/middleware.ts](src/services/worker/http/middleware.ts)
- [src/services/worker/http/routes/CloudSyncRoutes.ts](src/services/worker/http/routes/CloudSyncRoutes.ts)
- [src/services/worker/http/routes/CorpusRoutes.ts](src/services/worker/http/routes/CorpusRoutes.ts)
- [src/services/worker/http/routes/MemoryRoutes.ts](src/services/worker/http/routes/MemoryRoutes.ts)
- [src/services/worker/http/routes/SearchRoutes.ts](src/services/worker/http/routes/SearchRoutes.ts)
- [src/services/worker/http/routes/ViewerRoutes.ts](src/services/worker/http/routes/ViewerRoutes.ts)
- [src/services/worker/http/shared.ts](src/services/worker/http/shared.ts)
- [src/services/worker/knowledge/CorpusBuilder.ts](src/services/worker/knowledge/CorpusBuilder.ts)
- [src/services/worker/knowledge/CorpusStore.ts](src/services/worker/knowledge/CorpusStore.ts)
- [src/services/worker/validation/PrivacyCheckValidator.ts](src/services/worker/validation/PrivacyCheckValidator.ts)
- [src/shared/observer-health.ts](src/shared/observer-health.ts)
- [src/shared/quota-cooldown.ts](src/shared/quota-cooldown.ts)
- [tests/context/context-builder-readonly.test.ts](tests/context/context-builder-readonly.test.ts)
- [tests/context/formatters/agent-formatter.test.ts](tests/context/formatters/agent-formatter.test.ts)
- [tests/hooks/server-client.test.ts](tests/hooks/server-client.test.ts)
- [tests/infrastructure/graceful-shutdown.test.ts](tests/infrastructure/graceful-shutdown.test.ts)
- [tests/observer-health.test.ts](tests/observer-health.test.ts)
- [tests/server/server.test.ts](tests/server/server.test.ts)
- [tests/sqlite/session-store-empty-title.test.ts](tests/sqlite/session-store-empty-title.test.ts)
- [tests/telemetry/skill-id.test.ts](tests/telemetry/skill-id.test.ts)
- [tests/worker/SearchManager.timeline-anchor.test.ts](tests/worker/SearchManager.timeline-anchor.test.ts)
- [tests/worker/http/routes/cloud-sync-routes.test.ts](tests/worker/http/routes/cloud-sync-routes.test.ts)
- [tests/worker/http/routes/corpus-routes-coercion.test.ts](tests/worker/http/routes/corpus-routes-coercion.test.ts)
- [tests/worker/http/routes/data-routes-coercion.test.ts](tests/worker/http/routes/data-routes-coercion.test.ts)
- [tests/worker/http/routes/memory-routes.test.ts](tests/worker/http/routes/memory-routes.test.ts)
- [tests/worker/http/routes/search-routes-welcome-hint.test.ts](tests/worker/http/routes/search-routes-welcome-hint.test.ts)
- [tests/worker/http/routes/viewer-routes-restart-page.test.ts](tests/worker/http/routes/viewer-routes-restart-page.test.ts)
- [tests/worker/knowledge/corpus-builder.test.ts](tests/worker/knowledge/corpus-builder.test.ts)
- [tests/worker/knowledge/corpus-store-name-validation.test.ts](tests/worker/knowledge/corpus-store-name-validation.test.ts)
- [tests/worker/middleware/cors-restriction.test.ts](tests/worker/middleware/cors-restriction.test.ts)
- [tests/worker/privacy-check-validator.test.ts](tests/worker/privacy-check-validator.test.ts)
- [tests/worker/quota-cooldown.test.ts](tests/worker/quota-cooldown.test.ts)
- [tests/worker/skill-invoked-telemetry.test.ts](tests/worker/skill-invoked-telemetry.test.ts)

</details>



## Purpose and Scope

This document catalogs all HTTP API endpoints exposed by the Worker Service, typically running on port 37777 (or a port derived from the user ID) [src/services/worker/http/middleware.ts:1]() and configured via `Server.ts` [src/services/server/Server.ts:134-160](). These endpoints handle session lifecycle, observation capture, semantic search operations, document corpuses, settings management, and real-time updates via Server-Sent Events (SSE) and Observation TV [src/services/worker/http/routes/ViewerRoutes.ts:147-165]().

The Worker Service acts as the central orchestrator, bridging Claude Code lifecycle hooks, the Web Viewer UI, and underlying storage layers (SQLite and ChromaDB).

Sources: [src/services/server/Server.ts:134-160](), [src/services/worker/http/middleware.ts:1-47](), [src/services/worker/http/routes/ViewerRoutes.ts:147-165]()

---

## Architecture Overview

The Worker Service uses Express as its HTTP server framework [src/services/worker/http/routes/SearchRoutes.ts:2-2](). Routes are organized into modular handler classes that inherit from `BaseRouteHandler` [src/services/worker/http/routes/SearchRoutes.ts:70-85](). This base class provides automatic request wrapping via `wrapHandler`, parameter parsing utilities, and standardized error responses [src/services/worker/http/routes/CorpusRoutes.ts:63-70]().

Requests pass through a robust middleware stack defined in `middleware.ts` [src/services/worker/http/middleware.ts:13-47]() and `Server.ts` [src/services/server/Server.ts:140-154]() which enforces CORS, localhost security boundaries, request logging, and payload limits (5mb JSON body parsing).

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Client["Client / IDE / Browser / Hook"]
    end

    subgraph "Code_Entity_Space"
        Server["Server.ts<br/>(Express Application)"]
        Middleware["middleware.ts<br/>(CORS, Localhost, Logging)"]
        
        subgraph "Route Handlers"
            VR["ViewerRoutes.ts<br/>GET /health, /stream, /tv"]
            SR["SessionRoutes.ts<br/>POST /api/sessions/*"]
            DR["DataRoutes.ts<br/>GET /api/observations"]
            SeR["SearchRoutes.ts<br/>GET /api/search, /api/context/inject"]
            CR["CorpusRoutes.ts<br/>POST /api/corpus/*"]
            MR["MemoryRoutes.ts<br/>POST /api/memory/save"]
        end

        subgraph "Services and Stores"
            SessionManager["SessionManager.ts"]
            SearchManager["SearchManager.ts"]
            CorpusStore["CorpusStore.ts"]
            DatabaseManager["DatabaseManager.ts"]
            SSEBroadcaster["SSEBroadcaster.ts"]
        end
    end

    Client --> Server
    Server --> Middleware
    Middleware --> VR
    Middleware --> SR
    Middleware --> DR
    Middleware --> SeR
    Middleware --> CR
    Middleware --> MR

    VR --> SSEBroadcaster
    VR --> DatabaseManager
    SR --> SessionManager
    DR --> DatabaseManager
    SeR --> SearchManager
    CR --> CorpusStore
    MR --> DatabaseManager
```

Sources: [src/services/server/Server.ts:134-154](), [src/services/worker/http/middleware.ts:13-47](), [src/services/worker/http/routes/SearchRoutes.ts:70-85](), [src/services/worker/http/routes/CorpusRoutes.ts:63-81]()

---

## Session and Observation Routes

Handled by `SessionRoutes` and `MemoryRoutes`, these manage the core memory ingestion pipeline, background generator lifecycle, and manual memory saves.

### POST `/api/sessions/init`
**Purpose**: Initializes or retrieves an active session.
**Logic**: Ensures that the background generator (Claude, Gemini, or OpenRouter) is running for the session. It utilizes `sessionManager` to track active sessions across hook invocations.

### POST `/api/sessions/observations`
**Purpose**: Enqueues tool use results for observation extraction.
**Implementation**: Validates the payload and calls `sessionManager.queueObservation`, adding data to the internal message buffer and triggering asynchronous extraction.

### POST `/api/memory/save`
**Purpose**: Persists manual observations or external notes (e.g., from Cursor or CLI tools) with arbitrary metadata [tests/worker/http/routes/memory-routes.test.ts:116-129]().
**Implementation**: Extracts project name (falling back to top-level fields or metadata properties) [tests/worker/http/routes/memory-routes.test.ts:140-163]() and stores observations via `SessionStore.storeObservation` [tests/worker/http/routes/memory-routes.test.ts:82-85]().

Sources: [src/services/worker/http/routes/SessionRoutes.ts:82-120](), [tests/worker/http/routes/memory-routes.test.ts:116-184]()

---

## Search and Context Routes

Handled by `SearchRoutes`, these provide "progressive disclosure" search capabilities, timeline generation, and context injection for AI sessions.

### GET `/api/context/inject`
**Purpose**: The primary endpoint for context retrieval during `SessionStart`.
**Logic**: Calculates relevant context for a given project. If the project contains zero observations, it returns a welcome hint template [src/services/worker/http/routes/SearchRoutes.ts:47-60]() combined with any active observer health warnings [tests/worker/http/routes/search-routes-welcome-hint.test.ts:130-146](). Otherwise, it invokes `SearchManager` to compile a `MEMORY.md` structured block [src/services/worker/http/routes/SearchRoutes.ts:146-146]().

### GET `/api/timeline`
**Purpose**: Generates a chronological timeline of project events and observations around anchors or summaries [tests/worker/SearchManager.timeline-anchor.test.ts:130-145]().
**Implementation**: Supports numeric anchor coercion (handling both raw numbers and string formats like `"S<n>"` or padded indices) [tests/worker/SearchManager.timeline-anchor.test.ts:147-179]().

### GET `/api/search/observations` and `/api/search/by-file`
**Purpose**: Retrieves observations matching query parameters or specifically associated with a file path.
**Implementation**: Invokes structured queries through `SearchManager` [src/services/worker/http/routes/SearchRoutes.ts:149-150]() and captures search telemetry envelopes (`search_performed`) tracking latency and result outcomes [src/services/worker/http/routes/SearchRoutes.ts:124-141]().

```mermaid
graph TB
    subgraph "Query_Interface"
        HTTPReq["GET /api/context/inject<br/>GET /api/search"]
    end

    subgraph "SearchRoutes_Class"
        SR["SearchRoutes.ts<br/>getCachedSettings()<br/>projectsHaveObservations()"]
    end

    subgraph "SearchManager_Domain"
        SM["SearchManager.ts<br/>search() / timeline()"]
    end

    subgraph "Storage_Layer"
        SessionStore["SessionStore.ts<br/>queryObservationsNewest()<br/>countObservationsByProjects()"]
        SQLite["SQLite DB<br/>observations / session_summaries"]
    end

    HTTPReq --> SR
    SR --> SM
    SM --> SessionStore
    SessionStore --> SQLite
```

Sources: [src/services/worker/http/routes/SearchRoutes.ts:70-152](), [tests/worker/http/routes/search-routes-welcome-hint.test.ts:109-166](), [tests/worker/SearchManager.timeline-anchor.test.ts:130-179]()

---

## Corpus and Knowledge Routes

Implemented in `CorpusRoutes`, these manage the creation, querying, and priming of document corpuses and knowledge stores [src/services/worker/http/routes/CorpusRoutes.ts:63-81]().

### POST `/api/corpus`
**Purpose**: Builds a filtered corpus of observations based on types, concepts, files, date ranges, or custom text queries [src/services/worker/http/routes/CorpusRoutes.ts:39-57](). Validates name patterns via `CORPUS_NAME_PATTERN` [src/services/worker/http/routes/CorpusRoutes.ts:44-44]().

### GET `/api/corpus` and GET `/api/corpus/:name`
**Purpose**: Lists all available corpuses or retrieves metadata and observation contents for a specific corpus [src/services/worker/http/routes/CorpusRoutes.ts:112-130]().

### POST `/api/corpus/:name/prime` and `/query`
**Purpose**: Primes the knowledge agent with corpus data or executes semantic questions against the corpus [src/services/worker/http/routes/CorpusRoutes.ts:159-180]().

Sources: [src/services/worker/http/routes/CorpusRoutes.ts:39-81](), [src/services/worker/http/routes/CorpusRoutes.ts:112-180]()

---

## Data and Statistics Routes

Implemented in `DataRoutes`, these provide raw access to SQLite storage layers, batch operations, and database statistics.

### GET `/api/stats`
**Purpose**: Returns high-level database metrics, uptime, and total counts for observations, sessions, and projects.

### POST `/api/observations/batch`
**Purpose**: Efficiently retrieves multiple observations by ID, supporting comma-separated strings or JSON array pre-processing [src/services/worker/http/routes/DataRoutes.ts:21-33]().

Sources: [src/services/worker/http/routes/DataRoutes.ts:21-99]()

---

## Management, Admin, and Viewer Routes

Handled by `ViewerRoutes` and core administrative handlers, these serve frontend assets, health metrics, and real-time streams [src/services/worker/http/routes/ViewerRoutes.ts:147-165]().

### GET `/health`
**Purpose**: Returns worker health status, uptime, active session counts, and the current process PID [src/services/worker/http/routes/ViewerRoutes.ts:167-175](). Used by restart recovery probes to distinguish new worker successors from dying processes [src/services/worker/http/routes/ViewerRoutes.ts:51-63]().

### GET `/stream`
**Purpose**: A Server-Sent Events (SSE) endpoint utilizing `SSEBroadcaster` to push live observation feeds and events to connected Web Viewer UI clients [src/services/worker/http/routes/ViewerRoutes.ts:7-10]().

### GET `/restart`
**Purpose**: Serves an interactive HTML recovery page enabling browser-based worker process restarts (`POST /api/admin/restart`) with health polling [src/services/worker/http/routes/ViewerRoutes.ts:64-145]().

Sources: [src/services/worker/http/routes/ViewerRoutes.ts:51-175]()

---

## Security and Middleware Guards

Worker HTTP communication relies on strict middleware controls implemented in `middleware.ts` [src/services/worker/http/middleware.ts:1-175]() and `Server.ts` [src/services/server/Server.ts:122-154]().

- **Localhost Guard (`requireLocalhost`)**: Restricts admin endpoints to loopback connections (`127.0.0.1`, `::1`) [src/services/worker/http/middleware.ts:75-97]().
- **CORS Restriction**: Validates request origins against localhost prefixes, rejecting unauthorized domains with HTTP 403 [src/services/worker/http/middleware.ts:49-73]().
- **Observation TV Remote Read-Only Guard (`decideRemoteAccess`)**: When non-loopback bindings are active for Observation TV monitors, non-loopback requests are default-denied except for an exact-match allowlist (`/tv`, `/tv.html`, `/stream`, `/api/observations`) using constant-time token comparison [src/services/worker/http/middleware.ts:100-157]().

Sources: [src/services/worker/http/middleware.ts:49-157](), [src/services/server/Server.ts:122-154]()

---

