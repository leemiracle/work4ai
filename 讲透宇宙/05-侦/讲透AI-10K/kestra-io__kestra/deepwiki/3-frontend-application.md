<!-- source: DeepWiki mcp.deepwiki.com · repo kestra-io/kestra · page 3 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/.gitignore](ui/.gitignore)
- [ui/.storybook/main.ts](ui/.storybook/main.ts)
- [ui/eslint.config.js](ui/eslint.config.js)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/packages/design-system/package.json](ui/packages/design-system/package.json)
- [ui/packages/hey-api-plugin/.gitignore](ui/packages/hey-api-plugin/.gitignore)
- [ui/packages/hey-api-plugin/README.md](ui/packages/hey-api-plugin/README.md)
- [ui/packages/hey-api-plugin/package.json](ui/packages/hey-api-plugin/package.json)
- [ui/packages/hey-api-plugin/src/config.ts](ui/packages/hey-api-plugin/src/config.ts)
- [ui/packages/hey-api-plugin/src/errors.ts](ui/packages/hey-api-plugin/src/errors.ts)
- [ui/packages/hey-api-plugin/src/index.ts](ui/packages/hey-api-plugin/src/index.ts)
- [ui/packages/hey-api-plugin/src/runtime.ts](ui/packages/hey-api-plugin/src/runtime.ts)
- [ui/packages/kestra-sdk/package.json](ui/packages/kestra-sdk/package.json)
- [ui/packages/kestra-sdk/src/client-facade.ts](ui/packages/kestra-sdk/src/client-facade.ts)
- [ui/packages/kestra-sdk/src/index.ts](ui/packages/kestra-sdk/src/index.ts)
- [ui/packages/slot-contracts/package.json](ui/packages/slot-contracts/package.json)
- [ui/packages/topology/package.json](ui/packages/topology/package.json)
- [ui/src/App.vue](ui/src/App.vue)
- [ui/src/components/dashboard/components/Header.vue](ui/src/components/dashboard/components/Header.vue)
- [ui/src/components/executions/overview/Overview.vue](ui/src/components/executions/overview/Overview.vue)
- [ui/src/components/layout/SideBar.vue](ui/src/components/layout/SideBar.vue)
- [ui/src/components/layout/TopNavBar.vue](ui/src/components/layout/TopNavBar.vue)
- [ui/src/components/settings/components/block/Block.vue](ui/src/components/settings/components/block/Block.vue)
- [ui/src/override/components/LeftMenu.vue](ui/src/override/components/LeftMenu.vue)
- [ui/src/override/components/layout/DefaultLayout.vue](ui/src/override/components/layout/DefaultLayout.vue)
- [ui/tests/storybook/components/logs/LogLine.stories.jsx](ui/tests/storybook/components/logs/LogLine.stories.jsx)
- [ui/tests/storybook/layout/SideBar.stories.jsx](ui/tests/storybook/layout/SideBar.stories.jsx)
- [ui/tsconfig.json](ui/tsconfig.json)
- [ui/vite.config.js](ui/vite.config.js)
- [ui/vitest.config.js](ui/vitest.config.js)

</details>



The Kestra frontend is a modern, reactive single-page application (SPA) built with **Vue.js 3**, **TypeScript**, and powered by the **Vite** build tool. It provides a comprehensive and extensible user interface for the Kestra workflow orchestration platform, offering functionality such as real-time execution monitoring, a high-performance YAML editor, dynamic dashboards, and administrative settings.

This page presents a high-level overview of the frontend architecture, the main component organization, and key UI patterns. It links to detailed child pages for each major subsystem, facilitating a modular and maintainable documentation structure.

---

## Application Architecture

Kestra's frontend employs a modular architecture emphasizing separation of concerns between core application logic, state management, UI components, layout, and theme configuration. The UI is constructed using Vue 3's Composition API with **Pinia** stores for centralized state management. It uses **Vue Router** for navigation and route-based access control.

```mermaid
graph TB
    subgraph "Bootstrap & Entry Point"
        index["index.html"]
        main["src/main.js"]
        app["src/App.vue"]
    end

    subgraph "State Management"
        pinia["Pinia Stores (useCoreStore, useApiStore, useDocStore, etc.)"]
        apiClient["Axios API Client"]
        i18n["vue-i18n Translation System"]
    end

    subgraph "UI Framework & Components"
        elementPlus["Element Plus (UI component library)"]
        designSystem["@kestra-io/design-system (custom UI components)"]
        monacoEditor["Monaco Editor (YAML editor integration)"]
        topology["@kestra-io/topology (flow visualization)"]
        styles["SCSS Theming / Global Styles"]
    end

    index --> main
    main --> app
    app --> pinia
    app --> apiClient
    app --> i18n
    app --> elementPlus
    designSystem --> elementPlus
    styles --> designSystem
    app --> monacoEditor
    app --> topology
```

