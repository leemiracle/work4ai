<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 6 Web Interface · fetched 2026-11-13 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/src/App.tsx](src/app/src/App.tsx)
- [src/app/src/components/InfoModal.test.tsx](src/app/src/components/InfoModal.test.tsx)
- [src/app/src/components/InfoModal.tsx](src/app/src/components/InfoModal.tsx)
- [src/app/src/components/Navigation.test.tsx](src/app/src/components/Navigation.test.tsx)
- [src/app/src/components/Navigation.tsx](src/app/src/components/Navigation.tsx)
- [src/app/src/components/layout/PageContainer.tsx](src/app/src/components/layout/PageContainer.tsx)
- [src/app/src/components/ui/combobox.stories.tsx](src/app/src/components/ui/combobox.stories.tsx)
- [src/app/src/components/ui/combobox.test.tsx](src/app/src/components/ui/combobox.test.tsx)
- [src/app/src/components/ui/combobox.tsx](src/app/src/components/ui/combobox.tsx)
- [src/app/src/hooks/useTelemetry.tsx](src/app/src/hooks/useTelemetry.tsx)
- [src/app/src/index.css](src/app/src/index.css)
- [src/app/src/pages/datasets/page.test.tsx](src/app/src/pages/datasets/page.test.tsx)
- [src/app/src/pages/eval/components/Eval.test.tsx](src/app/src/pages/eval/components/Eval.test.tsx)
- [src/app/src/pages/eval/components/Eval.tsx](src/app/src/pages/eval/components/Eval.tsx)
- [src/app/src/pages/eval/components/EvalOutputCell.test.tsx](src/app/src/pages/eval/components/EvalOutputCell.test.tsx)
- [src/app/src/pages/eval/components/EvalOutputCell.tsx](src/app/src/pages/eval/components/EvalOutputCell.tsx)
- [src/app/src/pages/eval/components/ResultsFilters/FiltersForm.test.tsx](src/app/src/pages/eval/components/ResultsFilters/FiltersForm.test.tsx)
- [src/app/src/pages/eval/components/ResultsFilters/FiltersForm.tsx](src/app/src/pages/eval/components/ResultsFilters/FiltersForm.tsx)
- [src/app/src/pages/eval/components/ResultsTable.css](src/app/src/pages/eval/components/ResultsTable.css)
- [src/app/src/pages/eval/components/ResultsTable.test.tsx](src/app/src/pages/eval/components/ResultsTable.test.tsx)
- [src/app/src/pages/eval/components/ResultsTable.tsx](src/app/src/pages/eval/components/ResultsTable.tsx)
- [src/app/src/pages/eval/components/ResultsView.css](src/app/src/pages/eval/components/ResultsView.css)
- [src/app/src/pages/eval/components/ResultsView.test.tsx](src/app/src/pages/eval/components/ResultsView.test.tsx)
- [src/app/src/pages/eval/components/ResultsView.tsx](src/app/src/pages/eval/components/ResultsView.tsx)
- [src/app/src/pages/eval/components/store.test.ts](src/app/src/pages/eval/components/store.test.ts)
- [src/app/src/pages/eval/components/store.ts](src/app/src/pages/eval/components/store.ts)
- [src/app/src/pages/login.test.tsx](src/app/src/pages/login.test.tsx)
- [src/app/src/pages/login.tsx](src/app/src/pages/login.tsx)
- [src/app/src/pages/redteam/report/components/ReportDownloadButton.tsx](src/app/src/pages/redteam/report/components/ReportDownloadButton.tsx)
- [src/app/src/pages/redteam/report/components/ReportIndex.test.tsx](src/app/src/pages/redteam/report/components/ReportIndex.test.tsx)
- [src/app/src/pages/redteam/report/components/ReportIndex.tsx](src/app/src/pages/redteam/report/components/ReportIndex.tsx)
- [src/app/src/pages/redteam/report/page.test.tsx](src/app/src/pages/redteam/report/page.test.tsx)
- [src/app/src/pages/redteam/report/page.tsx](src/app/src/pages/redteam/report/page.tsx)
- [src/app/src/vite-env.d.ts](src/app/src/vite-env.d.ts)
- [src/app/vite.config.ts](src/app/vite.config.ts)
- [src/models/eval.ts](src/models/eval.ts)
- [test/models/eval.test.ts](test/models/eval.test.ts)

</details>



This page provides an overview of the promptfoo web application: the React frontend, the Express/Socket.IO backend server, and the real-time communication layer. It covers the component hierarchy, the API route structure, Zustand state management, and the mechanism for live evaluation updates.

