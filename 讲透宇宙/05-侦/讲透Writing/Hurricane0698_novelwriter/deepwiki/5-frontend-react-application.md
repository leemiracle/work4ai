<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 5 Frontend — React Application · fetched 2026-11-12 -->

# Frontend — React Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/index.html
- web/src/App.tsx
- web/src/__tests__/DraftReviewTab.test.tsx
- web/src/__tests__/LibraryPage.test.tsx
- web/src/__tests__/NovelAtlasPage.test.tsx
- web/src/__tests__/NovelShell.test.tsx
- web/src/components/library/EmptyState.tsx
- web/src/components/world-model/shared/DraftReviewTab.tsx
- web/src/components/world-model/shared/WorldBuildPanel.tsx
- web/src/components/world-model/shared/WorldGenerationDialog.tsx
- web/src/components/world-model/systems/SystemEditor.tsx
- web/src/lib/llmErrorMessages.ts
- web/src/pages/LibraryPage.tsx
- web/src/services/api.ts

</details>



The NovelWriter frontend is a Single Page Application (SPA) built with **React 19** and **Vite**. It provides a high-performance, responsive interface for prose writing and world-model management. The application is structured around two primary workspaces: the **Studio** (for writing and AI generation) and the **Atlas** (for managing the structured world model).

### Core Architecture & Routing

The application entry point is `App.tsx` [web/src/App.tsx:54-95](), which defines the routing structure using `react-router-dom`. The frontend employs a "Shell" architecture where core novel-related state (like the Copilot session) is preserved across navigation between the writing and world-building views.

#### Navigation & Routing Structure
The application uses a nested route structure to manage different operational contexts:
*   **Global Routes**: Library, Settings, and Auth pages are wrapped in a standard `Layout` [web/src/App.tsx:27-41]().
*   **Novel Context**: Routes starting with `/novel/:novelId` or `/world/:novelId` are wrapped in `NovelShell` [web/src/App.tsx:77-83](). This ensures that as a user switches between writing a chapter and checking a character's biography, the underlying AI agent and workspace state remain initialized.
*   **Authentication Gate**: The `RequireAuth` component [web/src/App.tsx:43-52]() protects sensitive routes, redirecting unauthenticated users to the `/login` page.

#### Component Hierarchy Diagram
The following diagram illustrates how the top-level React entities organize the user experience.

**Diagram: Frontend Routing and Shell Hierarchy**
```mermaid
graph TD
    subgraph "App.tsx (Root)"
        A["BrowserRouter"] --> B["QueryClientProvider"]
        B --> C["AuthProvider"]
        C --> D["Routes"]
    end

    subgraph "Global Layout"
        D --> E["/library (LibraryPage)"]
        D --> F["/settings (Settings)"]
    end

    subgraph "NovelShell (State Persistence)"
        D --> G["NovelShell"]
        G --> H["/novel/:id (NovelStudioPage)"]
        G --> I["/world/:id (NovelAtlasPage)"]
        G --> J["/novel/:id/chapter/:num/results (GenerationResults)"]
    end

    E -- "api.listNovels()" --> K["Backend API"]
    H -- "streamContinuation()" --> K
    I -- "useWorldEntities()" --> K
```
Sources: [web/src/App.tsx:54-95](), [web/src/pages/LibraryPage.tsx:24-28](), [web/src/services/api.ts:166-170]()

---

### Global Providers & Contexts

The frontend relies on several React Contexts to manage global state and cross-cutting concerns:

| Context | Purpose | File Reference |
| :--- | :--- | :--- |
| `AuthContext` | Manages user session, login state, and GitHub OAuth flows. | [web/src/App.tsx:7]() |
| `UiLocaleContext` | Handles i18n, providing the `t` function for localized strings. | [web/src/App.tsx:9]() |
| `PerformanceModeContext` | Toggles UI optimizations (e.g., reducing animations) for lower-end devices. | [web/src/App.tsx:8]() |
| `NovelShellContext` | Synchronizes layout state (like drawer widths) between Studio and Atlas. | [web/src/__tests__/NovelAtlasPage.test.tsx:10]() |

---

### Primary Workspaces

The application is split into two specialized environments that interact with the same underlying data but serve different stages of the creative process.

#### 1. Novel Studio — Writing Workspace
The **Studio** is the primary interface for prose creation. It manages the lifecycle of a chapter from initial drafting to AI-assisted continuation.
*   **Key Component**: `NovelStudioPage.tsx`.
*   **Features**: Stage-based navigation (Chapter, Write, Results), debounced autosave via `ChapterEditor`, and SSE-based streaming for AI generation.
*   **For details, see [Novel Studio — Writing Workspace](#5.1)**.

#### 2. Novel Atlas — World Model Workspace
The **Atlas** provides a structured view of the "World Model." It allows users to manage the entities, relationships, and systems that the AI uses for context.
*   **Key Component**: `NovelAtlasPage.tsx`.
*   **Features**: Entity navigators, relationship graphs, and a "Draft Review" system for vetting AI-extracted world data.
*   **For details, see [Novel Atlas — World Model Workspace](#5.2)**.

---

### Data Fetching & API Layer

The frontend communicates with the FastAPI backend through a centralized service layer in `api.ts`.

*   **Standard Requests**: Uses `fetchJson` and `request` wrappers to handle JSON payloads and error parsing [web/src/services/api.ts:48-157]().
*   **Streaming**: The `streamContinuation` function [web/src/services/api.ts:166-219]() implements an NDJSON (Newline Delimited JSON) parser to handle real-time AI prose generation.
*   **State Management**: `TanStack Query` (React Query) is used extensively for caching and synchronizing server state, with keys organized in patterns like `novelKeys.all` [web/src/pages/LibraryPage.tsx:25]().

**Diagram: API Request Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant API as "api.ts (Service)"
    participant BE as "FastAPI Backend"

    UI->>API: call api.getNovel(id)
    API->>BE: GET /api/novels/{id}
    BE-->>API: 200 OK (JSON)
    API-->>UI: Typed Novel Object

    Note over UI, BE: Streaming Continuation
    UI->>API: streamContinuation(data)
    API->>BE: POST /api/novels/{id}/continue/stream
    loop NDJSON Stream
        BE-->>API: {"event": "token", "text": "..."}
        API-->>UI: yield StreamEvent
    end
```
Sources: [web/src/services/api.ts:107](), [web/src/services/api.ts:166-219]()

---

### Supporting Pages

Beyond the workspaces, the frontend includes several utility pages:
*   **Library Page**: Displays a grid of novels using `WorkCard` [web/src/pages/LibraryPage.tsx:125-127](). It handles novel uploads via a hidden file input [web/src/pages/LibraryPage.tsx:76-83]().
*   **Settings Page**: Allows users to configure LLM parameters, manage "Bring Your Own Key" (BYOK) settings, and toggle performance modes.
*   **Auth Pages**: Includes the `Login` page which supports standard credentials and GitHub OAuth [web/src/services/api.ts:53-81]().

**For details on these pages and the API service, see [Library, Auth & Settings Pages](#5.3)**.
**For details on localization and client-side storage, see [Frontend Warnings, Storage & Localization](#5.4)**.

---
**Sources:**
*   Routing logic: [web/src/App.tsx:54-95]()
*   Library management: [web/src/pages/LibraryPage.tsx:18-133]()
*   API services: [web/src/services/api.ts:48-219]()
*   Atlas integration: [web/src/__tests__/NovelAtlasPage.test.tsx:159-215]()

---

