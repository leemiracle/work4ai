<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 8 Web UI · fetched 2026-11-16 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [frontend/eslint.config.cjs](frontend/eslint.config.cjs)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/public/index.html](frontend/public/index.html)
- [frontend/public/logo-notext.svg](frontend/public/logo-notext.svg)
- [frontend/src/api.ts](frontend/src/api.ts)
- [frontend/src/components/Code/index.tsx](frontend/src/components/Code/index.tsx)
- [frontend/src/components/Tabs/index.tsx](frontend/src/components/Tabs/index.tsx)
- [frontend/src/components/form/Checkbox/index.tsx](frontend/src/components/form/Checkbox/index.tsx)
- [frontend/src/components/index.ts](frontend/src/components/index.ts)
- [frontend/src/index.tsx](frontend/src/index.tsx)
- [frontend/src/layouts/AppLayout/hooks.ts](frontend/src/layouts/AppLayout/hooks.ts)
- [frontend/src/layouts/AppLayout/index.module.scss](frontend/src/layouts/AppLayout/index.module.scss)
- [frontend/src/layouts/AppLayout/index.tsx](frontend/src/layouts/AppLayout/index.tsx)
- [frontend/src/locale/en.json](frontend/src/locale/en.json)
- [frontend/src/pages/Runs/Details/Logs/helpers.ts](frontend/src/pages/Runs/Details/Logs/helpers.ts)
- [frontend/src/router.tsx](frontend/src/router.tsx)
- [frontend/src/routes.ts](frontend/src/routes.ts)
- [frontend/src/store.ts](frontend/src/store.ts)
- [frontend/src/types/backend.d.ts](frontend/src/types/backend.d.ts)

</details>



The `dstack` Web UI is a modern, React-based single-page application (SPA) designed to provide a visual interface for managing AI infrastructure. It leverages **TypeScript**, **Redux Toolkit**, and the **Cloudscape Design System** to offer a consistent and responsive experience for orchestrating runs, fleets, and cloud resources.

### UI to Code Mapping

The following diagram bridges the high-level UI concepts to their primary implementations in the codebase.

**Frontend Conceptual Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resource Dashboard"]
        B["Global State"]
        C["API Integration"]
        D["Navigation"]
    end

    subgraph "Code Entity Space"
        A --> E["pages/ (Runs, Fleets, etc.)"]
        B --> F["store.ts (Redux Toolkit)"]
        C --> G["services/ (RTK Query)"]
        D --> H["router.tsx (React Router)"]
    end

    E -- "Uses" --> G
    F -- "Manages" --> G
    H -- "Mounts" --> E
```
Sources: [frontend/src/router.tsx:40-180](), [frontend/src/store.ts:27-72](), [frontend/src/api.ts:3-150]()

---

## Application Structure

The frontend is structured as a standard React application with a clear separation between presentation, state management, and API communication.

| Directory / File | Purpose |
| :--- | :--- |
| `frontend/src/App/` | Root application component, global slices, and authentication wrappers. |
| `frontend/src/pages/` | Page-level components organized by resource type (Runs, Fleets, Projects). |
| `frontend/src/components/` | Shared UI components, primarily wrapping Cloudscape Design components. |
| `frontend/src/services/` | API service definitions using RTK Query for data fetching and caching. |
| `frontend/src/routes.ts` | Centralized route definitions and path builders. |

The application uses `AppLayout` as the primary structural wrapper, providing the top navigation bar and a side navigation drawer populated based on user permissions and the current environment (e.g., `sky` vs `enterprise` modes) [frontend/src/layouts/AppLayout/index.tsx:64-148]().

**Sources:** [frontend/src/layouts/AppLayout/index.tsx:1-148](), [frontend/src/routes.ts:3-180]()

---

## Routing and Navigation

Routing is handled by `react-router-dom` in `router.tsx`. The navigation structure is hierarchical, often nesting resource details (like Logs or Metrics) under specific project contexts.

**Primary Navigation Flow**
```mermaid
graph LR
    Root["/ (App)"] --> Runs["/runs (RunList)"]
    Root --> Fleets["/fleets (FleetList)"]
    Root --> Projects["/projects (ProjectList)"]
    
    Projects --> ProjectDetails["/projects/:projectName"]
    ProjectDetails --> RunDetails["/runs/:runId"]
    RunDetails --> Logs["/logs"]
    RunDetails --> Metrics["/metrics"]
```
Sources: [frontend/src/router.tsx:40-153](), [frontend/src/routes.ts:3-120]()

The `useSideNavigation` hook dynamically generates the sidebar links, including conditional items for global administrators such as the "Users" list [frontend/src/layouts/AppLayout/hooks.ts:14-40]().

For details, see [Frontend Architecture](#8.1).

---

## State Management and API

The application utilizes **Redux Toolkit** for global state and **RTK Query** for asynchronous data fetching. The store is configured in `store.ts`, aggregating reducers for UI state (notifications, confirmation dialogs) and various API services [frontend/src/store.ts:27-49]().

- **RTK Query Services**: Each major resource has a dedicated service (e.g., `runApi`, `fleetApi`, `instanceApi`) that interacts with the backend endpoints defined in `api.ts` [frontend/src/store.ts:6-21]().
- **Authentication**: Supports multiple providers including GitHub, Okta, EntraID, and Google, managed through specific callback routes [frontend/src/router.tsx:47-66]().
- **Localization**: UI strings are managed via `i18next`, with English translations stored in `en.json` [frontend/src/locale/en.json:1-100]().

**Sources:** [frontend/src/store.ts:1-76](), [frontend/src/api.ts:1-136](), [frontend/src/locale/en.json:1-91]()

---

## Resource Management Pages

The UI provides comprehensive views for managing the lifecycle of AI resources. These pages are located in the `pages/` directory and typically include list views with filtering, detail views with tabs, and creation wizards.

- **Runs and Jobs**: Monitoring execution, viewing real-time logs, and analyzing metrics [frontend/src/router.tsx:107-131]().
- **Infrastructure**: Managing `Fleets` (compute clusters), `Volumes` (storage), and `Instances` (individual VMs) [frontend/src/router.tsx:166-190]().
- **Marketplace**: Browsing `Offers` from different cloud providers to optimize cost and GPU availability [frontend/src/router.tsx:35-35]().

For details, see [Resource Pages](#8.2).

---

## Project and User Management

The Web UI includes administrative interfaces for configuring the `dstack` environment:
- **Project Settings**: Managing backends (AWS, GCP, Azure), gateways, and secrets within a specific project context [frontend/src/router.tsx:77-104]().
- **Identity**: User management, member permissions, and SSH public key configuration [frontend/src/router.tsx:30-31]().
- **Billing**: (Sky version) Managing payment methods and viewing credit history [frontend/src/api.ts:45-56]().

For details, see [Project and User Management UI](#8.3).

---
**Sources:**
- [frontend/src/router.tsx:1-190]()
- [frontend/src/store.ts:1-76]()
- [frontend/src/layouts/AppLayout/index.tsx:1-200]()
- [frontend/src/layouts/AppLayout/hooks.ts:14-101]()
- [frontend/src/api.ts:1-140]()
- [frontend/src/routes.ts:1-180]()
- [frontend/src/locale/en.json:1-100]()

---

