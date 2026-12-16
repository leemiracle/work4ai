<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 7 Web Frontend · fetched 2026-11-19 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web/src/experiments/console/ConsoleApp.tsx](packages/web/src/experiments/console/ConsoleApp.tsx)
- [packages/web/src/experiments/console/README.md](packages/web/src/experiments/console/README.md)
- [packages/web/src/experiments/console/lib/sse.ts](packages/web/src/experiments/console/lib/sse.ts)
- [packages/web/src/experiments/console/routes/SettingsPage.tsx](packages/web/src/experiments/console/routes/SettingsPage.tsx)
- [packages/web/src/experiments/console/skills/github.test.ts](packages/web/src/experiments/console/skills/github.test.ts)
- [packages/web/src/experiments/console/skills/github.ts](packages/web/src/experiments/console/skills/github.ts)
- [packages/web/src/experiments/console/skills/index.ts](packages/web/src/experiments/console/skills/index.ts)
- [packages/web/src/experiments/console/store/cache.test.ts](packages/web/src/experiments/console/store/cache.test.ts)
- [packages/web/src/experiments/console/store/cache.ts](packages/web/src/experiments/console/store/cache.ts)
- [packages/web/src/experiments/console/store/keys.ts](packages/web/src/experiments/console/store/keys.ts)

</details>



## Purpose and Scope

The Web Frontend (`@archon/web`) is a modern React application built with Vite that provides a visual interface for interacting with the Archon workflow engine. It serves as the primary "Mission Control" for managing AI agents, monitoring workflow executions, and visually authoring new automation DAGs [packages/web/src/experiments/console/README.md:1-17]().

The application is structured around a central navigation layout providing access to the Chat interface, Execution Dashboard, Workflow Library, and System Settings [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18]() [packages/web/src/experiments/console/ConsoleApp.tsx:22-149](). It uses a reactive caching architecture combined with Server-Sent Events (SSE) for real-time streaming of logs and messages [packages/web/src/experiments/console/lib/sse.ts:1-12]() [packages/web/src/experiments/console/store/cache.ts:1-20]().

As a parent page, this section provides a high-level overview of the frontend architecture, routing, and state management. For deep technical details, refer to the child pages linked below.

Sources: [packages/web/src/experiments/console/README.md:1-17](), [packages/web/src/experiments/console/ConsoleApp.tsx:22-149](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18](), [packages/web/src/experiments/console/lib/sse.ts:1-12](), [packages/web/src/experiments/console/store/cache.ts:1-20]()

---

## Technical Stack and Architecture

The frontend is a Single Page Application (SPA) leveraging a robust ecosystem of libraries:

| Category | Library/Tool | Role |
|----------|--------------|------|
| **Framework** | React 19 | Component-based UI library |
| **Routing** | React Router 7 | Client-side navigation and URL state [packages/web/src/experiments/console/ConsoleApp.tsx:2-2](). |
| **State Management** | Custom Cache & Zustand | Server-state caching (`store/cache.ts`) and global UI state [packages/web/src/experiments/console/README.md:20-21]() [packages/web/src/experiments/console/store/cache.ts:1-20](). |
| **Styling** | Tailwind CSS v4 | Utility-first styling via `theme.css` [packages/web/src/experiments/console/ConsoleApp.tsx:20-20](). |
| **Components** | Radix UI + Lucide | Accessible primitives and iconography |
| **Workflow Visualization** | @xyflow/react | ReactFlow integration for DAG rendering and node inspection |

### Project Structure

The codebase is organized under `packages/web/src/`:
- `components/`: Reusable UI primitives and feature-specific settings panels [packages/web/src/experiments/console/routes/SettingsPage.tsx:2-8]().
- `lib/`: API clients, SSE stream handlers, and utility functions [packages/web/src/experiments/console/lib/sse.ts:1-24]().
- `routes/`: Top-level page components mapped to application routes [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-18]().
- `experiments/console/`: The experimental Console UI encompassing routes, skills, and store cache keys (`store/keys.ts`) [packages/web/src/experiments/console/store/keys.ts:1-40]() [packages/web/src/experiments/console/skills/index.ts:1-23]().

Sources: [packages/web/src/experiments/console/ConsoleApp.tsx:2-20](), [packages/web/src/experiments/console/README.md:20-24](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/store/cache.ts:1-20](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:2-18](), [packages/web/src/experiments/console/lib/sse.ts:1-24](), [packages/web/src/experiments/console/skills/index.ts:1-23]()

---

## Routing and Navigation

The application uses `BrowserRouter` and React Router `<Routes>` to manage client-side navigation. The experimental Console UI (`ConsoleApp`) coordinates primary routes such as `/console`, `/console/settings`, `/console/builder`, and project-scoped views under `/console/p/:projectId` [packages/web/src/experiments/console/ConsoleApp.tsx:107-118]().

