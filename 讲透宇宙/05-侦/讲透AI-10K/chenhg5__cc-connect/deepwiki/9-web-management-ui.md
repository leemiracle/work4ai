<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 9 Web Management UI · fetched 2026-11-19 -->

# Web Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cc-connect/web.go](cmd/cc-connect/web.go)
- [core/management.go](core/management.go)
- [web/src/api/client.ts](web/src/api/client.ts)
- [web/src/i18n/locales/en.json](web/src/i18n/locales/en.json)
- [web/src/i18n/locales/es.json](web/src/i18n/locales/es.json)
- [web/src/i18n/locales/ja.json](web/src/i18n/locales/ja.json)
- [web/src/i18n/locales/ko.json](web/src/i18n/locales/ko.json)
- [web/src/i18n/locales/zh-TW.json](web/src/i18n/locales/zh-TW.json)
- [web/src/i18n/locales/zh.json](web/src/i18n/locales/zh.json)
- [web/src/lib/platformMeta.ts](web/src/lib/platformMeta.ts)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/pages/Projects/ProjectDetail.tsx](web/src/pages/Projects/ProjectDetail.tsx)
- [web/src/pages/Projects/ProjectList.tsx](web/src/pages/Projects/ProjectList.tsx)

</details>



The **Web Management UI** is a built-in dashboard and administrative interface for `cc-connect`. It provides a centralized location for monitoring system status, managing multi-project configurations, interacting with agents via a web-based chat (Bridge), and orchestrating scheduled tasks.

The system is composed of two primary layers:
1.  **Management API**: A Go-based REST server integrated into the core engine that handles logic and persistence [core/management.go:35-70]().
2.  **Web Dashboard**: A React-based Single Page Application (SPA) that provides the visual interface [web/src/pages/Projects/ProjectList.tsx]().

### System Overview Diagram

This diagram illustrates the relationship between the Management Server, the React frontend, and the core engine entities.

**Management Architecture Overview**
```mermaid
graph TD
    subgraph "Web Browser (React SPA)"
        UI["Dashboard UI"]
        BridgeUI["Bridge Chat Interface"]
    end

    subgraph "ManagementServer [core/management.go]"
        API["REST API (/api/v1)"]
        Auth["Token Auth Middleware"]
        Static["Static File Server (fs.FS)"]
    end

    subgraph "Core Engine Subsystems"
        Engines["engines map[string]*Engine"]
        Cron["CronScheduler"]
        BridgeSrv["BridgeServer"]
        Heartbeat["HeartbeatScheduler"]
    end

    UI -->|HTTP + Bearer Token| API
    BridgeUI -->|WebSocket| BridgeSrv
    API --> Engines
    API --> Cron
    API --> Heartbeat
    Static --> UI
```
**Sources:** [core/management.go:35-58](), [core/management.go:194-205](), [web/src/api/client.ts:21-25]()

---

## Management API

The `ManagementServer` acts as the administrative backbone of the system. It exposes endpoints for lifecycle management (restart/reload), project CRUD operations, and real-time monitoring.

### Key Responsibilities
*   **Authentication**: Validates requests using a secure token via `Authorization: Bearer <token>` [core/management.go:39](), [web/src/api/client.ts:23]().
*   **Project Management**: Allows adding, removing, and updating project settings like `Language`, `WorkDir`, and `DisabledCommands` via `ProjectSettingsUpdate` [core/management.go:18-31]().
*   **Provider Management**: Handles global LLM provider configuration and linking them to specific projects [core/management.go:135-152](), [web/src/pages/Projects/ProjectDetail.tsx:66-70]().
*   **Onboarding**: Facilitates complex setup flows, such as QR-code based authentication for Feishu and WeChat [core/management.go:52-53](), [web/src/pages/Projects/PlatformSetupQR.tsx]().

For detailed endpoint documentation and request/response schemas, see [Management API](#9.1).

**Sources:** [core/management.go:18-70](), [web/src/api/client.ts:1-25](), [web/src/pages/Projects/ProjectDetail.tsx:80-83]()

---

## Web Dashboard

The Web Dashboard is a modern React application. It can be launched via the CLI using `cc-connect web`, which automatically handles token-based login and browser redirection [cmd/cc-connect/web.go:15-79]().

### UI Modules
The dashboard is organized into several key functional areas:

| Module | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| **Dashboard** | High-level overview of uptime, version, and active platforms [web/src/i18n/locales/en.json:13-22](). | `web/src/i18n/locales/en.json:13` |
| **Projects** | Multi-project management, provider linking, and heartbeat control [web/src/pages/Projects/ProjectDetail.tsx:36-60](). | `web/src/pages/Projects/ProjectList.tsx` |
| **Sessions** | Browser-based session management and history viewing [web/src/i18n/locales/en.json:62-86](). | `web/src/i18n/locales/en.json:62` |
| **Chat (Bridge)** | Direct real-time interaction with agents via WebSocket [web/src/i18n/locales/en.json:150-156](). | `web/src/i18n/locales/en.json:150` |
| **Cron** | Management of scheduled agent tasks and cron expressions [web/src/i18n/locales/en.json:106-131](). | `web/src/i18n/locales/en.json:106` |

### Internationalization (i18n)
The UI supports multiple languages including English (`en`), Chinese (`zh`/`zh-TW`), Japanese (`ja`), Korean (`ko`), and Spanish (`es`) [web/src/i18n/locales/en.json](), [web/src/i18n/locales/ja.json](), [web/src/i18n/locales/ko.json](), [web/src/i18n/locales/es.json]().

### Bridge Chat Interface
The "Bridge" feature allows users to chat with agents directly from the web browser, bypassing external messaging platforms. It utilizes the `BridgeServer` to route messages between the web UI and the underlying `Engine` [core/management.go:50](), [web/src/i18n/locales/en.json:85]().

For a deep dive into UI features and customization, see [Web Dashboard](#9.2).

**Sources:** [web/src/i18n/locales/en.json:2-11](), [web/src/pages/Projects/ProjectDetail.tsx:36-85](), [cmd/cc-connect/web.go:69-71]()

---

## Component Interaction Mapping

This diagram maps high-level UI actions to the internal Go functions and data structures they manipulate.

**UI-to-Code Functional Mapping**
```mermaid
sequenceDiagram
    participant U as Web User (React)
    participant M as ManagementServer (Go)
    participant E as Engine (Go)
    participant C as Config (Disk)

    U->>M: PATCH /api/v1/projects/:name
    Note over M: calls saveProjectSettings()
    M->>C: Persist ProjectSettingsUpdate
    C-->>M: Write Success
    M-->>U: 200 OK (ProjectDetail)

    U->>M: POST /api/v1/reload
    M->>E: Hot-reload via engines map
    E-->>M: Done
    M-->>U: 200 OK

    U->>M: GET /api/v1/cron
    M->>M: Access m.cronScheduler
    M-->>U: List of CronJobs
```
**Sources:** [core/management.go:18-31](), [core/management.go:45-50](), [web/src/pages/Projects/ProjectDetail.tsx:49-60](), [web/src/api/client.ts:52]()

---

