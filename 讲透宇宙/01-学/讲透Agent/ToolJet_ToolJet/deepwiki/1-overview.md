<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01_bug_report.md](.github/ISSUE_TEMPLATE/01_bug_report.md)
- [.github/ISSUE_TEMPLATE/02-feature_request.md](.github/ISSUE_TEMPLATE/02-feature_request.md)
- [.github/ISSUE_TEMPLATE/03_documentation_report.yml](.github/ISSUE_TEMPLATE/03_documentation_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/instructions/event-action-remapping.instructions.md](.github/instructions/event-action-remapping.instructions.md)
- [.version](.version)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/docs/app-builder/left-sidebar.md](docs/docs/app-builder/left-sidebar.md)
- [docs/static/img/readme/banner.png](docs/static/img/readme/banner.png)
- [docs/static/img/readme/flowchart.png](docs/static/img/readme/flowchart.png)
- [docs/static/img/v2-beta/app-builder/leftsidebar/debuggertop.png](docs/static/img/v2-beta/app-builder/leftsidebar/debuggertop.png)
- [docs/static/img/v2-beta/app-builder/leftsidebar/newdebugger.gif](docs/static/img/v2-beta/app-builder/leftsidebar/newdebugger.gif)
- [docs/static/img/v2-beta/app-builder/leftsidebar/newui.png](docs/static/img/v2-beta/app-builder/leftsidebar/newui.png)
- [frontend/.version](frontend/.version)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/AppBuilder/_hooks/useAppData.js](frontend/src/AppBuilder/_hooks/useAppData.js)
- [frontend/src/HomePage/AppCard.jsx](frontend/src/HomePage/AppCard.jsx)
- [frontend/src/HomePage/AppList.jsx](frontend/src/HomePage/AppList.jsx)
- [frontend/src/HomePage/AppMenu.jsx](frontend/src/HomePage/AppMenu.jsx)
- [frontend/src/HomePage/BlankPage.jsx](frontend/src/HomePage/BlankPage.jsx)
- [frontend/src/HomePage/Folders.jsx](frontend/src/HomePage/Folders.jsx)
- [frontend/src/HomePage/Header.jsx](frontend/src/HomePage/Header.jsx)
- [frontend/src/HomePage/HomePage.jsx](frontend/src/HomePage/HomePage.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/_components/AppModal.jsx](frontend/src/_components/AppModal.jsx)
- [frontend/src/_components/SearchBox.jsx](frontend/src/_components/SearchBox.jsx)
- [frontend/src/_services/folder.service.js](frontend/src/_services/folder.service.js)
- [frontend/src/_styles/theme.scss](frontend/src/_styles/theme.scss)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx](frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/.version](server/.version)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/helpers/layout.helper.ts](server/src/helpers/layout.helper.ts)
- [server/src/helpers/utils.helper.ts](server/src/helpers/utils.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/modules/apps/service.ts](server/src/modules/apps/service.ts)
- [server/src/modules/apps/services/app-import-export.service.ts](server/src/modules/apps/services/app-import-export.service.ts)
- [server/src/modules/apps/services/component.service.ts](server/src/modules/apps/services/component.service.ts)
- [server/src/modules/apps/services/page.service.ts](server/src/modules/apps/services/page.service.ts)
- [server/src/modules/apps/util.service.ts](server/src/modules/apps/util.service.ts)
- [server/src/modules/versions/interfaces/IUtilService.ts](server/src/modules/versions/interfaces/IUtilService.ts)
- [server/src/modules/versions/module-ref.util.ts](server/src/modules/versions/module-ref.util.ts)
- [server/src/modules/versions/repository.ts](server/src/modules/versions/repository.ts)
- [server/src/modules/versions/service.ts](server/src/modules/versions/service.ts)
- [server/src/modules/versions/services/create.service.ts](server/src/modules/versions/services/create.service.ts)
- [server/src/modules/versions/util.service.ts](server/src/modules/versions/util.service.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)
- [server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts](server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts)

</details>



ToolJet is an open-source low-code framework designed to build and deploy internal tools with minimal engineering effort. It features a drag-and-drop frontend builder for creating complex, responsive interfaces and supports integration with over 80 data sources, including databases, APIs, SaaS tools, and object storage services. The platform is currently at version `3.21.61-beta` [.version:1-1]().

