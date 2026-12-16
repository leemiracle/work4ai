<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 8 Community Catalog · fetched 2026-11-16 -->

# Community Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/catalog/__init__.py](cli/commands/catalog/__init__.py)
- [cli/commands/catalog/install.py](cli/commands/catalog/install.py)
- [cli/commands/catalog/login.py](cli/commands/catalog/login.py)
- [cli/commands/catalog/logout.py](cli/commands/catalog/logout.py)
- [cli/commands/catalog/publish.py](cli/commands/catalog/publish.py)
- [cli/commands/catalog/search.py](cli/commands/catalog/search.py)
- [cli/commands/catalog/types.py](cli/commands/catalog/types.py)
- [cli/commands/extension/manifest.py](cli/commands/extension/manifest.py)
- [cli/helpers/catalog_api.py](cli/helpers/catalog_api.py)
- [cli/helpers/github.py](cli/helpers/github.py)
- [cli/helpers/ui.py](cli/helpers/ui.py)
- [cli/prompts/auth-instructions.j2](cli/prompts/auth-instructions.j2)
- [tests/catalog/test_catalog_api.py](tests/catalog/test_catalog_api.py)
- [tests/catalog/test_commands.py](tests/catalog/test_commands.py)
- [tests/catalog/test_github.py](tests/catalog/test_github.py)
- [tests/catalog/test_models.py](tests/catalog/test_models.py)
- [tests/helpers/test_openrouter.py](tests/helpers/test_openrouter.py)

</details>



The Community Catalog provides a centralized mechanism for Spectral users to share, discover, and install tool collections. It facilitates a collaborative ecosystem where analyzed API definitions and their corresponding authentication scripts can be contributed via a GitHub-backed submission process.

## Catalog Architecture

The catalog operates as a bridge between local Spectral installations and a community repository (`spectral-mcp/spectral-tools`). It utilizes a backend API (`api.getspectral.sh`) to manage submissions and search, while relying on GitHub's infrastructure for authentication and content hosting.

### Data Flow: Discovery and Installation

Discovery involves querying the Catalog API for metadata, while installation pulls the actual tool definitions and Python auth scripts directly from the community repository via the GitHub Contents API.

**Discovery to Local Storage Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Search Query"]
    end

    subgraph "Code Entity Space"
        CMD_Search["cli/commands/catalog/search.py:search"]
        API_Search["cli/helpers/catalog_api.py:search"]
        API_Download["cli/helpers/github.py:download_directory"]
        CMD_Install["cli/commands/catalog/install.py:install"]
        Store_Write["cli/helpers/storage.py:write_tools"]
    end

    User --> CMD_Search
    CMD_Search --> API_Search
    CMD_Install --> API_Download
    API_Download --> CMD_Install
    CMD_Install --> Store_Write
