# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [contrib/deployment.rst](contrib/deployment.rst)
- [docs/conf.py](docs/conf.py)
- [docs/development.rst](docs/development.rst)
- [docs/index.rst](docs/index.rst)
- [docs/usage.rst](docs/usage.rst)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [src/fava/__init__.py](src/fava/__init__.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Fava is a web interface for Beancount, a command-line double-entry accounting system based on plain text files. Fava translates the raw data from Beancount files into an interactive web experience, offering visualizations, reports, and editing capabilities.

This page provides a technical introduction to Fava's architecture, core components, and data flow. It serves as the entry point for developers to understand the system's design.

- **Frontend**: Svelte/TypeScript application.
- **Backend**: Flask/Python application interfacing with `beancount`.
- **Data Source**: Plain-text `.beancount` files.

## High-Level Architecture

Fava follows a client-server model. The backend handles the heavy lifting of parsing Beancount files and managing the accounting logic, while the frontend provides a reactive interface.

### System Diagram

```mermaid
graph TB
    User([User]) --> Browser["Web Browser"]
    Browser <--> Frontend["Frontend (Svelte/TS)"]
    Frontend <--> API["JSON API (Flask Blueprint)"]
    
    subgraph "Backend (Python)"
        API <--> Ledger["FavaLedger"]
        Ledger <--> Watcher["Watcher (watchfiles)"]
        Ledger <--> Ext["ExtensionModule"]
        Ledger <--> Charts["ChartModule"]
    end
    
    Ledger <--> Beancount["Beancount Core / Files"]
    Watcher -.->|"watches"| Beancount
```
Sources: [src/fava/application.py:475-491](), [src/fava/core/__init__.py:204-301](), [frontend/package.json:47-74]()

## Core Components

### Backend: FavaLedger
The `FavaLedger` class in `src/fava/core/__init__.py` is the central coordinator. It maintains the state of the loaded Beancount file and provides access to sub-modules for specific tasks.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Ledger Core** | `FavaLedger` | Loads files, maintains `all_entries`, and manages the lifecycle. |
| **Filtered View** | `FilteredLedger` | A read-only view of the ledger data after applying user filters. |
| **File Watcher** | `Watcher` | Uses `watchfiles` to detect changes on disk and trigger reloads. |
| **API** | `json_api` | Flask Blueprint handling JSON requests from the frontend. |

Sources: [src/fava/core/__init__.py:204-301](), [src/fava/core/__init__.py:94-203](), [pyproject.toml:44-45]()

### Frontend: Svelte & D3
The frontend is a modern single-page application (SPA) built with Svelte 5. It uses D3.js for complex financial visualizations and CodeMirror 6 for the ledger editor.

```mermaid
graph LR
    subgraph "Frontend Architecture"
        Main["main.ts"] --> App["App.svelte"]
        App --> Router["Router"]
        App --> Stores["Svelte Stores"]
        Router --> Views["Report Views"]
        Views --> Components["UI Components"]
        Components --> Charts["D3 Charts"]
        Components --> Editor["CodeMirror Editor"]
    end
```
Sources: [frontend/package.json:1-74](), [CHANGES:42-43](), [Makefile:129-131]()

## Data Flow: Natural Language to Code Entity Space

Understanding how a user action translates into code execution is critical for development.

### The Request-Response Cycle (API)
When a user requests a report (e.g., "Balance Sheet"), the frontend invokes the API client, which calls a Flask route decorated with `@api_endpoint`.

```mermaid
sequenceDiagram
    participant FE as Frontend (Svelte)
    participant API as JSON API (json_api.py)
    participant Ledger as FavaLedger (core/__init__.py)
    participant Bean as Beancount Core

    FE->>API: GET /api/ledger-data
    API->>Ledger: ledger.load_file()
    Ledger->>Bean: loader.load_file()
    Bean-->>Ledger: entries, options, errors
    Ledger-->>API: Data Object
    API-->>FE: JSON Response
```
Sources: [src/fava/json_api.py:232-266](), [src/fava/core/__init__.py:337-343]()

### File Change Detection
Fava ensures the UI stays in sync with the underlying text files.

```mermaid
graph TD
    File["*.beancount"] -- "Modified on disk" --> Watcher["Watcher (core/watcher.py)"]
    Watcher -- "check()" --> Ledger["FavaLedger.changed()"]
    Ledger -- "load_file()" --> App["Flask App Reloads"]
```
Sources: [src/fava/core/__init__.py:293-301](), [pyproject.toml:44-45]()

## Development & Build System

Fava uses a dual-language build process:
- **Python**: Managed via `uv`. The project defines dependencies and build hooks in `pyproject.toml` and `hatch_build.py`.
- **Frontend**: Managed via `npm` and built using `esbuild`. The `Makefile` orchestrates these two worlds.

| Task | Command | Code Reference |
| :--- | :--- | :--- |
| **Install Dev Env** | `make dev` | [Makefile:18-22]() |
| **Build Frontend** | `npm run build` | [frontend/package.json:7]() |
| **Run Tests** | `make test` | [Makefile:65-75]() |
| **Type-check (Py)** | `make mypy` | [Makefile:60-62]() |

Sources: [Makefile:1-146](), [pyproject.toml:98-100](), [hatch_build.py:1-20]()

## Extensibility

Fava is designed to be extended without modifying the core.
- **Extensions**: Python classes inheriting from `FavaExtensionBase` can hook into the ledger lifecycle (e.g., `after_insert_entry`) or provide custom API endpoints.
- **Custom Reports**: Extensions can serve custom HTML templates or frontend code.

Sources: [src/fava/help/extensions.md:1-23]()

## Summary of Configuration

Fava leverages the Beancount `custom` directive for configuration. Users add `fava-option` entries directly to their ledger files.

```beancount
2024-01-01 custom "fava-option" "language" "de"
2024-01-01 custom "fava-option" "default-file" "2024.beancount"
```

The backend parses these in `FavaLedger` to customize behavior such as interface language, fiscal year calculations, and entry insertion points.

Sources: [src/fava/help/options.md:1-49]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [src/fava/application.py](src/fava/application.py)
- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/query_shell.py](src/fava/core/query_shell.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/ext/__init__.py](src/fava/ext/__init__.py)
- [tests/test_application.py](tests/test_application.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_core_budgets.py](tests/test_core_budgets.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of Fava's architecture, explaining how frontend and backend components interact to create a web interface for Beancount. For more details about specific frontend components, see [Frontend System](#2.1), and for backend details, see [Backend System](#2.2).

## High-Level Architecture

```mermaid
graph TB
    User(["User"]) --> WebBrowser["Web Browser"]
    WebBrowser <--> FavaFlask["Flask App"]
    
    subgraph "Backend (Python/Flask)"
        FavaFlask --> LedgerLoader["_LedgerSlugLoader"]
        LedgerLoader --> FavaLedger["FavaLedger"]
        FavaLedger --> FilteredLedger["FilteredLedger"]
        FavaLedger --> BeancountFiles[("Beancount Files")]
        FavaLedger --> Modules["FavaLedger Modules"]
        FavaFlask --> JsonAPI["json_api Blueprint"]
        FavaFlask --> Templates["Jinja2 Templates"]
    end
    
    subgraph "Frontend (Svelte/TypeScript)"
        WebBrowser --> SvelteApp["Svelte Application"]
        SvelteApp --> Router["Router"]
        SvelteApp --> Stores["Svelte Stores"]
        SvelteApp --> Components["Svelte Components"]
    end
    
    JsonAPI <--> SvelteApp
```

Fava's architecture consists of:

1.  A **Python/Flask backend** that loads and processes Beancount files using the `FavaLedger` class [src/fava/core/__init__.py:103]().
2.  A **Svelte/TypeScript frontend** built with `esbuild` [frontend/package.json:33]() that renders the user interface.
3.  A **JSON API** [src/fava/json_api.py:54]() that enables communication between the two via a dedicated Flask Blueprint.

Sources: [src/fava/application.py:32-54](), [src/fava/core/__init__.py:1-103](), [frontend/package.json:7-12]()

## Application Initialization

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "create_app()"
    participant Loader as "_LedgerSlugLoader"
    participant Ledger as "FavaLedger"
    participant Frontend as "frontend/src/main.ts"
    
    User->>App: Start application via fava.cli:main
    App->>Loader: Create _LedgerSlugLoader
    Note over Loader: Lazily loads ledgers<br>as needed
    Loader->>Ledger: Instantiate FavaLedger
    Ledger->>Ledger: load_file()
    App->>App: Register json_api Blueprint
    App->>App: Setup jinja_options
    App-->>User: Serve initial HTML (_layout.html)
    User->>Frontend: Execute compiled app.js
    Frontend->>Frontend: Initialize stores (ledgerData)
    Frontend->>Frontend: initRouter()
    Frontend->>Frontend: pollForChanges()
```

Fava initialization begins with the `create_app()` function [src/fava/application.py:478](). It creates a Flask application configured with:

1.  A `_LedgerSlugLoader` [src/fava/application.py:106]() that manages `FavaLedger` instances for each file provided in `BEANCOUNT_FILES`.
2.  Routes for different report pages defined in `CLIENT_SIDE_REPORTS` [src/fava/application.py:71-86]().
3.  The `json_api` blueprint [src/fava/json_api.py:54]() for data exchange.
4.  Template configuration for Jinja2 [src/fava/application.py:219-223]().

The frontend initializes from `main.ts`, which sets up Svelte stores, initializes the router for client-side navigation, and starts polling for file changes [frontend/src/main.ts:102-140]().

Sources: [src/fava/application.py:106-173](), [src/fava/application.py:478-491](), [frontend/src/main.ts:1-140]()

## Core Backend Components

### FavaLedger and FilteredLedger

```mermaid
classDiagram
    class FavaLedger {
        +all_entries: Sequence[Directive]
        +options: BeancountOptions
        +fava_options: FavaOptions
        +prices: FavaPriceMap
        +charts: ChartModule
        +file: FileModule
        +watcher: Watcher
        +load_file()
    }
    
    class FilteredLedger {
        +entries: Sequence[Directive]
        +ledger: FavaLedger
        +date_range: DateRange
        +root_tree: Tree
        +interval_ranges(interval)
    }
    
    FavaLedger --> FilteredLedger : creates via get_filtered()
    FavaLedger --> ChartModule : contains
    FavaLedger --> Watcher : uses for change detection
```

The `FavaLedger` class is the central data coordinator [src/fava/core/__init__.py:103](). It manages the lifecycle of Beancount data, including loading, monitoring via a `Watcher` [src/fava/core/watcher.py](), and exposing functional modules like `ChartModule` [src/fava/core/charts.py:99]().

The `FilteredLedger` class provides a specific view of the data, applying `AccountFilter`, `TimeFilter`, and `AdvancedFilter` to the full entry list [src/fava/core/__init__.py:146-152]().

Sources: [src/fava/core/__init__.py:103-204](), [src/fava/core/charts.py:99-112]()

### JSON API

The backend exposes data through a JSON API. It uses a custom `FavaJSONProvider` [src/fava/core/charts.py:71]() to handle Beancount-specific types like `Decimal` and `date`. The API provides endpoints for ledger data, queries, and file modifications.

Sources: [src/fava/json_api.py:54-70](), [src/fava/core/charts.py:71-81]()

## Core Frontend Components

### Svelte Store System

Fava uses Svelte stores to manage global state. The `ledgerData` store is the primary source of truth, populated from the backend's JSON response [frontend/src/stores/index.ts:18](). Derived stores track specific state like the current `fava_options` [frontend/src/stores/index.ts:31]() and `accounts` [frontend/src/stores/index.ts:35]().

Sources: [frontend/src/stores/index.ts:1-57]()

### Router and Navigation

The frontend `Router` intercepts link clicks to enable single-page application (SPA) behavior [frontend/src/router.ts:41](). It updates the browser history and fetches only the necessary page content, often updating a specific `<article>` element in the DOM.

Sources: [frontend/src/router.ts:175-253]()

## Build and Development

Fava uses a `Makefile` to coordinate the build process [Makefile:1]().
- **Frontend**: Compiled using `npm run build` [Makefile:9](), which invokes `node build.ts` [frontend/package.json:7]().
- **Backend**: Managed with `uv` and `hatchling` [pyproject.toml:98-100]().
- **Change Detection**: The backend uses `watchfiles` to monitor source changes during development [pyproject.toml:44]().

Sources: [Makefile:1-15](), [pyproject.toml:98-130](), [frontend/package.json:1-12]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/build.ts](frontend/build.ts)
- [frontend/src/api/index.ts](frontend/src/api/index.ts)
- [frontend/src/api/validators.ts](frontend/src/api/validators.ts)
- [frontend/src/app.ts](frontend/src/app.ts)
- [frontend/src/helpers.ts](frontend/src/helpers.ts)
- [frontend/src/reports/editor/Editor.svelte](frontend/src/reports/editor/Editor.svelte)
- [frontend/src/reports/import/FileList.svelte](frontend/src/reports/import/FileList.svelte)
- [frontend/src/reports/import/Import.svelte](frontend/src/reports/import/Import.svelte)
- [frontend/src/reports/import/ImportFileUpload.svelte](frontend/src/reports/import/ImportFileUpload.svelte)
- [frontend/src/reports/query/Query.svelte](frontend/src/reports/query/Query.svelte)
- [frontend/src/reports/query/QueryBox.svelte](frontend/src/reports/query/QueryBox.svelte)
- [frontend/src/reports/routes.ts](frontend/src/reports/routes.ts)
- [frontend/src/router.ts](frontend/src/router.ts)
- [frontend/src/sidebar/index.ts](frontend/src/sidebar/index.ts)
- [frontend/src/stores/index.ts](frontend/src/stores/index.ts)
- [frontend/src/stores/url.ts](frontend/src/stores/url.ts)
- [frontend/src/svelte-custom-elements.ts](frontend/src/svelte-custom-elements.ts)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [src/fava/internal_api.py](src/fava/internal_api.py)
- [src/fava/templates/_layout.html](src/fava/templates/_layout.html)

</details>



## Purpose and Scope

This document describes Fava's frontend architecture, which is built with Svelte and TypeScript. The frontend serves as the user interface for Fava, providing an interactive single-page application (SPA) experience for working with Beancount files. This page covers the frontend's architecture, build system, key components, and how it bridges to the backend-rendered layout.

## Architecture Overview

Fava's frontend is a single-page application (SPA) that communicates with the Flask backend through a JSON API. It adopts a component-based architecture with Svelte as the UI framework. The system implements custom browser routing to load content dynamically by replacing the `<article>` contents of the backend-rendered layout.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AppEntry["App Entry Point"]
        StateMgmt["State Management"]
        RoutingSystem["Routing System"]
        Bridge["Backend Bridge"]
    end

    subgraph "Code Entity Space"
        AppEntry --- app_ts["frontend/src/app.ts"]
        StateMgmt --- stores_index["frontend/src/stores/index.ts"]
        RoutingSystem --- router_ts["frontend/src/router.ts"]
        Bridge --- custom_elements["frontend/src/svelte-custom-elements.ts"]
        Bridge --- layout_html["src/fava/templates/_layout.html"]
    end

    app_ts --> router_ts
    router_ts --> stores_index
    custom_elements --> stores_index
    layout_html -.-> |"contains"| custom_elements
```

Sources: [frontend/src/app.ts:1-20](), [frontend/src/router.ts:1-10](), [frontend/src/svelte-custom-elements.ts:1-20]()

## Build Process

Fava's frontend is built using `esbuild`, with TypeScript and Svelte preprocessing. The build system transforms all sources into bundled JavaScript and CSS files located in the Python package's static directory.

```mermaid
flowchart LR
    TS["TypeScript Files"] --> ESBuild["esbuild"]
    Svelte["Svelte Components"] --> SveltePlugin["esbuild-svelte"]
    SveltePlugin --> ESBuild
    CSS["CSS Files"] --> LightningCSS["lightningcss"]
    LightningCSS --> ESBuild
    
    ESBuild --> BundleJS["app.js"]
    ESBuild --> BundleCSS["app.css"]
    
    BundleJS --> StaticDir["src/fava/static/"]
    BundleCSS --> StaticDir
```

The build script `frontend/build.ts` configures the `esbuild` context, including plugins for Svelte and `lightningcss` to handle modern CSS features like `light-dark()` colors [frontend/build.ts:25-42](). It targets modern browsers including Chrome 110, Safari 16.4, and Firefox 121 [frontend/build.ts:17-17]().

Sources: [frontend/build.ts:1-96](), [frontend/tsconfig.json:1-26]()

## Core Systems

### Router and Navigation

The `Router` class in `frontend/src/router.ts` manages the application's lifecycle. It intercepts clicks on links to prevent full page reloads, instead fetching partial HTML content and updating the `<article>` element [frontend/src/router.ts:4-6]().

*   **Interrupt Handlers**: Allows components (like the Editor or Import report) to block navigation if there are unsaved changes [frontend/src/router.ts:170-189]().
*   **Loading State**: A `LoadingState` class tracks active asynchronous operations to show a global loading indicator [frontend/src/router.ts:69-108]().
*   **Route Rendering**: The router distinguishes between frontend-rendered routes (like the Editor) and standard backend-rendered reports [frontend/src/router.ts:218-240]().

Sources: [frontend/src/router.ts:121-240]()

### Store System (State Management)

Fava uses Svelte's `writable` and `derived` stores to manage global state. The primary data source is `ledger_data`, which is populated from the `ledger-data` script tag rendered by the backend [src/fava/templates/_layout.html:21-21]().

| Store | Description | Source |
| :--- | :--- | :--- |
| `ledger_data` | The base store containing all report-independent ledger data. | [frontend/src/stores/index.ts:11-11]() |
| `accounts` | Derived array of all account names in the ledger. | [frontend/src/stores/index.ts:25-25]() |
| `fava_options` | Derived store for Fava-specific configuration (e.g., `indent`). | [frontend/src/api/validators.ts:50-68]() |
| `errors` | Writable store containing Beancount errors. | [frontend/src/stores/index.ts:9-9]() |
| `current_url` | Writable store tracking the current `URL` object. | [frontend/src/router.ts:150-150]() |

Sources: [frontend/src/stores/index.ts:1-57](), [frontend/src/api/validators.ts:92-113]()

### Svelte Custom Elements Bridge

Fava bridges backend-rendered HTML and Svelte components using Custom Elements. This allows the Flask backend to render a report's skeleton while delegating complex interactive parts (like charts or trees) to Svelte.

```mermaid
sequenceDiagram
    participant HTML as "Backend HTML"
    participant CE as "SvelteCustomElement"
    participant Comp as "Svelte Component"

    HTML->>CE: DOM insertion of <fava-count type="charts">
    CE->>CE: connectedCallback()
    CE->>HTML: Query <script type="application/json">
    HTML-->>CE: JSON Data
    CE->>Comp: mount(Component, { props: validatedData })
    Note over CE, Comp: Component takes over the DOM node
```

The `SvelteCustomElement` class handles the lifecycle of these components [frontend/src/svelte-custom-elements.ts:83-121](). It uses `SvelteCustomElementComponent` to validate incoming JSON data against TypeScript interfaces before mounting [frontend/src/svelte-custom-elements.ts:23-56]().

Sources: [frontend/src/svelte-custom-elements.ts:1-121](), [src/fava/templates/_layout.html:17-23]()

## API Integration

The frontend interacts with the backend via a JSON API defined in `frontend/src/api/index.ts`. All API responses are validated at runtime using a custom validation library to ensure type safety between the Python backend and TypeScript frontend.

*   **Validators**: Defined in `frontend/src/api/validators.ts`, these schemas match the `msgspec.Struct` definitions in the backend [src/fava/internal_api.py:52-75]().
*   **Endpoints**: Wrapper functions like `get_ledger_data` and `put_source` handle the fetch logic and automatic `mtime` (modification time) updates for cache busting [frontend/src/api/index.ts:134-145]().

Sources: [frontend/src/api/index.ts:47-86](), [frontend/src/api/validators.ts:92-113](), [src/fava/internal_api.py:98-133]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/_ctx_globals_class.py](src/fava/_ctx_globals_class.py)
- [src/fava/application.py](src/fava/application.py)
- [src/fava/context.py](src/fava/context.py)
- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/query_shell.py](src/fava/core/query_shell.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/ext/__init__.py](src/fava/ext/__init__.py)
- [tests/test_application.py](tests/test_application.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_core_budgets.py](tests/test_core_budgets.py)
- [tests/test_core_fava_options.py](tests/test_core_fava_options.py)
- [tests/test_core_file.py](tests/test_core_file.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_util.py](tests/test_util.py)

