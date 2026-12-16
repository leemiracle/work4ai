<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 7 Glossary · fetched 2026-11-12 -->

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