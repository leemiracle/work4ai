<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 3 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app.tsx](frontend/src/app.tsx)
- [frontend/src/components/layouts/main/main-sidebar.test.tsx](frontend/src/components/layouts/main/main-sidebar.test.tsx)
- [frontend/src/components/layouts/main/main-sidebar.tsx](frontend/src/components/layouts/main/main-sidebar.tsx)
- [frontend/src/components/layouts/settings/settings-sidebar.test.tsx](frontend/src/components/layouts/settings/settings-sidebar.test.tsx)
- [frontend/src/components/layouts/settings/settings-sidebar.tsx](frontend/src/components/layouts/settings/settings-sidebar.tsx)
- [frontend/src/components/shared/document-title.test.tsx](frontend/src/components/shared/document-title.test.tsx)
- [frontend/src/components/shared/document-title.tsx](frontend/src/components/shared/document-title.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-link-edit-form.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-link-edit-form.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-button.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-button.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-heading.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-heading.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-list.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-list.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-table.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-table.tsx)
- [frontend/src/lib/route-titles/apollo-title.test.tsx](frontend/src/lib/route-titles/apollo-title.test.tsx)
- [frontend/src/lib/route-titles/apollo-title.tsx](frontend/src/lib/route-titles/apollo-title.tsx)
- [frontend/src/lib/route-titles/format-prompt-id.ts](frontend/src/lib/route-titles/format-prompt-id.ts)
- [frontend/src/lib/route-titles/index.ts](frontend/src/lib/route-titles/index.ts)
- [frontend/src/lib/route-titles/render-title.tsx](frontend/src/lib/route-titles/render-title.tsx)
- [frontend/src/lib/routes.ts](frontend/src/lib/routes.ts)

</details>



## Overview

The Frontend Application is a React-based single-page application (SPA) providing the user interface for PentAGI. Built with React 19, TypeScript, Vite, and Apollo Client, it delivers a responsive, type-safe interface for managing AI-powered penetration testing workflows [frontend/src/app.tsx:1-36](). The application orchestrates global providers, declarative routing via React Router (`createBrowserRouter`), and dynamic document titles linked to Apollo Client caches [frontend/src/app.tsx:112-172](), [frontend/src/components/shared/document-title.tsx:36-57]().

The application routing and state initialization are anchored in `frontend/src/app.tsx`, where `RootLayout` wraps global context providers such as `UserProvider`, `FavoritesProvider`, `TemplatesProvider`, and `ResourcesProvider` [frontend/src/app.tsx:112-131](). Protected routes enforce system settings, version information, provider registries, and sidebar flow contexts before rendering the primary application layout [frontend/src/app.tsx:75-89]().

