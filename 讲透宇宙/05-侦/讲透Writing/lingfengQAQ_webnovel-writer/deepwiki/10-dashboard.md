<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 10 Dashboard · fetched 2026-11-12 -->

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/archive/architecture/narrative-intelligence-roadmap-2026-06-10.md
- docs/superpowers/plans/2026-06-10-audit-fix-plan.md
- webnovel-writer/dashboard/app.py
- webnovel-writer/dashboard/frontend/dist/index.html
- webnovel-writer/dashboard/frontend/package-lock.json
- webnovel-writer/dashboard/frontend/package.json
- webnovel-writer/dashboard/frontend/src/App.jsx
- webnovel-writer/dashboard/frontend/src/api.js
- webnovel-writer/dashboard/frontend/src/index.css
- webnovel-writer/dashboard/frontend/src/main.jsx
- webnovel-writer/dashboard/frontend/vite.config.js
- webnovel-writer/scripts/backup_manager.py
- webnovel-writer/scripts/tests/test_backup_manager.py
- webnovel-writer/scripts/tests/test_dashboard_security.py

</details>



The Dashboard is a dedicated visualization suite designed to provide authors and developers with a real-time, read-only overview of the webnovel project's state. It surfaces complex data stored in the system's hybrid storage layer (SQLite and JSON) through an interactive web interface, allowing for deep analysis of entity relationships, plot pacing, and narrative "reading power."

The dashboard is launched via the `webnovel-dashboard` skill, which executes a **FastAPI** (migrated from Flask) backend that serves a pre-built **React** frontend [webnovel-writer/dashboard/app.py:2-19]().

## System Architecture

The dashboard operates as a decoupled observer of the project's `.webnovel/` directory. It utilizes a `FileWatcher` to monitor changes [webnovel-writer/dashboard/app.py:28]() and provides a strictly read-only API to ensure the integrity of the project data [webnovel-writer/dashboard/app.py:4]().

### Data Flow and Interaction

The following diagram illustrates how the Dashboard components interact with the core project storage:

**Dashboard Integration Diagram**
```mermaid
graph TD
    subgraph "Core_Project_Storage"
        INDEX_DB[("index.db (SQLite)")]
        STATE_JSON["state.json (Project State)"]
        CHAPTERS["正文/ (Markdown Chapters)"]
    end

    subgraph "Dashboard_Backend_FastAPI"
        APP["dashboard.app (FastAPI)"]
        WATCHER["dashboard.watcher (FileWatcher)"]
        GUARD["dashboard.path_guard (safe_resolve)"]
        
        APP --> GUARD
        WATCHER --> APP
    end

    subgraph "Dashboard_Frontend_React_Vite"
        UI["React SPA (App.jsx)"]
        API_CLIENT["api.js (Fetch/SSE)"]
    end

    %% Interactions
    APP -- "Read-only SQL" --> INDEX_DB
    APP -- "Read-only File Access" --> STATE_JSON
    APP -- "Path Validation" --> CHAPTERS
    
    API_CLIENT -- "GET /api/*" --> APP
    API_CLIENT -- "SSE /api/events" --> APP
    UI -- "User Interaction" --> API_CLIENT
```
Sources: [webnovel-writer/dashboard/app.py:1-40](), [webnovel-writer/dashboard/frontend/src/api.js:74-93]()

## Sub-System Overviews

### Dashboard Backend
The backend is built using **FastAPI** and is designed with a "Strictly Read-Only" philosophy [webnovel-writer/dashboard/app.py:4](). It provides endpoints to query entities, relationships, and chapter metadata directly from `index.db` and `state.json`.

Key responsibilities include:
*   **Path Security**: Using `path_guard.py` to prevent directory traversal attacks when serving project files via `safe_resolve` [webnovel-writer/dashboard/app.py:21]().
*   **Live Updates**: Implementing a `FileWatcher` to notify the frontend of data changes via Server-Sent Events (SSE) at `/api/events` [webnovel-writer/dashboard/app.py:22, 28]().
*   **Health Monitoring**: Integrating with `story_runtime_health.py` to provide system status reports [webnovel-writer/dashboard/app.py:55-58]().
*   **Environment Validation**: Surfacing the status of RAG components (Embedding/Rerank API keys) [webnovel-writer/dashboard/app.py:195-212]().

For details, see [Dashboard Backend](#10.1).

### Dashboard Frontend
The frontend is a **React** application built with **Vite**, served as static assets from the `dashboard/frontend/dist` directory [webnovel-writer/dashboard/app.py:30](). It utilizes **ECharts** for complex data visualizations [webnovel-writer/dashboard/frontend/package.json:12-13]().

Primary visualizations include:
*   **Entity Graph**: A network visualization of characters and their relationships [webnovel-writer/dashboard/frontend/src/api.js:42-44]().
*   **Pacing Radar**: A rhythm display showing the "Strand Weave" (dominant plot threads) across chapters [webnovel-writer/dashboard/frontend/src/App.jsx:18]().
*   **Foreshadowing Tracker**: Monitoring the status of narrative "debts" and hooks [webnovel-writer/dashboard/frontend/src/App.jsx:19]().
*   **System Status**: A diagnostic panel for API keys and vector database health [webnovel-writer/dashboard/frontend/src/App.jsx:21]().

For details, see [Dashboard Frontend](#10.2).

## Key Data Interfaces

The dashboard exposes several critical API routes that bridge the gap between the internal data structures and the user interface.

| Endpoint | Data Source | Purpose |
| :--- | :--- | :--- |
| `/api/project/info` | `state.json` | Project-wide settings and current progress [webnovel-writer/dashboard/app.py:68-80]() |
| `/api/entities` | `index.db` | List of all characters, items, and locations [webnovel-writer/dashboard/frontend/src/api.js:34-36]() |
| `/api/relationships` | `index.db` | Directed graph data for entity interactions [webnovel-writer/dashboard/frontend/src/api.js:42-44]() |
| `/api/env-status` | `DataModulesConfig` | RAG/API readiness (Embed, Rerank, Vector DB) [webnovel-writer/dashboard/app.py:195-212]() |
| `/api/files/read` | Project Root | Safe retrieval of chapter content for the browser view [webnovel-writer/dashboard/app.py:21](). |
| `/api/events` | `FileWatcher` | SSE stream for real-time UI refresh on file changes [webnovel-writer/dashboard/frontend/src/api.js:76]() |

Sources: [webnovel-writer/dashboard/app.py:1-220](), [webnovel-writer/dashboard/frontend/src/api.js:1-94]()

---

