<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 5 Dashboard (Frontend) · fetched 2026-11-19 -->

# Dashboard (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/.npmrc](dashboard/.npmrc)
- [dashboard/index.html](dashboard/index.html)
- [dashboard/package-lock.json](dashboard/package-lock.json)
- [dashboard/package.json](dashboard/package.json)
- [dashboard/src/App.tsx](dashboard/src/App.tsx)
- [dashboard/src/browserCompatibility.test.ts](dashboard/src/browserCompatibility.test.ts)
- [dashboard/src/components/ErrorBoundary/index.test.tsx](dashboard/src/components/ErrorBoundary/index.test.tsx)
- [dashboard/src/components/ErrorBoundary/index.tsx](dashboard/src/components/ErrorBoundary/index.tsx)
- [dashboard/src/components/PwaUpdatePrompt/index.tsx](dashboard/src/components/PwaUpdatePrompt/index.tsx)
- [dashboard/src/hooks/useKeyboardOffset.ts](dashboard/src/hooks/useKeyboardOffset.ts)
- [dashboard/src/main.tsx](dashboard/src/main.tsx)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx)
- [dashboard/src/pages/Agent/Personalization/index.tsx](dashboard/src/pages/Agent/Personalization/index.tsx)
- [dashboard/src/pages/Agent/Tools/ToolsPanel.tsx](dashboard/src/pages/Agent/Tools/ToolsPanel.tsx)
- [dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx](dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx)
- [dashboard/src/pwa.ts](dashboard/src/pwa.ts)
- [dashboard/src/routes/controlAdminPath.test.ts](dashboard/src/routes/controlAdminPath.test.ts)
- [dashboard/src/routes/index.tsx](dashboard/src/routes/index.tsx)
- [dashboard/src/routes/prefetch.ts](dashboard/src/routes/prefetch.ts)
- [dashboard/src/sw-register.test.ts](dashboard/src/sw-register.test.ts)
- [dashboard/src/sw-register.ts](dashboard/src/sw-register.ts)
- [dashboard/src/utils/copyText.test.ts](dashboard/src/utils/copyText.test.ts)
- [dashboard/src/utils/copyText.ts](dashboard/src/utils/copyText.ts)
- [dashboard/src/utils/permissions.ts](dashboard/src/utils/permissions.ts)
- [dashboard/src/utils/reloadOnStaleChunk.test.ts](dashboard/src/utils/reloadOnStaleChunk.test.ts)
- [dashboard/src/utils/reloadOnStaleChunk.ts](dashboard/src/utils/reloadOnStaleChunk.ts)
- [dashboard/vite.config.ts](dashboard/vite.config.ts)
- [docs/agent-backend-file-io.md](docs/agent-backend-file-io.md)
- [src/octop/api/routers/agent_tools.py](src/octop/api/routers/agent_tools.py)
- [src/octop/api/routers/mobile/shell_ws.py](src/octop/api/routers/mobile/shell_ws.py)
- [src/octop/infra/connectors/gateway/cli_install.py](src/octop/infra/connectors/gateway/cli_install.py)
- [src/octop/infra/users/permissions.py](src/octop/infra/users/permissions.py)
- [tests/integration/test_bwrap_jail.py](tests/integration/test_bwrap_jail.py)
- [tests/integration/test_dashboard_serve.py](tests/integration/test_dashboard_serve.py)
- [tests/unit/api/test_dashboard_cache.py](tests/unit/api/test_dashboard_cache.py)
- [tests/unit/connectors/test_cli_install.py](tests/unit/connectors/test_cli_install.py)
- [tests/unit/users/test_permissions.py](tests/unit/users/test_permissions.py)

</details>



The Octop Dashboard is a modern, single-page application (SPA) built with **React**, **TypeScript**, and **Vite**. It serves as the primary human-interface for managing multi-user agents, monitoring remote environments, and interacting with specialized experts. The frontend is designed to be lightweight yet feature-rich, leveraging **Ant Design** for UI components and **Lucide React** for iconography.

This page provides a high-level overview of the frontend architecture, build strategy, routing, and links to its child pages for granular details.

---

## Architecture & Build Strategy

The dashboard is served by the FastAPI backend from the `src/octop/dashboard` directory [src/octop/api/app.py:50-54](). It uses a sophisticated build chunking strategy to optimize loading times and prevent memory exhaustion on small host machines during compilation.

### Build Configuration
The `vite.config.ts` defines several manual chunks to separate core framework code from heavy third-party libraries:
*   `vendor-react`: React core and router [dashboard/vite.config.ts:106-108]().
*   `vendor-antd`: Ant Design and related `rc-` components [dashboard/vite.config.ts:110-114]().
*   `vendor-markdown`: Markdown rendering engine (`react-markdown`, `katex`, etc.) [dashboard/vite.config.ts:128-134]().
*   `vendor-xterm`: Terminal emulation for AI+ PTY sessions [dashboard/vite.config.ts:115]().

