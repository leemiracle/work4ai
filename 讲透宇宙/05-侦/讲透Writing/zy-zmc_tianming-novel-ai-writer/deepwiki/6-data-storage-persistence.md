<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 6 Data Storage & Persistence · fetched 2026-11-12 -->

# Data Storage & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Services.props

</details>



The **Storage/** layer provides a unified infrastructure for managing application state, user configurations, and domain-specific data. It abstracts the complexities of file I/O, path resolution, and data consistency, ensuring that the AI-assisted writing process remains persistent across sessions. The system employs a "flush-on-exit" and "periodic-flush" pattern to minimize disk overhead while maintaining data integrity.

## Storage Architecture Overview

The persistence layer is built upon a strategy-based architecture that separates the *what* (data models) from the *how* (storage mechanisms). This allows the application to handle diverse data types—from simple JSON configuration files to complex directory structures for large novel projects—using a consistent set of interfaces.

### Core Storage Abstractions

The system categorizes storage into two primary patterns:
1.  **SingleFileStorage**: Used for flat configuration objects (e.g., UI settings, proxy rules).
2.  **DirectoryStorage**: Used for hierarchical module data where entities (like Characters or Plot Rules) are stored in individual files within a categorized folder structure.

The `StoragePathHelper` service acts as the central authority for path resolution, ensuring that all data is stored relative to the application's root `Storage/` directory using standardized naming conventions.

### Persistence Lifecycle

Data persistence is managed through a lifecycle that prioritizes performance and reliability:
*   **Initialization**: Services load data into memory during the BootstrapManager() phase.
*   **In-Memory Operations**: Active modifications occur on live objects within the `Services` or `Modules` layers.
*   **Flushing**: Data is serialized back to disk during application shutdown OnExit() or via periodic background tasks.
*   **Recovery**: A `ConsistencyReconciler` mechanism handles staging files and backup (`.bak`) reconciliation in the event of an unexpected crash.

For details, see [Storage Architecture & Strategies](#6.1).

## Data Storage Strategy Diagram

This diagram illustrates how the `IDataStorageStrategy` implementations bridge the gap between high-level service requests and the physical file system.

"Storage Strategy Logic"
```mermaid
graph TD
    subgraph "Code Entity Space (Services)"
        A["ModuleServiceBase"] -- "Request Persistence" --> B["IDataStorageStrategy"]
        C["ProjectManager"] -- "Path Resolution" --> D["IStoragePathHelper"]
    end

    subgraph "Persistence Implementation"
        B --> E["SingleFileStorage"]
        B --> F["DirectoryStorage"]
        E -- "Serialize JSON" --> G["AppConfig.json"]
        F -- "Manage Categories" --> H["ICategorySaver"]
    end

    subgraph "Physical Storage Space"
        G --> I["/Storage/Config/"]
        H --> J["/Storage/Modules/Design/Characters/"]
    end

    D -- "Resolve Path" --> I
    D -- "Resolve Path" --> J
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:24-25](), [Core/App/App.xaml.cs:21-22]()

## Physical Storage Layout

The physical `Storage/` directory is organized into four main sub-directories, each serving a specific layer of the application:

| Directory | Content Type | Examples |
| :--- | :--- | :--- |
| `Config/` | Core Application Config | `AppInfo.json`, `ProxySettings.json` |
| `Framework/` | UI & Appearance State | `ThemeSettings.json`, `FontPreferences.json`, `UIStateCache.json` |
| `Modules/` | Feature-specific Data | `AIAssistant/Sessions/`, `Design/Characters/`, `Generate/Blueprints/` |
| `Services/` | Backend Service Data | `AI/EmbeddingModels/`, `Project/PackageHistory/` |

### Module Data Management
Modules utilize the `ModuleServiceBase` to manage data without manual file handling. For instance, the `CharacterRulesService` [Modules/Design/Elements/CharacterRules/Services/CharacterRulesService.cs]() automatically maps its internal collection to the `/Storage/Modules/Design/Characters/` directory using the `DirectoryStorage` strategy.

For details, see [Storage Layout & Data Files](#6.2).

## Storage Path Resolution Diagram

This diagram maps the logical data categories used in the code to their physical locations on disk via the `StoragePathHelper`.

"Path Resolution Mapping"
```mermaid
graph LR
    subgraph "Logical Data Entities"
        Character["CharacterRules"]
        Theme["AppearanceTheme"]
        Model["AIModelConfig"]
        Session["ChatSession"]
    end

    subgraph "Code Helpers"
        SPH["StoragePathHelperService"]
    end

    subgraph "Disk Locations"
        D1["Storage/Modules/Design/Characters/*.json"]
        D2["Storage/Framework/Appearance/Theme.json"]
        D3["Storage/Modules/AIAssistant/Models/"]
        D4["Storage/Modules/AIAssistant/Sessions/"]
    end

    Character --> SPH
    Theme --> SPH
    Model --> SPH
    Session --> SPH

    SPH --> D1
    SPH --> D2
    SPH --> D3
    SPH --> D4
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:24-25](), [Core/App/App.xaml.cs:147-148]()

## Data Integrity and Recovery

To prevent data loss, the system implements a robust flushing mechanism. During the application shutdown sequence in `App.xaml.cs`, the `OnExit` method ensures all singleton services implementing persistence are flushed:

1.  **Stop Background Tasks**: Timers like `_autoLockTimer` are stopped [Core/App/App.xaml.cs:85]().
2.  **UI State Persistence**: Current UI state (window size, panel positions) is cached via `UIStateCache` [Core/App/App.xaml.cs:147]().
3.  **Service Flushing**: The `ProjectManager` and `GuideManager` trigger a final write-to-disk for all active novel data.
4.  **Consistency Check**: On next startup, the `ConsistencyReconciler` checks for `.tmp` or `.bak` files that indicate an interrupted write, performing auto-recovery where possible.

Sources: [Core/App/App.xaml.cs:85-148](), [Core/App/Bootstrap/DependencyInjection.cs:30-45]()

---

