<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 5 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/src/App.tsx](src/frontend/src/App.tsx)
- [src/frontend/src/CustomNodes/GenericNode/index.tsx](src/frontend/src/CustomNodes/GenericNode/index.tsx)
- [src/frontend/src/CustomNodes/helpers/get-class-from-build-status.ts](src/frontend/src/CustomNodes/helpers/get-class-from-build-status.ts)
- [src/frontend/src/CustomNodes/hooks/use-icons-status.tsx](src/frontend/src/CustomNodes/hooks/use-icons-status.tsx)
- [src/frontend/src/constants/constants.ts](src/frontend/src/constants/constants.ts)
- [src/frontend/src/contexts/authContext.tsx](src/frontend/src/contexts/authContext.tsx)
- [src/frontend/src/controllers/API/api.tsx](src/frontend/src/controllers/API/api.tsx)
- [src/frontend/src/controllers/API/index.ts](src/frontend/src/controllers/API/index.ts)
- [src/frontend/src/modals/codeAreaModal/index.tsx](src/frontend/src/modals/codeAreaModal/index.tsx)
- [src/frontend/src/modals/exportModal/index.tsx](src/frontend/src/modals/exportModal/index.tsx)
- [src/frontend/src/modals/flowSettingsModal/index.tsx](src/frontend/src/modals/flowSettingsModal/index.tsx)
- [src/frontend/src/modals/shareModal/index.tsx](src/frontend/src/modals/shareModal/index.tsx)
- [src/frontend/src/pages/AdminPage/LoginPage/index.tsx](src/frontend/src/pages/AdminPage/LoginPage/index.tsx)
- [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx](src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx)
- [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx](src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx)
- [src/frontend/src/pages/LoginPage/index.tsx](src/frontend/src/pages/LoginPage/index.tsx)
- [src/frontend/src/routes.tsx](src/frontend/src/routes.tsx)
- [src/frontend/src/stores/flowStore.ts](src/frontend/src/stores/flowStore.ts)
- [src/frontend/src/stores/flowsManagerStore.ts](src/frontend/src/stores/flowsManagerStore.ts)
- [src/frontend/src/types/api/index.ts](src/frontend/src/types/api/index.ts)
- [src/frontend/src/types/components/index.ts](src/frontend/src/types/components/index.ts)
- [src/frontend/src/types/contexts/auth.ts](src/frontend/src/types/contexts/auth.ts)
- [src/frontend/src/types/flow/index.ts](src/frontend/src/types/flow/index.ts)
- [src/frontend/src/types/tabs/index.ts](src/frontend/src/types/tabs/index.ts)
- [src/frontend/src/types/zustand/flow/index.ts](src/frontend/src/types/zustand/flow/index.ts)
- [src/frontend/src/types/zustand/flowsManager/index.ts](src/frontend/src/types/zustand/flowsManager/index.ts)
- [src/frontend/src/utils/buildUtils.ts](src/frontend/src/utils/buildUtils.ts)
- [src/frontend/src/utils/reactflowUtils.ts](src/frontend/src/utils/reactflowUtils.ts)
- [src/frontend/src/utils/styleUtils.ts](src/frontend/src/utils/styleUtils.ts)
- [src/frontend/src/utils/utils.ts](src/frontend/src/utils/utils.ts)

</details>



This document describes the architecture of Langflow's React-based frontend, including the visual flow builder, state management system, API client layer, and authentication mechanisms. It covers the structure of the application, key components, data flow patterns, and integration points with the backend.

