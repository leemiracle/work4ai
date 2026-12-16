<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 7 Secondary Windows & Utility UIs · fetched 2026-11-12 -->

# Secondary Windows & Utility UIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/util/environment-check.ts
- source/app/util/get-program-version.ts
- source/win-about/App.vue
- source/win-about/Debug-Tab.vue
- source/win-about/Font-License-Tab.vue
- source/win-about/General-Tab.vue
- source/win-about/License-Tab.vue
- source/win-about/Projects-Tab.vue
- source/win-about/Sponsors-Tab.vue
- source/win-about/assets/pandoc.svg
- source/win-about/index.ts
- source/win-assets/App.vue
- source/win-assets/CustomCSS.vue
- source/win-assets/DefaultsTab.vue
- source/win-assets/SnippetsTab.vue
- source/win-assets/index.ts
- source/win-error/index.ts
- source/win-log-viewer/index.ts
- source/win-paste-image/index.ts
- source/win-preferences/App.vue
- source/win-preferences/index.ts
- source/win-print/index.ts
- source/win-project-properties/App.vue
- source/win-project-properties/index.ts
- source/win-stats/index.ts
- source/win-tag-manager/App.vue
- source/win-tag-manager/index.ts
- source/win-update/index.ts

</details>



Zettlr utilizes a multi-window architecture to offload complex configuration, management, and visualization tasks from the main editor interface. These secondary windows are independent Electron renderer processes coordinated by the main process's `WindowProvider`.

## Overview of Secondary Windows

Secondary windows are typically instantiated via factory functions in the `WindowProvider` and communicate with the main process using specialized IPC channels (e.g., `assets-provider`, `css-provider`).

### Configuration & Asset Management
These windows manage the application's behavior and external resources.
*   **Preferences**: A schema-driven interface for global application settings. For details, see [Preferences & Configuration](#7.1).
*   **Assets Manager**: Central hub for managing Pandoc profiles, Snippets, Lua filters, and Custom CSS. For details, see [Assets Manager, Tag Manager & Stats Window](#7.2).
*   **Project Properties**: Manages directory-specific settings like CSL styles, LaTeX templates, and export file ordering [source/win-project-properties/App.vue:1-145]().

### Metadata & Analytics
*   **Tag Manager**: Interface for assigning colors and descriptions to tags, and viewing tag frequency (IDF) [source/win-tag-manager/App.vue:25-116]().
*   **Statistics**: Provides visualizations of writing progress, including calendar views and file system analytics. For details, see [Assets Manager, Tag Manager & Stats Window](#7.2).

### Utility & System UIs
*   **About Window**: Displays version information, build dependencies (Node.js, Electron, Chrome), and helper program versions (Pandoc, Quarto, Git) [source/win-about/Debug-Tab.vue:7-34]().
*   **Print Window**: Handles the print preview and orchestration of document printing [source/win-print/index.ts:10-13]().
*   **Log Viewer**: A diagnostic tool for inspecting application logs.
*   **Update Window**: Manages the download and installation of new application versions.
*   **Paste Image**: A utility UI for handling image data from the clipboard.

## Window-to-Code Mapping

The following diagram maps the logical "Utility UIs" to their respective entry points and primary Vue components in the codebase.

### Logic to Entity Map
```mermaid
graph TD
    subgraph "Main Process (Service Providers)"
        WP["WindowProvider"]
        AP["AssetsProvider"]
        CP["ConfigProvider"]
    end

    subgraph "Renderer Processes (Utility Windows)"
        PREF["Preferences Window"] --> |"source/win-preferences/App.vue"| FB["FormBuilder"]
        ASST["Assets Manager"] --> |"source/win-assets/App.vue"| TABS["Tabs: Defaults, Snippets, CSS"]
        TAGS["Tag Manager"] --> |"source/win-tag-manager/App.vue"| TSTORE["useTagsStore"]
        PROJ["Project Properties"] --> |"source/win-project-properties/App.vue"| PSET["ProjectSettings"]
    end

    WP --> |"createWindow()"| PREF
    WP --> |"createWindow()"| ASST
    WP --> |"createWindow()"| TAGS
    WP --> |"createWindow()"| PROJ

    ASST <--> |"IPC: assets-provider"| AP
    PREF <--> |"IPC: config-provider"| CP
```
Sources: [source/win-preferences/App.vue:69-89](), [source/win-assets/App.vue:49-57](), [source/win-tag-manager/App.vue:142-144](), [source/win-project-properties/App.vue:164-174]().

## Environment & Dependency Detection

Before these windows are launched, the application performs an environment check to ensure required helper programs and directories are available.

| Category | Item | Detection Logic / Path |
| :--- | :--- | :--- |
| **Helper Programs** | Pandoc | `process.resourcesPath/pandoc` or system PATH [source/app/util/environment-check.ts:74-90]() |
| **Helper Programs** | Quarto | `getProgramVersion('quarto')` [source/app/util/environment-check.ts:94-102]() |
| **Helper Programs** | Git | `xcode-select -p` (macOS) or `getProgramVersion('git')` [source/app/util/environment-check.ts:105-129]() |
| **Directories** | User Data | `app.getPath('userData')` [source/app/util/environment-check.ts:48]() |
| **Directories** | Assets | `snippets`, `defaults`, `lua-filter` in userData [source/app/util/environment-check.ts:52-54]() |

Sources: [source/app/util/environment-check.ts:25-170]().

## System Information & Debugging

The `About` window serves as the primary interface for system diagnostics, aggregating data from the `process` object and environment variables set during the `environmentCheck`.

### Dependency Visualization
```mermaid
graph LR
    subgraph "process.versions"
        NODE["Node.js"]
        ELEC["Electron"]
        CHROME["Chrome"]
    end

    subgraph "process.env"
        PV["PANDOC_VERSION"]
        QV["QUARTO_VERSION"]
        GV["GIT_VERSION"]
    end

    subgraph "UI: Debug-Tab.vue"
        INFO["General Information"]
        DEPS["Build Dependencies"]
        HELP["Helper Programs"]
    end

    NODE --> DEPS
    ELEC --> DEPS
    CHROME --> DEPS
    PV --> HELP
    QV --> HELP
    GV --> HELP
```
Sources: [source/win-about/Debug-Tab.vue:7-46](), [source/app/util/environment-check.ts:96-125]().

## Child Pages

- **[Preferences & Configuration](#7.1)**: Details the schema-driven form generation and the `ConfigProvider`.
- **[Assets Manager, Tag Manager & Stats Window](#7.2)**: Details the management of external assets and the statistics engine.

---

