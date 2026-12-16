<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 9 Web Console · fetched 2026-11-16 -->

# Web Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/bff/app/routes/snapshots.py](console/bff/app/routes/snapshots.py)
- [console/bff/app/shell.py](console/bff/app/shell.py)
- [console/bff/tests/test_shell.py](console/bff/tests/test_shell.py)
- [console/web/src/App.tsx](console/web/src/App.tsx)
- [console/web/src/components/SandboxColoredLogViewer.css](console/web/src/components/SandboxColoredLogViewer.css)
- [console/web/src/components/SandboxColoredLogViewer.tsx](console/web/src/components/SandboxColoredLogViewer.tsx)
- [console/web/src/components/SandboxLogPanel.tsx](console/web/src/components/SandboxLogPanel.tsx)
- [console/web/src/components/SemanticTags.tsx](console/web/src/components/SemanticTags.tsx)
- [console/web/src/components/ShellLink.tsx](console/web/src/components/ShellLink.tsx)
- [console/web/src/layout/AppLayout.tsx](console/web/src/layout/AppLayout.tsx)
- [console/web/src/pages/AdminSandboxesPage.tsx](console/web/src/pages/AdminSandboxesPage.tsx)
- [console/web/src/pages/DiagnosticsPage.tsx](console/web/src/pages/DiagnosticsPage.tsx)
- [console/web/src/pages/LoginPage.tsx](console/web/src/pages/LoginPage.tsx)
- [console/web/src/pages/SandboxCreatePage.tsx](console/web/src/pages/SandboxCreatePage.tsx)
- [console/web/src/pages/SandboxDetailPage.tsx](console/web/src/pages/SandboxDetailPage.tsx)
- [console/web/src/pages/SandboxListPage.tsx](console/web/src/pages/SandboxListPage.tsx)
- [console/web/src/pages/SandboxShellPage.tsx](console/web/src/pages/SandboxShellPage.tsx)
- [console/web/src/pages/SnapshotsPage.tsx](console/web/src/pages/SnapshotsPage.tsx)
- [console/web/src/utils/enrichLogText.ts](console/web/src/utils/enrichLogText.ts)
- [console/web/src/utils/ptyFrames.ts](console/web/src/utils/ptyFrames.ts)
- [console/web/src/utils/semanticTheme.ts](console/web/src/utils/semanticTheme.ts)

</details>



The `console/` subproject provides a web-based management interface for operating sandboxes, viewing diagnostics, managing snapshots, and administering tenants across OpenSandbox deployments [console/web/src/App.tsx:54-74](). It consists of a React single-page application (`console/web/`) and a FastAPI backend-for-frontend (`console/bff/`) [console/web/src/App.tsx:15-34]().

