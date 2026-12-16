<!-- source: DeepWiki mcp.deepwiki.com · repo apache/superset · page 3 Frontend Systems · fetched 2026-11-19 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [superset-core/CHANGELOG.md](superset-core/CHANGELOG.md)
- [superset-core/README.md](superset-core/README.md)
- [superset-core/pyproject.toml](superset-core/pyproject.toml)
- [superset-extensions-cli/README.md](superset-extensions-cli/README.md)
- [superset-extensions-cli/pyproject.toml](superset-extensions-cli/pyproject.toml)
- [superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2](superset-extensions-cli/src/superset_extensions_cli/templates/gitignore.j2)
- [superset-frontend/package-lock.json](superset-frontend/package-lock.json)
- [superset-frontend/package.json](superset-frontend/package.json)
- [superset-frontend/packages/generator-superset/package.json](superset-frontend/packages/generator-superset/package.json)
- [superset-frontend/packages/superset-core/CHANGELOG.md](superset-frontend/packages/superset-core/CHANGELOG.md)
- [superset-frontend/packages/superset-core/README.md](superset-frontend/packages/superset-core/README.md)
- [superset-frontend/packages/superset-core/package.json](superset-frontend/packages/superset-core/package.json)
- [superset-frontend/packages/superset-ui-chart-controls/package.json](superset-frontend/packages/superset-ui-chart-controls/package.json)
- [superset-frontend/packages/superset-ui-core/package.json](superset-frontend/packages/superset-ui-core/package.json)
- [superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx](superset-frontend/packages/superset-ui-core/src/components/Menu/index.tsx)
- [superset-frontend/plugins/plugin-chart-ag-grid-table/package.json](superset-frontend/plugins/plugin-chart-ag-grid-table/package.json)
- [superset-frontend/plugins/plugin-chart-cartodiagram/package.json](superset-frontend/plugins/plugin-chart-cartodiagram/package.json)
- [superset-frontend/plugins/plugin-chart-echarts/package.json](superset-frontend/plugins/plugin-chart-echarts/package.json)
- [superset-frontend/plugins/plugin-chart-handlebars/package.json](superset-frontend/plugins/plugin-chart-handlebars/package.json)
- [superset-frontend/plugins/plugin-chart-partition/package.json](superset-frontend/plugins/plugin-chart-partition/package.json)
- [superset-frontend/plugins/plugin-chart-pivot-table/package.json](superset-frontend/plugins/plugin-chart-pivot-table/package.json)
- [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json](superset-frontend/plugins/plugin-chart-point-cluster-map/package.json)
- [superset-frontend/plugins/plugin-chart-table/package.json](superset-frontend/plugins/plugin-chart-table/package.json)
- [superset-frontend/plugins/preset-chart-deckgl/package.json](superset-frontend/plugins/preset-chart-deckgl/package.json)
- [superset-frontend/src/features/home/EmptyState.tsx](superset-frontend/src/features/home/EmptyState.tsx)
- [superset-frontend/src/features/home/LanguagePicker.stories.tsx](superset-frontend/src/features/home/LanguagePicker.stories.tsx)
- [superset-frontend/src/features/home/LanguagePicker.test.tsx](superset-frontend/src/features/home/LanguagePicker.test.tsx)
- [superset-frontend/src/features/home/LanguagePicker.tsx](superset-frontend/src/features/home/LanguagePicker.tsx)
- [superset-frontend/src/features/home/Menu.test.tsx](superset-frontend/src/features/home/Menu.test.tsx)
- [superset-frontend/src/features/home/Menu.tsx](superset-frontend/src/features/home/Menu.tsx)
- [superset-frontend/src/features/home/RightMenu.test.tsx](superset-frontend/src/features/home/RightMenu.test.tsx)
- [superset-frontend/src/features/home/RightMenu.tsx](superset-frontend/src/features/home/RightMenu.tsx)
- [superset-frontend/src/features/home/SubMenu.tsx](superset-frontend/src/features/home/SubMenu.tsx)
- [superset-frontend/src/features/home/commonMenuData.ts](superset-frontend/src/features/home/commonMenuData.ts)
- [superset-frontend/src/features/tags/BulkTagModal.test.tsx](superset-frontend/src/features/tags/BulkTagModal.test.tsx)
- [superset-frontend/src/hooks/useThemeMenuItems.test.tsx](superset-frontend/src/hooks/useThemeMenuItems.test.tsx)
- [superset-frontend/src/hooks/useThemeMenuItems.tsx](superset-frontend/src/hooks/useThemeMenuItems.tsx)
- [superset-frontend/src/utils/common.test.tsx](superset-frontend/src/utils/common.test.tsx)

</details>



The Superset frontend is a React/TypeScript application organized as an npm monorepo. It utilizes a plugin-based architecture for visualizations and a centralized state management system to coordinate complex interactions between SQL Lab, the Explore chart builder, and interactive Dashboards.

