<!-- source: DeepWiki mcp.deepwiki.com · repo Forget-C/Jellyfish · page 4 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- front/.env.example
- front/openapi.json
- front/src/App.tsx
- front/src/main.tsx
- front/src/mocks/handlers.ts
- front/src/pages/aiStudio/chapter/ChapterStudio.tsx
- front/src/pages/aiStudio/project/ProjectLobby.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/constants.tsx
- front/src/pages/aiStudio/project/ProjectWorkbench/routes.ts
- front/src/services/generated/index.ts
- front/src/services/generated/services/FilmService.ts
- front/src/services/http.ts
- front/src/services/openapi.ts
- front/src/vite-env.d.ts

</details>



The Jellyfish frontend is a modern **React 18** application built with **TypeScript** and **Ant Design**. It serves as the visual orchestration layer for the AI film production pipeline, providing specialized interfaces for project management, automated asset extraction, storyboard editing, and AI model configuration.

## Core Architecture

The application is structured as a Single Page Application (SPA) using `react-router-dom` for navigation [front/src/App.tsx:2-20](). It utilizes a centralized `MainLayout` to provide a consistent sidebar and header across all functional modules [front/src/App.tsx:27]().

### Routing & Module Hierarchy
The application is divided into several high-level modules mapped to specific URL patterns:

| Route Pattern | Component | Purpose |
|:---|:---|:---|
| `/projects` | `ProjectLobby` | High-level project list and creation [front/src/App.tsx:29](). |
| `/projects/:id` | `ProjectWorkbench` | Tabbed dashboard for a specific project [front/src/App.tsx:30](). |
| `.../chapters/:id/prep` | `ChapterPrep` | 5-step AI extraction wizard [front/src/App.tsx:31](). |
| `.../chapters/:id/studio` | `ChapterStudio` | Professional shot & storyboard editor [front/src/App.tsx:32](). |
| `/assets` | `AssetManager` | Global library for Actors, Scenes, and Props [front/src/App.tsx:34](). |
| `/models` | `ModelManagement` | AI Provider and Model configuration [front/src/App.tsx:43](). |

**Sources:** [front/src/App.tsx:23-50](), [front/src/main.tsx:13-30]()

## Code Entity Mapping

The following diagram bridges the user interface concepts to the underlying React components and Backend API services.

### UI to Code Mapping
```mermaid
graph TD
    subgraph "Browser View"
        Lobby["Project Lobby"]
        Prep["Chapter Prep Wizard"]
        Studio["Chapter Studio"]
    end

    subgraph "React Components (Code Space)"
        LobbyComp["ProjectLobby.tsx"]
        PrepComp["ChapterPrep.tsx"]
        StudioComp["ChapterStudio.tsx"]
    end

    subgraph "Backend Services (API Space)"
        ProjSvc["StudioProjectsService"]
        ChapSvc["StudioChaptersService"]
        FilmSvc["FilmService (AI Tasks)"]
    end

    Lobby --> LobbyComp
    Prep --> PrepComp
    Studio --> StudioComp

    LobbyComp -.-> ProjSvc
    PrepComp -.-> FilmSvc
    StudioComp -.-> ChapSvc
```
**Sources:** [front/src/App.tsx:6-20](), [front/src/services/generated/services/FilmService.ts:27-150]()

## Communication & Data Flow

The frontend communicates with the FastAPI backend primarily through an auto-generated TypeScript client.

1.  **OpenAPI Generation**: The client is generated from the backend's `openapi.json` using `openapi-typescript-codegen` [front/src/services/generated/index.ts:1-10]().
2.  **Service Layer**: Specific services like `FilmService` and `StudioProjectsService` provide type-safe methods for API calls [front/src/services/generated/services/FilmService.ts:27-172]().
3.  **Mocking Strategy**: For development and demonstration, the application uses **Mock Service Worker (MSW)**. When `VITE_USE_MOCK=true` is set in `.env`, MSW intercepts network requests and returns data from `front/src/mocks/data.ts` [front/src/main.tsx:72-84](), [front/.env.example:4]().

### API Integration Flow
```mermaid
sequenceDiagram
    participant UI as React Component
    participant SVC as Generated Service (e.g., FilmService)
    participant HTTP as Axios Wrapper (http.ts)
    participant MSW as MSW (Mock Layer)
    participant BE as FastAPI Backend

    UI->>SVC: Call extractEntities(...)
    SVC->>HTTP: request('/api/v1/film/...')
    
    alt is VITE_USE_MOCK == true
        HTTP->>MSW: Intercept Request
        MSW-->>UI: Return mock JSON
    else is VITE_USE_MOCK == false
        HTTP->>BE: Actual XHR/Fetch
        BE-->>UI: Return Real Data
    end
```
**Sources:** [front/src/services/http.ts:1-24](), [front/src/mocks/handlers.ts:101-155](), [front/src/services/generated/core/request.ts:26]()

## Functional Modules

### Project & Chapter Management
The **Project Management UI** handles the lifecycle of a film project, from the initial `ProjectLobby` to the `ProjectWorkbench`. It manages metadata like visual style and seed values used for consistent AI generation.
*   For details, see [Project Management UI](#4.1).

### AI Production Workflow
The core of the application is the **Chapter Preparation & Studio Workbench**. This module guides users through converting raw text into structured screenplays and visual storyboards using the `FilmService` for entity extraction and shot generation.
*   For details, see [Chapter Preparation & Studio Workbench](#4.2).

### Asset & Model Administration
Jellyfish provides extensive UIs for managing the "World Building" aspects of a project.
*   **Asset Management**: CRUD operations for characters, props, and locations. See [Asset Management UI](#4.3).
*   **AI Infrastructure**: Configuration for LLM providers (OpenAI, etc.) and prompt templates. See [Model Management, Prompt Templates & Agent Workflow UI](#4.4).

### Media Assembly
The **Video Editor & File Manager** allows users to assemble generated clips into a final sequence and manage the underlying storage.
*   For details, see [Video Editor & File Manager UI](#4.5).

### Technical Integration
The plumbing of the application, including the Axios interceptors and the OpenAPI client configuration, is detailed in the services section.
*   For details, see [Frontend Services & OpenAPI Integration](#4.6).

**Sources:** [front/src/App.tsx:6-20](), [front/src/pages/aiStudio/chapter/ChapterStudio.tsx:164-203]()

---

