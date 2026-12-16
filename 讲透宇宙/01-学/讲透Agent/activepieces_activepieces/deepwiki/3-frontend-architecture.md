<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 3 Frontend Architecture · fetched 2026-11-13 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)

</details>



## Purpose and Scope

This document provides an architectural overview of the Activepieces React UI frontend, covering the technology stack, component organization, state management patterns, and key UI systems. The frontend is built with React 18, using TanStack Query for server state, Zustand for client state, and XYFlow for the visual flow builder.

As a parent page, this document provides a high-level overview. For detailed technical information about specific subsystems, refer to the following child pages:
- **Flow Builder UI**: see [Flow Builder UI](#3.1)
- **Dashboard and Navigation**: see [Dashboard and Navigation](#3.2)
- **State Management**: see [State Management](#3.3)
- **Run Details and Debugging**: see [Run Details and Debugging UI](#3.4)
- **Internationalization**: see [Internationalization](#3.5)

Sources: [packages/web/public/locales/en/translation.json:1-5](), [packages/ee/embed-sdk/src/index.ts:134-141]()

---

## Technology Stack

The frontend application is structured around a modern web stack designed for real-time interactivity and type safety across the monorepo packages.

| Technology | Purpose |
|-----------|---------|
| **React 18** | Core UI rendering framework. |
| **TanStack Query** | Server state management, caching, and synchronization. |
| **Zustand** | Client-side state management for the flow builder canvas. |
| **XYFlow (ReactFlow)** | Visual flow canvas for editing automations. |
| **Radix UI** | Accessible, unstyled primitives for UI components. |
| **Tailwind CSS** | Utility-first styling system. |
| **i18next** | Internationalization supporting multiple languages. |
| **React Router v6** | Client-side routing and navigation. |

Sources: [packages/web/public/locales/en/translation.json:1-5](), [packages/ee/embed-sdk/src/index.ts:134-141]()

---

## Application Structure

### High-Level Component Organization

The application bootstraps through `main.tsx` and routes users through authenticated project layouts, dashboards, and the embedded or standalone flow builder.

```mermaid
graph TB
    subgraph "Entry Points"
        Root["Root (main.tsx)"]
    end
    
    subgraph "Application Routes"
        FlowsPage["AutomationsPage<br/>/flows"]
        BuilderPage["BuilderPage<br/>/flows/:flowId"]
        RunsPage["RunsPage<br/>/runs"]
        ConnectionsPage["ConnectionsPage<br/>/connections"]
        TablesPage["TablesPage<br/>/tables"]
        PlatformAdmin["PlatformAdmin<br/>/platform/*"]
    end
    
    subgraph "Layout Wrappers"
        ProjectLayout["ProjectDashboardLayout"]
        Sidebar["ProjectDashboardSidebar"]
        Header["ProjectDashboardLayoutHeader"]
    end
    
    subgraph "Shared Components"
        DataTable["DataTable<br/>Generic table component"]
        UIComponents["UI Components<br/>Radix + Shadcn"]
    end
    
    Root --> ProjectLayout
    ProjectLayout --> Sidebar
    ProjectLayout --> Header
    
    Header --> FlowsPage
    Header --> BuilderPage
    Header --> RunsPage
    Header --> ConnectionsPage
    Header --> TablesPage
    
    FlowsPage --> DataTable
    RunsPage --> DataTable
    ConnectionsPage --> DataTable
    
    DataTable --> UIComponents
```

Sources: [packages/web/src/app/routes/embed/index.tsx:1-20](), [packages/web/src/app/routes/platform-routes.tsx:1-15]()

---

## State Management Layers

The frontend utilizes a multi-layered state management approach to handle different data lifecycles cleanly across components:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Server State** | TanStack Query | Caching API responses (flows, runs, pieces). |
| **Builder State** | Zustand | Real-time state of the visual flow canvas and selected steps. |
| **URL State** | SearchParams | Persisting filters (`folderId`, `status`) and pagination. |
| **Global Context** | React Context | Search state, embedding configuration, and theme. |
| **Identity State** | LocalStorage | JWT session management and current Project ID. |

Sources: [packages/web/src/components/providers/embed-provider.tsx:1-30](), [packages/ee/embed-sdk/src/index.ts:205-208]()

---

## Key UI Systems & Sub-Topics

### 3.1. Flow Builder UI
The visual flow builder is the core editing workspace. It relies on `XYFlow` to render interactive nodes and edges representing triggers and actions. State is managed via `BuilderState` stores which handle operations like adding steps, configuring branches, and managing local mutations.
For full details, see [Flow Builder UI](#3.1).

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-10]()

### 3.2. Dashboard and Navigation
The management areas (flows, runs, connections, and tables) employ standardized UI patterns like the `DataTable` component. Navigation is structured around project-scoped routes with permission-based conditional rendering for enterprise roles.
For full details, see [Dashboard and Navigation](#3.2).

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-15]()

### 3.3. State Management
Client and server state are cleanly separated. TanStack Query manages asynchronous server interactions with optimistic updates, while Zustand coordinates immediate UI feedback inside complex views like the flow builder. URL parameters persist view states such as search queries and active filters.
For full details, see [State Management](#3.3).

Sources: [packages/web/src/components/providers/embed-provider.tsx:1-30]()

### 3.4. Run Details and Debugging UI
When executing flows, the debugging interface overlays execution statuses, input/output payload trees, and loop iteration navigational controls directly onto the canvas nodes, providing real-time feedback during test runs.
For full details, see [Run Details and Debugging UI](#3.4).

Sources: [packages/web/public/locales/en/translation.json:28-55]()

### 3.5. Internationalization
Activepieces integrates `i18next` for multilingual UI support. Localization files are structured as translation dictionaries supporting English (`en`), Chinese (`zh`), Spanish (`es`), French (`fr`), German (`de`), Portuguese (`pt`), Japanese (`ja`), and Dutch (`nl`), complemented by piece-specific i18n bundles.
For full details, see [Internationalization](#3.5).

**Embedding SDK & Communication Flow**
```mermaid
sequenceDiagram
    participant VendorApp as "Vendor Application"
    participant SDK as "ActivepiecesEmbedded (packages/ee/embed-sdk)"
    participant AP as "Activepieces Iframe"

    VendorApp->>SDK: "configure({ jwtToken, instanceUrl })"
    SDK->>AP: "ActivepiecesVendorEventName.VENDOR_INIT"
    AP-->>SDK: "ActivepiecesClientEventName.CLIENT_INIT"
    Note over AP: "User navigates in builder"
    AP->>SDK: "ActivepiecesClientEventName.CLIENT_ROUTE_CHANGED"
    SDK->>VendorApp: "navigation.handler({ route })"
```

Sources: [packages/web/public/locales/en/translation.json:1-20](), [packages/ee/embed-sdk/src/index.ts:3-18](), [packages/ee/embed-sdk/src/index.ts:202-220]()

---

## Performance and Reliability

- **Optimistic Updates:** TanStack Query provides immediate UI feedback for lightweight operations like renaming flows or toggling statuses before server confirmation.
- **Resource Locking:** Version locking mechanisms prevent concurrent editing collisions on published flows.
- **Lazy Loading:** Heavy sub-components and secondary routes are code-split and lazily loaded to maintain optimal bundle performance.

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-10](), [packages/web/src/lib/route-utils.ts:1-20]()

---

