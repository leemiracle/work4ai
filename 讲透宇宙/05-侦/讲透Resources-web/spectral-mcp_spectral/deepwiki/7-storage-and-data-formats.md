<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 7 Storage and Data Formats · fetched 2026-11-16 -->

# Storage and Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/loader.py](cli/commands/capture/loader.py)
- [cli/commands/mcp/__init__.py](cli/commands/mcp/__init__.py)
- [cli/formats/app_meta.py](cli/formats/app_meta.py)
- [cli/helpers/storage.py](cli/helpers/storage.py)
- [cli/prompts/detect-base-urls.j2](cli/prompts/detect-base-urls.j2)
- [tests/helpers/test_storage.py](tests/helpers/test_storage.py)

</details>



Spectral employs a managed storage system to organize captured traffic, analysis results, and application metadata. All data persisted to disk is structured using **Pydantic** models, ensuring type safety and schema validation across the CLI, analysis pipelines, and the MCP server.

The storage system is designed around the concept of "Apps"—logical groupings of captures and tools associated with a specific web or mobile application.

## Managed Storage Overview

By default, Spectral stores all data in a platform-specific local directory, typically `~/.local/share/spectral/`. This location can be overridden by setting the `SPECTRAL_HOME` environment variable [cli/helpers/storage.py:82-87]().

The storage hierarchy organizes data by app name, using a filesystem-safe slugification process [cli/helpers/storage.py:96-104](). Each app directory contains its metadata, a collection of capture bundles, and generated MCP tools.

### Storage Hierarchy Diagram
This diagram maps the logical storage components to the helper functions and regex patterns that manage them in `cli/helpers/storage.py`.

```mermaid
graph TD
    subgraph "Filesystem Space (~/.local/share/spectral/)"
        ROOT["store_root()"]
        APPS_DIR["apps/"]
        APP_NAME["&lt;app-slug&gt;/"]
        META_FILE["app.json"]
        CAPS_DIR["captures/"]
        BUNDLE_DIR["&lt;timestamp&gt;_&lt;source&gt;_&lt;id&gt;/"]
        TOOLS_DIR["tools/"]
    end

    subgraph "Code Entity Space (cli/helpers/storage.py)"
        RE["APP_NAME_RE"]
        VAL["validate_app_name()"]
        ENSURE["ensure_app()"]
        LIST["list_apps()"]
        META_MODEL["AppMeta (app_meta.py)"]
    end

    ROOT --> APPS_DIR
    APPS_DIR --> APP_NAME
    APP_NAME --> META_FILE
    APP_NAME --> CAPS_DIR
    APP_NAME --> TOOLS_DIR
    CAPS_DIR --> BUNDLE_DIR

    VAL -. "validates" .-> APP_NAME
    RE -. "used by" .-> VAL
    ENSURE -. "creates" .-> APP_NAME
    LIST -. "reads" .-> META_FILE
    META_MODEL -. "deserializes" .-> META_FILE
```
Sources: [cli/helpers/storage.py:3-16](), [cli/helpers/storage.py:36-44](), [cli/helpers/storage.py:82-94](), [cli/formats/app_meta.py:10-17]()

For a detailed breakdown of the directory structure and the utility functions for managing it, see [Managed Storage Layout](#7.1).

---

## Data Models and Formats

Spectral uses Pydantic models to define the structure of every file on disk. These models are shared across the capture, analysis, and server subsystems to maintain data integrity.

### Core Model Relationships
This diagram shows how the primary Pydantic models relate to one another within the system.

```mermaid
erDiagram
    AppMeta ||--o{ CaptureManifest : "tracks"
    CaptureBundle ||--|| CaptureManifest : "identified by"
    CaptureBundle ||--o{ Trace : "contains"
    CaptureBundle ||--o{ WsConnection : "contains"
    CaptureBundle ||--o{ Context : "contains"
    CaptureBundle ||--|| Timeline : "sequences"
    Trace ||--|| TraceMeta : "metadata"
    ToolDefinition ||--o{ ToolRequest : "contains"
    ToolDefinition ||--o{ TokenState : "requires auth"
```
Sources: [cli/commands/capture/types.py:10-15](), [cli/formats/capture_bundle.py:16-23](), [cli/formats/mcp_tool.py:19-19]()

### Primary Formats

| Format | Model / Class | File(s) | Description |
| :--- | :--- | :--- | :--- |
| **App Metadata** | `AppMeta` | `app.json` | Stores app names, detected base URLs, and catalog source info. [cli/formats/app_meta.py:10-17]() |
| **Capture Bundle** | `CaptureBundle` | `manifest.json`, `traces/`, `ws/`, `contexts/` | A complete set of captured traffic and UI context. Can be a ZIP or a flat directory. [cli/commands/capture/loader.py:178-204]() |
| **MCP Tools** | `ToolDefinition` | `tools/*.json` | The output of the analysis pipeline; defines how the MCP server executes requests. [cli/formats/mcp_tool.py:19-19]() |
| **Auth State** | `TokenState` | `token.json` | Persists credentials and session cookies for authenticated tool execution. [cli/formats/mcp_tool.py:19-19]() |
| **Config** | `Config` | `config.json` | Global Spectral settings, including LLM provider preferences. [cli/formats/config.py:33-33]() |

For a full reference of all Pydantic fields and their roles, see [Data Model Reference](#7.2).

---

## Bundle I/O and Persistence

Spectral supports two primary modes for handling capture data:
1.  **ZIP Bundles**: Used for importing/exporting captures, particularly from the Chrome Extension [cli/commands/capture/loader.py:26-30]().
2.  **Flat Directories**: Used within the managed storage `apps/<name>/captures/` directory for efficient lazy-loading and inspection [cli/commands/capture/loader.py:178-181]().

The `CaptureBundle` model is the unified in-memory representation, while `load_bundle_dir` and `write_bundle_dir` handle the transition to and from the filesystem [tests/helpers/test_storage.py:51-63]().

### Data Preservation
The storage system ensures that binary bodies (e.g., images, encrypted payloads) are preserved exactly as captured using separate `.bin` files referenced by the JSON metadata [tests/helpers/test_storage.py:107-129]().

Sources: [cli/commands/capture/loader.py:1-23](), [cli/helpers/storage.py:154-187](), [tests/helpers/test_storage.py:1-44]()

---