Sources: [ui/src/App.vue:1-53](), [ui/package.json:31-123](), [ui/package-lock.json:51-75]()

---

## Technology Stack Summary

| Layer                  | Technology                                      | Purpose                                           |
|------------------------|------------------------------------------------|--------------------------------------------------|
| Framework              | Vue.js 3.5                                     | Component-based reactive UI framework            |
| State Management       | Pinia 3.0                                      | Modular and composable centralized stores        |
| Routing                | Vue Router 5.1                                 | Route navigation and guards                       |
| UI Library             | Element Plus 2.13                              | Rich UI components based on Vue                   |
| Custom UI Components   | @kestra-io/design-system                        | Kestra-styled UI abstractions over Element Plus  |
| Editor                 | Monaco Editor 0.56 + monaco-yaml 5.5.1         | High-performance YAML editing and validation      |
| Visualization          | @kestra-io/topology + ECharts 6.1              | Flow topology graphs and dashboards charts        |
| Localization           | vue-i18n 11.4                                  | Internationalization and translations             |
| Build & Dev Tools      | Vite 8.1 + TypeScript + ESLint + Vitest         | Fast compilation, linting, and testing           |

Sources: [ui/package.json:30-131](), [ui/packages/design-system/package.json:2-63](), [ui/packages/topology/package.json:2-23]()

---

## Component and State Structure

At the core of the frontend lies the `App.vue` component, which manages the global application shell including navigation bars, layout containers, error displays, modals, and initialization of global resources.

`App.vue` integrates several Pinia stores:

- `useCoreStore` – handles core app state like messages and loading status.
- `useApiStore` – manages API communication and data feeds.
- `useDocStore` – provides documentation resources and URL templates.
- `useLayoutStore` – manages UI layout preferences and environment metadata.
- `useMiscStore` – environment config, theme cycling, and auth helpers.

This modular store pattern allows for fine-grained reactivity and separation of concerns.

```mermaid
graph LR
    subgraph "Global State (Pinia Stores)"
        core["useCoreStore"]
        api["useApiStore"]
        doc["useDocStore"]
        layout["useLayoutStore"]
        misc["useMiscStore"]
    end
    
    app["App.vue (root component)"]
    
    core --> app
    api --> app
    doc --> app
    layout --> app
    misc --> app
```

Sources: [ui/src/App.vue:19-126]()

---

## UI Patterns and Layout

Kestra's UI adopts a layered layout system coordinated by `App.vue`:

- **Top Navigation Bar (`AppTopNavBar.vue`)**: Provides global navigation controls.
- **Side Bar / Left Menu (`SideBar.vue` and `LeftMenu.vue`)**: Collapsible and customizable menu navigation, with favorites and contextual actions.
- **Content Area**: Dynamic content rendered via Vue Router `<router-view>` inside layouts.
- **Overlays and Dialogs**: Modals for unsaved changes, onboarding tours, and drill-down details managed by respective components.

The layout components utilize Kestra's design system and integrate accessibility and responsiveness via VueUse composables and CSS.

```mermaid
graph TD
    App["App.vue"]
    TopNavBar["AppTopNavBar.vue"]
    SideBar["SideBar.vue & LeftMenu.vue"]
    Content["Dynamic router-view content"]
    Overlay["Dialogs & Overlays (UnsavedChangesDialog, TourOverlay)"]

    App --> TopNavBar
    App --> SideBar
    App --> Content
    App --> Overlay
```

Sources: [ui/src/App.vue:5-16](), [ui/src/components/layout/SideBar.vue:1-75](), [ui/src/override/components/LeftMenu.vue:1-54]()

---

## Subsystems and Navigation to Child Pages

The frontend is split into specialized subsystems, each with detailed documentation as child pages:

| Subsystem                  | Description                                                                                             | Link    |
|----------------------------|-----------------------------------------------------------------------------------------------------|---------|
| Application Foundation     | `App.vue` lifecycle, routing system (`routes.js`), Pinia architecture, initialization and auth flow.| [3.1]   |
| Code Editor System         | Monaco Editor integration for YAML, syntax highlighting, content widgets, topology interaction.       | [3.2]   |
| Flow and Execution Views   | List views for Flows and Executions, data tables with filtering and bulk actions.                      | [3.3]   |
| Execution Monitoring       | Real-time tabs for execution details; Topology, Gantt charts, logs, metrics, with SSE updates.        | [3.4]   |
| Input Forms and Validation | Dynamic form generation using Element Plus, client and server validation, file input handling.        | [3.5]   |
| Flow Creation and Playground| Flow creation workflow, blueprint integration, execution playground for testing flows.               | [3.6]   |
| Settings and Configuration | User preferences, namespace defaults, save confirmation flows.                                       | [3.7]   |
| Filtering and Search       | QueryFilter system with URL persistence, comparator types, and legacy parameter migration.            | [3.8]   |
| Markdown Rendering         | Markdown component with syntax highlighting and rich rendering, for documentation and descriptions.   | [3.9]   |
| Internationalization      | Translation file structure, vue-i18n integration, domain-organized keys, translation automation.       | [3.10]  |
| Dashboard and Analytics    | Configurable dashboards with charts (time series, bar, pie), YAML-driven layouts, REST API controller.| [3.11]  |
| Navigation and Layout      | TopNavBar, SideBar, documentation browser, plugin docs viewer, dark/light theme handling.             | [3.12]  |
| AI Copilot Integration     | AI-assisted YAML generation and editing workflows integrated into the editor environment.             | [3.13]  |