This page serves as a high-level overview of the Web Console architecture and core subsystems. For detailed technical specs, refer to the child pages:
- [Console Frontend (React)](#9.1) — The console/web React app: App/AppLayout routing, SandboxDetailPage, DiagnosticsPage, SnapshotsPage, log viewer components, semantic theming, API client.
- [Console BFF & Deployment](#9.2) — The console/bff FastAPI backend-for-frontend: routes (sandboxes, snapshots, auth), tenant resolution, config/secrets, env example, Kubernetes deployment manifests, console CI workflow.

Sources: [console/web/src/App.tsx:15-74]()

## Architecture Overview

The Web Console operates as a layered client-server system. The React browser client utilizes Ant Design components and `react-router-dom` to render views [console/web/src/App.tsx:15-30](). It issues asynchronous HTTP requests via client modules in `console/web/src/api/client.ts`.

The FastAPI backend-for-frontend (BFF) authenticates users, resolves tenancy via configuration, and proxies calls down to core lifecycle APIs [console/bff/app/shell.py:47-70](). Admin routes handle cross-tenant aggregation and runtime statistics, while tenant routes isolate operations to specific namespaces and credentials.

Diagram: Web Console System Architecture
```mermaid
graph TD
    User["BrowserUser"] -->|"HTTP/S"| ReactApp["ReactApp (console/web/src/App.tsx)"]
    ReactApp -->|"API Client"| ApiClient["WebApiClient (console/web/src/api/client.ts)"]
    ApiClient -->|"REST /api/*"| FastAPI_BFF["FastAPI_BFF (console/bff/app/shell.py)"]
    
    subgraph FastAPI BFF Layer
        FastAPI_BFF --> ShellRouter["shell.py proxy"]
        FastAPI_BFF --> LifecycleClient["LifecycleClient (console/bff/app/lifecycle.py)"]
    end

    LifecycleClient -->|"Lifecycle API"| OpenSandboxServer["OpenSandbox Server Core"]

    subgraph React Frontend Layer
        ReactApp --> AppLayout["AppLayout (console/web/src/layout/AppLayout.tsx)"]
        AppLayout --> SandboxDetailPage["SandboxDetailPage (console/web/src/pages/SandboxDetailPage.tsx)"]
        AppLayout --> DiagnosticsPage["DiagnosticsPage (console/web/src/pages/DiagnosticsPage.tsx)"]
    end
```
Sources: [console/web/src/App.tsx:15-30](), [console/bff/app/shell.py:47-70](), [console/web/src/layout/AppLayout.tsx:40-73]()

## Frontend-to-Backend Operations Mapping

To bridge natural user workflows to codebase entities, the console maps UI actions to specific client API objects and backend route handlers. For example, administrative sandbox lists leverage `adminApi.sandboxes()` which map to backend administrative route handlers, while PTY terminal sessions bridge browser WebSockets to execd via `connect_execd` and `bridge_pty` [console/bff/app/shell.py:110-188]().

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph LR
    UI_Action["UI Sandbox List View"] --> Client_Method["adminApi.sandboxes() (console/web/src/pages/AdminSandboxesPage.tsx)"]
    Client_Method --> BFF_Route["admin_list_sandboxes() (console/bff/app/routes/admin.py)"]
    BFF_Route --> Runtime_Helper["aggregate_runtime_stats() (console/bff/app/runtime.py)"]
    
    Shell_Action["UI Terminal Shell"] --> Shell_Client["SandboxShellPage (console/web/src/pages/SandboxShellPage.tsx)"]
    Shell_Client --> Shell_BFF["bridge_pty() (console/bff/app/shell.py)"]
    Shell_BFF --> Execd_Socket["connect_execd() (console/bff/app/shell.py)"]
```
Sources: [console/bff/app/shell.py:110-188](), [console/web/src/pages/AdminSandboxesPage.tsx:29-63](), [console/web/src/pages/SandboxShellPage.tsx:42-145]()

## Console Frontend (React)

The frontend application (`console/web/`) is structured around modular React components and pages wrapped by `AuthProvider` and `ConfigProvider` [console/web/src/App.tsx:61-66](). The router layout (`AppLayout`) renders global navigation items depending on user roles, supporting administrative views like global sandbox lists, pool controllers, and tenant-scoped workspaces [console/web/src/layout/AppLayout.tsx:40-73]().

Key frontend pages include `SandboxDetailPage` for inspecting instance states and performing lifecycle actions [console/web/src/pages/SandboxDetailPage.tsx:27-66](), `DiagnosticsPage` and `SandboxLogPanel` for log inspection [console/web/src/pages/DiagnosticsPage.tsx:26-102](), [console/web/src/components/SandboxLogPanel.tsx:33-74](), and `SandboxShellPage` for interactive terminal sessions [console/web/src/pages/SandboxShellPage.tsx:42-145](). 

For detailed information on routing, component hierarchies, state management, and semantic tags, see [Console Frontend (React)](#9.1).

Sources: [console/web/src/App.tsx:61-66](), [console/web/src/layout/AppLayout.tsx:40-73](), [console/web/src/pages/SandboxDetailPage.tsx:27-66](), [console/web/src/pages/DiagnosticsPage.tsx:26-102](), [console/web/src/components/SandboxLogPanel.tsx:33-74](), [console/web/src/pages/SandboxShellPage.tsx:42-145]()

## Console BFF & Deployment

The Backend-for-Frontend (BFF) (`console/bff/`) handles secure communication between the browser console and the core control plane. It implements session cookies, tenant configuration loaders, and robust error translation for upstream network timeouts or gateway errors [console/bff/app/shell.py:40-54]().

The BFF exposes specialized routers such as `shell.py` for bridging browser WebSockets to execd PTY sessions [console/bff/app/shell.py:173-188](), along with admin routers capable of paging across multiple tenants to build unified cluster views and aggregate runtime statistics. It also manages proxying and authentication headers for downstream lifecycle requests [console/bff/app/shell.py:95-108]().

For detailed information on BFF routes, tenant configuration schemas (`tenants.toml`), environment variables, and Kubernetes deployment manifests, see [Console BFF & Deployment](#9.2).

Sources: [console/bff/app/shell.py:40-188]()

---

