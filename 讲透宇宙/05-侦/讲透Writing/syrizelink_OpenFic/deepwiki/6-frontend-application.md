<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 6 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/src/preload/frontend-host-preload.cts
- frontend/src/components/global-loading.css
- frontend/src/components/global-loading.tsx
- frontend/src/features/app-shell/components/app-sidebar.tsx
- frontend/src/features/app-shell/components/recent-projects-nav.css
- frontend/src/features/app-shell/components/recent-projects-nav.tsx
- frontend/src/features/app-shell/components/status-bar.css
- frontend/src/features/app-shell/components/status-bar.tsx
- frontend/src/features/assistant/lib/agent-socket.ts
- frontend/src/features/projects/components/project-card.tsx
- frontend/src/lib/desktop-appearance-bridge.ts
- frontend/src/lib/recent-projects.ts
- frontend/src/lib/runtime-config.ts
- frontend/src/lib/socket-client.ts
- frontend/src/main.tsx

</details>



The OpenFic frontend is a Single Page Application (SPA) built with **React**, **Vite**, and **TypeScript**. It serves as the primary interface for authors, providing a high-performance environment for writing, AI-assisted world-building, and project management. The application utilizes a modern stack featuring **Zustand** for lightweight state, **TanStack Query** for server-state synchronization, and **Socket.IO** for real-time agent interactions.

### Application Initialization Sequence

The frontend follows a multi-stage initialization sequence to ensure the backend and required assets are ready before the UI is rendered. This process is managed in `frontend/src/main.tsx` and visualised via the `GlobalLoading` component.

| Stage | Purpose | Entity |
| :--- | :--- | :--- |
| **Runtime Config** | Loads `runtime-config.json` to resolve the backend URL. | `loadRuntimeConfig` |
| **Health Check** | Verifies the backend API is reachable and responsive. | `checkHealth` |
| **Auth & Prefs** | Fetches authentication status and user preferences (language, theme). | `fetchAuthStatus` |
| **Settings** | Loads global application settings to configure the UI and agents. | `fetchSettings` |
| **Tiktoken** | Preloads the BPE tokenizer for local token counting. | `preloadTiktokenEncoding` |
| **Socket** | Establishes the real-time communication channel. | `connectSocket` |

**Initialization Flow**
```mermaid
graph TD
    START["Start Application"] --> CFG["loadRuntimeConfig()"]
    CFG --> HEALTH["checkHealth()"]
    HEALTH --> AUTH["fetchAuthStatus() & fetchAuthPreferences()"]
    AUTH --> SETTINGS["fetchSettings()"]
    SETTINGS --> ASSETS["preloadTiktokenEncoding()"]
    ASSETS --> SOCKET["connectSocket()"]
    SOCKET --> RENDER["Render Root & BrowserRouter"]
    
    subgraph "Error Handling"
        FAIL["InitializationError"] --> UI["GlobalLoading (Error State)"]
        UI --> RETRY["onRetry()"]
        RETRY --> START
    end
    
    style FAIL stroke-width:2px,stroke-dasharray: 5 5
```
Sources: [frontend/src/main.tsx:63-150](), [frontend/src/main.tsx:215-280](), [frontend/src/lib/runtime-config.ts:18-40](), [frontend/src/components/global-loading.tsx:19-68]()

### App Shell & Routing

The `AppLayout` provides the persistent framework for the application, including the sidebar navigation and a status bar for system health monitoring. Routing is handled by `react-router`.

*   **AppSidebar**: Manages navigation between core features (Projects, World Info, Characters, Prompt Chains, Dashboard). It includes a `RecentProjectsNav` that persists project history in local storage.
*   **StatusBar**: Displays the application version, Socket.IO connection status, and a vector indexing progress bar for RAG.
*   **Desktop Bridge**: When running within the Electron shell, the frontend communicates appearance and language changes back to the host process via `openficDesktopHost`.

**Core Routes**
| Path | Component | Description |
| :--- | :--- | :--- |
| `/` | `App` | Project selection and creation dashboard. |
| `/projects/:projectId` | `WritingPage` | The primary Tiptap-based writing environment. |
| `/world-info` | `WorldInfoPage` | Management of the World Book (RAG context). |
| `/characters` | `CharactersPage` | Character profiles and metadata management. |
| `/dashboard` | `DashboardPage` | LLM usage analytics and writing activity. |

Sources: [frontend/src/main.tsx:168-213](), [frontend/src/features/app-shell/components/app-sidebar.tsx:136-172](), [frontend/src/features/app-shell/components/status-bar.tsx:209-240](), [frontend/src/lib/desktop-appearance-bridge.ts:27-47]()

### Real-time Communication (Socket.IO)

The `socket-client.ts` manages a singleton Socket.IO instance. It handles automatic reconnection, transport upgrading (Websocket/Polling), and diagnostic reporting.

*   **State Management**: The connection status is exposed via `useSyncExternalStore` to components like the `StatusBar`.
*   **Agent Sessions**: The `subscribeAgentSessionEvents` function facilitates room-based communication for specific AI agent runs, allowing the UI to receive streaming deltas and tool execution updates.

Sources: [frontend/src/lib/socket-client.ts:166-202](), [frontend/src/lib/socket-client.ts:53-65](), [frontend/src/features/assistant/lib/agent-socket.ts:10-50]()

---

## Feature Areas

### [Writing Editor](#6.1)
The core writing interface based on **Tiptap**. It includes specialized extensions for creative writing, such as auto-indentation, punctuation conversion, and an agent-lock mechanism that prevents manual editing while an AI agent is modifying a chapter.

### [AI Assistant Sidebar](#6.2)
The interaction hub for AI agents. It handles the rendering of agent reasoning, tool approval workflows, and streaming message deltas. It supports session forking and rollback for iterative drafting.

### [World Info, Characters & Projects](#6.3)
Interfaces for managing the structured data of a story. This includes the three-panel layout for World Book entries and character profile management, including image uploads and token counting for LLM context windows.

### [Settings UI](#6.4)
A centralized dialog for application configuration, covering LLM provider credentials, model assignments for specific tasks, and agent tool permissions.

### [Dashboard & Analytics](#6.5)
Visualizes author productivity and LLM costs. Uses `@nivo` for calendar heatmaps of writing activity and line charts for token consumption over time.

### [Prompt Chains & Skills](#6.6)
An editor for advanced users to define custom AI workflows (Prompt Chains) and reusable capabilities (Skills) that can be injected into agent contexts.

---