</details>



The Backend System in Fava is a Flask-based WSGI application that loads and processes Beancount files, providing core functionality through several interconnected modules. It serves as the foundation of Fava, connecting the Beancount ledger data with the frontend interface via a JSON API.

## Architecture Overview

The backend is built around a main Flask application that manages one or more Beancount ledger instances. These ledgers are exposed through a RESTful interface, with various specialized modules handling different aspects of the accounting functionality.

### Backend System Components

```mermaid
classDiagram
    class FlaskApplication ["Flask Application"] {
        +create_app()
        +register_blueprint()
        +setup_template_config()
    }
    
    class LedgerSlugLoader ["_LedgerSlugLoader"] {
        +ledgers: List[FavaLedger]
        +ledgers_by_slug: Dict[str, FavaLedger]
        +load()
        +first_slug()
    }
    
    class FavaLedger ["FavaLedger"] {
        +all_entries: List[Directive]
        +options: BeancountOptions
        +fava_options: FavaOptions
        +load_file()
        +get_filtered()
    }
    
    class FilteredLedger ["FilteredLedger"] {
        +entries: List[Directive]
        +ledger: FavaLedger
        +date_range: DateRange
        +root_tree: Tree
    }
    
    class CoreModules ["Core Modules"] {
        +charts: ChartModule
        +file: FileModule
        +ingest: IngestModule
        +extensions: ExtensionModule
        +budgets: BudgetModule
    }
    
    FlaskApplication --> LedgerSlugLoader : "manages"
    LedgerSlugLoader --> FavaLedger : "contains"
    FavaLedger --> FilteredLedger : "creates"
    FavaLedger --> CoreModules : "has"
```

Sources: [src/fava/application.py:32-60](), [src/fava/application.py:106-173](), [src/fava/core/__init__.py:205-301](), [src/fava/core/__init__.py:103-203]()

## Application Initialization

The application is initialized using the `create_app` function, which sets up a Flask application with all necessary configurations, routes, and middleware.

```mermaid
flowchart TD
    create_app["create_app(files)"] --> flask["Create Flask application"]
    flask --> register_blueprint["Register json_api blueprint"]
    register_blueprint --> setup_templates["_setup_template_config()"]
    setup_templates --> setup_babel["Configure Babel for i18n"]
    setup_babel --> create_ledgers["Initialize _LedgerSlugLoader"]
    create_ledgers --> return_app["Return Flask app"]
```

Sources: [src/fava/application.py:478-491](), [src/fava/application.py:216-252]()

### Application Configuration

The Flask application is configured with:

1.  **Static files**: Serving assets from the `static` directory with cache-busting via `static_url` [src/fava/application.py:175-182]().
2.  **Template system**: Jinja2 templates with custom filters like `hash_entry` [src/fava/application.py:216-227]().
3.  **JSON Provider**: A custom `FavaJSONProvider` using `msgspec` for high-performance serialization of Beancount types [src/fava/core/charts.py:71-81]().
4.  **Request Lifecycle**: The `_before_request` handler ensures the ledger is loaded and handles file-watching updates [src/fava/application.py:260-286]().

## FavaLedger and FilteredLedger Classes

The core of Fava's backend is the `FavaLedger` class, which wraps a Beancount ledger and provides various methods and modules for interacting with it.

### FavaLedger

The `FavaLedger` class [src/fava/core/__init__.py:205]() is responsible for:
*   **Loading**: Parsing Beancount files using `load_uncached` [src/fava/core/__init__.py:314]().
*   **Module Management**: Initializing core modules like `ChartModule`, `FileModule`, and `ExtensionModule` [src/fava/core/__init__.py:259-278]().
*   **Watching**: Monitoring files for changes via a `Watcher` (e.g., `WatchfilesWatcher`) [src/fava/core/__init__.py:285-289]().

### FilteredLedger

The `FilteredLedger` class [src/fava/core/__init__.py:103]() provides a filtered view of the ledger data. It applies filters in a specific sequence:
1.  **Account Filter**: Using `AccountFilter` [src/fava/core/__init__.py:146-147]().
2.  **Advanced Filter**: Using `AdvancedFilter` for BQL-like expressions [src/fava/core/__init__.py:148-149]().
3.  **Time Filter**: Using `TimeFilter` to restrict date ranges [src/fava/core/__init__.py:150-153]().

## Request Processing Flow

Requests to the Fava backend go through multiple stages of processing, leveraging Flask's context globals `g` [src/fava/context.py:1-13]().

```mermaid
sequenceDiagram
    participant Browser
    participant Flask ["Flask (application.py)"]
    participant Ledger ["FavaLedger (core)"]
    participant API ["json_api (json_api.py)"]
    
    Browser->>Flask: HTTP Request (e.g., /api/journal)
    Flask->>Flask: _before_request()
    Flask->>Ledger: changed() check
    Note over Flask: Set g.ledger and g.filtered
    
    alt JSON API Request
        Flask->>API: Route to api_endpoint
        API->>Ledger: Access modules (e.g., ledger.file)
        Ledger-->>API: Return data
        API-->>Browser: JSON Response (via FavaJSONProvider)
    else HTML Report
        Flask->>Flask: render_template()
        Flask-->>Browser: HTML Response
    end
```

Sources: [src/fava/application.py:260-306](), [src/fava/core/__init__.py:343-350](), [src/fava/core/charts.py:71-81]()

## File Operations

File operations are handled through the `FileModule` class [src/fava/core/file.py:96](), which ensures data integrity during edits.

*   **Entry Slices**: Fava manipulates specific lines in the Beancount file using `get_entry_slice` and `save_entry_slice` [src/fava/core/file.py:156-189]().
*   **Concurrency**: When saving, Fava checks the `sha256sum` of the file to prevent overwriting external changes, raising `ExternallyChangedError` if they mismatch [src/fava/core/file.py:138-143]().
*   **Metadata**: The `insert_metadata` method allows adding keys to existing entries without manual editing [src/fava/core/file.py:150-155]().

Sources: [src/fava/core/file.py:96-278](), [src/fava/core/file.py:62-65]()

## FavaLedger Modules

The `FavaLedger` class uses a modular architecture:

| Module | Class | Purpose |
| :--- | :--- | :--- |
| **Charts** | `ChartModule` | Generates hierarchical data for sunbursts and treemaps [src/fava/core/charts.py:99](). |
| **File** | `FileModule` | Handles reading, writing, and formatting Beancount source files [src/fava/core/file.py:96](). |
| **Query** | `QueryShell` | Wraps `beanquery` to execute BQL queries via `FavaBQLShell` [src/fava/core/query_shell.py:160](). |
| **Budgets** | `BudgetModule` | Parses and calculates budget values from `custom "budget"` entries [src/fava/core/budgets.py:112](). |
| **Extensions** | `ExtensionModule` | Loads and manages `FavaExtensionBase` subclasses [src/fava/core/extensions.py:23](). |

Sources: [src/fava/core/__init__.py:259-278](), [src/fava/core/charts.py:99-101](), [src/fava/core/query_shell.py:79-88]()

## Extension System

The extension system allows developers to hook into the backend lifecycle by subclassing `FavaExtensionBase` [src/fava/ext/__init__.py:45]().

*   **Hooks**: Extensions can implement methods like `after_load_file`, `after_insert_entry`, and `before_request` [src/fava/ext/__init__.py:110-115]().
*   **Endpoints**: Using the `@extension_endpoint` decorator, extensions can expose custom URL routes [src/fava/ext/__init__.py:189-211]().
*   **Templates**: Extensions can provide their own Jinja2 templates by setting an `extension_dir` [src/fava/ext/__init__.py:97-108]().

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/core/extensions.py:23-45]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/json_api.py](src/fava/json_api.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_json_api.py](tests/test_json_api.py)

</details>



