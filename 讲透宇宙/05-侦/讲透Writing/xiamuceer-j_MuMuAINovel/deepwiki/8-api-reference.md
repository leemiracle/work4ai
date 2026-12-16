<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 8 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/main.py
- frontend/src/services/api.ts
- frontend/src/types/index.ts

</details>



## Purpose and Scope

This document provides a complete reference for all REST and Server-Sent Events (SSE) endpoints in the MuMuAINovel backend API. It covers endpoint specifications, authentication requirements, request/response formats, and common patterns used throughout the API.

For detailed implementation patterns of specific features, see:
- Authentication implementation details: [User Authentication and Authorization](#7.3)
- SSE streaming implementation: [SSE Streaming Implementation](#7.4)
- AI provider integration: [AI Service Architecture](#5.1)
- Database session management: [Database Session Management](#7.2)

For detailed documentation of each endpoint category, see the child pages:
- [Wizard Stream APIs](#8.1) — Document `/wizard-stream` endpoints for world-building, character generation, and outline generation with SSE.
- [Outline APIs](#8.2) — Document outline CRUD endpoints, generation, expansion, character prediction, and reordering.
- [Chapter APIs](#8.3) — Document chapter CRUD endpoints, AI generation, batch generation, analysis, and regeneration.
- [Character and Relationship APIs](#8.4) — Document character CRUD endpoints, relationship management, organization APIs, and auto-character services.
- [Project APIs](#8.5) — Document project CRUD endpoints, export/import functionality, and project statistics.
- [Settings and Configuration APIs](#8.6) — Document settings endpoints, API key preset management, model discovery, and connection testing.
- [Inspiration APIs](#8.7) — Document inspiration mode endpoints for step-by-step AI-guided option generation.

---

## API Architecture Overview

The MuMuAINovel backend is built with FastAPI and exposes a RESTful API with additional SSE streaming endpoints for long-running AI generation operations. All API routes are organized under the `/api` prefix [frontend/src/services/api.ts:70-70]().

### Base URL Structure

```
http://localhost:8000/api/{resource}/{operation}
```

- **Base URL**: `http://localhost:8000` (configurable via environment variables)
- **API Prefix**: `/api` [frontend/src/services/api.ts:70-70]()
- **Resources**: `auth`, `projects`, `chapters`, `outlines`, `characters`, `settings`, `wizard-stream`, `inspiration`, `mcp-plugins` [backend/app/main.py:153-176]()

### Route Organization

The frontend interacts with these routes through specialized API objects defined in `frontend/src/services/api.ts`:

| API Object | Resource Path | Primary Responsibility |
|--------|-----------|----------------------|
| `authApi` | `/auth` | Login (Local/Email/LinuxDO), session management, password status [frontend/src/services/api.ts:153-199]() |
| `projectApi` | `/projects` | Project CRUD, statistics, export/import [frontend/src/services/api.ts:323-388]() |
| `chapterApi` | `/chapters` | Chapter CRUD, AI generation, batch analysis [frontend/src/services/api.ts:517-640]() |
| `outlineApi` | `/outlines` | Outline CRUD, expansion, reordering, character prediction [frontend/src/services/api.ts:430-515]() |
| `characterApi` | `/characters` | Character/organization CRUD, relationships [frontend/src/services/api.ts:390-428]() |
| `settingsApi` | `/settings` | User AI provider configuration and model discovery [frontend/src/services/api.ts:222-252]() |
| `wizardApi` | `/wizard-stream` | SSE endpoints for structured project creation [frontend/src/services/api.ts:286-321]() |
| `inspirationApi` | `/inspiration` | Step-by-step conversational AI guidance [frontend/src/services/api.ts:654-672]() |

**Sources**: [frontend/src/services/api.ts:152-672](), [backend/app/main.py:153-176]()

---

## API Route Structure Diagram

This diagram maps the logical API resources to their respective frontend service implementations and backend router logic.

```mermaid
graph TB
    subgraph "Frontend API Layer (api.ts)"
        Axios["axios instance (baseURL: /api)"]
        
        subgraph "Service Objects"
            AuthSvc["authApi"]
            ProjSvc["projectApi"]
            ChapSvc["chapterApi"]
            OutSvc["outlineApi"]
            CharSvc["characterApi"]
            SetSvc["settingsApi"]
            WizSvc["wizardApi (SSE)"]
            InspSvc["inspirationApi"]
        end
    end
    
    subgraph "Backend FastAPI Routers (main.py)"
        AuthRouter["auth.router"]
        ProjRouter["projects.router"]
        ChapRouter["chapters.router"]
        OutRouter["outlines.router"]
        CharRouter["characters.router"]
        SetRouter["settings.router"]
        WizRouter["wizard_stream.router"]
        InspRouter["inspiration.router"]
    end
    
    Axios --> AuthSvc & ProjSvc & ChapSvc & OutSvc & CharSvc & SetSvc & WizSvc & InspSvc
    
    AuthSvc --> AuthRouter
    ProjSvc --> ProjRouter
    ChapSvc --> ChapRouter
    OutSvc --> OutRouter
    CharSvc --> CharRouter
    SetSvc --> SetRouter
    WizSvc --> WizRouter
    InspSvc --> InspRouter
```

**Sources**: [frontend/src/services/api.ts:69-76](), [backend/app/main.py:153-176]()

---

## Authentication and Authorization

### Authentication Methods

MuMuAINovel supports multiple authentication methods [frontend/src/services/api.ts:154-159]():

1. **Local Account Login**: Traditional username/password [frontend/src/services/api.ts:161-162]().
2. **Email Login/Register**: Verification code based auth with SMTP support [frontend/src/services/api.ts:167-177]().
3. **LinuxDO OAuth**: Third-party OAuth2 integration [frontend/src/services/api.ts:179-179]().

### Session Management

- **Persistence**: Sessions are managed via cookies (`withCredentials: true`) [frontend/src/services/api.ts:75-75]().
- **Interceptors**: The API client automatically handles 401 Unauthorized errors by redirecting to `/login` [frontend/src/services/api.ts:102-118]().
- **Data Isolation**: Each user session is associated with a unique `user_id` [frontend/src/types/index.ts:3-3](), which the backend uses to route requests to the correct user-specific SQLite database via the `AuthMiddleware` [backend/app/main.py:96-96]().

---

## Common Patterns

### Request/Response Format

The system uses standard HTTP status codes to communicate request results [frontend/src/services/api.ts:98-139]():

| Status Code | Meaning | Frontend Handling |
|-------------|---------|-------------------|
| 200/201 | Success | Returns `response.data` [frontend/src/services/api.ts:88-90]() |
| 401 | Unauthorized | Redirects to `/login` [frontend/src/services/api.ts:114-116]() |
| 422 | Validation Error | Logs validation details and shows error message [frontend/src/services/api.ts:125-130]() |
| 500 | Server Error | Shows "服务器内部错误" (Internal Server Error) [frontend/src/services/api.ts:131-133]() |

### SSE Streaming Pattern

For long-running AI operations (like chapter generation or world-building), the API uses Server-Sent Events (SSE) via the `ssePost` utility [frontend/src/services/api.ts:3-3]().

```mermaid
sequenceDiagram
    participant UI as Frontend Component
    participant SSE as sseClient (ssePost)
    participant API as Backend SSE Endpoint
    
    UI->>SSE: Call ssePost(url, data, options)
    SSE->>API: POST request with streaming headers
    
    loop Stream Events
        API-->>SSE: event: progress (text chunk)
        SSE->>UI: onMessage(chunk)
    end
    
    API-->>SSE: event: result (JSON data)
    SSE->>UI: onSuccess(parsedData)
    
    API-->>SSE: event: error
    SSE->>UI: onError(error)
```

**Sources**: [frontend/src/services/api.ts:286-321](), [frontend/src/utils/sseClient.ts]()

---

## Data Model Reference

The API operates on several core entities defined in `frontend/src/types/index.ts`.

| Entity | Description | Key Fields |
|--------|-------------|------------|
| `Project` | The root container for a story [frontend/src/types/index.ts:156-182](). | `id`, `title`, `outline_mode`, `wizard_status` |
| `Outline` | Structural components (chapters/arcs) [frontend/src/types/index.ts:249-259](). | `id`, `project_id`, `content`, `order_index` |
| `Chapter` | The actual narrative text [frontend/src/types/index.ts:316-333](). | `id`, `project_id`, `content`, `chapter_number` |
| `Character` | Entities within the story [frontend/src/types/index.ts:277-302](). | `id`, `name`, `is_organization`, `role_type` |
| `Settings` | AI provider and model configurations [frontend/src/types/index.ts:74-92](). | `api_provider`, `api_key`, `llm_model` |

**Sources**: [frontend/src/types/index.ts]()

---

## Summary of Endpoint Groups

For detailed documentation, please refer to the specific child pages:

- **[Wizard Stream APIs](#8.1)**: Handles `world-building`, `characters`, and `outline` generation steps using SSE.
- **[Outline APIs](#8.2)**: Manages story structure, including expansion from "one-to-one" to "one-to-many" modes.
- **[Chapter APIs](#8.3)**: Handles narrative content, including batch analysis and smart regeneration.
- **[Character and Relationship APIs](#8.4)**: Manages the "Dramatis Personae" and organizational hierarchies.
- **[Project APIs](#8.5)**: High-level management, including full project export and import.
- **[Settings and Configuration APIs](#8.6)**: Manages LLM provider keys, writing styles, and MCP plugins.
- **[Inspiration APIs](#8.7)**: Provides a conversational interface for generating creative options.

**Sources**: [frontend/src/services/api.ts:152-672](), [backend/app/main.py:153-176]()

---

