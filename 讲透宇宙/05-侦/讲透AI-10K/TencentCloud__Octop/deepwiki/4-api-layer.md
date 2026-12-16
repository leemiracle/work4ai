<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 4 API Layer · fetched 2026-11-19 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/index.html](dashboard/index.html)
- [dashboard/src/App.tsx](dashboard/src/App.tsx)
- [dashboard/src/api/modules/backup.ts](dashboard/src/api/modules/backup.ts)
- [dashboard/src/browserCompatibility.test.ts](dashboard/src/browserCompatibility.test.ts)
- [dashboard/src/components/ErrorBoundary/index.test.tsx](dashboard/src/components/ErrorBoundary/index.test.tsx)
- [dashboard/src/components/ErrorBoundary/index.tsx](dashboard/src/components/ErrorBoundary/index.tsx)
- [dashboard/src/components/PwaUpdatePrompt/index.tsx](dashboard/src/components/PwaUpdatePrompt/index.tsx)
- [dashboard/src/context/BackupOperationContext.tsx](dashboard/src/context/BackupOperationContext.tsx)
- [dashboard/src/hooks/useKeyboardOffset.ts](dashboard/src/hooks/useKeyboardOffset.ts)
- [dashboard/src/main.tsx](dashboard/src/main.tsx)
- [dashboard/src/pages/Settings/BackupRestore/index.module.less](dashboard/src/pages/Settings/BackupRestore/index.module.less)
- [dashboard/src/pages/Settings/BackupRestore/index.tsx](dashboard/src/pages/Settings/BackupRestore/index.tsx)
- [dashboard/src/pwa.ts](dashboard/src/pwa.ts)
- [dashboard/src/sw-register.ts](dashboard/src/sw-register.ts)
- [dashboard/src/utils/reloadOnStaleChunk.test.ts](dashboard/src/utils/reloadOnStaleChunk.test.ts)
- [dashboard/src/utils/reloadOnStaleChunk.ts](dashboard/src/utils/reloadOnStaleChunk.ts)
- [dashboard/vite.config.ts](dashboard/vite.config.ts)
- [src/octop/api/app.py](src/octop/api/app.py)
- [src/octop/api/middleware/jwt_auth.py](src/octop/api/middleware/jwt_auth.py)
- [src/octop/api/routers/backup.py](src/octop/api/routers/backup.py)
- [src/octop/cli/commands/backup.py](src/octop/cli/commands/backup.py)
- [src/octop/infra/backup/auto.py](src/octop/infra/backup/auto.py)
- [src/octop/infra/backup/snapshot.py](src/octop/infra/backup/snapshot.py)
- [src/octop/infra/backup/store.py](src/octop/infra/backup/store.py)
- [src/octop/infra/backup/system_archive.py](src/octop/infra/backup/system_archive.py)
- [tests/integration/test_dashboard_serve.py](tests/integration/test_dashboard_serve.py)
- [tests/unit/api/test_backup_restore_rehydrate.py](tests/unit/api/test_backup_restore_rehydrate.py)
- [tests/unit/api/test_dashboard_cache.py](tests/unit/api/test_dashboard_cache.py)
- [tests/unit/backup/test_store.py](tests/unit/backup/test_store.py)

</details>



The API Layer provides a unified interface for the Octop dashboard, mobile clients, and external integrations. Built on **FastAPI**, it serves as the orchestration point for user authentication, agent management, and real-time communication. The application is designed to be self-documenting via OpenAPI and provides a robust middleware pipeline for security and localization.

### Application Factory & Routing
The FastAPI application is instantiated via `build_app()` [src/octop/api/app.py:101-191](). It mounts a comprehensive suite of routers organized by domain, ranging from core `auth` and `chat` to specialized `admin`, `backup`, and `tls` management [src/octop/api/app.py:159-191]().

**Key Architectural Features:**
*   **Router Organization**: Routers are grouped into logical namespaces and registered via `_mount_routers()` [src/octop/api/app.py:72-75]().
*   **OpenAPI & Scalar**: Interactive documentation is served at `/api/docs` using the Scalar UI integration [src/octop/api/app.py:14-15](), with metadata defined in `openapi_meta.py` [src/octop/api/app.py:18]().
*   **Dashboard SPA & Caching**: Serves the pre-bundled React frontend with smart caching rules (`dashboard_cache_control`) and safe asset fallback handling (`_dashboard_fallback`) [src/octop/api/app.py:33-70]().
*   **ACME Challenges**: Built-in support for `/.well-known/acme-challenge/` to facilitate automated TLS certificate issuance [src/octop/api/app.py:150-158]().