### PWA & Offline Support
Octop is configured as a **Progressive Web App (PWA)** using `vite-plugin-pwa`. It supports auto-updates via explicit prompts, asset precaching, and runtime caching. The frontend includes a robust mechanism to detect and recover from stale chunk load errors after deployments. The `tryReloadOnStaleChunk` function [dashboard/src/utils/reloadOnStaleChunk.ts:66-87]() attempts a one-shot soft reload, clearing the service worker and cache storage to ensure the latest assets are fetched.

Sources: [dashboard/vite.config.ts:91-152](), [dashboard/src/utils/reloadOnStaleChunk.ts:1-142](), [dashboard/src/sw-register.ts:1-139]().

---

## Routing and Layout

The application uses `react-router-dom` for client-side navigation (`dashboard/src/App.tsx:13-153]`). The layout adapts dynamically based on user roles and permissions defined in `permissions.ts` [dashboard/src/utils/permissions.ts:80-120]().

### Navigation Groups
The sidebar organizes features into logical groups:

| Group | Key Features |
| :--- | :--- |
| **Common** | Chat, Experts, Tasks, Token Usage |
| **Settings** | Personalization, Channels, Connectors, Skill Packages, Knowledge Bases |
| **Control** | Workbench, Remote Desktop, ACP |
| **Admin** | User Management, Providers, Cron Jobs, Audit Logs, System Settings, Backup & Restore |

### Component Hierarchy & Entity Mapping

The following diagram bridges natural language concepts of the dashboard shell to underlying code entities.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main Dashboard Shell"]
        B["Navigation Sidebar"]
        C["Role-based Access Control"]
        D["Theme & Appearance"]
    end

    subgraph "Code Entity Space"
        A --> MainLayout["MainLayout.tsx"]
        MainLayout --> SidebarComp["Sidebar.tsx"]
        SidebarComp --> navAllowed["navAllowed()"]
        navAllowed --> PermissionHolder["PermissionHolder"]
        B --> RouteConfigs["routeConfigs / routes/index.tsx"]
        C --> PathPermissions["pathPermissionKeys()"]
        D --> ThemeProvider["ThemeProvider.tsx"]
        ThemeProvider --> AppearanceStorage["appearanceStorage.ts"]
        ThemeProvider --> ThemePalettes["themePalettes.ts"]
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```

Sources: [dashboard/src/routes/index.tsx:1-187](), [dashboard/src/utils/permissions.ts:1-120](), [dashboard/src/App.tsx:1-158]().

---

## Sub-Topic Overviews (Child Pages)

This section introduces the major functional domains of the Octop dashboard, each detailed in its respective child page.

### 5.0. Shell, Theming & Layout
Covers the core container structure (`MainLayout`, `Sidebar`, `Header`, `AvatarDropdown`), theme palettes and CSS variables, appearance persistence, PWA installation and update prompts, and the global error boundary.
*For details, see [Shell, Theming & Layout](#5.0).*

### 5.1. Chat Interface
Explores the chat workspace, message lists, message bubbles, assistant turn splitting, process summaries, thinking collapse, input actions, mention/slash command routing, auto-scrolling, and dock panels.
*For details, see [Chat Interface](#5.1).*

### 5.2. Agent Management UI
Details the experts catalog (My Experts, Library, Market), agent creation/editing drawers (`EditAgentDrawer`, `CreateFromExpertDrawer`), backend fields, root directory selections, and tool personalization panels.
*For details, see [Agent Management UI](#5.2).*

### 5.3. Control Center
Examines operational control-plane views including Cron Jobs, IM Channels, Subagents, Token Usage, Terminal AI+, update settings, and advanced search/voice configuration panels.
*For details, see [Control Center](#5.3).*

### 5.4. Remote Environments
Covers specialized infrastructure panels such as Browser AI+ (CDP/Playwright remote browser control), Remote Desktop (VNC/XFCE streaming), and Remote Android device views.
*For details, see [Remote Environments](#5.4).*

---

## Frontend-Backend Integration

The frontend communicates with the FastAPI backend via REST endpoints, WebSockets for streaming chat tokens [src/octop/api/openapi_meta.py:37-43](), and Server-Sent Events (SSE) for long-running workflows.

**Frontend-Backend Bridge**
```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant F as "React SPA (Vite)"
    participant G as "FastAPI Gateway"
    participant S as "OctopServer Services"

    U->>F: Navigates to /chat
    F->>G: GET /api/agents (JWT Auth)
    G->>S: AgentManager.list_agents()
    S-->>G: List of Agents
    G-->>F: JSON Response
    F->>G: WS /api/agents/{id}/chat/ws
    G->>S: Start Harness Stream
    S-->>F: HarnessChunk (Type: "thought")
    S-->>F: HarnessChunk (Type: "text")
```

Sources: [src/octop/api/app.py:141-185](), [src/octop/api/openapi_meta.py:12-45]().

---