For deeper dives into specific areas, see:
- [Frontend Architecture](#6.1) — Vite, routing, Tanstack Query, component hierarchy
- [Results Viewer](#6.2) — `Eval`, `ResultsView`, `ResultsTable`, `EvalOutputCell`
- [State Management](#6.3) — `useTableStore`, `useResultsViewSettingsStore`
- [Filtering and Search](#6.4) — `FiltersForm`, filter modes, metadata filters
- [Red Team Setup UI](#6.5) — Multi-step wizard, `RedTeamSetupPage`
- [Backend Server](#6.6) — Express routes in detail, Zod validation, error handling
- [Real-time Updates](#6.7) — Socket.IO `init`/`update` events
- [Red Team Report UI](#6.8) — Risk category visualization and compliance mapping
- [Model Audit UI](#6.9) — Static security scanning interface

---

## Architecture Overview

The web interface is a single-page React application served by an Express HTTP server. The server also runs a Socket.IO instance for real-time evaluation progress updates.

**System architecture diagram**

```mermaid
graph TD
    Browser["Browser (React SPA)"]
    SocketClient["SocketIOClient (socket.io-client)"]
    ExpressApp["createApp() Express app"]
    SocketIO["SocketIOServer (socket.io)"]
    StaticFiles["Static files (dist/src/app/)"]
    APIRoutes["API Routes (src/server/routes/)"]
    SQLite["SQLite DB (drizzle-orm)"]
    SignalFile["Signal file (src/database/signal.ts)"]

    Browser -->|"REST /api/*"| APIRoutes
    Browser -->|"Socket.IO"| SocketIO
    SocketClient -->|"events: init, update"| SocketIO
    ExpressApp --> StaticFiles
    ExpressApp --> APIRoutes
    APIRoutes --> SQLite
    SignalFile -->|"updateSignalFile()"| SocketIO
    SocketIO -->|"socket.emit('init')"| SocketClient
```

Sources: [src/app/src/pages/eval/components/Eval.tsx:13-13](), [src/app/src/pages/eval/components/Eval.tsx:35-36](), [src/models/eval.ts:52-55]()

---

## Backend Server

The backend is initialized via `startServer` which calls `createApp()`. The server handles data persistence for evaluations and provides the API for the frontend.

### API Route Groups

The server modularizes logic into specific routers to manage different entities:

| Router | Purpose | Key Data Entities |
|---|---|---|
| **Eval** | Result retrieval and pagination | `evalsTable`, `evalResultsTable` [src/models/eval.ts:7-8]() |
| **Redteam** | Test generation and reports | `PLUGIN_CATEGORIES`, `Severity` [src/app/src/pages/eval/components/store.ts:3-10]() |
| **User** | Identity management | `getAuthor`, `getUserEmail` [src/models/eval.ts:16-16]() |

Sources: [src/models/eval.ts:1-14](), [src/app/src/pages/eval/components/store.ts:1-12]()

---

## Real-Time Communication

The server uses a "signal file" mechanism to notify the frontend of evaluation progress. When an evaluation state changes, `updateSignalFile` or `notifyEvaluationChanged` is called.

**Real-time update flow diagram**

```mermaid
sequenceDiagram
    participant Evaluator as "Evaluator (core)"
    participant Signal as "notifyEvaluationChanged()"
    participant SocketIO as "Server (SocketIOServer)"
    participant Browser as "Eval.tsx (SocketIOClient)"

    Evaluator->>Signal: "Evaluation state changed"
    Signal->>SocketIO: "io.emit('update', { evalId })"
    SocketIO->>Browser: "on('update', handleResultsFile)"
    Browser->>Browser: "fetchEvalData(id)"
```

Sources: [src/models/eval.ts:51-55](), [src/app/src/pages/eval/components/Eval.tsx:171-180]()

---

## Frontend Structure

The React application uses `react-router-dom` for navigation and `Navigation.tsx` for the top-level menu. It is built around a centralized table view for results.

**Frontend component hierarchy diagram**

```mermaid
graph TD
    App["App.tsx (Entry)"]
    Nav["Navigation.tsx"]
    Eval["Eval.tsx (Container)"]
    ResultsView["ResultsView.tsx"]
    ResultsTable["ResultsTable.tsx"]
    EvalOutputCell["EvalOutputCell.tsx"]
    TableStore["useTableStore (Zustand)"]

    App --> Nav
    App --> Eval
    Eval --> ResultsView
    ResultsView --> ResultsTable
    ResultsTable --> EvalOutputCell
    Eval -.->|"fetchEvalData"| TableStore
    ResultsTable -.->|"selects state"| TableStore
```

Sources: [src/app/src/pages/eval/components/Eval.tsx:61-77](), [src/app/src/pages/eval/components/ResultsView.tsx:41-45](), [src/app/src/pages/eval/components/ResultsTable.tsx:40-50]()

### State Management

Global state is managed primarily through Zustand stores to maintain UI consistency:

- **useTableStore**: Manages evaluation data, pagination (`pageIndex`, `pageSize`), and filtering (`ResultsFilter[]`) [src/app/src/pages/eval/components/store.ts:12-28]().
- **useResultsViewSettingsStore**: Tracks UI preferences like `renderMarkdown`, `inComparisonMode`, and column visibility [src/app/src/pages/eval/components/store.ts:13-16]().
- **Filter Management**: Handles complex logic for red team specific filters like `plugin`, `strategy`, and `severity` [src/app/src/pages/eval/components/store.ts:145-172]().

### Core UI Components

- **ResultsTable**: A high-performance table built with `@tanstack/react-table` that handles large evaluation datasets with virtualization and custom cell rendering [src/app/src/pages/eval/components/ResultsTable.tsx:39-44]().
- **EvalOutputCell**: Renders individual model outputs, supporting text, markdown, and media (images, audio, video) with support for human rating and feedback [src/app/src/pages/eval/components/EvalOutputCell.tsx:88-118]().
- **Navigation**: Provides access to "New" setups (Eval, Red Team, Model Audit) and "Results" views [src/app/src/components/Navigation.tsx:133-172]().
- **StorageRefAudioPlayer**: Handles asynchronous resolution of audio references (blobs/storage refs) into playable elements [src/app/src/pages/eval/components/ResultsTable.tsx:98-144]().

Sources: [src/app/src/pages/eval/components/ResultsTable.tsx:15-21](), [src/app/src/pages/eval/components/EvalOutputCell.tsx:1-32](), [src/app/src/components/Navigation.tsx:206-215]()

---

