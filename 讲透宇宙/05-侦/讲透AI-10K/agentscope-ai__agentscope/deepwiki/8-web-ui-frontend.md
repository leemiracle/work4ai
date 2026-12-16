<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 8 Web UI Frontend · fetched 2026-11-19 -->

# Web UI Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/package.json](examples/web_ui/frontend/package.json)
- [examples/web_ui/frontend/src/components/panel/McpPanel.tsx](examples/web_ui/frontend/src/components/panel/McpPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelDock.tsx](examples/web_ui/frontend/src/components/panel/PanelDock.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx](examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx)
- [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx](examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx](examples/web_ui/frontend/src/components/panel/SkillPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx](examples/web_ui/frontend/src/components/panel/TaskPanel.tsx)
- [examples/web_ui/frontend/src/components/ui/resizable.tsx](examples/web_ui/frontend/src/components/ui/resizable.tsx)
- [examples/web_ui/frontend/src/components/ui/toggle.tsx](examples/web_ui/frontend/src/components/ui/toggle.tsx)
- [examples/web_ui/pnpm-lock.yaml](examples/web_ui/pnpm-lock.yaml)

</details>



The AgentScope Web UI is a React-based single-page application (SPA) built with TypeScript and Vite. It serves as the primary human-interactive layer for the Agent Service, providing a visual environment for multi-agent chat, workspace management, and resource configuration (credentials, knowledge bases, MCP servers, and skills) [examples/web_ui/frontend/package.json:1-74]().

As a parent page, this section provides a high-level overview of the application structure, routing, styling, internationalization, and entity mapping. For detailed technical specifications, refer to the child pages:
- **Chat Interface**: For details, see [Chat Interface](#8.1).
- **Management Pages & Panels**: For details, see [Management Pages & Panels](#8.2).
- **Frontend API Client**: For details, see [Frontend API Client](#8.3).

---

## Application Structure & Routing

The frontend is structured as a client-side routed application using `react-router-dom` [examples/web_ui/frontend/package.json:45](). It utilizes a layout-driven architecture where the `AppLayout` component provides a persistent navigation sidebar via `AppSidebar`, while page-specific content is rendered within an `Outlet`.

Diagram: Application Routing to Code Entities
```mermaid
graph TD
    App["App.tsx"] --> QueryClientProvider["QueryClientProvider"]
    QueryClientProvider --> OnbordaProvider["OnbordaProvider"]
    OnbordaProvider --> UploadProvider["UploadProvider"]
    UploadProvider --> RouterProvider["RouterProvider"]

    RouterProvider --> AppLayout["AppLayout.tsx"]
    AppLayout --> AppSidebar["AppSidebar.tsx"]
    AppLayout --> Outlet["Outlet"]
    
    Outlet --> ChatPage["ChatViewport.tsx"]
    Outlet --> ChannelPage["ChannelPage.tsx"]
    Outlet --> KnowledgePage["KnowledgeBasePanel.tsx"]
    Outlet --> MCPHubPage["McpPanel.tsx"]
    Outlet --> SkillHubPage["SkillPanel.tsx"]
    Outlet --> CredentialPage["CreateCredentialDialog.tsx"]

    SetupPage["SetupPage.tsx"]
```

Sources:
- Package dependencies: [examples/web_ui/frontend/package.json:1-74]()
- Panel dock component layout: [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]()

---

## Setup, Theming, and Localization

### Setup and Health Probing
Before the application is accessible, the setup route checks browser storage for server configuration to determine if setup is complete. It uses health APIs to probe the backend and verify service compatibility. The setup components handle this initial configuration and render when initial parameters are missing.

### Styling and Theming
The project uses Tailwind CSS integrated with `shadcn/ui` component primitives, supported by structural layout components such as `PanelDock` [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]() and resizable primitives [examples/web_ui/frontend/src/components/ui/resizable.tsx:5-40](). It supports both light and dark modes via CSS custom properties. Theme initialization occurs prior to the first paint to prevent flashes.

### Internationalization (i18n)
The UI supports multi-language execution through JSON locale files, managing localized labels for navigation, tool names, error handlers, and conversational prompts [examples/web_ui/frontend/package.json:29-30](). The translation hooks provide access to these localized strings across all view components.

Sources:
- Panel dock component: [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]()
- Resizable primitives: [examples/web_ui/frontend/src/components/ui/resizable.tsx:5-40]()

---

## Error Handling

The frontend implements route-level error boundaries to catch errors that occur within a route's element and display user-friendly messages with options to retry or navigate home, preventing the entire application from crashing. Error details are extracted using formatting helpers while full error tracing is logged to the console for developers.

Sources:
- Package configuration: [examples/web_ui/frontend/package.json:1-74]()

---

## Entity Mapping: Frontend to Backend

The frontend communicates with the FastAPI backend through a typed TypeScript API client layer that mirrors server-side Pydantic models. Specific docked panels (such as `McpPanel`, `SkillPanel`, `PermissionPanel`, and `TaskPanel`) consume data structures defined across the client boundary [examples/web_ui/frontend/src/components/panel/McpPanel.tsx:197-209](), [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx:65-72](), [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx:154-162](), [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx:86-98]().

Diagram: Frontend Components to Backend API Service Mapping
```mermaid
graph LR
    subgraph "UI Component Space"
        ChatViewport["ChatViewport.tsx"]
        McpPanel["McpPanel.tsx"]
        SkillPanel["SkillPanel.tsx"]
        PermissionPanel["PermissionPanel.tsx"]
        TaskPanel["TaskPanel.tsx"]
    end

    subgraph "API Client Space"
        apiClient["APIClient"]
    end

    subgraph "Backend Entity & Service Space"
        chatRouter["_router/_chat.py"]
        sessionRouter["_router/_session.py"]
        ChatService["_service/_chat.py"]
    end

    ChatViewport --> apiClient
    McpPanel --> apiClient
    SkillPanel --> apiClient
    PermissionPanel --> apiClient
    TaskPanel --> apiClient

    apiClient --> chatRouter
    apiClient --> sessionRouter
    chatRouter --> ChatService
```

Sources:
- MCP panel binding: [examples/web_ui/frontend/src/components/panel/McpPanel.tsx:197-209]()
- Skill panel binding: [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx:65-72]()
- Permission panel binding: [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx:154-162]()
- Task panel binding: [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx:86-98]()

---

## Child Section Overview

- **Chat Interface**: Covers message list rendering (`ChatViewport`), message bubbles, tool call visualizations, HITL confirmation components (`ConfirmCard`), and SSE streaming hooks (`useMessages`, `TextInput`). For details, see [Chat Interface](#8.1).
- **Management Pages & Panels**: Covers administrative dialogs, credential management, knowledge bases, MCP and Skill Hub integrations (`PanelDock`, `McpPanel`, `SkillPanel`, `PermissionPanel`, `TaskPanel`), channel configurations, session management, and docking panels. For details, see [Management Pages & Panels](#8.2).
- **Frontend API Client**: Covers base client configuration, generated modules, TypeScript interfaces mirroring server schemas, and request interceptors. For details, see [Frontend API Client](#8.3).

---

