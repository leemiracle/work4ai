<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 1 Overview · fetched 2026-11-12 -->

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

