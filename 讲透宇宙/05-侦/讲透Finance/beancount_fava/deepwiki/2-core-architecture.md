<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 2 Core Architecture · fetched 2026-11-12 -->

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