Each child page delves into technical specifics such as component hierarchies, composables, store usage, and additional integrations.

---

## Bridging Natural Language Concepts to Code Entities

### UI Subsystems to Code Entities

```mermaid
graph LR
    subgraph UI Subsystems
        AF["Application Foundation"]
        CES["Code Editor System"]
        FV["Flow and Execution Views"]
        EM["Execution Monitoring"]
        IFV["Input Forms & Validation"]
        FCP["Flow Creation & Playground"]
        SC["Settings & Configuration"]
        FS["Filtering & Search"]
        MR["Markdown Rendering"]
        I18N["Internationalization"]
        DA["Dashboard & Analytics"]
        NL["Navigation & Layout"]
        AI["AI Copilot Integration"]
    end

    subgraph Code Entities
        APP["src/App.vue"]
        ROUTES["src/router/routes.js"]
        PINIA["src/stores/*"]
        MONACO["src/components/editor/MonacoEditor.vue"]
        DATA_TABLE["src/components/DataTable.vue"]
        EXEC_ROOT["src/components/executions/ExecutionRoot.vue"]
        INPUT_FORM["src/components/inputs/InputsForm.vue"]
        FLOW_CREATE["src/components/flows/FlowCreate.vue"]
        BASIC_SETTINGS["src/components/settings/BasicSettings.vue"]
        QUERY_FILTER["src/utils/QueryFilter.ts"]
        MARKDOWN["src/components/Markdown.vue"]
        I18N_FILES["src/locales/*.json"]
        DASHBOARD["src/components/dashboard/Dashboard.vue"]
        NAV_LAYOUT["src/components/layout/TopNavBar.vue, SideBar.vue"]
        AI_COMPONENTS["src/components/ai/AiCopilot.vue"]
    end
    
    AF --> APP
    AF --> ROUTES
    AF --> PINIA

    CES --> MONACO

    FV --> DATA_TABLE

    EM --> EXEC_ROOT

    IFV --> INPUT_FORM

    FCP --> FLOW_CREATE

    SC --> BASIC_SETTINGS

    FS --> QUERY_FILTER

    MR --> MARKDOWN

    I18N --> I18N_FILES

    DA --> DASHBOARD

    NL --> NAV_LAYOUT

    AI --> AI_COMPONENTS
```

Sources: [ui/src/App.vue:1-126](), [ui/src/components/executions/overview/Overview.vue:1-56](), [ui/src/components/layout/SideBar.vue:1-75]()

---

## Summary

The Kestra frontend application is a sophisticated Vue.js SPA designed for comprehensive workflow orchestration user experiences. It is architected to be modular, reactive, and extendable, balancing a rich UI component set with configurable state management and routing. Its integration of powerful tools like Monaco Editor and flow topology visualization empower users to build, monitor, and operate workflows efficiently.

For in-depth technical information, visit the child pages dedicated to each major subsystem:

- [Application Foundation](#3.1)
- [Code Editor System](#3.2)
- [Flow and Execution Views](#3.3)
- [Execution Monitoring](#3.4)
- [Input Forms and Validation](#3.5)
- [Flow Creation and Playground](#3.6)
- [Settings and Configuration](#3.7)
- [Filtering and Search](#3.8)
- [Markdown Rendering](#3.9)
- [Internationalization](#3.10)
- [Dashboard and Analytics](#3.11)
- [Navigation and Layout](#3.12)
- [AI Copilot Integration](#3.13)

---

Sources:  
[ui/src/App.vue:1-126](),  
[ui/package.json:31-123](),  
[ui/package-lock.json:51-75](),  
[ui/src/components/layout/SideBar.vue:1-75](),  
[ui/src/override/components/LeftMenu.vue:1-54](),  
[ui/src/components/executions/overview/Overview.vue:1-56](),  
[ui/packages/design-system/package.json:2-63](),  
[ui/packages/topology/package.json:2-23]()

---

