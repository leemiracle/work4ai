# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/instructions/event-action-remapping.instructions.md](.github/instructions/event-action-remapping.instructions.md)
- [.version](.version)
- [frontend/.version](frontend/.version)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/AppBuilder/Widgets/DropdownV2/useMenuWidth.js](frontend/src/AppBuilder/Widgets/DropdownV2/useMenuWidth.js)
- [frontend/src/AppBuilder/_hooks/useAppData.js](frontend/src/AppBuilder/_hooks/useAppData.js)
- [frontend/src/HomePage/AppCard.jsx](frontend/src/HomePage/AppCard.jsx)
- [frontend/src/HomePage/AppList.jsx](frontend/src/HomePage/AppList.jsx)
- [frontend/src/HomePage/AppMenu.jsx](frontend/src/HomePage/AppMenu.jsx)
- [frontend/src/HomePage/BlankPage.jsx](frontend/src/HomePage/BlankPage.jsx)
- [frontend/src/HomePage/Folders.jsx](frontend/src/HomePage/Folders.jsx)
- [frontend/src/HomePage/Header.jsx](frontend/src/HomePage/Header.jsx)
- [frontend/src/HomePage/HomePage.jsx](frontend/src/HomePage/HomePage.jsx)
- [frontend/src/Oauth/Authorize.jsx](frontend/src/Oauth/Authorize.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/_components/AppModal.jsx](frontend/src/_components/AppModal.jsx)
- [frontend/src/_components/SearchBox.jsx](frontend/src/_components/SearchBox.jsx)
- [frontend/src/_helpers/routes.js](frontend/src/_helpers/routes.js)
- [frontend/src/_services/ai-onboarding.service.js](frontend/src/_services/ai-onboarding.service.js)
- [frontend/src/_services/authentication.service.js](frontend/src/_services/authentication.service.js)
- [frontend/src/_services/folder.service.js](frontend/src/_services/folder.service.js)
- [frontend/src/_styles/theme.scss](frontend/src/_styles/theme.scss)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx](frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/.version](server/.version)
- [server/data-migration-config.ts](server/data-migration-config.ts)
- [server/data-migrations/1632468258787-PopulateUserGroupsFromOrganizationRoles.ts](server/data-migrations/1632468258787-PopulateUserGroupsFromOrganizationRoles.ts)
- [server/data-migrations/1769162575826-DropdownV2MenuSize.ts](server/data-migrations/1769162575826-DropdownV2MenuSize.ts)
- [server/migrations/1625814801415-MaybeCreateExtension.ts](server/migrations/1625814801415-MaybeCreateExtension.ts)
- [server/ormconfig.ts](server/ormconfig.ts)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/scripts/create-database.ts](server/scripts/create-database.ts)
- [server/scripts/database-config-utils.ts](server/scripts/database-config-utils.ts)
- [server/scripts/drop-database.ts](server/scripts/drop-database.ts)
- [server/src/entities/app.entity.ts](server/src/entities/app.entity.ts)
- [server/src/entities/folder.entity.ts](server/src/entities/folder.entity.ts)
- [server/src/entities/user.entity.ts](server/src/entities/user.entity.ts)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/helpers/layout.helper.ts](server/src/helpers/layout.helper.ts)
- [server/src/helpers/utils.helper.ts](server/src/helpers/utils.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/modules/CRM/types/index.ts](server/src/modules/CRM/types/index.ts)
- [server/src/modules/app/constants/module-info.ts](server/src/modules/app/constants/module-info.ts)
- [server/src/modules/app/constants/modules.ts](server/src/modules/app/constants/modules.ts)
- [server/src/modules/app/loader.ts](server/src/modules/app/loader.ts)
- [server/src/modules/app/module.ts](server/src/modules/app/module.ts)
- [server/src/modules/apps/service.ts](server/src/modules/apps/service.ts)
- [server/src/modules/apps/services/app-import-export.service.ts](server/src/modules/apps/services/app-import-export.service.ts)
- [server/src/modules/apps/services/component.service.ts](server/src/modules/apps/services/component.service.ts)
- [server/src/modules/apps/services/page.service.ts](server/src/modules/apps/services/page.service.ts)
- [server/src/modules/apps/util.service.ts](server/src/modules/apps/util.service.ts)
- [server/src/modules/auth/dto/index.ts](server/src/modules/auth/dto/index.ts)
- [server/src/modules/casl/casl-ability.factory.ts](server/src/modules/casl/casl-ability.factory.ts)
- [server/src/modules/data-query-folders/ability/guard.ts](server/src/modules/data-query-folders/ability/guard.ts)
- [server/src/modules/data-query-folders/ability/index.ts](server/src/modules/data-query-folders/ability/index.ts)
- [server/src/modules/data-query-folders/constants/index.ts](server/src/modules/data-query-folders/constants/index.ts)
- [server/src/modules/data-query-folders/interfaces/IController.ts](server/src/modules/data-query-folders/interfaces/IController.ts)
- [server/src/modules/data-query-folders/interfaces/IService.ts](server/src/modules/data-query-folders/interfaces/IService.ts)
- [server/src/modules/data-query-folders/interfaces/IUtilService.ts](server/src/modules/data-query-folders/interfaces/IUtilService.ts)
- [server/src/modules/data-query-folders/types/index.ts](server/src/modules/data-query-folders/types/index.ts)
- [server/src/modules/logging/constant.ts](server/src/modules/logging/constant.ts)
- [server/src/modules/logging/module.ts](server/src/modules/logging/module.ts)
- [server/src/modules/logging/service.ts](server/src/modules/logging/service.ts)
- [server/src/modules/logging/services/typeorm-logger.service.ts](server/src/modules/logging/services/typeorm-logger.service.ts)
- [server/src/modules/versions/interfaces/IUtilService.ts](server/src/modules/versions/interfaces/IUtilService.ts)
- [server/src/modules/versions/module-ref.util.ts](server/src/modules/versions/module-ref.util.ts)
- [server/src/modules/versions/repository.ts](server/src/modules/versions/repository.ts)
- [server/src/modules/versions/service.ts](server/src/modules/versions/service.ts)
- [server/src/modules/versions/services/create.service.ts](server/src/modules/versions/services/create.service.ts)
- [server/src/modules/versions/util.service.ts](server/src/modules/versions/util.service.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)
- [server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts](server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts)

</details>



This document describes the high-level architecture of the ToolJet platform, explaining how the various systems interact to provide a low-code application development experience. The architecture focuses on the core components, their relationships, and the flow of data through the system.

## High-Level Architecture Overview

ToolJet follows a client-server architecture with a clear separation between frontend and backend systems. The application is built with modern web technologies, using React for the frontend and NestJS for the backend.

```mermaid
flowchart TD
    subgraph Client["Client Side (React/Webpack)"]
        FE["Frontend Application"]
        FE_ST["Zustand Stores"]
        FE --> |"HTTP/SSE"| BE
    end

    subgraph Server["Server Side (NestJS)"]
        BE["Backend API"]
        BE_PL["Plugin System"]
        BE_OT["OpenTelemetry"]
        BE --> DB[(PostgreSQL)]
        BE --> DS["Data Sources"]
    end

    subgraph External["External Services"]
        DS --> RESTAPI["REST APIs"]
        DS --> DBs["External Databases"]
        DS --> SaaS["SaaS Services"]
    end

    subgraph Users["User Access"]
        User["End User"] --> |"Viewer Mode"| FE
        Dev["Developer"] --> |"Editor Mode"| FE
    end
```

Sources: [frontend/package.json:1-177](), [server/package.json:1-163](), [server/src/main.ts:1-26](), [frontend/webpack.config.js:1-31]()

## Core Architecture Components

The ToolJet architecture consists of several core systems that work together:

```mermaid
flowchart LR
    subgraph "Frontend Entities"
        AppBuilder["AppBuilder.jsx"] --> WidgetManager["WidgetManager"]
        AppBuilder --> useAppData["useAppData.js"]
        AppBuilder --> Zustand["Zustand Stores"]
    end

    subgraph "Backend Entities"
        NestApp["NestApplication"] --> AppsService["AppsService"]
        NestApp --> PluginService["PluginService"]
        NestApp --> CaslFactory["AbilityService"]
    end

    Frontend <--> |"REST API / WebSockets"| Backend
    
    subgraph "Data Connectivity"
        PluginService --> QueryService["IQueryService"]
        QueryService --> SQL["Postgres/MySQL"]
        QueryService --> REST["REST API"]
    end
```

Sources: [frontend/src/AppBuilder/_hooks/useAppData.js:74-142](), [server/src/modules/apps/service.ts:1-50](), [server/src/modules/apps/services/app-import-export.service.ts:59-65](), [server/package.json:51-102]()

## Frontend Architecture

The ToolJet frontend is a React application bundled with Webpack. It uses a modular approach to separate the dashboard (app management) from the App Builder (the editor).

### Edition Management and Bootstrapping
ToolJet handles different editions (Community Edition vs Enterprise Edition) at build time using Webpack's `NormalModuleReplacementPlugin`. This swaps out standard modules with EE-specific ones if the `TOOLJET_EDITION` environment variable is set to `ee` [frontend/webpack.config.js:60-70]().

### State Management
State is managed using Zustand. The frontend utilizes multiple specialized stores:
- **`appDataStore`**: Manages global application metadata [frontend/src/App/App.jsx:28-28]().
- **`useStore`**: The primary store for the App Builder, containing slices for components, queries, and events [frontend/src/AppBuilder/_hooks/useAppData.js:13-21]().

Sources: [frontend/webpack.config.js:17-71](), [frontend/src/App/App.jsx:79-148](), [frontend/package.json:176-176]()

## Backend Architecture

The backend is a NestJS application providing RESTful APIs and background processing.

### Security and Authorization
Authorization is handled via a CASL-based system. The `AbilityService` defines permissions based on user roles and organization membership [server/src/modules/apps/services/app-import-export.service.ts:59-59](). During bootstrapping, the system ensures essential security configurations are loaded, including database initialization [server/src/helpers/bootstrap.helper.ts:1-30]().

### Plugin System
The plugin system allows ToolJet to connect to disparate data sources. Every plugin implements a standard interface to handle credential validation and query execution. The `pluginsService` manages the lifecycle of these extensions [frontend/src/HomePage/HomePage.jsx:11-11]().

### Observability
ToolJet integrates OpenTelemetry (OTEL) for distributed tracing and metrics. The `tracing.ts` file initializes the OTEL SDK, capturing instrumentation for HTTP, NestJS core, and PostgreSQL (`pg`) [server/src/otel/tracing.ts:1-50]().

Sources: [server/src/modules/apps/services/app-import-export.service.ts:59-67](), [server/src/otel/tracing.ts:1-95](), [server/src/helpers/bootstrap.helper.ts:1-30](), [server/package.json:84-95]()

## App Versioning and Lifecycle

ToolJet maintains a complex versioning system allowing for DRAFT and PUBLISHED states.

| Entity | Role |
| :--- | :--- |
| `App` | The root container for an application [server/src/entities/app.entity.ts:1-20](). |
| `AppVersion` | Holds the specific configuration (definition) for a version [server/src/entities/app_version.entity.ts:1-20](). |
| `AppImportExportService` | Handles the serialization and deserialization of app definitions for migration between environments [server/src/modules/apps/services/app-import-export.service.ts:1-80](). |

### Data Flow: App Loading
When an application is opened, the `useAppData` hook orchestrates the fetching of metadata, pages, queries, and version information [frontend/src/AppBuilder/_hooks/useAppData.js:36-110]().

```mermaid
sequenceDiagram
    participant UI as React UI
    participant Hook as useAppData.js
    participant API as NestJS API
    participant DB as PostgreSQL

    UI->>Hook: mount(appId)
    Hook->>API: GET /apps/:id
    API->>DB: query app + current_version
    DB-->>API: app data
    API-->>Hook: JSON definition
    Hook->>Hook: setQueries(), setPages()
    Hook-->>UI: ready to render
```

Sources: [frontend/src/AppBuilder/_hooks/useAppData.js:36-121](), [server/src/modules/apps/services/app-import-export.service.ts:68-80](), [server/src/entities/app_version.entity.ts:1-10]()

## Deployment and Environment Configuration

The system relies on environment variables for configuration, defined in `.env.example`. This includes database credentials, encryption keys (`LOCKBOX_MASTER_KEY`), and service URLs [/.env.example:1-50]().

The build process uses `npm run build` which triggers the NestJS compiler for the server and Webpack for the frontend [server/package.json:9-9](), [frontend/package.json:1-10]().

Sources: [/.env.example:1-50](), [server/package.json:7-50](), [frontend/webpack.config.js:112-143](), [.version:1-1]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/merging-pr.yml](.github/workflows/merging-pr.yml)
- [.github/workflows/packer-build.yml](.github/workflows/packer-build.yml)
- [.github/workflows/release-automation.yml](.github/workflows/release-automation.yml)
- [.github/workflows/render-path-suspend.yml](.github/workflows/render-path-suspend.yml)
- [.github/workflows/review-path-deploy.yml](.github/workflows/review-path-deploy.yml)
- [deploy/docker/.env.external.example](deploy/docker/.env.external.example)
- [deploy/docker/.env.internal.example](deploy/docker/.env.internal.example)
- [deploy/docker/docker-compose-db.yaml](deploy/docker/docker-compose-db.yaml)
- [deploy/docker/docker-compose.yaml](deploy/docker/docker-compose.yaml)
- [deploy/docker/play-with-docker.yml](deploy/docker/play-with-docker.yml)
- [deploy/docker/supervisord.conf](deploy/docker/supervisord.conf)
- [deploy/ec2/ee/.env](deploy/ec2/ee/.env)
- [deploy/ec2/ee/nest.service](deploy/ec2/ee/nest.service)
- [deploy/ec2/ee/setup_app](deploy/ec2/ee/setup_app)
- [deploy/ec2/ee/setup_machine.sh](deploy/ec2/ee/setup_machine.sh)
- [deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl](deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl)
- [deploy/ec2/ee/variables.pkr.hcl](deploy/ec2/ee/variables.pkr.hcl)
- [deploy/kubernetes/AKS/deployment.yaml](deploy/kubernetes/AKS/deployment.yaml)
- [deploy/kubernetes/AKS/postgrest.yaml](deploy/kubernetes/AKS/postgrest.yaml)
- [deploy/kubernetes/GKE/deployment.yaml](deploy/kubernetes/GKE/deployment.yaml)
- [deploy/kubernetes/GKE/postgrest.yaml](deploy/kubernetes/GKE/postgrest.yaml)
- [deploy/kubernetes/deployment.yaml](deploy/kubernetes/deployment.yaml)
- [deploy/kubernetes/postgrest.yaml](deploy/kubernetes/postgrest.yaml)
- [deploy/openshift/deployment.yaml](deploy/openshift/deployment.yaml)
- [deploy/openshift/postgrest.yaml](deploy/openshift/postgrest.yaml)
- [deploy/openshift/service.yaml](deploy/openshift/service.yaml)
- [docker-compose.yaml](docker-compose.yaml)
- [docker/LTS/cloud/cloud-preview.Dockerfile](docker/LTS/cloud/cloud-preview.Dockerfile)
- [docker/LTS/cloud/cloud-production.Dockerfile](docker/LTS/cloud/cloud-production.Dockerfile)
- [docker/LTS/cloud/cloud-server.Dockerfile](docker/LTS/cloud/cloud-server.Dockerfile)
- [docker/LTS/ee/ee-preview.Dockerfile](docker/LTS/ee/ee-preview.Dockerfile)
- [docker/LTS/ee/ee-production.Dockerfile](docker/LTS/ee/ee-production.Dockerfile)
- [docker/ce-entrypoint.sh](docker/ce-entrypoint.sh)
- [docker/ce-preview.Dockerfile](docker/ce-preview.Dockerfile)
- [docker/ce-production.Dockerfile](docker/ce-production.Dockerfile)
- [docker/client.Dockerfile](docker/client.Dockerfile)
- [docker/client.Dockerfile.dev](docker/client.Dockerfile.dev)
- [docker/dev-entrypoint.sh](docker/dev-entrypoint.sh)
- [docker/plugins.Dockerfile.dev](docker/plugins.Dockerfile.dev)
- [docker/pre-release/ee/ee-preview.Dockerfile](docker/pre-release/ee/ee-preview.Dockerfile)
- [docker/pre-release/ee/ee-production.Dockerfile](docker/pre-release/ee/ee-production.Dockerfile)
- [docker/server.Dockerfile](docker/server.Dockerfile)
- [docker/server.Dockerfile.dev](docker/server.Dockerfile.dev)
- [docs/docs/project-overview/release-notes.md](docs/docs/project-overview/release-notes.md)
- [docs/docs/setup/azure-container.md](docs/docs/setup/azure-container.md)
- [docs/docs/setup/choose-your-tooljet.md](docs/docs/setup/choose-your-tooljet.md)
- [docs/docs/setup/cloud-v3-migration.md](docs/docs/setup/cloud-v3-migration.md)
- [docs/docs/setup/digitalocean.md](docs/docs/setup/digitalocean.md)
- [docs/docs/setup/docker.md](docs/docs/setup/docker.md)
- [docs/docs/setup/ec2.md](docs/docs/setup/ec2.md)
- [docs/docs/setup/ecs.md](docs/docs/setup/ecs.md)
- [docs/docs/setup/env-vars.md](docs/docs/setup/env-vars.md)
- [docs/docs/setup/google-cloud-run.md](docs/docs/setup/google-cloud-run.md)
- [docs/docs/setup/helm.md](docs/docs/setup/helm.md)
- [docs/docs/setup/kubernetes-aks.md](docs/docs/setup/kubernetes-aks.md)
- [docs/docs/setup/kubernetes-eks.md](docs/docs/setup/kubernetes-eks.md)
- [docs/docs/setup/kubernetes-gke.md](docs/docs/setup/kubernetes-gke.md)
- [docs/docs/setup/kubernetes.md](docs/docs/setup/kubernetes.md)
- [docs/docs/setup/openshift.md](docs/docs/setup/openshift.md)
- [docs/docs/setup/try-tooljet.md](docs/docs/setup/try-tooljet.md)
- [docs/docs/setup/upgrade-to-v3.md](docs/docs/setup/upgrade-to-v3.md)
- [docs/docs/setup/v2-migration.md](docs/docs/setup/v2-migration.md)
- [docs/docs/versions.md](docs/docs/versions.md)
- [docs/static/img/enterprise/white-label/cloud.png](docs/static/img/enterprise/white-label/cloud.png)
- [docs/static/img/enterprise/white-label/favicon-v3.png](docs/static/img/enterprise/white-label/favicon-v3.png)
- [docs/static/img/enterprise/white-label/self-hosted.png](docs/static/img/enterprise/white-label/self-hosted.png)
- [docs/static/img/enterprise/white-label/whitelabelling.png](docs/static/img/enterprise/white-label/whitelabelling.png)
- [docs/versioned_docs/version-2.50.0-LTS/setup/choose-your-tooljet.md](docs/versioned_docs/version-2.50.0-LTS/setup/choose-your-tooljet.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/cloud-v3-migration.md](docs/versioned_docs/version-2.50.0-LTS/setup/cloud-v3-migration.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/env-vars.md](docs/versioned_docs/version-2.50.0-LTS/setup/env-vars.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/kubernetes-eks.md](docs/versioned_docs/version-2.50.0-LTS/setup/kubernetes-eks.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-v3.md](docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-v3.md)
- [docs/versioned_docs/version-2.50.0-LTS/versions.md](docs/versioned_docs/version-2.50.0-LTS/versions.md)
- [docs/versioned_docs/version-3.0.0-LTS/project-overview/release-notes.md](docs/versioned_docs/version-3.0.0-LTS/project-overview/release-notes.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/azure-container.md](docs/versioned_docs/version-3.0.0-LTS/setup/azure-container.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/choose-your-tooljet.md](docs/versioned_docs/version-3.0.0-LTS/setup/choose-your-tooljet.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/cloud-v3-migration.md](docs/versioned_docs/version-3.0.0-LTS/setup/cloud-v3-migration.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/env-vars.md](docs/versioned_docs/version-3.0.0-LTS/setup/env-vars.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-v3.md](docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-v3.md)
- [docs/versioned_docs/version-3.0.0-LTS/versions.md](docs/versioned_docs/version-3.0.0-LTS/versions.md)
- [frontend/config/entrypoint.sh](frontend/config/entrypoint.sh)
- [frontend/config/nginx.conf.template](frontend/config/nginx.conf.template)
- [frontend/src/_helpers/createWalkThrough.js](frontend/src/_helpers/createWalkThrough.js)
- [frontend/src/_helpers/websocketConnection.js](frontend/src/_helpers/websocketConnection.js)
- [plugins/packages/oracledb/lib/index.ts](plugins/packages/oracledb/lib/index.ts)
- [plugins/packages/oracledb/lib/manifest.json](plugins/packages/oracledb/lib/manifest.json)
- [plugins/packages/oracledb/lib/operations.json](plugins/packages/oracledb/lib/operations.json)
- [plugins/packages/oracledb/lib/types.ts](plugins/packages/oracledb/lib/types.ts)
- [plugins/packages/oracledb/package.json](plugins/packages/oracledb/package.json)
- [plugins/packages/saphana/lib/operations.json](plugins/packages/saphana/lib/operations.json)
- [server/dev-entrypoint.sh](server/dev-entrypoint.sh)
- [server/scripts/boot.sh](server/scripts/boot.sh)
- [server/src/modules/workflows/interfaces/IPythonExecutorService.ts](server/src/modules/workflows/interfaces/IPythonExecutorService.ts)
- [server/src/modules/workflows/services/python-executor.service.ts](server/src/modules/workflows/services/python-executor.service.ts)
- [server/test/__fixtures__/workflow-executions.e2e-spec/WorkflowExecutionsController-e2e_3503405050/POST_3023114725/api_946514567/workflow_executions_2032654626/JavaScript-bundle-execution_2091400232/should-execute-workflow-with-REST-API-query-using-NPM-packages-in-template-expressions_3250685822/recording.har](server/test/__fixtures__/workflow-executions.e2e-spec/WorkflowExecutionsController-e2e_3503405050/POST_3023114725/api_946514567/workflow_executions_2032654626/JavaScript-bundle-execution_2091400232/should-execute-workflow-with-REST-API-query-using-NPM-packages-in-template-expressions_3250685822/recording.har)
- [server/test/__fixtures__/workflow-executions.e2e-spec/WorkflowExecutionsController-e2e_3503405050/POST_3023114725/api_946514567/workflow_executions_2032654626/query-node-execution_2943925427/should-execute-workflow-with-REST-API-query-node_847804168/recording.har](server/test/__fixtures__/workflow-executions.e2e-spec/WorkflowExecutionsController-e2e_3503405050/POST_3023114725/api_946514567/workflow_executions_2032654626/query-node-execution_2943925427/should-execute-workflow-with-REST-API-query-node_847804168/recording.har)

</details>



This document details the various deployment strategies for ToolJet, ranging from containerized solutions like Docker and Kubernetes to platform-specific options like AWS EC2, Google Cloud Run, and Azure Container Apps. It covers the technical implementation of Dockerfiles, environment configuration, and automated build pipelines.

## Deployment Overview

ToolJet supports multiple deployment architectures to accommodate community and enterprise needs. The system is fundamentally composed of a NestJS backend, a React frontend, a PostgREST proxy for the internal ToolJet Database, and a Redis instance for caching and real-time features.

### System Components Flow
```mermaid
flowchart TD
    subgraph "Client Tier"
        [Browser] -- "HTTP/WS" --> [TJ_Server]
    end

    subgraph "Application Tier"
        direction TB
        [TJ_Server] -- "Entrypoint" --> [entrypoint_sh]
        [entrypoint_sh] -- "Starts" --> [NestJS_App]
        [NestJS_App] -- "Proxy" --> [PGRST_Binary]
    end

    subgraph "Data Tier"
        [NestJS_App] -- "TypeORM" --> [PG_App]
        [NestJS_App] -- "BullMQ" --> [Redis]
        [PGRST_Binary] -- "REST" --> [PG_TJ_DB]
    end

    [entrypoint_sh]:::file
    [NestJS_App]:::code
    [PGRST_Binary]:::file

    classDef file stroke-dasharray: 5 5
    classDef code font-weight:bold
```

Sources: [docker/server.Dockerfile:101-101](), [docker/LTS/ee/ee-production.Dockerfile:203-207](), [docker-compose.yaml:34-62]()

## Docker Deployment

Docker is the primary deployment method for both Community Edition (CE) and Enterprise Edition (EE). ToolJet provides pre-built images for production and preview environments.

### Edition-Specific Dockerfiles
ToolJet maintains separate Dockerfiles for different editions and environments:
- **Community Edition (Production)**: Uses `docker/ce-production.Dockerfile` [.github/workflows/docker-release.yml:52-52]().
- **Enterprise Edition (LTS)**: Uses `docker/LTS/ee/ee-production.Dockerfile`. This edition includes advanced features like `nsjail` for Python sandboxing and specialized build arguments like `CUSTOM_GITHUB_TOKEN` [.github/workflows/docker-release.yml:148-148](), [docker/LTS/ee/ee-production.Dockerfile:56-60]().
- **Preview Environments**: Used for PR reviews and testing, such as `docker/ce-preview.Dockerfile` which bundles PostgreSQL, Redis, and PostgREST into a single container using `supervisord` [docker/ce-preview.Dockerfile:103-120]().
- **Development**: Uses `docker/server.Dockerfile.dev` and `docker/client.Dockerfile.dev` [docker-compose.yaml:18-37]().

### Docker Compose Configuration
The `docker-compose.yaml` orchestrates the core services. For production, ToolJet recommends two patterns:
1. **In-built PostgreSQL**: Uses the official `postgres:13` image [docker-compose.yaml:90-90]().
2. **External PostgreSQL**: Recommended for managed services like AWS RDS or Google Cloud SQL [docs/docs/setup/docker.md:97-98]().

| Service | Image/Dockerfile | Role |
| :--- | :--- | :--- |
| `server` | `docker/server.Dockerfile` | Main NestJS API and plugin execution [docker-compose.yaml:37-39]() |
| `client` | `docker/client.Dockerfile` | React frontend assets [docker-compose.yaml:18-20]() |
| `plugins` | `docker/plugins.Dockerfile.dev` | Development watcher for marketplace plugins [docker-compose.yaml:7-9]() |
| `postgrest`| `postgrest/postgrest:v12.2.0`| REST API for ToolJet Database [docker-compose.yaml:80-80]() |
| `redis` | `redis:7-alpine` | Caching and BullMQ job management [docker-compose.yaml:66-66]() |

Sources: [docker-compose.yaml:1-103](), [docker/server.Dockerfile:1-101](), [docs/docs/setup/docker.md:22-32]()

## AWS EC2 Deployment (Packer)

ToolJet utilizes HashiCorp Packer to build Amazon Machine Images (AMI) for Enterprise Edition releases. The process is automated via GitHub Actions when a release is published [.github/workflows/packer-build.yml:4-5]().

### AMI Build Pipeline
The workflow `packer-build.yml` automates the creation of Ubuntu-based AMIs:
1. **Initialization**: Runs `packer init` in `deploy/ec2/ee` [.github/workflows/packer-build.yml:81-81]().
2. **Provisioning**: Executes `setup_machine.sh` to install system dependencies including Node.js 22.15.1, PostgreSQL client, and Oracle Instant Client [.github/workflows/packer-build.yml:99-99](), [docker/server.Dockerfile:51-59]().
3. **Service Management**: Configures systemd units for the NestJS server and PostgREST proxy.

Sources: [.github/workflows/packer-build.yml:1-138](), [deploy/ec2/ee/setup_machine.sh:1-163](), [deploy/ec2/ee/variables.pkr.hcl:1-33]()

## Kubernetes and Helm

ToolJet supports Kubernetes deployment (GKE, AKS, EKS) via standard manifests and Helm charts.

- **Deployment Structure**: Defined in `deploy/kubernetes/deployment.yaml`.
- **Statelessness**: The NestJS server is designed to be stateless, allowing horizontal scaling. Session management is handled via `SECRET_KEY_BASE` for cookie encryption [docs/docs/setup/env-vars.md:26-27]().
- **Database Connectivity**: Supports `DATABASE_URL` and `TOOLJET_DB_URL` formats for easier integration with K8s secrets [docs/docs/setup/env-vars.md:52-54]().

Sources: [deploy/kubernetes/deployment.yaml:1-50](), [docs/docs/setup/kubernetes.md:1-20](), [docs/docs/setup/env-vars.md:107-109]()

## Environment Configuration

ToolJet requires specific environment variables for security, encryption, and database connectivity.

### Essential Variables
| Variable | Description | Source |
| :--- | :--- | :--- |
| `TOOLJET_HOST` | The public URL of the ToolJet client (e.g., `https://app.tooljet.com`) | [docs/docs/setup/env-vars.md:18-18]() |
| `LOCKBOX_MASTER_KEY` | 32-byte hex string used to encrypt datasource credentials | [docs/docs/setup/env-vars.md:22-22]() |
| `SECRET_KEY_BASE` | 64-byte hex string for session cookie encryption | [docs/docs/setup/env-vars.md:26-26]() |
| `PG_HOST` / `PG_DB` | Primary PostgreSQL database credentials | [docs/docs/setup/env-vars.md:41-45]() |
| `PGRST_JWT_SECRET` | JWT secret for PostgREST authentication | [docs/docs/setup/env-vars.md:97-97]() |

### Edition Control
The `TOOLJET_EDITION` variable (defaults to `ce`) determines which features and modules are loaded at runtime [docker-compose.yaml:56-56](). In EE Dockerfiles, this is explicitly set to `ee` [docker/LTS/ee/ee-production.Dockerfile:91-91]().

Sources: [docs/docs/setup/env-vars.md:1-150](), [docker/server.Dockerfile:45-46]()

## Plugin Management and CLI

ToolJet uses a modular plugin architecture. Plugins are built during the Docker image construction to ensure all dependencies are resolved.

- **Build Logic**: The `server.Dockerfile` copies plugin source, installs dependencies, and runs the build command before pruning dev dependencies [docker/server.Dockerfile:15-20]().
- **Development Mode**: Setting `ENABLE_MARKETPLACE_DEV_MODE=true` allows developers to build and test plugins locally [docs/docs/setup/env-vars.md:80-80]().
- **CLI**: The ToolJet CLI is used to manage the plugin lifecycle (create, install, delete) as part of the marketplace system.

Sources: [docker/server.Dockerfile:14-21](), [docs/docs/setup/env-vars.md:74-80]()

## Migration and Upgrades

### ToolJet 3.0 Migration
Upgrading to version 3.0 involves breaking changes, particularly regarding dynamic component name references and the removal of deprecated features like the old Kanban Board [docs/docs/setup/upgrade-to-v3.md:6-12](), [docs/docs/setup/upgrade-to-v3.md:151-153]().

### Submodule Management (EE)
Enterprise Edition builds rely on submodules (`frontend/ee` and `server/ee`). The build pipeline includes logic to automatically merge submodule PRs and update SHAs in the base repository when a main PR is closed [.github/workflows/merging-pr.yml:8-40](), [.github/workflows/merging-pr.yml:59-62]().

Sources: [docs/docs/setup/upgrade-to-v3.md:1-180](), [.github/workflows/merging-pr.yml:1-125]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/_helpers/appUtils.js](frontend/src/_helpers/appUtils.js)
- [frontend/src/_helpers/utils.js](frontend/src/_helpers/utils.js)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)

</details>



The ToolJet Frontend System is a React-based application architecture that provides the user interface for building, managing, and viewing low-code applications. This document outlines the core architecture, component system, and styling approach that power the ToolJet frontend experience.

## Architecture Overview

The ToolJet frontend is built on React `18.2.0` [frontend/package.json:104]() and follows a component-based architecture with centralized state management using `zustand` [frontend/package.json:181](). It implements a visual app building paradigm where users can drag and drop components onto a canvas, configure their properties, and connect them to data sources.

### Natural Language to Code Entity Mapping

The following diagram bridges system concepts to their specific implementation entities in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Builder["App Builder"]
        Dash["Management Dashboard"]
        State["Application State"]
        Resolver["Expression Resolver"]
        Environment["Edition Management"]
    end

    subgraph "Code Entity Space"
        AppBuilderJS["AppBuilder.jsx"]
        HomePageJS["HomePage/index.jsx"]
        CurrentStateStore["_stores/currentStateStore.js"]
        ResolveReferences["_helpers/utils.js:resolveReferences"]
        NormalModuleReplacementPlugin["webpack.config.js:NormalModuleReplacementPlugin"]
    end

    Builder --- AppBuilderJS
    Dash --- HomePageJS
    State --- CurrentStateStore
    Resolver --- ResolveReferences
    Environment --- NormalModuleReplacementPlugin
```

Sources:
- [frontend/src/App/App.jsx:8-18]()
- [frontend/src/_helpers/utils.js:195-202]()
- [frontend/webpack.config.js:60-70]()
- [frontend/package.json:181]()

## Core Frontend Subsystems

The frontend is divided into several specialized modules, each handled in detail by child pages.

### App Builder
The central editor interface where users build applications. It manages the application structure, page management, and real-time collaboration via `yjs` [frontend/package.json:174]() and `y-websocket` [frontend/package.json:173]().
For details, see [App Builder](#2.1).

### Component Library
ToolJet uses a `WidgetManager` [frontend/src/_helpers/appUtils.js:5]() to handle the UI component library. The library includes built-in components defined in `componentTypes` [frontend/src/_helpers/appUtils.js:5]() and supports dynamic metadata building via `buildComponentMetaDefinition` [frontend/src/_helpers/appUtils.js:191]().
For details, see [Component Library](#2.2).

### App Management Dashboard
The `HomePage` component [frontend/src/App/App.jsx:8]() serves as the entry point for users to organize apps into folders, manage workspace settings, and handle app import/export flows. It includes specialized views like `SwitchWorkspacePage` [frontend/src/App/App.jsx:18]().
For details, see [App Management Dashboard](#2.3).

### Workflows Editor
A specialized interface for building backend automation logic, featuring an execution engine that uses Server-Sent Events (SSE) via `@microsoft/fetch-event-source` [frontend/package.json:22]().
For details, see [Workflows Editor](#2.4).

### ToolJet Database UI
The built-in interface for managing the internal ToolJet Database [frontend/src/App/App.jsx:9](). It provides a table browser and query editor for managing PostgREST-backed data.
For details, see [ToolJet Database UI](#2.5).

## Component Rendering and Resolution

ToolJet implements a powerful system for resolving dynamic values and binding data. The `resolveReferences` function [frontend/src/_helpers/utils.js:195]() is the core engine that evaluates JavaScript expressions wrapped in double curly braces `{{ }}`.

### Expression Evaluation Flow

The system uses a scoped `Function` constructor to evaluate code while providing access to the application state (queries, components, globals, etc.) [frontend/src/_helpers/utils.js:104-122]().

```mermaid
flowchart LR
    Input["String with '{{queries.getData.data}}'"] --> Regex["Regex Match: /\\{\\{.+?\\}\\}/g"]
    Regex --> resolveCode["resolveCode()"]
    resolveCode --> NativeEval["Function(variables, components, queries, ...)"]
    NativeEval --> State["currentStateStore"]
    State --> Result["Resolved Value"]
```

Sources:
- [frontend/src/_helpers/utils.js:93-146]()
- [frontend/src/_helpers/utils.js:147-169]()

## Build and Styling Approach

### Build System
The project uses `webpack` [frontend/webpack.config.js:112]() with a configuration that handles environment-specific builds (CE vs EE vs Cloud). A `NormalModuleReplacementPlugin` is used to swap restricted modules (e.g., `@ee/` or `@cloud/`) with an `emptyModule` for the Community Edition [frontend/webpack.config.js:60-70]().

### Styling
ToolJet employs a combination of:
- **Sass (SCSS):** Global themes and component-specific styles [frontend/src/App/App.jsx:21]().
- **Tailwind CSS:** For utility-first styling [frontend/package.json:164]().
- **UI Primitives:** Integration with `react-bootstrap` [frontend/package.json:113]() and `@radix-ui/react-*` primitives [frontend/package.json:24-42]().

Sources:
- [frontend/webpack.config.js:1-112]()
- [frontend/package.json:24-47, 164]()
- [frontend/src/App/App.jsx:21-24]()

## Frontend State Stores

State management is centralized using `zustand`. The system maintains several specialized stores to ensure high performance and reactive updates.

| Store Name | Primary Responsibility | Code Entity |
| :--- | :--- | :--- |
| **App Data Store** | App metadata and global configuration | `useAppDataStore` [frontend/src/_helpers/utils.js:8]() |
| **Current State Store** | Runtime values of components and queries | `state` (passed to resolver) [frontend/src/_helpers/utils.js:209]() |
| **Keyboard Shortcut Store** | Global hotkey management | `useKeyboardShortcutStore` [frontend/src/_helpers/utils.js:12]() |

Sources:
- [frontend/src/_helpers/utils.js:8-12]()
- [frontend/package.json:181]()

---
*For more information on specific frontend areas, please navigate to the child pages listed in the sidebar.*

---

# Page: App Builder

# App Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/AppBuilder/AppBuilder.jsx](frontend/src/AppBuilder/AppBuilder.jsx)
- [frontend/src/AppBuilder/Header/EditAppName.jsx](frontend/src/AppBuilder/Header/EditAppName.jsx)
- [frontend/src/AppBuilder/Header/EditorHeader.jsx](frontend/src/AppBuilder/Header/EditorHeader.jsx)
- [frontend/src/AppBuilder/Header/HeaderActions.jsx](frontend/src/AppBuilder/Header/HeaderActions.jsx)
- [frontend/src/AppBuilder/Header/LifecycleCTAButton.jsx](frontend/src/AppBuilder/Header/LifecycleCTAButton.jsx)
- [frontend/src/AppBuilder/Header/LockedBranchBanner.jsx](frontend/src/AppBuilder/Header/LockedBranchBanner.jsx)
- [frontend/src/AppBuilder/Header/RightTopHeaderButtons/RightTopHeaderButtons.jsx](frontend/src/AppBuilder/Header/RightTopHeaderButtons/RightTopHeaderButtons.jsx)
- [frontend/src/AppBuilder/Header/ToggleLayoutButtons.jsx](frontend/src/AppBuilder/Header/ToggleLayoutButtons.jsx)
- [frontend/src/AppBuilder/Header/styles/style.scss](frontend/src/AppBuilder/Header/styles/style.scss)
- [frontend/src/AppBuilder/QueryManager/QueryManager.jsx](frontend/src/AppBuilder/QueryManager/QueryManager.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentConfigurationTab/ComponentConfigurationTab.jsx](frontend/src/AppBuilder/RightSideBar/ComponentConfigurationTab/ComponentConfigurationTab.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPageMenu.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPageMenu.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPagePopup.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPagePopup.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/DeletePageConfirmationModal.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/DeletePageConfirmationModal.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageGroupItem.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageGroupItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageMenuItem.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageMenuItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageOptions.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageOptions.jsx)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/style.scss](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/style.scss)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageSettings.jsx](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageSettings.jsx)
- [frontend/src/AppBuilder/RightSideBar/RightSidebarToggle.jsx](frontend/src/AppBuilder/RightSideBar/RightSidebarToggle.jsx)
- [frontend/src/AppBuilder/RightSideBar/rightSidebarToggle.scss](frontend/src/AppBuilder/RightSideBar/rightSidebarToggle.scss)
- [frontend/src/AppBuilder/Viewer/PreviewSettings.jsx](frontend/src/AppBuilder/Viewer/PreviewSettings.jsx)
- [frontend/src/AppBuilder/Viewer/Viewer.jsx](frontend/src/AppBuilder/Viewer/Viewer.jsx)
- [frontend/src/AppBuilder/_helpers/createWalkThrough.js](frontend/src/AppBuilder/_helpers/createWalkThrough.js)
- [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js](frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js)
- [frontend/src/HomePage/BasicPlanMigrationBanner/BasicPlanMigrationBanner.jsx](frontend/src/HomePage/BasicPlanMigrationBanner/BasicPlanMigrationBanner.jsx)
- [frontend/src/HomePage/BasicPlanMigrationBanner/BasicPlanMigrationBanner.scss](frontend/src/HomePage/BasicPlanMigrationBanner/BasicPlanMigrationBanner.scss)
- [frontend/src/OrganizationSettingsPage/index.jsx](frontend/src/OrganizationSettingsPage/index.jsx)
- [frontend/src/_hooks/useIsAiBlockedOnDefaultBranch.js](frontend/src/_hooks/useIsAiBlockedOnDefaultBranch.js)
- [frontend/src/_styles/locked-branch-banner.scss](frontend/src/_styles/locked-branch-banner.scss)
- [frontend/src/_styles/pages-sidebar.scss](frontend/src/_styles/pages-sidebar.scss)
- [frontend/src/_styles/versions.scss](frontend/src/_styles/versions.scss)
- [frontend/src/_ui/AvatarGroup/index.jsx](frontend/src/_ui/AvatarGroup/index.jsx)
- [frontend/src/_ui/AvatarGroup/styles.scss](frontend/src/_ui/AvatarGroup/styles.scss)
- [frontend/src/_ui/Breadcrumbs/index.jsx](frontend/src/_ui/Breadcrumbs/index.jsx)
- [frontend/src/_ui/Header/index.jsx](frontend/src/_ui/Header/index.jsx)
- [frontend/src/_ui/Layout/index.jsx](frontend/src/_ui/Layout/index.jsx)
- [frontend/src/_ui/WorkspaceGitCTA/index.jsx](frontend/src/_ui/WorkspaceGitCTA/index.jsx)
- [frontend/src/_ui/WorkspaceLockedBanner/index.jsx](frontend/src/_ui/WorkspaceLockedBanner/index.jsx)
- [server/data-migrations/1762517351039-PopulateOIDCCustomScopes.ts](server/data-migrations/1762517351039-PopulateOIDCCustomScopes.ts)
- [server/data-migrations/1762960587101-AddGroupSyncEnabledToSAMLConfigs.ts](server/data-migrations/1762960587101-AddGroupSyncEnabledToSAMLConfigs.ts)
- [server/src/entities/sso_config.entity.ts](server/src/entities/sso_config.entity.ts)
- [server/src/modules/organization-themes/constants/index.ts](server/src/modules/organization-themes/constants/index.ts)
- [server/src/modules/organization-themes/dto/index.ts](server/src/modules/organization-themes/dto/index.ts)
- [server/test/modules/apps/unit/apps-module-ability.spec.ts](server/test/modules/apps/unit/apps-module-ability.spec.ts)

</details>



The App Builder is the central editor interface in ToolJet where users create and modify applications. It provides a visual development environment with drag-and-drop functionality, component configuration, and data source integration capabilities.

For details on the design area, see [Canvas and Drag-and-Drop System](#2.1.1).
For details on configuring components, see [Inspector Panel](#2.1.2).
For details on writing logic and expressions, see [Code Editor](#2.1.3).

## Architecture Overview

The App Builder is a React-based single-page application. The core logic resides in `AppBuilder.jsx`, which orchestrates the layout, state initialization, and collaboration features. It leverages a modular slice-based state management system using Zustand.

```mermaid
graph TD
    subgraph "AppBuilder.jsx [frontend/src/AppBuilder/AppBuilder.jsx]"
        Header["EditorHeader [frontend/src/AppBuilder/Header/EditorHeader.jsx]"]
        Main["Main Layout"]
        Main --> LeftSidebar["LeftSidebar"]
        Main --> Canvas["AppCanvas"]
        Main --> RightSidebar["RightSidebar"]
        Main --> QueryPanel["QueryPanel"]
    end
    
    subgraph "State Management [frontend/src/AppBuilder/_stores/store.js]"
        AppSlice["appSlice"]
        CompSlice["componentsSlice"]
        QuerySlice["queryPanelSlice"]
        ResolvedSlice["resolvedSlice"]
        PageMenuSlice["pageMenuSlice [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js]"]
    end

    AppBuilder --> useAppData["useAppData hook [frontend/src/AppBuilder/_hooks/useAppData.js]"]
    useAppData --> AppService["appService [frontend/src/_services/app.service.js]"]
    AppBuilder --> Collaboration["Real-time Cursors"]
```

Sources: [frontend/src/AppBuilder/AppBuilder.jsx:1-84](), [frontend/src/AppBuilder/_hooks/useAppData.js:74-142](), [frontend/src/AppBuilder/_stores/store.js:1-50](), [frontend/src/AppBuilder/Header/EditorHeader.jsx:18-39]()

## Core Modules

### App Loading and Data Fetching
The `useAppData` hook is the primary entry point for hydrating the App Builder state. It fetches the application definition, pages, queries, and versioning metadata from the backend. It also handles snake_case to camelCase normalization for cross-cutting query options to ensure consistency between the editor and viewer modes.

Sources: [frontend/src/AppBuilder/_hooks/useAppData.js:59-142](), [frontend/src/AppBuilder/_hooks/useAppData.js:334-400]()

### Page and Navigation Management
ToolJet supports multi-page applications and complex navigation structures. The `pageMenuSlice.js` manages the state for page operations, including visibility, disabling pages, and header/footer toggles. 

- **Page Actions**: Managed via functions like `addNewPage`, `updatePageName`, and `updatePageHandle` [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js:52-95]().
- **UI Components**: The `PageSettings.jsx` component provides the interface for managing pages, including a `SortableTree` for navigation groups and `PageMenuItem` for individual page properties [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageSettings.jsx:99-120]().
- **Nav Items**: Pages can be of different types: `default`, `app` (linked ToolJet app), `url` (external link), or `custom` [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/PageMenuItem.jsx:22-27]().

Sources: [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js:68-97](), [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageSettings.jsx:32-56](), [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPagePopup.jsx:47-75]()

### Versioning and Git Sync
Applications are versioned, and the editor provides controls to manage the development lifecycle.
- **Editor Header**: Contains the `VersionManagerDropdown` and `BranchDropdown` for switching between versions and git branches [frontend/src/AppBuilder/Header/EditorHeader.jsx:89-102]().
- **App Renaming**: Handled by `EditAppName.jsx`, which enforces restrictions based on Git sync status (e.g., renames are disabled on default branches to prevent direct commits to main) [frontend/src/AppBuilder/Header/EditAppName.jsx:31-40]().

Sources: [frontend/src/AppBuilder/Header/EditorHeader.jsx:91-97](), [frontend/src/AppBuilder/Header/EditAppName.jsx:53-74]()

### Viewer Mode
The `Viewer.jsx` component provides the runtime environment for the application. It shares the same underlying `AppCanvas` as the editor but strips away editing controls. It handles maintenance mode checks and layout toggling between mobile and desktop based on the device width [frontend/src/AppBuilder/Viewer/Viewer.jsx:132-138]().

Sources: [frontend/src/AppBuilder/Viewer/Viewer.jsx:20-78](), [frontend/src/AppBuilder/Viewer/Viewer.jsx:146-155]()

## System Entity Mapping

This diagram bridges the visual interface names to the underlying database entities and service classes.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        App["Application"]
        Ver["App Version"]
        Pg["Page"]
        Comp["Widget / Component"]
        Qry["Query"]
    end

    subgraph "Code Entity Space"
        AppEntity["App Entity [server/src/entities/app.entity.ts]"]
        VerEntity["AppVersion Entity [server/src/entities/app_version.entity.ts]"]
        PgEntity["Page Entity [server/src/entities/page.entity.ts]"]
        CompEntity["Component Entity [server/src/entities/component.entity.ts]"]
        QryEntity["DataQuery Entity [server/src/entities/data_query.entity.ts]"]
        
        AppUtil["AppsUtilService [server/src/modules/apps/util.service.ts]"]
        VerUtil["VersionUtilService [server/src/modules/versions/util.service.ts]"]
        PageSlice["pageMenuSlice [frontend/src/_stores/slices/pageMenuSlice.js]"]
    end

    App -.-> AppEntity
    Ver -.-> VerEntity
    Pg -.-> PageSlice
    Comp -.-> CompEntity
    Qry -.-> QryEntity
    
    AppEntity --- AppUtil
    VerEntity --- VerUtil
```

Sources: [server/src/modules/apps/util.service.ts:57-74](), [server/src/modules/versions/util.service.ts:29-38](), [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js:68-97]()

## Real-time Collaboration

ToolJet includes a cursor-based collaboration system that allows multiple developers to see each other's presence within the App Builder.

- **Presence Tracking**: Uses WebSockets to broadcast mouse coordinates and active component selections.
- **Conflict Avoidance**: While multiple users can view an app, certain metadata updates (like app name changes) are synchronized via the `updateTimestampForAppVersion` helper to manage concurrency.
- **Auto-save**: Changes to page properties and application definitions are automatically persisted to the backend via `savePageChanges` [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js:29-44]().

Sources: [server/src/helpers/utils.helper.ts:190-197](), [frontend/src/AppBuilder/AppBuilder.jsx:50-84](), [frontend/src/AppBuilder/_stores/slices/pageMenuSlice.js:29-44]()

## Import and Export
The `AppImportExportService` handles the portability of ToolJet applications. It manages the complex mapping of resource IDs when an application is moved between workspaces or instances.

| Resource Mapping | Entity Property | Role |
| :--- | :--- | :--- |
| `co_relation_id` | `App` | Stable ID across branches/clones |
| `module_reference_id` | `AppVersion` | Stable ID for module pinning across instances |
| `targetCorelationId` | `Page` | Links a navigation item to a specific app corelation ID [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPagePopup.jsx:112-118]() |

Sources: [server/src/modules/apps/services/app-import-export.service.ts:58-70](), [server/src/modules/versions/module-ref.util.ts:10-35](), [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/AddNewPagePopup.jsx:112-118]()

---

# Page: Canvas and Drag-and-Drop System

# Canvas and Drag-and-Drop System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/dynamic-height-info.svg](frontend/assets/images/dynamic-height-info.svg)
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx](frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx](frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss](frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss)
- [frontend/src/AppBuilder/AppCanvas/Container.jsx](frontend/src/AppBuilder/AppCanvas/Container.jsx)
- [frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx](frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.css](frontend/src/AppBuilder/AppCanvas/Grid/Grid.css)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx](frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js](frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js](frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js](frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js](frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js)
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx](frontend/src/AppBuilder/AppCanvas/Selecto.jsx)
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx](frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx)
- [frontend/src/AppBuilder/AppCanvas/appCanvas.scss](frontend/src/AppBuilder/AppCanvas/appCanvas.scss)
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js](frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js)
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js](frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js)
- [frontend/src/AppBuilder/AppCanvas/selecto.scss](frontend/src/AppBuilder/AppCanvas/selecto.scss)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/Listview.jsx](frontend/src/AppBuilder/Widgets/Listview/Listview.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx](frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx](frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx)
- [frontend/src/AppBuilder/_stores/slices/appSlice.js](frontend/src/AppBuilder/_stores/slices/appSlice.js)
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js](frontend/src/AppBuilder/_stores/slices/gridSlice.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js)
- [frontend/src/_components/ConfigHandleButton.jsx](frontend/src/_components/ConfigHandleButton.jsx)
- [frontend/src/_components/_styles/config-handle-button.scss](frontend/src/_components/_styles/config-handle-button.scss)
- [frontend/src/_hooks/useDynamicHeight.jsx](frontend/src/_hooks/useDynamicHeight.jsx)
- [frontend/src/_stores/gridStore.js](frontend/src/_stores/gridStore.js)

</details>



The Canvas and Drag-and-Drop System is the core visual editor interface of ToolJet that allows users to build applications by placing, positioning, and configuring UI components. It manages a complex coordinate system based on a 43-column grid, handles real-time layout reflow for dynamic-height widgets, and coordinates selection and movement via `react-dnd` and `react-moveable`.

## Overview

The Canvas System provides a visual workspace where users can drag widgets from the Component Library and position them on a grid. The system supports both desktop and mobile layouts, allowing developers to create responsive applications.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Canvas Core"
        AppCanvas["AppCanvas.jsx"] --> Grid["Grid.jsx"]
        AppCanvas --> Container["Container.jsx"]
        Grid --> Moveable["react-moveable"]
    end
    
    subgraph "Widget Pipeline"
        Container --> WidgetWrapper["WidgetWrapper.jsx"]
        WidgetWrapper --> RenderWidget["RenderWidget.jsx"]
        RenderWidget --> Component["Actual Widget Component"]
    end
    
    subgraph "State & Reflow"
        GridSlice["gridSlice.js (Zustand)"] -- "temporaryLayouts" --> WidgetWrapper
        ReflowEngine["dynamicHeightReflow.js"] -- "buildReflowPatch" --> GridSlice
        ComponentsSlice["componentsSlice.js"] -- "canonical layouts" --> WidgetWrapper
    end
    
    Grid -- "drag/resize events" --> ReflowEngine
```

Sources:
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:1-153]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:1-150]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:30-100]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:1-48]()

## Grid System and Layout

The ToolJet canvas uses a fixed-column grid system for positioning components.

### Grid Configuration
- **Column Count**: The canvas is divided into 43 columns, defined by the `NO_OF_GRIDS` constant [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js:10]().
- **Grid Height**: The vertical unit of measurement is 10 pixels, defined by the `GRID_HEIGHT` constant [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:77]().
- **Snapping**: Positions are snapped to the nearest grid unit during drag-and-drop operations using the `snapToGrid` utility, which rounds horizontal positions to `canvasWidth / 43` and vertical positions to multiples of 10 [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:22-28]().

### Coordinate System Mapping
Components store layout data for multiple breakpoints (desktop/mobile). Each layout object contains:
- `top`: Vertical position in pixels.
- `left`: Horizontal position in grid units (0-42).
- `width`: Width in grid units.
- `height`: Height in pixels.

Sources:
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js:1-20]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:77-110]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:22-28]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:150-170]()

## Dynamic Height Reflow Engine

ToolJet features a dynamic height system where components (like Tables, ListViews, or TextAreas) can grow based on their content, pushing down components below them to prevent overlap.

### Reflow Process
1. **Measurement**: When a widget's content changes, its height is measured in the DOM.
2. **Scheduling**: The `scheduleReflow` function in `gridSlice.js` batches these requests using `requestAnimationFrame` to prevent layout thrashing [frontend/src/AppBuilder/_stores/slices/gridSlice.js:56-71]().
3. **Reflow Calculation**: The engine in `dynamicHeightReflow.js` calculates a "patch" of temporary layout overrides. If a component grows, it identifies "blockers" (widgets canonically below it that horizontally overlap) and shifts their `top` position [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js:25-52]().
4. **Temporary Layouts**: These overrides are stored in `temporaryLayouts` within the `gridSlice` [frontend/src/AppBuilder/_stores/slices/gridSlice.js:38]().

### Widget Wrapper Pipeline
The `WidgetWrapper` acts as a middleware that intercepts the canonical layout from the store and merges it with `temporaryLayouts` before rendering the actual widget [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:78-81]().

### Data Flow: Natural Language to Code Entities

```mermaid
sequenceDiagram
    participant W as "Widget Component"
    participant S as "scheduleReflow (gridSlice.js)"
    participant E as "buildReflowPatch (dynamicHeightReflow.js)"
    participant GS as "temporaryLayouts (gridSlice.js)"
    participant WW as "WidgetWrapper.jsx"

    W->>S: "Content height changed"
    S->>E: "flushReflows()"
    E->>E: "Calculate new T.top based on blockers"
    E->>GS: "setTemporaryLayouts(patch)"
    GS->>WW: "Re-render triggered by Zustand"
    WW->>WW: "merge(canonicalLayout, temporaryLayout)"
    WW->>W: "Render with new top/height"
```

Sources:
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:50-100]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:77-100]()
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js:1-150]()

## Drag-and-Drop Implementation

The system integrates `react-dnd` for dragging new widgets into the canvas and `react-moveable` for manipulating existing components.

### Dragging New Components
- **Source**: Components dragged from the sidebar use `react-dnd`.
- **Ghost Preview**: The `useDropVirtualMoveableGhost` hook manages a virtual ghost element that follows the cursor, providing a preview of the widget's landing spot [frontend/src/AppBuilder/AppCanvas/Container.jsx:86-140]().
- **Drop Handling**: The `addNewWidgetToTheEditor` function in `appCanvasUtils.js` generates a new component definition, including a unique UUID, default properties, and layout coordinates based on the drop position [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:31-169]().

### Moveable Integration
The `Grid.jsx` component renders the `Moveable` overlay when components are selected [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:3-4]().
- **Handles**: Supports 8-direction resizing handles (`nw`, `n`, `ne`, `w`, `e`, `sw`, `s`, `se`) [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:72-75]().
- **Guidelines**: Alignment is aided by `elementGuidelines`, which provide visual snapping cues relative to other components on the canvas [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:151]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:1-150]()
- [frontend/src/AppBuilder/AppCanvas/Container.jsx:92-140]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:31-169]()
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js:1-20]()

## Component Selection and Multi-Select

Selection is managed via the `componentsSlice` and visualized in the `Grid`.

- **Single Selection**: Updates the `selectedComponents` array in the store.
- **Multi-Select**: Handled by `Selecto.jsx`, which allows users to draw a selection box to select multiple widgets simultaneously [frontend/src/AppBuilder/AppCanvas/Selecto.jsx:1-30]().
- **Group Operations**: When multiple components are selected, `Moveable` targets the group, allowing simultaneous movement and resizing [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:134-139]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:122-140]()
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx:1-30]()

## Canvas Scaling and Responsiveness

The canvas dynamically calculates its width and height based on the viewport and the current layout mode.

- **Mobile Layout**: If `currentLayout` is set to `mobile`, the canvas width is constrained. `WidgetWrapper` reads the `mobile` layout object for positioning [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:65-70]().
- **Canvas Bottom Height**: The `updateCanvasBottomHeight` function in `appSlice.js` calculates the total height of the canvas by finding the component with the largest `top + height` value. This ensures the scroll area (`canvas-content`) always accommodates all widgets, including those pushed down by the reflow engine [frontend/src/AppBuilder/_stores/slices/appSlice.js:124-171]().
- **Module Scaling**: For embedded modules with dynamic height, the inner canvas sizes itself to its reflowed content so the parent `ModuleViewer` can measure it and reflow accordingly [frontend/src/AppBuilder/_stores/slices/appSlice.js:187-200]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:45-153]()
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:124-200]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:114-120]()

---

# Page: Inspector Panel

# Inspector Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/trash.svg](frontend/assets/images/icons/trash.svg)
- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ArrayNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ArrayNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/BooleanNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/BooleanNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/FunctionNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/FunctionNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NullNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NullNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NumberNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NumberNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ObjectNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ObjectNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/Row.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/Row.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/StringNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/StringNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/styles.scss](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/styles.scss)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/DefaultCopyIcon.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/DefaultCopyIcon.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/HiddenOptions.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/HiddenOptions.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/JSONTreeViewerV2.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/JSONTreeViewerV2.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/Node.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/Node.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/TreeViewHeader.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/TreeViewHeader.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/styles.scss](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/styles.scss)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/useCallbackActions.js](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/useCallbackActions.js)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/utils.js](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/utils.js)
- [frontend/src/AppBuilder/QueryPanel/QueryPanel.jsx](frontend/src/AppBuilder/QueryPanel/QueryPanel.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/RightSideBar.jsx](frontend/src/AppBuilder/RightSideBar/RightSideBar.jsx)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/inspectorSlice.js](frontend/src/AppBuilder/_stores/slices/inspectorSlice.js)
- [frontend/src/AppBuilder/_stores/slices/leftSideBarSlice.js](frontend/src/AppBuilder/_stores/slices/leftSideBarSlice.js)
- [frontend/src/_components/CopyToClipboard/CopyToClipboard.jsx](frontend/src/_components/CopyToClipboard/CopyToClipboard.jsx)
- [frontend/src/_components/OverflowTooltip.jsx](frontend/src/_components/OverflowTooltip.jsx)
- [frontend/src/_styles/components.scss](frontend/src/_styles/components.scss)
- [frontend/src/_styles/left-sidebar.scss](frontend/src/_styles/left-sidebar.scss)
- [frontend/src/_styles/license.scss](frontend/src/_styles/license.scss)
- [frontend/src/_styles/popover.scss](frontend/src/_styles/popover.scss)
- [frontend/src/_ui/Icon/solidIcons/AITopup.jsx](frontend/src/_ui/Icon/solidIcons/AITopup.jsx)
- [frontend/src/_ui/Icon/solidIcons/AITopupGrey.jsx](frontend/src/_ui/Icon/solidIcons/AITopupGrey.jsx)
- [frontend/src/_ui/Icon/solidIcons/AITopupWhite.jsx](frontend/src/_ui/Icon/solidIcons/AITopupWhite.jsx)
- [frontend/src/_ui/Icon/solidIcons/index.js](frontend/src/_ui/Icon/solidIcons/index.js)
- [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx](frontend/src/_ui/JSONTreeViewer/JSONNode.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONNodeArray.jsx](frontend/src/_ui/JSONTreeViewer/JSONNodeArray.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONNodeValue.jsx](frontend/src/_ui/JSONTreeViewer/JSONNodeValue.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx](frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx)
- [frontend/src/_ui/Popover/index.jsx](frontend/src/_ui/Popover/index.jsx)
- [server/src/modules/app-history/module.ts](server/src/modules/app-history/module.ts)
- [server/src/modules/app-history/util.service.ts](server/src/modules/app-history/util.service.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)

</details>



The Inspector Panel is the primary interface for examining and modifying the runtime state and configuration of components in ToolJet. It is split across two main locations: the **Right Sidebar** (for editing component properties, styles, and event handlers) and the **Left Sidebar State Inspector** (for debugging real-time values and the global dependency tree).

## Right Sidebar Inspector

The Right Sidebar contains the `Inspector` component, which dynamically renders property editors based on the selected component's type. It manages the data flow between the UI inputs and the underlying component definition in the application store.

### Architecture and Data Flow

When a user selects a component on the canvas, its ID is stored in the `selectedComponents` array. The `Inspector` component retrieves the component's definition and metadata to render the appropriate controls.

Title: Inspector Panel Data Flow
```mermaid
graph TD
    subgraph "State Management (Zustand Store)"
        Store["useStore"]
        CompSlice["componentsSlice.js"]
        ResSlice["resolvedSlice.js"]
    end

    subgraph "Inspector Panel (Right Sidebar)"
        InspectorComp["Inspector.jsx"]
        DefaultComp["DefaultComponent.jsx"]
        PropertyControls["Property/Style Controls"]
    end

    Canvas["App Canvas"] -- "setSelectedComponents()" --> CompSlice
    CompSlice -- "selectedComponentId" --> InspectorComp
    InspectorComp -- "getComponentDefinition()" --> Store
    InspectorComp --> DefaultComp
    DefaultComp -- "renderElement()" --> PropertyControls
    PropertyControls -- "setComponentProperty()" --> CompSlice
    CompSlice -- "Triggers Re-resolution" --> ResSlice
    ResSlice -- "Updated Values" --> Canvas
```

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:160-195](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:166-167](), [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js:151-170]()

### Implementation Details

- **Dynamic Component Mapping**: The `Inspector` component checks the `componentType` of the selected widget. It maps complex widgets to specialized inspectors (e.g., `Table`, `Chart`, `Form`) or falls back to `DefaultComponent` for standard property rendering [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:98-158]().
- **Property Management**: Component properties are categorized into sections like `Data`, `Events`, `Layout`, and `Additional Actions` [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:178-227]().
- **Resolution Loop**: When a property is updated via `setComponentProperty`, the `componentsSlice` updates the source definition. This triggers the `resolvedSlice` to re-evaluate any JavaScript expressions within the properties, ensuring the canvas reflects the new state [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:12-21]().

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:169-170](), [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:137-156]()

## Left Sidebar State Inspector

The `LeftSidebarInspector` (State Inspector) provides a read-only, hierarchical view of the application's entire runtime state. It is accessible via the "Inspect" icon in the `BaseLeftSidebar`.

### State Hierarchy and JSON Tree

The state is visualized using a `JSONTreeViewer`, which recursively renders the `currentState` object. This tree allows developers to navigate through component values, query results, and global variables.

Title: State Inspector Logic Space Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        JS_STATE["currentStateStore.js"]
        HOOK["useCurrentState()"]
        VIEWER["JSONTreeViewer.jsx"]
        NODE["JSONNode.jsx"]
    end

    subgraph "Natural Language Space"
        DATA["Runtime Data Tree"]
        EXPOSED["Exposed Values"]
        PATH["JSON Path"]
    end

    DATA --- JS_STATE
    EXPOSED --- HOOK
    EXPOSED --- VIEWER
    PATH --- NODE
```

Sources: [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx:107-115](), [frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx:1-15](), [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:14-38]()

### Debugging Runtime State

| Category | Description | Implementation Detail |
| :--- | :--- | :--- |
| **components** | Real-time values of all widgets (e.g., `textinput1.value`). | Resolved in `resolvedSlice` and exposed to `currentStateStore`. |
| **queries** | Current data, metadata, and loading states of all queries. | Managed by `dataQueriesStore`. |
| **globals** | System-wide variables like `currentUser`, `theme`, and `constants`. | Injected into the evaluation context by the `resolver`. |

Developers can use the `JSONNode` component to interact with the state tree, including copying paths to the clipboard and navigating directly to components by clicking on their IDs in the debugger [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:72-82]().

Sources: [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx:23-55](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]()

## Key Classes and Functions

### Inspector Rendering & Logic
- `DefaultComponent`: The standard inspector layout that uses an `Accordion` to group property controls [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:104-157]().
- `renderElement`: A utility function that determines which UI control (Code editor, Toggle, Select) to render for a given property based on its metadata [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js:151-165]().
- `EventManager`: Specialized sub-component within the inspector for adding, removing, and configuring event handlers (e.g., `On click`, `On change`) [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:261-270]().

### State Observation
- `buildRowScopedResolver`: Applied when inspecting components inside a `ListView`. It ensures that expressions like `{{currentItem}}` are resolved correctly for the specific row context [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:130-149]().
- `JSONNode`: The core recursive component of the `JSONTreeViewer`. It handles the rendering of different data types (`Object`, `Array`, `String`, `Function`) and manages the expansion state of nodes [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:142-192]().

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:1-15](), [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx:144-154](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]()

---

# Page: Code Editor

# Code Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/widgets/fileButton.jsx](frontend/assets/images/icons/widgets/fileButton.jsx)
- [frontend/src/AppBuilder/CodeBuilder/utils.js](frontend/src/AppBuilder/CodeBuilder/utils.js)
- [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx](frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx)
- [frontend/src/AppBuilder/CodeEditor/CodehinterOverlayTriggers.jsx](frontend/src/AppBuilder/CodeEditor/CodehinterOverlayTriggers.jsx)
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx](frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx)
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx](frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx)
- [frontend/src/AppBuilder/CodeEditor/SearchBox.jsx](frontend/src/AppBuilder/CodeEditor/SearchBox.jsx)
- [frontend/src/AppBuilder/CodeEditor/SearchBox.scss](frontend/src/AppBuilder/CodeEditor/SearchBox.scss)
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx](frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx)
- [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js](frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js)
- [frontend/src/AppBuilder/CodeEditor/styles.scss](frontend/src/AppBuilder/CodeEditor/styles.scss)
- [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js](frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Runjs/Runjs.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Runjs/Runjs.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Runpy.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Runpy.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/CustomComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/CustomComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Elements/Code.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Elements/Code.jsx)
- [frontend/src/AppBuilder/_hooks/useStableCallback.ts](frontend/src/AppBuilder/_hooks/useStableCallback.ts)
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js](frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js)
- [frontend/src/_components/Portal/Portal.jsx](frontend/src/_components/Portal/Portal.jsx)
- [frontend/src/_helpers/codehinterPortalDimensions.js](frontend/src/_helpers/codehinterPortalDimensions.js)
- [frontend/src/_hooks/use-portal.jsx](frontend/src/_hooks/use-portal.jsx)
- [frontend/src/modules/workflows/pages/WorkflowEditorPage/context.js](frontend/src/modules/workflows/pages/WorkflowEditorPage/context.js)

</details>



The Code Editor is a core system within ToolJet that provides JavaScript expression editing capabilities across the application. It serves as the primary interface for writing, validating, and executing code in contexts such as component properties, query transformations, event handlers, and dedicated JavaScript/Python code blocks.

## Architecture Overview

The Code Editor system is built on [CodeMirror 6](https://codemirror.net/) and is integrated with ToolJet's reactive state management. It consists of several specialized components that handle single-line inputs, multi-line scripts, and real-time evaluation.

### Component Relationship Diagram
This diagram bridges the "Natural Language Space" (User UI concepts) to the "Code Entity Space" (internal components and stores).

```mermaid
graph TD
    subgraph "Editor Components"
        CH["CodeHinter (Main Wrapper)"]
        SLCE["SingleLineCodeEditor"]
        MLCE["MultiLineCodeEditor"]
        PB["PreviewBox"]
    end

    subgraph "Logic & Extensions"
        AC["autocompleteExtensionConfig.js"]
        RR["utils.js (resolveReferences)"]
        KH["useQueryPanelKeyHooks"]
    end

    subgraph "State Management"
        Store["Zustand Store (useStore)"]
        RS["resolvedStore slice"]
        WS["workflowStore"]
    end

    CH --> SLCE
    CH --> MLCE
    SLCE --> PB
    SLCE --> AC
    MLCE --> AC
    SLCE --> RR
    PB --> RR
    
    AC --> Store
    RR --> Store
    KH --> Store
    AC --> WS
    Store --> RS
```

Sources:
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:52-117]()
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:59-151]()
- [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx:16-22]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:59-165]()

## Core Components

### SingleLineCodeEditor
Used for property fields in the Inspector panel. It is optimized for compact expressions and includes a "bridge" mode to switch between raw values and JavaScript mode (FX).

- **Implementation**: Uses `CodeMirror` with `javascript` language support [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:7-8]().
- **Context Awareness**: Injects `cellValue` and `rowData` when used within Table columns or ListViews by checking `TableColumnContext` and traversing the ancestor chain via `findNearestSubcontainerAncestor` [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:64-93]().
- **Evaluation**: Integrates `PreviewBox` for immediate feedback [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:3-3]().

### MultiLineCodeEditor
Used for RunJS, RunPy, and query transformations. It supports multiple languages and advanced editor features.

- **Language Support**: Supports `javascript`, `python`, `sql`, `jsx`, and `css` via the `langSupport` map [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:33-39]().
- **Features**: Includes line wrapping, line numbers, and a custom search panel integration [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:41-54]().
- **Search**: Implements `handleSearchPanel` for in-editor text searching, utilizing the `@codemirror/search` extension [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:23-24]().

### PreviewBox
A dedicated component for live evaluation of expressions.

- **Data Flow**: Takes `currentValue`, resolves it via `resolveReferences`, and displays the result [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:119-127]().
- **Data Sanitization**: Implements `sanitizeLargeDataset` to prevent UI lag when resolving objects larger than 5KB. For large arrays, it only shows the first element and a count of hidden items [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:24-117]().
- **Type Visualization**: Uses `@textea/json-viewer` for structured object/array inspection [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:12-12]().

Sources:
- [frontend/src/AppBuilder/CodeEditor/SingleLineCodeEditor.jsx:7-93]()
- [frontend/src/AppBuilder/CodeEditor/MultiLineCodeEditor.jsx:33-54]()
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:24-152]()

## Reference Resolution and Autocomplete

ToolJet uses a custom resolution engine to bridge the "Natural Language" references (e.g., `{{components.text1.text}}`) to the internal "Code Entity" state.

### Resolution Logic
The `resolveReferences` function evaluates expressions against the current application state, including `globals`, `secrets`, and `customVariables` [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-194]().

- **Execution Scope**: Injects `components`, `queries`, `globals`, `variables`, and `constants` into the evaluation scope.
- **Security**: Filters out circular references using `hasCircularDependency` and prevents direct query execution calls like `.run()` during resolution to avoid unintended side effects [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:168-173]().

### Autocomplete System
The `autocompleteExtensionConfig.js` manages suggestions by scanning the `resolvedStore`.

- **Hint Generation**: `generateHints` maps raw state data to CodeMirror completion objects, providing labels, types, and sections [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:105-140]().
- **Ranking**: Suggestions are ordered by relevance: Context hints (rank 0) → Row-scoped components (rank 0.5) → Regular suggestions (rank 1) → JS Methods (rank 2) [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:130-139]().
- **Caching**: The `codeHinterSlice` maintains a `_contextHintsCache` outside of the Zustand state to avoid "object not extensible" errors during rapid updates [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:21-22]().

Sources:
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-212]()
- [frontend/src/AppBuilder/CodeEditor/autocompleteExtensionConfig.js:105-212]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:21-165]()

## The CodeHinter Overlay System

For complex scripts, ToolJet provides a "Portal" mode that opens the editor in a draggable, resizable modal.

- **Portal Trigger**: Managed by the `usePortal` hook which renders the editor into a `ReactPortal` [frontend/src/_hooks/use-portal.jsx:35-61]().
- **Draggable UI**: Uses `react-rnd` (React Resizable and Draggable) to allow users to move and resize the code editor overlay [frontend/src/_components/Portal/Portal.jsx:178-200]().
- **Persistence**: Remembers editor dimensions across sessions using `writeCodehinterPopupEditorDimensions` and `readCodehinterPopupEditorDimensions` [frontend/src/AppBuilder/CodeEditor/CodeHinter.jsx:68-70](), [frontend/src/_components/Portal/Portal.jsx:95-98]().
- **AI Integration**: Provides a "Generate code" button in the portal header for specific components like `Runjs` and `transformation` when `isCopilotEnabled` is true [frontend/src/_components/Portal/Portal.jsx:106-139]().

### Keybindings
The `useQueryPanelKeyHooks` provides standard IDE shortcuts within the editor.
- `Mod-Enter`: Runs the current query via `runQueryOnShortcut` [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:32-35]().
- `Mod-Shift-Enter`: Previews the current query via `previewQueryOnShortcut` [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:37-40]().

Sources:
- [frontend/src/_hooks/use-portal.jsx:4-61]()
- [frontend/src/_components/Portal/Portal.jsx:178-200]()
- [frontend/src/AppBuilder/CodeEditor/useQueryPanelKeyHooks.js:7-48]()

## Data Flow Diagram

The following diagram illustrates how user input in the Code Editor is processed through the resolution engine to produce a live preview.

```mermaid
graph LR
    subgraph "Input Layer"
        UI["User Typed: {{queries.get_data.data[0].name}}"]
    end

    subgraph "Processing Layer"
        Parse["removeNestedDoubleCurlyBraces()"]
        Resolve["resolveReferences()"]
        Coerce["computeCoercion()"]
    end

    subgraph "Entity Layer (Zustand)"
        RS["resolvedStore.modules"]
        Exposed["exposedValues.queries"]
    end

    UI --> Parse
    Parse --> Resolve
    Resolve --> RS
    RS --> Exposed
    Exposed --> Coerce
    Coerce --> Result["Result: 'John Doe'"]
    Result --> PB["PreviewBox Display"]
```

Sources:
- [frontend/src/AppBuilder/CodeEditor/PreviewBox.jsx:189-212]()
- [frontend/src/AppBuilder/_stores/slices/codeHinterSlice.js:86-107]()
- [frontend/src/AppBuilder/CodeEditor/utils.js]()

---

# Page: Component Library

# Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/CodeBuilder/Elements/Icon.jsx](frontend/src/AppBuilder/CodeBuilder/Elements/Icon.jsx)
- [frontend/src/AppBuilder/CodeBuilder/Elements/Select.jsx](frontend/src/AppBuilder/CodeBuilder/Elements/Select.jsx)
- [frontend/src/AppBuilder/CodeBuilder/Elements/Visibility.jsx](frontend/src/AppBuilder/CodeBuilder/Elements/Visibility.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/CurrencyInput/CurrencyInput.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/CurrencyInput/CurrencyInput.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Form/constants.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Form/constants.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldItem.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/KeyValuePair.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/KeyValuePair.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/hooks/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/hooks/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/hooks/useFieldManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/hooks/useFieldManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/Navigation.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/Navigation.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/GroupMenuItem.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/GroupMenuItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/MenuItem.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/MenuItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/NavItemPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/NavItemPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/NavItemsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/NavItemsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/Tree/NavMenuItemGhost.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/Tree/NavMenuItemGhost.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/Tree/SortableTree.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/components/Tree/SortableTree.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/hooks/useMenuItemsManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/hooks/useMenuItemsManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/styles.scss](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Navigation/styles.scss)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PhoneInput/PhoneInput.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PhoneInput/PhoneInput.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/PopoverMenu.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/PopoverMenu.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionDetailsPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionDetailsPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionItem.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/OptionsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/components/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/constants.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/constants.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/hooks/useOptionsManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/hooks/useOptionsManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/styles.scss](frontend/src/AppBuilder/RightSideBar/Inspector/Components/PopoverMenu/styles.scss)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Select.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Select.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TabComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TabComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DeprecatedColumnTypeMsg.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DeprecatedColumnTypeMsg.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/TreeSelect.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/TreeSelect.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/TreeSelectItemGhost.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/TreeSelectItemGhost.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/TreeSelectSortableTree.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/TreeSelectSortableTree.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/Tree/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectItem.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectItemPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectItemPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectOptionsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/TreeSelectOptionsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/components/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/hooks/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/hooks/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/hooks/useTreeSelectItemsManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/hooks/useTreeSelectItemsManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/treeSelect.scss](frontend/src/AppBuilder/RightSideBar/Inspector/Components/TreeSelect/treeSelect.scss)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/Tree/SortableTree.js](frontend/src/AppBuilder/RightSideBar/PageSettingsTab/PageMenu/Tree/SortableTree.js)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/TagsInput.js](frontend/src/AppBuilder/WidgetManager/widgets/TagsInput.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/button.js](frontend/src/AppBuilder/WidgetManager/widgets/button.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/buttonGroupV2.js](frontend/src/AppBuilder/WidgetManager/widgets/buttonGroupV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/container.js](frontend/src/AppBuilder/WidgetManager/widgets/container.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/currencyinput.js](frontend/src/AppBuilder/WidgetManager/widgets/currencyinput.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/datepicker.js](frontend/src/AppBuilder/WidgetManager/widgets/datepicker.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/datepickerV2.js](frontend/src/AppBuilder/WidgetManager/widgets/datepickerV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/daterangepicker.js](frontend/src/AppBuilder/WidgetManager/widgets/daterangepicker.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/datetimepickerV2.js](frontend/src/AppBuilder/WidgetManager/widgets/datetimepickerV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/dropdownV2.js](frontend/src/AppBuilder/WidgetManager/widgets/dropdownV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/form.js](frontend/src/AppBuilder/WidgetManager/widgets/form.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/jsonEditor.js](frontend/src/AppBuilder/WidgetManager/widgets/jsonEditor.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/jsonExplorer.js](frontend/src/AppBuilder/WidgetManager/widgets/jsonExplorer.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/keyValuePair.js](frontend/src/AppBuilder/WidgetManager/widgets/keyValuePair.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/listview.js](frontend/src/AppBuilder/WidgetManager/widgets/listview.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/modalV2.js](frontend/src/AppBuilder/WidgetManager/widgets/modalV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/multiselectV2.js](frontend/src/AppBuilder/WidgetManager/widgets/multiselectV2.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/navigation.js](frontend/src/AppBuilder/WidgetManager/widgets/navigation.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/phoneinput.js](frontend/src/AppBuilder/WidgetManager/widgets/phoneinput.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/popoverMenu.js](frontend/src/AppBuilder/WidgetManager/widgets/popoverMenu.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/starrating.js](frontend/src/AppBuilder/WidgetManager/widgets/starrating.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/tabs.js](frontend/src/AppBuilder/WidgetManager/widgets/tabs.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/timepicker.js](frontend/src/AppBuilder/WidgetManager/widgets/timepicker.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/treeSelect.js](frontend/src/AppBuilder/WidgetManager/widgets/treeSelect.js)
- [frontend/src/AppBuilder/Widgets/Accordion/Accordion.jsx](frontend/src/AppBuilder/Widgets/Accordion/Accordion.jsx)
- [frontend/src/AppBuilder/Widgets/BaseComponents/BaseInput.jsx](frontend/src/AppBuilder/Widgets/BaseComponents/BaseInput.jsx)
- [frontend/src/AppBuilder/Widgets/BaseComponents/hooks/useInput.js](frontend/src/AppBuilder/Widgets/BaseComponents/hooks/useInput.js)
- [frontend/src/AppBuilder/Widgets/Button.jsx](frontend/src/AppBuilder/Widgets/Button.jsx)
- [frontend/src/AppBuilder/Widgets/ButtonGroupV2/ButtonGroupV2.jsx](frontend/src/AppBuilder/Widgets/ButtonGroupV2/ButtonGroupV2.jsx)
- [frontend/src/AppBuilder/Widgets/ButtonGroupV2/buttonGroupV2.scss](frontend/src/AppBuilder/Widgets/ButtonGroupV2/buttonGroupV2.scss)
- [frontend/src/AppBuilder/Widgets/Checkbox.jsx](frontend/src/AppBuilder/Widgets/Checkbox.jsx)
- [frontend/src/AppBuilder/Widgets/CodeEditor.jsx](frontend/src/AppBuilder/Widgets/CodeEditor.jsx)
- [frontend/src/AppBuilder/Widgets/ColorPicker/ColorPicker.jsx](frontend/src/AppBuilder/Widgets/ColorPicker/ColorPicker.jsx)
- [frontend/src/AppBuilder/Widgets/Container/Container.jsx](frontend/src/AppBuilder/Widgets/Container/Container.jsx)
- [frontend/src/AppBuilder/Widgets/Date/CustomDatePickerHeader.jsx](frontend/src/AppBuilder/Widgets/Date/CustomDatePickerHeader.jsx)
- [frontend/src/AppBuilder/Widgets/Date/DatePickerV2.jsx](frontend/src/AppBuilder/Widgets/Date/DatePickerV2.jsx)
- [frontend/src/AppBuilder/Widgets/Date/DatepickerInput.jsx](frontend/src/AppBuilder/Widgets/Date/DatepickerInput.jsx)
- [frontend/src/AppBuilder/Widgets/Date/DaterangePicker.jsx](frontend/src/AppBuilder/Widgets/Date/DaterangePicker.jsx)
- [frontend/src/AppBuilder/Widgets/Date/DatetimePickerV2.jsx](frontend/src/AppBuilder/Widgets/Date/DatetimePickerV2.jsx)
- [frontend/src/AppBuilder/Widgets/Date/TimePicker.jsx](frontend/src/AppBuilder/Widgets/Date/TimePicker.jsx)
- [frontend/src/AppBuilder/Widgets/Date/styles.scss](frontend/src/AppBuilder/Widgets/Date/styles.scss)
- [frontend/src/AppBuilder/Widgets/Date/utils.js](frontend/src/AppBuilder/Widgets/Date/utils.js)
- [frontend/src/AppBuilder/Widgets/Datepicker.jsx](frontend/src/AppBuilder/Widgets/Datepicker.jsx)
- [frontend/src/AppBuilder/Widgets/DropDown.jsx](frontend/src/AppBuilder/Widgets/DropDown.jsx)
- [frontend/src/AppBuilder/Widgets/DropdownV2/CustomMenuList.jsx](frontend/src/AppBuilder/Widgets/DropdownV2/CustomMenuList.jsx)
- [frontend/src/AppBuilder/Widgets/DropdownV2/CustomOption.jsx](frontend/src/AppBuilder/Widgets/DropdownV2/CustomOption.jsx)
- [frontend/src/AppBuilder/Widgets/DropdownV2/CustomValueContainer.jsx](frontend/src/AppBuilder/Widgets/DropdownV2/CustomValueContainer.jsx)
- [frontend/src/AppBuilder/Widgets/DropdownV2/DropdownV2.jsx](frontend/src/AppBuilder/Widgets/DropdownV2/DropdownV2.jsx)
- [frontend/src/AppBuilder/Widgets/Form/Components/HorizontalSlot.jsx](frontend/src/AppBuilder/Widgets/Form/Components/HorizontalSlot.jsx)
- [frontend/src/AppBuilder/Widgets/Form/Form.jsx](frontend/src/AppBuilder/Widgets/Form/Form.jsx)
- [frontend/src/AppBuilder/Widgets/Form/FormUtils.js](frontend/src/AppBuilder/Widgets/Form/FormUtils.js)
- [frontend/src/AppBuilder/Widgets/Form/form.scss](frontend/src/AppBuilder/Widgets/Form/form.scss)
- [frontend/src/AppBuilder/Widgets/JSONEditor/JSONEditor.jsx](frontend/src/AppBuilder/Widgets/JSONEditor/JSONEditor.jsx)
- [frontend/src/AppBuilder/Widgets/JSONEditor/jsonEditor.scss](frontend/src/AppBuilder/Widgets/JSONEditor/jsonEditor.scss)
- [frontend/src/AppBuilder/Widgets/JSONExplorer/JSONExplorer.jsx](frontend/src/AppBuilder/Widgets/JSONExplorer/JSONExplorer.jsx)
- [frontend/src/AppBuilder/Widgets/JSONExplorer/jsonExplorer.scss](frontend/src/AppBuilder/Widgets/JSONExplorer/jsonExplorer.scss)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/KeyValuePair.jsx](frontend/src/AppBuilder/Widgets/KeyValuePair/KeyValuePair.jsx)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/_components/FieldAdapters/SelectFieldAdapter.jsx](frontend/src/AppBuilder/Widgets/KeyValuePair/_components/FieldAdapters/SelectFieldAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/_components/KeyValueRow.jsx](frontend/src/AppBuilder/Widgets/KeyValuePair/_components/KeyValueRow.jsx)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/_hooks/useAutoGenerateFields.js](frontend/src/AppBuilder/Widgets/KeyValuePair/_hooks/useAutoGenerateFields.js)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/_utils/autoGenerateFields.js](frontend/src/AppBuilder/Widgets/KeyValuePair/_utils/autoGenerateFields.js)
- [frontend/src/AppBuilder/Widgets/KeyValuePair/keyValuePair.scss](frontend/src/AppBuilder/Widgets/KeyValuePair/keyValuePair.scss)
- [frontend/src/AppBuilder/Widgets/Modal.jsx](frontend/src/AppBuilder/Widgets/Modal.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/Components/Footer.jsx](frontend/src/AppBuilder/Widgets/ModalV2/Components/Footer.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/Components/Header.jsx](frontend/src/AppBuilder/Widgets/ModalV2/Components/Header.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/Components/Modal.jsx](frontend/src/AppBuilder/Widgets/ModalV2/Components/Modal.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/helpers/stylesFactory.js](frontend/src/AppBuilder/Widgets/ModalV2/helpers/stylesFactory.js)
- [frontend/src/AppBuilder/Widgets/ModalV2/style.scss](frontend/src/AppBuilder/Widgets/ModalV2/style.scss)
- [frontend/src/AppBuilder/Widgets/MultiselectV2/CustomOption.jsx](frontend/src/AppBuilder/Widgets/MultiselectV2/CustomOption.jsx)
- [frontend/src/AppBuilder/Widgets/MultiselectV2/MultiselectV2.jsx](frontend/src/AppBuilder/Widgets/MultiselectV2/MultiselectV2.jsx)
- [frontend/src/AppBuilder/Widgets/Navigation/Navigation.jsx](frontend/src/AppBuilder/Widgets/Navigation/Navigation.jsx)
- [frontend/src/AppBuilder/Widgets/Navigation/hooks/useCalculateOverflow.js](frontend/src/AppBuilder/Widgets/Navigation/hooks/useCalculateOverflow.js)
- [frontend/src/AppBuilder/Widgets/Navigation/index.js](frontend/src/AppBuilder/Widgets/Navigation/index.js)
- [frontend/src/AppBuilder/Widgets/Navigation/navigation.scss](frontend/src/AppBuilder/Widgets/Navigation/navigation.scss)
- [frontend/src/AppBuilder/Widgets/Navigation/utils.js](frontend/src/AppBuilder/Widgets/Navigation/utils.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/SelectColumnAdapter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/SelectColumnAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ChangeSetUI.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ChangeSetUI.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/OverlayTriggerComponent.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/OverlayTriggerComponent.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/PaginationButton.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/PaginationButton.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/IndeterminateCheckbox/IndeterminateCheckbox.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/IndeterminateCheckbox/IndeterminateCheckbox.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/CountrySelect.jsx](frontend/src/AppBuilder/Widgets/PhoneCurrency/CountrySelect.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/CurrencyInput.jsx](frontend/src/AppBuilder/Widgets/PhoneCurrency/CurrencyInput.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/CustomOption.jsx](frontend/src/AppBuilder/Widgets/PhoneCurrency/CustomOption.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/CustomValueContainer.jsx](frontend/src/AppBuilder/Widgets/PhoneCurrency/CustomValueContainer.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/PhoneInput.jsx](frontend/src/AppBuilder/Widgets/PhoneCurrency/PhoneInput.jsx)
- [frontend/src/AppBuilder/Widgets/PhoneCurrency/constants.js](frontend/src/AppBuilder/Widgets/PhoneCurrency/constants.js)
- [frontend/src/AppBuilder/Widgets/PopoverMenu/PopoverMenu.jsx](frontend/src/AppBuilder/Widgets/PopoverMenu/PopoverMenu.jsx)
- [frontend/src/AppBuilder/Widgets/PopoverMenu/components/CustomButton.jsx](frontend/src/AppBuilder/Widgets/PopoverMenu/components/CustomButton.jsx)
- [frontend/src/AppBuilder/Widgets/PopoverMenu/components/CustomOptions.jsx](frontend/src/AppBuilder/Widgets/PopoverMenu/components/CustomOptions.jsx)
- [frontend/src/AppBuilder/Widgets/PopoverMenu/components/index.js](frontend/src/AppBuilder/Widgets/PopoverMenu/components/index.js)
- [frontend/src/AppBuilder/Widgets/PopoverMenu/popoverMenu.scss](frontend/src/AppBuilder/Widgets/PopoverMenu/popoverMenu.scss)
- [frontend/src/AppBuilder/Widgets/RadioButton.jsx](frontend/src/AppBuilder/Widgets/RadioButton.jsx)
- [frontend/src/AppBuilder/Widgets/RadioButtonV2/RadioButtonV2.jsx](frontend/src/AppBuilder/Widgets/RadioButtonV2/RadioButtonV2.jsx)
- [frontend/src/AppBuilder/Widgets/RangeSliderV2/RangeSliderV2.jsx](frontend/src/AppBuilder/Widgets/RangeSliderV2/RangeSliderV2.jsx)
- [frontend/src/AppBuilder/Widgets/Rating/Rating.jsx](frontend/src/AppBuilder/Widgets/Rating/Rating.jsx)
- [frontend/src/AppBuilder/Widgets/Rating/RatingIcon.jsx](frontend/src/AppBuilder/Widgets/Rating/RatingIcon.jsx)
- [frontend/src/AppBuilder/Widgets/Rating/icons/heart.jsx](frontend/src/AppBuilder/Widgets/Rating/icons/heart.jsx)
- [frontend/src/AppBuilder/Widgets/Rating/icons/star.jsx](frontend/src/AppBuilder/Widgets/Rating/icons/star.jsx)
- [frontend/src/AppBuilder/Widgets/Rating/rating.scss](frontend/src/AppBuilder/Widgets/Rating/rating.scss)
- [frontend/src/AppBuilder/Widgets/RichTextEditor.jsx](frontend/src/AppBuilder/Widgets/RichTextEditor.jsx)
- [frontend/src/AppBuilder/Widgets/Tabs/Tabs.jsx](frontend/src/AppBuilder/Widgets/Tabs/Tabs.jsx)
- [frontend/src/AppBuilder/Widgets/TagsInput/TagsInput.jsx](frontend/src/AppBuilder/Widgets/TagsInput/TagsInput.jsx)
- [frontend/src/AppBuilder/Widgets/TagsInput/TagsInputMenuList.jsx](frontend/src/AppBuilder/Widgets/TagsInput/TagsInputMenuList.jsx)
- [frontend/src/AppBuilder/Widgets/Text.jsx](frontend/src/AppBuilder/Widgets/Text.jsx)
- [frontend/src/AppBuilder/Widgets/ToggleV2.jsx](frontend/src/AppBuilder/Widgets/ToggleV2.jsx)
- [frontend/src/AppBuilder/Widgets/TreeSelect/TreeSelect.jsx](frontend/src/AppBuilder/Widgets/TreeSelect/TreeSelect.jsx)
- [frontend/src/AppBuilder/Widgets/TreeSelect/TreeSelectCheckbox.jsx](frontend/src/AppBuilder/Widgets/TreeSelect/TreeSelectCheckbox.jsx)
- [frontend/src/AppBuilder/Widgets/TreeSelect/treeSelect.scss](frontend/src/AppBuilder/Widgets/TreeSelect/treeSelect.scss)
- [frontend/src/AppBuilder/Widgets/TreeSelect/useTreeSelect.js](frontend/src/AppBuilder/Widgets/TreeSelect/useTreeSelect.js)
- [frontend/src/AppBuilder/Widgets/text.scss](frontend/src/AppBuilder/Widgets/text.scss)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_hooks/useActiveSlot.js](frontend/src/AppBuilder/_hooks/useActiveSlot.js)
- [frontend/src/AppBuilder/_hooks/useSubContainerResizable.js](frontend/src/AppBuilder/_hooks/useSubContainerResizable.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/_ui/Icon/bulkIcons/Planet.jsx](frontend/src/_ui/Icon/bulkIcons/Planet.jsx)
- [frontend/src/_ui/Icon/bulkIcons/index.js](frontend/src/_ui/Icon/bulkIcons/index.js)
- [frontend/src/_ui/Icon/solidIcons/Minus.jsx](frontend/src/_ui/Icon/solidIcons/Minus.jsx)
- [frontend/src/_ui/Label.jsx](frontend/src/_ui/Label.jsx)
- [frontend/src/_ui/SortableTree/CustomSensor.js](frontend/src/_ui/SortableTree/CustomSensor.js)
- [frontend/src/_ui/SortableTree/SortableTreeItem.jsx](frontend/src/_ui/SortableTree/SortableTreeItem.jsx)
- [server/data-migrations/1764930484535-UpdateShowFlagForCurrencyInput.ts](server/data-migrations/1764930484535-UpdateShowFlagForCurrencyInput.ts)
- [server/data-migrations/1769580578105-currency-input-number-format.ts](server/data-migrations/1769580578105-currency-input-number-format.ts)
- [server/data-migrations/1771501843686-migrateTreeSelectVisibility.ts](server/data-migrations/1771501843686-migrateTreeSelectVisibility.ts)
- [server/data-migrations/1782086400000-BackfillKeyValuePairContainerStylesNeutral.ts](server/data-migrations/1782086400000-BackfillKeyValuePairContainerStylesNeutral.ts)
- [server/data-migrations/1783372800000-MoveNavigationLayoutStylesToStyles.ts](server/data-migrations/1783372800000-MoveNavigationLayoutStylesToStyles.ts)
- [server/src/modules/apps/services/widget-config/TagsInput.js](server/src/modules/apps/services/widget-config/TagsInput.js)
- [server/src/modules/apps/services/widget-config/button.js](server/src/modules/apps/services/widget-config/button.js)
- [server/src/modules/apps/services/widget-config/buttonGroupV2.js](server/src/modules/apps/services/widget-config/buttonGroupV2.js)
- [server/src/modules/apps/services/widget-config/container.js](server/src/modules/apps/services/widget-config/container.js)
- [server/src/modules/apps/services/widget-config/currencyinput.js](server/src/modules/apps/services/widget-config/currencyinput.js)
- [server/src/modules/apps/services/widget-config/datepicker.js](server/src/modules/apps/services/widget-config/datepicker.js)
- [server/src/modules/apps/services/widget-config/datepickerV2.js](server/src/modules/apps/services/widget-config/datepickerV2.js)
- [server/src/modules/apps/services/widget-config/daterangepicker.js](server/src/modules/apps/services/widget-config/daterangepicker.js)
- [server/src/modules/apps/services/widget-config/datetimepickerV2.js](server/src/modules/apps/services/widget-config/datetimepickerV2.js)
- [server/src/modules/apps/services/widget-config/dropdownV2.js](server/src/modules/apps/services/widget-config/dropdownV2.js)
- [server/src/modules/apps/services/widget-config/form.js](server/src/modules/apps/services/widget-config/form.js)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)
- [server/src/modules/apps/services/widget-config/jsonEditor.js](server/src/modules/apps/services/widget-config/jsonEditor.js)
- [server/src/modules/apps/services/widget-config/jsonExplorer.js](server/src/modules/apps/services/widget-config/jsonExplorer.js)
- [server/src/modules/apps/services/widget-config/keyValuePair.js](server/src/modules/apps/services/widget-config/keyValuePair.js)
- [server/src/modules/apps/services/widget-config/listview.js](server/src/modules/apps/services/widget-config/listview.js)
- [server/src/modules/apps/services/widget-config/modalV2.js](server/src/modules/apps/services/widget-config/modalV2.js)
- [server/src/modules/apps/services/widget-config/multiselectV2.js](server/src/modules/apps/services/widget-config/multiselectV2.js)
- [server/src/modules/apps/services/widget-config/navigation.js](server/src/modules/apps/services/widget-config/navigation.js)
- [server/src/modules/apps/services/widget-config/phoneinput.js](server/src/modules/apps/services/widget-config/phoneinput.js)
- [server/src/modules/apps/services/widget-config/popoverMenu.js](server/src/modules/apps/services/widget-config/popoverMenu.js)
- [server/src/modules/apps/services/widget-config/starrating.js](server/src/modules/apps/services/widget-config/starrating.js)
- [server/src/modules/apps/services/widget-config/tabs.js](server/src/modules/apps/services/widget-config/tabs.js)
- [server/src/modules/apps/services/widget-config/timepicker.js](server/src/modules/apps/services/widget-config/timepicker.js)
- [server/src/modules/apps/services/widget-config/treeSelect.js](server/src/modules/apps/services/widget-config/treeSelect.js)

</details>



The Component Library is the central UI framework of ToolJet, providing the modular building blocks used to construct applications. It consists of a collection of pre-built widgets that are managed by the `WidgetManager`, rendered on the `AppCanvas`, and configured via the `Inspector` panel. This document provides a technical overview of the component architecture, the rendering pipeline, and the dynamic layout system.

For a deep dive into the most complex component in the library, see [Table Component](#2.2.1).

## Architecture Overview

ToolJet's component architecture separates widget definitions (metadata) from their runtime implementations and state. The `WidgetManager` serves as the registry for all available components, mapping types to their specific configurations.

```mermaid
flowchart TD
    subgraph "Registry & Config"
        WM["WidgetManager/index.js"] --> |"exports"| CT["componentTypes"]
        CT --> |"metadata"| RWC["restrictedWidgetsConfig.js"]
        WM --> |"defines"| CTDM["componentTypeDefinitionMap"]
    end

    subgraph "Rendering Pipeline"
        AC["AppCanvas.jsx"] --> |"renders"| GRID["Grid.jsx"]
        GRID --> |"maps components"| WW["WidgetWrapper.jsx"]
        WW --> |"resolves state"| RW["RenderWidget.jsx"]
        RW --> |"instantiates"| IMPL["Widget Implementation (e.g., Form.jsx)"]
    end

    subgraph "State & Resolution"
        CS["componentsSlice.js"] --> |"source of truth"| RS["resolvedSlice.js"]
        RS --> |"provides resolved props"| RW
        GS["gridSlice.js"] --> |"mutable layout state"| WW
    end

    subgraph "Configuration"
        INSP["Inspector.jsx"] --> |"updates via setComponentProperty"| CS
    end
```

Sources:
- [frontend/src/AppBuilder/WidgetManager/index.js:1]()
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:2-18]()
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:88-101]()
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:168-170]()

## Widget Registration and Configuration

Widgets are registered through a central configuration system. Each widget defines its default size, properties, styles, and exposed variables.

*   **Metadata**: Defined in `componentTypes`, specifying the `component` name (e.g., "Table", "Form") and `definition` which includes properties, styles, and validation logic [frontend/src/AppBuilder/WidgetManager/componentTypes.js:1-10]().
*   **Validation**: Each widget includes an `unResolvedValidation` object used by the `validateWidget` action in the `RenderWidget` pipeline [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:117-118]().
*   **Exposed Values**: Widgets use `setExposedVariable` and `setExposedValues` to publish internal state (like an input's value) to the global `currentStateStore`. For nested widgets (e.g., in a `ListView`), `setExposedValuePerRow` is used [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:119-123]().

Sources:
- [frontend/src/AppBuilder/WidgetManager/index.js:1]()
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:117-127]()
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-149]()

## Rendering Pipeline

The rendering pipeline transforms raw component definitions into interactive UI elements.

1.  **Grid**: The `Grid` component manages the 43-column layout and coordinates with `react-moveable` for drag-and-resize operations.
2.  **WidgetWrapper**: Acts as a high-level container that handles visibility and layout mode.
3.  **RenderWidget**: The bridge between the ToolJet engine and the specific React implementation. It resolves all dynamic references (e.g., `{{queries.getData.data}}`) using `getResolvedComponent` before passing them as props to the widget implementation [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:98-115]().
4.  **Implementation**: The leaf component (e.g., `Form.jsx`, `Container.jsx`) which receives resolved props and handles user interaction [frontend/src/AppBuilder/Widgets/Form/Form.jsx:31-51]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:72-88]()
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:98-115]()
- [frontend/src/AppBuilder/_helpers/editorHelpers.js:114-170]()

## Dynamic Height and Reflow System

ToolJet features a dynamic height reflow engine that allows components like `Table`, `Form`, or `Container` to grow based on their content and push neighboring components down.

*   **useDynamicHeight Hook**: Components register for dynamic height adjustments by passing their current `height`, `visibility`, and `componentCount` to this hook [frontend/src/AppBuilder/Widgets/Form/Form.jsx:152-165]().
*   **Container Reflow**: For container widgets like `Form` and `Container`, the reflow engine accounts for sub-elements like headers and footers [frontend/src/AppBuilder/Widgets/Container/Container.jsx:46-57]().
*   **ListView Scoping**: The reflow engine and state resolution handle nested contexts, ensuring that expressions like `{{components.textinput1.value}}` resolve correctly within specific rows of a `ListView` [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-149]().

Sources:
- [frontend/src/AppBuilder/Widgets/Form/Form.jsx:152-165]()
- [frontend/src/AppBuilder/Widgets/Container/Container.jsx:46-57]()
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-149]()

## Component Categories

The library is categorized by function, with specialized handling for containers and input components.

| Category | Key Components | Implementation File |
| :--- | :--- | :--- |
| **Containers** | Form, Container, Tabs, ModalV2 | `frontend/src/AppBuilder/Widgets/Form/Form.jsx` |
| **Form Inputs** | TextInput, PhoneInput, CurrencyInput | `frontend/src/AppBuilder/Widgets/BaseComponents/BaseInput.jsx` |
| **Data Display** | Table, Text, KeyValuePair | `frontend/src/AppBuilder/Widgets/KeyValuePair/KeyValuePair.jsx` |
| **Pickers** | DatetimePickerV2, DatePickerV2 | `frontend/src/AppBuilder/Widgets/Date/DatetimePickerV2.jsx` |

Sources:
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:14-70]()
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:98-158]()
- [frontend/src/AppBuilder/_helpers/editorHelpers.js:114-170]()

## State and Event Handling

Widgets interact with the rest of the application through a standardized event system.

```mermaid
flowchart LR
    subgraph "Widget Instance"
        UI["User Interaction"] --> FE["fireEvent('onClick')"]
    end

    subgraph "Event System"
        FE --> ES["eventsSlice.js: fireEvent"]
        ES --> EA["executeAction()"]
    end

    subgraph "Application State"
        EA --> Q["Run Query"]
        EA --> SV["setVariable()"]
        EA --> CC["Control Component"]
    end
```

Widgets use the `useExposeState` hook to synchronize their internal properties (like `loadingState`, `disabledState`, or `visibility`) with the global application state [frontend/src/AppBuilder/Widgets/Form/Form.jsx:85-91](). Input components additionally use a `useInput` hook to manage validation status, focus, and standard methods like `setValue`, `clear`, and `setFocus` [frontend/src/AppBuilder/Widgets/BaseComponents/hooks/useInput.js:33-64]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:108-112]()
- [frontend/src/AppBuilder/Widgets/Form/Form.jsx:85-91]()
- [frontend/src/AppBuilder/Widgets/BaseComponents/hooks/useInput.js:185-204]()

---

# Page: Table Component

# Table Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/constants.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/constants.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DatetimePickerV2.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DatetimePickerV2.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/FieldPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/PropertiesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/FieldManager/PropertiesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/KeyValuePair/utils.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonListManager.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonListManager.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonStylesTab.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ButtonStylesTab.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DatepickerProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/DatepickerProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/StylesTabElements.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/StylesTabElements.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ValidationProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ValidationProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ProgramaticallyHandleProperties.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ProgramaticallyHandleProperties.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/SelectOptionsList/OptionsList.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/SelectOptionsList/OptionsList.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/ButtonTypeIcon.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/ButtonTypeIcon.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/TagsV2TypeIcon.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/TagsV2TypeIcon.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/index.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/_assets/index.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useButtonManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useButtonManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useColumnManager.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/hooks/useColumnManager.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/utils.js)
- [frontend/src/AppBuilder/Shared/DataTypes/renderers/SelectRenderer.jsx](frontend/src/AppBuilder/Shared/DataTypes/renderers/SelectRenderer.jsx)
- [frontend/src/AppBuilder/Shared/DataTypes/renderers/TagsRenderer.jsx](frontend/src/AppBuilder/Shared/DataTypes/renderers/TagsRenderer.jsx)
- [frontend/src/AppBuilder/WidgetManager/widgets/table.js](frontend/src/AppBuilder/WidgetManager/widgets/table.js)
- [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx](frontend/src/AppBuilder/Widgets/NewTable/Table.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnGroupAdapter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnGroupAdapter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/index.js](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/index.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/index.js](frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/index.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/Footer.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/Footer.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/AddNewRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/AddNewRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ControlButtons.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/ControlButtons.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/Pagination.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Footer/_components/Pagination/Pagination.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/Header.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/Header.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/Filter.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/Filter.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterHeader.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterHeader.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/FilterRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/SearchBar.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/SearchBar.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/TableData.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/TableData.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableHeader.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableHeader.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx](frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx)
- [frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js](frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_stores/slices/initSlice.js](frontend/src/AppBuilder/Widgets/NewTable/_stores/slices/initSlice.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateActionColumns.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/generateActionColumns.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js)
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/normalizeButtonEvent.js](frontend/src/AppBuilder/Widgets/NewTable/_utils/normalizeButtonEvent.js)
- [frontend/src/AppBuilder/Widgets/TextArea.jsx](frontend/src/AppBuilder/Widgets/TextArea.jsx)
- [frontend/src/_styles/table-component.scss](frontend/src/_styles/table-component.scss)
- [server/src/modules/apps/services/widget-config/table.js](server/src/modules/apps/services/widget-config/table.js)

</details>



The Table Component is one of the most complex and powerful widgets in ToolJet. It is built using `@tanstack/react-table` and provides a highly performant, virtualized interface for displaying, filtering, sorting, and editing tabular data.

## Architecture and Integration

The Table component follows a modular architecture where the core logic is managed by `useTable` and `useTableStore`, while the UI is decomposed into `Header`, `Footer`, and `TableData` (which handles the virtualized body).

### Component Structure
```mermaid
graph TD
    subgraph "Table Component Entity Space"
        Table["Table.jsx"]
        TableContainer["TableContainer.jsx"]
        TableStore["tableStore.js"]
        UseTable["useTable.js"]
        TableData["TableData.jsx"]
        ExposedVars["TableExposedVariables.jsx"]
        
        Table -- "Initializes" --> TableStore
        Table -- "Renders" --> TableContainer
        TableContainer -- "Logic Hook" --> UseTable
        TableContainer -- "Exposes Data" --> ExposedVars
        TableContainer -- "Renders Body" --> TableData
        TableData -- "Virtualizes Rows" --> TableRow["TableRow.jsx"]
    end
    
    subgraph "Data Flow"
        DataSource["properties.data"] --> TableContainer
        TableStore -- "Manages" --> ChangeSet["Change Set / Edited Rows"]
        UseTable -- "Computed State" --> TanstackTable["Tanstack Table Instance"]
    end
```

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx:1-150]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:12-191]()
- [frontend/src/AppBuilder/Widgets/NewTable/_hooks/useTable.js:1-50]()

## Column System

The column system is dynamic. Columns can be either statically defined in the inspector or autogenerated based on the provided data.

### Column Types and Adapters
ToolJet supports a wide variety of column types, each handled by specific adapters. These adapters manage how data is rendered and how inline edits are captured.

| Column Type | Adapter / Component | Key Features |
| :--- | :--- | :--- |
| `string` / `default` | `StringColumn` | Basic text display and editing. |
| `number` | `NumberColumn` | Numeric formatting and alignment. |
| `datepicker` | `DatepickerColumn` | Inline date selection via `DatePickerRenderer`. |
| `select` / `newMultiSelect` | `CustomSelectColumn` | Dropdown selection with custom options. |
| `button` | `ButtonColumnAdapter` | Renders a `ButtonColumnGroup` with multiple actions. |
| `tagsV2` | `TagsV2Column` | Renders data as colorful tags. |

### Column Generation Logic
The `generateColumnsData` function transforms raw column properties into the format required by `@tanstack/react-table`. It resolves dynamic values (like `isEditable` or `columnVisibility`) using the `getResolvedValue` utility from the global store. It also includes specialized logic like `calculateButtonColumnWidth` to ensure action buttons fit within their cells [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js:44-78]().

```mermaid
flowchart TD
    PropData["Column Properties Array"] --> GenData["generateColumnsData.js"]
    GenData --> Resolve["getResolvedValue()"]
    Resolve --> ColumnDef["Tanstack ColumnDef Object"]
    ColumnDef --> CellRenderer["Cell Renderer (String/Button/etc)"]
    
    subgraph "Resolution Scope"
        CellVal["cellValue"]
        RowData["rowData"]
    end
    Resolve -.-> CellVal
    Resolve -.-> RowData
```

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/generateColumnsData.js:80-181]()
- [frontend/src/AppBuilder/Widgets/NewTable/_utils/buildTableColumn.js:1-50]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:7-122]()

## State Management

The Table component maintains its own specialized store (`tableStore`) to manage complex UI states that shouldn't necessarily trigger a full application re-render.

### tableStore Slices
- **Edited Rows/Fields**: Tracks inline changes in a `changeSet` map, keyed by row index.
- **Expanded Rows**: Manages the state of expandable rows when `enableExpandableRows` is active.
- **Loading/Refreshing**: Tracks component-specific loading states.
- **Column Details**: Stores metadata about column sizes and visibility.

### Exposed Variables
The `TableExposedVariables` component is responsible for syncing the internal table state with the ToolJet global state (`currentState`). This allows other components or queries to access:
- `selectedRow`: The data of the single selected row.
- `selectedRows`: An array of data for all selected rows (when bulk selection is on) [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:133-146]().
- `changeSet`: An object containing all uncommitted inline edits [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:109-112]().
- `updatedData`: The full dataset with `changeSet` changes applied.
- `pageIndex`: The current page number (1-indexed).
- `sortApplied`: Details of the current sort state including `columnKey` and `direction` [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:164-180]().

Sources:
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:90-200]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:66-73]()

## Inline Editing and Change Sets

When a user edits a cell, the `handleCellValueChange` function is triggered.

1.  **Capture**: The new value is captured by the column's input component (e.g., `StringColumn`).
2.  **Store**: `updateEditedRowsAndFields` is called in `tableStore`, updating the `editedRows` and `editedFields` maps [frontend/src/AppBuilder/Widgets/NewTable/_components/TableContainer/TableContainer.jsx:66-73]().
3.  **Expose**: `TableExposedVariables` detects the change and updates the global `changeSet` and `dataUpdates` variables [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:102-113]().
4.  **Event**: The `onCellValueChanged` event is fired [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:96-100]().

## Pagination, Filtering, and Sorting

The table supports both **Client-side** and **Server-side** operations.

- **Client-side**: Tanstack Table handles filtering and sorting locally on the `data` array.
- **Server-side**: When `serverSidePagination` (or sort/filter) is enabled, the table fires events (`onPageChanged`, `onSort`, `onSearch`). The developer is expected to link these events to queries that fetch the next slice of data [frontend/src/AppBuilder/Widgets/NewTable/_components/TableExposedVariables/TableExposedVariables.jsx:149-197]().

### Filtering UI
The `Filter` component allows users to build complex filter logic (e.g., `contains`, `is empty`, `greater than`). These filters are mapped to `filterFunctions` in `filterUtils.js` [frontend/src/AppBuilder/Widgets/NewTable/_components/Header/_components/Filter/filterUtils.js:1-50]().

## Styling and Layout

The Table component's appearance is controlled via a combination of CSS modules and dynamic style resolution.

- **Theming**: Supports `darkMode` and luminance-based color generation (e.g., calculating `hoverColor` and `scrollColor` based on the background) [frontend/src/AppBuilder/Widgets/NewTable/Table.jsx:74-82]().
- **Virtualization**: Uses `react-virtual` (via `useVirtualizer`) to render only the visible rows, ensuring smooth performance even with thousands of records [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:34-45]().
- **Pinned Columns**: Columns can be frozen to the `left` or `right`. The `getPinnedStyles` utility calculates the necessary `z-index` and `sticky` offsets [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:62-71]().

Sources:
- [frontend/src/_styles/table-component.scss:4-276]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/TableData/_components/TableRow.jsx:10-61]()

## Inspector Configuration

The Table Inspector provides the UI for managing columns and row-level actions.

### Column Popover
Each column has a detailed configuration popover with two tabs:
1.  **Properties**: Configure `columnType`, `key`, `name`, and validation logic [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx:90-181](). It also includes a `PinColumnControl` for freezing columns [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/PropertiesTabElements.jsx:69-88]().
2.  **Styles**: Configure `textColor`, `cellBackgroundColor`, and alignment [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/ColumnManager/ColumnPopover.jsx:181-187]().

### Button Column Adapter
For `button` type columns, the `ButtonColumnAdapter` handles rendering. It computes styles dynamically, adapting default colors to the current theme while allowing user overrides for `backgroundColor`, `labelColor`, and `iconColor` [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:31-68]().

Sources:
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/Table/Table.jsx:65-152]()
- [frontend/src/AppBuilder/WidgetManager/widgets/table.js:1-266]()
- [frontend/src/AppBuilder/Widgets/NewTable/_components/DataTypes/adapters/ButtonColumnAdapter.jsx:7-122]()

---

# Page: App Management Dashboard

# App Management Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/event-action-remapping.instructions.md](.github/instructions/event-action-remapping.instructions.md)
- [.version](.version)
- [frontend/.version](frontend/.version)
- [frontend/src/AppBuilder/QueryManager/Components/QueryManagerHeader.jsx](frontend/src/AppBuilder/QueryManager/Components/QueryManagerHeader.jsx)
- [frontend/src/AppBuilder/_hooks/useAppData.js](frontend/src/AppBuilder/_hooks/useAppData.js)
- [frontend/src/AppBuilder/_stores/slices/dataSourceSlice.js](frontend/src/AppBuilder/_stores/slices/dataSourceSlice.js)
- [frontend/src/GetStarted/GetStartedCard.jsx](frontend/src/GetStarted/GetStartedCard.jsx)
- [frontend/src/GetStarted/GetStartedHome.jsx](frontend/src/GetStarted/GetStartedHome.jsx)
- [frontend/src/GetStarted/withAdminOrBuilderOnly.jsx](frontend/src/GetStarted/withAdminOrBuilderOnly.jsx)
- [frontend/src/HomePage/AppCard.jsx](frontend/src/HomePage/AppCard.jsx)
- [frontend/src/HomePage/AppList.jsx](frontend/src/HomePage/AppList.jsx)
- [frontend/src/HomePage/AppMenu.jsx](frontend/src/HomePage/AppMenu.jsx)
- [frontend/src/HomePage/BlankHomePage.jsx](frontend/src/HomePage/BlankHomePage.jsx)
- [frontend/src/HomePage/BlankPage.jsx](frontend/src/HomePage/BlankPage.jsx)
- [frontend/src/HomePage/Folders.jsx](frontend/src/HomePage/Folders.jsx)
- [frontend/src/HomePage/Header.jsx](frontend/src/HomePage/Header.jsx)
- [frontend/src/HomePage/HomePage.jsx](frontend/src/HomePage/HomePage.jsx)
- [frontend/src/HomePage/styles/get-started.scss](frontend/src/HomePage/styles/get-started.scss)
- [frontend/src/_components/AppModal.jsx](frontend/src/_components/AppModal.jsx)
- [frontend/src/_components/SearchBox.jsx](frontend/src/_components/SearchBox.jsx)
- [frontend/src/_hooks/useContainerWidth.js](frontend/src/_hooks/useContainerWidth.js)
- [frontend/src/_services/folder.service.js](frontend/src/_services/folder.service.js)
- [frontend/src/_services/globalDatasource.service.js](frontend/src/_services/globalDatasource.service.js)
- [frontend/src/_styles/componentdesign.scss](frontend/src/_styles/componentdesign.scss)
- [frontend/src/_styles/theme.scss](frontend/src/_styles/theme.scss)
- [frontend/src/_styles/typography-tokens.css](frontend/src/_styles/typography-tokens.css)
- [frontend/src/_styles/typography.scss](frontend/src/_styles/typography.scss)
- [frontend/src/_ui/Icon/solidIcons/TooljetAI.jsx](frontend/src/_ui/Icon/solidIcons/TooljetAI.jsx)
- [frontend/src/components/ui/TextArea/Textarea.jsx](frontend/src/components/ui/TextArea/Textarea.jsx)
- [frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx](frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx)
- [frontend/tailwind.config.js](frontend/tailwind.config.js)
- [server/.version](server/.version)
- [server/src/helpers/layout.helper.ts](server/src/helpers/layout.helper.ts)
- [server/src/helpers/utils.helper.ts](server/src/helpers/utils.helper.ts)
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
- [server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts](server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts)

</details>



The App Management Dashboard is the central interface for managing applications in ToolJet. It provides users with the ability to create, organize, view, and manage applications, modules, and workflows based on their permissions. This document covers the structure, functionality, and implementation details of the dashboard, including its integration with the folder system and workspace branching.

## Overview and Architecture

The App Management Dashboard serves as the landing page when users log into ToolJet. It displays all the applications a user has access to, organized by folders, with options to create new applications, import existing ones, or create applications from templates.

### Dashboard Structure

```mermaid
flowchart TB
    subgraph "App Management Dashboard (Natural Language Space)"
        HomePage["HomePage Component"]
        AppList["AppList Component"]
        AppCard["AppCard Component"]
        Folders["Folders Component"]
        BlankPage["BlankPage Component"]
        
        HomePage --> Folders
        HomePage --> AppList
        HomePage --> BlankPage
        
        AppList --> AppCard
    end
    
    subgraph "Code Entity Space (frontend/src/)"
        HomePageJS["HomePage/HomePage.jsx"]
        AppListJS["HomePage/AppList.jsx"]
        AppCardJS["HomePage/AppCard.jsx"]
        FoldersJS["HomePage/Folders.jsx"]
        BlankPageJS["HomePage/BlankPage.jsx"]
        
        HomePageJS -.-> FoldersJS
        HomePageJS -.-> AppListJS
        AppListJS -.-> AppCardJS
    end
    
    subgraph "Backend Services (server/src/)"
        AppSvc["modules/apps/service.ts"]
        AppUtil["modules/apps/util.service.ts"]
        ImportSvc["modules/apps/services/app-import-export.service.ts"]
    end
    
    HomePageJS -- "API Request" --> AppSvc
    AppSvc -- "Logic" --> AppUtil
    AppSvc -- "Import/Export" --> ImportSvc
```

Sources:
- [frontend/src/HomePage/HomePage.jsx:72-159]()
- [frontend/src/HomePage/AppList.jsx:1-72]()
- [frontend/src/HomePage/AppCard.jsx:23-36]()
- [frontend/src/HomePage/Folders.jsx:22-35]()
- [server/src/modules/apps/service.ts:72-90]()
- [server/src/modules/apps/util.service.ts:57-65]()

## Key Components

### HomePage Component
The `HomePageComponent` is a class-based component that serves as the main container. It orchestrates the fetching of applications and folders, manages pagination, and handles the state for various modals.

- **Pagination**: The dashboard limits apps per page to 9 via `MAX_APPS_PER_PAGE` [frontend/src/HomePage/HomePage.jsx:71]().
- **AI Onboarding**: It handles automatic app creation from prompts or templates stored in cookies (e.g., `tj_ai_prompt`, `tj_template_id`) [frontend/src/HomePage/HomePage.jsx:175-194]().
- **State Management**: Tracks operations like `isDeletingApp`, `isCloningApp`, `isExportingApp`, and `isImportingApp` [frontend/src/HomePage/HomePage.jsx:88-91]().

### Folders Navigation
The `Folders` component manages the folder hierarchy. It uses granular permissions from the user session to determine if a user can edit or delete a specific folder.

- **Granular Permissions**: Checks `folder_group_permissions.is_all_editable` or specific IDs in `editable_folders_id` [frontend/src/HomePage/Folders.jsx:64-67]().
- **Ownership**: Users can always update or delete folders they created [frontend/src/HomePage/Folders.jsx:70-81]().
- **URL Sync**: Navigation is synchronized with the URL query parameter `?folder=FolderName` [frontend/src/HomePage/Folders.jsx:156-167]().

Sources:
- [frontend/src/HomePage/Folders.jsx:56-81]()
- [frontend/src/HomePage/HomePage.jsx:71-159]()

### App Cards and Lists
The `AppList` component maps the `apps` array to `AppCard` components. 

#### AppCard Implementation
`AppCard` handles the logic for launching or editing an app.
- **Git Branching Constraint**: Before navigating to the editor, it verifies if the current workspace branch still exists on the remote repository using `wsActions.checkBranchExistsOnRemote` to prevent editing "ghost" branches [frontend/src/HomePage/AppCard.jsx:55-68]().
- **Launch Permissions**: End-users can launch if the app is released, while builders need explicit environment access [frontend/src/HomePage/AppCard.jsx:160-175]().
- **Workflow Exception**: Workflows cannot be "launched" like frontend apps; the launch button is disabled for this type [frontend/src/HomePage/AppCard.jsx:177-195]().

Sources:
- [frontend/src/HomePage/AppCard.jsx:55-68]()
- [frontend/src/HomePage/AppCard.jsx:160-203]()

## App Lifecycle and Operations

### App Creation
The creation logic resides in the backend `AppsService`.

- **Branching Logic**: When branching is enabled, apps must be authored on feature branches. Creation on the default branch is rejected to enforce the git-sync review flow [server/src/modules/apps/service.ts:114-125]().
- **Metadata Routing**: `AppsUtilService.create` routes metadata (name, icon) to the `App` entity for workflows, but to `AppVersion` for frontend apps and modules [server/src/modules/apps/util.service.ts:131-140]().

### Import and Export Pipeline
The `AppImportExportService` manages the complex logic of moving apps between environments or workspaces.

- **Resource Mapping**: The service maintains `AppResourceMappings` to track and remap IDs for data sources, queries, versions, and layouts during import [server/src/modules/apps/services/app-import-export.service.ts:68-80]().
- **Component Revamp Handling**: The service identifies "revamped" components (e.g., `Table`, `Button`, `TextInput`) to ensure correct property migration during import [server/src/modules/apps/services/app-import-export.service.ts:91-135]().

Sources:
- [server/src/modules/apps/service.ts:114-140]()
- [server/src/modules/apps/util.service.ts:131-140]()
- [server/src/modules/apps/services/app-import-export.service.ts:68-135]()

## Workspace Branching and Git Sync

The dashboard UI dynamically adapts when Git Sync and Workspace Branching are enabled.

```mermaid
flowchart TD
    subgraph "Workspace Branching Logic (AppMenu.jsx)"
        CheckGit["Check isGitSyncEnabled"]
        CheckBranch["Check currentBranch.isDefault"]
        
        IsLocked{"Is Default Branch & Branching Enabled?"}
        
        CheckGit --> IsLocked
        CheckBranch --> IsLocked
        
        IsLocked -- "Yes" --> LockUI["Lock Folder Operations (Add/Remove)"]
        IsLocked -- "No" --> AllowUI["Allow Folder Operations"]
    end
    
    subgraph "Editor Navigation (AppCard.jsx)"
        EditClick["User clicks Edit"]
        CheckRemote["wsActions.checkBranchExistsOnRemote"]
        Navigate["Navigate to /editor/:slug"]
        
        EditClick --> CheckRemote
        CheckRemote -- "Exists" --> Navigate
    end
```

- **Branch Locking**: Folder operations (adding/removing apps) are disabled if the workspace is on the default branch and branching is enabled to maintain git consistency [frontend/src/HomePage/AppMenu.jsx:31-37]().
- **Branch Context**: The `useWorkspaceBranchesStore` provides the `wsCurrentBranch` to components like `AppCard` to validate remote status before allowing edits [frontend/src/HomePage/AppCard.jsx:44-47]().

Sources:
- [frontend/src/HomePage/AppMenu.jsx:31-37]()
- [frontend/src/HomePage/AppCard.jsx:55-69]()
- [server/src/modules/apps/service.ts:114-125]()

---

# Page: Workflows Editor

# Workflows Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress-tests/cypress/commands/workflowCommands.js](cypress-tests/cypress/commands/workflowCommands.js)
- [cypress-tests/cypress/commands/workflowsApiCommands.js](cypress-tests/cypress/commands/workflowsApiCommands.js)
- [cypress-tests/cypress/constants/selectors/workflows.js](cypress-tests/cypress/constants/selectors/workflows.js)
- [cypress-tests/cypress/constants/texts/workflows.js](cypress-tests/cypress/constants/texts/workflows.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/apiWorkflows.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/apiWorkflows.cy.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowInApp.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowInApp.cy.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWIthDatasource.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWIthDatasource.cy.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWithExportImport.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWithExportImport.cy.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWithWebhooks.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowWithWebhooks.cy.js)
- [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowfeatures.cy.js](cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowfeatures.cy.js)
- [cypress-tests/cypress/support/utils/workFlows.js](cypress-tests/cypress/support/utils/workFlows.js)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/Tabs.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/Tabs.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/index.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/index.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/styles.css](frontend/src/AppBuilder/QueryManager/QueryEditors/Restapi/styles.css)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx)
- [frontend/src/AppBuilder/_utils/async-query-handler.js](frontend/src/AppBuilder/_utils/async-query-handler.js)
- [frontend/src/_services/workflow_executions.service.js](frontend/src/_services/workflow_executions.service.js)
- [frontend/src/_services/workflow_schedules.service.js](frontend/src/_services/workflow_schedules.service.js)
- [frontend/src/_stores/queryPanelStore.js](frontend/src/_stores/queryPanelStore.js)
- [frontend/src/_stores/workflowStore.js](frontend/src/_stores/workflowStore.js)
- [frontend/src/_ui/Icon/solidIcons/RunWorkflowIcon.jsx](frontend/src/_ui/Icon/solidIcons/RunWorkflowIcon.jsx)
- [frontend/src/_ui/Select/SelectComponent.jsx](frontend/src/_ui/Select/SelectComponent.jsx)
- [frontend/src/_ui/Select/styles.js](frontend/src/_ui/Select/styles.js)
- [server/data-migrations/1735689600000-MigrateJsBundleContentToBinary.ts](server/data-migrations/1735689600000-MigrateJsBundleContentToBinary.ts)
- [server/migrations/1755863999455-CreateWorkflowBundlesTable.ts](server/migrations/1755863999455-CreateWorkflowBundlesTable.ts)
- [server/migrations/1766135986762-AddWorkflowExecutionIndexes.ts](server/migrations/1766135986762-AddWorkflowExecutionIndexes.ts)
- [server/migrations/1767175667559-AddPythonBundleColumns.ts](server/migrations/1767175667559-AddPythonBundleColumns.ts)
- [server/migrations/1767294000000-DropWorkflowBundleAppVersionUniqueConstraint.ts](server/migrations/1767294000000-DropWorkflowBundleAppVersionUniqueConstraint.ts)
- [server/migrations/1767294792000-AddWorkflowBundleLanguageUniqueIndex.ts](server/migrations/1767294792000-AddWorkflowBundleLanguageUniqueIndex.ts)
- [server/migrations/1767640122550-ChangeDependenciesToText.ts](server/migrations/1767640122550-ChangeDependenciesToText.ts)
- [server/src/dto/create-workflow-execution.dto.ts](server/src/dto/create-workflow-execution.dto.ts)
- [server/src/dto/preview-workflow-node.dto.ts](server/src/dto/preview-workflow-node.dto.ts)
- [server/src/entities/workflow_bundle.entity.ts](server/src/entities/workflow_bundle.entity.ts)
- [server/src/modules/apps/module.ts](server/src/modules/apps/module.ts)
- [server/src/modules/auth/workflow-sse-auth.guard.ts](server/src/modules/auth/workflow-sse-auth.guard.ts)
- [server/src/modules/group-permissions/module.ts](server/src/modules/group-permissions/module.ts)
- [server/src/modules/licensing/guards/webhook.guard.ts](server/src/modules/licensing/guards/webhook.guard.ts)
- [server/src/modules/licensing/guards/workflow.guard.ts](server/src/modules/licensing/guards/workflow.guard.ts)
- [server/src/modules/modules/module.ts](server/src/modules/modules/module.ts)
- [server/src/modules/versions/module.ts](server/src/modules/versions/module.ts)
- [server/src/modules/workflows/constants/feature.ts](server/src/modules/workflows/constants/feature.ts)
- [server/src/modules/workflows/constants/index.ts](server/src/modules/workflows/constants/index.ts)
- [server/src/modules/workflows/constants/queue-config.ts](server/src/modules/workflows/constants/queue-config.ts)
- [server/src/modules/workflows/controllers/workflow-bundles.controller.ts](server/src/modules/workflows/controllers/workflow-bundles.controller.ts)
- [server/src/modules/workflows/controllers/workflow-executions.controller.ts](server/src/modules/workflows/controllers/workflow-executions.controller.ts)
- [server/src/modules/workflows/controllers/workflow-schedules.controller.ts](server/src/modules/workflows/controllers/workflow-schedules.controller.ts)
- [server/src/modules/workflows/controllers/workflow-webhooks.controller.ts](server/src/modules/workflows/controllers/workflow-webhooks.controller.ts)
- [server/src/modules/workflows/dto/workflow-bundle.dto.ts](server/src/modules/workflows/dto/workflow-bundle.dto.ts)
- [server/src/modules/workflows/guards/workflow-access.guard.ts](server/src/modules/workflows/guards/workflow-access.guard.ts)
- [server/src/modules/workflows/interfaces/IBundleGenerationService.ts](server/src/modules/workflows/interfaces/IBundleGenerationService.ts)
- [server/src/modules/workflows/interfaces/INpmRegistryService.ts](server/src/modules/workflows/interfaces/INpmRegistryService.ts)
- [server/src/modules/workflows/interfaces/IPyPiRegistryService.ts](server/src/modules/workflows/interfaces/IPyPiRegistryService.ts)
- [server/src/modules/workflows/interfaces/IWorflowSchedulesController.ts](server/src/modules/workflows/interfaces/IWorflowSchedulesController.ts)
- [server/src/modules/workflows/interfaces/IWorkflowExecutionsService.ts](server/src/modules/workflows/interfaces/IWorkflowExecutionsService.ts)
- [server/src/modules/workflows/interfaces/IWorkflowSchedulesService.ts](server/src/modules/workflows/interfaces/IWorkflowSchedulesService.ts)
- [server/src/modules/workflows/interfaces/IWorkflowWebhooksController.ts](server/src/modules/workflows/interfaces/IWorkflowWebhooksController.ts)
- [server/src/modules/workflows/interfaces/IWorkflowWebhooksService.ts](server/src/modules/workflows/interfaces/IWorkflowWebhooksService.ts)
- [server/src/modules/workflows/module.ts](server/src/modules/workflows/module.ts)
- [server/src/modules/workflows/services/bundle-generation.service.ts](server/src/modules/workflows/services/bundle-generation.service.ts)
- [server/src/modules/workflows/services/bundle-service.factory.ts](server/src/modules/workflows/services/bundle-service.factory.ts)
- [server/src/modules/workflows/services/npm-registry.service.ts](server/src/modules/workflows/services/npm-registry.service.ts)
- [server/src/modules/workflows/services/pypi-registry.service.ts](server/src/modules/workflows/services/pypi-registry.service.ts)
- [server/src/modules/workflows/services/python-bundle-generation.service.ts](server/src/modules/workflows/services/python-bundle-generation.service.ts)
- [server/src/modules/workflows/services/workflow-executions.service.ts](server/src/modules/workflows/services/workflow-executions.service.ts)
- [server/src/modules/workflows/services/workflow-schedules.service.ts](server/src/modules/workflows/services/workflow-schedules.service.ts)
- [server/src/modules/workflows/services/workflow-version.util.service.ts](server/src/modules/workflows/services/workflow-version.util.service.ts)
- [server/src/modules/workflows/services/workflow-webhooks.service.ts](server/src/modules/workflows/services/workflow-webhooks.service.ts)
- [server/src/modules/workflows/types/index.ts](server/src/modules/workflows/types/index.ts)

</details>



The Workflows feature in ToolJet provides a visual interface for building complex backend automation logic. It allows developers to chain together multiple operations—such as database queries, API calls, JavaScript/Python scripts, and conditional branching—into a single executable unit. Workflows can be triggered via webhooks, schedules, or directly from ToolJet applications.

## System Architecture

The Workflows system is implemented as a specialized module within the NestJS backend and a dedicated editor page in the React frontend. It leverages a node-based execution model where data flows from a `startTrigger` through various processing nodes to an optional `response` node.

### Backend Module Configuration
The `WorkflowsModule` orchestrates the execution engine, scheduling, and external integrations. It utilizes BullMQ for managing asynchronous execution and scheduling tasks.

| Component | Responsibility |
| :--- | :--- |
| `WorkflowExecutionProcessor` | Consumes jobs from the `WORKFLOW_EXECUTION_QUEUE` to run workflow logic [server/src/modules/workflows/module.ts:90](). |
| `WorkflowScheduleProcessor` | Handles time-based triggers from the `WORKFLOW_SCHEDULE_QUEUE` [server/src/modules/workflows/module.ts:89](). |
| `WorkflowStreamService` | Manages Server-Sent Events (SSE) to provide real-time execution updates to the frontend [server/src/modules/workflows/module.ts:95](). |
| `PythonExecutorService` | Manages the execution environment for Python-based nodes [server/src/modules/workflows/module.ts:103](). |
| `WorkflowExecutionQueueService` | Interface for adding execution jobs to the BullMQ infrastructure [server/src/modules/workflows/module.ts:91](). |

**Sources:** [server/src/modules/workflows/module.ts:44-107](), [server/src/modules/workflows/module.ts:148-163]()

### Workflow Execution Flow
The following diagram illustrates the lifecycle of a workflow execution from a trigger to the final response.

**Workflow Execution Entity Space Map**
```mermaid
graph TD
    subgraph "Trigger Space"
        A["WorkflowWebhooksController"] -- "POST /v2/webhooks/workflows/:id" --> B["WorkflowExecutionsService"]
        C["WorkflowSchedulesController"] -- "Cron Trigger" --> B
        D["WorkflowExecutionsController"] -- "POST /trigger" --> B
    end

    subgraph "Execution Space"
        B -- "create()" --> E["WorkflowExecution (Entity)"]
        E -- "Queue Job" --> F["WorkflowExecutionProcessor"]
        F -- "execute()" --> G["WorkflowExecutionNode (Entity)"]
        G -- "streamSSE()" --> H["WorkflowStreamService"]
    end

    subgraph "Data Persistence"
        E -- "TypeORM" --> DB[("workflow_execution Table")]
        G -- "TypeORM" --> DB_NODE[("workflow_execution_node Table")]
        EDGE["WorkflowExecutionEdge"] -- "TypeORM" --> DB_EDGE[("workflow_execution_edge Table")]
    end

    H -- "EventSource" --> I["Frontend WorkflowEditorPage"]
```
**Sources:** [server/src/modules/workflows/module.ts:54-68](), [server/src/modules/workflows/services/workflow-executions.service.ts:15-31](), [frontend/src/_services/workflow_executions.service.js:156-160](), [server/src/modules/workflows/module.ts:133-135]()

## Key Features

### Workflow Bundles and Dependency Management
ToolJet Workflows support external libraries for JavaScript and Python nodes. The system generates "bundles" to ensure that execution environments have the necessary dependencies.
*   **JS Bundles:** Handled by `JavaScriptBundleGenerationService` and `NpmRegistryService` [server/src/modules/workflows/module.ts:71-97]().
*   **Python Bundles:** Handled by `PythonBundleGenerationService` and `PyPiRegistryService` [server/src/modules/workflows/module.ts:78-106]().
*   **Persistence:** Workflow bundles are stored in the `workflow_bundles` table, and the unique constraint on `app_version_id` was dropped to allow multiple bundles per version [server/migrations/1755863999455-CreateWorkflowBundlesTable.ts:5-20](), [server/migrations/1767294000000-DropWorkflowBundleAppVersionUniqueConstraint.ts:5-10]().

### Webhook Integration
Workflows can be exposed as HTTP endpoints via the `WorkflowWebhooksController` [server/src/modules/workflows/module.ts:57]().
*   **Security:** Webhooks are protected by the `WebhookGuard`, which validates either a workflow-specific API token (`workflowApiToken`) or a global external API token [server/src/modules/licensing/guards/webhook.guard.ts:39-40](), [server/src/modules/licensing/guards/webhook.guard.ts:121-126]().
*   **Throttling:** The system applies rate limiting via `ThrottlerModule` with configurable TTL and limits [server/src/modules/workflows/module.ts:138-147]().
*   **License Enforcement:** The guard checks for workspace and instance-level daily/monthly execution limits [server/src/modules/licensing/guards/webhook.guard.ts:49-104]().

### Execution Engine (SSE Streaming)
For real-time debugging in the Workflow Editor, the backend streams node execution results via Server-Sent Events.
*   The frontend establishes a connection using `EventSource` via `workflowExecutionsService.streamSSE(workflowExecutionId)` [frontend/src/_services/workflow_executions.service.js:156-160]().
*   Individual nodes can be previewed without running the full workflow using `previewQueryNode` [server/src/modules/workflows/services/workflow-executions.service.ts:56-66]().

## App Builder Integration

Workflows are integrated into the App Builder via a specialized query editor, allowing UI components to trigger backend logic.

### Workflows Query Editor
The `Workflows` component in the App Builder allows users to:
1.  **Select a Workflow:** Fetches available workflows for the current app context using `appsService.getWorkflows` [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx:39-48]().
2.  **Select a Version:** Filters for `PUBLISHED` versions of the selected workflow via `appVersionService.getAll` [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx:52-62]().
3.  **Configure Execution Mode:** Toggle between synchronous and asynchronous execution using `CustomToggleSwitch` [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx:135-146]().
4.  **Pass Parameters:** Define key-value pairs using `CodeHinter` that are injected into the workflow's `startTrigger.params` [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx:149-179]().

**Workflows Query Flow**
```mermaid
graph LR
    subgraph "App Builder (Frontend)"
        A["Workflows.jsx Editor"] -- "optionsChanged" --> B["QueryManager"]
        B -- "trigger()" --> C["workflowExecutionsService.trigger"]
    end

    subgraph "API Communication"
        C -- "POST /workflow_executions/:id/trigger" --> D["WorkflowExecutionsController"]
    end

    subgraph "Backend Engine"
        D -- "syncExecution: true" --> E["Execute Synchronously"]
        D -- "syncExecution: false" --> F["BullMQ Workflow Execution Queue"]
    end
```
**Sources:** [frontend/src/AppBuilder/QueryManager/QueryEditors/Workflows.jsx:107-123](), [frontend/src/_services/workflow_executions.service.js:107-123](), [server/src/modules/workflows/module.ts:45]()

## Data Structures and Interfaces

### Workflow Execution
The `IWorkflowExecutionsService` defines the contract for managing workflow runs.

```typescript
export interface IWorkflowExecutionsService {
  execute(
    workflowExecution: WorkflowExecution,
    params: Record<string, any>,
    envId: string,
    response: Response,
    throwOnError?: boolean
  ): Promise<QueryResult>;
  
  getStatus(id: string): Promise<{
    logs: unknown;
    status: boolean;
    nodes: Array<{ id: string; idOnDefinition: string; executed: boolean; result: unknown }>;
  }>;
}
```
**Sources:** [server/src/modules/workflows/interfaces/IWorkflowExecutionsService.ts:67-93]()

### Node Errors
When a node fails, the engine captures a `NodeQueryError` containing the specific node that failed, status codes, and exception details [server/src/modules/workflows/interfaces/IWorkflowExecutionsService.ts:9-44]().

## Testing and Validation
Workflows are tested using Cypress, covering scenarios such as:
*   **Start Node Inputs:** Validating JSON parameter injection [cypress-tests/cypress/support/utils/workFlows.js:6-23]().
*   **Node Chaining:** Testing data flow between `runjs1` nodes and `response1` nodes [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowfeatures.cy.js:27-49]().
*   **Large Datasets:** Ensuring the engine handles large arrays (e.g., 30,000 elements) in JS nodes [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowfeatures.cy.js:132-160](), [cypress-tests/cypress/constants/texts/workflows.js:23-24]().

**Sources:** [cypress-tests/cypress/support/utils/workFlows.js](), [cypress-tests/cypress/e2e/happyPath/workflows/eeTestcases/workflowfeatures.cy.js](), [cypress-tests/cypress/constants/texts/workflows.js]()

---

# Page: ToolJet Database UI

# ToolJet Database UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/HomePage/TemplateLibraryModal/AppList.jsx](frontend/src/HomePage/TemplateLibraryModal/AppList.jsx)
- [frontend/src/HomePage/TemplateLibraryModal/TemplateDisplay.jsx](frontend/src/HomePage/TemplateLibraryModal/TemplateDisplay.jsx)
- [frontend/src/HomePage/TemplateLibraryModal/TemplateLibraryModal.jsx](frontend/src/HomePage/TemplateLibraryModal/TemplateLibraryModal.jsx)
- [frontend/src/Routes/GroupAdminOrAdminRoute.jsx](frontend/src/Routes/GroupAdminOrAdminRoute.jsx)
- [frontend/src/Routes/MarketplaceRoute.jsx](frontend/src/Routes/MarketplaceRoute.jsx)
- [frontend/src/Routes/index.js](frontend/src/Routes/index.js)
- [frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/FileDropzone.jsx](frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/FileDropzone.jsx)
- [frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/index.jsx](frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/index.jsx)
- [frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/styles.scss](frontend/src/TooljetDatabase/Drawers/BulkUploadDrawer/styles.scss)
- [frontend/src/TooljetDatabase/Drawers/CreateColumnDrawer/index.jsx](frontend/src/TooljetDatabase/Drawers/CreateColumnDrawer/index.jsx)
- [frontend/src/TooljetDatabase/Drawers/CreateRowDrawer/index.jsx](frontend/src/TooljetDatabase/Drawers/CreateRowDrawer/index.jsx)
- [frontend/src/TooljetDatabase/Drawers/CreateTableDrawer/index.jsx](frontend/src/TooljetDatabase/Drawers/CreateTableDrawer/index.jsx)
- [frontend/src/TooljetDatabase/Drawers/EditRowDrawer/index.jsx](frontend/src/TooljetDatabase/Drawers/EditRowDrawer/index.jsx)
- [frontend/src/TooljetDatabase/Filter/index.jsx](frontend/src/TooljetDatabase/Filter/index.jsx)
- [frontend/src/TooljetDatabase/Filter/styles.scss](frontend/src/TooljetDatabase/Filter/styles.scss)
- [frontend/src/TooljetDatabase/Forms/ColumnForm.jsx](frontend/src/TooljetDatabase/Forms/ColumnForm.jsx)
- [frontend/src/TooljetDatabase/Forms/ColumnsForm.jsx](frontend/src/TooljetDatabase/Forms/ColumnsForm.jsx)
- [frontend/src/TooljetDatabase/Forms/EditColumnForm.jsx](frontend/src/TooljetDatabase/Forms/EditColumnForm.jsx)
- [frontend/src/TooljetDatabase/Forms/EditRowForm.jsx](frontend/src/TooljetDatabase/Forms/EditRowForm.jsx)
- [frontend/src/TooljetDatabase/Forms/ForeignKeyRelation.jsx](frontend/src/TooljetDatabase/Forms/ForeignKeyRelation.jsx)
- [frontend/src/TooljetDatabase/Forms/RowForm.jsx](frontend/src/TooljetDatabase/Forms/RowForm.jsx)
- [frontend/src/TooljetDatabase/Forms/TableForm.jsx](frontend/src/TooljetDatabase/Forms/TableForm.jsx)
- [frontend/src/TooljetDatabase/Forms/TableSchema.jsx](frontend/src/TooljetDatabase/Forms/TableSchema.jsx)
- [frontend/src/TooljetDatabase/Forms/styles.scss](frontend/src/TooljetDatabase/Forms/styles.scss)
- [frontend/src/TooljetDatabase/Menu/CellEditMenu/index.jsx](frontend/src/TooljetDatabase/Menu/CellEditMenu/index.jsx)
- [frontend/src/TooljetDatabase/Sidebar/index.jsx](frontend/src/TooljetDatabase/Sidebar/index.jsx)
- [frontend/src/TooljetDatabase/Sort/index.jsx](frontend/src/TooljetDatabase/Sort/index.jsx)
- [frontend/src/TooljetDatabase/Table/ActionsPopover/AddNewDataPopOver.jsx](frontend/src/TooljetDatabase/Table/ActionsPopover/AddNewDataPopOver.jsx)
- [frontend/src/TooljetDatabase/Table/ActionsPopover/index.jsx](frontend/src/TooljetDatabase/Table/ActionsPopover/index.jsx)
- [frontend/src/TooljetDatabase/Table/Footer.jsx](frontend/src/TooljetDatabase/Table/Footer.jsx)
- [frontend/src/TooljetDatabase/Table/Header.jsx](frontend/src/TooljetDatabase/Table/Header.jsx)
- [frontend/src/TooljetDatabase/Table/index.jsx](frontend/src/TooljetDatabase/Table/index.jsx)
- [frontend/src/TooljetDatabase/Table/styles.scss](frontend/src/TooljetDatabase/Table/styles.scss)
- [frontend/src/TooljetDatabase/TableListItem/ActionsPopover/index.jsx](frontend/src/TooljetDatabase/TableListItem/ActionsPopover/index.jsx)
- [frontend/src/TooljetDatabase/TableListItem/index.jsx](frontend/src/TooljetDatabase/TableListItem/index.jsx)
- [frontend/src/TooljetDatabase/TooljetDatabasePage/index.jsx](frontend/src/TooljetDatabase/TooljetDatabasePage/index.jsx)
- [frontend/src/TooljetDatabase/constants.js](frontend/src/TooljetDatabase/constants.js)
- [frontend/src/TooljetDatabase/index.jsx](frontend/src/TooljetDatabase/index.jsx)
- [frontend/src/TooljetDatabase/usePostgrestQueryBuilder.jsx](frontend/src/TooljetDatabase/usePostgrestQueryBuilder.jsx)
- [frontend/src/_helpers/postgrestQueryBuilder.js](frontend/src/_helpers/postgrestQueryBuilder.js)
- [frontend/src/_services/tooljetDatabase.service.js](frontend/src/_services/tooljetDatabase.service.js)
- [frontend/src/_styles/drawer.scss](frontend/src/_styles/drawer.scss)
- [frontend/src/_styles/global-datasources.scss](frontend/src/_styles/global-datasources.scss)
- [frontend/src/_ui/AppButton/AppButton.jsx](frontend/src/_ui/AppButton/AppButton.jsx)
- [frontend/src/_ui/AppButton/AppButton.scss](frontend/src/_ui/AppButton/AppButton.scss)
- [frontend/src/_ui/Card/Card.jsx](frontend/src/_ui/Card/Card.jsx)
- [frontend/src/_ui/Drawer/DrawerFooter/index.jsx](frontend/src/_ui/Drawer/DrawerFooter/index.jsx)
- [frontend/src/_ui/Drawer/index.jsx](frontend/src/_ui/Drawer/index.jsx)
- [frontend/src/_ui/Icon/solidIcons/UserStar.jsx](frontend/src/_ui/Icon/solidIcons/UserStar.jsx)
- [frontend/src/_ui/IndeterminateCheckbox/index.jsx](frontend/src/_ui/IndeterminateCheckbox/index.jsx)
- [frontend/src/_ui/Pagination/index.jsx](frontend/src/_ui/Pagination/index.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissionResources/VirtualizedUserList.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissionResources/VirtualizedUserList.jsx)
- [frontend/src/modules/common/components/BaseSettingsMenu/BaseSettingsMenu.jsx](frontend/src/modules/common/components/BaseSettingsMenu/BaseSettingsMenu.jsx)
- [frontend/src/modules/dataSources/components/GlobalDataSources/index.jsx](frontend/src/modules/dataSources/components/GlobalDataSources/index.jsx)
- [frontend/src/modules/dataSources/components/MarketplaceBanner/index.jsx](frontend/src/modules/dataSources/components/MarketplaceBanner/index.jsx)
- [frontend/src/modules/dataSources/components/MarketplaceBanner/marketplace-banner.scss](frontend/src/modules/dataSources/components/MarketplaceBanner/marketplace-banner.scss)

</details>



ToolJet Database is a built-in relational database management system integrated directly into the ToolJet platform. It provides a visual interface for managing data structures (tables, columns, rows) and a proxy service to interact with these structures via the PostgREST engine. This page documents the frontend components that comprise the Database UI and the query editor used within the App Builder.

## System Overview

The ToolJet Database UI is primarily located within the `TooljetDatabase` directory and utilizes a centralized React Context (`TooljetDatabaseContext`) to manage the state of the table browser, including schema metadata, column definitions, and active query filters [frontend/src/TooljetDatabase/Table/index.jsx:38-60]().

### Data Flow and PostgREST Proxy
Interaction with the underlying PostgreSQL database is handled via the `tooljetDatabaseService`, which communicates with the backend's proxy services.
*   **PostgrestQueryBuilder**: A utility class used to construct complex URL queries for filtering, sorting, and pagination [frontend/src/_helpers/postgrestQueryBuilder.js:1-10]().
*   **Proxying**: The UI sends requests to the `tooljetDatabaseService`, which abstracts the API calls to the ToolJet server [frontend/src/TooljetDatabase/Table/index.jsx:115-120]().

## Table Browser and Grid

The main interface for viewing and editing data is the `Table` component. It uses `react-table` for grid rendering and implements custom cell editors for inline data manipulation [frontend/src/TooljetDatabase/Table/index.jsx:3-10]().

### Key Features
*   **Cell Editing**: Users can click cells to trigger the `CellEditMenu`. This menu handles various data types including booleans, timestamps, and foreign keys [frontend/src/TooljetDatabase/Menu/CellEditMenu/index.jsx:19-45]().
*   **Foreign Key Caching**: To provide dropdowns for foreign key columns, the UI fetches and caches referenced table data using `fetchAllFkData` and stores them in `cachedOptions` [frontend/src/TooljetDatabase/Table/index.jsx:153-177]().
*   **Navigation**: Implements keyboard navigation (Arrow keys, Enter to save, Esc to discard) for rapid data entry [frontend/src/TooljetDatabase/Menu/CellEditMenu/index.jsx:130-166]().
*   **Bulk Operations**: Supports bulk CSV uploads via `tooljetDatabaseService.bulkUpload` with file size validation [frontend/src/TooljetDatabase/Table/Header.jsx:86-134]().

### Component Architecture: Table Interface
The following diagram maps the UI components to their implementation files.

```mermaid
graph TD
    subgraph "Table UI Entities"
        TJDB_PAGE["TooljetDatabasePage"] -- "provides context" --> CONTEXT["TooljetDatabaseContext"]
        CONTEXT --> TABLE_GRID["Table Component"]
        TABLE_GRID --> HEADER["TjdbTableHeader"]
        TABLE_GRID --> FOOTER["TableFooter"]
        TABLE_GRID --> CELL_MENU["CellEditMenu"]
        CELL_MENU --> HINTER["CellHinterWrapper"]
    end

    subgraph "Code Implementation"
        TJDB_PAGE_FILE["TooljetDatabasePage/index.jsx"]
        CONTEXT_FILE["TooljetDatabase/index.jsx"]
        TABLE_FILE["TooljetDatabase/Table/index.jsx"]
        HEADER_FILE["TooljetDatabase/Table/Header.jsx"]
        CELL_MENU_FILE["TooljetDatabase/Menu/CellEditMenu/index.jsx"]
        HINTER_FILE["TooljetDatabase/Menu/CellEditMenu/CellHinterWrapper.jsx"]
    end

    TJDB_PAGE --- TJDB_PAGE_FILE
    CONTEXT --- CONTEXT_FILE
    TABLE_GRID --- TABLE_FILE
    HEADER --- HEADER_FILE
    CELL_MENU --- CELL_MENU_FILE
    HINTER --- HINTER_FILE
```
**Sources:** [frontend/src/TooljetDatabase/Table/index.jsx:37-60](), [frontend/src/TooljetDatabase/index.jsx:1-20](), [frontend/src/TooljetDatabase/Menu/CellEditMenu/index.jsx:19-45](), [frontend/src/TooljetDatabase/Table/Header.jsx:19-36]()

## Data Modification Forms

ToolJet Database uses Drawers to host forms for adding or editing rows and columns.

### Row Management
*   **RowForm**: Used for creating new records. It evaluates column constraints (Primary Key, Not Null) and provides specific inputs like `DateTimePicker` for time zones [frontend/src/TooljetDatabase/Forms/RowForm.jsx:46-53](). It uses `CodeHinter` for advanced data entry [frontend/src/TooljetDatabase/Forms/RowForm.jsx:18]().
*   **EditRowForm**: Fetches existing record data and allows modification. It supports "Default" and "Null" toggles to revert values to schema defaults [frontend/src/TooljetDatabase/Forms/EditRowForm.jsx:51-60](). It utilizes `compareValueInObject` for deep comparison of JSONB fields [frontend/src/TooljetDatabase/Forms/EditRowForm.jsx:26-41]().

### Column Management
*   **ColumnForm**: Handles column creation, including data type selection (e.g., `serial`, `varchar`, `jsonb`) and constraint definitions [frontend/src/TooljetDatabase/Forms/ColumnForm.jsx:27-35]().
*   **EditColumnForm**: Allows renaming columns and changing data types. It includes logic to validate default values against foreign key constraints [frontend/src/TooljetDatabase/Forms/EditColumnForm.jsx:108-160]().
*   **ForeignKeyTableForm**: A specialized sub-form for defining relationships between tables, specifying target tables, and `ON DELETE`/`ON UPDATE` actions [frontend/src/TooljetDatabase/Forms/EditColumnForm.jsx:16]().

**Sources:** [frontend/src/TooljetDatabase/Forms/RowForm.jsx:67-87](), [frontend/src/TooljetDatabase/Forms/EditRowForm.jsx:186-200](), [frontend/src/TooljetDatabase/Forms/ColumnForm.jsx:82-92](), [frontend/src/TooljetDatabase/Forms/EditColumnForm.jsx:37-46]()

## ToolJet Database Query Editor

Within the App Builder, the query editor provides the interface for operations targeting the ToolJet Database.

### Operation Types
The editor supports several GUI-based operations:
1.  **List Rows**: Supports filtering, sorting, and pagination.
2.  **Create/Update/Delete**: Visual builders for DML operations.
3.  **Bulk Operations**: Specialized handlers for high-volume data handling using primary keys.
4.  **Join Tables**: A visual join builder that manages relations between multiple tables.

### Logic Flow: Query Construction
The following diagram illustrates how the Query Editor translates user input into a database request.

```mermaid
sequenceDiagram
    participant User
    participant Editor as ToolJetDbOperations
    participant Builder as PostgrestQueryBuilder
    participant Service as tooljetDatabaseService
    participant API as ToolJetBackend

    User->>Editor: Selects "List Rows" & Adds Filter
    Editor->>Builder: new PostgrestQueryBuilder()
    Builder-->>Editor: URL Query String (e.g. ?id=eq.1)
    User->>Editor: Clicks "Run Query"
    Editor->>Service: findOne(orgId, tableId, query)
    Service->>API: HTTP GET /api/tooljet-db/proxy/...
    API-->>User: JSON Result Set
```
**Sources:** [frontend/src/TooljetDatabase/Table/index.jsx:107-113](), [frontend/src/_helpers/postgrestQueryBuilder.js:1-10](), [frontend/src/_services/tooljetDatabase.service.js:1-20]()

## Filtering and Sorting

The UI provides a robust filtering and sorting engine implemented in `Filter/index.jsx` and `Sort/index.jsx`.

*   **Filter Logic**: Filters are built using operators such as `eq`, `neq`, `gt`, `lt`, `like`, and `ilike`. These are mapped to PostgREST syntax and managed via `handleBuildFilterQuery` [frontend/src/TooljetDatabase/Table/Header.jsx:44-58]().
*   **Sort Logic**: Supports multi-column sorting with `ASC` and `DESC` directions [frontend/src/TooljetDatabase/Table/Header.jsx:46-50]().

**Sources:** [frontend/src/TooljetDatabase/Table/Header.jsx:44-58](), [frontend/src/TooljetDatabase/Filter/index.jsx:1-15]()

## Technical Constants and Helpers

| Concept | Implementation Reference | Description |
| :--- | :--- | :--- |
| **Data Types** | `dataTypes` [frontend/src/TooljetDatabase/constants.js]() | Definitions for `integer`, `boolean`, `text`, `jsonb`, `timestamp with time zone`, etc. |
| **Error Handling** | `postgresErrorCode` [frontend/src/TooljetDatabase/constants.js]() | Mapping of PG error codes to user-friendly messages used in forms. |
| **PostgREST Builder** | `PostgrestQueryBuilder` [frontend/src/_helpers/postgrestQueryBuilder.js]() | Utility to chain `.select()`, `.eq()`, `.order()`, and `.is()`. |
| **Timezone Utils** | `getLocalTimeZone` [frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/util.js]() | Helpers for handling `timestamp with time zone` fields and UTC offsets. |

**Sources:** [frontend/src/TooljetDatabase/constants.js:1-20](), [frontend/src/_helpers/postgrestQueryBuilder.js:1-30](), [frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/util.js:1-10]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/modules/app/constants/module-info.ts](server/src/modules/app/constants/module-info.ts)
- [server/src/modules/app/constants/modules.ts](server/src/modules/app/constants/modules.ts)
- [server/src/modules/app/loader.ts](server/src/modules/app/loader.ts)
- [server/src/modules/app/module.ts](server/src/modules/app/module.ts)
- [server/src/modules/data-query-folders/ability/guard.ts](server/src/modules/data-query-folders/ability/guard.ts)
- [server/src/modules/data-query-folders/ability/index.ts](server/src/modules/data-query-folders/ability/index.ts)
- [server/src/modules/data-query-folders/constants/index.ts](server/src/modules/data-query-folders/constants/index.ts)
- [server/src/modules/data-query-folders/interfaces/IController.ts](server/src/modules/data-query-folders/interfaces/IController.ts)
- [server/src/modules/data-query-folders/interfaces/IService.ts](server/src/modules/data-query-folders/interfaces/IService.ts)
- [server/src/modules/data-query-folders/interfaces/IUtilService.ts](server/src/modules/data-query-folders/interfaces/IUtilService.ts)
- [server/src/modules/data-query-folders/types/index.ts](server/src/modules/data-query-folders/types/index.ts)
- [server/src/modules/logging/constant.ts](server/src/modules/logging/constant.ts)
- [server/src/modules/logging/module.ts](server/src/modules/logging/module.ts)
- [server/src/modules/logging/service.ts](server/src/modules/logging/service.ts)
- [server/src/modules/logging/services/typeorm-logger.service.ts](server/src/modules/logging/services/typeorm-logger.service.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)

</details>



The ToolJet backend is a [NestJS](https://nestjs.com/)-based application that serves as the core engine for the platform. It manages the application lifecycle, orchestrates data source connections, handles authentication and authorization, and provides a RESTful API for the frontend client.

For details on specific subsystems, see the child pages:
- [Data Sources and Plugins](#3.1)
- [Authentication and User Management](#3.2)
- [App Versioning and Environments](#3.3)
- [Git Sync and Workspace Branching](#3.4)

## Architecture and Core Technologies

The backend follows a modular architecture using the NestJS framework. It leverages [TypeORM](https://typeorm.io/) for database interactions and [PostgreSQL](https://www.postgresql.org/) for persistent storage.

### Technology Stack
- **Framework**: NestJS [server/package.json:67-69]()
- **ORM**: TypeORM [server/package.json:124]()
- **Database**: PostgreSQL (via `pg` driver) [server/package.json:149]()
- **Authorization**: CASL [server/package.json:59]()
- **Observability**: OpenTelemetry & Sentry [server/package.json:84-97]()
- **Task Queues**: BullMQ (Redis-backed) [server/package.json:109]()

### System Entry Point
The application bootstraps in `server/src/main.ts`. It initializes the NestJS application instance, configures global middleware (CORS, security headers via `helmet`, cookie parsing), and attaches the WebSocket adapter for real-time features like collaboration [server/src/main.ts:2-5](), [server/src/main.ts:183]().

Sources: [server/package.json:51-132](), [server/src/main.ts:1-156]()

## Server Configuration and Bootstrapping

ToolJet utilizes environment variables for configuration, defined in a `.env` file. Key configurations include database credentials, encryption keys, and edition settings [server/src/main.ts:11-17]().

### Initialization Flow
The `bootstrap` function in `main.ts` executes the following sequence:
1. **App Creation**: Initializes `NestFactory.create` with `AppModule` [server/src/main.ts:46-49]().
2. **Edition Check**: Determines if the instance is Community Edition (CE) or Enterprise Edition (EE) via `validateEdition` [server/src/main.ts:57]().
3. **Observability**: Initializes OpenTelemetry (OTEL) tracing before other modules load [server/src/main.ts:1](), [server/src/main.ts:85]().
4. **Static Assets**: Configures the server to serve the React frontend if `SERVE_CLIENT` is enabled, replacing subpath placeholders for production builds [server/src/main.ts:73-77]().

### Code-to-Entity Bridge: Bootstrap Sequence
```mermaid
flowchart TD
    Start["main.ts: bootstrap()"] --> Create["NestFactory.create(AppModule.register())"]
    Create --> Config["ConfigService: Load Env"]
    Config --> Edition["validateEdition(app)"]
    Edition --> Security["setSecurityHeaders(app)"]
    Security --> WS["app.useWebSocketAdapter(new WsAdapter(app))"]
    WS --> Listen["app.listen(port, listen_addr)"]
    
    subgraph "Middleware & Helpers"
        Security --> Helmet["helmet()"]
        Security --> Cookie["cookieParser()"]
        Security --> OTEL["initializeOtel(app)"]
        Security --> Sentry["initSentry(app)"]
    end
```
Sources: [server/src/main.ts:40-156](), [server/src/helpers/bootstrap.helper.ts:1-123](), [server/src/otel/tracing.ts:47-148]()

## Data Handling and Entities

ToolJet manages two distinct database contexts:
1. **Application DB**: Stores metadata for apps, versions, users, and organizations.
2. **ToolJet DB**: A managed internal database for users to store application data.

### Primary Entities
| Entity Name | Description |
| :--- | :--- |
| `App` | Root entity for a ToolJet application or module. |
| `AppVersion` | Stores the JSON definition of an app at a specific version. |
| `User` | Represents a platform user with profile and auth data. |
| `DataSource` | Configuration for external integrations (DBs, APIs). |
| `DataQuery` | The logic for fetching/mutating data from a `DataSource`. |

### Code-to-Entity Bridge: Observability & Tracing
```mermaid
flowchart LR
    Request["Incoming HTTP Request"] --> ExpressInstr["ExpressInstrumentation"]
    ExpressInstr --> NestInstr["NestInstrumentation"]
    NestInstr --> PGInstr["PgInstrumentation"]
    PGInstr --> DB["PostgreSQL: db.statement"]
    
    subgraph "Telemetry Export"
        NestInstr -- "BatchSpanProcessor" --> TraceExp["OTLPTraceExporter"]
        NestInstr -- "PeriodicMetricReader" --> MetricExp["OTLPMetricExporter"]
    end
```
Sources: [server/src/otel/tracing.ts:82-148](), [server/src/main.ts:1-9]()

## API and Controllers

The backend exposes a REST API organized by modules. The system uses a global prefix (typically `/api`) for all endpoints [server/src/main.ts:101]().

### Core Services
- **AppModule**: The root module that registers all sub-modules [server/src/main.ts:46]().
- **ConfigService**: Handles environment-based configuration across the backend [server/src/main.ts:51]().
- **GuardValidator**: Validates that controllers are properly protected by `AbilityGuard` [server/src/main.ts:132-133]().

### Database Migrations
ToolJet uses TypeORM for migrations, supporting both schema and data updates:
- **Schema Migrations**: Handled by `db:migrate` [server/package.json:28]().
- **Data Migrations**: Handled by `db:migrate:data` for content-specific updates [server/package.json:29]().

Sources: [server/package.json:25-37](), [server/src/main.ts:98-134]()

## Child Page Overviews

### [Data Sources and Plugins](#3.1)
Explains the interface for connecting to external systems. It details how the backend uses the `@tooljet/plugins` workspace to execute operations across diverse data sources like PostgreSQL, MySQL, and REST APIs [server/package.json:102]().

### [Authentication and User Management](#3.2)
Covers the multi-tenant architecture, SSO integrations (Google, GitHub, OIDC, SAML, LDAP), and the CASL-based permission system [server/package.json:59](), [server/package.json:146]().

### [App Versioning and Environments](#3.3)
Details the lifecycle of an application from `DRAFT` to `PUBLISHED`. It explains how ToolJet manages different configurations across Development, Staging, and Production environments.

### [Git Sync and Workspace Branching](#3.4)
Documents the integration with remote Git repositories using `simple-git`, allowing for version control of application definitions and collaborative development through workspace branching [server/package.json:120]().

---

# Page: Data Sources and Plugins

# Data Sources and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/maketplace-plugins-deploy.yml](.github/workflows/maketplace-plugins-deploy.yml)
- [.github/workflows/marketplace-plugins-deploy-production.yml](.github/workflows/marketplace-plugins-deploy-production.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [docs/docs/data-sources/athena.md](docs/docs/data-sources/athena.md)
- [docs/static/img/datasource-reference/athena/athena-connection.png](docs/static/img/datasource-reference/athena/athena-connection.png)
- [docs/static/img/datasource-reference/athena/athena-query.png](docs/static/img/datasource-reference/athena/athena-query.png)
- [frontend/assets/images/icons/ai-tag.svg](frontend/assets/images/icons/ai-tag.svg)
- [frontend/src/AppBuilder/CodeBuilder/Elements/BoxShadow.jsx](frontend/src/AppBuilder/CodeBuilder/Elements/BoxShadow.jsx)
- [frontend/src/AppBuilder/CodeBuilder/Elements/Color.jsx](frontend/src/AppBuilder/CodeBuilder/Elements/Color.jsx)
- [frontend/src/AppBuilder/Popups/Popups.jsx](frontend/src/AppBuilder/Popups/Popups.jsx)
- [frontend/src/AppBuilder/Popups/QueryConfirmPopup.jsx](frontend/src/AppBuilder/Popups/QueryConfirmPopup.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/ChangeDataSource.jsx](frontend/src/AppBuilder/QueryManager/Components/ChangeDataSource.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/ConfirmationInputs.jsx](frontend/src/AppBuilder/QueryManager/Components/ConfirmationInputs.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/ConfirmationInputs.scss](frontend/src/AppBuilder/QueryManager/Components/ConfirmationInputs.scss)
- [frontend/src/AppBuilder/QueryManager/Components/CustomToggleSwitch.jsx](frontend/src/AppBuilder/QueryManager/Components/CustomToggleSwitch.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/Transformation.jsx](frontend/src/AppBuilder/QueryManager/Components/Transformation.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/GRPCv2.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/GRPCv2.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/ToolJetDbOperations.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/ToolJetDbOperations.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/grpcv2.scss](frontend/src/AppBuilder/QueryManager/QueryEditors/grpcv2.scss)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/index.js](frontend/src/AppBuilder/QueryManager/QueryEditors/index.js)
- [frontend/src/AppBuilder/_utils/queryPanel.js](frontend/src/AppBuilder/_utils/queryPanel.js)
- [frontend/src/MarketplacePage/InstalledPlugins.jsx](frontend/src/MarketplacePage/InstalledPlugins.jsx)
- [frontend/src/MarketplacePage/MarketplaceCard.jsx](frontend/src/MarketplacePage/MarketplaceCard.jsx)
- [frontend/src/MarketplacePage/MarketplacePlugins.jsx](frontend/src/MarketplacePage/MarketplacePlugins.jsx)
- [frontend/src/MarketplacePage/index.jsx](frontend/src/MarketplacePage/index.jsx)
- [frontend/src/MarketplacePage/utils.js](frontend/src/MarketplacePage/utils.js)
- [frontend/src/Oauth2/Authorize.jsx](frontend/src/Oauth2/Authorize.jsx)
- [frontend/src/_components/ApiEndpointInput.jsx](frontend/src/_components/ApiEndpointInput.jsx)
- [frontend/src/_components/ApiEndpointInputOld.jsx](frontend/src/_components/ApiEndpointInputOld.jsx)
- [frontend/src/_components/ConfirmDialog.jsx](frontend/src/_components/ConfirmDialog.jsx)
- [frontend/src/_components/DynamicForm.jsx](frontend/src/_components/DynamicForm.jsx)
- [frontend/src/_components/DynamicFormV2.jsx](frontend/src/_components/DynamicFormV2.jsx)
- [frontend/src/_components/EncyrptedFieldWrapper.jsx](frontend/src/_components/EncyrptedFieldWrapper.jsx)
- [frontend/src/_components/Googlesheets.jsx](frontend/src/_components/Googlesheets.jsx)
- [frontend/src/_components/OAuthWrapper.jsx](frontend/src/_components/OAuthWrapper.jsx)
- [frontend/src/_components/OrgConstantsVariablesResolver/OrgConstantsVariablesPreviewBox.jsx](frontend/src/_components/OrgConstantsVariablesResolver/OrgConstantsVariablesPreviewBox.jsx)
- [frontend/src/_components/index.js](frontend/src/_components/index.js)
- [frontend/src/_helpers/autoFillStrategies/mongodbAutoFillStategy.js](frontend/src/_helpers/autoFillStrategies/mongodbAutoFillStategy.js)
- [frontend/src/_helpers/autoFillStrategies/postgresqlAutoFillStrategy.js](frontend/src/_helpers/autoFillStrategies/postgresqlAutoFillStrategy.js)
- [frontend/src/_helpers/dataSourceSchemaManager.js](frontend/src/_helpers/dataSourceSchemaManager.js)
- [frontend/src/_helpers/mongoDbHelpers.js](frontend/src/_helpers/mongoDbHelpers.js)
- [frontend/src/_helpers/postgresHelpers.js](frontend/src/_helpers/postgresHelpers.js)
- [frontend/src/_hooks/useConnectionStringAutofill.jsx](frontend/src/_hooks/useConnectionStringAutofill.jsx)
- [frontend/src/_hooks/useGlobalDatasourceUnsavedChanges.js](frontend/src/_hooks/useGlobalDatasourceUnsavedChanges.js)
- [frontend/src/_services/datasource.service.js](frontend/src/_services/datasource.service.js)
- [frontend/src/_stores/dataSourcesStore.js](frontend/src/_stores/dataSourcesStore.js)
- [frontend/src/_styles/dropdown-custom.scss](frontend/src/_styles/dropdown-custom.scss)
- [frontend/src/_ui/Accordion/AccordionItem.js](frontend/src/_ui/Accordion/AccordionItem.js)
- [frontend/src/_ui/AiBanner.jsx](frontend/src/_ui/AiBanner.jsx)
- [frontend/src/_ui/HttpHeaders/SourceEditor.jsx](frontend/src/_ui/HttpHeaders/SourceEditor.jsx)
- [frontend/src/_ui/HttpHeaders/index.js](frontend/src/_ui/HttpHeaders/index.js)
- [frontend/src/_ui/HttpHeaders/sourceEditorStyles.scss](frontend/src/_ui/HttpHeaders/sourceEditorStyles.scss)
- [frontend/src/_ui/Input-V3/index.js](frontend/src/_ui/Input-V3/index.js)
- [frontend/src/_ui/Input/index.js](frontend/src/_ui/Input/index.js)
- [frontend/src/_ui/OAuth/Authentication.jsx](frontend/src/_ui/OAuth/Authentication.jsx)
- [frontend/src/_ui/OAuth/GrantTypes.jsx](frontend/src/_ui/OAuth/GrantTypes.jsx)
- [frontend/src/_ui/OAuth/GrpcAuthentication.jsx](frontend/src/_ui/OAuth/GrpcAuthentication.jsx)
- [frontend/src/_ui/OAuth/index.js](frontend/src/_ui/OAuth/index.js)
- [frontend/src/_ui/Radio/index.js](frontend/src/_ui/Radio/index.js)
- [frontend/src/modules/common/components/BaseColorSwatches/BaseColorSwatches.jsx](frontend/src/modules/common/components/BaseColorSwatches/BaseColorSwatches.jsx)
- [frontend/src/modules/dataSources/components/DataSourceManager/DataSourceManager.jsx](frontend/src/modules/dataSources/components/DataSourceManager/DataSourceManager.jsx)
- [frontend/src/modules/dataSources/components/DataSourceManager/TestConnection.jsx](frontend/src/modules/dataSources/components/DataSourceManager/TestConnection.jsx)
- [frontend/src/modules/dataSources/components/LIstItem/index.jsx](frontend/src/modules/dataSources/components/LIstItem/index.jsx)
- [frontend/src/modules/dataSources/index.js](frontend/src/modules/dataSources/index.js)
- [frontend/src/modules/dataSources/pages/GlobalDataSourcesPage/index.jsx](frontend/src/modules/dataSources/pages/GlobalDataSourcesPage/index.jsx)
- [marketplace/package-lock.json](marketplace/package-lock.json)
- [marketplace/package.json](marketplace/package.json)
- [marketplace/plugins/anthropic/lib/index.ts](marketplace/plugins/anthropic/lib/index.ts)
- [marketplace/plugins/anthropic/lib/manifest.json](marketplace/plugins/anthropic/lib/manifest.json)
- [marketplace/plugins/anthropic/lib/operations.json](marketplace/plugins/anthropic/lib/operations.json)
- [marketplace/plugins/anthropic/lib/query_operations.ts](marketplace/plugins/anthropic/lib/query_operations.ts)
- [marketplace/plugins/anthropic/lib/types.ts](marketplace/plugins/anthropic/lib/types.ts)
- [marketplace/plugins/gemini/lib/index.ts](marketplace/plugins/gemini/lib/index.ts)
- [marketplace/plugins/gemini/lib/manifest.json](marketplace/plugins/gemini/lib/manifest.json)
- [marketplace/plugins/gemini/lib/operations.json](marketplace/plugins/gemini/lib/operations.json)
- [marketplace/plugins/openai/.gitignore](marketplace/plugins/openai/.gitignore)
- [marketplace/plugins/openai/README.md](marketplace/plugins/openai/README.md)
- [marketplace/plugins/openai/__tests__/index.js](marketplace/plugins/openai/__tests__/index.js)
- [marketplace/plugins/openai/lib/icon.svg](marketplace/plugins/openai/lib/icon.svg)
- [marketplace/plugins/openai/lib/index.ts](marketplace/plugins/openai/lib/index.ts)
- [marketplace/plugins/openai/lib/manifest.json](marketplace/plugins/openai/lib/manifest.json)
- [marketplace/plugins/openai/lib/operations.json](marketplace/plugins/openai/lib/operations.json)
- [marketplace/plugins/openai/lib/query_operations.ts](marketplace/plugins/openai/lib/query_operations.ts)
- [marketplace/plugins/openai/lib/types.ts](marketplace/plugins/openai/lib/types.ts)
- [marketplace/plugins/openai/package.json](marketplace/plugins/openai/package.json)
- [marketplace/plugins/quickbooks/lib/index.ts](marketplace/plugins/quickbooks/lib/index.ts)
- [marketplace/plugins/quickbooks/lib/manifest.json](marketplace/plugins/quickbooks/lib/manifest.json)
- [marketplace/plugins/quickbooks/openapi-specs/accounting.yaml](marketplace/plugins/quickbooks/openapi-specs/accounting.yaml)
- [marketplace/plugins/quickbooks/package.json](marketplace/plugins/quickbooks/package.json)
- [marketplace/plugins/s3/lib/index.ts](marketplace/plugins/s3/lib/index.ts)
- [marketplace/plugins/s3/lib/operations.json](marketplace/plugins/s3/lib/operations.json)
- [marketplace/plugins/s3/lib/query_operations.ts](marketplace/plugins/s3/lib/query_operations.ts)
- [marketplace/plugins/s3/lib/types.ts](marketplace/plugins/s3/lib/types.ts)
- [marketplace/scripts/upload-to-s3.js](marketplace/scripts/upload-to-s3.js)
- [marketplace/scripts/upload-to-s3.sh](marketplace/scripts/upload-to-s3.sh)
- [plugins/jest.config.js](plugins/jest.config.js)
- [plugins/package-lock.json](plugins/package-lock.json)
- [plugins/package.json](plugins/package.json)
- [plugins/packages/airtable/lib/operations.json](plugins/packages/airtable/lib/operations.json)
- [plugins/packages/airtable/lib/types.ts](plugins/packages/airtable/lib/types.ts)
- [plugins/packages/amazonses/lib/index.ts](plugins/packages/amazonses/lib/index.ts)
- [plugins/packages/amazonses/lib/manifest.json](plugins/packages/amazonses/lib/manifest.json)
- [plugins/packages/amazonses/lib/operations.json](plugins/packages/amazonses/lib/operations.json)
- [plugins/packages/amazonses/lib/types.ts](plugins/packages/amazonses/lib/types.ts)
- [plugins/packages/amazonses/package.json](plugins/packages/amazonses/package.json)
- [plugins/packages/athena/.gitignore](plugins/packages/athena/.gitignore)
- [plugins/packages/athena/README.md](plugins/packages/athena/README.md)
- [plugins/packages/athena/__tests__/index.js](plugins/packages/athena/__tests__/index.js)
- [plugins/packages/athena/lib/icon.svg](plugins/packages/athena/lib/icon.svg)
- [plugins/packages/athena/lib/index.ts](plugins/packages/athena/lib/index.ts)
- [plugins/packages/athena/lib/manifest.json](plugins/packages/athena/lib/manifest.json)
- [plugins/packages/athena/lib/operations.json](plugins/packages/athena/lib/operations.json)
- [plugins/packages/athena/lib/types.ts](plugins/packages/athena/lib/types.ts)
- [plugins/packages/athena/package.json](plugins/packages/athena/package.json)
- [plugins/packages/common/lib/index.ts](plugins/packages/common/lib/index.ts)
- [plugins/packages/common/lib/oauth.ts](plugins/packages/common/lib/oauth.ts)
- [plugins/packages/common/lib/queryBuilder.ts](plugins/packages/common/lib/queryBuilder.ts)
- [plugins/packages/common/lib/query_service.interface.ts](plugins/packages/common/lib/query_service.interface.ts)
- [plugins/packages/common/lib/ssrf-protection.ts](plugins/packages/common/lib/ssrf-protection.ts)
- [plugins/packages/common/lib/utils.helper.ts](plugins/packages/common/lib/utils.helper.ts)
- [plugins/packages/databricks/lib/index.ts](plugins/packages/databricks/lib/index.ts)
- [plugins/packages/databricks/lib/manifest.json](plugins/packages/databricks/lib/manifest.json)
- [plugins/packages/databricks/lib/operations.json](plugins/packages/databricks/lib/operations.json)
- [plugins/packages/databricks/lib/types.ts](plugins/packages/databricks/lib/types.ts)
- [plugins/packages/databricks/package.json](plugins/packages/databricks/package.json)
- [plugins/packages/dynamodb/lib/index.ts](plugins/packages/dynamodb/lib/index.ts)
- [plugins/packages/dynamodb/lib/manifest.json](plugins/packages/dynamodb/lib/manifest.json)
- [plugins/packages/dynamodb/lib/operations.json](plugins/packages/dynamodb/lib/operations.json)
- [plugins/packages/dynamodb/lib/operations.ts](plugins/packages/dynamodb/lib/operations.ts)
- [plugins/packages/dynamodb/lib/types.ts](plugins/packages/dynamodb/lib/types.ts)
- [plugins/packages/dynamodb/package.json](plugins/packages/dynamodb/package.json)
- [plugins/packages/elasticsearch/lib/operations.json](plugins/packages/elasticsearch/lib/operations.json)
- [plugins/packages/firestore/lib/operations.json](plugins/packages/firestore/lib/operations.json)
- [plugins/packages/firestore/lib/types.ts](plugins/packages/firestore/lib/types.ts)
- [plugins/packages/gcs/lib/types.ts](plugins/packages/gcs/lib/types.ts)
- [plugins/packages/googlesheets/__tests__/googlesheets.test.js](plugins/packages/googlesheets/__tests__/googlesheets.test.js)
- [plugins/packages/googlesheets/lib/index.ts](plugins/packages/googlesheets/lib/index.ts)
- [plugins/packages/googlesheets/lib/operations.json](plugins/packages/googlesheets/lib/operations.json)
- [plugins/packages/googlesheets/lib/operations.ts](plugins/packages/googlesheets/lib/operations.ts)
- [plugins/packages/googlesheets/lib/types.ts](plugins/packages/googlesheets/lib/types.ts)
- [plugins/packages/grpcv2/lib/index.ts](plugins/packages/grpcv2/lib/index.ts)
- [plugins/packages/grpcv2/lib/manifest.json](plugins/packages/grpcv2/lib/manifest.json)
- [plugins/packages/grpcv2/lib/operations.ts](plugins/packages/grpcv2/lib/operations.ts)
- [plugins/packages/grpcv2/lib/types.ts](plugins/packages/grpcv2/lib/types.ts)
- [plugins/packages/grpcv2/package.json](plugins/packages/grpcv2/package.json)
- [plugins/packages/ibmdb/lib/icon.svg](plugins/packages/ibmdb/lib/icon.svg)
- [plugins/packages/ibmdb/lib/index.ts](plugins/packages/ibmdb/lib/index.ts)
- [plugins/packages/ibmdb/lib/manifest.json](plugins/packages/ibmdb/lib/manifest.json)
- [plugins/packages/ibmdb/lib/operations.json](plugins/packages/ibmdb/lib/operations.json)
- [plugins/packages/ibmdb/lib/types.ts](plugins/packages/ibmdb/lib/types.ts)
- [plugins/packages/ibmdb/package.json](plugins/packages/ibmdb/package.json)
- [plugins/packages/ibmdb/tsconfig.json](plugins/packages/ibmdb/tsconfig.json)
- [plugins/packages/mariadb/.gitignore](plugins/packages/mariadb/.gitignore)
- [plugins/packages/mariadb/README.md](plugins/packages/mariadb/README.md)
- [plugins/packages/mariadb/__tests__/index.js](plugins/packages/mariadb/__tests__/index.js)
- [plugins/packages/mariadb/lib/icon.svg](plugins/packages/mariadb/lib/icon.svg)
- [plugins/packages/mariadb/lib/index.ts](plugins/packages/mariadb/lib/index.ts)
- [plugins/packages/mariadb/lib/manifest.json](plugins/packages/mariadb/lib/manifest.json)
- [plugins/packages/mariadb/lib/operations.json](plugins/packages/mariadb/lib/operations.json)
- [plugins/packages/mariadb/lib/types.ts](plugins/packages/mariadb/lib/types.ts)
- [plugins/packages/mariadb/package.json](plugins/packages/mariadb/package.json)
- [plugins/packages/mongodb/lib/index.ts](plugins/packages/mongodb/lib/index.ts)
- [plugins/packages/mongodb/lib/manifest.json](plugins/packages/mongodb/lib/manifest.json)
- [plugins/packages/mongodb/lib/operations.json](plugins/packages/mongodb/lib/operations.json)
- [plugins/packages/mongodb/lib/types.ts](plugins/packages/mongodb/lib/types.ts)
- [plugins/packages/mssql/lib/index.ts](plugins/packages/mssql/lib/index.ts)
- [plugins/packages/mssql/lib/manifest.json](plugins/packages/mssql/lib/manifest.json)
- [plugins/packages/mssql/lib/operations.json](plugins/packages/mssql/lib/operations.json)
- [plugins/packages/mssql/lib/types.ts](plugins/packages/mssql/lib/types.ts)
- [plugins/packages/mysql/lib/index.ts](plugins/packages/mysql/lib/index.ts)
- [plugins/packages/mysql/lib/manifest.json](plugins/packages/mysql/lib/manifest.json)
- [plugins/packages/mysql/lib/operations.json](plugins/packages/mysql/lib/operations.json)
- [plugins/packages/mysql/lib/types.ts](plugins/packages/mysql/lib/types.ts)
- [plugins/packages/openapi/lib/index.ts](plugins/packages/openapi/lib/index.ts)
- [plugins/packages/postgresql/lib/index.ts](plugins/packages/postgresql/lib/index.ts)
- [plugins/packages/postgresql/lib/manifest.json](plugins/packages/postgresql/lib/manifest.json)
- [plugins/packages/postgresql/lib/operations.json](plugins/packages/postgresql/lib/operations.json)
- [plugins/packages/postgresql/lib/types.ts](plugins/packages/postgresql/lib/types.ts)
- [plugins/packages/restapi/lib/index.ts](plugins/packages/restapi/lib/index.ts)
- [plugins/packages/restapi/lib/manifest.json](plugins/packages/restapi/lib/manifest.json)
- [plugins/packages/s3/lib/icon.svg](plugins/packages/s3/lib/icon.svg)
- [plugins/packages/s3/lib/index.ts](plugins/packages/s3/lib/index.ts)
- [plugins/packages/s3/lib/manifest.json](plugins/packages/s3/lib/manifest.json)
- [plugins/packages/s3/lib/operations.json](plugins/packages/s3/lib/operations.json)
- [plugins/packages/s3/lib/operations.ts](plugins/packages/s3/lib/operations.ts)
- [plugins/packages/s3/lib/types.ts](plugins/packages/s3/lib/types.ts)
- [plugins/packages/s3/package.json](plugins/packages/s3/package.json)
- [plugins/packages/sendgrid/lib/index.ts](plugins/packages/sendgrid/lib/index.ts)
- [plugins/packages/sendgrid/lib/operations.json](plugins/packages/sendgrid/lib/operations.json)
- [plugins/packages/sendgrid/lib/types.ts](plugins/packages/sendgrid/lib/types.ts)
- [plugins/packages/snowflake/lib/index.ts](plugins/packages/snowflake/lib/index.ts)
- [plugins/packages/snowflake/lib/manifest.json](plugins/packages/snowflake/lib/manifest.json)
- [plugins/packages/snowflake/lib/operations.json](plugins/packages/snowflake/lib/operations.json)
- [plugins/packages/snowflake/lib/types.ts](plugins/packages/snowflake/lib/types.ts)
- [plugins/packages/snowflake/package.json](plugins/packages/snowflake/package.json)
- [plugins/packages/stripe/lib/operations.json](plugins/packages/stripe/lib/operations.json)
- [plugins/tsconfig.json](plugins/tsconfig.json)
- [server/data-migrations/1773225075273-updatepgsqlssltoggletoboolean.ts](server/data-migrations/1773225075273-updatepgsqlssltoggletoboolean.ts)
- [server/data-migrations/1773229178765-UpdateMongodbSslToggleToBoolean.ts](server/data-migrations/1773229178765-UpdateMongodbSslToggleToBoolean.ts)
- [server/data-migrations/1778096864115-BackfillEmptyConfirmationMessageOnDataQueries.ts](server/data-migrations/1778096864115-BackfillEmptyConfirmationMessageOnDataQueries.ts)
- [server/data-migrations/1779187191605-BackFillDatabricksOauth.ts](server/data-migrations/1779187191605-BackFillDatabricksOauth.ts)
- [server/data-migrations/1785283200000-BackfillMssqlDatasourceConnectionType.ts](server/data-migrations/1785283200000-BackfillMssqlDatasourceConnectionType.ts)
- [server/migrations/1747133448781-AddPluginIdUniqueConstraint.ts](server/migrations/1747133448781-AddPluginIdUniqueConstraint.ts)
- [server/migrations/1777000000000-AddIsDummyToDataSources.ts](server/migrations/1777000000000-AddIsDummyToDataSources.ts)
- [server/src/assets/marketplace/plugins.json](server/src/assets/marketplace/plugins.json)
- [server/src/entities/plugin.entity.ts](server/src/entities/plugin.entity.ts)
- [server/src/helpers/database.helper.ts](server/src/helpers/database.helper.ts)
- [server/src/modules/app-environments/controller.ts](server/src/modules/app-environments/controller.ts)
- [server/src/modules/app-git/guards/app-resource.guard.ts](server/src/modules/app-git/guards/app-resource.guard.ts)
- [server/src/modules/app-permissions/repositories/query-permissions.repository.ts](server/src/modules/app-permissions/repositories/query-permissions.repository.ts)
- [server/src/modules/app-permissions/repositories/query-users.repository.ts](server/src/modules/app-permissions/repositories/query-users.repository.ts)
- [server/src/modules/apps/interfaces/services/IComponentService.ts](server/src/modules/apps/interfaces/services/IComponentService.ts)
- [server/src/modules/apps/interfaces/services/IPageService.ts](server/src/modules/apps/interfaces/services/IPageService.ts)
- [server/src/modules/data-queries/controller.ts](server/src/modules/data-queries/controller.ts)
- [server/src/modules/data-queries/interfaces/IController.ts](server/src/modules/data-queries/interfaces/IController.ts)
- [server/src/modules/data-queries/interfaces/IService.ts](server/src/modules/data-queries/interfaces/IService.ts)
- [server/src/modules/data-queries/module.ts](server/src/modules/data-queries/module.ts)
- [server/src/modules/data-queries/service.ts](server/src/modules/data-queries/service.ts)
- [server/src/modules/data-queries/services/status.service.ts](server/src/modules/data-queries/services/status.service.ts)
- [server/src/modules/data-queries/throttler/app-scoped-throttler.guard.ts](server/src/modules/data-queries/throttler/app-scoped-throttler.guard.ts)
- [server/src/modules/data-queries/util.service.ts](server/src/modules/data-queries/util.service.ts)
- [server/src/modules/data-sources/ability/guard.ts](server/src/modules/data-sources/ability/guard.ts)
- [server/src/modules/data-sources/ability/index.ts](server/src/modules/data-sources/ability/index.ts)
- [server/src/modules/data-sources/constants/feature.ts](server/src/modules/data-sources/constants/feature.ts)
- [server/src/modules/data-sources/constants/index.ts](server/src/modules/data-sources/constants/index.ts)
- [server/src/modules/data-sources/controller.ts](server/src/modules/data-sources/controller.ts)
- [server/src/modules/data-sources/dto/index.ts](server/src/modules/data-sources/dto/index.ts)
- [server/src/modules/data-sources/guards/whitelist-plugin.guard.ts](server/src/modules/data-sources/guards/whitelist-plugin.guard.ts)
- [server/src/modules/data-sources/interfaces/IController.ts](server/src/modules/data-sources/interfaces/IController.ts)
- [server/src/modules/data-sources/interfaces/IService.ts](server/src/modules/data-sources/interfaces/IService.ts)
- [server/src/modules/data-sources/module.ts](server/src/modules/data-sources/module.ts)
- [server/src/modules/data-sources/repository.ts](server/src/modules/data-sources/repository.ts)
- [server/src/modules/data-sources/service.ts](server/src/modules/data-sources/service.ts)
- [server/src/modules/data-sources/types/index.ts](server/src/modules/data-sources/types/index.ts)
- [server/src/modules/data-sources/util.service.ts](server/src/modules/data-sources/util.service.ts)
- [server/src/modules/plugins/ability/index.ts](server/src/modules/plugins/ability/index.ts)
- [server/src/modules/plugins/service.ts](server/src/modules/plugins/service.ts)
- [server/src/modules/plugins/util.service.ts](server/src/modules/plugins/util.service.ts)

</details>



This document describes the data source and plugin architecture in ToolJet. It covers how ToolJet connects to external data sources, the built-in data sources available, and the plugin system that extends data connectivity options.

## 1. Architecture Overview

Data sources in ToolJet establish connections to external services. The architecture is split between a frontend management interface and a backend execution engine that utilizes a modular plugin system.

### System Components and Code Entities
The following diagram maps high-level system components to their respective code entities.

```mermaid
flowchart TD
    subgraph "Frontend Space"
        DSM["DataSourceManager.jsx"] --> |"renders"| DF["DynamicForm.jsx / DynamicFormV2.jsx"]
        DF --> |"validates"| DSMAN["DataSourceSchemaManager.js"]
        DSM --> |"calls"| DSS["datasource.service.js"]
    end

    subgraph "Backend Space"
        DSC["DataSourcesController"] --> |"uses"| DSUS["DataSourcesUtilService"]
        DSUS --> |"routes to"| PSS["PluginsServiceSelector"]
        PSS --> |"instantiates"| PS["QueryService Interface"]
        PS --> |"implemented by"| PG["PostgresqlQueryService"]
        PS --> |"implemented by"| RA["RestapiQueryService"]
    end

    DSS --> |"API Request"| DSC
```
Sources: [frontend/src/modules/dataSources/components/DataSourceManager/DataSourceManager.jsx:69-122](), [server/src/modules/data-sources/util.service.ts:29-40](), [plugins/packages/restapi/lib/index.ts:47-48](), [frontend/src/_components/DynamicFormV2.jsx:29-53](), [frontend/src/_services/datasource.service.js]()

## 2. Plugin System and QueryService

ToolJet uses a unified interface for all data source interactions. Every plugin must implement the `QueryService` interface defined in `@tooljet-plugins/common`.

### 2.1 The QueryService Interface
The core of any plugin is the `run` method, which handles connection establishment and query execution.

```typescript
export interface QueryService {
  run(
    sourceOptions: any,
    queryOptions: any,
    dataSourceId: string,
    dataSourceUpdatedAt: string,
    context?: { user?: User; app?: App }
  ): Promise<QueryResult>;
  
  testConnection(sourceOptions: any): Promise<ConnectionTestResult>;
}
```
Sources: [plugins/packages/restapi/lib/index.ts:47-54](), [plugins/packages/postgresql/lib/index.ts:97-123](), [plugins/packages/mysql/lib/index.ts:76-100]()

### 2.2 Built-in vs. Marketplace Plugins
ToolJet distinguishes between built-in plugins and Marketplace plugins.
- **Built-in Plugins**: Reside in `plugins/packages/`. Key examples include `postgresql` [plugins/packages/postgresql/lib/index.ts:1-11](), `mysql` [plugins/packages/mysql/lib/index.ts:1-13](), `mssql`, `mongodb`, `restapi` [plugins/packages/restapi/lib/index.ts:1-26](), `graphql`, `s3`, `dynamodb`, and `bigquery`.
- **Marketplace Plugins**: Managed via the Marketplace system. Metadata is tracked in `server/src/assets/marketplace/plugins.json`. These include integrations like `OpenAI`, `Pinecone`, `Slack`, and `GitHub` [server/src/assets/marketplace/plugins.json:1-140]().

Sources: [plugins/package-lock.json:11-57](), [server/src/assets/marketplace/plugins.json:1-260]()

## 3. Data Source Configuration

### 3.1 DynamicForm and DynamicFormV2
The `DynamicForm` and `DynamicFormV2` components are the primary UI for configuring data sources. They dynamically render input fields based on the plugin's `manifest.json`.

- **Dynamic Rendering**: `DynamicFormV2` uses `DataSourceSchemaManager` to parse the `tj:version` schema format and handle conditional rendering via `processAllOfConditions` [frontend/src/_components/DynamicFormV2.jsx:51-54, 156]().
- **Encrypted Fields**: Fields marked as `encrypted` (e.g., passwords, API keys) are handled specially. They are disabled by default in edit mode unless the user explicitly chooses to update them, protecting existing secrets [frontend/src/_components/DynamicForm.jsx:145-165]().
- **SSRF Protection**: For plugins like `restapi`, URLs are validated against SSRF (Server-Side Request Forgery) using `validateUrlForSSRF` before execution [plugins/packages/restapi/lib/index.ts:58-59]().

### 3.2 Multi-Environment Configuration
ToolJet supports different connection parameters for different environments (e.g., Production vs. Staging). The `DataSourcesUtilService` manages these environment-specific options, creating versions of data sources for each environment [server/src/modules/data-sources/util.service.ts:96-141]().

Sources: [frontend/src/_components/DynamicForm.jsx:40-60](), [frontend/src/_components/DynamicFormV2.jsx:29-53](), [server/src/modules/data-sources/util.service.ts:71-145]()

## 4. Connection Management and Security

### 4.1 Connection Caching
To improve performance, database plugins use connection pooling and caching. Connections are cached based on a hash of the `sourceOptions` using utilities from `@tooljet-plugins/common` [plugins/packages/postgresql/lib/index.ts:3-11](), [plugins/packages/mysql/lib/index.ts:2-13]().

### 4.2 SSH Tunneling
Many database plugins support SSH tunneling for secure connections to databases behind firewalls.
- **Implementation**: The `postgresql` plugin implements `createLocalSSHTunnel` [plugins/packages/postgresql/lib/index.ts:19-27](). The `mysql` plugin uses `createSSHStream` [plugins/packages/mysql/lib/index.ts:18-20](). Both utilize the `ssh2` library.

### 4.3 Data Flow: Query Execution
The following diagram illustrates the lifecycle of a query from the UI to the external data source.

```mermaid
sequenceDiagram
    participant UI as "App Builder / Viewer"
    participant DQC as "DataQueriesController"
    participant DQUS as "DataQueriesUtilService"
    participant PSS as "PluginsServiceSelector"
    participant Plugin as "Specific Plugin (e.g. Postgres)"

    UI->>DQC: runQuery(queryId, options)
    DQC->>DQUS: runQuery(user, dataQuery, options)
    DQUS->>DQUS: fetchServiceAndParsedParams()
    DQUS->>PSS: getService(pluginId)
    PSS-->>DQUS: return QueryService Instance
    DQUS->>Plugin: run(sourceOptions, queryOptions)
    Plugin->>Plugin: getConnection()
    Plugin->>External: Execute SQL / API Call
    External-->>Plugin: Raw Result
    Plugin-->>DQUS: QueryResult { status: 'ok', data: [...] }
    DQUS-->>UI: JSON Response
```
Sources: [server/src/modules/data-queries/controller.ts:145-155](), [server/src/modules/data-queries/util.service.ts:67-140](), [plugins/packages/postgresql/lib/index.ts:118-165](), [server/src/modules/data-queries/service.ts:126-163]()

## 5. Plugin Deployment and CI/CD

Marketplace plugins follow a specific build and deployment pipeline defined in GitHub Actions.
- **Build**: Plugins are built in order, starting with the `common` package [ .github/workflows/maketplace-plugins-deploy.yml:41-49]().
- **Artifacts**: Only `dist/` and `manifest.json` are packaged to ensure the runtime remains lightweight and secure [ .github/workflows/maketplace-plugins-deploy.yml:51-60]().
- **Validation**: Artifact paths are validated to prevent directory traversal attacks [ .github/workflows/maketplace-plugins-deploy.yml:93-99]().
- **S3 Upload**: Built plugins are uploaded to an S3 bucket (e.g., `tooljet-plugins-stage`) which serves as the marketplace repository [ .github/workflows/maketplace-plugins-deploy.yml:135-140]().

Sources: [ .github/workflows/maketplace-plugins-deploy.yml:1-150]()

## 6. Security Controls

- **SSRF Protection**: REST API and similar plugins use `getSSRFProtectionOptions` to apply custom DNS lookups and redirect validation [plugins/packages/restapi/lib/index.ts:72-74]().
- **Workspace Branching Constraints**: ToolJet prevents adding workspace constants or secrets directly to the default branch; these must go through a PR workflow. This is enforced in `DataSourcesUtilService.validateNoConstantsOnDefaultBranch` [server/src/modules/data-sources/util.service.ts:45-69]().
- **Credential Encryption**: Sensitive options are parsed and encrypted before being stored in the database via `EncryptionService` and `CredentialsService` [server/src/modules/data-sources/util.service.ts:32-35, 121-127]().

Sources: [plugins/packages/restapi/lib/index.ts:21-23, 72-74](), [server/src/modules/data-sources/util.service.ts:45-69]()

---

# Page: Authentication and User Management

# Authentication and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/paidPlanTestcases/multiEnvironment.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/paidPlanTestcases/multiEnvironment.cy.js)
- [frontend/assets/csv/sample_upload.csv](frontend/assets/csv/sample_upload.csv)
- [frontend/src/ConfirmationPage/OrganizationInvitationPage.jsx](frontend/src/ConfirmationPage/OrganizationInvitationPage.jsx)
- [frontend/src/ForgotPassword/ForgotPasswordPage.jsx](frontend/src/ForgotPassword/ForgotPasswordPage.jsx)
- [frontend/src/OnBoardingForm/AdminSetup.jsx](frontend/src/OnBoardingForm/AdminSetup.jsx)
- [frontend/src/OnBoardingForm/ContinueButton.jsx](frontend/src/OnBoardingForm/ContinueButton.jsx)
- [frontend/src/OnBoardingForm/ContinueButtonSelfHost.jsx](frontend/src/OnBoardingForm/ContinueButtonSelfHost.jsx)
- [frontend/src/OnBoardingForm/OnBoardingBubbles.jsx](frontend/src/OnBoardingForm/OnBoardingBubbles.jsx)
- [frontend/src/OnBoardingForm/OnBoardingForm.jsx](frontend/src/OnBoardingForm/OnBoardingForm.jsx)
- [frontend/src/OnBoardingForm/OnBoardingInput.jsx](frontend/src/OnBoardingForm/OnBoardingInput.jsx)
- [frontend/src/OnBoardingForm/OnBoardingRadioInput.jsx](frontend/src/OnBoardingForm/OnBoardingRadioInput.jsx)
- [frontend/src/OnBoardingForm/OnbboardingFromSH.jsx](frontend/src/OnBoardingForm/OnbboardingFromSH.jsx)
- [frontend/src/OnBoardingForm/OnboardingBubblesSH.jsx](frontend/src/OnBoardingForm/OnboardingBubblesSH.jsx)
- [frontend/src/OnBoardingForm/OnboardingPassword.jsx](frontend/src/OnBoardingForm/OnboardingPassword.jsx)
- [frontend/src/ResetPassword/ResetPasswordPage.jsx](frontend/src/ResetPassword/ResetPasswordPage.jsx)
- [frontend/src/Routes/AppsRoute.jsx](frontend/src/Routes/AppsRoute.jsx)
- [frontend/src/Routes/OrganizationInviteRoute.jsx](frontend/src/Routes/OrganizationInviteRoute.jsx)
- [frontend/src/SuccessInfoScreen/ForgotPasswordInfoScreen.jsx](frontend/src/SuccessInfoScreen/ForgotPasswordInfoScreen.jsx)
- [frontend/src/SuccessInfoScreen/LinkExpiredInfoScreen.jsx](frontend/src/SuccessInfoScreen/LinkExpiredInfoScreen.jsx)
- [frontend/src/SuccessInfoScreen/PasswordResetinfoScreen.jsx](frontend/src/SuccessInfoScreen/PasswordResetinfoScreen.jsx)
- [frontend/src/SuccessInfoScreen/SetupScreenSelfHost.jsx](frontend/src/SuccessInfoScreen/SetupScreenSelfHost.jsx)
- [frontend/src/SuccessInfoScreen/SignupInfoScreen.jsx](frontend/src/SuccessInfoScreen/SignupInfoScreen.jsx)
- [frontend/src/SuccessInfoScreen/VerificationSuccessInfoScreen.jsx](frontend/src/SuccessInfoScreen/VerificationSuccessInfoScreen.jsx)
- [frontend/src/_components/ErrorComponents/ErrorPage.jsx](frontend/src/_components/ErrorComponents/ErrorPage.jsx)
- [frontend/src/_components/OnboardingNavbar.jsx](frontend/src/_components/OnboardingNavbar.jsx)
- [frontend/src/_components/_styles/sso.theme.scss](frontend/src/_components/_styles/sso.theme.scss)
- [frontend/src/_helpers/authorizeWorkspace.js](frontend/src/_helpers/authorizeWorkspace.js)
- [frontend/src/_helpers/constants.js](frontend/src/_helpers/constants.js)
- [frontend/src/_helpers/environmentAccess.js](frontend/src/_helpers/environmentAccess.js)
- [frontend/src/_helpers/handle-response.js](frontend/src/_helpers/handle-response.js)
- [frontend/src/_helpers/handleAppAccess.js](frontend/src/_helpers/handleAppAccess.js)
- [frontend/src/_helpers/platform/utils/auth.utils.js](frontend/src/_helpers/platform/utils/auth.utils.js)
- [frontend/src/_hooks/useAppPreviewLink.js](frontend/src/_hooks/useAppPreviewLink.js)
- [frontend/src/_services/apps.service.js](frontend/src/_services/apps.service.js)
- [frontend/src/_services/organization.service.js](frontend/src/_services/organization.service.js)
- [frontend/src/_styles/groups-permissions.scss](frontend/src/_styles/groups-permissions.scss)
- [frontend/src/_styles/onboarding.scss](frontend/src/_styles/onboarding.scss)
- [frontend/src/index.ejs](frontend/src/index.ejs)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/BaseManageGranularAccess.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/BaseManageGranularAccess.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AddEditResourceModal/AddEditResourcePermissionsModal.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AddEditResourceModal/AddEditResourcePermissionsModal.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AddEditResourceModal/AppPermissionActionContainer.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AddEditResourceModal/AppPermissionActionContainer.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AppResourcePermission.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGranularAccess/components/AppResourcePermission.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissionResources/BaseManageGroupPermissionResources.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissionResources/BaseManageGroupPermissionResources.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissions/BaseManageGroupPermissions.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/BaseManageGroupPermissions/BaseManageGroupPermissions.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Groups/components/GroupChipTD/GroupChipTD.jsx](frontend/src/modules/WorkspaceSettings/pages/Groups/components/GroupChipTD/GroupChipTD.jsx)
- [frontend/src/modules/WorkspaceSettings/pages/Users/ManageOrgUsers.jsx](frontend/src/modules/WorkspaceSettings/pages/Users/ManageOrgUsers.jsx)
- [frontend/src/modules/auth/pages/AppLoginPage/AppLoginPage.jsx](frontend/src/modules/auth/pages/AppLoginPage/AppLoginPage.jsx)
- [frontend/src/modules/common/components/SSOAuthModule/components/BaseSSOAuthModule/BaseSSOAuthModule.jsx](frontend/src/modules/common/components/SSOAuthModule/components/BaseSSOAuthModule/BaseSSOAuthModule.jsx)
- [frontend/src/modules/common/components/SSOAuthModule/components/GitSSOLoginButton/GitSSOLoginButton.jsx](frontend/src/modules/common/components/SSOAuthModule/components/GitSSOLoginButton/GitSSOLoginButton.jsx)
- [frontend/src/modules/common/components/SSOAuthModule/components/GoogleSSOLoginButton/GoogleSSOLoginButton.jsx](frontend/src/modules/common/components/SSOAuthModule/components/GoogleSSOLoginButton/GoogleSSOLoginButton.jsx)
- [frontend/src/modules/common/components/UsersTable/UsersTable.jsx](frontend/src/modules/common/components/UsersTable/UsersTable.jsx)
- [frontend/src/modules/onboarding/pages/AppSignupPage/AppSignupPage.jsx](frontend/src/modules/onboarding/pages/AppSignupPage/AppSignupPage.jsx)
- [frontend/src/modules/onboarding/pages/SignupPage/SignupPage.jsx](frontend/src/modules/onboarding/pages/SignupPage/SignupPage.jsx)
- [server/data-migrations/1639734070615-BackfillDataSourcesAndQueriesForAppVersions.ts](server/data-migrations/1639734070615-BackfillDataSourcesAndQueriesForAppVersions.ts)
- [server/data-migrations/1680789366109-backfillDatasourceAdminPermissions.ts](server/data-migrations/1680789366109-backfillDatasourceAdminPermissions.ts)
- [server/data-migrations/1681463532466-addMultipleEnvForCEcreatedApps.ts](server/data-migrations/1681463532466-addMultipleEnvForCEcreatedApps.ts)
- [server/data-migrations/1683022868045-environmentDataSourceMappingFix.ts](server/data-migrations/1683022868045-environmentDataSourceMappingFix.ts)
- [server/data-migrations/1698841869350-PopulateCEOrgConstantsToOtherEnvs.ts](server/data-migrations/1698841869350-PopulateCEOrgConstantsToOtherEnvs.ts)
- [server/data-migrations/1720352990850-CreateDefaultGroupInExistingWorkspace.ts](server/data-migrations/1720352990850-CreateDefaultGroupInExistingWorkspace.ts)
- [server/data-migrations/1720365772516-AddingUsersToRespectiveRolesBuilderAndEndUsers.ts](server/data-migrations/1720365772516-AddingUsersToRespectiveRolesBuilderAndEndUsers.ts)
- [server/data-migrations/1720434737529-MigrateCustomGroupToNewUserGroup.ts](server/data-migrations/1720434737529-MigrateCustomGroupToNewUserGroup.ts)
- [server/data-migrations/1752624000001-MigrateGroupSyncData.ts](server/data-migrations/1752624000001-MigrateGroupSyncData.ts)
- [server/migrations/1680152466161-CreateDatasourceGroupPermission.ts](server/migrations/1680152466161-CreateDatasourceGroupPermission.ts)
- [server/migrations/1752624000000-CreateSsoConfigOidcGroupSync.ts](server/migrations/1752624000000-CreateSsoConfigOidcGroupSync.ts)
- [server/migrations/1779100000000-BumpAppVersionUpdatedAtOnChildWrites.ts](server/migrations/1779100000000-BumpAppVersionUpdatedAtOnChildWrites.ts)
- [server/src/entities/sso_config_oidc_group_sync.entity.ts](server/src/entities/sso_config_oidc_group_sync.entity.ts)
- [server/src/modules/ability/constants.ts](server/src/modules/ability/constants.ts)
- [server/src/modules/ability/types.ts](server/src/modules/ability/types.ts)
- [server/src/modules/app-environments/guards/public_app_environment.guard.ts](server/src/modules/app-environments/guards/public_app_environment.guard.ts)
- [server/src/modules/app/filters/all-exceptions-filter.ts](server/src/modules/app/filters/all-exceptions-filter.ts)
- [server/src/modules/app/guards/ability.guard.ts](server/src/modules/app/guards/ability.guard.ts)
- [server/src/modules/apps/ability/app.ability.ts](server/src/modules/apps/ability/app.ability.ts)
- [server/src/modules/apps/ability/guard.ts](server/src/modules/apps/ability/guard.ts)
- [server/src/modules/apps/ability/utility.ts](server/src/modules/apps/ability/utility.ts)
- [server/src/modules/apps/constants/index.ts](server/src/modules/apps/constants/index.ts)
- [server/src/modules/apps/controller.ts](server/src/modules/apps/controller.ts)
- [server/src/modules/apps/dto/index.ts](server/src/modules/apps/dto/index.ts)
- [server/src/modules/apps/guards/app-auth.guard.ts](server/src/modules/apps/guards/app-auth.guard.ts)
- [server/src/modules/apps/guards/private-app-auth.guard.ts](server/src/modules/apps/guards/private-app-auth.guard.ts)
- [server/src/modules/apps/guards/valid-app.guard.ts](server/src/modules/apps/guards/valid-app.guard.ts)
- [server/src/modules/apps/guards/validate-public-app.guard.ts](server/src/modules/apps/guards/validate-public-app.guard.ts)
- [server/src/modules/apps/repository.ts](server/src/modules/apps/repository.ts)
- [server/src/modules/apps/subscribers/apps.subscriber.ts](server/src/modules/apps/subscribers/apps.subscriber.ts)
- [server/src/modules/auth/guards/authorize-workspace-guard.ts](server/src/modules/auth/guards/authorize-workspace-guard.ts)
- [server/src/modules/auth/oauth/models/user_response.ts](server/src/modules/auth/oauth/models/user_response.ts)
- [server/src/modules/auth/oauth/service.ts](server/src/modules/auth/oauth/service.ts)
- [server/src/modules/auth/service.ts](server/src/modules/auth/service.ts)
- [server/src/modules/auth/util.service.ts](server/src/modules/auth/util.service.ts)
- [server/src/modules/data-queries/ability/app/data-query-app.ability.ts](server/src/modules/data-queries/ability/app/data-query-app.ability.ts)
- [server/src/modules/data-queries/ability/app/guard.ts](server/src/modules/data-queries/ability/app/guard.ts)
- [server/src/modules/data-queries/ability/app/index.ts](server/src/modules/data-queries/ability/app/index.ts)
- [server/src/modules/data-queries/ability/data-source/guard.ts](server/src/modules/data-queries/ability/data-source/guard.ts)
- [server/src/modules/data-queries/ability/data-source/index.ts](server/src/modules/data-queries/ability/data-source/index.ts)
- [server/src/modules/data-queries/constants/feature.ts](server/src/modules/data-queries/constants/feature.ts)
- [server/src/modules/data-queries/constants/index.ts](server/src/modules/data-queries/constants/index.ts)
- [server/src/modules/data-queries/guards/query-auth.guard.ts](server/src/modules/data-queries/guards/query-auth.guard.ts)
- [server/src/modules/data-queries/guards/validate-query-app.guard.ts](server/src/modules/data-queries/guards/validate-query-app.guard.ts)
- [server/src/modules/data-queries/guards/validate-query-source.guard.ts](server/src/modules/data-queries/guards/validate-query-source.guard.ts)
- [server/src/modules/data-queries/repository.ts](server/src/modules/data-queries/repository.ts)
- [server/src/modules/data-queries/types/index.ts](server/src/modules/data-queries/types/index.ts)
- [server/src/modules/data-sources/guards/validate-query-source.guard.ts](server/src/modules/data-sources/guards/validate-query-source.guard.ts)
- [server/src/modules/folder-apps/util.service.ts](server/src/modules/folder-apps/util.service.ts)
- [server/src/modules/group-permissions/ability/index.ts](server/src/modules/group-permissions/ability/index.ts)
- [server/src/modules/group-permissions/constants/index.ts](server/src/modules/group-permissions/constants/index.ts)
- [server/src/modules/group-permissions/controllers/granular-permissions.controller.ts](server/src/modules/group-permissions/controllers/granular-permissions.controller.ts)
- [server/src/modules/group-permissions/dto/index.ts](server/src/modules/group-permissions/dto/index.ts)
- [server/src/modules/group-permissions/interfaces/IController.ts](server/src/modules/group-permissions/interfaces/IController.ts)
- [server/src/modules/group-permissions/interfaces/IService.ts](server/src/modules/group-permissions/interfaces/IService.ts)
- [server/src/modules/group-permissions/repository.ts](server/src/modules/group-permissions/repository.ts)
- [server/src/modules/group-permissions/service.ts](server/src/modules/group-permissions/service.ts)
- [server/src/modules/group-permissions/services/duplicate.service.ts](server/src/modules/group-permissions/services/duplicate.service.ts)
- [server/src/modules/group-permissions/services/granular-permissions.service.ts](server/src/modules/group-permissions/services/granular-permissions.service.ts)
- [server/src/modules/group-permissions/types/index.ts](server/src/modules/group-permissions/types/index.ts)
- [server/src/modules/group-permissions/util-services/granular-permissions.util.service.ts](server/src/modules/group-permissions/util-services/granular-permissions.util.service.ts)
- [server/src/modules/group-permissions/util.service.ts](server/src/modules/group-permissions/util.service.ts)
- [server/src/modules/licensing/guards/app.guard.ts](server/src/modules/licensing/guards/app.guard.ts)
- [server/src/modules/licensing/guards/editorUser.guard.ts](server/src/modules/licensing/guards/editorUser.guard.ts)
- [server/src/modules/licensing/guards/feature.guard.ts](server/src/modules/licensing/guards/feature.guard.ts)
- [server/src/modules/licensing/guards/resourceCount.guard.ts](server/src/modules/licensing/guards/resourceCount.guard.ts)
- [server/src/modules/licensing/guards/user.guard.ts](server/src/modules/licensing/guards/user.guard.ts)
- [server/src/modules/licensing/repository.ts](server/src/modules/licensing/repository.ts)
- [server/src/modules/licensing/services/count.service.ts](server/src/modules/licensing/services/count.service.ts)
- [server/src/modules/login-configs/service.ts](server/src/modules/login-configs/service.ts)
- [server/src/modules/login-configs/types/index.ts](server/src/modules/login-configs/types/index.ts)
- [server/src/modules/login-configs/util.service.ts](server/src/modules/login-configs/util.service.ts)
- [server/src/modules/onboarding/controller.ts](server/src/modules/onboarding/controller.ts)
- [server/src/modules/onboarding/guards/first-user-signup-disable.guard.ts](server/src/modules/onboarding/guards/first-user-signup-disable.guard.ts)
- [server/src/modules/onboarding/guards/first-user-signup.guard.ts](server/src/modules/onboarding/guards/first-user-signup.guard.ts)
- [server/src/modules/onboarding/interfaces/IController.ts](server/src/modules/onboarding/interfaces/IController.ts)
- [server/src/modules/onboarding/interfaces/IUtilService.ts](server/src/modules/onboarding/interfaces/IUtilService.ts)
- [server/src/modules/onboarding/service.ts](server/src/modules/onboarding/service.ts)
- [server/src/modules/onboarding/util.service.ts](server/src/modules/onboarding/util.service.ts)
- [server/src/modules/organization-users/controller.ts](server/src/modules/organization-users/controller.ts)
- [server/src/modules/organization-users/interfaces/IUtilService.ts](server/src/modules/organization-users/interfaces/IUtilService.ts)
- [server/src/modules/organization-users/repository.ts](server/src/modules/organization-users/repository.ts)
- [server/src/modules/organization-users/service.ts](server/src/modules/organization-users/service.ts)
- [server/src/modules/organization-users/types/index.ts](server/src/modules/organization-users/types/index.ts)
- [server/src/modules/organization-users/util.service.ts](server/src/modules/organization-users/util.service.ts)
- [server/src/modules/organizations/repository.ts](server/src/modules/organizations/repository.ts)
- [server/src/modules/users/repositories/repository.ts](server/src/modules/users/repositories/repository.ts)
- [server/src/modules/versions/ability/app-version.ability.ts](server/src/modules/versions/ability/app-version.ability.ts)
- [server/src/modules/versions/ability/guard.ts](server/src/modules/versions/ability/guard.ts)
- [server/src/modules/versions/ability/index.ts](server/src/modules/versions/ability/index.ts)
- [server/src/modules/versions/ability/utility.ts](server/src/modules/versions/ability/utility.ts)
- [server/test/modules/app/unit/private-app-auth.guard.spec.ts](server/test/modules/app/unit/private-app-auth.guard.spec.ts)
- [server/test/modules/app/unit/valid-app.guard.spec.ts](server/test/modules/app/unit/valid-app.guard.spec.ts)
- [server/test/modules/apps/e2e/apps-repository.spec.ts](server/test/modules/apps/e2e/apps-repository.spec.ts)
- [server/test/modules/apps/e2e/apps.spec.ts](server/test/modules/apps/e2e/apps.spec.ts)
- [server/test/modules/login-configs/unit/util.service.spec.ts](server/test/modules/login-configs/unit/util.service.spec.ts)
- [server/test/modules/modules/unit/modules-ability.spec.ts](server/test/modules/modules/unit/modules-ability.spec.ts)
- [server/test/modules/organizations/e2e/organizations.spec.ts](server/test/modules/organizations/e2e/organizations.spec.ts)
- [server/test/modules/versions/e2e/module-embedded-in-app.spec.ts](server/test/modules/versions/e2e/module-embedded-in-app.spec.ts)
- [server/test/modules/versions/unit/app-version.ability.spec.ts](server/test/modules/versions/unit/app-version.ability.spec.ts)

</details>



This document provides a comprehensive overview of ToolJet's authentication and user management systems. It covers core entities, authentication flows, user lifecycle, organization (workspace) structure, and the CASL-based permission system.

## Core Entities and Relationships

ToolJet's architecture revolves around the `User`, `Organization` (Workspace), and `OrganizationUser` junction. Permissions are managed via `GroupPermission` and granular resource-level access.

### Entity Relationship Diagram

```mermaid
erDiagram
    "User" ||--o{ "OrganizationUser" : "belongs_to"
    "Organization" ||--o{ "OrganizationUser" : "has_members"
    "Organization" ||--o{ "GroupPermission" : "defines"
    "User" ||--o{ "UserGroupPermission" : "assigned_to"
    "GroupPermission" ||--o{ "UserGroupPermission" : "contains"
    "GroupPermission" ||--o{ "AppGroupPermission" : "controls_apps"
    "App" ||--o{ "AppGroupPermission" : "restricted_by"
    
    "User" {
        string id PK
        string email
        string status "invited|verified|active|archived"
        string source "signup|google|git|ldap|saml"
    }
    
    "Organization" {
        string id PK
        string name
        string slug
        string status "active|archived"
    }
    
    "OrganizationUser" {
        string id PK
        string organizationId FK
        string userId FK
        string role "admin|developer|viewer"
    }
```

Sources:
- [server/src/modules/apps/guards/app-auth.guard.ts:9-44]()
- [frontend/src/_helpers/constants.js:37-44]()
- [server/src/modules/onboarding/util.service.ts:17-23]()

## Authentication Flow

ToolJet supports Email/Password, OAuth 2.0 (Google, GitHub), OIDC, SAML, and LDAP. The frontend uses `authenticationService` to manage sessions and redirects.

### Code-to-System Mapping: Login Flow

The diagram below maps frontend service calls to backend guard and repository logic.

```mermaid
sequenceDiagram
    participant FE as "frontend/src/_services/authentication.service.js"
    participant Auth as "frontend/src/Oauth/Authorize.jsx"
    participant Guard as "server/src/modules/apps/guards/app-auth.guard.ts"
    participant Repo as "server/src/modules/apps/repository.ts"

    Note over FE,Auth: SSO / Password Login
    Auth->>FE: signIn(authParams)
    FE->>Guard: canActivate(context)
    Guard->>Repo: findAppBySlug(slug)
    Repo-->>Guard: appEntity
    Guard->>Guard: check organization.status !== ACTIVE
    alt isPublic
        Guard-->>FE: true (Access Granted)
    else isPrivate
        Guard->>Guard: super.canActivate (JWT Check)
    end
```

Sources:
- [frontend/src/Oauth/Authorize.jsx:14-108]()
- [server/src/modules/apps/guards/app-auth.guard.ts:23-58]()
- [server/src/modules/apps/repository.ts:123-157]()

## User Lifecycle and Onboarding

Users transition through states from invitation to active usage. ToolJet provides a specialized onboarding flow for new instances and invited users.

### Lifecycle States
| Status | Description |
| :--- | :--- |
| `invited` | User created via invitation; pending activation. |
| `verified` | Email verified or invite accepted. |
| `active` | Fully authenticated and functional user. |
| `archived` | Access revoked by administrator. |

### Onboarding and Invitations
New users are often brought in via workspace invitations. The `OrganizationInvitationPage` handles the acceptance of these invites using a unique token [frontend/src/ConfirmationPage/OrganizationInvitationPage.jsx:59-66](). Upon acceptance, the `onLoginSuccess` utility handles the final redirection [frontend/src/ConfirmationPage/OrganizationInvitationPage.jsx:71]().

### Password Management
Password resets are handled via `ForgotPasswordPage` and `ResetPasswordPage`.
- `ForgotPasswordPage` calls `authenticationService.forgotPassword(email)` [frontend/src/ForgotPassword/ForgotPasswordPage.jsx:42-49]().
- `ResetPasswordPage` validates password length (5-100 characters) and calls `authenticationService.resetPassword(data)` [frontend/src/ResetPassword/ResetPasswordPage.jsx:44-109]().

Sources:
- [frontend/src/_helpers/constants.js:151-166]()
- [server/src/modules/onboarding/util.service.ts:17-23]()
- [frontend/src/ForgotPassword/ForgotPasswordPage.jsx:14-56]()
- [frontend/src/ResetPassword/ResetPasswordPage.jsx:14-117]()
- [frontend/src/ConfirmationPage/OrganizationInvitationPage.jsx:56-82]()

## Multi-Workspace and Organization Security

ToolJet supports multiple workspaces per user. The `authorizeWorkspace` utility resolves the correct context from the URL slug or custom domain.

### Workspace Resolution Logic
1. **Custom Domain**: `customDomainService.resolveCustomDomain(hostname)` resolves the workspace ID [frontend/src/_helpers/authorizeWorkspace.js:50-64]().
2. **URL Slug**: `getWorkspaceIdOrSlugFromURL()` extracts context from the path [frontend/src/_helpers/authorizeWorkspace.js:44-44]().
3. **Session Validation**: `sessionService.validateSession(appId, workspaceIdOrSlug)` verifies if the user belongs to the target organization [frontend/src/_helpers/authorizeWorkspace.js:74-86]().

### Organization Status Enforcement
The `AppAuthGuard` checks the `organization.status`. If a workspace is not `ACTIVE`, it throws a `ForbiddenException` for banned workspaces or a `BadRequestException` for archived ones [server/src/modules/apps/guards/app-auth.guard.ts:47-57]().

Sources:
- [frontend/src/_helpers/authorizeWorkspace.js:43-126]()
- [server/src/modules/apps/guards/app-auth.guard.ts:40-61]()
- [frontend/src/_helpers/handle-response.js:93-96]()

## Permission System

Permissions are governed by a combination of RBAC (Role-Based Access Control) and a group-based system that utilizes CASL for authorization.

### CASL and Group Permissions
The backend applies filters to database queries based on user permissions. For example, `FolderAppsUtilService` uses `applyAppPermissionFilter` to restrict which apps a user can see in a folder based on their `UserAppsPermissions`.

```mermaid
flowchart TD
    User["User Context"] --> Ability["AbilityService"]
    Ability --> Permissions["UserAppsPermissions"]
    Permissions --> Filter["applyAppPermissionFilter"]
    
    subgraph "Permission Flags"
        direction LR
        E["isAllEditable"]
        V["isAllViewable"]
        H["hideAll"]
    end
    
    Filter --> Query["TypeORM SelectQueryBuilder"]
    Query --> DB[("PostgreSQL")]
```

### Key Permission Logic
- **isAllEditable**: If true, no filters are applied; user has full access [server/src/modules/folder-apps/util.service.ts:32-32]().
- **hideAll**: If true, only apps explicitly listed in `viewableAppsId` or `editableAppsId` are shown [server/src/modules/folder-apps/util.service.ts:36-41]().
- **Slug Resolution**: `AppsRepository.findAppBySlug` handles cross-workspace slug lookup for public apps while enforcing organization boundaries for private ones [server/src/modules/apps/repository.ts:123-157]().

Sources:
- [server/src/modules/folder-apps/util.service.ts:15-58]()
- [server/src/modules/apps/repository.ts:65-121]()
- [frontend/src/_helpers/handle-response.js:72-78]()

## SSO and SCIM

ToolJet integrates with external identity providers. The `Authorize` component handles the callback from OAuth providers (Google, GitHub) and SAML responses.

### SSO Callback Handling
- **OAuth State**: The `Authorize` component extracts the `state` parameter to handle redirects after authentication [frontend/src/Oauth/Authorize.jsx:25-41]().
- **SAML**: If `saml_response_id` is present in the query, it is passed to the backend for verification [frontend/src/Oauth/Authorize.jsx:89-91]().
- **Token Refresh**: The `handleResponse` utility checks the `X-SSO-Info-Updated` header to trigger a refresh of SSO information [frontend/src/_helpers/handle-response.js:26-28]().

Sources:
- [frontend/src/Oauth/Authorize.jsx:14-108]()
- [frontend/src/_helpers/handle-response.js:18-28]()

---

# Page: App Versioning and Environments

# App Versioning and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/newVersionFlow.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/newVersionFlow.cy.js)
- [frontend/src/AppBuilder/AppCanvas/DeleteWidgetConfirmation.jsx](frontend/src/AppBuilder/AppCanvas/DeleteWidgetConfirmation.jsx)
- [frontend/src/AppBuilder/AppCanvas/NoComponentCanvasContainer.jsx](frontend/src/AppBuilder/AppCanvas/NoComponentCanvasContainer.jsx)
- [frontend/src/AppBuilder/Header/AppCanvasBanner.jsx](frontend/src/AppBuilder/Header/AppCanvasBanner.jsx)
- [frontend/src/AppBuilder/Header/AppVersionsManager/AppVersionsManager.jsx](frontend/src/AppBuilder/Header/AppVersionsManager/AppVersionsManager.jsx)
- [frontend/src/AppBuilder/Header/CreateDraftVersionModal.jsx](frontend/src/AppBuilder/Header/CreateDraftVersionModal.jsx)
- [frontend/src/AppBuilder/Header/CreateVersionModal.jsx](frontend/src/AppBuilder/Header/CreateVersionModal.jsx)
- [frontend/src/AppBuilder/Header/CustomSelect.jsx](frontend/src/AppBuilder/Header/CustomSelect.jsx)
- [frontend/src/AppBuilder/Header/FreezeVersionInfo.jsx](frontend/src/AppBuilder/Header/FreezeVersionInfo.jsx)
- [frontend/src/AppBuilder/Header/VersionManager/EditVersionModal.jsx](frontend/src/AppBuilder/Header/VersionManager/EditVersionModal.jsx)
- [frontend/src/AppBuilder/Header/VersionManager/VersionDropdownItem.jsx](frontend/src/AppBuilder/Header/VersionManager/VersionDropdownItem.jsx)
- [frontend/src/AppBuilder/Header/VersionManager/VersionManagerDropdown.jsx](frontend/src/AppBuilder/Header/VersionManager/VersionManagerDropdown.jsx)
- [frontend/src/AppBuilder/Header/VersionManager/VersionSwitcherButton.jsx](frontend/src/AppBuilder/Header/VersionManager/VersionSwitcherButton.jsx)
- [frontend/src/AppBuilder/LeftSidebar/GlobalSettings/AppExport.jsx](frontend/src/AppBuilder/LeftSidebar/GlobalSettings/AppExport.jsx)
- [frontend/src/AppBuilder/LeftSidebar/GlobalSettings/CanvasSettings.jsx](frontend/src/AppBuilder/LeftSidebar/GlobalSettings/CanvasSettings.jsx)
- [frontend/src/AppBuilder/LeftSidebar/GlobalSettings/HideHeaderToggle.jsx](frontend/src/AppBuilder/LeftSidebar/GlobalSettings/HideHeaderToggle.jsx)
- [frontend/src/AppBuilder/LeftSidebar/GlobalSettings/MaintenanceMode.jsx](frontend/src/AppBuilder/LeftSidebar/GlobalSettings/MaintenanceMode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/SidebarItem/SidebarItem.jsx](frontend/src/AppBuilder/LeftSidebar/SidebarItem/SidebarItem.jsx)
- [frontend/src/AppBuilder/RightSideBar/SidebarItem.jsx](frontend/src/AppBuilder/RightSideBar/SidebarItem.jsx)
- [frontend/src/AppBuilder/_stores/ast.js](frontend/src/AppBuilder/_stores/ast.js)
- [frontend/src/AppBuilder/_stores/slices/debuggerSlice.js](frontend/src/AppBuilder/_stores/slices/debuggerSlice.js)
- [frontend/src/AppBuilder/_stores/slices/environmentsAndVersionsSlice.js](frontend/src/AppBuilder/_stores/slices/environmentsAndVersionsSlice.js)
- [frontend/src/OrganizationSettingsPage/constant.js](frontend/src/OrganizationSettingsPage/constant.js)
- [frontend/src/_components/DarkModeToggle.jsx](frontend/src/_components/DarkModeToggle.jsx)
- [frontend/src/_helpers/editorHelpers.js](frontend/src/_helpers/editorHelpers.js)
- [frontend/src/_helpers/error_constants.js](frontend/src/_helpers/error_constants.js)
- [frontend/src/_services/appVersion.service.js](frontend/src/_services/appVersion.service.js)
- [frontend/src/_services/git_sync.service.js](frontend/src/_services/git_sync.service.js)
- [frontend/src/_stores/appDataStore.js](frontend/src/_stores/appDataStore.js)
- [frontend/src/_stores/currentStateStore.js](frontend/src/_stores/currentStateStore.js)
- [frontend/src/_stores/dataQueriesStore.js](frontend/src/_stores/dataQueriesStore.js)
- [frontend/src/_stores/editorStore.js](frontend/src/_stores/editorStore.js)
- [frontend/src/_stores/handleReferenceTransactions.js](frontend/src/_stores/handleReferenceTransactions.js)
- [frontend/src/_stores/resolverStore.js](frontend/src/_stores/resolverStore.js)
- [frontend/src/_stores/utils.js](frontend/src/_stores/utils.js)
- [frontend/src/modules/common/components/BasePromoteReleaseButton/components/ReleaseVersionButton/ReleaseVersionButton.jsx](frontend/src/modules/common/components/BasePromoteReleaseButton/components/ReleaseVersionButton/ReleaseVersionButton.jsx)
- [server/data-migrations/1776700000000-RemoveAppVersionIdFromDataSourceVersions.ts](server/data-migrations/1776700000000-RemoveAppVersionIdFromDataSourceVersions.ts)
- [server/data-migrations/1778700000000-TightenDataSourceVersionConstraints.ts](server/data-migrations/1778700000000-TightenDataSourceVersionConstraints.ts)
- [server/migrations/1691004576333-CreatePageTable.ts](server/migrations/1691004576333-CreatePageTable.ts)
- [server/migrations/1691004706564-CreateEventHandlerTable.ts](server/migrations/1691004706564-CreateEventHandlerTable.ts)
- [server/migrations/1691006952074-CreateComponentTable.ts](server/migrations/1691006952074-CreateComponentTable.ts)
- [server/migrations/1691007037021-CreateLayoutTable.ts](server/migrations/1691007037021-CreateLayoutTable.ts)
- [server/migrations/1702196735455-AddAutoLayoutFlagToPagesTable.ts](server/migrations/1702196735455-AddAutoLayoutFlagToPagesTable.ts)
- [server/migrations/1709794417386-AddUpdatedAtColumnToLayouts.ts](server/migrations/1709794417386-AddUpdatedAtColumnToLayouts.ts)
- [server/migrations/1771788082006-CreateCustomPageType.ts](server/migrations/1771788082006-CreateCustomPageType.ts)
- [server/migrations/1777200000000-AddCoRelationIdNotNullConstraints.ts](server/migrations/1777200000000-AddCoRelationIdNotNullConstraints.ts)
- [server/migrations/1777970000000-EnsureDefaultBranchDraftVersion.ts](server/migrations/1777970000000-EnsureDefaultBranchDraftVersion.ts)
- [server/migrations/1778000000000-AddMetadataColumnsToAppVersions.ts](server/migrations/1778000000000-AddMetadataColumnsToAppVersions.ts)
- [server/migrations/1779000000000-AddDraftMetadataUniqueIndexes.ts](server/migrations/1779000000000-AddDraftMetadataUniqueIndexes.ts)
- [server/migrations/1779200000000-AddDefaultBranchDraftUniquePerApp.ts](server/migrations/1779200000000-AddDefaultBranchDraftUniquePerApp.ts)
- [server/migrations/1779300000000-EnforceBranchedAppVersionInvariants.ts](server/migrations/1779300000000-EnforceBranchedAppVersionInvariants.ts)
- [server/migrations/1779400000000-AddDefaultBranchSlugCaseInsensitiveTrigger.ts](server/migrations/1779400000000-AddDefaultBranchSlugCaseInsensitiveTrigger.ts)
- [server/migrations/1779600000000-AddRemoteUpdatedAtToAppVersions.ts](server/migrations/1779600000000-AddRemoteUpdatedAtToAppVersions.ts)
- [server/src/dto/app-version-update.dto.ts](server/src/dto/app-version-update.dto.ts)
- [server/src/dto/clone-resources.dto.ts](server/src/dto/clone-resources.dto.ts)
- [server/src/dto/import-resources.dto.ts](server/src/dto/import-resources.dto.ts)
- [server/src/entities/component.entity.ts](server/src/entities/component.entity.ts)
- [server/src/entities/event_handler.entity.ts](server/src/entities/event_handler.entity.ts)
- [server/src/entities/layout.entity.ts](server/src/entities/layout.entity.ts)
- [server/src/entities/page.entity.ts](server/src/entities/page.entity.ts)
- [server/src/helpers/db_constraints.constants.ts](server/src/helpers/db_constraints.constants.ts)
- [server/src/helpers/error_type.constant.ts](server/src/helpers/error_type.constant.ts)
- [server/src/helpers/import_export.helpers.ts](server/src/helpers/import_export.helpers.ts)
- [server/src/helpers/platform-git-pull-registry.ts](server/src/helpers/platform-git-pull-registry.ts)
- [server/src/modules/app-git/interfaces/git-tag.interface.ts](server/src/modules/app-git/interfaces/git-tag.interface.ts)
- [server/src/modules/app-git/module.ts](server/src/modules/app-git/module.ts)
- [server/src/modules/app-permissions/repositories/page-permissions.repository.ts](server/src/modules/app-permissions/repositories/page-permissions.repository.ts)
- [server/src/modules/app-permissions/repositories/page-users.repository.ts](server/src/modules/app-permissions/repositories/page-users.repository.ts)
- [server/src/modules/apps/dto/page.ts](server/src/modules/apps/dto/page.ts)
- [server/src/modules/import-export-resources/service.ts](server/src/modules/import-export-resources/service.ts)
- [server/src/modules/onboarding/guards/personal-workspace.guard.ts](server/src/modules/onboarding/guards/personal-workspace.guard.ts)
- [server/src/modules/platform-git-sync/pull.service.ts](server/src/modules/platform-git-sync/pull.service.ts)
- [server/src/modules/session/guards/invited-user-session.guard.ts](server/src/modules/session/guards/invited-user-session.guard.ts)
- [server/src/modules/setup-organization/controller.ts](server/src/modules/setup-organization/controller.ts)
- [server/src/modules/versions/controller.ts](server/src/modules/versions/controller.ts)
- [server/src/modules/versions/controller.v2.ts](server/src/modules/versions/controller.v2.ts)
- [server/src/modules/versions/dto/index.ts](server/src/modules/versions/dto/index.ts)
- [server/src/modules/versions/interfaces/IController.ts](server/src/modules/versions/interfaces/IController.ts)
- [server/src/modules/versions/interfaces/IControllerV2.ts](server/src/modules/versions/interfaces/IControllerV2.ts)
- [server/src/modules/versions/interfaces/IService.ts](server/src/modules/versions/interfaces/IService.ts)
- [server/test/helpers/seed.ts](server/test/helpers/seed.ts)
- [server/test/modules/apps/e2e/app-import-export.service.spec.ts](server/test/modules/apps/e2e/app-import-export.service.spec.ts)

</details>



ToolJet employs a robust multi-environment and versioning system that allows developers to iterate on applications without impacting production users. This system is built upon a state-machine architecture for app versions, a priority-based environment routing mechanism, and a granular auto-save pipeline.

## Overview and Data Flow

The lifecycle of a ToolJet application is managed through `AppVersion` entities associated with specific `App` parents. Versions transition between `DRAFT` and `PUBLISHED` states, and are mapped to `AppEnvironments` (e.g., Development, Staging, Production) to control visibility and access.

### High-Level Versioning Lifecycle
1.  **Creation**: A new app starts with an initial `DRAFT` version [server/src/modules/apps/util.service.ts:132-133]().
2.  **Editing**: Changes are saved to the `DRAFT` version's definition, including components, queries, and layout [server/src/modules/versions/repository.ts:40-60]().
3.  **Auto-Save Pipeline**: The frontend uses `appVersionService.autoSaveApp` [frontend/src/_services/appVersion.service.js:128-178]() to send incremental diffs to the backend. These diffs are computed in `computeAppDiff` [frontend/src/_stores/utils.js:51-59]() and processed based on types like `componentAdded`, `pageDefinitionChanged`, or `global_settings` [frontend/src/_stores/utils.js:151-177]().
4.  **Release**: Promoting a version to an environment (e.g., Production) involves updating its environment association or flipping its status to `PUBLISHED` [server/src/modules/versions/util.service.ts:101-112]().
5.  **Branching**: When Git Sync is enabled, versions can exist as `BRANCH` types, allowing parallel development [server/src/modules/versions/module-ref.util.ts:95-103]().

### Code-to-Entity Mapping: Versioning System

The following diagram maps natural language concepts to the specific NestJS services, TypeORM entities, and Frontend Stores that implement them.

Title: Versioning System Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Application"]
        B["Version"]
        C["Deployment Environment"]
        D["Drafting Process"]
    end

    subgraph "Code Entity Space"
        E["App Entity"]
        F["AppVersion Entity"]
        G["AppEnvironment Entity"]
        H["VersionService"]
        I["appVersionService (Frontend)"]
        J["useAppDataStore (Zustand)"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
    
    E -- "1:N" --> F
    F -- "belongs to" --> G
    H -- "manages" --> F
    J -- "calls" --> I
    I -- "API Request" --> H
```
Sources: [server/src/modules/apps/util.service.ts:57-65](), [server/src/modules/versions/service.ts:38-52](), [frontend/src/_stores/appDataStore.js:52-83](), [frontend/src/_services/appVersion.service.js:4-22]()

---

## Multi-Environment System

ToolJet supports a priority-based environment system. Environments are defined at the organization level, and each app version is associated with a `currentEnvironmentId` [server/src/modules/versions/repository.ts:44]().

### Environment Priorities
By default, ToolJet initializes three environments for new organizations:
*   **Development**: Priority 1
*   **Staging**: Priority 2
*   **Production**: Priority 3 [server/src/helpers/utils.helper.ts:178-182]()

### Version Resolution and Switching
The frontend `environmentsAndVersionsSlice` manages the active environment and version state [frontend/src/AppBuilder/_stores/slices/environmentsAndVersionsSlice.js:21-38](). 
*   **Initialization**: The `init` function fetches the editor environment and version based on query parameters or permissions [frontend/src/AppBuilder/_stores/slices/environmentsAndVersionsSlice.js:43-149]().
*   **Access Control**: The system checks for environment access using `hasEnvironmentAccess` and falls back to a "safe" environment (usually Development) if the user lacks permissions for the requested environment [frontend/src/AppBuilder/_stores/slices/environmentsAndVersionsSlice.js:122-148]().

---

## App Version Lifecycle

### DRAFT vs. PUBLISHED
*   **DRAFT**: The mutable state where the `definition` (JSON) is updated during development. The frontend store `useAppDataStore` tracks the `editingVersion` [frontend/src/_stores/appDataStore.js:13]().
*   **PUBLISHED**: An immutable snapshot. When a version is published, the system ensures a new `DRAFT` is created to allow continued development [server/src/modules/versions/util.service.ts:132-136]().

### Version Manager UI
The `VersionManagerDropdown` component provides the interface for switching between versions and environments [frontend/src/AppBuilder/Header/VersionManager/VersionManagerDropdown.jsx:26-27]().
*   **Version Creation**: Handled by `CreateVersionModal`, which allows users to name and describe a new version created from an existing one [frontend/src/AppBuilder/Header/CreateVersionModal.jsx:15-26]().
*   **Git Integration**: If Git Sync is enabled, the system checks if a tag already exists before creating a version [frontend/src/AppBuilder/Header/CreateVersionModal.jsx:171-192]().

### Version Promotion Flow
Title: Version Promotion Logic (Status Flip)
```mermaid
sequenceDiagram
    participant U as User (Frontend)
    participant VMD as VersionManagerDropdown
    participant S as appVersionService
    participant VS as VersionService (Backend)
    participant R as VersionRepository

    U->>VMD: Click Promote/Release
    VMD->>S: promoteEnvironment(appId, versionId, envId)
    S->>VS: updateVersion(status: PUBLISHED)
    VS->>VS: handleDefaultBranchPublish()
    Note right of VS: Detach branch_id from published row
    VS->>R: updateVersion(editableParams)
    VS->>R: createOne(New DRAFT)
    R-->>U: Success (Reload State)
```
Sources: [server/src/modules/versions/util.service.ts:71-144](), [frontend/src/AppBuilder/Header/VersionManager/VersionManagerDropdown.jsx:86-90](), [frontend/src/_services/appVersion.service.js:38-46]()

---

## Export and Import Pipeline

The `AppImportExportService` handles the portability of applications across workspaces. It manages a complex mapping of UUIDs to ensure that data sources, queries, and components remain functional after migration.

### Key Mappings
During import, the service maintains `AppResourceMappings` to reconcile IDs:
*   `dataQueryMapping`: Re-links queries to the new app version [server/src/modules/import-export-resources/service.ts:60]().
*   `componentsMapping`: Updates parent-child relationships for UI widgets [server/src/modules/import-export-resources/service.ts:65]().
*   `dataSourceMapping`: Maps exported data source IDs to existing or newly created sources [server/src/modules/import-export-resources/service.ts:66]().

---

## Database Schema and Migrations

The versioning system is supported by several critical migrations that introduced metadata portability and branching constraints.

| Migration | Purpose |
| :--- | :--- |
| `AddMetadataColumnsToAppVersions` | Moved `app_name`, `slug`, and `icon` from the `apps` table to `app_versions` [server/migrations/1778000000000-AddMetadataColumnsToAppVersions.ts](). |
| `EnsureDefaultBranchDraftVersion` | Ensures that every git-enabled app always has at least one DRAFT version on the default branch [server/migrations/1777970000000-EnsureDefaultBranchDraftVersion.ts](). |
| `AddDraftMetadataUniqueIndexes` | Enforces uniqueness for app names and slugs within a branch and organization [server/migrations/1779000000000-AddDraftMetadataUniqueIndexes.ts](). |
| `CreatePageTable` / `CreateComponentTable` | Establishes the relational schema where pages and components are linked to `app_version_id` [server/migrations/1691004576333-CreatePageTable.ts](), [server/migrations/1691006952074-CreateComponentTable.ts](). |

### Constraints
*   `chk_app_versions_branched_implies_draft`: Ensures that any version associated with a non-default Git branch must remain in `DRAFT` status [server/src/modules/versions/util.service.ts:103-106]().
*   `APP_VERSION_NAME_UNIQUE`: Prevents duplicate version names within the same application [server/src/modules/versions/repository.ts:61]().

Sources: [server/src/modules/versions/repository.ts:32-61](), [server/src/modules/versions/util.service.ts:101-112](), [server/src/helpers/db_constraints.constants.ts]()

---

# Page: Git Sync and Workspace Branching

# Git Sync and Workspace Branching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress-tests/cypress-ee-platform.config.js](cypress-tests/cypress-ee-platform.config.js)
- [cypress-tests/cypress-platform.config.js](cypress-tests/cypress-platform.config.js)
- [cypress-tests/proxy.nginx](cypress-tests/proxy.nginx)
- [cypress-tests/subpath.nginx](cypress-tests/subpath.nginx)
- [frontend/src/AppBuilder/EmbedApp.jsx](frontend/src/AppBuilder/EmbedApp.jsx)
- [frontend/src/AppBuilder/Header/CreateBranchModal.jsx](frontend/src/AppBuilder/Header/CreateBranchModal.jsx)
- [frontend/src/AppBuilder/Header/SwitchBranchModal.jsx](frontend/src/AppBuilder/Header/SwitchBranchModal.jsx)
- [frontend/src/AppBuilder/_utils/auth.js](frontend/src/AppBuilder/_utils/auth.js)
- [frontend/src/AppBuilder/embed-loader.scss](frontend/src/AppBuilder/embed-loader.scss)
- [frontend/src/_helpers/active-branch.js](frontend/src/_helpers/active-branch.js)
- [frontend/src/_services/session.service.js](frontend/src/_services/session.service.js)
- [frontend/src/_services/workspace_branches.service.js](frontend/src/_services/workspace_branches.service.js)
- [frontend/src/_stores/notificationsStore.js](frontend/src/_stores/notificationsStore.js)
- [frontend/src/_stores/whiteLabellingStore.js](frontend/src/_stores/whiteLabellingStore.js)
- [frontend/src/_stores/workspaceBranchesStore.js](frontend/src/_stores/workspaceBranchesStore.js)
- [frontend/src/_styles/pull-conflict-modal.scss](frontend/src/_styles/pull-conflict-modal.scss)
- [frontend/src/_styles/switch-branch-modal.scss](frontend/src/_styles/switch-branch-modal.scss)
- [frontend/src/_styles/workspace-pull-conflict-modal.scss](frontend/src/_styles/workspace-pull-conflict-modal.scss)
- [frontend/src/_ui/WorkspaceBranchDropdown/CreateBranchModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/CreateBranchModal.jsx)
- [frontend/src/_ui/WorkspaceBranchDropdown/DeleteBranchConfirmModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/DeleteBranchConfirmModal.jsx)
- [frontend/src/_ui/WorkspaceBranchDropdown/PullConflictModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/PullConflictModal.jsx)
- [frontend/src/_ui/WorkspaceBranchDropdown/SwitchBranchModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/SwitchBranchModal.jsx)
- [frontend/src/_ui/WorkspaceBranchDropdown/WorkspacePullConflictModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/WorkspacePullConflictModal.jsx)
- [frontend/src/_ui/WorkspaceGitSyncModal/WorkspaceGitSyncModal.scss](frontend/src/_ui/WorkspaceGitSyncModal/WorkspaceGitSyncModal.scss)
- [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx](frontend/src/_ui/WorkspaceGitSyncModal/index.jsx)
- [frontend/src/modules/auth/components/LoginPageRightPanel/LoginPageRightPanel.jsx](frontend/src/modules/auth/components/LoginPageRightPanel/LoginPageRightPanel.jsx)
- [frontend/src/modules/auth/pages/AppForgotPasswordPage/AppForgotPasswordPage.jsx](frontend/src/modules/auth/pages/AppForgotPasswordPage/AppForgotPasswordPage.jsx)
- [frontend/src/modules/dataSources/components/List/index.jsx](frontend/src/modules/dataSources/components/List/index.jsx)
- [server/data-migrations/1776600000000-SeedPushModulesBranch.ts](server/data-migrations/1776600000000-SeedPushModulesBranch.ts)
- [server/migrations/1776470400000-GenerateCoRelationIdForModules.ts](server/migrations/1776470400000-GenerateCoRelationIdForModules.ts)
- [server/src/modules/app-git/shared/datasource-branch.util.ts](server/src/modules/app-git/shared/datasource-branch.util.ts)
- [server/src/modules/external-apis/controllers/groups.controller.ts](server/src/modules/external-apis/controllers/groups.controller.ts)
- [server/src/modules/external-apis/dto/groups.dto.ts](server/src/modules/external-apis/dto/groups.dto.ts)
- [server/src/modules/git-sync/Interfaces/IService.ts](server/src/modules/git-sync/Interfaces/IService.ts)
- [server/src/modules/git-sync/controller.ts](server/src/modules/git-sync/controller.ts)
- [server/src/modules/git-sync/git-object-cache.service.ts](server/src/modules/git-sync/git-object-cache.service.ts)
- [server/src/modules/git-sync/module.ts](server/src/modules/git-sync/module.ts)
- [server/src/modules/git-sync/providers/dto/provider-config.dto.ts](server/src/modules/git-sync/providers/dto/provider-config.dto.ts)
- [server/src/modules/git-sync/providers/dto/test-provider-connection.dto.ts](server/src/modules/git-sync/providers/dto/test-provider-connection.dto.ts)
- [server/src/modules/git-sync/remote-branch-cache.service.ts](server/src/modules/git-sync/remote-branch-cache.service.ts)
- [server/src/modules/licensing/controller.ts](server/src/modules/licensing/controller.ts)
- [server/src/modules/white-labelling/dto/index.ts](server/src/modules/white-labelling/dto/index.ts)
- [server/src/modules/workspace-branches/ability/index.ts](server/src/modules/workspace-branches/ability/index.ts)
- [server/src/modules/workspace-branches/constants/feature.ts](server/src/modules/workspace-branches/constants/feature.ts)
- [server/src/modules/workspace-branches/constants/index.ts](server/src/modules/workspace-branches/constants/index.ts)
- [server/src/modules/workspace-branches/controller.ts](server/src/modules/workspace-branches/controller.ts)
- [server/src/modules/workspace-branches/dto/index.ts](server/src/modules/workspace-branches/dto/index.ts)
- [server/src/modules/workspace-branches/interfaces/IController.ts](server/src/modules/workspace-branches/interfaces/IController.ts)
- [server/src/modules/workspace-branches/interfaces/IService.ts](server/src/modules/workspace-branches/interfaces/IService.ts)
- [server/src/modules/workspace-branches/module.ts](server/src/modules/workspace-branches/module.ts)
- [server/src/modules/workspace-branches/service.ts](server/src/modules/workspace-branches/service.ts)
- [server/src/modules/workspace-branches/types/index.ts](server/src/modules/workspace-branches/types/index.ts)
- [server/test/modules/git-sync/unit/git-object-cache.service.spec.ts](server/test/modules/git-sync/unit/git-object-cache.service.spec.ts)

</details>



The Git Synchronization feature allows ToolJet workspaces to connect to remote Git repositories (e.g., GitHub, GitLab). This enables version control for application metadata, multi-branch development workflows, and portability across different ToolJet instances.

## Overview and Architecture

Git Sync facilitates a "Workspace Branching" model where developers can create branches within a ToolJet workspace, push changes to a remote repository, and pull updates from other contributors. The system ensures metadata portability by using unique identifiers that remain consistent across environments.

### System Data Flow

The following diagram illustrates the interaction between the frontend stores, the backend controllers, and the external Git providers.

**Git Sync Service Orchestration**
```mermaid
graph TD
    subgraph "Frontend (React)"
        WBS["useWorkspaceBranchesStore"]
        GSM["WorkspaceGitSyncModal"]
        WBServ_FE["workspaceBranchesService (JS)"]
    end

    subgraph "Backend (NestJS)"
        WBC["WorkspaceBranchController"]
        WBServ_BE["WorkspaceBranchService (Nest)"]
        GSQS["GitSyncQueueService"]
        GSQP["GitSyncQueueProcessor"]
        GPS["PlatformGitPullService"]
    end

    subgraph "External"
        GR["Git Remote (GitHub/GitLab)"]
        RD["Redis (BullMQ)"]
    end

    GSM -->|actions.pushWorkspace| WBS
    WBS -->|pushWorkspace| WBServ_FE
    WBServ_FE -->|POST /workspace-branches/push| WBC
    WBC -->|pushWorkspace| WBServ_BE
    WBServ_BE -->|git push| GR

    GSM -->|actions.createBranch| WBS
    WBS -->|create| WBServ_FE
    WBServ_FE -->|POST /workspace-branches| WBC
    WBC -->|createBranch| WBServ_BE
    WBServ_BE -->|addJob| GSQS
    GSQS -->|enqueue| RD
    RD -->|process| GSQP
    GSQP -->|heavy git ops| GR
```
**Sources:** [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:42-52](), [frontend/src/_stores/workspaceBranchesStore.js:162-176](), [server/src/modules/workspace-branches/module.ts:45-77](), [server/src/modules/workspace-branches/interfaces/IService.ts:20-41]()

## Workspace Branches

Workspace branching allows users to isolate changes before merging them into the default branch.

### Key Concepts
- **Default Branch:** Usually `main` or `master`. The `orgGitConfig` stores the `default_git_branch` [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:55]().
- **Active Branch State:** The frontend tracks the active branch in `useWorkspaceBranchesStore` and persists it via `setActiveBranch` to `sessionStorage` and `localStorage` [frontend/src/_helpers/active-branch.js:28-44]().
- **Persistence & Sync:** The `registerBranchFocusSync` function ensures that new tabs inherit the active branch from the current tab by writing `sessionStorage` values to `localStorage` when a tab becomes visible [frontend/src/_helpers/active-branch.js:69-94]().

### Portability: co_relation_id and module_reference_id
To ensure that apps and modules can be synced across different ToolJet instances without ID collisions, the system uses portability IDs:
- **`co_relation_id`**: A stable UUID for applications and versions that persists across imports/exports [server/src/modules/workspace-branches/interfaces/IService.ts:72]().
- **`module_reference_id`**: Used specifically for ToolJet Modules to maintain links between apps and the modules they consume across different workspaces.
- **Migration Seeding**: During migrations, the `SeedPushModulesBranch1776600000000` class handles cloning versions to the special `push-modules` branch and stamping `module_reference_id` to maintain integrity [server/data-migrations/1776600000000-SeedPushModulesBranch.ts:107-117]().

## Implementation Details

### GitSync Controller and Services
The backend logic is defined in the `WorkspaceBranchesModule` [server/src/modules/workspace-branches/module.ts:16-17]().
- **`WorkspaceBranchController`**: Exposes endpoints for `push`, `pull`, `check-updates`, and branch lifecycle management [server/src/modules/workspace-branches/module.ts:28-34]().
- **`WorkspaceBranchService`**: The interface `IWorkspaceBranchService` defines the contract for operations like `pushWorkspace`, `pullWorkspace`, and `createBranch` [server/src/modules/workspace-branches/interfaces/IService.ts:20-41]().
- **Async Execution**: Heavy Git operations (create, pull, delete) are offloaded to the `GIT_SYNC_QUEUE` via `GitSyncQueueService` and processed by `GitSyncQueueProcessor` to avoid blocking the main thread [server/src/modules/workspace-branches/module.ts:45-52]().

### Conflict Detection
When pulling from a remote, the system detects conflicts between the local database state and the incoming Git commit.
- The `PullConflictModal` is triggered if the backend identifies overlapping changes [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:11-14]().
- The state for these conflicts is managed via `pullConflictGroups` in the modal [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:40]().

### WorkspaceGitSyncModal
The `WorkspaceGitSyncModal` is the primary UI for Git operations [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:23]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Check Updates** | `checkForUpdates` | Parallel fetch of remote branches and update status via `actions.checkForUpdates` [line 110-136](). |
| **Push** | `handlePush` | Triggers `actions.pushWorkspace` with the user's commit message [line 100-101](). |
| **Pull** | `handlePull` | Triggers `actions.pullWorkspace` to reconcile local state with remote [line 102-103](). |
| **Branch Import** | `handleImportBranch` | Creates a local branch from a remote reference if it doesn't exist [line 155-170](). |

**Sources:** [frontend/src/_ui/WorkspaceGitSyncModal/index.jsx:110-170](), [frontend/src/_stores/workspaceBranchesStore.js:162-189]()

## UI Integration and Constraints

### State Management
The `useWorkspaceBranchesStore` manages the lifecycle of branch data:
- **Initialization**: `actions.initialize` fetches both the branch list and the Git status for the organization [frontend/src/_stores/workspaceBranchesStore.js:68-77]().
- **Cross-Tab Sync**: The store uses `registerBranchStorageSync` to reconcile branch state if another tab changes the shared `localStorage` value [frontend/src/_stores/workspaceBranchesStore.js:38-39]().

### Branch Switching and Activation
Switching branches involves updating the client-side state and optionally resolving the `appId` for the new context:
- **`switchBranch`**: Updates the `activeBranchId` and `currentBranch` in the Zustand store [frontend/src/_stores/workspaceBranchesStore.js:134-142]().
- **`workspaceBranchesService.switchBranch`**: Backend call that can resolve a `co_relation_id` to a specific `appId` when navigating between branches [frontend/src/_services/workspace_branches.service.js:38-46]().

**Sources:** [frontend/src/_stores/workspaceBranchesStore.js:134-142](), [frontend/src/_helpers/active-branch.js:99-111](), [frontend/src/_services/workspace_branches.service.js:38-46]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_stores/ast.js](frontend/src/AppBuilder/_stores/ast.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/_helpers/editorHelpers.js](frontend/src/_helpers/editorHelpers.js)
- [frontend/src/_services/appVersion.service.js](frontend/src/_services/appVersion.service.js)
- [frontend/src/_stores/appDataStore.js](frontend/src/_stores/appDataStore.js)
- [frontend/src/_stores/currentStateStore.js](frontend/src/_stores/currentStateStore.js)
- [frontend/src/_stores/dataQueriesStore.js](frontend/src/_stores/dataQueriesStore.js)
- [frontend/src/_stores/editorStore.js](frontend/src/_stores/editorStore.js)
- [frontend/src/_stores/handleReferenceTransactions.js](frontend/src/_stores/handleReferenceTransactions.js)
- [frontend/src/_stores/resolverStore.js](frontend/src/_stores/resolverStore.js)
- [frontend/src/_stores/utils.js](frontend/src/_stores/utils.js)
- [server/src/helpers/import_export.helpers.ts](server/src/helpers/import_export.helpers.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)
- [server/src/modules/versions/controller.ts](server/src/modules/versions/controller.ts)
- [server/src/modules/versions/controller.v2.ts](server/src/modules/versions/controller.v2.ts)
- [server/src/modules/versions/interfaces/IController.ts](server/src/modules/versions/interfaces/IController.ts)
- [server/src/modules/versions/interfaces/IControllerV2.ts](server/src/modules/versions/interfaces/IControllerV2.ts)
- [server/src/modules/versions/interfaces/IService.ts](server/src/modules/versions/interfaces/IService.ts)

</details>



This document describes the high-level state management architecture of the ToolJet application. It details how the system coordinates application metadata, runtime values, and dynamic reference resolution to power a reactive low-code environment.

## Overview

ToolJet manages state using several specialized [Zustand](https://github.com/pmndrs/zustand) stores. These stores separate the concerns of application structure (definitions), runtime data (values and query results), and the UI state of the editor itself.

The core of ToolJet's reactivity is the **Reference Resolution System**, which bridges these stores by evaluating dynamic expressions (e.g., `{{components.text1.text}}`) against the current application state.

```mermaid
flowchart TD
    subgraph "Global State Architecture"
        direction TB
        AppDataStore["appDataStore\n(Metadata & Versions)"]
        EditorStore["editorStore\n(UI State & Layout)"]
        CurrentStateStore["currentStateStore\n(Runtime Values)"]
        DataQueriesStore["dataQueriesStore\n(Query Registry)"]
        ResolveStore["resolveStore\n(Reference Mapping)"]
        
        AppDataStore -.-> |"Persists"| EditorStore
        EditorStore -.-> |"Provides Definitions"| CurrentStateStore
        DataQueriesStore -.-> |"Populates Data"| CurrentStateStore
        CurrentStateStore <--> |"Resolves Refs"| ResolveStore
    end

    subgraph "Natural Language to Code Mapping"
        ["Runtime State"] <--> useCurrentStateStore["useCurrentStateStore"]
        ["App Definition"] <--> useEditorStore["useEditorStore"]
        ["Store Manager"] <--> useStore["useStore"]
    end
```
Sources: [frontend/src/_stores/currentStateStore.js:38-41](), [frontend/src/_stores/editorStore.js:51-53](), [frontend/src/_stores/appDataStore.js:43-45](), [frontend/src/_stores/dataQueriesStore.js:34-36](), [frontend/src/_stores/resolverStore.js:72-73]()

## Store Architecture

The application state is partitioned into several key stores to optimize performance and maintainability.

### Primary Global Stores
*   **`appDataStore`**: Manages the application lifecycle, including versioning, user information, and organization metadata [frontend/src/_stores/appDataStore.js:12-42](). It handles persistence operations via `appVersionService` [frontend/src/_stores/appDataStore.js:52-83]().
*   **`editorStore`**: Tracks the state of the App Builder interface, such as the currently selected components, the active layout (desktop/mobile), and the hovered elements [frontend/src/_stores/editorStore.js:20-49]().
*   **`currentStateStore`**: Acts as the "Source of Truth" for all data visible to the end-user, including component values, query results, global variables, and environment constants [frontend/src/_stores/currentStateStore.js:12-36]().
*   **`dataQueriesStore`**: Manages the lifecycle of data queries, including fetching the query list for a version and handling query deletion/creation [frontend/src/_stores/dataQueriesStore.js:34-118]().
*   **`resolveStore`**: Maintains a mapping of entity references and provides hints for the code editor [frontend/src/_stores/resolverStore.js:57-70]().

### Store Utilities
ToolJet uses a custom `create` wrapper around Zustand to implement a global reset mechanism, allowing the application to clear all state (e.g., on logout or version switch) [frontend/src/_stores/utils.js:15-23]().

For details on the specific slices and batching logic, see **[Store Architecture](#4.1)**.

Sources: [frontend/src/_stores/utils.js:15-29](), [frontend/src/_stores/appDataStore.js:12-42](), [frontend/src/_stores/currentStateStore.js:12-36](), [frontend/src/_stores/resolverStore.js:57-70]()

## Reference Resolution System

ToolJet enables users to write JavaScript expressions inside double curly braces `{{ }}`. The resolution system evaluates these strings against the global state.

1.  **Dependency Tracking**: The system monitors changes in components and queries to trigger re-evaluations [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:53-69]().
2.  **Scoping**: For components like `Listview`, the system builds a "row-scoped" state so that expressions like `{{components.textinput1.value}}` resolve to the specific row's data rather than the global array [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]().
3.  **Mapping**: The `resolveStore` maintains a `lookupTable` and `referenceMapper` (a BiMap) to track dependencies between entities [frontend/src/_stores/resolverStore.js:14-55]().

```mermaid
sequenceDiagram
    participant UI as RenderWidget
    participant CSS as componentsSlice
    participant RS as resolveStore
    participant ST as currentStateStore

    UI->>CSS: getResolvedComponent(id)
    CSS->>RS: buildRowScopedResolver()
    RS->>ST: getAllExposedValues()
    ST-->>CSS: Return Scoped State
    CSS-->>UI: Return Evaluated Properties
```
Sources: [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:130-149](), [frontend/src/_stores/resolverStore.js:14-55](), [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:98-101]()

## Event Handling System

Events are the primary mechanism for state transitions in ToolJet. They allow user interactions (like a button click) or lifecycle hooks (like page load) to trigger actions that modify the application state.

The system uses an `eventsSlice` and an `executeAction` dispatcher to handle various action types. The `appDataStore` manages the persistence of these event handlers [frontend/src/_stores/appDataStore.js:84-102]().

Key Action Types include:
*   **Query Execution**: Handled via `runQuery` in the query panel [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:65]().
*   **State Updates**: Updating `exposedValues` for components [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:119]().
*   **Navigation**: Page switching and modal controls.

For details on the event dispatcher and query lifecycle, see **[Event Handling System](#4.2)**.

Sources: [frontend/src/_stores/appDataStore.js:84-132](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:60-69]()

## State Synchronization and Persistence

State changes in the App Builder are synchronized with the backend via the `appVersionService`.

*   **Diffing**: The system computes a diff between the current application definition and the proposed change using `computeAppDiff` to minimize payload size [frontend/src/_stores/utils.js:51-59]().
*   **Auto-Save**: The `autoSaveApp` service handles the transport of these diffs to the server, supporting operations like `create`, `update`, and `delete` [frontend/src/_services/appVersion.service.js:128-142]().
*   **Reference Transactions**: When entities are renamed or deleted, the system uses `handleReferenceTransactions` to ensure all dynamic expressions pointing to that entity are updated or invalidated [frontend/src/_stores/appDataStore.js:8-9]().

Sources: [frontend/src/_stores/utils.js:51-59](), [frontend/src/_services/appVersion.service.js:128-178](), [frontend/src/_stores/appDataStore.js:52-83]()

---

# Page: Store Architecture

# Store Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/dynamic-height-info.svg](frontend/assets/images/dynamic-height-info.svg)
- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx](frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx](frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss](frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss)
- [frontend/src/AppBuilder/AppCanvas/Container.jsx](frontend/src/AppBuilder/AppCanvas/Container.jsx)
- [frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx](frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.css](frontend/src/AppBuilder/AppCanvas/Grid/Grid.css)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx](frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js](frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js](frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js](frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js](frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx](frontend/src/AppBuilder/AppCanvas/Selecto.jsx)
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx](frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx)
- [frontend/src/AppBuilder/AppCanvas/appCanvas.scss](frontend/src/AppBuilder/AppCanvas/appCanvas.scss)
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js](frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js)
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js](frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js)
- [frontend/src/AppBuilder/AppCanvas/selecto.scss](frontend/src/AppBuilder/AppCanvas/selecto.scss)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/Widgets/Listview/Listview.jsx](frontend/src/AppBuilder/Widgets/Listview/Listview.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx](frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx](frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_stores/ast.js](frontend/src/AppBuilder/_stores/ast.js)
- [frontend/src/AppBuilder/_stores/slices/appSlice.js](frontend/src/AppBuilder/_stores/slices/appSlice.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js](frontend/src/AppBuilder/_stores/slices/gridSlice.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js)
- [frontend/src/_components/ConfigHandleButton.jsx](frontend/src/_components/ConfigHandleButton.jsx)
- [frontend/src/_components/_styles/config-handle-button.scss](frontend/src/_components/_styles/config-handle-button.scss)
- [frontend/src/_helpers/editorHelpers.js](frontend/src/_helpers/editorHelpers.js)
- [frontend/src/_hooks/useDynamicHeight.jsx](frontend/src/_hooks/useDynamicHeight.jsx)
- [frontend/src/_services/appVersion.service.js](frontend/src/_services/appVersion.service.js)
- [frontend/src/_stores/appDataStore.js](frontend/src/_stores/appDataStore.js)
- [frontend/src/_stores/currentStateStore.js](frontend/src/_stores/currentStateStore.js)
- [frontend/src/_stores/dataQueriesStore.js](frontend/src/_stores/dataQueriesStore.js)
- [frontend/src/_stores/editorStore.js](frontend/src/_stores/editorStore.js)
- [frontend/src/_stores/gridStore.js](frontend/src/_stores/gridStore.js)
- [frontend/src/_stores/handleReferenceTransactions.js](frontend/src/_stores/handleReferenceTransactions.js)
- [frontend/src/_stores/resolverStore.js](frontend/src/_stores/resolverStore.js)
- [frontend/src/_stores/utils.js](frontend/src/_stores/utils.js)
- [server/src/helpers/import_export.helpers.ts](server/src/helpers/import_export.helpers.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)
- [server/src/modules/versions/controller.ts](server/src/modules/versions/controller.ts)
- [server/src/modules/versions/controller.v2.ts](server/src/modules/versions/controller.v2.ts)
- [server/src/modules/versions/interfaces/IController.ts](server/src/modules/versions/interfaces/IController.ts)
- [server/src/modules/versions/interfaces/IControllerV2.ts](server/src/modules/versions/interfaces/IControllerV2.ts)
- [server/src/modules/versions/interfaces/IService.ts](server/src/modules/versions/interfaces/IService.ts)

</details>



This document describes the state management architecture used throughout the ToolJet application. State management in ToolJet is built around a system of specialized Zustand stores that maintain different aspects of the application state, ranging from the structural definition of the app to real-time runtime values and layout reflow state.

## Overview

ToolJet employs a multi-store approach using Zustand to manage application state. The architecture is split between **Global Stores** (managing application-wide data and services) and the **AppBuilder Store** (managing the editor's internal state via slices). This architecture enables efficient state updates, reference resolution, and performance optimization through batching.

```mermaid
flowchart TD
    subgraph "AppBuilder Store (Slices)"
        AppSlice["appSlice\n(Versioning & Height)"]
        CompSlice["componentsSlice\n(Hierarchy & Pages)"]
        GridSlice["gridSlice\n(Reflow & Layout)"]
        QuerySlice["queryPanelSlice\n(Query UI State)"]
        EventsSlice["eventsSlice\n(Action Handlers)"]
        ResolvedSlice["resolvedSlice\n(Computed Values)"]
    end
    
    subgraph "Global Stores"
        AppDataStore["appDataStore\n(App Structure)"]
        CurrentStateStore["currentStateStore\n(Runtime Values)"]
        ResolverStore["resolverStore\n(Reference Resolution)"]
    end
    
    AppSlice <--> AppDataStore
    CompSlice <--> CurrentStateStore
    ResolvedSlice <--> ResolverStore
    
    BatchManager["Batch Manager"] -- "Optimizes" --> AppBuilderStore
```

Sources: 
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:44-54]()
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:151-170]()
- [frontend/src/_stores/utils.js:15-23]()

## AppBuilder Store Slices

The primary store for the App Builder is composed of several slices that handle specific UI and logic domains.

### 1. Components Slice
Manages the component hierarchy, page definitions, and component name/ID mappings. It is responsible for initializing the canvas and handling page switches.
- **Key Functions**: `setPages`, `initializeComponentsSlice`, `setComponentNameIdMapping`.
- **Logic**: It maintains `containerChildrenMapping` to track which widgets belong to which containers (e.g., Tabs, Modals, Canvas) [[frontend/src/AppBuilder/_stores/slices/componentsSlice.js:163-165]()]. It also handles dependency-triggered query re-runs via `scheduleQueryRerun` [[frontend/src/AppBuilder/_stores/slices/componentsSlice.js:53-69]()].

### 2. Grid Slice
Owns the mutable reflow state for dynamic-height layouts. It manages temporary layouts that override canonical positions during dragging or resizing.
- **Key Functions**: `scheduleReflow`, `setTemporaryLayouts`, `clearTemporaryLayouts`.
- **Implementation**: Uses a batch reflow scheduler with `requestAnimationFrame` to collect multiple height change requests (e.g., from a ListView) and process them in a single tick [[frontend/src/AppBuilder/_stores/slices/gridSlice.js:59-71]()].

### 3. Query Panel Slice
Manages the state of the bottom query editor, including selection, preview data, and loading states.
- **Key Functions**: `setSelectedQuery`, `resolveDataSourceForQuery`, `setQueryPanelHeight`.

### 4. Events Slice
Handles the registration and execution of event handlers (e.g., `onClick`, `onTableFilter`).
- **Key Functions**: `fireEvent`, `createAppVersionEventHandlers`, `executeActionsForEventId`.

### 5. App Slice
Manages high-level app metadata, dark mode state, and the calculation of the canvas bottom height based on component visibility [[frontend/src/AppBuilder/_stores/slices/appSlice.js:124-171]()].

Sources:
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:151-170]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:51-71]()
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:15-42]()

## Reference Resolution & Runtime State

ToolJet's reactivity depends on resolving dynamic expressions (e.g., `{{components.text1.text}}`). This is handled by a combination of the `currentStateStore` and `resolverStore`.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        CS["currentStateStore.js"]
        RS["resolverStore.js"]
        SL["resolvedSlice.js"]
        AST["ast.js"]
    end

    subgraph "Natural Language Space"
        Runtime["Runtime Values\n(Actual data)"]
        Resolution["Reference Resolution\n(Mapping names to IDs)"]
        Computed["Computed State\n(Evaluated expressions)"]
        Parsing["AST Parsing\n(Expression extraction)"]
    end

    CS --- Runtime
    RS --- Resolution
    SL --- Computed
    AST --- Parsing
```

### Reference Resolution Process
1. **Current State Store**: Holds the raw values of components, globals, and query results.
2. **Resolver Store**: Maintains a `ReferencesBiMap` to resolve user-friendly names to internal UUIDs.
3. **Resolved Slice**: Provides the `getResolvedValue` function, which takes a string with `{{}}` braces and returns the evaluated result using the current state. It utilizes `extractAndReplaceReferencesFromString` from `ast.js` to map names to IDs before evaluation [[frontend/src/AppBuilder/_stores/slices/componentsSlice.js:139-143]()].

Sources:
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:130-149]()
- [frontend/src/AppBuilder/_stores/ast.js:1-10]()

## Layout & Reflow Engine

The layout engine uses `gridSlice` and `WidgetWrapper` to manage component positioning.

### Dynamic Height Reflow
When a component's height changes (e.g., a Table loads more data), it triggers a reflow.
1. `WidgetWrapper` calculates the height based on visibility and temporary layouts [[frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:167-170]()].
2. If `dynamicHeight` is enabled, it calls `scheduleReflow` via the store [[frontend/src/AppBuilder/_stores/slices/gridSlice.js:59-71]()].
3. `gridSlice` calculates a "reflow patch" using `buildReflowPatch` that moves siblings down to prevent overlap [[frontend/src/AppBuilder/_stores/slices/gridSlice.js:5-15]()].

```mermaid
sequenceDiagram
    participant WW["WidgetWrapper.jsx"]
    participant GS["gridSlice.js"]
    participant RAF["requestAnimationFrame"]
    participant Store["store.js"]

    WW->>GS: scheduleReflow(id, layout)
    GS->>GS: Add to _pendingReflows Map
    GS->>RAF: Request Tick
    RAF->>GS: flushReflows(pending)
    GS->>Store: setTemporaryLayouts(patch)
    Store->>WW: Re-render with new Top/Height
```

Sources:
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:95-99]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:167-170]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:59-71]()

## Performance Optimization: Batch Manager

To prevent excessive re-renders during bulk operations (like importing an app or switching pages), ToolJet uses a `batchManager`.

- **Yielding to Main**: The `yieldToMain` function is used in `appSlice` and `componentsSlice` to break up long-running state updates, ensuring the UI remains responsive [[frontend/src/AppBuilder/_stores/slices/appSlice.js:13]()].
- **Shallow Equality**: Most store hooks use `shallow` from `zustand/shallow` to avoid re-rendering components if the specific slice of state hasn't changed [[frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:4-7]()].
- **Reflow Batching**: The `scheduleReflow` mechanism in `gridSlice` prevents multiple layout calculations in a single frame by batching requests into a single `requestAnimationFrame` callback [[frontend/src/AppBuilder/_stores/slices/gridSlice.js:51-71]()].

Sources:
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:13-14]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:82-90]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:56-71]()

## Store Synchronization

| Store | Responsibility | Sync Method |
| :--- | :--- | :--- |
| `appStore` | App definitions & linked apps | REST API via `appsService` [[frontend/src/AppBuilder/_stores/slices/appSlice.js:1-67]()]. |
| `currentStateStore` | Live runtime values | Local memory; updated by components via `setExposedValue` [[frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:119]()]. |
| `gridStore` | Drag-and-drop ghost state | Local memory; shared with `Moveable` via `setMoveableRef` [[frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:142-149]()]. |
| `eventsSlice` | Execution of logic | Triggers `fireEvent` based on component actions [[frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:108]()]. |

Sources:
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:1-67]()
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx:118-123]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:142-149]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:156-164]()

---

# Page: Event Handling System

# Event Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/AppBuilder/QueryManager/Components/DataSourcePicker.jsx](frontend/src/AppBuilder/QueryManager/Components/DataSourcePicker.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/DataSourceSelect.jsx](frontend/src/AppBuilder/QueryManager/Components/DataSourceSelect.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx](frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx)
- [frontend/src/AppBuilder/QueryManager/constants.js](frontend/src/AppBuilder/QueryManager/constants.js)
- [frontend/src/AppBuilder/QueryManager/queryManager.theme.scss](frontend/src/AppBuilder/QueryManager/queryManager.theme.scss)
- [frontend/src/AppBuilder/QueryPanel/FilterandSortPopup.jsx](frontend/src/AppBuilder/QueryPanel/FilterandSortPopup.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryCard.jsx](frontend/src/AppBuilder/QueryPanel/QueryCard.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryCardMenu.jsx](frontend/src/AppBuilder/QueryPanel/QueryCardMenu.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryDataPane.jsx](frontend/src/AppBuilder/QueryPanel/QueryDataPane.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryKeyHooks.jsx](frontend/src/AppBuilder/QueryPanel/QueryKeyHooks.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryRenameInput.jsx](frontend/src/AppBuilder/QueryPanel/QueryRenameInput.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js](frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx)
- [frontend/src/AppBuilder/_stores/slices/componentSlices/formComponentSlice.js](frontend/src/AppBuilder/_stores/slices/componentSlices/formComponentSlice.js)
- [frontend/src/AppBuilder/_stores/slices/componentSlices/listViewComponentSlice.js](frontend/src/AppBuilder/_stores/slices/componentSlices/listViewComponentSlice.js)
- [frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js](frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js)
- [frontend/src/AppBuilder/_stores/slices/eventsSlice.js](frontend/src/AppBuilder/_stores/slices/eventsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js](frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js)
- [frontend/src/AppBuilder/_stores/slices/resolvedSlice.js](frontend/src/AppBuilder/_stores/slices/resolvedSlice.js)
- [frontend/src/AppBuilder/_stores/store.js](frontend/src/AppBuilder/_stores/store.js)
- [frontend/src/AppBuilder/_stores/utils.js](frontend/src/AppBuilder/_stores/utils.js)
- [frontend/src/AppBuilder/_utils/queryAbort.js](frontend/src/AppBuilder/_utils/queryAbort.js)
- [frontend/src/ToolJetUI/List/list.scss](frontend/src/ToolJetUI/List/list.scss)
- [frontend/src/_helpers/appUtils.js](frontend/src/_helpers/appUtils.js)
- [frontend/src/_helpers/utils.js](frontend/src/_helpers/utils.js)
- [frontend/src/_styles/queryManager.scss](frontend/src/_styles/queryManager.scss)
- [server/src/modules/apps/interfaces/services/IEventService.ts](server/src/modules/apps/interfaces/services/IEventService.ts)
- [server/src/modules/apps/services/event.service.ts](server/src/modules/apps/services/event.service.ts)
- [server/src/modules/data-query-folders/constants/features.ts](server/src/modules/data-query-folders/constants/features.ts)

</details>



The Event Handling System in ToolJet enables users to define and manage interactions within applications by connecting user actions to application behaviors. This system is responsible for capturing events triggered by user interactions with components, processing these events via the `eventsSlice`, and executing the configured actions (queries, UI changes, state updates) in response.

## Architecture Overview

The event handling system follows a component-event-action paradigm managed by the `eventsSlice` within the ToolJet store.

Title: Event Dispatch and Execution Flow
```mermaid
flowchart TD
    User(["User"]) -->|"Interacts with"| Component["UI Component"]
    Component -->|"fireEvent()"| ES["eventsSlice.fireEvent"]
    ES -->|"flushImplicitBatchEntries()"| RS["resolvedSlice"]
    ES -->|"handleEvent()"| EA["executeAction()"]
    EA -->|"Updates"| CS["currentStateStore"]
    EA -->|"Triggers"| QPS["queryPanelSlice.runQuery"]
    QPS -->|"dataqueryService.run()"| Backend["Backend API"]
```

Sources: [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:93-112](), [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:180-181](), [frontend/src/AppBuilder/_stores/slices/resolvedSlice.js:127-129]()

## The Events Slice

The `eventsSlice` is the central dispatcher for all events in the App Builder. It maintains the state of event handlers for every module (canvas or nested modules) and provides methods to trigger and manage them.

### Key State and Actions
- `module[moduleId].events`: A list of all event handlers registered for a specific module [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:20-29]().
- `fireEvent`: The primary entry point. Before firing, it calls `flushImplicitBatchEntries()` to ensure the event actions do not read stale values from pending state updates [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:93-100]().
- `handleEvent`: Iterates through matching event handlers and executes them. It supports options like `customVariables` to pass context-specific data (e.g., current row data in a List view) [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:105-111]().
- `onComponentClickEvent`: A specialized wrapper for the common `onClick` event pattern [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:113-123]().

Sources: [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:19-123](), [frontend/src/AppBuilder/_stores/slices/resolvedSlice.js:127-129]()

## Event Execution Logic

Events are executed via `executeAction`, which processes various action types. Before execution, the system evaluates conditions and resolves dynamic values.

### Execution Lifecycle
1. **Condition Check**: If `runOnlyIf` is provided, it is evaluated. If it resolves to `false`, execution stops [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:541-548]().
2. **Reference Resolution**: Parameters (like alert messages or query variables) are resolved against the current state using `resolveReferences` [frontend/src/_helpers/utils.js:195-202]().
3. **Debouncing**: The system supports debouncing at the event level to prevent rapid repeated executions [frontend/src/AppBuilder/_stores/utils.js:12-33]().
4. **Action Dispatch**: Based on the `actionId`, the system calls specific internal handlers.

### Supported Action Types
ToolJet supports a wide range of actions defined in the `ActionTypes` configuration [frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js:7-33]().

| Action ID | Description | Implementation Detail |
| :--- | :--- | :--- |
| `show-alert` | Displays a toast notification | Uses `toast.success` or `toast.error` [frontend/src/_helpers/appUtils.js:38-41]() |
| `run-query` | Executes a data query | Calls `queryPanel.runQuery()` [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:180-181]() |
| `set-variable` | Updates a ToolJet variable | Updates `exposedValues.variables` in `resolvedSlice` |
| `control-component` | Calls a component's method | Triggers component-specific exposed actions |
| `show-modal` | Opens a modal component | Updates the visibility state of the target modal |
| `copy-to-clipboard` | Copies text to clipboard | Calls `copyToClipboard` helper [frontend/src/_helpers/appUtils.js:35-42]() |
| `logout` | Logs out the current user | Calls `logoutAction()` [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:9]() |

Sources: [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:9-12](), [frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js:7-33](), [frontend/src/AppBuilder/_stores/utils.js:12-33]()

## Query Execution Lifecycle

One of the most common event actions is running a query. This involves a complex lifecycle of transformation and asynchronous handling.

Title: Query Execution and State Resolution
```mermaid
sequenceDiagram
    participant UI as UI Component
    participant ES as eventsSlice.fireEvent
    participant QPS as queryPanelSlice.runQuery
    participant API as dataqueryService
    participant RS as resolvedSlice

    UI->>ES: Trigger Event
    ES->>QPS: runQuery(queryId)
    QPS->>QPS: resolveReferences(options)
    QPS->>API: create/run query
    API-->>QPS: Response (Data/Error)
    Note over QPS: Apply Transformations
    QPS->>RS: setResolvedQuery(id, data)
    RS-->>UI: Re-render with new state
```

### Transformation and Async Handling
- **JS Transformation**: Users can define code to transform query results. The `queryPanelSlice` handles the execution of these transformations before updating the store [frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx:9-10]().
- **SSE (Server-Sent Events)**: For long-running queries, ToolJet uses `AsyncQueryHandler` to manage asynchronous data streams and status updates [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:2]().
- **Abort Controller**: The `queryAbortControllers` registry tracks active requests, allowing users to cancel queries manually or automatically when the component unmounts [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:11]().

Sources: [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:2-12](), [frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx:9-10](), [frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js:163-177]()

## Event Management UI

The `EventManager` component in the Inspector panel allows users to configure interactions.

### Configuration Features
- **Drag-and-Drop Reordering**: Users can reorder event handlers using `react-beautiful-dnd`. The `index` property determines the execution sequence [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx:38-39]().
- **Action Configuration Panels**: Each action type has a specific UI panel (e.g., `GotoApp`, `SwitchPage`, `RunjsParameters`) to collect necessary parameters [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx:35-37]().
- **Event Filtering**: The UI filters available events based on the `eventMetaDefinition` of the selected component and can exclude specific events like those belonging to sub-elements (refs) [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx:101-112]().

Title: Event Configuration UI Components
```mermaid
classDiagram
    class EventManager {
        +sourceId: string
        +eventSourceType: string
        +createAppVersionEventHandlers()
        +updateAppVersionEventHandlers()
    }
    class ActionConfiguration {
        +RunjsParameters
        +GotoApp
        +SwitchPage
        +ActionTypes
    }
    class EventHandlers {
        +fireEvent()
        +handleEvent()
        +executeAction()
    }
    EventManager --> ActionConfiguration : renders
    EventManager ..> EventHandlers : persists to
```

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx:60-112](), [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx:189-196]()

## Code Entity Reference

### Persistence Services
Events are persisted via the `appVersionService`:
- `createAppVersionEventHandlers`: POST request to create a single handler [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:154-170]().
- `bulkCreateAppVersionEventHandlers`: Used when duplicating components or importing apps to batch create handlers [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:171-188]().
- `deleteAppVersionEventHandler`: DELETE request to remove a handler from the backend [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:189-204]().

### Utility Functions
- `isQueryRunnable`: Checks if a query has the required configuration to execute [frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js:6]().
- `resolveReferences`: Evaluates `{{brackets}}` expressions within the event context by traversing the `currentStateStore` [frontend/src/_helpers/utils.js:195-202]().
- `debounce`: Utility to delay function execution, used in event handlers to limit frequency [frontend/src/AppBuilder/_stores/utils.js:12-33]().

Sources: [frontend/src/AppBuilder/_stores/slices/eventsSlice.js:154-204](), [frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js:6](), [frontend/src/_helpers/utils.js:195-202](), [frontend/src/AppBuilder/_stores/utils.js:12-33]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-slack-payload.js](.github/scripts/build-slack-payload.js)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/cypress-appbuilder.yml](.github/workflows/cypress-appbuilder.yml)
- [.github/workflows/cypress-marketplace.yml](.github/workflows/cypress-marketplace.yml)
- [.github/workflows/cypress-platform.yml](.github/workflows/cypress-platform.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/merging-pr.yml](.github/workflows/merging-pr.yml)
- [.github/workflows/packer-build.yml](.github/workflows/packer-build.yml)
- [.github/workflows/release-automation.yml](.github/workflows/release-automation.yml)
- [cypress-tests/.suite-fix/STATUS.md](cypress-tests/.suite-fix/STATUS.md)
- [cypress-tests/cy-ci-run.js](cypress-tests/cy-ci-run.js)
- [cypress-tests/cypress/constants/selectors/datePicker.js](cypress-tests/cypress/constants/selectors/datePicker.js)
- [cypress-tests/cypress/plugins/index.js](cypress-tests/cypress/plugins/index.js)
- [deploy/ec2/ee/.env](deploy/ec2/ee/.env)
- [deploy/ec2/ee/nest.service](deploy/ec2/ee/nest.service)
- [deploy/ec2/ee/setup_app](deploy/ec2/ee/setup_app)
- [deploy/ec2/ee/setup_machine.sh](deploy/ec2/ee/setup_machine.sh)
- [deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl](deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl)
- [deploy/ec2/ee/variables.pkr.hcl](deploy/ec2/ee/variables.pkr.hcl)
- [docker/postgrest.render.Dockerfile](docker/postgrest.render.Dockerfile)

</details>



This document provides a comprehensive guide to the continuous integration, continuous deployment, and testing infrastructure in the ToolJet codebase. It covers the GitHub Actions workflows, automated testing frameworks, and deployment strategies used to ensure code quality and streamline the release process.

## CI/CD Pipeline Overview

ToolJet implements a robust CI/CD pipeline that automates testing, building, and deploying the application across Community (CE) and Enterprise (EE) editions. The pipeline is primarily built using GitHub Actions, leveraging matrix strategies to handle multiple editions and configurations.

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request Labeled"]
        Release["Release Published"]
        Manual["Workflow Dispatch"]
    end

    subgraph "CI/CD Orchestration (GitHub Actions)"
        CI["ci.yml"]
        Cypress["cypress-platform.yml<br/>cypress-appbuilder.yml<br/>cypress-marketplace.yml"]
        DockerRel["docker-release.yml"]
        Packer["packer-build.yml"]
    end

    subgraph "Test Suites"
        Lint["Linting"]
        Jest["Jest Unit Tests"]
        CypressRun["Cypress E2E"]
    end

    subgraph "Artifacts & Deployments"
        DockerHub["Docker Hub Images"]
        AWS_AMI["AWS AMI (Packer)"]
        Render["Render Preview Apps"]
    end

    PR --> CI
    PR --> Cypress
    CI --> Lint
    CI --> Jest
    Cypress --> CypressRun
    Release --> DockerRel
    Release --> Packer
    DockerRel --> DockerHub
    Packer --> AWS_AMI
```

Sources:
- [.github/workflows/cypress-platform.yml:5-8]()
- [.github/workflows/docker-release.yml:3-5]()
- [.github/workflows/packer-build.yml:3-8]()

## GitHub Actions Workflows

ToolJet uses specialized workflows to manage the lifecycle of code from pull request to production release.

### CI and Linting
The core CI process handles environment setup, dependency installation, and building core components. It enforces code standards across the `frontend`, `server`, and `plugins` packages.
- For details, see [GitHub Actions Workflows](#5.2).

### Cypress E2E Test Orchestration
End-to-end testing is split into three primary workflows to allow parallel execution and targeted testing based on PR labels:
- **Cypress Platform**: Validates core workspace, user management, and Git Sync features [[.github/workflows/cypress-platform.yml:21-28]()].
- **Cypress AppBuilder**: Focuses on the drag-and-drop editor and widget functionality [[.github/workflows/cypress-appbuilder.yml:20-24]()].
- **Cypress Marketplace**: Validates plugin installation and marketplace operations [[.github/workflows/cypress-marketplace.yml:20-24]()].

### Release and Infrastructure
- **Docker Release**: Automates the building of production-ready images for CE, EE, and Cloud editions, pushing them to Docker Hub upon a new release [[.github/workflows/docker-release.yml:8-166]()].
- **Packer Build**: Generates AWS AMIs for ToolJet Enterprise using Packer templates [[deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl:1-91]()]. It extracts version information to determine if a patch release is AMI-eligible [[.github/workflows/packer-build.yml:29-46]()].
- **Submodule Management**: The `merging-pr.yml` workflow automates the synchronization of EE submodules (`frontend/ee` and `server/ee`) when base PRs are merged [[.github/workflows/merging-pr.yml:1-125]()].

Sources:
- [.github/workflows/cypress-platform.yml:21-42]()
- [.github/workflows/packer-build.yml:29-46]()
- [.github/workflows/merging-pr.yml:54-62]()

## Testing Framework

ToolJet employs a multi-layered testing strategy ranging from unit tests to complex E2E scenarios.

### Cypress E2E Framework
The E2E suite is the primary gatekeeper for functional regressions. It uses a custom Docker-based setup (`cypress-lts.Dockerfile`) to ensure a consistent environment [[.github/workflows/cypress-platform.yml:117-117]()].
- **Custom Orchestration**: The `cy-ci-run.js` script manages the execution of Cypress tests in CI environments.
- **Reporting**: Results are aggregated into a Slack notification payload using `build-slack-payload.js`, which provides a breakdown by browser and test status [[.github/scripts/build-slack-payload.js:1-188]()].
- For details, see [Cypress E2E Test Framework](#5.1).

### Server and Frontend Tests
- **Jest**: Used for unit and integration testing.
- **Code Coverage**: The `code-coverage.yml` workflow tracks and reports test coverage metrics.

Sources:
- [.github/scripts/build-slack-payload.js:142-188]()
- [.github/workflows/cypress-platform.yml:117-123]()

## Infrastructure as Code and Deployment

The codebase includes configurations for various deployment targets, managed through CI.

### Docker Image Strategy
ToolJet maintains separate Dockerfiles for Community and Enterprise editions:
- **CE**: `docker/ce-production.Dockerfile` [[.github/workflows/cypress-platform.yml:98-98]()].
- **EE**: `docker/pre-release/ee/ee-production.Dockerfile` and `docker/LTS/ee/ee-production.Dockerfile` [[.github/workflows/docker-release.yml:132-148]()].

### Packer and AMI Setup
For Enterprise customers using AWS, ToolJet provides pre-built AMIs. The setup is automated via `packer-build.yml` and a shell script `setup_machine.sh` that installs dependencies like OpenResty, PostgreSQL 14, and PostgREST [[deploy/ec2/ee/setup_machine.sh:75-139]()]. It also handles security mitigations such as updating OpenSSL for CVE-2025-15467 [[deploy/ec2/ee/setup_machine.sh:63-68]()].

### Code to Entity Mapping

```mermaid
classDiagram
    class GitHub_Workflow {
        +cypress-platform.yml
        +docker-release.yml
        +packer-build.yml
        +merging-pr.yml
    }
    class Docker_Build {
        +ce-production.Dockerfile
        +ee-production.Dockerfile
        +cypress-lts.Dockerfile
    }
    class Packer_Config {
        +tooljet_ubuntu_focal.pkr.hcl
        +variables.pkr.hcl
    }
    class Provisioning_Script {
        +setup_machine.sh
        +setup_app
    }

    GitHub_Workflow --|> Docker_Build : "builds images"
    GitHub_Workflow --|> Packer_Config : "runs packer init/build"
    Packer_Config --|> Provisioning_Script : "executes during build"
```

Sources:
- [.github/workflows/packer-build.yml:76-110]()
- [deploy/ec2/ee/setup_machine.sh:75-90]()
- [deploy/ec2/ee/setup_app:1-186]()
- [deploy/ec2/ee/variables.pkr.hcl:1-33]()

## Best Practices

- **Labels for Testing**: E2E tests are expensive; use labels like `run-cypress` or `run-cypress-platform-ce` to trigger them selectively [[.github/workflows/cypress-platform.yml:24-28]()].
- **Security Scanning**: Workflows include steps to mitigate CVEs, such as explicitly updating `openssl` and `libssl3` during machine setup [[deploy/ec2/ee/setup_machine.sh:63-68]()].
- **Disk Management**: CI runners frequently clean up Docker caches and unnecessary packages (e.g., `.net`, `php`, `android`) to prevent "No space left on device" errors [[.github/workflows/cypress-platform.yml:52-73]()].
- **Environment Bootstrapping**: The `setup_app` script automates the generation of `LOCKBOX_MASTER_KEY` and `SECRET_KEY_BASE` for new EC2 deployments [[deploy/ec2/ee/setup_app:6-40]()].

Sources:
- [.github/workflows/cypress-platform.yml:52-73]()
- [deploy/ec2/ee/setup_machine.sh:63-68]()
- [deploy/ec2/ee/setup_app:6-40]()

---

# Page: Cypress E2E Test Framework

# Cypress E2E Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress-tests/cypress-ee-platform.config.js](cypress-tests/cypress-ee-platform.config.js)
- [cypress-tests/cypress-marketplace.config.js](cypress-tests/cypress-marketplace.config.js)
- [cypress-tests/cypress-platform.config.js](cypress-tests/cypress-platform.config.js)
- [cypress-tests/cypress-run.config.js](cypress-tests/cypress-run.config.js)
- [cypress-tests/cypress.config.js](cypress-tests/cypress.config.js)
- [cypress-tests/cypress/commands/apiCommands.js](cypress-tests/cypress/commands/apiCommands.js)
- [cypress-tests/cypress/commands/commands.js](cypress-tests/cypress/commands/commands.js)
- [cypress-tests/cypress/commands/marketplace/marketplaceAPICommands.js](cypress-tests/cypress/commands/marketplace/marketplaceAPICommands.js)
- [cypress-tests/cypress/commands/platform/gitSyncAppCommands.js](cypress-tests/cypress/commands/platform/gitSyncAppCommands.js)
- [cypress-tests/cypress/commands/platform/gitSyncCommands.js](cypress-tests/cypress/commands/platform/gitSyncCommands.js)
- [cypress-tests/cypress/commands/platform/platformApiCommands.js](cypress-tests/cypress/commands/platform/platformApiCommands.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/bigquery.js](cypress-tests/cypress/constants/constants/marketplace/datasources/bigquery.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/clickhouse.js](cypress-tests/cypress/constants/constants/marketplace/datasources/clickhouse.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/elasticsearch.js](cypress-tests/cypress/constants/constants/marketplace/datasources/elasticsearch.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/mariadb.js](cypress-tests/cypress/constants/constants/marketplace/datasources/mariadb.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/mongodb.js](cypress-tests/cypress/constants/constants/marketplace/datasources/mongodb.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/mssql.js](cypress-tests/cypress/constants/constants/marketplace/datasources/mssql.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/mysql.js](cypress-tests/cypress/constants/constants/marketplace/datasources/mysql.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/postgres.js](cypress-tests/cypress/constants/constants/marketplace/datasources/postgres.js)
- [cypress-tests/cypress/constants/constants/marketplace/datasources/redis.js](cypress-tests/cypress/constants/constants/marketplace/datasources/redis.js)
- [cypress-tests/cypress/constants/constants/multiEnv.js](cypress-tests/cypress/constants/constants/multiEnv.js)
- [cypress-tests/cypress/constants/selectors/Plugins.js](cypress-tests/cypress/constants/selectors/Plugins.js)
- [cypress-tests/cypress/constants/selectors/common.js](cypress-tests/cypress/constants/selectors/common.js)
- [cypress-tests/cypress/constants/selectors/dashboard.js](cypress-tests/cypress/constants/selectors/dashboard.js)
- [cypress-tests/cypress/constants/selectors/dataSource.js](cypress-tests/cypress/constants/selectors/dataSource.js)
- [cypress-tests/cypress/constants/selectors/database.js](cypress-tests/cypress/constants/selectors/database.js)
- [cypress-tests/cypress/constants/selectors/eeCommon.js](cypress-tests/cypress/constants/selectors/eeCommon.js)
- [cypress-tests/cypress/constants/selectors/exportImport.js](cypress-tests/cypress/constants/selectors/exportImport.js)
- [cypress-tests/cypress/constants/selectors/license.js](cypress-tests/cypress/constants/selectors/license.js)
- [cypress-tests/cypress/constants/selectors/manageGroups.js](cypress-tests/cypress/constants/selectors/manageGroups.js)
- [cypress-tests/cypress/constants/selectors/manageSSO.js](cypress-tests/cypress/constants/selectors/manageSSO.js)
- [cypress-tests/cypress/constants/selectors/manageUsers.js](cypress-tests/cypress/constants/selectors/manageUsers.js)
- [cypress-tests/cypress/constants/selectors/marketplace/common.js](cypress-tests/cypress/constants/selectors/marketplace/common.js)
- [cypress-tests/cypress/constants/selectors/marketplace/restAPI.js](cypress-tests/cypress/constants/selectors/marketplace/restAPI.js)
- [cypress-tests/cypress/constants/selectors/multiEnv.js](cypress-tests/cypress/constants/selectors/multiEnv.js)
- [cypress-tests/cypress/constants/selectors/multipage.js](cypress-tests/cypress/constants/selectors/multipage.js)
- [cypress-tests/cypress/constants/selectors/onboarding.js](cypress-tests/cypress/constants/selectors/onboarding.js)
- [cypress-tests/cypress/constants/selectors/platform/gitsync.js](cypress-tests/cypress/constants/selectors/platform/gitsync.js)
- [cypress-tests/cypress/constants/selectors/postgreSql.js](cypress-tests/cypress/constants/selectors/postgreSql.js)
- [cypress-tests/cypress/constants/selectors/profile.js](cypress-tests/cypress/constants/selectors/profile.js)
- [cypress-tests/cypress/constants/selectors/restAPI.js](cypress-tests/cypress/constants/selectors/restAPI.js)
- [cypress-tests/cypress/constants/selectors/superAdminSelectors.js](cypress-tests/cypress/constants/selectors/superAdminSelectors.js)
- [cypress-tests/cypress/constants/selectors/table.js](cypress-tests/cypress/constants/selectors/table.js)
- [cypress-tests/cypress/constants/selectors/version.js](cypress-tests/cypress/constants/selectors/version.js)
- [cypress-tests/cypress/constants/selectors/workspaceConstants.js](cypress-tests/cypress/constants/selectors/workspaceConstants.js)
- [cypress-tests/cypress/constants/texts/airTable.js](cypress-tests/cypress/constants/texts/airTable.js)
- [cypress-tests/cypress/constants/texts/amazonAthena.js](cypress-tests/cypress/constants/texts/amazonAthena.js)
- [cypress-tests/cypress/constants/texts/amazonSes.js](cypress-tests/cypress/constants/texts/amazonSes.js)
- [cypress-tests/cypress/constants/texts/appwrite.js](cypress-tests/cypress/constants/texts/appwrite.js)
- [cypress-tests/cypress/constants/texts/awsTextract.js](cypress-tests/cypress/constants/texts/awsTextract.js)
- [cypress-tests/cypress/constants/texts/awss3.js](cypress-tests/cypress/constants/texts/awss3.js)
- [cypress-tests/cypress/constants/texts/baseRow.js](cypress-tests/cypress/constants/texts/baseRow.js)
- [cypress-tests/cypress/constants/texts/bigquery.js](cypress-tests/cypress/constants/texts/bigquery.js)
- [cypress-tests/cypress/constants/texts/button.js](cypress-tests/cypress/constants/texts/button.js)
- [cypress-tests/cypress/constants/texts/common.js](cypress-tests/cypress/constants/texts/common.js)
- [cypress-tests/cypress/constants/texts/dashboard.js](cypress-tests/cypress/constants/texts/dashboard.js)
- [cypress-tests/cypress/constants/texts/dataSource.js](cypress-tests/cypress/constants/texts/dataSource.js)
- [cypress-tests/cypress/constants/texts/database.js](cypress-tests/cypress/constants/texts/database.js)
- [cypress-tests/cypress/constants/texts/datePicker.js](cypress-tests/cypress/constants/texts/datePicker.js)
- [cypress-tests/cypress/constants/texts/dynamodb.js](cypress-tests/cypress/constants/texts/dynamodb.js)
- [cypress-tests/cypress/constants/texts/exportImport.js](cypress-tests/cypress/constants/texts/exportImport.js)
- [cypress-tests/cypress/constants/texts/firestore.js](cypress-tests/cypress/constants/texts/firestore.js)
- [cypress-tests/cypress/constants/texts/graphQL.js](cypress-tests/cypress/constants/texts/graphQL.js)
- [cypress-tests/cypress/constants/texts/harperDb.js](cypress-tests/cypress/constants/texts/harperDb.js)
- [cypress-tests/cypress/constants/texts/license.js](cypress-tests/cypress/constants/texts/license.js)
- [cypress-tests/cypress/constants/texts/manageGroups.js](cypress-tests/cypress/constants/texts/manageGroups.js)
- [cypress-tests/cypress/constants/texts/manageSSO.js](cypress-tests/cypress/constants/texts/manageSSO.js)
- [cypress-tests/cypress/constants/texts/manageUsers.js](cypress-tests/cypress/constants/texts/manageUsers.js)
- [cypress-tests/cypress/constants/texts/marketplace/restAPI.js](cypress-tests/cypress/constants/texts/marketplace/restAPI.js)
- [cypress-tests/cypress/constants/texts/minio.js](cypress-tests/cypress/constants/texts/minio.js)
- [cypress-tests/cypress/constants/texts/multipage.js](cypress-tests/cypress/constants/texts/multipage.js)
- [cypress-tests/cypress/constants/texts/multiselect.js](cypress-tests/cypress/constants/texts/multiselect.js)
- [cypress-tests/cypress/constants/texts/onboarding.js](cypress-tests/cypress/constants/texts/onboarding.js)
- [cypress-tests/cypress/constants/texts/postgreSql.js](cypress-tests/cypress/constants/texts/postgreSql.js)
- [cypress-tests/cypress/constants/texts/profile.js](cypress-tests/cypress/constants/texts/profile.js)
- [cypress-tests/cypress/constants/texts/redis.js](cypress-tests/cypress/constants/texts/redis.js)
- [cypress-tests/cypress/constants/texts/restAPI.js](cypress-tests/cypress/constants/texts/restAPI.js)
- [cypress-tests/cypress/constants/texts/superAdminText.js](cypress-tests/cypress/constants/texts/superAdminText.js)
- [cypress-tests/cypress/constants/texts/table.js](cypress-tests/cypress/constants/texts/table.js)
- [cypress-tests/cypress/constants/texts/twilio.js](cypress-tests/cypress/constants/texts/twilio.js)
- [cypress-tests/cypress/constants/texts/version.js](cypress-tests/cypress/constants/texts/version.js)
- [cypress-tests/cypress/constants/texts/workspaceConstants.js](cypress-tests/cypress/constants/texts/workspaceConstants.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/bigqueryHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/bigqueryHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/clickhouseHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/clickhouseHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/elasticsearchHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/elasticsearchHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mariadbHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mariadbHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mongodbHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mongodbHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mssqlHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mssqlHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mysqlHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/mysqlHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/postgresHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/postgresHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/redisHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/redisHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/restAPIHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/marketplace/commonTestcases/datasources/restAPIHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/ceTestcases/dataSources/dataSourcePermissions.cy.skip.js](cypress-tests/cypress/e2e/happyPath/platform/ceTestcases/dataSources/dataSourcePermissions.cy.skip.js)
- [cypress-tests/cypress/e2e/happyPath/platform/ceTestcases/workspace/manageSSO.cy.js](cypress-tests/cypress/e2e/happyPath/platform/ceTestcases/workspace/manageSSO.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/appCreate.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/appCreate.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/inspectorOperations/globalsNodeHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/inspectorOperations/globalsNodeHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/privateAndpublicApps.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/apps/privateAndpublicApps.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/Login.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/Login.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/Signup.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/Signup.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/UserInviteFlow.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/UserInviteFlow.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/bulkUsersUpload.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/bulkUsersUpload.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/resetPassword.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/resetPassword.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/userInviteFlowEdgeCases.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/userManagment/userInviteFlowEdgeCases.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/basicPermissions.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/basicPermissions.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupPermissions.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupPermissions.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupUI.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupUI.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/permissions.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/permissions.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/userRoleUI.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/userRoleUI.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/dashboard.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/dashboard.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/homePageDashboard.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/homePageDashboard.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/profile.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/profile.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/workspace.cy.js](cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/workspaceUiTestcases/workspace.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncAppEditorPush.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncAppEditorPush.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncCommitContent.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncCommitContent.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncFunctionality.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncFunctionality.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncModuleMerge.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncModuleMerge.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncUIConfiguration.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncUIConfiguration.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncVersionTagging.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/gitSync/gitSyncVersionTagging.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/appWorkflowLimits.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/appWorkflowLimits.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/basicPlanLicensingHappyPath.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/basicPlanLicensingHappyPath.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/userLimits.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/basicPlanTestcases/userLimits.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/paidPlanTestcases/workspaceLimit.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/licensing/paidPlanTestcases/workspaceLimit.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/multi-env/multiEnvironment.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/multi-env/multiEnvironment.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/settings/instanceLogin.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/settings/instanceLogin.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/settings/instanceLoginUI.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/settings/instanceLoginUI.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/googleSso.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/googleSso.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/ldapOnboarding.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/ldapOnboarding.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/oidc.okta.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/oidc.okta.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/openId.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/sso/openId.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/allUsersPageFunctionality.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/allUsersPageFunctionality.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/allUsersPageUI.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/allUsersPageUI.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/superAdminPrivilages.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allUsers/superAdminPrivilages.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allWorkspace/allWorkspaceUI.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/allWorkspace/allWorkspaceUI.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/smtp/smtpUi.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/smtp/smtpUi.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/whiteLabelling/superAdminWhitelabel.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/superAdmin/whiteLabelling/superAdminWhitelabel.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/userMetadata/userMetadata.cy.js](cypress-tests/cypress/e2e/happyPath/platform/eeTestcases/userMetadata/userMetadata.cy.js)
- [cypress-tests/cypress/e2e/happyPath/platform/firstUser/firstUserOnboarding.cy.js](cypress-tests/cypress/e2e/happyPath/platform/firstUser/firstUserOnboarding.cy.js)
- [cypress-tests/cypress/fixtures/Image/tooljet.png](cypress-tests/cypress/fixtures/Image/tooljet.png)
- [cypress-tests/cypress/fixtures/fake.js](cypress-tests/cypress/fixtures/fake.js)
- [cypress-tests/cypress/fixtures/inspectorItems.json](cypress-tests/cypress/fixtures/inspectorItems.json)
- [cypress-tests/cypress/fixtures/license/currentLimits.json](cypress-tests/cypress/fixtures/license/currentLimits.json)
- [cypress-tests/cypress/fixtures/license/license.json](cypress-tests/cypress/fixtures/license/license.json)
- [cypress-tests/cypress/support/e2e.js](cypress-tests/cypress/support/e2e.js)
- [cypress-tests/cypress/support/utils/apps.js](cypress-tests/cypress/support/utils/apps.js)
- [cypress-tests/cypress/support/utils/basicComponents.js](cypress-tests/cypress/support/utils/basicComponents.js)
- [cypress-tests/cypress/support/utils/common.js](cypress-tests/cypress/support/utils/common.js)
- [cypress-tests/cypress/support/utils/commonWidget.js](cypress-tests/cypress/support/utils/commonWidget.js)
- [cypress-tests/cypress/support/utils/dashboard.js](cypress-tests/cypress/support/utils/dashboard.js)
- [cypress-tests/cypress/support/utils/dataSource.js](cypress-tests/cypress/support/utils/dataSource.js)
- [cypress-tests/cypress/support/utils/database.js](cypress-tests/cypress/support/utils/database.js)
- [cypress-tests/cypress/support/utils/editor/codehinter.js](cypress-tests/cypress/support/utils/editor/codehinter.js)
- [cypress-tests/cypress/support/utils/editor/textInput.js](cypress-tests/cypress/support/utils/editor/textInput.js)
- [cypress-tests/cypress/support/utils/events.js](cypress-tests/cypress/support/utils/events.js)
- [cypress-tests/cypress/support/utils/exportImport.js](cypress-tests/cypress/support/utils/exportImport.js)
- [cypress-tests/cypress/support/utils/inspector.js](cypress-tests/cypress/support/utils/inspector.js)
- [cypress-tests/cypress/support/utils/license.js](cypress-tests/cypress/support/utils/license.js)
- [cypress-tests/cypress/support/utils/manageGroups.js](cypress-tests/cypress/support/utils/manageGroups.js)
- [cypress-tests/cypress/support/utils/manageSSO.js](cypress-tests/cypress/support/utils/manageSSO.js)
- [cypress-tests/cypress/support/utils/manageUsers.js](cypress-tests/cypress/support/utils/manageUsers.js)
- [cypress-tests/cypress/support/utils/marketplace/dataSource/dataSourceFormFillHelpers.js](cypress-tests/cypress/support/utils/marketplace/dataSource/dataSourceFormFillHelpers.js)
- [cypress-tests/cypress/support/utils/marketplace/dataSource/dataSourceFormUIHelpers.js](cypress-tests/cypress/support/utils/marketplace/dataSource/dataSourceFormUIHelpers.js)
- [cypress-tests/cypress/support/utils/multipage.js](cypress-tests/cypress/support/utils/multipage.js)
- [cypress-tests/cypress/support/utils/onboarding.js](cypress-tests/cypress/support/utils/onboarding.js)
- [cypress-tests/cypress/support/utils/platform/allUsers.js](cypress-tests/cypress/support/utils/platform/allUsers.js)
- [cypress-tests/cypress/support/utils/platform/allWorkspace.js](cypress-tests/cypress/support/utils/platform/allWorkspace.js)
- [cypress-tests/cypress/support/utils/platform/apiUtils/commonApi.js](cypress-tests/cypress/support/utils/platform/apiUtils/commonApi.js)
- [cypress-tests/cypress/support/utils/platform/customGroups.js](cypress-tests/cypress/support/utils/platform/customGroups.js)
- [cypress-tests/cypress/support/utils/platform/eeCommon.js](cypress-tests/cypress/support/utils/platform/eeCommon.js)
- [cypress-tests/cypress/support/utils/platform/groupsUI.js](cypress-tests/cypress/support/utils/platform/groupsUI.js)
- [cypress-tests/cypress/support/utils/platform/multiEnv.js](cypress-tests/cypress/support/utils/platform/multiEnv.js)
- [cypress-tests/cypress/support/utils/platform/smtp.js](cypress-tests/cypress/support/utils/platform/smtp.js)
- [cypress-tests/cypress/support/utils/postgreSql.js](cypress-tests/cypress/support/utils/postgreSql.js)
- [cypress-tests/cypress/support/utils/profile.js](cypress-tests/cypress/support/utils/profile.js)
- [cypress-tests/cypress/support/utils/queries.js](cypress-tests/cypress/support/utils/queries.js)
- [cypress-tests/cypress/support/utils/queryPanel/queryEditor.js](cypress-tests/cypress/support/utils/queryPanel/queryEditor.js)
- [cypress-tests/cypress/support/utils/table.js](cypress-tests/cypress/support/utils/table.js)
- [cypress-tests/cypress/support/utils/uiPermissions.js](cypress-tests/cypress/support/utils/uiPermissions.js)
- [cypress-tests/cypress/support/utils/userPermissions.js](cypress-tests/cypress/support/utils/userPermissions.js)
- [cypress-tests/cypress/support/utils/version.js](cypress-tests/cypress/support/utils/version.js)
- [cypress-tests/cypress/support/utils/whitelabel.js](cypress-tests/cypress/support/utils/whitelabel.js)
- [cypress-tests/cypress/support/utils/workspaceConstants.js](cypress-tests/cypress/support/utils/workspaceConstants.js)
- [cypress-tests/package-lock.json](cypress-tests/package-lock.json)
- [cypress-tests/package.json](cypress-tests/package.json)
- [cypress-tests/proxy.nginx](cypress-tests/proxy.nginx)
- [cypress-tests/subpath.nginx](cypress-tests/subpath.nginx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlKeyValueTabs.css](frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlKeyValueTabs.css)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlKeyValueTabs.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlKeyValueTabs.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlTabContent.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/Graphql/GraphqlTabContent.jsx)
- [frontend/src/AppBuilder/Viewer/TooljetBanner.jsx](frontend/src/AppBuilder/Viewer/TooljetBanner.jsx)
- [frontend/src/AppBuilder/Viewer/viewer.scss](frontend/src/AppBuilder/Viewer/viewer.scss)
- [frontend/src/TooljetDatabase/Forms/FilterForm.jsx](frontend/src/TooljetDatabase/Forms/FilterForm.jsx)
- [frontend/src/TooljetDatabase/Forms/SortForm.jsx](frontend/src/TooljetDatabase/Forms/SortForm.jsx)
- [frontend/src/_ui/Icon/solidIcons/TooljetLogoText.jsx](frontend/src/_ui/Icon/solidIcons/TooljetLogoText.jsx)
- [marketplace/plugins/ups/openapi-specs/shipping.yaml](marketplace/plugins/ups/openapi-specs/shipping.yaml)
- [plugins/packages/graphql/lib/index.ts](plugins/packages/graphql/lib/index.ts)
- [plugins/packages/graphql/lib/manifest.json](plugins/packages/graphql/lib/manifest.json)
- [plugins/packages/graphql/lib/operations.json](plugins/packages/graphql/lib/operations.json)
- [plugins/packages/graphql/lib/types.ts](plugins/packages/graphql/lib/types.ts)
- [server/data-migrations/1776600000000-SeedPushModulesBranch.ts](server/data-migrations/1776600000000-SeedPushModulesBranch.ts)
- [server/migrations/1776470400000-GenerateCoRelationIdForModules.ts](server/migrations/1776470400000-GenerateCoRelationIdForModules.ts)
- [server/src/modules/app-git/shared/datasource-branch.util.ts](server/src/modules/app-git/shared/datasource-branch.util.ts)
- [server/src/modules/external-apis/controllers/groups.controller.ts](server/src/modules/external-apis/controllers/groups.controller.ts)
- [server/src/modules/external-apis/dto/groups.dto.ts](server/src/modules/external-apis/dto/groups.dto.ts)
- [server/src/modules/git-sync/Interfaces/IService.ts](server/src/modules/git-sync/Interfaces/IService.ts)
- [server/src/modules/git-sync/controller.ts](server/src/modules/git-sync/controller.ts)
- [server/src/modules/git-sync/providers/dto/provider-config.dto.ts](server/src/modules/git-sync/providers/dto/provider-config.dto.ts)
- [server/src/modules/git-sync/providers/dto/test-provider-connection.dto.ts](server/src/modules/git-sync/providers/dto/test-provider-connection.dto.ts)
- [server/src/modules/git-sync/remote-branch-cache.service.ts](server/src/modules/git-sync/remote-branch-cache.service.ts)
- [server/src/modules/licensing/controller.ts](server/src/modules/licensing/controller.ts)

</details>



The ToolJet E2E testing infrastructure is built on Cypress to validate the entire application lifecycle, from user onboarding and workspace management to complex App Builder interactions and data source integrations. The framework is designed to handle both Community Edition (CE) and Enterprise Edition (EE) features through environment-aware commands and configuration.

## 1. Framework Architecture and Configuration

The framework is divided into three primary test suites, each with its own configuration to target specific areas of the platform:
*   **Platform (CE/EE):** Focuses on core workspace management, authentication, and multi-environment features. Configured via `cypress-ee-platform.config.js` [cypress-tests/cypress-ee-platform.config.js:1-62]() and `cypress-platform.config.js` [cypress-tests/cypress-platform.config.js:1-50]().
*   **AppBuilder:** Validates widget behavior, canvas interactions, and state management.
*   **Marketplace:** Dedicated to testing data source plugins and query execution, using `cypress-marketplace.config.js` [cypress-tests/cypress-marketplace.config.js:1-49]().

The core configuration is defined in `cypress.config.js`, setting global timeouts (e.g., `defaultCommandTimeout: 30000`) and environment settings [cypress-tests/cypress.config.js:1-50]().

### Data Flow and Execution
The framework utilizes a combination of UI-driven interactions and direct API orchestration to maintain test speed and reliability. It leverages custom tasks for database connectivity and browser configuration [cypress-tests/cypress/config/tasks.js:1-20]().

Title: Cypress Execution Orchestration
```mermaid
graph TD
    subgraph "Cypress Test Runner"
        A["Spec Files (*.cy.js)"] --> B["Custom Commands"]
        B --> C["API Orchestration"]
        B --> D["UI Interactions"]
    end

    subgraph "Backend Services"
        C --> E["ToolJet Server (NestJS)"]
        D --> F["React Frontend"]
        G["Direct DB Tasks"] --> H["PostgreSQL (App DB)"]
    end

    subgraph "External Integrations"
        E --> I["MailHog (SMTP)"]
    end

    B -- "Direct Query" --> G
```
Sources: [cypress-tests/cypress.config.js:14-20](), [cypress-tests/cypress/commands/apiCommands.js:3-47](), [cypress-tests/cypress/commands/commands.js:1-18](), [cypress-tests/cypress/config/tasks.js:1-20]()

---

## 2. Core Custom Commands

The framework extends Cypress via custom commands to encapsulate repetitive ToolJet-specific logic.

### Authentication and Session Management
*   `appUILogin`: Handles the standard login flow via the UI, waiting for `loginPasswordInput` [cypress-tests/cypress/commands/commands.js:18-34]().
*   `apiLogin`: Performs a background POST request to `${Cypress.env("server_host")}/api/authenticate/${workspaceId}` to establish a session without UI overhead [cypress-tests/cypress/commands/platform/platformApiCommands.js:8-36]().
*   `apiLogout`: Clears sessions via `/api/session/logout` using auth headers [cypress-tests/cypress/commands/platform/platformApiCommands.js:38-51]().

### App Builder Orchestration
*   `dragAndDropWidget`: A complex command that ensures the components panel is open via `ensureComponentsPanelOpen`, searches for a widget, and uses `realDrag` to place it on the canvas [cypress-tests/cypress/commands/commands.js:91-170](). It includes self-healing logic (`confirmDropOrRetry`) to retry drops if the CDP (Chrome DevTools Protocol) intercept fails [cypress-tests/cypress/commands/commands.js:172-180]().
*   `waitForAutoSave`: Monitors the `commonSelectors.autoSave` indicator to ensure state persistence before proceeding [cypress-tests/cypress/commands/commands.js:66-72]().
*   `forceClickOnCanvas`: Targets `commonSelectors.canvas` to deselect widgets or close popovers [cypress-tests/cypress/commands/commands.js:45-47]().

### API-Based Resource Creation
To speed up test setup, resources are created via API:
*   `apiCreateApp`: Creates a new application entity and stores `appId` in the Cypress environment [cypress-tests/cypress/commands/apiCommands.js:3-47]().
*   `apiAddComponentToApp`: Directly injects component definitions into an app version via PATCH requests [cypress-tests/cypress/commands/apiCommands.js:194-220]().
*   `apiAddQueryToApp`: Configures data queries for specific data sources by fetching `editingVersionId` and posting to `/api/data-queries` [cypress-tests/cypress/commands/apiCommands.js:129-192]().

Sources: [cypress-tests/cypress/commands/commands.js:18-170](), [cypress-tests/cypress/commands/apiCommands.js:3-220](), [cypress-tests/cypress/commands/platform/platformApiCommands.js:8-51]()

---

## 3. Selector and Text Constants

The framework strictly separates selectors and static text from test logic.

### Selectors
Selectors are centralized in `cypress-tests/cypress/constants/selectors/`.
*   `commonSelectors`: Global UI elements like `canvas`, `toastMessage`, and `dashboardAppCreateButton` [cypress-tests/cypress/constants/selectors/common.js:5-139]().
*   `cyParamName`: A utility function that converts strings to kebab-case to match `data-cy` attributes [cypress-tests/cypress/constants/selectors/common.js:1-3]().

### Text Constants
Static strings for assertions are in `cypress-tests/cypress/constants/texts/`.
*   `commonText`: Includes toast messages like `folderCreatedToast` and UI labels like `signInHeader` [cypress-tests/cypress/constants/texts/common.js:12-141]().

Sources: [cypress-tests/cypress/constants/selectors/common.js:1-139](), [cypress-tests/cypress/constants/texts/common.js:1-141]()

---

## 4. Advanced Utilities

### Direct Database Execution
The `dbConnection` task executes raw SQL against the ToolJet database [cypress-tests/cypress/support/utils/onboarding.js:123-146](). It is used to update SSO configurations [cypress-tests/cypress/support/utils/manageSSO.js:106-109]() or fetch application IDs [cypress-tests/cypress/support/utils/dataSource.js:194-198]().

### MailHog Integration
Integrates with `cypress-mailhog` [cypress-tests/cypress/commands/commands.js:1](). Utilities like `inviteUserToWorkspace` facilitate fetching invite links from emails [cypress-tests/cypress/support/utils/manageUsers.js:164-166]().

### Platform Administration
*   **SSO Management:** `verifyLoginSettings` automates configuration of Google and OIDC settings, including domain restrictions and "Auto-SSO" toggles [cypress-tests/cypress/support/utils/manageSSO.js:13-168]().
*   **Granular Permissions:** `configureAppGranularPermissions` handles assigning resource-level access (Build, Edit, Hide) to specific groups [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js:121-156]().

Title: Code Entity Mapping - Permissions and SSO
```mermaid
graph LR
    subgraph "UI Logic Space"
        A["manageUsers.js"] -- "invites" --> B["onboarding.js"]
        C["manageSSO.js"] -- "configures" --> D["ssoSelector"]
    end

    subgraph "API & DB Space"
        B -- "SQL Query" --> E["dbConnection Task"]
        F["platformApiCommands.js"] -- "POST /api/organizations" --> G["apiCreateWorkspace"]
        H["apiCommands.js"] -- "POST /api/apps" --> I["apiCreateApp"]
    end

    A --> F
    B --> I
```
Sources: [cypress-tests/cypress/support/utils/manageSSO.js:106-110](), [cypress-tests/cypress/support/utils/onboarding.js:123-146](), [cypress-tests/cypress/commands/platform/platformApiCommands.js:67-92](), [cypress-tests/cypress/commands/apiCommands.js:3-47]()

---

## 5. Multi-Environment (EE) Testing

The framework supports ToolJet's Multi-Environment feature:
*   `apiPromoteAppVersion`: Promotes versions between environments (e.g., Staging) [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js:74-77]().
*   `apiReleaseApp`: Finalizes an app release [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js:78]().

Sources: [cypress-tests/cypress/e2e/happyPath/platform/commonTestcases/workspace/groups/customGroupGranularAccess.cy.js:31-85](), [cypress-tests/cypress/support/utils/platform/multiEnv.js:1-10]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-slack-payload.js](.github/scripts/build-slack-payload.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cloud-frontend-gcp.yml](.github/workflows/cloud-frontend-gcp.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/cypress-appbuilder.yml](.github/workflows/cypress-appbuilder.yml)
- [.github/workflows/cypress-marketplace.yml](.github/workflows/cypress-marketplace.yml)
- [.github/workflows/cypress-platform.yml](.github/workflows/cypress-platform.yml)
- [.github/workflows/deploy-to-stage.yml](.github/workflows/deploy-to-stage.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/docs-pr-app.yml](.github/workflows/docs-pr-app.yml)
- [.github/workflows/maketplace-plugins-deploy.yml](.github/workflows/maketplace-plugins-deploy.yml)
- [.github/workflows/manual-docker-build.yml](.github/workflows/manual-docker-build.yml)
- [.github/workflows/marketplace-plugins-deploy-production.yml](.github/workflows/marketplace-plugins-deploy-production.yml)
- [.github/workflows/merging-pr.yml](.github/workflows/merging-pr.yml)
- [.github/workflows/packer-build.yml](.github/workflows/packer-build.yml)
- [.github/workflows/release-automation.yml](.github/workflows/release-automation.yml)
- [.github/workflows/render-preview-deploy-v2.yml](.github/workflows/render-preview-deploy-v2.yml)
- [.github/workflows/render-suspend-labeler.yml](.github/workflows/render-suspend-labeler.yml)
- [.github/workflows/stale-docs-pr-render-deploys.yml](.github/workflows/stale-docs-pr-render-deploys.yml)
- [.github/workflows/update-test-system.yml](.github/workflows/update-test-system.yml)
- [.github/workflows/vulnerability-ci.yml](.github/workflows/vulnerability-ci.yml)
- [cypress-tests/.suite-fix/STATUS.md](cypress-tests/.suite-fix/STATUS.md)
- [cypress-tests/cy-ci-run.js](cypress-tests/cy-ci-run.js)
- [cypress-tests/cypress/constants/selectors/datePicker.js](cypress-tests/cypress/constants/selectors/datePicker.js)
- [cypress-tests/cypress/plugins/index.js](cypress-tests/cypress/plugins/index.js)
- [deploy/ec2/ee/.env](deploy/ec2/ee/.env)
- [deploy/ec2/ee/nest.service](deploy/ec2/ee/nest.service)
- [deploy/ec2/ee/setup_app](deploy/ec2/ee/setup_app)
- [deploy/ec2/ee/setup_machine.sh](deploy/ec2/ee/setup_machine.sh)
- [deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl](deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl)
- [deploy/ec2/ee/variables.pkr.hcl](deploy/ec2/ee/variables.pkr.hcl)
- [docker/LTS/cloud/cloud-entrypoint.sh](docker/LTS/cloud/cloud-entrypoint.sh)
- [docker/postgrest.render.Dockerfile](docker/postgrest.render.Dockerfile)
- [docs/build-latest-version.sh](docs/build-latest-version.sh)
- [docs/docs/widgets/file-picker.md](docs/docs/widgets/file-picker.md)
- [docs/static/img/datasource-reference/bigquery/bq-delete.png](docs/static/img/datasource-reference/bigquery/bq-delete.png)
- [docs/static/img/datasource-reference/bigquery/bq-insert.png](docs/static/img/datasource-reference/bigquery/bq-insert.png)
- [docs/static/img/datasource-reference/bigquery/bq-update.png](docs/static/img/datasource-reference/bigquery/bq-update.png)
- [docs/static/img/datasource-reference/bigquery/bq-view.png](docs/static/img/datasource-reference/bigquery/bq-view.png)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/file-picker.md](docs/versioned_docs/version-2.50.0-LTS/widgets/file-picker.md)
- [docs/versions.json](docs/versions.json)
- [frontend/assets/images/tj-logo.svg](frontend/assets/images/tj-logo.svg)
- [frontend/src/AppBuilder/_stores/slices/whiteLabellingSlice.js](frontend/src/AppBuilder/_stores/slices/whiteLabellingSlice.js)
- [marketplace/package.json](marketplace/package.json)
- [marketplace/scripts/upload-to-s3.js](marketplace/scripts/upload-to-s3.js)
- [marketplace/scripts/upload-to-s3.sh](marketplace/scripts/upload-to-s3.sh)
- [plugins/packages/airtable/lib/manifest.json](plugins/packages/airtable/lib/manifest.json)
- [plugins/packages/bigquery/lib/index.ts](plugins/packages/bigquery/lib/index.ts)
- [plugins/packages/bigquery/lib/manifest.json](plugins/packages/bigquery/lib/manifest.json)
- [plugins/packages/bigquery/lib/operations.json](plugins/packages/bigquery/lib/operations.json)
- [plugins/packages/bigquery/lib/types.ts](plugins/packages/bigquery/lib/types.ts)
- [server/src/modules/data-queries/dto/index.ts](server/src/modules/data-queries/dto/index.ts)

</details>



This page documents the CI/CD pipeline and automation workflows for the ToolJet repository. The workflows handle everything from automated end-to-end testing with Cypress to multi-platform Docker builds, AWS AMI generation, and automated security patching.

## Workflow Orchestration Architecture

The ToolJet CI/CD system is designed around event-driven triggers, primarily utilizing GitHub labels to control expensive or long-running operations like Cypress tests or Render deployments.

### Data Flow and Dependency Graph

The following diagram illustrates the relationship between GitHub events, the orchestration workflows, and the resulting infrastructure artifacts.

**Workflow Trigger and Artifact Relationship**
```mermaid
graph TD
    PR["Pull Request Event"] -- "Labels (run-cypress, etc.)" --> CY["Cypress Orchestrators"]
    PR -- "Label (create-ce-review-app)" --> RENDER["Render Preview Deploy"]
    RELEASE["Release Event (Published)"] --> DOCKER_REL["Docker Release Build"]
    RELEASE --> PACKER["Packer AMI Build"]
    SCHEDULE["Schedule (Cron)"] --> VULN["Vulnerability CI"]

    subgraph "Testing Suite"
        CY --> CY_PLAT["cypress-platform.yml"]
        CY --> CY_MARKET["cypress-marketplace.yml"]
        CY --> CY_APP["cypress-appbuilder.yml"]
    end

    subgraph "Infrastructure Artifacts"
        DOCKER_REL --> DH_CE["DockerHub: tooljet-ce"]
        DOCKER_REL --> DH_EE["tooljet-ee / tooljet"]
        PACKER --> AMI["AWS EC2 AMI"]
        RENDER --> R_WS["Render Web Service"]
    end
    
    VULN -- "Auto-fix" --> PR
```
Sources: [.github/workflows/cypress-platform.yml:5-28](), [.github/workflows/render-preview-deploy-v2.yml:3-26](), [.github/workflows/packer-build.yml:3-20](), [.github/workflows/vulnerability-ci.yml:3-14]()

---

## Cypress Test Orchestration

ToolJet splits its end-to-end testing into three distinct workflows to allow for parallel execution and specialized environment configurations.

### 1. Platform Tests
The `cypress-platform.yml` workflow handles core platform features for both Community Edition (CE) and Enterprise Edition (EE). It dynamically determines the edition based on PR labels such as `run-cypress-platform-ce` or `run-cypress-platform-ee` [[.github/workflows/cypress-platform.yml:24-42]]().

*   **Implementation:** It uses a matrix strategy to run different editions and labels (e.g., `gitsync` for Git synchronization features) [[.github/workflows/cypress-platform.yml:30-45]]().
*   **Data Flow:**
    1.  Cleans disk space on the runner by removing unnecessary packages like `.NET`, `PHP`, and `Android` SDKs [[.github/workflows/cypress-platform.yml:52-73]]().
    2.  Builds a specific Docker image for the PR branch using `docker/ce-production.Dockerfile` for CE or `cypress-tests/cypress-lts.Dockerfile` for EE [[.github/workflows/cypress-platform.yml:92-123]]().
    3.  Injects a comprehensive set of environment variables (e.g., `LOCKBOX_MASTER_KEY`, `PGRST_JWT_SECRET`) into a `.env` file [[.github/workflows/cypress-platform.yml:131-168]]().

### 2. Marketplace and AppBuilder Tests
The `cypress-marketplace.yml` and `cypress-appbuilder.yml` workflows focus on the plugin ecosystem and the visual editor respectively.
*   **VPN Integration:** These workflows utilize `adishM98/auth-vpn@v2.3.0` to connect to private infrastructure required for specific integration tests [[.github/workflows/cypress-marketplace.yml:72-78]](), [[.github/workflows/cypress-appbuilder.yml:72-78]]().
*   **Docker Strategy:** Images are built using `cypress-tests/cypress-lts.Dockerfile` which includes the necessary test runners and dependencies [[.github/workflows/cypress-appbuilder.yml:102]]().

Sources: [.github/workflows/cypress-platform.yml:1-168](), [.github/workflows/cypress-marketplace.yml:1-108](), [.github/workflows/cypress-appbuilder.yml:1-117]()

---

## Docker Image Build and Release

ToolJet maintains multiple Docker distribution channels. The `docker-release.yml` workflow is the primary engine for production images triggered on release publication [[.github/workflows/docker-release.yml:4-5]]().

| Image Type | Dockerfile Used | Tags |
| :--- | :--- | :--- |
| **CE Production** | `docker/ce-production.Dockerfile` | `tooljet/tooljet-ce:<tag>`, `ce-latest` [[.github/workflows/docker-release.yml:52-54]]() |
| **EE Pre-release** | `docker/pre-release/ee/ee-production.Dockerfile` | `tooljet/tooljet-ee:<tag>`, `ee-latest`, `tooljet:<tag>` [[.github/workflows/docker-release.yml:132-134]]() |
| **EE LTS** | `docker/LTS/ee/ee-production.Dockerfile` | `tooljet/tooljet-ee:<tag>`, `ee-lts-latest` [[.github/workflows/docker-release.yml:148-150]]() |

**Build Execution Logic:**
The workflow uses `docker/setup-buildx-action` to create a multi-platform builder (`mybuilder`) supporting `linux/amd64` [[.github/workflows/docker-release.yml:27-33]](). It differentiates between LTS and standard releases by checking the tag name for the `-lts` suffix [[.github/workflows/docker-release.yml:15-24]]().

Sources: [.github/workflows/docker-release.yml:1-165]()

---

## Packer-based EC2 AMI Builds

For Enterprise customers requiring Amazon Machine Images (AMI), the `packer-build.yml` workflow automates the creation of hardened Ubuntu-based images.

### AMI Build Pipeline
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant PK as Packer
    participant AWS as AWS EC2
    participant S as Slack

    GHA->>GHA: Check version eligibility (patch % 10 == 0)
    GHA->>PK: Init & Validate (deploy/ec2/ee/)
    GHA->>GHA: Inject CUSTOM_GITHUB_TOKEN into setup_machine.sh
    PK->>AWS: Spin up temporary Instance
    PK->>AWS: Run setup_machine.sh (Install Node, PG, Redis, OpenResty)
    AWS->>PK: Create Snapshot & AMI
    PK->>AWS: Terminate temporary Instance
    GHA->>S: Notify success with AMI Name (tooljet_VERSION.ubuntu_jammy)
```

**Key Implementation Details:**
*   **Eligibility:** AMIs are built automatically on releases where the patch version is a multiple of 10 [[.github/workflows/packer-build.yml:38-45]]().
*   **Machine Setup:** The `deploy/ec2/ee/setup_machine.sh` script performs a full system configuration, including installing `nvm` (Node 22.15.1), `PostgreSQL` client, `Redis`, and `OpenResty` [[deploy/ec2/ee/setup_machine.sh:75-90]]().
*   **Security Patching:** The script includes explicit mitigations for `CVE-2025-15467` by forcing updates to `openssl` and `libssl3` [[deploy/ec2/ee/setup_machine.sh:63-68]]().

Sources: [.github/workflows/packer-build.yml:1-138](), [deploy/ec2/ee/setup_machine.sh:1-165]()

---

## Vulnerability Scanning and Auto-Fixing

The `vulnerability-ci.yml` workflow runs on a weekly schedule (`30 5 * * 1`) to ensure the frontend dependency tree remains secure [[.github/workflows/vulnerability-ci.yml:13-14]]().

**Operation Lifecycle:**
1.  **Audit:** Runs `npm audit --json` in the `frontend` directory [[.github/workflows/vulnerability-ci.yml:36]]().
2.  **Fix:** Executes `npm audit fix` to automatically resolve patchable issues [[.github/workflows/vulnerability-ci.yml:57]]().
3.  **Reporting:** Parses the JSON output using `jq` to extract critical, high, and moderate counts [[.github/workflows/vulnerability-ci.yml:42-49]]().
4.  **PR Creation:** If changes are detected in `frontend/package-lock.json`, it uses `peter-evans/create-pull-request` to submit a security update PR [[.github/workflows/vulnerability-ci.yml:91-129]]().
5.  **Notification:** Sends a Slack message with a color-coded status based on the remaining vulnerability severity [[.github/workflows/vulnerability-ci.yml:140-155]]().

Sources: [.github/workflows/vulnerability-ci.yml:1-155]()

---

## Render Preview Deployments

ToolJet uses Render to provide ephemeral "Review Apps" for pull requests.

*   **Trigger:** Activated by labels such as `create-ce-review-app` or `create-preview-docs-app` [[.github/workflows/render-preview-deploy-v2.yml:25-26]](), [[.github/workflows/docs-pr-app.yml:16]]().
*   **Service Creation:** The workflow communicates with the Render API to create a `web_service` (for apps) or `static_site` (for docs) [[.github/workflows/render-preview-deploy-v2.yml:91-148]](), [[.github/workflows/docs-pr-app.yml:32-66]]().
*   **Environment Injection:** It configures the Render instance with a full suite of ToolJet variables, including `PGRST_DB_URI` for PostgREST and `TOOLJET_HOST` mapped to the Render generated URL [[.github/workflows/render-preview-deploy-v2.yml:104-128]]().
*   **Cleanup:** The `render-suspend-labeler.yml` workflow identifies stale review apps (older than 24 hours) and applies a `suspend` label to trigger teardown [[.github/workflows/render-suspend-labeler.yml:17-46]]().

Sources: [.github/workflows/render-preview-deploy-v2.yml:1-160](), [.github/workflows/render-suspend-labeler.yml:1-120](), [.github/workflows/docs-pr-app.yml:1-105]()

---

## Marketplace Plugin Deployment

The `maketplace-plugins-deploy.yml` workflow manages the lifecycle of marketplace plugins from PR to staging.

*   **Isolation:** The build job runs code from forks but only uploads a tarball containing `dist` and `manifest.json` [[.github/workflows/maketplace-plugins-deploy.yml:16-67]]().
*   **Security:** The deploy job treats the artifact as hostile data, validating paths to reject traversal attacks before promoting only known plugins to the staging bucket [[.github/workflows/maketplace-plugins-deploy.yml:93-126]]().
*   **S3 Upload:** Uses a trusted base-branch script `scripts/upload-to-s3.sh` to push built plugins to the `tooljet-plugins-stage` bucket [[.github/workflows/maketplace-plugins-deploy.yml:135-140]]().

Sources: [.github/workflows/maketplace-plugins-deploy.yml:1-190]()

---

## Test System Management

The `update-test-system.yml` workflow allows authorized users to manually update environment variables or deploy new Docker images to various test systems (e.g., `app-builder-3.16-lts`, `platform-pre-release`) [[.github/workflows/update-test-system.yml:25-37]]().

*   **Authorization:** Checks the triggering user against a list of allowed platform, marketplace, and DevOps leads stored in secrets [[.github/workflows/update-test-system.yml:45-72]]().
*   **Env Management:** Allows adding, editing, or removing variables via SSH on target hosts, while protecting critical variables like `LOCKBOX_MASTER_KEY` or `PG_PASS` [[.github/workflows/update-test-system.yml:88-163]]().

Sources: [.github/workflows/update-test-system.yml:1-176]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/data-sources/azureblob.md](docs/docs/data-sources/azureblob.md)
- [docs/docs/doc-home-page.mdx](docs/docs/doc-home-page.mdx)
- [docs/docs/getting-started/platform-overview.md](docs/docs/getting-started/platform-overview.md)
- [docs/docs/homePageData.js](docs/docs/homePageData.js)
- [docs/docs/homepage.css](docs/docs/homepage.css)
- [docs/docs/marketplace/marketplace_overview.md](docs/docs/marketplace/marketplace_overview.md)
- [docs/docs/marketplace/plugins/amazon-redshift.md](docs/docs/marketplace/plugins/amazon-redshift.md)
- [docs/docs/marketplace/plugins/github.md](docs/docs/marketplace/plugins/github.md)
- [docs/docs/marketplace/plugins/huggingface.md](docs/docs/marketplace/plugins/huggingface.md)
- [docs/docs/marketplace/plugins/openai.md](docs/docs/marketplace/plugins/openai.md)
- [docs/docs/marketplace/plugins/plivo.md](docs/docs/marketplace/plugins/plivo.md)
- [docs/docs/marketplace/plugins/prestodb.md](docs/docs/marketplace/plugins/prestodb.md)
- [docs/docs/marketplace/plugins/textract.md](docs/docs/marketplace/plugins/textract.md)
- [docs/docs/setup/upgrade-to-lts.md](docs/docs/setup/upgrade-to-lts.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/postcss.config.js](docs/postcss.config.js)
- [docs/sidebars.js](docs/sidebars.js)
- [docs/src/css/custom.css](docs/src/css/custom.css)
- [docs/src/pages/getting-started.png](docs/src/pages/getting-started.png)
- [docs/static/robots.txt](docs/static/robots.txt)
- [docs/tailwind.config.js](docs/tailwind.config.js)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/homePageData.js](docs/versioned_docs/version-2.50.0-LTS/homePageData.js)
- [docs/versioned_docs/version-2.50.0-LTS/homepage.css](docs/versioned_docs/version-2.50.0-LTS/homepage.css)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/homePageData.js](docs/versioned_docs/version-3.0.0-LTS/homePageData.js)
- [docs/versioned_docs/version-3.0.0-LTS/homepage.css](docs/versioned_docs/version-3.0.0-LTS/homepage.css)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json](docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json)
- [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json](docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json)

</details>



This page describes the documentation system used by ToolJet to create, manage, and publish its comprehensive documentation. This document covers the structure, architecture, and workflows of the documentation system to help developers understand how to contribute to or maintain the ToolJet documentation.

## Overview

ToolJet uses Docusaurus 3.x, an open-source documentation website generator, to build and manage its documentation. The documentation is written in Markdown and MDX (Markdown with JSX) formats, organized in a structured directory system, and published to [docs.tooljet.ai](https://docs.tooljet.ai).

```mermaid
graph TD
    User(["User/Reader"]) -->|"Accesses"| Website["docs.tooljet.ai"]
    Website -->|"Renders"| DocusaurusCore["Docusaurus Engine"]
    DocusaurusCore -->|"Processes"| MarkdownContent["Markdown/MDX Content"]
    DocusaurusCore -->|"Uses"| SidebarConfig["sidebars.js"]
    DocusaurusCore -->|"Applies"| Styling["Tailwind & custom.css"]
    DocusaurusCore -->|"Implements"| Versioning["docusaurus.config.js Versions"]
    
    Developer(["Documentation Developer"]) -->|"Creates/Edits"| MarkdownContent
    Developer -->|"Configures"| SidebarConfig
    Developer -->|"Manages"| Versioning
```

Sources:
- [docs/docusaurus.config.js:16-25]()
- [docs/sidebars.js:10-12]()
- [docs/package.json:16-21]()

## Documentation System Architecture

The documentation system consists of several key components that work together to create the ToolJet documentation website. It utilizes a versioned structure to support multiple releases simultaneously.

```mermaid
graph TD
    subgraph "Documentation Repository Structure (docs/)"
        DocsRoot["Root Directory"]
        DocsRoot --> ConfigFiles["Configuration Files
        docusaurus.config.js
        sidebars.js
        package.json"]
        DocsRoot --> CurrentDocs["docs/ (Beta Version)"]
        DocsRoot --> VersionedDocs["versioned_docs/
        version-3.0.0-LTS/
        version-2.50.0-LTS/"]
        DocsRoot --> VersionedSidebars["versioned_sidebars/
        version-3.0.0-LTS-sidebars.json
        version-2.50.0-LTS-sidebars.json"]
        DocsRoot --> Static["static/ (Images, Favicon)"]
        DocsRoot --> Src["src/ (CSS, Components)"]
    end
```

Sources:
- [docs/docusaurus.config.js:153-169]()
- [docs/package.json:5-15]()
- [docs/sidebars.js:1-115]()

## Documentation Content Organization

The documentation content is organized into hierarchical sections defined by the sidebar configuration. This structure helps users navigate through different documentation topics.

The main sections of the documentation include:

| Section | Description | Key Path |
| ------- | ----------- | ---- |
| Getting Started | Introduction, platform overview, and quick start guides | `getting-started/` |
| Build with AI | AI-powered application generation and assistant features | `build-with-ai/` |
| App Builder | Core documentation for the UI editor, canvas, and components | `app-builder/` |
| Deployment | Setup guides for Docker, K8s, AWS, and other providers | `setup/` |
| ToolJet Concepts | Core primitives like Queries, Data Sources, and Events | `tooljet-concepts/` |
| Marketplace | Documentation for plugins and extensions | `marketplace/` |

For more details on the specific Docusaurus setup, see [Docusaurus Configuration and Structure](#6.1).

Sources:
- [docs/sidebars.js:12-205]()
- [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json:2-205]()

## Documentation and Code Relationship

The documentation system is designed to thoroughly document all aspects of the ToolJet platform. This diagram illustrates how documentation components relate to the actual code entities they describe.

```mermaid
graph TD
    subgraph "Documentation Space"
        AppBuilderDocs["app-builder/canvas.md"]
        DataSourcesDocs["tooljet-concepts/what-are-datasources.md"]
        TJDBDocs["tooljet-db/tooljet-database.md"]
        PluginDocs["marketplace/marketplace-overview.md"]
    end
    
    subgraph "Code Entity Space"
        FrontendCanvas["Frontend Canvas Engine"]
        QueryService["Backend QueryService.ts"]
        PostgrestProxy["PostgREST Proxy Service"]
        MarketplaceController["Marketplace Controller"]
    end
    
    AppBuilderDocs -->|"Documents"| FrontendCanvas
    DataSourcesDocs -->|"Explains"| QueryService
    TJDBDocs -->|"Describes"| PostgrestProxy
    PluginDocs -->|"Covers"| MarketplaceController
```

Sources:
- [docs/sidebars.js:134-166]()
- [docs/docs/marketplace/marketplace_overview.md:6-12]()

## Versioning System

ToolJet documentation uses Docusaurus's versioning feature to maintain multiple documentation versions corresponding to different ToolJet releases. The system currently supports a Beta version (current), 3.0.0-LTS, and 2.50.0-LTS.

| Version Label | Path | Configuration Status |
| ------------- | ---- | -------------------- |
| 3.1.0-Beta 🚧 | `/beta` | `current` |
| 3.0.0-LTS | `/` (default) | `lastVersion` |
| 2.50.0-LTS | `/2.50.0-LTS` | `versioned` |

Sources:
- [docs/docusaurus.config.js:153-169]()
- [docs/versioned_docs/version-2.50.0-LTS/homePageData.js:1-30]()

## Content Creation and Formatting

### MDX and Custom Components
The documentation leverages MDX to include interactive React components within Markdown. The home page, for example, uses components like `IconCard` and `SmallCard` defined in the home page MDX to provide a modern landing experience.

```javascript
export const IconCard = ({ icon: Icon, title, content, color, href }) => (
    <Card href={href} className="...">
        {/* Component logic */}
    </Card>
);
```

### Styling
Styling is managed through a combination of Infima (Docusaurus default), Tailwind CSS, and custom overrides in `custom.css`. ToolJet specifically configures primary colors like `--ifm-color-primary: #4d72fa` and integrates custom fonts like `IBM Plex Sans`.

Sources:
- [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:95-109]()
- [docs/src/css/custom.css:10-52]()
- [docs/package.json:31]()

## Contributing and Development

ToolJet documentation is open to contributions. For a detailed guide on setting up the local environment and contributing, see [Contributing Guide](#6.2).

### Local Development Setup
The `package.json` file defines scripts for managing the documentation site locally:
1. Navigate to the `docs` directory.
2. Install dependencies: `npm install`.
3. Start the server: `npm start`.
4. Build for production: `npm run build`.

Sources:
- [docs/package.json:5-15]()

## Search and Redirects

The documentation includes advanced navigation features:
- **Algolia Search**: Integrated via the `algolia` configuration in `themeConfig` using index `tooljet` and `contextualSearch: true`.
- **Redirects**: The `@docusaurus/plugin-client-redirects` plugin handles legacy URLs to ensure SEO stability and user experience, including mapping the root `/` to `/docs/`.

Sources:
- [docs/docusaurus.config.js:136-142]()
- [docs/docusaurus.config.js:192-205]()

---

# Page: Docusaurus Configuration and Structure

# Docusaurus Configuration and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/data-sources/airtable.md](docs/docs/data-sources/airtable.md)
- [docs/docs/data-sources/amazonses.md](docs/docs/data-sources/amazonses.md)
- [docs/docs/data-sources/azureblob.md](docs/docs/data-sources/azureblob.md)
- [docs/docs/data-sources/custom-js.md](docs/docs/data-sources/custom-js.md)
- [docs/docs/data-sources/dynamodb.md](docs/docs/data-sources/dynamodb.md)
- [docs/docs/data-sources/elasticsearch.md](docs/docs/data-sources/elasticsearch.md)
- [docs/docs/data-sources/firestore.md](docs/docs/data-sources/firestore.md)
- [docs/docs/data-sources/gcs.md](docs/docs/data-sources/gcs.md)
- [docs/docs/data-sources/google.sheets.md](docs/docs/data-sources/google.sheets.md)
- [docs/docs/data-sources/graphql.md](docs/docs/data-sources/graphql.md)
- [docs/docs/data-sources/mongodb.md](docs/docs/data-sources/mongodb.md)
- [docs/docs/data-sources/mssql.md](docs/docs/data-sources/mssql.md)
- [docs/docs/data-sources/mysql.md](docs/docs/data-sources/mysql.md)
- [docs/docs/data-sources/postgresql.md](docs/docs/data-sources/postgresql.md)
- [docs/docs/data-sources/redis.md](docs/docs/data-sources/redis.md)
- [docs/docs/data-sources/s3.md](docs/docs/data-sources/s3.md)
- [docs/docs/data-sources/sendgrid.md](docs/docs/data-sources/sendgrid.md)
- [docs/docs/doc-home-page.mdx](docs/docs/doc-home-page.mdx)
- [docs/docs/getting-started/platform-overview.md](docs/docs/getting-started/platform-overview.md)
- [docs/docs/homePageData.js](docs/docs/homePageData.js)
- [docs/docs/homepage.css](docs/docs/homepage.css)
- [docs/docs/marketplace/marketplace_overview.md](docs/docs/marketplace/marketplace_overview.md)
- [docs/docs/marketplace/plugins/amazon-redshift.md](docs/docs/marketplace/plugins/amazon-redshift.md)
- [docs/docs/marketplace/plugins/github.md](docs/docs/marketplace/plugins/github.md)
- [docs/docs/marketplace/plugins/huggingface.md](docs/docs/marketplace/plugins/huggingface.md)
- [docs/docs/marketplace/plugins/openai.md](docs/docs/marketplace/plugins/openai.md)
- [docs/docs/marketplace/plugins/plivo.md](docs/docs/marketplace/plugins/plivo.md)
- [docs/docs/marketplace/plugins/prestodb.md](docs/docs/marketplace/plugins/prestodb.md)
- [docs/docs/marketplace/plugins/textract.md](docs/docs/marketplace/plugins/textract.md)
- [docs/docs/project-overview/release-notes.md](docs/docs/project-overview/release-notes.md)
- [docs/docs/setup/cloud-v3-migration.md](docs/docs/setup/cloud-v3-migration.md)
- [docs/docs/setup/env-vars.md](docs/docs/setup/env-vars.md)
- [docs/docs/setup/upgrade-to-lts.md](docs/docs/setup/upgrade-to-lts.md)
- [docs/docs/setup/upgrade-to-v3.md](docs/docs/setup/upgrade-to-v3.md)
- [docs/docs/setup/v2-migration.md](docs/docs/setup/v2-migration.md)
- [docs/docs/versions.md](docs/docs/versions.md)
- [docs/docs/widgets/bounded-box.md](docs/docs/widgets/bounded-box.md)
- [docs/docs/widgets/button-group.md](docs/docs/widgets/button-group.md)
- [docs/docs/widgets/button.md](docs/docs/widgets/button.md)
- [docs/docs/widgets/calendar.md](docs/docs/widgets/calendar.md)
- [docs/docs/widgets/checkbox.md](docs/docs/widgets/checkbox.md)
- [docs/docs/widgets/circular-progressbar.md](docs/docs/widgets/circular-progressbar.md)
- [docs/docs/widgets/code-editor.md](docs/docs/widgets/code-editor.md)
- [docs/docs/widgets/color-picker.md](docs/docs/widgets/color-picker.md)
- [docs/docs/widgets/container.md](docs/docs/widgets/container.md)
- [docs/docs/widgets/custom-component.md](docs/docs/widgets/custom-component.md)
- [docs/docs/widgets/date-range-picker.md](docs/docs/widgets/date-range-picker.md)
- [docs/docs/widgets/datepicker.md](docs/docs/widgets/datepicker.md)
- [docs/docs/widgets/dropdown.md](docs/docs/widgets/dropdown.md)
- [docs/docs/widgets/form.md](docs/docs/widgets/form.md)
- [docs/docs/widgets/html.md](docs/docs/widgets/html.md)
- [docs/docs/widgets/icon.md](docs/docs/widgets/icon.md)
- [docs/docs/widgets/iframe.md](docs/docs/widgets/iframe.md)
- [docs/docs/widgets/image.md](docs/docs/widgets/image.md)
- [docs/docs/widgets/kanban-board.md](docs/docs/widgets/kanban-board.md)
- [docs/docs/widgets/link.md](docs/docs/widgets/link.md)
- [docs/docs/widgets/listview.md](docs/docs/widgets/listview.md)
- [docs/docs/widgets/map.md](docs/docs/widgets/map.md)
- [docs/docs/widgets/modal.md](docs/docs/widgets/modal.md)
- [docs/docs/widgets/multiselect.md](docs/docs/widgets/multiselect.md)
- [docs/docs/widgets/number-input.md](docs/docs/widgets/number-input.md)
- [docs/docs/widgets/pagination.md](docs/docs/widgets/pagination.md)
- [docs/docs/widgets/password-input.md](docs/docs/widgets/password-input.md)
- [docs/docs/widgets/qr-scanner.md](docs/docs/widgets/qr-scanner.md)
- [docs/docs/widgets/radio-button.md](docs/docs/widgets/radio-button.md)
- [docs/docs/widgets/rich-text-editor.md](docs/docs/widgets/rich-text-editor.md)
- [docs/docs/widgets/star-rating.md](docs/docs/widgets/star-rating.md)
- [docs/docs/widgets/table/columns.md](docs/docs/widgets/table/columns.md)
- [docs/docs/widgets/table/properties.md](docs/docs/widgets/table/properties.md)
- [docs/docs/widgets/text-input.md](docs/docs/widgets/text-input.md)
- [docs/docs/widgets/text.md](docs/docs/widgets/text.md)
- [docs/docs/widgets/textarea.md](docs/docs/widgets/textarea.md)
- [docs/docs/widgets/toggle-switch.md](docs/docs/widgets/toggle-switch.md)
- [docs/docs/widgets/tree-select.md](docs/docs/widgets/tree-select.md)
- [docs/docusaurus.config.js](docs/docusaurus.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/postcss.config.js](docs/postcss.config.js)
- [docs/sidebars.js](docs/sidebars.js)
- [docs/src/css/custom.css](docs/src/css/custom.css)
- [docs/src/pages/getting-started.png](docs/src/pages/getting-started.png)
- [docs/static/img/datasource-reference/airtable/operations.png](docs/static/img/datasource-reference/airtable/operations.png)
- [docs/static/img/datasource-reference/amazonses/connection-v2.png](docs/static/img/datasource-reference/amazonses/connection-v2.png)
- [docs/static/img/datasource-reference/amazonses/email-service.png](docs/static/img/datasource-reference/amazonses/email-service.png)
- [docs/static/img/datasource-reference/amazonses/operations.png](docs/static/img/datasource-reference/amazonses/operations.png)
- [docs/static/img/datasource-reference/firestore/firestore-query.png](docs/static/img/datasource-reference/firestore/firestore-query.png)
- [docs/static/img/datasource-reference/mongo-db/ssl.png](docs/static/img/datasource-reference/mongo-db/ssl.png)
- [docs/static/img/datasource-reference/mssql/connect-v2.png](docs/static/img/datasource-reference/mssql/connect-v2.png)
- [docs/static/img/widgets/html/html.png](docs/static/img/widgets/html/html.png)
- [docs/static/img/widgets/html/raw.png](docs/static/img/widgets/html/raw.png)
- [docs/static/img/widgets/image/props.png](docs/static/img/widgets/image/props.png)
- [docs/static/img/widgets/number-input/event.png](docs/static/img/widgets/number-input/event.png)
- [docs/static/img/widgets/pagination/pagination.png](docs/static/img/widgets/pagination/pagination.png)
- [docs/static/robots.txt](docs/static/robots.txt)
- [docs/tailwind.config.js](docs/tailwind.config.js)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/airtable.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/airtable.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/amazonses.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/amazonses.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/azureblob.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/firestore.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/firestore.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-2.50.0-LTS/data-sources/s3.md](docs/versioned_docs/version-2.50.0-LTS/data-sources/s3.md)
- [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-2.50.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/homePageData.js](docs/versioned_docs/version-2.50.0-LTS/homePageData.js)
- [docs/versioned_docs/version-2.50.0-LTS/homepage.css](docs/versioned_docs/version-2.50.0-LTS/homepage.css)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/amazon-redshift.md)
- [docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md](docs/versioned_docs/version-2.50.0-LTS/marketplace/plugins/prestodb.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/cloud-v3-migration.md](docs/versioned_docs/version-2.50.0-LTS/setup/cloud-v3-migration.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/env-vars.md](docs/versioned_docs/version-2.50.0-LTS/setup/env-vars.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-v3.md](docs/versioned_docs/version-2.50.0-LTS/setup/upgrade-to-v3.md)
- [docs/versioned_docs/version-2.50.0-LTS/tooljet-db/tooljet-database.md](docs/versioned_docs/version-2.50.0-LTS/tooljet-db/tooljet-database.md)
- [docs/versioned_docs/version-2.50.0-LTS/versions.md](docs/versioned_docs/version-2.50.0-LTS/versions.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/bounded-box.md](docs/versioned_docs/version-2.50.0-LTS/widgets/bounded-box.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/button-group.md](docs/versioned_docs/version-2.50.0-LTS/widgets/button-group.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/checkbox.md](docs/versioned_docs/version-2.50.0-LTS/widgets/checkbox.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/circular-progressbar.md](docs/versioned_docs/version-2.50.0-LTS/widgets/circular-progressbar.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/code-editor.md](docs/versioned_docs/version-2.50.0-LTS/widgets/code-editor.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/color-picker.md](docs/versioned_docs/version-2.50.0-LTS/widgets/color-picker.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/container.md](docs/versioned_docs/version-2.50.0-LTS/widgets/container.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/date-range-picker.md](docs/versioned_docs/version-2.50.0-LTS/widgets/date-range-picker.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/datepicker.md](docs/versioned_docs/version-2.50.0-LTS/widgets/datepicker.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/dropdown.md](docs/versioned_docs/version-2.50.0-LTS/widgets/dropdown.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/form.md](docs/versioned_docs/version-2.50.0-LTS/widgets/form.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/html.md](docs/versioned_docs/version-2.50.0-LTS/widgets/html.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/icon.md](docs/versioned_docs/version-2.50.0-LTS/widgets/icon.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/image.md](docs/versioned_docs/version-2.50.0-LTS/widgets/image.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/kanban-board.md](docs/versioned_docs/version-2.50.0-LTS/widgets/kanban-board.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/link.md](docs/versioned_docs/version-2.50.0-LTS/widgets/link.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/listview.md](docs/versioned_docs/version-2.50.0-LTS/widgets/listview.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/map.md](docs/versioned_docs/version-2.50.0-LTS/widgets/map.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/number-input.md](docs/versioned_docs/version-2.50.0-LTS/widgets/number-input.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/pagination.md](docs/versioned_docs/version-2.50.0-LTS/widgets/pagination.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/qr-scanner.md](docs/versioned_docs/version-2.50.0-LTS/widgets/qr-scanner.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/star-rating.md](docs/versioned_docs/version-2.50.0-LTS/widgets/star-rating.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/table.md](docs/versioned_docs/version-2.50.0-LTS/widgets/table.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/table/columns.md](docs/versioned_docs/version-2.50.0-LTS/widgets/table/columns.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/table/properties.md](docs/versioned_docs/version-2.50.0-LTS/widgets/table/properties.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/text.md](docs/versioned_docs/version-2.50.0-LTS/widgets/text.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/textarea.md](docs/versioned_docs/version-2.50.0-LTS/widgets/textarea.md)
- [docs/versioned_docs/version-2.50.0-LTS/widgets/tree-select.md](docs/versioned_docs/version-2.50.0-LTS/widgets/tree-select.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/google.sheets.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/mongodb.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/mongodb.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/mssql.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/mssql.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/mysql.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/mysql.md)
- [docs/versioned_docs/version-3.0.0-LTS/data-sources/postgresql.md](docs/versioned_docs/version-3.0.0-LTS/data-sources/postgresql.md)
- [docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx](docs/versioned_docs/version-3.0.0-LTS/doc-home-page.mdx)
- [docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md](docs/versioned_docs/version-3.0.0-LTS/getting-started/platform-overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/homePageData.js](docs/versioned_docs/version-3.0.0-LTS/homePageData.js)
- [docs/versioned_docs/version-3.0.0-LTS/homepage.css](docs/versioned_docs/version-3.0.0-LTS/homepage.css)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/marketplace_overview.md)
- [docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md](docs/versioned_docs/version-3.0.0-LTS/marketplace/plugins/huggingface.md)
- [docs/versioned_docs/version-3.0.0-LTS/project-overview/release-notes.md](docs/versioned_docs/version-3.0.0-LTS/project-overview/release-notes.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/cloud-v3-migration.md](docs/versioned_docs/version-3.0.0-LTS/setup/cloud-v3-migration.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/env-vars.md](docs/versioned_docs/version-3.0.0-LTS/setup/env-vars.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md](docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-lts.md)
- [docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-v3.md](docs/versioned_docs/version-3.0.0-LTS/setup/upgrade-to-v3.md)
- [docs/versioned_docs/version-3.0.0-LTS/versions.md](docs/versioned_docs/version-3.0.0-LTS/versions.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/button-group.md](docs/versioned_docs/version-3.0.0-LTS/widgets/button-group.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/checkbox.md](docs/versioned_docs/version-3.0.0-LTS/widgets/checkbox.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/code-editor.md](docs/versioned_docs/version-3.0.0-LTS/widgets/code-editor.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/container.md](docs/versioned_docs/version-3.0.0-LTS/widgets/container.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/custom-component.md](docs/versioned_docs/version-3.0.0-LTS/widgets/custom-component.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/date-range-picker.md](docs/versioned_docs/version-3.0.0-LTS/widgets/date-range-picker.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/datepicker.md](docs/versioned_docs/version-3.0.0-LTS/widgets/datepicker.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/dropdown.md](docs/versioned_docs/version-3.0.0-LTS/widgets/dropdown.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/form.md](docs/versioned_docs/version-3.0.0-LTS/widgets/form.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/icon.md](docs/versioned_docs/version-3.0.0-LTS/widgets/icon.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/listview.md](docs/versioned_docs/version-3.0.0-LTS/widgets/listview.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/multiselect.md](docs/versioned_docs/version-3.0.0-LTS/widgets/multiselect.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/radio-button.md](docs/versioned_docs/version-3.0.0-LTS/widgets/radio-button.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/table/columns.md](docs/versioned_docs/version-3.0.0-LTS/widgets/table/columns.md)
- [docs/versioned_docs/version-3.0.0-LTS/widgets/table/properties.md](docs/versioned_docs/version-3.0.0-LTS/widgets/table/properties.md)
- [docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json](docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json)
- [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json](docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json)

</details>



This page details the technical configuration and implementation of the ToolJet documentation platform, built on Docusaurus 3.x. It covers the multi-version management strategy, search integration, UI component architecture, and the redirection system for legacy URLs.

## 1. Core Platform Configuration

ToolJet uses the `@docusaurus/preset-classic` to manage its documentation, blog, and themes [docs/docusaurus.config.js:144-147](). The configuration is centralized in `docs/docusaurus.config.js`. The project requires Node `18.18.2` and NPM `9.8.1` as specified in the engines configuration [docs/package.json:53-56]().

### Version Management
The platform manages multiple documentation versions simultaneously to support users on different release tracks. 
- **Current (Beta):** `3.1.0-Beta` mapped to the `/beta` path [docs/docusaurus.config.js:155-160]().
- **Latest LTS:** `3.0.0-LTS` set as the `lastVersion` [docs/docusaurus.config.js:153-153]().
- **Legacy LTS:** `2.50.0-LTS` [docs/docusaurus.config.js:161-164]().

Archived versions are handled via `versionsArchived.json`, with the last five versions mapped to `https://archived-docs.tooljet.com/docs/` [docs/docusaurus.config.js:2-11]().

### Algolia Search Integration
Search functionality is powered by Algolia DocSearch. The configuration utilizes contextual search to ensure results are relevant to the version of the documentation the user is currently viewing [docs/docusaurus.config.js:136-142](). The API key is sourced from the `ALGOLIA_API_KEY` environment variable [docs/docusaurus.config.js:138-138]().

### Docusaurus System Overview
The following diagram illustrates the relationship between the configuration files and the generated documentation structure.

**Documentation Build Flow**
```mermaid
graph TD
  subgraph "ConfigurationSpace"
    CONFIG["docusaurus.config.js"]
    SIDEBARS["sidebars.js"]
    VERSIONS_ARCH["versionsArchived.json"]
    TAILWIND["tailwind.config.js"]
  end

  subgraph "ContentSpace"
    DOCS_DIR["/docs (Current/Beta)"]
    VER_DOCS["/versioned_docs (LTS)"]
    VER_SIDEBARS["/versioned_sidebars"]
  end

  subgraph "EntityMapping"
    PRESET["@docusaurus/preset-classic"]
    REDIRECTS["@docusaurus/plugin-client-redirects"]
    ALGOLIA["algolia-search-config"]
  end

  CONFIG --> PRESET
  SIDEBARS --> PRESET
  VERSIONS_ARCH --> CONFIG
  CONFIG --> REDIRECTS
  CONFIG --> ALGOLIA
  DOCS_DIR --> PRESET
  VER_DOCS --> PRESET
```
**Sources:** [docs/docusaurus.config.js:1-26](), [docs/package.json:16-22](), [docs/sidebars.js:11-12]()

---

## 2. Sidebar and Navigation Structure

The documentation sidebar is structured into logical categories to facilitate onboarding and feature discovery.

### Primary Categories
The sidebar configuration in `docs/sidebars.js` defines the following top-level categories:
1.  **Getting Started:** Includes the Home page, Platform Overview, and Quickstart guide [docs/sidebars.js:14-22]().
2.  **ToolJet Concepts:** Fundamental building blocks like Components, Datasources, and Queries [docs/sidebars.js:24-44]().
3.  **App Builder:** Detailed references for the Layout Guide and Components Catalog [docs/sidebars.js:129-170]().
4.  **Deployment:** Comprehensive guides for Docker, Kubernetes, and Cloud providers [docs/sidebars.js:83-113]().

### Versioned Sidebars
When a version is cut, Docusaurus creates a snapshot of the sidebar in `docs/versioned_sidebars/`. For example, `version-3.0.0-LTS-sidebars.json` maintains the structure specific to that release [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json:1-10](). These versioned sidebars follow a JSON schema rather than the JavaScript export used in the main sidebar [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json:1-2]().

**Sources:** [docs/sidebars.js:11-115](), [docs/versioned_sidebars/version-3.0.0-LTS-sidebars.json:2-10](), [docs/versioned_sidebars/version-2.50.0-LTS-sidebars.json:1-10]()

---

## 3. Homepage MDX Components

The ToolJet documentation homepage uses MDX (Markdown with JSX) to render a modern, card-based interface. These components are defined within the `.mdx` files and styled using Tailwind CSS and custom CSS variables.

### Key Components
| Component | Implementation | Purpose |
| :--- | :--- | :--- |
| `IconCard` | [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:95-109]() | Large cards (280px height) with icons, titles, and descriptions. |
| `SmallCard` | [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:111-122]() | Compact cards (72px height) for quick links to specific features. |
| `Card` | [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:26-49]() | Base wrapper providing hover effects and dark mode shadow transitions. |
| `Button` | [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:69-93]() | Reusable button component with `variant` support (default, outline, etc.). |

### Styling and Tailwind Integration
The project integrates Tailwind CSS for utility-first styling [docs/package.json:31-31](). Global styles and Infima overrides (Docusaurus's default CSS framework) are managed in `docs/src/css/custom.css`. Key variables include `--ifm-color-primary` (set to `#4d72fa`) and `--doc-sidebar-width` (fixed at `300px`) [docs/src/css/custom.css:12-52]().

**Homepage Component Architecture**
```mermaid
graph LR
  subgraph "MDX_Entities"
    HP["doc-home-page.mdx"]
    HPD["homePageData.js"]
  end

  subgraph "React_Components"
    IC["IconCard"]
    SC["SmallCard"]
    C["Card"]
    BTN["Button"]
  end

  subgraph "Style_System"
    TW["Tailwind CSS"]
    CUSTOM["custom.css"]
    INFIMA["Infima Framework"]
  end

  HP --> IC
  HP --> SC
  HP --> BTN
  IC --> C
  SC --> C
  C --> TW
  TW --> CUSTOM
  CUSTOM --> INFIMA
```
**Sources:** [docs/versioned_docs/version-2.50.0-LTS/doc-home-page.mdx:26-130](), [docs/package.json:23-31](), [docs/src/css/custom.css:12-52](), [docs/versioned_docs/version-2.50.0-LTS/homePageData.js:1-6]()

---

## 4. Redirect System

To prevent broken links after restructuring the documentation, ToolJet utilizes the `@docusaurus/plugin-client-redirects` plugin [docs/package.json:18-18]().

### Redirect Configuration
Redirects are defined in `docs/docusaurus.config.js` under the `plugins` array [docs/docusaurus.config.js:192-192](). They map legacy URLs to their new locations:
- **Root Redirect:** Redirects `/` to `/docs/` [docs/docusaurus.config.js:196-198]().
- **Restructuring Redirects:** For example, mapping legacy organization constants to the new security path [docs/docusaurus.config.js:200-202]().

**Sources:** [docs/docusaurus.config.js:191-203](), [docs/package.json:18-18]()

---

## 5. Build and Development Scripts

The documentation is built and managed using a set of NPM scripts defined in `docs/package.json`.

### Build Pipeline
- `npm run start`: Launches the Docusaurus development server [docs/package.json:7-7]().
- `npm run build`: Installs dependencies and generates the static production build [docs/package.json:8-8]().
- `npm run clear`: Clears the Docusaurus cache and generated files [docs/package.json:11-11]().
- `npm run serve`: Serves the generated static site locally [docs/package.json:12-12]().

### Plugin Architecture
ToolJet extends Docusaurus with custom plugins, such as the `devServerPlugin` located in `./src/plugins/devServer/index.js` [docs/docusaurus.config.js:1-1]() and `plugin-image-zoom` for enhanced image viewing [docs/docusaurus.config.js:190-190]().

**Sources:** [docs/package.json:5-15](), [docs/docusaurus.config.js:1-189]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01_bug_report.md](.github/ISSUE_TEMPLATE/01_bug_report.md)
- [.github/ISSUE_TEMPLATE/02-feature_request.md](.github/ISSUE_TEMPLATE/02-feature_request.md)
- [.github/ISSUE_TEMPLATE/03_documentation_report.yml](.github/ISSUE_TEMPLATE/03_documentation_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/README.md](docs/README.md)
- [docs/docs/app-builder/left-sidebar.md](docs/docs/app-builder/left-sidebar.md)
- [docs/docs/contributing-guide/setup/architecture.md](docs/docs/contributing-guide/setup/architecture.md)
- [docs/docs/contributing-guide/setup/docker.md](docs/docs/contributing-guide/setup/docker.md)
- [docs/docs/contributing-guide/setup/macos.md](docs/docs/contributing-guide/setup/macos.md)
- [docs/docs/contributing-guide/setup/ubuntu.md](docs/docs/contributing-guide/setup/ubuntu.md)
- [docs/static/img/readme/banner.png](docs/static/img/readme/banner.png)
- [docs/static/img/readme/flowchart.png](docs/static/img/readme/flowchart.png)
- [docs/static/img/v2-beta/app-builder/leftsidebar/debuggertop.png](docs/static/img/v2-beta/app-builder/leftsidebar/debuggertop.png)
- [docs/static/img/v2-beta/app-builder/leftsidebar/newdebugger.gif](docs/static/img/v2-beta/app-builder/leftsidebar/newdebugger.gif)
- [docs/static/img/v2-beta/app-builder/leftsidebar/newui.png](docs/static/img/v2-beta/app-builder/leftsidebar/newui.png)
- [docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/architecture.md](docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/architecture.md)
- [docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/docker.md](docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/docker.md)
- [docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/macos.md](docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/macos.md)
- [docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/ubuntu.md](docs/versioned_docs/version-2.50.0-LTS/contributing-guide/setup/ubuntu.md)
- [docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/architecture.md](docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/architecture.md)
- [docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/macos.md](docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/macos.md)
- [docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/ubuntu.md](docs/versioned_docs/version-3.0.0-LTS/contributing-guide/setup/ubuntu.md)

</details>



This guide provides technical instructions for setting up a local development environment to contribute to ToolJet. It covers native and containerized setups, architecture overview, and the plugin development lifecycle.

## 1. System Architecture Overview

ToolJet is built using a monorepo structure with three primary layers:
*   **Frontend**: A ReactJS application responsible for the visual App Builder, rendering applications, and executing client-side events [docs/docs/contributing-guide/setup/architecture.md:18-20]().
*   **Backend**: A Node.js API (NestJS) handling authentication, query execution, and persisting application definitions to PostgreSQL [docs/docs/contributing-guide/setup/architecture.md:9-16]().
*   **Plugins**: A modular system for connecting to external data sources [README.md:33]().

### Data Flow for Query Execution
When a user triggers a query in the App Builder, the following flow occurs:
1.  The frontend dispatches the request to the server.
2.  The server identifies the required plugin logic to interact with the external source.
3.  The plugin executes the logic and returns results to the server.
4.  The server processes transformations and sends the final state back to the frontend.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Client Side (ReactJS)"
        "AppBuilder"["App Builder UI"]
        "ClientEngine"["Event Executor [docs/docs/contributing-guide/setup/architecture.md:20]"]
    end

    subgraph "Server Side (Node.js API)"
        "ServerApp"["ToolJet Server [docs/docs/contributing-guide/setup/architecture.md:9]"]
        "QueryService"["Query Execution Engine"]
        "AuthModule"["Auth & RBAC"]
    end

    subgraph "Infrastructure"
        "MainDB"["PostgreSQL [docs/docs/contributing-guide/setup/architecture.md:14]"]
        "PostgREST"["PostgREST [docs/docs/contributing-guide/setup/architecture.md:16]"]
        "EmailSvc"["SMTP/Email Service [docs/docs/contributing-guide/setup/architecture.md:15]"]
    end

    "AppBuilder" -- "REST API" --> "ServerApp"
    "ServerApp" -- "Persist Definitions" --> "MainDB"
    "ServerApp" -- "Data Operations" --> "PostgREST"
    "QueryService" -- "Connect" --> "ExternalSources"["External Databases/APIs"]
```
Sources: [docs/docs/contributing-guide/setup/architecture.md:7-20]()

---

## 2. Local Development Setup

### 2.1 Docker-Based Setup (Recommended)
Docker Compose is the easiest way to orchestrate the ToolJet services locally [docs/docs/contributing-guide/setup/docker.md:10]().

1.  **Fork & Clone**: Fork the [ToolJet repository](https://github.com/ToolJet/Tooljet) and clone it locally [docs/docs/contributing-guide/setup/docker.md:30-40]().
2.  **Environment Configuration**: Create a `.env` file from the internal example [docs/docs/contributing-guide/setup/docker.md:42-46]().
    ```bash
    cp ./deploy/docker/.env.internal.example .env
    ```
3.  **Generate Keys**: Populate secure keys using the provided script [docs/docs/contributing-guide/setup/docker.md:48-52]().
    ```bash
    chmod +x ./deploy/docker/internal.sh && ./deploy/docker/internal.sh
    ```
4.  **Build & Run**:
    ```bash
    docker compose build
    docker compose run --rm plugins npm run build:plugins
    docker compose up
    ```
    The application will be served at `http://localhost:8082` [docs/docs/contributing-guide/setup/docker.md:60-71]().

### 2.2 Native Setup (Ubuntu/macOS)
For native development, ToolJet requires Node.js `v18.18.2` and npm `v9.8.1` [docs/docs/contributing-guide/setup/architecture.md:24-25]().

1.  **Dependencies**: Install root, server, and frontend dependencies [docs/docs/contributing-guide/setup/ubuntu.md:98-103]().
    ```bash
    npm install
    npm install --prefix server
    npm install --prefix frontend
    npm run build:plugins
    ```
2.  **Database Setup**: Initialize and migrate the PostgreSQL database [docs/docs/contributing-guide/setup/ubuntu.md:111-114]().
    ```bash
    npm run --prefix server db:create
    npm run --prefix server db:reset
    ```
3.  **Services**: Run the plugins, server, and client in separate terminals:
    *   **Plugins**: `cd ./plugins && npm start` [docs/docs/contributing-guide/setup/ubuntu.md:121]().
    *   **Server**: `cd ./server && npm run start:dev` [docs/docs/contributing-guide/setup/ubuntu.md:126]().
    *   **Client**: `cd ./frontend && npm start` [docs/docs/contributing-guide/setup/ubuntu.md:131]().

---

## 3. Plugin Development

ToolJet allows extensibility through custom plugins and connectors via the [ToolJet CLI](https://www.npmjs.com/package/@tooljet/cli) [README.md:33]().

### 3.1 CLI Usage
The CLI is used to scaffold new marketplace plugins. While specific CLI source code is external, the local environment supports the following lifecycle:

| Action | Command/Step |
| :--- | :--- |
| **Scaffold** | Use `tooljet plugin create <name>` to generate boilerplate. |
| **Build** | `npm run build:plugins` compiles all plugin packages [docs/docs/contributing-guide/setup/ubuntu.md:102]().
| **Watch** | `cd ./plugins && npm start` enables hot-reloading for plugin changes [docs/docs/contributing-guide/setup/ubuntu.md:121]().

### Plugin Registration Flow

```mermaid
sequenceDiagram
    participant Dev as Contributor
    participant CLI as ToolJet CLI
    participant FS as File System
    participant Server as NestJS Server

    Dev->>CLI: tooljet plugin create my-connector
    CLI->>FS: Create /plugins/packages/my-connector
    Dev->>FS: Implement lib/index.ts & manifest.json
    Dev->>FS: npm run build:plugins
    Server->>FS: Load built plugins from /plugins/dist
    Server->>Server: Register Dynamic Modules
```
Sources: [README.md:33](), [docs/docs/contributing-guide/setup/ubuntu.md:102-121]()

---

## 4. Debugging and Troubleshooting

### 4.1 VS Code Debugging
ToolJet provides pre-configured launch settings for debugging within Docker [docs/docs/contributing-guide/setup/docker.md:160]().
*   **Docker Debug Server**: Attaches to the server container via port `9229` for Node.js debugging [docs/docs/contributing-guide/setup/docker.md:165-173]().
*   **Launch Config**: Located in `.vscode/launch.json` [docs/docs/contributing-guide/setup/docker.md:162]().

### 4.2 Database Resets
If the database schema becomes inconsistent during development, use the reset command [docs/docs/contributing-guide/setup/ubuntu.md:116]():
```bash
npm run --prefix server db:reset
```

---

## 5. Testing Frameworks

### 5.1 Unit Tests
Backend unit tests are located in the `server` directory [docs/docs/contributing-guide/setup/ubuntu.md:147-149]().
```bash
npm run --prefix server test
```

### 5.2 E2E Tests
End-to-end tests validate the integration between the frontend, backend, and database [docs/docs/contributing-guide/setup/ubuntu.md:152-154]().
```bash
npm run --prefix server test:e2e
```
For Docker environments, ensure the `NODE_ENV=test` variable is passed to the server container during test execution [docs/docs/contributing-guide/setup/docker.md:129-130]().

Sources: [docs/docs/contributing-guide/setup/ubuntu.md:142-159](), [docs/docs/contributing-guide/setup/docker.md:122-149]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/event-action-remapping.instructions.md](.github/instructions/event-action-remapping.instructions.md)
- [.version](.version)
- [frontend/.version](frontend/.version)
- [frontend/assets/images/dynamic-height-info.svg](frontend/assets/images/dynamic-height-info.svg)
- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx](frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx](frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss](frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss)
- [frontend/src/AppBuilder/AppCanvas/Container.jsx](frontend/src/AppBuilder/AppCanvas/Container.jsx)
- [frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx](frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.css](frontend/src/AppBuilder/AppCanvas/Grid/Grid.css)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx](frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js](frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js](frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js](frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js](frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx](frontend/src/AppBuilder/AppCanvas/Selecto.jsx)
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx](frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx)
- [frontend/src/AppBuilder/AppCanvas/appCanvas.scss](frontend/src/AppBuilder/AppCanvas/appCanvas.scss)
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js](frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js)
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js](frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js)
- [frontend/src/AppBuilder/AppCanvas/selecto.scss](frontend/src/AppBuilder/AppCanvas/selecto.scss)
- [frontend/src/AppBuilder/EmbedApp.jsx](frontend/src/AppBuilder/EmbedApp.jsx)
- [frontend/src/AppBuilder/Header/SwitchBranchModal.jsx](frontend/src/AppBuilder/Header/SwitchBranchModal.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/ChangeDataSource.jsx](frontend/src/AppBuilder/QueryManager/Components/ChangeDataSource.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/DataSourcePicker.jsx](frontend/src/AppBuilder/QueryManager/Components/DataSourcePicker.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/DataSourceSelect.jsx](frontend/src/AppBuilder/QueryManager/Components/DataSourceSelect.jsx)
- [frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx](frontend/src/AppBuilder/QueryManager/Components/QueryManagerBody.jsx)
- [frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/ToolJetDbOperations.jsx](frontend/src/AppBuilder/QueryManager/QueryEditors/TooljetDatabase/ToolJetDbOperations.jsx)
- [frontend/src/AppBuilder/QueryManager/constants.js](frontend/src/AppBuilder/QueryManager/constants.js)
- [frontend/src/AppBuilder/QueryManager/queryManager.theme.scss](frontend/src/AppBuilder/QueryManager/queryManager.theme.scss)
- [frontend/src/AppBuilder/QueryPanel/FilterandSortPopup.jsx](frontend/src/AppBuilder/QueryPanel/FilterandSortPopup.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryCard.jsx](frontend/src/AppBuilder/QueryPanel/QueryCard.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryCardMenu.jsx](frontend/src/AppBuilder/QueryPanel/QueryCardMenu.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryDataPane.jsx](frontend/src/AppBuilder/QueryPanel/QueryDataPane.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryKeyHooks.jsx](frontend/src/AppBuilder/QueryPanel/QueryKeyHooks.jsx)
- [frontend/src/AppBuilder/QueryPanel/QueryRenameInput.jsx](frontend/src/AppBuilder/QueryPanel/QueryRenameInput.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/ComponentsManagerTab.jsx](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/ComponentsManagerTab.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/styles.scss](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/styles.scss)
- [frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js](frontend/src/AppBuilder/RightSideBar/Inspector/ActionTypes.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/EventManager.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/Widgets/Listview/Listview.jsx](frontend/src/AppBuilder/Widgets/Listview/Listview.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx](frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx](frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_hooks/useAppData.js](frontend/src/AppBuilder/_hooks/useAppData.js)
- [frontend/src/AppBuilder/_stores/ast.js](frontend/src/AppBuilder/_stores/ast.js)
- [frontend/src/AppBuilder/_stores/slices/appSlice.js](frontend/src/AppBuilder/_stores/slices/appSlice.js)
- [frontend/src/AppBuilder/_stores/slices/componentSlices/formComponentSlice.js](frontend/src/AppBuilder/_stores/slices/componentSlices/formComponentSlice.js)
- [frontend/src/AppBuilder/_stores/slices/componentSlices/listViewComponentSlice.js](frontend/src/AppBuilder/_stores/slices/componentSlices/listViewComponentSlice.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js](frontend/src/AppBuilder/_stores/slices/dataQuerySlice.js)
- [frontend/src/AppBuilder/_stores/slices/eventsSlice.js](frontend/src/AppBuilder/_stores/slices/eventsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js](frontend/src/AppBuilder/_stores/slices/gridSlice.js)
- [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js](frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js)
- [frontend/src/AppBuilder/_stores/slices/resolvedSlice.js](frontend/src/AppBuilder/_stores/slices/resolvedSlice.js)
- [frontend/src/AppBuilder/_stores/store.js](frontend/src/AppBuilder/_stores/store.js)
- [frontend/src/AppBuilder/_stores/utils.js](frontend/src/AppBuilder/_stores/utils.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js)
- [frontend/src/AppBuilder/_utils/auth.js](frontend/src/AppBuilder/_utils/auth.js)
- [frontend/src/AppBuilder/_utils/queryAbort.js](frontend/src/AppBuilder/_utils/queryAbort.js)
- [frontend/src/AppBuilder/embed-loader.scss](frontend/src/AppBuilder/embed-loader.scss)
- [frontend/src/HomePage/AppCard.jsx](frontend/src/HomePage/AppCard.jsx)
- [frontend/src/HomePage/AppList.jsx](frontend/src/HomePage/AppList.jsx)
- [frontend/src/HomePage/AppMenu.jsx](frontend/src/HomePage/AppMenu.jsx)
- [frontend/src/HomePage/BlankPage.jsx](frontend/src/HomePage/BlankPage.jsx)
- [frontend/src/HomePage/Folders.jsx](frontend/src/HomePage/Folders.jsx)
- [frontend/src/HomePage/Header.jsx](frontend/src/HomePage/Header.jsx)
- [frontend/src/HomePage/HomePage.jsx](frontend/src/HomePage/HomePage.jsx)
- [frontend/src/LicenseTooltip/index.jsx](frontend/src/LicenseTooltip/index.jsx)
- [frontend/src/Oauth2/Authorize.jsx](frontend/src/Oauth2/Authorize.jsx)
- [frontend/src/ToolJetUI/List/list.scss](frontend/src/ToolJetUI/List/list.scss)
- [frontend/src/ToolJetUI/Tabs/Tabs.jsx](frontend/src/ToolJetUI/Tabs/Tabs.jsx)
- [frontend/src/_components/ApiEndpointInput.jsx](frontend/src/_components/ApiEndpointInput.jsx)
- [frontend/src/_components/ApiEndpointInputOld.jsx](frontend/src/_components/ApiEndpointInputOld.jsx)
- [frontend/src/_components/AppModal.jsx](frontend/src/_components/AppModal.jsx)
- [frontend/src/_components/ConfigHandleButton.jsx](frontend/src/_components/ConfigHandleButton.jsx)
- [frontend/src/_components/SearchBox.jsx](frontend/src/_components/SearchBox.jsx)
- [frontend/src/_components/_styles/config-handle-button.scss](frontend/src/_components/_styles/config-handle-button.scss)
- [frontend/src/_components/index.js](frontend/src/_components/index.js)
- [frontend/src/_helpers/active-branch.js](frontend/src/_helpers/active-branch.js)
- [frontend/src/_helpers/editorHelpers.js](frontend/src/_helpers/editorHelpers.js)
- [frontend/src/_hooks/useDynamicHeight.jsx](frontend/src/_hooks/useDynamicHeight.jsx)
- [frontend/src/_services/appVersion.service.js](frontend/src/_services/appVersion.service.js)
- [frontend/src/_services/folder.service.js](frontend/src/_services/folder.service.js)
- [frontend/src/_services/session.service.js](frontend/src/_services/session.service.js)
- [frontend/src/_services/workspace_branches.service.js](frontend/src/_services/workspace_branches.service.js)
- [frontend/src/_stores/appDataStore.js](frontend/src/_stores/appDataStore.js)
- [frontend/src/_stores/currentStateStore.js](frontend/src/_stores/currentStateStore.js)
- [frontend/src/_stores/dataQueriesStore.js](frontend/src/_stores/dataQueriesStore.js)
- [frontend/src/_stores/editorStore.js](frontend/src/_stores/editorStore.js)
- [frontend/src/_stores/gridStore.js](frontend/src/_stores/gridStore.js)
- [frontend/src/_stores/handleReferenceTransactions.js](frontend/src/_stores/handleReferenceTransactions.js)
- [frontend/src/_stores/notificationsStore.js](frontend/src/_stores/notificationsStore.js)
- [frontend/src/_stores/resolverStore.js](frontend/src/_stores/resolverStore.js)
- [frontend/src/_stores/utils.js](frontend/src/_stores/utils.js)
- [frontend/src/_stores/whiteLabellingStore.js](frontend/src/_stores/whiteLabellingStore.js)
- [frontend/src/_stores/workspaceBranchesStore.js](frontend/src/_stores/workspaceBranchesStore.js)
- [frontend/src/_styles/dropdown-custom.scss](frontend/src/_styles/dropdown-custom.scss)
- [frontend/src/_styles/queryManager.scss](frontend/src/_styles/queryManager.scss)
- [frontend/src/_styles/switch-branch-modal.scss](frontend/src/_styles/switch-branch-modal.scss)
- [frontend/src/_styles/theme.scss](frontend/src/_styles/theme.scss)
- [frontend/src/_ui/WorkspaceBranchDropdown/DeleteBranchConfirmModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/DeleteBranchConfirmModal.jsx)
- [frontend/src/_ui/WorkspaceBranchDropdown/SwitchBranchModal.jsx](frontend/src/_ui/WorkspaceBranchDropdown/SwitchBranchModal.jsx)
- [frontend/src/modules/auth/components/LoginPageRightPanel/LoginPageRightPanel.jsx](frontend/src/modules/auth/components/LoginPageRightPanel/LoginPageRightPanel.jsx)
- [frontend/src/modules/auth/pages/AppForgotPasswordPage/AppForgotPasswordPage.jsx](frontend/src/modules/auth/pages/AppForgotPasswordPage/AppForgotPasswordPage.jsx)
- [frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx](frontend/src/modules/common/components/BaseImportAppMenu/BaseImportAppMenu.jsx)
- [frontend/src/modules/dataSources/components/DataSourceManager/DataSourceManager.jsx](frontend/src/modules/dataSources/components/DataSourceManager/DataSourceManager.jsx)
- [frontend/src/modules/dataSources/components/LIstItem/index.jsx](frontend/src/modules/dataSources/components/LIstItem/index.jsx)
- [frontend/src/modules/dataSources/components/List/index.jsx](frontend/src/modules/dataSources/components/List/index.jsx)
- [marketplace/package-lock.json](marketplace/package-lock.json)
- [plugins/packages/common/lib/index.ts](plugins/packages/common/lib/index.ts)
- [plugins/packages/common/lib/oauth.ts](plugins/packages/common/lib/oauth.ts)
- [plugins/packages/common/lib/utils.helper.ts](plugins/packages/common/lib/utils.helper.ts)
- [plugins/packages/openapi/lib/index.ts](plugins/packages/openapi/lib/index.ts)
- [plugins/packages/restapi/lib/index.ts](plugins/packages/restapi/lib/index.ts)
- [plugins/packages/stripe/lib/operations.json](plugins/packages/stripe/lib/operations.json)
- [server/.version](server/.version)
- [server/data-migrations/1735689600000-MigrateJsBundleContentToBinary.ts](server/data-migrations/1735689600000-MigrateJsBundleContentToBinary.ts)
- [server/migrations/1755863999455-CreateWorkflowBundlesTable.ts](server/migrations/1755863999455-CreateWorkflowBundlesTable.ts)
- [server/migrations/1767175667559-AddPythonBundleColumns.ts](server/migrations/1767175667559-AddPythonBundleColumns.ts)
- [server/migrations/1767294000000-DropWorkflowBundleAppVersionUniqueConstraint.ts](server/migrations/1767294000000-DropWorkflowBundleAppVersionUniqueConstraint.ts)
- [server/migrations/1767294792000-AddWorkflowBundleLanguageUniqueIndex.ts](server/migrations/1767294792000-AddWorkflowBundleLanguageUniqueIndex.ts)
- [server/migrations/1767640122550-ChangeDependenciesToText.ts](server/migrations/1767640122550-ChangeDependenciesToText.ts)
- [server/migrations/1777000000000-AddIsDummyToDataSources.ts](server/migrations/1777000000000-AddIsDummyToDataSources.ts)
- [server/src/assets/marketplace/plugins.json](server/src/assets/marketplace/plugins.json)
- [server/src/entities/workflow_bundle.entity.ts](server/src/entities/workflow_bundle.entity.ts)
- [server/src/helpers/database.helper.ts](server/src/helpers/database.helper.ts)
- [server/src/helpers/import_export.helpers.ts](server/src/helpers/import_export.helpers.ts)
- [server/src/helpers/layout.helper.ts](server/src/helpers/layout.helper.ts)
- [server/src/helpers/utils.helper.ts](server/src/helpers/utils.helper.ts)
- [server/src/modules/app-git/guards/app-resource.guard.ts](server/src/modules/app-git/guards/app-resource.guard.ts)
- [server/src/modules/apps/interfaces/services/IEventService.ts](server/src/modules/apps/interfaces/services/IEventService.ts)
- [server/src/modules/apps/module.ts](server/src/modules/apps/module.ts)
- [server/src/modules/apps/service.ts](server/src/modules/apps/service.ts)
- [server/src/modules/apps/services/app-import-export.service.ts](server/src/modules/apps/services/app-import-export.service.ts)
- [server/src/modules/apps/services/component.service.ts](server/src/modules/apps/services/component.service.ts)
- [server/src/modules/apps/services/event.service.ts](server/src/modules/apps/services/event.service.ts)
- [server/src/modules/apps/services/page.service.ts](server/src/modules/apps/services/page.service.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)
- [server/src/modules/apps/util.service.ts](server/src/modules/apps/util.service.ts)
- [server/src/modules/data-query-folders/constants/features.ts](server/src/modules/data-query-folders/constants/features.ts)
- [server/src/modules/data-sources/ability/guard.ts](server/src/modules/data-sources/ability/guard.ts)
- [server/src/modules/data-sources/ability/index.ts](server/src/modules/data-sources/ability/index.ts)
- [server/src/modules/data-sources/constants/feature.ts](server/src/modules/data-sources/constants/feature.ts)
- [server/src/modules/data-sources/constants/index.ts](server/src/modules/data-sources/constants/index.ts)
- [server/src/modules/data-sources/controller.ts](server/src/modules/data-sources/controller.ts)
- [server/src/modules/data-sources/dto/index.ts](server/src/modules/data-sources/dto/index.ts)
- [server/src/modules/data-sources/interfaces/IController.ts](server/src/modules/data-sources/interfaces/IController.ts)
- [server/src/modules/data-sources/interfaces/IService.ts](server/src/modules/data-sources/interfaces/IService.ts)
- [server/src/modules/data-sources/module.ts](server/src/modules/data-sources/module.ts)
- [server/src/modules/data-sources/repository.ts](server/src/modules/data-sources/repository.ts)
- [server/src/modules/data-sources/service.ts](server/src/modules/data-sources/service.ts)
- [server/src/modules/data-sources/types/index.ts](server/src/modules/data-sources/types/index.ts)
- [server/src/modules/data-sources/util.service.ts](server/src/modules/data-sources/util.service.ts)
- [server/src/modules/group-permissions/module.ts](server/src/modules/group-permissions/module.ts)
- [server/src/modules/licensing/configs/LicenseBase.ts](server/src/modules/licensing/configs/LicenseBase.ts)
- [server/src/modules/licensing/constants/PlanTerms.ts](server/src/modules/licensing/constants/PlanTerms.ts)
- [server/src/modules/licensing/constants/index.ts](server/src/modules/licensing/constants/index.ts)
- [server/src/modules/licensing/helper.ts](server/src/modules/licensing/helper.ts)
- [server/src/modules/licensing/interfaces/terms.ts](server/src/modules/licensing/interfaces/terms.ts)
- [server/src/modules/modules/module.ts](server/src/modules/modules/module.ts)
- [server/src/modules/versions/controller.ts](server/src/modules/versions/controller.ts)
- [server/src/modules/versions/controller.v2.ts](server/src/modules/versions/controller.v2.ts)
- [server/src/modules/versions/interfaces/IController.ts](server/src/modules/versions/interfaces/IController.ts)
- [server/src/modules/versions/interfaces/IControllerV2.ts](server/src/modules/versions/interfaces/IControllerV2.ts)
- [server/src/modules/versions/interfaces/IService.ts](server/src/modules/versions/interfaces/IService.ts)
- [server/src/modules/versions/interfaces/IUtilService.ts](server/src/modules/versions/interfaces/IUtilService.ts)
- [server/src/modules/versions/module-ref.util.ts](server/src/modules/versions/module-ref.util.ts)
- [server/src/modules/versions/module.ts](server/src/modules/versions/module.ts)
- [server/src/modules/versions/repository.ts](server/src/modules/versions/repository.ts)
- [server/src/modules/versions/service.ts](server/src/modules/versions/service.ts)
- [server/src/modules/versions/services/create.service.ts](server/src/modules/versions/services/create.service.ts)
- [server/src/modules/versions/util.service.ts](server/src/modules/versions/util.service.ts)
- [server/src/modules/white-labelling/dto/index.ts](server/src/modules/white-labelling/dto/index.ts)
- [server/src/modules/workflows/constants/feature.ts](server/src/modules/workflows/constants/feature.ts)
- [server/src/modules/workflows/constants/index.ts](server/src/modules/workflows/constants/index.ts)
- [server/src/modules/workflows/controllers/workflow-bundles.controller.ts](server/src/modules/workflows/controllers/workflow-bundles.controller.ts)
- [server/src/modules/workflows/controllers/workflow-executions.controller.ts](server/src/modules/workflows/controllers/workflow-executions.controller.ts)
- [server/src/modules/workflows/dto/workflow-bundle.dto.ts](server/src/modules/workflows/dto/workflow-bundle.dto.ts)
- [server/src/modules/workflows/guards/workflow-access.guard.ts](server/src/modules/workflows/guards/workflow-access.guard.ts)
- [server/src/modules/workflows/interfaces/IBundleGenerationService.ts](server/src/modules/workflows/interfaces/IBundleGenerationService.ts)
- [server/src/modules/workflows/interfaces/INpmRegistryService.ts](server/src/modules/workflows/interfaces/INpmRegistryService.ts)
- [server/src/modules/workflows/interfaces/IPyPiRegistryService.ts](server/src/modules/workflows/interfaces/IPyPiRegistryService.ts)
- [server/src/modules/workflows/module.ts](server/src/modules/workflows/module.ts)
- [server/src/modules/workflows/services/bundle-generation.service.ts](server/src/modules/workflows/services/bundle-generation.service.ts)
- [server/src/modules/workflows/services/bundle-service.factory.ts](server/src/modules/workflows/services/bundle-service.factory.ts)
- [server/src/modules/workflows/services/npm-registry.service.ts](server/src/modules/workflows/services/npm-registry.service.ts)
- [server/src/modules/workflows/services/pypi-registry.service.ts](server/src/modules/workflows/services/pypi-registry.service.ts)
- [server/src/modules/workflows/services/python-bundle-generation.service.ts](server/src/modules/workflows/services/python-bundle-generation.service.ts)
- [server/src/modules/workflows/types/index.ts](server/src/modules/workflows/types/index.ts)
- [server/src/modules/workspace-branches/ability/index.ts](server/src/modules/workspace-branches/ability/index.ts)
- [server/src/modules/workspace-branches/constants/feature.ts](server/src/modules/workspace-branches/constants/feature.ts)
- [server/src/modules/workspace-branches/constants/index.ts](server/src/modules/workspace-branches/constants/index.ts)
- [server/src/modules/workspace-branches/controller.ts](server/src/modules/workspace-branches/controller.ts)
- [server/src/modules/workspace-branches/dto/index.ts](server/src/modules/workspace-branches/dto/index.ts)
- [server/src/modules/workspace-branches/interfaces/IController.ts](server/src/modules/workspace-branches/interfaces/IController.ts)
- [server/src/modules/workspace-branches/interfaces/IService.ts](server/src/modules/workspace-branches/interfaces/IService.ts)
- [server/src/modules/workspace-branches/service.ts](server/src/modules/workspace-branches/service.ts)
- [server/src/modules/workspace-branches/types/index.ts](server/src/modules/workspace-branches/types/index.ts)
- [server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts](server/test/modules/external-apis/e2e/auto-deploy.e2e-spec.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the ToolJet repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Workspace
A logical container for users, applications, and data sources. In the backend, workspaces are often referred to as **Organizations**.
*   **Implementation**: Represented by the `Organization` entity.
*   **Code Pointer**: [server/src/modules/apps/services/app-import-export.service.ts:24-24]()

### App Definition
The JSON structure that describes the entire state of a ToolJet application, including its components, queries, and layout.
*   **Data Flow**: The frontend maintains this in the `componentsSlice` and `dataQuerySlice`. It is serialized and sent to the backend during save operations.
*   **Conversion**: ToolJet handles conversion between single-page and multi-page definitions using utility libraries.
*   **Code Pointer**: [server/src/modules/apps/services/app-import-export.service.ts:46-46]()

### Component (Widget)
The UI building blocks of a ToolJet application. Each component has a definition (properties, styles, validation) and an exposed state.
*   **Registry**: Managed via `WidgetManager`.
*   **Implementation**: Components are rendered within a `WidgetWrapper` on the `AppCanvas`.
*   **Code Pointer**: [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:2-2]()

### Query
A unit of data fetch or logic execution. Queries can be connected to Data Sources (e.g., PostgreSQL, REST API) or be internal (e.g., RunJS, RunPy).
*   **Execution**: Handled by the `QueryService` on the backend and triggered via `runQuery` in the `queryPanelSlice` on the frontend.
*   **Code Pointer**: [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js:65-65]()

## Technical Terms & Jargon

| Term | Definition | Code Entity / Reference |
| :--- | :--- | :--- |
| **Canvas** | The 43-column grid area where widgets are dragged and dropped. | `Grid.jsx` [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:79-79]() |
| **Exposed Values** | The runtime state of a component or query made available to other entities via `{{}}` expressions. | `getAllExposedValues` [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:119-119]() |
| **Inspector** | The right-sidebar panel used to configure widget properties and event handlers. | `Inspector.jsx` [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:1-20]() |
| **Grid Height** | The vertical unit of measurement on the canvas, defined as 10 pixels. | `GRID_HEIGHT` [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:77-77]() |
| **Plugin** | An extensible module that allows ToolJet to connect to new types of data sources. | `Plugin` Entity [server/src/modules/apps/services/app-import-export.service.ts:27-27]() |
| **ToolJet DB** | The internal managed PostgreSQL database provided to users. | `tooljetdbdefault` [server/src/modules/apps/services/app-import-export.service.ts:141-141]() |
| **Module** | A reusable set of components and queries that can be embedded into other apps. | `APP_TYPES.MODULE` [server/src/modules/apps/util.service.ts:52-52]() |

## System Mapping: Natural Language to Code

The following diagrams bridge high-level concepts to their specific implementation names in the codebase.

### App Builder Data Flow
This diagram shows how a user action in the UI (Natural Language Space) translates into state updates and persistence (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User drags a Widget"] --> B["User edits a Property"]
    B --> C["User runs a Query"]
    end

    subgraph "Code Entity Space"
    B --> D["componentsSlice.js: setComponentLayout"]
    D --> E["resolvedSlice.js: resolveDynamicValues"]
    C --> F["queryPanelSlice.js: runQuery"]
    F --> G["app-import-export.service.ts: AppResourceMappings"]
    end

    subgraph "Persistence"
    G --> H["PostgreSQL (AppVersion Entity)"]
    end
```
**Sources:** [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:83-83](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:4-4](), [server/src/modules/apps/services/app-import-export.service.ts:68-80]()

### Frontend Architecture Overview
Mapping of UI sections to their primary React components and state managers.

```mermaid
graph LR
    subgraph "UI Component"
    UI1["Canvas Grid"]
    UI2["Widget Sidebar"]
    UI3["Query Manager"]
    end

    subgraph "Code Implementation"
    UI1 --- C1["Grid.jsx"]
    UI2 --- C2["WidgetManager/index.js"]
    UI3 --- C3["QueryManagerBody.jsx"]
    end

    subgraph "State Store (Zustand)"
    C1 --- S1["gridStore.js"]
    C2 --- S2["componentsSlice.js"]
    C3 --- S3["dataQuerySlice.js"]
    end
```
**Sources:** [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:7-7](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:152-162](), [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:79-79]()

## Abbreviations

*   **CE**: Community Edition (Open Source). [frontend/src/HomePage/HomePage.jsx:38-38]()
*   **EE**: Enterprise Edition (Proprietary features like SSO, GitSync). [frontend/src/HomePage/HomePage.jsx:40-40]()
*   **SSO**: Single Sign-On (Google, GitHub, SAML, etc.). [frontend/src/HomePage/HomePage.jsx:7-13]()
*   **PGRST**: PostgREST, the service used to interface with ToolJet Database. [server/src/modules/apps/services/app-import-export.service.ts:86-86]()

## Component Lifecycle Terms

### Row Scoping
A technique used in iterative components (like `ListView`) where the state of a child component is scoped to a specific row index to prevent data collisions.
*   **Key Function**: `buildRowScopedState`
*   **Code Pointer**: [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]()

### Query Rerun (Dependency Change)
The logic that automatically triggers a query execution when a variable or component property it depends on changes.
*   **Implementation**: Managed via `scheduleQueryRerun` using debounce timers to prevent excessive executions.
*   **Code Pointer**: [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:53-69]()

### App Versioning
The lifecycle of an application, transitioning from `DRAFT` to `PUBLISHED`.
*   **Implementation**: `AppVersionStatus` enum defines the state of a version.
*   **Code Pointer**: [server/src/modules/apps/services/app-import-export.service.ts:6-6]()

### Git Sync & Branching
Features allowing workspaces to connect to remote Git repositories.
*   **Implementation**: `WorkspaceBranch` entity and `gitSyncService`.
*   **Code Pointer**: [server/src/modules/apps/util.service.ts:40-40](), [frontend/src/HomePage/HomePage.jsx:9-9]()

---
**Sources:** 
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx]()
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js]()
- [server/src/modules/apps/services/app-import-export.service.ts]()
- [server/src/modules/apps/util.service.ts]()
- [frontend/src/HomePage/HomePage.jsx]()
- [frontend/src/AppBuilder/_stores/slices/queryPanelSlice.js]()