```

**Sources:** [cli/commands/catalog/search.py:12-25](), [cli/commands/catalog/install.py:39-46](), [cli/helpers/github.py:97-108]()

---

## Authentication and GitHub Integration

Spectral uses the **GitHub Device Flow** for catalog authentication. This allows the CLI to obtain a scoped access token without requiring the user to manually paste secrets or handle complex OAuth redirects in a headless environment.

### GitHub Device Flow Implementation
1.  **Initiation**: `start_device_flow` calls GitHub's `login/device/code` endpoint to get a `user_code` and `verification_uri` [cli/helpers/github.py:32-47]().
2.  **User Interaction**: The CLI displays the code and opens the browser using `webbrowser.open` [tests/catalog/test_commands.py:28-34]().
3.  **Polling**: `poll_for_token` repeatedly checks the `login/oauth/access_token` endpoint. It handles `authorization_pending` and `slow_down` (increasing polling interval) until the user approves or the code expires [cli/helpers/github.py:50-80]().
4.  **Persistence**: Upon success, a `CatalogToken` (containing the `access_token` and GitHub `username`) is saved to `~/.local/share/spectral/catalog_token.json` [tests/catalog/test_commands.py:70-74]().

**Sources:** [cli/helpers/github.py:10-80](), [tests/catalog/test_commands.py:27-75]()

---

## Publishing Tools

The publishing process transforms local analyzed apps into Pull Requests on the `spectral-mcp/spectral-tools` repository.

### Publication Workflow
1.  **Validation**: The CLI ensures the app has tools and is not itself a catalog-installed app (detected by the presence of a double underscore `__` in the name) [cli/commands/catalog/publish.py:26-44]().
2.  **Manifest Creation**: A `CatalogManifest` is generated, capturing the display name, description, and the version of Spectral used for analysis [cli/commands/catalog/publish.py:48-52]().
3.  **Submission**: The `api_publish` helper sends the GitHub token, `ToolDefinition` list, and the `auth_acquire.py` script (if present) to the Spectral backend [cli/helpers/catalog_api.py:22-45]().
4.  **Backend Processing**: The backend creates a branch and opens a PR for manual review. The CLI returns the PR URL to the user [cli/commands/catalog/publish.py:74-79]().

**Sources:** [cli/commands/catalog/publish.py:12-85](), [cli/helpers/catalog_api.py:22-56]()

---

## Catalog Data Models

The catalog relies on specific models to manage metadata and installation state.

| Model | Location | Purpose |
| :--- | :--- | :--- |
| `CatalogEntry` | `cli/commands/catalog/types.py` | Represents a search result, including success rates and installation status [cli/commands/catalog/search.py:67-78](). |
| `CatalogManifest` | `cli/formats/catalog.py` | Metadata for a tool collection (display name, description, spectral version) [cli/commands/catalog/publish.py:48-52](). |
| `CatalogSource` | `cli/formats/catalog.py` | Stored in `AppMeta` to track the origin (`username/app_name`) of installed tools [cli/commands/catalog/install.py:77-80](). |
| `CatalogToken` | `cli/formats/catalog.py` | Persistent storage for GitHub OAuth credentials [tests/catalog/test_commands.py:70-74](). |

**Sources:** [cli/commands/catalog/search.py:67-78](), [cli/commands/catalog/publish.py:48-52](), [cli/commands/catalog/install.py:77-80]()

---

## Tool Installation and Namespacing

To prevent name collisions between local apps and community tools, Spectral uses a specific namespacing convention.

### Namespacing Logic
When a collection is installed (e.g., `romain/planity-com`), it is stored locally using a double underscore separator: `romain__planity-com` [cli/commands/catalog/install.py:36-37](). This allows the system to distinguish between:
*   **Local Apps**: `myapp`
*   **Community Apps**: `user__app`

### Installation Procedure
1.  **Download**: `download_directory` fetches all `.json` (tools/manifest) and `.py` (auth) files from the GitHub repository [cli/helpers/github.py:112-121]().
2.  **Hydration**:
    *   `manifest.json` provides the display name [cli/commands/catalog/install.py:74]().
    *   `auth_acquire.py` is written to the app's local directory [cli/commands/catalog/install.py:84-85]().
    *   Individual JSON files are parsed into `ToolDefinition` objects and saved via `write_tools` [cli/commands/catalog/install.py:64-82]().
3.  **Metadata**: The `AppMeta` is updated with a `CatalogSource` to link the local installation back to the community source [cli/commands/catalog/install.py:77-80]().

**Sources:** [cli/commands/catalog/install.py:12-93](), [cli/helpers/github.py:97-121]()

---

## Usage Statistics Reporting

The catalog supports best-effort reporting of tool execution success rates to help the community identify high-quality collections.

**Stats Reporting Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMD_Search["cli/commands/catalog/search.py:search"]
        Stats_Helper["cli/commands/catalog/search.py:_send_stats_best_effort"]
        Load_Stats["cli/helpers/storage.py:load_stats"]
        API_Report["cli/helpers/catalog_api.py:report_stats"]
    end

    subgraph "Data Storage"
        Stats_JSON["~/.local/share/spectral/apps/user__app/stats.json"]
    end

    CMD_Search --> Stats_Helper
    Stats_Helper --> Load_Stats
    Load_Stats -- "Read" --> Stats_JSON
    Stats_Helper --> API_Report
```

*   **Anonymization**: A user hash is generated using the truncated SHA256 of `platform.node()` [cli/commands/catalog/search.py:90]().
*   **Filtering**: Only stats for apps containing the `__` namespace (catalog tools) are reported [cli/commands/catalog/search.py:95-97]().
*   **Payload**: Includes `call_count`, `success_count`, and `error_count` per tool [cli/commands/catalog/search.py:105-112]().

**Sources:** [cli/commands/catalog/search.py:81-116](), [cli/helpers/catalog_api.py:70-79]()

---