For information about the backend API endpoints and execution engine, see [Backend Architecture](#4). For details on the component system and registry, see [Component System](#3). For build pipeline and development setup, see [Frontend Build Pipeline](#2.2).

---

## Application Structure

The frontend is a single-page React application built with TypeScript and Vite. It uses React Router for navigation with nested routes and guarded components for authentication and authorization. The app primarily focuses on the flow editor canvas but also includes distinct pages for the component store, administration, settings, and an AI playground.

The root component `App` [src/frontend/src/App.tsx:8-22]() sets up the router provider that renders routes defined in `routes.tsx`. Global context providers manage cross-cutting concerns like authentication, alert system, and theme (dark mode).

**Route Structure Diagram:**

```mermaid
graph TD
    Root["router (createBrowserRouter)"]
    AppWrapper["AppWrapperPage<br/>(ContextWrapper)"]
    AppInit["AppInitPage<br/>(session validation)"]
    AppAuth["AppAuthenticatedPage<br/>(ProtectedRoute)"]
    
    FlowPage["FlowPage<br/>path: /flow/:id"]
    HomePage["HomePage<br/>path: /all"]
    StorePage["StorePage<br/>path: /store/*"]
    AdminPage["AdminPage<br/>path: /admin"]
    SettingsPage["SettingsPage<br/>path: /settings/*"]
    LoginPage["LoginPage<br/>(ProtectedLoginRoute)"]
    
    Root --> AppWrapper
    AppWrapper --> AppInit
    AppInit --> LoginPage
    AppInit --> AppAuth
    
    AppAuth --> FlowPage
    AppAuth --> HomePage
    AppAuth --> StorePage
    AppAuth --> AdminPage
    AppAuth --> SettingsPage
```

Sources: [src/frontend/src/App.tsx:8-22](), [src/frontend/src/routes.tsx]()

The design ensures users access appropriate pages based on authentication status and permissions. For an in-depth examination, see [Application Structure](#5.1).

---

## Visual Flow Builder

At the core of Langflow’s frontend is the **visual flow builder**, which relies on the `@xyflow/react` library (a React Flow fork) to provide an interactive UI for constructing AI workflows with nodes and edges.

### PageComponent

The `Page` component [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-175]() is the primary controller for the flow canvas. It renders nodes and edges, handles user interactions, manages flow state using Zustand (`useFlowStore`), integrates with React Flow lifecycle events, and supports autosaving.

**Canvas Interaction Flow:**

```mermaid
graph TD
    User["User Interaction"]
    Canvas["ReactFlow Canvas<br/>(PageComponent)"]
    FlowStore["useFlowStore<br/>(nodes, edges)"]
    Snapshot["takeSnapshot()<br/>(undo/redo)"]
    AutoSave["autoSaveFlow()<br/>(debounced)"]
    API["API Layer"]
    
    User -->|"drag/connect"| Canvas
    Canvas -->|"onNodesChange"| FlowStore
    Canvas -->|"onEdgesChange"| FlowStore
    
    FlowStore -->|"snapshot"| Snapshot
    FlowStore -->|"save"| AutoSave
    AutoSave -->|"PATCH /flows"| API
```

Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-175](), [src/frontend/src/utils/reactflowUtils.ts:70-206]()

For detailed interaction handling and edge cleaning, see [Visual Flow Builder](#5.2) and [Connection Validation](#5.4).

---

## GenericNode Component

`GenericNode` [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-181]() is the core React component rendering each node displayed on the flow canvas. It features memoized subcomponents (`NodeIcon`, `NodeName`, `NodeDescription`, `CustomNodeStatus`), manages async validation via API hooks (`usePostValidateComponentCode` [src/frontend/src/CustomNodes/GenericNode/index.tsx:148]()), and tracks component update states.

### Node Actions Toolbar

Each `GenericNode` includes the `NodeToolbarComponent` [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-182]() which provides controls such as freezing/unfreezing node execution, toggling tool mode, grouping/ungrouping nodes, and editing code or sharing components.

**GenericNode Architecture:**

```mermaid
graph TD
    GenericNode["GenericNode<br/>(GenericNode)"]
    Toolbar["NodeToolbarComponent"]
    Status["CustomNodeStatus"]
    Inputs["RenderInputParameters"]
    Outputs["NodeOutputs"]
    
    GenericNode --> Toolbar
    GenericNode --> Status
    GenericNode --> Inputs
    GenericNode --> Outputs
```

Sources: [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-181](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-182]()

For full component lifecycle, render cycle, and code validation details, see [GenericNode Component](#5.3) and [Node Actions and Toolbar](#5.14).

---

## State Management

The frontend uses **Zustand** for reactive and centralized state management across multiple domain-specific stores:

| Store | Responsibilities | Reference |
| :--- | :--- | :--- |
| `useFlowStore` | Manages flow nodes, edges, build states, selection, and updates | [src/frontend/src/stores/flowStore.ts:119-227]() |
| `useFlowsManagerStore` | Manages the list of flows, undo/redo snapshots, current flow context | [src/frontend/src/stores/flowsManagerStore.ts]() |
| `useTypesStore` | Stores component definitions, templates, and versions | [src/frontend/src/stores/typesStore.ts]() |
| `darkStore` | Dark mode state | [src/frontend/src/stores/darkStore.ts]() |
| `utilityStore` | Generic utility flags and settings | [src/frontend/src/stores/utilityStore.ts]() |

Sources: [src/frontend/src/stores/flowStore.ts:119-227]()

For a detailed look at the stores and their API, see [State Management](#5.5).

---

## Build and Execution Flow

The frontend integrates tightly with backend execution of AI workflows:
1. **Vertex Ordering:** Requests topological order of vertices using hooks like `usePostRetrieveVertexOrder` [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-88]().
2. **Flow Execution:** Executes vertices via fallback mechanisms, updating `flowBuildStatus` in Zustand [src/frontend/src/stores/flowStore.ts:192]().
3. **UI Synchronization:** Displays live build progress on nodes using the `useBuildStatus` hook [src/frontend/src/CustomNodes/GenericNode/index.tsx:109]().
4. **Update Coordination:** Tracks component code updates using `registerNodeUpdate` [src/frontend/src/stores/flowStore.ts:77-85]() and `completeNodeUpdate` [src/frontend/src/stores/flowStore.ts:87-93]().

Sources: [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-88](), [src/frontend/src/stores/flowStore.ts:77-93,192](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:109]()

For comprehensive process details, see [Build and Execution Flow](#5.6).

---

## API Client Layer

The API client layer abstracts communication with the FastAPI backend through an Axios-based wrapper named `api` [src/frontend/src/controllers/API/api.tsx](). It uses interceptors for auth headers and token refresh, integrates TanStack Query hooks for caching, and manages CRUD operations via helper functions in `index.ts` [src/frontend/src/controllers/API/index.ts:67-235]().

Sources: [src/frontend/src/controllers/API/api.tsx](), [src/frontend/src/controllers/API/index.ts:67-235]()

For details on the API client structure and hooks, see [API Client Layer](#5.7).

---

## Authentication Context

Authentication is managed by a React Context (`AuthContext`) and Zustand store (`authStore`), handling user sessions, JWT tokens, cookie-based persistence, token refresh cycles, and route protection.

Sources: [src/frontend/src/contexts/authContext.tsx](), [src/frontend/src/stores/authStore.ts]()

For detailed authentication flow and context APIs, see [Authentication Context](#5.8).

---

## Store Page

The component store page allows users to browse, filter, and install user-shared components using `getStoreComponents` [src/frontend/src/controllers/API/index.ts:103-182]() with pagination, search, tag filtering, and API key validation.

Sources: [src/frontend/src/controllers/API/index.ts:103-182]()

For detailed UI and API integration of the component store, see [Store Page](#5.9).

---

## Styling System and UI Primitives

Styling is based on Tailwind CSS, extended with utility functions like `cn` [src/frontend/src/utils/utils.ts:40-41]() and `classNames` [src/frontend/src/utils/utils.ts:36-38](). Icons are rendered via `ForwardedIconComponent` [src/frontend/src/CustomNodes/GenericNode/index.tsx:11](), and decorative gradients support flow avatars [src/frontend/src/utils/styleUtils.ts:17-77]().

Sources: [src/frontend/src/utils/utils.ts:36-41](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:11](), [src/frontend/src/utils/styleUtils.ts:17-77]()

For an extensive discussion of UI primitives and theme configuration, see [Styling System and UI Primitives](#5.11).

---

# Bridging Natural Language Concepts to Code Entities

## React Frontend Big Picture

```mermaid
graph TB
  NL_UserInterface["Natural Language: User Interface"]
  NL_FlowBuilder["Visual Flow Builder"]
  NL_StateMgmt["State Management (Stores)"]
  NL_APIClient["API Client Layer"]
  NL_Auth["Authentication"]
  NL_Nodes["GenericNode Visuals"]

  Code_App["App.tsx"]
  Code_Routes["routes.tsx"]
  Code_PageComp["PageComponent.tsx"]
  Code_GenericNode["GenericNode/index.tsx"]
  Code_NodeToolbar["nodeToolbarComponent/index.tsx"]
  Code_FlowStore["flowStore.ts"]
  Code_FlowsManagerStore["flowsManagerStore.ts"]
  Code_TypesStore["typesStore.ts"]
  Code_APIClient["api.tsx"]
  Code_APIIndex["API/index.ts"]
  Code_AuthContext["authContext.tsx"]
  Code_AuthStore["authStore.ts"]

  NL_UserInterface --> Code_App
  NL_UserInterface --> Code_Routes
  NL_FlowBuilder --> Code_PageComp
  NL_FlowBuilder --> Code_GenericNode
  NL_FlowBuilder --> Code_NodeToolbar
  NL_StateMgmt --> Code_FlowStore
  NL_StateMgmt --> Code_FlowsManagerStore
  NL_StateMgmt --> Code_TypesStore
  NL_APIClient --> Code_APIClient
  NL_APIClient --> Code_APIIndex
  NL_Auth --> Code_AuthContext
  NL_Auth --> Code_AuthStore
  NL_Nodes --> Code_GenericNode
  NL_Nodes --> Code_NodeToolbar
```

Sources: [src/frontend/src/App.tsx:8-22](), [src/frontend/src/routes.tsx](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-175](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-181](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-182](), [src/frontend/src/stores/flowStore.ts:119-227](), [src/frontend/src/controllers/API/api.tsx](), [src/frontend/src/controllers/API/index.ts:1-250](), [src/frontend/src/contexts/authContext.tsx]()

---

## Flow Build and Execution

```mermaid
graph TD
  NL_BuildRequest["Request build of flow"]
  NL_VertexOrdering["Backend vertex order retrieval"]
  NL_ExecuteVertices["Execute vertices in order"]
  NL_BuildStatusUI["Update UI build status"]

  Code_usePostRetrieveVertexOrder["usePostRetrieveVertexOrder"]
  Code_updateVerticesOrder["updateVerticesOrder"]
  Code_buildFlowVerticesWithFallback["buildFlowVerticesWithFallback"]
  Code_flowBuildStatus["flowBuildStatus"]
  Code_useBuildStatus["useBuildStatus"]
  
  NL_BuildRequest --> Code_usePostRetrieveVertexOrder
  Code_usePostRetrieveVertexOrder --> NL_VertexOrdering
  NL_VertexOrdering --> Code_updateVerticesOrder
  Code_updateVerticesOrder --> Code_buildFlowVerticesWithFallback
  Code_buildFlowVerticesWithFallback --> Code_flowBuildStatus
  Code_flowBuildStatus --> NL_BuildStatusUI
  NL_BuildStatusUI --> Code_useBuildStatus
```

Sources: [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-88](), [src/frontend/src/stores/flowStore.ts:192](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:109]()

---

### Child Pages for Details

- **[Application Structure](#5.1)** — React app structure, routing, context providers, app header, folder sidebar, main page, initialization.
- **[Visual Flow Builder](#5.2)** — PageComponent, React Flow integration, drag-and-drop, flow sidebar, selection menu, shortcuts, canvas interactions.
- **[GenericNode Component](#5.3)** — GenericNode rendering, sub-components (NodeStatus, NodeName, NodeDescription, NodeIcon), NoteNode, node lifecycle.
- **[Connection Validation](#5.4)** — isValidConnection, type compatibility, handle rendering, loop validation, edge cleaning.
- **[State Management](#5.5)** — Zustand stores (`useFlowStore`, `useFlowsManagerStore`, `useTypesStore`, globalVariables, darkStore, utilityStore).
- **[Build and Execution Flow](#5.6)** — Build pipeline, validation, vertex ordering, event processing, autosave, and UI updates.
- **[API Client Layer](#5.7)** — Axios client, interceptors, TanStack Query hooks and query-cache helpers, auth handling, API wrappers.
- **[Authentication Context](#5.8)** — AuthContext, authStore, session management, token refresh, cookie manager, login/logout flows.
- **[Store Page](#5.9)** — Component store UI, filtering, pagination, API key validation, and component discovery.
- **[Chat Interface](#5.10)** — IOModal/playground chat UI, message rendering, session view, content blocks, PlaygroundEvent types.
- **[Styling System and UI Primitives](#5.11)** — Tailwind config, CSS variables, theme system, custom utilities, shadcn-based UI primitives.
- **[Settings and Configuration](#5.12)** — Global variables management, shortcuts, general/profile settings, API keys page, permissions context.
- **[Component Update Detection](#5.13)** — Detecting outdated components, breaking changes, mutate-template refreshes, user edits.
- **[Node Actions and Toolbar](#5.14)** — NodeToolbarComponent, node actions (freeze, share, update, delete), edit-node and code-area modals.
- **[Parameter Rendering and Input Widgets](#5.15)** — parameterRenderComponent dispatch and widgets (dropdown, string/textarea, input-global, file input, table/AG-Grid, action picker, tools, MCP) plus baseModal patterns.
- **[Internationalization and Localization](#5.16)** — i18next setup, locale JSON catalogs, LanguageSelector/LanguageForm, backend locale files, conventions.
- **[Alerts and Notifications](#5.17)** — Alert system (error/success/notice alerts, alert dropdown, display area, store error surfacing).
- **[API Code Generation Modal](#5.18)** — apiModal generating cURL, Python, JS and widget snippets, tweaks store, and tweak mapping to backend run params.

Sources: [src/frontend/src/App.tsx:8-22](), [src/frontend/src/routes.tsx](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-175](), [src/frontend/src/utils/reactflowUtils.ts:70-206](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-181](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-182](), [src/frontend/src/stores/flowStore.ts:119-227]()

---

