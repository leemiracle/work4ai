<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui-core-components/CLAUDE.md](openmetadata-ui-core-components/CLAUDE.md)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts](openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx](openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/package.json](openmetadata-ui-core-components/src/main/resources/ui/package.json)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css)
- [openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts](openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/yarn.lock](openmetadata-ui-core-components/src/main/resources/ui/yarn.lock)
- [openmetadata-ui/src/main/resources/ui/.vscode/settings.json](openmetadata-ui/src/main/resources/ui/.vscode/settings.json)
- [openmetadata-ui/src/main/resources/ui/jest.config.js](openmetadata-ui/src/main/resources/ui/jest.config.js)
- [openmetadata-ui/src/main/resources/ui/json2ts.sh](openmetadata-ui/src/main/resources/ui/json2ts.sh)
- [openmetadata-ui/src/main/resources/ui/package.json](openmetadata-ui/src/main/resources/ui/package.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts)
- [openmetadata-ui/src/main/resources/ui/src/App.tsx](openmetadata-ui/src/main/resources/ui/src/App.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less](openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/index.tsx](openmetadata-ui/src/main/resources/ui/src/index.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx](openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/styles/index.ts](openmetadata-ui/src/main/resources/ui/src/styles/index.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css](openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css)
- [openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js](openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/vite.config.ts](openmetadata-ui/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui/src/main/resources/ui/yarn.lock](openmetadata-ui/src/main/resources/ui/yarn.lock)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The OpenMetadata user interface is a React-based single-page application (SPA) that provides the primary interface for users to interact with the metadata repository. The UI is built with TypeScript, uses Vite as the build tool, and supports 11+ languages through its internationalization system.

The UI application is located at [openmetadata-ui/src/main/resources/ui]() and consists of TypeScript/React components that communicate with the backend REST API to manage metadata entities, execute searches, and provide data governance features.

## Architecture Overview

**High-Level Request Flow**

```mermaid
graph LR
    subgraph "Client Side (Browser)"
        "ReactApp[App.tsx]" -- "Renders" --> "AppRouter[AppRouter.tsx]"
        "AppRouter" -- "API Calls" --> "AxiosClient[rest/]"
        "AxiosClient" -- "Interceptors" --> "AuthContext[AuthProvider.tsx]"
    end

    subgraph "Build & Tooling"
        "Vite[vite.config.ts]" -- "Dev Server (Port 3000)" --> "ReactApp"
        "Yarn[package.json]" -- "Scripts" --> "Vite"
    end

    subgraph "Backend Services"
        "AxiosClient" -- "REST API (Port 8585)" --> "JavaBackend[OpenMetadata Server]"
    end

    "JavaBackend" -- "Injects ${basePath}" --> "Vite"
```

The UI runs on port 3000 during development via the Vite development server, which provides hot module replacement. In production, the built static assets are served by the OpenMetadata backend service. API requests from the React application are made using Axios HTTP clients defined in [openmetadata-ui/src/main/resources/ui/src/rest]().

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:14-17]()
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:144-153]()
- [openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()

## Core Technologies

The UI stack uses modern web technologies to handle complex metadata visualizations and governance workflows:

| Technology | Purpose | Version | Notes |
|------------|---------|---------|-------|
| React | UI library | ^18.2.0 | Component-based UI framework [package.json:137]() |
| TypeScript | Type-safe JavaScript | ^5.0.0 | Provides static typing [package.json:168]() |
| Ant Design | UI component library | 4.24.16 | Primary component library (`antd`) [package.json:104]() |
| MUI | UI component library | ^7.3.1 | Secondary library for core components [package.json:76]() |
| Vite | Build tool | ^7.3.2 | Fast build and dev server [package.json:143]() |
| i18next | Internationalization | ^21.10.0 | Translation system [package.json:122]() |
| Zustand | State management | ^4.5.0 | Lightweight state management [package.json:167]() |
| React Flow | Graph visualizations | ^11.10.2 | Lineage and DAG views [package.json:159]() |

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:55-170]()

