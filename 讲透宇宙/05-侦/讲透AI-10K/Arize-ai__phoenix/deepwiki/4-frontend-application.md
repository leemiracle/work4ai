<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 4 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-frontend/SKILL.md](.agents/skills/phoenix-frontend/SKILL.md)
- [.agents/skills/phoenix-playwright-tests/SKILL.md](.agents/skills/phoenix-playwright-tests/SKILL.md)
- [.agents/skills/phoenix-server/SKILL.md](.agents/skills/phoenix-server/SKILL.md)
- [.agents/skills/phoenix-server/references/database-patterns.md](.agents/skills/phoenix-server/references/database-patterns.md)
- [.agents/skills/phoenix-server/references/graphql-patterns.md](.agents/skills/phoenix-server/references/graphql-patterns.md)
- [.agents/skills/phoenix-server/references/test-patterns.md](.agents/skills/phoenix-server/references/test-patterns.md)
- [.agents/skills/phoenix-typescript/SKILL.md](.agents/skills/phoenix-typescript/SKILL.md)
- [js/app/.env.example](js/app/.env.example)
- [js/app/README.md](js/app/README.md)
- [js/app/scripts/dev-down.ts](js/app/scripts/dev-down.ts)
- [js/app/src/components/agent/AgentFabPositioner.tsx](js/app/src/components/agent/AgentFabPositioner.tsx)
- [js/app/src/components/agent/AgentSessionsResource.tsx](js/app/src/components/agent/AgentSessionsResource.tsx)
- [js/app/src/components/agent/ResizableFloatingPanel.tsx](js/app/src/components/agent/ResizableFloatingPanel.tsx)
- [js/app/tsconfig.json](js/app/tsconfig.json)
- [js/app/vite.config.mts](js/app/vite.config.mts)
- [js/app/vite/backendProxyPlugin.mts](js/app/vite/backendProxyPlugin.mts)
- [js/app/vite/reactDevtoolsMcpPlugin.mts](js/app/vite/reactDevtoolsMcpPlugin.mts)
- [src/phoenix/server/agents/__init__.py](src/phoenix/server/agents/__init__.py)

</details>



Phoenix's frontend is a React 19 single-page application (SPA) located in the `js/app/` directory [js/app/package.json:1-123](). The user interface is bundled using Vite and served as static assets by the FastAPI server at runtime [js/app/package.json:8](). This page provides a high-level architectural overview of the frontend application and links to detailed child pages covering the build system, state management, playground, and AI assistant interfaces.