```mermaid
graph TB
    subgraph "Natural Language Space: Root Application Setup"
        A["Root Layout & Global Context"] --> B["Protected Application Shell"]
        B --> C["Feature Layouts & Subroutes"]
    end

    subgraph "Code Entity Space: Router and Providers [frontend/src/app.tsx]"
        Root["RootLayout [frontend/src/app.tsx:112-131]"] --> User["UserProvider [frontend/src/app.tsx:114]"]
        User --> ProtApp["ProtectedAppLayout [frontend/src/app.tsx:75-89]"]
        ProtApp --> SysSet["SystemSettingsProvider [frontend/src/app.tsx:78]"]
        SysSet --> Provs["ProvidersProvider [frontend/src/app.tsx:80]"]
        Provs --> Router["createBrowserRouter [frontend/src/app.tsx:133]"]
    end

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style User fill:#fff,stroke:#333,stroke-width:2px
    style ProtApp fill:#fff,stroke:#333,stroke-width:2px
    style SysSet fill:#fff,stroke:#333,stroke-width:2px
    style Provs fill:#fff,stroke:#333,stroke-width:2px
    style Router fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [frontend/src/app.tsx:1-172](), [frontend/src/components/shared/document-title.tsx:36-57]()

---

## Routing, Navigation, and Document Titles

Client-side navigation is managed through React Router v7 routes configured in `frontend/src/app.tsx` [frontend/src/app.tsx:133-172](). Dynamic browser titles are synchronized with route handles using `DocumentTitle` [frontend/src/components/shared/document-title.tsx:36-57](), which evaluates static titles, parameter-derived resolvers [frontend/src/lib/route-titles/index.ts:62-64](), or reactive Apollo cache lookups via `apolloTitle()` [frontend/src/lib/route-titles/apollo-title.tsx:55-69]().

```mermaid
graph TB
    subgraph "Natural Language Space: Dynamic Title Resolution"
        R1["Route Navigation Event"] --> R2["Match Route Handle"]
        R2 --> R3["Resolve Static / Parameterized / Apollo Title"]
        R3 --> R4["Update Document Header Title"]
    end

    subgraph "Code Entity Space: Title Subsystem [frontend/src/lib/route-titles/]"
        Matches["useMatches [frontend/src/components/shared/document-title.tsx:37]"] --> DocTitle["DocumentTitle [frontend/src/components/shared/document-title.tsx:36]"]
        DocTitle --> Reg["routeTitles [frontend/src/lib/route-titles/index.ts:36]"]
        Reg --> ApolloT["apolloTitle [frontend/src/lib/route-titles/apollo-title.tsx:55]"]
        ApolloT --> Cache["useQuery cache-only [frontend/src/lib/route-titles/apollo-title.tsx:60]"]
    end

    style Matches fill:#fff,stroke:#333,stroke-width:2px
    style DocTitle fill:#fff,stroke:#333,stroke-width:2px
    style Reg fill:#fff,stroke:#333,stroke-width:2px
    style ApolloT fill:#fff,stroke:#333,stroke-width:2px
    style Cache fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [frontend/src/components/shared/document-title.tsx:36-57](), [frontend/src/lib/route-titles/index.ts:36-99](), [frontend/src/lib/route-titles/apollo-title.tsx:55-69]()

---

## Frontend Architecture Child Pages

For comprehensive technical documentation on specific subsystems, refer to the following child pages:

- **3.1 Technology Stack & Build Pipeline** — Detail the frontend dependencies (React, Vite, TypeScript), code-splitting, build scripts, unit testing setup, and package management. For details, see [Technology Stack & Build Pipeline](#3.1).
- **3.2 GraphQL Integration & Type System** — Explain Apollo Client setup, GraphQL schema, codegen type generation, subscriptions for real-time updates, and query/mutation patterns. For details, see [GraphQL Integration & Type System](#3.2).
- **3.3 Provider & Settings Management** — Document the provider configuration UI, agent settings, prompt customization, account settings and API token management interface. For details, see [Provider & Settings Management](#3.3).
- **3.4 Report Generation & PDF Export** — Explain the markdown-to-PDF conversion system, report templates, and document generation workflow. For details, see [Report Generation & PDF Export](#3.4).
- **3.5 Markdown Editor Subsystem** — Document the TipTap/Marked-based rich markdown editor: round-trip-stable parsing, custom extensions, table pipe escaping, paste handling, toolbar, variable highlighting, and its test corpus. For details, see [Markdown Editor Subsystem](#3.5).
- **3.6 Entity Pages, Tables & Shared UI Components** — Document the list/detail entity pages (flows, templates, knowledges, resources), the DataTable with virtualization and persisted state, search inputs, detail navigation, inline edit, terminal viewer, and the shadcn/Radix UI primitive library. For details, see [Entity Pages, Tables & Shared UI Components](#3.6).
- **3.7 File Manager & Resources UI** — Explain the hierarchical file manager component (selection, expansion, drag-and-drop, sorting), flow files panel, upload validation, pull/promote/move/copy dialogs, and the resources provider. For details, see [File Manager & Resources UI](#3.7).
- **3.8 Dashboard & Flow Workspace UI** — Document the analytics dashboard (charts, metric cards, date ranges) and the flow workspace tabs: messages, agents, tasks, terminal, screenshots, vector stores, tools. For details, see [Dashboard & Flow Workspace UI](#3.8).

**Sources:** [frontend/src/app.tsx:1-172](), [frontend/src/lib/route-titles/index.ts:36-99]()

---

