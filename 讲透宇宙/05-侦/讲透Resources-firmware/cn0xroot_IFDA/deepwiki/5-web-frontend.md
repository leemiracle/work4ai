<!-- source: DeepWiki mcp.deepwiki.com · repo cn0xroot/IFDA · page 5 Web Frontend · fetched 2026-11-16 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/web/index.html](service/web/index.html)
- [service/web/login-bg.jpg](service/web/login-bg.jpg)
- [service/web/vendor/alpine.min.js](service/web/vendor/alpine.min.js)

</details>



The IFDA web frontend is a modern, responsive Single-Page Application (SPA) embedded directly within the Go service. It provides a comprehensive interface for managing analysis jobs, triaging vulnerabilities, and visualizing firmware composition. Built with **Alpine.js**, it prioritizes a lightweight footprint while delivering reactive state management and real-time updates.

## UI Architecture & Layout

The frontend is served from `service/web/index.html` [service/web/index.html:1-115]() and utilizes a split-pane design. The interface is divided into a persistent sidebar for job management and a main content area for detailed analysis views.

### Design System & Theming
The UI implements a robust theming engine with seven built-in color palettes (e.g., `midnight`, `ocean`, `nord`, `light`) [service/web/index.html:19-47](). These themes are applied via the `data-theme` attribute on the `<html>` element and persist across sessions using `localStorage` [service/web/index.html:8-13]().

### Navigation Structure
The main content area transitions between several high-level views based on the user's selection:
*   **Dashboard**: High-level summary of the firmware security posture.
*   **Findings**: Paginated, filterable list of detected vulnerabilities and secrets.
*   **Binaries**: Inventory of ELF files with mitigation analysis (NX, Canary, etc.).
*   **Files**: Complete filesystem browser with content previews.
*   **Specialized Audits**: Dedicated views for BusyBox applets, network services, and SBOM components.

## Backend Communication

The frontend interacts with the Go backend through a structured REST API and Server-Sent Events (SSE).

### API Integration
All requests are routed through a central `apiFetch` wrapper. This utility handles:
1.  **Authentication**: Automatically attaches the `Bearer` token from `localStorage` [service/web/index.html:17621-17631]().
2.  **Error Handling**: Intercepts `401 Unauthorized` responses to redirect users to the login screen [service/web/index.html:17628-17630]().
3.  **Pagination**: Manages `offset` and `limit` parameters for large datasets like Findings and Files [service/web/index.html:17645-17655]().

### Real-time Progress Tracking
For active analysis jobs, the frontend establishes an `EventSource` connection to the `/api/jobs/{id}/events` endpoint. This allows the UI to display live progress percentages and current stage names (e.g., "RE", "VULN") without polling [service/web/index.html:17720-17735]().

## Component Relationships

The following diagram illustrates how the frontend components (Alpine.js data objects) map to the backend API endpoints and the underlying Python data models.

### Frontend-to-Backend Mapping
```mermaid
graph TD
    subgraph "Frontend (Alpine.js Space)"
        UI["index.html"]
        JS["appState (Alpine.data)"]
        Triage["triageJob()"]
    end

    subgraph "Backend (Go Service Space)"
        API["service/api.go"]
        SDB["service/reportdb.go (SQLite)"]
        SSE["service/job.go (Events)"]
    end

    subgraph "Data Model (Python Space)"
        REP["ifda/model.py: AnalysisReport"]
        FND["ifda/model.py: Finding"]
    end

    UI -- "user actions" --> JS
    JS -- "GET /api/jobs/{id}/findings" --> API
    JS -- "POST /api/jobs/{id}/triage" --> Triage
    Triage -- "Update TriageState" --> API
    API -- "Query findings table" --> SDB
    SSE -- "@@IFDA@@ events" --> JS
    SDB -- "Maps to" --> REP
    REP -- "Contains" --> FND

    Sources["Sources: service/web/index.html, service/api.go, ifda/model.py"]
```

## Key UX Subsystems

### Syntax Highlighting & Sensitive Keywords
The frontend includes a custom `tokenize` function for the File Previewer. It provides syntax highlighting for common configuration and script formats while simultaneously highlighting "sensitive" keywords (e.g., `password`, `key`, `admin`) defined in a local dictionary [service/web/index.html:17780-17810]().

### Triage Workflow
Triage is a core feature of the UI. Users can change the `TriageState` (e.g., `To Triage`, `False Positive`, `Fixed`) for individual findings. These changes are sent to the `TriageStore` in the backend, where they are persisted based on the finding's unique fingerprint, ensuring they survive subsequent re-scans of the same firmware [service/web/index.html:17680-17700]().

### System Component Interaction
```mermaid
sequenceDiagram
    participant User
    participant Alpine as Alpine.js State
    participant API as Go API (service/api.go)
    participant Worker as Job Worker

    User->>Alpine: Click "Analyze"
    Alpine->>API: POST /api/jobs (Target Path)
    API->>Worker: Subprocess: ifda analyze
    Worker-->>API: @@IFDA@@ Progress Event
    API-->>Alpine: SSE (EventSource)
    Alpine->>User: Update Progress Bar
    Worker-->>API: Analysis Finished (JSON)
    API->>Alpine: status: completed
    Alpine->>API: GET /api/jobs/{id}/summary
    API-->>Alpine: Summary Statistics
    Alpine->>User: Render Dashboard
```
**Sources:** `service/web/index.html:17600-17750`, `service/api.go:100-250`

## Detailed Sub-Pages

For in-depth technical details on specific frontend areas, refer to the following child pages:

*   **[Dashboard & Reporting Views](#5.1)**: Details the implementation of the summary cards, paginated finding lists, binary mitigation chips, and the Compare Mode for diffing firmware versions.
*   **[Analysis Workflow & Frontend Architecture](#5.2)**: Covers the Alpine.js reactive logic, the parallel fetch sequence in `loadReport()`, and the security implementation of the `apiFetch` wrapper.

---
**Sources:**
*   [service/web/index.html:1-115]() (UI Structure and CSS)
*   [service/web/index.html:17621-17655]() (API Fetch and Auth logic)
*   [service/web/index.html:17720-17735]() (SSE Integration)
*   [service/web/index.html:17780-17810]() (Tokenization and Highlighting)

---