For deeper technical details, refer to the child pages:
- [Application Structure & Build System](#4.1) — React app structure, Vite build system, Relay integration, routing, and component architecture.
- [State Management & Theming](#4.2) — Zustand state management, Relay cache, theming system, and the filter DSL.
- [Playground & Experiment Comparison UI](#4.3) — LLM interaction interface, instance management, streaming responses, and chat completion subscriptions.
- [AI Assistant (PxI) Interface](#4.4) — Built-in AI assistant chat interface (`AgentChatPanel`), tool registry, capability flags, and generative UI components.

Sources: [js/app/package.json:1-123](), [js/app/README.md:1-115]()

## Technology Stack

The frontend utilizes a modern TypeScript-based stack optimized for performance, type safety, and efficient data synchronization via GraphQL.

| Technology | Purpose | Code Pointers |
|------------|---------|---------------|
| `react` | UI framework (v19) | [js/app/package.json:101-104]() |
| `vite` | Build tool and dev server | [js/app/package.json:8-17](), [js/app/vite.config.mts:20-144]() |
| `react-relay` | GraphQL client & data fetching | [js/app/package.json:108](), [js/app/package.json:114]() |
| `react-router` | Client-side routing and blockers | [js/app/package.json:111](), [js/app/src/hooks/useUnsavedChangesBlocker.ts:1-33]() |
| `zustand` | Client-side state management | [js/app/package.json:122](), [js/app/README.md:112-113]() |
| `@emotion/react` | CSS-in-JS styling | [js/app/package.json:69](), [js/app/vite.config.mts:25-28]() |

Sources: [js/app/package.json:51-123](), [js/app/README.md:108-117](), [js/app/vite.config.mts:20-144]()

## Application Architecture & Routing

The application relies on `react-router` for navigation and route organization. Key route containers like `ProjectPage` [js/app/src/pages/project/ProjectPage.tsx:1-150](), `ProjectTracesPage` [js/app/src/pages/project/ProjectTracesPage.tsx:1-117](), and `ProjectSpansPage` [js/app/src/pages/project/ProjectSpansPage.tsx:1-105]() manage tabbed views, query parameters, and data preloading. Unsaved work across forms or tables is guarded by custom hooks such as `useUnsavedChangesBlocker` [js/app/src/hooks/useUnsavedChangesBlocker.ts:11-33](). Route metadata is maintained in `Routes.tsx` [js/app/src/Routes.tsx:1-150]() to support navigation by the built-in PXI agent.

For details on component organization, Vite bundling, and route layout, see [Application Structure & Build System](#4.1).

### Diagram: Navigation Routing Architecture
```mermaid
---
title: "Navigation Routing Architecture"
---
graph TD
    Root["AppRoot js/app/src/App.tsx"] --> Routes["Routes js/app/src/Routes.tsx"]
    Routes --> ProjectPage["ProjectPage js/app/src/pages/project/ProjectPage.tsx"]
    ProjectPage --> ProjectTracesPage["ProjectTracesPage js/app/src/pages/project/ProjectTracesPage.tsx"]
    ProjectPage --> ProjectSpansPage["ProjectSpansPage js/app/src/pages/project/ProjectSpansPage.tsx"]
    ProjectPage --> ExamplesPage["ExamplesPage js/app/src/pages/examples/ExamplesPage.tsx"]
    ExamplesPage --> ConfirmNavigationDialog["ConfirmNavigationDialog"]
    ProjectTracesPage --> TracesTable["TracesTable"]
    ProjectSpansPage --> SpansTable["SpansTable"]
```
Sources: [js/app/src/pages/project/ProjectPage.tsx:136-154](), [js/app/src/pages/project/ProjectTracesPage.tsx:57-117](), [js/app/src/pages/project/ProjectSpansPage.tsx:49-105](), [js/app/src/pages/examples/ExamplesPage.tsx:26-59]()

## Data Fetching and Relay Integration

Data flows from the server GraphQL schema to the React components via `react-relay` preloaded queries and fragment containers. Queries are centralized in modules such as `ProjectPageQueries.tsx` [js/app/src/pages/project/ProjectPageQueries.tsx:13-70](), supplying pre-filtered arguments to child summary components like `AnnotationSummary` [js/app/src/pages/project/AnnotationSummary.tsx:49-89]() and `TraceAnnotationSummary` [js/app/src/pages/project/TraceAnnotationSummary.tsx:26-66]().

For details on caching policies, Zustand integration, and state management, see [State Management & Theming](#4.2).

### Diagram: Relay Query and Summary Architecture
```mermaid
---
title: "Relay Query and Summary Architecture"
---
graph TD
    ProjectPageQueries["ProjectPageQueries.tsx"] --> ProjectPageQueriesTracesQuery["ProjectPageQueriesTracesQuery"]
    ProjectPageQueries --> ProjectPageQueriesSpansQuery["ProjectPageQueriesSpansQuery"]
    ProjectPageQueriesTracesQuery --> TracesTable_spans["TracesTable_spans Fragment"]
    ProjectPageQueriesSpansQuery --> SpansTable_spans["SpansTable_spans Fragment"]
    AnnotationSummary["AnnotationSummary.tsx"] --> AnnotationSummaryQuery["AnnotationSummaryQuery"]
    AnnotationSummaryQuery --> AnnotationSummaryValueFragment["AnnotationSummaryValueFragment"]
    TraceAnnotationSummary["TraceAnnotationSummary.tsx"] --> TraceAnnotationSummaryQuery["TraceAnnotationSummaryQuery"]
    TraceAnnotationSummaryQuery --> TraceAnnotationSummaryValueFragment["TraceAnnotationSummaryValueFragment"]
```
Sources: [js/app/src/pages/project/ProjectPageQueries.tsx:13-70](), [js/app/src/pages/project/AnnotationSummary.tsx:49-89](), [js/app/src/pages/project/TraceAnnotationSummary.tsx:26-66]()

---