#### API Structure Mapping
The following diagram bridges the high-level API domains to their corresponding router implementations.

```mermaid
graph TD
    subgraph "API Entry Point"
        A["app.py::build_app"] --> B["Middleware Pipeline"]
        B --> C["_mount_routers"]
    end

    subgraph "Router Modules"
        C --> D["auth.router"]
        C --> E["agents.router"]
        C --> F["chat.router"]
        C --> G["admin.router"]
        C --> H["backup.router"]
        C --> I["cron.router"]
        C --> J["providers.router"]
        C --> K["users.router"]
        C --> L["acp.router"]
    end
```
Sources: [src/octop/api/app.py:72-191]()

---

### Authentication & Middleware
Octop implements a multi-stage middleware pipeline to secure the application before requests reach the business logic.

*   **JWT Authentication**: Implements a sliding window renewal mechanism. If a token is nearing expiry, a fresh one is issued in the `X-Octop-Access-Token` response header [src/octop/api/middleware/jwt_auth.py]() (see [Authentication & Middleware](#4.1)).
*   **Setup Lockdown**: Restricts access to the full API until the initial setup wizard (admin creation and LLM provider config) is completed [src/octop/api/app.py:138]().
*   **CORS Configuration**: Configured via `CORSMiddleware` to allow specified origins, credentials, methods, and exposed headers [src/octop/api/app.py:120-130]().
*   **Error Handling**: Exception handlers catch `OctopError` and unhandled exceptions, translating them into localized error envelopes based on the `Accept-Language` header [src/octop/api/app.py:77-99]().

For details, see [Authentication & Middleware](#4.1).

Sources: [src/octop/api/app.py:77-139](), [src/octop/api/middleware/jwt_auth.py]()

---

### Chat API & WebSocket Streaming
The chat system supports low-latency interactions via WebSockets and long-running process resumption via Server-Sent Events (SSE).

*   **WebSocket (`/chat/ws`)**: The primary interface for real-time agent turns, streaming reasoning, tool execution, and final output using the `HarnessChunk` protocol [src/octop/api/app.py:173]() (see [Chat API & WebSocket Streaming](#4.2)).
*   **HITL Resume**: Uses SSE to resume agent execution after Human-In-The-Loop interruptions [src/octop/api/app.py:173]().

For details, see [Chat API & WebSocket Streaming](#4.2).

Sources: [src/octop/api/app.py:173]()

---

### Admin & Settings APIs
The Admin APIs provide high-privilege operations for server maintenance, configuration updates, and system orchestration.

| Category | Description |
| :--- | :--- |
| **Providers** | Hot-reloading LLM and Voice provider configurations [src/octop/api/app.py:179]() |
| **Users** | Management of user accounts, roles, and login lockouts [src/octop/api/app.py:178]() |
| **Backup & Restore** | Creating and restoring full system backups (database, workspaces, config), automatic backup scheduling, and retention policies [src/octop/api/app.py:169](), [src/octop/api/routers/backup.py:50-69]() |
| **Cron Jobs** | Scheduling and managing automated cron tasks [src/octop/api/app.py:175]() |
| **Observability** | Tracing and audit log APIs [src/octop/api/app.py:178]() |
| **Storage & Envs** | Managing storage backends, workspace files, and environment variables [src/octop/api/app.py:177]() |

For details, see [Admin & Settings APIs](#4.3).

Sources: [src/octop/api/app.py:169-179](), [src/octop/api/routers/backup.py:50-69]()

---

### ACP (Agent Client Protocol)
The ACP integration provides bidirectional connectivity, allowing Octop agents to be exposed to external IDEs and terminals, while also delegating to external ACP agents through dedicated routing and configuration handlers [src/octop/api/app.py:160]().

For details, see [ACP (Agent Client Protocol)](#4.4).

Sources: [src/octop/api/app.py:160]()

---

### Request Lifecycle
The following sequence diagram illustrates how a request flows from the Dashboard to the Agent system through the API Layer.

```mermaid
sequenceDiagram
    participant UI as "Dashboard (SPA)"
    participant APP as "FastAPI (app.py)"
    participant MW as "JWT/Setup Middleware"
    participant RT as "Router Modules"
    participant SRV as "OctopServer"

    UI->>APP: "Request (with Bearer Token)"
    APP->>MW: "Process Middleware Pipeline"
    MW->>RT: "Route Handler Execution"
    RT->>SRV: "Invoke AgentManager / Services"
    SRV-->>RT: "Result / Stream"
    RT-->>APP: "Response"
    APP-->>UI: "JSON / Stream (with X-Octop-Access-Token)"
```
Sources: [src/octop/api/app.py:101-139]()

---

