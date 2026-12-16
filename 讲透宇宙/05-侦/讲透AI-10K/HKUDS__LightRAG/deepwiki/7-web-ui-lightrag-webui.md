<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/LightRAG · page 7 Web UI (lightrag_webui) · fetched 2026-11-19 -->

# Web UI (lightrag_webui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lightrag_webui/.env.development](lightrag_webui/.env.development)
- [lightrag_webui/bun.lock](lightrag_webui/bun.lock)
- [lightrag_webui/env.development.smaple](lightrag_webui/env.development.smaple)
- [lightrag_webui/env.local.sample](lightrag_webui/env.local.sample)
- [lightrag_webui/eslint.config.js](lightrag_webui/eslint.config.js)
- [lightrag_webui/package.json](lightrag_webui/package.json)
- [lightrag_webui/src/components/retrieval/ChatMessage.tsx](lightrag_webui/src/components/retrieval/ChatMessage.tsx)
- [lightrag_webui/src/components/ui/Table.tsx](lightrag_webui/src/components/ui/Table.tsx)
- [lightrag_webui/src/index.css](lightrag_webui/src/index.css)
- [lightrag_webui/src/main.tsx](lightrag_webui/src/main.tsx)
- [lightrag_webui/src/vite-env.d.ts](lightrag_webui/src/vite-env.d.ts)
- [lightrag_webui/tailwind.config.js](lightrag_webui/tailwind.config.js)
- [lightrag_webui/vite.config.ts](lightrag_webui/vite.config.ts)

</details>



The `lightrag_webui` package is a modern, responsive React/TypeScript frontend designed to provide a comprehensive graphical interface for managing documents, exploring knowledge graphs, and testing multi-mode retrievals in LightRAG. Architected as a Single Page Application (SPA), it decouples view rendering from global state management and backend communication.

For details on specific features, see the child pages:
- [Document Manager UI](#7.1)
- [Knowledge Graph Viewer](#7.2)
- [Retrieval Testing and Settings UI](#7.3)
- [Workspace Entry, Login, and Storage Migrations](#7.4)

---

## Overview and Tech Stack

The Web UI relies on a robust frontend ecosystem configured for high performance, maintainability, and strict typing:

- **Framework & Language:** React 19 with TypeScript [lightrag_webui/package.json:58-59]() providing a typed component hierarchy.
- **Build Tool:** Vite [lightrag_webui/package.json:114]() handles compilation and asset bundling, incorporating custom plugins for runtime configuration injection and dependency verification [lightrag_webui/vite.config.ts:27-164]().
- **State Management:** Zustand [lightrag_webui/package.json:81]() manages lightweight global states (authentication, graphs, settings).
- **Graph Rendering:** Sigma.js [lightrag_webui/package.json:75]() and Graphology [lightrag_webui/package.json:47]() deliver performant, WebGL-accelerated interactive graph views.
- **Styling & UI Primitives:** Tailwind CSS v4 [lightrag_webui/package.json:110]() combined with Radix UI primitives [lightrag_webui/package.json:20-30]() for accessible design systems.
- **Internationalization:** i18next [lightrag_webui/package.json:53]() and `react-i18next` [lightrag_webui/package.json:62]() provide multi-language localization support.

Diagram: Build Configuration and Application Startup Flow bridging system startup concepts to code elements (`vite.config.ts`, `lightragRuntimeConfigPlugin`, `runSettingsStorageSplit`, `AppRouter`).

```mermaid
graph TD
  subgraph "Code Entity Space: Build & Runtime Config"
    VC["vite.config.ts"] --> RC["lightragRuntimeConfigPlugin"]
    RC --> HC["window.__LIGHTRAG_CONFIG__"]
  end

  subgraph "Code Entity Space: Application Startup"
    MT["src/main.tsx"] --> SM["runSettingsStorageSplit"]
    MT --> AR["AppRouter.tsx"]
  end

  subgraph "Code Entity Space: Global State Stores"
    US["useAuthStore"]
    GS["useGraphStore"]
    SS["useSettingsStore"]
  end

  HC -.-> AR
  AR -.-> US
  AR -.-> GS
  AR -.-> SS
```
*Sources:* [lightrag_webui/package.json:47-114](), [lightrag_webui/src/main.tsx:1-4](), [lightrag_webui/vite.config.ts:27-43]()

---

## Communication and Runtime Configuration

The frontend communicates with the FastAPI backend via Axios-based REST calls [lightrag_webui/package.json:43](). To support multi-site reverse proxies and custom path prefixes without requiring per-site builds, the application resolves its routing endpoints dynamically at runtime.

- **Runtime Configuration Injection:** In development mode, the Vite plugin `lightragRuntimeConfigPlugin` injects `window.__LIGHTRAG_CONFIG__` into `index.html` [lightrag_webui/vite.config.ts:27-43](). This mirrors the FastAPI backend's production request-time injection mechanism.
- **Migration Startup:** The application evaluates settings storage migrations (`runSettingsStorageSplit`) synchronously before any store module is parsed [lightrag_webui/src/main.tsx:1-4]().

Diagram: API Request and Authentication Pipeline mapping client actions to backend communication routes and runtime configuration stores.

```mermaid
sequenceDiagram
    participant Browser as "Browser Client"
    participant VitePlugin as "lightragRuntimeConfigPlugin"
    participant Server as "FastAPI Backend"
    participant SPA as "AppRouter / Axios"

    Browser->>VitePlugin: GET /index.html (Dev)
    VitePlugin-->>Browser: Injects window.__LIGHTRAG_CONFIG__
    
    Browser->>Server: GET /api/v1/auth-status
    Server-->>Browser: JSON Session Status
    
    SPA->>Server: POST /query [JWT / API-Key Header]
    Server-->>SPA: Stream Response
```
*Sources:* [lightrag_webui/vite.config.ts:27-43](), [lightrag_webui/src/main.tsx:1-4]()

---

## Sub-Topics and Child Pages

### 7.1 Document Manager UI
Handles the document ingestion lifecycle, tracking status, batch uploads, error recovery, and polling queues using `DocumentManager`.
- For details, see [Document Manager UI](#7.1).

### 7.2 Knowledge Graph Viewer
Renders interactive graph structures using Sigma.js and Graphology (`GraphViewer`, `useLightragGraph`), providing sub-graph search, spatial layouts, and node property inspection.
- For details, see [Knowledge Graph Viewer](#7.2).

### 7.3 Retrieval Testing and Settings UI
Powers query execution across query modes with real-time streaming responses, Markdown/KaTeX/Mermaid rendering via `ChatMessage`, and user preference management (`RetrievalView`, `QuerySettings`).
- For details, see [Retrieval Testing and Settings UI](#7.3).

### 7.4 Workspace Entry, Login, and Storage Migrations
Manages workspace initialization, credential verification, identity checks, and `localStorage` schema migrations for split settings (`runSettingsStorageSplit`).
- For details, see [Workspace Entry, Login, and Storage Migrations](#7.4).

---