This page introduces the main functional components of Fava, focusing on the core subsystems that make up the application. For details on overall architecture, see [Core Architecture](#2), and for deeper dives into specific components, refer to the corresponding subpages ([Ledger System](#3.1), [Chart System](#3.2), etc.).

## Core Component Overview 

Fava is structured around several key components that work together to provide a web interface for Beancount accounting data. The following diagram shows the major components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        [FavaLedger]
        [FilteredLedger]
        [json_api]
        [FileModule]
        [ChartModule]
        [ExtensionModule]
        [Tree]
    end

    [FavaLedger] --> [FilteredLedger]
    [FavaLedger] --> [ChartModule]
    [FavaLedger] --> [FileModule]
    [FavaLedger] --> [ExtensionModule]
    [FavaLedger] --> [Tree]
    
    [json_api] <--> [FavaLedger]
    
    subgraph "Frontend Consumers"
        [BarChart.svelte]
        [LineChart.svelte]
        [HierarchyContainer.svelte]
        [Editor]
        [EntryForms]
    end
    
    [json_api] <--> [BarChart.svelte]
    [json_api] <--> [LineChart.svelte]
    [json_api] <--> [HierarchyContainer.svelte]
    [json_api] <--> [Editor]
    [json_api] <--> [EntryForms]
```

Sources: [src/fava/core/__init__.py:28-50](), [src/fava/json_api.py:72-88](), [src/fava/core/charts.py:99-112]()

## Ledger System

At the core of Fava is the ledger system, which manages Beancount data through two primary classes. For details, see [Ledger System](#3.1).

### FavaLedger

`FavaLedger` is the central component that loads, processes, and provides access to Beancount files. It initializes and coordinates all other modules.

Key responsibilities:
- Loading and parsing Beancount files via `load_uncached` [src/fava/beans/load.py:25]().
- Maintaining the list of all entries in `all_entries`.
- Managing file changes through the `Watcher` [src/fava/core/watcher.py:48-49]().

```mermaid
classDiagram
    class FavaLedger {
        +all_entries: Sequence[Directive]
        +options: BeancountOptions
        +fava_options: FavaOptions
        +charts: ChartModule
        +file: FileModule
        +extensions: ExtensionModule
        +watcher: Watcher
        +accounts: AccountDict
        +get_entry(entry_hash)
        +paths_to_watch()
    }
    
    FavaLedger --> FilteredLedger: creates
    FavaLedger --> ChartModule: has
    FavaLedger --> FileModule: has
    FavaLedger --> ExtensionModule: has
    FavaLedger --> AccountDict: has
```

Sources: [src/fava/core/__init__.py:205-301]()

### FilteredLedger

`FilteredLedger` provides a filtered view of the ledger data based on specific criteria like time period, account, or custom BQL-like filters.

Key responsibilities:
- Applying `AccountFilter`, `AdvancedFilter`, and `TimeFilter` to entries [src/fava/core/__init__.py:146-154]().
- Creating the `root_tree` for hierarchical reports [src/fava/core/__init__.py:193-195]().
- Providing interval-based data via `interval_ranges` [src/fava/core/__init__.py:204-220]().

Sources: [src/fava/core/__init__.py:103-203](), [src/fava/core/tree.py:111-125]()

## API and Routing System

Fava's API system bridges the Python backend with the Svelte frontend. For details, see [API and Routing](#3.5).

### JSON API

The `json_api` Blueprint provides endpoints that serve data to the frontend and handle requests for modifying the ledger.

Key features:
- `SuccessResponse` and `ErrorResponse` structures for consistent communication [src/fava/json_api.py:76-88]().
- Typed decoding of request bodies using `msgspec` [src/fava/json_api.py:223-236]().
- Internal API wrappers like `get_ledger_data` and `ChartApi` [src/fava/json_api.py:47-49]().

Sources: [src/fava/json_api.py:1-100](), [tests/test_json_api.py:125-220]()

## File and Data Management

Fava includes a robust system for managing Beancount files and their associated documents. For details, see [File and Data Management](#3.4).

### FileModule

The `FileModule` handles source file operations, including reading, writing, and entry manipulation.

Key capabilities:
- Saving and deleting entry slices [src/fava/core/file.py:17-41]().
- Inserting metadata and entries into the ledger files.
- Managing document uploads via `add_document` API [src/fava/json_api.py:392-425]().

Sources: [src/fava/core/file.py:96-278](), [src/fava/json_api.py:37-45]()

## Chart System

Fava provides rich visualization capabilities through its chart system. For details, see [Chart System](#3.2).

### Backend Chart Module

The `ChartModule` prepares data for various chart types like hierarchies, line charts, and bar charts. It uses `msgspec` for high-performance JSON serialization [src/fava/core/charts.py:57-68]().

```mermaid
classDiagram
    class ChartModule {
        +hierarchy(filtered, account_name, conversion)
        +interval_totals(filtered, interval, accounts, conversion)
        +linechart(filtered, account_name, conversion)
    }
    
    ChartModule --> DateAndBalance: produces
    ChartModule --> DateAndBalanceWithBudget: produces
```

Sources: [src/fava/core/charts.py:99-191]()

## Account and Tree System

Fava organizes financial data into hierarchical trees of accounts using the `Tree` and `TreeNode` classes.

Key features:
- Hierarchical representation of accounts using `TreeNode` [src/fava/core/tree.py:44-60]().
- Balance aggregation (individual vs. cumulative children balance) [src/fava/core/tree.py:55-57]().
- Serialization to `SerialisedTreeNode` for the frontend [src/fava/core/tree.py:32-42]().

```mermaid
classDiagram
    class Tree {
        +accounts: List[str]
        +insert(name, balance)
        +get(name, insert)
    }
    
    class TreeNode {
        +name: str
        +children: List[TreeNode]
        +balance: CounterInventory
        +balance_children: CounterInventory
        +serialise(conversion, prices, end)
    }
    
    Tree --> TreeNode: contains
```

Sources: [src/fava/core/tree.py:32-207]()

## Extension System

Fava is extensible through its extension system, which allows for custom functionality through hooks and reports. It is managed by the `ExtensionModule`. For more details, see [Extension System](#4).

Sources: [src/fava/core/extensions.py:34-100]()

## Component Interaction Example

To illustrate how these components interact, here's a typical flow for displaying a chart:

```mermaid
sequenceDiagram
    participant FE as "Frontend Svelte Component"
    participant API as "json_api.py"
    participant CM as "ChartModule"
    participant FL as "FilteredLedger"
    participant T as "Tree"

    FE->>API: GET /api/chart/hierarchy
    API->>CM: hierarchy(filtered, account, conv)
    CM->>FL: root_tree
    FL->>T: get(account_name)
    T-->>CM: TreeNode
    CM->>CM: serialise()
    CM-->>API: SerialisedTreeNode
    API-->>FE: JSON Response
```

Sources: [src/fava/json_api.py:545-653](), [src/fava/core/charts.py:102-112](), [src/fava/core/tree.py:61-99]()

## Summary

| Component | Primary Responsibility | Code Reference |
|-----------|------------------------|----------------|
| `FavaLedger` | Central data management | [src/fava/core/__init__.py:205]() |
| `FilteredLedger` | Data filtering and ranges | [src/fava/core/__init__.py:103]() |
| `json_api` | Backend-Frontend bridge | [src/fava/json_api.py:72]() |
| `FileModule` | Filesystem operations | [src/fava/core/file.py:96]() |
| `ChartModule` | Data visualization prep | [src/fava/core/charts.py:99]() |
| `Tree` | Account hierarchy | [src/fava/core/tree.py:111]() |

---

# Page: Ledger System

# Ledger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/beans/prices.py](src/fava/beans/prices.py)
- [src/fava/beans/str.py](src/fava/beans/str.py)
- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/accounts.py](src/fava/core/accounts.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/commodities.py](src/fava/core/commodities.py)
- [src/fava/core/conversion.py](src/fava/core/conversion.py)
- [src/fava/core/file.py](src/fava/core/file.py)
- [src/fava/core/inventory.py](src/fava/core/inventory.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/core/watcher.py](src/fava/core/watcher.py)
- [src/fava/plugins/link_documents.py](src/fava/plugins/link_documents.py)
- [src/fava/plugins/tag_discovered_documents.py](src/fava/plugins/tag_discovered_documents.py)
- [src/fava/util/sets.py](src/fava/util/sets.py)
- [tests/__snapshots__/test_json_api-test_api_context.json](tests/__snapshots__/test_json_api-test_api_context.json)
- [tests/__snapshots__/test_json_api-test_api_payee_transaction.json](tests/__snapshots__/test_json_api-test_api_payee_transaction.json)
- [tests/data/long-example.beancount](tests/data/long-example.beancount)
- [tests/test_beans.py](tests/test_beans.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_core_attributes.py](tests/test_core_attributes.py)
- [tests/test_core_charts.py](tests/test_core_charts.py)
- [tests/test_core_commodities.py](tests/test_core_commodities.py)
- [tests/test_core_query_shell.py](tests/test_core_query_shell.py)
- [tests/test_core_watcher.py](tests/test_core_watcher.py)
- [tests/test_util_sets.py](tests/test_util_sets.py)

</details>



The Ledger System is the core component of Fava that manages Beancount data. It provides mechanisms for loading, filtering, and accessing financial entries from Beancount files. This page explains the `FavaLedger` and `FilteredLedger` classes, which form the foundation of Fava's data handling capabilities, along with the entry filtering system that enables flexible data views.

For information about the Chart System that builds visualizations using this data, see [Chart System](#3.2). For details on file operations that modify the ledger data, see [File and Data Management](#3.4).

## Core Components

```mermaid
classDiagram
    class FavaLedger {
        +all_entries: List[Directive]
        +all_entries_by_type: EntriesByType
        +options: BeancountOptions
        +fava_options: FavaOptions
        +charts: ChartModule
        +file: FileModule
        +ingest: IngestModule
        +extensions: ExtensionModule
        +accounts: AccountDict
        +load_file()
        +get_filtered()
        +changed()
        +account_journal()
        +context()
    }
    
    class FilteredLedger {
        +entries: List[Directive]
        +ledger: FavaLedger
        +date_range: DateRange
        +root_tree: Tree
        +root_tree_closed: Tree
        +interval_ranges(interval)
        +prices(base, quote)
        +account_is_closed(account_name)
    }
    
    class EntryFilter {
        <<Abstract>>
        +apply(entries)
    }
    
    class AccountFilter {
        +account: str
        +apply(entries)
    }
    
    class TimeFilter {
        +date_range: DateRange
        +apply(entries)
    }
    
    class AdvancedFilter {
        +filter_string: str
        +apply(entries)
    }
    
    FavaLedger --> FilteredLedger: creates via get_filtered()
    FilteredLedger --> AccountFilter: uses
    FilteredLedger --> AdvancedFilter: uses
    FilteredLedger --> TimeFilter: uses
    EntryFilter <|-- AccountFilter: extends
    EntryFilter <|-- TimeFilter: extends
    EntryFilter <|-- AdvancedFilter: extends
```

Sources: [src/fava/core/__init__.py:103-203](), [src/fava/core/__init__.py:236-400](), [src/fava/core/filters.py:127]()

### FavaLedger

The `FavaLedger` class is the primary entry point for accessing Beancount data in Fava. It loads and manages all entries from Beancount files and provides methods to access and filter these entries. It acts as a central hub for various sub-modules.

#### Key Attributes:

- `all_entries`: A sequence of all Beancount directives loaded from the file [src/fava/core/__init__.py:246]().
- `all_entries_by_type`: Directives grouped by type (e.g., `Transaction`, `Price`, `Open`) using `group_entries_by_type` [src/fava/core/__init__.py:247]().
- `options`: Standard Beancount options dictionary [src/fava/core/__init__.py:248]().
- `fava_options`: Fava-specific options parsed from the ledger [src/fava/core/__init__.py:249]().
- **Sub-modules**:
  - `charts`: `ChartModule` for backend chart data generation [src/fava/core/__init__.py:269]().
  - `accounts`: `AccountDict` providing metadata and status for accounts [src/fava/core/__init__.py:270]().
  - `file`: `FileModule` for source file read/write operations [src/fava/core/__init__.py:276]().
  - `watcher`: `WatchfilesWatcher` (or basic `Watcher`) to detect filesystem changes [src/fava/core/__init__.py:257-260]().

#### Key Methods:

- `load_file()`: Triggers the loading of Beancount entries and re-initializes all sub-modules [src/fava/core/__init__.py:298-319]().
- `get_filtered(account, filter, time)`: Returns a cached `FilteredLedger` instance [src/fava/core/__init__.py:423-434]().
- `changed()`: Uses the `watcher` to check for external changes and reloads the file if necessary [src/fava/core/__init__.py:402-415]().
- `context(entry_hash)`: Provides the "context" for an entry, including the source slice and balances immediately before and after the entry [src/fava/core/__init__.py:528-575]().

Sources: [src/fava/core/__init__.py:236-623](), [src/fava/core/accounts.py:116-166]()

### FilteredLedger

The `FilteredLedger` class provides a specific view of the ledger data. It is short-lived compared to `FavaLedger` and is typically created per-request based on the current UI filters.

#### Data Filtering Logic:
Upon initialization, it applies three layers of filtering in sequence:
1. `AccountFilter`: Filters by the selected account [src/fava/core/__init__.py:146-147]().
2. `AdvancedFilter`: Applies complex queries (tags, metadata, etc.) [src/fava/core/__init__.py:148-149]().
3. `TimeFilter`: Constrains entries to a specific date range [src/fava/core/__init__.py:150-153]().

#### Key Properties:
- `root_tree`: A `Tree` object containing all filtered entries [src/fava/core/__init__.py:193-195]().
- `root_tree_closed`: A `Tree` where balances are capped based on Beancount options (used for balance sheets) [src/fava/core/__init__.py:198-202]().
- `entries_with_all_prices`: Includes all `Price` directives from the main ledger regardless of filters, useful for currency conversion in reports [src/fava/core/__init__.py:181-185]().

Sources: [src/fava/core/__init__.py:103-203](), [src/fava/core/tree.py:111-139]()

## Entry Filtering System

Fava implements a custom filtering engine to handle the specific needs of financial data.

```mermaid
flowchart TD
    Raw["FavaLedger.all_entries"] --> AF["AccountFilter"]
    AF --> AdvF["AdvancedFilter"]
    AdvF --> TF["TimeFilter"]
    TF --> Result["FilteredLedger.entries"]
    
    subgraph "Filter Implementation"
        AccountFilter -- "match account & children" --> EntryFilter
        AdvancedFilter -- "FQL-like grammar" --> EntryFilter
        TimeFilter -- "DateRange application" --> EntryFilter
    end
```

Sources: [src/fava/core/__init__.py:145-154](), [src/fava/core/filters.py:127]()

### Filter Types

| Filter | Class | Purpose | Source |
| :--- | :--- | :--- | :--- |
| **Account** | `AccountFilter` | Matches entries where any posting starts with the given account string. | [src/fava/core/filters.py:127]() |
| **Time** | `TimeFilter` | Parses natural language or ISO dates into `DateRange` objects. | [src/fava/core/filters.py:127]() |
| **Advanced** | `AdvancedFilter` | Parses complex strings for tags, links, metadata, and payee matches. | [src/fava/core/filters.py:127]() |

## Inventory and Conversion

Fava uses a specialized `CounterInventory` for performance, which is a faster alternative to Beancount's native `Inventory` class for the high-frequency balance calculations required by a web interface.

- `CounterInventory`: A mapping of `(currency, cost)` to `Decimal` amount [src/fava/core/inventory.py:125-133]().
- `SimpleCounterInventory`: A simpler mapping of `currency` (string) to `Decimal` amount, usually the result of a `reduce` operation [src/fava/core/inventory.py:87-88]().
- `Conversion`: A class (and helper `conversion_from_str`) that defines how inventories are transformed (e.g., `at_cost`, `at_value`, or to a specific currency like `USD`) [src/fava/core/conversion.py]().

Sources: [src/fava/core/inventory.py:87-215](), [src/fava/core/conversion.py:13-33]()

## Account Tree System

The `Tree` system organizes Beancount's flat list of entries into a hierarchical structure matching the account names.

### Tree Components
- `TreeNode`: Represents a single account node. It stores its own `balance` and a `balance_children` (cumulative) inventory [src/fava/core/tree.py:44-60]().
- `Tree`: A dictionary mapping account names to `TreeNode` objects. It handles the insertion of balances and propagation up the ancestor chain [src/fava/core/tree.py:111-175]().
- `SerialisedTreeNode`: A `msgspec.Struct` used to efficiently transfer the tree data to the frontend via JSON [src/fava/core/tree.py:32-42]().

### Net Profit Calculation
The `Tree.net_profit` method calculates the difference between Income and Expenses and inserts it as a virtual node in the tree, allowing reports to show net profit alongside standard accounts [src/fava/core/tree.py:204-229]().

Sources: [src/fava/core/tree.py:44-229]()

## Watcher Subsystem

To provide a reactive experience, Fava watches the underlying Beancount files and document directories for changes.

- `WatcherBase`: Abstract base class for watchers [src/fava/core/watcher.py:93-136]().
- `WatchfilesWatcher`: The modern implementation using the `watchfiles` library. It runs separate threads to recursively watch directories and non-recursively watch parent directories of source files (to handle "atomic saves" by editors) [src/fava/core/watcher.py:137-187]().
- `Watcher`: A fallback implementation that polls `mtime` for files and folders [src/fava/core/watcher.py:189-218]().

The `FavaLedger` calls `watcher.check()` during its `changed()` method, which is typically invoked at the start of every API request [src/fava/core/__init__.py:402-415]().

Sources: [src/fava/core/watcher.py:27-218](), [src/fava/core/__init__.py:257-260]()

---

# Page: Chart System

# Chart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/css/charts.css](frontend/css/charts.css)
- [frontend/src/charts/Axis.svelte](frontend/src/charts/Axis.svelte)
- [frontend/src/charts/BarChart.svelte](frontend/src/charts/BarChart.svelte)
- [frontend/src/charts/Brush.svelte](frontend/src/charts/Brush.svelte)
- [frontend/src/charts/Chart.svelte](frontend/src/charts/Chart.svelte)
- [frontend/src/charts/ChartLegend.svelte](frontend/src/charts/ChartLegend.svelte)
- [frontend/src/charts/ChartSwitcher.svelte](frontend/src/charts/ChartSwitcher.svelte)
- [frontend/src/charts/HierarchyContainer.svelte](frontend/src/charts/HierarchyContainer.svelte)
- [frontend/src/charts/Icicle.svelte](frontend/src/charts/Icicle.svelte)
- [frontend/src/charts/LineChart.svelte](frontend/src/charts/LineChart.svelte)
- [frontend/src/charts/ScatterPlot.svelte](frontend/src/charts/ScatterPlot.svelte)
- [frontend/src/charts/Sunburst.svelte](frontend/src/charts/Sunburst.svelte)
- [frontend/src/charts/Treemap.svelte](frontend/src/charts/Treemap.svelte)
- [frontend/src/charts/bar.ts](frontend/src/charts/bar.ts)
- [frontend/src/charts/context.ts](frontend/src/charts/context.ts)
- [frontend/src/charts/helpers.ts](frontend/src/charts/helpers.ts)
- [frontend/src/charts/hierarchy.ts](frontend/src/charts/hierarchy.ts)
- [frontend/src/charts/index.ts](frontend/src/charts/index.ts)
- [frontend/src/charts/line.ts](frontend/src/charts/line.ts)
- [frontend/src/charts/query-charts.ts](frontend/src/charts/query-charts.ts)
- [frontend/src/charts/tooltip.ts](frontend/src/charts/tooltip.ts)
- [frontend/src/keyboard-shortcuts.ts](frontend/src/keyboard-shortcuts.ts)
- [frontend/src/stores/chart.ts](frontend/src/stores/chart.ts)
- [frontend/src/stores/options.ts](frontend/src/stores/options.ts)
- [frontend/test/charts.test.ts](frontend/test/charts.test.ts)
- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [tests/__snapshots__/test_core_charts-test_interval_totals-2.json](tests/__snapshots__/test_core_charts-test_interval_totals-2.json)
- [tests/__snapshots__/test_core_charts-test_interval_totals.json](tests/__snapshots__/test_core_charts-test_interval_totals.json)
- [tests/__snapshots__/test_core_charts-test_interval_totals_inverted-2.json](tests/__snapshots__/test_core_charts-test_interval_totals_inverted-2.json)
- [tests/__snapshots__/test_core_charts-test_interval_totals_inverted.json](tests/__snapshots__/test_core_charts-test_interval_totals_inverted.json)
- [tests/__snapshots__/test_core_charts-test_linechart_data-2.json](tests/__snapshots__/test_core_charts-test_linechart_data-2.json)
- [tests/__snapshots__/test_core_charts-test_linechart_data-3.json](tests/__snapshots__/test_core_charts-test_linechart_data-3.json)
- [tests/__snapshots__/test_core_charts-test_linechart_data-4.json](tests/__snapshots__/test_core_charts-test_linechart_data-4.json)
- [tests/__snapshots__/test_core_charts-test_linechart_data.json](tests/__snapshots__/test_core_charts-test_linechart_data.json)
- [tests/__snapshots__/test_core_charts-test_net_worth.json](tests/__snapshots__/test_core_charts-test_net_worth.json)
- [tests/__snapshots__/test_core_charts-test_net_worth_off_by_one-2.json](tests/__snapshots__/test_core_charts-test_net_worth_off_by_one-2.json)
- [tests/__snapshots__/test_core_charts-test_net_worth_off_by_one.json](tests/__snapshots__/test_core_charts-test_net_worth_off_by_one.json)
- [tests/test_core.py](tests/test_core.py)

</details>



The Chart System in Fava provides data visualization capabilities for the Beancount ledger. It consists of a backend component that generates chart data from Beancount entries and a frontend system that renders interactive visualizations using D3.js and Svelte.

## Architecture Overview

The Chart System bridges backend data processing with frontend visualization through a layered architecture, utilizing `msgspec` for high-performance JSON serialization on the backend and a robust validation layer on the frontend.

### Entity Mapping: Natural Language to Code Space

```mermaid
flowchart TB
    subgraph "Backend System (Python)"
        FavaLedger["FavaLedger [src/fava/core/__init__.py]"]
        ChartModule["ChartModule [src/fava/core/charts.py]"]
        FilteredLedger["FilteredLedger [src/fava/core/__init__.py]"]
        FavaJSONProvider["FavaJSONProvider [src/fava/core/charts.py]"]
    end
    
    subgraph "Frontend System (Svelte/TypeScript)"
        charts_validator["charts_validator [frontend/src/charts/index.ts]"]
        ChartSwitcher["ChartSwitcher.svelte [frontend/src/charts/ChartSwitcher.svelte]"]
        Chart["Chart.svelte [frontend/src/charts/Chart.svelte]"]
        ChartStores["Chart Stores [frontend/src/stores/chart.ts]"]
    end
    
    FavaLedger --> ChartModule
    FilteredLedger --> ChartModule
    ChartModule --> FavaJSONProvider
    FavaJSONProvider --> |"JSON Stream"| charts_validator
    charts_validator --> ChartSwitcher
    ChartSwitcher --> Chart
    ChartStores -.-> Chart
```

Sources: [src/fava/core/charts.py:99-100](), [src/fava/core/__init__.py:103-104](), [frontend/src/charts/index.ts:28-35](), [frontend/src/charts/Chart.svelte:1-20]()

## Backend Data Generation

The `ChartModule` provides methods to transform Beancount directives into structured JSON-compatible objects. It relies on `FilteredLedger` to respect current UI filters (time, account, and BQL-like filters).

### Key Data Structures
- **`DateAndBalance`**: A frozen struct containing a date and a `SimpleCounterInventory` [src/fava/core/charts.py:83-88]().
- **`DateAndBalanceWithBudget`**: Extends balance data with account-specific inventories and budget decimals [src/fava/core/charts.py:90-97]().

### Core Methods
- **`hierarchy()`**: Renders an account tree by calling `FilteredLedger.root_tree` and serializing the resulting nodes [src/fava/core/charts.py:102-112]().
- **`interval_totals()`**: Calculates balances and budgets for specific accounts across date intervals. It limits output to the last 100 intervals to maintain frontend performance [src/fava/core/charts.py:115-140]().
- **`linechart()`**: Yields balances for an account at every date where the balance changes [src/fava/core/charts.py:193-210]().

Sources: [src/fava/core/charts.py:83-210](), [src/fava/core/__init__.py:193-195]()

## Frontend Chart Components

Fava uses a hierarchical Svelte component structure to manage rendering, tooltips, and mode switching.

### Component Hierarchy and Data Flow

```mermaid
flowchart TD
    subgraph "Container & Logic"
        CS["ChartSwitcher.svelte"]
        C["Chart.svelte"]
        HC["HierarchyContainer.svelte"]
    end

    subgraph "Visualizations"
        BC["BarChart.svelte"]
        LC["LineChart.svelte"]
        TM["Treemap.svelte"]
        SB["Sunburst.svelte"]
        SP["ScatterPlot.svelte"]
    end

    CS --> |"active_chart"| C
    C --> BC
    C --> LC
    C --> HC
    C --> SP
    HC --> TM
    HC --> SB
```

Sources: [frontend/src/charts/ChartSwitcher.svelte:38-41](), [frontend/src/charts/Chart.svelte:88-96](), [frontend/src/charts/HierarchyContainer.svelte:1-20]()

### Implementation Details by Type

#### 1. Bar Chart (`BarChart.svelte`)
Visualizes interval data using `d3-scale`'s `scaleBand` for X-axes and `scaleLinear` for Y-axes [frontend/src/charts/BarChart.svelte:61-78]().
- **Stacked Mode**: Controlled by `bar_chart_mode` store. When active, it uses D3 stacks to segment bars by account [frontend/src/charts/BarChart.svelte:56-58]().
- **Budgets**: Rendered as semi-transparent rectangles over the actual balance bars [frontend/src/charts/BarChart.svelte:144-150]().

#### 2. Line Chart (`LineChart.svelte`)
Supports both "line" and "area" modes via the `line_chart_mode` store [frontend/src/charts/LineChart.svelte:10-12]().
- **Future Desaturation**: Uses an SVG filter (`feColorMatrix`) to desaturate data points occurring after `today` [frontend/src/charts/LineChart.svelte:90-102]().
- **Interaction**: Employs a `d3-quadtree` for high-performance tooltip lookups on mouse hover [frontend/src/charts/LineChart.svelte:56-62]().

#### 3. Hierarchy Charts
- **Treemap**: Uses `d3-hierarchy` to create a rectangular partition. Labels are hidden automatically if the containing rectangle is too small [frontend/src/charts/Treemap.svelte:27-31](), [frontend/src/charts/Treemap.svelte:60-67]().
- **Sunburst**: A radial partition where `radius` is derived from container dimensions. It uses `scaleSqrt` for the radial axis to ensure area consistency [frontend/src/charts/Sunburst.svelte:26-51]().

Sources: [frontend/src/charts/BarChart.svelte:1-208](), [frontend/src/charts/LineChart.svelte:1-155](), [frontend/src/charts/Treemap.svelte:1-84](), [frontend/src/charts/Sunburst.svelte:1-109]()

## Chart State and Interaction

### Store System
Fava manages chart preferences globally via Svelte stores in `frontend/src/stores/chart.ts`:
- **`show_charts`**: Global toggle for the chart section [frontend/src/charts/Chart.svelte:39]().
- **`chart_toggled_currencies`**: A set of currencies currently excluded from the view [frontend/src/charts/BarChart.svelte:7]().
- **`last_active_chart_name`**: Persists the user's selected chart across page navigations [frontend/src/charts/ChartSwitcher.svelte:5]().

### Keyboard Shortcuts
The `ChartSwitcher` implements keyboard navigation:
- `c`: Move to the **Next** chart [frontend/src/charts/ChartSwitcher.svelte:30-35]().
- `C`: Move to the **Previous** chart [frontend/src/charts/ChartSwitcher.svelte:23-28]().

These are registered via the `keyboardShortcut` attachment which binds to global `keydown` events [frontend/src/keyboard-shortcuts.ts:83-106]().

Sources: [frontend/src/stores/chart.ts:1-15](), [frontend/src/charts/ChartSwitcher.svelte:22-35](), [frontend/src/keyboard-shortcuts.ts:171-185]()

## Data Validation and Snapshots
Before rendering, raw JSON from the API is validated using a `tagged_union` validator in `frontend/src/charts/index.ts` [frontend/src/charts/index.ts:28-35](). This ensures that the frontend classes (`ParsedBarChart`, `ParsedLineChart`, etc.) receive correctly shaped data. The system is tested using JSON snapshots to verify that backend changes do not break frontend expectations [frontend/test/charts.test.ts:43-55]().

Sources: [frontend/src/charts/index.ts:28-35](), [frontend/test/charts.test.ts:1-100]()

---

# Page: Editor and Forms

# Editor and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/ambient.d.ts](frontend/src/ambient.d.ts)
- [frontend/src/codemirror/beancount-autocomplete.ts](frontend/src/codemirror/beancount-autocomplete.ts)
- [frontend/src/codemirror/beancount-format.ts](frontend/src/codemirror/beancount-format.ts)
- [frontend/src/codemirror/beancount-highlight.ts](frontend/src/codemirror/beancount-highlight.ts)
- [frontend/src/codemirror/beancount-indent.ts](frontend/src/codemirror/beancount-indent.ts)
- [frontend/src/codemirror/beancount-snippets.ts](frontend/src/codemirror/beancount-snippets.ts)
- [frontend/src/codemirror/beancount.ts](frontend/src/codemirror/beancount.ts)
- [frontend/src/codemirror/bql-autocomplete.ts](frontend/src/codemirror/bql-autocomplete.ts)
- [frontend/src/codemirror/bql-stream-parser.ts](frontend/src/codemirror/bql-stream-parser.ts)
- [frontend/src/codemirror/bql.ts](frontend/src/codemirror/bql.ts)
- [frontend/src/codemirror/tree-sitter-beancount.wasm](frontend/src/codemirror/tree-sitter-beancount.wasm)
- [frontend/src/editor/DeleteButton.svelte](frontend/src/editor/DeleteButton.svelte)
- [frontend/src/editor/DocumentPreviewEditor.svelte](frontend/src/editor/DocumentPreviewEditor.svelte)
- [frontend/src/editor/SaveButton.svelte](frontend/src/editor/SaveButton.svelte)
- [frontend/src/editor/SliceEditor.svelte](frontend/src/editor/SliceEditor.svelte)
- [frontend/src/entry-forms/AccountInput.svelte](frontend/src/entry-forms/AccountInput.svelte)
- [frontend/src/entry-forms/AddMetadataButton.svelte](frontend/src/entry-forms/AddMetadataButton.svelte)
- [frontend/src/entry-forms/Balance.svelte](frontend/src/entry-forms/Balance.svelte)
- [frontend/src/entry-forms/Entry.svelte](frontend/src/entry-forms/Entry.svelte)
- [frontend/src/entry-forms/EntryMetadata.svelte](frontend/src/entry-forms/EntryMetadata.svelte)
- [frontend/src/entry-forms/Note.svelte](frontend/src/entry-forms/Note.svelte)
- [frontend/src/entry-forms/Posting.svelte](frontend/src/entry-forms/Posting.svelte)
- [frontend/src/entry-forms/Transaction.svelte](frontend/src/entry-forms/Transaction.svelte)
- [frontend/src/lib/result.ts](frontend/src/lib/result.ts)
- [frontend/src/modals/AddEntry.svelte](frontend/src/modals/AddEntry.svelte)
- [frontend/src/modals/Context.svelte](frontend/src/modals/Context.svelte)
- [frontend/src/modals/DocumentUpload.svelte](frontend/src/modals/DocumentUpload.svelte)
- [frontend/src/modals/ModalBase.svelte](frontend/src/modals/ModalBase.svelte)
- [frontend/src/reports/import/Extract.svelte](frontend/src/reports/import/Extract.svelte)
- [frontend/src/reports/query/QueryEditor.svelte](frontend/src/reports/query/QueryEditor.svelte)
- [frontend/src/reports/query/ReadonlyQueryEditor.svelte](frontend/src/reports/query/ReadonlyQueryEditor.svelte)
- [frontend/src/stores/editor.ts](frontend/src/stores/editor.ts)

</details>



The Editor and Forms system provides flexible approaches for modifying Beancount data in Fava. This system enables users to edit data either through direct text editing with a code editor or through structured form-based interfaces. These components form the core of Fava's data entry capabilities.

For information about file operations and serialization, see [File and Data Management](#3.4). For API interactions between these components and the backend, see [API and Routing](#3.5).

## System Overview

The Editor and Forms system consists of several interconnected components that provide different ways to interact with Beancount data.

```mermaid
flowchart TB
    User(["User"]) --> CodeEditor
    User --> EntryForms
    
    CodeEditor --> |"put_source_slice()"| JsonAPI
    EntryForms --> |"save_entries()"| JsonAPI
    JsonAPI --> BeancountFiles
    
    subgraph "Editor and Forms System"
        CodeEditor["Source Code Editor<br>(CodeMirror)"]
        EntryForms["Entry Forms"]
        ModalDialogs["Modal Dialogs"]
        AutocompleteSystem["Autocomplete System"]
        
        EntryForms --> AutocompleteSystem
        ModalDialogs --> EntryForms
        ModalDialogs --> SliceEditor["SliceEditor.svelte"]
        SliceEditor --> AutocompleteSystem
    end
    
    subgraph "Backend Systems"
        BeancountFiles[("Beancount Files")]
        JsonAPI["JSON API"]
        FavaLedger["FavaLedger"]
    end
    
    JsonAPI --> FavaLedger
    FavaLedger --> BeancountFiles
```

Sources: [frontend/src/editor/SliceEditor.svelte:6-11](), [frontend/src/entry-forms/Transaction.svelte:1-19](), [frontend/src/modals/ModalBase.svelte:10-31](), [frontend/src/entry-forms/AccountInput.svelte:1-7](), [frontend/src/modals/AddEntry.svelte:1-15]()

## Source Code Editor

Fava uses CodeMirror 6 for source editing. It supports the Beancount syntax through custom grammars and a Tree-sitter implementation for enhanced highlighting and navigation.

### CodeMirror Implementation

The editor is initialized via `init_beancount_editor` in `frontend/src/codemirror/beancount.ts`. It integrates several extensions:
- **Language Support**: `beancount_language_support` provides the grammar [frontend/src/codemirror/beancount.ts:51]().
- **Highlighting**: `beancount_highlight` handles syntax coloring [frontend/src/codemirror/beancount.ts:61]().
- **Indentation**: Configurable via the `indent` store [frontend/src/codemirror/beancount.ts:52]().
- **Ruler**: A visual guide for currency alignment based on the `currency_column` option [frontend/src/codemirror/beancount.ts:53]().

### Slice Editor

The `SliceEditor.svelte` component allows editing a specific "slice" (fragment) of the ledger file corresponding to a single entry. 

```mermaid
classDiagram
    class SliceEditor {
        +entry: Entry
        +slice: string
        +entry_hash: string
        +sha256sum: string
        +save()
        +delete_slice()
    }
    
    class CodemirrorBeancount {
        +init_beancount_editor()
    }
    
    SliceEditor --> CodemirrorBeancount : uses
    SliceEditor --> SaveButton : renders
    SliceEditor --> DeleteButton : renders
```

Sources: [frontend/src/editor/SliceEditor.svelte:28-42](), [frontend/src/codemirror/beancount.ts:41-64]()

When a user saves in the `SliceEditor`, it calls `put_source_slice` with the current text and the entry's `sha256sum` to ensure no concurrent modifications have occurred [frontend/src/editor/SliceEditor.svelte:59-63]().

## Form Components

Form components provide structured editing of Beancount entries. They use Svelte's reactive `$state` and `$derived` runes for data management.

### Entry Form Hierarchy

```mermaid
flowchart TB
    Entry["Entry.svelte"] --> Transaction["Transaction.svelte"]
    Entry --> Balance["Balance.svelte"]
    Entry --> Note["Note.svelte"]
    
    Transaction --> Posting["Posting.svelte"]
    Transaction --> Metadata["EntryMetadata.svelte"]
    
    Posting --> AccountInput["AccountInput.svelte"]
    Posting --> AmountInput["AmountInput.svelte"]
```

Sources: [frontend/src/entry-forms/Entry.svelte](), [frontend/src/entry-forms/Transaction.svelte](), [frontend/src/entry-forms/Balance.svelte](), [frontend/src/entry-forms/Posting.svelte]()

### Transaction Form

The `Transaction.svelte` component manages the editing of Beancount transactions. It features:
- **Autofill**: Selecting a payee or narration can trigger `autocomplete_select_payee` or `autocomplete_select_narration`, which fetches a previous similar transaction from the API to populate the form [frontend/src/entry-forms/Transaction.svelte:37-50]().
- **Dynamic Postings**: It ensures there is always at least one empty posting at the end of the list via an `$effect` [frontend/src/entry-forms/Transaction.svelte:53-57]().
- **Immutable Updates**: Updates to the entry use the `.set()` method on the `Transaction` class to maintain reactivity [frontend/src/entry-forms/Transaction.svelte:87-89]().

### Posting Form

`Posting.svelte` handles individual transaction legs. It includes:
- **Drag and Drop**: Users can reorder postings by dragging. The `ondragstart` and `ondrop` handlers use the `fava/posting` MIME type to track indices [frontend/src/entry-forms/Posting.svelte:38-58]().
- **Validation**: The `AccountInput` component checks if the entered account exists in the `accounts_set` store [frontend/src/entry-forms/AccountInput.svelte:21-25]().

## Autocomplete System

Fava implements autocomplete for both the CodeMirror editor and Svelte form components.

### CodeMirror Autocomplete

The `beancount_completion` function in `frontend/src/codemirror/beancount-autocomplete.ts` provides context-aware suggestions:
- **Directives**: Suggests keywords like `open`, `close`, `balance` after a date [frontend/src/codemirror/beancount-autocomplete.ts:106-108]().
- **Accounts**: Suggested when the cursor is indented or follows specific directives [frontend/src/codemirror/beancount-autocomplete.ts:57-65]().
- **Tags/Links**: Triggered by `#` or `^` symbols [frontend/src/codemirror/beancount-autocomplete.ts:39-55]().

### Form Autocomplete

The `AutocompleteInput.svelte` component provides a reusable UI for suggestions. `AccountInput.svelte` wraps this to provide account-specific logic, such as filtering out closed accounts based on the entry date [frontend/src/entry-forms/AccountInput.svelte:29-35]().

## Modal Dialogs

Modals in Fava are built on the native `<dialog>` element via `ModalBase.svelte`.

### ModalBase

`ModalBase` uses a Svelte attachment to call `.showModal()` on the underlying element [frontend/src/modals/ModalBase.svelte:34-46](). It routes all close requests (Escape key, backdrop click) through a `close_handler`, which defaults to `router.close_overlay` [frontend/src/modals/ModalBase.svelte:29]().

### Specialized Modals

- **AddEntry.svelte**: A modal that allows switching between `Transaction`, `Balance`, and `Note` types. It uses the `add_entry_continue` store to determine if the modal should stay open after saving for consecutive entries [frontend/src/modals/AddEntry.svelte:18-38]().
- **Context.svelte**: Displays the context of a specific entry, including balances before/after and the source slice via `SliceEditor` [frontend/src/modals/Context.svelte:15-45]().
- **DocumentUpload.svelte**: Handles file drag-and-drop. It can attach files to specific accounts or entries by calling `put_add_document` or `put_attach_document` [frontend/src/modals/DocumentUpload.svelte:105-159]().

## Data Flow: Saving an Entry

When a user submits a form (e.g., in `AddEntry.svelte`), the following flow occurs:

1. The form gathers the `EditableEntry` object from its state [frontend/src/modals/AddEntry.svelte:25]().
2. It calls the `save_entries` API function [frontend/src/modals/AddEntry.svelte:29]().
3. The backend processes the entry and updates the ledger file.
4. If successful, the `router` may reload the page or close the overlay [frontend/src/modals/AddEntry.svelte:36]().

Sources: [frontend/src/modals/AddEntry.svelte:27-38](), [frontend/src/api/index.ts](), [frontend/src/router.ts]()

---

# Page: File and Data Management

# File and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/entries/amount.ts](frontend/src/entries/amount.ts)
- [frontend/src/entries/metadata.ts](frontend/src/entries/metadata.ts)
- [frontend/test/entries.test.ts](frontend/test/entries.test.ts)
- [src/fava/beans/abc.py](src/fava/beans/abc.py)
- [src/fava/beans/create.py](src/fava/beans/create.py)
- [src/fava/core/accounts.py](src/fava/core/accounts.py)
- [src/fava/core/documents.py](src/fava/core/documents.py)
- [src/fava/core/file.py](src/fava/core/file.py)
- [src/fava/core/ingest.py](src/fava/core/ingest.py)
- [src/fava/core/number.py](src/fava/core/number.py)
- [src/fava/plugins/link_documents.py](src/fava/plugins/link_documents.py)
- [src/fava/plugins/tag_discovered_documents.py](src/fava/plugins/tag_discovered_documents.py)
- [src/fava/serialisation.py](src/fava/serialisation.py)
- [src/fava/util/sets.py](src/fava/util/sets.py)
- [tests/__snapshots__/test_core_ingest-test_ingest_examplefile-2.json](tests/__snapshots__/test_core_ingest-test_ingest_examplefile-2.json)
- [tests/__snapshots__/test_core_ingest-test_ingest_examplefile.json](tests/__snapshots__/test_core_ingest-test_ingest_examplefile.json)
- [tests/__snapshots__/test_json_api-test_api_imports-2.json](tests/__snapshots__/test_json_api-test_api_imports-2.json)
- [tests/__snapshots__/test_serialisation-test_serialise_entry_types.json](tests/__snapshots__/test_serialisation-test_serialise_entry_types.json)
- [tests/data/import_config.py](tests/data/import_config.py)
- [tests/test_core_documents.py](tests/test_core_documents.py)
- [tests/test_core_ingest.py](tests/test_core_ingest.py)
- [tests/test_core_number.py](tests/test_core_number.py)
- [tests/test_plugins_link_documents.py](tests/test_plugins_link_documents.py)
- [tests/test_plugins_tag_discovered_documents.py](tests/test_plugins_tag_discovered_documents.py)
- [tests/test_serialisation.py](tests/test_serialisation.py)
- [tests/test_util_sets.py](tests/test_util_sets.py)

</details>



This document describes how Fava manages Beancount files, serializes/deserializes financial data, and tracks file changes. It covers the core file operations, serialization system, file watching mechanism, and related configuration options that collectively enable Fava to interact with Beancount's plain-text accounting files.

For information about the Ledger System that processes this data, see [Ledger System](#3.1). For information about the API that exposes this data to the frontend, see [API and Routing](#3.5).

## Core File Operations

Fava provides a comprehensive set of file operations to read, write, and manipulate Beancount files. These operations are primarily implemented in the `FileModule` class, which is part of the `FavaLedger` object.

### File Reading and Writing

The core file operations include reading and writing file contents, with careful handling of file encodings and change detection.

```mermaid
flowchart TB
    subgraph "File Operations"
        get_source["FileModule.get_source(path)"] --> validate["Validate UTF-8 encoding"]
        validate --> calculateHash["_sha256_str(source)"]
        calculateHash --> return["Return content and hash"]
        
        set_source["FileModule.set_source(path, source, sha256sum)"] --> checkHash["Check if hash matches"]
        checkHash -->|Yes| writeFile["Write content to file"]
        checkHash -->|No| throwError["Throw ExternallyChangedError"]
        writeFile --> notify["watcher.notify(path)"]
        notify --> returnNewHash["Return new hash"]
    end
```

Sources: `src/fava/core/file.py:110-170`(), `src/fava/core/file.py:56-58`()

The file system handles different line endings consistently across platforms and preserves the original newline characters when writing back to files using `_file_newline_character`.

Sources: `src/fava/core/file.py:99-108`(), `src/fava/core/file.py:161-163`()

### Entry Manipulation

Fava can locate, extract, modify, and insert entries in Beancount files. The `save_entry_slice` function allows for editing a specific portion of a file corresponding to a single directive.

```mermaid
flowchart TB
    subgraph "Entry Operations"
        get_position["_get_position(entry)"] --> get_entry_slice["get_entry_slice()"]
        get_entry_slice --> calculate_hash["Calculate hash"]
        
        save_entry_slice["FileModule.save_entry_slice()"] --> verify_hash["Verify hash matches"]
        verify_hash -->|Match| replace_in_file["save_entry_slice (internal)"]
        verify_hash -->|No Match| error["Throw FavaAPIError"]
        
        insert_metadata["FileModule.insert_metadata()"] --> next_key["next_key(basekey, entry.meta)"]
        next_key --> insert_metadata_in_file["insert_metadata_in_file()"]
    end
```

Sources: `src/fava/core/file.py:91-97`(), `src/fava/core/file.py:171-195`(), `src/fava/core/file.py:196-220`()

## Serialization System

Fava uses a serialization system to convert between Beancount directives (entries) and JSON for communication with the frontend. This is handled by `singledispatch` functions in `src/fava/serialisation.py`.

### Serialization Architecture

The `serialise` function maps Beancount types (like `abc.Transaction`, `abc.Balance`, `amount.Amount`) to serializable Python dictionaries or named tuples from `fava._structs`.

```mermaid
flowchart TB
    subgraph "Serialization Flow"
        entry[("Beancount Entry")] --> serialise["serialise(o)"]
        serialise --> jsonData[("JSON/msgspec Data")]
        jsonData --> deserialise["deserialise(o)"]
        deserialise --> recreatedEntry[("Beancount Directive")]
    end
    
    subgraph "Types Handled"
        transaction["abc.Transaction"] 
        balance["abc.Balance"]
        amount["amount.Amount"]
        posting["abc.Posting"]
    end
    
    transaction --> serialise
    balance --> serialise
    amount --> serialise
    posting --> _serialise_posting["_serialise_posting(o)"]
    _serialise_posting --> jsonData
```

Sources: `src/fava/serialisation.py:65-70`(), `src/fava/serialisation.py:210-220`(), `src/fava/serialisation.py:224-235`()

### Metadata Serialization

Metadata requires specific logic to handle `Decimal` and `Amount` types, which are not standard JSON types. `_deserialise_meta_value` restores these types from their string or object representations.

Sources: `src/fava/serialisation.py:243-252`(), `src/fava/serialisation.py:254-259`(), `tests/test_serialisation.py:99-147`()

## Document Management and Ingestion

Fava includes modules for managing physical documents associated with the ledger and ingesting new data via `beangulp`.

### Document Linking

The `link_documents` plugin automatically associates entries with `Document` directives based on metadata keys starting with `document`.

Sources: `src/fava/plugins/link_documents.py:35-116`()

### Data Ingestion (IngestModule)

The `IngestModule` handles the identification and extraction of entries from external files (e.g., CSVs) using a configured set of importers.

```mermaid
flowchart TD
    subgraph "Ingest Process"
        load_config["load_import_config(path)"] --> WrappedImporter["WrappedImporter(importer)"]
        WrappedImporter --> identify["identify(path)"]
        identify -->|True| extract["extract_from_file()"]
        extract --> apply_hooks["Apply HOOKS"]
    end
```

Sources: `src/fava/core/ingest.py:196-232`(), `src/fava/core/ingest.py:238-255`(), `src/fava/core/ingest.py:401-415`()

## File Watching

Fava includes a file watching system that monitors Beancount files and folders for changes.

### Watcher Implementation

The system supports a basic `Watcher` (polling-based) and a `WatchfilesWatcher` (event-based).

Sources: `src/fava/core/file.py:164`(), `src/fava/core/file.py:193`()

## Configuration and Options

Fava's behavior regarding file management is governed by `FavaOptions`, which are parsed from the Beancount file itself.

| Option | Role |
|--------|------|
| `indent` | Used by `FileModule.insert_metadata` for formatting. |
| `import_config` | Path to the Python script containing `CONFIG` and `HOOKS` for ingestion. |
| `documents` | List of directories to scan for document files. |

Sources: `src/fava/core/file.py:190`(), `src/fava/core/ingest.py:75-77`(), `src/fava/core/documents.py:53-65`()

## Error Handling

Fava implements specific exceptions for file and data integrity issues.

| Error Class | Description |
|-------------|-------------|
| `ExternallyChangedError` | Raised in `set_source` if the SHA256 hash provided doesn't match the current file. |
| `InvalidUnicodeError` | Raised in `get_source` if the file cannot be read as UTF-8. |
| `GeneratedEntryError` | Raised when trying to edit an entry that doesn't have a physical location in a file. |
| `ImporterExtractError` | Raised during the ingestion process if an importer fails. |

Sources: `src/fava/core/file.py:68-73`(), `src/fava/core/file.py:82-89`(), `src/fava/core/file.py:75-80`(), `src/fava/core/ingest.py:71-73`()

---

# Page: API and Routing

# API and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/api/index.ts](frontend/src/api/index.ts)
- [frontend/src/api/validators.ts](frontend/src/api/validators.ts)
- [frontend/src/lib/interval.ts](frontend/src/lib/interval.ts)
- [frontend/src/notifications.ts](frontend/src/notifications.ts)
- [frontend/src/reports/import/index.ts](frontend/src/reports/import/index.ts)
- [frontend/src/reports/route.ts](frontend/src/reports/route.ts)
- [frontend/src/reports/routes.ts](frontend/src/reports/routes.ts)
- [frontend/src/tree-table/TreeTableNode.svelte](frontend/src/tree-table/TreeTableNode.svelte)
- [frontend/test/misc.test.ts](frontend/test/misc.test.ts)
- [frontend/test/result.test.ts](frontend/test/result.test.ts)
- [src/fava/application.py](src/fava/application.py)
- [src/fava/core/query_shell.py](src/fava/core/query_shell.py)
- [src/fava/ext/__init__.py](src/fava/ext/__init__.py)
- [src/fava/internal_api.py](src/fava/internal_api.py)
- [src/fava/json_api.py](src/fava/json_api.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_application.py](tests/test_application.py)
- [tests/test_core_budgets.py](tests/test_core_budgets.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_internal_api.py](tests/test_internal_api.py)
- [tests/test_json_api.py](tests/test_json_api.py)

</details>



This page documents the API and routing architecture in Fava, explaining how the frontend and backend communicate and how both server-side and client-side routing work. It covers the Flask routes in the backend, the JSON API that serves as the bridge between frontend and backend, and the client-side router that handles page navigation in the browser.

For information about file manipulation and document management, see [File and Data Management](#3.4). For details on the Core Architecture, see [Core Architecture](#2).

## Overall Architecture

Fava uses a hybrid routing approach with both server-side and client-side routing components:

1.  **Backend Routing**: Flask routes serve both complete HTML pages and partial content.
2.  **JSON API**: REST endpoints handle data exchange between frontend and backend, utilizing the `api_endpoint` decorator for validation.
3.  **Frontend Routing**: A custom client-side router manages page navigation without full reloads, mapping URLs to Svelte components.

```mermaid
flowchart TB
    User(["User"]) --> Browser["Web Browser"]
    Browser <--> FrontendRouter["frontend/src/router.ts"]
    
    subgraph "Flask Backend (src/fava/application.py)"
        FlaskApp["Flask Application"] --> Routes["Route Handlers"]
        FlaskApp --> JSONAPIBlueprint["json_api Blueprint"]
        Routes --> TemplateRendering["Jinja2 Templates"]
        JSONAPIBlueprint --> JSONAPI["src/fava/json_api.py"]
    end
    
    subgraph "Frontend (frontend/src/)"
        FrontendRouter --> ClientSideRendering["Svelte Router"]
        FrontendRouter --> APIRequests["frontend/src/api/index.ts"]
        ClientSideRendering --> SvelteComponents["Svelte Components"]
    end
    
    APIRequests <--> JSONAPI
    FrontendRouter <--> Routes
```

Sources: [src/fava/application.py:30-58](), [src/fava/json_api.py:72-73](), [frontend/src/router.ts:1-20]()

## Backend Routing System

Fava's backend routing system is built on Flask and defines several categories of routes that handle different types of requests.

### Route Categories

Fava distinguishes between reports rendered entirely on the server and those where the server provides a shell for the frontend to populate.

*   **Server-Side Reports**: Legacy or simple reports like `journal` and `statistics`.
*   **Client-Side Reports**: Modern reports like `balance_sheet`, `income_statement`, and `query` where the backend serves a minimal template and data is fetched via the JSON API [src/fava/application.py:71-86]().
*   **Document Routes**: Specialized routes for serving file contents or entry statements [src/fava/application.py:399-445]().

Sources: [src/fava/application.py:71-86](), [src/fava/application.py:308-464]()

### Ledger Slug Handling

Fava supports multiple ledgers simultaneously. The `_LedgerSlugLoader` class manages the mapping between URL slugs and `FavaLedger` instances [src/fava/application.py:106-173]().

```mermaid
classDiagram
    class _LedgerSlugLoader {
        -fava_app: Flask
        -poll_watcher: bool
        -_ledgers: list[FavaLedger]
        -_ledgers_by_slug: dict[str, FavaLedger]
        +ledgers_by_slug() dict
        +first_slug() str
        +__getitem__(slug) FavaLedger
    }
    _LedgerSlugLoader --> FavaLedger : loads
```

Sources: [src/fava/application.py:106-173](), [src/fava/application.py:150-160]()

## JSON API

The JSON API is the primary data bridge. It uses `msgspec` for high-performance serialization and validation [src/fava/json_api.py:22-29]().

### API Implementation Details

The API is defined as a Flask Blueprint named `json_api` [src/fava/json_api.py:72](). It uses a custom `api_endpoint` decorator to automate parameter validation from the URL query string or JSON body [src/fava/json_api.py:266-276]().

*   **Validation**: The `build_query_string_decoder` and `build_json_body_decoder` functions inspect Python type hints to generate decoders [src/fava/json_api.py:204-264]().
*   **Success Response**: Returns a `SuccessResponse` struct containing the `data` and the file's `mtime` (for cache busting/reload detection) [src/fava/json_api.py:82-87]().
*   **Error Response**: Returns an `ErrorResponse` struct with an error message and appropriate HTTP status code [src/fava/json_api.py:76-80]().

Sources: [src/fava/json_api.py:72-87](), [src/fava/json_api.py:189-265](), [src/fava/json_api.py:266-276]()

### Internal API and Ledger Data

The `internal_api.py` module provides the `get_ledger_data` function, which aggregates report-independent state (accounts, currencies, options, tags, etc.) into a `LedgerData` struct [src/fava/internal_api.py:52-75](). This is typically the first call the frontend makes to initialize its stores.

Sources: [src/fava/internal_api.py:98-133](), [frontend/src/api/validators.ts:92-113]()

## Frontend API Client and Validators

The frontend utilizes a type-safe API client in `frontend/src/api/index.ts`. It pairs every endpoint with a TypeScript validator to ensure the backend response matches the expected structure.

### Validation Layer

Validators are built using a custom validation library (`frontend/src/lib/validation.ts`). For example, `ledgerDataValidator` ensures the large configuration object from the backend is correct before it reaches the Svelte stores [frontend/src/api/validators.ts:92-113]().

```mermaid
flowchart LR
    subgraph "Backend (Python)"
        JSON_API["json_api.py"]
        InternalAPI["internal_api.py"]
    end
    
    subgraph "Frontend (TypeScript)"
        APIClient["api/index.ts"]
        Validators["api/validators.ts"]
        SvelteStores["stores/index.ts"]
    end
    
    InternalAPI -- "LedgerData Struct" --> JSON_API
    JSON_API -- "JSON Response" --> APIClient
    APIClient -- "Raw Data" --> Validators
    Validators -- "Typed Object" --> SvelteStores
```

Sources: [frontend/src/api/index.ts:134-145](), [frontend/src/api/validators.ts:92-113]()

### Key Frontend API Functions

*   `fetch_and_handle_api_call`: Centralized function that performs the fetch, updates the global `mtime` store, and runs the validator [frontend/src/api/index.ts:134-145]().
*   `define_endpoint`: Higher-order function to create typed wrappers for GET/PUT/DELETE endpoints [frontend/src/api/index.ts:150-160]().

Sources: [frontend/src/api/index.ts:134-160](), [frontend/src/api/index.ts:233-251]()

## Routing and Navigation

### Backend-Rendered vs. Frontend-Rendered Routes

Fava handles two types of routes in the frontend:
1.  **BackendRoute**: Fetches partial HTML from the server and injects it into the DOM [frontend/src/reports/route.ts:55-78]().
2.  **Route (Frontend)**: Mounts a Svelte component and manages its data loading lifecycle [frontend/src/reports/route.ts:119-150]().

### The Router Lifecycle

The `router.ts` handles the `popstate` events and link interceptions. It uses a `BaseRoute` interface to abstract whether a page is a simple HTML injection or a complex Svelte application [frontend/src/reports/route.ts:11-19]().

Sources: [frontend/src/reports/route.ts:11-19](), [frontend/src/reports/route.ts:55-78](), [frontend/src/reports/route.ts:119-150]()

## Extension API Endpoints

Extensions can define their own endpoints using the `@extension_endpoint` decorator [src/fava/ext/__init__.py:189-211](). These are dynamically discovered and routed by the main application [src/fava/application.py:383-397]().

Sources: [src/fava/ext/__init__.py:189-211](), [src/fava/application.py:383-397]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/extension-api.d.ts](frontend/src/extension-api.d.ts)
- [src/fava/application.py](src/fava/application.py)
- [src/fava/core/attributes.py](src/fava/core/attributes.py)
- [src/fava/core/budgets.py](src/fava/core/budgets.py)
- [src/fava/core/extensions.py](src/fava/core/extensions.py)
- [src/fava/core/misc.py](src/fava/core/misc.py)
- [src/fava/core/query_shell.py](src/fava/core/query_shell.py)
- [src/fava/ext/__init__.py](src/fava/ext/__init__.py)
- [src/fava/ext/auto_commit.py](src/fava/ext/auto_commit.py)
- [src/fava/ext/fava_ext_test/FavaExtTest.js](src/fava/ext/fava_ext_test/FavaExtTest.js)
- [src/fava/ext/fava_ext_test/templates/FavaExtTestInclude.html](src/fava/ext/fava_ext_test/templates/FavaExtTestInclude.html)
- [src/fava/ext/portfolio_list/PortfolioList.js](src/fava/ext/portfolio_list/PortfolioList.js)
- [src/fava/ext/portfolio_list/__init__.py](src/fava/ext/portfolio_list/__init__.py)
- [src/fava/ext/portfolio_list/templates/PortfolioList.html](src/fava/ext/portfolio_list/templates/PortfolioList.html)
- [src/fava/help/__init__.py](src/fava/help/__init__.py)
- [src/fava/help/_index.md](src/fava/help/_index.md)
- [src/fava/help/beancount_syntax.md](src/fava/help/beancount_syntax.md)
- [src/fava/help/budgets.md](src/fava/help/budgets.md)
- [src/fava/help/conversion.md](src/fava/help/conversion.md)
- [src/fava/help/extensions.md](src/fava/help/extensions.md)
- [src/fava/help/features.md](src/fava/help/features.md)
- [src/fava/help/import.md](src/fava/help/import.md)
- [src/fava/templates/_query_table.html](src/fava/templates/_query_table.html)
- [src/fava/templates/macros/_commodity_macros.html](src/fava/templates/macros/_commodity_macros.html)
- [tests/data/extension-report-example.beancount](tests/data/extension-report-example.beancount)
- [tests/test_application.py](tests/test_application.py)
- [tests/test_core_budgets.py](tests/test_core_budgets.py)
- [tests/test_ext.py](tests/test_ext.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_help.py](tests/test_help.py)

</details>



Fava's extension system allows developers to customize and extend Fava's functionality through Python modules. This document explains how the extension system works, how to create and configure extensions, and the various capabilities extensions can provide.

## Overview of the Extension System

The extension system allows developers to:
- Hook into various Fava events (file loading, entry modifications, etc.)
- Create custom report pages that integrate with Fava's UI
- Add JavaScript functionality to enhance the frontend
- Define custom endpoints to handle specific HTTP requests

The extension system is designed to be modular, allowing users to add functionality without modifying Fava's core code.

## Extension System Architecture

### Components and Relationships

```mermaid
graph TB
    subgraph "Fava Core [src/fava/core/]"
        FL["FavaLedger"]
        EM["ExtensionModule"]
        FL --> EM
    end
    
    subgraph "Extension API [src/fava/ext/]"
        FEB["FavaExtensionBase"]
        FE["find_extensions()"]
        EE["extension_endpoint"]
        
        EM -- calls --> FE
        EM -- manages --> FEB
    end
    
    subgraph "Extension Features"
        HKS["Hooks (after_load_file, etc.)"]
        REP["report_title / Templates"]
        JSM["has_js_module / JS Files"]
        ENP["endpoints dict"]
        
        FEB --> HKS
        FEB --> REP
        FEB --> JSM
        FEB --> ENP
    end
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/core/extensions.py:32-40]()

The extension system centers around the `FavaExtensionBase` class, which serves as the foundation for all extensions. When Fava initializes, the `ExtensionModule` discovers and loads extensions registered in the Beancount file via `find_extensions`, instantiates them, and integrates them into the application.

### Extension Discovery and Loading Process

```mermaid
sequenceDiagram
    participant BF as "Beancount File"
    participant EM as "ExtensionModule"
    participant FE as "find_extensions()"
    participant FEB as "FavaExtensionBase Subclass"
    
    EM->>BF: query Custom entries for "fava-extension"
    loop For each extension entry
        EM->>FE: find_extensions(ledger_path, extension_name)
        FE->>FE: sys.path.insert(0, base_path)
        FE->>FE: importlib.import_module(name)
        FE-->>EM: return list[type[FavaExtensionBase]]
        
        loop For each class found
            EM->>FEB: Instantiate(ledger, config_string)
            FEB->>FEB: ast.literal_eval(config)
            FEB->>FEB: inspect members for endpoint_key
            FEB-->>EM: return instance
            EM->>EM: store in self._instances
        end
    end
```

Sources: [src/fava/ext/__init__.py:137-182](), [src/fava/core/extensions.py:41-82](), [src/fava/ext/__init__.py:76-89]()

## Registering Extensions

Extensions are registered in the Beancount file using the `fava-extension` custom directive:

```beancount
2010-01-01 custom "fava-extension" "extension-name"
2010-01-01 custom "fava-extension" "extension-with-options" "{'option': 'config_value'}"
```

The first argument is the module name to load. The second (optional) argument is a configuration string parsed as a Python literal using `ast.literal_eval()`. Fava ensures that duplicate extensions are not loaded and reports `FavaExtensionError` if loading fails.

Sources: [src/fava/help/extensions.md:39-55](), [src/fava/core/extensions.py:47-59](), [src/fava/ext/__init__.py:86-89]()

## Creating Extensions

To create a custom extension:

1. Create a Python module (file or package).
2. Define a class that inherits from `FavaExtensionBase`.
3. Add desired functionality by overriding methods or defining attributes.
4. Register the extension in your Beancount file.

### Basic Extension Structure

```python
from fava.ext import FavaExtensionBase

class MyExtension(FavaExtensionBase):
    """My custom Fava extension."""
    
    # Optional: Add a report page
    report_title = "My Custom Report"
    
    # Optional: Include JavaScript functionality
    has_js_module = True
    
    def after_load_file(self) -> None:
        """Hook called after a ledger file has been loaded."""
        # Custom processing logic here
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/help/extensions.md:9-19]()

## Extension Hooks

Extensions can implement various hook methods to execute code at specific points in Fava's operation. These are managed by `ExtensionModule` which iterates through all loaded instances to trigger the hooks.

| Hook Method | Trigger Description |
| :--- | :--- |
| `after_load_file()` | Called after a ledger file has been loaded. |
| `before_request()` | Called before each client request (Flask lifecycle). |
| `after_entry_modified(entry, new_lines)` | Called after an entry has been modified via the UI. |
| `after_insert_entry(entry)` | Called after a new entry has been inserted. |
| `after_delete_entry(entry)` | Called after an entry has been deleted. |
| `after_insert_metadata(entry, key, value)` | Called after metadata has been added to an entry. |
| `after_write_source(path, source)` | Called after source text has been written to disk. |

Sources: [src/fava/ext/__init__.py:110-134](), [src/fava/core/extensions.py:99-137](), [src/fava/help/extensions.md:62-96]()

## Extension Reports

Extensions can add custom report pages to Fava by:

1. Setting the `report_title` attribute in the extension class.
2. Creating a template file in a `templates` subdirectory with the same name as the extension class.

### Template Discovery and Loading

The extension system uses a custom Jinja environment via `jinja_env` that overlays the extension's template directory onto the main Flask application's loader.

```python
    @cached_property
    def jinja_env(self) -> jinja2.Environment:
        """Jinja env for this extension."""
        ext_loader = jinja2.FileSystemLoader(self.extension_dir / "templates")
        loader = jinja2.ChoiceLoader([ext_loader, current_app.jinja_loader])
        return current_app.jinja_env.overlay(loader=loader)
```

Sources: [src/fava/ext/__init__.py:96-108](), [src/fava/help/extensions.md:14-18]()

## Extension Endpoints

Extensions can define custom API endpoints using the `extension_endpoint` decorator. These are collected into the `self.endpoints` dictionary during initialization by inspecting class members.

```python
from fava.ext import FavaExtensionBase, extension_endpoint

class MyExtension(FavaExtensionBase):
    @extension_endpoint
    def my_endpoint(self):
        """Handle requests to /extension/MyExtension/my_endpoint"""
        return "Response data"
        
    @extension_endpoint("custom_name", ["GET", "POST"])
    def another_endpoint(self):
        """Handle GET/POST requests to /extension/MyExtension/custom_name"""
        return "Response data"
```

Sources: [src/fava/ext/__init__.py:76-82](), [src/fava/ext/__init__.py:189-232]()

## JavaScript Integration

Extensions can include JavaScript modules for frontend functionality by setting `has_js_module = True`. The JavaScript file must match the class name (e.g., `PortfolioList.js` for `class PortfolioList`).

### JavaScript Lifecycle Events
The frontend extension API (defined in `extension-api.d.ts`) supports the following functions:
- `init`: Called when a Fava report is first opened.
- `onPageLoad`: Called when any page in Fava is loaded (navigation).
- `onExtensionPageLoad`: Called specifically when the extension's report page is loaded.

Sources: [src/fava/help/extensions.md:20-31](), [src/fava/ext/portfolio_list/__init__.py:17-22]()

## Built-in Extensions Examples

### Portfolio List
A sample extension that provides a custom report. It sets `report_title = "Portfolio List"` and `has_js_module = True`. It implements a method `portfolio_accounts` to process ledger data for its custom template.
Sources: [src/fava/ext/portfolio_list/__init__.py:1-29]()

### Auto Commit
An extension that hooks into `after_write_source` and `after_insert_entry` to automatically perform `git commit` operations when the ledger file is updated.
Sources: [src/fava/ext/auto_commit.py:1-56]()

## Extension System Integration with Fava

```mermaid
graph TB
    subgraph "Fava Request Lifecycle [src/fava/application.py]"
        REQ["HTTP Request"]
        BR_CALL["ExtensionModule.before_request()"]
        JSON_API["json_api Blueprint"]
        REQ --> BR_CALL
        BR_CALL --> JSON_API
    end
    
    subgraph "Internal Processing [src/fava/core/extensions.py]"
        AIE["after_insert_entry()"]
        AEM["after_entry_modified()"]
        AWS["after_write_source()"]
    end

    subgraph "Data Flow"
        FL["FavaLedger"] -- provides --> FEB["FavaExtensionBase.ledger"]
        FEB -- hooks into --> AIE
        FEB -- hooks into --> AEM
        FEB -- hooks into --> AWS
    end
```

Sources: [src/fava/ext/__init__.py:45-135](), [src/fava/core/extensions.py:99-137](), [src/fava/application.py:1-15]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [contrib/deployment.rst](contrib/deployment.rst)
- [contrib/docker/Dockerfile](contrib/docker/Dockerfile)
- [contrib/docker/README.md](contrib/docker/README.md)
- [docs/changelog.rst](docs/changelog.rst)
- [docs/conf.py](docs/conf.py)
- [docs/development.rst](docs/development.rst)
- [docs/index.rst](docs/index.rst)
- [docs/usage.rst](docs/usage.rst)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides high-level information for developers working on or with Fava. It covers environment setup, the build system, and the development workflow. For deep dives into specific subsystems, refer to the child pages linked below.

- [Build System](#5.1) — Detail the build process using `Makefile`, `npm`/`esbuild` for frontend assets, `uv` for Python environment management, and `hatch_build.py` for packaging.
- [Testing and CI/CD](#5.2) — Explain the testing framework (`pytest`, `vitest`), snapshot testing, and GitHub Actions integration.
- [Command Line Interface](#5.3) — Document the CLI for running and configuring Fava, including flags and environment variables.
- [Release Process](#5.4) — Document how releases are versioned and published to PyPI and Docker.

## Development Environment Setup

Fava requires recent versions of Python (>= 3.10), Node.js (>= 22.18), and `uv` for dependency management.

### Setup Process

The setup relies on `uv` to manage Python environments and `npm` for frontend dependencies.

```mermaid
graph TB
    Clone["Clone Repository"] --> Env["Setup Environment (make dev)"]
    Env --> PythonDeps["uv sync"]
    Env --> NPMDeps["npm install"]
    Env --> PreCommit["prek install"]
    
    subgraph "Code Entity Space"
        Env --> Makefile_dev["Makefile:17-22"]
        PythonDeps --> pyproject["pyproject.toml:62-96"]
        NPMDeps --> pkg_json["frontend/package.json:47-74"]
    end
```

To initialize the environment:
1. Clone the repository.
2. Run `make dev` to create a `.venv`, install dependencies, and setup pre-commit hooks via `prek` [[Makefile:17-22](), [pyproject.toml:62-69]()].
3. Start Fava in debug mode: `fava --debug path/to/ledger.beancount` [[docs/development.rst:30-31]()].

Sources: [Makefile:17-22](), [pyproject.toml:5-69](), [docs/development.rst:7-31](), [frontend/package.json:13-15]()

## Build System Overview

Fava uses a `Makefile` to orchestrate the polyglot build process. Frontend assets are bundled into the Python package's static directory.

### Build Orchestration

```mermaid
graph LR
    subgraph "Frontend Sources"
        TS["TypeScript/Svelte"]
        CSS["LightningCSS"]
    end

    subgraph "Build Tools"
        npm_run["npm run build"]
        esbuild["esbuild"]
        uv_run["uv run"]
    end

    subgraph "Artifacts"
        AppJS["src/fava/static/app.js"]
        BQL["frontend/src/codemirror/bql-grammar.ts"]
    end

    TS --> npm_run
    npm_run --> esbuild
    esbuild --> AppJS
    uv_run --> BQL
```

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Python Env** | Managed by `uv` | `uv.lock`, `pyproject.toml` |
| **Frontend** | Bundled by `esbuild` | `frontend/build.ts`, `frontend/package.json` |
| **Packaging** | Handled by `hatchling` | `hatch_build.py`, `pyproject.toml` |
| **BQL Grammar** | Generated from Python | `contrib/scripts.py` |

For details, see [Build System](#5.1).

Sources: [Makefile:1-13](), [pyproject.toml:98-100](), [frontend/package.json:6-12](), [hatch_build.py:1-20]()

## Testing and Quality Assurance

Fava maintains a strict quality bar using automated testing and linting.

- **Backend Testing**: Powered by `pytest`. It includes snapshot testing to verify HTML output and ledger filtering [[Makefile:69-79](), [pyproject.toml:82-87]()].
- **Frontend Testing**: Uses `vitest` (invoked via `npm run test`) to validate Svelte components and logic [[frontend/package.json:10-11](), [Makefile:67-68]()].
- **Linting**: Orchestrated by `prek` (a `pre-commit` wrapper). It runs `ruff` for Python and `biome`/`eslint` for frontend code [[.pre-commit-config.yaml:1-44](), [Makefile:53-57]()].

For details, see [Testing and CI/CD](#5.2).

Sources: [Makefile:53-81](), [pyproject.toml:197-208](), [.pre-commit-config.yaml:1-44](), [.github/workflows/test.yml:16-45]()

## Release and Distribution

Releases are automated via GitHub Actions. The process includes:
1. Building the frontend assets.
2. Generating translation `.mo` files.
3. Packaging into wheels and source distributions (`sdist`) using `uv build` [[Makefile:138-141](), [pyproject.toml:119-148]()].
4. Publishing to PyPI [[.github/workflows/publish.yml:38-43]()].

For details, see [Release Process](#5.4).

Sources: [Makefile:138-141](), [pyproject.toml:119-148](), [.github/workflows/publish.yml:1-43]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [contrib/scripts.py](contrib/scripts.py)
- [frontend/build.ts](frontend/build.ts)
- [frontend/eslint.config.js](frontend/eslint.config.js)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/app.ts](frontend/src/app.ts)
- [frontend/src/charts/ConversionAndInterval.svelte](frontend/src/charts/ConversionAndInterval.svelte)
- [frontend/src/codemirror/types.ts](frontend/src/codemirror/types.ts)
- [frontend/src/reports/documents/Documents.svelte](frontend/src/reports/documents/Documents.svelte)
- [frontend/src/reports/documents/Table.svelte](frontend/src/reports/documents/Table.svelte)
- [frontend/src/reports/editor/EditorMenu.svelte](frontend/src/reports/editor/EditorMenu.svelte)
- [frontend/test/reports.test.ts](frontend/test/reports.test.ts)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [hatch_build.py](hatch_build.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Overview

Fava's build system coordinates a polyglot environment involving a Svelte/TypeScript frontend and a Flask/Python backend. It leverages `uv` for Python dependency resolution, `npm` with `esbuild` for frontend asset compilation, and a `Makefile` to orchestrate these tasks. The project follows a modern Python packaging structure using `hatchling` as the build backend, with custom build hooks to ensure frontend assets are generated during the packaging process.

Sources: [Makefile:1-13]() [pyproject.toml:98-100]() [frontend/package.json:1-12]()

## Build System Architecture

The following diagram bridges the high-level build concepts to the specific code entities and tools used in the Fava repository.

### Build Orchestration and Data Flow
```mermaid
flowchart TD
    subgraph "Frontend Space (frontend/)"
        NPM["npm"]
        BuildTS["build.ts (esbuild)"]
        SvelteCompiler["svelte (runes: true)"]
        LightningCSS["lightningcss"]
        AppTS["src/app.ts"]
        StaticOut["src/fava/static/app.js"]
    end

    subgraph "Python Space (src/fava/)"
        UV["uv (package manager)"]
        Hatch["hatchling (build backend)"]
        HatchBuild["hatch_build.py (custom hook)"]
        PyProject["pyproject.toml"]
        Dist["dist/ (sdist/wheel)"]
    end

    subgraph "Automation (Root)"
        Make["Makefile"]
        Prek["prek (pre-commit runner)"]
    end

    Make -- "cd frontend; npm run build" --> NPM
    NPM --> BuildTS
    BuildTS -- "compiles" --> AppTS
    BuildTS -- "uses" --> SvelteCompiler
    BuildTS -- "uses" --> LightningCSS
    BuildTS -- "outputs" --> StaticOut

    Make -- "uv sync" --> UV
    UV -- "reads" --> PyProject
    Hatch -- "calls" --> HatchBuild
    HatchBuild -- "requires" --> StaticOut
    Hatch -- "produces" --> Dist
```
Sources: [Makefile:7-13]() [frontend/build.ts:11-17]() [frontend/build.ts:77-85]() [hatch_build.py:1-20]() [pyproject.toml:127-128]()

## Python Environment Management

Fava uses `uv` for high-performance dependency management and environment isolation.

### Dependency Resolution
Python dependencies are declared in `pyproject.toml` [pyproject.toml:30-45](). Fava maintains a `uv.lock` file to ensure reproducible environments [uv.lock:1-9](). 
*   **Development Groups**: Tools for linting (`ruff`), testing (`pytest`), and type checking (`mypy`) are organized into dependency groups [pyproject.toml:62-96]().
*   **Constraints**: To support older environments, Fava uses `constraints-old.txt` to test against minimum supported versions of libraries like `Flask` and `Beancount` [constraints-old.txt:1-140]().

### Development Setup
The `make dev` target automates the creation of a `.venv` using `uv sync` and installs git hooks via `prek` [Makefile:18-22]().

Sources: [pyproject.toml:62-96]() [Makefile:18-22]() [uv.lock:1-9]()

## Frontend Build Pipeline

The frontend is built using a custom `build.ts` script that configures `esbuild`.

### Key Build Components
*   **esbuild-svelte**: Compiles Svelte 5 components with `runes: true` [frontend/build.ts:79-82]().
*   **lightningcss**: A custom plugin `lightningcss_plugin` is used to transform CSS, specifically lowering `light-dark()` color values for compatibility with older browsers (Safari < 17.5, Chrome < 123) [frontend/build.ts:25-42]().
*   **Target Browsers**: The build targets `chrome110`, `safari16.4`, and `firefox121` to support modern JavaScript features like `toSorted` and CSS `:has()` [frontend/build.ts:14-17]().
*   **BQL Grammar**: The `Makefile` includes a target to generate `bql-grammar.ts` from Python sources using `contrib/scripts.py`, which is then consumed by the frontend CodeMirror editor [Makefile:129-131]().

### Output Management
The build script includes a `cleanup_outdir` function that removes stale assets from `src/fava/static/` while preserving the `favicon.ico` [frontend/build.ts:44-55]().

Sources: [frontend/build.ts:1-96]() [Makefile:129-131]()

## Packaging and CI/CD Integration

Fava uses `hatchling` as its build backend [pyproject.toml:100]().

### Custom Build Hooks
Fava implements a custom build hook in `hatch_build.py`. This ensures that whenever a distribution (sdist or wheel) is created, the frontend assets and translation files are present. The `pyproject.toml` defines these generated files as "artifacts" so they are included in the final package even if they are git-ignored [pyproject.toml:119-125]().

### GitHub Actions Workflows
*   **Test Workflow (`test.yml`)**: Runs parallel jobs for Python tests (across multiple OSs and versions), JavaScript tests, and linters [test.yml:1-120]().
*   **Publish Workflow (`publish.yml`)**: Triggered on tags (e.g., `v1.2.3`), it uses `uv build` and `uv publish` to release the package to PyPI [publish.yml:1-43]().
*   **Docs Workflow (`docs-pages.yml`)**: Builds the documentation using Sphinx and deploys it to GitHub Pages [docs-pages.yml:1-48]().

### Code Entity Association
| System Concept | Code Entity / File | Role |
| :--- | :--- | :--- |
| Build Entrypoint | `Makefile` | Orchestrates all tasks [Makefile:1-146]() |
| Frontend Bundler | `frontend/build.ts` | Configures esbuild and Svelte [frontend/build.ts:61-96]() |
| Dependency Lock | `uv.lock` | Pins Python dependencies [uv.lock:1-9]() |
| Package Metadata | `pyproject.toml` | Project configuration [pyproject.toml:1-201]() |
| Build Hook | `hatch_build.py` | Custom logic for hatchling [hatch_build.py:1-20]() |
| Linter Runner | `prek` | Executes hooks in `.pre-commit-config.yaml` [Makefile:55]() |

Sources: [hatch_build.py:1-20]() [pyproject.toml:119-128]() [publish.yml:33-43]() [test.yml:15-45]()

## Translation System

Fava uses `Babel` for internationalization.
1.  **Extraction**: Translatable strings are extracted from `.py`, `.html`, `.ts`, and `.svelte` files into `messages.pot` [pyproject.toml:150-165]().
2.  **Custom Extractor**: A specialized extractor `fava._babel:extract_svelte` is used for Svelte files [pyproject.toml:162]().
3.  **Compilation**: The `Makefile` coordinates the extraction process [Makefile:134-135]().

Sources: [pyproject.toml:150-165]() [Makefile:134-135]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [contrib/docker/Dockerfile](contrib/docker/Dockerfile)
- [contrib/docker/README.md](contrib/docker/README.md)
- [docs/changelog.rst](docs/changelog.rst)
- [frontend/src/codemirror/tree-sitter-parser.ts](frontend/src/codemirror/tree-sitter-parser.ts)
- [frontend/src/lib/account.ts](frontend/src/lib/account.ts)
- [frontend/src/lib/fuzzy.ts](frontend/src/lib/fuzzy.ts)
- [frontend/src/lib/validation.ts](frontend/src/lib/validation.ts)
- [frontend/src/modals/Export.svelte](frontend/src/modals/Export.svelte)
- [frontend/test/account.test.ts](frontend/test/account.test.ts)
- [frontend/test/end-to-end-validation.test.ts](frontend/test/end-to-end-validation.test.ts)
- [frontend/test/fuzzy.test.ts](frontend/test/fuzzy.test.ts)
- [frontend/test/helpers.ts](frontend/test/helpers.ts)
- [frontend/test/parser.test.ts](frontend/test/parser.test.ts)
- [frontend/test/store.test.ts](frontend/test/store.test.ts)
- [frontend/test/urls.test.ts](frontend/test/urls.test.ts)
- [frontend/test/validation.test.ts](frontend/test/validation.test.ts)
- [src/fava/json_api.py](src/fava/json_api.py)
- [tests/__snapshots__/test_core_file-test_render_entries](tests/__snapshots__/test_core_file-test_render_entries)
- [tests/__snapshots__/test_json_api-test_api-documents.json](tests/__snapshots__/test_json_api-test_api-documents.json)
- [tests/__snapshots__/test_json_api-test_api-journal.json](tests/__snapshots__/test_json_api-test_api-journal.json)
- [tests/conftest.py](tests/conftest.py)
- [tests/data/example.beancount](tests/data/example.beancount)
- [tests/test_json_api.py](tests/test_json_api.py)

</details>



This page documents the testing framework and continuous integration/continuous deployment (CI/CD) processes used in Fava. It covers the tools and configurations used for testing, snapshot testing patterns, frontend validation, and how automated CI/CD pipelines are structured.

## Testing Framework

Fava employs a comprehensive testing strategy covering both the Flask/Python backend and the Svelte/TypeScript frontend.

### Python Testing (pytest)

Python tests are managed via `pytest` [tests/test_json_api.py:11](). The backend testing suite focuses on ledger logic, API response integrity, and file management.

```mermaid
graph TD
    subgraph "Python Test Entities"
        A["pytest"] --> B["conftest.py"]
        B --> C["test_client (FlaskClient)"]
        B --> D["snapshot (SnapshotFunc)"]
        B --> E["app (Flask)"]
        C --> F["test_json_api.py"]
        F --> G["assert_api_success"]
        F --> H["assert_api_error"]
    end
    
    subgraph "Code Entities"
        G --> I["SuccessResponse (msgspec.Struct)"]
        H --> J["ErrorResponse (msgspec.Struct)"]
        I --> K["fava.json_api"]
    end
```
Sources: [tests/conftest.py:24-35](), [tests/test_json_api.py:76-124](), [src/fava/json_api.py:76-88]()

Key backend testing components:
*   **API Validation**: Fava uses `msgspec` to decode and validate JSON responses in tests, ensuring the API adheres to defined `SuccessResponse` and `ErrorResponse` structures [tests/test_json_api.py:96-124]().
*   **Integration Tests**: The `test_client` fixture [tests/conftest.py:28]() allows simulating HTTP requests to endpoints like `/api/add_document` or `/api/move` to verify filesystem side-effects [tests/test_json_api.py:130-220]().

### Frontend Testing (vitest)

Frontend testing is handled by `vitest`, focusing on data validation, store logic, and utility functions.

*   **Data Validation**: The `frontend/src/lib/validation.ts` module provides a functional validation API to ensure `unknown` data from the backend matches expected TypeScript types [frontend/src/lib/validation.ts:1-98]().
*   **End-to-End Validation**: Tests in `frontend/test/end-to-end-validation.test.ts` verify that frontend stores (like `ledger_data` or `currencies`) correctly process snapshots of backend JSON data [frontend/test/end-to-end-validation.test.ts:20-71]().
*   **Fuzzy Logic**: Utility tests for the `fuzzytest` and `fuzzyfilter` functions ensure search and autocompletion behavior is consistent [frontend/src/lib/fuzzy.ts:11-50]().

Sources: [frontend/src/lib/validation.ts:1-98](), [frontend/test/end-to-end-validation.test.ts:1-71](), [frontend/src/lib/fuzzy.ts:1-50]()

## Snapshot Testing

Fava uses a custom snapshot testing pattern to prevent regressions in complex data structures (like large ledger exports or API responses).

### Implementation
The `snapshot` fixture in `tests/conftest.py` captures data, sanitizes environment-dependent strings (like timestamps or local file paths), and compares them against files in `tests/__snapshots__/` [tests/conftest.py:160-210]().

```mermaid
sequenceDiagram
    participant T as Test Function
    participant S as snapshot (Fixture)
    participant C as compare_snapshot
    participant D as Disk (__snapshots__/)

    T->>S: snapshot(data, json=True)
    S->>S: Sanitize "TODAY" & "ENTRY_HASH"
    S->>S: Replace local TEST_DATA_DIR paths
    S->>C: check_snapshot(filename, sanitized_data)
    alt --snapshot-update flag set
        C->>D: Write new snapshot file
    else Standard Run
        C->>D: Read existing snapshot
        C->>T: Assert data == disk_content
    end
```
Sources: [tests/conftest.py:104-142](), [tests/conftest.py:160-210]()

### Sanitization Logic
To ensure snapshots are deterministic across different machines, the `snapshot_data` function performs several regex replacements:
*   `local_today()` is replaced with `"TODAY"` [tests/conftest.py:191]().
*   Beancount entry hashes are replaced with `"ENTRY_HASH"` [tests/conftest.py:193-194]().
*   Absolute file paths are replaced with `"TEST_DATA_DIR/"` [tests/conftest.py:198-200]().

## Continuous Integration (CI)

Fava uses GitHub Actions to automate testing across multiple platforms and configurations.

| Component | Tool / Action | Purpose |
| :--- | :--- | :--- |
| **Python Matrix** | `tox` | Tests against Python 3.10 - 3.13 and minimum dependency versions. |
| **Frontend** | `npm test` | Runs vitest suites for Svelte/TS logic. |
| **Linters** | `pre-commit` | Runs `ruff`, `mypy`, and `eslint` checks. |
| **Docker** | `Dockerfile` | Builds a `python:slim` based image for deployment testing [contrib/docker/Dockerfile:1-11](). |

Sources: [contrib/docker/Dockerfile:1-11](), [CONTRIBUTING.md:10-20]()

## Contribution Guidelines

*   **Tests Required**: All code contributions must include corresponding tests in the `tests/` (Python) or `frontend/test/` (JS) directories [CONTRIBUTING.md:18-19]().
*   **Running Tests**: The primary entry point for local testing is `make test`, which triggers both frontend and backend suites [CONTRIBUTING.md:19]().
*   **Translations**: Fava uses Weblate for translation management. Maintainers manually fetch updates from the Weblate project [CONTRIBUTING.md:21-29](), [AUTHORS:7-8]().

Sources: [CONTRIBUTING.md:1-29](), [AUTHORS:1-11]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [contrib/deployment.rst](contrib/deployment.rst)
- [contrib/pythonanywhere/README.md](contrib/pythonanywhere/README.md)
- [contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py](contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py)
- [contrib/pythonanywhere/fava/update.sh](contrib/pythonanywhere/fava/update.sh)
- [contrib/pythonanywhere/favatests/favatests_eu_pythonanywhere_com_wsgi.py](contrib/pythonanywhere/favatests/favatests_eu_pythonanywhere_com_wsgi.py)
- [contrib/pythonanywhere/favatests/update.sh](contrib/pythonanywhere/favatests/update.sh)
- [docs/conf.py](docs/conf.py)
- [docs/development.rst](docs/development.rst)
- [docs/index.rst](docs/index.rst)
- [docs/usage.rst](docs/usage.rst)
- [src/fava/cli.py](src/fava/cli.py)
- [src/fava/util/__init__.py](src/fava/util/__init__.py)
- [src/fava/util/excel.py](src/fava/util/excel.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_util_excel.py](tests/test_util_excel.py)

</details>



This page documents Fava's command-line interface, which allows users to start the Fava web application from a terminal and configure its behavior through various command-line options and environment variables. For information about configuration options within Beancount files, see [Configuration Options](#6.1).

## Overview

Fava is primarily run as a local web server, launched via command line. The entry point is implemented using the `click` library in `src/fava/cli.py`, which provides a robust CLI framework.

The CLI system connects to the rest of Fava by:
1. Parsing command line arguments and environment variables.
2. Resolving Beancount file paths via `_add_env_filenames`.
3. Creating the Flask application using `create_app`.
4. Starting a web server to serve the Fava interface.

```mermaid
flowchart TB
    CLI["CLI (src/fava/cli.py)"] --> ParseArgs["Parse arguments & FAVA_* env vars"]
    ParseArgs --> EnvFiles["_add_env_filenames()"]
    EnvFiles --> CreateApp["create_app()"]
    CreateApp --> Server["Start web server"]
    Server --> |"Normal mode"| CherootServer["cheroot.wsgi.Server"]
    Server --> |"Debug mode"| FlaskDevServer["Flask app.run()"]
    
    CLI --> |"Initializes"| FavaApp["Flask Application"]
    FavaApp --> Backend["Backend System (application.py)"]
```

Sources: [src/fava/cli.py:1-187](), [src/fava/application.py:5-13]()

## Command Execution Flow

The following diagram illustrates how the command line parameters are processed and how they flow through to create the Fava application:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "cli.py:main"
    participant Env as "os.environ"
    participant App as "application.py:create_app"
    participant Server as "WSGI Server"
    
    User->>CLI: Run "fava [options] [filenames]"
    CLI->>Env: Check BEANCOUNT_FILE
    Env-->>CLI: Return additional filenames
    CLI->>CLI: Combine and deduplicate filenames
    CLI->>App: create_app(filenames, incognito, read_only, poll_watcher)
    App-->>CLI: Return Flask app instance
    
    alt prefix option provided
        CLI->>CLI: Apply DispatcherMiddleware
    end
    
    alt debug or profile mode
        CLI->>CLI: setup_debug_logging()
        alt profile option
            CLI->>CLI: Apply ProfilerMiddleware
        end
        CLI->>Server: app.run(host, port, debug)
    else normal mode
        CLI->>Server: cheroot.wsgi.Server((host, port), app).start()
    end
```

Sources: [src/fava/cli.py:110-183](), [src/fava/util/__init__.py:43-48]()

## Command-line Options

Fava's CLI supports the following options defined in the `main` function decorated with `@click.command`:

| Option | Default | Description |
|--------|---------|-------------|
| `FILENAMES` | required | Beancount files to load. Can be multiple. |
| `-p, --port` | 5000 | Port to listen on. |
| `-H, --host` | localhost | Host to listen on. Maps to `127.0.0.1` if `localhost`. |
| `--prefix` | None | Set an URL prefix using `DispatcherMiddleware`. |
| `--incognito` | False | Run in incognito mode and obscure all numbers. |
| `--read-only` | False | Run in read-only mode, disable any change through Fava. |
| `-d, --debug` | False | Turn on debugging and Flask auto-reload. |
| `--profile` | False | Turn on profiling. Implies `--debug`. |
| `--profile-dir` | None | Output directory for `ProfilerMiddleware` data. |
| `--poll-watcher` | False | Use old polling-based watcher instead of `watchfiles`. |
| `--version` | N/A | Show the version and exit. |

Sources: [src/fava/cli.py:47-109](), [src/fava/cli.py:145-147]()

## Environment Variables

Fava's behavior can be customized through two types of environment variables:

1. **BEANCOUNT_FILE**: Path(s) to Beancount files, separated by `:` on POSIX systems or `;` on Windows. These files are merged with CLI arguments via `_add_env_filenames`. All paths in this variable MUST be absolute, otherwise a `NonAbsolutePathError` is raised.
2. **FAVA_***: Any command-line option can be set via environment variable by prefixing it with `FAVA_` (e.g., `FAVA_HOST`, `FAVA_PORT`). This is enabled by `auto_envvar_prefix="FAVA"`.

```mermaid
flowchart LR
    subgraph "Input Sources"
        Args["CLI Arguments (filenames)"]
        BF["Env: BEANCOUNT_FILE"]
        FavaEnv["Env: FAVA_HOST, FAVA_PORT, etc."]
    end
    
    subgraph "Logic (cli.py)"
        Merge["_add_env_filenames()"]
        Click["Click Context Parsing"]
    end
    
    subgraph "Application Setup"
        Create["create_app()"]
        WSGI["WSGI Middleware Setup"]
    end
    
    Args --> Merge
    BF --> Merge
    Merge --> Create
    FavaEnv --> Click
    Click --> Create
    Click --> WSGI
```

Sources: [src/fava/cli.py:32-44](), [src/fava/cli.py:47-52](), [src/fava/cli.py:116-120]()

## Error Handling

The CLI implements specific exception classes to provide user-friendly error messages:

* **AddressInUse**: Caught when the server fails to bind to the port (e.g., `errno.EADDRINUSE`).
* **NonAbsolutePathError**: Raised if a path in `BEANCOUNT_FILE` is relative.
* **NoFileSpecifiedError**: Raised if no filenames are provided via CLI or environment.

Sources: [src/fava/cli.py:12-31](), [src/fava/cli.py:159-162](), [src/fava/cli.py:179-182]()

## Deployment Options

While Fava is typically run via the CLI for local use, it can be deployed as a standard WSGI application.

### Production WSGI
For production-like local use, Fava uses `cheroot.wsgi.Server`. If `debug` is false, it initializes the server and starts the event loop.

### URL Prefixing
If the `--prefix` option is used, Fava wraps the internal Flask application in `werkzeug.middleware.dispatcher.DispatcherMiddleware`. This allows Fava to be hosted at a sub-path (e.g., `/my-finances/`).

### PythonAnywhere
Fava includes specific configuration for deployment on PythonAnywhere. This involves a custom WSGI entry point that calls `create_app` directly.

```python
# Example from contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py
from fava.application import create_app
application = create_app([
    "/home/fava/example.beancount",
    "/home/fava/budgets-example.beancount",
    "/home/fava/huge-example.beancount",
])
```

Sources: [src/fava/cli.py:134-142](), [src/fava/cli.py:151-158](), [contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py:5-13]()

## Implementation Details

### Logging Configuration
When running in debug mode, the CLI calls `setup_debug_logging()`, which sets the root logger to `DEBUG` and adjusts third-party loggers like `watchfiles` and `markdown_it` to `INFO`. In normal mode, `setup_logging()` sets the level to `WARNING` and filters out noisy `/api/changed` polling requests.

### Profiling
If `--profile` is enabled, the WSGI application is wrapped in `werkzeug.middleware.profiler.ProfilerMiddleware`. This will capture performance data for the 30 most time-consuming functions and optionally save them to a directory specified by `--profile-dir`.

Sources: [src/fava/cli.py:164-174](), [src/fava/util/__init__.py:37-48]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AUTHORS](AUTHORS)
- [CHANGES](CHANGES)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [contrib/docker/Dockerfile](contrib/docker/Dockerfile)
- [contrib/docker/README.md](contrib/docker/README.md)
- [contrib/pythonanywhere/README.md](contrib/pythonanywhere/README.md)
- [contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py](contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py)
- [contrib/pythonanywhere/fava/update.sh](contrib/pythonanywhere/fava/update.sh)
- [contrib/pythonanywhere/favatests/favatests_eu_pythonanywhere_com_wsgi.py](contrib/pythonanywhere/favatests/favatests_eu_pythonanywhere_com_wsgi.py)
- [contrib/pythonanywhere/favatests/update.sh](contrib/pythonanywhere/favatests/update.sh)
- [docs/changelog.rst](docs/changelog.rst)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [src/fava/__init__.py](src/fava/__init__.py)
- [uv.lock](uv.lock)

</details>



This document details the process for creating, testing, and publishing new releases of Fava. It covers the steps from preparing a release through building distribution packages to final publication via GitHub Actions.

## Release Versioning

Fava uses semantic versioning. The version number is dynamically managed by `hatch-vcs` based on Git tags [pyproject.toml:116-117](). The version history is documented in the `CHANGES` file [CHANGES:1-175]().

Sources: [pyproject.toml:116-117](), [CHANGES:1-175]()

## Release Process Overview

The release process is automated via GitHub Actions, triggered by pushing a version tag.

### Release Pipeline Flow

```mermaid
flowchart TB
    subgraph "Local Preparation"
        UpdateChanges["Update CHANGES file"]
        UpdateTrans["Update translations (pybabel)"]
        GenGrammar["Generate BQL Grammar"]
        RunTests["Run local tests (pytest/vitest)"]
    end
    
    subgraph "GitHub Actions: publish.yml"
        Checkout["Checkout Repository"]
        SetupEnv["Setup Python (uv) & Node.js"]
        BuildJS["Build Frontend (npm ci)"]
        BuildDist["Build sdist/wheel (uv build)"]
        PublishPyPI["Publish to PyPI (uv publish)"]
    end
    
    UpdateChanges --> UpdateTrans
    UpdateTrans --> GenGrammar
    GenGrammar --> RunTests
    RunTests --> |"git tag v* && git push"| Checkout
    Checkout --> SetupEnv
    SetupEnv --> BuildJS
    BuildJS --> BuildDist
    BuildDist --> PublishPyPI
```

Sources: [.github/workflows/publish.yml:1-43](), [Makefile:138-142](), [CHANGES:4-13]()

## Pre-Release Preparation

Before triggering a release, the following manual steps are required:

### 1. Update the CHANGES File
Document all significant changes under a new version header in the `CHANGES` file [CHANGES:4-13](). Fava uses a reverse-chronological order for this file.

### 2. Update Translations
Fava uses `Babel` for translation management [pyproject.toml:31](). Strings are extracted from Python, Jinja2 templates, and Svelte components [pyproject.toml:150-165]().
```bash
make src/fava/translations/messages.pot
```
Sources: [Makefile:134-136](), [pyproject.toml:150-165]()

### 3. Build BQL Grammar
The BQL grammar used by the frontend CodeMirror editor must be synchronized with the backend [Makefile:129-132]().
```bash
make frontend/src/codemirror/bql-grammar.ts
```
Sources: [Makefile:129-132](), [contrib/scripts.py:1-10]()

## GitHub Actions Workflows

Fava utilizes several workflows to ensure release quality.

### Publishing Workflow (`publish.yml`)
Triggered on push of tags matching `v*` [.github/workflows/publish.yml:8-9]().
1. **Environment**: Uses `ubuntu-latest` with Python 3.14 and Node.js LTS [.github/workflows/publish.yml:19-31]().
2. **Build**: Runs `uv build` to create the source distribution and wheel [.github/workflows/publish.yml:36]().
3. **Publish**: Uses `uv publish` with a PyPI token stored in GitHub Secrets [.github/workflows/publish.yml:38-43]().

### Documentation Deployment (`docs-pages.yml`)
Deploys the Sphinx-based documentation to GitHub Pages [.github/workflows/docs-pages.yml:1-47]().
- **Build**: Runs `make docs` [.github/workflows/docs-pages.yml:26]().
- **Deployment**: Uses `actions/deploy-pages` to update the website [.github/workflows/docs-pages.yml:46-47]().

Sources: [.github/workflows/publish.yml:1-43](), [.github/workflows/docs-pages.yml:1-47]()

## Distribution Artifacts

The build process produces two primary Python artifacts via `hatchling` [pyproject.toml:100]():
- **sdist**: Includes source code, `Makefile`, `frontend/`, and `tests/` [pyproject.toml:130-145]().
- **wheel**: Includes the compiled `src/fava` package and generated artifacts like `static/app.js` and compiled `.mo` translation files [tool.hatch.build:119-126]().

### Build Artifact Generation Mapping

```mermaid
flowchart LR
    subgraph "Frontend Sources"
        F_TS["frontend/src/*.ts"]
        F_Svelte["frontend/src/*.svelte"]
    end
    
    subgraph "Backend Sources"
        B_Py["src/fava/*.py"]
        B_Pot["messages.pot"]
    end
    
    subgraph "Build Entities"
        Esbuild["esbuild (build.ts)"]
        Pybabel["pybabel compile"]
        Hatch["hatchling.build"]
    end
    
    subgraph "Final Artifacts"
        AppJS["src/fava/static/app.js"]
        MoFiles["src/fava/translations/*.mo"]
        Wheel["fava-*.whl"]
    end
    
    F_TS --> Esbuild
    F_Svelte --> Esbuild
    Esbuild --> AppJS
    
    B_Pot --> Pybabel
    Pybabel --> MoFiles
    
    AppJS --> Hatch
    MoFiles --> Hatch
    B_Py --> Hatch
    Hatch --> Wheel
```

Sources: [pyproject.toml:119-128](), [Makefile:7-9](), [hatch_build.py:1-10]()

## Alternative Distributions

### Docker
A `Dockerfile` is provided in `contrib/docker/Dockerfile` for containerized deployment. It typically uses a multi-stage build to compile frontend assets before setting up the Python environment.

### PythonAnywhere
Deployment scripts for PythonAnywhere are maintained in `contrib/pythonanywhere/`.
- `update.sh`: Handles fetching latest code and restarting the web app [contrib/pythonanywhere/fava/update.sh:1-10]().
- `wsgi.py`: The entry point for the PythonAnywhere web server [contrib/pythonanywhere/fava/fava_pythonanywhere_com_wsgi.py:1-10]().

Sources: [contrib/docker/Dockerfile:1-11](), [contrib/pythonanywhere/fava/update.sh:1-10]()

## Release Checklist

| Step | Task | Reference |
| :--- | :--- | :--- |
| 1 | Update `CHANGES` file | [CHANGES:4-13]() |
| 2 | Run `make lint` and `make test` | [Makefile:53-70]() |
| 3 | Update translations and BQL grammar | [Makefile:129-136]() |
| 4 | Create Git tag (e.g., `git tag v1.31.0`) | - |
| 5 | Push tag to GitHub (`git push --tags`) | [.github/workflows/publish.yml:9]() |
| 6 | Verify PyPI publication | [PyPI Fava](https://pypi.org/project/fava/) |
| 7 | Verify GitHub Pages update | [.github/workflows/docs-pages.yml]() |

Sources: [Makefile:1-146](), [.github/workflows/publish.yml:1-43]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/fava_options.py](src/fava/core/fava_options.py)
- [src/fava/core/filter_parser.py](src/fava/core/filter_parser.py)
- [src/fava/core/filters.py](src/fava/core/filters.py)
- [src/fava/help/__init__.py](src/fava/help/__init__.py)
- [src/fava/help/_index.md](src/fava/help/_index.md)
- [src/fava/help/beancount_syntax.md](src/fava/help/beancount_syntax.md)
- [src/fava/help/budgets.md](src/fava/help/budgets.md)
- [src/fava/help/conversion.md](src/fava/help/conversion.md)
- [src/fava/help/extensions.md](src/fava/help/extensions.md)
- [src/fava/help/features.md](src/fava/help/features.md)
- [src/fava/help/filters.md](src/fava/help/filters.md)
- [src/fava/help/import.md](src/fava/help/import.md)
- [src/fava/help/options.md](src/fava/help/options.md)
- [src/fava/util/date_parser.py](src/fava/util/date_parser.py)
- [src/fava/util/parsing.py](src/fava/util/parsing.py)
- [tests/__snapshots__/test_internal_api-test_get_ledger_data.json](tests/__snapshots__/test_internal_api-test_get_ledger_data.json)
- [tests/__snapshots__/test_json_api-test_api-options.json](tests/__snapshots__/test_json_api-test_api-options.json)
- [tests/test_core_filter_parser.py](tests/test_core_filter_parser.py)
- [tests/test_core_filters.py](tests/test_core_filters.py)
- [tests/test_help.py](tests/test_help.py)

</details>



This guide provides comprehensive information for users of Fava, a web interface for the Beancount double-entry accounting system. It covers high-level usage, interface navigation, and customization. For detailed technical specifications, see the child pages.

## Getting Started

Fava provides a web interface to interact with your Beancount files. It is typically launched via the CLI, which initializes the `FavaLedger` [src/fava/core/ledger.py:38-50]() to manage your data.

Fava automatically watches your files for changes. You can enable automatic page refreshes by setting the `auto-reload` option to `true` [src/fava/help/options.md:107-115]().

### Interface Overview

Fava's interface is organized around reports, with a consistent navigation sidebar and a powerful filtering system at the top.

```mermaid
flowchart TD
    User["User"] --> WebInterface["Web Interface"]
    WebInterface --> |"Navigation"| Sidebar["Sidebar"]
    WebInterface --> |"Content"| Reports["Reports Area"]
    WebInterface --> |"Filtering"| FilterBar["Filter Bar"]
    
    Sidebar --> Navigation["Report Navigation"]
    Sidebar --> Options["fava-option Parser"]
    Sidebar --> Links["fava-sidebar-link"]
    Sidebar --> Events["upcoming-events"]
    
    FilterBar --> TimeFilter["TimeFilter Class"]
    FilterBar --> AccountFilter["AccountFilter Class"]
    FilterBar --> AdvancedFilter["AdvancedFilter Class"]
    
    Reports --> IncomeStatement["Income Statement"]
    Reports --> BalanceSheet["Balance Sheet"]
    Reports --> Journal["Journal"]
    Reports --> Editor["Source Editor"]
    Reports --> Query["BQL Query"]
```
Sources: [src/fava/help/features.md:1-5](), [src/fava/core/filters.py:47-127](), [src/fava/core/fava_options.py:93-120]()

## Filtering System

Fava allows you to slice your financial data using three primary filter types located in the header. These filters are processed by the `EntryFilter` subclasses [src/fava/core/filters.py:47-52]().

*   **Time Filter**: Uses `TimeFilter` [src/fava/core/filters.py:55-83]() to restrict entries to specific dates, ranges (e.g., `2023-01 - 2023-06`), or relative periods (e.g., `year-1`).
*   **Account Filter**: Uses `AccountFilter` [src/fava/core/filters.py:102-127]() to match account names via string components or regular expressions.
*   **Expression Filter**: Uses `AdvancedFilter` [src/fava/core/filters.py:85-100]() to filter by tags (`#`), links (`^`), metadata (`key:"value"`), or complex boolean logic.

For a deep dive into the filter grammar and date parsing, see the **[Filtering System](#6.2)** child page.

Sources: [src/fava/help/filters.md:1-105](), [src/fava/core/filters.py:1-127]()

## Configuration Options

Fava's behavior is customized using `custom "fava-option"` entries in your Beancount file. These are parsed into the `FavaOptions` dataclass [src/fava/core/fava_options.py:93-120]().

### Core Options Examples
*   **Language & Locale**: Set `language` [src/fava/help/options.md:12-37]() and `locale` [src/fava/help/options.md:38-45]() for translations and number formatting.
*   **Reporting**: Configure `fiscal-year-end` [src/fava/help/options.md:66-85]() to enable `FY2023` style time filters.
*   **Display**: Toggle `show-closed-accounts` [src/fava/help/options.md:140-155]() or `invert-gains-losses-colors` [src/fava/help/options.md:214-222]().

For a complete list of all supported strings, booleans, and regex patterns, see the **[Configuration Options](#6.1)** child page.

Sources: [src/fava/help/options.md:1-222](), [src/fava/core/fava_options.py:1-203]()

## Managing Data

### Transactions and Editor
Fava includes a built-in transaction form for adding entries [src/fava/help/features.md:42-51](). You can control where new transactions are written in your files using the `insert-entry` option [src/fava/help/options.md:92-105](). For manual adjustments, the internal editor provides syntax highlighting and autocompletion [src/fava/help/features.md:3-14]().

### Document Management
Documents can be uploaded via drag-and-drop onto account names or journal rows [src/fava/help/features.md:114-118](). Fava organizes these in a `documents` directory [src/fava/help/features.md:131-134]().
*   **Discovery**: The `tag_discovered_documents` plugin tags new files with `#discovered` [src/fava/help/features.md:139-145]().
*   **Linking**: The `link_documents` plugin associates documents with specific transactions using the `#linked` tag [src/fava/help/features.md:157-164]().

### Extensions
Extensions allow for custom reports and hooks. They are registered via the `fava-extension` custom entry [src/fava/help/extensions.md:7-10]().
*   **Hooks**: Extensions can trigger code on events like `after_load_file()` or `after_insert_entry()` [src/fava/help/extensions.md:59-91]().
*   **Reports**: Custom report titles appear in the sidebar if the `report_title` attribute is present [src/fava/help/extensions.md:92-96]().

Sources: [src/fava/help/features.md:1-168](), [src/fava/help/extensions.md:1-96]()

## System Entity Map

The following diagram maps user-facing features to the underlying Python classes and configuration keys within the codebase.

```mermaid
classDiagram
    class FavaLedger {
        +all_entries
        +fava_options
        +file_watcher
    }
    class FavaOptions {
        +language
        +fiscal_year_end
        +insert_entry
        +collapse_pattern
    }
    class EntryFilter {
        <<interface>>
        +apply(entries)
    }
    class TimeFilter {
        +date_range
    }
    class AccountFilter {
        +match_regex
    }
    class AdvancedFilter {
        +parse_filter()
    }

    FavaLedger --> FavaOptions : "uses for config"
    FavaLedger --> EntryFilter : "applies to entries"
    EntryFilter <|-- TimeFilter
    EntryFilter <|-- AccountFilter
    EntryFilter <|-- AdvancedFilter
    
    note for FavaOptions "Mapped from beancount\n'fava-option' custom entries"
    note for AdvancedFilter "Handles #tags, ^links,\nand metadata logic"
```
Sources: [src/fava/core/ledger.py:38-50](), [src/fava/core/fava_options.py:93-120](), [src/fava/core/filters.py:47-127]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/fava_options.py](src/fava/core/fava_options.py)
- [src/fava/help/options.md](src/fava/help/options.md)
- [src/fava/translations/ca/LC_MESSAGES/messages.po](src/fava/translations/ca/LC_MESSAGES/messages.po)
- [src/fava/translations/de/LC_MESSAGES/messages.po](src/fava/translations/de/LC_MESSAGES/messages.po)
- [src/fava/translations/es/LC_MESSAGES/messages.po](src/fava/translations/es/LC_MESSAGES/messages.po)
- [src/fava/translations/fa/LC_MESSAGES/messages.po](src/fava/translations/fa/LC_MESSAGES/messages.po)
- [src/fava/translations/fr/LC_MESSAGES/messages.po](src/fava/translations/fr/LC_MESSAGES/messages.po)
- [src/fava/translations/pt/LC_MESSAGES/messages.po](src/fava/translations/pt/LC_MESSAGES/messages.po)
- [src/fava/translations/ru/LC_MESSAGES/messages.po](src/fava/translations/ru/LC_MESSAGES/messages.po)
- [src/fava/translations/sk/LC_MESSAGES/messages.po](src/fava/translations/sk/LC_MESSAGES/messages.po)
- [src/fava/translations/uk/LC_MESSAGES/messages.po](src/fava/translations/uk/LC_MESSAGES/messages.po)
- [tests/__snapshots__/test_internal_api-test_get_ledger_data.json](tests/__snapshots__/test_internal_api-test_get_ledger_data.json)
- [tests/__snapshots__/test_json_api-test_api-options.json](tests/__snapshots__/test_json_api-test_api-options.json)
- [tests/test_core_fava_options.py](tests/test_core_fava_options.py)
- [tests/test_core_file.py](tests/test_core_file.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This page documents the configuration options available in Fava and how to use them to customize its behavior. These options control various aspects of Fava, including the user interface, file handling, account display, and more. For information about using filters to select entries for display, see [Filtering System](#6.2).

## Overview

Fava options are specified through `custom` entries in your Beancount file. The general syntax is:

```beancount
YYYY-MM-DD custom "fava-option" "option-name" "value"
```

For example, to set the default page to the balance sheet:

```beancount
2016-04-14 custom "fava-option" "default-page" "balance_sheet/"
```

All options are processed when Fava loads your Beancount file through the `parse_options` function [src/fava/core/fava_options.py:212-240]().

### Options Configuration Flow

The diagram below illustrates how configuration flows from the Beancount file into the system's runtime state.

```mermaid
flowchart TB
    BFile["Beancount File"] -->|contains| CEntries["Custom fava-option Entries"]
    CEntries -->|parsed by| Parser["parse_options()"]
    Parser -->|populates| FOpt["FavaOptions (dataclass)"]
    FOpt -->|stored in| FLedger["FavaLedger.options"]
    FLedger -->|serialized by| JsonAPI["json_api.py"]
    JsonAPI -->|delivered to| Frontend["Frontend (Svelte Stores)"]
```

Sources: [src/fava/core/fava_options.py:212-240](), [src/fava/core/__init__.py:45-60]()

## Implementation Details

Options are encapsulated in the `FavaOptions` dataclass. The parsing logic handles type conversion for booleans, integers, and complex types like regular expressions.

### Data Structures

The system uses two primary classes to manage configuration:

1.  `FavaOptions`: A dataclass containing all configurable fields with their defaults [src/fava/core/fava_options.py:93-120]().
2.  `InsertEntryOption`: A specialized class for managing insertion rules [src/fava/core/fava_options.py:40-52]().

```mermaid
classDiagram
    class FavaOptions {
        +account_journal_include_children: bool = True
        +auto_reload: bool = False
        +collapse_pattern: Sequence[Pattern]
        +conversion_currencies: tuple[str, ...]
        +currency_column: int = 61
        +default_file: str | None
        +default_page: str = "income_statement/"
        +fiscal_year_end: FiscalYearEnd
        +indent: int = 2
        +insert_entry: Sequence[InsertEntryOption]
        +language: str | None
        +locale: str | None
        +show_closed_accounts: bool = False
        +upcoming_events: int = 7
        +set_collapse_pattern(value: str)
        +set_fiscal_year_end(value: str)
        +set_insert_entry(value: str, ...)
    }
    
    class InsertEntryOption {
        +date: datetime.date
        +re: Pattern[str]
        +filename: str
        +lineno: int
    }
    
    FavaOptions "1" *-- "many" InsertEntryOption : contains
```

Sources: [src/fava/core/fava_options.py:39-120]()

## Available Options

### User Interface Options

#### `language`
- **Default**: Not set (guesses from browser) [src/fava/help/options.md:14-18]()
- **Purpose**: Sets the interface language.
- **Supported**: `bg`, `ca`, `zh_CN`, `zh_TW`, `nl`, `en`, `fi`, `fr`, `de`, `ko`, `ja`, `fa`, `pt`, `pt_BR`, `ru`, `sk`, `es`, `sv`, `uk` [src/fava/help/options.md:20-36]().

#### `locale`
- **Default**: Not set or `en` if Beancount `render_commas` is active [src/fava/help/options.md:40]()
- **Purpose**: Controls number rendering (e.g., `1.111.111,33` vs `1,111,111.33`) [src/fava/help/options.md:42-44]().

#### `default-page`
- **Default**: `income_statement/` [src/fava/help/options.md:54]()
- **Purpose**: The landing page when opening Fava. Can include filters [src/fava/help/options.md:58-60]().

#### `auto-reload`
- **Default**: `false` [src/fava/help/options.md:109]()
- **Purpose**: Automatically refresh the UI when file changes are detected [src/fava/help/options.md:111-115]().

#### `sidebar-show-queries`
- **Default**: `5` [src/fava/help/options.md:128]()
- **Purpose**: Max number of queries linked in the sidebar. Set to `0` to hide [src/fava/help/options.md:130]().

Sources: [src/fava/help/options.md:12-140](), [src/fava/core/fava_options.py:162-180]()

### File and Editor Options

#### `indent`
- **Default**: `2` [src/fava/help/options.md:88]()
- **Purpose**: Number of spaces for indentation in the editor [src/fava/help/options.md:90]().

#### `currency-column`
- **Default**: `61` [src/fava/help/options.md:119]()
- **Purpose**: Aligns currencies in the editor and saved files [src/fava/help/options.md:121-124]().

#### `insert-entry`
- **Default**: Not set.
- **Purpose**: Defines where new entries are written to disk.
- **Logic**: Matches account names against a regex. Fava inserts before the datewise latest matching option [src/fava/help/options.md:96-105]().

#### `default-file`
- **Default**: The file where the option is defined [src/fava/help/options.md:48-50]().
- **Purpose**: Specifies the default file for the editor to open.

Sources: [src/fava/help/options.md:46-125](), [src/fava/core/fava_options.py:130-160]()

### Account and Display Options

#### `fiscal-year-end`
- **Default**: `12-31` [src/fava/help/options.md:68]()
- **Purpose**: Sets the end of the financial period in `%m-%d` format [src/fava/help/options.md:70-74]().

#### `collapse-pattern`
- **Default**: Not set.
- **Purpose**: Regex to identify accounts that should be collapsed in trees [src/fava/help/options.md:165-175]().

#### `show-closed-accounts` / `show-accounts-with-zero-balance`
- **Purpose**: Filters the visibility of accounts in reports [src/fava/help/options.md:140-154]().

#### `invert-gains-losses-colors`
- **Default**: `false` [src/fava/help/options.md:214]()
- **Purpose**: Swaps green/red colors for gains/losses, primarily for regions like China where red indicates gains [src/fava/help/options.md:218-223]().

Sources: [src/fava/help/options.md:66-84](), [src/fava/help/options.md:140-223](), [src/fava/core/fava_options.py:121-129]()

## Integration with System Components

Configuration options are central to the interaction between the backend and frontend.

```mermaid
graph LR
    subgraph "Backend Space"
        Parse["parse_options()"]
        Ledger["FavaLedger"]
        File["FavaLedger.file"]
    end

    subgraph "Frontend Space"
        Store["Options Store"]
        Editor["CodeMirror Editor"]
        Charts["D3 Charts"]
    end

    Parse --> Ledger
    Ledger -->|JSON API| Store
    Store -->|indent/currency-column| Editor
    Store -->|conversion-currencies| Charts
    Ledger -->|insert-entry| File
```

Sources: [src/fava/core/fava_options.py:212-240](), [src/fava/core/file.py:27-40](), [tests/test_core_file.py:150-163]()

## Error Handling

The `parse_options` function does not crash on invalid input. Instead, it generates `OptionError` objects (subclasses of `BeancountError`) that are displayed in the Fava UI [src/fava/core/fava_options.py:35-38]().

Common validation errors include:
- `NotARegularExpressionError`: Raised when `collapse-pattern` or `insert-entry` provides an invalid regex [src/fava/core/fava_options.py:67-70]().
- `UnknownLocaleOptionError`: Raised when the `locale` string cannot be parsed by Babel [src/fava/core/fava_options.py:77-80]().
- `UnsupportedLanguageOptionError`: Raised when a language is requested for which Fava has no translation files [src/fava/core/fava_options.py:82-85]().

Sources: [src/fava/core/fava_options.py:57-90](), [tests/test_core_fava_options.py:23-36]()

---

# Page: Filtering System

# Filtering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/filter_parser.py](src/fava/core/filter_parser.py)
- [src/fava/core/filters.py](src/fava/core/filters.py)
- [src/fava/help/__init__.py](src/fava/help/__init__.py)
- [src/fava/help/_index.md](src/fava/help/_index.md)
- [src/fava/help/beancount_syntax.md](src/fava/help/beancount_syntax.md)
- [src/fava/help/budgets.md](src/fava/help/budgets.md)
- [src/fava/help/conversion.md](src/fava/help/conversion.md)
- [src/fava/help/extensions.md](src/fava/help/extensions.md)
- [src/fava/help/features.md](src/fava/help/features.md)
- [src/fava/help/filters.md](src/fava/help/filters.md)
- [src/fava/help/import.md](src/fava/help/import.md)
- [src/fava/translations/messages.pot](src/fava/translations/messages.pot)
- [src/fava/util/date.py](src/fava/util/date.py)
- [src/fava/util/date_parser.py](src/fava/util/date_parser.py)
- [src/fava/util/parsing.py](src/fava/util/parsing.py)
- [tests/test_core_filter_parser.py](tests/test_core_filter_parser.py)
- [tests/test_core_filters.py](tests/test_core_filters.py)
- [tests/test_help.py](tests/test_help.py)
- [tests/test_util_date.py](tests/test_util_date.py)
- [tests/test_util_date_parser.py](tests/test_util_date_parser.py)

</details>



## Purpose and Scope

The Fava filtering system enables users to narrow down the entries displayed in reports and journal views. It provides three primary mechanisms for data restriction: temporal constraints via `TimeFilter`, hierarchical or pattern-based account selection via `AccountFilter`, and complex attribute matching via `AdvancedFilter` (using a custom grammar).

The filtering system is integrated into the `FavaLedger` through the `FilteredLedger` class, ensuring that all reports, charts, and journal views reflect the current filter state.

## Filter System Architecture

Fava's filtering system bridges the frontend UI and the backend data processing. User input from the browser is transmitted to the backend, where specific filter classes apply logic to the Beancount entry list.

### Filter Data Flow

```mermaid
flowchart TD
    User([User]) --> UI["FilterForm.svelte"]
    
    subgraph "Frontend State (Svelte Stores)"
        UI --> FStore["filters store"]
    end
    
    subgraph "Backend Processing (fava.core.filters)"
        FStore -- "Request Parameters" --> TF["TimeFilter class"]
        FStore -- "Request Parameters" --> AF["AccountFilter class"]
        FStore -- "Request Parameters" --> AdvF["AdvancedFilter class"]
    end
    
    subgraph "Ledger Logic (fava.core.ledger)"
        TF & AF & AdvF --> FL["FilteredLedger"]
        Entries["Beancount Entries"] --> FL
    end
    
    FL --> Output["Filtered Reports & Charts"]
    Output --> User
```
Sources: [src/fava/core/filters.py:47-127](), [frontend/src/sidebar/FilterForm.svelte:52-81]()

## Filter Types and Implementation

### Time Filter (`TimeFilter`)

The `TimeFilter` restricts entries to a specific date range. It utilizes a custom date parser to handle both absolute dates (e.g., `2023-01-01`) and relative intervals (e.g., `year - 3m`).

**Implementation Details:**
- **Date Parsing**: The `parse_date` function in `fava.util.date_parser` converts strings into `DateRange` objects [src/fava/core/filters.py:70]().
- **Summarization**: Fava uses Beancount's `clamp_opt` to summarize transactions outside the range. Income/Expense balances prior to the start date are transferred to "retained earnings" [src/fava/core/filters.py:76-82]().
- **Fiscal Year Support**: The filter respects the `fiscal-year-end` option, allowing queries like `FY2023` [src/fava/util/date.py:34-56]().

Sources: [src/fava/core/filters.py:55-83](), [src/fava/util/date.py:1-227](), [src/fava/help/filters.md:7-61]()

### Account Filter (`AccountFilter`)

The `AccountFilter` selects entries that have at least one posting to a matching account.

**Logic:**
- Supports both exact parent account matches (e.g., `Assets:Bank`) and regular expressions [src/fava/core/filters.py:102-106]().
- Uses `beancount.core.account.has_component` for hierarchical matching [src/fava/core/filters.py:124]().
- Utilizes the `Match` class for regex evaluation [src/fava/core/filters.py:112]().

Sources: [src/fava/core/filters.py:102-127](), [tests/test_core_filters.py:99-116]()

### Advanced Filter (`AdvancedFilter`)

The `AdvancedFilter` implements a custom grammar for complex queries involving tags, links, metadata, and amounts.

#### Advanced Filter Grammar and Logic

```mermaid
flowchart TD
    Raw["Input String"] --> P["parse_filter()"]
    P --> L["Lexer (fava.util.parsing)"]
    L --> Tokens["Tokens (TAG, LINK, KEY, STRING, etc.)"]
    Tokens --> PB["ParserBase (fava.util.parsing)"]
    PB --> MatchFunc["Matcher Function"]
    
    subgraph "Matching Logic (fava.core.filter_parser)"
        MatchFunc --> TMatch["Tag Match (#tag)"]
        MatchFunc --> LMatch["Link Match (^link)"]
        MatchFunc --> MMatch["Metadata Match (key:value)"]
        MatchFunc --> AMatch["Amount Match (>= 100)"]
    end
    
    MatchFunc -- "Applied to" --> Entry["Directive"]
```
Sources: [src/fava/core/filters.py:85-100](), [src/fava/util/parsing.py:86-142](), [src/fava/core/filter_parser.py:1-50]()

**Advanced Syntax Support:**
- **Logical Operators**: Space for `AND`, comma for `OR`, and `-` for `NOT` [src/fava/help/filters.md:96-100]().
- **Quantifiers**: `any()` and `all()` functions to scope matches to specific postings [src/fava/help/filters.md:88-94]().
- **Metadata**: Matches against entry attributes or metadata keys. If a conflict exists, entry attributes take precedence [src/fava/help/filters.md:83-85]().

Sources: [src/fava/core/filters.py:85-100](), [src/fava/help/filters.md:69-105](), [tests/test_core_filters.py:39-71]()

## Date Parsing and Intervals

Fava defines several `Interval` classes in `fava.util.date` to handle different temporal granularities:

| Interval Class | Label | Format Example |
| :--- | :--- | :--- |
| `_IntervalYear` | Yearly | `2023` |
| `_IntervalQuarter` | Quarterly | `2023-Q1` |
| `_IntervalMonth` | Monthly | `2023-05` |
| `_IntervalWeek` | Weekly | `2023-W20` |
| `_IntervalDay` | Daily | `2023-05-20` |

Sources: [src/fava/util/date.py:98-214](), [tests/test_util_date.py:30-56]()

### ISO 8601 Week Support
Fava follows the ISO 8601 week-numbering system, where weeks start on Monday and Week 1 is the first week containing January 4th [src/fava/help/filters.md:41-60](). The `_IntervalWeek` class uses `%G-W%V` for formatting [src/fava/util/date.py:169]().

## Frontend Integration

The filters are managed in the frontend via the `FilterForm.svelte` component, which populates the global filter state used for API requests.

- **Autocomplete**: The `AccountFilter` and `AdvancedFilter` inputs provide suggestions based on the current ledger state [frontend/src/sidebar/FilterForm.svelte:52-81]().
- **Interactive Filtering**: Clicking a tag, link, or payee in the Journal view automatically updates the relevant filter store [src/fava/help/filters.md:69-82]().
- **Keyboard Shortcuts**:
    - `f t`: Focus Time filter.
    - `f a`: Focus Account filter.
    - `f f`: Focus Advanced filter.

Sources: [frontend/src/sidebar/FilterForm.svelte:1-108](), [src/fava/help/filters.md:1-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [biome.jsonc](biome.jsonc)
- [constraints-old.txt](constraints-old.txt)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [src/fava/__init__.py](src/fava/__init__.py)
- [src/fava/beans/str.py](src/fava/beans/str.py)
- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/conversion.py](src/fava/core/conversion.py)
- [src/fava/core/fava_options.py](src/fava/core/fava_options.py)
- [src/fava/core/filter_parser.py](src/fava/core/filter_parser.py)
- [src/fava/core/filters.py](src/fava/core/filters.py)
- [src/fava/core/inventory.py](src/fava/core/inventory.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/help/filters.md](src/fava/help/filters.md)
- [src/fava/help/options.md](src/fava/help/options.md)
- [src/fava/json_api.py](src/fava/json_api.py)
- [src/fava/translations/messages.pot](src/fava/translations/messages.pot)
- [src/fava/util/date.py](src/fava/util/date.py)
- [src/fava/util/date_parser.py](src/fava/util/date_parser.py)
- [src/fava/util/parsing.py](src/fava/util/parsing.py)
- [tests/__snapshots__/test_internal_api-test_get_ledger_data.json](tests/__snapshots__/test_internal_api-test_get_ledger_data.json)
- [tests/__snapshots__/test_json_api-test_api-options.json](tests/__snapshots__/test_json_api-test_api-options.json)
- [tests/__snapshots__/test_json_api-test_api_context.json](tests/__snapshots__/test_json_api-test_api_context.json)
- [tests/__snapshots__/test_json_api-test_api_payee_transaction.json](tests/__snapshots__/test_json_api-test_api_payee_transaction.json)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_core_filter_parser.py](tests/test_core_filter_parser.py)
- [tests/test_core_filters.py](tests/test_core_filters.py)
- [tests/test_json_api.py](tests/test_json_api.py)
- [tests/test_util_date.py](tests/test_util_date.py)
- [tests/test_util_date_parser.py](tests/test_util_date_parser.py)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the Fava codebase. It serves as a reference for onboarding engineers to understand how Beancount concepts map to Fava's implementation.

## Core Concepts

### Directive
A single entry in a Beancount ledger. In Fava, these are represented as objects inheriting from `Directive` (e.g., `Transaction`, `Price`, `Balance`).
*   **Code Pointers:** [src/fava/beans/abc.py:17-19](), [src/fava/core/__init__.py:99]()
*   **Implementation:** Directives are parsed from Beancount files and often hashed using `hash_entry` for identification in the frontend [src/fava/beans/funcs.py:23]().

### FavaLedger
The primary backend class representing a Beancount ledger. It manages the loading of files, coordination of core modules, and filesystem watching.
*   **Code Pointers:** [src/fava/core/__init__.py:365]() (Definition of `FavaLedger`)
*   **Data Flow:** It initializes sub-modules like `FileModule`, `ChartModule`, and `ExtensionModule` [src/fava/core/__init__.py:30-37]().

### FilteredLedger
A wrapper around `FavaLedger` that provides a filtered view of the data based on account, time, or custom BQL-like expressions.
*   **Code Pointers:** [src/fava/core/__init__.py:103-154]()
*   **Logic:** It applies `AccountFilter`, `AdvancedFilter`, and `TimeFilter` to the base entries [src/fava/core/__init__.py:146-152]().

### Tree / Account Tree
A hierarchical representation of accounts and their balances. Fava uses a `Tree` class to aggregate positions across the account hierarchy.
*   **Code Pointers:** [src/fava/core/tree.py]()
*   **Usage:** Used for the Balance Sheet, Income Statement, and Account reports [src/fava/core/__init__.py:193-202]().

## System Architecture Mapping

The following diagram bridges natural language concepts to the specific code entities that implement them.

### Data Processing Flow
Title: "From Beancount File to Frontend View"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Beancount Source File"]
        B["Filtering Criteria"]
        C["Visual Reports"]
    end

    subgraph "Code Entity Space"
        A --> D["FavaLedger.load_file()"]
        D --> E["FilteredLedger"]
        B --> E
        E --> F["json_api Blueprint"]
        F --> G["frontend/src/api/"]
        G --> H["Svelte Stores"]
        H --> C
    end
    
    style D fill:none,stroke-width:2px
    style E fill:none,stroke-width:2px
    style F fill:none,stroke-width:2px
```
**Sources:** [src/fava/core/__init__.py:103-154](), [src/fava/json_api.py:72](), [frontend/package.json:72]()

## Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BQL** | Beancount Query Language. Used in Fava's Query Shell. | [src/fava/core/query_shell.py]() |
| **mtime** | Modification time. Fava tracks this to detect if the ledger has changed on disk. | [src/fava/json_api.py:86](), [src/fava/core/watcher.py]() |
| **Inventory** | A collection of positions in various commodities. | [src/fava/core/inventory.py]() |
| **Entry Hash** | A unique string identifier for a directive, used to link frontend interactions to specific ledger lines. | [src/fava/beans/funcs.py:23](), [src/fava/core/__init__.py:72-76]() |
| **Prek** | A wrapper for running pre-commit hooks, used in the Fava build process. | [Makefile:55](), [pyproject.toml:75]() |

## Frontend-Backend Interaction

Fava uses a Flask-based JSON API to communicate between the Python backend and the Svelte frontend.

Title: "JSON API Communication"
```mermaid
sequenceDiagram
    participant FE as "frontend/src/api"
    participant API as "src/fava/json_api.py"
    participant Core as "src/fava/core/__init__.py"

    FE->>API: GET /api/ledger-data
    API->>Core: FavaLedger.get_ledger_data()
    Core-->>API: Data Object
    API-->>FE: SuccessResponse (JSON)
```
**Sources:** [src/fava/json_api.py:49](), [src/fava/json_api.py:82-88](), [tests/test_json_api.py:113-122]()

## Technical Implementation Details

### Validation with `msgspec`
Fava uses `msgspec` for high-performance JSON parsing and validation of API requests.
*   **Mechanism:** The `build_json_body_decoder` function generates decoders based on Python type hints.
*   **Code Pointers:** [src/fava/json_api.py:223-236](), [tests/test_json_api.py:76-94]()

### Filesystem Watching
Fava supports both event-based and polling-based watching to trigger reloads when the `.beancount` file is edited.
*   **Watchfiles:** The default high-performance watcher. [src/fava/core/watcher.py:49]()
*   **Code Pointers:** [src/fava/core/watcher.py](), [Makefile:27]()

### Frontend Tooling
*   **Svelte 5:** The UI framework used for all reactive components [frontend/package.json:72]().
*   **CodeMirror 6:** The editor engine used for the source and query editors [frontend/package.json:48-54]().
*   **Tree-sitter:** Used for robust parsing of Beancount syntax in the browser [frontend/package.json:73](), [Makefile:97-99]().

**Sources:**
- `src/fava/core/__init__.py`
- `src/fava/json_api.py`
- `src/fava/beans/funcs.py`
- `frontend/package.json`
- `Makefile`
- `pyproject.toml`
- `tests/test_json_api.py`