Title: Application Route Map
```mermaid
graph TD
    Root["/"] -- "Redirect" --> ConsoleApp["ConsoleApp"]
    
    subgraph "Console Routes (ConsoleApp.tsx)"
        ConsoleApp --> RunsPage["RunsPage (/console)"]
        ConsoleApp --> SettingsPage["SettingsPage (/console/settings)"]
        ConsoleApp --> BuilderConnected["BuilderConnected (/console/builder)"]
        ConsoleApp --> RunDetailPage["RunDetailPage (/console/r/:runId)"]
        ConsoleApp --> ChatPage["ChatPage (/console/p/:projectId/chat)"]
    end
    
    subgraph "Global State & API"
        Store["store/cache.ts & keys.ts"] --> Keys["K (store/keys.ts)"]
    end
```

For details on specific views, see [Mission Control Dashboard](#7.1), [Chat Interface and SSE Streaming](#7.2), [Workflow Execution Viewer and Lists](#7.3), [Visual Workflow Builder](#7.4), and [Console Experiment (Archon Studio)](#7.5).

Sources: [packages/web/src/experiments/console/ConsoleApp.tsx:107-118](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/store/cache.ts:1-20]()

---

## State Management and Data Strategy

Archon uses a custom reactive server-state cache combined with skill-based mutation surfaces:

1.  **Server-State Cache (`store/cache.ts`):** Manages keyed entities, subscription primitives (`useEntity`), and stale-while-revalidate flows. The UI never writes directly; server pushes truth via SSE or refetches on miss [packages/web/src/experiments/console/store/cache.ts:1-20]().
2.  **Centralized Keys (`store/keys.ts`):** Defines immutable cache key constructors (e.g., `K.config`, `K.runs`, `K.run(id)`, `K.messages`) to prevent key collisions across scopes [packages/web/src/experiments/console/store/keys.ts:1-40]().
3.  **Skill API Mutation Surface (`skills/`):** All UI actions trigger mutations through standardized skill verbs rather than ad-hoc fetch calls [packages/web/src/experiments/console/skills/index.ts:1-23]() [packages/web/src/experiments/console/skills/github.ts:1-50]().

Title: Code Entity Data Flow
```mermaid
sequenceDiagram
    participant UI as "SettingsPage.tsx"
    participant Cache as "subscribeKey / cache.ts"
    participant Keys as "K (store/keys.ts)"
    participant Skill as "skills/* (Mutation API)"
    participant SVR as "Archon Server"

    UI->>Cache: "useEntity(K.config, loader)"
    Cache->>Keys: "Resolve key 'config'"
    UI->>Skill: "Execute mutation verb (e.g. github.ts)"
    Skill->>SVR: "HTTP Request /api/auth/github"
    SVR-->>Skill: "JSON Response"
    Skill-->>Cache: "invalidate(key) / patch()"
    Cache-->>UI: "Trigger React re-render"
```

Sources: [packages/web/src/experiments/console/store/cache.ts:1-20](), [packages/web/src/experiments/console/store/keys.ts:1-40](), [packages/web/src/experiments/console/skills/index.ts:1-23](), [packages/web/src/experiments/console/skills/github.ts:1-50](), [packages/web/src/experiments/console/routes/SettingsPage.tsx:10-37]()

---

## Child Pages

The Web Frontend is documented across the following child pages:

- [Mission Control Dashboard](#7.1) — Document DashboardPage, WorkflowRunCard/Group/HistoryTable, StatusSummaryBar, hybrid polling+SSE data strategy, workflow-store hydration, and run approval/cancellation from the UI.
- [Chat Interface and SSE Streaming](#7.2) — Document ChatInterface, MessageList, MessageBubble, MessageInput, useSSE buffering, tool call cards, message cache, and REST+SSE merging.
- [Workflow Execution Viewer and Lists](#7.3) — Document WorkflowExecution tabs, WorkflowLogs, DagNodeProgress/ExecutionDagNode/WorkflowDagViewer, artifacts viewing, WorkflowList/Card, sidebar project detail and WorkflowInvoker.
- [Visual Workflow Builder](#7.4) — Document WorkflowBuilder, WorkflowCanvas (ReactFlow/dagre), DagNodeComponent, NodeInspector, NodeLibrary, QuickAddPicker, YamlCodeView, node-ref helpers, and builder hooks (validation/keyboard/undo).
- [Console Experiment (Archon Studio)](#7.5) — Document the experimental /console UI: four primitives (Project, Run, Workflow, Worktree), console routes, the Skill API mutation surface, settings panels, and the builder subtree with variant registry and YAML round-trip.

Sources: [packages/web/src/experiments/console/README.md:1-57]()

---