**Child Pages:**
- [Build System and Monorepo](#3.1) — Document the Lerna/npm-workspace monorepo structure, Webpack build configuration, npm scripts, and package versioning system
- [Core UI Components and Extension API](#3.2) — Describe the core @superset-ui packages that provide reusable UI components, utilities, and extension points for plugins. Covers the ExtensionsRegistry, SuperChart, Select, ListView, Icons, AsyncAceEditor, theme system, and the embedded SDK.
- [Dashboard System](#3.3) — Explain the dashboard rendering system, including layout management, tab support, CSS/JSON position models, slice headers, properties modal, drill-by/drill-to-detail, and integration with filters and charts
- [Native Filters](#3.4) — Document the native filter system including filter configuration, cascading dependencies, filter plugins, filter badges, and data masking
- [SQL Lab Interface](#3.5) — Describe the SQL Lab query IDE, including the editor, table explore tree, query execution, result display, query history, and backend persistence
- [Chart Plugins and Visualization](#3.6) — Overview of the chart plugin architecture, including plugin types (ECharts, Deck.gl, table, legacy), plugin registration, and the data transformation pipeline. Links to child pages for specific plugin families.
- [Explore Interface and Chart Builder](#3.7) — Document the Explore view for creating and editing charts, including the control panel container, adhoc filter/metric controls, date filter control, datasource editor, save modal, and data preview panes
- [List Views, Home, and CRUD Pages](#3.8) — Document the list view pages (charts, dashboards, datasets, databases, saved queries, tags, themes, archived), the home page, menus, and the shared CRUD hooks/utilities they build on

---

## Monorepo Structure and Workspace Organization

The frontend codebase is managed as a monorepo located in the `superset-frontend/` directory. It uses npm workspaces to manage internal dependencies between the core application, shared libraries, and visualization plugins.

### Frontend Entity Map
```mermaid
graph TB
    subgraph "superset-frontend/ (Root)"
        RootPkg["package.json<br/>(scripts & workspaces)"]
        LernaJson["lerna.json"]
    end

    subgraph "Packages (@superset-ui/* & @apache-superset/*)"
        Core["@superset-ui/core<br/>(superset-ui-core)"]
        ApacheCore["@apache-superset/core<br/>(superset-core)"]
        ChartControls["@superset-ui/chart-controls"]
        Switchboard["@superset-ui/switchboard"]
        GeneratorSuperset["@superset-ui/generator-superset"]
    end

    subgraph "Plugins (@superset-ui/plugin-*)"
        Echarts["plugin-chart-echarts"]
        Table["plugin-chart-table"]
        PivotTable["plugin-chart-pivot-table"]
        Handlebars["plugin-chart-handlebars"]
        PointClusterMap["plugin-chart-point-cluster-map"]
        PresetDeckgl["preset-chart-deckgl"]
    end

    subgraph "Main Application (src/)"
        Views["views/ (SPA Routes)"]
        Features["features/ (Modals & Logic)"]
        Dashboard["dashboard/ (Grid & Layout)"]
        Explore["explore/ (Chart Builder)"]
    end

    RootPkg -.-> Core
    RootPkg -.-> ApacheCore
    RootPkg -.-> Echarts
    RootPkg -.-> Table
    RootPkg -.-> PivotTable
    RootPkg -.-> Handlebars
    RootPkg -.-> PointClusterMap
    RootPkg -.-> PresetDeckgl
    RootPkg -.-> ChartControls
    RootPkg -.-> Switchboard
    RootPkg -.-> GeneratorSuperset
    RootPkg -.-> Views
    Core --> Echarts
    ChartControls --> Explore
```
Sources: [superset-frontend/package.json:1-38](), [superset-frontend/package-lock.json:1-17](), [superset-frontend/package-lock.json:52-73]()

**Workspace Configuration:**
The monorepo structure is defined in `superset-frontend/package.json` [superset-frontend/package.json:34-38](), which includes `packages/*`, `plugins/*`, and `src/setup/*`. Internal packages like `@apache-superset/core` are linked via local file paths in the lockfile [superset-frontend/package-lock.json:11-17]().

---

## Core UI and Shared Libraries

Shared logic and UI elements are abstracted into internal packages to ensure consistency across different subsystems (SQL Lab, Explore, Dashboard).

| Package | Purpose | Key Entry Point |
|:---|:---|:---|
| `@superset-ui/core` | Core types, theme definitions, and base UI components. | [superset-frontend/packages/superset-ui-core/package.json:24-31]() |
| `@apache-superset/core` | Internal UI elements, APIs, and utility functions. | [superset-frontend/packages/superset-core/package.json:11-17]() |
| `@superset-ui/chart-controls` | Shared control definitions (e.g., metric selectors) used in Explore. | [superset-frontend/package.json:129]() |
| `@superset-ui/generator-superset` | Scaffolding tool for Superset development. | [superset-frontend/packages/generator-superset/package.json:25-26]() |
Sources: [superset-frontend/packages/superset-ui-core/package.json:24-31](), [superset-frontend/packages/superset-core/package.json:11-17](), [superset-frontend/package.json:129](), [superset-frontend/packages/generator-superset/package.json:25-26]()

The `@superset-ui/core` package provides foundational components like `Menu` and `Icons` [superset-frontend/packages/superset-ui-core/package.json:52-95](), while `@apache-superset/core` handles domain-specific exports like `translation`, `theme`, and `sqlLab` [superset-frontend/packages/superset-core/package.json:50-69]().

For details, see [Core UI Components and Extension API](#3.2).

---

## Major UI Subsystems

### SQL Lab Interface
SQL Lab is the interactive SQL IDE. It manages complex state including query editors, execution history, and table metadata previews. 
- **Key Components:** Managed under `src/SqlLab` (referenced via [superset-frontend/packages/superset-core/package.json:50-53]()).
- **Functionality:** Handles query execution and backend persistence. The interface is accessible via the main navigation [superset-frontend/src/features/home/RightMenu.tsx:166-170]().

For details, see [SQL Lab Interface](#3.5).

### Dashboard System
The Dashboard system renders a grid of charts and markdown components. 
- **Key Features:** Layout management, cross-filtering, and tab support.
- **State:** Utilizes Redux for dashboard information and user permissions [superset-frontend/src/features/home/RightMenu.tsx:143-150]().

For details, see [Dashboard System](#3.3).

### Explore and Visualization Plugins
The Explore interface is the primary tool for building charts. It uses a dynamic "Control Panel" system where chart plugins define their own configuration UI.
- **Plugin Architecture:** Visualization types are registered as independent packages, such as `@superset-ui/plugin-chart-echarts` [superset-frontend/plugins/plugin-chart-echarts/package.json:2-4]() and `@superset-ui/plugin-chart-table` [superset-frontend/plugins/plugin-chart-table/package.json:2-4](). Other examples include `@superset-ui/plugin-chart-pivot-table` [superset-frontend/plugins/plugin-chart-pivot-table/package.json:2-4]() and `@superset-ui/plugin-chart-point-cluster-map` [superset-frontend/plugins/plugin-chart-point-cluster-map/package.json:2-4]().
- **Data Pipeline:** Plugins like Handlebars allow users to write custom templates to render data [superset-frontend/plugins/plugin-chart-handlebars/package.json:2-4]().

For details, see [Chart Plugins and Visualization](#3.6) and [Explore Interface and Chart Builder](#3.7).

---

## State Management and Data Flow

Superset uses **Redux** for global state management. The `RightMenu` component demonstrates how the frontend consumes state for user permissions, feature flags, and navigation [superset-frontend/src/features/home/RightMenu.tsx:143-158]().

### UI State and API Bridge
```mermaid
graph LR
    subgraph "UI Component Space"
        RightMenuComp["RightMenu.tsx"]
        SubMenuComp["SubMenu.tsx"]
    end

    subgraph "Redux State Space"
        StateUser["state.user"]
        StateCommon["state.common.conf"]
        StateDash["state.dashboardInfo"]
    end

    subgraph "API Space"
        SClient["SupersetClient"]
        ExtReg["getExtensionsRegistry()"]
    end

    RightMenuComp --> StateUser
    RightMenuComp --> StateCommon
    RightMenuComp --> SClient
    RightMenuComp --> ExtReg
    SubMenuComp --> StateDash
```
Sources: [superset-frontend/src/features/home/RightMenu.tsx:143-158](), [superset-frontend/src/features/home/RightMenu.tsx:181-205]()

**Permissions and Access:**
The frontend checks for permissions like `can_sqllab` or `can_write` on `Dashboard` to toggle UI elements like the "Connect database" or "Create dataset" buttons [superset-frontend/src/features/home/RightMenu.tsx:166-170]().

---

## Build and Development Tooling

The frontend uses **Webpack** for bundling and **Lerna** for monorepo versioning and publishing.

- **Build Scripts:** `npm run build` for production and `npm run dev-server` for local development [superset-frontend/package.json:41-53]().
- **Testing:** Uses **Jest** for unit tests [superset-frontend/package.json:50-51]() and **Playwright** for end-to-end testing [superset-frontend/package.json:75-79]().
- **Code Quality:** Enforced via **oxlint** for fast linting [superset-frontend/package.json:56-59]() and **TypeScript** for static type checking [superset-frontend/package.json:89]().
- **Plugins:** Specific scripts exist for building and versioning plugins [superset-frontend/package.json:67-74]().

For details, see [Build System and Monorepo](#3.1).
Sources: [superset-frontend/package.json:39-92]()

---