## Application Structure and Routing

**Component and Source Organization**

```mermaid
flowchart TB
    src["src/ (Root)"]
    
    components["components/ (React components)"]
    pages["pages/ (Page-level components)"]
    rest["rest/ (API client modules)"]
    hooks["hooks/ (Custom React hooks)"]
    utils["utils/ (Utility functions)"]
    
    src --> components & pages & rest & hooks & utils
    
    pages --> "MyDataPage.component.tsx" & "ExplorePageV1.tsx"
    
    rest --> "userAPI.ts" & "announcementsAPI.ts" & "DocStoreAPI.ts"
    
    hooks --> "useApplicationStore.ts (Zustand)"
    hooks --> "useWelcomeStore.ts (Zustand)"
```

The application entry point ([openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()) sets up the `AuthProvider` which wraps the `AppRouter`. The UI layout is managed through a sidebar-driven navigation system defined in `LeftSidebar` ([openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:36-190]()) using constants from `SIDEBAR_LIST` ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:64-180]()).

Sources:
- [openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:36-190]()
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:64-180]()

## Key Subsystems

### Internationalization (i18n)
The UI supports multiple languages through `react-i18next`. Translation keys are managed in JSON bundles, and the system supports Right-to-Left (RTL) layouts ([openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:47-48]()).
For details, see [Internationalization System](#4.1).

### Build System and Dependencies
Managed by Vite, the build system handles TypeScript transpilation and production bundling. It includes a custom `html-transform` plugin to handle dynamic `basePath` injection from the Java backend ([openmetadata-ui/src/main/resources/ui/vite.config.ts:39-61]()).
For details, see [Build System and Dependencies](#4.2).

### Component Architecture and State Management
State is primarily managed via **Zustand** stores such as `useApplicationStore` and `useWelcomeStore`. The UI follows a hybrid approach using both Ant Design and Material UI (MUI) through the `@openmetadata/ui-core-components` package ([package.json:81]()).
For details, see [Component Architecture and State Management](#4.3).

### Glossary and Domain Management UI
Provides hierarchical views for glossaries and terms. It utilizes the `GlossaryIcon` and `DomainsIcon` in the sidebar navigation ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:146-173]()).
For details, see [Glossary and Domain Management UI](#4.4).

### Activity Feed and Rich Text Editor
Integrates Quill.js and TipTap for rich text capabilities. The UI uses `@tiptap/core` and various extensions to support mentions, tables, and task lists ([package.json:88-100]()).
For details, see [Activity Feed and Rich Text Editor](#4.5).

### Playwright End-to-End Testing
A robust E2E suite that uses Playwright for browser testing. It includes scripts for running, opening, and codegen of tests ([package.json:43-45]()).
For details, see [Playwright End-to-End Testing](#4.6).

### Data Asset Detail Pages and Lineage UI
Covers the visualization of metadata for Tables, Topics, and other entities. The lineage graph is a core feature built with **React Flow** ([package.json:159]()) and **ELK layout**.
For details, see [Data Asset Detail Pages and Lineage UI](#4.7).

### Data Quality and Profiler UI
Visualizes data quality trends and test case results. The UI interacts with the `DataQualityIcon` and `IncidentMangerIcon` sections ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:93-120]()).
For details, see [Data Quality and Profiler UI](#4.8).

### Bulk Import/Export and CSV Operations
Handles complex metadata updates through CSV files, utilized for entities like Glossaries and Database Services.
For details, see [Bulk Import/Export and CSV Operations](#4.9).

### Data Contracts UI
Documents the implementation of data contracts within the UI, allowing users to define schema, semantic, and security rules for data assets.
For details, see [Data Contracts UI](#4.10).

Sources:
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:39-61]()
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:14-43]()
- [openmetadata-ui/src/main/resources/ui/package.json:81-100]()
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx:53-158]()

---

