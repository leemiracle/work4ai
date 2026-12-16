<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 9 Web Dashboard · fetched 2026-11-16 -->

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/package.json](ui/package.json)
- [ui/src/api/hooks/index.ts](ui/src/api/hooks/index.ts)
- [ui/src/api/hooks/use-tasks.ts](ui/src/api/hooks/use-tasks.ts)
- [ui/src/app/providers.tsx](ui/src/app/providers.tsx)
- [ui/src/app/router.tsx](ui/src/app/router.tsx)
- [ui/src/components/layout/app-sidebar.tsx](ui/src/components/layout/app-sidebar.tsx)
- [ui/src/components/layout/breadcrumbs.tsx](ui/src/components/layout/breadcrumbs.tsx)
- [ui/src/components/shared/command-menu.tsx](ui/src/components/shared/command-menu.tsx)
- [ui/src/components/shared/tasks-table.tsx](ui/src/components/shared/tasks-table.tsx)
- [ui/src/pages/tasks/[id]/page.tsx](ui/src/pages/tasks/[id]/page.tsx)
- [ui/src/pages/tasks/page.tsx](ui/src/pages/tasks/page.tsx)
- [ui/src/vite-env.d.ts](ui/src/vite-env.d.ts)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



The Web Dashboard is a React-based user interface for monitoring and managing the agent swarm. It provides real-time visibility into agent status, task execution, session logs, and cost metrics through a responsive single-page application built with Vite and Tailwind CSS. The UI connects to the HTTP API layer (see [HTTP API Layer](#2.3)) using a centralized API client and React Query for efficient data fetching and state management.

For information about the underlying API endpoints that the dashboard consumes, see [REST API Endpoints](#13.1). For details about the task execution system being monitored, see [Task Execution Flow](#4.3). For cost tracking implementation, see [Cost Tracking](#8.2).

---

## Architecture Overview

The dashboard follows a modern React architecture using Vite as the build tool [ui/vite.config.ts:14-15](). It utilizes a provider-based component hierarchy for global state, including theme, configuration, and identity management [ui/src/app/providers.tsx:51-63]().

**UI Entity and Data Flow Mapping**

```mermaid
graph TB
    subgraph "Frontend (Natural Language Space)"
        Sidebar["App Sidebar<br/>(app-sidebar.tsx)"]
        CmdMenu["Command Menu<br/>(command-menu.tsx)"]
        TaskView["Task Table/Detail<br/>(tasks-table.tsx)"]
    end

    subgraph "Code Entity Space (React/Vite)"
        Router["BrowserRouter<br/>(ui/src/app/router.tsx)"]
        QueryClient["QueryClient<br/>(ui/src/app/providers.tsx:12-21)"]
        ApiClient["ApiClient Class<br/>(ui/src/api/client.ts)"]
    end

    subgraph "Data Hooks (React Query)"
        useTasks["useTasks()<br/>(ui/src/api/hooks/use-tasks.ts:20-26)"]
        useAgents["useAgents()<br/>(ui/src/api/hooks/use-agents.ts)"]
        useCosts["useSessionCosts()<br/>(ui/src/api/hooks/use-costs.ts)"]
    end

    Sidebar --> Router
    CmdMenu --> useTasks
    CmdMenu --> useAgents
    TaskView --> useTasks
    useTasks --> ApiClient
    useAgents --> ApiClient
    ApiClient --> Backend["Backend API<br/>(3013/api)"]
```

Sources: [ui/src/app/providers.tsx:12-63](), [ui/src/app/router.tsx:88-140](), [ui/src/api/hooks/use-tasks.ts:1-26](), [ui/vite.config.ts:23-41]()

For details on routing, sidebar navigation, and global providers, see [UI Architecture](#9.1).

---

## Task and Session Visualization

The dashboard provides deep visibility into the lifecycle of tasks, from assignment to completion. It features a high-density `TasksTable` using `ag-grid` for filtering and sorting [ui/src/components/shared/tasks-table.tsx:13-15]() and a detailed `TaskDetailPage` for inspecting specific executions [ui/src/pages/tasks/[id]/page.tsx:14-15]().

### Task Management Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `TasksTable` | [ui/src/components/shared/tasks-table.tsx:13]() | Interactive grid for browsing all tasks with column toggling. |
| `SessionLogViewer` | [ui/src/components/shared/session-log-viewer.tsx]() | Real-time terminal-style log viewer for agent execution. |
| `CreateTaskDialog` | [ui/src/pages/tasks/page.tsx:64-77]() | Form for creating and assigning tasks to specific agents. |
| `LogTimeline` | [ui/src/pages/tasks/[id]/page.tsx:162-187]() | Visual timeline of task status changes and progress updates. |

**Task Visualization Logic**

```mermaid
graph LR
    TaskData["AgentTask Object<br/>(ui/src/api/types.ts)"]
    
    subgraph "Visual Renderers"
        StatusBadge["StatusBadge<br/>(status-badge.tsx)"]
        SourcePill["SourcePill<br/>(tasks-table.tsx:129-138)"]
        ModelCell["ModelCell<br/>(tasks-table.tsx:198-221)"]
    end

    TaskData --> StatusBadge
    TaskData --> SourcePill
    TaskData --> ModelCell

    StatusBadge --> UI["Dashboard UI"]
    SourcePill --> UI
    ModelCell --> UI
```

Sources: [ui/src/components/shared/tasks-table.tsx:1-221](), [ui/src/pages/tasks/[id]/page.tsx:1-207](), [ui/src/pages/tasks/page.tsx:64-132]()

For details on real-time log viewing and the task detail layout, see [Task Visualization](#9.2).

---

## Data Management Layer

The dashboard uses a sophisticated data management layer centered around `@tanstack/react-query`. This layer handles caching, background refetching, and optimistic updates to ensure the UI remains responsive and synchronized with the backend state.

### Key Data Patterns
- **Automatic Refetching**: Tasks and logs are refetched at intervals (e.g., 5s or 10s) to reflect progress [ui/src/api/hooks/use-tasks.ts:47-56]().
- **Optimistic Updates**: When creating or updating tasks, the UI updates immediately before the server responds to reduce perceived latency [ui/src/api/hooks/use-tasks.ts:188-210]().
- **Cache Persistence**: Query data is persisted to `localStorage` to allow for fast subsequent loads [ui/src/app/providers.tsx:23-29]().

### API Integration
The `ApiClient` acts as the single source of truth for all network requests, mapping frontend models to backend REST endpoints [ui/src/api/hooks/use-tasks.ts:3-4](). It handles complex filtering for tasks, including search, status, and date-based queries [ui/src/api/hooks/use-tasks.ts:6-18]().

Sources: [ui/src/api/hooks/use-tasks.ts:1-188](), [ui/src/app/providers.tsx:12-79](), [ui/vite.config.ts:23-41]()

For details on the API client, custom hooks, and cache management, see [Data Management Layer](#9.3).

---