For technical details on the underlying architecture, see [System Architecture](#1.1). For information on self-hosting and deployment, see [Deployment Options](#1.2).

## System Architecture

ToolJet is built on a modern stack comprising a **React** frontend and a **NestJS** backend. The system is designed to be extensible through a plugin-based architecture for data sources and internal workflows.

### High-Level Service Interaction
The following diagram bridges the high-level user actions to the underlying code entities responsible for them.

```mermaid
flowchart TD
    subgraph "Frontend Space (React)"
        [HomePage] --> |"creates app"| [appsService]
        [AppBuilder] --> |"manages data"| [useAppData]
        [useAppData] --> |"stores state"| [useStore]
        [useStore] -.-> |"Zustand Slice"| [dataQuerySlice]
    end

    subgraph "Backend Space (NestJS)"
        [AppImportExportService] --> |"manages"| [AppEntity]
        [DataSourcesUtilService] --> |"configures"| [DataSourceEntity]
        [QueryService] --> |"executes via"| [PluginSystem]
    end

    [appsService] <--> |"REST API"| [AppImportExportService]
    [dataQuerySlice] <--> |"SSE/REST"| [QueryService]
    
    subgraph "Persistence"
        [AppEntity] --- [PostgreSQL]
        [DataSourceEntity] --- [PostgreSQL]
    end
```
Sources: [frontend/src/HomePage/HomePage.jsx:5-13](), [frontend/src/AppBuilder/_hooks/useAppData.js:13-17](), [server/src/modules/apps/services/app-import-export.service.ts:4-10](), [README.md:24-51]()

### Core Components

1.  **Frontend System**: A React application using Webpack. It includes the **App Builder**, which utilizes a 43-column grid system for drag-and-drop component placement [frontend/package.json:1-176]().
2.  **Backend System**: A NestJS-based API server that handles business logic, authentication, and query execution. It uses **TypeORM** for database interactions [server/package.json:1-160]().
3.  **Plugin System**: A decoupled architecture allowing ToolJet to connect to diverse data sources via independent packages in the `plugins/` directory [frontend/package.json:50-50]().
4.  **ToolJet Database**: A built-in, low-code database interface powered by PostgREST, allowing users to manage data without external setup [README.md:28-28]().

## Key Capabilities

### App Builder & Component Library
ToolJet provides a rich set of responsive UI components. The backend service `AppImportExportService` categorizes these widgets for serialization and migration.

| Component Category | Examples | Code Reference |
| :--- | :--- | :--- |
| **Input Widgets** | `TextInput`, `NumberInput`, `DatePickerV2`, `DropdownV2` | [server/src/modules/apps/services/app-import-export.service.ts:199-215]() |
| **New Revamped** | `Table`, `Button`, `FlexContainer`, `ModalV2`, `Tabs` | [server/src/modules/apps/services/app-import-export.service.ts:144-189]() |
| **Partial Revamped**| `CodeEditor`, `PDF`, `CustomComponent` | [server/src/modules/apps/services/app-import-export.service.ts:191-197]() |

### Data Connectivity
The platform abstracts the complexity of connecting to external systems. The `QueryService` handles the execution of queries across different environments.
*   **Default Data Sources**: Includes `restapidefault`, `runjsdefault`, `runpydefault`, `tooljetdbdefault`, and `workflowsdefault` [server/src/modules/apps/services/app-import-export.service.ts:137-143]().
*   **Code Anywhere**: Support for running inline JavaScript and Python for data transformation [README.md:34-34]().

### State Management
ToolJet uses **Zustand** for global and local state management. The `useStore` hook provides access to various slices including `dataQuery`, `queryPanel`, and `queryFolders` [frontend/src/AppBuilder/_hooks/useAppData.js:65-68]().

## Edition Management

ToolJet is available in two editions, sharing a common core but differing in enterprise-grade features:

*   **Community Edition (CE)**: Includes the visual builder, ToolJet Database, and core data source integrations [README.md:26-35]().
*   **Enterprise Edition (EE) / ToolJet AI**: Adds AI-powered generation, multi-environment management (Dev/Stage/Prod), GitSync for CI/CD, and granular access control (RBAC) [README.md:37-51]().

### Codebase Versioning
The version is maintained consistently across the root, frontend, and server directories:
*   Root: `3.21.61-beta` [.version:1-1]()
*   Frontend: `3.21.61-beta` [frontend/.version:1-1]()
*   Server: `3.21.61-beta` [server/.version:1-1]()

## Navigation
*   **[System Architecture](#1.1)**: Deep dive into the frontend (React), backend (NestJS), and plugin interaction.
*   **[Deployment Options](#1.2)**: Guides for Docker, Kubernetes, Helm, and Cloud providers (AWS, GCP, Azure).

---

